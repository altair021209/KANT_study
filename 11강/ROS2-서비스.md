ROS2는 사용화를 목적으로 했기 때문에 Action의 비중과 중요도가 높다.


# Service 통신
Client의 요청 --> Server의 연산 --> Client의 응답처리 

- server의 역할:
요청이 들어오면 실행기가 Callback을 호출, Callback에서는 두 수를 더해 응답을 담음.

- Client의 역할
비동기 요청을 보낼 때 Future 를 받음. 실행기가 응답을 처리하면 Future에서 결과를 읽음.

- Service의 type을 확인하는 경우, 요청 / 응답의 type이 쌍으로 묶여있음

## Server의 생성
```py
self.service=self.create_service(AddTwoInts, name, self.on_request)

def on_request(self, request, response): #콜백함수
    response.sum = request.a + request.b
    print(f"{request.a} + {request.b} = {response.sum}")
    return response #이게 핵심이야. 응답을 보내야한다
```
Topic통신과 비슷한 느낌인데, Topic명 대신 service 이름이 들어간다는 점이 다르다

## Client의 생성

```py
#main
parser = argparse.ArgumentParser() #외부의 문자열을 프로그램 내부로 사용할 수 있도록 하는 객체
parser.add_argument('a', type=int)
parser.add_argument('b', type=int) # parser에 함수 인자 변수를 등록 

args = parser.parse_args(remove_ros_args()[1:]) 

if max(abs(args.a), abs(args.b)) > 1000: # 예외처리
    parser.error('')
rclpy.init()
node = AddClient()
node.run(args.a, args.b) 
```
- `ArgumentParser(a,b)` 이러면 [0, a, b]의 형식의 리스트로 들어온다(C++에서는 벡터로)
- `parser.parse_args` 전부 String으로 가져온다
- `remove_ros_args` ros의 argument를 모두 제거한다. 
    - ros argument는 `:=`의 형식으로 등록되는데, 이런게 제거되고, 남은건 앞서 add_argument로 추가한 변수만 남음 ->[a, b]
    - 앞서 a, b의 타입을 지정했기에, 이들이 int으로 간주된다.
 
```py
self.client = self.create_client(AddTwoInts, name)
```

```py
def run(self, a, b):
    client = self.client
    if not client.wait_for_service(timeout_sec=5.0):
        print('')
        return 2
    req = AddTwoInts.Request(a=a, b=b)
    future = client.call_async(req) #Ros내에서 request와 response를 관리하는 객체
    rclpy.spin_until_future_complete(self, future, timeout_sec=5.0) 

    if not future.done(): #이게 완료되지 않았다면?
        client.remove_pending_request(true)
    if future.cancelled() or future.exception() is None:
        retur 4 #future가 캔슬되거나 기대값에 아무것도 없다면 에러

    response = future.result() #.result라는 객체를 통해서 response를 내보냄. 

    if response is None:
        return 4

    return 0
```

- `async`: 이전 실행이 완료되지 않아도, 다음 작업을 요청하도록 함
    - Data를 request 하는 과정에서 Server가 작업중이더라도 기다리지 않고 다음 작업을 한다. 
- 코드 자체에서 예외처리 코드가 많음

- `future.exception()` 서버 단에서 예외가 있다면 여기에 예외코드가 생김

## Service 호출 방식

```bash
# A
ros2 run ch_11_lab_add_server


# B
ros2 service list -t
ros2 service call /ch11/lesson/add_two_ints example_interfaces/srv/AddTwoInts "{a:3 b:4}"
# client를 만드는 대신, service call을 들어서 테스트해볼 수도 있음. 
```
*나중에 여기서 꼭 서비스 흐름을 내 나름대로 정리해봅시다* 

# Parameter
필요한 parameter값을 별도의 서버에 저장해두고, 필요할때 꺼내올 수 있도록 한다.
- declaer_parameter(): 서버에 parameter를 등록하고 싶다. 
- set_paramater() :parameter 서버에서 설정값을 업데이트한다. -> 이후 Callback을 호출할 수 있음
- get_paramater() :parameter 서버에서 설정했던 값만 가져온다. (원래 각종 파라미터가 들어있음)


## 환경 설정
```bash
ros2 interface show action_tutorials_interfaces/action/Fobonacci #이러면 아까의 결과물이 나온다. 
```


## 편의성 명령어

```bash
colcon build --stmlink-install
```
colcon의 편의성 명령어

```bash
export Ros_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
# 127.0.0.0.1
```
IP를 지정할 수 있는데, 이번 경우에는 Localhost(컴퓨터 내)에서만 등록함

```py
namespace = 'ch11/lesson'
```
namespace가 모든 노드의 이름 앞에 붙는다. 
- 이렇게 하면 노드를 구분하기 쉬워진다. 
- namespace만 바꿔서 다른 노드에 동일한 이름을 사용할 수 있다. 

## 실생활 예시
- Service: 3번 테이블의 좌표가 어디인가요?->좌표를 한번 응답
- Topic: 로봇의 현재 위치를 추적, 여러 화면에서 모니터링
- Action: 이동 목표를 보내고 남은 거리, 물건 배송 -> 완료 후 통신 종료