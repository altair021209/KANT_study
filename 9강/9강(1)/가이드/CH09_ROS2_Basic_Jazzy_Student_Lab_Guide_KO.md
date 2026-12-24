# ROS 2 Jazzy Basic
## Ch09 선수 학습 학생용 실습 워크북

**Ubuntu 24.04 · ROS 2 Jazzy · Turtlesim · C++/Python · colcon**  
기준 강의록: `CH09_ROS2_Basic_Jazzy_KO.pptx` (65장, B01–B65) | R01

이 교재는 ROS 2를 처음 배우는 학생이 통신 구조를 직접 관찰하고, 패키지를 생성·빌드하고, Python 노드를 구현한 뒤 Ch09 Executor 강의로 넘어갈 수 있도록 구성했습니다. Turtlesim과 교육용 로컬 노드만 사용합니다. 실물 로봇 연결 및 기존 로봇 운행과의 동시 실행은 금지합니다.

## 학습 목표와 실습 시간표

| 실습 | 시간(권장) | 슬라이드 | 학습 성과 |
|---|---:|---|---|
| B-LAB00 환경 확인 | 15분 | B01–B14 | Jazzy 환경과 C++/Python 통신 확인 |
| B-LAB01 Node·Topic | 25분 | B15–B26 | 거북이 제어, Graph·메시지·QoS 관찰 |
| B-LAB02 Service·Parameter | 25분 | B27–B37 | 요청·응답, 설정값, remapping, YAML |
| B-LAB03 Action | 10분 | B38–B39 | 목표·진행·결과·취소 개념 |
| B-LAB04 Workspace·Package | 25분 | B40–B47 | C++/Python 생성·빌드·overlay |
| B-LAB05 Python Topic | 45분 | B48–B56 | Timer, Publisher, Subscriber, spin |
| B-LAB06 Python Service | 35분 | B57–B65 | Server, Client, Future, 실행 모델 |
| **합계** | **180분** | B01–B65 | Ch09 본 실습으로 연결 |

180분은 선수 학습용 권장 편성입니다. 기존 Ch09 R12의 180분 Executor 실습과는 별도이며, 새 PC 설치 및 선택 심화는 수업 전·후에 진행합니다. 실제 180분 리허설은 수행하지 않았습니다. PPT 푸터의 LAB 표기는 기존 Ch09 본 실습 연결이며, 이 문서의 B-LAB 번호와 구분합니다.

**학습 방법:** 예측 → 명령 실행 → 결과 관찰 → 코드 이해 → 변경 실험 → 본인 언어로 해석. 표와 출력 예시는 기대 동작이며 실측 기록이 아닙니다. 실행하지 않은 항목은 NOT_RUN, 실패는 FAIL로 표시합니다.

## 0. 실습 공통 규칙

- Windows PowerShell과 Ubuntu Bash를 구분합니다. PowerShell에서는 `wsl --list --verbose`로 배포판을 확인하고 Ubuntu 24.04를 선택합니다. 아래 Bash 명령은 Ubuntu 안에서 실행합니다.
- 터미널 A는 서버/시뮬레이터/발행자, B는 조종/구독자/클라이언트, C는 관찰, D는 추가 구독자에 사용합니다. 각각 새 창입니다. 전경 프로그램 실행 중에는 프롬프트가 돌아오지 않아도 정상입니다. 종료는 해당 창에서 Ctrl+C.
- 코드 블록의 `$`가 변수에 포함된 경우 그대로 입력합니다. `#`으로 시작하는 줄은 주석입니다. 명령이 실패하면 다음 단계로 넘어가지 않습니다. `echo $?`는 바로 앞 명령의 종료 상태(0이면 성공)를 확인합니다.
- `pwd`는 현재 경로, `ls`는 파일 목록, `cd`는 경로 이동, `cat`은 파일 읽기입니다. `nano 파일명`으로 편집하고 Ctrl+O → Enter → Ctrl+X로 저장·종료합니다.
- `>`는 파일을 덮어쓰므로 지정한 새 실습 파일에서만 사용합니다. 실습 실패 로그를 삭제하지 않습니다. 다른 ROS/Gazebo 프로세스를 일괄 종료하지 않습니다.

### 모든 새 Ubuntu 터미널에서 먼저 실행

```bash
set +u
source /opt/ros/jazzy/setup.bash
export ROS_DOMAIN_ID=89
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
unset ROS_LOCALHOST_ONLY
unset ROS_STATIC_PEERS
printenv ROS_DISTRO ROS_DOMAIN_ID ROS_AUTOMATIC_DISCOVERY_RANGE
```

예상 출력: `jazzy`, `89`, `LOCALHOST` (각각 한 줄). Domain 89는 강의록 예시입니다. 강사가 별도 ID를 배정하면 모든 터미널에 같은 값으로 적용합니다. LOCALHOST는 지원되는 DDS RMW의 발견 범위를 제한하는 설정이며 보안 격리 자체는 아닙니다. 로봇 연결을 해제하고 독립 실습 환경을 사용합니다. 자동 Ch09 runner의 Domain 설정은 임의 변경하지 않습니다.

---

# B-LAB00 | 환경과 최초 통신
**15분 · B01–B14** | 목표: ROS 2가 설치된 것과 현재 터미널에서 사용 가능한 것을 구분한다.

## 00-1. 설치 환경 확인

Ubuntu Bash에서 다음을 실행합니다.

```bash
cat /etc/os-release
locale
python3 --version
echo "$DISPLAY"
test -f /opt/ros/jazzy/setup.bash && echo JAZZY_SETUP_FOUND
```

**예상 결과:** VERSION_ID="24.04", UTF-8 로케일, 기본 Python 3.12 계열, WSLg DISPLAY 값, JAZZY_SETUP_FOUND. DISPLAY가 비어 있으면 GUI 실습 전에 WSLg를 확인합니다. 기존 Jazzy가 정상이라면 설치를 반복하지 말고 00-2로 이동합니다.

**의미:** Ubuntu는 운영체제, Jazzy는 ROS 2 배포판, Harmonic은 물리 시뮬레이터입니다. ROS 2는 Linux를 대체하지 않습니다. 이 워크북의 Turtlesim은 2D 도구이며 Gazebo를 실행하지 않습니다. 실제 Ch09 Gazebo 환경은 별도 준비합니다.

## 사전 준비 | Jazzy가 없는 Ubuntu 24.04만

공식 설치 문서 [1]의 `ros2-apt-source` 방식을 따릅니다. 이미 ROS apt 저장소를 수동 등록했다면 중복 등록 전에 강사와 확인합니다. 시스템 업데이트는 수업 전에 수행하며, 기존 배포판을 삭제하지 않습니다. 아래는 B09–B11의 설치 절차를 오류 시 중단하도록 정리한 스크립트입니다. 인터넷과 sudo 권한이 필요합니다.

```bash
bash <<'BASH'
set -eo pipefail
. /etc/os-release
[ "$VERSION_ID" = "24.04" ]
[ "$UBUNTU_CODENAME" = "noble" ]
sudo apt update
sudo apt install -y locales software-properties-common curl
# 이미 UTF-8이면 로케일 변경은 생략 가능
sudo add-apt-repository -y universe
API=https://api.github.com/repos/ros-infrastructure/ros-apt-source
V=$(curl -fsSL "$API/releases/latest" | \
  python3 -c 'import json,sys; print(json.load(sys.stdin)["tag_name"])')
[ -n "$V" ]
REPO=https://github.com/ros-infrastructure/ros-apt-source
TMP=$(mktemp -d)
curl -fL -o "$TMP/ros2-apt-source.deb" \
  "$REPO/releases/download/$V/ros2-apt-source_${V}.noble_all.deb"
sudo dpkg -i "$TMP/ros2-apt-source.deb"
sudo apt update
sudo apt install -y ros-jazzy-desktop ros-dev-tools \
  ros-jazzy-turtlesim ros-jazzy-ros-gz python3-colcon-common-extensions \
  build-essential git
source /opt/ros/jazzy/setup.bash
printenv ROS_DISTRO
command -v ros2
BASH
```

필요하면 B09의 `sudo locale-gen en_US en_US.UTF-8` 및 `sudo update-locale LC_ALL=en_US.UTF-8 LANG=en_US.UTF-8`을 수행합니다. 설치 의존성 충돌 시 Ubuntu apt의 noble-updates/backports와 업데이트 상태를 공식 문서에 따라 점검합니다. 저장소 다운로드 주소는 공식 릴리스에 의존하므로 curl 오류가 나면 중단합니다. 스크립트는 이 워크북에서 신규 PC 실행 검증하지 않았습니다. ROS 설치 직후에도 현재 셸에서 공통 환경 블록을 실행해야 합니다(위 스크립트는 별도 셸).

## 00-2. 현재 셸 활성화 및 통신 확인

터미널 A와 B에서 각각 공통 환경 블록을 실행합니다. 이후 아래 명령을 서로 다른 창에 입력합니다.

**A — C++ 발행자**

```bash
ros2 run demo_nodes_cpp talker
```

**B — Python 구독자**

```bash
ros2 run demo_nodes_py listener
```

예상 출력(로그 접두사 생략, 번호는 달라질 수 있음):

```text
A: Publishing: 'Hello World: 1'
B: I heard: [Hello World: 1]
```

A는 메시지를 발행하고 B는 같은 타입과 이름의 메시지를 받습니다. 언어가 달라도 인터페이스가 맞으면 통신합니다. A만 Ctrl+C로 종료해 B가 계속 실행되지만 새 메시지가 멈추는지 확인하고, 마지막에 B를 종료합니다. 새 창에서 `echo "$ROS_DISTRO"`가 비어 있으면 source부터 다시 수행합니다. 여러 배포판을 `.bashrc`에 동시에 등록하지 않습니다.

**제출:** OS/ROS 확인 결과, A/B 로그 한 줄, A 종료 후 B 관찰 결과. **완료 조건:** Jazzy 확인 및 실제 메시지 수신. 실행이 안 되면 환경·Domain·설치 패키지를 먼저 확인합니다.

---

# B-LAB01 | Turtlesim으로 Node와 Topic 관찰
**25분 · B15–B26** | 문제: 명령을 보냈는데 로봇이 움직이지 않을 때 어디부터 확인할까?

## 01-1. 시뮬레이터와 조종기 시작

A/B/C 세 터미널에서 공통 환경 블록을 각각 실행합니다. A는 한 개만 실행합니다.

**A — 시뮬레이터**

```bash
ros2 pkg executables turtlesim
ros2 run turtlesim turtlesim_node
```

예상: TurtleSim 창에 거북이 한 마리와 시작 로그가 표시됩니다. 실행 상태를 유지합니다.

**B — 키보드 조종기**

```bash
ros2 run turtlesim turtle_teleop_key
```

B 창에 포커스를 두고 방향키를 누르면 거북이가 이동/회전합니다. A는 화면과 로봇 상태를 관리하고 B는 명령 메시지를 발행합니다.

**C — 관찰 전용**

```bash
ros2 node list
ros2 topic list -t
ros2 service list
ros2 action list
ros2 node info /turtlesim
```

예상 일부: `/turtlesim`, `/teleop_turtle`, `/turtle1/cmd_vel`, `/turtle1/pose`, `/spawn`, `/turtle1/rotate_absolute`. 발견 지연 또는 다른 관찰 프로세스에 따라 목록은 달라집니다. `node info`에서 Subscribers와 Publishers의 방향을 구분합니다.

```text
B: teleop ── /turtle1/cmd_vel (Twist) ──> A: turtlesim
C: echo  <── /turtle1/pose (Pose)    ─── A: turtlesim
```

**의미:** 명령과 위치 피드백은 별도의 Topic입니다. Node는 논리적 기능 단위이며 프로세스와 1:1 관계가 아닙니다. Graph가 연결돼 있어도 콜백이 제때 실행되는지는 알 수 없습니다.

## 01-2. 이름 변경과 원상 복구

B를 종료한 뒤 A도 Ctrl+C로 종료합니다. A에서 다음을 실행합니다.

```bash
ros2 run turtlesim turtlesim_node \
  --ros-args -r __node:=my_turtle
```

C에서 확인합니다.

```bash
ros2 node list
ros2 node info /my_turtle
ros2 topic list -t
```

예상: `/my_turtle`이 발견되지만 `/turtle1/cmd_vel`은 이름이 그대로입니다. 노드 이름과 Topic 이름은 독립적으로 remap할 수 있습니다. 실험 후 A를 종료하고 기본 이름 `ros2 run turtlesim turtlesim_node`로 다시 실행합니다. B의 teleop도 다시 실행합니다.

## 01-3. 메시지·QoS·수신 주기 읽기

C에서 다음을 하나씩 실행합니다. 연속 관찰 명령은 Ctrl+C로 종료하고 다음으로 이동합니다.

```bash
ros2 topic echo /turtle1/pose --once
ros2 topic echo /turtle1/pose
# 연속 echo 종료 후
ros2 topic info /turtle1/pose
ros2 topic info /turtle1/cmd_vel -v
ros2 interface show geometry_msgs/msg/Twist
```

B에서 방향키를 눌러 위치 값을 바꿔 봅니다. `echo --once`의 예상 구조(예시 값):

```yaml
x: 5.5
y: 5.5
theta: 0.0
linear_velocity: 0.0
angular_velocity: 0.0
```

`info -v`는 발견된 endpoint와 QoS를 보여줍니다. echo는 임시 구독자이므로 구독자 수 확인 전에 종료합니다. `interface show`는 실제 수신 데이터가 아니라 타입 정의입니다. Twist의 `linear.x`는 전진 속도 성분, `angular.z`는 평면 회전 속도 성분입니다(일반 ROS 단위 m/s, rad/s; Turtlesim 위치는 교육용 좌표). 같은 이름·타입이라도 QoS가 호환되지 않으면 전달이 안 될 수 있습니다. Ch09 P08의 `/cmd_vel` 타입은 TwistStamped이므로 이 명령을 실제 로봇 데모에 복사하지 않습니다.

## 01-4. 직접 발행 및 정지

B의 teleop을 먼저 종료합니다. A만 실행된 것을 확인하고 C에서 실행합니다.

```bash
ros2 topic pub --rate 1 /turtle1/cmd_vel \
  geometry_msgs/msg/Twist \
  "{linear: {x: 1.0}, angular: {z: 0.8}}"
```

몇 초 관찰 후 C에서 Ctrl+C를 누릅니다. 이어 0 속도를 한 번 전송합니다.

```bash
ros2 topic pub --once /turtle1/cmd_vel \
  geometry_msgs/msg/Twist \
  "{linear: {x: 0.0}, angular: {z: 0.0}}"
```

예상: 이동과 회전이 함께 나타나고 0 명령 후 정지합니다. `--rate 1`은 1Hz 발행 목표이지 제어 타이머나 실제 물리 정지 시간을 뜻하지 않습니다. 명령 발행과 로봇의 실제 정지 완료는 다른 사건입니다.

**선택:** C에서 `rqt_graph`를 실행해 연결을 그림으로 확인하고 종료합니다. `ros2 topic hz /turtle1/pose`는 수신 주기 측정이며 Ctrl+C로 종료합니다. 이 두 명령은 기존 Ch09 연결을 위한 보조 활동입니다.

**제출:** remap 전후 이름, pose 값 2개, Twist 타입, endpoint 관찰 결과, 직접 발행 후 화면. **완료 조건:** 한 창에서 조종과 직접 발행 확인. A는 다음 B-LAB02에 유지하고 B와 관찰 도구는 종료합니다.

---

# B-LAB02 | Service와 Parameter
**25분 · B27–B37** | 문제: 지속적인 상태 전달과 개별 작업 요청, 노드 설정 변경은 어떻게 다른가?

## 02-1. 서비스 타입 읽고 요청하기

A의 기본 `/turtlesim`이 한 개만 실행 중인지 확인합니다. C에서 실행합니다.

```bash
ros2 service list -t
ros2 service type /clear
ros2 interface show turtlesim/srv/Spawn
```

예상 구조: `/clear`는 `std_srvs/srv/Empty`. Spawn 정의는 `float32 x`, `float32 y`, `float32 theta`, `string name`, `---`, `string name`으로 구성됩니다(주석 생략). `---` 위는 요청, 아래는 응답입니다. Empty는 입력/출력 필드가 없지만 요청과 응답은 존재합니다.

```bash
ros2 service call /spawn turtlesim/srv/Spawn \
  "{x: 1.0, y: 1.0, theta: 0.0, name: turtle2}"
ros2 topic list -t
```

예상: 응답에 `name='turtle2'`가 포함되고 두 번째 거북이가 나타납니다. `/turtle2/pose`, `/turtle2/cmd_vel` 등도 발견됩니다. 이미 turtle2가 있으면 중복 요청하지 말고 새로운 이름 또는 시뮬레이터 재시작으로 해결합니다. `/clear`는 화면 궤적만 지우는 간단한 Service입니다(선택).

```bash
ros2 service call /clear std_srvs/srv/Empty '{}'
```

**의미:** Service는 특정 요청의 결과를 돌려받는 방식입니다. 매번 물리 연결을 끊는다는 뜻은 아닙니다. 연속 위치 정보는 Topic, 새 거북이 생성처럼 개별 요청은 Service에 적합합니다.

## 02-2. 두 번째 거북이만 제어

B에서 기존 teleop을 종료한 상태로 다음을 실행합니다.

```bash
ros2 run turtlesim turtle_teleop_key \
  --ros-args -r turtle1/cmd_vel:=turtle2/cmd_vel
```

방향키만 사용합니다. C에서 `ros2 topic info /turtle2/cmd_vel -v`를 확인합니다. 예상: turtle2만 방향키 명령을 받아 움직입니다. 회전 Action 이름은 이 remap으로 변경되지 않습니다. 이 실험은 시뮬레이터 두 개가 아니라 한 창에 두 거북이를 둔 구조입니다. B를 종료합니다.

## 02-3. 노드 설정값 읽기·변경

C에서 실행합니다.

```bash
ros2 param list /turtlesim
ros2 param describe /turtlesim background_g
ros2 param get /turtlesim background_g
ros2 param set /turtlesim background_g 150
ros2 param get /turtlesim background_g
```

예상: `background_g`는 정수형이며 변경이 허용되면 `Set parameter successful`, 이후 `Integer value is: 150`이 표시됩니다. 화면의 녹색 채널이 변합니다. 처음 값이 이미 150이면 눈에 띄는 변화가 없을 수 있습니다. 실제 초기값과 변경값을 기록합니다.

**의미:** Parameter는 노드가 소유하는 설정값입니다. ROS는 설정 조회·변경을 Service로 구현할 수 있지만 Parameter와 일반 Service 요청 필드는 서로 다른 개념입니다.

## 02-4. 설정 저장 및 재적용

새 파일명으로 저장하고 읽습니다. 같은 파일이 이미 있으면 기존 기록을 보존하고 다른 이름을 선택합니다.

```bash
mkdir -p ~/ch09_basic_params
cd ~/ch09_basic_params
ros2 param dump /turtlesim > turtlesim_dump.yaml
cat turtlesim_dump.yaml
```

YAML에는 `/turtlesim:` 아래 `ros__parameters:`와 설정값이 나타납니다. 전체 dump에는 읽기 전용 항목도 있을 수 있으므로 적용 파일은 변경 가능한 값만 포함합니다. 아래는 PPT B37의 별도 YAML 생성 방법입니다.

```bash
cat > turtlesim.yaml <<'EOF_YAML'
/turtlesim:
  ros__parameters:
    background_g: 150
EOF_YAML
ros2 param set /turtlesim background_g 80
ros2 param load /turtlesim ./turtlesim.yaml
ros2 param get /turtlesim background_g
```

예상: 80으로 바뀐 값이 다시 150으로 복원됩니다. `load`는 실행 중인 노드에 적용합니다. 다음은 시작 시 적용하는 실험입니다. A를 Ctrl+C로 종료하고 새 A에서 실행합니다.

```bash
ros2 run turtlesim turtlesim_node \
  --ros-args --params-file ~/ch09_basic_params/turtlesim.yaml
```

C에서 `ros2 param get /turtlesim background_g`로 150인지 확인합니다. 시뮬레이터 재시작으로 turtle2가 사라지는 것이 정상입니다. `--params-file`은 시작 설정, `param load`는 런타임 변경입니다. YAML의 노드 이름과 들여쓰기가 정확해야 합니다.

**제출:** Spawn 응답, remap 확인, 초기/변경/복원 값, YAML 파일. **완료 조건:** 요청과 응답, 설정의 저장 및 재적용 확인. A는 다음 실습에 유지합니다.

---

# B-LAB03 | Action: 목표·진행·결과
**10분 · B38–B39** | 문제: 서빙 로봇처럼 작업이 오래 걸릴 때 진행 상태와 취소를 어떻게 다룰까?

## 03-1. 회전 Action 관찰

B의 teleop이 종료됐는지 확인하고, A는 기본 turtlesim을 유지합니다. C에서 실행합니다.

```bash
ros2 action list -t
ros2 action info /turtle1/rotate_absolute
ros2 interface show turtlesim/action/RotateAbsolute
ros2 action send_goal /turtle1/rotate_absolute \
  turtlesim/action/RotateAbsolute \
  "{theta: 1.57}" --feedback
```

예상: 목표 수락, 진행 중 `remaining` 관련 Feedback, Result와 최종 상태가 표시됩니다. 약 1.57 rad(약 90도) 방향으로 회전합니다. 이미 해당 방향이면 매우 빨리 끝나 Feedback을 적게 볼 수 있습니다. 성공 시 상태가 SUCCEEDED이며 실제 로그 형식·횟수는 달라질 수 있습니다. C에서 `ros2 topic echo /turtle1/pose --once`로 theta를 확인합니다.

```text
Client ── Goal 요청 ──> Action Server
Client <── 수락/거절 ── Server
Client <── Feedback ── Server (실행 중)
Client <── Result ──── Server (종료)
Client ── Cancel 요청 > Server (별도 가능)
```

Goal 수락은 작업 성공이 아닙니다. Feedback은 중간 상태이며 Result는 최종 결과입니다. Cancel은 요청이며 서버 수락 및 종료 상태까지 확인해야 합니다. Service와 달리 장기 작업의 진행과 취소 계약을 표현할 수 있습니다.

**선택 심화:** 기본 teleop을 B에서 다시 실행하여 회전 목표 키(C 등)를 누른 직후 F로 취소합니다. 완료 전에 요청해야 하며, A 로그에 취소가 나타나는지 확인합니다. 이미 완료된 목표는 취소 실험으로 기록하지 않습니다. 이 활동은 공식 Jazzy Action 튜토리얼 [3]을 참고한 보조 실험입니다.

**제출:** Action 이름·타입, Goal 값, Feedback 또는 관찰하지 못한 이유, 최종 상태, 실제 theta. **완료 조건:** 목표 및 최종 결과 확인. A/B/C의 실행 중 프로그램을 종료합니다. 실물 장비의 이동 Action은 사용하지 않습니다.

---

# B-LAB04 | Workspace와 C++/Python 패키지
**25분 · B40–B47** | 문제: 작성한 소스 파일을 ROS 2가 실행할 수 있는 패키지로 만들려면?

## 04-1. 새 Workspace 생성

모든 앞선 데모를 종료합니다. 새 빌드 터미널 C에서 공통 환경 블록을 실행하되 다른 workspace의 overlay가 로드되지 않은 새 셸을 사용합니다. `printenv AMENT_PREFIX_PATH`에서 기존 다른 workspace 경로가 섞여 있지 않은지 확인합니다. 오염된 셸에서 빌드하지 않습니다. 기존 소스를 보호하기 위해 `~/ch09_basic_ws`가 이미 존재하면 새 이름(예: `~/ch09_basic_ws_02`)을 정하고 이후 **모든** 터미널에서 BASIC_WS를 같은 값으로 설정합니다.

```bash
export BASIC_WS="$HOME/ch09_basic_ws"
mkdir -p "$BASIC_WS/src"
cd "$BASIC_WS/src"
pwd
command -v colcon
```

예상: `/home/사용자/ch09_basic_ws/src`, colcon 실행 경로. colcon이 없으면 사전에 `sudo apt install python3-colcon-common-extensions`를 수행합니다. 기존 동일 이름 패키지에 새 패키지를 겹쳐 생성하지 않습니다.

## 04-2. 두 패키지 생성

```bash
cd "$BASIC_WS/src"
ros2 pkg create --build-type ament_cmake \
  --license Apache-2.0 --node-name my_node my_package_cpp
ros2 pkg create --build-type ament_python \
  --license Apache-2.0 --node-name my_node my_package_py
find my_package_cpp -maxdepth 2 -type f
find my_package_py -maxdepth 2 -type f
```

| C++ (ament_cmake) | Python (ament_python) |
|---|---|
| package.xml | package.xml |
| CMakeLists.txt | setup.py, setup.cfg |
| src/my_node.cpp | my_package_py/my_node.py |
| include/ | resource/, __init__.py |

`package.xml`은 이름·의존성·빌드 유형 등의 메타데이터입니다. CMakeLists.txt는 C++ 빌드 규칙, setup.py는 Python 패키지 설치와 실행 진입점입니다. Python 패키지에 CMakeLists.txt가 없는 것은 정상입니다. `--node-name`이 만든 hello 예제는 반드시 spin하는 ROS 노드인 것은 아닙니다.

## 04-3. 빌드하고 실행

```bash
cd "$BASIC_WS"
colcon build
ls
```

예상: `Summary: 2 packages finished` (신규 workspace의 두 패키지만 있을 때), `build`, `install`, `log`, `src` 디렉터리. 오류가 있으면 Summary와 `log/latest_build` 아래 실패 패키지 로그를 확인합니다. 전체 빌드 성공 후 선택 빌드 명령도 실행해 봅니다.

```bash
colcon build --packages-select my_package_cpp
colcon build --packages-select my_package_py
```

`--packages-select`는 지정 패키지만 빌드하므로 필요한 의존성이 이미 설치/빌드돼 있어야 합니다. 빌드는 새 underlay 전용 셸에서 수행하고 실행 셸에서는 overlay를 활성화합니다.

새 A에서 공통 환경 블록과 같은 BASIC_WS 값을 적용한 다음:

```bash
export BASIC_WS="$HOME/ch09_basic_ws"
source "$BASIC_WS/install/local_setup.bash"
ros2 pkg executables my_package_cpp
ros2 run my_package_cpp my_node
ros2 run my_package_py my_node
```

예상: 두 샘플 실행 이름을 찾고 hello/Hi와 유사한 메시지 출력 후 종료합니다(생성된 템플릿에 따라 문구가 달라질 수 있음). 프롬프트가 돌아오는 것이 실패는 아닙니다. underlay는 `/opt/ros/jazzy`, overlay는 현재 workspace의 설치 결과입니다. 새 터미널에서는 순서대로 다시 source합니다.

**제출:** 패키지 파일 구조, 전체/선택 빌드 Summary, C++/Python 실행 결과. **완료 조건:** 두 패키지 빌드 및 실행. Ch09 R11 Gazebo 데모는 직접 Python 실행 및 별도 native g++ 구조로, 이 colcon 예제와 빌드 계약이 다릅니다.

---

# B-LAB05 | Python Publisher·Subscriber 구현
**45분 · B48–B56** | 문제: 다른 기능이 메시지를 받도록 우리 코드에서 직접 발행하고 싶다.

## 05-1. 패키지와 파일 생성 (5분)

C 빌드 셸에서 BASIC_WS 및 Jazzy underlay를 확인합니다. 먼저 패키지를 생성합니다.

```bash
cd "$BASIC_WS/src"
ros2 pkg create --build-type ament_python \
  --license Apache-2.0 py_pubsub \
  --dependencies rclpy std_msgs
cd py_pubsub/py_pubsub
touch publisher_member_function.py subscriber_member_function.py
ls
```

`rclpy`는 Python ROS 2 라이브러리, `std_msgs`는 String 같은 메시지 타입을 제공합니다. 패키지 안쪽 `py_pubsub/py_pubsub`가 실제 Python 모듈 디렉터리입니다. `nano publisher_member_function.py`를 실행하여 다음 전체 코드를 붙여넣고 저장합니다. 이후 Subscriber도 같은 방법으로 작성합니다. PPT B49~B53의 분할 코드를 실행 가능한 한 파일씩 결합했습니다.

## 05-2. Publisher 전체 코드 (10분)

파일: `src/py_pubsub/py_pubsub/publisher_member_function.py`

```python
import rclpy
from rclpy.node import Node
from std_msgs.msg import String

class MinimalPublisher(Node):
    def __init__(self):
        super().__init__("minimal_publisher")
        self.pub = self.create_publisher(String, "topic", 10)
        self.i = 0
        self.timer = self.create_timer(0.5, self.timer_callback)

    def timer_callback(self):
        msg = String()
        msg.data = f"Hello World: {self.i}"
        self.pub.publish(msg)
        self.get_logger().info(msg.data)
        self.i += 1

def main(args=None):
    rclpy.init(args=args)
    node = MinimalPublisher()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
```

| 코드 | 동작 및 의미 |
|---|---|
| `Node` 상속, `super().__init__` | ROS 기능을 가진 노드 생성 및 이름 지정 |
| `create_publisher(String, "topic", 10)` | 타입, Topic 이름, QoS history depth 설정 |
| `create_timer(0.5, self.timer_callback)` | 0.5초 목표 주기의 타이머와 함수 연결 |
| `String()` / `msg.data` | 메시지 객체와 문자열 필드 구성 |
| `publish(msg)` | 메시지 발행, 구독자의 실행 완료를 기다리지 않음 |
| `self.i += 1` | 다음 메시지의 카운터 증가 |
| `rclpy.spin(node)` | 준비된 Callback을 계속 실행하는 경로 시작 |
| `finally` | 종료 시 노드와 context 정리 |

예측: 타이머가 등록돼 있어도 실행기가 구동되지 않는다면 timer_callback이 실행될까요? depth 10은 기록 보관 깊이 설정이며 모든 메시지의 전달을 보장하지 않습니다.

## 05-3. Subscriber 전체 코드 (10분)

파일: `src/py_pubsub/py_pubsub/subscriber_member_function.py`

```python
import rclpy
from rclpy.node import Node
from std_msgs.msg import String

class MinimalSubscriber(Node):
    def __init__(self):
        super().__init__("minimal_subscriber")
        self.sub = self.create_subscription(
            String, "topic", self.listener_callback, 10)

    def listener_callback(self, msg):
        self.get_logger().info(f"I heard: {msg.data}")

def main(args=None):
    rclpy.init(args=args)
    node = MinimalSubscriber()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
```

`create_subscription`은 이름·타입·콜백·QoS를 등록합니다. `listener_callback(self, msg)`의 msg에는 수신한 String이 전달됩니다. `self.sub`는 subscription 객체의 참조를 보관합니다. `spin`은 등록된 콜백의 실행 처리를 담당합니다. 구독자 파일을 실행한다고 자동으로 다른 파일에서 메시지가 발행되는 것은 아닙니다. Publisher와 Subscriber는 각각 별도 실행합니다.

```text
Publisher Node                         Subscriber Node
Timer 준비 -> Executor -> callback     Executor -> listener_callback
                         publish ── /topic ──> 수신 준비
                        String.data                  로그 출력
```

개념적 데이터 흐름입니다. 전역 FIFO, 한 작업의 즉시 실행, 0.5초 정확한 주기를 보장하는 그림이 아닙니다.

## 05-4. 패키지 등록·빌드 (10분)

C에서 실제 패키지 루트로 이동합니다.

```bash
cd "$BASIC_WS/src/py_pubsub"
cat package.xml
cat setup.cfg
nano setup.py
```

package.xml에 `rclpy`, `std_msgs` 의존성과 `ament_python` 빌드 타입이 있는지 확인합니다. --dependencies로 이미 생성된 항목은 중복 추가하지 않습니다. setup.py의 기존 `entry_points` 항목만 다음과 같이 바꿉니다. 파일 전체를 덮어쓰지 않습니다. Python 코드이며 Bash 명령이 아닙니다.

```python
entry_points={
    "console_scripts": [
        "talker = py_pubsub.publisher_member_function:main",
        "listener = py_pubsub.subscriber_member_function:main",
    ],
},
```

`talker`는 `ros2 run`의 실행 이름이고, `모듈:함수`는 실제 Python import 경로와 진입점입니다. setup.cfg의 실행 스크립트 설치 설정은 유지합니다. main 함수는 console_scripts를 통해 실행되므로 여기서는 직접 `python3 파일명.py`로 실행하지 않습니다.

```bash
cd "$BASIC_WS"
python3 -m py_compile src/py_pubsub/py_pubsub/*.py
colcon build --packages-select py_pubsub
```

예상: py_compile 성공 시 출력이 없을 수 있고, `Summary: 1 package finished`. 구문 검사는 ROS 통신 성공을 의미하지 않습니다. 오류 시 들여쓰기와 setup.py 쉼표, 모듈 경로부터 확인합니다.

## 05-5. 실행·관찰·변경 (10분)

A/B/C 모두 공통 환경과 동일 BASIC_WS 값을 설정하고 `source "$BASIC_WS/install/local_setup.bash"`를 실행합니다. C에서 먼저 실행 이름을 확인합니다.

```bash
ros2 pkg executables py_pubsub
```

**A:**

```bash
ros2 run py_pubsub talker
```

**B:**

```bash
ros2 run py_pubsub listener
```

예상 출력(예시): A `Hello World: 0`, `Hello World: 1` … B `I heard: Hello World: 2` … 구독자가 늦게 시작하면 0부터 수신하지 않을 수 있습니다. **C:**

```bash
ros2 node list
ros2 topic info /topic -v
ros2 topic echo /topic --once
ros2 topic hz /topic
```

몇 개 샘플 후 hz를 Ctrl+C로 종료합니다. 목표 발행 주기는 0.5초이므로 이상적인 주파수는 2Hz입니다. 실제 수신측 측정은 스케줄링, 통신, 관찰 도구에 따라 달라집니다. A/B를 종료합니다.

**변경 실험:** 원본 코드를 보존하려면 publisher 파일을 다른 이름으로 복사해 둡니다(모듈 안이 아닌 workspace 밖 권장). `nano`로 publisher의 create_timer 첫 인자를 0.5 → 1.0으로 변경합니다. 새 underlay 전용 빌드 셸 C에서 `colcon build --packages-select py_pubsub`를 실행하고 A/B/C의 overlay를 다시 source한 후 같은 실행과 hz 측정을 반복합니다. 기대: 약 1Hz로 감소. 수치가 정확히 1/2Hz일 필요는 없습니다. 결과 기록 후 0.5로 복원하고 다시 빌드할 수 있습니다.

| 항목 | 변경 전 | 변경 후 |
|---|---|---|
| timer 목표 주기 | 0.5초 | 1.0초 |
| 실제 수신 hz | 직접 기록 | 직접 기록 |
| 수신 로그 예시 | 직접 기록 | 직접 기록 |

**제출:** 작성한 두 Python 파일, setup.py 수정 항목, 빌드 결과, A/B 로그, 변경 전후 hz와 해석. **완료 조건:** 실제 발행 및 수신, 수정 후 재빌드와 비교. 기존 Ch09 D06/D07은 긴 콜백의 영향과 Callback Group을 더 정밀하게 검증합니다.

**선택 심화:** 별도 D 터미널에서 같은 환경을 적용하고 `ros2 run py_pubsub listener --ros-args -r __node:=listener_extra`를 실행해 한 발행자·두 구독자를 확인합니다. 발행자 종료 후 두 구독자가 살아 있는지도 확인합니다. 실행한 모든 프로그램을 종료합니다.

---

# B-LAB06 | Python Service·Client 및 Future
**35분 · B57–B65** | 문제: 센서 스트림과 달리 특정 요청의 응답이 필요할 때 어떻게 구현하는가?

## 06-1. 패키지 생성 (5분)

다른 실습 프로세스는 종료합니다. C의 새 underlay 전용 셸에서 공통 환경과 BASIC_WS를 설정합니다.

```bash
cd "$BASIC_WS/src"
ros2 pkg create --build-type ament_python \
  --license Apache-2.0 py_srvcli \
  --dependencies rclpy example_interfaces
cd py_srvcli/py_srvcli
touch service_member_function.py client_member_function.py
ros2 interface show example_interfaces/srv/AddTwoInts
```

예상 구조는 `int64 a`, `int64 b`, `---`, `int64 sum`입니다. a와 b는 Request, sum은 Response입니다. 아래 두 파일은 PPT B59–B62의 코드를 완전한 파일 단위로 결합한 것입니다. `nano`로 해당 파일을 편집합니다.

## 06-2. Service 서버 작성 (8분)

파일: `src/py_srvcli/py_srvcli/service_member_function.py`

```python
import rclpy
from rclpy.node import Node
from example_interfaces.srv import AddTwoInts

class Server(Node):
    def __init__(self):
        super().__init__("add_server")
        self.srv = self.create_service(
            AddTwoInts, "add_two_ints", self.add)

    def add(self, request, response):
        response.sum = request.a + request.b
        return response

def main(args=None):
    rclpy.init(args=args)
    node = Server()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
```

`create_service`는 이름·타입·처리 함수를 등록합니다. `add()`는 요청의 두 값을 읽어 응답 객체에 합계를 저장한 뒤 반환합니다. 서버의 main은 spin하므로 새로운 요청이 도착할 때마다 처리할 수 있습니다. 응답 하나를 보내고 서버 자체가 종료되는 구조는 아닙니다. 이 예제의 서버는 요청마다 별도 로그를 출력하지 않습니다.

## 06-3. Client 작성 (8분)

파일: `src/py_srvcli/py_srvcli/client_member_function.py`

```python
import rclpy
from rclpy.node import Node
from example_interfaces.srv import AddTwoInts

def main(args=None):
    rclpy.init(args=args)
    node = Node("add_client")
    try:
        cli = node.create_client(AddTwoInts, "add_two_ints")
        if not cli.wait_for_service(timeout_sec=5.0):
            raise RuntimeError("service unavailable")
        req = AddTwoInts.Request(a=2, b=3)
        future = cli.call_async(req)
        rclpy.spin_until_future_complete(
            node, future, timeout_sec=5.0)
        if not future.done():
            raise TimeoutError("response timeout")
        node.get_logger().info(str(future.result().sum))
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
```

| 코드 | 의미 |
|---|---|
| `create_client` | 서버와 같은 서비스 이름 및 타입 사용 |
| `wait_for_service(5.0)` | 서버 발견을 제한시간 동안 기다림 |
| `Request(a=2, b=3)` | 요청 데이터 구성 |
| `call_async(req)` | 비동기 요청 발송, Future 반환 |
| `spin_until_future_complete` | main에서 응답 처리를 위해 executor 구동 |
| `future.done()` | 완료 상태 확인(성공 자체는 result/예외로 판단) |
| `future.result().sum` | 정상 응답의 합계 읽기 |

Future는 나중에 완료될 결과를 나타냅니다. 비동기 호출을 사용하더라도 이 예제의 main은 제한시간 동안 응답을 기다립니다. 현재 실행 중인 콜백 안에서 중첩 spin을 하는 구조가 아닙니다. 응답 예외는 실패로 기록하며, 타임아웃은 서버 쪽 작업의 자동 취소를 의미하지 않습니다. Ch09 D09에서는 콜백 내부 대기의 문제를 별도로 실험합니다.

## 06-4. 등록·빌드 및 실행 (9분)

C에서 패키지 의존성을 확인하고 setup.py의 기존 entry_points만 바꿉니다.

```bash
cd "$BASIC_WS/src/py_srvcli"
cat package.xml
nano setup.py
```

```python
entry_points={
    "console_scripts": [
        "service = py_srvcli.service_member_function:main",
        "client = py_srvcli.client_member_function:main",
    ],
},
```

```bash
cd "$BASIC_WS"
python3 -m py_compile src/py_srvcli/py_srvcli/*.py
colcon build --packages-select py_srvcli
```

A/B/C에서 공통 환경, 동일 BASIC_WS 및 `source "$BASIC_WS/install/local_setup.bash"`를 적용합니다. C에서 `ros2 pkg executables py_srvcli`로 두 진입점을 확인합니다.

**A — 서버 시작:**

```bash
ros2 run py_srvcli service
```

**B — 클라이언트:**

```bash
ros2 run py_srvcli client
```

예상: B에서 `[INFO] ... [add_client]: 5`와 유사한 로그를 출력하고 종료합니다. A는 요청 대기를 지속합니다. A에 로그가 없더라도 정상일 수 있습니다. C에서 독립 CLI 요청으로 같은 서비스를 검증합니다(워크북 추가 확인).

```bash
ros2 service type /add_two_ints
ros2 service call /add_two_ints example_interfaces/srv/AddTwoInts \
  "{a: 7, b: 8}"
```

예상: `example_interfaces/srv/AddTwoInts`, `sum=15`에 해당하는 응답. 서비스는 여러 요청을 처리할 수 있습니다.

```text
B: Client ── Request(a=2,b=3) ──> A: Server
B: Future <── Response(sum=5) ─── A: add() callback
B: main의 spin으로 응답 처리 -> result 읽기 -> 종료
```

## 06-5. 장애 실험 및 마무리 (5분)

A를 Ctrl+C로 종료합니다. C에서 `ros2 service list`를 확인하여 `/add_two_ints` 서버가 사라질 때까지 발견 갱신을 기다립니다. B에서 다시 `ros2 run py_srvcli client`를 실행합니다. 예상: 약 5초의 서버 발견 제한시간 이후 `RuntimeError: service unavailable`, 0이 아닌 종료 상태(실제 시간은 환경에 따라 다름). 바로 `echo $?`로 확인합니다. 다시 A에서 서버를 실행하고 B에서 클라이언트를 실행해 5 응답 복구를 확인한 뒤 A를 종료합니다. 응답 타임아웃을 재현하려고 서버 코드에 임의 지연을 넣지는 않습니다.

**선택 심화:** client의 요청을 a=10, b=20으로 수정하고 새 underlay 셸에서 패키지를 재빌드합니다. 동일 overlay를 source한 뒤 A/B를 실행하여 30 응답을 검증합니다. 기존 결과와 구분합니다.

**제출:** 두 Python 파일, setup.py 수정 부분, 정상 5/CLI 15 응답, 서버 부재 오류 및 복구 결과. **완료 조건:** 정상 요청과 응답을 확인하고 모든 프로세스를 종료합니다. `ps -eo pid,comm,args`로 자신의 실습 프로세스 잔류 여부를 점검합니다.

---

# 7. 실습 오류 해결 및 Ch09 연결

| 오류·현상 | 먼저 확인할 것 | 해결 방향 |
|---|---|---|
| ros2: command not found | `echo "$ROS_DISTRO"` | Jazzy setup source, 설치 확인 |
| AMENT_TRACE_SETUP_FILES unbound | Bash nounset | `set +u` 후 source |
| TurtleSim 창 없음 | `echo "$DISPLAY"` | WSLg 및 GUI 세션 확인 |
| Topic 목록 비어 있음 | 실행 중인 노드, Domain | 동일 로컬 발견 환경, 노드 실행 확인 |
| 목록은 있으나 수신 없음 | 타입·QoS·발행 상태 | `info -v`, `echo`, 실행 로그 확인 |
| package not found | `ros2 pkg list`, overlay | 빌드 성공 후 install/local_setup.bash |
| executable not found | `ros2 pkg executables` | setup.py entry point, setup.cfg, 재빌드 |
| ModuleNotFoundError | 의존성, 모듈 경로 | package.xml, 파일명, Jazzy Python 확인 |
| SyntaxError / IndentationError | 오류 줄 번호 | 공백 4칸, py_compile로 재검사 |
| service unavailable | 서비스 목록/서버 상태 | A 서버 시작, 같은 이름/타입/Domain |
| response timeout | 서버 및 클라이언트 로그 | 제한시간과 실행 경계 점검, 성공으로 기록 금지 |

## 실습 이후 Ch09에서 해결할 문제 (B64–B65)

| 기초 실습에서 확인한 것 | Ch09 본 실습에서 확인할 것 |
|---|---|
| Topic 발견과 수신 | D04: 구독 등록과 Executor 등록은 왜 다른가? |
| Timer 0.5초와 수신 hz | D06/D07: 긴 Callback이 제어 간격에 미치는 영향 |
| 두 구독자·동시 실행 | D08: 공유 상태의 갱신 손실과 Mutex |
| Future 외부 대기 | D09: 콜백 내부 대기가 응답 처리를 막는 경우 |
| Goal·Feedback·Result | 후속 Action 학습 및 상태 관리와 연결 |

기초 예제는 ROS 통신과 패키지 개발 경험을 쌓는 데 목적이 있습니다. Ch09 R11/R12의 Gazebo 실험 코드를 이 workspace와 섞어 빌드하거나 안전 가드를 변경하지 않습니다. Ch09 본 실습은 [기존 학생용 저장소](https://github.com/silverbjin/ROS2_Executor_Lab/tree/main/student/ch09)의 SETUP 및 STUDENT_LAB_GUIDE를 사용합니다. 이 워크북의 신규 예제는 해당 저장소에 게시되지 않았습니다.

## 8. 제출 기록표와 자기 점검

| 실습 | 결과(PASS/FAIL/NOT_RUN) | 증거(로그/파일/화면) | 내 설명·한계 |
|---|---|---|---|
| B-LAB00 | | | |
| B-LAB01 | | | |
| B-LAB02 | | | |
| B-LAB03 | | | |
| B-LAB04 | | | |
| B-LAB05 | | | |
| B-LAB06 | | | |

제출 폴더에는 4개 Python 코드, 수정한 setup.py 두 개, YAML, 빌드 로그와 실행 로그/화면, 기록표를 보관합니다. 본인의 실제 관찰과 교재의 예상 출력을 구분합니다. 경로나 로그에 포함된 개인정보·인증정보는 제출 전 제거합니다. 제출 경로는 강사가 안내합니다.

### 이해 확인 질문 (정답을 그대로 제공하지 않음)

1. Node와 Package, Process의 차이를 예로 설명해 보세요.
2. Turtlesim에서 명령 Topic과 위치 Topic의 발행 방향은 각각 무엇인가요?
3. Topic이 발견되지만 Callback이 실행되지 않을 수 있는 이유는 무엇인가요?
4. 새 거북이 생성, 연속 위치 정보, 배경색 설정, 장기 회전 목표에 각각 어떤 인터페이스를 선택하나요?
5. `colcon build` 후 왜 새 터미널에서 overlay를 source해야 하나요?
6. Timer 주기 0.5초와 실제 수신 주파수는 언제 다를 수 있나요?
7. `call_async()`가 Future를 반환한다는 것과 응답 처리가 완료되었다는 것의 차이는 무엇인가요?
8. 실습 실패 시 확인한 증거와 다음 진단 행동은 무엇인가요?

## 9. 근거 및 검수 범위

**권위 자료:** 첨부된 `CH09_ROS2_Basic_Jazzy_KO.pptx` 65장(B01–B65). 모든 실습은 위 슬라이드 범위에 대응합니다. 코드 조각을 전체 파일로 결합했고, 측정·오류 재현·제출 양식 및 취소 관찰은 학생 학습을 위한 보강 활동입니다. 원본 목차의 RViz2, URDF, MoveIt 2, Launch, 웹캠/Arduino, Gazebo 이동 응용은 구현 범위에 포함하지 않습니다.

공식 참고 자료 (Jazzy 기준):

- [1] [ROS 2 Jazzy Ubuntu 설치](https://docs.ros.org/en/jazzy/Installation/Ubuntu-Install-Debs.html)
- [2] [Jazzy Tutorials (CLI, Workspace, Package, Pub/Sub, Service/Client)](https://docs.ros.org/en/jazzy/Tutorials.html)
- [3] [Understanding actions](https://docs.ros.org/en/jazzy/Tutorials/Beginner-CLI-Tools/Understanding-ROS2-Actions/Understanding-ROS2-Actions.html)
- [4] [Understanding services](https://docs.ros.org/en/jazzy/Tutorials/Beginner-CLI-Tools/Understanding-ROS2-Services/Understanding-ROS2-Services.html)
- [5] [Creating a package](https://docs.ros.org/en/jazzy/Tutorials/Beginner-Client-Libraries/Creating-Your-First-ROS2-Package.html)
- [6] [Executors](https://docs.ros.org/en/jazzy/Concepts/Intermediate/About-Executors.html)
- [7] [Gazebo Harmonic ROS 설치](https://gazebosim.org/docs/harmonic/ros_installation/)

**검수 범위:** PPTX 65장 직접 대조, 워크북의 Python 파일 4/4 AST 문법 검사 PASS 및 Bash 코드 블록 40/40 bash -n 구문 검사 PASS. 실제 새 ROS 2 런타임/colcon 빌드/신규 PC 설치 및 전체 수업 리허설은 NOT_RUN. 기존 Ch09 실측 합격을 이 신규 예제의 합격으로 전용하지 않습니다. 출력·시간은 예상 또는 권장 조건으로 표시했습니다.
