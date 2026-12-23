- 패키지의 의존성 뿐 아니라, 동작간의 의존성이 존재한다.
- 노드는 병렬적으로 구현되기 때문에 에러 처리가 필요하다.
- 이를 방지하고 원하는 순서로 제어하는 개념을 LifeCycle이라고 한다.

# LifeCycle
노드가 생성되고 소멸되는 과정을 제어한다.

```py

class LifecycleTalker(LifecycleNode):
    def __init__(self):
        #super ~
        self.pub=None
        self.timer=None
        self.count=0
```
publisher,timer를 생성자에서 설정하지 않고 자리만 만들어둔다. 상태발행에 따라서 새롭게 추가한다.

## 초기상태 확인

```bash
ros2 lifecycle get /lifecycle_talker
# ==> unconfigured [1] 

ros2 lifecycle list /lifecycle_talker
# ==> configure [1]
#        Start: unconfigured
#        Goal: inactive         
# ==> Shutdown [5]
#        Start: unconfigured
#        Goal: shuttingdown
```



## Unconfigured
- 아직 준비가 안됨 
- configure 상태 발행

```bash
ros2 lifecycle set /lifecycle_talker configure
# ==> Transisionting successful
```

```py
def on_configure(self,state):
    self.pub = self.create_lifecycle_publisher() #그냥 퍼블리셔가 아니다
    self.timer = self.creat_timer()

    return TransitionCallbackReturn.SUCCESS

```
이렇게 하면 최초 발행하고, Timer로 동작하지 않는다.

## Inactive
- 준비 완료. 대기 
- active 상태 발행
- timer콜백이 되는데, 직접 막아야한다.
```bash
ros2 lifecycle set /lifecycle_talker activate
```

## Active
- 노드가 정상적으로 동작하는 상태
- shudtown 상태 발행

```py
def on_activate(self, state):
    return super().on_activate(state) #오버라이딩
```
super Class에게 active state를 전달한다.

## Finalized
- 동작이 종료된 상태.


> 내부의 `on_state`함수들의 콜백은 superclass에 이미 정의되어있다.  
---


# LifeCycle 소프트웨어 아키텍처

## 전체 구조
```mermaid
%%{init: {"flowchart": {"nodeSpacing": 20, "rankSpacing": 25}, "themeVariables": {"fontSize": "12px"}}}%%
flowchart TB
    CLI["터미널 (별도 프로세스)<br/>ros2 lifecycle set /lifecycle_talker configure"]
    DDS["RMW / DDS<br/>Service 요청·응답 전달"]
    subgraph P["LifecycleTalker 프로세스"]
        EX["Executor: rclpy.spin(node)"]
        LN["LifecycleNode / LifecycleNodeMixin<br/>Service 처리, 전이 콜백 호출"]
        RCL["rcl_lifecycle (C)<br/>상태 머신 관리<br/>전이 유효성, 상태 변경"]
        LT["LifecycleTalker<br/>on_configure()<br/>사용자 정의 로직"]
        R["콜백 반환값에 따라 최종 상태 결정<br/>SUCCESS / FAILURE / ERROR"]
        EX --> LN
        LN --> RCL & LT
        RCL -.- R
        LT -.- R
    end
    CLI --> DDS --> EX
```

## 상태 조회 (GetState)
```mermaid
%%{init: {"sequence": {"actorMargin": 40, "height": 35, "messageMargin": 25}}}%%
sequenceDiagram
    participant C as CLI Client
    participant N as LifecycleNode
    C->>N: GetState.Request
    Note over N: 상태 머신 조회<br/>Unconfigured (1)
    N-->>C: GetState.Response
    Note over C: 결과 출력
```

## 토픽 발행
```mermaid
%%{init: {"flowchart": {"nodeSpacing": 20, "rankSpacing": 30}, "themeVariables": {"fontSize": "12px"}}}%%
flowchart LR
    subgraph A["LifecycleTalker"]
        T["Timer → tick()"] --> PUB["LifecyclePublisher<br/>활성화 시 발행"]
    end
    subgraph B["ros2 topic echo"]
        SUB["Subscriber<br/>lifecycle 1, 2, ..."]
    end
    PUB -->|"DDS<br/>/lifecycle_chatter"| SUB
```

## 클래스 상속
화살표는 상속받는 클래스에서 부모 클래스를 향한다.
```mermaid
%%{init: {"flowchart": {"nodeSpacing": 20, "rankSpacing": 25}, "themeVariables": {"fontSize": "12px"}}}%%
flowchart BT
    LT["LifecycleTalker<br/>사용자 정의 노드"] --> LN["LifecycleNode<br/>다중 상속"]
    LN --> MX["LifecycleNodeMixin<br/>상태 머신 및 관리 기능"]
    LN --> ND["Node<br/>기본 ROS 2 노드"]
    MX --> ME["ManagedEntity<br/>상태 전이 콜백 정의"]
```

## 노드 생성 순서
1. **Node 초기화**: ROS 2 노드 `/lifecycle_talker`를 생성한다.
2. **상태 전이 콜백 등록**: `on_configure()`, `on_activate()` 등의 메서드를 콜백 테이블에 등록한다.
3. **Lifecycle 상태 머신 생성**: 노드의 초기 상태와 상태 전이 규칙을 준비한다.
4. **Lifecycle 관리 서비스 등록**: 외부에서 상태를 조회하고 변경할 수 있는 Service 인터페이스를 구성한다.
5. **Executor 실행 준비**: 관리 서비스를 노드의 서비스 목록과 Callback Group에 등록한다.

