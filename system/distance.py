"""Camera-specific intrinsics and square marker pose, in camera coordinates."""
import hashlib
import time
import os
from pathlib import Path
import cv2 as cv
import numpy as np

BOARD = (9, 6)
COUNT = 15

# Outer black edges in metres, from the stacked X500 Live v0.7.0 field.
FIELD_SIDES = {1: .50, 2: .50, 3: .50, 4: .50, 5: .70, 6: .70}


def profile(role, name, shape):
    key = hashlib.sha256(f"{role}/{name}/{shape[:2]}".encode()).hexdigest()[:20]
    return Path(os.environ["LOCALAPPDATA"]) / "Drone_Object_Aruco" / (role+"-"+key+".npz")


def load(path):
    if not path.exists():
        return None
    with np.load(path, allow_pickle=False) as data:
        return data["K"], data["D"], float(data["side"])


def positive(prompt, default=""):
    while True:
        try:
            value = float(input(prompt).strip() or default)
            if np.isfinite(value) and value > 0:
                return value
        except ValueError:
            pass
        print("Enter a positive number.")


def live_profile(path, shape, field=False):
    """Start immediately. Use measured geometry when available."""
    saved = load(path)
    if saved is not None:
        return "calibrated", saved
    width_file = path.with_suffix(".width_mm")
    try:
        width = int(width_file.read_text())
        if not 1 <= width <= 9999:
            width = 60
    except (OSError, ValueError):
        width = 60
    h, w = shape[:2]
    f = w * min(640/w, 480/h) / (2*np.tan(np.deg2rad(65/2)))
    K = np.array([[f,0.,319.5],[0.,f,239.5],[0.,0.,1.]])
    if not field:
        print(f"ESTIMATED | assumed horizontal FOV 65 degrees | marker {width} mm | +/- adjusts width")
    return "estimated", (K, np.zeros(5), width/1000)


def adjust_width(path, params, change):
    width = max(1, min(9999, round(params[2]*1000) + change))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.with_suffix(".width_mm").write_text(str(width))
    return params[0], params[1], width/1000


def setup(cap, path, first, normalize):
    print("Keep camera stationary. Show 10 x 7 checkerboard squares with a white margin.")
    print("Hold still for each capture, then move and tilt the board. Q cancels.")
    try:
        return calibrate(cap, path, first, normalize)
    finally:
        cv.destroyAllWindows()


def fit(samples):
    board = np.zeros((54, 3), np.float32)
    board[:, :2] = np.mgrid[:9, :6].T.reshape(-1, 2) * .017
    rms, K, D, _, _ = cv.calibrateCamera([board]*len(samples), samples, (640, 480),
                                         None, None, flags=cv.CALIB_FIX_K3)
    if not (0 <= rms <= 1 and np.isfinite(D).all() and
            100 < K[0,0] < 4000 and .75 < K[0,0]/K[1,1] < 1.33 and
            120 < K[0,2] < 520 and 80 < K[1,2] < 400):
        raise RuntimeError(f"Calibration rejected (RMS {rms:.2f} px). Retry with clear, varied angles.")
    return rms, K, D


def calibrate(cap, path, first, normalize):
    title = "Camera calibration"
    samples = []
    frame = first
    anchor = None
    while True:
        view = normalize(frame).copy()
        gray = cv.cvtColor(view, cv.COLOR_BGR2GRAY)
        found, corners = cv.findChessboardCornersSB(gray, BOARD)
        now = time.monotonic()
        status = "Show all 10 x 7 squares and white margin"
        if not found:
            anchor = None
        else:
            cv.drawChessboardCorners(view, BOARD, corners, True)
            def shift(other):
                return np.mean(np.linalg.norm(corners-other, axis=2))
            if any(min(shift(s),shift(s[::-1])) < 18 for s in samples):
                anchor = None
                status = "Change position and tilt the board"
            elif anchor is None or shift(anchor) > 2:
                anchor, start, frames = corners.copy(), now, 1
                status = "Hold still"
            else:
                frames += 1
                status = "Hold still"
                if frames >= 4 and now-start >= .45:
                    samples.append(corners.copy())
                    anchor = None
                    status = "Captured - move toward edges and vary tilt"
        for y, msg in [(22, f"{len(samples)}/{COUNT}  Auto capture   Q: cancel"), (460,status)]:
            cv.putText(view, msg, (9,y), 0, .55, (0,0,0), 4)
            cv.putText(view, msg, (9,y), 0, .55, (110,255,170), 1, cv.LINE_AA)
        cv.imshow(title, view)
        key = cv.waitKey(15) & 255
        if key in (27,81,113) or cv.getWindowProperty(title, cv.WND_PROP_VISIBLE)<1:
            return None
        if len(samples) == COUNT:
            break
        ok, frame = cap.read()
        if not ok or frame.shape != first.shape:
            raise RuntimeError("Camera stream changed. Restart calibration.")
    rms, K, D = fit(samples)
    cv.destroyWindow(title)
    side = positive("Practice marker black edge in mm (exclude white margin): ") / 1000
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp.npz")
    np.savez(tmp, K=K, D=D, side=side)
    tmp.replace(path)
    path.with_suffix(".json").unlink(missing_ok=True)
    print(f"Calibration saved. RMS {rms:.3f} px, marker {side*1000:g} mm. {path}")
    return K, D, side


def measure(marker, params, field=False):
    K, D, side = params
    if field:
        if marker["dictionary"] != "4X4_50" or marker["id"] not in FIELD_SIDES:
            return
        side = FIELD_SIDES[marker["id"]]
    a = side/2
    square = np.array([[-a,a,0],[a,a,0],[a,-a,0],[-a,-a,0]])
    pixels = np.array(marker["corners_px"], dtype=float)
    if np.min(np.linalg.norm(pixels-np.roll(pixels,1,axis=0), axis=1)) < 16:
        return
    ok, r, t = cv.solvePnP(square, pixels, K, D, flags=cv.SOLVEPNP_ITERATIVE)
    if not ok or not t[2,0] > 0:
        return
    projected = cv.projectPoints(square, r, t, K, D)[0].reshape(4,2)
    error = np.sqrt(np.mean(np.sum((projected-pixels)**2, axis=1)))
    if error <= 2:
        marker.update(distance_m=float(np.linalg.norm(t)), xyz_m=t.flatten().tolist(),
                      rotation_vector_rad=r.flatten().tolist(), marker_side_m=side,
                      reprojection_px=float(error))
