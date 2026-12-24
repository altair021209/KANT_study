# CH14 선택 심화 훈련생 실습 가이드 R01
## ROS 2 Jazzy 실무 TF2 — 현장 증상을 증거로 진단하고 수정하기

Ubuntu 24.04, ROS 2 Jazzy, Bash 기준입니다. 본편 CH14(강의
S-01~S-40, 실습 B01~B07)를 마친 학생을 대상으로 하며, 심화 강의
ADV-S01~S12와 심화 워크북 3양식을 함께 사용합니다. 합성 데이터만
사용하며 물리 로봇, Gazebo, 카메라는 사용하지 않습니다. GUI(RViz2)는
선택 관찰 수단이고, 판정은 CLI·로그 증거로 합니다.

**먼저 현장 증상을 한 줄로 명세하세요.** 예를 들어 "10m 전방
장애물이 지도에서 옆으로 어긋난다 — 프레임 문제인가, 시간 문제인가,
표준 문제인가"입니다. 예측은 AI에게 묻기 전에 워크북에 먼저
기록합니다(Zone A). 예상값과 실제값을 섞어 쓰지 마세요.

### 심화 학습 목표

- ALO-01: REP-105/103 표준에 맞춰 프레임 이름·축 방향·단위를
  점검하고 위반을 지적한다.
- ALO-02: URDF 링크·조인트에서 TF 트리가 생성되는 과정을 설명하고
  robot_state_publisher 실행으로 트리를 재현한다.
- ALO-03: 센서 외인 오차가 지도 좌표 오차로 증폭되는 양을 계산하고
  보정 전후를 비교 실험으로 검증한다.
- ALO-04: 네임스페이스로 다중 로봇 TF를 분리하고 분리 실패 증상을
  재현·진단한다.
- ALO-05: 센서 스탬프·시계 오프셋의 영향을 설명하고 측정 시점
  조회로 보정한다.
- ALO-06: rosbag 재생에서 /clock과 TF의 관계를 설명하고
  use_sim_time 설정 오류를 진단·수정한다.
- ALO-07: Nav2가 요구하는 TF 조건을 점검 목록으로 검증한다.
- ALO-08: 발행 주기·지연·연결 상태를 수치로 보고한다.
- ALO-09: lookup 예외에 대한 재시도·폴백·로깅 패턴을 코드에
  적용한다.

### 실습 120분 운영안

| 구간 | 분 | 활동 | 남길 기록 | Zone |
|---|---:|---|---|---|
| LAB-A1 | 10 | 표준 점검: 준수본·위반본 비교 | 위반 항목 지목 기록 | B |
| LAB-A2 | 20 | URDF 트리 재현, 팬틸트 조인트 반영 | tf_probe 결과와 예측 대조 | B/C |
| LAB-A3 | 25 | 외인 오차 주입·역산·보정·독립 검증 | Evidence 비교 실험 | A→C |
| LAB-A4 | 15 | 다중 로봇 분리·이름 공유 간섭 재현 | 표본 기록과 원인 명세 | B |
| LAB-A5 | 15 | 스탬프 오프셋과 측정 시점 조회 | DIFF_YAW 예측·실측 | A→B |
| LAB-A6 | 15 | bag 기록·재생, use_sim_time 불일치 진단 | 진단 순서 기록 | B |
| LAB-A7 | 10 | Nav2 조건·건강 점검 수치 보고 | HEALTH 판정 기록 | B |
| LAB-A8 | 10 | 재시도·폴백 패턴 적용과 회고 | 로그 증거, Learning Log | C/A |

합계 120분, 휴식은 별도입니다. 환경 구축이 길어지면 LAB-A7의
변형 과제를 줄이고 필수 판정을 지킵니다.

## 1. 다운로드부터 빌드까지

1. `CH14_Jazzy_Adv_Lab_WS.zip`을 홈 또는 다운로드 폴더에 저장합니다.
   ZIP 안에는 `ch14_adv_ws/` 워크스페이스만 들어 있습니다.
2. Jazzy가 준비된 PC에서 새 터미널을 엽니다. 본편 워크스페이스를
   불러오지 않습니다.
3. 아래 블록을 통째로 실행합니다. 기존 `~/ch14_adv_ws`가 있으면
   덮어쓰지 않고 멈춥니다.

```bash
(
  set -e
  test -f /opt/ros/jazzy/setup.bash || { echo 'ROS 2 Jazzy 설치를 먼저 확인하세요'; exit 1; }
  file=CH14_Jazzy_Adv_Lab_WS.zip
  archive=''
  for folder in "$(xdg-user-dir DOWNLOAD 2>/dev/null || true)" "$HOME/다운로드" "$HOME/Downloads" "$HOME"; do
    if [ -n "$folder" ] && [ -f "$folder/$file" ]; then archive="$folder/$file"; break; fi
  done
  test -f "$archive" || { echo 'ZIP 이름과 저장 경로를 확인하세요'; exit 1; }
  test ! -e "$HOME/ch14_adv_ws" || { echo '기존 폴더는 보존했습니다'; exit 1; }
  sudo apt update
  sudo apt install -y unzip python3-colcon-common-extensions \
    ros-jazzy-ros-base ros-jazzy-rclpy ros-jazzy-geometry-msgs \
    ros-jazzy-sensor-msgs ros-jazzy-tf2-ros ros-jazzy-tf2-tools \
    ros-jazzy-robot-state-publisher ros-jazzy-launch-ros \
    ros-jazzy-rosbag2 ros-jazzy-ros2bag \
    ros-jazzy-rosbag2-storage-default-plugins
  unzip -q "$archive" -d "$HOME"
  cd "$HOME/ch14_adv_ws"
  bash tools/check.sh
  bash tools/build.sh
)
```

**통과 기준** — `tools/check.sh`에서 단위 테스트 15개(robot 3,
calib 4, fleet 3, ops 5)가 모두 OK이고, 빌드는 패키지 4개
(ch14_adv_robot, ch14_adv_calib, ch14_adv_fleet, ch14_adv_ops)가
성공해야 합니다.

터미널마다 환경을 불러옵니다. 기본 `ROS_DOMAIN_ID`는 24로, 본편
실습(14)과 발견이 섞이지 않게 분리돼 있습니다.

```bash
cd ~/ch14_adv_ws
source tools/env.sh
```

`python3 tools/preview.py`는 ROS 없이 오차 예측 손계산 기준값을
보여줍니다. **예측을 워크북에 먼저 적은 뒤에만** 대조용으로
실행하세요. launch 실행법 최소 안내: `ros2 launch <패키지>
<launch 파일> 인자:=값` 형식이며, 종료는 Ctrl+C입니다.

## 2. LAB-A1 표준 점검 (10분, ADV-S02)

준수본과 위반본 URDF를 점검 도구로 비교합니다. 실행 전에 위반이
몇 건, 어떤 항목일지 예측해 적으세요.

```bash
ros2 run ch14_adv_robot standard_check
ros2 run ch14_adv_robot standard_check --urdf adv_robot_axis_violation.urdf
```

**예상 출력 형식** — 위반이 있으면 `VIOLATION <항목>` 줄이 먼저
나오고, 마지막에 `RESULT urdf=... violations=<개수> verdict=...`
한 줄이 나옵니다.

**통과 기준** — 준수본과 위반본의 판정이 갈리고, 위반 항목 각각이
REP-105/103의 어느 약속(이름·축·필수 프레임)을 어긴 것인지
문장으로 지목했습니다. TODO-A1을 워크북에 기록하세요.

## 3. LAB-A2 URDF 트리 재현 (20분, ADV-S03·S04)

터미널 A에서 URDF 기반 트리를 방송합니다. 로봇 pose는 본편과 같은
map 기준 (1, 2), yaw 90°이고, 팬틸트 pan 각도는 30°입니다.

```bash
# 터미널 A
ros2 launch ch14_adv_robot robot.launch.py pan_deg:=30.0
# 터미널 B
ros2 run ch14_adv_ops tf_probe --target map --source lidar_link --px 2.3
ros2 run ch14_adv_ops tf_probe --target map --source pan_link
```

**예상 출력 형식** — `RESULT target=map source=... x=... y=...`
한 줄씩 나옵니다. 실행 전에 lidar 전방 2.3m 점과 pan_link 원점·
방향을 손계산해 기록하세요. pan_link 방향은 base yaw에 pan 각도가
어떻게 합쳐지는지 근거를 적으세요.

**통과 기준** — 두 조회 결과가 예측과 소수 둘째 자리 수준에서
맞고, 고정 조인트(/tf_static)와 회전 조인트(동적)의 방송 경로
차이를 설명할 수 있습니다. TODO-A2(imu_link 추가 설계)와
TODO-A3(pan 각도 변경 예측)를 기록하세요. 종료는 Ctrl+C입니다.

## 4. LAB-A3 외인 오차·보정 (25분, ADV-S05·S06)

비교군은 정상(오차 0), 주입(yaw 오차), 보정(주입+보정) 세 가지입니다.
장애물은 lidar 전방 10m 지점입니다. 실행 전에 오차 크기를
예측식(각도 오차 × 거리)으로 계산해 적으세요.

```bash
# 터미널 A: 정상 → 주입 → 보정 순으로 바꿔 실행
ros2 launch ch14_adv_calib calib.launch.py yaw_error_rad:=0.0
ros2 launch ch14_adv_calib calib.launch.py yaw_error_rad:=0.03
# 터미널 B (각 상태에서)
ros2 run ch14_adv_ops tf_probe --target map --source lidar_link --px 10
```

주입 상태에서 측정한 옆 방향 오차로부터 보정 각도를 역산해
(TODO-A4) `correction_rad:=<역산값>`으로 다시 실행하고, 같은 점을
재측정하세요.

**통과 기준** — 주입 오차가 예측식과 ±0.03m 이내로 일치하고,
보정 후 잔차가 0.02m 이하입니다. 보정에 쓴 측정과 검증 측정을
분리했는지, 부호를 어떻게 정했는지 기록하세요. TODO-A5(거리
5m·20m 예측)도 함께 적으세요.

## 5. LAB-A4 다중 로봇 분리 (15분, ADV-S07)

```bash
# 터미널 A: 분리 모드
ros2 launch ch14_adv_fleet fleet.launch.py mode:=separated
# 터미널 B
ros2 run ch14_adv_ops tf_probe --target map --source robot1/lidar_link
ros2 run ch14_adv_ops tf_probe --target map --source robot2/lidar_link
```

이어서 `mode:=shared`로 바꿔 이름 공유 상태를 만들고, 반복 조회
표본을 수집하세요.

```bash
ros2 run ch14_adv_ops tf_probe --target map --source lidar_link --samples 12
```

**예상 출력 형식** — `SAMPLE <번호> x=... y=...` 줄이 표본 수만큼
나옵니다.

**통과 기준** — 분리 모드에서 두 로봇 조회가 독립적이고, 공유
모드 표본에서 간섭 증상(값이 오가는 현상)을 재현했으며, 원인이
토픽이 아니라 프레임 이름 공유임을 명세했습니다(TODO-A6).

## 6. LAB-A5 스탬프 오프셋 (15분, ADV-S08)

회전하는 로봇(0.5 rad/s)에서 측정 시점과 최신 시점의 yaw 차이를
비교합니다. 실행 전에 차이 크기를 예측하세요.

```bash
# 터미널 A
ros2 run ch14_adv_fleet rotating_broadcaster
# 터미널 B
ros2 run ch14_adv_fleet stamp_compare
```

**예상 출력 형식** — `PAST_YAW=...`, `NOW_YAW=...`,
`DIFF_YAW=...` 세 줄이 나옵니다. 이어서 스탬프 오프셋을 주입하고
현재 시점 조회를 시도하세요.

```bash
# 터미널 A 재실행
ros2 run ch14_adv_fleet rotating_broadcaster --stamp-offset-sec -0.4
# 터미널 B
ros2 run ch14_adv_ops tf_probe --target map --source base_link --stamp-mode now
```

**통과 기준** — DIFF_YAW가 예측(회전 속도 × 대기 시간)과
±0.06 rad 이내로 일치하고, 오프셋 주입 시 현재 시점 조회 실패를
재현했으며, 해소 방법(측정 시점 조회 또는 시계 동기화)을
기록했습니다(TODO-A7). 최신 시점 조회가 성공해도 낡은 값일 수
있음을 설명하세요.

## 7. LAB-A6 bag 재생 (15분, ADV-S09)

먼저 회전 방송을 bag으로 기록합니다. 기록은 Ctrl+C로 종료해야
metadata.yaml이 확정됩니다.

```bash
# 터미널 A
ros2 run ch14_adv_fleet rotating_broadcaster
# 터미널 B
bash tools/record_bag.sh adv_bag
```

10초쯤 기록한 뒤 기록과 방송을 모두 종료하고, 재생하면서 조회합니다.

```bash
# 터미널 A: /clock과 함께 재생
bash tools/play_bag.sh adv_bag
# 터미널 B: 시계를 맞춘 조회
ros2 run ch14_adv_ops tf_probe --target map --source base_link \
  --stamp-mode now --ros-args -p use_sim_time:=true
```

이어서 `use_sim_time` 없이 같은 조회를 실행해 실패를 재현하세요.

**통과 기준** — 시계를 맞춘 재생 중 조회가 성공하고, 불일치 시
실패를 재현했으며, 진단 순서를 증거와 함께 기록했습니다(TODO-A8).
실패 기록은 지우지 않습니다.

## 8. LAB-A7 Nav2 조건·운영 진단 (10분, ADV-S10·S11)

정상 발행(10 Hz)과 주기 저하(1 Hz) 두 상태에서 건강 점검을
실행합니다. 점검 기준은 주기 5 Hz 이상, 변환 나이 0.5 s 이하,
map→odom→base_link 체인 연결입니다.

```bash
# 터미널 A: 정상 → 저하 순으로 바꿔 실행
ros2 run ch14_adv_fleet rotating_broadcaster --rate-hz 10
ros2 run ch14_adv_fleet rotating_broadcaster --rate-hz 1
# 터미널 B (각 상태에서)
ros2 run ch14_adv_ops health_check
```

**예상 출력 형식** — `HEALTH edge=odom->base_link rate_hz=...
age_s=... chain_ok=... verdict=...` 한 줄이 나옵니다.

**통과 기준** — 정상 상태 verdict가 PASS, 저하 상태 verdict가
FAIL이며 reasons가 저하 항목을 지목합니다. 운영 보고 문장으로
수치를 옮겨 적으세요(TODO-A9).

## 9. LAB-A8 예외 패턴 (10분, ADV-S12)

방송이 늦게 시작하는 상황과 없는 프레임을 조회하는 상황에서
재시도·폴백 패턴을 확인합니다.

```bash
# 방송 없이 먼저 실행하고, 2초 뒤 다른 터미널에서 방송 시작
ros2 run ch14_adv_ops resilient_lookup --target map --source lidar_link --px 2.3
# 터미널 A (2초 뒤)
ros2 launch ch14_adv_robot robot.launch.py
```

이어서 없는 프레임을 폴백과 함께 조회하세요.

```bash
ros2 run ch14_adv_ops resilient_lookup --target map \
  --source no_such_link --fallback-source base_link
```

**예상 출력 형식** — 재시도 시 `RETRY attempt=...` 줄, 폴백 시
`FALLBACK_USED source=...` 줄이 먼저 나오고 마지막에 `RESULT ...`
한 줄이 나옵니다.

**통과 기준** — 늦은 방송에도 노드가 생존해 결과를 냈고, 폴백
사용이 로그로 남았으며, 폴백이 만드는 계통 오차와 고지 방법을
기록했습니다(TODO-A10). 마지막 2분은 Learning Log를 작성합니다.

## 10. 문제 해결과 기록

| 증상 | 먼저 확인할 곳 |
|---|---|
| tf_probe에 LOOKUP_FAILED | 방송 노드 실행 여부, 두 터미널의 ROS_DOMAIN_ID, env.sh를 source했는지 |
| 프레임이 없다고 함 | 프레임 이름 오타, 접두사(robot1/) 누락, 부모/자식 방향 |
| 외삽(extrapolation) 예외 | 조회 시점이 버퍼 범위 안인지, 스탬프 오프셋 주입 여부 |
| bag 재생에서 전면 실패 | --clock 발행 여부, 조회 노드 use_sim_time, /clock 수신 |
| 좌표가 예측과 다름 | 회전·병진 적용 순서, 외인 오차 부호, target/source 방향 |
| 빌드 실패 | 최초 오류 메시지, robot_state_publisher·rosbag2 설치 여부 |

시간 안에 해결하지 못하면 시도한 방법과 남은 가설을 기록하고
강사에게 복구 경로를 요청하세요. 실패 기록도 제출물입니다.

### 제출 기록표

| 항목 | 기록 위치 | 완료 표시 |
|---|---|---|
| 환경·빌드(1절) | Evidence 양식 | |
| LAB-A1 표준 점검 | 위반 지목 기록 | |
| LAB-A2 URDF 트리 | 예측·실측 대조 | |
| LAB-A3 외인 오차·보정 | Evidence 비교 실험 | |
| LAB-A4 다중 로봇 | 표본 기록·원인 명세 | |
| LAB-A5 스탬프 오프셋 | DIFF_YAW 예측·실측 | |
| LAB-A6 bag 재생 | 진단 순서 기록 | |
| LAB-A7 운영 진단 | HEALTH 판정 기록 | |
| LAB-A8 예외 패턴 | 로그 증거 | |
| 회고 | Achievement & Learning Log | |

### 참고 자료와 검증 범위

- ROS 2 Jazzy 공식 문서: https://docs.ros.org/en/jazzy/
  (tf2, robot_state_publisher, rosbag2)
- REP-103: https://www.ros.org/reps/rep-0103.html,
  REP-105: https://www.ros.org/reps/rep-0105.html
- 이 가이드의 명령과 판정식은 ROS 2 Jazzy 컨테이너 CI에서
  빌드·실행으로 검증됐습니다. 실제 학생 PC에서의 재현, RViz2 표시,
  실제 Nav2 스택 구동, 실물 로봇·실센서 캘리브레이션은 검증 범위에
  포함되지 않았습니다. 시각과 발견 지연에 따라 출력값의 마지막
  자리는 달라질 수 있습니다.
- 좌표와 속도는 모두 합성값입니다. 실제 로봇의 프레임 설계에는
  제조사 규약과 안전 검토가 별도로 필요합니다.
