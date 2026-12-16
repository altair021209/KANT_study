# ROS 2 동시성 — Executor와 Callback Group

> **콜백 등록과 실행은 별개다.** 구독이나 타이머를 만들 때 실행할 함수를 등록한다. 이후 실행기(Executor)가 준비된 작업을 찾아 콜백 그룹의 규칙에 따라 실행한다.

메시지 도착·타이머 만료 → 실행기가 준비된 작업 확인 → 콜백 그룹이 동시 실행을 허용하면 콜백 실행

## 1. `spin()`과 실행기

이미 초기화된 노드 `node`를 실행하는 두 가지 방법을 비교해 보자.

**기본 실행기 사용**

```python
rclpy.spin(node)
```

**실행기를 직접 만들고 노드 등록**

```python
from rclpy.executors import SingleThreadedExecutor

executor = SingleThreadedExecutor()
executor.add_node(node)
executor.spin()
```

`rclpy.spin(node)`은 실행기를 따로 지정하지 않으면 전역 `SingleThreadedExecutor`를 사용한다. 두 번째 예제에서는 직접 만든 실행기에 노드를 등록한다. 두 경우 모두 해당 실행기는 한 번에 콜백 하나를 실행한다.

## 2. 긴 콜백이 제어를 지연시키는 이유

한 노드에서 영상 처리와 모터 제어를 함께 수행한다고 가정하자.

| 콜백 | 작업 | 시간의 의미 |
| --- | --- | --- |
| 인지 | 영상 한 프레임 처리 | 실행 시간 80 ms |
| 제어 | 모터 명령 갱신 | 목표 주기 20 ms(50 Hz) |

단일 스레드에서 인지 콜백이 0 ms에 시작하고 제어 타이머가 20 ms에 만료되면, 제어 콜백은 인지 처리가 끝나는 80 ms까지 **최소 60 ms를 기다린다.** 이렇게 실행할 준비가 된 콜백이 다른 작업에 막히는 현상을 콜백 블로킹(Callback Blocking)이라고 한다.

> 영상 처리 시간은 제어 주기의 4배다. 실제 지연과 누락 횟수는 타이머가 만료되는 시점과 작업 순서에 따라 달라진다.

### 지연을 줄이는 방법

- **콜백을 짧게 유지한다.** 영상 수신 콜백은 최신 프레임만 전달하고, 무거운 처리는 별도 작업 스레드(Worker)나 독립 실행기에서 동작하는 노드에 맡긴다.
- **동시 실행을 허용한다.** `MultiThreadedExecutor`로 실행 스레드를 늘리고, 인지와 제어가 동시에 실행될 수 있도록 콜백 그룹을 구성한다.

## 3. 멀티스레드 실행기와 콜백 그룹

```python
from rclpy.executors import MultiThreadedExecutor

executor = MultiThreadedExecutor(num_threads=4)
executor.add_node(node)
executor.spin()
```

같은 노드에서 `callback_group`을 생략하면 기본 상호 배타 그룹에 속해 한 번에 하나씩 실행된다. 특정 스레드에 고정되는 것은 아니다.

**같은 그룹에서 동시 실행을 허용하려면** 노드 생성자에서 구독과 타이머에 같은 그룹을 지정한다.

```python
from rclpy.callback_groups import ReentrantCallbackGroup

self.group = ReentrantCallbackGroup()
self.camera_sub = self.create_subscription(
    Image, "/camera/image_raw", self.on_image, 10, callback_group=self.group
)
self.control_timer = self.create_timer(0.02, self.on_control, callback_group=self.group)
```

`Reentrant`는 같은 콜백의 중복 실행도 허용한다. 인지와 제어만 서로 겹치게 하려면 각각 별도의 `MutuallyExclusiveCallbackGroup`에 넣어도 된다.

## 4. 공유 데이터와 경쟁 상태(Race Condition)

인지 콜백이 물체의 위치와 측정 시각을 차례로 갱신하는 중에 제어 콜백이 값을 읽으면, **새 위치와 이전 측정 시각**을 함께 사용할 수 있다. 이처럼 실행 순서에 따라 결과가 달라지는 문제가 경쟁 상태다.

- **같은 상호 배타 그룹에 배치**하면 두 콜백이 순차적으로 실행된다. 긴 인지 작업이 제어를 다시 지연시킬 수 있다.
- **뮤텍스(Mutex) 사용** 시 두 콜백이 같은 잠금으로 공유 데이터에 접근하는 구간만 보호한다.

```python
# 생성자에서 self.lock = threading.Lock(), self.snapshot = None으로 초기화

# 인지 콜백에서 계산을 마친 뒤 결과를 함께 저장
with self.lock:
    self.snapshot = (position, timestamp)

# 제어 콜백에서 일관된 값 한 쌍을 가져옴
with self.lock:
    snapshot = self.snapshot
```

영상 처리와 제어 계산은 잠금 밖에서 수행한다. 위 예제는 저장한 값을 이후에 직접 변경하지 않는다고 가정한다. C++에서는 `std::mutex`와 `std::lock_guard`를 사용할 수 있다.

## 5. 상황별 `spin` 함수 선택

| 함수 | 동작과 반환 시점 |
| --- | --- |
| `rclpy.spin(node)` | 준비된 작업이 없으면 대기하고, 종료될 때까지 반복 처리한다. |
| `rclpy.spin_once(node, timeout_sec=0.01)` | 최대 10 ms 동안 작업을 기다린다. 작업 하나를 처리하거나 대기 시간이 지나면 반환한다. |
| `rclpy.spin_until_future_complete(node, future, timeout_sec=5.0)` | Future가 완료되거나 제한 시간이 지나거나 실행이 종료되면 반환한다. |

> `spin_once()`의 10 ms는 **작업을 기다리는 시간**이다. 이미 시작한 콜백을 10 ms 후에 중단시키지 않는다.

### 서비스 응답과 Future

`Future`는 비동기 요청의 완료 여부와 결과를 확인하는 객체다. 서버가 응답한 뒤 클라이언트 측 실행기도 응답을 처리해야 Future가 완료된다.

- **독립적인 메인 함수**에서는 `spin_until_future_complete()`가 반환된 뒤 `future.done()`으로 완료 여부를 확인한다. 시간 초과만으로 서버 작업이 취소되지는 않는다.
- **이미 실행 중인 콜백 안**에서는 `call_async()`로 요청을 보내고 현재 콜백을 반환한다. 완료 콜백에서 결과를 처리하면 같은 상호 배타 그룹에서 응답 처리가 막히는 상황을 피할 수 있다.

## 6. 실행 구조 점검

- [ ] 콜백 실행 시간과 타이머 목표 주기를 구분했는가?
- [ ] 오래 걸리는 처리를 분리하고, 동시에 실행할 콜백의 그룹을 확인했는가?
- [ ] 공유 데이터를 읽고 쓰는 모든 경로가 같은 보호 규칙을 따르는가?
- [ ] 실제 부하에서 제어 콜백의 호출 간격과 최대 지연을 측정했는가?
