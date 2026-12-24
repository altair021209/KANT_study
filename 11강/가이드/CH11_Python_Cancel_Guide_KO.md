# CH11 훈련생 실습 가이드
## ROS 2 Jazzy에서 Service, Action, Parameter 구현하기

Ubuntu 24.04 네이티브 환경과 Bash를 사용합니다. 한 PC에서 터미널 A는 서버, B는 클라이언트로 씁니다. 로봇이나 시뮬레이터는 필요하지 않습니다. 기본 실습은 통신과 계산을 다루며 실제 모터를 구동하지 않습니다.

실습을 마치면 요청이 전송됐는지, 목표가 실제로 종료됐는지, 새 설정이 계산에 반영됐는지를 각각 로그에서 찾아 설명할 수 있어야 합니다.

## 1. 압축 해제부터 빌드까지 · 슬라이드 1~3

1. 강의 자료에서 **CH11_Python_Cancel_WS.zip**을 내려받습니다. 파일 이름을 그대로 유지하고 홈의 다운로드 폴더에 둡니다. ZIP 안에 같은 가이드가 README.md로 포함되어 있습니다.
2. ROS 2 Jazzy와 apt 저장소가 이미 설치된 PC에서 새 터미널 A를 엽니다. 가상환경은 해제합니다. 이전 실습을 열어 둔 터미널을 재사용하면 다른 패키지를 찾을 수 있습니다.
3. 아래 블록 전체를 한 번에 실행합니다. 기존 ~/ch11_ws가 있으면 덮어쓰지 않고 멈춥니다. 구버전은 기존 폴더를 별도 이름으로 보관하고 새 ZIP을 풀어 주세요. 또는 이미 이번 파일을 풀었다면 아래의 재빌드 명령을 사용하세요.

```bash
(
  set -e
  test -f /opt/ros/jazzy/setup.bash || { echo "ROS 2 Jazzy 설치를 먼저 확인하세요"; exit 1; }
  archive="$HOME/Downloads/CH11_Python_Cancel_WS.zip"
  for folder in "$(xdg-user-dir DOWNLOAD 2>/dev/null || true)" "$HOME/다운로드" "$HOME/Downloads" "$HOME"; do
    if [ -f "$folder/CH11_Python_Cancel_WS.zip" ]; then archive="$folder/CH11_Python_Cancel_WS.zip"; break; fi
  done
  test -f "$archive" || { echo "ZIP 파일을 홈 폴더에 저장하세요"; exit 1; }
  test ! -e "$HOME/ch11_ws" || { echo "기존 ch11_ws를 확인하세요"; exit 1; }
  sudo apt update
  sudo apt install -y unzip python3-colcon-common-extensions python3-pytest \
    ros-jazzy-ros-base ros-jazzy-example-interfaces ros-jazzy-action-msgs \
    ros-jazzy-action-tutorials-interfaces ros-jazzy-action-tutorials-py \
    ros-jazzy-action-tutorials-cpp ros-jazzy-rosidl-default-generators \
    ros-jazzy-rosidl-default-runtime ros-jazzy-ament-cmake
  unzip -q "$archive" -d "$HOME"
  source /opt/ros/jazzy/setup.bash
  cd ~/ch11_ws
  colcon list
  colcon build --symlink-install
)
```

**빌드 확인** — ch11_interfaces와 ch11_lab 두 패키지가 모두 성공해야 합니다. 첫 번째 패키지는 .action 정의에서 사용할 타입을 생성합니다. 두 번째 패키지는 생성된 타입을 가져오기 때문에 package.xml에 의존성을 선언했습니다.

### 새 터미널마다 실행

빌드가 끝나면 터미널 A와 새로 연 B에서 각각 아래 명령을 실행합니다. 설치 환경을 불러와야 현재 셸이 새 패키지를 찾습니다. 두 창의 도메인 값이 같아야 합니다.

```bash
source /opt/ros/jazzy/setup.bash
source ~/ch11_ws/install/setup.bash
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
cd ~/ch11_ws
echo "$ROS_DISTRO / ${ROS_DOMAIN_ID:-0}"
ros2 pkg prefix ch11_lab
ros2 pkg executables ch11_lab
ros2 interface show example_interfaces/srv/AddTwoInts
ros2 interface show action_tutorials_interfaces/action/Fibonacci
ros2 interface show ch11_interfaces/action/Fibonacci
```

**코드 읽는 순서** — ~/ch11_ws/src/ch11_lab/ch11_lab 폴더를 엽니다. 실행 이름과 같은 파일에서 main → 생성자 → 콜백 순서로 읽습니다. setup.py의 console_scripts가 실행 이름을 main에 연결합니다. 클래스는 통신 객체와 동작을 관리하고 main은 생성, 실행, 종료를 담당합니다.

| 실행 이름 | Node 상속 클래스 | 먼저 읽을 메서드와 이유 |
|---|---|---|
| add_server | AddServer | on_request에서 요청마다 독립적인 응답을 채웁니다. |
| add_client | AddClient | run에서 서버 발견 실패와 전송 후 시간 초과를 구분합니다. |
| fib_server | FibonacciServer | check에서 실행 여부를 정하고 execute에서 수열을 만듭니다. |
| fib_client | FibonacciClient | run에서 수락 응답과 최종 결과를 따로 기다립니다. |
| control_node | ControlNode | validate에서 변경 가능 여부를 검사하고 tick에서 저장값을 읽습니다. |

실행 이름 다섯 개가 보이면 다음으로 넘어갑니다. 아직 서버를 실행하지 않았어도 타입은 조회할 수 있습니다. 아래 출력과 수치는 별도 표시가 없으면 코드에서 예상한 값입니다.

## 2. Service로 요청과 응답 확인하기 · 슬라이드 2~9

터미널 A에서 서버를 시작합니다.

```bash
ros2 run ch11_lab add_server
```

A에 Ready가 보이면 터미널 B에서 요청합니다. 셸에서 그대로 입력할 수 있도록 작은따옴표를 사용했습니다.

```bash
ros2 service list -t
ros2 service call /ch11/lesson/add_two_ints example_interfaces/srv/AddTwoInts '{a: 3, b: 4}'
ros2 run ch11_lab add_client -2 5
```

첫 요청의 응답은 sum이 7이고 다음 요청의 출력은 sum = 3입니다. A가 입력을 읽고 계산하는 위치는 add_server.py의 on_request입니다. B에서 응답을 처리하는 위치는 add_client.py의 run입니다. 클라이언트는 각 입력을 −1000부터 1000까지로 제한합니다. CLI를 사용할 때도 작은 정수를 사용하세요.

1. A에서 Ctrl+C로 서버를 종료합니다.
2. B에서 `ros2 run ch11_lab add_client 3 4`를 실행합니다. 같은 이름의 다른 서버가 없으면 탐색 제한 시간 이후 not_ready가 출력됩니다. 이때는 요청을 보내지 않습니다.
3. A에서 `ros2 run ch11_lab add_server`로 서버를 다시 시작합니다. Ready가 나오면 B에서 같은 명령을 재실행해 sum = 7을 확인합니다.
4. A에서 서버를 종료한 뒤 다음 단계로 넘어갑니다.

이 실습 클라이언트의 종료 코드 2는 정상 인자를 준 경우 서버 탐색 실패, 3은 전송한 뒤 응답 대기 만료, 4는 응답 처리 오류입니다. 종료 코드는 실행 직후 B에서 `echo $?`로 확인합니다. 응답 대기를 중단해도 서버 작업은 계속될 수 있습니다.

## 3. Action 공식 서버에서 진행 정보 관찰하기 · 슬라이드 10~17

터미널 A에서 서버를 실행하고 그대로 둡니다.

```bash
ros2 run action_tutorials_py fibonacci_action_server --ros-args -r __ns:=/ch11/lesson
```

터미널 B에서 목표를 보냅니다.

```bash
ros2 action list -t
ros2 action info /ch11/lesson/fibonacci
ros2 action send_goal /ch11/lesson/fibonacci action_tutorials_interfaces/action/Fibonacci "{order: 8}" --feedback
```

수락한 UUID를 기록하고 마지막 부분 수열과 결과를 구분하세요. 기존 CH11 M05A에서는 피드백 7회와 결과 [0, 1, 1, 2, 3, 5, 8, 13, 21], SUCCEEDED를 관측했습니다. 수신 횟수는 실행 조건에 따라 달라질 수 있습니다. **B의 작업이 끝난 뒤 A에서 Ctrl+C로 서버를 종료**하세요. 각 단계마다 같은 이름의 서버를 하나만 둡니다.

## 4. Action의 Python 코드 확인하기 · 슬라이드 18~23

터미널 A에서 실행합니다.

```bash
ros2 run ch11_lab fib_server
```

A에 Ready가 나오면 터미널 B에서 실행합니다. 각 명령의 출력이 끝난 뒤 다음 줄로 넘어가세요.

```bash
ros2 run ch11_lab fib_client --order 8
ros2 run ch11_lab fib_client --order 0
ros2 run ch11_lab fib_client --order 1
```

| 입력 | 코드로 예측한 결과 | 찾아볼 코드 |
| --- | --- | --- |
| 8 | 성공 상태 4, 마지막 항 21 | execute의 범위와 publish_feedback |
| 0 | REJECTED, 클라이언트 종료 코드 2 | check가 정한 1~20 범위와 handle.accepted |
| 1 | 피드백 없이 성공 상태 4, 결과 [0, 1] | 빈 range(1, 1)과 succeed |

fib_server.py는 한 번에 목표 하나를 다루는 수업용 코드입니다. 실행 루프가 쉬는 동안 다른 스레드에서 취소 요청을 수락할 수 있습니다. 실습에서 정한 숫자와 대기 시간은 ROS 2 기본값을 뜻하지 않습니다. B가 끝난 뒤 **A에서 Ctrl+C로 이 서버를 종료**하세요.

## 5. Action에서 현재 목표 하나만 취소하기 · 슬라이드 24~28

터미널 A에서 실습용 Python 서버를 실행합니다. 공식 예제 서버는 먼저 종료하세요.

**코드를 따라가는 순서**

1. fib_server.py의 main에서 MultiThreadedExecutor에 스레드 두 개를 지정합니다. ReentrantCallbackGroup은 콜백 동시 실행을 허용합니다. 두 스레드를 모두 점유하지 않도록 한 번에 목표 하나만 실습하세요. 동시 목표를 강제로 제한하는 코드는 없습니다.
2. cancel이 CancelResponse.ACCEPT를 반환하면 서버가 취소 처리를 시작합니다. 이때 클라이언트는 취소 응답에서 요청한 UUID를 확인합니다.
3. execute에서 매 항 계산 전과 마지막 대기 후 is_cancel_requested를 검사합니다. 대기 중에는 다음 확인 시점까지 지연될 수 있습니다. 마지막 확인 직후에 취소가 도착하면 성공이 먼저 기록될 수도 있습니다.
4. 취소를 확인하면 부분 수열을 담고 handle.canceled()로 상태를 정한 뒤 결과를 반환합니다. return으로 빠져나가므로 succeed()를 호출하지 않습니다.
5. 네 번째 피드백 직후 다음 항을 계산하기 전에 취소하면 부분 결과는 [0, 1, 1, 2, 3, 5]입니다. 실제 종료 판정에는 UUID와 상태를 사용하세요.

```bash
ros2 run ch11_lab fib_server
```

터미널 B에서 아래 명령으로 목표를 보냅니다.

```bash
ros2 run ch11_lab fib_client --order 8 --cancel
```

fib_client.py는 네 번째 피드백을 받았을 때 결과가 아직 도착하지 않았다면 현재 목표 핸들로 취소를 요청합니다. 성공적으로 취소한 경우에는 return_code 0, UUID matched True, Status 5 CANCELED를 확인할 수 있습니다. 실행 시점에 따라 부분 수열 길이가 달라집니다. 결과가 먼저 오면 최종 상태를 그대로 기록하세요. 터미널 B의 Ctrl+C는 이 실습의 취소 명령을 대신하지 않습니다.

- 상태를 별도로 관찰하려면 1단계의 환경을 설정한 터미널 C에서 B보다 먼저 `ros2 topic echo /ch11/lesson/fibonacci/_action/status`를 실행하세요. UUID를 대조합니다. 모든 중간 상태가 관찰된다고 보장할 수 없습니다.
- 서버가 없다는 메시지가 나오면 양쪽의 환경과 Action 이름, 타입, 서버 개수를 대조하세요. 결과 대기가 끝나도 서버 작업이 계속될 수 있습니다.
- 실습 클라이언트 종료 코드 0은 해당 모드의 기대 조건 충족, 1은 처리한 대기 오류, 2는 목표 거부 또는 인자 오류, 3은 다른 종료 상태 또는 취소 확인 실패입니다. Action 상태 번호와 별개입니다.

## 6. 직접 정의한 Action 타입으로 같은 코드 재사용하기 · 슬라이드 29~32

실습용 Python 서버와 상태 관찰 명령을 Ctrl+C로 종료합니다. src/ch11_interfaces/action/Fibonacci.action을 엽니다. 두 구분선이 나누는 순서는 Goal, Result, Feedback입니다. 전송 순서와 파일 정의 순서를 혼동하지 마세요.

터미널 A에서 실습 서버를 실행합니다.

```bash
ros2 run ch11_lab fib_server --custom
```

터미널 B에서 타입을 확인하고 요청합니다.

```bash
ros2 action list -t
ros2 interface show ch11_interfaces/action/Fibonacci
ros2 run ch11_lab fib_client --custom --order 8
```

/ch11/lesson/fib_custom의 타입이 ch11_interfaces/action/Fibonacci인지 확인합니다. 최종 상태 4와 마지막 항 21을 예상합니다. types_lab.py의 select_action은 이름과 타입을 한 쌍으로 반환합니다. self.kind.Goal(), Feedback(), Result()가 같은 타입을 사용하므로 계산 코드의 복사본을 만들 필요가 없습니다.

**직접 만든 타입에서도 취소하기** — A는 그대로 두고 B에서 실행하세요.

```bash
ros2 run ch11_lab fib_client --custom --order 8 --cancel
```

기본 타입과 같은 방식으로 UUID 일치 및 최종 상태 5를 확인하세요.

**실패를 재현해 보기** — 다른 공식 서버가 없는 상태에서 B에서만 --custom을 빼고 실행합니다. 기본 경로 fibonacci를 찾으므로 발견에 실패합니다. 다시 양쪽 옵션을 맞춰 성공을 확인하세요. A에서 Ctrl+C로 종료합니다.

## 7. Parameter를 바꾸고 계산에 적용되는지 확인하기 · 슬라이드 33~39

기존 Python 서버가 실행 중이면 터미널 A에서 종료합니다. 터미널 A와 B는 모두 1단계 환경을 사용합니다. 빌드한 터미널을 재사용했다면 `cd ~/ch11_ws`로 돌아옵니다.

터미널 A에서 다음 명령을 실행합니다.

```bash
ros2 run ch11_lab control_node
```

희망 속도는 1.0 m/s입니다. A가 주기적으로 출력하는 applied는 모터로 보내지 않는 계산값입니다. B에서 아래 명령을 한 줄씩 실행합니다. **각 set 이후 다음 applied 로그를 확인하고 나서** 다음 명령을 실행하세요.

```bash
NODE=/ch11/lesson/control_node
ros2 param list "$NODE"
ros2 param get "$NODE" max_speed
ros2 param set "$NODE" max_speed 0.5
ros2 param get "$NODE" max_speed
ros2 param set "$NODE" max_speed 1.5
ros2 param get "$NODE" max_speed
```

| 단계 | B에서 확인할 응답 | get으로 읽은 설정값 | A의 다음 applied 값 |
| --- | --- | --- | --- |
| 시작 | 기본값 선언 | 0.8 | 0.8 m/s |
| 0.5 입력 | 수락 | 0.5 | 0.5 m/s |
| 1.5 입력 | 거부 | 0.5 | 0.5 m/s |

실행 직후 종료 코드만 보면 거부를 놓칠 수 있습니다. set 출력의 성공 여부와 거부 사유, get 값, A의 로그를 함께 확인하세요. 노드가 기본으로 제공하는 원격 조회·변경 서비스는 B에서 `ros2 service list -t`로 확인할 수 있습니다.

**실험 과제** — A에서 Ctrl+C를 누른 뒤 control_node.py의 tick 함수에서 desired를 0.3으로 바꾸고 저장하세요. 다시 실행한 뒤 상한을 0.8에서 0.5로 낮추면 계산 결과는 둘 다 0.3입니다. 원인은 min(희망 속도, 상한)에서 더 작은 값이 유지되기 때문입니다. 실험 뒤에는 1.0으로 복원하세요.

실습용 노드는 재시작할 때 초기값 0.8을 사용합니다. 설정을 파일로 저장하지 않으며 시작 인수의 상한 재정의도 받지 않습니다. 수업을 마칠 때 A에서 Ctrl+C를 누릅니다.

## 8. 수정과 검증

**재사용 과제** — 서버를 종료한 뒤 A에서 아래 명령으로 서비스 이름만 변경합니다. B에서 기존 이름과 새 이름을 차례로 호출합니다. 같은 이름의 다른 서버가 없다면 첫 호출은 발견 실패, 둘째는 합 7이 예상됩니다. 소스 코드를 복사하지 않고도 대상을 바꿀 수 있는 이유를 상대 이름과 ROS 인자 처리에서 찾아보세요.

```bash
# A
ros2 run ch11_lab add_server --ros-args -r add_two_ints:=sum_demo
```

```bash
# B
ros2 run ch11_lab add_client 3 4
ros2 run ch11_lab add_client 3 4 --ros-args -r add_two_ints:=sum_demo
```

A를 종료합니다. 클라이언트의 run은 독립 실행용으로 내부에서 spin을 호출합니다. 이미 실행 중인 콜백에서 이 메서드를 중첩 호출하면 응답 처리가 막힐 수 있습니다. 다른 노드에 결합할 때는 Future에 완료 콜백을 등록하고 현재 콜백을 끝내세요.

### 재빌드와 단위 테스트

.action, 패키지 설정, 실행 이름을 수정했다면 새 터미널에서 실행합니다. 테스트는 서비스 계산, 목표 범위, 두 타입의 수열과 발행 횟수, 파라미터 검증과 두 타입의 취소 시점 세 가지를 점검합니다. 실제 통신은 2~7단계로 별도 확인합니다.

```bash
source /opt/ros/jazzy/setup.bash
cd ~/ch11_ws
colcon build --symlink-install &&
source install/setup.bash &&
colcon test --packages-select ch11_lab --event-handlers console_direct+ &&
colcon test-result --verbose
```

테스트가 수집됐고 실패와 오류가 모두 0인지 확인합니다. 변경한 노드를 재시작하세요. 새 터미널은 1단계의 환경을 다시 설정합니다.

| 증상 | 확인할 사항 |
|---|---|
| Package not found | 설치 환경을 불러온 뒤 ros2 pkg prefix ch11_lab 경로를 확인합니다. |
| 서버를 찾지 못함 | 두 창의 ROS_DOMAIN_ID, 네임스페이스, --custom 여부, 서버의 Ready 출력을 비교합니다. |
| 취소가 거부됨 | ros2 action info /ch11/lesson/fibonacci에서 서버 수를 확인하고 5단계 Python 서버 하나만 실행합니다. |
| 설정을 바꿔도 값이 같음 | set 응답과 get 값을 비교하고 desired가 상한보다 작은지 확인합니다. |
| 빌드 실패 | 첫 번째 실패 패키지의 첫 오류를 확인합니다. 생성 타입이 없으면 ch11_interfaces부터 확인합니다. |

### 실습 기록표

| 실험 | 기록할 내용 | 내 관측값과 설명 |
|---|---|---|
| Service | 정상 합과 서버 종료 후 요청 전송 여부 | |
| Action | order 8의 UUID, 피드백 횟수, 최종 상태와 마지막 항 | |
| 경계값 | order 0과 1에서 피드백이 없는 서로 다른 이유 | |
| 취소 | return_code, UUID 일치 여부, 최종 상태 | |
| 사용자 타입 | 옵션 유무에 따른 이름과 타입 차이 | |
| Parameter | 0.5와 1.5 각각의 응답, 저장값, applied | |

## 참고 자료

- [Jazzy AddTwoInts.srv](https://github.com/ros2/example_interfaces/blob/jazzy/srv/AddTwoInts.srv)
- [Jazzy 서비스 클라이언트](https://github.com/ros2/rclpy/blob/jazzy/rclpy/rclpy/client.py)
- [ROS 2 파라미터 설계](https://design.ros2.org/articles/ros_parameters.html)
- [Jazzy 파라미터 서비스 구현](https://github.com/ros2/rclpy/blob/jazzy/rclpy/rclpy/parameter_service.py)

- [ROS 2 Actions 설계 문서](https://design.ros2.org/articles/actions.html)
- [ROS 2 Jazzy 공식 예제와 인터페이스](https://github.com/ros2/demos/tree/jazzy/action_tutorials)
- [Jazzy rclpy Action 코드](https://github.com/ros2/rclpy/tree/jazzy/rclpy/rclpy/action)
- [Jazzy action_msgs](https://github.com/ros2/rcl_interfaces/tree/jazzy/action_msgs)
- [Jazzy 인터페이스 만들기](https://docs.ros.org/en/jazzy/Tutorials/Intermediate/Creating-an-Action.html)

기존 실행 기록은 CH11 학생용 강의록과 강사용 학습서에서 가져왔습니다. 새 실습 코드의 예상 출력은 코드 경로를 기준으로 설명했습니다. 이 자료 제작 과정에서 ROS 2 노드를 새로 실행하지 않았습니다.
