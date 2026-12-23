# ROS 2 Jazzy Basic
## Executor와 동시성 — 학생용 후속 실습 워크북

**Ubuntu 24.04 · ROS 2 Jazzy · Gazebo Harmonic · Python/C++**  
기준: `CH09_ROS2_Basic_Jazzy_Executor_60min_KO.pptx` (B66–B89, 24장) | R01

앞선 B-LAB00~06에서 노드를 작성하고 메시지와 서비스를 연결했습니다. 이제는 연결된 프로그램이 **언제 실행되는지**, 지연 원인은 무엇인지, 동시에 실행해도 데이터가 안전한지 확인합니다. 새로운 로봇을 만들지 않고 기존 Ch09 서빙 로봇 데모를 재사용합니다.

| 실습 | 시간 | 강의록 | 학습 성과 |
|---|---:|---|---|
| B-LAB07 | 10분 | B66–68, B84–85 | 등록과 실행, spin_once |
| B-LAB08 | 10분 | B69–72 | 블로킹과 Worker 분리 |
| B-LAB09 | 15분 | B73–79 | Executor·Group 5조건 비교 |
| B-LAB10 | 10분 | B80–83 | Race와 Mutex |
| B-LAB11 | 10분 | B84, B86–88 | Blocking/Async/External Future |
| B-LAB12 | 5분 | B89 | 해석, 설계 선택 및 제출 |
| **합계** | **60분** | **B66–89** | 지연·동시성·응답 처리 |

60분은 권장 편성입니다. 환경 설치와 선택 심화는 사전·사후 활동이며 실제 시간 리허설은 미수행입니다. B-LAB은 Basic 교재 번호, 슬라이드 하단 LAB02~04는 기존 Ch09 R12 본 실습 번호입니다. 같은 실험을 이미 완료했다면 로그를 재사용합니다.

학습 순서: 예측 → 실행 → 로그 관찰 → 코드 읽기 → 의미 설명 → 제출. **예상 결과**는 실행 계약 및 설명, **기존 실측**은 강의록에 인용된 이전 검수 결과, **학생 측정값**은 자신의 로그입니다. 미실행은 NOT_RUN, 실패는 FAIL로 기록합니다.

# 0. 사전 준비 — 수업 전 최초 한 번

## 0-1. 환경과 안전
Ubuntu 24.04 Bash에서 실행합니다(Windows PowerShell 아님). ROS 2 Jazzy, Gazebo Harmonic, TurtleBot3 Waffle Pi, WSLg 및 기존 Ch09 GPU 서버 환경을 전제로 합니다. 설치는 [공통 환경 구축 가이드](https://github.com/silverbjin/ROS2_Executor_Lab/blob/main/student/ch09/SETUP_KO.md)를 따릅니다. 실물 로봇 연결 금지, 기존 운행이나 다른 Gazebo/ROS launch와 동시에 실행하지 않습니다. runner의 Domain, partition, Guard, TTL, 속도 및 timeout을 변경하지 않습니다.

D04~D09는 정지 상태의 교육용 실험입니다. D05~D07에서 제어는 0 속도를 발행합니다. 실제 이동이나 AI 추론 성능 시험이 아닙니다. Gazebo 로봇이 움직이지 않아도 정상입니다.

## 0-2. 학생 패키지 다운로드
기존 R11 학생 ZIP을 이미 검증·추출했다면 재사용합니다. 새로 받는 학생은 명령을 한 줄씩 실행하고 오류가 발생하면 중단합니다.

```bash
cd "$HOME"
git clone https://github.com/silverbjin/ROS2_Executor_Lab.git ch09-executor-lab
cd ch09-executor-lab/student/ch09
git rev-parse HEAD
sha256sum -c SHA256SUMS
```

예상: `Ch09_Executor_Student_V2_R11.zip: OK`. 기존 R11 ZIP SHA256 기준값:

```text
218166c39eea790d70f0b7a674ff7fa2ae859b19cc3587d50c4f6981b5d620d0
```

```bash
export CH09="$(mktemp -d "$HOME/ch09-basic-exec-src-XXXXXX")"
export RUNROOT="$(mktemp -d "$HOME/ch09-basic-exec-run-XXXXXX")"
unzip Ch09_Executor_Student_V2_R11.zip -d "$CH09"
printf 'CH09=%s\nRUNROOT=%s\n' "$CH09" "$RUNROOT"
```

mktemp는 충돌 없는 새 폴더를 만듭니다. 두 경로를 기록합니다. 기존 패키지를 사용하는 경우 CH09는 기존 실제 경로, RUNROOT만 새 폴더로 지정합니다. 새 터미널에서는 기록한 실제 절대경로를 export하고 ROS setup을 다시 불러옵니다. 예시 문자를 경로로 쓰지 않습니다.

## 0-3. 환경·무결성 검사

```bash
set +u
source /opt/ros/jazzy/setup.bash
set -o pipefail
cd "$CH09"
bash preflight.sh 2>&1 | tee "$RUNROOT/preflight.log"
echo $?
bash offline_qa.sh 2>&1 | tee "$RUNROOT/offline.log"
echo $?
```

직전 종료코드 0 확인 후 다음 명령으로 이동합니다. 예상: PREFLIGHT_PASS, PACKAGE_SHA256_PASS, 로컬 Git 3개, 계약 테스트 26개(7+10+9), OFFLINE_CONTRACT_PASS. source는 현재 터미널에서 ROS를 사용하게 하고 tee는 화면 출력과 로그 저장을 함께 수행합니다. compileall은 문법 검사, unittest는 계약 검사입니다. 실제 Gazebo 운행 성공과 별개입니다. 기존 데모는 Python 모듈을 직접 실행하므로 Basic B-LAB04와 달리 colcon build가 필요하지 않습니다.

```bash
cd "$CH09/sources/d03_d09"
ls gazebo_demo/p07
ls "$CH09/exercises"
```

| 소스 | 역할 |
|---|---|
| d03_d04.py | Passive 등록 및 spin_once |
| d05.py | 20ms 제어, 50ms 요청, 80ms 부하 |
| d06_d07.py | Single/Multi, 그룹 분리 |
| d08.py | 두 콜백의 상태 갱신과 Lock |
| d09.py | 주방 Service 및 Future |
| common.py | Trace, ns/tid 기록, 0 속도, 종료 |
| run_owner.py / stages.py | 환경 준비, 단계 선택, 결과 수집 |
| exercises/analyze_lab03.py | 5조건 로그 분석 |

매 실험 전후 `ps -eo pid,comm,args`로 기존 simulator/launch 잔류 여부를 확인합니다. 결과 디렉터리는 존재하지 않아야 합니다. 이미 실행했다면 기존 결과를 사용하거나 새 suffix를 선택합니다. 실패 로그를 삭제하거나 다른 사용자 프로세스를 종료하지 않습니다.

# B-LAB07 | 등록과 실행은 별개다

**10분 · B66–68, B84–85** | 센서와 구독자가 Graph에 보이는데 함수가 실행되지 않는 문제를 해결합니다.

## 07-1. 예측 및 실행 (5분)
create_subscription()으로 함수를 등록하면 곧바로 실행될까요? 노드가 Executor에 미등록되어 있으면 어떨까요?

```bash
cd "$CH09/sources/d03_d09"
python3 -m gazebo_demo.p07.run_owner \
  "$RUNROOT/b07" --software-gui --stages d04
echo $?
cat "$RUNROOT/b07/receipt.json"
cat "$RUNROOT/b07/stationary/d04/summary.json"
grep -E 'no_spin|spin_enabled' \
  "$RUNROOT/b07/stationary/d04/events.jsonl"
```

--software-gui는 검수된 GUI 렌더러 대안이며 서버 GPU를 바꾸지 않습니다. --stages d04는 해당 실험만 선택합니다. runner 종료 후 프롬프트가 돌아옵니다. 종료코드 0 및 summary의 pass true를 확인합니다.

| 지표 | 예상 결과 | 의미 |
|---|---|---|
| no_spin | 0 | Passive 미등록 |
| audit_delta | 양수 | Audit은 센서 수신 중 |
| with_spin | 3 이상 | Passive 등록 후 실행 |
| empty_wait_ms | 약 100ms(계약 ≥70ms) | 빈 executor 준비 대기 |

 audit_delta는 no_spin 이벤트에 있으며 summary에는 없습니다. 기존 D04는 0→3, 약 100ms였습니다. 본인 값은 달라질 수 있습니다.

## 07-2. 코드와 의미 (5분)

```bash
grep -nE 'class Passive|create_subscription|def cb|add_node|spin_once' \
  gazebo_demo/p07/d03_d04.py
```

Passive의 create_subscription은 /scan 수신에 cb를 등록합니다. ex.add_node(a)는 Audit만 먼저 등록하고, ex.add_node(n)은 Passive를 실행 대상에 추가합니다. cb에서 n.n을 증가시키고 이벤트를 기록합니다. idle.spin_once(timeout_sec=.1)은 준비된 일이 없는 executor의 대기 예입니다.

spin()은 반복해서 작업을 처리합니다. spin_once()는 최대 한 작업을 처리하고 반환합니다. timeout은 콜백의 실행시간을 강제로 자르는 옵션이 아닙니다. B68의 rclpy.spin(node)는 별도 실행기를 지정하지 않으면 전역 SingleThreadedExecutor를 사용합니다. ROS 전체 프로세스가 단일 스레드라는 뜻은 아닙니다.

**기록:** no_spin ___ / audit_delta ___ / with_spin ___ / empty_wait_ms ___ / rc ___ . 등록과 실행이 왜 다른지 한 문장으로 설명합니다.

# B-LAB08 | 콜백 블로킹과 Worker

**10분 · B69–72** | 카메라 인지 때문에 제어 명령 갱신이 늦어지는 현상을 관찰합니다.

## 08-1. 사고실험 (2분)
인지 작업 80ms, 제어 목표 20ms를 가정합니다. 같은 스레드에서 인지가 먼저 실행됩니다.

```text
시간(ms)  0     20     40     60     80    100
인지      [===========================]
제어 준비       |      |      |      |      |
제어 실행       < 같은 실행 자원 사용 불가 >
                                     이후 실행 가능
```

80/20 = 네 개의 목표 제어 기회입니다. 타이머 위상·실행 준비 상태에 따라 정확한 누락 횟수와 지연은 다릅니다. 지연이 항상 80ms로 고정되거나 제어 안정성이 반드시 붕괴하는 것은 아닙니다. 목표 빈도는 1/0.02=50Hz입니다.

## 08-2. 직접 처리와 Worker 실행 (4분)

```bash
cd "$CH09/sources/d03_d09"
python3 -m gazebo_demo.p07.run_owner \
  "$RUNROOT/b08" --software-gui \
  --stages d05-direct d05-worker
echo $?
cat "$RUNROOT/b08/receipt.json"
cat "$RUNROOT/b08/stationary/d05-direct/summary.json"
cat "$RUNROOT/b08/stationary/d05-worker/summary.json"
```

| B72 기존 실측 | 직접 처리 | Worker |
|---|---:|---:|
| 최대 제어 발행 기록 간격 | 91.21ms | 23.99ms |
| control_count | 40 | 160 |
| coalesced | 해당 없음 | 31 |

기존 계약은 직접 처리 max_control_ms ≥75, Worker coalesced >0 및 control_count >100, 양쪽 vision_count ≥5 및 status_count ≥2입니다. 본인 summary의 pass와 값을 확인합니다. 20ms 목표는 실시간 보장이 아닙니다.

## 08-3. 코드 해설 (4분)

```bash
grep -nE 'def on_scan|def control|def process|def request|create_timer|worker.submit|coalesced|future.done' \
  gazebo_demo/p07/d05.py
```

on_scan()은 tuple(m.ranges)를 snapshot에 저장합니다. control()은 0 속도를 발행하고 control을 기록합니다. request timer는 0.05초, control timer는 0.02초, status timer는 1초. process()는 time.sleep(.08)로 부하를 모사합니다.

| 직접 처리 | Worker 처리 |
|---|---|
| request가 process 직접 호출 | worker.submit으로 작업 전달 |
| 호출 끝까지 ROS 스레드 점유 | 별도 ThreadPoolExecutor에서 처리 |
| 제어 콜백 지연 가능 | ROS 실행기는 다른 작업 처리 가능 |
| 요청이 모두 쌓인다는 뜻은 아님 | busy이면 coalesced 기록 후 제출 생략 |

두 조건 모두 ROS 실행기는 SingleThreadedExecutor입니다. Worker는 1개이고 future.done() 확인 후 결과를 회수하고 다음 작업을 제출합니다. 실제 AI 처리량·정확도를 검증한 실험이 아닙니다. 순수 Python CPU-bound 작업은 GIL과 CPU 경합에 따라 sleep 모사와 결과가 다를 수 있습니다.

**기록:** Direct gap ___ / Worker gap ___ / count ___→___ / coalesced ___ . 무거운 일을 삭제하는 것과 분리하는 것은 왜 다를까요?

# B-LAB09 | MultiThreadedExecutor와 Callback Group

**15분 · B73–79** | 스레드를 4개로 늘렸는데 제어 지연이 거의 개선되지 않는 이유를 찾습니다.

## 09-1. 구조 예측 (2분)
D06/D07은 D05와 다른 실험입니다. 센서 부하 500ms, 제어 목표 50ms, 정지 상태에서 0 속도 발행으로 비교합니다. 아래 그룹은 같은 Node 안의 scan/control 기준입니다.

| 조건 | 실행기 | 그룹 / 센서 부하 | 예측 |
|---|---|---|---|
| d06-single | Single | 기본 ME / 500ms | 순차 실행 |
| d06-short | Single | 기본 ME / 0ms | 긴 점유 제거 |
| d07-default | Multi4 | 같은 기본 ME / 500ms | 스레드가 남아도 직렬 |
| d07-split | Multi4 | 별도 ME / 500ms | scan-control 중첩 허용 |
| d07-reentrant | Multi4 | scan Reentrant, control 기본 / 500ms | scan끼리도 중첩 허용 |

ME는 MutuallyExclusive입니다. 그룹은 동시 실행 허가 규칙, 스레드는 실행 자원입니다. 그룹별 전용 스레드가 생기지 않습니다.

## 09-2. 다섯 조건 실행 (6분)

```bash
cd "$CH09/sources/d03_d09"
python3 -m gazebo_demo.p07.run_owner \
  "$RUNROOT/b09" --software-gui \
  --stages d06-single d06-short d07-default \
           d07-split d07-reentrant
echo $?
cat "$RUNROOT/b09/receipt.json"
python3 "$CH09/exercises/analyze_lab03.py" \
  "$RUNROOT/b09/stationary"
```

5조건 전체 완료 후 분석기를 실행합니다. 일부 실패 또는 로그 누락 시 receipt와 각 summary부터 확인합니다. 분석기는 ROS를 실행하지 않고 JSONL 로그를 읽습니다. 출력 키는 count, max_gap_ms, windows, control_overlap, scan_pairs입니다.

| B78 기존 실측 | 최대 gap(ms) | control 중첩/4 | scan 쌍 중첩 |
|---|---:|---:|---:|
| Single | 530.45 | 0 | 0 |
| Short | 59.23 | 0 | 0 |
| Multi Default | 520.18 | 0 | 0 |
| Multi Split | 65.54 | 4 | 0 |
| Reentrant | 60.86 | 4 | 4 |

강의록의 이전 조건별 관측값입니다. 정확히 같은 수치를 요구하지 않습니다. 실제 원본 계약은 Single/Default에서 control 중첩 0 및 최대 gap ≥450ms, Split에서 control 중첩 양수 및 scan 쌍 중첩 0, Reentrant에서 scan 쌍 중첩 양수를 요구합니다. 공통으로 네 scan 작업 시작/끝과 충분한 제어 기록이 필요합니다. Short에는 별도 gap 상한 계약이 없습니다.

## 09-3. 실제 코드 읽기 (4분)

```bash
grep -nE 'control_group|scan_group|create_subscription|create_timer|def scan|def control|Executor' \
  gazebo_demo/p07/d06_d07.py
```

B77 발췌에서 ctrl_group이라고 부른 변수는 실제 코드의 control_group입니다. self.control_group = self.default_callback_group은 제어를 기본 ME에 연결합니다. split이면 scan에 새 ME 객체를 만들고, reentrant이면 새 Reentrant 객체를 만듭니다. 나머지는 기본 그룹입니다. callback_group=은 콜백이 어느 규칙을 따를지 정합니다.

```python
# B77 구조를 읽는 발췌 (독립 실행 파일 아님)
self.control_group = self.default_callback_group
self.scan_group = MutuallyExclusiveCallbackGroup()
self.timer = self.create_timer(
    .05, self.control,
    callback_group=self.control_group)
```

원본은 scan subscription에도 scan_group을 전달합니다. 그룹 객체는 self 멤버에 보관합니다. 다른 그룹 간 동시 실행이 허용되어도 자원 상태에 따라 결과는 달라집니다. Reentrant는 동일 scan 함수도 겹칠 수 있어 작업 순서와 공유 상태 안전을 설계해야 합니다.

## 09-4. 로그와 수치 해석 (3분)

```bash
head -n 5 "$RUNROOT/b09/stationary/d07-split/events.jsonl"
grep -E 'scan_start|scan_end' \
  "$RUNROOT/b09/stationary/d07-reentrant/events.jsonl"
```

ns는 단조 시계 나노초, tid는 스레드 ID, task는 scan 작업 번호입니다. 가상 예: 1,000,000,000ns와 1,065,000,000ns의 차는 65,000,000ns=65ms. max_gap_ms는 연속 control **명령 발행 후 기록** 사이 최대 간격입니다. 콜백 진입 간격이나 물리 정지 시간이 아닙니다. control_overlap은 scan 시작과 종료 사이(경계 제외)에 control이 하나 이상 있는 scan 작업 수입니다. scan_pairs는 양의 시간 길이로 겹치는 두 scan 작업의 쌍 수입니다. tid가 다르다는 사실만으로 중첩을 증명하지 못합니다.

| 본인 측정 | count | max_gap_ms | control_overlap | scan_pairs |
|---|---|---|---|---|
| Single | | | | |
| Short | | | | |
| Multi Default | | | | |
| Multi Split | | | | |
| Reentrant | | | | |

**설명:** Multi Default가 Single과 유사한 이유, Short와 Split이 해결하는 문제의 차이, Reentrant에서 공유 상태 보호가 필요한 이유. 다음 B-LAB10에서는 공유 상태를 직접 관찰합니다.

# B-LAB10 | Race Condition과 Mutex

**10분 · B80–83** | 두 주문이 동시에 갱신되었는데 하나만 반영되는 원인을 확인합니다.

## 10-1. 상태 갱신 예측 (2분)
초기값 (0,0)에서 작업 A/B가 각각 첫 값 +1, 둘째 +10을 적용합니다. 둘 다 반영되면 (2,20)입니다. 둘이 같은 이전 상태를 읽으면 두 결과가 모두 (1,10)이 되어 갱신 하나가 손실됩니다.

| 순서 | Race 예시 | Lock 예시 |
|---|---|---|
|1| A/B 모두 (0,0) 읽기 | A가 (0,0) 읽기 |
|2| 각각 (1,10) 계산 | A가 (1,10) 쓰고 해제 |
|3| 각각 (1,10) 저장 | B가 (1,10) 읽고 (2,20) 저장 |
|결과| (1,10) | (2,20) |

A와 B의 순서는 반대일 수도 있습니다. 단순 Python 참조 대입만으로 부분 갱신이 생긴다고 단정하는 예가 아니라 읽기-수정-쓰기의 복합 갱신 문제입니다.

## 10-2. 실행 및 로그 비교 (4분)

```bash
cd "$CH09/sources/d03_d09"
python3 -m gazebo_demo.p07.run_owner \
  "$RUNROOT/b10" --software-gui \
  --stages d08-race d08-lock
echo $?
cat "$RUNROOT/b10/stationary/d08-race/summary.json"
cat "$RUNROOT/b10/stationary/d08-lock/summary.json"
```

예상: Race actual [1,10], Lock actual [2,20], 두 조건 모두 pass true. Race의 PASS는 의도한 결함 재현에 성공했다는 의미이지 정상 제품 상태가 아닙니다.

```bash
grep -E '"read"|"write"' \
  "$RUNROOT/b10/stationary/d08-race/events.jsonl"
grep -E '"read"|"write"' \
  "$RUNROOT/b10/stationary/d08-lock/events.jsonl"
```

## 10-3. 코드와 의미 (4분)

```bash
grep -nE 'Barrier|Lock|def update|barrier.wait|with self.lock|self.state' \
  gazebo_demo/p07/d08.py
```

D08은 별도 ME 그룹 두 개와 Multi4를 사용합니다. Barrier(2, timeout=3)는 두 작업의 타이밍을 맞추는 실험 장치입니다. Race에서는 이전 상태를 읽은 뒤 barrier에서 만나고 쓰므로 갱신 손실이 재현됩니다. Lock에서는 barrier를 먼저 통과한 뒤 with self.lock으로 읽기·수정·쓰기 전체를 보호합니다. barrier를 lock 내부로 옮기거나 두 작업을 같은 ME 그룹에 넣으면 실험 자체가 timeout에 빠질 수 있으므로 원본은 변경하지 않습니다.

B82의 snapshot 방식은 범위 배열과 시각을 불변 튜플로 복사하고 같은 Lock 아래 교체/읽기합니다. 긴 처리는 lock 밖에서 수행합니다. B83의 std::lock_guard는 스코프 종료 시 자동 unlock하는 C++ RAII 도구입니다. 두 방식 모두 같은 데이터에 접근하는 모든 경로가 동일 잠금 규칙을 따라야 합니다. 같은 ME 그룹은 그 그룹의 콜백만 제한하므로 Worker 등 외부 접근까지 보호하지는 않습니다.

**기록:** Race actual ___ / Lock actual ___ . 같은 ME 그룹과 Mutex 중 어떤 것을 선택할지, lock 안에서 긴 작업을 하면 왜 문제가 되는지 설명합니다.

# B-LAB11 | spin 변형, Future와 응답 지연

**10분 · B84, B86–88** | 서버가 응답해도 클라이언트가 계속 기다리는 현상을 설명합니다.

## 11-1. 실행 구조 예측 (2분)
B-LAB06에서는 AddTwoInts Future를 외부 main에서 기다렸습니다. D09는 Trigger 주방 서비스에서 대기 위치를 비교합니다.

```text
Blocking (client timer + client: 같은 ME 그룹)
Client callback: 요청 --> wait(.6) --> timeout --> 반환
Server executor:         응답 반환
Client executor:                                응답 처리
                                                 future_done
```

서버는 별도 SingleThreadedExecutor, 클라이언트는 Multi4입니다. 그래도 client timer와 client가 같은 기본 ME 그룹이므로 응답 처리 기회가 제한됩니다. 서버의 반환과 Future 완료는 별개입니다. D09는 0.6초 제한시간을 둔 실험이며 무기한 교착을 실행하지 않습니다.

## 11-2. 실행 및 결과 확인 (5분)

```bash
cd "$CH09/sources/d03_d09"
python3 -m gazebo_demo.p07.run_owner \
  "$RUNROOT/b11" --software-gui \
  --stages d09-blocking d09-async d09-external
echo $?
cat "$RUNROOT/b11/stationary/d09-blocking/summary.json"
cat "$RUNROOT/b11/stationary/d09-async/summary.json"
cat "$RUNROOT/b11/stationary/d09-external/summary.json"
```

| 조건 | 예상 summary | 해석 |
|---|---|---|
| Blocking | success true, blocking_timeout true | 제한시간 후 반환, 이후 완료 |
| Async | success true, blocking_timeout false | 요청 후 반환, 완료 처리 |
| External | success true, blocking_timeout false | 외부 경계에서 Future 완료 대기 |

pass true와 server_calls를 확인합니다. External의 false는 내부 blocking 대기를 하지 않았다는 상태이며 대기시간이 0이라는 뜻이 아닙니다.

```bash
grep -E 'callback_start|server_received|server_return|blocking_wait_end|callback_return|future_done' \
  "$RUNROOT/b11/stationary/d09-blocking/events.jsonl"
grep -E 'callback_start|server_received|server_return|callback_return|future_done' \
  "$RUNROOT/b11/stationary/d09-async/events.jsonl"
grep -E 'external_request|server_received|server_return|external_done' \
  "$RUNROOT/b11/stationary/d09-external/events.jsonl"
```

Blocking에서는 blocking_wait_end의 timeout true 및 callback_return 이후 future_done을 관찰합니다. Async에서는 callback_return 이후 future_done을 확인합니다. Async의 server_return과 callback_return 상대 순서는 달라질 수 있습니다. External은 external_request→server_received→server_return→external_done을 관찰합니다. 측정 경계가 달라 시간의 단순 배수 비교는 하지 않습니다.

## 11-3. 코드와 의미 (3분)

```bash
grep -nE 'create_client|create_timer|def request|call_async|add_done_callback|done.wait|callback_return|spin_until_future_complete' \
  gazebo_demo/p07/d09.py
```

| 코드/API | 역할 |
|---|---|
| call_async(Trigger.Request()) | 요청하고 Future를 받음 |
| future.add_done_callback | 완료 처리 등록 |
| self.done.wait(.6) | 제한시간 대기, 같은 그룹 점유 |
| future.result() | 완료 후 결과 또는 예외 확인 |
| ex.spin_until_future_complete | 외부 실행자가 처리하며 대기 (4초 제한) |

B88/B-LAB06의 rclpy.spin_until_future_complete(node, future, timeout_sec=5.0)은 이미 다른 executor에서 spin 중이지 않은 독립 main 경계에서 사용합니다. 반환 후 done()을 확인하고 result() 예외를 처리합니다. timeout은 서버 작업을 자동 취소하지 않습니다. 동일 실행기의 중첩 spin과 여러 스레드의 spin_once를 피합니다. 비동기 이름 자체가 안전성을 보장하지 않으며 현재 콜백을 반환하고 완료 처리로 이어지는 구조가 핵심입니다.

**기록:** Blocking timeout ___ / Async timeout ___ / External done ___ . server_return과 future_done의 차이를 이벤트 순서로 설명합니다.

# B-LAB12 | 정리 및 결과 제출

**5분 · B89** | 실행 결과를 기술적 의사결정으로 연결합니다.

| 상황 | 본인이 선택할 해결 방향과 이유 |
|---|---|
| 같은 실행자에서 긴 I/O 대기 | |
| 스레드는 남지만 같은 그룹에서 지연 | |
| 두 작업이 같은 상태 수정 | |
| 서비스 응답을 콜백 안에서 대기 | |
| GUI에서 ROS 작업을 조금씩 처리 | |

통신 연결, 제어 성능, 공유 상태 안전은 별개의 검수 항목입니다. 목표 주기, 최대 발행 간격, 데이터 최신성, 갱신 결과, Future 완료를 구분합니다.

```bash
cd "$RUNROOT"
ls
nano BASIC_EXECUTOR_REPORT.md
```

보고서에 환경(ROS_DISTRO, ZIP SHA256), 실행 명령과 rc, summary/receipt 경로, 본인 실측표, 기술 해석, 실패 및 한계를 기록합니다. nano에서 Ctrl+O → Enter → Ctrl+X로 저장합니다.

| 항목 | PASS/FAIL/NOT_RUN | 근거 파일 및 본인 관측 |
|---|---|---|
| B-LAB07 D04 | | |
| B-LAB08 D05 | | |
| B-LAB09 D06/D07 | | |
| B-LAB10 D08 | | |
| B-LAB11 D09 | | |
| B-LAB12 설계 해설 | | |

마지막으로 ps -eo pid,comm,args에서 자신의 gz sim/ros2 launch 잔류를 확인합니다. 잔류 시 강사에게 보고하고 다음 실행 보류. 타 사용자 프로세스를 종료하지 않습니다. 기존 참조값은 자신의 실측으로 기록하지 않습니다. 강사가 안내한 경로로 결과를 제출합니다.

# 선택 심화 A | spin_once 실행시간 확인

**추가 5~10분 · B84–85** | B85의 가상 GUI 함수를 콘솔 루프로 바꾼 신규 독립 예제입니다. Gazebo runner를 모두 종료한 뒤 실행합니다. 다음 `cat` 블록은 끝의 PY까지 입력합니다. 기존 소스를 수정하지 않습니다.

```bash
set +u
source /opt/ros/jazzy/setup.bash
export ROS_DOMAIN_ID=89
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
unset ROS_LOCALHOST_ONLY ROS_STATIC_PEERS
cd "$RUNROOT"
cat > spin_once_demo.py <<'PY'
import time
import rclpy
from rclpy.node import Node

rclpy.init()
node = Node('basic_spin_once_demo')

def work():
    time.sleep(0.08)
    print('callback finished', flush=True)

timer = node.create_timer(0.05, work)
try:
    for i in range(20):
        start = time.monotonic()
        rclpy.spin_once(node, timeout_sec=0.01)
        elapsed = (time.monotonic() - start) * 1000
        print(f'loop={i}, elapsed_ms={elapsed:.2f}')
finally:
    node.destroy_node()
    rclpy.try_shutdown()
PY
python3 -m py_compile spin_once_demo.py
python3 spin_once_demo.py
```

예상: 준비된 콜백이 없으면 약 10ms 대기하고 반환할 수 있습니다. 80ms sleep 콜백이 실행된 호출은 약 80ms 이상 걸릴 수 있습니다. 20회 후 정상 종료합니다. 10ms timeout이 80ms 콜백을 중단하지 않는 이유를 설명합니다. 실제 GUI 프레임워크의 스레드 규칙은 별도 고려해야 합니다. 이 신규 ROS 예제는 문법 검수만 수행하며 실제 Jazzy 실행은 미검수입니다.

# 선택 심화 B | 학생 TODO 수정 및 재실행

**추가 25~35분 · B77, B80–83** | 기존 Ch09 R12 LAB03/04의 수정 과제와 동일하므로 중복 수행하지 않습니다. ZIP 내부 TODO 주석의 LAB 번호는 이전 버전일 수 있습니다. 원본 runtime은 직접 수정하지 않습니다.

```bash
mkdir -p "$RUNROOT/exercises"
cp "$CH09/exercises/student_impl.py" \
   "$RUNROOT/exercises/student_impl.py"
nano "$RUNROOT/exercises/student_impl.py"
```

| 함수 | 입력 | 구현할 동작 (힌트) |
|---|---|---|
| scan_group | node, mode | split → 새 ME, reentrant → 새 Reentrant, 그 외 기본 그룹 |
| scan_delay | delay(초) | 양수에서만 sleep, 0이면 생략 |
| update_pair | state 튜플 | 첫 값 +1, 둘째 +10의 새 튜플 반환 |

import time과 rclpy.callback_groups에서 두 그룹 클래스를 import합니다. if/elif/return을 사용합니다. update_pair의 동시성 보호는 호출자 d08.py가 담당하므로 임의 lock이나 barrier를 추가하지 않습니다. Ctrl+O → Enter → Ctrl+X로 저장합니다.

```bash
python3 -m py_compile "$RUNROOT/exercises/student_impl.py"
git clone --local "$CH09/sources/d03_d09" "$RUNROOT/bmod-src"
python3 "$CH09/apply_stationary_exercise.py" \
  "$RUNROOT/bmod-src" "$RUNROOT/exercises/student_impl.py"
cd "$RUNROOT/bmod-src"
git status --short
git diff > "$RUNROOT/bmod.diff"
sha256sum gazebo_demo/p07/student_impl.py \
  > "$RUNROOT/bmod-student.sha256"
python3 -m compileall -q gazebo_demo
```

어댑터는 원본 해시와 clean Git 상태를 확인하고 두 runtime 파일에 학생 함수 호출을 연결합니다. 신규 파일은 별도 해시로 보관합니다. 세 함수를 모두 구현했다면 다음을 실행합니다.

```bash
python3 -m gazebo_demo.p07.run_owner \
  "$RUNROOT/bmod-run" --software-gui \
  --stages d06-short d07-split d08-race d08-lock
echo $?
cat "$RUNROOT/bmod-run/receipt.json"
```

기대: Short/Split에서 제어 지연 완화 경향, Race (1,10), Lock (2,20). 각 summary의 pass를 확인합니다. update_pair가 미구현이면 D08 조건을 제외하고 d06-short d07-split만 실행합니다. 5조건 전용 analyze_lab03.py는 수정본 폴더에 사용하지 않습니다. 실패 후 수정할 때는 새 clone과 새 결과 경로를 만듭니다. 변경 전후 로그, diff, 해시를 제출합니다.

# 선택 심화 C | C++ Mutex 독립 예제

**추가 5~10분 · B83** | 강의의 std::mutex/std::lock_guard 발췌를 C++17 독립 실행 파일로 확장했습니다. ROS/Gazebo를 실행하지 않습니다. 두 스레드가 state를 갱신하고 join으로 완료를 기다립니다.

```bash
cd "$RUNROOT"
cat > mutex_demo.cpp <<'CPP'
#include <iostream>
#include <mutex>
#include <thread>
#include <utility>

std::mutex m;
std::pair<int, int> state{0, 0};
void update() {
    std::lock_guard<std::mutex> guard(m);
    ++state.first;
    state.second += 10;
}
std::pair<int, int> snapshot() {
    std::lock_guard<std::mutex> guard(m);
    return state;
}
int main() {
    std::thread a(update), b(update);
    a.join(); b.join();
    auto [x, y] = snapshot();
    std::cout << "(" << x << ", " << y << ")\n";
    return (x == 2 && y == 20) ? 0 : 1;
}
CPP
g++ -std=c++17 -pthread mutex_demo.cpp -o mutex_demo
./mutex_demo
echo $?
```

예상: `(2, 20)`, 종료코드 0. -pthread는 스레드 사용을 위한 컴파일·링크 옵션입니다. std::thread는 실행 자원을 만들고 join은 완료를 기다립니다. lock_guard는 RAII로 잠금을 해제합니다. 잠금을 제거한 C++ 비원자적 공유 변수의 동시 접근은 정의되지 않은 동작을 유발할 수 있어 실행 과제로 요구하지 않습니다. Race는 기존 D08에서 관찰합니다.

# 장애 진단 및 참고 자료

| 증상 | 확인 및 조치 |
|---|---|
| ros2/rclpy 없음 | Ubuntu/Jazzy, source setup 확인 |
| AMENT_TRACE_SETUP_FILES unbound | set +u 후 source, R11 preflight 유지 |
| No such file or directory | pwd, CH09/RUNROOT 경로 확인 |
| 결과 경로 이미 존재 | 기존 결과 사용 또는 새 suffix |
| GUI/센서 준비 timeout | receipt, stationary 로그 확인; Guard 변경 금지 |
| 분석기 실패 | 5조건 summary와 events.jsonl, task 쌍 확인 |
| NotImplementedError | 선택 B TODO 확인, 원본 수정 금지 |
| 서비스 timeout | D09의 의도된 timeout과 runner 실패 구분 |
| 실행 후 잔류 | 본인 실험 확인 및 강사 보고 |

**출처와 검수 경계:** 기준 PPTX B66~B89(슬라이드 및 발표자 노트 직접 대조). B72/B78/B80/B81 실측값은 강의록에 인용된 기존 Ch09 데이터입니다. 실행 명령·필드·계약은 Ch09 D04~D09 원본(e622a1d180e11dcad2e16abd93501de8f8a22a60), R11 소스 및 R12 가이드와 대조했습니다. 독립 예제는 교육용 확장입니다. 신규 ROS 실행과 전체 실습 리허설은 NOT_RUN이며 이전 실측을 신규 실행으로 주장하지 않습니다.

- [학생용 R12 전체 실습 가이드](https://github.com/silverbjin/ROS2_Executor_Lab/blob/main/student/ch09/STUDENT_LAB_GUIDE_KO.md) — 기존 LAB02~04 연결
- [초심자 터미널 보조 가이드](https://github.com/silverbjin/ROS2_Executor_Lab/blob/main/student/ch09/BEGINNER_TERMINAL_KO.md)
- [ROS 2 Jazzy Executors](https://docs.ros.org/en/jazzy/Concepts/Intermediate/About-Executors.html)
- [Using Callback Groups](https://docs.ros.org/en/jazzy/How-To-Guides/Using-callback-groups.html)
- [rclpy Jazzy 실행 및 콜백 API](https://docs.ros.org/en/jazzy/p/rclpy/api/execution_and_callbacks.html)
