# X500 Vision

[English](README.md) · 한국어

X500 Vision는 640 × 480 웹캠 영상에서 YOLO11n으로 물체를, ArUco로 마커를 동시에 검출합니다. Windows에서 노트북 내장 카메라나 USB 웹캠을 선택해 CPU로 실행합니다. WSL을 통해 검출 결과를 ROS 2 Humble로 보낼 수도 있습니다.

**처음 실행하는 순서** · [카메라 없이 테스트](#카메라-없이-테스트하기) → [웹캠 사용](#웹캠-사용하기) · [ROS 2 결과 확인](#ros-2-humble)

## 카메라 없이 테스트하기

1. Windows에 `py` 런처가 포함된 64비트 Python 3.12를 설치합니다. [프로젝트 ZIP](https://github.com/n00bly12-crypto/x500_vision/archive/refs/heads/main.zip)을 내려받아 압축을 풀거나 Git으로 저장소를 복제합니다.
2. `TEST_WITHOUT_CAMERA.cmd`를 더블클릭합니다. 처음 실행할 때는 `%LOCALAPPDATA%\Drone_Object_Aruco\venv`에 패키지를 설치하므로 인터넷 연결이 필요합니다.
3. 콘솔에 `PASS: YOLO11n and test marker ID 7`이 표시되면 성공입니다. 이 테스트는 샘플 이미지에 두 검출기를 실행하고 마커 ID가 7인지 확인합니다.

### 샘플 출력

샘플 이미지에서 마커 하나가 화면 중심 (320, 240)에 있습니다. 아래 그림에서 초록색 테두리, 마커 ID와 중심 십자선을 확인할 수 있습니다. 테스트 결과는 콘솔에 표시됩니다.

<img src="docs/results/sample-aruco.png" width="420" alt="7번 마커를 감싼 초록색 테두리와 픽셀 좌표 320, 240에 표시된 노란색 십자선">

## 웹캠 사용하기

압축을 푼 폴더에서 아래 실행 파일 중 하나를 더블클릭합니다. 프로그램이 Windows 장치 이름으로 카메라를 선택합니다. 후보가 여러 개면 목록에서 선택하세요.

| 실행 파일 | 카메라 |
| --- | --- |
| [LAPTOP_OBJECT_ARUCO.cmd](LAPTOP_OBJECT_ARUCO.cmd) | 노트북 내장 카메라, OV02C10 우선 |
| [EXTERNAL_WEBCAM_OBJECT_ARUCO.cmd](EXTERNAL_WEBCAM_OBJECT_ARUCO.cmd) | USB 웹캠, Logitech BRIO 우선 |

[7번 마커](TEST_MARKER_ID_7.png)의 흰 여백이 모두 보이도록 물병 옆에 놓고 카메라로 비춰 보세요. 파란색 상자에는 물체 이름과 신뢰도가 표시됩니다. 초록색 테두리에는 마커 ID와 화면 왼쪽 위를 기준으로 한 중심 좌표가 픽셀 단위로 표시됩니다.

**D** 키로 마커 사전을 바꿉니다. **Q** 또는 **Esc** 키로 종료합니다.

## ROS 2 Humble

WSL의 `Ubuntu-22.04` 배포판에 ROS 2 Humble이 설치되어 있으면 웹캠 실행 시 `/object_aruco_camera` 노드가 자동으로 시작됩니다. 화면에 **ROS 2: online**이 표시되면 Ubuntu 터미널에서 다음 명령을 실행합니다.

```bash
source /opt/ros/humble/setup.bash
ros2 topic echo /camera/objects --once --full-length
ros2 topic echo /camera/aruco --once --full-length
```

| 토픽 | `std_msgs/msg/String`에 담긴 JSON 결과 |
| --- | --- |
| `/camera/objects` | 클래스 ID, 물체 이름, 신뢰도, 상자 모서리 좌표 |
| `/camera/aruco` | 사전 이름, 마커 ID, 중심과 네 모서리 좌표 |

두 토픽에서 `camera`와 `read_time_ns`가 같으면 같은 프레임의 결과입니다. `read_time_ns`는 Windows가 프레임을 읽은 시각입니다. 각 검출기는 대상을 찾지 못하면 빈 배열을 보냅니다. ROS 2가 오프라인인 상태에서도 Windows 미리보기를 사용할 수 있습니다.

## 모델과 샘플 이미지

- [YOLO11n](runtime/yolo11n.onnx)은 COCO 80개 클래스를 신뢰도 기준 0.45로 검출합니다. [모델 출처, 변환 과정 및 라이선스](MODEL.md)
- [테스트 마커 7번](TEST_MARKER_ID_7.png)은 `4X4_50` 사전을 사용합니다. 기본 **AUTO** 모드에서는 `5X5_100`, `6X6_250`, `7X7_50`도 함께 검사합니다.

## 문제 해결

| 증상 | 확인할 사항 |
| --- | --- |
| 설치가 중단됨 | `py -3.12 --version`이 실행되는지, 인터넷에 연결되어 있는지 확인하고 카메라 없이 테스트를 다시 실행합니다. |
| 카메라가 열리지 않음 | 카메라를 사용하는 다른 앱을 닫고 Windows에서 데스크톱 앱의 카메라 접근 권한을 확인합니다. |
| 마커가 인식되지 않음 | 네 모서리와 흰 여백을 모두 화면에 넣고 **D** 키로 사전을 선택합니다. |
| ROS 2가 오프라인 상태로 유지됨 | `wsl -l -v`로 배포판 이름을 확인하고 Ubuntu에서 `rclpy`와 `std_msgs.msg`를 불러올 수 있는지 확인합니다. |

## 프로젝트 파일

| 경로 | 역할 |
| --- | --- |
| [TEST_WITHOUT_CAMERA.cmd](TEST_WITHOUT_CAMERA.cmd) | 콘솔에서 모델과 마커 검출 확인 |
| [runtime/run.cmd](runtime/run.cmd) | Windows 실행 환경 준비 및 선택한 모드 시작 |
| [runtime/object_aruco.py](runtime/object_aruco.py) | 두 검출기 실행 및 미리보기 표시 |
| [runtime/markers.py](runtime/markers.py) | 카메라 선택, 마커 검출 및 WSL로 결과 전송 |
| [runtime/ros_bridge.py](runtime/ros_bridge.py) | ROS 2 토픽으로 검출 결과 발행 |

관련 프로젝트 · [x500_live 한국어 README](https://github.com/n00bly12-crypto/x500_live/blob/main/README.ko.md) · [xytron_vision 한국어 README](https://github.com/n00bly12-crypto/xytron_vision/blob/main/README.ko.md)
