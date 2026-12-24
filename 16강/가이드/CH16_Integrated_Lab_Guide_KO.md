# CH16 통합 실습 가이드 — 단위 테스트에서 Gazebo 물리 검증까지

**R03 | 초심자·강사용 공통 | 목표 환경 Ubuntu 24.04 / ROS 2 Jazzy / Python 3.12 / C++17**

CH16 LAB 01~08을 정지거리 계산이라는 하나의 시나리오로 연결했습니다. R02의 단위·CI·ROS 검증과 Gazebo R01의 물리 검증을 통합했습니다. 강의 예제의 코드를 실행 가능한 독립 패키지로 재구성한 자료입니다. 표의 예상 결과는 학습 목표이지 CI 또는 ROS 2 실측 결과가 아닙니다. 실제 통합 검수는 `evidence/INTEGRATED_QA_REPORT_KO.md`, 이전 CI는 `evidence/CI_QA_REPORT_KO.md`, 이전 물리 검수는 `gazebo/evidence/QA_REPORT_KO.md`를 확인하세요.

## 1. 수업 목표와 진행 순서

| LAB | 시간(권장) | 실습 | 핵심 관찰 |
|---|---:|---|---|
| 01 | 20분 | Python 기본 pytest | 3개 테스트와 구현의 분리 |
| 02 | 20분 | 경계값·불변식 확장 | 총 16개 검사로 강화 |
| 03 | 15분 | Mutation Testing | 약한 테스트는 결함을 놓침 |
| 04 | 25분 | C++ gtest + CMake/CTest | 동일 계약을 다른 언어에서 검사 |
| 05 | 20분 | GitHub Actions | PR의 회귀 감지와 병합 보호 |
| 06 | 40분 | ROS 2 launch_testing | 토픽 연결과 데이터 처리 확인 |
| 07 | 10분 | rosbag 재생 | 기록 입력과 새 결과 비교 |
| 08 | 30분 | Gazebo Harmonic 물리 검증 | 물리 적분, 정지 유지, 모델 한계 |

총 180분(3시간). 사전 설치를 권장합니다. 신규 설치나 GitHub 인증이 지연되면 LAB 05/08은 별도 시간에 완성하세요.

```text
      / 실제 로봇 시험 \       실제 장치 및 안전 확인 (본 실습 제외)
     / Gazebo 물리 검증 \     LAB 08 · 이상화 강체
    / ROS 2 통합·bag 검증 \   LAB 06~07
   / Python·C++ 단위 검사  \  LAB 01~04
  ---------------------------------
       GitHub Actions (LAB 05): 위 계층의 자동 실행
```

### 물리 모델과 명시적 계약

일정한 감속도 크기 a를 가정한 모델입니다.

```text
v_final² = v_initial² - 2*a*d
0 = v² - 2*a*d  →  d = v²/(2*a)
```

- v는 음수가 아닌 속력(m/s), a는 양수인 감속도 크기(m/s²), 반환값은 제동거리(m).
- 기본 a=1.5. v=1이면 약 0.333333m, v=2이면 약 1.333333m.
- 입력 NaN/Inf 또는 v<0, a<=0는 예외로 거부합니다.
- **이 함수는 정지 제어기가 아닙니다.** 반응 지연, 경사, 마찰, 가속도 응답, 센서 오차, watchdog, actuator fault 등을 포함하지 않습니다. 극단적 유한 부동소수점 입력의 오버플로·언더플로 및 운용 최대속도 정책도 범위 밖입니다. 실기 안전거리·정지 인증에 쓰지 마세요. 모든 실습은 합성 데이터와 격리된 ROS 도메인에서 합니다.

## 2. 처음 다운로드부터 설치까지

1. ZIP 파일 `CH16_Integrated_Lab_R03.zip`을 다운로드합니다.
2. Ubuntu 파일 관리자에서 압축을 풀거나 터미널에서 아래 명령을 실행합니다. 브라우저가 다른 폴더에 저장했다면 경로를 조정합니다.

```bash
sudo apt update
sudo apt install -y unzip
cd ~/Downloads
unzip CH16_Integrated_Lab_R03.zip -d ~/ch16_labs
cd ~/ch16_labs/CH16_Integrated_Lab_R03
pwd
ls -a
```

같은 위치에 이전 버전이 있다면 별도 새 디렉터리를 사용하세요. WSL2 Ubuntu도 가능하나 DDS 네트워크 환경이 다를 수 있습니다. 먼저 외부 로봇을 연결하지 않습니다.

```bash
cat /etc/os-release
bash scripts/install_ubuntu24.sh
python3 -m pytest --version
g++ --version
cmake --version
```

설치 스크립트는 Ubuntu 24.04 여부를 확인한 후 apt로 Python pytest, C++ 컴파일러, CMake, gtest, git, unzip을 설치합니다. 시스템 Python에 pip 설치를 강제하지 않습니다. sudo 비밀번호 요청은 Ubuntu 계정 비밀번호입니다. 인터넷이 필요합니다. ROS 2는 LAB 06 때 별도 설치합니다.

### 파일 구조

```text
CH16_Integrated_Lab_R03/
├── README.md
├── robot_utils/safety.py              # Python 순수 함수
├── tests/test_safety.py               # 기본 3 + 확장 13
├── cpp/
│   ├── include/robot_utils/safety.hpp
│   ├── tests/test_safety.cpp          # gtest
│   ├── tests/smoke_safety.cpp         # 보조 검수 전용
│   └── CMakeLists.txt
├── .github/workflows/ci.yml
├── ros_ws/src/ch16_safety/
│   ├── package.xml, CMakeLists.txt
│   ├── ch16_safety/safety.py
│   ├── scripts/safety_node
│   └── test/test_safety_launch.py
├── gazebo/                           # LAB08 물리·ROS 예측 검증
├── scripts/                          # 설치·실행·오류 주입·전체 로컬 검수
├── docs/                             # 본 가이드
└── evidence/                         # 제작 시 실제 검수 기록
```

모든 기본 명령은 패키지 최상위에서 실행합니다. `runs/`, `cpp/build/`, `ros_ws/build/` 등은 생성 결과물이며 Git에 추가하지 않습니다.

## LAB 01 — Python pytest 기본

**의도:** ROS 없이 순수 로직을 독립적으로 검사합니다.

```bash
cat robot_utils/safety.py
sed -n '1,18p' tests/test_safety.py
python3 -m pytest tests/test_safety.py -k test_stop_distance -v
# 또는 XML 보고서까지 생성
bash scripts/run_unit.sh basic
```

핵심 코드:
```python
def compute_stop_distance(v, decel=1.5):
    # 실제 파일은 유한성 및 범위 검사도 수행합니다.
    return v * v / (2.0 * decel)
```
```python
def test_stop_distance_zero_speed():
    assert compute_stop_distance(0.0) == 0.0

def test_stop_distance_increases_with_speed():
    assert compute_stop_distance(2.0) > compute_stop_distance(1.0)

def test_stop_distance_formula():
    assert compute_stop_distance(1.0) == pytest.approx(1.0 / 3.0, abs=1e-6)
```

pytest는 test_ 접두사 함수를 자동 수집합니다. assert가 거짓이면 실패입니다. `pytest.approx`는 부동소수점 비교 허용오차를 지정합니다. 예상 결과: 3 passed, 13 deselected. XML: runs/pytest_basic.xml.

**질문:** v=0과 v=1에서 v²와 v가 같은 값을 갖는다는 점이 어떤 결함을 숨길까요? LAB 03에서 확인합니다. 테스트 성공은 검증한 계약의 일부가 만족되었음을 뜻합니다.

## LAB 02 — 경계값, 예외, 불변식

```bash
cat tests/test_safety.py
python3 -m pytest tests/ -v
bash scripts/run_unit.sh python
```

```python
@pytest.mark.parametrize("v,decel,expected", [
    (0.0, 1.5, 0.0), (1.0, 1.5, 1.0 / 3.0),
    (2.0, 2.0, 1.0), (4.0, 2.0, 4.0),
])
def test_formula_cases(v, decel, expected):
    assert compute_stop_distance(v, decel) == pytest.approx(expected)

def test_speed_doubled():
    assert compute_stop_distance(2.0) == pytest.approx(
        4.0 * compute_stop_distance(1.0))
```

구성: 기본 3개 + 수식 사례 4개 + 잘못된 입력 7개 + 물리 불변식 2개 = 총 16개. 예상: 16 passed. `pytest.raises(ValueError)`는 예외가 정상적으로 발생하는 것이 합격인 검사입니다.

| 관찰할 입력 | 기대 |
|---|---|
| v=0 | d=0 |
| v=-1 | ValueError |
| a=0, a=-1 | ValueError |
| NaN, Inf | ValueError |
| v 2배 | d 4배 |
| a 2배 | d 절반 |

운용 최대속도 경계는 시스템별 정책입니다. 확장 과제: 교육용 가상 최대속도를 명시한 후 함수 계약·테스트를 추가하세요(실제 로봇 한계값으로 해석 금지).

## LAB 03 — Mutation Testing: 테스트의 테스트

**예측 먼저:** 제곱을 제거하면 기본 테스트가 실패할까요?

```python
# 정상
return v * v / (2.0 * decel)
# 변이 (의도적인 결함)
return v / (2.0 * decel)
```

안전한 자동 실험(임시 복사본만 수정, 원본 보존):
```bash
python3 scripts/run_mutation.py python
ls runs/mutation_python
```

| 단계 | 예상 | 해석 |
|---|---|---|
| 정상 전체 | 16 PASS | 기준선 |
| 변이 기본 | 3 PASS | 결함 생존; 약한 테스트의 사각지대 |
| 변이 전체 | 13 PASS / 3 FAIL | v=2,4 수식 및 속력 2배 검사에서 변이 검출 |
| 복구 전체 | 16 PASS | 정상 코드 복원 확인 |

스크립트는 pytest 종료 코드와 JUnit XML의 정확한 실패 이름을 검사합니다. 단순 실행 오류를 결함 발견으로 착각하지 않도록 설계했습니다. 변이 대상 스크립트 자체가 최종 PASS라면 의도한 FAIL과 복구가 모두 일치했다는 의미입니다.

수동 실험을 원할 경우 원본을 직접 고치지 마세요.
```bash
work=$(mktemp -d)
cp -r robot_utils tests "$work/"
cd "$work"
sed -i 's/v \* v \/ (2.0 \* decel)/v \/ (2.0 * decel)/' robot_utils/safety.py
python3 -m pytest tests/test_safety.py -k test_stop_distance -v
python3 -m pytest tests/ -v
# 패키지 최상위로 복귀 (실제 압축 경로에 맞춤)
cd ~/ch16_labs/CH16_Integrated_Lab_R03
```

Mutation score는 이 예의 해당 비동치 변이 하나에 대해서만 기본 0/1, 전체 1/1로 해석합니다. 전체 결함에 대한 탐지 확률이나 안전 등급이 아닙니다.

## LAB 04 — C++ gtest, CMake, CTest

```bash
cat cpp/include/robot_utils/safety.hpp
cat cpp/tests/test_safety.cpp
cat cpp/CMakeLists.txt
cmake -S cpp -B cpp/build
cmake --build cpp/build -j2
./cpp/build/test_safety
ctest --test-dir cpp/build --output-on-failure
# XML 생성까지:
bash scripts/run_unit.sh cpp
python3 scripts/run_mutation.py cpp
```

```cpp
TEST(SafetyTest, ZeroSpeed) {
    EXPECT_DOUBLE_EQ(computeStopDistance(0.0), 0.0);
}
TEST(SafetyTest, Formula) {
    EXPECT_NEAR(computeStopDistance(2.0, 2.0), 1.0, 1e-6);
}
```

```cmake
find_package(GTest REQUIRED)
add_executable(test_safety tests/test_safety.cpp)
target_include_directories(test_safety PRIVATE include)
target_link_libraries(test_safety PRIVATE GTest::gtest_main)
include(GoogleTest)
gtest_discover_tests(test_safety)
```

- CMake: 빌드 규칙 구성, gTest 찾기, include와 링크 설정.
- gtest_main이 테스트 실행용 main을 제공합니다.
- 빌드: 소스→실행 파일. CTest: 빌드된 테스트 실행 및 합격/실패 집계.
- EXPECT는 검사 실패 후에도 같은 테스트의 다음 문장 실행을 허용하고, ASSERT는 해당 테스트 함수의 진행을 중단합니다.

예상: 정상 8개 PASS → 변이 6 PASS / 2 FAIL(Formula, SpeedDoubled) → 복구 8 PASS. `runs/ctest.xml` 및 `runs/mutation_cpp/`에 결과가 저장됩니다. 단위 테스트 계약은 Python과 동일한 모델을 공유하지만 별도 언어 구현이므로 한쪽 성공이 다른 쪽 성공을 보장하지 않습니다.

## LAB 05 — GitHub Actions와 PR 정책

선행: GitHub 계정, 인터넷, 저장소 생성 권한. 온라인 실습이며 본 패키지는 원격 저장소를 자동 생성하지 않습니다.

1. GitHub 웹에서 본인 소유의 빈 저장소(예: ch16-safety-lab)를 생성합니다. README 자동 생성은 끕니다. 공개/비공개는 교육 정책에 맞게 선택하세요.
2. 패키지 최상위에서 Git을 초기화합니다.

```bash
git init -b main
git add .
git status
git commit -m "CH16 safety baseline"
git remote add origin https://github.com/본인계정/ch16-safety-lab.git
git push -u origin main
```

Git 사용자 이름/email 설정이 없다면 본인 정보로 `git config user.name "이름"`, `git config user.email "이메일"`을 실행 후 재시도합니다. 인증은 GitHub에서 허용하는 토큰/credential manager/SSH 방식을 사용하고 비밀값을 코드에 저장하지 마세요. 원격 URL의 본인계정은 실제 계정으로 바꿉니다.

3. Actions 탭에서 Safety CI 실행과 python, cpp, ros 세 job을 확인합니다. Python/C++는 Ubuntu 24.04 runner, 통합은 Jazzy ros-base 컨테이너입니다.
4. 새 브랜치에서 제곱 제거를 실험합니다.

```bash
git switch -c lab05-break-formula
sed -i 's/v \* v \/ (2.0 \* decel)/v \/ (2.0 * decel)/' robot_utils/safety.py
git add robot_utils/safety.py
git commit -m "Inject educational regression"
git push -u origin lab05-break-formula
```

5. 브라우저에서 Compare & pull request → base main → Create pull request. 예상: Python 및 ROS 통합 job 실패, C++ job은 코드가 변경되지 않아 통과. PR은 병합하지 않습니다.
6. 브랜치를 복구하고 동일 PR에서 성공으로 전환되는지 확인합니다.

```bash
git restore --source=main -- robot_utils/safety.py
git add robot_utils/safety.py
git commit -m "Restore quadratic formula"
git push
```

7. 저장소 Settings → Rules → Rulesets(또는 Branches 보호 규칙)에서 main 대상 PR 필수, status checks 필수(세 job 이름 선택)를 구성합니다. 실제 사용 가능 여부는 저장소 가시성·플랜·권한에 따라 달라집니다. 예외 권한이나 우회 허용 여부도 확인합니다.

**해석:** CI 실패만으로 병합이 무조건 차단되는 것은 아닙니다. 필수 검사 정책을 설정해야 합니다. Actions 요약뿐 아니라 Artifacts XML, 실패 assertion과 커밋 SHA를 함께 확인하세요. 컨테이너 이미지 태그와 액션 major 태그는 고정 SHA가 아니어서 장기 재현성에는 추가 버전 고정이 필요합니다.

## LAB 06 — ROS 2 Jazzy launch_testing

**의도:** 실제 DDS endpoint 발견, 토픽 이름/타입, callback, 숫자 결과를 한 번에 검사합니다.

### 설치 및 빌드

ROS 2가 없다면 공식 Ubuntu 설치 안내의 apt 저장소 설정 절차를 먼저 완료하세요.
https://docs.ros.org/en/jazzy/Installation/Ubuntu-Install-Debs.html

```bash
bash scripts/install_ubuntu24.sh --ros
source /opt/ros/jazzy/setup.bash
ros2 pkg list | grep -E 'launch_testing|rclpy'
bash scripts/run_ros.sh build
```

구성 파일 역할:
- package.xml: ament, rclpy, std_msgs, 테스트 의존성 선언.
- CMakeLists.txt: Python 모듈과 노드 실행 파일 설치, BUILD_TESTING 때 `add_launch_test(... TIMEOUT 45)` 등록.
- ROS 패키지의 safety.py는 순수 Python 함수와 동기화하며 `sync_ros_logic.sh`가 빌드 직전 복사·비교합니다.

### 수동 관찰

터미널 1~3 각각 패키지 최상위로 이동 후 `source scripts/ros_env.sh` 실행. 모든 터미널은 같은 ROS_DOMAIN_ID=76 기본값을 사용합니다. 다른 프로세스와 격리된 실습 환경에서만 진행하세요.

터미널 1:
```bash
ros2 run ch16_safety safety_node --ros-args -r __ns:=/ch16_lab
```

터미널 2:
```bash
ros2 topic echo /ch16_lab/stop_distance
```

터미널 3:
```bash
ros2 topic info /ch16_lab/speed -v
ros2 topic pub --once /ch16_lab/speed std_msgs/msg/Float64 "{data: 2.0}"
```

터미널 2 예상 출력: data: 1.3333333333333333. 먼저 echo가 준비되었는지 확인합니다. 세 터미널을 Ctrl+C로 종료(한 번 발행 명령은 자동 종료)합니다.

```text
Probe publisher  -- speed(Float64) --> SafetyNode callback
                                            │
                                            ▼
Probe subscriber <-- stop_distance -- compute_stop_distance()
```

### 자동 테스트 및 장애 재현

```bash
bash scripts/run_ros.sh normal
bash scripts/run_ros.sh fault
bash scripts/run_ros.sh normal
```

테스트 파일의 generate_test_description()은 SafetyNode를 별도 프로세스로 실행하고 ReadyToTest() 신호를 보냅니다. ReadyToTest()는 DDS discovery 완료가 아니므로 rclpy의 get_subscription_count(), get_publisher_count()를 polling합니다. 이후 두 속력(2, 1)을 순차적으로 발행하고 5초 이내에 기대 값 수신 여부를 확인합니다. 각 시험은 UUID namespace를 생성합니다.

장애 실행은 출력 토픽만 `wrong_stop_distance`로 remap합니다. 예상: input 연결 확인 이후 `OUTPUT_ENDPOINT_MISSING`으로 통합 테스트 실패. 스크립트는 정확한 실패 마커까지 확인한 경우에만 장애 검출 실험 성공으로 표시합니다. 종료 코드 및 XML이 맞아야 합니다. 정상 복구는 remap을 없앤 상태로 재실행합니다.

```bash
ls -dt runs/ros_*/
# 최근 결과 폴더의 colcon.log, test-result.log, results/를 확인
```

| 결과 | 원인 확인 |
|---|---|
| INPUT_ENDPOINT_MISSING | namespace, 이름·타입, ROS 도메인, discovery/QoS |
| OUTPUT_ENDPOINT_MISSING | 출력 remap, 발행자 생성 여부 |
| OUTPUT_MESSAGE_MISSING | callback, 발행 조건, 실행 지연 |
| 숫자 assertion 실패 | 알고리즘/단위/파라미터 |

이 시험은 실기 센서, 구동기, 안전 정지, 타임아웃/watchdog이나 물리적 충돌을 검사하지 않습니다.

## LAB 07 — rosbag 재생

### A. 합성 토픽 기록·재생 (ROS 2 환경에서 실행)

각 터미널을 패키지 최상위로 이동 후 `source scripts/ros_env.sh` 하세요.

1. 터미널 A: LAB 06과 동일 노드를 실행합니다.
```bash
ros2 run ch16_safety safety_node --ros-args -r __ns:=/ch16_lab
```
2. 터미널 B: 기록합니다. 새 저장 경로를 사용합니다.
```bash
ros2 bag record -o ch16_safety_bag /ch16_lab/speed /ch16_lab/stop_distance
```
3. 터미널 C: recorder가 두 토픽을 구독하는지 확인 후 합성 입력을 발행합니다.
```bash
ros2 topic info /ch16_lab/speed -v
ros2 topic pub -r 2 /ch16_lab/speed std_msgs/msg/Float64 "{data: 2.0}"
```
4. 잠시 발행 후 C에서 Ctrl+C, B에서 Ctrl+C로 기록을 닫습니다. 터미널 C에서:
```bash
ros2 bag info ch16_safety_bag
```
두 토픽이 기록되었고 메시지 수가 각각 0보다 큰지 확인합니다. 데이터 수는 시작/종료 타이밍에 따라 달라집니다.
5. A 노드는 계속 실행. 터미널 B에서는 echo를 실행합니다.
```bash
ros2 topic echo /ch16_lab/stop_distance
```
6. 터미널 C에서 **입력 토픽만** 재생합니다.
```bash
ros2 bag play ch16_safety_bag --topics /ch16_lab/speed
```
예상: 현재 SafetyNode의 새로운 계산 출력 약 1.333333m. 기록된 출력까지 동시에 재생하면 이전 값과 현재 출력이 섞여 잘못된 검증이 될 수 있습니다. 완료 후 모든 프로세스를 종료합니다.

수동 관찰 자체는 자동 PASS가 아닙니다. R02에는 실제 ROS 2 rosbag CLI 기록·재생 자동 검수도 포함했습니다. LAB 06 빌드 후 새 터미널에서 다음을 실행하세요. 기존 runs/bag_qa/가 있으면 별도 보존 후 새 실습 디렉터리에서 실행하세요.

```bash
source scripts/ros_env.sh
python3 scripts/verify_bag.py
```

자동 검수는 입력 3개와 출력 3개를 기록하고 입력만 재생하여 새 출력 3개를 비교합니다. 자동화 심화 설계: 입력 bag의 메시지 ID 또는 타임스탬프를 기준으로 현재 출력과 기준 출력 매칭, 허용오차 및 누락 검증, 결과 XML 생성.

## LAB 08 — Gazebo Harmonic 물리 검증 (30분)

**실습 의도:** LAB01~04가 검증한 공식의 가정을 실제 Gazebo 물리 엔진에서 확인하고, 지연·감속 성능 저하·장애물의 영향을 구분합니다. 바퀴 달린 로봇이 아닌 10kg 이상화 강체입니다. ROS 2 SafetyNode는 거리 추정기일 뿐 실제 정지 명령을 내리지 않습니다.

### 08-1. 환경 확인·설치 (5분)

Ubuntu 24.04 + ROS 2 Jazzy + Gazebo Harmonic이 대상입니다. 이미 설치된 환경에서 다음을 실행합니다.

```bash
gz sim --versions
/usr/bin/python3 -c 'import gz.sim8, gz.math7'
test -f /opt/ros/jazzy/setup.bash && echo "Jazzy setup found"
```

Gazebo 미설치라면 공식 Harmonic 설치 안내(https://gazebosim.org/docs/harmonic/install_ubuntu/)에 따라 패키지 저장소를 먼저 설정하세요. 그 후 패키지 제공 여부 확인과 설치:

```bash
apt-cache policy gz-harmonic python3-gz-sim8 python3-gz-math7
sudo apt install gz-harmonic python3-gz-sim8 python3-gz-math7
/usr/bin/python3 -c 'import gz.sim8, gz.math7'
```

이 설치 명령은 이미 설치된 원격 환경에서 실행하지 않았습니다. 설치 후보가 없으면 저장소 및 버전을 확인하고 강제 설치하지 마세요. 시스템 Python 3을 사용하고 기존 실로봇과 연결하지 않습니다.

### 08-2. 예측 실험 (5분)

```text
구동력 +20N → 10kg 강체 가속 → 목표 속력 도달
                       ↓
                정지 요청 시점
                       ↓
제동력 15N (약화: 7.5N) → 저속 감쇠 → 정지 유지
                       ↓
      위치·속력·벽 간격을 Gazebo에서 매 1ms 측정
```

`d = v²/(2a)`, `d_total = v*t_delay+v²/(2a)`로 먼저 예측하세요.

| 시나리오 | 입력 속력 m/s | 감속도 m/s² | 반응 지연 s | 기대 자유 제동거리 m |
|---|---:|---:|---:|---:|
| v05 | 0.5 | 1.5 | 0 | 0.083333 |
| v10 | 1 | 1.5 | 0 | 0.333333 |
| v20 | 2 | 1.5 | 0 | 1.333333 |
| v30 | 3 | 1.5 | 0 | 3.000000 |
| delay250ms | 2 | 1.5 | 0.25 | 1.833333 |
| weak_brake | 2 | 0.75 | 0 | 2.666667 |
| close_wall | 2 | 1.5 | 0 | 자유 제동 1.333333, 벽이 더 가까움 |

### 08-3. 실제 물리 엔진 실행 (10분)

패키지 최상위에서 실행합니다.

```bash
bash scripts/run_lab08.sh
ls -dt runs/gazebo_*/
```

결과 경로가 표시됩니다. 7개 물리 시험 후 ROS2 사후 재전송이 이어집니다. 새 결과 디렉터리만 사용하며 Gazebo 별도 partition 및 localhost, ROS domain 86 및 고유 namespace로 격리합니다. 기존 `gazebo/evidence/`는 실측 기준 자료로 쓰고 덮어쓰지 않습니다.

개별 시험만 재현할 때:

```bash
cd gazebo
export GZ_PARTITION="ch16_solo_$$"
export GZ_IP=127.0.0.1
/usr/bin/python3 physics_test.py v20 --out "runs/single_$(date +%s)"
cd ..
```

코드 읽기: `gazebo/physics_test.py`의 `CASES`, `sdf()`, `run_case()`, `pre()`, `post()`를 확인하세요. pre-update에서 힘을 적용하고, post-update에서 위치·속도와 간격을 읽어 실제 물리 결과를 수집합니다. 저속 구간은 20ms 시정수 감쇠 제어를 적용합니다. 위치·속력을 직접 지정하지 않습니다. 중심 위치와 상자 전면을 기준으로 벽과의 기하학적 간격을 계산합니다.

### 08-4. 결과 해석 (10분)

`gazebo/evidence/`에 보존된 이전 실제 실행 예:

| 케이스 | 조건 보정 예측 m | 실제 Gazebo m | 해석 |
|---|---:|---:|---|
| v05 | 0.083333 | 0.083351 | 정상 |
| v10 | 0.333333 | 0.333100 | 정상 |
| v20 | 1.333333 | 1.332601 | 정상 |
| v30 | 3.000000 | 2.998768 | 정상 |
| delay250ms | 1.833333 | 1.832601 | 지연 추가 거리 약 0.5m |
| weak_brake | 2.666667 | 2.665792 | 감속 절반: 거리 약 2배 |
| close_wall | 자유 제동 1.333333 | 0.600439 | 벽 근접 양성 대조, 안전 간격 실패 |

판정 계약:
- 정상/지연/감속 저하: 보정 모델 오차 2cm 이하, 최소 벽 간격 2cm 초과.
- 정지 유지 진입 속력 0.001m/s 이하, 유지 250스텝 이상, 유지 전 구간 속력 최대 0.005m/s 이하 및 위치 편차 최대 5mm 이하.
- close_wall은 접촉 근접 지표(간격 2mm 이하) 및 운동 방해와 정지 유지 확인이 시험 PASS입니다. 실제 안전 정지 PASS가 아니며 접촉 센서 이벤트는 미계측입니다.

`ros_prediction.json`은 측정 속력을 R02와 동일한 SafetyNode에 DDS 토픽으로 사후 재전송한 결과입니다. 기본 공식 예측과 보정 물리 실측이 일치하지 않는 경우를 설명하세요. 라이브 bridge, 캐스터/바퀴/마찰 모델, 제어기 폐루프, watchdog, 실제 로봇 안전성은 본 실습 범위가 아닙니다.

질문: 단위 테스트 16개가 모두 PASS인데 반응 지연이 있는 시뮬레이션에서 기본 공식의 거리가 왜 짧습니까? 테스트가 잘못된 것입니까, 모델 계약이 달라진 것입니까?
정지거리 공식의 검증과 실제 안전 시스템 검증을 구분하세요.

참고: `gazebo/README.md` 상세 계약, `gazebo/evidence/QA_REPORT_KO.md` 실제 실행 및 3회의 교정 기록. CSV는 100ms와 전환 순간의 표본이며 내부 판정은 매 1ms 수행합니다.

## 3. 실습 결과 기록지

| 항목 | 예상 결과 | 내 실측 | 판정 |
|---|---|---|---|
| LAB01 기본 | 3 PASS | | |
| LAB02 전체 | 16 PASS | | |
| LAB03 변이/복구 | 3/3 생존, 전체 3 FAIL, 16 PASS 복구 | | |
| LAB04 gtest | 8 PASS, 2 FAIL 검출, 8 PASS 복구 | | |
| LAB05 CI | PR 회귀 실패, 복구 성공 | | |
| LAB06 ROS | 정상 성공, remap 장애 검출, 복구 성공 | | |
| LAB07 bag | 입력 재생으로 새 출력 확인 | | |
| LAB08 Gazebo | 7/7 물리 검증, 7/7 ROS 예측 재전송 | | |

판정 정의: PASS=실측 계약 충족, FAIL=실행했으나 계약 불충족, NOT_RUN=환경·자산 부족 또는 실행하지 않음. 의도 결함에서 개별 테스트 FAIL은 장애 검출 실험의 PASS가 될 수 있습니다. 예상값을 실측 값으로 기록하지 마세요.

### 문제 해결
- ModuleNotFoundError: 최상위에서 `python3 -m pytest` 실행. `python3 -m pytest --version`으로 설치 확인.
- CMake cannot find GTest: `sudo apt install libgtest-dev` 뒤 CMake 재구성.
- ROS setup.bash 없음: 공식 Jazzy 설치 후 source.
- colcon 명령 없음: `sudo apt install python3-colcon-common-extensions`.
- namespace/도메인 혼동: 모든 터미널 source scripts/ros_env.sh 후 `echo "$ROS_DOMAIN_ID"`, `ros2 topic list`.
- Actions job이 단순 실패: 실제 assertion 실패와 apt/네트워크/빌드 실패를 구분.
- 스크립트는 bash로 실행하면 실행 비트가 보존되지 않아도 됩니다.

### 참고 (공식 문서)
- pytest: https://docs.pytest.org/en/stable/getting-started.html
- GoogleTest: https://google.github.io/googletest/primer.html
- CMake GoogleTest: https://cmake.org/cmake/help/latest/module/GoogleTest.html
- GitHub Actions: https://docs.github.com/en/actions
- ROS 2 Jazzy 통합 테스트: https://docs.ros.org/en/jazzy/Tutorials/Intermediate/Testing/Integration.html
- ROS 2 Jazzy bag: https://docs.ros.org/en/jazzy/Tutorials/Beginner-CLI-Tools/Recording-And-Playing-Back-Data/Recording-And-Playing-Back-Data.html

**강의 마무리:** 코드가 작동한다는 주장보다 무엇을 어떤 조건에서 검증했는지 설명하는 능력을 평가하세요. 테스트 통과는 안전의 필요 증거 일부이며 충분조건은 아닙니다.


## R02 CI 검수 이력 및 R03 통합 실행

GitHub의 격리된 QA 브랜치에서 Ubuntu 24.04 및 Jazzy 컨테이너로 실행한 증거는 evidence/CI_QA_REPORT_KO.md를 참고하세요. R01의 XML 저장 경로 문제를 수정했습니다. 독립 ZIP의 workflow는 저장소 전용 검수 workflow의 경로·트리거를 독립 프로젝트에 맞게 조정했으며, 해당 독립 ZIP workflow 자체의 원격 실행과 GUI/물리 로봇은 별도 검수가 필요합니다.


R03 전체 로컬 실습 자동 실행(설치 완료 후):
```bash
bash scripts/run_all_local.sh
```
LAB01~04, 06~08을 실행해 새 `runs/session_.../summary.tsv`에 상태를 기록합니다. 05는 GitHub에서 수행하는 실습이므로 로컬에서 NOT_RUN(외부 실습)으로 남깁니다. 로컬 대상 7개가 모두 PASS이면 종료 코드 0, 실행 실패가 있으면 1, 실패는 없고 로컬 미실행이 있다면 2입니다. 자동 실행만으로 PR 보호 정책은 검증되지 않습니다. 새 원격 재검수는 통합 QA 보고서를 참조하세요.
