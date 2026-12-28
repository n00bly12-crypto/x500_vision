# X500 Camera

A Windows webcam preview that runs YOLO11n object detection and ArUco marker detection on the same 640 × 480 frame. Both launchers use the included ONNX model and run on a CPU.

## Run on Windows

1. Clone the repository or download and extract its ZIP. Keep the `runtime` folder beside the launchers.
2. Install 64-bit Python 3.12 with the Windows `py` launcher. The first launch installs dependencies in a dedicated environment under `%LOCALAPPDATA%\Drone_Object_Aruco\venv` and requires internet access.
3. Double-click [LAPTOP_OBJECT_ARUCO.cmd](LAPTOP_OBJECT_ARUCO.cmd) for the built-in camera or [EXTERNAL_WEBCAM_OBJECT_ARUCO.cmd](EXTERNAL_WEBCAM_OBJECT_ARUCO.cmd) for a USB webcam. Camera selection uses device names.

Blue boxes show YOLO labels and scores at a 0.45 confidence threshold. Green outlines show ArUco IDs and pixel centers. Display [the test marker](TEST_MARKER_ID_7.png) on another screen or print it with its white border. Press **D** to change the marker dictionary and **Q** or **Esc** to quit.

For a setup check without opening a camera, run either launcher with `--check`. [한국어 사용법](사용법.txt)

## ROS 2

The launcher starts the optional publisher when WSL `Ubuntu-22.04` and ROS 2 Humble are available. The preview runs independently of ROS 2. Both topics use `std_msgs/msg/String` with JSON. Results from the same frame share `read_time_ns`, the Windows camera-read timestamp. The messages contain detection metadata and use image pixel coordinates.

| Topic | Result |
|---|---|
| `/camera/objects` | Class IDs, labels, confidence scores and bounding boxes |
| `/camera/aruco` | Dictionary names, marker IDs, centers and corners |

```bash
source /opt/ros/humble/setup.bash
ros2 topic echo /camera/objects --once --full-length
ros2 topic echo /camera/aruco --once --full-length
```

## Model provenance

The included model is a fixed 480 × 640 ONNX export of the standard [Ultralytics YOLO11n](https://docs.ultralytics.com/models/yolo11/) checkpoint. It uses the general COCO classes. The camera package provides a preview and ROS detection messages. See [model source, export and license](MODEL.md).
