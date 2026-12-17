# 통신원리
- client가 목표에 고유식별자(UUID)를 붙이면 같은 작업을 다시 요청해도 두 목표를 구별할 수 있다.
- 상태머신: 목표전송 -> 서버응답 (수락/거부) -> 목표 수락 -> 작업 실행 -> 최종 결과 확인

# Action 구성
3채널의 Server와 2개의 Topic으로 구성되어있다. 
## Service(3)
- Action Client <---> Action Server
    - **send_goal**: 목표 전송 / 수락 여부
    - **get_result**: 최종 상태 / 결과 조회
    - cancel_goal: 취소 요청 / 수락 여부
## Topic(2)
- Action Client <---- Action Server
    - **feedback**: 목표별 진행 데이터
    - status: 목표별 상태 목록 

Action Timer를 정의할 때는 send_goal, get_result, feedback을 정의하면 된다.

# Action output
ros2 interfaces show action_tutorials_interfaces/actiton/Fibonacci

```bash
#Goal (srv req)
---
#Result (srv req)
---
#Feedback (topic)
```

# Action Server

## main-입력값 parsing

일단 메인은 이렇게 구성되어있습니다.
```py
#main
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--custom', action='store_true')
    args = parser.parse_args(remove_ros_args()[1:])
```
> 전달받은 명령 인자를 처리하는 부분.
- `--custom`은 사용자가 입력할 수 있는 옵션 이름이고, `action='store_true'` 여기서는 옵션이 입력되면 true, 아니면 false라고함.
-  `action`인자는 True일때 Action서버가 생성된다. 라고 보면 됨.
- `parse_args` 구문을 통해 온갖 인자 중 **사용자가 입력한 인자** 만 args 객체에 남긴다. 

```py
rclpy.init()
node = FibonacciServer(args.custom)
```
이렇게 되면 이제 서버 설정을 하러 해당 구문으로 이동해야합니다.

## Class - Action server 정의
```py
class FibonacciServer(Node):
    def __init__(self, custom=False):
        super().__init__('fib_server', namespace = '/ch11/lesson')
```
- 이때 `namespace`라는 옵션이 있는데, 이게 다르기만 하면 같은 로직을 그대로 사용할 수 있어서 이런 식으로 분리를 많이 한다네요. 
- `'/ch11/lesson'` 이렇게 `/`를 쓰는 이유는, ROS2특성상 모든 구성요소를 디렉토리로 파악하는데, 그렇기에 같은 형식을 취해야한다고 합니다. 

```py
# Class FibonacciServer
    self.kind, name = select_action(custom)
    self.server = ActionServer( #ActionServer객체 생성
         self, self.kind, name, self.execute,
         goal_callback=self.check,
         cancle_callback=self.cancle,
         callback_group=ReentrantCallbackGroup() #CallbackGroup지정, 같은 그룹 내에서 여러개의 스레드에 작업을 할당하도록 설정할 수 있다. 
    )
```
Action 타입과 통신 이름을 결정하고, Action server를 생성하는 과정이 들어가있음. 
- `select_action`:`custom`에 따라서 Action타입`kind`와 이름`name`을 반환함, 튜플로 저장. 
- `execute`: 실행자, 그러니까 goal을 실제로 수행할 callback
- `goal_callback`: client의 요청에 호출할 callback, 여기서는 `.check`를 반환해서 목표가 멀쩡한지 확인한다. 
    - 여기서 맞으면 **ACCEPT**를, 맞지 않는다면 **REJECT**를 반환. 
- `cancle_callback`: 목표 취소를 요청했을 때 호출할 callback을 지정, 여기서는 `.cancle`을 지정, 바로  **ACCEPT**를 반환 

여기까지 되었다면 `self.execute` 가 어떻게 지정되는지 봅시다. 

## Class - Executor 설정
여기서는 사실 이것만 보면 됩니다. 나머지는 평범한 코드라서 중요친 않아요.
```py
def execute(self, handle):
    # 취소 요청 확인
    if handle.is_cancel_requested:
        result = self.kind.Result() #결과에는 ActionServer타입의 Result 객체 생성
        result.sequence = seq
        handle.canceled() # handle 객체를 통해 실행 상태를 Cancle상태로 만듭니다.
        return result
```
- `handle`은 Service통신의 future 객체, 개별 goal의 요청 데이터, 실행 상태를 관리하는 객체입니다.
- `if handle.is_cancle_requested`구문에서는 취소 요청을 확인하고, 상태를 **CANCELED**, 결과를 반환합니다. 

```py
    # 피드백 전달
    fb = self.kind.Feedback()
    fb.partial_sequence = seq.copy()
    handle.publish_feedback(fb)

    # 최종 결과 반환
    result = self.kind.Result()
    result.sequence = seq 
    handle.succeed()
    return result
```
- 여기서부터는 Topic 통신에 해당하는 부분입니다.Feedback객체를 Client에게 전달하는 단방향 통신으로, `spin`에 의해 지속적으로 상태를 통보합니다.
- `Feedback()`객체를 만들어 거기에 `.partial_sequence에 정보를 넣습니다.`
- 이후 `handle.publish_feedback(fb)`를 통해 publisher의 역할을 갖습니다. 
- 최종 결과는 위의 코드와 동일합니다. 


## main - Executor 정의 및 실행

```py
#def main
    executor = MultiThreadedExecutor(num_threads=2)
    executor.add_node(node)
    try:
        executor.spin()
    finally:
        #실행기를 닫고,
        node.server.destroy()
``` 
이 부분은 이제 비교적 단순합니다.
- executor를 MultiThreaded로 지정해주고, 
- executor를 `spin`시킵니다.
- 마지막으로 종료시에는 거의 비슷한데, `.server.destroy()`로 서버를 닫아줍니다. 

## 정리
### 코드내용을 정리하면 이렇습니다.

1. ros2명령에서 필요한 인자만 parsing 합니다.
2. 서버 객체를 작성, `.server`에 `ActionServer`객체를 저장합니다.
3. `ActionServer` 객체에 타입, 이름, 실행Callback, 목표달성시Callback, 취소Callback, Callback_group을 지정합니다. 

### 여기서 진행하는 통신은 이렇게 나눌 수 있습니다.
- Service
    - `goal_callback`: goal 요청 및 수락/거절 관리
    - `cancle_callback`: 취소 요청 및 수락/거절 관리
    - `return result`:결과 요청에 대한 응답 데이터 반환 <----- 연산의 핵심 자리.

- Topic
    - `handl.publish_feedback(fb)`: 피드백 발행
    - `handle.succed()`, `handle.cancle()`: 상태 변경에 따른 satus발행

> 따라서, 위의 기능들을 수행할 수 있는 ActionServer가 구축, 작동됩니다.

# Action Client

## main-요청할 인자 지정
ActionServer와 동일한 방법으로 parsing 합니다. ROS2 명령어에서 특정 부분만 보낼것입니다.
```py
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--order', type=int, chioces=range(0,21), defluat=8)
    parser.add_argument('--cancle', action='store_true') # action이 false일 경우 최종 결과까지 정상진행
    #----------------------------------
    args = parser.parse_args.(remove_ros_args()[1:])
```
여기 두번째 줄만 잘 본다면 나머지는 형식이 같기에 이해할 수 있습니다.
- `'--order'`: 요청할 인자의 값입니다. 옵션으로 지정할것이기에, `--`를 앞에 붙입니다.
- `type`, `int` , `default`: 인자의 타입, 범위, 디폴트 값을 지정합니다.

```py
    if args.cancle and args.order < 7:
        parser.error("error message")
    rclpy.init()
    node = FibonacciClient(args.custom)
```
아주 단순하게, args.cancle값과 order의 값이 마음에 안들면 에러 메시지를 발송합니다. 이제 node 구성으로 떠납니다.

## Class-ActionClient 정의
```py
def __init__(self, custom=False):
    super().__init__('fib_client', namespace='/ch11/lesson')
    self.kind, self.name_hint = selection_action(custom) #여기서 타입과 이름을 결정합시다.
    self.client = ActionClient(self,self.kind, self.name_hint)
```
사실 ActionServer와 다르게 ActionClient작성에는 인자가 많지 않습니다. 다시 메인으로 돌아가서, ActionClient을 어떻게 작동할지 봅시다.

## main-ActionClient 작동요청
```py
#main
    try:
        return node.run(args.order, args.cancle)
    finally:
        node.client.destroy()
        node.destroy_node()
        rclpy.try_shutdown()
```

- 메인 함수에서는 node.run으로 ActionClient를 작동시킵니다. 재밌는 점은 이걸 반환값으로 삼는다는 것입니다. 
- Action통신에서는 Client가 입력을 받고, 이를 반환하는 개념으로써 노드를 작동시키게 됩니다.
- 전달 인자는 두개, args.order, args.cancle입니다. 

## Class - 노드의 작동 요청 
```py
def run(self, order, cancle=False):
    client = self.client 
    count = 0 #호출마다 카운토를 새로 만듦, 이전의 목표의 피드백이 섞이지 않게 함.  
```
- 다른 노드들과 다른 지점은, Client는 main에서 직접 호출하여 필요한 통신 이벤트를 스스로 처리하도록 설계했습니다.
- 만약 다른 callback에서 호출하는 경우 계속해서 응답을 기다리는 DeadLock상태가 발생할 수 있다고 합니다.
- 이게 spin내부에서 spin을 작동시키는 형태가 되어서 그런 듯. 여러개의 응답을 처리할 수도 있고. 

```py
    if not client.wait_for_server(timeout_sec=5.0): #현재 서버가 연결 가능한 상태인지 확인합니다 5초 기다립니다.  
        raise TimeoutError("eror message")
    goal = self.kind.Goal()
    goal.order = order
    pending = client.send_goal_async(
        goal, feedback_callback=feedback)
    handle = wait(self, pending, 5,0) 
```
서버가 지금 뭘 받을 수 있는 상태인지 확인, goal 객체를 전송해서 응답을 기다리는 과정입니다.
- `goal` 서버에 수행욜 요청하는 작업의 목표와 조건을 담는 메시지. 여기서는 입력값, 결과, 피드백을 받아옵니다.
- 서버에서는 Result와 Feedback을, 여기서는 odrer(입력값), Feedback을 요청합니다. 

- `pending`서버의 goal수락 여부를 담게 될 Future객체. 여기에서 두 가지 통신 방식이 들어갑니다.
    - `send_goal_async()`: Service - 수락 여부를 요청.
        - 비동기방식이기 때문에 서버 응답을 기다리지 않고 즉시 객체를 반환한다. 
    - `feedback_callback`: Topic - Feedback 수신 처리를 등록.
- 이제 요청 응답을 대기, 결과를 반환할 `handle` 객체를 생성합니다.

### wait-goal의 응답 대기 
```py
def wait(node, future, timeout=30.0):
    rclpy.spin_until_future_complete(node, future, timeout_sec=timeout)
    if not future.done():
        reaise TimeoutError("error msg")
    if future.cancelled():
        raise RuntimeError('error msg')
    return future.result()
```
`wait()`는 비동기로 요청한 작업의 응답을 기다리고, 응답의 데이터를 반환하기 위해 정의한 함수. 여기서는 Goal(pending)의 응답을 기다립니다. 
- future가 끝나지않은 상태이거나 취소되었다면 에러 발생. 
- 이제 `future.result()`의 형태로 비동기로 요쳥된 goal의 수락 여부를 파악할 수 있습니다.

## Class - goal 수락 여부
```py
if not handle.accepted:
    print("REJECTED")
    return 2
```
만약 거부되었다면, REJECTED를 출력하고 노드를 종료합니다.

```py
final = hanlde.get_result_async()
matched=False
```
- 최종 결과를 비동기로 요청하고, 그 결과를 `final` 객체에 저장합니다.
- `matched`취소 요청이 수락되었으며, UUID가 일치하는지 저장할 변수.

```py
if cancle:
    deadline = time.monotonic() + 12.0
    while count < 4 and not final.done():
        if time.monotonic() >= deadline:
            raise TimeoutError("error msg")
        rclpy.spin_once(self, timeout_sec=0.2)
    if not final.done():
        request = handle.cancle_goal_async() #취소 요청
        reply = wait(self, request, 5.0) # 취소 요청에 대한 응답
        ids = [g.goal_id for g in reply.goals_cancling]
        # 다른 목표에 대한 응답을 성공으로 판단하지 않도록, UUID를 비교하기 위해 이들을 리스트로 따옴
        matched = (reply.return_code==0 and handle.goal_id in ids)
        #만약 handle의 id와 reply의 id가 일치할때만 True로 바꿈. 
```

- Feedback 수신 횟수가 4회 미만인데도 안 끝났다면 TimeoutError발생.
- `rclpy.spin_once`:feedback이 수신되면 callback 한번 실행.
- 만약 작업이 완료되지 않았다면, 취소요청 `handle.cansle_goal_async()`형태의 future객체로 보냄`reply`에 결과 저장.
- 그리고 취소 요청이 정상적으로 처리되었는지, UUID가 들어있는지(goal이 실제 취소 대상에 포함되었는지 확인한다.)
    - 다른 goal에 대한 응답을 성공으로 판단하지 않기 위함. 

## Class - 응답 결과 보고
```py
response = wait(self, final)
print(response.status, STATES.get(response.status, "OTHER"))
print(list[response.result.sequence]) # 결과를 여기서 본다. 

if cancle:
    return 0 if matched and response.status == GoalStatus.STATUS_CANCLED else 3
return 0 if response.status == GoalStatus.STATUS_SUCCEEDED else 3
```

- 응답을 받는다. 이때는 앞서 요청했던 `final`을 꺼냅니다. 최종
- 그래서 만약 CANCLE이 제대로 된게 맞다면 정상종료, 아니라면 에러발생
- 만약 응답 성공이라면 정상종료, 아니라면 에러발생

## 정리
코드 내용을 정리하면 다음과 같습니다.
- main에서는 인자를 parsing, 그리고 ActionClient 노드를 만들고, `node.run`으로 실행까지 한다.
- `run` client 객체를 따로 생성하고, 거기서 요청한다.
- 목표 `goal`응답을 받기 위한 객체를 정의, 이를 가지고 다음 요청들을 검증한다. 
    - 응답의 수락 여부
    - 결과 반환
    - 취소 요청 확인. 내부에서 실제 목표에 대한 취소 내용이 맞는지 UUID로 검증한다.
- `response`는 `final`에서 그대로 꺼낸다. 이때 응답 결과에 따라 종료를 결정한다.
    - succeeeded: 정상종료
    - 취소 요청한 목표가 실제로 취소되었다면: 정상종료
- 한번만 수행되므로, 그렇게 완료되면 노드를 종료합니다. 