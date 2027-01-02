"""Camera-specific intrinsics and square marker pose, in camera coordinates."""
import hashlib
import os
from pathlib import Path
import cv2 as cv
import numpy as np

BOARD = (9, 6)
COUNT = 15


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
    status = "Move to edges and tilt in both directions"
    while True:
        view = normalize(frame)
        gray = cv.cvtColor(view, cv.COLOR_BGR2GRAY)
        found, corners = cv.findChessboardCornersSB(gray, BOARD)
        if found:
            cv.drawChessboardCorners(view, BOARD, corners, True)
        for y, msg in [(22, f"{len(samples)}/{COUNT}  Space: capture   Q: cancel"),
                       (460, status if found else "Show the entire checkerboard")]:
            cv.putText(view, msg, (9,y), 0, .55, (0,0,0), 4)
            cv.putText(view, msg, (9,y), 0, .55, (110,255,170), 1, cv.LINE_AA)
        cv.imshow(title, view)
        key = cv.waitKey(15) & 255
        if key in (27,81,113) or cv.getWindowProperty(title, cv.WND_PROP_VISIBLE)<1:
            return
        if key == 32 and found:
            if any(np.mean(np.linalg.norm(corners-s, axis=2)) < 18 for s in samples):
                status = "Too similar - move or tilt the board"
            else:
                samples.append(corners)
                status = "Saved view - change angle or position"
                if len(samples) == COUNT:
                    break
        ok, frame = cap.read()
        if not ok or frame.shape != first.shape:
            raise RuntimeError("Camera stream changed. Restart calibration.")
    rms, K, D = fit(samples)
    cv.destroyWindow(title)
    side = positive("Measured OUTER black marker side on phone in mm: ") / 1000
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp.npz")
    np.savez(tmp, K=K, D=D, side=side)
    tmp.replace(path)
    print(f"Calibration saved. RMS {rms:.3f} px, marker {side*1000:g} mm. {path}")


def measure(marker, params):
    K, D, side = params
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
