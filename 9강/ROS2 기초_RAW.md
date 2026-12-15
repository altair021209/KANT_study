# ROS2 개론
- 로봇을 제어하기 위해 만들어진 일종의 OS: Robot Operation System
    - 미들웨어 OS: 리눅스 위에서 동작하는 OS
- 각종 기능들이 충돌하지 않도록 제어하는 통신 체계
- 로봇 애플리케이션을 개발하는 오픈소스 라이브러리,도구,통신,프레임워크
    - 따라서 구현하고자 하는 기능(라이브러리)에 대한 리서치가 필요함

## 주요 기능
- 여러 기능을 독립적으로 개발하고, 공통 인터페이스로 연결.
    - 모듈화: 센서 / 제어 분리
    - 관찰 가능성: 로그 추적, 시각화

## 구성 요소

### Package
- 코드, 설정 인터페이스의 배포 단위(일종의 프로그램)

### Node
- 기능을 담당하는 논리 단위(ROS에서 동작하는 프로세스)
- 하나의 프로세스에 여러 노드 가능
> 노드 간의 데이터를 주고받는 것이 ROS의 핵심이다 

### Colcon
- 패키지 빌드를 조율. 

### Message
- 필드와 타입이 정의된 데이터 구조(중첩, 배열)

### 통신 방식
- 통신 : 두개 이상의 노드가 데이터를 주고 받는 것
- 통신 목적에 따라 방식을 결정해야한다.

#### Topic
- 이름과 메시지 타입을 사용하는 발행Publish, 구독Subscribe 통신 경로
- 유사한 파이프라인은 하나의 Topic으로 분류
- 각 노드 내부의 Publisher와 Subscriber를 중재한다. 
    - 단방향적 통신: 발행자는 발행만, 구독자는 구독만 한다. 

#### Service
- Client와 Server 간의 요청(Request), 응답(Response) 기반 통신 방식
    - **Client**: 특정 기능의 실행을 요청하는 주체
    - **Server**: 요청을 처리하고 그 결과를 반환하는 주체
- 하나의 Service에 여러 Client가 요청할 수 있음
- 짧은 시간 내에 완료되는 단발성 작업에 적합
- 예시: 배터리 잔량 조회, 모터 활성화, 센서 초기화

> 다른 노드에 구현된 함수를 호출하고 반환값을 받는 것과 유사하다.

#### Action
> Topic과 Service의 결합
- Goal-> Feeback -> Result
- Topic통신은 프로세스의 종료까지 종료되지 않는다. (지속성)
- 장기 작업에 대한 취소 요청을 지원

#### Parameter
- Parameter서버 존재.
- 동작에 필요한 설정을 서버에 저장하고, 작동중에 이를 가져오는 개념

## 개발 도구
### RViz2
- RobotVizualization: 로봇 제어, 센서 데이터 시각화
- 홍보, 시연영상을 해당 도구로 만듦
    - 프로젝트 발표에 사용하기 좋아보임

### rqt_graph
- Node와 Topic을 그래프로 그려줌
- Subscribe, Publish 연결 관계를 그래프로 관찰 가능

### Gazebo Harmonic
- 물리 환경과 로봇센서를 시뮬레이션
- 사실상 다른 프로그램이나, 호환성이 좋음

### MoveIt2
- 로봇 조작의 기구학, 역기구학 등을 지원

> Ubuntu와 ROS의 호환성을 중요하게 생각해야한다.

------

## ROS2 CLI

- `ros2 node list`
- `ros2 topic list`
- `ros2 service list`
- `ros2 action list` 등등

- 명령어를 통해 다양한 구성요소를 확인할 수 있다. 
- CLI로 확인하는게 rqt_graph보다 확실하지만, rqt_graph가 직관적이긴 함.

# ROS2 구성 상세

## Node
> 로봇 기능의 논리 단위 [센서] <- Topic -> [제어]  
- `--ros-agrs-r__node:=` Node 이름 변경  
- `node/info`Node 인터페이스 읽기

## Topic
> 발행자와 구독자의 결합 [발행자] -(Topic)-> [구독자]
- 1:N, N:M의 단방향 통신
- 비동기 데이터 (Service와 반대되는 개념. 반응이 없어도 계속 발행함)
    - Callback과는 다르다 
- `ros2 topic list-t`메시지 타입을 확인할 수 있다. 
- `ros2 topic echo/my_topic/--once` shell에서 사용, print명령어
- `ros2 topic pub--rate1/tutle1.cmd_vel geometry_msgs.msg/Twist` : Topic 발행
## Massage(=interface)
> 주고받는 데이터의 구조체
- `ros2 interface show [구조체의 멤버]`  

## Service
> 클라이언트가 작업 요청, 서버가 결과를 반환
- 요청 타입, 응답 타입
- 비동기 처리: 노드의 관점에서는 비동기 처리가 된다
    - 요청을 보내고 응답을 받기 전에 새로운 응답을 보낼 수 있다. 
- `ros2 service list-t`
- `ros2 service type/clear`
    - 서비스는 주고 받는 것이기에 하나의 타입을 정해야한다. 
    - 요청타입 / 응답 타입이 모두 정의되어야함. 

## Action
> 오래 걸리는 작업의 실행 계약

> Topic && Service

- Client ---[Goal     /   Cancel] ---> Server
- Client <--[Goal 응답 / Feedback] --- Server
- Client <--[Result / Cancle 응답] --- Server

- `ros2 action list -t`

# 패지키 개발

## Workspace 생성
> 프로젝트를 생성,빌드하기 위한 dir 
- `source /opt/ros/jazzy/setup.bash`
- `mkdir -p / /src`
- `cd ~`

## Colcon
> ros2에서 빌드를 하기 위한 도구, 컴파일 하기 위해 필수

## Package 구조

### C++

- `ros2 pkg create--build type ament_cmake` 
- `--lisence Apache-2.0` 옵션
- `--node-name my node my_package_cpp` pkg 이름은 꼭 있어야함. node이름은 옵션.  

#### ament_cmake
- CMakeList.txt, src/. include. C++파일
#### package.xml
- 이름, 버전, 의존성, 빌드타입 등 메타데이터

### Python

- `ros2 pkg create--build type ament_python`
- `--node-name my_node my_package_py`

#### ament_python
- Setup.py, 라이브러리 등


### 빌드
> 빌드는 항상 workspace 루트에서 Colcon을 실행함
- `colcon build`
- `--packages-select my_package_cpp` 옵션, 선택한 Package만 빌드함
    - 수정한 package만 다시 빌드하여 피드백 시간을 줄인다.

### Overlay활성화
- `source /workspace/install/local_setup.bash` 
    - source /opt..로 이뤄지는 구문과 역할이 동일
    - 해당 패키지에도 바이너리 파일을 활성화


