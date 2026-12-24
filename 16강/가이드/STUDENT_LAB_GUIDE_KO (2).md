# CH16 훈련생 실습 가이드 R01
## ROS 2 Jazzy 디버깅·시각화·테스트 (RViz2·rqt·rosbag, pytest·gtest)

Ubuntu 24.04, ROS 2 Jazzy, Bash 기준입니다. 합성 데이터만 사용하며
`cmd_synth`를 실제 장비에 연결하지 않습니다. 강의 장표 S-01~S-40과
워크북 3양식을 함께 사용합니다.

**먼저 기대 결과를 한 줄로 적으세요.** 예측은 AI에게 묻기 전에
워크북에 먼저 기록합니다(Zone A). 예상값과 실제값을 섞어 쓰지
마세요. FAIL·HOLD·NOT_RUN도 지우지 않고 그대로 남깁니다.
RViz2·rqt 화면 확인은 자동 판정과 섞지 않고 현장 검증 시트에
따로 기록합니다.

### 학습 목표

- LO-01: 문제 성격에 맞는 관찰 도구를 고르고 데이터 흐름을 단계별로
  추적한다.
- LO-02: RViz2·Marker 표시 조건을 설계하고 안 보일 때 진단 순서를
  제시한다.
- LO-03: rosbag2로 기록·재생해 현장 문제를 책상에서 재현한다.
- LO-04: 콜백 예외와 안전 정지, 로그 레벨 운용 기준을 설계한다.
- LO-05: pytest·gtest 단위 테스트를 작성하고 약한 테스트를 판별한다.

### 내 경로 선택

공통 필수 목표는 세 경로가 같습니다.

| 경로 | 출발 기준 | 주로 다루는 구간 | 수업 후 제시할 증거 |
|---|---|---|---|
| Basic | 노드를 실행해 본 적이 있다 | B01~B03, B05 관찰 | 흐름 추적 로그, 표시 조건 기록 |
| Standard | 부분 코드를 읽고 수정할 수 있다 | B01~B06 | TODO 구현, 비교 실험 기록(Evidence) |
| Advanced | 대안과 실패 조건까지 검증하고 싶다 | B01~B07 + 심화 | 경계·QoS 회귀 기록, 통합 테스트 시도 |

### 실습 180분 운영안

| 구간 | 분 | 활동 | 남길 기록 | Zone |
|---|---:|---|---|---|
| B01 | 20 | 환경 확인·빌드·기준 흐름 추적(D-01) | 환경·Baseline 기록 | D+B |
| B02 | 25 | 장애 재현: 발행자 종료·마커 조건·예외 | 관찰 결과와 진단 순서 | B |
| B03 | 25 | 독립 가설·설계 | Mission 양식 가설·설계도 | A |
| B04 | 45 | AI 협업 구현·디버깅(TODO-1~4) | 코드 변경·AI 활용 기록 | C |
| B05 | 35 | 비교 실험·검증(bag·공식·예외·로그) | Evidence 양식 로그·판정 | C/D |
| B06 | 20 | 독립 설명·변형 과제 | 구술 또는 서면 답변 | A |
| B07 | 10 | 회고 | Achievement & Learning Log | A |

합계 180분, 휴식은 별도입니다. 환경 구축이 길어지면 B05 심화를
줄이고 필수 목표를 지킵니다.

## 1. 다운로드부터 기준 흐름까지 (B01, 20분)

1. `CH16_Jazzy_Lab_WS.zip`을 저장합니다. ZIP 안에는 `ch16_ws/`
   워크스페이스만 들어 있습니다.
2. 아래 블록을 실행합니다. 기존 `~/ch16_ws`가 있으면 덮어쓰지 않고
   멈춥니다.

```bash
set -e
cd ~
test ! -e ch16_ws
unzip -q ~/Downloads/CH16_Jazzy_Lab_WS.zip -d ~
cd ~/ch16_ws
bash tools/check.sh
```

ZIP 위치가 다르면 경로만 바꾸세요. 마지막 줄이 `CHECK OK`이면
통과입니다. 테스트 기대값은 검증 도구입니다. 예측을 기록한 뒤에
대조하세요.

3. 빌드합니다.

```bash
source /opt/ros/jazzy/setup.bash
bash tools/build.sh
```

통과 기준: 패키지 2개(ch16_basic, ch16_safety_cpp)가 모두 빌드되고
`BUILD OK`가 출력됩니다.

4. 기준 실행(D-01·D-02). 터미널 A에서 launch로 일괄 기동합니다.
   같은 PC에 여러 조가 있으면 조별로 도메인 ID를 정해 모든
   터미널에 동일하게 설정합니다(기본값은 env.sh가 정합니다).

```bash
cd ~/ch16_ws && source tools/env.sh
ros2 launch ch16_basic demo.launch.py
```

터미널 B에서 데이터 흐름을 추적합니다. 실행 전에 각 명령의 예상
출력을 워크북에 적으세요.

```bash
cd ~/ch16_ws && source tools/env.sh
ros2 topic list
ros2 topic echo /ch16/signal std_msgs/msg/String
ros2 topic hz /ch16/signal
ros2 topic info -v /ch16/signal
ros2 node list
ros2 node info /ch16/signal_publisher
ros2 topic echo /ch16/obstacle_marker visualization_msgs/msg/Marker --once
```

통과 기준: 터미널 A에 `READY`·`RECEIVED` 줄이 반복 출력되고,
topic list에 네임스페이스 `/ch16` 아래 토픽이 보이며, Marker
메시지의 frame·scale·alpha 필드를 기록했습니다. topic list에
토픽이 안 보이면 데몬 캐시를 의심하고 `--no-daemon` 옵션과
재시도를 진단 순서에 적으세요. 종료는 터미널 A에서 Ctrl+C입니다.

실패하면 확인할 곳: env.sh는 실행이 아니라 `source`로 불러와야
합니다. 도메인 ID가 터미널마다 다르면 서로 보이지 않습니다.

## 2. 장애 재현 (B02, 25분)

실패를 먼저 만들고 진단 순서를 수집합니다. 각 장애마다 증상, 원인
가설, 확인 명령, 복구 방법을 Evidence 양식에 적습니다.

### F-01 발행자 종료

터미널 A에서 listener만, 터미널 B에서 signal_publisher만 실행한 뒤
발행자를 Ctrl+C로 종료합니다.

```bash
# 터미널 A
cd ~/ch16_ws && source tools/env.sh
ros2 run ch16_basic listener --ros-args -r __ns:=/ch16
# 터미널 B
cd ~/ch16_ws && source tools/env.sh
ros2 run ch16_basic signal_publisher --ros-args -r __ns:=/ch16
```

종료 전후 수신 건수가 어떻게 변하는지 예측한 뒤 관찰하세요.
hz가 떨어질 때 가능한 원인 목록(S-13)을 진단 순서로 정리합니다.

### F-02 마커 안 보임

```bash
cd ~/ch16_ws && source tools/env.sh
ros2 run ch16_basic marker_publisher --ros-args -r __ns:=/ch16 -p scale:=0.0
ros2 topic echo /ch16/obstacle_marker visualization_msgs/msg/Marker --once
```

scale·alpha·frame_id·lifetime·reliability 파라미터를 한 번에 하나씩
바꿔 주입하고, 필드 값과 표시 여부를 표로 기록하세요. 화면 표시는
현장 검증 시트로 분리합니다.

### F-04 콜백 예외

```bash
cd ~/ch16_ws && source tools/env.sh
ros2 run ch16_basic fault_node --ros-args -r __ns:=/ch16 -p handle_exception:=false
```

노드가 살아남는지, 마지막 명령이 어떻게 되는지 예측한 뒤 관찰하고,
`handle_exception:=true`인 경우와 비교할 준비를 하세요(B05).

통과 기준: 세 장애의 증상과 진단 순서가 기록돼 있습니다.

## 3. 독립 가설·설계 (B03, 25분, Zone A)

AI에게 묻기 전에 Mission 양식에 먼저 적습니다.

1. 마커 표시 설계: frame·scale·alpha·QoS·lifetime 다섯 조건의
   값을 정하고 근거를 적으세요.
2. 로그 운용 기준: 레벨(debug·info·warn·error)별로 어떤 사건을
   기록할지 정하세요.
3. 정지거리 테스트 케이스: 경계값(속도 0, 음수 속도, 감속도 0과
   음수, NaN·무한대)과 공식 검증 케이스를 설계하세요. 속도 값이
   1인 케이스만으로는 부족한 이유를 적으세요(S-19).

통과 기준: 설계와 예측이 실행 전에 기록돼 있습니다.

## 4. AI 협업 구현·디버깅 (B04, 45분, Zone C)

1. TODO-1: marker_publisher의 기본 scale이 표시 조건을 만족하도록
   고치세요.
2. TODO-2·TODO-3: `student_exercise.py`의 안전 정지와 정지거리
   함수를 B03 설계대로 구현하세요. 경계 입력은 오류로 처리합니다.
3. TODO-4: `test_exercise.py`에 B03에서 설계한 케이스를 추가하고,
   C++ 쪽 `test_safety.cpp`에도 케이스 하나를 더하세요.
   - 힌트 H1: 순수 로직은 ROS 없이 테스트할 수 있게 분리돼
     있습니다. rules.py의 구조를 참고하세요.
   - 힌트 H2: 정지 명령 발행과 오류 로그의 순서를 생각하세요.
   - 힌트 H3: 지수를 빠뜨린 구현이 어느 케이스에서 잡히는지
     먼저 계산해 보세요.
4. AI 제안은 채택·기각 이유와 함께 Mission 양식에 기록합니다.
5. `bash tools/check.sh`와 재빌드 후 `colcon test`로 확인합니다.

```bash
cd ~/ch16_ws
bash tools/check.sh
source /opt/ros/jazzy/setup.bash
bash tools/build.sh
colcon test --packages-select ch16_basic ch16_safety_cpp
colcon test-result --verbose
```

통과 기준: check.sh가 통과하고, 추가한 테스트가 실행 목록에
보입니다. 안전 정지 경로는 반드시 설계해야 합니다(미설계 시
총점과 무관하게 재수행).

## 5. 비교 실험·검증 (B05, 35분, Zone C/D)

예상값과 실제값을 분리해 Evidence 양식에 적고 판정합니다.

### E-03 rosbag 기록·재생 (D-03)

발행자가 도는 동안 기록하고, 발행자를 끈 뒤 재생해 수신을
비교합니다.

```bash
cd ~/ch16_ws && source tools/env.sh
ros2 bag record -o bag_signal /ch16/signal
# 다른 터미널에서 발행자 종료 후
ros2 bag info bag_signal
ros2 bag play bag_signal
```

기록 파일의 확장자와 metadata 내용을 기록하세요. 재생 중 listener
수신이 재개되는지, 기록·재생 건수가 관찰 창에 따라 어떻게
달라지는지 적습니다. (심화) durability QoS override와 `--clock`
재생 조건도 비교해 보세요.

### E-05 공식 정상/오류 (D-06)

지수를 빠뜨린 오류 구현을 임시로 만들어 B04 테스트가 잡는지
확인하고, 원래대로 되돌리세요. 어느 케이스가 잡았는지 기록합니다.

### E-04 예외 처리 유무 (D-04)

fault_node를 `handle_exception` true/false로 각각 실행해 생존
여부, 정지 명령(`ros2 topic echo /ch16/cmd_synth
geometry_msgs/msg/Twist`), ERROR 로그를 비교하세요.

### D-05 로그 레벨

```bash
cd ~/ch16_ws && source tools/env.sh
ros2 run ch16_basic signal_publisher --ros-args -r __ns:=/ch16 --log-level debug
```

기본 레벨과 debug 레벨의 로그 양 차이를 관찰하고 B03 운용 기준과
대조하세요.

(심화, TODO-5) launch_testing 통합 테스트를 확장해 보세요. 시간이
부족하면 NOT_RUN으로 남기고 필수 구간을 지킵니다.

통과 기준: 실험마다 예상·실제·판정(PASS/FAIL/HOLD/NOT_RUN)이
기록돼 있습니다.

## 6. 독립 설명·변형 (B06, 20분, Zone A)

1. 새 센서 노드가 추가된 시스템의 관찰·테스트 설계를 서술하세요.
   어떤 토픽을 어떤 도구로 보고, 어떤 로직을 단위 테스트로
   분리할지 근거와 함께 적습니다.
2. hz가 갑자기 떨어졌을 때의 진단 순서를 설명하세요.
3. 미니 퀴즈 답안을 제출합니다. 해설은 제출 후 강사와 확인합니다.

## 7. 회고 (B07, 10분, Zone A)

Achievement & Learning Log를 작성합니다. AI 도움 없이 설명할 수
있는 원리와 아직 독립적으로 수행하지 못하는 작업을 구분해 적으세요.

## 제출물

- 워크북 3양식(Mission·Evidence·Learning Log)
- 제출 결과 양식(RESULT_TEMPLATE_KO.md)
- 현장 검증 시트(화면 확인 결과 또는 NOT_RUN 기록)
- 코드 변경 diff와 테스트 실행 로그

## 참고

- ROS 2 Jazzy 공식 문서: RViz2, rosbag2, rqt, launch_testing
- 검증 범위: 이 가이드의 명령과 판정 기준은 ROS 2 Jazzy 컨테이너
  CI에서 확인됐습니다. 학생 PC 재현과 GUI 화면 표시는 현장에서
  확인합니다.
