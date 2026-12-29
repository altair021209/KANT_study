# CH18 통합 훈련생 실습 가이드 R01
## 회전 행렬과 오일러 각 — 손 계산에서 pytest 판정까지 (통합 2 = CH18+CH22)

전체 360분: 강의 150분(A01~A06, 장표 S-01~S-28) + 실습 210분
(B01~B07, S-29~S-40 전환·판정·정리). Native Ubuntu 24.04,
Python 3.12, NumPy 1.26 이상, pytest 기준입니다. 워크북 2양식
(Evidence Workbook, Achievement & Learning Log)을 함께 사용합니다.
AI 협업 미션은 없습니다.

**손 계산 먼저, 코드 실행은 그 다음.** 예상값을 워크북에 먼저
적지 않으면 실행 결과를 판정으로 인정하지 않습니다. FAIL/HOLD/
NOT_RUN도 지우지 않고 남깁니다.

**규약과 경계 계약을 적을 때마다 함께 명세합니다:** 능동 열벡터
R@p, 오른손 규칙, 합성은 오른쪽 먼저 적용, 오일러 ZYX
(R=Rz(yaw)·Ry(pitch)·Rx(roll)), 스칼라 각도 계약(배열·NaN·inf는
ValueError, 비수치는 TypeError), 직교+det 결합 판정(det·직교 단독
금지), 재직교화 임계값 오차 노름 1e-12, Gram-Schmidt 퇴화 가드,
allclose/isclose 판정(배열 == 판정 금지), pytest skip은 PASS가 아님.

### 학습 목표
- LO-01 선형변환·대표 변환·det 기하 의미를 설명하고 특이점을 rank로 판정
- LO-02 2D→3D 축별 회전을 유도·구현하고 능동/수동 회전을 구분
- LO-03 합성 순서와 오일러 ZYX 규약을 명세하고 짐벌락 rank 상실을 설명
- LO-04 직교·det로 SO(3)를 판정하고 누적 오차 노름·Gram-Schmidt 전제를 적용
- LO-05 성질 테스트 맹점을 설명하고 앵커·축 보존·순서 반례 pytest를 설계

### 실습 210분 운영안 (강의 150분과 합쳐 전체 360분)
| 구간 | 분 | 활동 | 기록 | Zone |
|---|---:|---|---|---|
| B01 | 15 | 환경·기준값: 노트북↔모듈↔테스트 왕복, 앵커 손 계산 기준값 | 환경·기준값 | D+A |
| B02 | 35 | 축별 회전 구현: rot_x/y/z, Ry 부호 도출, 스칼라 각도 계약 | 예상/실제 대조 | A→B |
| B03 | 25 | 합성 순서·역회전: 순서 반례, euler_zyx, is_rotation_matrix | 순서 표기·판정 근거 | A→B |
| B04 | 30 | 누적 오차·재직교화: 오차 노름 정량 기록, 임계값 판정, Gram-Schmidt | 노름·임계값 기록 | A→B |
| B05 | 40 | pytest 맹점·앵커: 제공 테스트 48케이스, 학생 테스트 작성 | 수집 수·판정 근거 | A→B |
| B06 | 35 | 연습문제 30문항: L1 전원 필수, L2 수준별, L3 선택 도전 | 풀이 과정·자기 판정 | A |
| B07 | 30 | 퀴즈 5문항·Restart & Run All 재현·회고 | 퀴즈 답안·재현 기록 | A+D |

합계 210분, 강의 150분과 합쳐 360분, 휴식 별도. 시각화 실습은
선택·판정 제외, 로드리게스는 선택, scipy는 해설 한정·평가 제외입니다.
시간이 초과되면 L2 배정과 선택 실습을 과제로 돌리고 필수 실습·
L1·퀴즈·재현을 보존합니다.

## 시작
1. `CH18_Lab_WS_V2.zip`을 풀면 `ch18_ws/`가 나옵니다(노트북 포함).
2. `cd ch18_ws && bash tools/env.sh`로 Python·NumPy·pytest 버전을
   확인해 워크북에 기록합니다.
3. 검산만 보려면 `python3 src/check_demos.py --numpy-only`와
   `python3 tools/run_notebook.py`(TODO 완성 전에도 PASS가 정상).
4. TODO-1~3을 `src/rotation.py`에, TODO-4·5를
   `tests/test_rotation_student.py`에, TODO-6을 기록 틀에 완성하고
   노트북 `notebooks/18_rotation.ipynb` TODO 셀 placeholder를
   완성해 주석 assert를 풉니다. Jupyter가 없으면 .py 실행 대체
   경로를 쓰며 판정 기준은 동일합니다. pytest는 워크스페이스
   루트에서 `python3 -m pytest tests/ -v`로 실행하고, 제공 테스트
   `tests/test_rotation.py`(48케이스)는 판정 공개·수정 금지입니다.
   완성 후 `bash tools/check.sh` 전체 PASS에 도달합니다.
5. 연습문제는 `exercises/CH18_MERGE_EXERCISE_SET_STUDENT_KO.md`
   (문제+힌트 30문항)와 자율학습 부록(평가 제외 20문항).
   자기 판정 후 강사가 공개합니다.

## 판정 순서
- 회전 구현: ① 규약 명세(능동·오른손·순서) ② 앵커·축 보존 대조
  ③ 직교+det 결합 판정
- 합성: ① 오른쪽 먼저 적용 순서 표기 ② 중간 벡터 단계 기록
  ③ 순서 반례와 allclose 대조
- 누적 오차: ① 오차 노름 정량 기록 ② 임계값 1e-12 판정
  ③ allclose 기본값 판정과 구분
- 재직교화: ① 퇴화·det 부호 전제 확인 ② Gram-Schmidt 적용
  ③ 복구 오차 재측정
- pytest: ① 수집 케이스 수 명시 ② 앵커·성질 분리 실행
  ③ skip은 PASS 아님
이 순서를 Evidence에 기록합니다.

## 제출
워크북 2양식, TODO 완성 코드와 노트북, 검산·pytest 로그, 퀴즈 답안,
독립 설명.
