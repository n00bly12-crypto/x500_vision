# X500 Vision

English · [한국어](README.ko.md)

X500 Vision runs YOLO11n object detection and ArUco marker detection on the same 640 × 480 webcam frame. Use a laptop camera or USB webcam on Windows. The preview runs on the CPU and can publish detection results to ROS 2 Humble through WSL.

**Start here** · [Test without a camera](#try-it-without-a-camera) → [Use a webcam](#use-a-webcam) · [View ROS 2 results](#ros-2-humble)

> Use a Git checkout to run the detectors. The ZIP includes the guides, test marker and sample preview.

## Try it without a camera

1. Install 64-bit Python 3.12 with the Windows `py` launcher. Open the project folder in your Git checkout.
2. Double-click `TEST_WITHOUT_CAMERA.cmd`. The first run needs internet access to install packages in `%LOCALAPPDATA%\Drone_Object_Aruco\venv`.
3. Look for `PASS: YOLO11n and test marker ID 7` in the console. The test runs both detectors on the included image and checks the marker ID.

### Sample output

The test image contains one marker at pixel (320, 240). The preview below shows the green outline, marker ID and center cross. The test reports its result in the console.

<img src="docs/results/sample-aruco.png" width="420" alt="ArUco marker 7 outlined in green with a yellow cross at pixel 320, 240">

## Use a webcam

Double-click one launcher in the project folder. The app selects the camera by its Windows device name. If several devices match, choose one from the list.

| Launcher | Camera |
| --- | --- |
| [LAPTOP_OBJECT_ARUCO.cmd](LAPTOP_OBJECT_ARUCO.cmd) | Built-in camera, with preference for OV02C10 |
| [EXTERNAL_WEBCAM_OBJECT_ARUCO.cmd](EXTERNAL_WEBCAM_OBJECT_ARUCO.cmd) | USB webcam, with preference for Logitech BRIO |

Show the camera a bottle beside [marker 7](TEST_MARKER_ID_7.png). Keep the white border visible. Blue boxes show object labels and confidence scores. Green outlines show marker IDs and center coordinates in pixels, measured from the top left.

Press **D** to cycle through marker dictionaries. Press **Q** or **Esc** to exit.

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

- [YOLO11n](runtime/yolo11n.onnx) runs with a 0.45 confidence threshold across 80 COCO classes. See [model source, export and license](MODEL.md).
- [Test marker 7](TEST_MARKER_ID_7.png) uses `4X4_50`. The default **AUTO** mode also checks `5X5_100`, `6X6_250` and `7X7_50`.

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
| [TEST_WITHOUT_CAMERA.cmd](TEST_WITHOUT_CAMERA.cmd) | Check the model and marker from the console. |
| [runtime/run.cmd](runtime/run.cmd) | Prepare the Windows environment and start the selected mode. |
| [runtime/object_aruco.py](runtime/object_aruco.py) | Run both detectors and draw the preview. |
| [runtime/markers.py](runtime/markers.py) | Select the camera, detect markers and send results to WSL. |
| [runtime/ros_bridge.py](runtime/ros_bridge.py) | Publish detection results to ROS 2. |

Related projects · [x500_live](https://github.com/n00bly12-crypto/x500_live) · [xytron_vision](https://github.com/n00bly12-crypto/xytron_vision)
