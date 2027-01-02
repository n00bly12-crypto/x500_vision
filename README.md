# X500 Vision

English · [한국어](README.ko.md) · [v0.1.0 development log](DEVELOPMENT.md)

X500 Vision runs YOLO11n and ArUco detection on the same 640 × 480 processing frame. Windows handles camera capture and CPU inference. The preview shows range and camera-relative coordinates for valid marker poses. ROS 2 Humble publishing through WSL is optional.

**Start here** · [Test without a camera](#try-it-without-a-camera) → [Use a webcam](#use-a-webcam) · [Measure distance](#measure-distance) · [View ROS 2 results](#ros-2-humble)

> Use a Git checkout to run the detectors. The ZIP includes the guides, test marker and sample preview.

## Try it without a camera

1. Install 64-bit Python 3.12 with the Windows `py` launcher. Open the project folder in your Git checkout.
2. Double-click `system/TEST_WITHOUT_CAMERA.cmd`. The first run needs internet access to install packages in `%LOCALAPPDATA%\Drone_Object_Aruco\venv`.
3. Look for `PASS: YOLO11n and test marker ID 7` in the console. The test runs both detectors on a marker generated in memory and checks the marker ID.

### Sample output

The console test checks ID 7. Both images here use the actual preview renderer on synthetic frames from [the offline tests](system/test_profiles.py). The 0.0 FPS label denotes a still frame. These examples do not measure camera accuracy or speed.

![Practice preview with ID 7](system/docs/results/sample-aruco.png)

## Use a webcam

Double-click one launcher in the project folder. The app selects the camera by its Windows device name. If several devices match, choose one from the list.

| Launcher | Camera |
| --- | --- |
| [LAPTOP_OBJECT_ARUCO.cmd](LAPTOP_OBJECT_ARUCO.cmd) | Built-in camera, with preference for OV02C10 |
| [EXTERNAL_WEBCAM_OBJECT_ARUCO.cmd](EXTERNAL_WEBCAM_OBJECT_ARUCO.cmd) | USB webcam, with preference for Logitech BRIO |

Show the camera a bottle beside [marker 7](system/docs/TEST_MARKER_ID_7.png). Keep the white border visible. Blue boxes show object labels and confidence scores. Green outlines show marker IDs and center coordinates in pixels, measured from the top left.

Press **D** to cycle dictionaries in practice. Press **Q** or **Esc** to exit.

## X500 Live field

Add `--field` to either launcher in PowerShell. Use the first command for viewing or the second to compare ID 5 against a measured distance.

```powershell
.\LAPTOP_OBJECT_ARUCO.cmd --field
.\system\TEST_DISTANCE.cmd --field --marker-id 5
```

The stacked OneDrive X500 Live v0.7.0 field defines the following `4X4_50` targets. Coordinates are east, north in meters. These are simulator dimensions. Verify the black edges on real targets before using this profile.

| ID | Black edge | Location (E, N) | Center height |
| --- | --- | --- | --- |
| 1, 2, 3, 4 | 500 mm | (0, 0), (4, 4), (0, 4), (4, 0) | Floor |
| 5 | 700 mm | (6, −2) | 2 m |
| 6 | 700 mm | (6, −2) | 4 m |

Field mode fixes the dictionary and edge lengths. **D** and **+/−** have no effect. Other IDs may appear without range. The positions and heights describe the scene. Vision uses only the ID and edge length for pose estimation. Use practice for scaled prints or a phone display.

![Field preview with IDs 1, 5 and 6](system/docs/results/sample-field.png)

## Measure distance

The default practice profile uses one edge length for all markers. The camera model is selected independently in both profiles. Only ArUco markers receive metric coordinates.

- **ESTIMATED (~)** assumes 65° horizontal field of view and zero distortion. In practice only, **+/−** adjusts the outer black edge by 1 mm and saves it per camera (default 60 mm). Exclude white margins.
- **CALIBRATED** uses the camera matrix and lens distortion saved by Vision. Field mode replaces only the marker size. Neither mode guarantees accuracy or has been validated for flight control.

### Optional camera calibration

Press **M** in the preview or use a dedicated calibration launcher below.

1. Show a **10 × 7 checkerboard** of square cells (9 × 6 inner corners) with a white margin on a flat screen. Lock screen rotation. Run [laptop calibration](system/CALIBRATE_LAPTOP.cmd) or [USB calibration](system/CALIBRATE_EXTERNAL_WEBCAM.cmd) from your checkout.
2. Hold the board still briefly at each angle. The app automatically captures 15 distinct views. Cover the center and edges, change distance and tilt the board around both axes. Keep every corner visible. **Q** cancels. OpenCV estimates focal lengths, optical center and lens distortion in the same 640 × 480 processing frame used for detection.
3. Display [marker 7](system/docs/TEST_MARKER_ID_7.png) on your phone. Measure one side from the outside of the black border to the opposite outside edge, excluding white margins. Enter **millimeters** at the console. Keep the displayed size fixed. The checkerboard establishes camera geometry. The measured marker provides metric scale. This entry sets the practice width even when calibration starts in field mode.
4. Run [TEST_DISTANCE.cmd](system/TEST_DISTANCE.cmd), choose **L** or **E**, then enter the straight-line distance from the camera optical center to the marker center in meters. Practice checks ID 7 in AUTO. Field mode defaults to ID 1 and accepts IDs 1–6. Error in cm = (displayed range − reference) × 100. Repeat at several angles and distances. Verification does not calibrate the camera.
5. Use either normal launcher. Profiles live under `%LOCALAPPDATA%\Drone_Object_Aruco` by role, device name and capture resolution. Identically named cameras can share a profile. Repeat calibration when changing camera, optics, zoom or marker size.

### From pixels to meters

For a centered, front-facing square, approximate depth is **Z ≈ f × S / w**. With focal length 600 px, side S = 60 mm = 0.060 m and observed width w = 36 px, Z ≈ 1.00 m. Entering twice the true side doubles every estimated distance. Digital enlargement on a phone changes the physical target size.

[The estimator](system/distance.py) converts the black edge to meters and fits the four square corners with OpenCV iterative solvePnP using the selected camera model. The physical edge length sets the scale.

| ROS 2 field under `/camera/aruco → markers[]` | Meaning |
| --- | --- |
| `xyz_m` | X right, Y down, Z forward along the optical axis, in meters |
| `distance_m` | Straight-line range √(X² + Y² + Z²) from the optical center |
| `rotation_vector_rad` | Marker-to-camera Rodrigues rotation vector in radians |
| `marker_side_m`, `reprojection_px` | Assumed side length and RMS pixel discrepancy after projecting the fitted corners back into the image |

### Reading metric coordinates

The camera center is the origin. X points right, Y down in the image and Z forward through the lens. All three are in meters.

![A camera points straight down. Depth is 4 m and horizontal offset is 1 m, giving a 4.12 m range.](system/docs/x500-vision-metric-coordinates.en.svg)

For a camera pointing straight down at level ground, **R** is the horizontal offset and **Z** is the camera height above the marker plane. **D** is the range shown beside the marker ID.

$$
R = \sqrt{X^2 + Y^2} = \sqrt{0.60^2 + 0.80^2} = 1.00\,\mathrm{m}
$$

$$
D = \sqrt{X^2 + Y^2 + Z^2} = \sqrt{1^2 + 4^2} = \sqrt{17}\,\mathrm{m} \approx 4.12\,\mathrm{m}
$$

At (X, Y, Z) = (0.60, 0.80, 4.00) m, the marker is **1 m off center** even though the range is **4.12 m**. For alignment, use R and the signs of X and Y. If the camera tilts, transform the coordinates into the ground frame before interpreting horizontal distance or height.

The calibration fit must pass sanity checks including RMS ≤ 1 px. A pose requires every edge ≥ 16 px, positive depth, a successful fit and reprojection RMS ≤ 2 px. These filters cannot guarantee accuracy in meters. At 600 px focal length, a 60 mm marker at 4 m spans only about 9 px head-on. Expect missing range at that size. **Missing pose fields mean unknown, never zero.**

### Example simulation trigger

A separate simulator subscriber could mark a waypoint reached when fresh, distinct readings for field-profile 4X4_50 ID 1 with a calibrated pose stay at or below 1.00 m for 0.5 s. Reset the timer on missing, stale or invalid data. Fire once and rearm only after range exceeds 1.15 m to avoid repeated events. For alignment above a marker, check lateral offset separately. These illustrative thresholds need testing. X500 Vision publishes observations and sends no flight commands.

The live panel lists each ArUco ID, range, camera X/Y/Z in meters and pixel center. Press **N** for the next six markers. A dash means no valid measurement.

## ROS 2 Humble

With ROS 2 Humble installed in the `Ubuntu-22.04` WSL distribution, the live launcher starts the `/object_aruco_camera` node. When the preview shows **ROS 2: online**, run these commands in Ubuntu.

```bash
source /opt/ros/humble/setup.bash
ros2 topic echo /camera/objects --once --full-length
ros2 topic echo /camera/aruco --once --full-length
```

| Topic | JSON results in `std_msgs/msg/String` |
| --- | --- |
| `/camera/objects` | `objects[]` → `class_id`, `label`, `score`, `xyxy_px` |
| `/camera/aruco` | `markers[]` → `dictionary`, `id`, `center_px`, `corners_px` plus the five pose fields above for valid poses only |

Match messages from the same frame using `camera` and `read_time_ns`, the Windows frame-read timestamp. Each topic sends an empty array when its detector finds nothing. The Windows preview also works offline.

Both JSON objects include `width`, `height`, `marker_profile` (practice or field), `range_mode` (estimated or calibrated) and display text `range_status`. Estimates add `assumed_hfov_deg`. Verification adds `reference_id` and `reference_m`. Missing range means unavailable. The queue retains only the latest pending frame, so subscribers can miss frames.

## Models and sample

- [YOLO11n](system/yolo11n.onnx) runs with a 0.45 confidence threshold across 80 COCO classes. See [model source, export and license](system/MODEL.md).
- [Test marker 7](system/docs/TEST_MARKER_ID_7.png) uses `4X4_50`. The default **AUTO** mode also checks `5X5_100`, `6X6_250` and `7X7_50`.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| Setup stops | Check that `py -3.12 --version` works and that the computer is online. Retry the camera-free test. |
| Camera fails to open | Close other webcam apps and check Windows camera permissions for desktop apps. |
| Marker is missing | Show all four corners and the white border. In practice, press **D** to select the right dictionary. |
| ROS 2 stays offline | Check the distribution name with `wsl -l -v` and verify that Ubuntu can import `rclpy` and `std_msgs.msg`. |

## Project files

| Path | Role |
| --- | --- |
| [system/TEST_WITHOUT_CAMERA.cmd](system/TEST_WITHOUT_CAMERA.cmd) | Check the model and marker from the console. |
| [system/run.cmd](system/run.cmd) | Prepare the Windows environment and start the selected mode. |
| [system/object_aruco.py](system/object_aruco.py) | Run both detectors and draw the preview. |
| [system/markers.py](system/markers.py) | Select the camera, detect markers and send results to WSL. |
| [system/ros_bridge.py](system/ros_bridge.py) | Publish detection results to ROS 2. |

Related projects · [x500_live](https://github.com/n00bly12-crypto/x500_live) · [xytron_vision](https://github.com/n00bly12-crypto/xytron_vision)
