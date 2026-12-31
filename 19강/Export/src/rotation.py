"""통합 2 재사용분: 축별 회전 rot_x·rot_y·rot_z (완성본 제공).

규약: 능동 열벡터 R @ p, 오른손 규칙, 합성은 오른쪽 먼저 적용.
각도는 스칼라 실수(라디안)·유한값, 반환 shape (3,3).
배열 각도·NaN·inf는 ValueError, 비수치는 TypeError.
통합 2 모듈 전체·완성 솔루션은 포함하지 않는다(P03 레이아웃).
"""
import math

import numpy as np


# --- 입력 검증 -------------------------------------------------------------

def _angle(theta, name="theta"):
    """각도를 스칼라 실수(라디안)로 검증해 float로 반환한다."""
    if isinstance(theta, bool) or isinstance(theta, (str, bytes, complex)):
        raise TypeError(f"{name}은 스칼라 실수(라디안)여야 한다")
    if isinstance(theta, np.ndarray):
        raise ValueError(f"{name}은 스칼라여야 한다: shape {theta.shape}")
    try:
        t = float(theta)
    except (TypeError, ValueError) as e:
        raise TypeError(f"{name}은 스칼라 실수(라디안)여야 한다") from e
    if not math.isfinite(t):
        raise ValueError(f"{name}은 유한값이어야 한다: {t}")
    return t


# --- 축별 회전 행렬 --------------------------------------------------------

def rot_x(theta):
    """x축 능동 회전. Rx(90도) e_y = e_z."""
    t = _angle(theta)
    c, s = math.cos(t), math.sin(t)
    return np.array([[1., 0, 0], [0, c, -s], [0, s, c]])


def rot_y(theta):
    """y축 능동 회전. Ry(90도) e_z = e_x, Ry(90도) e_x = -e_z."""
    t = _angle(theta)
    c, s = math.cos(t), math.sin(t)
    return np.array([[c, 0, s], [0, 1., 0], [-s, 0, c]])


def rot_z(theta):
    """z축 능동 회전. Rz(90도) e_x = e_y."""
    t = _angle(theta)
    c, s = math.cos(t), math.sin(t)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])
