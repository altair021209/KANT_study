# 16강 ROS 2 디버깅과 테스트

토픽이 예상대로 동작하지 않으면 **연결 → 메시지와 수신 주기 → 로그** 순서로 확인한다. 간헐적인 문제는 rosbag2로 기록해 재현하고, 원인을 고친 뒤에는 같은 상황을 테스트에 추가한다.

## 1. 노드와 토픽 연결 확인

실습의 `/ch16/signal` 토픽을 예로 든다.

```bash
ros2 topic list -t                     # 토픽 이름과 메시지 타입
ros2 topic info -v /ch16/signal        # 발행자·구독자 수와 각 연결의 QoS
ros2 node info /ch16/signal_publisher  # 발행 노드의 전체 연결
rqt_graph                             # 노드와 토픽의 연결 관계를 그림으로 확인
```

토픽은 구독자만 있어도 목록에 보일 수 있다. **발행자 수가 0이면** 발행 노드가 실행 중인지, 네임스페이스를 포함한 토픽 이름이 맞는지 확인한다.

## 2. 메시지와 수신 주기 확인

```bash
ros2 topic echo /ch16/signal  # 실제 메시지 내용
ros2 topic hz /ch16/signal    # 이 명령이 수신한 메시지의 평균 주파수
```

각 명령은 `Ctrl+C`로 종료한다. 주파수와 주기는 역수 관계다. 예를 들어 10 Hz면 평균 0.1초마다 한 번 수신한다.

- **메시지가 전혀 안 올 때** 발행자가 실제로 데이터를 보내는지, 발행자와 구독자의 QoS가 호환되는지 확인한다.
- **수신 주파수가 낮을 때** 충분히 오래 측정한 뒤 발행 타이머, 콜백 지연과 Executor 경합, 네트워크 혼잡을 점검한다. 수신 측의 측정값은 발행 주파수와 다를 수 있다.

## 3. 로그로 노드 내부 동작 확인

Python 노드의 콜백에 로그를 넣으면 메시지가 어느 단계까지 도달했는지 확인할 수 있다.

```python
self.get_logger().debug(f"수신 데이터 = {msg.data}")
```

```bash
ros2 run ch16_basic listener --ros-args -r __ns:=/ch16 --log-level debug
# 다른 터미널에서 로그를 노드별·심각도별로 필터링
rqt_console
```

`--log-level`은 출력할 최소 심각도를 설정한다. 예를 들어 `warn`이면 WARN, ERROR, FATAL만 출력한다.

| 낮음 → 높음 | 사용 상황 |
| --- | --- |
| DEBUG | 변수 값, 콜백 진입 등 세부 동작 추적 |
| INFO | 노드 시작 등 정상 상태 안내 |
| WARN | 동작은 계속되지만 확인이 필요한 상황 |
| ERROR | 요청 처리 등 특정 작업 실패 |
| FATAL | 정상 동작을 계속하기 어려운 치명적 오류 |

## 4. 데이터 시각화

- **`rqt_plot`** — 속도처럼 숫자로 된 필드의 시간별 변화를 그래프로 본다. 실습의 `/ch16/signal`은 문자열이므로 `echo`로 확인한다.
- **`rviz2`** — 센서 데이터, 좌표계, 계산한 위치나 크기를 3차원 공간에서 확인한다.

### RViz2에 원기둥 표시하기

`Marker`는 계산 결과를 도형으로 표현하는 메시지다. 다음은 기존 Marker 발행자에 전달할 메시지를 만드는 예시다.

```python
from visualization_msgs.msg import Marker

marker = Marker()
marker.header.frame_id = "map"
marker.type = Marker.CYLINDER
marker.action = Marker.ADD
marker.pose.orientation.w = 1.0
marker.scale.x = marker.scale.y = 2.3  # 지름(m)
marker.scale.z = 0.4                   # 높이(m)
marker.color.g = 1.0                   # 초록색
marker.color.a = 1.0                   # 0이면 완전히 투명
```

메시지를 발행한 뒤 RViz2에서 **Fixed Frame**을 `map`으로 설정하고 **Add → Marker**에서 발행 토픽을 선택한다.

## 5. rosbag2로 문제 재현

필요한 토픽의 메시지를 저장해 같은 입력을 다시 보낼 수 있다. 기록할 토픽이 많고 데이터가 클수록 저장 공간도 많이 필요하다.

```bash
ros2 bag record -o bag_signal /ch16/signal  # Ctrl+C로 기록 종료
ros2 bag info bag_signal                    # 토픽, 메시지 수, 기록 시간 확인
```

원래 발행 노드를 멈춰 실시간 데이터가 섞이지 않게 한다. 짧은 기록은 재생이 금방 끝나므로 구독자를 먼저 실행한다.

```bash
# 터미널 1
ros2 topic echo /ch16/signal std_msgs/msg/String

# 터미널 2
ros2 bag play bag_signal
```

`play`는 저장한 메시지를 다시 발행한다. 내용은 `echo`나 해당 메시지 타입을 지원하는 시각화 도구에서 확인한다.

## 6. 테스트로 같은 오류 예방하기

작은 단위에서 경계값과 예외를 충분히 확인한 뒤, 노드 간 연동과 실제 동작을 검증한다.

| 단계 | 확인할 내용 | 도구 |
| --- | --- | --- |
| 단위 테스트 | 함수의 입력과 반환값 | Python pytest, C++ gtest |
| 통합 테스트 | 여러 노드를 실행했을 때의 통신과 동작 | launch_testing |
| 시뮬레이션·실기 테스트 | 물리 환경에서의 로봇 동작 | Gazebo, 실제 로봇 |

### pytest로 여러 입력 검증하기

최대 속도를 3.0으로 제한하는 예시다. `parametrize`는 입력과 기댓값을 한 쌍씩 테스트 함수에 전달한다.

```python
import pytest

def limit_speed(v):
    return min(v, 3.0)

@pytest.mark.parametrize("v, expected", [(1.0, 1.0), (3.0, 3.0), (9.0, 3.0)])
def test_speed_limit(v, expected):
    assert limit_speed(v) == pytest.approx(expected)
```

`pytest.approx`는 부동소수점 오차를 허용해 값을 비교한다. 위 코드를 `test_speed.py`로 저장하면 `python3 -m pytest -q test_speed.py`로 실행할 수 있다.

---

## 참고 — bash와 source

- `bash script.sh`는 새 셸에서 실행한다. 스크립트에서 바꾼 환경 변수는 현재 셸에 남지 않는다.
- `source install/setup.bash`는 현재 셸에서 실행한다. ROS 2 워크스페이스의 설정을 현재 터미널에 적용할 때 쓴다.
