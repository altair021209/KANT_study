"""CH19 통합 제공 테스트 (판정 공개·수정 금지) — 총 28케이스.

CH23 19케이스(점 앵커 1·방향 앵커 1·합성 순서 1·왕복 3·
역변환 성질 3·inv 일치 3·반사 허용 1·입력 계약 6) +
CH24 앞부분 8케이스(체인 앵커 1·순서 반례 1·벡터화 1·
빈 점군 1·방향 1·체인 입력 계약 3) + naive_gauss 피벗팅 1
= 28 (통합설계 §3.5, 중복 정리). 축-각·쿼터니언 케이스는
통합 4로 이동했다.
Starter 상태에서는 입력 계약 9케이스(CH23 6+체인 3) PASS,
나머지 19케이스가 전부 NotImplementedError로 실패하는 것이
정상이다. 체인 기준 변환은 make_T(TODO-1) 대신 블록 조립으로
만들어 수집 단계에서 스텁에 의존하지 않는다.
실행: 워크스페이스 루트에서 python3 -m pytest tests/ -v
(import 경로는 루트 conftest.py가 src/를 추가해 고정한다.)
기준: T_base_link=make_T(rot_z(30도),(0,0,0.4)),
T_link_cam=make_T(rot_y(20도),(0.1,0,0.2)), p_cam=(2.0,0.4,0.5)
(x 전방 예시 규약).
"""
import math

import numpy as np
import pytest

from coordinate_chain import (camera_direction_to_base,
                              camera_point_to_base,
                              camera_points_to_base, compose_chain)
from rotation import rot_x, rot_y, rot_z
from transform import inv_T, make_T, naive_gauss

H = math.pi / 2


# --- 기준 변환·체인 앵커 ----------------------------------------------------


def t_a():
    return make_T(rot_z(H), (1, 0, 0))


def t_t():
    return make_T(np.eye(3), (0, 2, 0))


TRANSFORMS = [
    ("T_a", lambda: make_T(rot_z(H), (1, 0, 0))),
    ("T_b", lambda: make_T(rot_z(math.radians(40)), (1, 0.6, 0.3))),
    ("T_c", lambda: make_T(rot_x(math.radians(30)) @ rot_z(math.radians(40)),
                           (0.5, -1, 2))),
]


def _block(R, t):
    T = np.eye(4)
    T[:3, :3] = R
    T[:3, 3] = t
    return T


T_BL = _block(rot_z(math.radians(30)), (0, 0, 0.4))
T_LC = _block(rot_y(math.radians(20)), (0.1, 0, 0.2))
P_CAM = np.array([2., 0.4, 0.5])
P_BASE = np.array([1.66229697, 1.42160782, 0.38580602])


# --- 점·방향 앵커와 합성 순서 -----------------------------------------------

def test_point_anchor():
    assert np.allclose(t_a() @ [1, 0, 0, 1], [1, 1, 0, 1], atol=1e-9)


def test_direction_anchor():
    # 방향 w=0: 병진 미적용
    assert np.allclose(t_a() @ [1, 0, 0, 0], [0, 1, 0, 0], atol=1e-9)


def test_composition_order_matters():
    left = t_a() @ t_t()
    right = t_t() @ t_a()
    assert np.allclose(left[:3, 3], [-1, 0, 0], atol=1e-9)
    assert np.allclose(right[:3, 3], [1, 2, 0], atol=1e-9)
    assert abs(np.linalg.norm(left - right) - 2.828) <= 0.001
    assert not np.allclose(left, right)


@pytest.mark.parametrize("name,make", TRANSFORMS, ids=[n for n, _ in TRANSFORMS])
def test_roundtrip_point(name, make):
    T = make()
    p = np.array([1., 2, 3, 1])
    assert np.allclose(inv_T(T) @ (T @ p), p, atol=1e-9)


@pytest.mark.parametrize("name,make", TRANSFORMS, ids=[n for n, _ in TRANSFORMS])
def test_inverse_property(name, make):
    T = make()
    assert np.allclose(inv_T(T) @ T, np.eye(4), atol=1e-9)


@pytest.mark.parametrize("name,make", TRANSFORMS, ids=[n for n, _ in TRANSFORMS])
def test_inverse_matches_numpy(name, make):
    T = make()
    assert np.allclose(inv_T(T), np.linalg.inv(T), atol=1e-9)


def test_reflection_accepted():
    # 전제는 회전이 아닌 직교: 반사(det=-1)에서도 공식 성립
    T = make_T(np.diag([1., 1, -1]), (1, 0, 0))
    assert np.allclose(inv_T(T) @ T, np.eye(4), atol=1e-9)


# --- 입력 계약 --------------------------------------------------------------

BAD_INPUTS = [
    ("scale_R", lambda: make_T(2 * np.eye(3), (0, 0, 0))),
    ("shear_R", lambda: make_T([[1., 0.5, 0], [0, 1, 0], [0, 0, 1]], (0, 0, 0))),
    ("R_shape", lambda: make_T(np.eye(2, 3), (0, 0, 0))),
    ("nan_R", lambda: make_T([[np.nan, 0, 0], [0, 1, 0], [0, 0, 1]], (0, 0, 0))),
    ("last_row", lambda: inv_T(np.array(
        [[1., 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 2]]))),
    ("scale_block", lambda: inv_T(np.diag([2., 2, 2, 1]))),
]


@pytest.mark.parametrize("name,call", BAD_INPUTS, ids=[n for n, _ in BAD_INPUTS])
def test_input_contract(name, call):
    with pytest.raises(ValueError):
        call()


# --- 좌표 체인 --------------------------------------------------------------

def test_chain_anchor():
    T = compose_chain(T_BL, T_LC)
    assert np.allclose(camera_point_to_base(P_CAM, T), P_BASE, atol=1e-9)


def test_chain_order_counterexample():
    wrong = camera_point_to_base(P_CAM, compose_chain(T_LC, T_BL))
    assert np.allclose(wrong, [1.84747497, 1.34641016, 0.52173112], atol=1e-9)
    assert abs(np.linalg.norm(wrong - P_BASE) - 0.242) <= 0.001
    assert not np.allclose(wrong, P_BASE)


def test_points_vectorized():
    T = compose_chain(T_BL, T_LC)
    pts = np.array([P_CAM, [0., 0, 0], [1., 1, 1]])
    out = camera_points_to_base(pts, T)
    loop = np.array([camera_point_to_base(x, T) for x in pts])
    assert out.shape == (3, 3) and np.allclose(out, loop, atol=1e-9)
    assert np.allclose(out[1], [0.08660254, 0.05, 0.6], atol=1e-9)


def test_empty_points():
    out = camera_points_to_base(np.empty((0, 3)), compose_chain(T_BL, T_LC))
    assert out.shape == (0, 3)


def test_chain_direction_no_translation():
    d = camera_direction_to_base([1, 0, 0], compose_chain(T_BL, T_LC))
    assert np.allclose(d, [0.81379768, 0.46984631, -0.34202014], atol=1e-9)
    assert abs(np.linalg.norm(d) - 1) <= 1e-9


@pytest.mark.parametrize("fn", [
    lambda: camera_point_to_base([1., 2], T_BL @ T_LC),
    lambda: camera_points_to_base(np.zeros((2, 2)), T_BL @ T_LC),
    lambda: compose_chain(np.diag([2., 2, 2, 1]), T_LC),
])
def test_chain_input_contract(fn):
    with pytest.raises(ValueError):
        fn()


# --- 가우스 소거 피벗팅 ------------------------------------------------------

def test_naive_gauss_pivoting():
    # 피벗 0은 ValueError, 부분 피벗팅 해 (1,1)
    with pytest.raises(ValueError):
        naive_gauss([[0., 1], [1, 1]], [1., 2], use_pivot=False)
    assert np.allclose(naive_gauss([[0., 1], [1, 1]], [1., 2],
                                   use_pivot=True), [1, 1], atol=1e-9)
