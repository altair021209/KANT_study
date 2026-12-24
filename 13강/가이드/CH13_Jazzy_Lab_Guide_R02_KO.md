# CH13 훈련생 실습 가이드 R02
## ROS 2 Jazzy에서 QoS 불일치와 늦은 접속을 재현하고 고치기

Ubuntu 24.04, ROS 2 Jazzy, Bash 기준입니다. 한 PC의 터미널 A와 B에서 노드를 나눠 실행합니다. 합성 데이터만 사용하며 물리 로봇, Gazebo, 카메라는 사용하지 않습니다.

**먼저 기대 결과를 한 줄로 적으세요.** 예를 들어 “발행자는 Best-Effort로 계속 보내지만, Reliable 구독자는 한 건도 받지 못한다”입니다. 이 문장에서 유지할 값은 발행 횟수이고 바뀔 값은 수신 횟수입니다. 두 값을 따로 세어야 QoS 문제인지 발행 자체의 문제인지 구분할 수 있습니다.

### 내 경로 선택

| 경로 | 출발 기준 | 실행 패키지 | 수업 후 제시할 증거 |
|---|---|---|---|
| 1 기초, 강의 4~14장 | 발행자와 구독자를 실행해 본 적이 있다 | ch13_basic | Reliable 구독 수신 0건 로그, Best-Effort로 바꾼 뒤의 RX 로그, `ros2 topic info --verbose` 출력 |
| 2 중급, 강의 15~21장 | QoS 프로파일을 코드에서 본 적이 있다 | ch13_state | 늦게 띄운 두 구독자의 수신 대조 로그, depth 변경 전후 결과 |
| 3 심화, 강의 29~34장 | 토픽별 설계를 근거와 함께 설명하고 싶다 | ch13_watchdog | deadline 감지 로그, 토픽 설계표 출력, 설계 변경 근거 |

세 경로는 각각 독립적으로 시작할 수 있습니다. 공통 패키지는 없고, 세 패키지 모두 `std_msgs/String` 합성 메시지만 사용합니다. 토픽은 `/ch13/scan_summary`, `/ch13/map_state`, `/ch13/heartbeat`이며, 클라이언트 역할은 ROS 2 CLI가 맡습니다.

### 180분 운영안과 자료 사용법

| 경과 시간 | 활동 | 남길 기록 |
|---|---|---|
| 0~20분 | 1절 환경과 원본 확인 | 3개 패키지와 실행 이름 |
| 20~40분 | 2절 공통 실습: 호환성 예측 | Reliability·Durability 호환성 표 예측과 정답 대조 |
| 40~65분 | 3, 4, 5절 중 하나 선택: 원본 실행 | 발행 횟수와 수신 횟수를 따로 적은 로그 |
| 65~75분 | 휴식 | 실행 중인 노드 종료 |
| 75~100분 | 선택 경로 응용 A | 수정 전후 로그 |
| 100~120분 | 선택 경로 응용 B | 경계 조건 확인 결과 |
| 120~130분 | 휴식 | 수정 전후 로그 보관 |
| 130~155분 | 6절 수정과 재빌드 검증 | `tools/check.sh` 결과와 재실행 로그 |
| 155~180분 | 7절 문제 해결과 기록 | 제출 기록표 |

## 1. 다운로드부터 빌드까지

1. `CH13_Jazzy_Lab_WS.zip`을 홈 또는 다운로드 폴더에 저장합니다. ZIP 안의 `ch13_ws/README.md`는 이 가이드의 축약본입니다.
2. Jazzy와 ROS apt 저장소가 준비된 PC에서 새 터미널을 엽니다. 가상환경을 해제하고 이전 수업의 워크스페이스를 불러오지 않습니다.
3. 아래 블록을 통째로 실행합니다. 기본은 전부 빌드합니다. 한 경로만 하려면 첫 줄의 `all`을 `1`, `2`, `3` 중 하나로 바꿉니다. 기존 폴더가 있으면 덮어쓰지 않습니다.

```bash
LEVEL=all
(
  set -e
  test -f /opt/ros/jazzy/setup.bash || { echo 'ROS 2 Jazzy 설치를 먼저 확인하세요'; exit 1; }
  file=CH13_Jazzy_Lab_WS.zip
  archive=''
  for folder in "$(xdg-user-dir DOWNLOAD 2>/dev/null || true)" "$HOME/다운로드" "$HOME/Downloads" "$HOME"; do
    if [ -n "$folder" ] && [ -f "$folder/$file" ]; then archive="$folder/$file"; break; fi
  done
  test -f "$archive" || { echo 'ZIP 이름과 저장 경로를 확인하세요'; exit 1; }
  test ! -e "$HOME/ch13_ws" || { echo '기존 폴더는 보존했습니다. 재빌드는 6절을 보세요'; exit 1; }
  sudo apt update
  sudo apt install -y unzip build-essential python3-colcon-common-extensions python3-pytest \
    ros-jazzy-ros-base ros-jazzy-rclpy ros-jazzy-std-msgs ros-jazzy-ros2topic
  unzip -q "$archive" -d "$HOME"
  cd "$HOME/ch13_ws"
  bash tools/check.sh
  bash tools/build.sh "$LEVEL"
)
```

**통과 기준** — `tools/check.sh`에서 4개씩 세 묶음의 테스트가 OK이고, 빌드는 전체 3개 또는 선택 경로 1개 패키지가 성공해야 합니다. `build.sh` 마지막에 패키지 경로와 실행 이름이 출력됩니다. 기초는 `sensor_pub`, `sensor_sub`, 중급은 `state_pub`, `state_sub`, 심화는 `heartbeat_pub`, `watchdog_sub`, `qos_design`입니다.

### 길었던 설치 명령을 어떻게 읽을까요?

| 실행한 부분 | 역할 | 실패하면 확인할 곳 |
|---|---|---|
| test, for, unzip | 환경과 ZIP 위치를 확인하고 기존 폴더를 보존하며 압축을 풉니다. | 다운로드 이름과 홈 경로 |
| apt install | 도구와 외부 ROS 패키지를 PC에 준비합니다. | 운영체제와 ROS 저장소 |
| tools/check.sh | ROS 없이 호환성·늦은 접속·deadline 판정 규칙을 검사합니다. | 해당 패키지의 rules.py와 test 폴더 |
| tools/build.sh | colcon list로 발견하고 --packages-up-to로 선택 패키지를 빌드합니다. | package.xml과 최초 빌드 오류 |
| --symlink-install | 가능한 설치 파일을 소스에 연결합니다. | Python 파일 수정은 대개 재빌드 없이 반영되지만, 실행 이름 추가는 재빌드가 필요합니다. |
| tools/env.sh | 현재 셸에 설치 경로와 실습용 통신 범위를 설정합니다. | source로 실행했는지, 두 창이 같은 도메인인지 확인합니다. |

### 별도 연습용 계산기

압축을 직접 푼 경우에도 `ch13_ws` 폴더에서 `python3 tools/preview.py`를 실행하면 ROS 설치 없이 호환성 표, 늦은 접속 판정, 큐 모델, 설계표, deadline 판정을 볼 수 있습니다. Python 3.10 이상을 권장합니다. 규칙을 바꾸기 전과 후에 각각 실행해 어느 출력이 달라졌는지 확인하세요. 이 계산기는 메시지를 전송하지 않으며 실제 DDS 연결 여부를 확인하지 않습니다.

### 터미널 A와 B에서 각각 한 번

```bash
source ~/ch13_ws/tools/env.sh
ros2 pkg executables ch13_basic
ros2 pkg executables ch13_state
ros2 pkg executables ch13_watchdog
```

`env.sh`가 현재 위치를 워크스페이스 루트로 옮깁니다. 양쪽의 ROS는 jazzy, DOMAIN은 서로 같아야 합니다. 기본 도메인은 13입니다. 패키지 경로는 현재 폴더 아래 `install/ch13_basic`을 가리켜야 합니다. 같은 PC에 여러 조가 있다면 양쪽 창에서 같은 조만 동일한 `ROS_DOMAIN_ID`를 설정한 뒤 다시 불러옵니다.

**파일을 찾는 법** — VS Code로 `~/ch13_ws`를 엽니다. `src/패키지명/setup.py`의 `console_scripts`에서 명령이 연결되는 `main`을 찾습니다. 이어서 같은 이름의 하위 폴더에서 `rules.py`의 판정 규칙을 먼저 읽고, 노드 파일에서 그 규칙이 QoSProfile로 바뀌는 위치를 확인합니다.

| 실행 이름 | 읽을 클래스와 함수 | 찾을 설계 결정 |
|---|---|---|
| sensor_pub | SensorPublisher, sensor_qos | 센서 발행에 Best-Effort를 고른 이유는 무엇인가? |
| sensor_sub | SensorSubscriber.on_scan, on_incompatible_qos | 연결이 막히면 수신 콜백 대신 무엇이 오는가? |
| state_pub | StatePublisher.publish_once | 발행 뒤에도 노드를 유지해야 하는 이유는 무엇인가? |
| state_sub | StateSubscriber.on_state | 늦게 접속했을 때 받는 조건은 무엇인가? |
| heartbeat_pub | HeartbeatPublisher.on_timer | 노드를 죽이지 않고 발행만 멈추면 무엇이 달라지는가? |
| watchdog_sub | WatchdogSubscriber.on_deadline_missed | 침묵을 일반 수신 콜백으로 알 수 없는 이유는 무엇인가? |
| qos_design | qos_design.main, rules.check_design | 설계표의 각 행은 어떤 데이터 성격에서 나왔는가? |

이후 ROS 출력은 코드에 따른 **예상값**입니다. CLI 버전과 표시 형식에 따라 공백과 정책 표기, 시각은 달라집니다. 명령은 별도 표시가 없으면 한 줄씩 실행하세요.

## 2. 공통 실습 | 호환성 표를 먼저 예측하기

**목표**는 실행 전에 연결 여부를 예측하고, 실행 결과와 대조하는 것입니다. 강의 22~28장의 요구-제안(RxO) 모델을 사용합니다. 핵심 문장은 “구독자의 요구가 발행자보다 엄격하면 연결되지 않는다”입니다.

### 2.1 예측표 작성

아래 두 표의 빈칸을 먼저 채우세요. `tools/preview.py` 출력은 채운 뒤에 대조합니다.

| 발행자 Reliability | 구독자 Reliability | 연결 예측 | 근거 |
|---|---|---|---|
| best_effort | best_effort | | |
| best_effort | reliable | | |
| reliable | best_effort | | |
| reliable | reliable | | |

| 발행자 Durability | 구독자 Durability | 연결 예측 | 늦게 접속하면 이전 메시지 수신 |
|---|---|---|---|
| volatile | volatile | | |
| volatile | transient_local | | |
| transient_local | volatile | | |
| transient_local | transient_local | | |

### 2.2 계산기로 대조

```bash
cd ~/ch13_ws
python3 tools/preview.py
```

**통과 기준** — 호환성 8줄과 늦은 접속 4줄이 예측과 일치해야 합니다. 틀린 칸이 있으면 “같아야 연결된다”로 생각했는지, “구독자가 더 엄격하면 막힌다”로 생각했는지 구분해 기록하세요. 특히 Durability에서는 연결 가능 여부와 이전 메시지 수신 여부가 서로 다른 질문입니다. 발행자 transient_local + 구독자 volatile은 연결은 되지만 이전 메시지는 받지 못합니다.

### 2.3 판정 코드 읽기

`src/ch13_basic/ch13_basic/rules.py`의 `compatible(pub, sub)`를 읽으세요. 요구 강도를 숫자로 비교하는 위치와, 막힌 정책을 사유(`RELIABILITY`/`DURABILITY`)로 돌려주는 위치를 찾습니다. 이 사유는 뒤에서 `ros2 topic info --verbose` 출력의 어느 정책과 대조해야 하는지 알려 줍니다.

## 3. 기초 패키지 — 토픽은 맞는데 왜 안 올까요?

**기대 결과** — Best-Effort 발행자는 계속 보내지만 Reliable 구독자는 한 건도 받지 못하고, Best-Effort 구독자로 바꾸면 받기 시작합니다. 강의 4~14장에 대응합니다.

### 3.1 먼저 원본 결과를 확인합니다

터미널 A에서 발행자를 켭니다.

```bash
source ~/ch13_ws/tools/env.sh
ros2 run ch13_basic sensor_pub
```

터미널 B에서 Reliable 구독자를 켜고 약 5초 기다린 뒤 Ctrl+C로 종료합니다.

```bash
source ~/ch13_ws/tools/env.sh
ros2 run ch13_basic sensor_sub reliable
```

이어서 같은 B에서 Best-Effort 구독자를 켜고 약 5초 뒤 Ctrl+C로 종료합니다.

```bash
ros2 run ch13_basic sensor_sub best_effort
```

| 구독자 인자 | A에서 확인할 값 | B에서 기대하는 값 |
|---|---|---|
| reliable | TX가 0.5초 간격으로 계속 증가 | RX 없음, 종료 시 DONE received=0. 환경에 따라 INCOMPATIBLE_QOS 줄이 보일 수 있음 |
| best_effort | TX 계속 증가 | RX가 TX 순번을 따라 증가, 종료 시 DONE received가 1 이상 |

발행 횟수와 수신 횟수를 따로 적습니다. Reliable 구간에서 A의 TX가 늘고 있었다는 사실이 “발행은 정상, 연결이 문제”라는 증거입니다. 마지막으로 A를 유지한 채 B에서 진단 명령을 실행합니다.

```bash
ros2 topic info /ch13/scan_summary --verbose
```

출력에서 발행자와 구독자의 Reliability 표기를 찾아 예측표의 어느 칸인지 표시하세요. 구독자가 종료된 상태에서는 구독자 항목이 없을 수 있으므로, 확인하려면 구독자를 켜 둔 채 다른 창에서 실행합니다. A에서 Ctrl+C로 발행자를 끝냅니다.

### 3.2 왜 이 코드를 읽는가

`src/ch13_basic/ch13_basic/rules.py`의 `SENSOR_RELIABILITY`와 `compatible`을 찾습니다. `sensor_pub.py`의 `sensor_qos`는 문자열 설정을 `QoSProfile`로 바꾸고, `sensor_sub.py`는 인자로 받은 Reliability만 바꿉니다. 즉 두 실행의 차이는 코드가 아니라 구독자 요구 하나뿐입니다. `on_incompatible_qos`가 왜 필요한지도 확인하세요. 연결이 막히면 수신 콜백이 오지 않으므로, 막혔다는 사건 자체를 받아야 원인을 찍을 수 있습니다.

**수정 전에** 6.1에서 원본을 검사하고 보관한 뒤 예측을 쓰세요.

### 3.3 응용 A — 발행자를 Reliable로 바꾸기

- **원하는 변화**는 Reliable 구독자도 수신하게 되는 것입니다. Best-Effort 구독자도 계속 받아야 합니다.
- **바꿀 곳**은 `src/ch13_basic/ch13_basic/rules.py`의 `SENSOR_RELIABILITY`입니다. `'best_effort'`를 `'reliable'`로 바꿉니다.
- **검증**은 6절의 재빌드 뒤 3.1을 반복합니다. 두 구독자 모두 DONE received가 1 이상이어야 하고, `python3 tools/preview.py`의 호환성 표 자체는 바뀌지 않아야 합니다. 표는 규칙이고, 바뀐 것은 발행자가 고른 칸이기 때문입니다.
- **실패 해석**은 Reliable 구독자만 여전히 0건이면 발행자를 재시작했는지, Best-Effort 구독자까지 0건이면 도메인과 토픽 이름부터 의심합니다.
- 확인이 끝나면 값을 `'best_effort'`로 되돌리고 재빌드합니다. 센서 스트림에는 재전송보다 최신성이 중요하다는 원래 근거를 기록에 남기세요.

### 3.4 응용 B — depth와 발행 주기 바꿔 보기

- **원하는 변화**는 큐 깊이와 발행 간격이 각각 어디에 나타나는지 구분하는 것입니다.
- **바꿀 곳**은 같은 `rules.py`의 `SENSOR_DEPTH`와 `PUBLISH_PERIOD_S`입니다. depth를 5에서 1로, 주기를 0.5에서 0.1로 바꿉니다.
- **검증**은 재빌드 뒤 발행자와 Best-Effort 구독자를 켜고, 다른 창에서 `ros2 topic info /ch13/scan_summary --verbose`로 depth 표기가 1인지 확인합니다. TX 간격이 짧아졌는지도 함께 적습니다.
- **주의**는 depth가 작아졌다고 로컬 실습에서 반드시 유실이 눈에 보이는 것은 아니라는 점입니다. depth는 “쌓이면 무엇을 버릴까”의 설정이지 유실 보장 장치가 아닙니다. `tools/preview.py`의 큐 모델 출력과 연결해 설명하세요.
- 확인이 끝나면 두 값을 원래대로 되돌립니다.

## 4. 중급 패키지 — 늦게 온 구독자는 이전 상태를 받을까요?

**기대 결과** — 발행이 끝난 뒤에 띄운 Transient Local 구독자는 보관된 지도 상태를 받고, Volatile 구독자는 받지 못합니다. 강의 15~21장에 대응합니다.

### 4.1 먼저 원본 결과를 확인합니다

터미널 A에서 상태 발행자를 켜고 TX 한 줄과 Holding 안내가 나올 때까지 기다립니다. 발행자를 끄지 마세요.

```bash
source ~/ch13_ws/tools/env.sh
ros2 run ch13_state state_pub
```

터미널 B에서 Volatile 구독자를 늦게 띄우고 약 5초 기다린 뒤 Ctrl+C로 종료합니다.

```bash
source ~/ch13_ws/tools/env.sh
ros2 run ch13_state state_sub volatile
```

이어서 같은 B에서 Transient Local 구독자를 띄웁니다.

```bash
ros2 run ch13_state state_sub transient_local
```

| 구독자 인자 | 기대하는 값 | 해석 |
|---|---|---|
| volatile | RX 없음, DONE received=0 | 연결은 됐지만 접속 전 메시지는 받지 못함 |
| transient_local | RX 1 map_state version=1 rooms=3, DONE received=1 | 발행자가 보관한 메시지를 늦게 전달받음 |

순서가 핵심입니다. 구독자를 먼저 켜면 두 경우 모두 받을 수 있어 대조가 되지 않습니다. A에서 Ctrl+C로 발행자를 끝낸 뒤 Transient Local 구독자를 다시 띄우면, 보관 주체가 사라졌으므로 받지 못하는 것도 확인해 보세요.

### 4.2 왜 이 코드를 읽는가

`src/ch13_state/ch13_state/rules.py`의 `late_join_receives`와 `queue_model`을 읽습니다. `state_pub.py`의 `publish_once`는 한 번만 발행하고 노드를 유지합니다. 발행 후 바로 종료하면 보관 중인 메시지를 건넬 주체가 없어지므로, “유지” 자체가 설계의 일부입니다. depth가 1인 이유도 찾으세요. 지도 상태는 최신 한 건이면 충분하고, 옛 버전을 쌓아 둘 이유가 없습니다.

**수정 전에** 6.1에서 원본을 검사하고 보관한 뒤 예측을 쓰세요.

### 4.3 응용 A — 발행자를 Volatile로 바꾸기

- **원하는 변화**는 Transient Local 구독자도 늦게 접속하면 받지 못하게 되는 것입니다.
- **바꿀 곳**은 `src/ch13_state/ch13_state/rules.py`의 `STATE_DURABILITY`입니다. `'transient_local'`을 `'volatile'`로 바꿉니다.
- **검증**은 재빌드 뒤 4.1을 반복합니다. 이번에는 연결 자체가 막히는 조합(발행자 volatile + 구독자 transient_local)이므로, B에 INCOMPATIBLE_QOS 줄이 보일 수 있고 DONE received=0이어야 합니다. 2절 예측표의 Durability 표와 대조하세요.
- **실패 해석**은 여전히 받는다면 발행자를 재시작했는지, 이전 빌드의 노드가 남아 있지 않은지 확인합니다.
- 확인이 끝나면 값을 `'transient_local'`로 되돌리고 재빌드합니다.

### 4.4 응용 B — 상태 두 건을 보관하기

- **원하는 변화**는 늦게 접속한 구독자가 상태 두 건을 모두 받는 것입니다.
- **바꿀 곳**은 두 군데입니다. `rules.py`의 `STATE_DEPTH`를 1에서 2로 바꾸고, `state_pub.py`의 `publish_once`에서 첫 발행 다음 줄에 두 번째 발행을 추가합니다.

```python
self.publisher.publish(String(data='map_state version=2 rooms=3'))
```

- **검증**은 재빌드 뒤 발행자를 먼저 켜고, Transient Local 구독자를 늦게 띄웁니다. RX 1과 RX 2가 version=1, version=2 순서로 오고 DONE received=2여야 합니다.
- **생각해 보기**는 depth를 1로 둔 채 두 건을 발행하면 늦은 구독자가 몇 건을 받는지입니다. 예측을 먼저 적고, `STATE_DEPTH`만 1로 되돌려 확인하세요. 큐 모델의 KeepLast와 같은 규칙입니다.
- 확인이 끝나면 추가한 발행 줄과 depth를 원래대로 되돌립니다.

## 5. 심화 패키지 — 침묵이 고장인지 어떻게 알까요?

**기대 결과** — heartbeat 발행이 멈추면 구독자가 deadline 초과 사건을 받고, 토픽 5개 설계표가 근거와 함께 출력됩니다. 강의 29~34장에 대응합니다.

### 5.1 먼저 설계표를 확인합니다

```bash
source ~/ch13_ws/tools/env.sh
ros2 run ch13_watchdog qos_design
```

**통과 기준** — `/scan`, `/cmd_vel`, `/map`, `/battery_state`, `/image` 다섯 행과 `DESIGN OK topics=5`가 출력되어야 합니다. 각 행의 근거를 데이터 성격(최신성, 확실성, 늦은 접속)으로 바꿔 말해 보세요.

### 5.2 deadline 감지 확인

터미널 A에서 구독자를 켭니다.

```bash
source ~/ch13_ws/tools/env.sh
ros2 run ch13_watchdog watchdog_sub
```

터미널 B에서 3초 뒤 발행을 멈추는 heartbeat를 켭니다.

```bash
source ~/ch13_ws/tools/env.sh
ros2 run ch13_watchdog heartbeat_pub --stop-after 3
```

| 구간 | B에서 기대하는 값 | A에서 기대하는 값 |
|---|---|---|
| 시작 후 약 3초 | TX heartbeat seq가 0.2초 간격으로 증가 | RX가 seq를 따라 증가 |
| 중단 직후 | STOPPED 한 줄, 노드는 종료되지 않음 | 마지막 RX 뒤 약 0.5초부터 DEADLINE_MISSED 출력 |
| 계속 대기 | 새 TX 없음 | DEADLINE_MISSED의 total_count가 증가할 수 있음 |

약 5초 더 기다린 뒤 A와 B를 Ctrl+C로 종료합니다. A의 DONE 줄에서 received와 missed를 기록하세요. 발행 주기 0.2초와 deadline 0.5초의 관계도 적어 두세요. 정상 구간에 missed가 생긴다면 주기가 deadline에 너무 가까운 설계인지 의심해야 합니다.

### 5.3 왜 이 코드를 읽는가

`src/ch13_watchdog/ch13_watchdog/rules.py`의 `RECOMMENDED`, `check_design`, `deadline_missed`를 읽습니다. `heartbeat_pub.py`와 `watchdog_sub.py`가 같은 `DEADLINE_S`를 쓰는 이유를 찾으세요. 발행자가 약속한 갱신 간격이 구독자 요구보다 길면 그 자체로 호환되지 않습니다. `watchdog_sub.py`에서 일반 수신 콜백과 deadline 사건 콜백이 분리된 이유도 확인하세요. 침묵은 수신 콜백이 오지 않는 상태라서, 사건 콜백 없이는 알아챌 수 없습니다.

**수정 전에** 6.1에서 원본을 검사하고 보관한 뒤 예측을 쓰세요.

### 5.4 응용 A — deadline을 1초로 늦추기

- **원하는 변화**는 발행 중단 뒤 DEADLINE_MISSED가 나타나는 시점이 늦어지는 것입니다.
- **바꿀 곳**은 `src/ch13_watchdog/ch13_watchdog/rules.py`의 `DEADLINE_S`입니다. 0.5를 1.0으로 바꿉니다. 발행자와 구독자가 같은 상수를 읽으므로 한 곳만 고치면 양쪽이 함께 바뀝니다.
- **검증**은 재빌드 뒤 5.2를 반복합니다. STOPPED 이후 첫 DEADLINE_MISSED까지의 간격이 이전보다 길어졌는지 기록하세요. `test/test_rules_ch13_watchdog.py`의 경계값 테스트는 deadline 값을 인자로 넘기므로 그대로 통과해야 합니다.
- **생각해 보기**는 deadline을 발행 주기보다 짧게 잡으면 어떻게 되는지입니다. 정상 발행 중에도 초과 사건이 생기는지 예측하고, 근거를 기록하세요.
- 확인이 끝나면 값을 0.5로 되돌리고 재빌드합니다.

### 5.5 응용 B — 설계표에 토픽 추가하기

- **원하는 변화**는 새 토픽 `/odom` 행이 설계표에 나타나고 검사를 통과하는 것입니다.
- **바꿀 곳**은 `rules.py`의 `RECOMMENDED`입니다. 아래 항목을 추가합니다. 근거 문장은 직접 쓰세요.

```python
'/odom': ('best_effort', 'volatile', 5,
          '여기에 근거를 직접 쓰세요'),
```

- **검증**은 재빌드 뒤 `ros2 run ch13_watchdog qos_design`을 실행합니다. 여섯 행과 `DESIGN OK topics=6`이 나와야 합니다. 이어서 `/odom`의 reliability를 `'reliable'`로 바꿔도 검사가 통과하는지 확인하세요. `check_design`은 권장안 자체와 대조하므로, 권장안을 바꾸면 검사 기준도 함께 바뀝니다. 그래서 설계 변경은 근거 기록이 함께 있어야 합니다.
- 확인이 끝나면 추가한 항목을 지우고 재빌드합니다.

## 6. 원본 검사, 수정과 재빌드

### 6.1 원본의 기준값 보관

수정 전에 원본이 정상인지 먼저 확인합니다.

```bash
cd ~/ch13_ws
bash tools/check.sh
python3 tools/preview.py
```

**통과 기준** — 테스트 4개씩 세 묶음이 OK이고, preview의 호환성·늦은 접속·설계표 출력이 2절 예측과 일치해야 합니다. 이 출력을 기준값으로 보관하세요.

### 6.2 바꾼 뒤 확인하기

노드를 모두 종료한 뒤 워크스페이스 루트에서 실행합니다. 한 경로만 고쳤다면 `all` 대신 `1`, `2`, `3` 중 하나를 쓸 수 있습니다.

```bash
cd ~/ch13_ws
bash tools/check.sh
bash tools/build.sh all
```

새 터미널을 열어 환경을 다시 불러온 뒤 해당 경로의 실행을 반복합니다.

```bash
source ~/ch13_ws/tools/env.sh
```

**통과 기준** — 테스트가 통과하고, 빌드 뒤 실행 이름 목록이 1절과 같으며, 수정 전후 로그에서 예측한 값만 달라져야 합니다. QoS 설정은 엔드포인트를 만들 때 정해지므로, 값을 바꾼 뒤에는 양쪽 노드를 모두 재시작해야 합니다.

### 6.3 원본과 비교하기

무엇을 바꿨는지 설명할 수 없으면 수정이 아니라 우연입니다. 바꾼 파일과 상수 이름, 바꾸기 전 값과 후 값을 기록표에 적으세요. 응용이 끝나면 값을 원래대로 되돌리고 6.2를 다시 실행해 원본 상태로 돌아왔는지 확인합니다.

## 7. 문제 해결과 기록

| 증상 | 먼저 확인할 사항 | 복구 |
|---|---|---|
| 패키지를 찾지 못함 | ros2 pkg prefix ch13_basic, 현재 폴더 | 새 창에서 env.sh를 읽고 해당 경로를 빌드했는지 확인 |
| 발행은 되는데 수신 0건 | ros2 topic info 토픽 --verbose의 양쪽 Reliability·Durability | 구독자 요구가 발행자보다 엄격한지 2절 표와 대조 |
| INCOMPATIBLE_QOS가 찍힘 | last_policy_kind와 양쪽 정책 표기 | 막힌 정책을 낮추거나 발행자 제안을 높이고 양쪽 재시작 |
| 늦게 띄웠는데 상태를 못 받음 | 발행자가 아직 살아 있는지, 양쪽 Durability | 발행자를 먼저 켜고 TX 확인 뒤 transient_local 구독자 실행 |
| DEADLINE_MISSED가 정상 구간에도 발생 | 발행 주기와 deadline 값의 관계 | rules.py의 HEARTBEAT_PERIOD_S와 DEADLINE_S를 함께 확인 |
| 값을 바꿨는데 동작이 그대로 | 노드를 재시작했는지, 다른 워크스페이스를 불러왔는지 | 노드 종료, 새 창에서 env.sh, 재빌드 후 재실행 |
| 빌드 오류 | 첫 실패 파일의 이름, 대소문자, 들여쓰기 | src 원본과 package.xml, setup.py를 함께 검사 |

기존 빌드 결과를 지우지 않고 보관하려면 노드를 모두 종료하고 새 창에서 다음을 실행합니다. src는 이동하지 않습니다.

```bash
(
  set -e
  cd ~/ch13_ws
  old=$(mktemp -d "$HOME/ch13-build-backup-XXXXXX")
  for folder in build install log; do
    if [ -d "$folder" ]; then mv "$folder" "$old/"; fi
  done
  echo "$old"
  bash tools/build.sh all
)
```

### 제출 기록표

| 질문 | 내 답과 증거 |
|---|---|
| 무엇이 바뀌어야 하고 무엇이 그대로여야 하나요? | |
| 원본에서 그 결과를 결정하는 파일, 함수와 조건은 무엇인가요? | |
| 같은 입력에서 원본과 수정본의 실제 로그는 어떻게 달랐나요? | |
| 경계값이나 잘못된 입력 한 건은 어떻게 처리됐나요? | |
| `ros2 topic info --verbose`에서 확인한 양쪽 정책은 무엇인가요? | |
| 같은 결과를 얻기 위해 다른 노드도 수정해야 했나요? 이유는 무엇인가요? | |

### 참고 자료와 검증 범위

- 강의 슬라이드 CH13 4~34장, 특히 호환성 22~28장과 설계·심화 29~34장.
- [Jazzy QoS 튜토리얼](https://docs.ros.org/en/jazzy/Tutorials/Beginner-CLI-Tools/About-Quality-of-Service-Settings.html), [QoS 개념 설명](https://docs.ros.org/en/jazzy/Concepts/Intermediate/About-Quality-of-Service-Settings.html)
- [rclpy QoS API](https://docs.ros.org/en/jazzy/p/rclpy/), [DDS QoS 호환성 규칙](https://design.ros2.org/articles/qos.html)

ROS 없는 단위 테스트 12개와 `tools/preview.py` 출력, 모든 Python 파일의 문법 검사를 수행했고, 2026-12-18 GitHub CI(ROS 2 Jazzy 컨테이너, ROS2_Executor_Lab `ci/ros2-executor-lab-ch13` 브랜치)에서 실제 colcon 빌드와 DDS 송수신을 검수했습니다. 기초 QoS 불일치 시 INCOMPATIBLE_QOS 사건 출력, 중급 Transient Local 늦은 접속 수신, 심화 deadline 초과 사건이 약 0.5초 간격으로 반복되며 total_count가 증가하는 것까지 확인했습니다. 현장 PC의 네트워크·RMW 설정에 따라 발견(discovery) 속도는 달라질 수 있으니, 처음 실행할 때 1절 통과 기준과 각 경로의 기대 표를 실제 로그와 대조하세요. 본 실습은 교육용 단순화 예제이며 합성 데이터만 사용합니다.
