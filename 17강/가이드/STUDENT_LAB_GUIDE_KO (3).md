# CH17 통합 훈련생 실습 가이드 R01
## 벡터·행렬과 내적·외적 — 손 계산에서 NumPy 판정까지 (통합 1 = CH17+CH21)

전체 360분: 강의 150분(A01~A06, 장표 S-01~S-28) + 실습 210분
(B01~B07, S-29~S-40 전환·판정·정리). Native Ubuntu 24.04,
Python 3.12, NumPy 1.26 이상 기준입니다. 워크북 2양식(Evidence
Workbook, Achievement & Learning Log)을 함께 사용합니다.
AI 협업 미션은 없습니다.

**손 계산 먼저, 코드 실행은 그 다음.** 예상값을 워크북에 먼저
적지 않으면 실행 결과를 판정으로 인정하지 않습니다. FAIL/HOLD/
NOT_RUN도 지우지 않고 남깁니다.

**경계 계약을 적을 때마다 함께 명세합니다:** 영벡터·퇴화 입력은
NaN이 아닌 ValueError, eps=1e-12 스케일 단서(작은 스케일에서는
eps 조정), arccos 클립, 법선 부호 집합 {n, -n} 대조,
isclose/allclose 판정(배열 == 판정 금지).

### 학습 목표
- LO-01 벡터·기저·차원을 설명하고 좌표계를 기저 선택으로 해석
- LO-02 행렬 곱을 열 선형결합·합성으로 손 계산하고 NumPy로
  재현하며 교환법칙 반례 제시
- LO-03 내적·외적·정사영 손 계산·구현, 영벡터·평행 경계에서
  가드 계약(ValueError) 판정
- LO-04 대칭·반대칭 분해와 [a]×, 평면 법선 부호 규약 적용
- LO-05 선형독립·rank 해 판정표로 Ax=b 판정, matrix_rank의
  SVD 허용 오차 한계와 isclose/allclose 판정 설명

### 실습 210분 운영안 (강의 150분과 합쳐 전체 360분)
| 구간 | 분 | 활동 | 기록 | Zone |
|---|---:|---|---|---|
| B01 | 20 | 환경·노트북 도입: 셀 사이클, shape·dtype, 기준값 기록 | 환경·기준값 | D+A |
| B02 | 35 | 내적·각도·단위벡터 구현: dot/@ 범위, arccos 클립, 영벡터 가드 | 예상/실제 대조 | A→B |
| B03 | 40 | 외적·skew·법선·정사영: 부호 집합, 잔차 수직 판정 | 모듈 코드·판정 근거 | A→B |
| B04 | 35 | rank·det·수치 오차: 판정 한계, 시드 고정 분포, isclose | 허용 오차·분포 기록 | A→B |
| B05 | 40 | 연습문제 30문항: L1 전원 필수, L2 수준별, L3 선택 도전 | 풀이 과정·자기 판정 | A |
| B06 | 20 | 퀴즈 5문항·독립 설명 (근거 S-07·S-10·S-18·S-21·S-26·S-36) | 퀴즈 답안·설명 | A |
| B07 | 20 | Restart & Run All 재현·회고·Learning Log | 재현 기록 | D+A |

합계 210분, 강의 150분과 합쳐 360분, 휴식 별도. 시각화 실습은
선택·판정 제외 부록입니다. 시간이 초과되면 L2 배정과 분포
실험을 과제로 돌리고 필수 실습·L1·퀴즈·재현을 보존합니다.

## 시작
1. `CH17_Lab_WS_V2.zip`을 풀면 `ch17_ws/`가 나옵니다(노트북 포함).
2. `cd ch17_ws && bash tools/env.sh`로 Python·NumPy 버전을
   확인해 워크북에 기록합니다.
3. 검산만 보려면 `python3 src/check_demos.py --numpy-only`와
   `python3 tools/run_notebook.py`(TODO 완성 전에도 PASS가 정상).
4. TODO-1~6을 `src/vectors.py`와 기록 틀에 완성하고, 노트북
   `notebooks/17_vectors.ipynb` TODO 셀 placeholder를 완성해
   주석 assert를 풉니다. Jupyter가 없으면 .py 실행 대체 경로를
   쓰며 판정 기준은 동일합니다. 완성 후 `bash tools/check.sh`
   전체 PASS에 도달합니다. pytest는 통합 2에서 도입합니다.
5. 연습문제는 `exercises/CH17_MERGE_EXERCISE_SET_STUDENT_KO.md`
   (문제+힌트 30문항)와 자율학습 부록(평가 제외 20문항).
   자기 판정 후 강사가 정답을 공개합니다.

## 판정 순서
- 벡터 연산: ① shape·dtype ② 영벡터·퇴화 가드(ValueError)
  ③ allclose/isclose 대조
- 각도: ① norm 가드 ② cos를 [-1,1]로 클립 ③ arccos
- 법선: ① 일직선 퇴화 확인 ② 외적 정규화 ③ 부호 집합 대조
- rank·det: ① 정방·정확 수학 전제 ② SVD 허용 오차 한계
  ③ det 단독 판정 금지
- 재현: ① 시드 고정 ② Restart & Run All(또는 .py 전체 재실행)
이 순서를 Evidence에 기록합니다.

## 제출
워크북 2양식, TODO 완성 코드와 노트북, 검산 로그, 퀴즈 답안,
독립 설명.
