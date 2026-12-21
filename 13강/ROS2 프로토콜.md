- ROS의 본질은 결국 노드간의 통신이다. 
- 결국 데이터마다 성격이 다르기에 통신 요구가 다양하다.
    - 지도: 정보를 모든 노드가 공유해야하지만, 데이터를 여러차례 주고받을 필요가 없다. 
    - 카메라, LiDAR: 최신프레임만 전달하며, 일부는 놓쳐도 된다.
    - 비상 정지 명령: 놓치면 안되며, 늦어도 도착해야한다. 

# QoS정책
> Quality of Service
- Subscriber와 Publisher의 QoS 정책을 일치시키는 것이 기본 원칙

## Depth
임시 저장공간의 크기, 여지껏 넣은 숫자는 이걸 의미한다.

```py
self.pub = self.create_publisher(Strig, 'topic', 10)

# 원래는 10 자리에 Qos객체가 들어가야하나,
# Depth만 설정해준다면 나머지는 디폴트 세팅으로 들어간다. 
```

## Reliablity
#### 메시지의 유실/지연을 발견했을 때의 행동 결정 정책(Trade Off)

```
- writer가 Data #1, #3을 보내고, 원래 보냈어야할 데이터 목록이 [1,2,3] 이라는 것을 보낸다.
- Reader가 이둘을 비교하여 #2가 누락되었음을 보고한다.
- Writer는 #2를 재전송하거나(Reliable) 무시하고 다음 신호를 전송한다.
```

- BestEffort: 최신의 프레임 우선 (일부 놓쳐도 되는 신호)
    - 유실되면 버리고 최신 것을 보냄
    - 일부의 누락을 허용함
    - 카메라, LiDAR스트림(주기적으로 올라오는 데이터)

- Reliable: 반드시 받아내도록 함 (놓치면 안되는 신호)
    - 유실되면 재전송을 요청 / 도착시킴
    - 전송 지연의 발생, 비용이 발생함
    - 명령, 설정, 상태 변경

#### Best Effort 는 왜 센서에 맞는가?
- 지속적으로 데이터가 전송되기에, 일부 데이터가 유실되어도 다음 데이터를 사용할 수 있다. 


## Durablity
#### 데이터의 시간적 지속성
- Volatile: 보존하지 않는다. 
    - 늦게 온 구독자 입장에선 접속 후 메시지만 수신
    - 대부분의 스트림
- Transient Local: 보존한다. 
    - 늦게 온 구독자 입장에선 이전 메시지도 전달받는다.
    - **지도**, 로봇 설명 등
    - 단, 공간을 차지하게 된다. 
    - Subscriber는 요청, Publisher는 재전송을 해야함.  


```
publisher가 데이터 #1, #2, #3을 전송한 후, subscriber가 데이터를 받기 시작한다면,
- Vloatile은 아무것도 받지 못하지만
- Transient Local의 경우 마지막 데이터를 제공받는다. (이 경우 Buffer에 저장되어있어야함)
```

## History
#### 버퍼링 정책. 저장하는 데이터에 대한 설정

```
Publisher가 100hz로 데이터를 발행할 때, Executor가 20hz의 처리능력일 경우 즉,
-- 발행속도 > 처리속도 --
```

- Keep Last: 최근 N개를 보관
- Keep All: 가능한 한 모두 보관 *쓸 일이 잘 없다.*
    - 디버깅 할때 쓰이긴 함

## Depth
- 센서 스트림:
    - 순간적인 몰림을 흡수하지만
    - 지연이 증가함
    - 과거 데이터를 순차적으로 처리하려하기 때문. 콜백이 발행보다 늦어지면 특히 이런다.
- 명령 토픽:
    - 명령 누락이 감소하지만
    - 지난 명령이 뒤늦게 실행함
- 상태 방송: 
    - 변화 이력 보관 가능하지만
    - 메모리 사용 증가함


## QoS객체
```py
qos = QoSProfile(
    reliablity=,
    durablirty=,
    histoty=,
    depth=,
)

QoSProfile을 직접 조작하여, 원하는 설정을 만들 수 있다.=최적화
```

# DDS
ROS상의 통신 계층 : 분산 데이터 통신 계층

> 네트워크 통신에서 데이터를 주고받기 위해서는 '주소'의 개념이 필수불가결.
> 각각 다른 컴퓨터끼리 연결하기 위해서는 같은 네트워크에서 IP주소를 통해 통신해야한다.
> 하지만 ROS의 노드는 DDS라는 미들웨어를 통하기 때문에 IP주소가 필요 없다.  

#### 분산 시스템 내에서 서로를 발견, 연결, 전송을 정의하는 시스템, 통신 표준과 그 구현체
- Discovory / EndpointMatching: 필요한 노드들을 발견, 연결하는 기능
- Qos 적용 / 데이터 전송: buffer의 포맷을 정의, 실질적인 전송 기능

## RMW
```bash
[rcl: 언어공통의 기능계층] -> [RMW layer] -> [DDS layer] -> [Transport: IP를 통한 네트워크 전송]
```
- ROS2와 DDS를 연결하는 인터페이스(어댑터)
- ROS2노드에서 구현되는 코드가 아래와 같이 override된다. 
```bash
create_publisher() -> rmw_create_publisher()
```
___

- 나중에 RMW설정을 바꿀 때에는 이들의 독립성이 보장되어있으므로 다음과 같이 선택할 수 있다.
```bash
#Cyclone DDS방식
export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp

#Fast DDS 방식
export RMW_IMPLEMENTATION=rmw_fastdds_cpp
```

- 설치된 패키지 확인하기

```bash
ros2 pkg list | grep '^rmw_' #필터링
```

#### 어플리케이션 코드는 유지, 미들웨어 구현체만 교체


## 통신 과정
- SPDP: Participant 발견을 위한 Broadcast  / respond
    - 통신을 주고받을 노드를 찾고, 응답을 받는다.
    - Type, Topic name, Qos가 동일한 노드를 찾는 셈.
- SEDP: 위의 정보를 주고 받는다. (Writer -> Reader)
- Endpoint Matching: 위의 정보들을 실질적으로 매칭 / 데이터가 전송된다.

> *ROS1에서는 중앙노드가 존재했다.*

### 다른 컴퓨터 끼리의 통신도 가능하다.
- 같은 네트워크의 같은 **도메인** 이면 DDS가 알아서 찾아낸다. 
    - 도메인: DDS간의 ID / 기능을 격리하고, 공유할 수 있도록 함.

```bash
export ROS_DOMAIN=13
export ROS_AUTOMATIC_DISCOVORY_RANGE=SUBNET #같은 네트워크 끼리의 통신으로 연결할 것
```

- 통신 가능 여부 확인
```bash
echo $ROS_DOMAIN_ID
echo $ROS_AUTOMATIC_DISCOVORY_RANGE
```

# 문제해결
- 토픽이 맞는데 연결이 안된다면?: QoS불일치
## 호환성
Subscriber의 요구가 Publisher의 제안보다 엄격하면 연결되지 않음.
- 요구 <= 제안이면 연결.
- Subscriber의 요구는 최소 보장치.
- Publisher의 제안은 최대 성능. 따라서 최소 보장치가 최대 성능보다는 여유로워야함. 
```
<Publisher>      <Subscriber>
[Reliable] ----- [Best-Effort] 이 경우는 호환됨
[Best-Effort] -- [Reliable] 이 경우는 요구가 더 엄격하므로 호환 없음

Reliable은 무조건 재전송을 요청해야하는 더욱 엄격한 정책이다.
```
```
<Publisher>     <Subscriber>
[Transient] -- [Volatile] 이 경우는 호환됨
[Volatile] --- [Transient] 이 경우는 요구가 더 엄격함

Transient는 무조건 실행해야하는 엄격한 정책이다. 
```
```bash
ros2 topic /scan --verbose
# pub, sub의 QoS를 동시에 확인한다.
```
- 노드, 도메인 확인.
- 수신이 없다면 요구와 제안을 대조하여 수정
- 오래된 값을 처리하고있다면 depth를 축소하기
- 늦게 켜면 못 받을 경우 Transient Local로 맞춘다.

----
# 추가 QoS 정책

## Deadline
- 지정된 시간 내에는 Callback이 한번은 와야한다는 시간을 결정하는 정책
```py
qos = QoSProfile(
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.VOLATILE,
            history=HistoryPolicy.KEEP_LAST,
            depth=10,
            deadline=Duration(nanoseconds=int(DEADLINE_S * 1e9))
            ),
```

---
subscription을 만드는 과정에서 정상적으로 메시지가 닿지 않을 경우를 정의한다.

```py
events = SubscriptionEventCallbacks(
            deadline=self.on_deadline_missed,
            incompatible_qos=self.on_incompatible_qos)

        self.subscription = self.create_subscription(
            String, 'heartbeat', self.on_heartbeat, qos, event_callbacks=events)
```
- Publisher가 데드라인 안에 메시지를 못 보내거나, 
- Subscriber가 데드라인 안에 메시지를 받지 않을 경우. 
- 주로 데이터 지연이나 끊김을 실시간으로 감시하는 **WatchDog**에서 쓰인다.
- 호환성은 Publisher <= Subscriber일때.
    (Subscriber가 요구하는 Deadline이 더 길다 = 엄격한 제안, 널널한 요구)

## LifeSpan
- 메시지의 유통기한, 일정 시간이 지나면 데이터를 만료시키는 정책
- 늦게 켜진 Subscriber가 만료된 데이터를 받지 않도록 함.
- DDS가 이미 큐에 들어있는 오래된 명령이나, 발행된지 오래되었는데 실행되지 않은 명령을 제거한다.
- 설정은 Publisher에서 이뤄진다.
```py
from rclpy.qos import QoSProfile, DurabilityPolicy, HistoryPolicy
from rclpy.duration import Duration

pub_qos = QoSProfile(
    history=HistoryPolicy.KEEP_LAST,
    depth=1,
    durability=DurabilityPolicy.TRANSIENT_LOCAL,
    lifespan=Duration(seconds=2)  # 핵심: 발행 후 2초 지나면 자동 폐기
)

self.pub = self.create_publisher(String, 'cmd_topic', pub_qos)
self.pub.publish(String(data="앞으로 가!"))
```
- Publisher을 실행하고 Lifespan(2초)이내로 Subscriber를 실행한다면 수신성공. 늦으면 실패.

```
depth를 조절하면서 오래된 명령을 어느정도 제거할 수 있지만, 이미 취소된 명령이나,
새로운 명령이 주기적으로 들어오지 않는 경우는 Lifespan을 설정해줘야한다. 
```
## Liveliness
- 생존성: Publisher가 살아있는지를 확인하는 정책
- Publisher가 Goal이 있는게 아니라, 여러개의 노드에게 broadcast하는 중일때 주로 사용됨

### 핵심 요소
#### Liveliness_lease_duration: 임대시간
- 얼마동안 생존 신호가 없으면 죽은 것으로 간주할지 정해야함.
#### Liveliness Kind: 생존 신고 주체
- `Automatic`: 기본값, DDS계층에서 알아서 주기적으로 생존 신호 보냄. 
    - 개발자가 신경쓸게 없지만, 무한루프나 데드락에 빠졌을 때에 판정 불가
- `MANUAL_BY_TOPIC`: 수동 설정, 토픽별로 설정. 
    - 신호를 보내지 못하면(혹은 감지하지 못하면) 죽었다고 판정할 수 있음.

---
기본적으로 Publisher의 신고 /  Subscriber의 확인 방식으로 구현이 가능하지만, 다음 설정은 동일하게 적용된다.
```py
pub_qos = QoSProfile(
    depth=1,
    liveliness=LivelinessPolicy.MANUAL_BY_TOPIC, #혹은 AUTOMATIC
    liveliness_lease_duration=Duration(seconds=2)         
)
```

QoS의 liveliness설정에 따라서 Publisher, Subscriber의 설정이 달라진다. 
- `MANUAL_BY_TOPIC`
    - publisher는 메시지 발행 / `assert_liveliness()`둘 중 하나로 생존신고를 해야한다.
    - subscriber는 감시 콜백으로 `.on_liveliness_changed` 메소드를 추가해 publisher를 감시한다.
- `AUTOMATIC`
    - subscriber의 감시 콜백만 있으면 된다.

```py
#Publisher
self.pub = self.create_publisher(String, 'status', pub_qos)

self.pub.publish(String(data="정상 작동 중"))  # 방법 1: 메시지 발행 (자동으로 생존 인정)
self.pub.assert_liveliness()                   # 방법 2: 메시지 안 보내고 "나 살아있어!"만 신고
```
---

```py
#Subscriber
events = SubscriptionEventCallbacks(
    liveliness=self.on_liveliness_changed
) #이벤트에 일단 등록하기

self.sub = self.create_subscription(
    String, 'status', self.on_status, sub_qos, event_callbacks=events
)
```
---

# Q&A
- QoS센서 스트림의 Depth를 늘리면 지연이 증가한다면 그 이유는?
    - 구독자의 처리 속도가 발행 주기보다 느려질 때 과거 데이터가 큐에 쌓임.
    - FIFO순서대로 옛날 데이터를 다 처리하느라 큐잉 지연이 발생하기 때문. 

- Lifespan에서 VOLATILE의 경우에서 크게 의미 없는 설정인가?
    - 새 데이터가 계속 들어오지 않고, subscriber가 바빠서 큐에 쌓인 옛날 데이터를 제거할 때 쓰임 
    - 일례로, 과거에 씹혔던 명령을 다시 실행하지 않고 페기하기 위함

- Lifespan은 큐에 들어오기 전에 막는건지, 아니면 오래되면 지우는건지 그 로직은?
    - 둘 다 맞음. 발행시 찍힌 생성시간 + Lifespan을 기준으로 함
    - 발행자 캐시, 구독자 큐 진입 직전, 구독자 큐 내부의 세 관문에서 모두 만료 여부를 검사함 

- Action으로 Feedback을 주면 Deadline만으로도 되는데, 굳이 Liveliness설정하는 이유는?
    - Action은 1:1로 주기적 데이터 수집 혹은 특정한 goal이 있는 경우에,
    - Liveliness는 1:N의 비주기적 데이터 수집일 때에 사용함. + 가짜 데이터를 내보낼 필요가 없음.

- 감시 콜백은 주로 어디에 다는건지?
    - 감시 콜백은 Subscriber만 설정하면 됨.
    - 추가로 MANUAL_BY_TOPIC 설정에서는 subscriber가 publish를 하는 등 명시적인 생존신고가 필요함.
