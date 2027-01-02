# X500 Vision

[English](README.md) · 한국어

X500 Vision은 640 × 480 웹캠 영상에서 YOLO11n으로 물체를, ArUco로 마커를 동시에 검출합니다. 카메라를 보정하면 마커까지의 직선거리와 X, Y, Z 좌표가 미터 단위로 표시됩니다. Windows에서 노트북 내장 카메라나 USB 웹캠을 선택해 CPU로 실행합니다. WSL을 통해 검출 결과를 ROS 2 Humble로 보낼 수도 있습니다.

**처음 실행하는 순서** · [카메라 없이 테스트](#카메라-없이-테스트하기) → [웹캠 사용](#웹캠-사용하기) · [거리 측정](#거리-측정) · [ROS 2 결과 확인](#ros-2-humble)

> 검출기를 실행하려면 Git으로 저장소를 복제하세요. ZIP에는 안내 문서, 테스트 마커와 샘플 화면이 들어 있습니다.

## 카메라 없이 테스트하기

1. Windows에 `py` 런처가 포함된 64비트 Python 3.12를 설치하고 복제한 프로젝트 폴더를 엽니다.
2. `system/TEST_WITHOUT_CAMERA.cmd`를 더블클릭합니다. 처음 실행할 때는 `%LOCALAPPDATA%\Drone_Object_Aruco\venv`에 패키지를 설치하므로 인터넷 연결이 필요합니다.
3. 콘솔에 `PASS: YOLO11n and test marker ID 7`이 표시되면 성공입니다. 이 테스트는 메모리에서 생성한 마커에 두 검출기를 실행하고 마커 ID가 7인지 확인합니다.

### 샘플 출력

메모리에서 생성한 마커에서 마커 하나가 화면 중심 (320, 240)에 있습니다. 아래 그림에서 초록색 테두리, 마커 ID와 중심 십자선을 확인할 수 있습니다. 테스트 결과는 콘솔에 표시됩니다.

<img src="docs/results/sample-aruco.png" width="420" alt="7번 마커를 감싼 초록색 테두리와 픽셀 좌표 320, 240에 표시된 노란색 십자선">

## 웹캠 사용하기

프로젝트 폴더에서 아래 실행 파일 중 하나를 더블클릭합니다. 프로그램이 Windows 장치 이름으로 카메라를 선택합니다. 후보가 여러 개면 목록에서 선택하세요.

| 실행 파일 | 카메라 |
| --- | --- |
| [LAPTOP_OBJECT_ARUCO.cmd](LAPTOP_OBJECT_ARUCO.cmd) | 노트북 내장 카메라, OV02C10 우선 |
| [EXTERNAL_WEBCAM_OBJECT_ARUCO.cmd](EXTERNAL_WEBCAM_OBJECT_ARUCO.cmd) | USB 웹캠, Logitech BRIO 우선 |

[7번 마커](docs/TEST_MARKER_ID_7.png)의 흰 여백이 모두 보이도록 물병 옆에 놓고 카메라로 비춰 보세요. 파란색 상자에는 물체 이름과 신뢰도가 표시됩니다. 초록색 테두리에는 마커 ID와 화면 왼쪽 위를 기준으로 한 중심 좌표가 픽셀 단위로 표시됩니다.

**D** 키로 마커 사전을 바꿉니다. **Q** 또는 **Esc** 키로 종료합니다.

## 거리 측정

노트북 내장 카메라나 USB 웹캠 한 대로 측정합니다. 한 프로필에서 사용하는 마커는 모두 실제 크기가 같아야 합니다. YOLO 바운딩 박스만으로는 거리를 계산하지 않습니다.

1. 평평한 화면에 가로 10칸, 세로 7칸인 **정사각형 체스판**을 흰 여백과 함께 표시합니다. 내부 교차점은 9 × 6개입니다. 화면 회전을 잠그고 [내장 카메라 보정](system/CALIBRATE_LAPTOP.cmd) 또는 [외장 웹캠 보정](system/CALIBRATE_EXTERNAL_WEBCAM.cmd)을 실행합니다.
2. 모든 모서리가 보이게 하고 **Space**로 선명한 화면 15장을 수집합니다. 중앙과 가장자리로 옮기고 거리와 상하·좌우 기울기를 바꿉니다. **Q**로 취소할 수 있습니다. OpenCV가 실제 검출에 쓰는 640 × 480 영상 기준으로 초점 거리, 광학 중심과 렌즈 왜곡을 추정합니다.
3. 휴대폰에 [7번 마커](docs/TEST_MARKER_ID_7.png)를 띄웁니다. 흰 여백을 빼고 검은 정사각형의 한 변을 바깥쪽 끝에서 반대편 끝까지 자로 재서 **mm 단위**로 콘솔에 입력합니다. 이후 화면 확대 비율을 유지합니다. 체스판으로 카메라 특성을 보정하고 마커의 실제 길이로 미터 단위의 기준을 정합니다.
4. [TEST_DISTANCE.cmd](system/TEST_DISTANCE.cmd)를 실행하고 **L** 또는 **E**를 선택합니다. 렌즈에서 마커 중심까지 줄자로 잰 직선거리를 **m 단위**로 입력합니다. AUTO 모드에서 4X4_50 사전의 7번 마커를 보여 줍니다. 화면의 err는 추정값에서 실측값을 뺀 오차(cm)입니다. 양수이면 실제보다 멀게 추정한 것입니다. 여러 거리와 각도에서 반복합니다.
5. 평소에는 기본 실행 파일을 사용합니다. 보정값은 카메라 종류, 장치 이름, 입력 해상도별로 `%LOCALAPPDATA%\Drone_Object_Aruco`에 저장됩니다. 이름이 같은 장치는 프로필이 겹칠 수 있습니다. 카메라, 초점, 줌 또는 마커 크기를 바꾸면 다시 보정하세요. 보정 전에도 픽셀 좌표는 표시됩니다.

### 픽셀을 미터로 변환하는 원리

정면을 향한 마커의 깊이는 **Z ≈ f × S / w**로 근사합니다. 초점 거리 f가 600 px, 실제 한 변 S가 60 mm(0.060 m), 영상 속 너비 w가 36 px이면 Z는 약 1.00 m입니다. 한 변을 실제의 두 배로 입력하면 거리도 두 배로 계산됩니다. 휴대폰에서 확대하면 마커의 실제 크기가 바뀝니다.

[거리 계산 코드](system/distance.py)는 입력값을 1,000으로 나눠 m로 바꾸고 마커 중심을 기준으로 네 모서리를 (±S/2, ±S/2, 0)에 놓습니다. [OpenCV solvePnP](https://docs.opencv.org/4.x/d5/dae/tutorial_aruco_detection.html)는 카메라 보정값과 영상 속 네 모서리 좌표를 이용해 기울기와 위치를 함께 추정합니다. 이동 벡터는 카메라 기준 마커 중심의 위치입니다.

| ROS 2 `/camera/aruco → markers[]` 필드 | 의미 |
| --- | --- |
| `xyz_m` | 오른쪽 X, 아래쪽 Y, 광축 전방 Z가 양수이며 단위는 m |
| `distance_m` | 카메라 광학 중심에서 마커 중심까지 직선거리 √(X² + Y² + Z²) |
| `rotation_vector_rad` | 마커 좌표계를 카메라 좌표계로 변환하는 로드리게스 회전 벡터(rad) |
| `marker_side_m`, `reprojection_px` | 설정한 한 변 길이와 추정 모서리를 영상에 다시 투영했을 때의 RMS 오차(px) |

### 미터 단위 좌표 읽기

카메라 중심이 원점입니다. 영상의 오른쪽이 X, 아래쪽이 Y, 렌즈 정면이 Z의 양의 방향입니다. 단위는 모두 m입니다.

![카메라가 수직 아래를 볼 때 깊이 4 m, 수평 거리 1 m, 직선거리 4.12 m](docs/marker-distance.ko.svg)

카메라가 평평한 지면을 수직으로 내려다보면 **R**은 수평 거리이고 **Z**는 마커 평면에서 카메라까지의 높이입니다. 마커 ID 옆에는 직선거리 **D**가 표시됩니다.

$$
R = \sqrt{X^2 + Y^2} = \sqrt{0.60^2 + 0.80^2} = 1.00\,\mathrm{m}
$$

$$
D = \sqrt{X^2 + Y^2 + Z^2} = \sqrt{1^2 + 4^2} = \sqrt{17}\,\mathrm{m} \approx 4.12\,\mathrm{m}
$$

(X, Y, Z) = (0.60, 0.80, 4.00) m인 경우 직선거리는 **4.12 m**이고 마커는 카메라 바로 아래 지점에서 **1 m** 떨어져 있습니다. 정렬할 때는 R과 X, Y의 부호를 확인하세요. 카메라가 기울어지면 지면 기준 좌표로 변환한 뒤 수평 거리와 높이를 구합니다.

보정 시 RMS 오차 1 px 이하 등 여러 조건을 검사합니다. 거리 표시 조건은 각 변 16 px 이상, 자세 추정 성공, 양의 깊이, 재투영 RMS 오차 2 px 이하입니다. 이 조건만으로 실제 거리 정확도가 보장되지는 않습니다. 초점 거리 600 px에서 60 mm 마커를 4 m 떨어진 정면에서 보면 약 9 px이므로 거리 표시가 생략됩니다. **거리 필드가 없으면 측정 불가이며 0 m로 처리하면 안 됩니다.**

### 시뮬레이션 동작 조건 예시

별도 시뮬레이터 노드에서 4X4_50 사전의 7번 마커까지 거리가 0.5초 동안 1.00 m 이하로 유지되면 경유지 도착을 한 번 기록할 수 있습니다. 새 프레임만 사용하고 누락, 지연, 측정 실패 시 타이머를 초기화합니다. 거리가 1.15 m를 초과한 뒤에만 다시 활성화하면 중복 기록을 줄일 수 있습니다. 마커 바로 위에 정렬하려면 수평 오차도 따로 확인해야 합니다. 위 수치는 검증이 필요한 예시입니다. 현재 X500 Vision은 관측값만 발행하며 비행 명령을 보내지 않습니다.

오른쪽 목록에 마커별 ID, 직선거리, 카메라 기준 X/Y/Z(m), 중심 픽셀 좌표가 표시됩니다. 7개 이상이면 **N** 키로 다음 6개를 봅니다. 대시는 측정 불가를 뜻합니다.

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

- [YOLO11n](system/yolo11n.onnx)은 COCO 80개 클래스를 신뢰도 기준 0.45로 검출합니다. [모델 출처, 변환 과정 및 라이선스](MODEL.md)
- [테스트 마커 7번](docs/TEST_MARKER_ID_7.png)은 `4X4_50` 사전을 사용합니다. 기본 **AUTO** 모드에서는 `5X5_100`, `6X6_250`, `7X7_50`도 함께 검사합니다.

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
| [system/TEST_WITHOUT_CAMERA.cmd](system/TEST_WITHOUT_CAMERA.cmd) | 콘솔에서 모델과 마커 검출 확인 |
| [system/run.cmd](system/run.cmd) | Windows 실행 환경 준비 및 선택한 모드 시작 |
| [system/object_aruco.py](system/object_aruco.py) | 두 검출기 실행 및 미리보기 표시 |
| [system/markers.py](system/markers.py) | 카메라 선택, 마커 검출 및 WSL로 결과 전송 |
| [system/ros_bridge.py](system/ros_bridge.py) | ROS 2 토픽으로 검출 결과 발행 |

관련 프로젝트 · [x500_live 한국어 README](https://github.com/n00bly12-crypto/x500_live/blob/main/README.ko.md) · [xytron_vision 한국어 README](https://github.com/n00bly12-crypto/xytron_vision/blob/main/README.ko.md)
