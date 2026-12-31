"""CH19 통합 동차변환 모듈 골격 (Starter).

규약(통합설계 §3, CH23 P03 승계): T_AB = "B의 점을 A로", p_A = T_AB @ p_B,
합성 T_AC = T_AB @ T_BC (오른쪽 먼저 적용). 점 w=1, 방향 w=0
(병진 미적용). 법선은 공변 벡터라 강체 변환에선 w=0 방향과
같지만 일반 아핀에선 역전치 변환이 필요하다.
inv_T 공식 [R^T, -R^T t]의 전제는 "회전"이 아닌 "직교"다
(반사 det=-1에서도 성립, 스케일·전단에서는 성립하지 않음).
입력 계약 위반은 NaN 반환이 아니라 ValueError다.
"""
import numpy as np
from rotation import rot_x, rot_y, rot_z


# --- 입력 검증 헬퍼 (제공됨, 수정 불필요) ----------------------------------

def _as_float_array(M, name):
    """실수 배열로 변환하고 유한성을 검사한다."""
    try:
        A = np.array(M, dtype=float)
    except (TypeError, ValueError) as e:
        raise ValueError(f"{name}은 실수 배열이어야 한다") from e
    if not np.all(np.isfinite(A)):
        raise ValueError(f"{name}에 유한하지 않은 값이 있다")
    return A


def _check_orth(R, orth_atol, name="R"):
    """||R R^T - I||가 orth_atol 이하인지 검사한다."""
    err = float(np.linalg.norm(R @ R.T - np.eye(3)))
    if err > orth_atol:
        raise ValueError(
            f"{name}이 직교 행렬이 아니다: ||RR^T-I||={err:.3e} > orth_atol={orth_atol:.1e} "
            "(float64 계약: float32로 만든 회전은 orth_atol을 키워야 한다)")


def _validate_make_T(R, t, orth_atol):
    """make_T 입력(R·t shape, 유한성, 직교성)을 검증한다."""
    R = _as_float_array(R, "R")
    t = _as_float_array(t, "t")
    if R.shape != (3, 3):
        raise ValueError(f"R shape는 (3,3)이어야 한다: {R.shape}")
    if t.shape != (3,):
        raise ValueError(f"t shape는 (3,)이어야 한다: {t.shape}")
    _check_orth(R, orth_atol)
    return R, t


def _validate_inv_T(T, orth_atol):
    """inv_T 입력(shape, 유한성, 마지막 행, R 블록 직교성)을 검증한다."""
    T = _as_float_array(T, "T")
    if T.shape != (4, 4):
        raise ValueError(f"T shape는 (4,4)이어야 한다: {T.shape}")
    if not np.allclose(T[3], [0, 0, 0, 1], atol=1e-9):
        raise ValueError(f"T 마지막 행은 [0 0 0 1]이어야 한다: {T[3]}")
    _check_orth(T[:3, :3], orth_atol, "T의 R 블록")
    return T


def _validate_gauss(A, b):
    """naive_gauss 입력을 검증하고 dtype 보존 규칙을 적용한다."""
    try:
        A = np.array(A)
        b = np.array(b)
    except (TypeError, ValueError) as e:
        raise ValueError("A·b는 실수 배열이어야 한다") from e
    if A.ndim != 2 or A.shape[0] != A.shape[1]:
        raise ValueError(f"A shape는 (n,n)이어야 한다: {A.shape}")
    if b.shape != (A.shape[0],):
        raise ValueError(f"b shape는 (n,)이어야 한다: {b.shape}")
    if not (np.all(np.isfinite(A.astype(float))) and np.all(np.isfinite(b.astype(float)))):
        raise ValueError("A·b에 유한하지 않은 값이 있다")

    # dtype 보존: float32 입력은 float32 소거, 정수는 float64 승격
    dtype = np.result_type(A.dtype, b.dtype, np.float32)
    if dtype == np.float16:
        dtype = np.dtype(np.float32)
    return A.astype(dtype), b.astype(dtype), dtype


#--- constant: 자주 쓰는 식을 따로 모아둔다.

pad_1 = np.array([0,0,0,1])
pad_0 = np.array([0,0,0,0])

# --- TODO: 동차변환 만들기·역변환·가우스 소거 ------------------------------

def make_T(R, t, orth_atol=1e-8):
    """TODO-1: [R t; 0 0 0 1] 4x4 동차변환을 만든다.

    R shape (3,3)·t shape (3,)·유한성·직교성(orth_atol) 검증은
    헬퍼가 수행한다. det=+1을 요구하지 않는다(반사 허용).

    힌트: 단위행렬에서 시작해 R 블록과 t 열을 제자리에 넣으면
    마지막 행 [0 0 0 1]이 그대로 유지된다.
    관련 슬라이드: S-05(SE(3) 블록 구조), S-07(점 변환).
    """
    R, t = _validate_make_T(R, t, orth_atol)

    T = np.column_stack([R, t])
    T = np.row_stack([T, pad_1])

    return T
     


    # raise NotImplementedError("TODO-1 make_T")


def inv_T(T, orth_atol=1e-8):
    """TODO-2: 역변환 [R^T, -R^T t]를 반환한다.

    T shape (4,4)·유한성·마지막 행·R 블록 직교성 검증은 헬퍼가
    수행한다. 전제는 직교이며, 근거는 속도가 아니라 구조 보존·
    직교 전제 수치 안정성이다.

    힌트: T에서 R 블록과 t 열을 꺼내 공식대로 블록을 조립한다.
    일반 역행렬(np.linalg.inv)에 기대지 않는다.
    관련 슬라이드: S-10(역변환 유도), S-35(inv_T 근거).
    """
    T = _validate_inv_T(T, orth_atol)

    #역변환 공식, R.T, -R.T t

    R = T[:3, :3]; t=T.T[-1][:-1]

    R1 = R.T ; R2 = (-1 * R.T) @ t


    S = np.column_stack([R1, R2])
    S = np.row_stack([S, pad_1])

    return S
    # raise NotImplementedError("TODO-2 inv_T")


def find_pivot(M, row, col):
    """
    만약 현재의 Pivot이 없다면, 아래를 돌면서 원하는 위치에 피벗이 존재하는 경우를 골라 row를 반환한다.
    단, 이때의 M은 transpose된 상태를 받는다.
    row: 찾아야하는 Pivot의 열, 이는 내려가며 변한다.
    col: 찾아야하는 Pivot의 행, 이는 row를 다 훑으면 내려가며 변한다.

    찾으면 row를 반환, 없으면 False를 반환한다.
    """

    M_ = M.T #애초에 Transpose된 채로 들어왔기에 원상복구시킴
 
    for i in range(col, len(M)+1):
        for j in range(row, len(M)+1):
            if M_[row][col]:
                return row
            else:
                pass

    raise ValueError("해가 존재하지 않는 행렬")



def piv2one(M, check):
    """
    이미 검사한 행에 대해서는 피벗 체크 안함!
    피벗이 0이 아니면 자신으로 나눠서 1로 만드는 함수
    """
    for i in range(len(M)):
            if check < i:
                if M[i][i]:
                    M[i] = M[i] / M[i][i]
                else:
                    raise ValueError("Pivot 없음!")
    return M



def naive_gauss(A, b, use_pivot=False):
    """TODO-3: 가우스 소거로 Ax=b를 푼다.


    dtype 보존(float32 입력은 float32 소거), 피벗이 정확히 0이면
    ValueError(NaN 반환 금지). use_pivot=True는 부분 피벗팅
    (각 단계 열 절댓값 최대 행 교환)이다.

    힌트: 첨가행렬 [A|b]를 만들어 전진 소거로 위삼각 형태로
    바꾼 뒤, 마지막 행부터 후방 대입한다. 연산마다 dtype을
    유지해야 float32 오차 재현이 깨지지 않는다.
    관련 슬라이드: S-17(가우스 소거), S-18(후방 대입),
    S-20(부분 피벗팅), S-36(작은 피벗 실습).
    """
    
    A, b, dtype = _validate_gauss(A, b)
    
    Aug = np.column_stack([A,b])
    sol = Aug
    row_chk = -1

    sol = piv2one(sol, row_chk)
    row_chk+=1


    # 증강행렬을 
    for i in range(len(A)):
        for j in range(i+1,len(A)):
                sol[j] = sol[j] - sol[i] * sol[j][i]
                piv2one(sol, row_chk)
                print(f"i={i}, j={j}")
                print("=========================")
                print(sol)
                print("=========================")
        row_chk+=1

    ans = []

    

    for i in range(len(A), -1):
        if ans is not None:
            for index, number in enumerate(ans):
                sol[i][i+index+1] = number * sol[i][i+index+1]
            pass
        sol[i][i] = sol[i][i+1] / sol[i][i]
        ans.append(sol[i][i]) #이게 가장 초기, 마지막은 항상 이렇게 구할 수 있다.
        
    return None
    # raise NotImplementedError("TODO-3 naive_gauss")
