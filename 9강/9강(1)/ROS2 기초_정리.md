# 9강 · ROS 2 기초 (Jazzy)

ROS 2(Robot Operating System 2)는 로봇 애플리케이션 개발을 위한 오픈소스 라이브러리와 도구 모음이다. Ubuntu 같은 운영체제 위에서 동작한다.

> **핵심** — 센서 읽기, 주행 제어 같은 기능을 노드로 나누고, 공통 인터페이스로 연결한다.

## 1. 기본 구성 요소

| 용어 | 역할 |
| --- | --- |
| 패키지(Package) | 코드, 설정, 인터페이스 등을 묶어 빌드하고 배포하는 단위 |
| 노드(Node) | 로봇의 특정 기능을 담당하는 논리 단위. 한 프로세스에서 여러 노드를 실행할 수 있음 |
| 메시지(Message) | 필드 이름과 타입으로 구성된 데이터 구조. 배열이나 다른 메시지도 포함 가능 |
| 파라미터(Parameter) | 배경색, 제어 주기처럼 각 노드가 관리하는 설정값. 노드가 허용하면 실행 중에도 변경 가능 |
| colcon | 패키지 간 의존성을 고려해 빌드 순서를 조율하는 도구 |

기능을 분리하면 센서와 제어 코드를 독립적으로 개발할 수 있다. 동작을 확인할 때는 로그를 추적하거나 노드 간 연결과 센서 데이터를 시각화한다.

## 2. 노드 간 통신

| 방식 | 언제 쓰나? | turtlesim 예시 |
| --- | --- | --- |
| **Topic** | 데이터를 계속 주고받을 때 | 거북이의 현재 위치를 계속 받아 보기 |
| **Service** | 한 번 요청하고 결과를 받을 때 | 거북이가 그린 선 지우기 |
| **Action** | 진행 상황을 확인하거나 작업을 취소할 때 | 목표 방향까지 회전하면서 남은 각도 확인하기 |

### Topic · 발행과 구독

**발행자(Publisher) → 토픽 → 구독자(Subscriber)**

- 발행자는 이름과 메시지 타입이 정해진 토픽에 데이터를 보낸다.
- 구독자는 메시지를 받으면 콜백(Callback) 함수에서 데이터를 처리할 수 있다.
- 한 토픽에 여러 발행자와 구독자가 참여할 수 있다. 메시지는 발행자에서 구독자 방향으로 흐른다.
- 발행자는 구독자의 처리 결과를 기다리지 않는다. 발행 주기와 종료 시점은 프로그램이 정한다.

### Service · 요청과 응답

**클라이언트(Client) → 요청(Request) → 서버(Server) → 응답(Response) → 요청한 클라이언트**

> 다른 노드에 구현된 함수를 호출하고 반환값을 받는 것과 비슷하다.

- 여러 클라이언트가 같은 서비스에 요청할 수 있다. 서버는 각 요청을 처리하고 해당 클라이언트에 응답한다.
- 하나의 서비스 타입에 요청과 응답의 데이터 구조가 모두 정의된다.
- 비동기로 호출하면 응답을 기다리는 동안 다른 작업을 하거나 추가 요청을 보낼 수 있다.
- 배터리 잔량 조회, 모터 활성화, 센서 초기화처럼 짧게 끝나는 작업에 적합하다.

### Action · 목표와 진행 상황, 결과

Action은 Service와 Topic을 조합해 오래 걸리는 작업을 관리한다.

1. **목표(Goal)** — 클라이언트가 목표를 보내면 서버가 수락 여부를 알린다.
2. **피드백(Feedback)** — 서버가 작업 중에 남은 거리나 각도 같은 진행 정보를 보낸다.
3. **결과(Result)** — 작업이 끝나면 클라이언트가 최종 상태와 결과를 받는다.

클라이언트는 작업 도중 취소를 요청할 수 있고, 서버는 취소 요청의 수락 여부를 응답한다.

## 3. ROS 2 CLI · turtlesim 실습

각 터미널에서 먼저 `source /opt/ros/jazzy/setup.bash`를 실행한다. 첫 번째 터미널에서 시뮬레이터를 켜 두고, 두 번째 터미널에서 아래 명령을 실행한다.

```bash
ros2 run turtlesim turtlesim_node
```

### 목록과 인터페이스 확인

| 확인할 내용 | 명령어 |
| --- | --- |
| 실행 중인 노드 | `ros2 node list` |
| 특정 노드의 통신 인터페이스 | `ros2 node info /turtlesim` |
| 토픽 목록과 타입 | `ros2 topic list -t` |
| 서비스 목록과 타입 | `ros2 service list -t` |
| 특정 서비스의 타입 | `ros2 service type /clear` |
| 액션 목록과 타입 | `ros2 action list -t` |
| 메시지의 필드와 타입 | `ros2 interface show geometry_msgs/msg/Twist` |

### Topic · 위치 읽기와 속도 발행

```bash
# 현재 위치를 한 번만 출력
ros2 topic echo /turtle1/pose --once

# 초당 한 번씩 속도 명령을 발행 (Ctrl+C로 발행 종료)
ros2 topic pub --rate 1 /turtle1/cmd_vel \
  geometry_msgs/msg/Twist \
  "{linear: {x: 1.0}, angular: {z: 0.8}}"
```

### Service · 화면에 그려진 선 지우기

```bash
ros2 service call /clear std_srvs/srv/Empty '{}'
```

`Empty`는 요청과 응답에 데이터 필드가 없는 서비스 타입이다. 전달할 값이 없어도 요청과 응답은 오간다.

### Action · 목표 방향으로 회전하기

```bash
ros2 action send_goal /turtle1/rotate_absolute \
  turtlesim/action/RotateAbsolute \
  "{theta: 1.57}" --feedback
```

목표 방향은 약 90도(1.57 rad)다. `--feedback` 옵션으로 회전 중 남은 각도를 확인한다.

### 선택 실습 · 노드 이름 변경

첫 번째 터미널에서 기존 시뮬레이터를 종료하고 아래 명령으로 다시 실행한다.

```bash
ros2 run turtlesim turtlesim_node --ros-args -r __node:=my_turtle
```

노드 이름은 `/my_turtle`로 바뀌지만 토픽 이름은 `/turtle1/cmd_vel`로 유지된다.

## 4. Python 패키지 만들기

**전체 흐름** — 기본 환경 불러오기 → 작업 공간 만들기 → 패키지 생성 → 코드와 실행 이름 연결 → 빌드 → 실행

### ① 기본 환경 불러오기 (Underlay)

```bash
source /opt/ros/jazzy/setup.bash
```

`source`는 현재 셸에서 스크립트를 실행한다. 여기서는 설치된 ROS 2 Jazzy의 명령어와 패키지를 찾을 수 있도록 환경 변수를 설정한다.

> 필기에 있던 `set +u`는 값이 없는 변수를 참조할 때 오류를 내는 Bash 옵션을 끈다. 일반적인 터미널에서는 생략해도 된다.

### ② 워크스페이스와 src 만들기

```bash
export BASIC_WS="$HOME/ch09_basic_ws"
mkdir -p "$BASIC_WS/src"
cd "$BASIC_WS/src"
```

- **워크스페이스**는 소스와 빌드 결과물을 함께 관리하는 프로젝트 폴더다.
- **src/**는 패키지 원본을 모아 두는 폴더다. 여기서는 `~/ch09_basic_ws/src`를 가리킨다.
- **BASIC_WS**는 긴 경로를 줄여 쓰려고 정한 셸 변수다. 별도로 연 터미널에서는 다시 설정한다.

### ③ 패키지 생성

```bash
ros2 pkg create --build-type ament_python \
  --license Apache-2.0 --node-name my_node my_package_py
```

마지막 인자 `my_package_py`는 패키지 이름이다. `--license`와 `--node-name`은 선택 옵션이다. 여기서는 `--node-name my_node`를 지정했으므로 샘플 코드와 실행 항목도 함께 생성된다.

**빌드 전**에도 다음 파일이 존재한다. 주요 파일만 표시했다.

```text
ch09_basic_ws/
└── src/
    └── my_package_py/          ← ROS 2 패키지
        ├── package.xml         ← 이름, 버전, 의존성
        ├── setup.py            ← 설치할 파일과 실행 항목
        ├── setup.cfg           ← 실행 스크립트 설치 경로
        ├── resource/
        └── my_package_py/      ← Python에서 import하는 패키지
            ├── __init__.py
            └── my_node.py      ← 실제 노드 코드
```

**왜 같은 이름의 폴더가 두 번 나올까?** 바깥 폴더는 ROS 2가 패키지 정보를 찾는 곳이고, 안쪽 폴더는 Python이 모듈을 찾는 곳이다.

### ④ 코드와 실행 이름 연결

`setup.py`의 `setup(...)` 안에서 다음과 같은 `entry_points` 항목을 찾을 수 있다.

```python
entry_points={
    'console_scripts': [
        'my_node = my_package_py.my_node:main',
    ],
},
```

`ros2 run my_package_py my_node`를 입력하면 다음 순서로 실행된다.

| 표기 | 의미 |
| --- | --- |
| `my_node =` | 터미널에서 지정하는 실행 파일 이름 |
| `my_package_py.my_node` | 안쪽 패키지의 `my_node.py` 모듈 |
| `:main` | 모듈에서 호출할 함수 |

> 실행 이름은 `setup.py`에서 등록한다. 어떤 토픽에 발행하고 구독할지는 `my_node.py` 안에서 정한다. 같은 함수에 실행 이름만 두 개 붙이면 두 명령 모두 같은 코드를 실행한다.

### ⑤ 워크스페이스 루트에서 빌드

```bash
cd "$BASIC_WS"

# 선택 사항. Python 문법 오류를 먼저 확인
python3 -m py_compile src/my_package_py/my_package_py/*.py

# 전체 빌드
colcon build
```

`py_compile`은 문법 오류를 찾는 데 유용하다. 의존성이나 토픽 연결은 실제로 실행하면서 확인해야 한다. 이후 한 패키지만 수정했다면 `colcon build --packages-select my_package_py`로 해당 패키지만 다시 빌드할 수 있다.

**빌드 후**에는 원본이 있는 `src/` 옆에 세 폴더가 생긴다. colcon은 패키지를 찾아 `package.xml` 등의 정보를 읽고 의존성에 맞춰 빌드를 진행한다.

```text
ch09_basic_ws/
├── src/                     ← 직접 수정하는 원본
├── build/                   ← 빌드 중간 파일
├── install/                 ← 설치된 패키지와 실행 파일
│   └── local_setup.bash     ← 현재 셸에 이 워크스페이스를 추가
└── log/                     ← 빌드 기록과 오류 로그
```

### ⑥ 새 터미널에서 오버레이 적용 후 실행

```bash
source /opt/ros/jazzy/setup.bash
export BASIC_WS="$HOME/ch09_basic_ws"
source "$BASIC_WS/install/local_setup.bash"

ros2 pkg executables my_package_py
ros2 run my_package_py my_node
```

기본 환경(**Underlay**) 위에 직접 빌드한 패키지 환경(**Overlay**)을 추가한다. 실행용 터미널을 열 때마다 위의 첫 세 줄을 적용한다.

`ros2 pkg executables`의 출력 `my_package_py my_node`는 **패키지 이름과 실행 파일 이름**이다. 샘플 실행을 확인했다면 다음 실습으로 넘어간다.

## 5. rclpy로 토픽 발행·구독하기

`rclpy`는 Python에서 ROS 2 기능을 사용하는 라이브러리다. 이번에는 한 파일에 두 노드를 작성하고 각각 다른 실행 이름으로 등록한다.

**발행 노드**가 0.5초마다 문자열을 보내면 **구독 노드**가 메시지를 받을 때마다 로그를 출력한다.

### ① 노드 코드 작성

앞에서 만든 패키지의 `package.xml`에 다음 실행 의존성이 없으면 `<package>` 안에 추가한다.

```xml
<exec_depend>rclpy</exec_depend>
<exec_depend>std_msgs</exec_depend>
```

`src/my_package_py/my_package_py/my_node.py`의 샘플 코드를 아래 내용으로 교체한다.

```python
import rclpy
from rclpy.node import Node
from std_msgs.msg import String


class Talker(Node):
    def __init__(self):
        super().__init__('talker')
        self.pub = self.create_publisher(String, 'topic', 10)
        self.timer = self.create_timer(0.5, self.timer_callback)

    def timer_callback(self):
        msg = String()
        msg.data = '안녕, ROS 2!'
        self.pub.publish(msg)


class Listener(Node):
    def __init__(self):
        super().__init__('listener')
        self.sub = self.create_subscription(
            String, 'topic', self.listener_callback, 10
        )

    def listener_callback(self, msg):
        self.get_logger().info(msg.data)


def run_node(node_class):
    rclpy.init()
    node = node_class()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


def main_talker():
    run_node(Talker)


def main_listener():
    run_node(Listener)
```

### ② 콜백이 실행되는 시점 이해하기

| 코드 | 역할 |
| --- | --- |
| `create_publisher(String, 'topic', 10)` | 문자열을 보낼 발행자 생성 |
| `create_timer(0.5, self.timer_callback)` | 0.5초마다 실행할 콜백 등록 |
| `self.pub.publish(msg)` | 준비한 메시지를 실제로 발행 |
| `create_subscription(..., self.listener_callback, 10)` | 구독자를 만들면서 메시지 수신 콜백 등록 |
| `self.get_logger().info(msg.data)` | 받은 문자열을 INFO 수준으로 출력 |
| `rclpy.spin(node)` | 이벤트를 기다리다가 실행할 준비가 된 콜백을 처리 |

두 클래스 모두 `Node`를 상속해 `create_*` 메서드를 사용한다. 발행과 구독은 토픽 이름과 메시지 타입이 같고 QoS 설정이 호환돼야 연결된다. 여기서 `10`은 보관할 최근 메시지 수다.

> **발행자는 언제 보낼까?** 이 예제에서는 타이머가 발행 시점을 정한다. 구독자는 메시지가 도착할 때 반응한다. `spin()`은 양쪽에서 각자 등록한 콜백이 실행되도록 한다.

### ③ 실행 이름 두 개 등록 후 다시 빌드

`setup.py`에서 기존 `entry_points` 항목을 다음으로 교체한다. 이제 `my_node` 대신 `talker`와 `listener`를 실행할 수 있다.

```python
entry_points={
    'console_scripts': [
        'talker = my_package_py.my_node:main_talker',
        'listener = my_package_py.my_node:main_listener',
    ],
},
```

빌드에 사용했던 터미널에서 실행한다.

```bash
cd "$BASIC_WS"
python3 -m py_compile src/my_package_py/my_package_py/*.py
colcon build --packages-select my_package_py
```

### ④ 두 터미널에서 확인

새 터미널 두 개를 열고 **각각** 아래 환경을 적용한다.

```bash
source /opt/ros/jazzy/setup.bash
source ~/ch09_basic_ws/install/local_setup.bash
```

| 터미널 | 명령어 | 확인할 결과 |
| --- | --- | --- |
| A | `ros2 run my_package_py listener` | 메시지를 기다림 |
| B | `ros2 run my_package_py talker` | A에 약 0.5초마다 ‘안녕, ROS 2!’ 출력 |

B에서 `Ctrl+C`로 발행자를 종료해 보자. A의 새 로그는 멈추지만 구독 노드는 다음 메시지를 기다린다. A도 `Ctrl+C`로 종료한다.

## 6. 개발 도구

| 도구 | 용도 |
| --- | --- |
| RViz2 | 로봇 모델과 센서 데이터를 시각화. 프로젝트 발표나 시연 영상에 활용 |
| rqt_graph | 노드와 토픽의 발행·구독 관계를 그래프로 확인 |
| Gazebo Harmonic | 로봇과 센서가 물리 환경에서 어떻게 동작하는지 시뮬레이션 |
| MoveIt 2 | 로봇 팔 등의 기구학·역기구학 계산과 동작 계획 지원 |

> **실습 메모** — 전체 연결은 rqt_graph로 살펴보고, 정확한 이름과 타입은 CLI로 확인하자. 프로젝트를 시작할 때는 필요한 라이브러리와 Ubuntu·ROS 2 버전 간 호환성을 먼저 확인하자.
