# 메시지 심화
메시지: 토픽에서 주고받는 자료구조

## 메시지 큐
- subscriber가 작업중일 때, 데이터를 바로 넘기지 않고 잠시 보관해둔다(Buffer).
- ROS2에서는 이것이 Queue형태로 구현된다(Qos). 

### 큐의 깊이
- 깊이가 작은 경우: 최신 것만 남김
- 깊이가 높은 경우: 놓치면 안되는 명령이 있을 경우

## 메시지 타입
- String, Float, bool: 단순 값
- Twist, Pose, Point
- LaserScan, Image, Imu: 센서 데이터
- Odometry, Path: 주행 정보

*3차원 좌표계에서는 강체의 자세를 정의하기 위해서는 최소 6개의 parameter가 있어야한다.위치(x,y,z), 회전(x,y,z)*

- RTF: 예상 완료시간 대비 실제 완료시간 

# Publisher / Timer
발행자는 보낼 곳을, 타이머는 함수 실행 주기를 정한다. 
```py
#Publisher
self.pub = self.create_publisher(Twist, TOPIC, 10)
#Timer
self.timer = self.creat_timer(0.05, self.tick)
```
주기에 따라서 호출될 tick함수를 정의한다.
```py
def tick(self):
    msg = Twist()
    msg.linear.x = 0.2
    msg.angular.z = 0.1
    self.pub.publish(msg)
```
tick함수에 의해 `pub`이 같은 토픽의 subscriber에게 `msg`를 발행한다. 

# Subscriber
Subscriber는 어떤 함수를 호출할지 등록, Callback:메시지를 받을 때마다 실행할 함수
    - 그러니까 `msg`를 받을 때마다 임의의 Callback함수를 호출하도록 할 수 있다는거.

```py
self.sub = self.create_subscription(Twist, TOPIC, self.on_cmd, depth)
#여기서 on_cmd가 Callback함수
```
Publisher는 호출함수를 timer단계에 등록하지만, Subscriber는 `create_`시점에 등록합니다.
```py

def on_cmd(self, msg):#msg를 인자로 받습니다.
    v = msg.linear.x
    w = msg.angular.z
```

# Spin()
등록한 함수는 node.spin()으로 실행됩니다.

1. 초기화: `rclpy.init()`을 호출하고, 노드를 만든다. 
2. 등록: 생성자가 타이머나 구독 콜백을 등록
3. 실행: spin실행중에 Executor가 준비된 작업을 골라 tick이나 on_cmd를 호출

# 결과 확인
- Publisher 입장에선 publish 하고 난 뒤의 시간을 측정
- Subscriber 입장에선 callback 하고 난 뒤의 시간을 측정
- Subscriber는 Publisher가 잠깐 중단되었다 실행되어도 동일한 PID를 부여받음. <- 이걸로 확인한다. 

# 통신 진단
관찰창에서 데이터가 보이지 않는다면 다음의 명령어를 수행하여 확인할 수 있겠다

```bash
ros2 node list
ros2 topic list -t
ros2 topic info -v
ros2 topic echo
```

# 정리
- Publisher : Timer가 준비되면 Executor 가 callback을 호출하고, Massage를 발행함.
- Subscriber: Publisher의 callback에 따라 자신의 callback을 처리함
- 문제 발생시: 이름, 타입, Qos를 확인, 발행 기록과 수신 증가량을 대조(`bash lab.sh count`)
- 처리 지연: 최신 값 필요 / 이전 값 처리 필요를 따져서 Qos를 정함.