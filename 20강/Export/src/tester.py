"""axis_angle.py(TODO-5) 함수를 하나씩 실행해 보는 테스터.

실행: python3 src/tester.py   (Export 폴더에서)
- 선택 줄에 "함수 [d] [기본입력 번호]"를 입력한다. 함수는 번호나 이름. q는 종료.
    1        -> 1번 함수, 값을 직접 입력
    1 d 2    -> 1번 함수, 2번 기본 입력으로 바로 실행
    1 d      -> 1번 함수, 기본 입력 3개를 모두 실행
- 기본 입력은 아래 MENU에서 바꿀 수 있다.
- 직접 입력할 때 그냥 Enter를 누르면 1번 기본 입력의 값을 쓴다.
- 쿼터니언은 (w,x,y,z) 순서다.
- 각도 theta는 도(degree)로 입력한다. 함수에는 라디안으로 바꿔 넘긴다.
- 회전 R은 1행에서 'z 90'처럼 줄여 쓸 수 있다 (z축 90도 회전).
- 소스를 고치고 저장하면 테스터를 다시 켜지 않아도 반영된다.
- 정답 여부는 판정하지 않는다. 손 계산 값과 직접 비교한다.
"""
import importlib
import math
import traceback

import numpy as np

import rotation


# --- 입력 도우미: 각 함수는 (이름, 기본값)을 받아 값을 돌려준다 ----------------

def ask(prompt, convert, default):
    """convert가 ValueError를 내면 이유를 알리고 다시 묻는다."""
    while True:
        words = input(prompt).replace(",", " ").split()
        if not words:
            return default
        try:
            return convert(words)
        except ValueError as e:
            print(f"  다시 입력하세요: {e}")


def floats(words, count=None):
    values = [float(w) for w in words]
    if count is not None and len(values) != count:
        raise ValueError(f"숫자 {count}개가 필요합니다")
    return values


def vector(count=None):
    def read(name, default):
        size = f"숫자 {count}개" if count else "숫자 여러 개"
        return np.array(ask(f"  {name} ({size}, Enter = {default}): ",
                            lambda w: floats(w, count), default), dtype=float)
    return read


def angle(name, default):
    degrees = ask(f"  {name} (도, Enter = {math.degrees(default):g}): ",
                  lambda w: floats(w, 1)[0], None)
    return default if degrees is None else math.radians(degrees)


def rest_rows(name, first):
    rows, n = [first], len(first)
    while len(rows) < n:
        row = ask(f"  {name} {len(rows) + 1}행: ", lambda w: floats(w, n), None)
        if row is not None:
            rows.append(row)
    return np.array(rows)


def rotation_matrix(name, default):
    def convert(words):
        if words[0].lower() in ("x", "y", "z"):
            return axis_rotation(words[0].lower(), floats(words[1:], 1)[0])
        return floats(words, 3)
    first = ask(f"  {name} 1행 (Enter = 기본값, 'z 90' = z축 90도): ", convert, None)
    if first is None:
        return np.array(default, dtype=float)
    return first if isinstance(first, np.ndarray) else rest_rows(name, first)


def axis_rotation(axis, degrees):
    return getattr(rotation, f"rot_{axis}")(math.radians(degrees))


# --- 함수 목록과 기본 입력 (함수마다 3개) --------------------------------------

R_CHAIN = axis_rotation("z", 30) @ axis_rotation("y", 20)
rad = math.radians
vec3 = vector(3)

AXIS_ANGLES = [
    ("z축(길이 2) 90도", [[0, 0, 2], rad(90)]),
    ("x축 180도", [[1, 0, 0], rad(180)]),
    ("영벡터 축, 0도", [[0, 0, 0], 0.0]),
]
# (모듈, 함수 이름, [(입력 이름, 입력받는 함수), ...], [(설명, [입력값, ...]), ...])
ITEMS = [
    # TODO-5
    ("axis_angle", "axis_angle_from_rotation", [("R", rotation_matrix)], [
        ("z축 30도 @ y축 20도", [R_CHAIN]),
        ("0도 (단위행렬)", [np.eye(3)]),
        ("z축 180도 (축 부호는 어느 쪽이든 정상)", [axis_rotation("z", 180)])]),
    ("axis_angle", "quaternion_from_axis_angle",
     [("axis", vec3), ("theta", angle)], AXIS_ANGLES),
]
MENU = {str(i): item for i, item in enumerate(ITEMS, 1)}
TODO_STARTS = {"1": 5}  # 번호: TODO


def preset_value(reader, value):
    """벡터·행렬 입력만 새 float 배열로 바꾸고 나머지는 그대로 넘긴다."""
    if reader in (angle,):
        return value
    return np.array(value, dtype=float)


# --- 실행 --------------------------------------------------------------------

def load(module_name):
    """저장된 최신 소스를 다시 읽는다."""
    return importlib.reload(importlib.import_module(module_name))


def show(name, value):
    if isinstance(value, np.ndarray):
        print(f"{name} (shape {value.shape}, {value.dtype}) =\n{value}")
    elif name.endswith("theta") and isinstance(value, (int, float)):
        print(f"{name} = {value:.8g} rad ({math.degrees(value):.6g}도)")
    else:
        print(f"{name} = {value!r}")


def show_result(func_name, result):
    if func_name == "axis_angle_from_rotation" and (
            isinstance(result, tuple) and len(result) == 2):
        show("[결과] axis", result[0])
        show("[결과] theta", result[1])
        return
    show("[결과]", result)
    if result is None:
        print("-> None입니다. 함수에 return이 있는지 확인하세요.")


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
        show_result(func_name, result)


def main():
    np.set_printoptions(precision=8, suppress=True)
    numbers = {item[1]: key for key, item in MENU.items()}
    while True:
        print("\n=== 테스트할 함수 선택 ===")
        for key, (_, func_name, params, _) in MENU.items():
            if key in TODO_STARTS:
                print(f"[TODO-{TODO_STARTS[key]}]")
            print(f"{key:>3}. {func_name}({', '.join(p[0] for p in params)})")
        print("  q. 종료")
        print("입력 형식:  1 = 직접 입력 | 1 d 2 = 기본 입력 2번 | 1 d = 기본 입력 전부")

        words = input("선택: ").lower().split()
        if words == ["q"]:
            break
        choice = numbers.get(words[0], words[0]) if words else ""
        if choice not in MENU:
            print("목록에 있는 번호나 함수 이름을 입력하세요.")
            continue
        module_name, func_name, params, presets = MENU[choice]
        names = [p[0] for p in params]

        if len(words) == 1:
            args = [reader(name, default) for (name, reader), default
                    in zip(params, presets[0][1])]
            run(module_name, func_name, names, args)
            continue

        valid = [str(i + 1) for i in range(len(presets))]
        if words[1] != "d" or len(words) > 3 or (
                len(words) == 3 and words[2] not in valid):
            print(f"형식: {words[0]} d 번호 (번호는 1~{len(valid)}, 생략하면 전부)")
            continue
        for number in words[2:] or valid:
            label, values = presets[int(number) - 1]
            print(f"\n--- {func_name} 기본 입력 {number}: {label} ---")
            run(module_name, func_name, names,
                [preset_value(p[1], v) for p, v in zip(params, values)])


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\n종료합니다.")
