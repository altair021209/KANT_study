# CH15 — LifecycleTalker 상세 데모 가이드

> ROS 2 Jazzy · Ubuntu 24.04 · Python 3.12 기준 | 초심자용 | 권장 60분(교육 설계 제안)

## 1. 학습 목표

- 노드 생성과 기능 활성화의 차이를 설명한다.
- CLI로 Lifecycle 상태를 조회하고 전이시킨다.
- Service 요청과 오버라이딩된 콜백의 관계를 확인한다.
- Timer 실행과 LifecyclePublisher 활성화를 구분한다.
- 상태 전이 이벤트와 내부 콜백 테이블을 관찰한다.

## 2. 준비 및 터미널 구성 (5분)

ROS 2 Jazzy가 설치된 Ubuntu 24.04를 전제로 한다. Native, WSL2 또는 동일 ROS 환경의 컨테이너에서 수행할 수 있다. 컨테이너라면 세 터미널이 동일한 통신 환경을 사용해야 한다.

각 터미널에서 다음을 실행한다.

```bash
source /opt/ros/jazzy/setup.bash
export ROS_DOMAIN_ID=15
printenv ROS_DISTRO ROS_DOMAIN_ID
python3 --version
python3 -c 'from rclpy.lifecycle import LifecycleNode; from std_msgs.msg import String; print("IMPORT OK")'
```

예상 출력: `jazzy`, `15`, `Python 3.12.x`, `IMPORT OK`. 패치 버전은 환경에 따라 다르다. 기존 실습에서 다른 도메인을 사용한다면 세 터미널 모두 같은 값으로 변경한다.

| 터미널 | 역할 |
|---|---|
| A | LifecycleTalker 실행 및 상태 로그 관찰 |
| B | 상태 조회 및 전이 명령, 서비스 호출 |
| C | 토픽 수신 및 전이 이벤트 관찰 |

기존 파일이 있다면 해당 디렉터리로 이동한다. 워크스페이스 경로가 불명확하면 `find ~/ -name lifecycle_talker.py 2>/dev/null`로 찾는다. 여러 결과가 있으면 CH15 실습 파일인지 확인한다. 기존 패키지의 설치 경로를 사용한다면 해당 워크스페이스의 `install/setup.bash`도 각 터미널에서 source한다. 이 가이드는 패키지 실행 파일 이름을 추정하지 않고 Python 파일 직접 실행을 기준으로 한다.

파일이 없다면 다음 코드를 `lifecycle_talker.py`로 저장한다. 원본과 같은 동작을 유지하도록 세미콜론만 분리했다.

```python
import rclpy
from rclpy.lifecycle import LifecycleNode, TransitionCallbackReturn
from std_msgs.msg import String


class LifecycleTalker(LifecycleNode):
    def __init__(self):
        super().__init__('lifecycle_talker')
        self.pub = None
        self.timer = None
        self.count = 0
        print('READY node=lifecycle_talker state=unconfigured', flush=True)

    def on_configure(self, state):
        self.pub = self.create_lifecycle_publisher(String, 'lifecycle_chatter', 10)
        self.timer = self.create_timer(0.2, self.tick)
        print('STATE inactive', flush=True)
        return TransitionCallbackReturn.SUCCESS

    def on_activate(self, state):
        print('STATE active', flush=True)
        return super().on_activate(state)

    def on_deactivate(self, state):
        print('STATE inactive', flush=True)
        return super().on_deactivate(state)

    def on_cleanup(self, state):
        if self.timer is not None:
            self.destroy_timer(self.timer)
            self.timer = None
        if self.pub is not None:
            self.destroy_lifecycle_publisher(self.pub)
            self.pub = None
        print('STATE unconfigured', flush=True)
        return TransitionCallbackReturn.SUCCESS

    def on_shutdown(self, state):
        print('STATE finalized', flush=True)
        return TransitionCallbackReturn.SUCCESS

    def tick(self):
        if self.pub is not None and self.pub.is_activated:
            self.count += 1
            msg = String()
            msg.data = f'lifecycle {self.count}'
            self.pub.publish(msg)


def main(args=None):
    rclpy.init(args=args)
    node = LifecycleTalker()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, rclpy.executors.ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
```

## 3. 전체 동작 지도

```mermaid
flowchart TD
    A[Unconfigured] -->|configure / on_configure| B[Inactive]
    B -->|activate / on_activate| C[Active]
    C -->|deactivate / on_deactivate| B
    B -->|cleanup / on_cleanup| A
    A -->|shutdown| D[Finalized]
    B -->|shutdown| D
    C -->|shutdown| D
```

Mermaid를 지원하지 않는 편집기에서도 위 전이 명칭을 읽을 수 있다. 그림은 정상 전이만 표시하며 중간 상태는 생략했다.

| 상태 | Publisher | Timer | 메시지 발행 |
|---|---|---|---|
| Unconfigured | 없음 | 없음 | 없음 |
| Inactive | 존재, 비활성 | 실행 가능 | 없음 |
| Active | 존재, 활성 | 실행 가능 | 목표 5Hz |
| Cleanup 후 Unconfigured | 제거 | 제거 | 없음 |

## 4. ROS 2 Jazzy 실제 동작 확인 (20분)

### STEP 1 — 노드 생성

**터미널 A** (파일이 있는 디렉터리):

```bash
python3 lifecycle_talker.py
```

예상 출력:

```text
READY node=lifecycle_talker state=unconfigured
```

프로그램이 종료되지 않는 것은 정상이다. `rclpy.spin(node)`가 서비스 및 Timer 콜백을 처리하기 위해 대기한다.

**터미널 B**:

```bash
ros2 node list
ros2 lifecycle get /lifecycle_talker
ros2 lifecycle list /lifecycle_talker
```

예상 핵심 출력:

```text
/lifecycle_talker
unconfigured [1]
- configure [1]
- shutdown [5]
```

`unconfigured [1]`의 1은 상태 ID, `configure [1]`의 1은 전이 ID이다. 서로 다른 종류의 식별자이다. 아직 Publisher와 Timer는 None이다.

### STEP 2 — Configure: 자원 준비

**터미널 B**:

```bash
ros2 lifecycle set /lifecycle_talker configure
ros2 lifecycle get /lifecycle_talker
ros2 lifecycle list /lifecycle_talker
ros2 topic info /lifecycle_chatter
```

예상 핵심 출력:

```text
Transitioning successful
inactive [2]
- cleanup [2]
- activate [3]
- shutdown [6]
Type: std_msgs/msg/String
Publisher count: 1
```

**터미널 A**: `STATE inactive` 출력.

**터미널 C**:

```bash
ros2 topic echo /lifecycle_chatter
```

예상 결과: 메시지가 출력되지 않고 대기한다. 종료하지 말고 다음 단계로 이동한다.

해석: `on_configure()`에서 Publisher와 0.2초 Timer를 생성했지만 Publisher가 비활성 상태이다. Timer는 실행될 수 있으나 `tick()`의 조건이 거짓이므로 발행하지 않는다. 토픽 존재와 메시지 발행은 다른 개념이다.

### STEP 3 — Activate: 기능 활성화

**터미널 B**:

```bash
ros2 lifecycle set /lifecycle_talker activate
ros2 lifecycle get /lifecycle_talker
```

예상 출력: `Transitioning successful`, `active [3]`.

**터미널 A**: `STATE active`.

**터미널 C**:

```yaml
data: lifecycle 1
---
data: lifecycle 2
---
```

첫 수신 번호는 연결 시점에 따라 다를 수 있다. `super().on_activate(state)`가 관리형 Publisher를 활성화한다. `tick()`에서 카운터를 증가시키고 메시지를 발행한다.

주기를 측정하려면 C에서 Ctrl+C 후 다음을 실행한다.

```bash
ros2 topic hz /lifecycle_chatter
```

예상: `average rate: ...` 값이 약 5Hz. 실제 값은 부하 및 스케줄링에 따라 달라진다. 측정 후 Ctrl+C를 누르고 다시 `ros2 topic echo /lifecycle_chatter`를 실행한다.

### STEP 4 — Deactivate: 일시 중지 및 재개

**터미널 B**:

```bash
ros2 lifecycle set /lifecycle_talker deactivate
ros2 lifecycle get /lifecycle_talker
ros2 topic info /lifecycle_chatter
```

예상: `inactive [2]`, Publisher count 1. C에서는 이미 전달 중이던 메시지가 남을 수 있으나 이후 새 발행이 중단된다.

```bash
ros2 lifecycle set /lifecycle_talker activate
```

C에서 발행이 재개된다. 카운터는 초기화되지 않으므로 이전 값에서 이어진다. Deactivate는 자원 제거가 아니다.

### STEP 5 — Cleanup: 자원 해제

C에서 Ctrl+C로 echo를 종료한 후 B에서 실행한다.

```bash
ros2 lifecycle set /lifecycle_talker deactivate
ros2 lifecycle set /lifecycle_talker cleanup
ros2 lifecycle get /lifecycle_talker
ros2 topic list
ros2 node list
```

예상: `unconfigured [1]`, 노드는 여전히 존재한다. 다른 참여자가 없고 discovery가 갱신되면 `/lifecycle_chatter`는 목록에서 사라진다. `on_cleanup()`에서 Timer와 Publisher를 제거한다. `count`는 초기화하지 않는다.

## 5. LifecycleNode 내부 인터페이스 확인 (25분)

### 실험 1 — 상속받은 Service 확인

**터미널 B**:

```bash
ros2 node info /lifecycle_talker
ros2 service list -t | grep /lifecycle_talker/
```

예상 핵심 서비스(파라미터 관련 서비스도 함께 나타날 수 있다):

```text
/lifecycle_talker/change_state [lifecycle_msgs/srv/ChangeState]
/lifecycle_talker/get_state [lifecycle_msgs/srv/GetState]
/lifecycle_talker/get_available_states [lifecycle_msgs/srv/GetAvailableStates]
/lifecycle_talker/get_available_transitions [lifecycle_msgs/srv/GetAvailableTransitions]
/lifecycle_talker/get_transition_graph [lifecycle_msgs/srv/GetAvailableTransitions]
```

원본에 `create_service()`가 없는데도 서비스가 존재하는 이유는 `super().__init__()`에서 LifecycleNode의 관리 인터페이스가 초기화되기 때문이다.

### 실험 2 — CLI 대신 Service 직접 호출

```bash
ros2 interface show lifecycle_msgs/srv/GetState
ros2 interface show lifecycle_msgs/srv/ChangeState
ros2 interface show lifecycle_msgs/msg/State
ros2 interface show lifecycle_msgs/msg/Transition
```

`---` 위는 요청, 아래는 응답이다. GetState의 요청은 비어 있으며 ChangeState는 Transition을 받아 성공 여부를 반환한다.

```bash
ros2 service call /lifecycle_talker/get_state lifecycle_msgs/srv/GetState '{}'
ros2 service call /lifecycle_talker/get_available_transitions lifecycle_msgs/srv/GetAvailableTransitions '{}'
```

예상 응답 핵심: `current_state`의 id=1, label=unconfigured 및 configure/shutdown 전이 목록. 실제 CLI의 객체 표현은 YAML 예시와 다를 수 있다.

```bash
ros2 service call /lifecycle_talker/change_state lifecycle_msgs/srv/ChangeState '{transition: {id: 1}}'
ros2 lifecycle get /lifecycle_talker
```

예상: `success=True`에 해당하는 응답, `inactive [2]`. A에서 `STATE inactive` 출력.

```bash
ros2 service call /lifecycle_talker/change_state lifecycle_msgs/srv/ChangeState '{transition: {id: 3}}'
ros2 lifecycle get /lifecycle_talker
```

예상: 성공 응답, `active [3]`. C에서 echo를 실행하면 메시지를 관찰할 수 있다.

| CLI | 대응 Service |
|---|---|
| lifecycle get | get_state |
| lifecycle list | get_available_transitions |
| lifecycle set | change_state (CLI는 가능한 전이도 조회) |
| topic echo | Service가 아닌 Subscription |

### 실험 3 — 상태 전이 이벤트 관찰

B에서 deactivate 및 cleanup을 실행해 Unconfigured로 되돌린다. C에서 기존 echo를 Ctrl+C로 종료하고 다음을 실행한다.

```bash
ros2 topic echo /lifecycle_talker/transition_event
```

B에서 차례대로 실행한다.

```bash
ros2 lifecycle set /lifecycle_talker configure
ros2 lifecycle set /lifecycle_talker activate
ros2 lifecycle set /lifecycle_talker deactivate
ros2 lifecycle set /lifecycle_talker cleanup
```

C의 이벤트에서 `start_state`, `goal_state`, `transition` 필드를 관찰한다. Configure의 대표적인 상태 변화는 Unconfigured(1) → Configuring(10) → Inactive(2)이다. Activate는 Inactive(2) → Activating(13) → Active(3)이다. 출력 형식과 이벤트 수신 시점은 환경에 따라 달라질 수 있다.

```text
CLI → Service 요청 → RMW/DDS → Executor
    → LifecycleNodeMixin → rcl_lifecycle 상태 머신
    → 중간 상태 → 등록된 사용자 콜백 → 반환값 평가 → 최종 상태
```

DDS 기반 RMW는 요청을 전달하며 상태 머신 자체는 rcl_lifecycle이 관리한다.

### 실험 4 — 잘못된 상태 전이 요청

현재 Unconfigured인지 확인한 후 B에서 실행한다.

```bash
ros2 lifecycle get /lifecycle_talker
ros2 lifecycle set /lifecycle_talker activate
ros2 lifecycle get /lifecycle_talker
```

예상: activate가 현재 허용된 전이가 아니라는 오류, 상태는 Unconfigured 유지. 정확한 오류 문구는 CLI 버전에 따라 다를 수 있다. CLI의 사전 검사를 우회하는 직접 Service 요청도 비교한다.

```bash
ros2 service call /lifecycle_talker/change_state lifecycle_msgs/srv/ChangeState '{transition: {id: 3}}'
ros2 lifecycle get /lifecycle_talker
```

예상: 실패 응답, 상태 유지. Configure가 선행되어야 한다.

### 실험 5 — 오버라이딩과 콜백 테이블 확인

A와 C에서 Ctrl+C로 실행을 종료한다. 원본 파일을 보존하기 위해 복사본을 만든다.

```bash
cp lifecycle_talker.py lifecycle_talker_debug.py
nano lifecycle_talker_debug.py
```

생성자의 `self.count = 0` 바로 아래에 다음을 같은 들여쓰기(8칸)로 추가한다.

```python
        print('MRO:', [cls.__name__ for cls in type(self).__mro__])
        for state_id, callback in self._callbacks.items():
            print(f'{state_id}: {callback.__qualname__}', flush=True)
```

nano에서 Ctrl+O, Enter, Ctrl+X로 저장 후 실행한다.

```bash
python3 lifecycle_talker_debug.py
```

예상 핵심 매핑(출력 순서는 다를 수 있음):

```text
10: LifecycleTalker.on_configure
11: LifecycleTalker.on_cleanup
12: LifecycleTalker.on_shutdown
13: LifecycleTalker.on_activate
14: LifecycleTalker.on_deactivate
15: LifecycleNodeMixin.on_error
```

`_callbacks`는 Jazzy 구현의 내부 속성이므로 공개 API가 아니다. 버전 차이로 접근할 수 없다면 이 진단 코드만 제거한다. MRO는 Python의 메서드 탐색 순서이다. 부모가 `self.on_configure`를 등록할 때 실제 객체가 자식 클래스이므로 오버라이딩된 메서드가 등록된다. `on_error`는 재정의하지 않아 부모 구현을 사용한다.

### 실험 6 — Inactive에서도 Timer가 실행되는지 검증

A를 종료한 뒤 debug 파일의 `tick()` 첫 줄에 다음을 추가한다(기존 if문과 동일한 들여쓰기).

```python
        print(f'TICK activated={self.pub is not None and self.pub.is_activated}', flush=True)
```

A에서 debug 파일을 재실행한다. B에서 configure, activate, deactivate를 순서대로 실행하며 각 단계에서 2초 정도 관찰한다.

| 단계 | A의 예상 로그 | C의 echo |
|---|---|---|
| configure | TICK activated=False 반복 | 새 메시지 없음 |
| activate | TICK activated=True 반복 | 메시지 발행 |
| deactivate | TICK activated=False 반복 | 새 메시지 없음 |

이 실험은 일반 Timer가 Lifecycle 상태에 의해 자동 정지하지 않음을 보여준다. 진단 출력은 실행 시간에 영향을 줄 수 있으므로 성능 측정에는 사용하지 않는다.

### 실험 7 — 부모 콜백 생략의 영향 (심화)

A를 종료하고 debug 파일에서 `on_activate()`의 `return super().on_activate(state)` 한 줄만 다음으로 변경한다.

```python
        return TransitionCallbackReturn.SUCCESS
```

A에서 재실행하고 B에서 configure, activate, get을 실행한다. C에서 echo를 실행한다.

예상: 노드 상태는 Active이지만 A의 TICK activated=False가 계속되고 메시지는 발행되지 않는다. 상태 머신 성공과 Publisher 활성화는 별개이다. 실험 후 debug 파일을 종료하고 원본을 다시 실행한다.

## 6. 안전한 종료 및 원본의 한계 (5분)

원본 노드를 새로 실행한 상태에서 B에서 다음을 실행한다.

```bash
ros2 lifecycle set /lifecycle_talker shutdown
ros2 lifecycle get /lifecycle_talker
```

예상: `finalized [4]`. A에서 `STATE finalized`가 출력되지만 spin이 자동 종료되지는 않는다. A에서 Ctrl+C로 프로세스를 종료한다. C의 echo도 Ctrl+C로 종료한다.

원본의 on_shutdown은 로그 출력과 SUCCESS 반환만 수행한다. Active에서 직접 shutdown하면 Timer와 Publisher 활성화 상태가 남아 발행이 지속될 가능성이 있다. 실제 로봇에서는 이 구현을 그대로 안전 정지에 사용하지 않는다. 정상 운영에서는 deactivate → cleanup → shutdown 순서를 적용하고, 제품 코드에서는 shutdown 콜백에서도 자원을 해제하도록 구현한다. 로그의 STATE 문구는 전이 확정 전 출력될 수 있으므로 실제 상태는 get으로 확인한다.

## 7. 문제 해결

| 증상 | 확인 및 조치 |
|---|---|
| ros2: command not found | `source /opt/ros/jazzy/setup.bash` 실행, 설치 확인 |
| ModuleNotFoundError | ROS 환경 source 및 시스템 python3 사용 확인 |
| Node not found | A 실행 여부, 세 터미널 ROS_DOMAIN_ID 일치 확인 |
| 전이 실패 | `ros2 lifecycle get`, `ros2 lifecycle list`로 현재 상태 확인 |
| echo에서 타입을 찾지 못함 | configure 후 다시 실행 |
| Inactive에서 echo 무출력 | 정상 동작 |
| Active인데 발행 없음 | 부모 on_activate 호출, 토픽 이름, QoS 및 도메인 확인 |
| 동일 노드 이름 중복 | 기존 실습 프로세스를 해당 터미널에서 Ctrl+C로 종료 |
| Cleanup 후 토픽이 남음 | echo 종료, 다른 Publisher/Subscriber 존재 여부 및 discovery 갱신 확인 |

## 8. 학습 결과 기록 및 확인 문제 (5분)

| 확인 항목 | 관찰 결과 | PASS/FAIL |
|---|---|---|
| 초기 상태 Unconfigured | | |
| Configure 후 Inactive 및 Publisher 존재 | | |
| Activate 후 메시지 발행 | | |
| 목표 5Hz 근처 측정값 | | |
| Deactivate 후 발행 중단 | | |
| Cleanup 후 자원 제거 | | |
| Service 직접 호출 성공 | | |
| 잘못된 전이 거부 | | |
| 콜백 테이블 확인 | | |
| Inactive Timer 실행 확인 | | |

1. Configure와 Activate를 구분하는 이유는 무엇인가? — 자원 준비와 기능 활성화를 분리하기 위해서이다.
2. DDS가 on_configure를 직접 호출하는가? — 아니다. 통신 계층은 요청을 전달하고 Lifecycle 프레임워크가 콜백을 호출한다.
3. Active 상태이면 반드시 메시지가 발행되는가? — 아니다. 관리형 Publisher 활성화와 실제 콜백 실행이 필요하다.
4. Finalized와 프로세스 종료는 같은가? — 아니다. 별도의 실행 종료 및 자원 정리가 필요하다.

## 9. 공식 참고 자료 및 검증 범위

- [ROS 2 Managed Nodes 설계](https://design.ros2.org/articles/node_lifecycle.html)
- [Jazzy rclpy Lifecycle API](https://docs.ros.org/en/jazzy/p/rclpy/rclpy.lifecycle.html)
- [Jazzy lifecycle_msgs](https://docs.ros.org/en/jazzy/p/lifecycle_msgs/)
- [Jazzy LifecycleNode 구현](https://github.com/ros2/rclpy/blob/jazzy/rclpy/rclpy/lifecycle/node.py)
- [Jazzy ros2 lifecycle CLI 구현](https://github.com/ros2/ros2cli/tree/jazzy/ros2lifecycle)

본 가이드는 대화에서 제공된 원본 코드와 기존 해설을 기반으로 작성했다. 실제 저장소의 패키지 경로 및 실행 파일 등록명은 확인하지 않았으며, 신규 Jazzy 실행 검수와 링크의 실시간 재확인은 수행하지 않았다. 모든 터미널 출력은 예상 결과이며 실제 관찰 결과를 기록해 검증해야 한다.
