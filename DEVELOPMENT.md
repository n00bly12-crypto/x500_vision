# X500 Vision development history

English · [한국어](DEVELOPMENT.ko.md)

[v0.1.0](#vision-010) · [Earlier work](#history) · [Setup and message fields](README.md)

Vision uses its own vMAJOR.MINOR.PATCH sequence. The first numbered build is v0.1.0, based on `16a439b`. Increase the minor number for new features during 0.x and the patch number for compatible fixes. Document breaking changes explicitly. Live versions identify the simulator used for comparison.

<a id="vision-010"></a>
## v0.1.0 — Practice and field profiles

The practice workflow keeps an adjustable marker for desktop tests. A single shared edge length would overstate a 500 mm marker's range by 40% if set to 700 mm. Field mode therefore selects size by ID and skips pose estimation for unknown IDs.

- **Field reference.** The OneDrive X500 Live v0.7.0 `system/field_tags.py` places 500 mm floor IDs 1–4 and 700 mm upright IDs 5 and 6 at heights of 2 m and 4 m. Use the [current Live generator](https://github.com/n00bly12-crypto/x500_live/blob/main/system/field_tags.py) on main. Earlier builds such as `a066402` used upright ID 7. Vision keeps ID 7 for practice only.
- **Physical camera reference.** Vision owns the intrinsic matrix and distortion for each camera profile. The simulator's nominal field of view cannot establish a real calibration. Without a saved profile the preview marks ranges with ~ and assumes 65° horizontal FOV and zero distortion. Calibration and field selection are independent.
- **Verification.** Practice compares ID 7 against a measured range. Field accepts IDs 1–6. The error is positive when the displayed range is too long. A check does not overwrite calibration. Both ROS topics carry the profile and method. [Message fields](README.md#ros-2-humble) include the optional pose and verification values.

![Field preview on synthetic markers](system/docs/results/sample-field.png)

### Algorithms and learning

| Stage | Method | What changes at runtime |
| --- | --- | --- |
| Object recognition | YOLO11n, a supervised deep detector pretrained on labeled COCO images | ONNX Runtime runs fixed weights on CPU. Both detectors share one 640 × 480 frame with aspect ratio preserved. RGB input is scaled to 0–1. Keep scores above 0.45 and apply class-wise non-maximum suppression at IoU 0.70. |
| Marker recognition | OpenCV ArUco decodes square binary patterns against a dictionary | Field mode uses 4X4_50. The average of four detected corners gives the displayed pixel center. |
| Lens calibration | OpenCV fits a pinhole model and distortion from 15 checkerboard views with 9 × 6 inner corners | Reject RMS above 1 px or invalid camera parameters. Save the accepted camera model and practice width locally. |
| Marker pose | Iterative solvePnP fits four corners with a known edge length | Require edges ≥16 px, positive depth and reprojection RMS ≤2 px. Range is the norm of the translation vector. |

Only the object detector uses learned weights. Calibration fits geometry. No online training, reinforcement learning or clustering runs in the preview.

### Reproduce the checks

Run `system/TEST_WITHOUT_CAMERA.cmd` first. Then run the following from PowerShell in the project root. Omit `--samples` to leave the images untouched.

```powershell
& "$env:LOCALAPPDATA/Drone_Object_Aruco/venv/Scripts/python.exe" -B system/test_profiles.py --samples
```

Synthetic checks cover the actual detectors and preview, both size policies, a temporary saved camera model, tilted targets at known coordinates, unsupported IDs, another dictionary and undersized markers. These checks cannot establish real lens accuracy, camera speed or ROS delivery.

**Cross-project check.** For both Live camera views, synthetic corners at 3 m produced ranges within 1 mm of the expected value in Live and Vision for IDs 1–6. Both skipped ID 7 in field mode. Mock ROS publishers preserved the matching frame headers and separate detection arrays. Real webcam accuracy and ROS transport remain unverified.

<a id="history"></a>
## Earlier work

| Commit | Milestone |
| --- | --- |
| `f65661e` · `b8c6131` | Combined object and marker detection, then added a camera-free check. |
| `41d1474` · `c7dad83` | Added calibrated pose, distance checks and the live coordinate panel. |
| `c6e308b` · `16a439b` | Illustrated depth versus range and allowed immediate estimates before calibration. |
