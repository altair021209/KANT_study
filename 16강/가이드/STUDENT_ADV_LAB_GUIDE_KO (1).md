# CH16 선택 심화 훈련생 실습 가이드 R01
## ROS 2 Jazzy 실무 디버깅·시각화·테스트 — 자율학습 슬라이드와 함께 혼자 진행하기

Ubuntu 24.04, ROS 2 Jazzy, Bash 기준입니다. 본편 CH16 실습
Standard 이상을 마친 학생을 대상으로 하며, 자율학습 슬라이드
ADV-S01~S12(예상 90분)와 심화 워크북 3양식을 함께 사용합니다.
합성 데이터만 사용하며 물리 로봇·실센서는 사용하지 않습니다.
장애는 fault injection(예외·종료·지연 주입)으로 재현하므로
학생 PC와 CI에서 같은 판정을 합니다. RViz2·rqt 화면 확인은
현장 검증으로 분리하고, 판정은 토픽·로그·수치 증거로 합니다.

**먼저 현장 증상을 한 줄로 명세하세요.** 예를 들어 "현장에서만
가끔 멈춘다 — 재현 조건 문제인가, 타이밍 문제인가"입니다.
자기 점검·설계 판단은 AI에게 묻기 전에 워크북에 먼저 기록합니다
(Zone A). 예상값과 실제값을 섞어 쓰지 마세요. Starter의
`rules.py`와 단위 테스트에는 판정 규칙이 들어 있으니, 예측을
기록한 뒤 대조용으로만 여세요.

### 심화 학습 목표

- ALO-01: 현장 증상을 최소 재현 케이스로 좁히고 재현 조건·기대/실제 동작을 명세한다.
- ALO-02: rosbag 기록 정책(대상 토픽·QoS·용량·트리거)과 재생 회귀 파이프라인을 설계한다.
- ALO-03: 관찰 토픽·MarkerArray·진단 상태를 설계해 계산 결과를 자동 검수 가능하게 만든다.
- ALO-04: 로그 레벨·throttle·구조화 기준을 정해 원인 추적 가능성과 소음을 함께 관리한다.
- ALO-05: fault injection으로 예외·프로세스 사망 시 안전 정지와 복구를 검증한다.
- ALO-06: 경계값·속성 기반 테스트와 커버리지로 단위 테스트의 검출력을 측정·강화한다.
- ALO-07: launch_testing으로 노드 묶음 통합 테스트를 작성하고 플레이키 원인을 제거한다.
- ALO-08: CI 게이트에 단위·통합·bag 회귀 검사를 배치하고 실패 증거를 남기는 구조를 설계한다.
- ALO-09: hz·지터·지연 측정으로 타이밍 이상을 진단 순서대로 좁혀 보고한다.

### 자율학습·실습 진행표 (표준 경로 210분)

2회 분할을 권장합니다. 1회차 ADV-S01~S06 + LAB-A1~A4,
2회차 ADV-S07~S12 + LAB-A5~A8. 실무 경험자는 ADV-S01의
"진단 우선" 경로(자기 점검 먼저, 틀린 장만 읽기)를 쓸 수 있습니다.

| 구간 | 분 | 활동 | 남길 기록 | Zone |
|---|---:|---|---|---|
| ADV-S01~S12 | 90 | 자율학습: 읽음·점검·실습 연결 체크 | 워크북 진도표, 힌트 사용 기록 | A/B |
| LAB-A1 | 15 | 최소 재현 명세 | 재현 명세서, 변수 제거 기록 | A→C |
| LAB-A2 | 20 | bag 기록·재생 회귀 | 기록 정책, REGRESSION 판정 | A→C |
| LAB-A3 | 15 | 관찰 토픽·MarkerArray | 관찰 설계 기록, 토픽 필드 증거 | A→C |
| LAB-A4 | 10 | 로그 정책 | 로그율·ERROR 누락 판정 | A→C |
| LAB-A5 | 15 | fault injection·안전 정지 | 주입별 기대/실제 표, SAFE_STOP | B→C |
| LAB-A6 | 15 | 테스트 검출력 강화 | 경계·속성 케이스, 오류 검출 기록 | A→C |
| LAB-A7 | 20 | launch_testing 통합 테스트 | 반복 실행 결과, 원인 확정 기록 | B→C |
| LAB-A8 | 10 | 종합 장애 진단 | 진단 리포트, Learning Log | A→C |

합계 실습 120분, 휴식은 별도입니다.

### 막혔을 때

1. 슬라이드 힌트를 H1→H2→H3 순서로 한 단계씩만 열고, 사용한
   단계를 워크북 진도표에 기록하세요. 힌트 사용은 감점이 아닙니다.
2. 자기 점검 답은 다음 장 하단 "지난 점검 확인"에서 대조하세요.
3. 힌트 H3까지 봤는데도 10분 이상 진전이 없으면 강사에게
   질의하세요. 증상 한 줄, 실행한 명령, 실제 출력을 함께 제시하세요.

## 1. 다운로드부터 빌드까지

1. `CH16_Jazzy_Adv_Lab_WS.zip`을 홈 또는 다운로드 폴더에 저장합니다.
   ZIP 안에는 `ch16_adv_ws/` 워크스페이스만 들어 있습니다.
2. Jazzy가 준비된 PC에서 새 터미널을 엽니다.
3. 아래 블록을 통째로 실행합니다. 기존 `~/ch16_adv_ws`가 있으면
   덮어쓰지 않고 멈춥니다.

```bash
(
  set -e
  test -f /opt/ros/jazzy/setup.bash || { echo 'ROS 2 Jazzy 설치를 먼저 확인하세요'; exit 1; }
  file=CH16_Jazzy_Adv_Lab_WS.zip
  archive=''
  for folder in "$(xdg-user-dir DOWNLOAD 2>/dev/null || true)" "$HOME/다운로드" "$HOME/Downloads" "$HOME"; do
    if [ -n "$folder" ] && [ -f "$folder/$file" ]; then archive="$folder/$file"; break; fi
  done
  test -f "$archive" || { echo 'ZIP 이름과 저장 경로를 확인하세요'; exit 1; }
  test ! -e "$HOME/ch16_adv_ws" || { echo '기존 폴더는 보존했습니다'; exit 1; }
  sudo apt update
  sudo apt install -y unzip python3-colcon-common-extensions \
    ros-jazzy-ros-base ros-jazzy-rclpy ros-jazzy-rclcpp \
    ros-jazzy-visualization-msgs ros-jazzy-diagnostic-msgs \
    ros-jazzy-rosbag2 ros-jazzy-launch-testing ros-jazzy-launch-testing-ros
  unzip -q "$archive" -d "$HOME"
  cd "$HOME/ch16_adv_ws"
  bash tools/check.sh
  bash tools/build.sh
)
```

**통과 기준** — `tools/check.sh`에서 단위 테스트(rules 10개 +
exercise 스텁 1개)가 모두 OK이고, 빌드는 패키지 4개
(ch16_adv_observe, ch16_adv_record, ch16_adv_fault,
ch16_adv_test)가 성공해야 합니다.

터미널마다 환경을 불러옵니다. 기본 `ROS_DOMAIN_ID`는 47로,
본편 실습과 발견이 섞이지 않게 분리돼 있습니다.

```bash
cd ~/ch16_adv_ws && source tools/env.sh
```

## 2. LAB-A1 최소 재현 명세 (15분, ADV-S03)

증상 "주행 중 간헐 정지"를 재현 명세로 완성하세요. Starter의
`exercise.py` TODO-A1을 구현하고, 판정 함수로 검증합니다.

```bash
# TODO-A1 구현 후 단위 테스트로 확인
bash tools/check.sh
```

**통과 기준** — 명세 6항목(symptom, condition, input, expected,
actual, removed_variables)이 모두 채워지고, 변수 제거 기록이
워크북에 남아야 합니다. 미완성 명세는 누락 항목이 검출됩니다.

## 3. LAB-A2 bag 기록·재생 회귀 (20분, ADV-S04)

기록 정책을 먼저 적고(대상 토픽·QoS·용량·트리거), 기록→재생→
판정 순서로 수행하세요.

```bash
# 터미널 1: 신호원
ros2 run ch16_adv_observe signal_source --ros-args -r __ns:=/ch16_adv
# 터미널 2: 기록 (약 5초 후 Ctrl+C)
ros2 bag record -o /tmp/ch16_adv_bag /ch16_adv/signal
# 터미널 2: 수신 노드를 켜고 재생
ros2 run ch16_adv_record bag_listener --ros-args -r __ns:=/ch16_adv &
ros2 bag play /tmp/ch16_adv_bag
# 수신 건수를 세어 회귀 판정 (기준 미만이면 FAIL)
ros2 run ch16_adv_record regression_judge --received <수신건수> --min-count 10
```

**통과 기준** — 정상 bag 재생은 REGRESSION PASS, 저수신 bag
(예: 수신 0)은 FAIL로 검출되어야 합니다. 기록 정책과 판정
기준을 워크북에 남기세요.

## 4. LAB-A3 관찰 토픽·MarkerArray (15분, ADV-S05)

```bash
ros2 run ch16_adv_observe marker_array_pub --ros-args -r __ns:=/ch16_adv &
ros2 topic echo /ch16_adv/obstacle_markers --once
ros2 topic echo /ch16_adv/diagnostics --once
```

**통과 기준** — MarkerArray의 마커 개수·frame·scale·alpha와
진단 상태 필드를 자동 검수 가능한 형태로 기록하세요. RViz2
화면 확인은 현장 검증 체크리스트로 분리합니다. 안 보일 때는
scale 0 → alpha 0 → Fixed Frame 불일치 순서로 진단하세요.

## 5. LAB-A4 로그 정책 (10분, ADV-S06)

TODO-A4에서 정보 로그율 상한을 만족하는 throttle 값을 정하고,
정책 적용 전후 로그 줄 수를 비교하세요.

```bash
# throttle 없음 (약 5초 후 Ctrl+C, 줄 수 세기)
ros2 run ch16_adv_observe noisy_node --ros-args -r __ns:=/ch16_adv 2>&1 | tee /tmp/log_raw.txt
# throttle 적용
ros2 run ch16_adv_observe noisy_node --ros-args -r __ns:=/ch16_adv -p throttle_sec:=1.0 2>&1 | tee /tmp/log_throttled.txt
wc -l /tmp/log_raw.txt /tmp/log_throttled.txt
grep -c ERROR /tmp/log_throttled.txt
```

**통과 기준** — 정보 로그율이 상한 이하로 줄고, ERROR 이벤트
누락이 0이어야 합니다.

## 6. LAB-A5 fault injection·안전 정지 (15분, ADV-S07)

주입 방식별 기대 동작표를 먼저 완성한 뒤 실행하세요.

```bash
# 예외 주입 (처리 경로: 생존 + 정지 명령 + ERROR 로그)
ros2 run ch16_adv_fault fault_injector --ros-args -r __ns:=/ch16_adv -p mode:=exception
# 종료 주입 (watchdog이 SAFE_STOP을 발행하는지 확인)
ros2 run ch16_adv_fault watchdog --ros-args -r __ns:=/ch16_adv &
ros2 run ch16_adv_fault fault_injector --ros-args -r __ns:=/ch16_adv -p mode:=exit
ros2 topic echo /ch16_adv/safe_cmd --once
```

**통과 기준** — 예외 처리 시 생존·정지 명령·ERROR 로그,
종료 시 watchdog SAFE_STOP이 설계표와 일치해야 합니다.
안전 정지 경로가 없으면 총점 무관 재수행입니다.

## 7. LAB-A6 테스트 검출력 강화 (15분, ADV-S08)

TODO-A6에서 v≠1 경계·속성 케이스를 작성하고, 잘못된 공식
구현이 추가 케이스에서 FAIL로 검출되는지 확인하세요.

```bash
bash tools/check.sh
colcon test --packages-select ch16_adv_test && colcon test-result --verbose
```

**통과 기준** — 경계(v=0, 음수, decel<=0, NaN·무한대)와
속성(단조 증가) 케이스가 pytest·gtest 양쪽에서 PASS하고,
오류 구현 주입 시 FAIL이 검출되어야 합니다.

## 8. LAB-A7 launch_testing 통합 테스트 (20분, ADV-S09·S10)

실행 방식이 핵심입니다. `launch_test` 러너로 실행하세요.
`python3 -m pytest`로 돌리면 픽스처가 주입되지 않아 테스트가
실행되지 않습니다(본편 D-07의 원인).

```bash
launch_test src/ch16_adv_test/test/test_integration.py
# 플레이키 판정: 3회 반복 실행해 모두 PASS인지 확인
for i in 1 2 3; do launch_test src/ch16_adv_test/test/test_integration.py || break; done
```

**통과 기준** — 통합 테스트 PASS와 반복 실행 안정성을
기록하세요. 실패하면 실행 방식 → 판정 방식 → 종료 처리
순서로 원인을 좁히세요.

## 9. LAB-A8 종합 장애 진단 (10분, ADV-S11·S12)

지연 주입으로 타이밍 이상을 만들고, 분포로 판정해 진단
리포트를 작성하세요.

```bash
ros2 run ch16_adv_observe signal_source --ros-args -r __ns:=/ch16_adv \
  -p delay_every:=10 -p delay_sec:=0.5 &
ros2 run ch16_adv_record bag_listener --ros-args -r __ns:=/ch16_adv
# 6초 수신 건수를 공칭과 비교하고, 간격 분포(최대·표준편차)를 기록
```

**통과 기준** — 수신 비율과 간격 분포로 타이밍 이상을
지목하고, 플레이북 순서(증상 명세 → 재현 → 관찰·기록 →
안전·회귀 → 보고)로 리포트를 남기세요.

## 10. 문제 해결과 기록

- 토픽이 안 보이면 `source tools/env.sh`와 네임스페이스
  `/ch16_adv`, `ROS_DOMAIN_ID`를 먼저 확인하세요.
- 판정은 자기 보고가 아니라 로그·수치 증거로 합니다.
  FAIL/HOLD/NOT_RUN은 지우지 말고 워크북에 보존하세요.
- 제출물: 재현 명세서, 기록 정책·회귀 판정 기록, 관찰 설계
  기록, 로그 정책 기록, fault injection 검증 기록, 테스트
  강화 기록, 통합 테스트 결과, 종합 진단 리포트, 워크북 3양식.

## 참고 자료와 검증 범위

- 검증: Lab CI 실행 #50, 16 PASS 0 FAIL 0 HOLD
  (https://github.com/silverbjin/ROS2_Executor_Lab/actions/runs/50742097952)
- NOT_RUN: RViz2·rqt 화면 확인(현장 검증 분리), 학생 PC
  재현, 실장비, 자율학습 소요 시간·완주율 측정.
