"""Windows capture selection, marker detection and optional ROS 2 publisher. No frame storage."""

import json
import queue
import re
import shutil
import subprocess

import threading

from pathlib import Path

import cv2 as cv
import numpy as np
from pygrabber.dshow_graph import FilterGraph

HERE = Path(__file__).resolve().parent
MODES = ["AUTO", "4X4_1000", "5X5_1000", "6X6_1000", "7X7_1000", "ARUCO_ORIGINAL"]
COMMON = ["4X4_50", "5X5_100", "6X6_250", "7X7_50"]


def camera_kind(name):
    name = name.casefold()
    if re.search(r"virtual|obs |manycam|snap camera|ndi video|screen capture|"
                 r"\bir\b|infrared|windows hello|가상|적외선", name):
        return "ignore"
    if re.search(r"ov02c10|integrated|built[ -]?in|internal|front[ -]?facing|"
                 r"intel.*avstream camera|laptop|내장|전면", name):
        return "laptop"
    if re.search(r"brio|logitech|\blogi\b|external|usb (?:2\.0 |3\.0 )?(?:web)?cam|"
                 r"\bc9[0-9]{2}[a-z]*\b|외장", name):
        return "external"
    return "unknown"


def choose(role, names):
    preferred = "ov02c10" if role == "laptop" else "brio"
    same = [i for i, n in enumerate(names) if camera_kind(n) == role]
    choices = [i for i in same if preferred in names[i].casefold()] or same
    if len(choices) == 1:
        return choices[0]
    choices = choices or [i for i, n in enumerate(names) if camera_kind(n) == "unknown"]
    if not choices:
        raise RuntimeError(f"No {role} camera found. Connect or enable it and restart.")
    print(f"Choose the {role} camera by name:")
    for num, i in enumerate(choices, 1):
        print(f"{num}. {names[i]}")
    ans = input("Choice (Enter cancels): ").strip()
    if ans not in [str(i) for i in range(1, len(choices)+1)]:
        raise RuntimeError("Camera selection canceled.")
    return choices[int(ans)-1]


def detectors(mode):
    families = COMMON if mode == "AUTO" else [mode]
    return [(family, cv.aruco.ArucoDetector(cv.aruco.getPredefinedDictionary(
        getattr(cv.aruco, "DICT_" + family)))) for family in families]


def detect(frame, engines):
    gray = cv.cvtColor(frame, cv.COLOR_BGR2GRAY)
    markers = []
    for family, engine in engines:
        boxes, ids, _ = engine.detectMarkers(gray)
        if ids is None:
            continue
        for points, number in zip(boxes, ids.flatten()):
            pts = points.reshape(4, 2)
            center = pts.mean(axis=0)
            if any(np.linalg.norm(center - m["center_px"]) < 3 for m in markers):
                continue
            markers.append(dict(dictionary=family, id=int(number),
                                center_px=center.tolist(), corners_px=pts.tolist()))
    return markers


class Bridge:
    def __init__(self):
        self.state = "offline"
        self.q = queue.Queue(maxsize=1)
        self.proc = None
        self.worker = None
        if not shutil.which("wsl.exe"):
            return
        try:
            self.proc = subprocess.Popen(
                ["wsl.exe", "-d", "Ubuntu-22.04", "--cd", str(HERE), "--", "bash", "-c",
                 "source /opt/ros/humble/setup.bash && exec /usr/bin/python3 -sB ros_bridge.py"],
                stdin=subprocess.PIPE, stdout=subprocess.PIPE, bufsize=-1)
        except OSError as e:
            print("Windows preview only:", e)
            return
        self.state = "starting"
        self.worker = threading.Thread(target=self._send, daemon=True)
        self.worker.start()

    def _send(self):
        try:
            if self.proc.stdout.readline().strip() != b"READY":
                return
            self.state = "online"
            print("ROS 2 ready: /camera/objects + /camera/aruco (std_msgs/msg/String)")
            while True:
                packet = self.q.get()
                if packet is None:
                    return
                self.proc.stdin.write((json.dumps(packet) + "\n").encode("ascii"))
                self.proc.stdin.flush()
        except (OSError, ValueError):
            print("ROS 2 stopped. Continuing Windows preview.")
        finally:
            self.state = "offline"
            self.proc.stdin.close()

    def submit(self, packet):
        if self.state == "online":
            try:
                self.q.get_nowait()
            except queue.Empty:
                pass
            self.q.put_nowait(packet)

    def close(self):
        if self.proc is None:
            return
        self.submit(None)
        try:
            self.proc.wait(timeout=2)
        except subprocess.TimeoutExpired:
            self.proc.terminate()
        self.worker.join(timeout=1)
