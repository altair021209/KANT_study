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
#### 어떤 자료를 Buffer에 저장할것인지 결정하는 정책
- BestEffort: 최신의 프레임 우선 (일부 놓쳐도 되는 신호)
- Reliable: 반드시 받아내도록 함 (놓치면 안되는 신호)

## Durablity
- Volatile
- Transient Local

## History
- Keep Last
- Keep First


# DDS
> ROS상의 통신 계층 : 분산 데이터 통신 계층

> 분산 시스템 내에서 서로를 발견하고 필요할 때 데이터를 주고받게 만드는 시스템

- 네트워크 통신에서 데이터를 주고받기 위해서는 '주소'의 개념이 필수불가결.
- 각각 다른 컴퓨터끼리 연결하기 위해서는 같은 네트워크에서 IP주소를 통해 통신해야한다.
- 하지만 ROS의 노드는 DDS라는 미들웨어를 통하기 때문에 IP주소가 필요 없다.  

## RMW
```bash
[rcl: 언어공통의 기능계층] -> [RMW layer] -> [DDS layer]
```
- ROS2와 DDS를 연결하는 인터페이스(어댑터)
- ROS2노드에서 구현되는 코드가 아래와 같이 override된다. 
```bash
create_publisher() -> rmw_create_publisher()
```
___


- 나중에 RMW설정을 바꿀 때에는 이들의 독립성이 보장되어있으므로 다음과 같이 선택할 수 있다.
```bash
export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp

export RMW_IMPLEMENTATION=rmw_fastdds_cpp
```