# 좌표계(Frame)변환

- 로봇의 진행을 X축으로 둔다. 
- base link:로봇의 중심을 원점으로 둔다.
- lidar link: 센서의 중심을 원점으로 둔다. 
- 소스(기준 프레임)에서 타겟(글로벌 프레임)으로의 Transform(변환): TF2
---

LiDAR /  카메라 / 바퀴 제어 / 경로 제어 프레임마다 역할이 존재한다.

# 좌표 오차 원인
장애물은 그대로인데, 관측 센서는 움직이면서 오차가 발생할 수 있다.
## 프레임 착각
센서 좌표를 지도 좌표로 사용
## 자세 미반영
회전한 만큼 방향 틀어짐
## 시점 착각
움직인만큼 위치가 밀림
## 변환 부재
lookup자체가 실패

# 좌표계 트리
TF트리로 관리하고있다. 부모 자식의 
```
[map:전역 기준]
        |
        V
[odom: 주행의 기준]
        |
        V
[base link: 로봇 몸체]
    |      |      |
    |      |      |
[lidar] [camera] [imu]
```

# 좌표 변환의 주체
변환은 연쇄적으로 일어난다.
- map->odom:SLAM, AMCL (노드를 통한 구현)
- odom->base_link:Odometry, EKF (로봇의 실질적인 위치) /  엔코더, IMU를 활용
- base_link->lidar_link: robot_state_publisher / URDF, 캘리브레이션 근거
- 로봇 팔의 링크 간 변환: robot_state_publisher / URDF,  JoinState
### Map과 odom을 왜 나누는가?
- map: 글로벌 경로 계획(기준점)
- odom: 로봇 제어

>로봇은 odom좌표계를 기준으로 움직이는데, 여기서 오차가 누적된다.
>따라서 둘의 상대적인 위치를 파악하여 오차를 보정한다. 

# 좌표 변환의 수학적인 원리
회전 후 병진을 적용하는 것이 중요함.
## 병진(직선 이동)
방향을 유지하며 원점 이동 - 행렬 덧셈
$$p_A = p_B+t_{AB}$$

## 회전
기준 원점에 대한 축 방향 변경 - 회전행렬

$$
R = \begin{bmatrix}
\cos \theta & -\sin \theta \\
\sin \theta & \cos \theta
\end{bmatrix}
$$

## 동차변환
회전 후 병진을 한번에 구현하는 연산

$$\tilde{\mathbf{p}}' = T\tilde{\mathbf{p}} = \begin{bmatrix} \cos\theta & -\sin\theta & t_x \\ \sin\theta & \cos\theta & t_y \\ 0 & 0 & 1 \end{bmatrix} \begin{bmatrix} x \\ y \\ 1 \end{bmatrix} = \begin{bmatrix} x\cos\theta - y\sin\theta + t_x \\ x\sin\theta + y\cos\theta + t_y \\ 1 \end{bmatrix}$$

따라서 동차 변환 행렬은 다음과 같음
$$T = \begin{bmatrix} R(\theta) & \mathbf{t} \\ \mathbf{0}^T & 1 \end{bmatrix} = \begin{bmatrix} \cos\theta & -\sin\theta & t_x \\ \sin\theta & \cos\theta & t_y \\ 0 & 0 & 1 \end{bmatrix}$$

3차원에서는 3개의 평면에 대해 각각 적용한다.

## 역변환
$$p_{map} = T^{map}_{lidar}  p_{lidar}$$
이때 T는 동차변환행렬, 반대로 lidar의 좌표 $p_{liadr}$를 구하기 위해서는 $T$의 역행렬을 곱한다.
$$T^{lidar}_{map}p_{map}=Ip_{lidar}$$
여기서의 $T$는 이전 행렬의 역행렬

# 변환

## 정적변환
- 시간이 지나도 상대적인 위치가 변하지 않는 변환: 라이다 등
    - base_link -> lidar_link(고정장착)
- `/tf_static` 발행
- Transient local:늦은 접속도 받아야함

## 동적변환
- 시간이 지나 상대적인 위치가 변함
    - odom -> base_link (로봇의 이동)
- `/tf` 발행 
- Volatile: 최신 정보만 받음

---

# TF2의 구현
실질적으로는 Topic으로 구현되지만, 이를 BroadCast--> lookup의 개념으로 설명한다.
```bash
[TransformBroadcaster]
      |
      V
[TransformListener]
[Buffer / BufferCoer]
      |
      V
[lookup_transform()] #메시지를 갖다가 쓸 때
```
이때의 버퍼에는 필요한 변환 데이터를 저장, 노드 내부에서 저장한다.

## 동적 Broadcaster

`create_publisher`와 같은 메소드, 여기서는 정적변환 broadcaster를 생성함
```py
StaticTransformBroadcaster(self) 
```
map->lidar을 바로 구할 수 없기 때문에
> map->odom, odom->base, base->lidar을 순차적으로 곱해야한다. 이때 odom->base 는 동적이기 때문에 여기서 정의하지 않는다.
```py
sendTransform(
    make_transform(self, 'map', 'odom', 0.0, 0.0, 0.0, 0.0)
    make_transform(self, 'base_link', 'camera_link',
                LIDAR_OFFSET[0], LIDAR_OFFSET[1], 0.2, 0.0),
    make_transform(self, 'base_link', 'camer_link', 
                CAMERA_OFFSET[0], CAMERA_OFFSET[0], 0.3, 0.0)
)
```

`make_transform`의 주요 인자들은 다음과 같다.
```py
def make_transform(node, parent, child, x, y, z, yaw_rad)

    t = TransformStamped()
    t.header.stamp = node.get_clock().now().to_msg() # 시간, 시점별 이동을 봐야하기에 중요함

    t.header.frame_id = parent #이쪽으로(타겟)
    t.child_framd_id = child #여기에서(소스)

    # 병진 이동, 원래는 쿼터니언이기 때문에 하나 더 있어야함.
    t.transform.translation.x = x
    t.transform.translation.y = y
    t.transform.translation.z = z

    # 회전 이동,
    t.transform.rotation
    t.transform.rotation



    return t
```

이번에는 동적변환 broadcaster를 지정함. 
```py
self.br = TransformBroadcaster(self) # 여기서 /tf라는 토픽 이름으로 발행된다. 
self.create_timer(0.1, self.on_timer)
```

```py
def on_timer(self)
    x = MOPING_SPEED_MPS * (time.monotonic() - self.started) #실시간 변위
    pose = (x, 0.0, 0.0)
    self.br.sendTransform(
        make_transform(self, 'odom', 'base_link', 
                        pose[0], pose[1], 0.0, pose[2])
    )
```

## Listener
Topic통신에서의 Subscriber역할, PointLookup객체를 만들어준다. 

```py
self.buffer = Buffer() # 버퍼 지정
self.listener = TransformListener(self.buffer, self) #실질적인 생성자, 버퍼를 인자로 넘겨준다. 
```

실질적으로 현재의 좌표를 기반으로 부모 좌표계에서의 좌표를 구하고자 한다면, 

```py
deadline = # 데드라인 지정

while time.monotonic() < deadline:
    rclpy.spin_once(nod,e time_out_sec=0.1) #콜백을 버퍼에 쌓아두고있다.
    try:
        transform = node.buffer.lookup_transform( #실제로 변환행렬을 뽑아내는 부분은 이 부분
            args.target, args.source, rclpy.time.Time(),
            timeout=Duration(seconds=0.5)
        )
    except: 
        pass
```

이때 콜백함수는 Listener객체 내부에서 호출되고, 이를 Buffer에 저장한다.

```py

def transform_point(transform, px, py):
    q = transform.transform.rotation
    yaw = #yaw의 정보
    # 여기서 실제 target 프레임 기준 좌표를 계산해낸다. 
```

# 실행
```bash
ros2 run tf2_ros_static_transform_publisher --x 0.1 --frame-id base_link --child-frame-id sensor_link
```

