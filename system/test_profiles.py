"""Offline regression checks. --samples also saves real preview output on synthetic frames."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import tempfile
import time

import cv2 as cv
import numpy as np

import distance
from object_aruco import Objects, apply_profile, detectors, preview, process


def scene(tags):
    frame = np.full((480, 640, 3), 255, np.uint8)
    family = cv.aruco.getPredefinedDictionary(cv.aruco.DICT_4X4_50)
    for number, x, y, size in tags:
        tile = cv.aruco.generateImageMarker(family, number, size)
        frame[y:y+size, x:x+size] = tile[:, :, None]
    return frame


def check(folder, samples):
    profile = folder / "synthetic.npz"
    method, params = distance.live_profile(profile, (480, 640, 3))
    assert method == "estimated" and params[2] == .060
    model = Objects()
    cases = [
        ("sample-aruco", [(7, 200, 120, 240)], False),
        ("sample-field", [(1, 55, 190, 100), (5, 365, 275, 140), (6, 365, 65, 140)], True),
    ]
    with ThreadPoolExecutor(1) as pool:
        for name, tags, field in cases:
            mode = "4X4_50" if field else "AUTO"
            frame, pkt = process(scene(tags), "laptop", time.time_ns(), detectors(mode), model, pool)
            apply_profile(pkt, method, params, field)
            actual = {m["id"]: m["marker_side_m"] for m in pkt["markers"]}
            assert actual == ({1: .5, 5: .7, 6: .7} if field else {7: .06})
            assert pkt["assumed_hfov_deg"] == 65
            json.dumps(pkt, allow_nan=False)
            out = preview(frame, pkt, 0, mode, "test")
            assert out.shape == (543, 948, 3)
            if samples:
                path = Path(__file__).resolve().parent / "docs" / "results" / (name + ".png")
                path.parent.mkdir(exist_ok=True, parents=True)
                path.write_bytes(cv.imencode(".png", out)[1].tobytes())

    distance.adjust_width(profile, params, 1)
    assert distance.live_profile(profile, (480, 640))[1][2] == .061
    K = np.array([[600., 0, 320], [0, 600., 240], [0, 0, 1.]])
    np.savez(profile, K=K, D=np.zeros(5), side=.12)
    original = profile.read_bytes()
    for field in (True, False):
        method, params = distance.live_profile(profile, (480, 640), field)
        assert method == "calibrated"
        for number in (range(1, 7) if field else [7]):
            side = (.50 if number <= 4 else .70) if field else .12
            a = side / 2
            points = np.array([[-a,a,0],[a,a,0],[a,-a,0],[-a,-a,0]])
            corners = cv.projectPoints(points, np.array([2.9,.1,.2]), np.array([.3,-.4,3.]), K, params[1])[0]
            marker = dict(dictionary="4X4_50", id=number, corners_px=corners.reshape(4,2).tolist())
            pkt = dict(markers=[marker])
            apply_profile(pkt, method, params, field)
            assert marker["marker_side_m"] == side and "assumed_hfov_deg" not in pkt
            np.testing.assert_allclose(marker["xyz_m"], [.3,-.4,3.], atol=1e-6)
            assert abs(marker["distance_m"] - np.sqrt(9.25)) < 1e-6
    for family, number in [("4X4_50", 7), ("5X5_100", 1), ("4X4_50", 1)]:
        marker = dict(dictionary=family, id=number, corners_px=[[0,0],[10,0],[10,10],[0,10]])
        if number == 7 or family != "4X4_50":
            marker["corners_px"] = corners.reshape(4,2).tolist()
        distance.measure(marker, params, True)
        assert "distance_m" not in marker
    assert profile.read_bytes() == original and profile.with_suffix(".width_mm").read_text() == "61"


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--samples", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as folder:
        check(Path(folder), args.samples)
    print("PASS: practice, field, saved intrinsics, pose, invalid markers and preview")
