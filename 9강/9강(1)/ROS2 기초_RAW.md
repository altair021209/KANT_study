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

## 빌드과정 개괄 

1. 세팅

```bash
set +u
source /opt/ros/jazzy/setup.bash
```s
일단 초기환경 세팅부터 합시다.
Ubuntu는 ROS2명령어를 모르기 때문에 본체를 가져온다고 하네요

참고로 `source` 구문은 기본적인 환경을 세팅하는 Underlay과정입니다.

---

2. Workspace와 src폴더 만들기 
- Workspace: 작업공간- 프로젝트 전체를 담을 큰 폴더
- src: 소스코드 넣을 폴더

```bash
export BASIC_WS="$HOME/workspace_name" 
# BASIC_WS를 다른 이름으로 지정합니다. 이건 ROS2문법은 아니고 shell 명령어같네요

mkdir -p "$BASIC_WS/src"
```
ROS2의 약속 중 하나는 모든 패키지를 `/src`에 넣는다는 것입니다.
그럼 지금쯤 `~/workspace/src` 까지 구성되었네요

---

3. 패키지 원본파일 생성하기
이땐 반드시 `/src`로 들어가서 실행합시다.

```bash
cd "$BASIC_WS/src"
ros2 pkg create --build-type ament-python --license Apache-2.0 --node-name my_node my_package_py

```
여기서 `--license`와 `--node-name`은 옵션입니다.
이 명령을 치는 순간, `colcon build`를 하기 전에도 `src/my_package_py/`안에 여러 원본파일이 자동으로 생깁니다.
- `package.xml`: 패키지 이름과 필요한 라이브러리 목록
- `setup.py`, `setup.cfg`: 파일을 어디에 설치하고, 어떤 이름으로 실행할지 적는 파일, 
    - *참고로 Topic의 Pub, Sub, Server의 client, server 관계도 여기서 지정합니다.*
- my_package_py/my_node.py: 실제 실행될 파이썬 코드가 들어감.
    - *원래대로면 안 들어가는게 맞는데, `--node-name`옵션덕분에 샘플 코드가 미리 들어감*

그럼 지금껏 폴더구조는 이래 되겠네요 재밌는 점은 `my_package/my_package` 이런 식으로 한번 감싸진 형태가 된단겁니다. 

```bash
workspace/
    src/
        my_package_py/
            setup.py
            setup.cfg
            package.xml
            #resource/
            my_pacakge_py/
                #__init__.py
                my_node.py
```

---

4. 코드 작성 및 entry_point 연결

지금은 미리 하긴 했지만, 보통은 `src/my_package_py/my_package/`에 직접 들어가서 파이썬 코드를 작성합니다. 

- entry_point
`setup.py`안의 항목인 entry_point에서는 이들의 관계를 연결해줍니다. 나중에 run할때 해당 이름을 그대로 사용합니다.
```python
entry_points = [
    "Publisher = my_package_py.my_node:main",
    "Subscriber = my_package_py.my_node:main",
]
```
패키지 이름.소스코드:함수 이런 형식을 맞춰야할겁니다. 



이전에 혹시나 오류가 있을 수 있으니

```bash
python3 -m py_compile src/my_package_py/my_package_py/*.py
```
이걸 권장하긴 합니다. 컴파일을 먼저 해보는건데, 이게 ROS2의 성공을 보장하는건 아니지만,
적어도 파이썬 소스코드 단에서의 오류를 사전에 잡을 수 있습니다.

---
5. 빌드 실행

**반드시 루트(=workspace)에서 빌드합니다!**

```bash
cd "$BASIC_WS"
colcon build
# colcon build --packages-select my_package_py
```
`colcon build`를 통해 빌드할 수 있습니다. 사실 간단한 명령어인데, 꽤나 복잡한 과정을 거칩니다.

- `src/`스캔: 아래의 모든 `packages.xml`을 읽고, 뭘 해야하는지 파악하네요
- `build/`생성: `setup.py`를 확인해서 중간작업 파일을 만들구요
- `install/`생성: 나중에 overlay에도 나오겠지만, 다른 터미널이 `install/`를 인식할 수 있도록 `install/local_setup.bash`를 생성합니다.
- `log/`생성: 빌드 성공, 실패 과정을 저장합니다. 

여기까지 한다면 폴더 구조는 이래 되겠네요.

```bash
workspace/
src/
    my_package_py/
    #이전 단계에서 구성된 파일들
    my_package_py/
        #파이썬 소스코드
build/
    #빌드 중간작업파일
install/
    local_setup.bash
    # 실행기가 여기 아래에 길게 들어갑니다.
log/
```
이것저것 많이 생기긴 하는데 사실 실행을 위해선 `install/` 의 존재를 인식하는게 중요합니다.

---
6. overlay불러오고 실행하기

```bash
source "$BASIC_WS/install/local_setup.bash"
```
이걸 수행합니다. 그 이후에 

```bash
ros2 pkg executables my_package_py
```
를 통해 `노드 역할`의 형식으로 출력이 나옵니다.
여긴 확인하는 단계입니다. 그 다음에 `run`을 할 수 있는 것입니다. 

```bash
ros2 run my_package_py my_node
```
가 동작하는것입니다. 
참고로 노드가 여러개일 경우에는 `source "$BASIC_WS/install/local_setup.bash"`를 다른 터미널에서도 적용해줘야합니다. 

## 노드 작성

노드 작성은 소스파일에서 합니다. 
실습에서는 `python rclpy`을 사용하는데, 간단하게 파이썬에서 ROS2의 기능을 쓸 수 있게 하는 라이브러리라고 생각하면 됩니다.

### Topic

```py

self.pub = self.create_publisher(String, "topic", 10)
self.timer = self.create_timer(0.5, self.timer_callback)
# create_timer도 부모의 멤버함수로, 언제 event를 발생시키는지, 어떤 콜백을 발생시킬것인지를 지정합니다. 

self.pub.publishing(msg) #실제 메시지 발행
#
self.sub = self.create_subscription(String, "topic", self.listener_callback, 10) 
def listener_callback(self, msg):
    self.get_logger().info(f""{msg})
    # get_logger().info()메소드는 로그를 확인하고, 정보를 수합할 수 있게 됩니다. 
```

- 둘 다 Node 객체를 상속받아 사용합니다. (pub, sub, 그리고 `create` 메소드는 부모의 멤버입니다.)
- 인자의 첫번째는 발행/구독할 메시지의 구조체입니다. 이것들이 모두 맞아야합니다. 
- 그리고 두번째는 토픽 이름을 지정하는데, 이것도 같은 토픽끼리 통일해야합니다.
- sub의 세번째 인자에는 콜백함수가 들어가는데, 나중에 추가해도 되는 pub와 달리 sub는 생성 순간에 추가합니다. 

#### rclpy.spin(node)
- 각 노드의 main 에서  이들을 작동시키는 엔진입니다.
- while과 달리, 특정 이벤트가 발생할 때에만 CPU를 점유합니다. 