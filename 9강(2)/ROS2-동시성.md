# rclpy.Spin
- 등록과 실행은 별개다. 
> [작업 준비] --> [실행 가능 확인 **Executor**] --> [동시 실행 규칙 **Callback Group**] --> [작업 수행**Callback**]

- Executor: 명령 수행
- Callback Group: Callback의 규칙 정의

## 내부 구조
```py
node.spin()
```
---
```bash
ex = SingleThreadedExecutor()
ex.add_node(node)
ex.spin()
```
> 위의 spin과 아래의 spin은 다르다. 

하나의 노드에서 여러개의 Callback이 존재할 수 있다. 다음의 상황을 가정한다.

- 인지 Callback-**영상 처리**(80ms)
- 제어 Callback-**모터 제어**(20ms)

- 버벅거림의 핵심 원인:
    - 인지 Callback이 실행중인 동안, 제어 Callback은 중지된다

## Callback Blocking
- 실행 자원이 점유되면 제어 기회가 준비되어도 실행할 수 없다.
- 일반적으로 Callback동안 다른 Callback이 끼어들 수 없다. 

### 짧은 Callback
일종의 예방책, Callback을 짧게 유지함.
- Callback만 짧게 받고, 처리는 다른 worker를 둔다. 
    - 다른 노드로 넘겨서, 현재의 노드에서는 제어 Callback을 늦지않게 받는다.

### MultiThreadeExecutor
- 실행 자원을 늘린다: 여러 Callback을 동시에 실행할 수 있도록 한다. 
- 두개 이상의 실행 흐름을 하나의 노드로 가져간다 
- 추가적인 worker를 둘 필요 없이, 하나의 노드에서 처리한다. 

```bash
executor = MultiThreadedExecutor(
    num_threads=4) # Executor의 개수
```
*executor는 많을수록 좋은가?*

#### Mutally Exclusive
    - 상호배타적, 둘은 양립할 수 없다. (디폴트 상태)
    - 서로 다른 Callback은 양립할 수 없다. 
    - 아무리 Executor가 많더라도 하나만 사용하게된다.(개선효과 없음) 
    - 이들을 서로 양립하게 만들 수 있다: Reentrant(재진입가능)

#### Reentrant
    - 여러개의 Thread를 사용할 수 있음
    - 같은 그룹의 Callback, 동일한 Callback의 여러 실행이 가능 (동시에 존재할 수 있게 됨)
    - Callback의 처리 중에 다른 걸 진행할 수 있다.
    - 다만, 같은 Thread내에서는 공유자원(데이터/힙영역)에 대해서 건들면 안될 데이터를 건들수도 있다. 
    - 동시 처리를 해버린다면 변경 시점이 다르기 때문에 데이터가 꼬일 수 있음.  

### 인자를 제어와 다른 그룹에
- 애초에 인지/제어 기능을 다른 그룹에 묶는다는 것
- 이대로 MultiThreadExecutor에 집어넣으면 알아서 다른 Thread에서 진행한다.

*그러면 Reentarnt는 설정 안해도 되나?*

## RaceCondition
- 복합 갱신에서 발생하는 위험: 읽기,수정,쓰기 가변 객체의 동시 변경 등 데이터 불변식이 깨지는 상황
- 각기 다른 Callback이 같은 공간에 간섭할 때, 이들의 순차성을 기대했다면 그것이 파괴될 수 있다.

### Mutex / 같은 그룹에 포함
- 특정 Callback은 순차적으로 흘러가도록 설정한다. 
- 하나가 건들때는 다른 하나가 건들지 못하도록 지연시킨다.
- `self.lock`, `self.snapshot`: 해당 snapshot에 대해서는 lock이 해제되기 전까지 다른 Callback이 건들 수 없다. 
- `std:mutex`, `std:lock_guard`: C++에서의 구현법


# Spin
- Event가 들어올때만 동작, 기본적인 상태는 Sleep으로 되어있음.
- 종료될 때까지 반복처리 

## spin_once
한번만 spin 한다: 한번만 동작하고, 프로그램으로 복귀한다.
```py
rclpy.spin_once(time_out =0.01) #0.01초 기다리고, 다음 프로그램으로 넘어간다. 
```

## spin_until_future_complete
- client가 요청을 보내고 server를 통해 받는다. 
- 이때 서버가 반환해도, Client도 응답 기회가 있어야함. 해당 future(목표)에 대해서, 이것이 수행되면 프로그램으로 복귀한다. 
- future가 완료될 때 까지 Spin한다는 것
> **future**: 나중에 발생할 것을 예상하는 객체

# 실행 모델에서의 고려 사항
- 시간 예산: 지연, 실행시간, Timer 주기
- 실행 구조: 짧은 콜백 -> Worker/그룹 분리-> 실제 측정
- 공유 상태: ME그룹 또는 Mutex로 불변식 보호
- 응답 처리: 요청 후 반환, Future완료 확인 등