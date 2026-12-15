# CH08 학생용 가이드
강사가 별도로 배포 승인하고 실제 소스 SHA 또는 파일 목록을 공지한 경우에만 실습을 시작합니다. P04 관측은 교육용 요약이며 본인 실행 결과가 아닙니다.
## 수업 전 준비
```bash
# Ubuntu 24.04 WSL2 Bash 터미널, PowerShell 아님
cat /etc/os-release
uname -r
command -v git g++ timeout mktemp nano
g++ --version
git --version
pwd
# 없는 도구만 수업 전 설치 권한 확인 후 설치(수업 180분 외):
# sudo apt update
# sudo apt install -y build-essential git coreutils nano
```
ROS 2/Gazebo 불필요. Ubuntu 24.04 WSL2에서 g++ C++17. 환경 설치/clone은 180분 수업 이전 준비. P04 실제 환경 Ubuntu24.04.5 LTS/g++13.3.0; 학생 버전/설치 검수 NOT_RUN.
## 승인 소스 확보 및 작업 사본
```bash
# A: 이후 배포 승인을 받고 강사가 실제 공개/배포 commit SHA를 공지한 경우에만
# 강사가 승인한 40자리 SHA를 직접 입력(미공지 또는 B 방식이면 Enter).
unset STUDENT_INPUT APPROVED_STUDENT_SHA
read -r -p '승인된 학생용 commit SHA: ' APPROVED_STUDENT_SHA
if [[ "$APPROVED_STUDENT_SHA" =~ ^[0-9a-fA-F]{40}$ ]]; then
    if STUDENT_REPO=$(mktemp -d "$HOME/ch08-student-repo.XXXXXX") &&
       git clone --no-checkout https://github.com/silverbjin/ROS2_Executor_Lab.git "$STUDENT_REPO" &&
       git -C "$STUDENT_REPO" checkout --detach "$APPROVED_STUDENT_SHA" &&
       [ "$(git -C "$STUDENT_REPO" rev-parse HEAD)" = "$APPROVED_STUDENT_SHA" ] &&
       [ -d "$STUDENT_REPO/student/ch08/examples" ]; then
        STUDENT_INPUT="$STUDENT_REPO/student/ch08/examples"
        printf '승인 소스 경로: %s\n' "$STUDENT_INPUT"
    else
        unset STUDENT_INPUT
        printf '소스 확보 실패: 강사 확인 전 중단\n'
    fi
elif [ -n "$APPROVED_STUDENT_SHA" ]; then
    printf '40자리 SHA 형식 오류: 중단 후 강사 확인\n'
fi
# B: 별도 승인 후 강사가 정상 starter 17개를 전달한 경우
# B를 선택한 경우에만 다음 주석을 풀어 실제 폴더 경로를 입력한다.
# read -r -p '승인된 examples 폴더 절대 경로: ' STUDENT_INPUT
# README의 SHA256 목록으로 17개 파일을 확인한 뒤 작업 사본을 만든다.
# A/B 어느 쪽도 확보하지 못하면 실습 시작 금지. Private repo clone 금지.
```
```bash
ch08_prepare() {
    local name
    unset SRC WORK
    if [ -z "${STUDENT_INPUT:-}" ] || [ ! -d "$STUDENT_INPUT" ]; then
        printf '승인된 학생 코드 폴더 필요\n' >&2; return 1
    fi
    local files=(
        e01_01_value_address.cpp
        e01_02_scope_lifetime.cpp
        e01_03_vector_storage.cpp
        e01_04_dynamic_lifetime.cpp
        e02_01_copy_reference.cpp
        e02_02_pointer_observer.cpp
        e03_01_raii_scope.cpp
        e03_02_unique_owner.cpp
        e03_03_shared_owners.cpp
        e03_04_move_owner.cpp
        e03_05_weak_observer.cpp
        e04_01_dispatch_compare.cpp
        e04_02_sensor_polymorphism.cpp
        e05_01_template_clamp.cpp
        e06_01_stl_scan.cpp
        e06_02_latest_sensor_map.cpp
        e06_03_vector_reserve.cpp
    )
    for name in "${files[@]}"; do
        if [ ! -f "$STUDENT_INPUT/$name" ]; then
            printf '누락: %s\n' "$name" >&2; return 1
        fi
    done
    WORK=$(mktemp -d "$HOME/ch08-student-work.XXXXXX") || return 1
    for name in "${files[@]}"; do
        cp -- "$STUDENT_INPUT/$name" "$WORK/$name" || return 1
    done
    cd "$WORK" || return 1
    SRC="$WORK"
    printf '작업 위치: %s\n' "$SRC"
    ls -1 *.cpp
}
ch08_prepare
# 17개가 모두 보일 때만 진행. 실패하면 강사 확인.
```
## 실행 명령 사용법
```bash
ch08_run() {
    local source="$1" tag="$2" out br rr
    shift 2
    if [ -z "${SRC:-}" ] || [ ! -d "$SRC" ] || [[ "$source" != "$SRC/"* ]] || [ ! -f "$source" ]; then
        printf '소스 없음: %s\n' "$source" >&2
        return 2
    fi
    mkdir -p "$HOME/ch08-results" || return 1
    out=$(mktemp -d "$HOME/ch08-results/${tag}.XXXXXX") || return 1
    printf 'result_dir=%s\n' "$out"
    if g++ -std=c++17 -Wall -Wextra -Wpedantic -O0 -g "$source" -o "$out/example" >"$out/build.stdout" 2>"$out/build.stderr"; then
        br=0
    else
        br=$?
    fi
    printf '%s\n' "$br" >"$out/build.rc"
    printf 'build_rc=%s\n' "$br"
    cat "$out/build.stdout" "$out/build.stderr"
    if [ "$br" -ne 0 ] || [ ! -x "$out/example" ]; then
        printf 'RUN_NOT_STARTED\n'; return 1
    fi
    if (cd "$out" && timeout 10s ./example "$@") >"$out/run.stdout" 2>"$out/run.stderr"; then
        rr=0
    else
        rr=$?
    fi
    printf '%s\n' "$rr" >"$out/run.rc"
    cat "$out/run.stdout" "$out/run.stderr"
    printf 'run_rc=%s\n' "$rr"
    return "$rr"
}
```
같은 Bash 터미널에 함수 전체를 한 번 붙여 넣으십시오. set -e 없이 사용. 매번 새 mktemp 디렉터리와 binary를 만들고 build 실패 시 실행하지 않습니다. build.stdout/stderr/rc와 run.stdout/stderr/rc는 별도 보존합니다. rc0은 종료 성공일 뿐 의미 조건을 비교해야 합니다. rc2 + NOT_READY는 미완성, rc124는 시간 초과; 다른 비정상 종료도 실패로 기록. 오류 발생 시 이전 결과를 지우지 말고 수정 후 새 실행. 이 문서용 명령 조합 자체는 P09에서 재실행하지 않았습니다.
**완료 게이트:** E01-01만 ready flag가 없는 B00 예외. 나머지 10개 TODO는 초기 `constexpr bool ready = false;`와 guard로 NOT_READY rc2가 발생한다. TODO와 placeholder를 먼저 해결한 뒤 안내대로 false를 true로 바꾼다. guard, 결과 비교 및 안전 검사는 유지. flag만 변경하면 미완성이다. P04는 정답과 동일한 별도 완성 사본을 검수했다. 학생이 직접 ready=true로 실행하는 경로 및 수동 작성은 별도 NOT_RUN. 의미 결과를 직접 확인한다.
## 180분 실습 시간표
|실습|교시|분|주제|진행 배분|제출|
|---|---:|---:|---|---|---|
|B00|1|10|환경·선수 진단|4 환경 확인+4 첫 빌드+2 rc/기록|컴파일러 버전/작업 경로/첫 stdout 및 rc; E01-01 빌드와 중복 실행 금지|
|B01|1|30|메모리 모델과 객체 수명|5 예측/주소+8 수명+8 버퍼+6 동적/스코프+3 제출|4 소형 예제 중 E01-01/02 직접 수정, E01-03/04 제공 코드 실행·주석/관측표; L01의 Motor 소멸과 연결|
|B02|1|20|인자 전달·복사·참조|4 예측+9 작성/실행+4 nullptr/수명+3 설명|copy 카운터, 원본/복사 값, nullptr 분기, 댕글링 도식|
|B03|2|35|RAII 및 스마트 포인터|10 RAII+9 unique+10 shared+4 move 읽기/예측+2 설명|E03-01~03 필수 실행 및 TODO; move 핵심 읽기/예측 필수, 직접 구현/실패 컴파일·weak 선택|
|B04|2|25|센서 다형성|5 예측/비교+14 TODO/실행+4 소멸 해설+2 기록|E04-01 제공 비교, E04-02 Imu 구현/정상 dispatch·virtual 소멸; 위험 삭제 실행 금지|
|B05|3|15|템플릿 clamp|3 예측+8 TODO/실행+2 경계+2 설명|int/double 및 내부/상·하한/경계 기대값 비교|
|B06|3|20|STL 센서 데이터|4 예측+8 로그/알고리즘+5 최근값+3 기록|min/count 및 map update, empty; reserve 읽기 필수, 실행 선택|
|B07|3|15|필수 복구 또는 심화|최대 15분; 필수 미완료 복구 우선|E07 정적 분석 하나 또는 move/weak/reserve 중 하나; 미수행 NOT_RUN|
|B08|3|10|ROS2 코드 리딩 및 자기 설명·제출|5 출처/라인 찾기+5 제출·종료|A10에서 소유권/템플릿/지역 객체 식별 및 upstream 1곳에서 이유/한계; 누적 결과표 제출|
각 교시 60분. B07은 필수 복구를 우선하며 남는 경우에만 선택 활동 하나. 쉬는 시간/설치/리허설 별도.
## 진행 방법
각 과제에서 예측→코드 읽기→작은 TODO→실행→관측→설명 순서를 유지한다. 처음 보는 문법은 해당 행의 역할만 이해하고 전체 프로그램을 다시 쓰지 않는다. H1을 먼저 보고 어려울 때 H2/H3로 진행한다. 파일마다 src 변수를 지정하고 nano로 편집 후 Ctrl+O, Enter, Ctrl+X. `nl -ba`는 행 번호, `grep -n`은 TODO 위치, 둘 다 코드 수정 명령이 아니다. 편집 후 행 번호가 변하므로 TODO 주석/함수명으로 찾는다. `cp`로 원본은 보존되어 있다.
## B00 환경·첫 실행(10분, S01~04)
사전 준비가 완료됐는지 확인(4분), 초기 starter E01-01 한 번 빌드/실행(4분), 버전/rc/결과 기록(2분). 아래 실행은 B01 TODO 완료가 아니다. 다른 예제 미완성 rc2를 강사 화면에서 설명하고 필수 중복 빌드는 하지 않는다.
```bash
pwd
g++ --version
src="$SRC/e01_01_value_address.cpp"
nl -ba "$src"
ch08_run "$src" "E01-01_B00"
```
EXPECTED: 초기 a,b=10,10; 직접 대입 대조 20,10 후 reset되어 최종 10,10 및 deref10. rc0. B01에서는 T1을 수정해 final 20,10/deref20이어야 한다. 주소와 크기는 현 환경을 기록.
## B01 메모리 모델과 객체 수명 — 30분
5 예측/주소+8 수명+8 버퍼+6 동적/스코프+3 제출
완료: 4 소형 예제 중 E01-01/02 직접 수정, E01-03/04 제공 코드 실행·주석/관측표; L01의 Motor 소멸과 연결
### E01-01 — 값·주소·간접 대입 (필수 TODO / B00 초기 제공 실행)
- **실무 목적/시스템**: 설정값이 복사본에서만 바뀌거나 원본이 예기치 않게 변경되는 문제; 모듈 M2 / S05~16 / B00, B01
- 선수: int, double, main, cout, & / 입력: a,b=10, gain=0.5, p는 a 관찰
- 코드 읽기: L5~7 선언, L8~15 주소·크기, L16~18 직접 대입/reset, L19 TODO, L20 결과
- 예측 질문: 어떤 값만 바뀌어야 하나?; 실행 전 예상값과 이유를 기록한다.
- 작업: B00 수정 없이 실행. B01 L19 T1 포인터를 통한 20 대입 한 문장, 직접 대입/reset은 유지.
- H1 어떤 값만 바뀌어야 하나?
- H2 p는 a 주소를 갖는다.
- H3 역참조를 대입 왼쪽에 사용할 수 있다.
```bash
src="$SRC/e01_01_value_address.cpp"
nl -ba "$src"
grep -nE 'TODO|ready' "$src"
# TODO 위치 확인 후 편집 (Ctrl+O, Enter, Ctrl+X)
nano "$src"
# B01 T1만 수정. ready flag 없음.
grep -nE 'TODO|ready' "$src" || true
ch08_run "$src" "E01-01_B01"
```
- EXPECTED 완료 조건: B00 after 10,10; 직접 대입 20,10. B01 after 20,10, deref20, 주소 관계 두 개 참.
- P04 MEASURED 요약(참고, 교육용 요약): Owner B00 rc0, 완성사본 rc0, a만20; int4B/double8B/pointer8B는 환경 관측.
- 복구: p 자체에 정수를 대입하지 않는다. b까지 바뀌면 수정 범위 확인. 주소 문자값 비교 금지.
- 제출: 예상값/이유, 자신의 결과 경로·build/run rc, 관측값/차이, TODO 변경 행(제공 코드는 관측), 자기 설명: 값과 객체 주소, p와 &p 차이를 그림으로 설명.

### E01-02 — 자동/static 변수와 수명 (필수 TODO)
- **실무 목적/시스템**: 제어 함수 재호출 시 초기화·상태 보존 및 수명 혼동; 모듈 M0, M2 / S05~16 / B01
- 선수: 함수, ++, 스코프 / 입력: counters 두 호출, Motor A/B/C
- 코드 읽기: L4~15 생성/소멸, L17~23 counter, L25~37 main/guard/scope
- 예측 질문: 어떤 값이 호출 뒤 유지되나?; 실행 전 예상값과 이유를 기록한다.
- 작업: L21 T1 유지 counter 증가, L34 T2 두 번째 호출. automatic 증가와 선언 순서 유지.
- H1 어떤 값이 호출 뒤 유지되나?
- H2 persistent 선언 찾기
- H3 기존 증가·호출 문법을 각각 한 번 사용.
```bash
src="$SRC/e01_02_scope_lifetime.cpp"
nl -ba "$src"
grep -nE 'TODO|ready' "$src"
# TODO 위치 확인 후 편집 (Ctrl+O, Enter, Ctrl+X)
nano "$src"
# TODO 완료 확인 후 ready=true; guard/비교 보존.
grep -nE 'TODO|ready' "$src" || true
ch08_run "$src" "E01-02"
```
- EXPECTED 완료 조건: auto/static 1/1,1/2; 생성 A B C, 소멸 C B A.
- P04 MEASURED 요약(참고, 교육용 요약): Owner 미완성 rc2, 완성 rc0; 두 호출 및 역순 소멸 확인.
- 복구: static 0이면 증가 위치, 한 행이면 두 번째 호출 확인. NOT_READY는 flag/완료 점검.
- 제출: 예상값/이유, 자신의 결과 경로·build/run rc, 관측값/차이, TODO 변경 행(제공 코드는 관측), 자기 설명: C가 먼저 소멸하는 이유, 저장 기간 차이 설명.

### E01-03 — 배열/vector 버퍼 (필수 제공 실행)
- **실무 목적/시스템**: 큰 센서 버퍼의 객체 크기와 데이터 크기 혼동; 모듈 M2 / S05~16 / B01
- 선수: 배열, for, sizeof, vector / 입력: int 4,12,8,25; 거리4개 m ×90
- 코드 읽기: L7~11 연속성, L12~20 객체/버퍼/empty, L21~31 360개
- 예측 질문: 원소 수와 객체 크기는 같은가?; 실행 전 예상값과 이유를 기록한다.
- 작업: 수정 없이 실행. size/capacity/sizeof 및 payload 직접 계산.
- H1 원소 수와 객체 크기는 같은가?
- H2 반환값의 단위 찾기
- H3 원소 수×sizeof(원소).
```bash
src="$SRC/e01_03_vector_storage.cpp"
nl -ba "$src"
# 제공 파일은 편집하지 않는다.
ch08_run "$src" "E01-03"
```
- EXPECTED 완료 조건: array/vector size4, cap≥4, contiguous 참, empty0; large360, cap≥360, payload360×sizeof(double).
- P04 MEASURED 요약(참고, 교육용 요약): Owner 배열16B, vector<int> 객체24B, capacity512, double8B, payload2880B.
- 복구: 빈 vector 역참조 금지. vector<double> 객체 크기를 24B로 주장 금지.
- 제출: 예상값/이유, 자신의 결과 경로·build/run rc, 관측값/차이, TODO 변경 행(제공 코드는 관측), 자기 설명: size/capacity/sizeof 차이와 버퍼 그림.

### E01-04 — 동적 객체/observer (필수 제공 실행)
- **실무 목적/시스템**: 소유 포인터와 관찰 포인터의 수명 혼동; 모듈 M1, M6 / S05~16 / B01
- 선수: 구조체, 생성자, 참조 / 입력: Motor7, destroy counter
- 코드 읽기: L5~19 생성/소멸, L23~27 new/guard, L28~32 관찰, L33~36 해제
- 예측 질문: 관찰자 종료가 대상 종료인가?; 실행 전 예상값과 이유를 기록한다.
- 작업: 수정 없이 observer scope와 대상 소멸 위치 표시. 해제 후 접근 금지.
- H1 관찰자 종료가 대상 종료인가?
- H2 delete 행 찾기
- H3 두 화살표로 역할 표현.
```bash
src="$SRC/e01_04_dynamic_lifetime.cpp"
nl -ba "$src"
# 제공 파일은 편집하지 않는다.
ch08_run "$src" "E01-04"
```
- EXPECTED 완료 조건: 생성→관찰→observer 종료→owner 관찰→소멸, null 참, destroy1.
- P04 MEASURED 요약(참고, 교육용 요약): Owner 정상 할당/해제 1회, 할당 실패 미실행.
- 복구: allocation failed면 강사 문의. null guard 삭제·중복 delete 금지.
- 제출: 예상값/이유, 자신의 결과 경로·build/run rc, 관측값/차이, TODO 변경 행(제공 코드는 관측), 자기 설명: 해제 책임과 관찰 역할 차이.

## B02 인자 전달·복사·참조 — 20분
4 예측+9 작성/실행+4 nullptr/수명+3 설명
완료: copy 카운터, 원본/복사 값, nullptr 분기, 댕글링 도식
### E02-01 — 값/const 참조 복사 비교 (필수 TODO)
- **실무 목적/시스템**: 센서 벡터의 반복 복사 및 비용 추정; 모듈 M2, M3 / S17~23 / B02
- 선수: template 표기, 인자, vector, accumulate / 입력: 4개 합49; 거리360개 합441
- 코드 읽기: L7~22 계측 클래스, L24~32 두 함수, L34~48 reset/비교, L59~64 입력
- 예측 질문: 복사 없이 읽으려면?; 실행 전 예상값과 이유를 기록한다.
- 작업: L29~32 T1 sum_ref 인자만 읽기 전용 참조로 바꾼다. 본문·sum_value·counter 유지.
- H1 복사 없이 읽으려면?
- H2 읽기 전용 한정자와 참조 기호
- H3 parameter 선언만 다르게.
```bash
src="$SRC/e02_01_copy_reference.cpp"
nl -ba "$src"
grep -nE 'TODO|ready' "$src"
# TODO 위치 확인 후 편집 (Ctrl+O, Enter, Ctrl+X)
nano "$src"
# TODO 완료 확인 후 ready=true; guard/비교 보존.
grep -nE 'TODO|ready' "$src" || true
ch08_run "$src" "E02-01"
```
- EXPECTED 완료 조건: 합49/441(1e-9), 값1·참조0, 원본 불변.
- P04 MEASURED 요약(참고, 교육용 요약): Owner 360 합440.999999999999, 양 입력에서 1/0 복사. 시간 미측정.
- 복구: ref copies1이면 인자 선언/카운터 reset 확인. 오차 허용.
- 제출: 예상값/이유, 자신의 결과 경로·build/run rc, 관측값/차이, TODO 변경 행(제공 코드는 관측), 자기 설명: 참조 선택 이유와 대상 생존 조건.

### E02-02 — nullptr와 optional (필수 TODO)
- **실무 목적/시스템**: 센서 프레임 미수신과 수명 종료 혼동; 모듈 M2, M3 / S17~23 / B02
- 선수: pointer, const, if, optional / 입력: live42, nullptr
- 코드 읽기: L5~13 함수, L23~26 두 호출, L27~37 optional 표시
- 예측 질문: 없음과 0은 같은가?; 실행 전 예상값과 이유를 기록한다.
- 작업: L10~12 T1 미사용 표시와 임시 반환을 null guard 및 실제 값 반환 두 문장으로 교체. main 유지.
- H1 없음과 0은 같은가?
- H2 먼저 null 여부
- H3 null이면 없음, 이후 살아 있는 대상 멤버 읽기.
```bash
src="$SRC/e02_02_pointer_observer.cpp"
nl -ba "$src"
grep -nE 'TODO|ready' "$src"
# TODO 위치 확인 후 편집 (Ctrl+O, Enter, Ctrl+X)
nano "$src"
# TODO 완료 확인 후 ready=true; guard/비교 보존.
grep -nE 'TODO|ready' "$src" || true
ch08_run "$src" "E02-02"
```
- EXPECTED 완료 조건: ref42, pointer42, null ABSENT, owner42.
- P04 MEASURED 요약(참고, 교육용 요약): Owner 정상/없는 입력 확인, dangling 실행 없음.
- 복구: pointer ABSENT면 임시 반환 확인. 크래시 시 중단, 검사 전 접근 여부 점검.
- 제출: 예상값/이유, 자신의 결과 경로·build/run rc, 관측값/차이, TODO 변경 행(제공 코드는 관측), 자기 설명: optional과 int 차이 및 non-null이 수명 보장 아님.

## B03 RAII 및 스마트 포인터 — 35분
10 RAII+9 unique+10 shared+4 move 읽기/예측+2 설명
완료: E03-01~03 필수 실행 및 TODO; move 핵심 읽기/예측 필수, 직접 구현/실패 컴파일·weak 선택
### E03-01 — RAII 및 조기 반환 (필수 TODO / 파일 모드 선택)
- **실무 목적/시스템**: 로그 기록 또는 센서 오류 조기 반환에서 정리 누락; 모듈 M6 / S24~37 / B03
- 선수: 생성/소멸, 참조, bool, stream / 입력: Tracker3, manual/normal/early; 파일 기록 선택
- 코드 읽기: L7~34 Resource, L36~46 manual/managed, L48~51 결과, L54~72 파일, L83~111 main
- 예측 질문: 반환할 때 무엇이 정리되나?; 실행 전 예상값과 이유를 기록한다.
- 작업: L32~33 T1 확보 자원 해제 호출, L43~44 T2 early이면 work 전에 반환(미사용 표시 교체). Resource scope 유지.
- H1 반환할 때 무엇이 정리되나?
- H2 Tracker 해제 함수 찾기
- H3 work 전에 조건 반환.
```bash
src="$SRC/e03_01_raii_scope.cpp"
nl -ba "$src"
grep -nE 'TODO|ready' "$src"
# TODO 위치 확인 후 편집 (Ctrl+O, Enter, Ctrl+X)
nano "$src"
# TODO 완료 확인 후 ready=true; guard/비교 보존.
grep -nE 'TODO|ready' "$src" || true
# 읽기 필수/실행 선택 또는 선택 실습. 실행 시 아래 명령만 사용.
ch08_run "$src" "E03-01"
```
- EXPECTED 완료 조건: 각 acquire/release1/1, RAII 정상만 work, release 후 caller_after. file normal/early 성공.
- P04 MEASURED 요약(참고, 교육용 요약): Owner 세 경로와 별도 파일 읽기 확인. 충돌 rc1/기존 보존. 영속성 미입증.
- 복구: release0이면 소멸자; early work이면 분기 위치. fresh directory required면 새 실행 폴더 사용.
- 제출: 예상값/이유, 자신의 결과 경로·build/run rc, 관측값/차이, TODO 변경 행(제공 코드는 관측), 자기 설명: 조기 반환 정리와 stream의 역할.

### E03-02 — unique_ptr·지역/동적 Motor (필수 TODO)
- **실무 목적/시스템**: 동적 장치 객체의 정리 책임 및 원문 L01 직접 비교; 모듈 M1, M6 / S24~37 / B03
- 선수: 소유권, auto, scope / 입력: ID7, owned_motor/local_motor, 카운터
- 코드 읽기: L6~25 Motor, L27~32 factory, L42~54 reset, L55~71 mixed
- 예측 질문: 한 소유자가 책임지는 이유?; 실행 전 예상값과 이유를 기록한다.
- 작업: L28~31 T1 단독 소유 factory로 ID7/owned_motor/두 카운터 전달, placeholder 제거. L51 T2 명시적 소유 해제 멤버 호출. 관찰 scope 유지.
- H1 한 소유자가 책임지는 이유?
- H2 memory 헤더 생성 함수와 해제 API
- H3 반환형·생성자 인자·호출 위치 확인.
```bash
src="$SRC/e03_02_unique_owner.cpp"
nl -ba "$src"
grep -nE 'TODO|ready' "$src"
# TODO 위치 확인 후 편집 (Ctrl+O, Enter, Ctrl+X)
nano "$src"
# TODO 완료 확인 후 ready=true; guard/비교 보존.
grep -nE 'TODO|ready' "$src" || true
ch08_run "$src" "E03-02"
```
- EXPECTED 완료 조건: reset null 참, 두 case 1/1, mixed2/2, 생성 local→owned, 소멸 반대.
- P04 MEASURED 요약(참고, 교육용 요약): Owner reset/scope/mixed 확인. get 관찰자는 대상 생존 동안만 유효.
- 복구: null이면 factory, count/label 다르면 인자, 관찰 종료 뒤 해제.
- 제출: 예상값/이유, 자신의 결과 경로·build/run rc, 관측값/차이, TODO 변경 행(제공 코드는 관측), 자기 설명: 지역/동적 수명 및 get 비소유 이유.

### E03-03 — shared_ptr 공동 소유 (필수 TODO)
- **실무 목적/시스템**: 처리·제어·로그가 동일 immutable 데이터의 수명을 공유; 모듈 M2, M4, M6 / S24~37 / B03
- 선수: handle, scope, count / 입력: SensorData9, 거리4개, A/B/C
- 코드 읽기: L6~18 payload, L29~32 A/B, L34~38 C, L39~43 해제
- 예측 질문: handle 복사가 payload 복사인가?; 실행 전 예상값과 이유를 기록한다.
- 작업: L32 T1 B를 A와 동일 객체 공동 소유로 초기화(새 객체 금지). L42 T2 마지막 strong 해제. C scope/B reset 유지.
- H1 handle 복사가 payload 복사인가?
- H2 B를 같은 handle에서 초기화
- H3 마지막 strong 해제 멤버 함수.
```bash
src="$SRC/e03_03_shared_owners.cpp"
nl -ba "$src"
grep -nE 'TODO|ready' "$src"
# TODO 위치 확인 후 편집 (Ctrl+O, Enter, Ctrl+X)
nano "$src"
# TODO 완료 확인 후 ready=true; guard/비교 보존.
grep -nE 'TODO|ready' "$src" || true
ch08_run "$src" "E03-03"
```
- EXPECTED 완료 조건: count1,2,3,2,1,0, same object 참, 마지막 전 destroy0, 후1.
- P04 MEASURED 요약(참고, 교육용 요약): Owner 단일 스레드 6단계, 한 번 소멸 확인.
- 복구: same false이면 새 객체 생성 여부, count1이면 B, destroy0이면 마지막 해제.
- 제출: 예상값/이유, 자신의 결과 경로·build/run rc, 관측값/차이, TODO 변경 행(제공 코드는 관측), 자기 설명: 공동 소유와 동시성 안전을 구분.

### E03-04 — 이동·vector 반환 (필수 읽기/예측, 실행 선택)
- **실무 목적/시스템**: 버퍼 또는 메시지 소유권 이전, 반환 코드의 불필요한 이동; 모듈 M2, M6 / S24~37 / B03, B07
- 선수: unique_ptr, std::move, 반환 / 입력: Motor7, 거리4개
- 코드 읽기: L20~23 named local 반환, L28~32 이동, L33~36 결과
- 예측 질문: 이동 뒤 소유자는?; 실행 전 예상값과 이유를 기록한다.
- 작업: 수정 없음. B03 읽기/예측, B07 선택 실행. 이동 전후 소유자 그림.
- H1 이동 뒤 소유자는?
- H2 source/destination 생성 구문
- H3 값 범주 변환과 이동 생성자 분리.
```bash
src="$SRC/e03_04_move_owner.cpp"
nl -ba "$src"
# 제공 파일은 편집하지 않는다.
# 읽기 필수/실행 선택 또는 선택 실습. 실행 시 아래 명령만 사용.
# 선택 실행(B07에서 한 개만): ch08_run "$src" "E03-04"
```
- EXPECTED 완료 조건: source empty 참, dest7, destroy1, size4, first0.4.
- P04 MEASURED 요약(참고, 교육용 요약): Owner 이동·반환 확인, NRVO 횟수 미측정.
- 복구: 이동 후 빈 unique 역참조 금지. vector moved-from 항상 empty 아님.
- 제출: 예상값/이유, 자신의 결과 경로·build/run rc, 관측값/차이, TODO 변경 행(제공 코드는 관측), 자기 설명: 복사 금지·이동 허용, NRVO 가능성.

### E03-05 — weak_ptr 관찰 (선택 제공 실행)
- **실무 목적/시스템**: 콜백/관찰자가 객체 수명을 불필요하게 연장; 모듈 M6 / S24~37 / B03, B07
- 선수: shared_ptr, lock, scope / 입력: Motor7 strong 하나
- 코드 읽기: L20~23 weak, L24~29 lock, L30~32 reset
- 예측 질문: weak가 수명을 늘리나?; 실행 전 예상값과 이유를 기록한다.
- 작업: 수정 없음. strong 수를 먼저 예측.
- H1 weak가 수명을 늘리나?
- H2 lock 지역 scope
- H3 마지막 해제 뒤 결과.
```bash
src="$SRC/e03_05_weak_observer.cpp"
nl -ba "$src"
# 제공 파일은 편집하지 않는다.
# 읽기 필수/실행 선택 또는 선택 실습. 실행 시 아래 명령만 사용.
# 선택 실행(B07에서 한 개만): ch08_run "$src" "E03-05"
```
- EXPECTED 완료 조건: count1,1,2,1; lock live, destroy1, expired/empty 참.
- P04 MEASURED 요약(참고, 교육용 요약): Owner 정상/expired 확인; 실제 순환/동시성 미검수.
- 복구: lock 결과 확인 전 접근 금지. 선택 미수행 NOT_RUN.
- 제출: 예상값/이유, 자신의 결과 경로·build/run rc, 관측값/차이, TODO 변경 행(제공 코드는 관측), 자기 설명: weak/임시 strong의 역할.

### 선택 파일 자원 확인(E03-01, 필수 완료 뒤)
아래 실행은 새 CWD에서만 파일을 만들고 읽는다. 이전 경로를 삭제하지 않는다.
```bash
ch08_run "$SRC/e03_01_raii_scope.cpp" "E03-01_file" --file-demo
```
출력된 result_dir 내부 raii_file_results/normal.txt, early.txt의 한 줄을 읽기 전용으로 확인. 두 파일 lesson-record 및 정상/early 성공. 실제 학생 파일 결과는 직접 기록.
## B04 센서 다형성 — 25분
5 예측/비교+14 TODO/실행+4 소멸 해설+2 기록
완료: E04-01 제공 비교, E04-02 Imu 구현/정상 dispatch·virtual 소멸; 위험 삭제 실행 금지
### E04-01 — 비가상/가상 호출 (필수 제공 실행)
- **실무 목적/시스템**: 센서 종류별 분기와 호출 결정; 모듈 M1 / S38~45 / B04
- 선수: class, public, 상속, const& / 입력: Derived 하나, Base 참조
- 코드 읽기: L4~26 선언, L28~33 세 호출
- 예측 질문: 부모 참조가 어떤 객체를 보는가?; 실행 전 예상값과 이유를 기록한다.
- 작업: 세 결과 예측 후 수정 없이 실행.
- H1 부모 참조가 어떤 객체를 보는가?
- H2 plain과 dynamic 차이
- H3 override 계약.
```bash
src="$SRC/e04_01_dispatch_compare.cpp"
nl -ba "$src"
# 제공 파일은 편집하지 않는다.
ch08_run "$src" "E04-01"
```
- EXPECTED 완료 조건: BASE, DERIVED, DERIVED.
- P04 MEASURED 요약(참고, 교육용 요약): Owner 실제 세 호출 확인, 복사/위험 삭제 없음.
- 복구: virtual/호출 표현을 바꾸지 않는다.
- 제출: 예상값/이유, 자신의 결과 경로·build/run rc, 관측값/차이, TODO 변경 행(제공 코드는 관측), 자기 설명: 정적/동적 타입 차이.

### E04-02 — 센서 다형성/수치 vector (필수 TODO)
- **실무 목적/시스템**: 새 센서 추가 및 원문 수치 벡터 인터페이스 정합성; 모듈 M1, M2 / S38~45 / B04
- 선수: class, override, virtual destructor, vector / 입력: LiDAR 0.4,1.2,0.8,2.5 m; IMU0.2 rad
- 코드 읽기: L8~42 Sensor, L44~72 파생, L74~97 루프, L107~115 등록/pop
- 예측 질문: 새 센서를 위해 공통 루프 변경?; 실행 전 예상값과 이유를 기록한다.
- 작업: L65~67 T1 Imu read의 빈 반환을 yaw 숫자 하나로 바꿈. L111 T2 Lidar 등록 형태로 Imu 단독 소유 객체 추가. 공통 루프/단위 유지.
- H1 새 센서를 위해 공통 루프 변경?
- H2 Lidar 읽기/등록 형식
- H3 수치 한 개와 Imu 타입 등록.
```bash
src="$SRC/e04_02_sensor_polymorphism.cpp"
nl -ba "$src"
grep -nE 'TODO|ready' "$src"
# TODO 위치 확인 후 편집 (Ctrl+O, Enter, Ctrl+X)
nano "$src"
# TODO 완료 확인 후 ready=true; guard/비교 보존.
grep -nE 'TODO|ready' "$src" || true
ch08_run "$src" "E04-02"
```
- EXPECTED 완료 조건: baseline LiDAR, extended LiDAR+IMU, size4/m/distance 및 size1/rad/attitude, 각 derived→base, IMU 먼저.
- P04 MEASURED 요약(참고, 교육용 요약): Owner 정상 route label/수치/소멸 확인. 추가 분기와 실제 processor 호출 미검수.
- 복구: IMU size0이면 반환, 없으면 등록. 단위 혼합/virtual 삭제 금지.
- 제출: 예상값/이유, 자신의 결과 경로·build/run rc, 관측값/차이, TODO 변경 행(제공 코드는 관측), 자기 설명: 공통 인터페이스 유지와 metadata 의미.

## B05 템플릿 clamp — 15분
3 예측+8 TODO/실행+2 경계+2 설명
완료: int/double 및 내부/상·하한/경계 기대값 비교
### E05-01 — 템플릿 clamp (필수 TODO)
- **실무 목적/시스템**: 속도/픽셀 범위 제한 코드의 자료형별 중복; 모듈 M5 / S46~50 / B05
- 선수: if, 반환, template, optional / 입력: double 1.7,-1.4,.4,-1,1 범위 -1~1; int300,-5,120,0,255 범위0~255
- 코드 읽기: L7~13 typed, L15~21 template, L23~28 bounds, L38~61 비교
- 예측 질문: 하한보다 작으면?; 실행 전 예상값과 이유를 기록한다.
- 작업: L17~20 T1 임시 표시/반환을 하한/상한/내부 세 분기로 교체. checked guard 유지.
- H1 하한보다 작으면?
- H2 typed baseline 비교
- H3 하한·상한 검사 후 내부 반환.
```bash
src="$SRC/e05_01_template_clamp.cpp"
nl -ba "$src"
grep -nE 'TODO|ready' "$src"
# TODO 위치 확인 후 편집 (Ctrl+O, Enter, Ctrl+X)
nano "$src"
# TODO 완료 확인 후 ready=true; guard/비교 보존.
grep -nE 'TODO|ready' "$src" || true
ch08_run "$src" "E05-01"
```
- EXPECTED 완료 조건: double 1,-1,.4,-1,1; int255,0,120,0,255; equal2/invalid REJECTED/baseline 참.
- P04 MEASURED 요약(참고, 교육용 요약): Owner 정상/경계/역전 확인. 유한 같은 타입, 실제 안전 제어 아님.
- 복구: baseline false이면 비교·반환 순서. NaN/혼합 타입 확대 금지.
- 제출: 예상값/이유, 자신의 결과 경로·build/run rc, 관측값/차이, TODO 변경 행(제공 코드는 관측), 자기 설명: 템플릿 중복 제거와 clamp의 한계.

## B06 STL 센서 데이터 — 20분
4 예측+8 로그/알고리즘+5 최근값+3 기록
완료: min/count 및 map update, empty; reserve 읽기 필수, 실행 선택
### E06-01 — STL 최소/조건 개수 (필수 TODO)
- **실무 목적/시스템**: 거리 데이터 분석 및 빈 센서 프레임 처리; 모듈 M3, M5 / S51~59 / B06
- 선수: vector, iterator, lambda, pair/optional / 입력: 거리4개, 빈, 1m, 360개
- 코드 읽기: L7~21 manual, L23~29 stl, L31~40 비교, L51~62 case
- 예측 질문: 최소값은 값인가 위치인가?; 실행 전 예상값과 이유를 기록한다.
- 작업: L26 T1 최소 원소 iterator를 STL 탐색으로 구한다. L27 T2 1m 미만 개수를 STL/람다로 계산. empty guard/manual 유지.
- H1 최소값은 값인가 위치인가?
- H2 algorithm의 함수와 begin/end
- H3 double 하나 받아 bool 조건 반환.
```bash
src="$SRC/e06_01_stl_scan.cpp"
nl -ba "$src"
grep -nE 'TODO|ready' "$src"
# TODO 위치 확인 후 편집 (Ctrl+O, Enter, Ctrl+X)
nano "$src"
# TODO 완료 확인 후 ready=true; guard/비교 보존.
grep -nE 'TODO|ready' "$src" || true
ch08_run "$src" "E06-01"
```
- EXPECTED 완료 조건: main .4/2, empty ABSENT/0, boundary1/0, <=1, large .4/180; 모두 manual_equal 참.
- P04 MEASURED 요약(참고, 교육용 요약): Owner 4개 case 및 strict/비엄격 확인. 실제 무효 센서값 미검수.
- 복구: empty 역참조 금지. count0이면 placeholder/predicate, 경계1은 미만에 제외.
- 제출: 예상값/이유, 자신의 결과 경로·build/run rc, 관측값/차이, TODO 변경 행(제공 코드는 관측), 자기 설명: iterator/end, manual과 STL 비교, 미만/이하.

### E06-02 — 최신값·측정 이력 (필수 TODO)
- **실무 목적/시스템**: 이력과 최신 상태를 섞거나 없는 키 조회 시 상태가 바뀜; 모듈 M4 / S51~59 / B06
- 선수: pair, map, vector, string, iterator / 입력: battery12.2V, scan.4m, battery11.8V
- 코드 읽기: L21~28 이벤트, L29~40 조회, L41~59 컨테이너
- 예측 질문: 최신과 이력 차이?; 실행 전 예상값과 이유를 기록한다.
- 작업: L27 T1 key 최신값 갱신, history 유지. L34 T2 없는 IMU key를 삽입하지 않는 검색 iterator. 출력/end 유지.
- H1 최신과 이력 차이?
- H2 pair first/second와 검색 API
- H3 갱신과 삽입 없는 조회 구분.
```bash
src="$SRC/e06_02_latest_sensor_map.cpp"
nl -ba "$src"
grep -nE 'TODO|ready' "$src"
# TODO 위치 확인 후 편집 (Ctrl+O, Enter, Ctrl+X)
nano "$src"
# TODO 완료 확인 후 ready=true; guard/비교 보존.
grep -nE 'TODO|ready' "$src" || true
ch08_run "$src" "E06-02"
```
- EXPECTED 완료 조건: battery11.8V/scan.4m, key2/history3, IMU ABSENT/조회후2, sorted keys, set/hash2,array3,tuple battery_V/1/11.8,string 참.
- P04 MEASURED 요약(참고, 교육용 요약): Owner 최신/이력/불삽입/컨테이너 비교 확인. hash 순서·시간 미측정.
- 복구: rc1이면 키 갱신, 조회 후3이면 삽입 API 사용 여부. history 보존.
- 제출: 예상값/이유, 자신의 결과 경로·build/run rc, 관측값/차이, TODO 변경 행(제공 코드는 관측), 자기 설명: map/hash 선택, set/array/tuple/string 역할.

### E06-03 — reserve와 capacity (필수 읽기/예측, 실행 선택)
- **실무 목적/시스템**: 반복 루프 내 재할당 및 지터; 모듈 M0, M2 / S51~59 / B06, B07
- 선수: vector, loop, size/capacity / 입력: 8/360개 int 0..n-1
- 코드 읽기: L6~11 예약, L12~24 append/변화, L25~33 비교
- 예측 질문: reserve가 원소 생성?; 실행 전 예상값과 이유를 기록한다.
- 작업: 수정 없음. B06 읽기 필수, B07 선택 실행. 초기 size와 최종 size 비교.
- H1 reserve가 원소 생성?
- H2 직후 size 행
- H3 용량 내 append와 미예약 변화 비교.
```bash
src="$SRC/e06_03_vector_reserve.cpp"
nl -ba "$src"
# 제공 파일은 편집하지 않는다.
# 읽기 필수/실행 선택 또는 선택 실습. 실행 시 아래 명령만 사용.
# 선택 실행(B07에서 한 개만): ch08_run "$src" "E06-03"
```
- EXPECTED 완료 조건: initial size0, cap≥n, final n, 예약 capacity 불변, 값 동일.
- P04 MEASURED 요약(참고, 교육용 요약): Owner 미예약 4/10회, 예약 후0. event 순번이지 시간/삽입 인덱스 아님.
- 복구: resize로 바꾸지 않음. 성장 차이 환경값, RT 주장 금지.
- 제출: 예상값/이유, 자신의 결과 경로·build/run rc, 관측값/차이, TODO 변경 행(제공 코드는 관측), 자기 설명: 초기 예약의 실무 이유와 측정 한계.

## B07 — 필수 복구 또는 선택 심화 15분
먼저 B01~B06 미완료/FAIL 목록 확인, 가장 앞선 차단 문제 복구. 완료한 경우 E03-04/05/E06-03 중 하나를 실행하거나 E07 정적 해설 하나 선택. 미선택 NOT_RUN, 감점을 위해 위험 실행하지 않음. 선택 실행 시 위의 주석 처리된 해당 예제 명령 한 줄만 복사하고 맨 앞의 주석 설명을 제거한 뒤 실행한다.
### E07-01 — 누수 정적 진단 (선택 정적 분석; 실행 금지)
- **실무 목적/시스템**: 장시간 운용 중 반복 누수 위험; 모듈 M6 / S23/37 / B07
- 선수: RAII, raw owner / 입력: 단일 128B 누수 사례(정적 설명만)
- 코드 읽기: 할당→소유자 상실→정리 누락 vs RAII 모형
- 예측 질문: 누가 해제하나?; 실행 전 예상값과 이유를 기록한다.
- 작업: 소스 작성/빌드/실행 없이 누락 위치와 해결 원칙 그림. 별도 승인·도구 적격성 전 pair 모두 금지.
- H1 누가 해제하나?
- H2 소유권 끊긴 지점
- H3 관리 객체 수명과 자원 묶기.
- EXPECTED 완료 조건: 실제 진단 출력 없음, 정적 설명만.
- P04 MEASURED 요약(참고, 교육용 요약): P04 build/run NOT_RUN, 누수량 미실측.
- 복구: 정상 E03-01/02를 대체 읽기.
- 제출: 예상값/이유, 자신의 결과 경로·build/run rc, 관측값/차이, TODO 변경 행(제공 코드는 관측), 자기 설명: 누락과 해법, 미탐지 한계.

### E07-02 — 해제 후 접근 정적 분석 (선택 정적 분석; 실행 금지)
- **실무 목적/시스템**: 객체 해제 후 주소가 남은 상황; 모듈 M6 / S23/37 / B07
- 선수: 수명, observer / 입력: Motor 개념 타임라인
- 코드 읽기: 생존→마지막 접근→해제→무효 관찰
- 예측 질문: 주소가 남으면 대상 존재?; 실행 전 예상값과 이유를 기록한다.
- 작업: 코드 없이 마지막 유효 접근과 금지 지점 표시.
- H1 주소가 남으면 대상 존재?
- H2 해제 전후 구분
- H3 관찰을 생존 범위로 이동.
- EXPECTED 완료 조건: 출력/크래시/rc 예측 금지.
- P04 MEASURED 요약(참고, 교육용 요약): P04 static only, 위험 CPP 미생성/실행 NOT_RUN.
- 복구: 정상 E01-04 재독해, 위험 접근 추가 금지.
- 제출: 예상값/이유, 자신의 결과 경로·build/run rc, 관측값/차이, TODO 변경 행(제공 코드는 관측), 자기 설명: 주소와 대상 수명 차이.

## B08 — 실제 ROS2 코드 읽기(10분, S60~64/66)
5분: [A10 고정 소스](https://github.com/silverbjin/ROS2_Executor_Lab/blob/96a3986b519dcd71508ccf93af11510774f482ab/student/ch10/ws/src/ch10_topic_cpp/src/velocity_publisher.cpp) L11~17,19~33,36~40,52~57에서 배운 C++ 개념 3개를 찾아 각 행과 이유를 기록한다. 5분: 아래 upstream 하나를 골라 출처·라인·개념·사용 이유·조건/한계를 작성하고 전체 제출을 정리한다. 코드 복사/ROS 실행은 하지 않는다. 인터넷/권한 문제가 있으면 강사에게 승인된 읽기 자료를 요청하고 접근 실패는 기록한다.
R01 Publisher/Executor, R02 하드웨어 추상화 및 STL, R03 메시지/제한기. 출처는 고정 SHA 링크이며 공식 코드 자체는 이번 수업에서 실행하지 않는다.
- U01 [rclcpp/include/rclcpp/node.hpp](https://github.com/ros2/rclcpp/blob/12af10b67f47369d9aefeecec6f2b6d1df9f541b/rclcpp/include/rclcpp/node.hpp#L192-L230) L192–230; template/const&/shared_ptr — MessageT·AllocatorT·PublisherT 및 구독 생성; topic/QoS const 참조, callback forwarding reference. 생성된 endpoint 소유권을 반환. (SOURCE_READ/NOT_RUN).
- U02 [rclcpp/include/rclcpp/publisher.hpp](https://github.com/ros2/rclcpp/blob/12af10b67f47369d9aefeecec6f2b6d1df9f541b/rclcpp/include/rclcpp/publisher.hpp#L226-L277) L226–277; unique_ptr/move — 메시지 소유권 전달. intra-process 비활성 시 역참조하여 inter-process 발행; 활성 조건/구독자·buffer에 따라 move 및 shared 승격. 무복사 보장 아님. (SOURCE_READ/NOT_RUN).
- U03 [rclcpp/include/rclcpp/publisher.hpp](https://github.com/ros2/rclcpp/blob/12af10b67f47369d9aefeecec6f2b6d1df9f541b/rclcpp/include/rclcpp/publisher.hpp#L279-L308) L279–308; const&/복사 — intra-process 미사용이면 직접 inter-process 호출; 활성일 때 복제 unique_ptr 및 move. const&라고 전체 통신 복사 없음 아님. (SOURCE_READ/NOT_RUN).
- U04 [rclcpp/src/rclcpp/executor.cpp](https://github.com/ros2/rclcpp/blob/12af10b67f47369d9aefeecec6f2b6d1df9f541b/rclcpp/src/rclcpp/executor.cpp#L61-L107) L61–107; RAII/unique/shared/weak — guard shared, impl unique, shutdown callback weak.lock 조건부 접근, destructor lock_guard 및 정리. weak_ptr가 이 코드에서 순환 해결이라고 단정 금지. (SOURCE_READ/NOT_RUN).
- U05 [rclcpp/src/rclcpp/node.cpp](https://github.com/ros2/rclcpp/blob/12af10b67f47369d9aefeecec6f2b6d1df9f541b/rclcpp/src/rclcpp/node.cpp#L297-L309) L297–309; destructor/reset — node_base 사용 가능하도록 sub-interface를 명시 순서로 reset; 다른 소유자가 있으면 즉시 삭제 단정 금지. (SOURCE_READ/NOT_RUN).
- U06 [hardware_interface/include/mock_components/generic_system.hpp](https://github.com/ros-controls/ros2_control/blob/03f113af244be9309a93919b215494cf50947bfb/hardware_interface/include/mock_components/generic_system.hpp#L42-L67) L42–67; 상속/override — GenericSystem mock이 SystemInterface 구현, read/write override; write는 OK 반환, 실제 물리 장비 아님. (SOURCE_READ/NOT_RUN).
- U07 [hardware_interface/src/mock_components/generic_system.cpp](https://github.com/ros-controls/ros2_control/blob/03f113af244be9309a93919b215494cf50947bfb/hardware_interface/src/mock_components/generic_system.cpp#L197-L217) L197–217; vector/find_if/any_of — 명령 인터페이스 키로 joint 탐색, end 검사 후 distance. 일반 반복문에서 STL 전환 사례. (SOURCE_READ/NOT_RUN).
- U08 [hardware_interface/include/hardware_interface/hardware_component_interface.hpp](https://github.com/ros-controls/ros2_control/blob/03f113af244be9309a93919b215494cf50947bfb/hardware_interface/include/hardware_interface/hardware_component_interface.hpp#L620-L629) L620–629; unordered_map — 문자열 이름→InterfaceDescription 관리. 성능 실측 없음, 평균/최악 복잡도 구분. (SOURCE_READ/NOT_RUN).
- U09a [sensor_msgs/msg/LaserScan.msg](https://github.com/ros2/common_interfaces/blob/a941f14bb318d8d904505ed935ccbb97f24a70a4/sensor_msgs/msg/LaserScan.msg#L23-L30) L23–30; sequence — float32[] ranges/intensities와 범위 조건. .msg는 C++ 소스가 아님. (SOURCE_READ/NOT_RUN).
- U09b [rosidl_generator_cpp/rosidl_generator_cpp/__init__.py](https://github.com/ros2/rosidl/blob/74d03fe78bcd275d05813bd11477b5e152ab61c7/rosidl_generator_cpp/rosidl_generator_cpp/__init__.py#L105-L126) L105–126; vector 생성 — UnboundedSequence를 allocator-aware std::vector로 생성. 생성 결과의 실제 빌드/설치 헤더는 NOT_RUN. (SOURCE_READ/NOT_RUN).
- U10 [joint_limits/src/joint_saturation_limiter.cpp](https://github.com/ros-controls/ros2_control/blob/03f113af244be9309a93919b215494cf50947bfb/joint_limits/src/joint_saturation_limiter.cpp#L98-L114) L98–114; std::clamp — has_position_limits 조건에서 desired_pos를 min/max로 제한, 변경 시 기록. 교육용 단순 clamp와 전체 limiter 동일시 금지. (SOURCE_READ/NOT_RUN).
- U11 [diff_drive_controller/src/diff_drive_controller.cpp](https://github.com/ros-controls/ros2_controllers/blob/bf44820dcca609507a1e29c1af02b31e03f8c39a/diff_drive_controller/src/diff_drive_controller.cpp#L178-L179) L178–179; 실제 제어 제한 — linear/angular limiter 호출. 421–442 make_unique 생성; 고정 소스 독해만 수행. (SOURCE_READ/NOT_RUN).
LaserScan .msg와 실제 설치 헤더는 다르며 생성 헤더 실행 NOT_RUN. mock은 물리 장비 아님; publish의 무복사/limiter의 안전 보장 주장 금지.
출처 기재 양식: URL / L시작~끝 / 개념 / 왜 필요한가 / 적용 조건 및 검수 한계.
## 오류 대응 및 제출
- command not found: B00 도구 확인, 설치 권한이 없으면 강사 문의. source 없음: SRC/파일명/pwd 확인, Private 저장소 접근 시도 금지.
- 컴파일 오류: build.stderr의 첫 실제 오류와 파일/행부터 확인. 괄호·세미콜론·헤더·타입/참조 오류. build.rc가 0이 아니면 run 미시작. 기존 binary 직접 실행 금지.
- NOT_READY(rc2): 아직 완성 아님. TODO와 flag 점검. rc124/기타 nonzero는 중단하고 stderr/rc 기록, 안전하지 않은 접근 반복 금지.
- rc0이나 기대 의미와 다르면 FAIL_REVIEW. 초기값, 분기, counter 초기화, 단위, 비교 연산 확인. 주소/sizeof/성장률/float 표시 차이는 계약 조건과 구별.
- 결과 제출은 직접 만든 작업 사본의 수정 코드 또는 diff, 각 결과 폴더의 stdout/stderr/rc, 예상·관측 표와 자기 설명. 다른 사람의 로그, 계정/개인 정보, Private 자료 첨부 금지.
|ID|필수/선택|예상·이유|직접 관측|build/run rc|로그 경로|차이·복구|자기 설명|상태|
|---|---|---|---|---|---|---|---|---|
|E01-01|필수 TODO / B00 초기 제공 실행| | | | | | |미기록|
|E01-02|필수 TODO| | | | | | |미기록|
|E01-03|필수 제공 실행| | | | | | |미기록|
|E01-04|필수 제공 실행| | | | | | |미기록|
|E02-01|필수 TODO| | | | | | |미기록|
|E02-02|필수 TODO| | | | | | |미기록|
|E03-01|필수 TODO / 파일 모드 선택| | | | | | |미기록|
|E03-02|필수 TODO| | | | | | |미기록|
|E03-03|필수 TODO| | | | | | |미기록|
|E03-04|필수 읽기/예측, 실행 선택| | | | | | |미기록|
|E03-05|선택 제공 실행| | | | | | |미기록|
|E04-01|필수 제공 실행| | | | | | |미기록|
|E04-02|필수 TODO| | | | | | |미기록|
|E05-01|필수 TODO| | | | | | |미기록|
|E06-01|필수 TODO| | | | | | |미기록|
|E06-02|필수 TODO| | | | | | |미기록|
|E06-03|필수 읽기/예측, 실행 선택| | | | | | |미기록|
|E07-01|선택 정적 분석; 실행 금지| | | | | | |미기록|
|E07-02|선택 정적 분석; 실행 금지| | | | | | |미기록|
B00 결과 별도 행, B08 출처/라인/개념/이유/한계 별도 첨부. 필수 실행 및 필수 읽기/예측을 구분. 선택은 미수행 NOT_RUN. 원문 퀴즈는 접근 권한 있는 원문에서만 풀이. 25+10=35, 28 합격선은 후보 미승인; 실제 점수·학습 효과 미검수.
