# X500 Vision

English · [한국어](README.ko.md)

X500 Vision runs YOLO11n object detection and ArUco marker detection on the same 640 × 480 webcam frame. The live preview immediately estimates ArUco range and X, Y, Z offsets in meters. Use a laptop camera or USB webcam on Windows. The preview runs on the CPU and can publish detection results to ROS 2 Humble through WSL.

**Start here** · [Test without a camera](#try-it-without-a-camera) → [Use a webcam](#use-a-webcam) · [Measure distance](#measure-distance) · [View ROS 2 results](#ros-2-humble)

> Use a Git checkout to run the detectors. The ZIP includes the guides, test marker and sample preview.

## Try it without a camera

1. Install 64-bit Python 3.12 with the Windows `py` launcher. Open the project folder in your Git checkout.
2. Double-click `system/TEST_WITHOUT_CAMERA.cmd`. The first run needs internet access to install packages in `%LOCALAPPDATA%\Drone_Object_Aruco\venv`.
3. Look for `PASS: YOLO11n and test marker ID 7` in the console. The test runs both detectors on a marker generated in memory and checks the marker ID.

### Sample output

The test image contains one marker at pixel (320, 240). The preview below shows the green outline, marker ID and center cross. The test reports its result in the console.

<img src="docs/results/sample-aruco.png" width="420" alt="ArUco marker 7 outlined in green with a yellow cross at pixel 320, 240">

## Use a webcam

Double-click one launcher in the project folder. The app selects the camera by its Windows device name. If several devices match, choose one from the list.

| Launcher | Camera |
| --- | --- |
| [LAPTOP_OBJECT_ARUCO.cmd](LAPTOP_OBJECT_ARUCO.cmd) | Built-in camera, with preference for OV02C10 |
| [EXTERNAL_WEBCAM_OBJECT_ARUCO.cmd](EXTERNAL_WEBCAM_OBJECT_ARUCO.cmd) | USB webcam, with preference for Logitech BRIO |

Show the camera a bottle beside [marker 7](docs/TEST_MARKER_ID_7.png). Keep the white border visible. Blue boxes show object labels and confidence scores. Green outlines show marker IDs and center coordinates in pixels, measured from the top left.

Press **D** to cycle through marker dictionaries. Press **Q** or **Esc** to exit.

## Measure distance

Open either camera launcher to start detection immediately. Use markers of the same physical size. Only ArUco markers receive metric coordinates.

- **ESTIMATED (~)** assumes a 65° horizontal field of view and a 60 mm black square by default. Press **+ / −** in the preview to match the measured outer black edge, excluding white margins. Each step changes the width by 1 mm and saves it for that camera. Use estimates for preview only, never flight control.
- **CALIBRATED** uses a saved calibration automatically when available. ROS 2 messages identify the method in `range_mode`.

### Optional camera calibration

Press **M** in the preview or use a dedicated calibration launcher below.

1. Show a **10 × 7 checkerboard** of square cells (9 × 6 inner corners) with a white margin on a flat screen. Lock screen rotation. Run [laptop calibration](system/CALIBRATE_LAPTOP.cmd) or [USB calibration](system/CALIBRATE_EXTERNAL_WEBCAM.cmd) from your checkout.
2. Hold the board still briefly at each angle. The app automatically captures 15 distinct views. Cover the center and edges, change distance and tilt the board around both axes. Keep every corner visible. **Q** cancels. OpenCV estimates focal lengths, optical center and lens distortion in the same 640 × 480 processing frame used for detection.
3. Display [marker 7](docs/TEST_MARKER_ID_7.png) on your phone. Measure one side from the outside of the black border to the opposite outside edge, excluding white margins. Enter **millimeters** at the console. Keep the displayed size fixed. The checkerboard establishes camera geometry. The measured marker provides metric scale.
4. Run [TEST_DISTANCE.cmd](system/TEST_DISTANCE.cmd), select **L** or **E**, and enter the straight-line distance from the lens to the marker center in **meters**. In AUTO mode, show ID 7 from 4X4_50. The overlay reports estimated minus reference distance in centimeters. A positive error means the estimate is too long. Repeat at several measured distances and angles.
5. Use either normal launcher. Profiles live under `%LOCALAPPDATA%\Drone_Object_Aruco` by role, device name and capture resolution. Identically named cameras can share a profile. Repeat calibration when changing camera, optics, zoom or marker size.

### From pixels to meters

For a centered, front-facing square, approximate depth is **Z ≈ f × S / w**. With focal length 600 px, side S = 60 mm = 0.060 m and observed width w = 36 px, Z ≈ 1.00 m. Entering twice the true side doubles every estimated distance. Digital enlargement on a phone changes the physical target size.

[The estimator](system/distance.py) divides millimeters by 1,000. It places the four corners at (±S/2, ±S/2, 0) around the marker center. [OpenCV solvePnP](https://docs.opencv.org/4.x/d5/dae/tutorial_aruco_detection.html) fits their observed pixel locations using calibrated intrinsics and distortion, accounting for tilt. The resulting translation locates the marker center in the camera frame.

| ROS 2 field under `/camera/aruco → markers[]` | Meaning |
| --- | --- |
| `xyz_m` | X right, Y down, Z forward along the optical axis, in meters |
| `distance_m` | Straight-line range √(X² + Y² + Z²) from the optical center |
| `rotation_vector_rad` | Marker-to-camera Rodrigues rotation vector in radians |
| `marker_side_m`, `reprojection_px` | Assumed side length and RMS pixel discrepancy after projecting the fitted corners back into the image |

### Reading metric coordinates

The camera center is the origin. X points right, Y down in the image and Z forward through the lens. All three are in meters.

![A camera points straight down. Depth is 4 m and horizontal offset is 1 m, giving a 4.12 m range.](docs/marker-distance.svg)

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

A separate simulator subscriber could mark a waypoint reached when fresh, distinct readings for 4X4_50 ID 7 stay at or below 1.00 m for 0.5 s. Reset the timer on missing, stale or invalid data. Fire once and rearm only after range exceeds 1.15 m to avoid repeated events. For alignment above a marker, check lateral offset separately. These illustrative thresholds need testing. X500 Vision publishes observations and sends no flight commands.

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
| `/camera/objects` | Class ID, label, confidence and box corners in pixels |
| `/camera/aruco` | Dictionary, marker ID, center and four corners in pixels |

Match messages from the same frame using `camera` and `read_time_ns`, the Windows frame-read timestamp. Each topic sends an empty array when its detector finds nothing. The Windows preview also works offline.

## Models and sample

- [YOLO11n](system/yolo11n.onnx) runs with a 0.45 confidence threshold across 80 COCO classes. See [model source, export and license](MODEL.md).
- [Test marker 7](docs/TEST_MARKER_ID_7.png) uses `4X4_50`. The default **AUTO** mode also checks `5X5_100`, `6X6_250` and `7X7_50`.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| Setup stops | Check that `py -3.12 --version` works and that the computer is online. Retry the camera-free test. |
| Camera fails to open | Close other webcam apps and check Windows camera permissions for desktop apps. |
| Marker is missing | Show all four corners and the white border. Press **D** to select the right dictionary. |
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
