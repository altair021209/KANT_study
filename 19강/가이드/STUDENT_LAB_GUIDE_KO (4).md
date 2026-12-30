# CH19 통합 훈련생 실습 가이드 R01
## SE(3)와 좌표 체인 — 손 계산에서 앵커 판정까지 (통합 3 = CH19+CH23+CH24 앞부분)

전체 360분: 강의 150분(A01~A06, 장표 S-01~S-28) + 실습 210분
(B01~B07, S-29~S-40 전환·판정·정리). Native Ubuntu 24.04,
Python 3.12, NumPy 1.26 이상, pytest 기준입니다. 워크북 2양식
(Evidence Workbook, Achievement & Learning Log)을 함께 사용합니다.
AI 협업 미션은 없습니다.

**손 계산 먼저, 코드 실행은 그 다음.** 예상값을 워크북에 먼저
적지 않으면 실행 결과를 판정으로 인정하지 않습니다. FAIL/HOLD/
NOT_RUN도 지우지 않고 남깁니다.

**규약과 경계 계약을 적을 때마다 함께 명세합니다:** T_AB =
"B의 점을 A로", p_A=T_AB@p_B, 합성 T_AC=T_AB@T_BC(오른쪽 먼저
적용), 체인 p_base=T_base_link@T_link_cam@p_cam, 점 w=1·방향
w=0(병진 미적용, 법선은 역전치 단서), 카메라 축 규약(예시
x 전방·z 상방은 ROS 광학 프레임 z 전방·x 우측·y 하방과 다름),
make_T·inv_T 입력 계약(shape·유한성·R 직교성 orth_atol=1e-8·
마지막 행 위반은 ValueError, 전제는 회전이 아닌 직교라 반사 허용),
점 (3,)·점군 (N,3) 계약(빈 점군 허용, NaN 거부), naive_gauss
dtype 보존·피벗 0 ValueError, allclose/isclose 판정(배열 == 판정
금지), pytest skip은 PASS가 아님. 시간·잔차·왕복 오차 측정은
기록·해석만 하고 방향·절대값을 판정하지 않습니다.

### 학습 목표
- LO-01 동차좌표 w=1/0·SE(3) 블록·make_T/inv_T 입력 계약을 적용
- LO-02 T_AB 합성·역변환을 앵커로 판정하고 좌표 체인·N점 벡터화를 구현
- LO-03 왕복 맹점을 순서 반례로 확인하고 카메라 축 규약·변환 출처를 구분
- LO-04 Ax=b 세 경우·가우스 소거·부분 피벗팅을 설명하고 작은 피벗 오차를 재현
- LO-05 solve 대 inv 선택과 최소자승 잔차 직교·lstsq를 판정하고 측정을 판정 분리로 기록

### 실습 210분 운영안 (강의 150분과 합쳐 전체 360분)
| 구간 | 분 | 활동 | 기록 | Zone |
|---|---:|---|---|---|
| B01 | 10 | 환경·기준값: 규약 확인, 앵커 예상값 기록 | 환경·기준값 | D+A |
| B02 | 35 | make_T/inv_T·앵커 판정: 입력 계약, 점·방향 앵커, 합성 순서 반례 | 예상/실제 대조 | A→B |
| B03 | 40 | 체인·벡터화·왕복 맹점: camera_point_to_base, N점 벡터화, 순서 반례, 오차 상대 판정 기록 | 순서 표기·판정 근거 | A→B |
| B04 | 35 | 피벗팅·최소자승: naive_gauss, ε=1e-8·float32 재현, lstsq·잔차 수직 | 오차 규모·잔차 기록 | A→B |
| B05 | 25 | 측정 기록·테스트: 시간·잔차 측정 기록(판정 분리), 제공/학생 테스트 | 측정 조건·수집 수 | A→B |
| B06 | 35 | 연습문제 30문항: L1 전원 필수, L2 수준별, L3 선택 도전 | 풀이 과정·자기 판정 | A |
| B07 | 30 | 퀴즈 5문항·Restart & Run All 재현·회고 | 퀴즈 답안·재현 기록 | A+D |

합계 210분, 강의 150분과 합쳐 360분, 휴식 별도. 시각화 실습은
선택·판정 제외(부록)이며, 포즈 표현 3종·축-각 복원·쿼터니언
생성은 통합 4에서 다룹니다. 시간이 초과되면 L2 배정과 선택
실습을 과제로 돌리고 필수 실습·L1·퀴즈·재현을 보존합니다.

## 시작
1. `CH19_Lab_WS_V2.zip`을 풀면 `ch19_ws/`가 나옵니다(노트북 포함).
2. `cd ch19_ws && bash tools/env.sh`로 Python·NumPy·pytest 버전을
   확인해 워크북에 기록합니다.
3. 검산만 보려면 `python3 src/check_demos.py --numpy-only`와
   `python3 tools/run_notebook.py`(TODO 완성 전에도 PASS가 정상).
   시간·잔차 측정은 `--timing`, 왕복 오차는 `--error-record`로만
   RECORD 출력하며 방향·절대값을 판정하지 않습니다.
4. TODO-1~3을 `src/transform.py`에, TODO-4·5를
   `src/coordinate_chain.py`에, TODO-6을
   `tests/test_se3_chain_student.py`에, TODO-7을 기록 틀에 완성하고
   노트북 `notebooks/19_se3_chain.ipynb` TODO 셀 placeholder를
   완성해 주석 assert를 풉니다. Jupyter가 없으면 .py 실행 대체
   경로를 쓰며 판정 기준은 동일합니다. pytest는 워크스페이스
   루트에서 `python3 -m pytest tests/ -v`로 실행하고, 제공 테스트
   `tests/test_se3_chain.py`(28케이스)는 판정 공개·수정 금지입니다.
   미완성 시 입력 계약 9케이스 PASS·나머지 19케이스
   NotImplementedError 실패가 정상이며, 완성 후
   `bash tools/check.sh` 전체 PASS에 도달합니다.
5. 연습문제는 `exercises/CH19_MERGE_EXERCISE_SET_STUDENT_KO.md`
   (문제+힌트 30문항)와 자율학습 부록(평가 제외 27문항).
   자기 판정 후 강사가 공개합니다.

## 판정 순서
- 변환 구현: ① 규약 명세(T_AB 방향·w 구분) ② 입력 계약 경계 확인
  ③ 점·방향 앵커 대조
- 합성·체인: ① 오른쪽 먼저 적용 순서 표기 ② 중간 좌표 단계 기록
  ③ 순서 반례와 allclose 대조 (왕복만으로 단정 금지)
- 피벗팅: ① dtype·피벗 조건 확인 ② 무피벗/피벗팅 오차 규모 기록
  ③ 작은 피벗과 악조건(cond) 구분
- 최소자승: ① 설계 행렬 열 구성 명시 ② 잔차 직교 상대 임계값 판정
  ③ rank 부족에서 정규방정식과 lstsq 구분
- 측정: ① 측정 조건 기록 ② RECORD 기록·경향 해석 ③ 방향·절대값
  판정 금지
- pytest: ① 수집 케이스 수 명시 ② 앵커·성질 분리 실행
  ③ skip은 PASS 아님
이 순서를 Evidence에 기록합니다.

## 제출
워크북 2양식, TODO 완성 코드와 노트북, 검산·pytest 로그, 퀴즈 답안,
독립 설명.
