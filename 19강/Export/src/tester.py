"""transform.py·coordinate_chain.py 함수를 터미널에서 하나씩 실행해 보는 테스터.

실행: python3 src/tester.py   (ch19_ws 폴더에서)
- 선택 줄에 "함수 [d] [기본입력 번호]"를 입력한다. 함수는 번호나 이름. q는 종료.
    1        -> 1번 함수, 값을 직접 입력
    1 d 2    -> 1번 함수, 2번 기본 입력으로 바로 실행
    1 d      -> 1번 함수, 기본 입력 3개를 모두 실행
- 기본 입력은 아래 PRESETS에서 바꿀 수 있다.
- 직접 입력할 때 값을 묻는 곳에서 그냥 Enter를 누르면 기본값을 쓴다.
- 행렬은 한 행씩 입력한다. 1행에서 아래처럼 줄여 쓸 수도 있다.
    회전 R:  z 90         -> z축 90도 회전 (각도는 도)
    변환 T:  z 90 1 0 0   -> z축 90도 회전 + 병진 (1,0,0)
             (내가 만든 make_T로 조립하므로 TODO-1 완성 후 사용 가능)
- 소스를 고치고 저장하면 테스터를 다시 켜지 않아도 반영된다.
- 정답 여부는 판정하지 않는다. 손 계산 값과 직접 비교한다.
"""
import importlib
import math
import traceback

import numpy as np

import rotation


# --- 입력 도우미 -------------------------------------------------------------

def read_line(prompt):
    return input(prompt).replace(",", " ").split()


def to_floats(words):
    """숫자 목록으로 바꾼다. 숫자가 아닌 것이 있으면 None."""
    try:
        return [float(w) for w in words]
    except ValueError:
        print("  숫자만 입력하세요.")
        return None


def read_rows(count, width, first=None):
    """width개짜리 행을 count개 채울 때까지 받는다."""
    rows = [first] if first else []
    while len(rows) < count:
        row = to_floats(read_line(f"  {len(rows) + 1}행: "))
        if row is None:
            continue
        if len(row) == width:
            rows.append(row)
        else:
            print(f"  숫자 {width}개를 입력하세요.")
    return np.array(rows)


def input_vector(name, default):
    while True:
        words = read_line(f"  {name} (숫자 3개, Enter = {default}): ")
        values = to_floats(words) if words else default
        if values is not None and len(values) == 3:
            return np.array(values, dtype=float)
        if values is not None:
            print("  숫자 3개를 입력하세요.")


def input_rotation(name, default):
    print(f"  {name}: 3x3 행렬 (1행에서 Enter = 기본값, 'z 90' = z축 90도)")
    while True:
        words = read_line("  1행: ")
        if not words:
            return np.array(default, dtype=float)
        if words[0].lower() in ("x", "y", "z"):
            values = to_floats(words[1:])
            if values is not None and len(values) == 1:
                return axis_rotation(words[0], values[0])
            print("  예: z 90")
            continue
        row = to_floats(words)
        if row is not None and len(row) == 3:
            return read_rows(3, 3, row)
        print("  숫자 3개 또는 'z 90' 형태로 입력하세요.")


def input_transform(name, default):
    print(f"  {name}: 4x4 행렬 (1행에서 Enter = 기본값, "
          "'z 90 1 0 0' = z축 90도 + 병진 (1,0,0))")
    while True:
        words = read_line("  1행: ")
        if not words:
            return np.array(default, dtype=float)
        if words[0].lower() in ("x", "y", "z"):
            values = to_floats(words[1:])
            if values is None or len(values) != 4:
                print("  예: z 90 1 0 0")
                continue
            try:
                T = load("transform").make_T(axis_rotation(words[0], values[0]),
                                             np.array(values[1:]))
            except Exception as e:
                print(f"  make_T 실행 실패: {e!r}")
                T = None
            if isinstance(T, np.ndarray) and T.shape == (4, 4):
                return T
            print("  make_T가 4x4 행렬을 주지 않아 줄여 쓰기를 못 합니다. "
                  "4개씩 직접 입력하세요.")
            continue
        row = to_floats(words)
        if row is not None and len(row) == 4:
            return read_rows(4, 4, row)
        print("  숫자 4개 또는 'z 90 1 0 0' 형태로 입력하세요.")


def input_points(name, default):
    print(f"  {name}: 한 줄에 점 하나 (첫 줄 Enter = 기본값, "
          "입력 후 Enter = 끝, 0개는 empty)")
    rows = []
    while True:
        words = read_line(f"  점 {len(rows) + 1}: ")
        if not words:
            return np.array(rows or default, dtype=float)
        if words == ["empty"] and not rows:
            return np.empty((0, 3))
        row = to_floats(words)
        if row is not None and len(row) == 3:
            rows.append(row)
        elif row is not None:
            print("  숫자 3개를 입력하세요.")


def input_system():
    """naive_gauss용 A, b, use_pivot을 받는다."""
    print("  A: n x n 행렬 (1행에서 Enter = 기본 A와 b, 1행 숫자 개수가 n)")
    row = None
    while row is None:
        words = read_line("  1행: ")
        if not words:
            break
        row = to_floats(words)
    if row is None:
        A, b = np.array(GAUSS_A, dtype=float), np.array(GAUSS_B, dtype=float)
    else:
        n = len(row)
        A = read_rows(n, n, row)
        print(f"  b: 숫자 {n}개를 한 줄로")
        b = read_rows(1, n)[0]
    if input("  float32로 계산할까요? (y / Enter = 아니오): ").strip().lower() == "y":
        A, b = A.astype(np.float32), b.astype(np.float32)
    pivot = input("  부분 피벗팅 use_pivot? (y / Enter = False): ")
    return [A, b, pivot.strip().lower() == "y"]


def axis_rotation(axis, degrees):
    return getattr(rotation, f"rot_{axis.lower()}")(math.radians(degrees))


# --- 기본값 (변환 T와 p_cam은 제공 테스트의 기준값과 같다) -------------------

C30, S30 = math.cos(math.radians(30)), math.sin(math.radians(30))
C20, S20 = math.cos(math.radians(20)), math.sin(math.radians(20))

RZ90 = [[0, -1, 0], [1, 0, 0], [0, 0, 1]]
T_A = [[0, -1, 0, 1], [1, 0, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]
T_BASE_LINK = [[C30, -S30, 0, 0], [S30, C30, 0, 0], [0, 0, 1, 0.4], [0, 0, 0, 1]]
T_LINK_CAM = [[C20, 0, S20, 0.1], [0, 1, 0, 0], [-S20, 0, C20, 0.2], [0, 0, 0, 1]]
P_CAM = [2.0, 0.4, 0.5]
POINTS = [P_CAM, [0, 0, 0], [1, 1, 1]]
GAUSS_A = [[2, 1, 1], [4, 3, 3], [8, 7, 9]]
GAUSS_B = [7, 19, 49]

# 번호: (모듈, 함수 이름, [(입력 이름, 입력받는 함수, 기본값), ...])
MENU = {
    "1": ("transform", "make_T", [("R", input_rotation, RZ90),
                                  ("t", input_vector, [1, 0, 0])]),
    "2": ("transform", "inv_T", [("T", input_transform, T_A)]),
    "3": ("transform", "naive_gauss", None),  # 입력은 input_system이 받는다
    "4": ("coordinate_chain", "compose_chain",
          [("T_base_link", input_transform, T_BASE_LINK),
           ("T_link_cam", input_transform, T_LINK_CAM)]),
    "5": ("coordinate_chain", "camera_point_to_base",
          [("p_cam", input_vector, P_CAM), ("T_base_cam", input_transform, T_A)]),
    "6": ("coordinate_chain", "camera_points_to_base",
          [("pts_cam", input_points, POINTS), ("T_base_cam", input_transform, T_A)]),
    "7": ("coordinate_chain", "camera_direction_to_base",
          [("d_cam", input_vector, [1, 0, 0]), ("T_base_cam", input_transform, T_A)]),
}
GAUSS_NAMES = ["A", "b", "use_pivot"]

# --- 테스트 모드용 기본 입력 (함수마다 3개) ------------------------------------

C40, S40 = math.cos(math.radians(40)), math.sin(math.radians(40))
RZ40 = [[C40, -S40, 0], [S40, C40, 0], [0, 0, 1]]
# x축 30도 회전 @ z축 40도 회전, 병진 (0.5, -1, 2)
T_C = [[C40, -S40, 0, 0.5],
       [C30 * S40, C30 * C40, -S30, -1],
       [S30 * S40, S30 * C40, C30, 2],
       [0, 0, 0, 1]]
T_SHIFT = [[1, 0, 0, 0], [0, 1, 0, 2], [0, 0, 1, 0], [0, 0, 0, 1]]
T_BASE_CAM = np.array(T_BASE_LINK) @ np.array(T_LINK_CAM)
SMALL_A = np.array([[1e-8, 1], [1, 1]], dtype=np.float32)
SMALL_B = np.array([1, 2], dtype=np.float32)

# 함수 이름: [(설명, [입력값, ...]), ...]
PRESETS = {
    "make_T": [
        ("z축 90도 + 병진 (1,0,0)", [RZ90, [1, 0, 0]]),
        ("z축 40도 + 병진 (1,0.6,0.3)", [RZ40, [1, 0.6, 0.3]]),
        ("반사 행렬 (직교라서 허용)", [np.diag([1, 1, -1]), [1, 0, 0]]),
    ],
    "inv_T": [
        ("z축 90도 + 병진 (1,0,0)", [T_A]),
        ("y축 20도 + 병진 (0.1,0,0.2)", [T_LINK_CAM]),
        ("x축 30도 @ z축 40도 + 병진 (0.5,-1,2)", [T_C]),
    ],
    "naive_gauss": [
        ("3x3, 피벗팅 없음", [GAUSS_A, GAUSS_B, False]),
        ("첫 피벗이 0, 피벗팅 사용", [[[0, 1], [1, 1]], [1, 2], True]),
        ("작은 피벗 float32, 피벗팅 없음 (참값 약 (1,1)과 크게 달라야 정상)",
         [SMALL_A, SMALL_B, False]),
    ],
    "compose_chain": [
        ("제공 테스트의 기준 체인", [T_BASE_LINK, T_LINK_CAM]),
        ("z축 90도 변환, y로 2 이동", [T_A, T_SHIFT]),
        ("2번의 순서를 뒤집은 것 (2번과 결과가 달라야 정상)", [T_SHIFT, T_A]),
    ],
    "camera_point_to_base": [
        ("점 (1,0,0), z축 90도 + 병진 (1,0,0)", [[1, 0, 0], T_A]),
        ("제공 테스트의 기준 점과 체인", [P_CAM, T_BASE_CAM]),
        ("원점, 기준 체인", [[0, 0, 0], T_BASE_CAM]),
    ],
    "camera_points_to_base": [
        ("점 3개, 기준 체인", [POINTS, T_BASE_CAM]),
        ("점 1개, z축 90도 + 병진 (1,0,0)", [[[1, 0, 0]], T_A]),
        ("빈 점군 (0,3)", [np.empty((0, 3)), T_A]),
    ],
    "camera_direction_to_base": [
        ("방향 (1,0,0), z축 90도 + 병진 (1,0,0)", [[1, 0, 0], T_A]),
        ("방향 (1,0,0), 기준 체인", [[1, 0, 0], T_BASE_CAM]),
        ("방향 (1,2,3), z축 90도 + 병진 (1,0,0)", [[1, 2, 3], T_A]),
    ],
}


def preset_args(func_name, index):
    """기본 입력을 새 배열로 복사한다. float32는 유지하고 정수는 float64로 바꾼다."""
    args = []
    for value in PRESETS[func_name][index][1]:
        if not isinstance(value, bool):
            value = np.array(value)
            if value.dtype != np.float32:
                value = value.astype(float)
        args.append(value)
    return args


# --- 실행 --------------------------------------------------------------------

def load(module_name):
    """저장된 최신 소스를 다시 읽는다."""
    return importlib.reload(importlib.import_module(module_name))


def show(name, value):
    if isinstance(value, np.ndarray):
        print(f"{name} (shape {value.shape}, {value.dtype}) =\n{value}")
    else:
        print(f"{name} = {value}")


def run(module_name, func_name, names, args):
    print("\n[입력]")
    for name, arg in zip(names, args):
        show(name, arg)
    print()
    try:
        result = getattr(load(module_name), func_name)(*args)
    except NotImplementedError as e:
        print(f"[미완성] {e}")
    except Exception:
        # 어느 줄에서 났는지 볼 수 있게 전체 오류를 출력한다
        print("[오류]")
        traceback.print_exc()
    else:
        show("[결과]", result)
        if result is None:
            print("-> None입니다. 함수에 return이 있는지 확인하세요.")


def main():
    np.set_printoptions(precision=8, suppress=True)
    numbers = {item[1].lower(): key for key, item in MENU.items()}
    while True:
        print("\n=== 테스트할 함수 선택 ===")
        for key, (_, func_name, params) in MENU.items():
            names = GAUSS_NAMES if params is None else [p[0] for p in params]
            print(f"{key}. {func_name}({', '.join(names)})")
        print("q. 종료")
        print("입력 형식:  1 = 직접 입력 | 1 d 2 = 기본 입력 2번 | 1 d = 기본 입력 전부")

        words = input("선택: ").lower().split()
        if words == ["q"]:
            break
        choice = numbers.get(words[0], words[0]) if words else ""
        if choice not in MENU:
            print("목록에 있는 번호나 함수 이름을 입력하세요.")
            continue
        module_name, func_name, params = MENU[choice]

        if len(words) > 1:
            count = len(PRESETS[func_name])
            valid = [str(i + 1) for i in range(count)]
            if words[1] != "d" or len(words) > 3 or (
                    len(words) == 3 and words[2] not in valid):
                print(f"형식: {words[0]} d 번호 (번호는 1~{count}, 생략하면 전부)")
                continue
            names = GAUSS_NAMES if params is None else [p[0] for p in params]
            for number in words[2:] or valid:
                index = int(number) - 1
                print(f"\n--- {func_name} 기본 입력 {number}: "
                      f"{PRESETS[func_name][index][0]} ---")
                run(module_name, func_name, names, preset_args(func_name, index))
            continue

        if params is None:
            names, args = GAUSS_NAMES, input_system()
        else:
            names = [p[0] for p in params]
            args = [reader(name, default) for name, reader, default in params]
        run(module_name, func_name, names, args)


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\n종료합니다.")
