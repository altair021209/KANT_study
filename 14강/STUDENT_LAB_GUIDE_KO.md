# CH14 훈련생 실습 가이드 R01
## ROS 2 Jazzy TF2로 센서 기준 좌표를 지도 기준으로 옮기기

Ubuntu 24.04, ROS 2 Jazzy, Bash 기준입니다. 한 PC의 터미널 A와 B에서
노드를 나눠 실행합니다. 합성 데이터만 사용하며 물리 로봇, Gazebo,
카메라는 사용하지 않습니다. 강의 장표 S-01~S-40과 워크북 3양식을
함께 사용합니다.

**먼저 기대 결과를 한 줄로 적으세요.** 예를 들어 "로봇이 회전하면
LiDAR 기준 전방 점의 지도 좌표는 회전 방향으로 옮겨 간다"입니다.
예측은 AI에게 묻기 전에 워크북에 먼저 기록합니다(Zone A). 실행값은
그 뒤에 대조합니다. 예상값과 실제값을 섞어 쓰지 마세요.

### 학습 목표

- LO-01: 여러 프레임이 필요한 이유와 map→odom→base_link→센서 계층을
  각 프레임의 정보원과 함께 설명한다.
- LO-02: 정적/동적 변환을 구분하고 주어진 관계가 어느 쪽인지 판정한다.
- LO-03: broadcaster 코드에서 부모/자식·타임스탬프·쿼터니언의 역할을
  지목하고, 프레임 이름을 바꿔 결과를 예측한다.
- LO-04: lookup_transform의 자동 연쇄를 설명하고, 센서 기준 점을 지도
  기준으로 옮기는 흐름을 설계한다.
- LO-05: 측정 시점 변환이 필요한 이유를 설명하고, lookup 실패 원인을
  진단 순서로 제시한다.

### 내 경로 선택

공통 필수 목표는 세 경로가 같습니다. 수준은 전공 여부가 아니라 사전
진단과 수행 수준으로 정합니다.

| 경로 | 출발 기준 | 주로 다루는 구간 | 수업 후 제시할 증거 |
|---|---|---|---|
| Basic | 노드를 실행해 본 적이 있다 | B01~B03, B05 관찰 | 트리 관찰 기록, tf2_echo 출력, 예측과 실측 대조 |
| Standard | 부분 코드를 읽고 수정할 수 있다 | B01~B06 | 정적 변환 추가 확인, 시점 비교 실험 기록(Evidence) |
| Advanced | 대안과 실패 조건까지 검증하고 싶다 | B01~B07 + 심화 | 실패 조건 회귀 기록, 새 센서 프레임 설계 근거 |

### 실습 180분 운영안

| 구간 | 분 | 활동 | 남길 기록 | Zone |
|---|---:|---|---|---|
| B01 | 20 | 환경 확인·빌드·기준 실행, 트리 관찰(D-01) | 환경·Baseline 기록 | D+B |
| B02 | 25 | lookup 실패 재현과 진단(D-05) | 오류 메시지와 진단 단계 | B |
| B03 | 25 | 독립 가설·설계: 정적 변환 계획, 점 변환 흐름, 시점 예측 | Mission 양식 가설·설계도 | A |
| B04 | 45 | AI 협업 구현·디버깅(D-03, TODO-1~3) | 코드 변경·AI 활용 기록 | C |
| B05 | 35 | 비교 실험·검증(D-02, D-04) | Evidence 양식 로그·판정 | C/D |
| B06 | 20 | 독립 설명·변형 과제 | 구술 또는 서면 답변 | A |
| B07 | 10 | 회고 | Achievement & Learning Log | A |

합계 180분, 휴식은 별도입니다. 환경 구축이 길어지면 B06 심화를
줄이고 필수 목표를 지킵니다.

## 1. 다운로드부터 빌드까지 (B01)

1. `CH14_Jazzy_Lab_WS.zip`을 홈 또는 다운로드 폴더에 저장합니다.
   ZIP 안에는 `ch14_ws/` 워크스페이스만 들어 있습니다.
2. Jazzy가 준비된 PC에서 새 터미널을 엽니다. 이전 수업의
   워크스페이스를 불러오지 않습니다.
3. 아래 블록을 통째로 실행합니다. 기존 `~/ch14_ws`가 있으면
   덮어쓰지 않고 멈춥니다.

```bash
(
  set -e
  test -f /opt/ros/jazzy/setup.bash || { echo 'ROS 2 Jazzy 설치를 먼저 확인하세요'; exit 1; }
  file=CH14_Jazzy_Lab_WS.zip
  archive=''
  for folder in "$(xdg-user-dir DOWNLOAD 2>/dev/null || true)" "$HOME/다운로드" "$HOME/Downloads" "$HOME"; do
    if [ -n "$folder" ] && [ -f "$folder/$file" ]; then archive="$folder/$file"; break; fi
  done
  test -f "$archive" || { echo 'ZIP 이름과 저장 경로를 확인하세요'; exit 1; }
  test ! -e "$HOME/ch14_ws" || { echo '기존 폴더는 보존했습니다'; exit 1; }
  sudo apt update
  sudo apt install -y unzip python3-colcon-common-extensions \
    ros-jazzy-ros-base ros-jazzy-rclpy ros-jazzy-geometry-msgs \
    ros-jazzy-tf2-ros ros-jazzy-tf2-tools
  unzip -q "$archive" -d "$HOME"
  cd "$HOME/ch14_ws"
  bash tools/check.sh
  bash tools/build.sh
)
```

**통과 기준** — `tools/check.sh`에서 단위 테스트 8개(ch14_basic 5개,
ch14_time 3개)가 모두 OK이고, 빌드는 패키지 2개(ch14_basic,
ch14_time)가 성공해야 합니다.

| 실행한 부분 | 역할 | 실패하면 확인할 곳 |
|---|---|---|
| test, for, unzip | 환경과 ZIP 위치 확인, 기존 폴더 보존 | 다운로드 이름과 홈 경로 |
| apt install | colcon과 tf2 패키지 준비 | 운영체제와 ROS 저장소 |
| tools/check.sh | ROS 없이 변환·판정 규칙 검사 | rules.py와 test 폴더 |
| tools/build.sh | colcon build --symlink-install | package.xml과 최초 빌드 오류 |
| tools/env.sh | Jazzy·설치 경로·도메인 설정(source로 실행) | 두 터미널이 같은 도메인인지 |

`python3 tools/preview.py`는 ROS 없이 손계산 기준값을 보여줍니다.
**예측을 워크북에 먼저 적은 뒤에만** 대조용으로 실행하세요.

### 터미널 A와 B에서 각각 한 번

```bash
cd ~/ch14_ws
source tools/env.sh
ros2 pkg executables ch14_basic
ros2 pkg executables ch14_time
```

실행 이름은 `tree_broadcaster`, `point_lookup`, `student_exercise`,
`time_compare` 네 개입니다. 기본 `ROS_DOMAIN_ID`는 14이고 발견
범위는 로컬로 제한됩니다. 같은 PC에 여러 조가 있으면 조마다 같은
도메인 ID를 양쪽 터미널에 설정한 뒤 다시 불러옵니다.

### 기준 실행과 트리 관찰 (D-01)

터미널 A에서 트리를 방송합니다.

```bash
cd ~/ch14_ws && source tools/env.sh
ros2 run ch14_basic tree_broadcaster --mode fixed --x 1 --y 2 --yaw-deg 90
```

`Ready tree mode=fixed ...` 한 줄이 나오면 방송 중입니다. 터미널
B에서 관찰합니다.

```bash
cd ~/ch14_ws && source tools/env.sh
ros2 run tf2_ros tf2_echo map lidar_link
```

**관찰·기록** — 병진값과 RPY를 그대로 적고, 손으로 그린 트리
(map→odom→base_link→lidar_link/camera_link)의 각 간선이 정적인지
동적인지, 정보원이 무엇인지 표시하세요. 선택으로
`ros2 run tf2_tools view_frames`를 실행해 트리 그림을 만들 수
있습니다. 종료는 각 터미널에서 Ctrl+C이며, broadcaster는
`DONE tree_broadcaster`를 출력합니다.

**통과 기준** — tf2_echo가 변환을 계속 출력하고, 기록한 병진·회전이
pose(x=1, y=2, yaw=90°)와 센서 장착 위치로부터 손계산한 값과
맞아야 합니다. 값이 안 나오면 7절 진단 순서를 따르세요.

## 2. 장애 재현: lookup은 왜 실패하는가 (B02, D-05)

목표는 실패를 일부러 만들고, 오류 메시지를 읽어 원인을 좁히는
것입니다. 각 경우마다 명령, 오류 메시지, 확인한 순서를 Evidence
양식(E-04)에 적으세요.

1. **F-01 이름 오타** — broadcaster를 켠 채로 없는 프레임을 조회합니다.

   ```bash
   ros2 run ch14_basic point_lookup --target map --source lidar --px 2.3 --py 0
   ```

   `LOOKUP_FAILED ...` 한 줄이 나오는지 확인하세요. 프레임 목록과
   대조해 무엇이 다른지 적습니다.

2. **F-02 트리 단절** — broadcaster를 Ctrl+C로 끄고 같은 조회를
   다시 실행합니다. 타임아웃 뒤 `LOOKUP_FAILED`가 나오는지,
   방송 노드 실행 여부로 진단할 수 있는지 기록하세요.

3. **F-04 방향 혼동** — broadcaster를 다시 켜고 target과 source를
   바꿔 조회합니다.

   ```bash
   ros2 run ch14_basic point_lookup --target lidar_link --source map --px 2.3 --py 0
   ```

   결과가 원래 방향과 어떻게 다른지 수치로 비교하세요. 어느 쪽이
   "지도 기준 장애물 좌표"인지 문장으로 쓰세요.

F-03(버퍼 범위 밖 과거 시점 조회)은 B05에서 다룹니다. 진단 순서는
① 프레임 이름 ② 방송 노드와 도메인 ID ③ 조회 시점 ④ 부모/자식
방향입니다. 이 순서를 외우지 말고, 각 단계에서 무엇을 확인했는지
기록으로 남기세요.

**통과 기준** — 세 경우 모두 재현하고, 오류 종류와 진단 단계를
기록했습니다. 실패 기록은 지우지 않습니다.

## 3. 독립 가설과 설계 (B03, Zone A)

AI에게 묻기 전에 Mission 양식에 다음을 적으세요.

- pose(x=1, y=2, yaw=90°)에서 lidar 기준 전방 2.3m 점의 map 기준
  좌표 예측 (x, y)와 계산 과정. 회전을 먼저 적용하는지, 병진을
  먼저 더하는지 순서를 밝히세요.
- yaw가 0°와 180°로 바뀌면 예측이 어떻게 달라지는가.
- 새 센서 프레임(예: imu_link)을 추가한다면 부모는 무엇인가,
  정적인가 동적인가, 그 근거는 무엇인가.
- 로봇이 움직이는 동안 찍은 영상의 장애물은 어느 시점 변환으로
  옮겨야 하는가. 현재 시점 변환을 쓰면 오차의 방향은 어느 쪽인가.

**통과 기준** — 예측값과 근거가 실행 전에 기록됐습니다. 이 기록이
B05 대조의 기준입니다.

## 4. AI 협업 구현 (B04, Zone C)

### 4.1 정적 변환 추가 발행 (D-03)

broadcaster가 켜진 상태에서 터미널 B에 새 정적 변환을 발행합니다.
Jazzy 인자 형식은 아래와 같습니다.

```bash
ros2 run tf2_ros static_transform_publisher \
  --x 0.1 --y 0.0 --z 0.4 --yaw 0 --pitch 0 --roll 0 \
  --frame-id base_link --child-frame-id sensor_link
```

다른 터미널에서 확인합니다.

```bash
ros2 run tf2_ros tf2_echo map sensor_link
```

**통과 기준** — sensor_link가 트리에 나타나고 lookup이 됩니다.
인자 오류가 나면 오류 메시지와 고친 부분을 기록하세요. 발행 노드를
끄면 이 프레임이 어떻게 되는지도 관찰해 적으세요.

### 4.2 학생 과제 TODO-1~3

`src/ch14_basic/ch14_basic/student_exercise.py`의 TODO를 구현합니다.

- TODO-1: 새 센서 프레임 정적 변환 추가. 부모 선택과 정적/동적
  판정 근거를 주석으로 남기세요.
- TODO-2: B03 예측과 point_lookup 실행값 대조 기록.
- TODO-3: lookup 실패 상황 하나와 진단 순서 기록.

힌트는 단계별로만 여세요.

- H1(접근 질문): 센서는 몸체에 고정됐는가, 따로 움직이는가?
  변환을 누가, 얼마나 자주 발행해야 하는가?
- H2(위치): `tree_broadcaster.py`의 정적 변환 목록과
  `make_transform` 함수를 보세요. 부모/자식 이름이 어디에 들어가는가?
- H3(부분 흐름): 정적 변환 목록에 항목 하나를 추가하고, 재빌드
  없이 실행되는지, tf2_echo로 나타나는지 확인하세요.

AI 활용은 Zone C입니다. 설계 판단과 검증은 본인이 하고, AI 제안 중
채택·기각한 내용과 이유를 Mission 양식에 적으세요. 완성 답을
그대로 받는 것은 허용되지 않습니다.

**통과 기준** — TODO-1 프레임이 lookup되고, TODO-2·3 기록이
워크북에 있습니다. 코드 변경 후 `bash tools/check.sh`가 여전히
통과해야 합니다.

## 5. 비교 실험과 검증 (B05, D-02·D-04)

### 5.1 점 변환 대조 (E-01, E-02)

broadcaster를 고정 pose로 켠 채 실행합니다.

```bash
ros2 run ch14_basic point_lookup --target map --source lidar_link --px 2.3 --py 0
```

`RESULT target=map source=lidar_link x=... y=...` 한 줄이 나옵니다.
B03 예측, `tools/preview.py` 손계산값, 실행값을 Evidence 양식에
나란히 적고 판정하세요. 이어서 broadcaster를 `--yaw-deg 0`과
`--yaw-deg 180`으로 바꿔 같은 조회를 반복하고, 예측과 대조하세요.

**통과 기준** — 세 자세 모두 예측과 실행값의 차이가 소수 둘째
자리 수준에서 설명됩니다. 다르면 회전·병진 순서부터 다시 보세요.

### 5.2 측정 시점 vs 현재 시점 (E-03)

터미널 A에서 이동 모드로 방송하고, 터미널 B에서 비교 노드를
실행합니다.

```bash
# 터미널 A
ros2 run ch14_basic tree_broadcaster --mode moving
# 터미널 B
ros2 run ch14_time time_compare
```

`PAST x=...`, `NOW x=...`, `DIFF=...` 세 줄이 나옵니다. 실행 전에
B03에서 적은 오차 방향 예측과, 이동 속도와 대기 시간으로부터
계산한 예상 크기를 먼저 확인하세요. 3회 반복해 값의 흔들림을
기록합니다.

**통과 기준** — DIFF의 부호와 크기가 예측과 맞고, 흔들림의 원인
(발견·스케줄링 지연 등)을 한 문장으로 설명할 수 있습니다.
DIFF가 0에 가깝다면 과거 시점 조회가 현재값으로 대체된 것이므로
FAIL로 기록하고 원인을 분석하세요.

### 5.3 실패 조건 회귀 (Advanced 선택)

F-01~F-04를 다시 실행해 B02 기록과 같은 오류가 나오는지
확인하세요. 버퍼보다 오래된 시점을 조회하면 외삽 예외가 됩니다.
이 실패는 지우지 말고 Evidence에 남기세요.

## 6. 독립 설명과 변형 (B06, Zone A)

AI 없이 다음을 구술 또는 서면으로 답하세요.

1. map과 odom을 왜 분리하는가. 하나만 있으면 무엇이 깨지는가?
2. 팬틸트(회전 조인트) 카메라였다면 B04에서 추가한 변환의 어느
   칸이 바뀌는가?
3. 새 로봇에 후방 LiDAR를 단다면 프레임 이름, 부모, 정적/동적,
   검증 명령을 설계하라.
4. lookup이 실패했을 때 진단 순서를 근거와 함께 제시하라.

미니 퀴즈는 강사 안내에 따라 제출 후 확인합니다.

## 7. 문제 해결과 기록

| 증상 | 먼저 확인할 곳 |
|---|---|
| tf2_echo에 아무것도 안 나옴 | broadcaster 실행 여부, 두 터미널의 ROS_DOMAIN_ID, env.sh를 source했는지 |
| LOOKUP_FAILED, 프레임이 없다고 함 | 프레임 이름 오타, 부모/자식 방향 |
| LOOKUP_FAILED, 타임아웃 | 방송 노드 종료 여부, 도메인 불일치 |
| 외삽(extrapolation) 예외 | 조회 시점이 버퍼 범위 안인지, 기준 시각을 너무 일찍 찍지 않았는지 |
| 좌표가 예측과 다름 | 회전·병진 적용 순서, yaw 부호, target/source 방향 |
| 빌드 실패 | 최초 오류 메시지, package.xml, Jazzy 설치 여부 |

시간 안에 해결하지 못하면 시도한 방법과 남은 가설을 기록하고
강사에게 복구 경로를 요청하세요. 실패 기록도 제출물입니다.

### 제출 기록표

| 항목 | 기록 위치 | 완료 표시 |
|---|---|---|
| 환경·Baseline(B01) | Evidence 양식 | |
| 실패 재현 F-01·F-02·F-04(B02) | Evidence E-04 | |
| 가설·예측·설계(B03) | Mission 양식 | |
| 정적 변환 추가와 TODO(B04) | 코드 변경 + Mission 양식 | |
| 점 변환·시점 비교(B05) | Evidence E-01~E-03 | |
| 독립 설명(B06) | 서면 답변 | |
| 회고(B07) | Achievement & Learning Log | |

### 참고 자료와 검증 범위

- ROS 2 Jazzy 공식 문서: https://docs.ros.org/en/jazzy/
  (tf2 튜토리얼과 static_transform_publisher 인자 형식)
- 이 가이드의 명령과 출력 형식은 ROS 2 Jazzy 컨테이너 CI에서
  빌드·실행으로 검증됐습니다. 실제 학생 PC에서의 재현, GUI
  데모(turtle_tf2_py), RViz2 표시는 검증 범위에 포함되지
  않았습니다. 시각과 발견 지연에 따라 출력값의 마지막 자리는
  달라질 수 있습니다.
- 좌표와 속도는 모두 합성값입니다. 실제 로봇의 프레임 설계에는
  제조사 규약과 안전 검토가 별도로 필요합니다.
