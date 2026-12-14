# 프로그램의 동작

1. 프로그램 실행 요청(사용자)
2. 프로그램 정보를 읽어 메모리에 로드(OS)
3. 프로그램 코드를 가져와서 명령문을 실행(CPU)
4. 동적 메모리 할당: `heap`
5. 스택 메모리 할당: `stack`

# 포인터(원시 포인터)

> 주소를 저장하는 변수

```cpp
int *p = &a;
```

포인터 변수 `p`가 `a`를 가리킨다고 표현함.

## 참조 자료형

- 변수의 이름은 다르지만, 사실상 해당 변수와 동일하게 간주한다.
- 같은 주소를 가리키도록 하는 것으로, 포인터와 유사하다.

```cpp
int &conter = count // 사실상 counter는 count와 동일한 위치를 의미함
```

# 객체의 생성주기

- 일반적으로는 존재하는 Stack에서 메모리가 반환되면 소멸되지 않는다.
- data, bss 영역의 전역객체는 프로그램의 실행동안 유지된다.
- heap 영역의 동적할당 객체는 직접 메모리 반환까지 해야한다.

## 스마트 포인터

> 객체의 소유권에 따라 수명을 관리하거나, 객체가 아직 살아 있는지 확인할 수 있는 포인터.

객체를 소유한다는 것은 객체를 정리할 책임이 있다는 뜻이다. 소유하는 스마트 포인터가 범위를 벗어나거나 `reset()`을 호출하면 소유권을 내려놓는다. 마지막 소유자가 사라지면 객체가 자동으로 소멸한다. 이처럼 자원 관리를 객체의 수명에 연결하는 방식을 **RAII**라고 한다.

### 어떤 포인터를 사용할까?

- `std::unique_ptr`은 한 곳에서만 객체를 소유할 때 쓴다. 복사는 불가능하며 `std::move`로 소유권을 넘길 수 있다.
- `std::shared_ptr`은 여러 곳에서 객체를 함께 소유할 때 쓴다. 포인터를 복사하면 같은 객체의 소유자가 하나 늘어난다.
- `std::weak_ptr`은 `shared_ptr`이 관리하는 객체를 소유하지 않고 관찰할 때 쓴다. 객체의 수명을 늘리지 않으므로 접근하기 전에 `lock()`으로 임시 `shared_ptr`을 얻는다. 이미 소멸한 경우 빈 `shared_ptr`이 반환된다.

### 사용 예시 (C++14 이상)

모터의 제어권은 한 곳에만 두고, 센서 값은 제어 모듈과 기록 모듈이 함께 사용하는 경우다. `auto`를 쓰면 컴파일러가 초기값에서 자료형을 추론한다.

```cpp
#include <iostream>
#include <memory>
#include <utility>

struct Motor {
    int id;
    explicit Motor(int id) : id(id) {}
};

int main() {
    // 단독 소유
    auto motor = std::make_unique<Motor>(7);
    auto controller = std::move(motor);  // 이제 motor는 비어 있다.
    std::cout << controller->id << '\n';  // 7

    // 공동 소유
    auto sensor = std::make_shared<int>(42);
    auto logger = sensor;
    std::weak_ptr<int> observer = sensor;
    std::cout << sensor.use_count() << '\n';  // 2 (sensor, logger)

    // 소유하지 않고 관찰
    sensor.reset();  // logger가 값을 계속 소유한다.
    if (auto value = observer.lock()) {
        std::cout << *value << '\n';  // 42
    }  // 임시 소유자 value가 사라진다.

    logger.reset();  // 마지막 소유자가 사라져 센서 값이 소멸한다.
    if (!observer.lock()) {
        std::cout << "센서 값 없음\n";
    }
}
```

## `std::vector`

### 자체 메서드

벡터 객체에 직접 접근할 때 쓰임

#### 크기 및 용량 확인

- `v.size()`
- `v.empty()`
- `v.clear()`
- `v.resize(n)`
- `v.reserve(n)`

#### 원소 접근

- `v[i]`: 범위 체크 없음
- `v.at(i)`: 범위를 벗어나면 예외 발생
- `v.front()`: 첫 원소
- `v.back()`: 마지막 원소(= `v[v.size() - 1]`)

### 벡터 알고리즘

#### return이 이터레이터로 반환

- 최솟값/최댓값: `std::min_element / max_element`
- 특정 값 찾기: `std::find(begin, end, value)`: value가 있는지 없는지
- 조건부 찾기: `std::find_if(begin, end, [target](int x) { x <= target; })`: `[target]() {}`에 해당하는 값이 존재하는지
- 조건 개수 새기: `std::count_if(begin, end, [taget](int x) { x <= target })`: 값이 몇 개 있는지
- 정렬하기: `std::sort(begin, end, lambda)`
- 중복 제거: `std::unique(begin, end)`: 보통 `sort` 후 `v.erase`와 같이 쓰임

*이터레이터: 벡터 객체의 포인터*
