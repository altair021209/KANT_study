"""CH20 통합 축-각 복원 모듈 골격 (Starter).

CH24 뒷부분(axis_angle_from_rotation·quaternion_from_axis_angle)
이동분이다. 축 복원 전에 회전 검증(직교성+det=+1)을 먼저
거친다. 반사·스케일은 가짜 축-각이 나오므로 거부한다.
θ=0이면 축 미정의 (0,0,0), θ=180도이면 축 부호 임의 허용,
그 외에는 반대칭 부분으로 축 부호 쌍을 확정한다. 축만
뒤집으면 역회전이 되며 R@axis=axis는 양쪽 부호 모두
통과하므로 부호 판정에 쓸 수 없다. 쿼터니언은 (w,x,y,z),
scipy·ROS2 순서는 (x,y,z,w)다.
"""
import math

import numpy as np


# --- 입력 검증 헬퍼 (완성본 제공, 수정 불필요) ---

def _as_float_array(M, name):
    try:
        A = np.array(M, dtype=float)
    except (TypeError, ValueError) as e:
        raise ValueError(f"{name}은 실수 배열이어야 한다") from e
    if not np.all(np.isfinite(A)):
        raise ValueError(f"{name}에 유한하지 않은 값이 있다")
    return A


def _validate_rotation(R, orth_atol=1e-8):
    R = _as_float_array(R, "R")
    if R.shape != (3, 3):
        raise ValueError(f"R shape는 (3,3)이어야 한다: {R.shape}")
    err = float(np.linalg.norm(R @ R.T - np.eye(3)))
    if err > orth_atol:
        raise ValueError(
            f"R이 직교 행렬이 아니다: ||RR^T-I||={err:.3e} > orth_atol={orth_atol:.1e} "
            "(float64 계약: float32로 만든 회전은 orth_atol을 키워야 한다)")
    det = float(np.linalg.det(R))
    if abs(det - 1.0) > 1e-8:
        raise ValueError(f"R은 회전이 아니다: det={det:.6f} (반사·스케일 거부)")
    return R


def _validate_axis_theta(axis, theta):
    axis = _as_float_array(axis, "axis")
    if axis.shape != (3,):
        raise ValueError(f"axis shape는 (3,)이어야 한다: {axis.shape}")
    if isinstance(theta, bool) or isinstance(theta, (str, bytes, complex)):
        raise TypeError("theta는 스칼라 실수(라디안)여야 한다")
    if isinstance(theta, np.ndarray):
        raise ValueError(f"theta는 스칼라여야 한다: shape {theta.shape}")
    try:
        theta = float(theta)
    except (TypeError, ValueError) as e:
        raise TypeError("theta는 스칼라 실수(라디안)여야 한다") from e
    if not math.isfinite(theta):
        raise ValueError(f"theta는 유한값이어야 한다: {theta}")
    if theta != 0.0 and float(np.linalg.norm(axis)) < 1e-12:
        raise ValueError("theta!=0이면 axis 노름이 0보다 커야 한다")
    return axis, theta


# --- TODO-5: 축-각 복원·쿼터니언 생성 ---

def axis_angle_from_rotation(R, orth_atol=1e-8):
    """TODO-5: 회전 R에서 (axis, theta) 복원. theta 라디안 [0,pi].

    회전 검증(직교성+det=+1)은 헬퍼가 수행한다. theta<1e-8이면
    축 미정의 (0,0,0), 부호는 반대칭 부분으로 확정하고
    theta=180도 근처에서는 부호 임의 허용이다.
    힌트: 각도는 tr R = 1+2cosθ에서 구하고(클립 필수), 축은
    고유값 1에 대응하는 고유벡터에서 얻은 뒤 반대칭 부분
    R-R^T의 방향과 맞춰 부호를 확정한다.
    관련 슬라이드: S-21(축 복원), S-22(tr로 각도 복원),
    S-37(축-각 복원 안내).
    """
    _validate_rotation(R, orth_atol)

    c =( np.trace(R) - 1) / 2

    theta = math.acos(min(1,max(-1, c)))
    print(R)

    vals, vecs = np.linalg.eig(R)
    real_vals = vals.real

    id = np.argmin(np.abs(real_vals - 1))
    vec = vecs.T[id]

    s = np.array([R[2,1] - R[1,2], R[0,2] - R[2,0], R[1,0], R[0,1]])
    

    


    return vec, theta


    # raise NotImplementedError("TODO-5 axis_angle_from_rotation")


def quaternion_from_axis_angle(axis, theta):
    """TODO-5: 축-각에서 쿼터니언 (w,x,y,z). theta=0이면 (1,0,0,0).

    힌트: TODO-1 인코딩과 같은 반각 구조다. 축을 정규화해
    스칼라부 cos(θ/2), 벡터부 단위축·sin(θ/2)로 조립한다.
    관련 슬라이드: S-05(인코딩), S-37(쿼터니언 생성).
    """
    _validate_axis_theta(axis, theta)
    raise NotImplementedError("TODO-5 quaternion_from_axis_angle")
