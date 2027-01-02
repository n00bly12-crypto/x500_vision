# X500 Vision

[English](README.md) · 한국어 · [v0.1.0 개발 기록](DEVELOPMENT.ko.md)

X500 Vision은 동일한 640 × 480 처리 영상에서 YOLO11n 객체와 ArUco 마커를 검출합니다. Windows에서 웹캠 입력과 CPU 추론을 처리하고, 자세 계산에 성공한 마커의 거리와 카메라 기준 좌표를 표시합니다. WSL을 통한 ROS 2 Humble 발행은 선택 사항입니다.

**처음 실행하는 순서** · [카메라 없이 테스트](#카메라-없이-테스트하기) → [웹캠 사용](#웹캠-사용하기) · [거리 측정](#거리-측정) · [ROS 2 결과 확인](#ros-2-humble)

> 검출기를 실행하려면 Git으로 저장소를 복제하세요. ZIP에는 안내 문서, 테스트 마커와 샘플 화면이 들어 있습니다.

## 카메라 없이 테스트하기

1. Windows에 `py` 런처가 포함된 64비트 Python 3.12를 설치하고 복제한 프로젝트 폴더를 엽니다.
2. `system/TEST_WITHOUT_CAMERA.cmd`를 더블클릭합니다. 처음 실행할 때는 `%LOCALAPPDATA%\Drone_Object_Aruco\venv`에 패키지를 설치하므로 인터넷 연결이 필요합니다.
3. 콘솔에 `PASS: YOLO11n and test marker ID 7`이 표시되면 성공입니다. 이 테스트는 메모리에서 생성한 마커에 두 검출기를 실행하고 마커 ID가 7인지 확인합니다.

### 샘플 출력

콘솔 테스트는 7번 ID를 확인합니다. 두 예시 모두 [오프라인 테스트](system/test_profiles.py)의 합성 영상을 실제 미리보기 코드로 출력했습니다. 0.0 FPS는 정지 화면을 뜻합니다. 카메라 정확도나 속도 측정 결과가 아닙니다.

![7번 연습 마커 미리보기](system/docs/results/sample-aruco.png)

## 웹캠 사용하기

프로젝트 폴더에서 아래 실행 파일 중 하나를 더블클릭합니다. 프로그램이 Windows 장치 이름으로 카메라를 선택합니다. 후보가 여러 개면 목록에서 선택하세요.

| 실행 파일 | 카메라 |
| --- | --- |
| [LAPTOP_OBJECT_ARUCO.cmd](LAPTOP_OBJECT_ARUCO.cmd) | 노트북 내장 카메라, OV02C10 우선 |
| [EXTERNAL_WEBCAM_OBJECT_ARUCO.cmd](EXTERNAL_WEBCAM_OBJECT_ARUCO.cmd) | USB 웹캠, Logitech BRIO 우선 |

[7번 마커](system/docs/TEST_MARKER_ID_7.png)의 흰 여백이 모두 보이도록 물병 옆에 놓고 카메라로 비춰 보세요. 파란색 상자에는 물체 이름과 신뢰도가 표시됩니다. 초록색 테두리에는 마커 ID와 화면 왼쪽 위를 기준으로 한 중심 좌표가 픽셀 단위로 표시됩니다.

연습 모드에서 **D**로 사전을 바꾸고 **Q** 또는 **Esc**로 종료합니다.

## X500 Live 경기장

PowerShell에서 두 실행 파일 중 하나에 `--field`를 붙입니다. 첫 번째 명령은 미리보기용이고 두 번째는 5번 마커 거리 검증용입니다.

```powershell
.\LAPTOP_OBJECT_ARUCO.cmd --field
.\system\TEST_DISTANCE.cmd --field --marker-id 5
```

OneDrive의 X500 Live v0.7.0에 배치된 `4X4_50` 마커 기준입니다. 좌표는 동쪽, 북쪽 순이며 단위는 m입니다. 시뮬레이터 규격이므로 실제 사용 전 검은 테두리의 바깥 변 길이를 확인하세요.

| ID | 검은 변 | 위치 (E, N) | 중심 높이 |
| --- | --- | --- | --- |
| 1, 2, 3, 4 | 500 mm | (0, 0), (4, 4), (0, 4), (4, 0) | 바닥 |
| 5 | 700 mm | (6, −2) | 2 m |
| 6 | 700 mm | (6, −2) | 4 m |

경기장 모드에서는 사전과 변 길이가 고정되어 **D**와 **+/−**가 작동하지 않습니다. 다른 ID는 거리 없이 표시될 수 있습니다. 위치와 높이는 배치 설명입니다. Vision은 자세 계산에 마커 ID별 변 길이만 사용합니다. 축소 인쇄물이나 휴대폰 화면은 연습 모드를 사용하세요.

![경기장 모드 1, 5, 6번 미리보기](system/docs/results/sample-field.png)

## 거리 측정

기본 연습 모드는 모든 마커에 같은 변 길이를 사용합니다. 두 모드 모두 카메라 보정 여부를 별도로 판단합니다. 미터 단위 좌표는 ArUco 마커에만 표시합니다.

- **ESTIMATED (~)** 수평 화각 65도와 왜곡 0을 가정합니다. 연습 모드에서만 **+/−**로 흰 여백을 뺀 검은 외곽 한 변의 길이를 1 mm씩 조정합니다. 기본값은 60 mm이고 카메라별로 저장됩니다.
- **CALIBRATED** Vision에서 저장한 카메라 행렬과 렌즈 왜곡값을 사용합니다. 경기장 모드는 마커 크기만 바꿉니다. 두 방식 모두 정확도를 보장하지 않으며 비행 제어용으로 검증되지 않았습니다.

### 선택 사항 · 카메라 보정

영상 창에서 **M**을 누르거나 아래 보정 파일을 실행하세요.

1. 평평한 화면에 가로 10칸, 세로 7칸인 **정사각형 체스판**을 흰 여백과 함께 표시합니다. 내부 교차점은 9 × 6개입니다. 화면 회전을 잠그고 [내장 카메라 보정](system/CALIBRATE_LAPTOP.cmd) 또는 [외장 웹캠 보정](system/CALIBRATE_EXTERNAL_WEBCAM.cmd)을 실행합니다.
2. 모든 모서리가 보이게 하고 각 위치에서 잠시 멈추면 서로 다른 화면 15장이 자동으로 촬영됩니다. 중앙과 가장자리로 옮기고 거리와 상하·좌우 기울기를 바꿉니다. **Q**로 취소할 수 있습니다. OpenCV가 실제 검출에 쓰는 640 × 480 영상 기준으로 초점 거리, 광학 중심과 렌즈 왜곡을 추정합니다.
3. 휴대폰에 [7번 마커](system/docs/TEST_MARKER_ID_7.png)를 띄웁니다. 흰 여백을 빼고 검은 정사각형의 한 변을 바깥쪽 끝에서 반대편 끝까지 자로 재서 **mm 단위**로 콘솔에 입력합니다. 이후 화면 확대 비율을 유지합니다. 체스판으로 카메라 특성을 보정하고 마커의 실제 길이로 미터 단위의 기준을 정합니다. 경기장 모드에서 보정을 시작해도 이 입력값은 연습용 너비로 저장됩니다.
4. [TEST_DISTANCE.cmd](system/TEST_DISTANCE.cmd)에서 **L** 또는 **E**를 선택한 뒤 카메라 광학 중심부터 마커 중심까지의 직선거리를 m 단위로 입력합니다. 연습은 AUTO에서 7번을, 경기장은 기본 1번 또는 지정한 1~6번을 확인합니다. 오차(cm) = (표시 거리 − 실측 거리) × 100입니다. 여러 각도와 거리에서 반복하세요. 검증으로 보정값이 변경되지는 않습니다.
5. 평소에는 기본 실행 파일을 사용합니다. 보정값은 카메라 종류, 장치 이름, 입력 해상도별로 `%LOCALAPPDATA%\Drone_Object_Aruco`에 저장됩니다. 이름이 같은 장치는 프로필이 겹칠 수 있습니다. 카메라, 초점, 줌 또는 마커 크기를 바꾸면 다시 보정하세요.

### 픽셀을 미터로 변환하는 원리

정면을 향한 마커의 깊이는 **Z ≈ f × S / w**로 근사합니다. 초점 거리 f가 600 px, 실제 한 변 S가 60 mm(0.060 m), 영상 속 너비 w가 36 px이면 Z는 약 1.00 m입니다. 한 변을 실제의 두 배로 입력하면 거리도 두 배로 계산됩니다. 휴대폰에서 확대하면 마커의 실제 크기가 바뀝니다.

[거리 계산 코드](system/distance.py)는 검은 변을 m로 환산하고 선택한 카메라 모델로 정사각형 네 꼭짓점에 OpenCV 반복형 solvePnP를 적용합니다. 실제 변 길이가 거리의 기준이 됩니다.

| ROS 2 `/camera/aruco → markers[]` 필드 | 의미 |
| --- | --- |
| `xyz_m` | 오른쪽 X, 아래쪽 Y, 광축 전방 Z가 양수이며 단위는 m |
| `distance_m` | 카메라 광학 중심에서 마커 중심까지 직선거리 √(X² + Y² + Z²) |
| `rotation_vector_rad` | 마커 좌표계를 카메라 좌표계로 변환하는 로드리게스 회전 벡터(rad) |
| `marker_side_m`, `reprojection_px` | 설정한 한 변 길이와 추정 모서리를 영상에 다시 투영했을 때의 RMS 오차(px) |

### 미터 단위 좌표 읽기

카메라 중심이 원점입니다. 영상의 오른쪽이 X, 아래쪽이 Y, 렌즈 정면이 Z의 양의 방향입니다. 단위는 모두 m입니다.

![카메라가 수직 아래를 볼 때 깊이 4 m, 수평 거리 1 m, 직선거리 4.12 m](system/docs/marker-distance.ko.svg)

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

별도 시뮬레이터 노드는 경기장 모드의 보정된 거리값을 사용합니다. 4X4_50 사전의 1번 마커까지 거리가 0.5초 동안 1.00 m 이하로 유지되면 경유지 도착을 한 번 기록할 수 있습니다. 새 프레임만 사용하고 누락, 지연, 측정 실패 시 타이머를 초기화합니다. 거리가 1.15 m를 초과한 뒤에만 다시 활성화하면 중복 기록을 줄일 수 있습니다. 마커 바로 위에 정렬하려면 수평 오차도 따로 확인해야 합니다. 위 수치는 검증이 필요한 예시입니다. 현재 X500 Vision은 관측값만 발행하며 비행 명령을 보내지 않습니다.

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
| `/camera/objects` | `objects[]` → `class_id`, `label`, `score`, `xyxy_px` |
| `/camera/aruco` | `markers[]` → `dictionary`, `id`, `center_px`, `corners_px` 및 유효한 경우에만 위 표의 자세 필드 5개 |

두 토픽에서 `camera`와 `read_time_ns`가 같으면 같은 프레임의 결과입니다. `read_time_ns`는 Windows가 프레임을 읽은 시각입니다. 각 검출기는 대상을 찾지 못하면 빈 배열을 보냅니다. ROS 2가 오프라인인 상태에서도 Windows 미리보기를 사용할 수 있습니다.

두 JSON 객체 모두 `width`, `height`, `marker_profile`(practice 또는 field), `range_mode`(estimated 또는 calibrated), 표시 문구 `range_status`를 포함합니다. 추정 시 `assumed_hfov_deg`, 검증 시 `reference_id`와 `reference_m`이 추가됩니다. 거리 누락은 측정 불가를 뜻합니다. 대기열에는 최신 프레임만 남아 구독자가 일부 프레임을 놓칠 수 있습니다.

## 모델과 샘플 이미지

- [YOLO11n](system/yolo11n.onnx)은 COCO 80개 클래스를 신뢰도 기준 0.45로 검출합니다. [모델 출처, 변환 과정 및 라이선스](system/MODEL.md)
- [테스트 마커 7번](system/docs/TEST_MARKER_ID_7.png)은 `4X4_50` 사전을 사용합니다. 기본 **AUTO** 모드에서는 `5X5_100`, `6X6_250`, `7X7_50`도 함께 검사합니다.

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
