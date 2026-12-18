# 인터페이스 정의 
통신 타입의 정의
- `.msg`, `.srv`, `.action` 
- 장면을 계속 발행 / 요청과 응답 / 목표설정과 진행상황 보고

# 인터페이스 설계 원칙

- 타입 선택 
- 파일 작성
- 코드 생성: rosidl이 Python, C++타입을 만듦 
- 의존성 관리: 

## 형식 관례
- 메시지파일: CamelCase
- 필드 이름: snake_case
- 외부 타입을 표기할 때 `geometry/msgs/msgs/`안에 있더라도 `geometry/msgs/` 까지만 표기한다. 

## 장애물과 장면
- 장애물: 객체의 위치 등 정보
- 장면: 로봇이 겪은 상황, 즉 장애물의 개수를 리스트로 묶는다. 

```bash
std_msgs/Header header
Obstacle [] obstacles
int32 count
```
#### `Header`메시지 전송에 두 가지의 필수 정보를 집어넣는다. 
- 시간 정보: 여러개의 객체를 보낼 때 이들을 시간으로 구분한다.
- 프레임ID: 어떤 **좌표계** 에서 유래한 데이터인지 명시하기 위해.

#### `count` 

## 예외처리
- 장애물이 없을 때: 콜백 실행, 메시지 비어있음
- 장애물을 수신할 때: (정상 작동)
- 수신 기록 없음: 콜백 없음, 메시지 알 수 없음

## Callback 실행되지 않는 원인
- Publisher가 실행되지 않음:Node Lifecycle
- Topic이름 : Topic nameing
- Message타입: Custom Interface
- Qos정책 호환: DDS / Qos
- Executor가 콜백 처리: Executor
- 다른 Callback이 장시간 Blocking: Callback Group
- 네트워크 또는 통신 장애 : DDS Transport

### 검증 예시 Callback함수
```py
def valid(msg):
    if msg.count != len(msg.obstacles):
        return false
    return all(o.radius>=0 and 0 <=o.confidence <= 1 for o in msg.obstacles)
```

## 배열의 Count는 필요한 변수인가?
- 수신 Callback에서 필요한 객체가 모두 들어왔는지 판별하기 위해 필요함. 
- 다만 Count라는 추가적인 변수를 지정해야해서 통신비용 발생

## Watchdog / Timeout
Callback을 감지했는지를 감시한다. 
- 지속적인 Callback신호 감지
- 단발적인 Callback 두절 제한 시간 설정 


## 메시지의 타입 결정
- 필요한 필드와 의미를 지정하고, 이를 가깝게 구현한 인터페이스가 있는지 본다.


# Cod2compile - rosidl
인터페이스를 정의하고 (`colcon build` -> `rosidl`) 패키지로 만들어야한다. 

# 패키지
- interface: `.msg`, `.srv`, CMakeLists, package.xml
- perception_pkg: 인지 패키지
- control_pkg: 제어 패키지


```bash
rosidl_generate_interfaces(${PROJECT_NAM})
    "msg/.msg"
    "msg/.msg"
    "srv/.srv"
    DEPENDENCIES std_msgs #의존성
```
ROS2에서 인식 가능한 패키지로 만들어줌. 나중에 `package.xml`에서 import 해줘야한다. 

```bash
colcon build --packages-select my_interfaces
source install/setup.bash
ros2 interface show my_interfaces/msg/ #정의 확인
```

## package.xml에 작성하는 의존성

```bash
<buildtool_depend>rosidl_default_generators</buildtool_depend>
<exec_depend>rosidl_default_runtime</exec_depend>
<depend>geometry_msgs</depend>
<depend>std_msgs</depend>
<member_of_group>rosidl_interface_packages</member_of_group>
```
이것만 있으면 compile하는데 지장이 없다. 

## CMake에서 생성할 파일 지정
```bash
find_package(기본제공)
find_package(기본제공)
find_package(기본제공)
rosidl_generate_interfaces(${PROJECT_NAME})
```

# rosidl의 빌드 순서
1. 파일 등록: 생성할 파일과 외부 메시지 패키지를 지정
2. 형식 변환: 정의 파일을 공통인터페이스 기술언어(IDL)로 변환
3. 코드 생성: IDL을 읽어 Python과 C++헤더를 만듦
4. 설치와 사용: 빌드 결과를 설치하고 셸에 패키지 경로를 적용

