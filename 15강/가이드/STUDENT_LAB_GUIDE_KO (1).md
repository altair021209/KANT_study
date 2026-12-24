# CH15 훈련생 실습 가이드 R01
## ROS 2 Jazzy Lifecycle·Composition과 빌드·실행 (colcon·launch)

Ubuntu 24.04, ROS 2 Jazzy, Bash 기준입니다. 한 PC의 터미널 여러 개에서
노드를 나눠 실행합니다. 합성 데이터만 사용하며 물리 로봇, Gazebo,
카메라는 사용하지 않습니다. 강의 장표 S-01~S-40과 워크북 3양식을
함께 사용합니다.

**먼저 기대 결과를 한 줄로 적으세요.** 예를 들어 "준비는 됐지만
동작하지 않는 상태가 있어야 켜는 순서를 설계할 수 있다"입니다.
예측은 AI에게 묻기 전에 워크북에 먼저 기록합니다(Zone A). 실행값은
그 뒤에 대조합니다. 예상값과 실제값을 섞어 쓰지 마세요.

### 학습 목표

- LO-01: Lifecycle 상태·전이와 Inactive 대기의 의미를 설명하고, 주어진
  기동 순서 요구를 전이 순서로 설계한다.
- LO-02: Composition의 이점과 대가를 비교하고, 주어진 노드 묶음을
  합성할지 분리할지 근거와 함께 판정한다.
- LO-03: colcon 의존성 순서 빌드와 source 오버레이를 설명하고,
  "빌드는 됐는데 노드를 못 찾는다"의 원인을 진단 순서로 제시한다.
- LO-04: launch 파일로 노드·파라미터·네임스페이스를 선언하는 구조를
  설계하고, YAML 분리로 재빌드 없이 값을 바꾸는 흐름을 설명한다.
- LO-05: C++ CMakeLists 네 단계와 Python entry_points의 역할을 대조하고,
  빠진 단계가 만드는 증상을 예측한다.

### 내 경로 선택

공통 필수 목표는 세 경로가 같습니다. 수준은 전공 여부가 아니라 사전
진단과 수행 수준으로 정합니다.

| 경로 | 출발 기준 | 주로 다루는 구간 | 수업 후 제시할 증거 |
|---|---|---|---|
| Basic | 노드를 실행해 본 적이 있다 | B01~B03, B05 관찰 | 빌드 순서 로그, source 전후 기록, 상태별 수신 관찰 |
| Standard | 부분 코드를 읽고 수정할 수 있다 | B01~B06 | exercise launch 완성, 네임스페이스·YAML 비교 실험 기록(Evidence) |
| Advanced | 대안과 실패 조건까지 검증하고 싶다 | B01~B07 + 심화 | install 누락 재현, 컴포넌트 합성 관찰, 이름 충돌 회귀 기록 |

### 실습 180분 운영안

| 구간 | 분 | 활동 | 남길 기록 | Zone |
|---|---:|---|---|---|
| B01 | 20 | 환경 확인·빌드·기준 실행(D-01~D-03), source 전후 대조(E-01) | 환경·Baseline 기록, 빌드 순서 로그 | D+B |
| B02 | 25 | 장애 재현: source 누락, entry_points 오타, (심화) install 누락 | 증상과 진단 순서 기록 | B |
| B03 | 25 | 독립 가설·설계: exercise launch 구성, 전이 순서 설계 | Mission 양식 가설·설계도 | A |
| B04 | 45 | AI 협업 구현·디버깅: exercise launch 완성, YAML 값 변경 | 코드 변경·AI 활용 기록 | C |
| B05 | 35 | 비교 실험·검증: 네임스페이스, lifecycle 전이, (심화) 합성 | Evidence 양식 로그·판정 | C/D |
| B06 | 20 | 독립 설명·변형 과제, 미니 퀴즈 확인 | 구술 또는 서면 답변 | A |
| B07 | 10 | 회고 | Achievement & Learning Log | A |

합계 180분, 휴식은 별도입니다. 환경 구축이 길어지면 B05 심화(합성
관찰)를 줄이고 필수 목표를 지킵니다.

## 1. 다운로드부터 빌드까지 (B01, 20분)

1. `CH15_Jazzy_Lab_WS.zip`을 홈 또는 다운로드 폴더에 저장합니다.
   ZIP 안에는 `ch15_ws/` 워크스페이스만 들어 있습니다.
2. Jazzy가 준비된 PC에서 새 터미널을 엽니다. 이전 수업의
   워크스페이스를 불러오지 않습니다.
3. 아래 블록을 통째로 실행합니다. 기존 `~/ch15_ws`가 있으면
   덮어쓰지 않고 멈춥니다.

```bash
set -e
cd ~
test ! -e ch15_ws
unzip -q ~/Downloads/CH15_Jazzy_Lab_WS.zip -d ~
cd ~/ch15_ws
bash tools/check.sh
```

ZIP 위치가 다르면 첫 줄의 경로만 바꾸세요. `tools/check.sh`는 ROS
없이 단위 테스트 6개와 문법 검사를 실행합니다. 마지막 줄이
`CHECK OK`이면 통과입니다. 테스트 기대값은 검증 도구입니다. 예측을
기록한 뒤에 대조하세요.

4. 빌드합니다. 빌드 로그에서 패키지가 끝나는 순서를 관찰하세요.

```bash
source /opt/ros/jazzy/setup.bash
bash tools/build.sh
```

통과 기준: 패키지 3개(ch15_interfaces, ch15_basic, ch15_components)가
모두 빌드되고 `BUILD OK`가 출력됩니다. 어느 패키지가 먼저 끝나고
어느 패키지가 그다음에 시작하는지 로그 줄 순서를 기록하세요(D-01).
순서가 왜 그렇게 정해지는지 package.xml의 depend 선언에서 근거를
찾아 워크북에 적습니다.

5. source 전후를 대조합니다(E-01). **새 터미널**에서 실행하세요.

```bash
source /opt/ros/jazzy/setup.bash
ros2 pkg prefix ch15_basic        # 예상 결과를 먼저 기록한 뒤 실행
source ~/ch15_ws/install/setup.bash
ros2 pkg prefix ch15_basic
ros2 pkg executables ch15_basic
ros2 pkg executables ch15_components
```

통과 기준: source 전후의 성공/실패가 예측과 같은지, 실행 파일 목록에
talker·listener·lifecycle_talker와 컴포넌트 실행 파일 2개가 보이는지
기록합니다. 실패 메시지는 지우지 말고 그대로 남기세요.

6. 기준 실행(D-02·D-03). 터미널 A에서 launch로 일괄 기동합니다.

```bash
cd ~/ch15_ws && source tools/env.sh
export ROS_DOMAIN_ID=15
ros2 launch ch15_basic demo.launch.py
```

같은 PC에 여러 조가 있으면 조별로 도메인 ID를 정해 모든 터미널에
동일하게 설정합니다. 터미널 B에서 파라미터를 조회합니다.

```bash
cd ~/ch15_ws && source tools/env.sh
export ROS_DOMAIN_ID=15
ros2 param get /talker message_prefix
ros2 topic list
```

통과 기준: 터미널 A에 `READY` 줄과 `RECEIVED data=...` 줄이 반복
출력되고, param get 값이 `config/params.yaml`에 적힌 값과 일치합니다.
수신 메시지의 접두사가 YAML 값인지, 코드 기본값인지 구분해 기록하세요.
종료는 터미널 A에서 Ctrl+C입니다. 잔류 프로세스를 남기지 않습니다.

실패하면 확인할 곳: env.sh는 실행이 아니라 `source`로 불러와야
합니다. 도메인 ID가 터미널마다 다르면 서로 보이지 않습니다. 이전
워크스페이스의 install을 불러온 터미널은 새 터미널로 교체하세요.

## 2. 장애 재현 (B02, 25분)

실패를 먼저 만들고 진단 순서를 수집합니다. 각 장애마다 증상, 원인
가설, 확인 명령, 복구 방법을 Evidence 양식에 적습니다.

### F-01 source 누락

새 터미널에서 워크스페이스 소싱 없이 실행합니다.

```bash
source /opt/ros/jazzy/setup.bash
ros2 run ch15_basic talker
```

예상 증상 형식: 패키지를 찾지 못했다는 오류가 출력됩니다. B01의
E-01 기록과 같은 증상인지 대조하고, 진단 순서를 "환경 → 소싱 →
패키지 등록"으로 정리하세요.

### F-02 entry_points 오타

```bash
cd ~/ch15_ws
cp src/ch15_basic/setup.py /tmp/setup.py.bak
# setup.py의 entry_points에서 "talker" 이름을 다른 이름으로 바꾼다
colcon build --symlink-install --packages-select ch15_basic
source install/setup.bash
ros2 pkg executables ch15_basic
ros2 run ch15_basic talker
```

예상 증상 형식: 빌드는 성공하지만 실행 파일 목록에서 이름이 바뀌어
있고, 원래 이름으로는 실행할 수 없습니다. `--packages-select`가 무엇을
하는지 이 과정에서 확인하세요. 복구는 백업 복원 후 같은 명령으로
재빌드입니다.

```bash
cp /tmp/setup.py.bak src/ch15_basic/setup.py
colcon build --symlink-install --packages-select ch15_basic
source install/setup.bash
ros2 pkg executables ch15_basic
```

### F-03 install(TARGETS) 누락 (심화, Advanced)

`src/ch15_components/CMakeLists.txt`에서 `install(TARGETS ...)` 블록을
주석 처리하고 재빌드한 뒤 실행 파일 등록 여부를 확인합니다. 빌드
성공과 실행 등록이 별개라는 점을 증상으로 기록하고, 반드시 원래대로
되돌려 재빌드하세요. 시간이 부족하면 NOT_RUN으로 남깁니다.

통과 기준: F-01·F-02의 증상과 복구가 기록돼 있고, 워크스페이스가
원래 상태로 돌아와 있습니다.

## 3. 독립 가설·설계 (B03, 25분, Zone A)

AI에게 묻기 전에 Mission 양식에 먼저 적습니다.

1. `src/ch15_basic/launch/exercise.launch.py`는 TODO 스텁입니다.
   요구사항은 파일 맨 위 설명에 있습니다. 노드 배치 표를 설계하세요.
   각 행에 패키지, 실행 파일, 노드 이름, 네임스페이스, 파라미터
   출처(YAML 또는 dict), remap 여부를 적습니다.
2. 완성 후 `ros2 topic list`에 나타날 절대 토픽 이름을 예측하세요.
   listener가 어느 토픽의 메시지만 받는지도 예측합니다.
3. lifecycle 노드의 기동 순서 요구(준비 → 대기 → 동작 → 정지 →
   정리)를 전이 이름의 순서로 설계하고, 각 전이 뒤에 확인할 명령을
   적으세요. configure만 한 상태에서 수신이 일어나는지 예측합니다.
4. 센서 2대와 제어 노드 1개를 합성할지 분리할지 판정하고 근거를
   적으세요. 성능 수치는 주장하지 않습니다.

통과 기준: 설계 표와 예측이 실행 전에 기록돼 있습니다. 예측이 틀려도
지우지 마세요. 대조가 학습 증거입니다.

## 4. AI 협업 구현·디버깅 (B04, 45분, Zone C)

1. B03 설계대로 `exercise.launch.py`를 완성합니다. demo.launch.py와
   multi.launch.py가 이미 보여 주는 패턴(Node 선언, 네임스페이스,
   YAML 경로, remappings)을 재사용하세요.
   - 힌트 H1: YAML 경로는 상대 경로로 적지 않습니다. demo.launch.py가
     패키지 공유 폴더를 찾는 방식을 보세요.
   - 힌트 H2: listener의 구독 토픽 이름은 remappings로 절대 이름에
     연결합니다.
   - 힌트 H3: 노드 이름은 네임스페이스 안에서 같아도 됩니다. 절대
     이름이 달라지는지 topic list로 확인하세요.
2. AI 제안은 채택·기각 이유와 함께 Mission 양식에 기록합니다.
   완성 코드를 통째로 받아 붙여넣기 전에 B03 설계와 대조하세요.
3. 빌드 없이 launch만 다시 실행해 확인합니다. launch 파일은
   symlink-install로 연결돼 있어 수정이 바로 반영됩니다. 반영되지
   않으면 재빌드하고 그 사실을 기록하세요.

```bash
cd ~/ch15_ws && source tools/env.sh
export ROS_DOMAIN_ID=15
ros2 launch ch15_basic exercise.launch.py
```

다른 터미널에서 `ros2 topic list`로 B03 예측과 대조합니다.

4. YAML 분리 확인(REQ-28): `src/ch15_basic/config/params.yaml`의
   message_prefix 값을 다른 값으로 바꾸고, 재빌드 없이 demo launch를
   다시 실행해 수신 메시지가 바뀌는지 확인합니다. 확인 후 원래 값으로
   되돌립니다.

통과 기준: exercise launch가 실행되고, topic list가 예측과 같거나
차이가 설명돼 있으며, YAML 값 변경이 재빌드 없이 반영됨을 기록했습니다.

실패하면 확인할 곳: launch 파일 문법 오류는 traceback의 마지막 줄부터
읽습니다. YAML 경로는 설치된 공유 폴더 기준으로 찾습니다. 노드 이름
충돌 경고가 나오면 네임스페이스 지정을 확인하세요.

## 5. 비교 실험·검증 (B05, 35분)

실험마다 Evidence 양식 한 장을 씁니다. 예상값과 실제값을 분리하고,
실행하지 않은 항목은 NOT_RUN으로 남깁니다.

### E-02 네임스페이스 유무

```bash
cd ~/ch15_ws && source tools/env.sh
export ROS_DOMAIN_ID=15
ros2 launch ch15_basic multi.launch.py
```

다른 터미널에서 `ros2 topic list`를 실행해 절대 토픽 이름을 기록하고,
네임스페이스 없이 실행했을 때(B01)와 비교합니다. 같은 노드 이름이
두 번 쓰였는데도 충돌하지 않는 이유를 적으세요. 종료는 Ctrl+C입니다.

### E-03 configure만 vs activate (D-05)

터미널 A에서 lifecycle 노드를, 터미널 B에서 수신 전용 listener를
실행합니다.

```bash
# 터미널 A
cd ~/ch15_ws && source tools/env.sh
export ROS_DOMAIN_ID=15
ros2 run ch15_basic lifecycle_talker
# 터미널 B
cd ~/ch15_ws && source tools/env.sh
export ROS_DOMAIN_ID=15
ros2 run ch15_basic listener --ros-args -p topic:=lifecycle_chatter
```

터미널 C에서 전이를 명령합니다. 각 단계마다 일정 시간(예: 5초) 관찰해
터미널 B의 수신 건수를 셉니다. 건수는 관찰 창 길이에 따라 달라지므로
판정은 "수신 없음 / 수신 있음"의 대비로 합니다.

```bash
cd ~/ch15_ws && source tools/env.sh
export ROS_DOMAIN_ID=15
ros2 lifecycle get /lifecycle_talker
ros2 lifecycle set /lifecycle_talker activate   # F-04: 먼저 시도해 본다
ros2 lifecycle get /lifecycle_talker
ros2 lifecycle set /lifecycle_talker configure
ros2 lifecycle get /lifecycle_talker            # 관찰 창 1: 수신 건수 기록
ros2 lifecycle set /lifecycle_talker activate
ros2 lifecycle get /lifecycle_talker            # 관찰 창 2: 수신 건수 기록
ros2 lifecycle set /lifecycle_talker deactivate # 관찰 창 3: 수신 건수 기록
ros2 lifecycle set /lifecycle_talker cleanup
ros2 lifecycle get /lifecycle_talker
ros2 lifecycle set /lifecycle_talker shutdown
ros2 lifecycle get /lifecycle_talker
```

통과 기준: 단계별 상태 조회 결과와 수신 유무가 B03 예측과 대조돼
있고, 잘못된 전이(F-04) 시도의 결과와 상태 유지 여부가 기록돼
있습니다. 종료는 터미널 A·B에서 Ctrl+C입니다.

### E-05 컴포넌트 합성 관찰 (심화, Advanced)

```bash
cd ~/ch15_ws && source tools/env.sh
export ROS_DOMAIN_ID=15
ros2 run rclcpp_components component_container
```

다른 터미널에서 컴포넌트 두 개를 한 컨테이너에 올립니다.

```bash
cd ~/ch15_ws && source tools/env.sh
export ROS_DOMAIN_ID=15
ros2 component load /ComponentManager ch15_components ch15_components::ListenerComponent
ros2 component load /ComponentManager ch15_components ch15_components::TalkerComponent
ros2 component list
```

통과 기준: component list에 두 컴포넌트가 한 컨테이너 아래 보이고,
컨테이너 터미널에 수신 줄이 출력됩니다. 독립 프로세스 실행(B01)과
프로세스 수가 어떻게 다른지 기록하세요. 성능 수치는 측정하지 않았으므로
주장하지 않습니다. 시간이 부족하면 NOT_RUN으로 남깁니다.

## 6. 독립 설명·변형 과제 (B06, 20분, Zone A)

AI 도움 없이 답합니다.

1. 센서 3대·로봇 2대 구성으로 launch를 확장하는 설계를 표로
   제시하세요. 네임스페이스, YAML 분리 단위, 기동 순서와 전이 순서를
   포함합니다.
2. 그 구성에서 합성으로 바꿀 묶음과 분리로 둘 묶음을 판정하고 근거를
   적으세요. 합성으로 바꾸면 달라지는 칸을 지목합니다.
3. "빌드는 됐는데 노드를 못 찾는다"는 신고를 받으면 어떤 순서로
   진단하겠습니까? B02 기록을 근거로 제시하세요.
4. 미니 퀴즈 다섯 문항의 답안을 제출물과 함께 냅니다. 확신이 없는
   문항은 표시해 두세요.

## 7. 회고 (B07, 10분, Zone A)

Achievement & Learning Log를 작성합니다. AI 도움 없이 설명할 수 있는
원리, 직접 내린 설계 결정, 아직 독립적으로 수행하지 못하는 작업을
구분해 적으세요.

## 제출 기록표

| 항목 | 제출물 | 확인 방법 |
|---|---|---|
| B01 | 빌드 순서 로그, source 전후 기록, param get 결과 | 제출 양식 |
| B02 | F-01·F-02 증상·진단·복구 기록 | Evidence 양식 |
| B03 | Mission 양식 가설·설계 표·예측 | 워크북 |
| B04 | exercise launch 변경, AI 채택·기각 기록, YAML 변경 확인 | 코드와 Mission 양식 |
| B05 | E-02·E-03(심화 E-05) 예상/실제·판정 | Evidence 양식 |
| B06 | 변형 설계, 진단 순서, 퀴즈 답안 | 서면 답변 |
| B07 | Achievement & Learning Log | 워크북 |

평가 루브릭(100점): 문제 정의 15, 기술 이해 20, 시스템 설계 15,
AI 협업 10, 구현 10, 검증 20, 응용·회고 10. 실행 성공과 학습 성취는
따로 판정합니다. FAIL/HOLD/NOT_RUN 기록도 지우지 않고 제출하세요.

## 참고 자료와 검증 범위

- ROS 2 Jazzy 공식 문서: Lifecycle, Composition, colcon, launch,
  파라미터와 네임스페이스 항목.
- 이 가이드의 명령과 출력 형식은 ROS 2 Jazzy 컨테이너 CI에서
  빌드·실행이 확인된 워크스페이스를 기준으로 합니다. 실제 학생 PC
  재현과 초심자 수행 시간 측정은 아직 수행하지 않았습니다(NOT_RUN).
- 수신 건수는 관찰 창과 발행 주기에 따라 달라집니다. 판정은 건수
  자체가 아니라 단계별 대비로 합니다.
- 모든 데이터는 합성값입니다. 실제 로봇과 연결되지 않습니다.
