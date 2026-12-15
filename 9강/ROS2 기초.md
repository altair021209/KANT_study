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

## 4. 패키지 개발

### ① 워크스페이스 생성

워크스페이스는 패키지 소스와 빌드 결과물을 관리하는 작업 디렉터리다. 실습 가이드와 동일하게 `~/ch09_basic_ws`를 사용한다.

```bash
source /opt/ros/jazzy/setup.bash
mkdir -p ~/ch09_basic_ws/src
cd ~/ch09_basic_ws/src
```

### ② src에서 패키지 생성

```bash
# C++
ros2 pkg create --build-type ament_cmake \
  --license Apache-2.0 --node-name my_node my_package_cpp

# Python
ros2 pkg create --build-type ament_python \
  --license Apache-2.0 --node-name my_node my_package_py
```

마지막 인자는 필수인 **패키지 이름**이다. `--node-name`은 예제 노드를 함께 생성하는 선택 옵션이다.

| 구분 | 주요 파일과 디렉터리 |
| --- | --- |
| 공통 | `package.xml`에 이름, 버전, 의존성, 빌드 타입 등 기록 |
| C++ · `ament_cmake` | `CMakeLists.txt`에 빌드 설정, `src/`에 소스, `include/`에 헤더 관리 |
| Python · `ament_python` | `setup.py`에 설치 및 실행 항목 설정, 패키지 디렉터리에 모듈 관리 |

### ③ 워크스페이스 루트에서 빌드

```bash
cd ~/ch09_basic_ws
colcon build
```

이후 C++ 패키지만 수정했다면 `colcon build --packages-select my_package_cpp`로 해당 패키지만 다시 빌드해 시간을 줄일 수 있다.

### ④ 새 터미널에서 오버레이 활성화 및 실행

기본 ROS 2 환경을 불러온 뒤, 직접 빌드한 패키지를 현재 터미널에서 찾을 수 있도록 워크스페이스 환경을 추가한다.

```bash
source /opt/ros/jazzy/setup.bash
source ~/ch09_basic_ws/install/local_setup.bash

# 패키지의 실행 파일 확인 후 실행
ros2 pkg executables my_package_cpp
ros2 run my_package_cpp my_node
```

Python 예제는 같은 환경에서 `ros2 run my_package_py my_node`로 실행한다.

## 5. 개발 도구

| 도구 | 용도 |
| --- | --- |
| RViz2 | 로봇 모델과 센서 데이터를 시각화. 프로젝트 발표나 시연 영상에 활용 |
| rqt_graph | 노드와 토픽의 발행·구독 관계를 그래프로 확인 |
| Gazebo Harmonic | 로봇과 센서가 물리 환경에서 어떻게 동작하는지 시뮬레이션 |
| MoveIt 2 | 로봇 팔 등의 기구학·역기구학 계산과 동작 계획 지원 |

> **실습 메모** — 전체 연결은 rqt_graph로 살펴보고, 정확한 이름과 타입은 CLI로 확인하자. 프로젝트를 시작할 때는 필요한 라이브러리와 Ubuntu·ROS 2 버전 간 호환성을 먼저 확인하자.
