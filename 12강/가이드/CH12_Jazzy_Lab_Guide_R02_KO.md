# CH12 훈련생 실습 가이드 R02
## ROS 2 Jazzy에서 커스텀 인터페이스를 읽고 바꾸기

Ubuntu 24.04, ROS 2 Jazzy, Bash 기준입니다. 한 PC의 터미널 A에서 노드를 실행하고 B에서 데이터를 보냅니다. 합성 데이터와 시간 지연으로 동작을 재현합니다. 물리 로봇, Gazebo, 카메라는 사용하지 않습니다.

**먼저 기대 결과를 한 줄로 적으세요.** 예를 들어 “신뢰도 0.60 이상인 물체만 남기되, 같은 장면은 여전히 한 건으로 받는다”입니다. 이 문장에서 바뀔 값은 배열 길이이고 유지할 값은 장면 수입니다. 두 값을 따로 측정해야 수정 이유를 설명할 수 있습니다.

### 내 경로 선택

| 경로 | 출발 기준 | 실행 패키지 | 수업 후 제시할 증거 |
|---|---|---|---|
| 1 기초, 강의 4~13장 | Python 반복문과 함수부터 읽고 싶다 | ch12_basic | 빈 배열과 무수신 구분, 필터 전후 RX 로그, 새 메시지 필드 |
| 2 중급, 14~24장 | 콜백과 조건문을 읽을 수 있다 | ch12_control | 거절 전후 저장값, 진행률 분할 수, 추가 응답 필드 |
| 3 심화, 25~40장 | 직접 정의와 노드를 연동해 봤다 | ch12_warehouse | 조회와 운반 판정표, 생성 파일, 추가 피드백 필드 |

세 경로는 각각 독립적으로 시작할 수 있습니다. 공통 패키지 my_interfaces가 8개 정의를 생성합니다. 강의의 장애물, 계수, 이동 정의 4개에 창고 응용 4개를 더했습니다. CH11과 같은 Node 상속 구조를 사용하며 클라이언트 역할은 ROS 2 CLI가 맡습니다. 기존 CH12에서 정의만 확인하던 서비스와 액션을 이번에는 서버까지 구현했습니다.

### 180분 운영안과 자료 사용법

| 경과 시간 | 활동 | 남길 기록 |
|---|---|---|
| 0~20분 | 1절 환경과 원본 확인 | 4개 패키지와 설치 경로 |
| 20~40분 | 1A 공통 설계 | 8개 정의와 의존성, 수정 예측 |
| 40~65분 | 1B 공통 실험 | 오류 두 건과 복구, 아홉 번째 타입 |
| 65~75분 | 휴식 | 실험 셸 종료 |
| 75~100분 | 2, 3, 4절 중 하나 선택 | 원본 실행과 콜백 추적 |
| 100~120분 | 선택 경로 응용 A | 규칙 수정, 경계값 비교 |
| 120~130분 | 휴식 | 수정 전후 로그 보관 |
| 130~155분 | 선택 경로 응용 B와 5절 | 필드 추가와 재빌드 |
| 155~180분 | 6~7절 검증과 설명 | 생성 파일, AI 주장 판정, 반례 |

**준비물** — ZIP 안의 docs/CH12_Workbook_R02_KO.html을 브라우저로 엽니다. 워크북의 단계별 질문 버튼은 입력한 내용을 바탕으로 AI에게 보낼 문장을 만듭니다. 자동 전송하지 않습니다. docs/CH12_AI_Tutor_R02_KO.md의 첫 지침을 AI 대화에 붙여 넣은 뒤 사용하세요. 워크북은 오프라인에서도 작성할 수 있습니다. 실습을 끝내기 전에 기록을 내려받으세요. HTML을 사용할 수 없다면 docs/CH12_Workbook_R02_KO.md에 직접 작성하세요.

**이전 배포본을 이미 설치했다면** — 원본 코드는 같습니다. 새 ZIP은 다른 폴더에 풀고 README.md와 docs만 열어 보세요. 기존 ch12_ws가 수정되지 않은 상태라면 기존 설치본으로 진행할 수 있습니다. 실험에 필요한 sensor_msgs가 없다면 1B-1에서 설치합니다. 소스가 이미 변경됐다면 작업을 보존한 뒤 원본과 비교하세요.

## 1. 다운로드부터 빌드까지

1. CH12_Jazzy_Lab_WS_R02.zip을 홈 또는 다운로드 폴더에 저장합니다. ZIP 안의 ch12_ws/README.md도 이 가이드와 같습니다.
2. Jazzy와 ROS apt 저장소가 준비된 PC에서 새 터미널을 엽니다. 가상환경을 해제하고 이전 수업의 워크스페이스를 불러오지 않습니다. 같은 이름의 my_interfaces를 다른 실습에서도 쓰므로 특히 주의하세요.
3. 아래 블록을 통째로 실행합니다. 기본은 전부 빌드합니다. 한 단계만 하려면 첫 줄의 all을 1, 2, 3 중 하나로 바꿉니다. 기존 폴더가 있으면 덮어쓰지 않습니다.

```bash
LEVEL=all
(
  set -e
  test -f /opt/ros/jazzy/setup.bash || { echo 'ROS 2 Jazzy 설치를 먼저 확인하세요'; exit 1; }
  file=CH12_Jazzy_Lab_WS.zip
  archive=''
  for folder in "$(xdg-user-dir DOWNLOAD 2>/dev/null || true)" "$HOME/다운로드" "$HOME/Downloads" "$HOME"; do
    if [ -n "$folder" ] && [ -f "$folder/$file" ]; then archive="$folder/$file"; break; fi
  done
  test -f "$archive" || { echo 'ZIP 이름과 저장 경로를 확인하세요'; exit 1; }
  test ! -e "$HOME/ch12_ws" || { echo '기존 폴더는 보존했습니다. 재빌드는 5절을 보세요'; exit 1; }
  sudo apt update
  sudo apt install -y unzip build-essential cmake python3-colcon-common-extensions python3-pytest \
    ros-jazzy-ros-base ros-jazzy-ament-cmake ros-jazzy-rclpy ros-jazzy-geometry-msgs \
    ros-jazzy-sensor-msgs ros-jazzy-std-msgs ros-jazzy-action-msgs ros-jazzy-service-msgs \
    ros-jazzy-rosidl-default-generators ros-jazzy-rosidl-default-runtime \
    ros-jazzy-ros2action ros-jazzy-ros2service ros-jazzy-ros2topic
  unzip -q "$archive" -d "$HOME"
  cd "$HOME/ch12_ws"
  bash tools/check.sh
  bash tools/build.sh "$LEVEL"
)
```

**통과 기준** — check.sh에서 4개씩 세 묶음의 테스트가 OK이고, 빌드는 전체 4개 또는 선택 경로 2개 패키지가 성공해야 합니다. colcon list는 선택과 관계없이 소스 4개를 보여 줍니다. build.sh의 마지막 실행 이름을 확인합니다. 기초는 scene_pub, scene_sub, 중급은 gain_server, move_server, 심화는 warehouse입니다.

### 길었던 설치 명령을 어떻게 읽을까요?

| 실행한 부분 | 역할 | 실패하면 확인할 곳 |
|---|---|---|
| test, for, unzip | 환경과 ZIP 위치를 확인하고 원본 폴더를 보존하며 압축을 풉니다. | 다운로드 이름과 홈 경로 |
| apt install | 도구와 외부 ROS 패키지를 PC에 준비합니다. | 운영체제와 ROS 저장소 |
| tools/check.sh | ROS 없이 계산 규칙과 예외 처리를 검사합니다. | 해당 패키지의 rules.py와 test 폴더 |
| tools/build.sh | colcon list로 발견하고 --packages-up-to로 선택 패키지와 필요한 워크스페이스 의존성을 빌드합니다. | package.xml과 최초 빌드 오류 |
| --symlink-install | 가능한 설치 파일을 소스에 연결합니다. | 인터페이스를 변경하면 여전히 재빌드가 필요합니다. |
| tools/env.sh | 현재 셸에 설치 경로와 실습용 통신 범위를 설정합니다. | source로 실행했는지, 두 창이 같은 도메인인지 확인합니다. |

### 별도 연습용 계산기

압축을 직접 푼 경우에도 ch12_ws 폴더에서 `python3 tools/preview.py`를 실행하면 ROS 설치 없이 세 단계의 판정값을 볼 수 있습니다. Python 3.10 이상을 권장합니다. 규칙을 바꾸기 전과 후에 각각 실행해 어느 출력이 달라졌는지 확인하세요. 이 계산기는 메시지를 전송하지 않으며 인터페이스 확장 여부도 확인하지 않습니다.

### 터미널 A와 B에서 각각 한 번

```bash
source ~/ch12_ws/tools/env.sh
ros2 interface show my_interfaces/msg/ObstacleArray
ros2 interface show my_interfaces/srv/SetGain
ros2 interface show my_interfaces/action/MoveTo
```

env.sh가 현재 위치를 워크스페이스 루트로 옮깁니다. 양쪽의 ROS는 jazzy, DOMAIN은 서로 같아야 합니다. 기본 도메인은 12입니다. 패키지 경로는 현재 폴더 아래 install/my_interfaces를 가리켜야 합니다. 같은 PC에 여러 조가 있다면 양쪽 창에서 같은 조만 동일한 ROS_DOMAIN_ID를 설정한 뒤 다시 불러옵니다.

**파일을 찾는 법** — VS Code로 ~/ch12_ws를 엽니다. src/my_interfaces에서 데이터 모양을 먼저 확인합니다. src/패키지명/setup.py의 console_scripts에서 명령이 연결되는 main을 찾습니다. 이어서 같은 이름의 하위 폴더에서 생성자, 콜백, rules.py 순으로 읽습니다. CLI의 my_interfaces/msg/Obstacle과 정의 파일 안의 Obstacle 표기를 구분하세요.

| 실행 이름 | 읽을 클래스와 함수 | 찾을 설계 결정 |
|---|---|---|
| scene_pub | ScenePublisher.build_message, select | 어떤 물체를 담고 언제 수를 세는가? |
| scene_sub | SceneSubscriber.on_scene, problem | 잘못된 입력이 수신 건수에 포함되는가? |
| gain_server | GainServer.on_request, try_update | 세 계수 중 하나만 틀리면 기존 값이 유지되는가? |
| move_server | MoveServer.check, execute | 수락 전 조건과 수락 후 계산이 어디서 갈리는가? |
| warehouse | Warehouse.find, check, execute | 재고에 있지만 운반할 수 없는 경우를 어디서 판단하는가? |

이후 ROS 출력은 코드에 따른 **예상값**입니다. CLI 버전과 표시 형식에 따라 공백, 소수 자릿수, UUID와 시각은 달라집니다. 명령은 별도 표시가 없으면 한 줄씩 실행하세요.

## 1A. 공통 실습 | my_interfaces를 설계하고 수정하는 법

**목표**는 새 요구사항을 보고 수정할 파일을 스스로 결정하는 것입니다. 이번에는 “센서 ID와 거리 측정 한 건을 함께 저장한다”는 요청을 받았습니다. 처음에는 두 질문만 생각해 보세요.

1. 새 파일이 생기면 그 이름을 어디에 알려야 할까요?
2. 다른 패키지가 만든 타입을 가져오면 누가 그 패키지를 찾아야 할까요?

워크북 ①에서 필드의 역할을 정리하고 ②에 두 질문의 답을 적습니다. 파일 이름은 대소문자와 복수형 s까지 포함해 **CMakeLists.txt**입니다. 실습에서 여는 두 파일은 모두 `src/my_interfaces/` 안에 있습니다. 노드 패키지의 동명 파일과 구분하세요.

### 1A-1. 노드에서 출발해 정의 파일까지 거슬러 올라가기

`scene_pub.py`의 `from my_interfaces.msg import Obstacle, ObstacleArray`를 찾습니다. 원본 폴더에는 ObstacleArray.py가 없습니다. 그러면 이 줄에서 가져오는 클래스는 언제 만들어질까요?

| 순서 | 읽을 대상 | 실제로 결정하는 것 | 확인할 근거 |
|---|---|---|---|
| 1 | msg, srv, action 폴더 | 필드 이름과 타입, 데이터가 오가는 방향 | 정의 파일 원문 |
| 2 | package.xml | 패키지 이름과 빌드 방식, 필요한 도구와 패키지 | 의존성 태그 |
| 3 | CMakeLists.txt | 어떤 파일을 변환하고 외부 타입을 어디서 찾을지 | 생성 목록과 DEPENDENCIES |
| 4 | colcon과 rosidl | 패키지를 순서대로 빌드하고 IDL에서 언어별 코드 생성 | build 안의 IDL, Python 모듈, C++ 헤더 |
| 5 | install과 현재 셸 | 어떤 설치본을 CLI와 Python이 찾을지 | pkg prefix, interface show, import |
| 6 | 발행자와 구독자 | 실제 메시지 내용과 수신 여부 | 같은 stamp의 TX와 RX |

위 순서는 코드를 읽는 순서입니다. 빌드할 때 colcon은 먼저 패키지 정보를 읽어 의존 관계를 파악합니다. CMake의 구성 단계에서 생성 작업을 등록하고, 빌드 과정에서 생성기들이 실행됩니다. `source`는 이미 설치한 위치를 현재 셸에 반영합니다. 소스를 다시 컴파일하지 않습니다.

**왜 분리했을까요?** 기초 구독자가 필요한 것은 검출기의 구현 전체가 아니라 장면의 필드 구조입니다. my_interfaces를 별도로 두면 다른 Python 노드와 C++ 노드도 같은 형식을 사용할 수 있습니다. 반대로 공통 타입의 필드를 바꾸면 그 타입을 쓰는 노드가 함께 영향을 받습니다. 이 수업에서는 8개를 한 패키지에 모았으므로 하나의 정의에 문법 오류가 있어도 다른 경로의 빌드까지 막힐 수 있습니다.

### 1A-2. 8개 파일을 한 번씩 읽기

아래의 가운데 열은 주석을 생략한 실제 필드입니다. 줄바꿈 위치의 `---`는 파일에서 독립된 한 줄입니다. 왼쪽에서 오른쪽으로 읽되 직접 파일을 열어 구분선 수부터 세어 보세요.

| 정의 파일 | 필드와 구획 | 이렇게 나눈 이유 |
|---|---|---|
| `msg/Obstacle.msg` | `geometry_msgs/Point position`<br>`float32 radius`<br>`float32 confidence` | 물체 한 개의 위치, 반지름, 신뢰도가 함께 움직입니다. |
| `msg/ObstacleArray.msg` | `std_msgs/Header header`<br>`Obstacle[] obstacles`<br>`int32 count` | 한 번에 수신한 장면에 공통 시각과 좌표계를 부여합니다. |
| `srv/SetGain.srv` | `float32 kp`<br>`float32 ki`<br>`float32 kd`<br>`---`<br>`bool success`<br>`string message` | 요청 계수와 서버의 승인 여부를 구분합니다. |
| `action/MoveTo.action` | `geometry_msgs/Pose target`<br>`---`<br>`bool success`<br>`---`<br>`float32 progress` | 이동 목표와 최종 성공 여부, 진행 비율을 나눕니다. |
| `msg/Box.msg` | `string box_id`<br>`float32 mass_kg` | 상자 ID로 같은 물건의 질량을 찾습니다. |
| `msg/BoxArray.msg` | `std_msgs/Header header`<br>`Box[<=10] boxes` | 한 시점의 상자 목록에 최대 10개라는 상한을 둡니다. |
| `srv/FindBox.srv` | `string box_id`<br>`---`<br>`bool found` | 상자 ID 하나의 존재 여부만 응답합니다. |
| `action/CarryBox.action` | `string box_id`<br>`geometry_msgs/Pose target`<br>`---`<br>`bool success`<br>`---`<br>`float32 remaining_m` | 운반 대상과 목적지, 최종 성공 여부, 남은 거리를 나눕니다. |

**중첩을 따라가는 예** — `msg.obstacles[1].position.x`를 읽으려면 ObstacleArray의 obstacles 배열에서 두 번째 Obstacle을 고르고, 그 안의 Point에서 x를 읽습니다. 빈 배열에서는 인덱스를 사용하면 안 됩니다. `Obstacle[]`은 같은 패키지의 가변 배열이고 `Box[<=10]`은 0개에서 10개까지 허용합니다. 둘 다 길이가 항상 10인 `Box[10]`과 다릅니다.

**구획을 결정하는 질문** — SetGain의 kp는 누가 먼저 아나요? 요청자가 아는 값이므로 첫 구획에 씁니다. 실제 적용된 계수는 서버가 결정하므로 응답에 둡니다. CarryBox의 remaining_m은 운반 중 여러 번 달라지므로 세 번째 구획입니다. 파일에서 두 번째인 결과를 실행 중 항상 먼저 받는다는 뜻은 아닙니다.

### 1A-3. package.xml을 위에서 아래로 읽기

이 파일은 동료 개발자와 도구에 “이 패키지가 어떤 조건에서 빌드되고 사용되는가”를 알려 줍니다. 아래는 배포본 전체입니다. 처음부터 다시 작성할 필요는 없습니다.

```xml
<?xml version="1.0"?>
<package format="3">
  <name>my_interfaces</name>
  <version>1.0.0</version>
  <description>CH12 ROS 2 Jazzy classroom exercises, synthetic data only.</description>
  <maintainer email="lab@example.org">CH12 Lab</maintainer>
  <license>Apache-2.0</license>
  <buildtool_depend>ament_cmake</buildtool_depend>
  <buildtool_depend>rosidl_default_generators</buildtool_depend>
  <depend>geometry_msgs</depend>
  <depend>std_msgs</depend>
  <depend>action_msgs</depend>
  <depend>service_msgs</depend>
  <exec_depend>rosidl_default_runtime</exec_depend>
  <member_of_group>rosidl_interface_packages</member_of_group>
  <export><build_type>ament_cmake</build_type></export>
</package>
```

| 실제 표기 | 이 줄을 읽는 이유 | 수정 판단 |
|---|---|---|
| package format="3" | 매니페스트 문법의 버전입니다. | ROS 배포판이나 실습 단계 번호와 무관합니다. |
| name, version, description, maintainer, license | 식별자, 버전과 배포 정보를 기록합니다. | name은 CMake의 project와 일치시킵니다. 설명을 고쳐도 필드 구조는 바뀌지 않습니다. |
| buildtool_depend의 ament_cmake | ROS용 CMake 매크로를 제공하는 빌드 도구입니다. | Python 노드만 작성하더라도 이 인터페이스 패키지는 CMake로 빌드합니다. |
| buildtool_depend의 rosidl_default_generators | 정의를 코드로 바꾸는 기본 생성 도구 묶음입니다. | 새 타입마다 같은 줄을 다시 추가하지 않습니다. |
| depend의 geometry_msgs | Point와 Pose를 가져옵니다. | Obstacle의 position, 두 액션의 target에서 필요합니다. |
| depend의 std_msgs | 장면과 상자 목록에 쓰는 Header를 가져옵니다. | Header를 함께 쓰는 파일이 두 개여도 한 번 선언합니다. |
| depend의 service_msgs와 action_msgs | 서비스와 액션에 필요한 표준 통신용 타입을 제공합니다. | 이 패키지에는 두 종류가 모두 있으므로 유지합니다. |
| exec_depend의 rosidl_default_runtime | 생성된 인터페이스를 사용할 때 필요한 런타임 묶음을 선언합니다. | 생성 도구의 역할과 구분합니다. |
| member_of_group | 인터페이스를 설치하는 패키지 그룹에 속함을 알립니다. | Jazzy의 기본 생성 규칙이 이 그룹 가입을 검사합니다. |
| export 안의 build_type | 패키지 빌드 방식을 ament_cmake로 알립니다. | Python 노드 패키지의 ament_python과 대조합니다. |

`<depend>`는 형식 3에서 빌드, 빌드 의존성 내보내기, 실행 의존성을 묶어 선언합니다. 반면 `<exec_depend>`는 실행 의존성만 명시합니다. 예를 들어 `src/ch12_basic/package.xml`에는 `<exec_depend>my_interfaces</exec_depend>`가 있습니다. 구독자가 생성 타입을 사용하기 때문입니다. my_interfaces가 반대로 ch12_basic을 참조하게 하면 순환 의존성이 생길 수 있습니다.

**중요** — XML에 이름을 적어도 운영체제에 패키지가 자동 설치되지는 않습니다. 이미 설치된 PC에서는 선언을 빠뜨려도 우연히 빌드될 수 있습니다. 깨끗한 PC에서도 필요한 패키지를 준비할 수 있게 직접 의존성을 기록합니다.

### 1A-4. CMakeLists.txt를 읽고 등록 위치 찾기

아래는 같은 배포본의 전체 빌드 설정입니다. 따옴표 안의 파일 경로가 총 8개인지 세어 보세요.

```cmake
cmake_minimum_required(VERSION 3.8)
project(my_interfaces)
find_package(ament_cmake REQUIRED)
find_package(rosidl_default_generators REQUIRED)
find_package(geometry_msgs REQUIRED)
find_package(std_msgs REQUIRED)
find_package(service_msgs REQUIRED)
find_package(action_msgs REQUIRED)

# 파일을 추가하면 여기도 등록해야 생성기가 새 타입을 읽는다.
rosidl_generate_interfaces(${PROJECT_NAME}
  "msg/Obstacle.msg"
  "msg/ObstacleArray.msg"
  "srv/SetGain.srv"
  "action/MoveTo.action"
  "msg/Box.msg"
  "msg/BoxArray.msg"
  "srv/FindBox.srv"
  "action/CarryBox.action"
  DEPENDENCIES geometry_msgs std_msgs
)
ament_export_dependencies(rosidl_default_runtime)
ament_package()
```

| 명령 | 이 예제의 동작 | 실수했을 때 확인할 내용 |
|---|---|---|
| cmake_minimum_required(VERSION 3.8) | 이 프로젝트가 요구하는 CMake 최소 버전을 지정합니다. | Python 버전 설정과 구별합니다. |
| project(my_interfaces) | 프로젝트 이름을 정합니다. `${PROJECT_NAME}`은 여기서 정한 이름으로 치환됩니다. | XML의 name과 철자를 대조합니다. |
| find_package(ament_cmake REQUIRED) | ament_package 등 ROS 빌드 매크로를 찾습니다. | Jazzy 환경을 읽었는지 확인합니다. |
| find_package(rosidl_default_generators REQUIRED) | 생성 매크로와 언어별 생성 기능을 사용할 수 있게 합니다. | 도구를 찾지 못하면 파일 목록을 고치기 전에 설치와 셸 경로를 봅니다. |
| find_package(패키지명 REQUIRED) | 설치된 외부 패키지의 CMake 설정을 찾습니다. REQUIRED라서 찾지 못하면 구성 단계가 중단됩니다. | 이름, 설치 여부, 환경 순으로 확인합니다. |
| rosidl_generate_interfaces | 인자로 나열한 파일을 생성 대상으로 등록합니다. 상대 경로 기준은 이 CMakeLists.txt가 있는 폴더입니다. | 디렉터리에 저장만 한 파일은 이 목록에 자동 등록되지 않습니다. |
| DEPENDENCIES geometry_msgs std_msgs | 사용자 필드에서 직접 참조한 외부 정의를 생성 단계에 전달합니다. | 새 외부 타입은 앞에서 먼저 찾고 이 목록에도 추가합니다. |
| ament_export_dependencies(rosidl_default_runtime) | 후속 패키지가 이 패키지를 찾을 때 런타임 의존성 정보도 전달합니다. | XML의 실행 의존성 선언과 짝을 이룹니다. |
| ament_package() | 매니페스트를 설치하고 패키지 검색과 후속 사용에 필요한 정보를 정리합니다. | 한 번만 호출하며 생성 등록을 이보다 앞에 둡니다. |

**왜 네 패키지를 찾고 두 개만 DEPENDENCIES에 적을까요?** 직접 쓴 `geometry_msgs/Point`, `geometry_msgs/Pose`, `std_msgs/Header`는 사용자가 선택한 필드입니다. Jazzy의 생성 매크로는 서비스와 액션을 처리할 때 필요한 service_msgs와 action_msgs도 내부에서 찾아 의존성으로 더합니다. 배포본은 두 패키지를 앞에서도 명시적으로 찾습니다. 이미 등록한 로컬 타입인 Box, Obstacle이나 기본형 float32를 별도 패키지로 찾지 않습니다.

### 1A-5. 무엇을 바꾸면 어느 파일을 고쳐야 할까요?

먼저 오른쪽 두 열을 가리고 답한 뒤 확인하세요. 이 표는 현재 배포본을 출발점으로 합니다.

| 요구사항 | package.xml | CMakeLists.txt | 나머지 작업 |
|---|---|---|---|
| 신뢰도 기준을 0.60으로 변경 | 유지 | 유지 | rules.py와 테스트 변경, 노드 재시작 |
| 기존 ObstacleArray에 string source 추가 | 유지 | 유지 | 기존 정의와 사용 코드 수정, 재빌드 |
| 새 msg/Alert.msg에 bool active만 정의 | 유지 | 경로 한 줄 추가 | 정의 파일 생성, 재빌드 |
| 기존 Box에 geometry_msgs/Point 추가 | 이미 선언됨 | 이미 검색 및 등록됨 | 필드와 사용 코드 수정, 재빌드 |
| 기존 Box에 처음 쓰는 sensor_msgs/Range 추가 | sensor_msgs 선언 | 검색과 DEPENDENCIES 추가 | 파일 경로는 기존 그대로 유지 |
| 새 RangeSample.msg에서 sensor_msgs/Range 첫 사용 | sensor_msgs 선언 | 검색, 파일 경로, DEPENDENCIES 모두 추가 | 다음 실험에서 직접 수행 |

기존 필드 추가를 위한 수정과 새로운 외부 타입 도입을 구분하면 불필요한 설정 변경을 줄일 수 있습니다. 새 .srv와 .action도 지금처럼 관련 의존성이 갖춰진 패키지에서는 해당 폴더에 파일을 만들고 생성 목록에 상대 경로를 추가합니다.

## 1B. 공통 실험 | 등록하지 않은 아홉 번째 메시지

### 1B-1. 실험 공간 만들기

**목표** — 거리 센서의 측정 한 건과 장비 관리용 ID를 한 메시지로 기록합니다. Range에는 이미 Header와 거리, 최소·최대 거리 등의 필드가 있습니다. 좌표계 이름과 별도로 장비를 식별하려고 sensor_id를 둡니다. 장비 ID가 필요 없다면 표준 Range만 재사용하는 설계도 가능합니다.

이번 실험은 원본의 8개를 보존하려고 **별도 워크스페이스**에서 진행합니다. A, B의 노드는 종료합니다. 학생용 env.sh를 적용하지 않은 새 터미널 C를 열고 아래 블록을 한 번만 실행합니다. 원래 실습과 같은 이름의 패키지를 사용하므로 셸을 분리해야 합니다.

```bash
source /opt/ros/jazzy/setup.bash
export LAB=$(mktemp -d "$HOME/ch12-design-XXXXXX")
mkdir -p "$LAB/src" &&
cp -r "$HOME/ch12_ws/src/my_interfaces" "$LAB/src/" &&
cd "$LAB" &&
printf '실험 폴더 = %s\n' "$LAB"
ros2 pkg prefix sensor_msgs
```

출력 경로를 워크북에 기록합니다. mktemp는 새 폴더를 만들고 cp는 설정과 정의의 복사본을 만듭니다. 마지막 명령은 Range를 공급하는 패키지의 설치 위치를 확인합니다. 패키지를 찾지 못하면 `sudo apt install ros-jazzy-sensor-msgs` 후 Jazzy 환경을 다시 읽습니다. 이미 설치된 경우에는 설치 단계를 건너뜁니다.

편집기에서 출력된 실험 폴더를 엽니다. 터미널 C는 이 폴더의 루트에 그대로 둡니다. C를 닫았다면 새 터미널에서 Jazzy를 읽고 기록해 둔 절대 경로로 cd한 뒤 `export LAB="$PWD"`를 실행하세요.

### 1B-2. 실패 실험 1 — 파일은 있는데 타입이 보이지 않습니다

편집기에서 **복사본**에 `src/my_interfaces/msg/RangeSample.msg`를 새로 만듭니다. 아래 두 줄을 직접 입력하세요. 처음에는 거리만 실수로 담아 외부 의존성 문제를 실험에서 분리합니다. 아직 CMakeLists.txt와 package.xml은 건드리지 마세요.

```text
string sensor_id
float32 range_m
```

**실행 전 예측** — 기존 8개 빌드 성공 여부와 새 타입 조회 성공 여부를 각각 기록하세요. 아래의 괄호는 명령을 임시 셸에서 실행해 실험용 설치 경로가 다음 빌드에 섞이지 않도록 합니다.

```bash
colcon build --packages-select my_interfaces
(
  source install/local_setup.bash
  ros2 pkg prefix my_interfaces
  ros2 interface show my_interfaces/msg/ObstacleArray
  ros2 interface show my_interfaces/msg/RangeSample
)
```

**예상 관찰** — 원본이 정상이고 새 폴더를 썼다면 기존 타입은 보이지만 RangeSample은 조회되지 않습니다. 마지막 줄의 실패가 이번 실험의 관찰 대상입니다. 먼저 prefix가 기록한 LAB 아래인지 확인합니다. 기존 타입까지 보이지 않으면 환경이나 빌드 실패를 먼저 해결합니다.

### 1B-3. 실패 실험 2 — 저장한 파일과 등록한 이름이 다릅니다

CMakeLists.txt에서 `"action/CarryBox.action"` 다음 줄과 DEPENDENCIES 사이에 일부러 `"msg/RangeSamples.msg"`를 씁니다. 실제 파일은 단수형입니다. 다시 빌드합니다.

```bash
colcon build --packages-select my_interfaces
```

앞 실험에서는 등록을 생략했지만 이번에는 없는 파일을 명시했습니다. Jazzy의 매크로가 파일 존재 여부를 확인하므로 구성 실패가 예상됩니다. 실제로 출력된 첫 오류를 워크북 ③에 붙이고, 마지막 요약 줄만 읽었을 때 어떤 정보가 사라지는지 적으세요. 이전 설치 결과가 남을 수 있으므로 실패 직후 보이는 타입을 이번 빌드의 결과로 인정하지 않습니다.

**복구** — 등록한 경로에서 여분의 s를 지워 아래처럼 만듭니다. 기존 파일 8개는 유지합니다.

```cmake
  "action/CarryBox.action"
  "msg/RangeSample.msg"
  DEPENDENCIES geometry_msgs std_msgs
)
```

```bash
colcon build --packages-select my_interfaces --cmake-force-configure &&
(
  source install/local_setup.bash
  ros2 interface show my_interfaces/msg/RangeSample
)
```

이제 sensor_id와 range_m이 보여야 합니다. 새 파일을 등록했지만 새 외부 패키지를 사용하지 않았기 때문에 XML은 바꾸지 않았습니다. `--cmake-force-configure`는 CMake 구성을 다시 진행하도록 요청합니다.

### 1B-4. 요구 변경 — 거리값에 측정 범위와 시각도 포함합니다

센서가 측정한 1.25 m가 유효한 범위 안인지 확인하려면 범위 정보도 필요합니다. 센서의 측정 시각과 좌표계도 함께 보관해야 합니다. 기존 표준 Range 구조를 중첩해 이 조건을 표현합니다.

**수정 ① · 정의** — 기존 RangeSample.msg의 두 번째 줄을 교체합니다. range_m과 reading.range를 동시에 두면 어느 값을 기준으로 삼을지 모호해집니다.

```text
string sensor_id
sensor_msgs/Range reading
```

**수정 ② · package.xml** — `<depend>std_msgs</depend>` 바로 아래에 다음 한 줄을 추가합니다. 같은 이름의 태그가 이미 있다면 중복해서 넣지 않습니다.

```xml
<depend>sensor_msgs</depend>
```

실습 PC에 설치되어 있다는 사실과 이 패키지가 직접 사용한다는 선언은 별개의 정보입니다. XML에는 ROS 패키지 이름 sensor_msgs를 씁니다. apt 설치 이름 ros-jazzy-sensor-msgs를 넣지 않습니다.

**수정 ③ · CMakeLists.txt 검색** — `find_package(std_msgs REQUIRED)` 바로 다음 줄에 추가합니다. 생성 매크로를 호출하기 전에 있어야 합니다.

```cmake
find_package(sensor_msgs REQUIRED)
```

**수정 ④ · 생성기에 전달** — 방금 등록한 파일 경로는 유지하고 기존 DEPENDENCIES 한 줄을 다음 줄로 교체합니다. 기존 두 패키지를 빼면 다른 8개 파일에도 영향을 줍니다.

```cmake
  DEPENDENCIES geometry_msgs std_msgs sensor_msgs
```

**스스로 설명하기** — XML에는 누가 필요한지를 기록하고, find_package로 그 위치를 찾고, DEPENDENCIES로 생성기에 필요한 외부 정의를 전달했습니다. 파일을 추가한 시점과 외부 타입을 도입한 시점에 각각 바꾼 줄을 따로 표시하세요.

### 1B-5. 실제 변경점과 생성 결과 확인

아래 두 diff 명령은 원본과 실험본의 차이를 표시합니다. `+` 줄은 실험본에서 추가한 내용입니다. diff의 종료 코드 1은 차이를 찾았다는 뜻입니다.

```bash
diff -u ~/ch12_ws/src/my_interfaces/package.xml src/my_interfaces/package.xml
diff -u ~/ch12_ws/src/my_interfaces/CMakeLists.txt src/my_interfaces/CMakeLists.txt
```

이제 빌드하고 같은 설치본에서 CLI와 Python을 차례로 확인합니다.

```bash
colcon build --packages-select my_interfaces --cmake-force-configure &&
(
  set -e
  source install/local_setup.bash
  ros2 pkg prefix my_interfaces
  ros2 interface show my_interfaces/msg/RangeSample
  python3 - <<'PY'
from my_interfaces.msg import RangeSample

sample = RangeSample()
sample.sensor_id = 'front'
sample.reading.min_range = 0.20
sample.reading.max_range = 4.00
sample.reading.range = 1.25
r = sample.reading
print(sample.sensor_id, r.range, r.min_range <= r.range <= r.max_range)
PY
  find build/my_interfaces \( -name 'RangeSample.idl' -o -name '_range_sample.py' -o -name 'range_sample.hpp' \)
)
```

- prefix는 지금 보고 있는 설치본의 위치를 확인합니다.
- show에서는 reading 아래에 Range의 하위 필드가 있는지 확인합니다.
- Python 예상 출력은 `front 1.25 True`입니다. 1.25를 4.50으로 바꾸면 `front 4.5 False`를 예상합니다. 비교식이 판정했으며 float32 자체가 물리 범위를 검사한 것은 아닙니다.
- find는 중간 IDL과 Python, C++ 생성 파일을 찾습니다. 이 단계만으로 C++ 노드 실행이나 실제 송수신까지 확인한 것은 아닙니다.

**추가 진단** — 생성기의 DEPENDENCIES에 이름이 있는 상태에서 find_package 한 줄만 주석 처리하면 어떤 일이 생길까요? 다른 경로로 이미 검색된 경우 결과가 달라질 수 있습니다. 실패를 단정하지 말고 실제 로그와 변경 전후를 비교하세요. 주석을 복구하고 같은 빌드가 통과한 뒤 종료합니다.

**원래 수업으로 돌아가기** — 터미널 C를 닫습니다. 새 A와 B에서 각각 `source ~/ch12_ws/tools/env.sh`를 실행합니다. prefix가 원래 ch12_ws 아래이면 다음 경로로 진행합니다. 복사본은 제출 근거로 남겨 두며 원래 패키지의 정의 수는 8개입니다. 실험본을 원본의 src 안에 복사하면 같은 이름의 패키지가 중복됩니다.

## 2. 기초 패키지 — 물체 세 개를 장면 한 건에 담기

**기대 결과** — 물체가 3개든 0개든 장면 한 건을 정상적으로 받으면 콜백은 한 번입니다. 잘못된 count는 전송 전에 거절합니다.

### 2.1 먼저 원본 결과를 확인합니다

터미널 A에서 구독자를 켜고 Ready를 기다립니다.

```bash
ros2 run ch12_basic scene_sub
```

터미널 B에서 첫 실행이 끝날 때마다 A의 출력을 보고 다음 줄을 실행합니다.

```bash
ros2 run ch12_basic scene_pub MULTI
ros2 run ch12_basic scene_pub EMPTY
ros2 run ch12_basic scene_pub BAD_COUNT
echo "exit=$?"
```

| 입력 | B에서 기대하는 값 | A에서 확인할 값 |
|---|---|---|
| MULTI | TX 1~3, count=3 | 모두 받으면 RX 1~3, 각 length=3, 신뢰도 0.90, 0.60, 0.30 |
| EMPTY | TX 1~3, count=0 | 같은 A를 유지하고 전부 받으면 RX 4~6, 각 length=0 |
| BAD_COUNT | REJECT COUNT sent=0, 종료 코드 2 | 새 RX가 생기지 않음 |

B의 발행 횟수와 A의 실제 수신 횟수를 따로 적습니다. 같은 stamp를 찾아 한 쌍으로 표시하세요. 합성 장면을 세 번 보냈으므로 서로 다른 물체 아홉 개를 발견했다는 뜻은 아닙니다. CLI가 종료 코드를 별도로 출력할 수 있습니다. A에서 Ctrl+C로 구독자를 끝냅니다. 다른 구독자가 없는 상태에서 B의 MULTI를 다시 실행하면 약 12초 후 NO_SUBSCRIBER가 예상됩니다.

### 2.2 왜 이 코드를 읽는가

src/ch12_basic/ch12_basic에서 rules.py의 SCENE과 select를 찾습니다. scene_pub.py는 호출 때마다 ObstacleArray를 새로 만들고 반복문 안에서 Obstacle을 하나씩 만듭니다. 첫 번째 객체를 반복 재사용하면 좌표를 바꿨을 때 이전 원소까지 달라질 수 있습니다. count는 담은 뒤 계산합니다. scene_sub.py에서 received를 증가시키는 위치가 물체 반복문 바깥인지 확인하세요.

**수정 전에** 5.1에서 원본을 검사하고 보관한 뒤 워크북에 예측을 쓰세요.

### 2.3 응용 A — 낮은 신뢰도만 걸러내기

- **원하는 변화**는 세 번째 물체만 사라지고 장면마다 count와 length가 모두 2가 되는 것입니다. TX 시도는 여전히 3회입니다.
- **바꿀 곳**은 rules.py의 MIN_CONFIDENCE입니다. 0.0을 0.60으로 조정합니다. 비교 연산자는 경계값 0.60을 포함해야 합니다. 합성 데이터 자체를 지우면 규칙의 효과를 증명할 수 없습니다.
- **검증**은 5절의 재시작 뒤 MULTI와 EMPTY를 각각 실행합니다. x는 1.00, 2.00만 남아야 합니다. test/test_rules_ch12_basic.py의 test_multi에서 기대 목록도 실제 요구에 맞게 수정합니다. BAD_COUNT는 계속 거절해야 합니다.
- **실패 해석**은 length=1이면 경계 비교, count=3이면 원본을 세는 위치를 의심합니다.

### 2.4 응용 B — 어느 센서가 보냈는지 표시하기

한 장면에 속한 모든 물체는 같은 센서가 검출했습니다. 구독 로그 한 줄에 source=front가 한 번만 보이게 하세요.

1. src/my_interfaces/msg/ObstacleArray.msg 끝에 `string source`를 추가합니다. 물체마다 반복 저장할 필요가 없기 때문입니다. frame_id는 좌표계를 뜻하므로 그대로 둡니다.
2. scene_pub.py의 build_message에서 header를 채운 다음 `msg.source = 'front'`를 대입합니다.
3. scene_sub.py의 on_scene에서 RX를 찍는 f 문자열에 `source={msg.source}`를 추가합니다.
4. 5절에서 재빌드하고 양쪽 노드를 재시작합니다. interface show에 source가 나오고 EMPTY를 보내도 front가 남는지 확인합니다. 6절에서 Python 타입에도 source가 생겼는지 확인하세요.

## 3. 중급 패키지 — 설정 거절과 목표 거절 구분하기

### 3.1 서비스가 이전 값을 보존하는지 확인합니다

**가정** — 계수는 각각 0~5의 유한한 수여야 합니다. 세 개가 모두 유효해야 한 번에 교체합니다. 실제 PID나 모터에 연결하지 않습니다.

터미널 A에서 실행합니다.

```bash
ros2 run ch12_control gain_server
```

B에서 순서대로 요청합니다. 두 요청 사이에 서버를 재시작하지 마세요.

```bash
ros2 service call /ch12/set_gain my_interfaces/srv/SetGain '{kp: 2.0, ki: 1.0, kd: 0.0}'
ros2 service call /ch12/set_gain my_interfaces/srv/SetGain '{kp: 4.0, ki: 1.0, kd: -1.0}'
```

첫 응답은 success=True, active=2.00,1.00,0.00입니다. 두 번째는 success=False인데 active는 같습니다. kd가 잘못돼도 kp만 먼저 4로 저장한다면 요구조건을 어긴 것입니다. gain_server.py의 on_request에서 rules.py의 try_update로 이동해 반환하는 튜플을 확인합니다. 서버를 재시작하면 초기값 (1, 0, 0)으로 돌아갑니다. A를 Ctrl+C로 종료합니다.

### 3.2 액션의 중간값과 마지막 결과를 확인합니다

A에서 다음 서버를 시작합니다.

```bash
ros2 run ch12_control move_server
```

B에서 정상 목표가 끝난 뒤 거절 목표를 보냅니다.

```bash
ros2 action send_goal /ch12/move_to my_interfaces/action/MoveTo '{target: {position: {x: 4.0}, orientation: {w: 1.0}}}' --feedback
ros2 action send_goal /ch12/move_to my_interfaces/action/MoveTo '{target: {position: {x: 0.0}, orientation: {w: 1.0}}}' --feedback
```

원점에서 양의 x축으로 5 m 이내의 위치만 받습니다. y와 z는 0이고 자세는 계산하지 않습니다. 정상 목표에서는 서버가 progress를 0.250, 0.500, 0.750, 1.000으로 보내며 A의 x는 1, 2, 3, 4 m가 됩니다. B에서 실제 받은 피드백과 SUCCEEDED, success=True를 따로 기록합니다. 두 번째 목표는 수락 전에 거절되어 실행 결과가 없습니다. A를 종료합니다.

move_server.py에서 check는 실행에 들어갈지 결정합니다. execute는 요청 좌표를 읽고 중간값을 발행합니다. handle.succeed()는 목표의 종료 상태를 정하고 return result는 결과 데이터를 전달합니다. SetGain의 저장값은 이 이동 모형에 연결하지 않았습니다.

**수정 전에** 5.1에서 2번 경로를 검사하고 보관한 뒤 예상값을 쓰세요.

### 3.3 응용 A — 목적지를 유지하고 구간만 늘리기

**기대 결과**는 4 m 목표의 첫 x가 1 m에서 0.5 m로 줄고 마지막은 4 m로 유지되는 것입니다. rules.py에서 STEPS를 8로 변경합니다. progress_values의 분모와 반복 횟수가 같은 설정을 쓰는지 읽으세요. test_progress에서 기대값을 0.125 간격의 8개 값으로 바꿉니다. 0.5초 대기 간격을 그대로 두면 대기 합도 2초에서 4초로 늘어납니다. 실제 실행 시간은 따로 재세요.

### 3.4 응용 B — 문자열을 해석하지 않고 현재 kp 읽기

1. SetGain.srv의 구분선 아래 맨 끝에 `float32 applied_kp`를 추가합니다. 서버가 결정한 값이므로 응답 구획에 둡니다.
2. GainServer.on_request에서 try_update의 결과를 대입한 뒤 `response.applied_kp = self.gains[0]`를 넣습니다.
3. 재빌드 후 3.1의 요청 두 건을 같은 순서로 실행합니다. 기대값은 각각 2.0과 2.0입니다. 두 번째에 4.0이 나오면 거절한 요청값을 그대로 복사했는지 확인합니다.

## 4. 심화 패키지 — 조회 가능한 상자가 운반도 가능할까요?

**요구사항** — A01은 2 kg, B02는 7 kg입니다. 합성 운반 모형의 한도는 5 kg입니다. X99는 목록에 없습니다. 상자 ID를 기준으로 목록, 조회, 운반 세 경로를 연결합니다. 실제 장비의 허용 하중과 무관합니다.

A에서 서버를 실행합니다.

```bash
ros2 run ch12_warehouse warehouse
```

B에서 아래 명령을 실행합니다. 마지막 함수는 같은 터미널에서 ID만 바꿔 동일한 목표를 보내기 위한 Bash 함수입니다.

```bash
ros2 topic echo /ch12/boxes --once
for id in A01 B02 X99; do
  echo "lookup $id"
  ros2 service call /ch12/find_box my_interfaces/srv/FindBox "{box_id: '$id'}"
done
carry_ch12_box() {
  ros2 action send_goal /ch12/carry_box my_interfaces/action/CarryBox \
    "{box_id: '$1', target: {position: {x: 4.0}, orientation: {w: 1.0}}}" --feedback
}
carry_ch12_box A01
carry_ch12_box B02
carry_ch12_box X99
```

| 상자 | found | 원본 운반 결과 | 이유를 찾을 코드 |
|---|---|---|---|
| A01 | True | remaining_m은 3, 2, 1, 0 이후 성공 | execute와 remaining |
| B02 | True | 거절, A의 OVERWEIGHT | rejection의 질량 검사 |
| X99 | False | 거절, A의 UNKNOWN | rejection의 ID 검사 |

warehouse.py에서 세 메서드 publish_stock, find, check가 모두 self.stock을 읽는 이유를 설명하세요. 조회 결과를 운반 허가로 해석하면 B02가 잘못 통과합니다. 한 번 운반해도 재고는 차감하지 않습니다. 운반 중 대기는 단일 실행기를 점유하므로 타이머와 조회가 지연될 수 있습니다. 취소나 병렬 목표는 이 모형의 범위 밖입니다. 한 목표씩 실행하세요.

**수정 전에** A를 종료하고 5.1에서 3번 경로를 검사한 뒤 원본을 보관하세요.

### 4.1 응용 A — 재고는 그대로 두고 운반 정책만 변경합니다

B02의 found=True를 유지하면서 모형의 운반을 허용합니다. rules.py에서 CAPACITY_KG를 7.0으로 바꿉니다. 경계값을 포함해야 하므로 초과할 때만 거절합니다. test_gate에서 B02의 거절 사유를 빈 문자열로 바꾸고, 7.1 kg의 가상 재고를 인자로 넣어 OVERWEIGHT가 유지되는지 시험합니다. 서버를 재시작한 뒤 세 목표를 다시 보냅니다. X99는 여전히 거절해야 합니다.

### 4.2 응용 B — 남은 거리와 완료 비율을 동시에 알립니다

1. CarryBox.action의 **두 번째 구분선 아래**에 `float32 progress`를 추가합니다. 기존 remaining_m은 보존하세요.
2. execute에서 남은 거리 값을 넣은 뒤 전체 거리 D를 goal.target.position.x에서 읽습니다. 진행률은 `1.0 - metres / D`로 계산하고 publish_feedback 전에 대입합니다. D가 0이 될 수 없는 이유를 check에서 찾습니다.
3. 재빌드하고 A를 다시 시작합니다. B에서 함수를 다시 정의한 뒤 A01을 보냅니다. 예상 쌍은 (3, 0.25), (2, 0.50), (1, 0.75), (0, 1.00)입니다. 거리만 줄고 진행률이 계속 0이면 대입 위치를 확인합니다.

### 4.3 추가 도전 — 배열의 상한과 검사 로직 일치시키기

BoxArray.msg의 Box[<=10]은 최대 10개를 허용합니다. test_capacity가 0, 10, 11개에서 무엇을 기대하는지 확인합니다. 상한을 4로 줄이는 실험에서는 정의, check_stock의 상한, 테스트의 정상 4개와 실패 5개를 함께 수정합니다. 목록을 임의로 잘라 보내면 조회에는 있지만 목록에 없는 상자가 생깁니다. 실험 뒤에는 원래 상한으로 복구하세요.

## 5. 원본 검사, 수정과 재빌드

### 5.1 원본의 기준값 보관

처음 빌드한 뒤 선택 경로의 노드를 종료하고 실행합니다. 아래 예시의 1을 자신의 경로 번호로 바꿉니다. check_generated.py는 생성된 Python 타입과 실제 콜백을 사용합니다. 액션은 대역 핸들로 검사하므로 CLI로 확인하는 통신 실험이 별도로 필요합니다.

```bash
source ~/ch12_ws/tools/env.sh
python3 tools/check_generated.py 1
backup=$(mktemp -d "$HOME/ch12-before-XXXXXX")
cp -a src "$backup/"
echo "원본 보관 위치 $backup"
```

### 5.2 바꾼 뒤 확인하기

A와 B에서 실행 중인 노드를 Ctrl+C로 끝냅니다. Python 본문만 바꾼 경우 symlink-install 환경에서 노드를 다시 실행해 확인할 수 있습니다. 정의 파일, 빌드 설정, 실행 이름을 바꿨다면 **이전 환경을 적용하지 않은 새 터미널**에서 아래처럼 빌드합니다. 여러 경로가 같은 타입을 쓰므로 전체 빌드를 권장합니다.

```bash
cd ~/ch12_ws
bash tools/check.sh
bash tools/build.sh all
```

하나라도 실패하면 첫 오류부터 해결합니다. 변경 전 기대값을 유지한 테스트가 실패했다면 요구조건을 먼저 재확인합니다. 원하는 값과 경계값을 직접 정한 뒤 테스트를 갱신하세요. 실패한 검사를 삭제하지 않습니다.

A와 B를 새로 열고 각각 다시 실행합니다.

```bash
source ~/ch12_ws/tools/env.sh
ros2 interface show my_interfaces/msg/ObstacleArray
ros2 interface show my_interfaces/srv/SetGain
ros2 interface show my_interfaces/action/CarryBox
```

자신이 바꾼 필드가 맞는 구획에 있는지 확인한 뒤 2~4절의 명령을 반복합니다. check_generated.py는 원본 기준이므로 수정본에서는 기초의 count와 progress 배열, 심화의 B02 판정 등 달라진 기대값도 고칩니다. 추가 필드는 CLI에서 실제 값을 확인하세요.

### 5.3 원본과 비교하기

5.1의 경로를 기록했다면 그 경로를 아래 입력란에 붙여 넣으세요. diff에서 -는 원본, +는 수정한 코드입니다. 파일이 다르면 종료 코드 1이 정상입니다.

```bash
read -r -p '기록한 원본 보관 경로: ' before
test -d "$before/src" && diff -ru --exclude=__pycache__ --exclude='*.egg-info' "$before/src" ~/ch12_ws/src
```

## 6. rosidl 내부 코드 생성 추적 · 강의 25~37장

**목표** — 장애물 목록의 obstacles가 어디서 어떤 표현으로 나타나는지 파일 경로와 한 줄로 증명합니다. build나 install에 생성된 파일은 읽기 전용 관찰 대상으로 사용합니다.

```bash
cd ~/ch12_ws
bash tools/trace.sh
```

| 찾은 파일 | 확인할 내용 | 바꿔 보며 이해할 점 |
|---|---|---|
| src/my_interfaces/msg/ObstacleArray.msg | Obstacle[] obstacles | 수정의 출발점 |
| ObstacleArray.idl | sequence와 obstacles | 가변 길이 배열을 공통 형식으로 표현 |
| _obstacle_array.py | 필드 이름, 속성, 타입 정보 | Python 객체가 같은 이름을 노출하는 이유 |
| obstacle_array.hpp | detail 헤더를 포함하는 줄 | 노드가 사용할 공개 진입점 |
| obstacle_array__struct.hpp | obstacles와 vector 계열 멤버 | C++에서 size()를 사용할 수 있는 근거 |

추적 스크립트가 보고한 경로를 직접 열어 보세요. 아래는 중급과 심화에서 자신의 타입을 추가로 찾는 방법입니다.

```bash
find build/my_interfaces \( -name 'SetGain.idl' -o -name 'CarryBox.idl' -o -name '_set_gain.py' -o -name '_carry_box.py' \)
python3 - <<'PY'
from my_interfaces.srv import SetGain
from my_interfaces.action import CarryBox
print(SetGain.Response.get_fields_and_field_types())
print(CarryBox.Feedback.get_fields_and_field_types())
PY
```

적용한 응용 B에 따라 source, applied_kp, progress가 각각 어느 타입에 나타났나요? 실행 중 값만 바꾸는 응용 A와 정의를 바꾸는 응용 B의 차이를 설명해 보세요. 타입을 조회한 것만으로 실제 수신을 증명할 수는 없습니다.

## 7. 문제 해결과 기록

| 증상 | 먼저 확인할 사항 | 복구 |
|---|---|---|
| 패키지를 찾지 못함 | ros2 pkg prefix my_interfaces, 현재 폴더 | 새 창에서 env.sh를 읽고 해당 경로를 빌드했는지 확인 |
| Ready 이후에도 대기 | 두 창의 도메인, 노드 실행 여부 | ros2 node list, ros2 topic info /ch12/scene -v로 양쪽 확인 |
| 다른 타입이 보임 | ros2 pkg prefix가 다른 실습 경로인지 확인 | 다른 환경을 불러오지 않은 새 창에서 5.2 재실행 |
| 필드는 보이지만 값이 기본값 | 값을 대입한 객체와 실제 발행 객체가 같은지 확인 | publish 또는 return 직전에 대입하고 양쪽 재시작 |
| 서비스 또는 액션이 대기 | ros2 service list -t, ros2 action list -t | Ctrl+C 후 맞는 서버를 하나만 켜고 Ready 확인 |
| 빌드 오류 | 첫 실패 파일의 이름, 대소문자, 타입, 구분선 | src 원본과 CMakeLists.txt, package.xml을 함께 검사 |
| 인터페이스 변경 후 이전 타입이 남음 | 설치 경로와 자동으로 불러오는 셸 설정 | 아래의 보존형 재빌드 사용 |

기존 빌드 결과를 지우지 않고 보관하려면 노드를 모두 종료하고 새 창에서 다음을 실행합니다. src는 이동하지 않습니다.

```bash
(
  set -e
  cd ~/ch12_ws
  old=$(mktemp -d "$HOME/ch12-build-backup-XXXXXX")
  for folder in build install log; do
    if [ -d "$folder" ]; then mv "$folder" "$old/"; fi
  done
  echo "$old"
  bash tools/build.sh all
)
```

### 제출 기록표

| 질문 | 내 답과 증거 |
|---|---|
| 무엇이 바뀌어야 하고 무엇이 그대로여야 하나요? | |
| 원본에서 그 결과를 결정하는 파일, 함수와 조건은 무엇인가요? | |
| 같은 입력에서 원본과 수정본의 실제 로그는 어떻게 달랐나요? | |
| 경계값이나 잘못된 입력 한 건은 어떻게 처리됐나요? | |
| 정의 변경 뒤 생성된 파일과 해당 필드 한 줄은 무엇인가요? | |
| 같은 결과를 얻기 위해 다른 노드도 수정해야 했나요? 이유는 무엇인가요? | |

### 참고 자료와 검증 범위

- CH12_Jazzy_Interfaces_3H_R01_KO.pptx 4~40장, CH12_Instructor_KO.pdf 1~6쪽, CH11_Python_Cancel_WS.zip의 실습 운영 방식.
- [Jazzy 커스텀 인터페이스 튜토리얼](https://docs.ros.org/en/jazzy/Tutorials/Beginner-Client-Libraries/Custom-ROS2-Interfaces.html), [인터페이스 문법](https://design.ros2.org/articles/legacy_interface_definition.html), [액션 설계](https://design.ros2.org/articles/actions.html)
- [Jazzy 생성 규칙](https://github.com/ros2/rosidl/blob/jazzy/rosidl_cmake/cmake/rosidl_generate_interfaces.cmake), [Python 생성기](https://github.com/ros2/rosidl_python/tree/jazzy/rosidl_generator_py), [C++ 생성기](https://github.com/ros2/rosidl/tree/jazzy/rosidl_generator_cpp)

작성 환경에서는 Jazzy 파서의 문법 검사와 ROS 독립 단위 테스트를 수행했습니다. 실제 Jazzy 빌드와 DDS 송수신은 이 가이드의 현장 확인 항목입니다. 본 실습은 교육용 단순화 예제이며 기존 CH12의 승인 토큰이나 원본 실행 횟수 판정 절차를 요구하지 않습니다.


### 공통 실습의 구현 근거

- [REP 149 매니페스트 형식 3](https://github.com/ros-infrastructure/rep/blob/master/rep-0149.rst)에서 depend, buildtool_depend, exec_depend, member_of_group을 대조할 수 있습니다.
- [Jazzy의 rosidl_generate_interfaces 구현](https://github.com/ros2/rosidl/blob/jazzy/rosidl_cmake/cmake/rosidl_generate_interfaces.cmake)에서 파일 존재 검사와 서비스 및 액션의 의존성 처리를 확인할 수 있습니다.
- [Jazzy Range.msg](https://github.com/ros2/common_interfaces/blob/jazzy/sensor_msgs/msg/Range.msg)에서 거리 단위와 측정 범위, 고정 거리 센서의 별도 규칙을 확인할 수 있습니다. 이번 실험은 가변 거리 센서의 유한한 입력만 다룹니다.
- [Jazzy 커스텀 인터페이스 튜토리얼 원문](https://github.com/ros2/ros2_documentation/blob/jazzy/source/Tutorials/Beginner-Client-Libraries/Custom-ROS2-Interfaces.rst)에서 기본 패키지 분리와 의존성 예제를 확인할 수 있습니다.
