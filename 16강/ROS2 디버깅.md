# 각동 디버깅 툴




## CLI / rqt_graph

```bash
ros2 run rqt_graph rqt_graph

rqt_graph
```

### CLI 출력 순서

```bash
ros2 topic list # 토픽이 존재하는지 
ros2 topic echo /topic_name # 내용이 오는지
ros2 topic hz /topic_name # 여지껏 왔던 주파수의 평균
ros2 topic info /topic_name # 발행자, 구독자의 QoS
ros2 node info /publisher # 노드의 연결 전체
```
## RViz2 / rqt_plot

```bash
ros2 run rviz2 rviz2

rviz2
```
## rosbag2

- ROS의 통신 구성에는 header가 포함된다.
- 프로그램의 Topic / Service / Action을 모두 기록한다
- 재현율은 높다 / 그렇기에 용량이 엄청나게 커진다. 

```
Recording --> Bag Storage --> Playback
```
실제 사용하는 입장에서는 저장/재생 명령어만 알면 된다.

```bash
ros2 bag record -o bag_signal /ch16/signal
#                  <결과물 파일 이름> <기록할 토픽 지정>
ros2 bag play bag_signal
```
이렇게 실행만 하면 바로 뜨진 않는다. `play`를 켜둔 상태로 다른 노드에서, 
```bash
ros2 topic echo ch16/signal
```
`echo` 명령어로 따로 찾아봐야한다. 시각화를 제공하는 일부 라이브러리의 경우는 `rviz2`에서 확인할 수 있다.


## 테스트 피라미드
- 문제가 생기기 전에 잡는 쪽으로(사전 유지 보수)
- 시뮬레이션 하기 전에 테스트를 많이 하기
```
[단위 테스트: py_test, gtest]
--> [통합 테스트: launch_testing]
--> [시뮬레이션/실제]
```

### pytest
테스트는 모듈별로 에러케이스를 만들어서 테스트한다. 일단 비즈니스 로직을 만들고

```py
@pytest.mark.parametrize("v,expected", [(0.0, 0.0), (9.0, 27.0)])
```
`@pytest...`구문을 사용하면 아래의 테스트함수에 변수를 넣을 수 있다.

```py
def test_speed_limit(v,expected):
    assert compute_logic(v) == pytest.approx(expected)
```


## rqt_console

- 화면에 출력할때 필터링을 할 수 있음

### get_logger()

```py
get_logger().debug()
```

```bash
ros2 run ch16_basic listener --ros-args -r __ns:=/ch16 --log-level debug
```
여기서는 `--log-level`로 디버깅 레벨을 확인할 수 있다.


##### (하위 레벨)
- debug: 
- info: 
- warn: 
- error: 
- fatal: 
##### (상위 레벨)

- 주기와 hz는 역수의 관계

## Topic hz가 낮아지는 원인
- 발행 주기 자체가 느려짐
- 콜백 지연,executor 경합
- QoS불일치->수신 누락
- 네트워크 자원포화
- 측정 구간, 표본 부족

## Marker 발행
계산 결과를 표시한다.
```py
marker.header.frame_id = "map"
marker.scale.x = 2.3
marker.scale.y = 2.3
marker.scale.z = 0.4
marker.type = Marker.cylinder
marker.colora.a = 1.0
```

---
### bash
- 실행파일이 있을 때 `.sh` 실행시킨다.

### source
- sourcing 관련된 명령어가 있는 파일만 넣는게 좋음
