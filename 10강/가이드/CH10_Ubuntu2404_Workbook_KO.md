# 10강 실습 워크북 | ROS 2 토픽으로 속도 메시지 주고받기

**학생용 · 네이티브 Ubuntu Desktop 24.04 LTS · ROS 2 Jazzy · Python과 C++ · 실습 180분**

첫 성공 기준은 B 창에 전진 값 `0.2`가 한 번 보이는 것입니다. 이후 Python으로 초당 20번 발행하도록 타이머를 설정하고, 구독자를 하나 더 연결한 뒤 통신이 끊긴 원인을 찾습니다. 실제 로봇이나 Gazebo, GPU는 필요하지 않습니다.

| 내 상황 | 시작할 곳 |
|---|---|
| Ubuntu 24.04를 설치한 PC | 1절부터 진행합니다. |
| 이미 Jazzy가 설치된 PC | 1절과 2절을 읽고 3.1 검사에서 READY가 보이면 4절로 갑니다. |
| 이미 실습 폴더가 있습니다 | 5절에서 폴더를 확인하고 부록 B의 재개 절차를 따릅니다. |
| GitHub 원본만 받았습니다 | 1절의 수업용 ZIP도 받으세요. 두 파일의 차이는 부록 A에서 설명합니다. |

> 실제 로봇 및 제어망을 분리하고 다른 실습과 Gazebo를 종료하세요. 이 수업은 한 PC에서 전용 도메인 94와 로컬 통신을 사용합니다. 실습 토픽을 실제 장비의 `/cmd_vel`로 바꾸지 마세요.

## 1. 수업용 파일 다운로드

PC에 직접 설치한 **Ubuntu Desktop 24.04 LTS**에서 진행합니다. Ubuntu를 이미 설치했다면 운영체제 설치 파일을 다시 받을 필요가 없습니다. OS가 없다면 [Ubuntu 24.04 배포 페이지](https://releases.ubuntu.com/24.04/)에서 해당 PC에 맞는 데스크톱 이미지를 확인하세요. 이 실습은 Ubuntu 로그인 이후부터 시작합니다. 기존 디스크를 지우거나 재설치하는 절차는 포함하지 않습니다.

1. Ubuntu 브라우저에서 이 워크북을 받은 수업 자료실 또는 대화를 엽니다. **CH10_Native.zip**을 클릭한 다음 다운로드를 선택합니다. 이 파일에 워크북, 강의록, Python·C++ 소스, 실행 도구, 기록지가 들어 있습니다. 관리자용 계정이나 GitHub 로그인은 필요 없습니다.
2. 브라우저에서 **Ctrl+J**를 누릅니다. 다운로드가 끝나면 파일 옆의 폴더 아이콘을 눌러 저장 위치를 엽니다. 한국어 PC에서는 보통 ‘다운로드’, 영어 PC에서는 ‘Downloads’입니다.
3. ZIP을 한 번 클릭하고 **Ctrl+C**를 누릅니다. 파일 관리자 왼쪽의 **홈**을 선택하고 **Ctrl+V**로 붙여넣습니다. 이미 홈에 있다면 이 단계를 생략하세요. 이후 명령은 홈 바로 아래에서 ZIP을 찾습니다.
4. 파일 이름에 (1)이 붙었다면 기존 파일과 구별한 뒤 **F2**로 이번 파일의 이름을 `CH10_Native.zip`으로 맞춥니다. 같은 이름의 기존 파일을 덮어쓰지 마세요. 압축은 4절에서 풉니다.
5. Markdown은 Ubuntu 텍스트 편집기에서 열면 됩니다. VS Code가 있다면 Ctrl+Shift+V로 미리 볼 수 있습니다. ZIP에서 이 문서를 이미 꺼냈다면 4절에서 중복으로 풀지 마세요.

**세 가지 파일을 구분하세요.** 수업용 ZIP에는 처음부터 작성할 빈칸이 있습니다. GitHub 원본은 비교 자료로 사용합니다. 정답이 들어 있는 CH10_Answer.zip은 실습을 마친 뒤 별도 폴더에서 실행합니다.

## 2. Ubuntu 터미널 사용법

**Ctrl+Alt+T**를 누르세요. 열리지 않으면 활동 화면에서 ‘터미널’을 검색합니다. Bash 창의 사용자명과 컴퓨터 이름은 PC마다 다릅니다.

```bash
cd "$HOME"
pwd
ls -lh CH10_Native.zip
```

- 터미널에서 붙여넣기는 **Ctrl+Shift+V**입니다. Enter로 실행합니다. 명령 앞의 달러 표시나 코드 블록의 울타리는 입력하지 않습니다.
- `cd`는 폴더 이동, `pwd`는 현재 위치 확인, `ls`는 파일 확인입니다. `$HOME`은 내 홈 폴더이고 `~`도 같은 위치를 가리킵니다.
- 예를 들어 `/home/minsu` 아래에 ZIP 파일명이 보여야 합니다. `No such file or directory`가 보이면 1절 3~4단계를 확인하세요.
- `sudo`가 비밀번호를 물으면 현재 Ubuntu 사용자의 암호를 입력하고 Enter를 누릅니다. 입력 중 글자가 보이지 않는 것이 정상입니다. 관리자 권한이 없는 교육용 PC에서는 담당자에게 3.2 설치를 요청합니다.
- 여러 줄이 소괄호로 묶인 블록은 한 번에 복사합니다. 오류가 나면 해당 블록에서 멈춥니다. 괄호 안에서 바꾼 폴더와 환경은 바깥 창에 남지 않습니다.

## 3. ROS 2와 개발 도구 준비

### 3.1 먼저 설치 여부를 검사합니다

Ctrl+Alt+T를 눌러 새 창을 엽니다. 아래 블록의 내용만 복사합니다. Ubuntu 터미널에서는 보통 **Ctrl+Shift+V**로 붙여넣고 Enter로 실행합니다.

```bash
(
  set +u
  set -e
  . /etc/os-release
  echo "$PRETTY_NAME"
  test "$ID" = ubuntu && test "$VERSION_ID" = 24.04 || { echo 'Ubuntu 24.04에서 시작하세요'; exit 1; }
  test -f /opt/ros/jazzy/setup.bash || { echo 'Jazzy 미설치 → 3.2'; exit 1; }
  source /opt/ros/jazzy/setup.bash
  echo "$ROS_DISTRO"
  for c in ros2 colcon g++ cmake unzip nano python3; do
    command -v "$c" || { echo "도구 누락 $c → 3.2"; exit 1; }
  done
  python3 -c 'import rclpy; from geometry_msgs.msg import Twist; from std_msgs.msg import Int64'
  for p in rclcpp ament_cmake ros2topic ros2run; do ros2 pkg prefix "$p"; done
  echo 'READY'
)
```

**마지막 줄이 READY이면 4절로 갑니다.** OS가 다르면 여기서 멈춥니다. Ubuntu 24.04인데 패키지가 없으면 3.2를 실행합니다. 가상환경이나 Conda가 켜졌다면 먼저 일반 Ubuntu 터미널로 돌아오세요.

### 3.2 새 PC용 설치 블록

인터넷과 Ubuntu 관리자 권한이 필요합니다. 새 Ubuntu 24.04에서 사용하는 절차입니다. ROS 저장소가 이미 수동 등록된 PC에서 서명 키 충돌이 나타나면 저장소를 임의로 삭제하지 말고 오류를 기록하세요. 아래는 공식 설치 절차를 CLI 수업에 맞춰 구성한 것입니다. `sudo`는 시스템에 패키지를 설치할 권한을 요청합니다. 비밀번호는 Ubuntu에서 만든 것을 사용합니다.

```bash
(
  set +u
  set -eo pipefail
  . /etc/os-release
  [[ "$ID" == ubuntu && "$VERSION_ID" == 24.04 ]] || { echo 'Ubuntu 24.04 전용'; exit 1; }
  sudo -v
  sudo apt-get update
  sudo apt-get install -y ca-certificates curl locales software-properties-common git unzip nano build-essential cmake
  if [[ "$(locale charmap)" != UTF-8 ]]; then
    sudo locale-gen en_US.UTF-8
    sudo update-locale LANG=en_US.UTF-8
    export LANG=en_US.UTF-8
  fi
  sudo add-apt-repository -y universe
  if ! dpkg-query -W -f='${Status}' ros2-apt-source 2>/dev/null | grep -q 'install ok installed'; then
    tmp=$(mktemp -d)
    ver=$(curl -fsSL -o /dev/null -w '%{url_effective}' https://github.com/ros-infrastructure/ros-apt-source/releases/latest | awk -F/ '{print $NF}')
    test -n "$ver"
    curl -fsSL "https://github.com/ros-infrastructure/ros-apt-source/releases/download/$ver/ros2-apt-source_$ver.noble_all.deb" -o "$tmp/ros2-apt-source.deb"
    sudo dpkg -i "$tmp/ros2-apt-source.deb"
  fi
  sudo apt-get update
  sudo apt-get install -y ros-jazzy-ros-base ros-dev-tools ros-jazzy-geometry-msgs ros-jazzy-std-msgs ros-jazzy-rclcpp ros-jazzy-rclpy ros-jazzy-ament-cmake ros-jazzy-ros2topic ros-jazzy-ros2run ros-jazzy-ros2node
  source /opt/ros/jazzy/setup.bash
  ros2 pkg prefix geometry_msgs
  command -v colcon
  echo "설치 단계 완료 $ROS_DISTRO"
)
```

설치 후 새 Ubuntu 창에서 **3.1을 다시 실행**합니다. 마지막 줄이 READY인지 확인하세요. 시스템 전체 업그레이드는 이 블록에서 수행하지 않습니다. 패키지 의존성 오류가 나면 부록 B를 참고합니다.

## 4. 압축 풀기

### 4.1 홈에 복사한 파일 검사와 압축 해제

아래 블록은 압축 파일의 손상 여부를 확인한 후 홈에 풉니다. 기존 폴더가 있으면 보존하고 중지합니다. 파일 관리자로 이미 풀었다면 5절에서 폴더 위치부터 확인하세요.

```bash
(
  set -e
  cd "$HOME"
  unzip -tq CH10_Native.zip
  test ! -e CH10_Native || { echo '기존 폴더 보존. 5절로 이동'; exit 1; }
  unzip -q CH10_Native.zip
  cd CH10_Native
  sha256sum --quiet -c SHA256SUMS
  ls lab.sh REPORT.md base/ws/src
  bash lab.sh help
)
```

**성공 기준**　마지막에 `setup check build listen send ...`가 보입니다. `sha256sum`은 동봉한 파일 목록과 내용이 맞는지 검사합니다. 오류가 나오면 빌드하기 전에 배포 파일을 다시 확인하세요.

### 4.2 폴더 구성

| 파일 또는 폴더 | 사용 시점 |
|---|---|
| CH10_Lecture_KO.pdf | 강의 슬라이드 35장. 본문의 번호는 슬라이드 상단의 표기입니다. |
| lab.sh | 환경 준비와 실행을 담당하는 도구입니다. 명령은 항상 실습 폴더 안에서 실행합니다. |
| base/ws/src | 실습 시작 코드입니다. 원본은 그대로 둡니다. |
| work/src | B00 setup 후 생깁니다. 여기 있는 코드만 수정합니다. |
| results/REPORT.md | B00에서 생성하는 개인 기록지입니다. |
| queue_demo.py | 300 ms 동안 도착한 메시지의 대기 순서를 보여 주는 모형입니다. |

## 5. 터미널 네 개 준비하기

처음에는 D만 열고, B00 첫 수신 직전에 A와 B를 엽니다. C는 B03에서 엽니다. Ubuntu에서는 Ctrl+Alt+T로 창을 더 엽니다.

**새 창마다 아래 세 줄을 가장 먼저 실행합니다.** 앞에서 소괄호 안에 실행했던 `cd`는 블록 밖에 남지 않습니다.

```bash
cd "$HOME/CH10_Native"
pwd
ls lab.sh
```

끝에 `/CH10_Native`과 `lab.sh`가 보이면 맞습니다. A, B, C, D는 창 이름입니다. 명령 앞에 입력하지 않습니다.

| 창 | 역할 | 계속 켜 놓는 예 |
|---|---|---|
| A | 발행자, 메시지를 보내는 프로그램 | `bash lab.sh pub` |
| B | 첫 번째 구독자, 받은 값을 출력하는 프로그램 | `bash lab.sh sub` |
| C | 두 번째 구독자 | `bash lab.sh second` |
| D | 소스 편집, 빌드, 연결과 기록 확인 | `bash lab.sh info` |

- **Ctrl+C**는 현재 창에서 실행 중인 프로그램을 끝냅니다. 명령을 실행한 창에 입력 표시가 돌아오지 않으면 그 창은 그대로 두고 다음 창으로 옮깁니다.
- **빌드**는 소스를 실행할 수 있도록 준비하는 과정입니다. `setup`은 처음 한 번만, 수정한 뒤에는 `build`를 씁니다. `sudo`로 실습 명령을 실행하지 마세요.
- 실습 단계는 B00부터 B06까지입니다. 창 이름 B와 단계 번호 B02를 구분하세요. 문서에서 **Ctrl+F**로 검색하세요.

## B00 / 시작하기 — 속도 메시지 한 건부터 시작합니다

강의 3시간과 실습 3시간 중 실습 시간에 사용할 워크북입니다. 한 번에 한 창에서 한 블록씩 실행하세요.

### 1 D에서 처음 한 번 빌드합니다

```bash
bash lab.sh setup
```

setup은 환경과 빈 ROS 그래프를 확인한 뒤 작업 사본을 빌드합니다. **ADMITTED**와 **BUILD OK**를 확인합니다.

> **확인**　실제 로봇과 제어망을 분리하고 Gazebo를 종료한 전용 환경에서 시작합니다. 다른 작업이 보이거나 DENIED가 뜨면 진행을 멈추세요. 다른 사람의 프로세스를 종료하지 않습니다.

### 2 창과 폴더의 역할을 구분합니다

| 구분 | 실습에서 할 일 |
| --- | --- |
| A, B | A가 보내고 B가 받습니다. 지금은 D만 열어 둡니다. |
| C, D | C는 두 번째 구독자입니다. D에서는 빌드하고 결과를 관찰합니다. |
| base / work | base는 원본입니다. setup이 만든 work/src 아래만 수정합니다. |
| results | REPORT.md에 기록합니다. 실행마다 별도 폴더에 로그가 생깁니다. |

### 3 180분 실습 계획

| 첫 60분 | 다음 60분 | 마지막 60분 |
| --- | --- | --- |
| B00 준비 20분<br>B01 발행 40분 | B02 구독 35분<br>B03 다중 구독 25분 | B04 진단 25분<br>B05 비교 25분, B06 제출 10분 |

최초 설치와 휴식은 별도입니다. B05의 15분은 필수 실습을 보완하거나 선택 실험에 씁니다. D에서 `nano results/REPORT.md`를 열어 퀴즈의 첫 답을 적습니다. Ctrl+O, Enter로 저장하고 Ctrl+X로 닫습니다.

## B00 / 첫 수신 — B가 기다릴 때 A가 한 건을 보냅니다

같은 실습 폴더에서 새 터미널 A와 B를 엽니다. 각 창에서 ls lab.sh로 위치를 확인하세요.

**먼저 A와 B 창을 5절대로 엽니다.** 아래 예상 출력은 읽기만 하세요.

### 1 B에서 먼저 기다립니다

```bash
bash lab.sh listen
```

구독자가 첫 메시지를 기다립니다. 아무것도 출력되지 않아도 창을 닫지 않습니다. 60초 안에 A를 실행하세요. 시간이 지났다면 B부터 다시 실행합니다.

### 2 A에서 보냅니다

```bash
bash lab.sh send
```

A는 연결할 구독자를 기다린 뒤 한 건을 보냅니다. B에 아래 값이 나타나는지 봅니다. 아래 두 줄은 주요 필드를 줄여 쓴 예상 출력입니다.

```text
linear:  {x: 0.2, y: 0.0, z: 0.0}
angular: {x: 0.0, y: 0.0, z: 0.0}
```

A가 전진 값만 지정했기 때문에 회전 값은 0입니다. 메시지 한 건을 받으면 B도 끝납니다. 두 창에서 입력 표시가 돌아오는지 확인하세요.

### 3 방금 명령의 뜻을 알아봅니다

| 도구 안의 명령 | 의미 |
| --- | --- |
| ros2 topic echo … --once | B가 해당 토픽에서 한 건을 받고 종료합니다. |
| ros2 topic pub --once … | A가 CLI에서 직접 메시지 한 건을 보냅니다. |
| geometry_msgs/msg/Twist | 직선 속도와 회전 속도를 함께 담는 양식입니다. |

### 4 D에서 아직 작성하지 않은 프로그램을 확인합니다

```bash
bash lab.sh pub
bash lab.sh sub
```

각 명령이 NOT_READY로 끝나는 것이 이 단계의 예상 결과입니다. CLI 실험은 성공했어도 Python 파일에는 작성할 부분이 남아 있습니다. package not found가 뜨면 참고 절을 봅니다.

> **확인**　lab.sh는 매번 환경을 불러옵니다. ros2를 직접 입력할 때만 B04의 환경 설정을 먼저 실행하세요.

- [ ] **기록**　B가 받은 전진 값 __________ 회전 값 __________ 두 값의 단위 __________

## B01 / 발행자 작성 — 50 ms마다 보낼 값을 채웁니다

워크북의 수정 대상은 work의 Python 파일입니다. 원본과 계측 코드는 그대로 둡니다.

> **코드 읽기**　self는 지금 사용하는 노드 자신입니다. Twist는 속도를 담는 메시지 형식이고 msg는 이번에 보낼 한 건입니다. TOPIC에는 실습 채널 이름이 들어 있습니다. tick은 타이머가 부르는 함수입니다. 아래 Python 코드는 터미널이 아닌 편집기에서 작성합니다.

### 1 D에서 발행자 파일을 엽니다

```bash
nano work/src/ch10_topic_py/ch10_topic_py/velocity_publisher.py
```

nano에서 Ctrl+W로 TODO를 찾습니다. 기존 줄을 바꿀 때 왼쪽 들여쓰기를 유지합니다. 저장은 Ctrl+O, Enter입니다. Ctrl+X를 누르면 편집기를 나갑니다.

### 2 위에서 아래로 다섯 표시를 확인합니다

| 표시 | 현재 코드와 수정할 동작 |
| --- | --- |
| P1 | self.pub = None의 오른쪽을 발행자 생성 호출로 바꿉니다. 타입은 Twist, 이름은 TOPIC, 깊이는 10입니다. |
| P2 | self.timer = None의 오른쪽에 타이머를 만듭니다. 주기는 초 단위입니다. tick을 함수 자체로 넘깁니다. |
| P3 | 기존 msg = Twist() 아래에서 linear.x는 0.2, angular.z는 0.1로 설정합니다. |
| P4 | raise NotImplementedError 줄을 이 메시지를 발행하는 한 줄로 바꿉니다. 그 아래 trace.emit은 유지합니다. |
| P5 | P1–P4를 확인한 뒤 main의 raise SystemExit 줄만 삭제합니다. run_node는 유지합니다. |

### 3 막힐 때는 함수 모양을 확인합니다

다음은 빈칸이 있는 연습 틀입니다. 대괄호 부분을 채우고, 파일 전체를 이 예시로 덮어쓰지 마세요. 강의록 11–14장을 함께 봅니다.

```python
self.pub = self.create_publisher([타입], [이름], [깊이])
self.timer = self.create_timer([초], [나중에 부를 함수])
self.pub.publish([메시지])
```

**한 단계 더 힌트**　P1에서 대괄호 세 자리를 순서대로 `Twist`, `TOPIC`, `10`으로 교체합니다. P2는 `0.05`와 `self.tick`을 씁니다. P3은 기존 `msg = Twist()` 바로 아래에 같은 들여쓰기로 두 줄을 추가합니다.

```python
msg.linear.x = 0.2
msg.angular.z = 0.1
```

P4는 위에서 채운 `msg`를 publish에 전달합니다. P5까지 마친 후 저장하세요. 코드에 대괄호를 남기지 않습니다.

### 4 저장한 뒤 D에서 다시 빌드합니다

```bash
bash lab.sh build
```

> **확인**　BUILD OK가 보이면 B01 발행 확인으로 넘어갑니다. 빌드 성공만으로 콜백이 정상이라고 판단할 수 없습니다.

- [ ] **기록**　0.05초마다 보내면 초당 __________건 발행 깊이 10은 무엇을 뜻하나요?

## B01 / 발행 확인 — 목표와 실제 측정값을 나눠 적습니다

A가 발행하는 동안 D에서 관찰합니다. 수신자가 아직 없어도 A의 타이머는 실행될 수 있습니다.

### 1 A에서 발행을 시작하고 계속 둡니다

```bash
bash lab.sh pub
```

기록 경로만 보이고 입력 표시가 돌아오지 않아도 정상일 수 있습니다. 오류로 끝나면 P1~P5와 마지막 오류 줄을 확인합니다.

### 2 D에서 한 줄씩 확인합니다

```bash
bash lab.sh info
bash lab.sh echo
bash lab.sh hz
```

| 확인한 항목 | 예상하는 모습 | 어떤 근거인가요? |
| --- | --- | --- |
| info | Publisher count: 1 | 발행자가 그래프에 보입니다. |
| echo | x가 0.2, 각속도 z가 0.1 | 관찰자가 실제 값을 받았습니다. |
| hz | average rate가 20 근처 | D가 받은 빈도입니다. 약 12초 뒤 끝납니다. |

발견에 시간이 걸릴 수 있습니다. 발행자 수가 0이면 잠시 뒤 info부터 다시 확인하세요. 계속 0이면 다음 단계로 넘어가지 말고 참고 절을 봅니다.

### 3 A에서 Ctrl+C를 누르고 D에서 측정합니다

```bash
bash lab.sh stats
```

최근 A의 발행 함수 반환 기록을 분석합니다. count가 180 이상이어야 하며 모든 값이 맞고 발행 빈도가 18~22 Hz이면 기존 분석기의 pass_가 true입니다. 이 범위는 이 실습의 기준입니다.

예를 들어 기록 201건이 정확히 10초에 걸쳐 있다면 간격은 200개입니다. 200 ÷ 10 = 20 Hz입니다. 수신 기록으로 이 계산을 대신하지 않습니다.

> **확인**　표본이 모자라면 A를 다시 실행하고 15초 이상 둔 후 종료합니다. stats를 다시 실행하세요. 첫 시도 기록도 보존됩니다.

- [ ] **기록**　D의 average rate ______ A의 publish_hz ______ median_interval_ms ______

## B02 / 구독자 작성과 재시작 — A를 멈춰도 B는 계속 기다릴까요?

A의 발행을 멈춘 상태에서 시작합니다. 한 번 실행한 B는 관찰을 끝낼 때까지 그대로 둡니다.

> on_cmd는 메시지가 도착하면 실행기가 호출할 함수입니다. 로그 예시의 변수1, 변수2는 실제 필드 이름으로 바꾸세요. 텍스트 앞의 f는 중괄호 안의 식을 계산해서 출력하라는 뜻입니다.

### 1 D에서 구독자 파일을 엽니다

```bash
nano work/src/ch10_topic_py/ch10_topic_py/velocity_subscriber.py
```

| 표시 | 수정할 동작 |
| --- | --- |
| S1 | self.sub = None의 오른쪽을 바꿉니다. 위에서 읽은 depth를 그대로 써야 B05 실험에서 깊이가 바뀝니다. |
| S2 | if 아래의 raise NotImplementedError 한 줄을 로그 출력으로 바꿉니다. msg.linear.x와 msg.angular.z에 각각 단위를 붙입니다. |
| S3 | main의 raise SystemExit 한 줄만 삭제합니다. run_node는 그대로 둡니다. |

아래는 빈칸을 채우는 틀입니다. 두 줄의 위치와 들여쓰기는 원래 파일을 따릅니다. self.on_cmd는 함수의 이름입니다. 괄호를 붙이면 등록하는 순간에 호출하게 됩니다.

```python
self.sub = self.create_subscription(Twist, TOPIC, [함수], depth)
self.get_logger().info(f"v={변수1} m/s, w={변수2} rad/s")
```

**힌트**　S1의 `[함수]`는 `self.on_cmd`로 바꿉니다. S2의 중괄호 안에는 순서대로 `msg.linear.x`, `msg.angular.z`를 넣습니다. 중괄호는 남깁니다. S2는 if 안에 있어 S1보다 공백 네 칸 더 들어갑니다.

저장한 뒤 D에서 `bash lab.sh build`를 실행합니다. BUILD OK를 확인합니다.

### 2 B를 먼저 실행하고 A를 두 번 켭니다

| 순서 | 창과 명령 | 확인할 내용 |
| --- | --- | --- |
| 1 | **B**에서 `bash lab.sh sub` | 메시지를 기다립니다. |
| 2 | **A**에서 `bash lab.sh pub` | B에 v=0.2 m/s, w=0.1 rad/s가 반복됩니다. |
| 3 | **D**에서 `bash lab.sh count` | sub 줄의 run, pid와 start를 기록합니다. |
| 4 | A Ctrl+C | B를 닫지 않습니다. 이미 도착한 처리를 기다립니다. |
| 5 | **D**에서 `bash lab.sh count` | 몇 초 간격으로 두 번 실행해 증가가 멈췄는지 봅니다. |
| 6 | **A**에서 `bash lab.sh pub` | D에서 count를 다시 실행해 같은 B의 증가를 봅니다. |

> **확인**　run은 실행 기록의 이름, pid는 프로세스 번호입니다. start는 콜백이 시작된 누계, end는 완료 누계입니다. 확인 후 A, B 순으로 Ctrl+C를 누릅니다.

- [ ] **기록**　B의 pid ______ 정지 후 start ______ → ______ A 재시작 후 start ______

**출력 읽기 예시**

```text
sub run=example pid=4321 start=61 end=60
```

sub는 B입니다. 61건이 시작됐고 60건이 완료됐습니다. 한 건은 아직 끝나지 않았을 수 있습니다. 메시지 한 건이 사라졌다는 뜻으로 해석하지 않습니다.

## B03 / 다중 구독 — 두 구독자가 메시지를 나눠 받을까요?

예상부터 적습니다. A가 5초 동안 약 100건을 발행하면 B와 C에는 각각 몇 건이 보일까요?

### 1 한 명만 받는 상태에서 출발합니다

B에서 `bash lab.sh sub`를 실행하고 A에서 `bash lab.sh pub`를 실행합니다. D에서는 다음 명령을 실행합니다.

```bash
bash lab.sh info
```

목록에서 /subscriber_b와 /velocity_publisher를 찾습니다. 마지막 상세 정보에서 발행자 수와 구독자 수를 적습니다. echo와 hz도 관찰하는 동안 구독자가 되므로 지금은 실행하지 않습니다.

### 2 C를 추가합니다

C에서 `bash lab.sh second`를 실행합니다. B와 C에 모두 로그가 나타난 다음 D에서 아래 블록을 한 번 실행합니다. info에 /subscriber_c까지 보이는지 확인합니다.

```bash
bash lab.sh info
bash lab.sh count
sleep 5
bash lab.sh count
```

두 번의 출력에서 sub는 B, second는 C입니다. 각 줄의 start를 뺍니다. B가 먼저 시작했으므로 마지막 누계끼리 비교하면 같은 시간을 비교할 수 없습니다.

| 구독자 | 첫 start | 둘째 start | 둘째 − 첫째 |
| --- | --- | --- | --- |
| B sub | ________ | ________ | ________ |
| C second | ________ | ________ | ________ |

### 3 C만 종료하고 다시 봅니다

C에서 Ctrl+C를 누르고 잠시 기다립니다. D에서 info와 count를 다시 실행합니다. B는 계속 숫자가 늘어나는지 확인한 후 A와 B도 종료합니다.

| 상태 | B만 수신 | B와 C 수신 | C 종료 후 |
| --- | --- | --- | --- |
| 발행자 수 / 구독자 수 | ____ / ____ | ____ / ____ | ____ / ____ |

> **확인**　count는 각 이름의 최근 기록을 읽습니다. 종료한 C의 숫자도 남습니다. 현재 연결은 info로, 처리한 건수는 같은 run의 start 차이로 판단합니다.

- [ ] **기록**　실제 간격은 명령 실행 시간만큼 달라집니다. B와 C의 증가량으로 알 수 있는 것은 무엇인가요?

## B04 / 이름 오류 진단 — 같은 B에서 정상, 오류, 복구를 비교합니다

A와 C는 종료합니다. B는 새로 실행한 뒤 세 구간 동안 한 번도 재시작하지 않습니다.

### 1 B에서 bash lab.sh sub를 실행합니다

D에서 `bash lab.sh info`를 실행합니다. 해당 토픽에 구독자 1개, 발행자 0개인지 확인합니다. B에 값이 이미 들어오면 출처부터 확인합니다. 시작 누계는 0이어야 합니다.

### 2 D에서 한 줄씩 실행하고 매번 sub의 start를 적습니다

```bash
bash lab.sh normal
```

정상 구간의 N1을 적고 다음 명령을 실행하세요.

```bash
bash lab.sh wrong
```

오류 구간의 N2를 적습니다. B는 그대로 둡니다.

```bash
bash lab.sh restore
```

각 명령은 CLI로 10 Hz, 20회 발행을 시도합니다. x만 0.2로 지정하므로 z는 0입니다. 각 명령이 끝날 때까지 기다리고 마지막 publishing 번호도 확인합니다.

| 구간 | 발행할 토픽 | 수신 누계 | 이번 증가량 |
| --- | --- | --- | --- |
| 정상 | /ch10/lesson/cmd_vel | N1 = ____ | N1 − 0 = ____ |
| 오류 | /ch10/lesson/cmd_velocity | N2 = ____ | N2 − N1 = ____ |
| 복구 | /ch10/lesson/cmd_vel | N3 = ____ | N3 − N2 = ____ |

오류 구간은 일치하는 구독자가 없어도 보내도록 대기를 해제합니다. 정상과 복구는 한 구독자를 기다립니다. 출력이 없다면 A가 켜져 있거나 B가 오류로 끝나지 않았는지부터 확인합니다.

> **확인**　sub의 run과 pid를 세 번 대조하세요. 오류 구간에서 이전 누계가 보이는 이유를 설명한 뒤 B를 종료합니다. 짧게 실행된 발행자는 종료 후 목록에서 사라질 수 있습니다.

### 참고 ros2를 직접 입력할 때의 환경 설정

lab.sh를 쓰면 아래 설정은 자동입니다. 일반 명령을 확인할 때만 실습 폴더의 새 창에서 먼저 실행하세요. 아래 설정은 그 창에서만 유지됩니다.

```bash
set +u
source /opt/ros/jazzy/setup.bash
export ROS_DOMAIN_ID=94 ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
unset ROS_LOCALHOST_ONLY ROS_STATIC_PEERS
source work/install/setup.bash
```

**ros2 topic list -t**로 전체 이름을 대조합니다. 상세 정보는 **ros2 topic info /ch10/lesson/cmd_vel -v**로 확인합니다. 이 명령들은 B가 실행 중일 때 사용하세요.

**계산 연습**　가상의 누계가 8, 8, 16이라면 각 구간의 증가량은 8, 0, 8입니다. 실제 실습에서는 각 구간에 20건씩 발행을 시도하므로 본인이 읽은 세 누계로 다시 계산하세요.

## B05 / 코드 읽기와 대기열 — 느린 콜백은 다음에 몇 번을 읽을까요?

먼저 두 언어에서 같은 역할을 찾습니다. 이어서 도착한 순서가 처리 순서에 어떤 영향을 주는지 살펴봅니다.

### 1 D에서 C++ 발행자를 읽습니다

```bash
cat work/src/ch10_topic_cpp/src/velocity_publisher.cpp
```

| 찾을 표현 | 질문 |
| --- | --- |
| public rclcpp::Node | Python 클래스가 물려받는 이름은 무엇인가요? |
| create_publisher&lt;Twist&gt; | Python에서 타입을 어디에 썼나요? |
| create_wall_timer(50ms, …) | 50 ms는 몇 초인가요? 람다 본문에서 어느 함수를 부르나요? |
| rclcpp::spin | Python의 trace.py에서 대응하는 호출을 찾아보세요. |

### 2 수신 이력을 모형으로 확인합니다

1번을 0 ms에 처리하기 시작합니다. 50 ms마다 다음 메시지가 옵니다. 300 ms에 7번이 도착한 직후 다음 처리를 시작한다고 가정합니다. 처리 중인 1번은 대기열에 세지 않습니다.

```bash
python3 queue_demo.py
```

KEEP_LAST는 깊이만큼 최근 이력을 보관합니다. 대기 중인 가장 오래된 번호부터 읽는 이 모형에서, 깊이 1과 10의 다음 번호 및 도착 후 기다린 시간을 비교합니다. ROS 설치 없이 실행됩니다.

- [ ] **기록**　깊이 1의 다음 번호와 대기 시간 __________ 깊이 10의 다음 번호와 대기 시간 __________

### 3 선택 실험 실제 구독자의 처리 건수를 봅니다

A에서 `bash lab.sh pub`를 실행합니다. B에서 `bash lab.sh slow1`을 실행하고 로그가 나오면 D에서 아래 명령을 실행합니다. 이번에는 slow1 줄의 end 차이를 적습니다.

```bash
bash lab.sh count
sleep 5
bash lab.sh count
```

B만 종료하고 `bash lab.sh slow10`으로 다시 실행합니다. D에서 같은 블록을 실행하고 slow10 줄의 end 차이를 적습니다. 마지막에 A와 B를 종료합니다.

> **확인**　두 조건 모두 처리에 0.3초씩 걸리므로 완료 수가 비슷할 수 있습니다. 같은 Twist가 반복되면 몇 번이 빠졌는지, 얼마나 오래된 값인지 직접 알 수 없습니다. 모형의 번호는 실측값이 아닙니다.

## B06 / 실습 기록과 제출 — 다른 사람이 내 결론을 확인할 수 있나요?

결과가 예상과 달라도 기록을 남깁니다. 어떤 창에서 무엇을 바꿨는지 적어야 같은 조건을 다시 만들 수 있습니다.

### 1 실습을 끝내고 상태를 확인합니다

A, B, C와 관찰 창에서 본인이 실행한 명령만 Ctrl+C로 종료합니다. D에서 아래 첫 명령을 실행해 봅니다. ADMITTED인지 확인합니다. DENIED이면 참고 절을 확인합니다.

```bash
bash lab.sh check
```

전용 도메인에서 본인이 시작한 ROS CLI 데몬만 남았다면 B04 환경을 적용한 D에서 **ros2 daemon stop**을 실행한 뒤 다시 확인합니다. 다른 사용자의 데몬은 그대로 둡니다.

### 2 변경 사항과 관찰값을 저장합니다

```bash
bash lab.sh report
nano results/REPORT.md
```

report는 원본과 수정한 두 Python 파일을 비교해 changes-숫자.diff를 만듭니다. 수치와 해설은 직접 작성합니다. 저장은 Ctrl+O, Enter, 종료는 Ctrl+X입니다.

| 제출 항목 | 검토할 근거 |
| --- | --- |
| REPORT.md | 퀴즈, 예측, 실제 측정값, 해석과 미수행 항목 |
| 최신 changes-숫자.diff | 발행, 구독, 출력 부분과 NOT_READY 제거 내역 |
| B01 기록 | 같은 발행 실행의 pub.stats.txt와 관찰 창의 echo.txt, hz.txt |
| B02–B04 기록 | counts.txt와 단계별 info.txt, normal.txt, wrong.txt, restore.txt |

파일은 results 안에 있습니다. 실행별 폴더의 이름은 시작 시각과 임의 문자열로 구분합니다. counts.txt에 남은 run 이름으로 해당 폴더를 찾으세요. 개인 정보와 무관한 기록만 제출합니다.

### 3 퀴즈에서 고친 답에 이유를 덧붙입니다

① LaserScan과 Twist 중 sensor_msgs 소속은 무엇인가요? ② KEEP_LAST의 깊이가 부족할 때 먼저 밀려나는 것은 무엇인가요?

③ 이번 속도 토픽의 전체 이름과 타입은 무엇인가요? ④ 수신 문제를 조사할 명령 두 가지와 각각의 확인 대상은 무엇인가요? ⑤ rclpy와 rclcpp로 작성한 두 노드가 통신하려면 어떤 조건이 필요한가요?

> **확인**　마지막 설명에는 관찰한 사실 한 가지와 아직 확인하지 못한 점 한 가지를 넣으세요. 목표 20 Hz와 내 PC에서 측정한 두 빈도를 구분했는지도 확인합니다.

## 참고 / 문제 해결 — 화면에 값이 안 보일 때

오류가 처음 나온 줄과 마지막 줄을 기록합니다. 문제가 생긴 단계에서 한 가지만 바꾸고 같은 명령으로 재확인합니다.

### 1 현재 증상에 해당하는 줄부터 봅니다

| 증상 | 먼저 확인하고 다시 할 일 |
| --- | --- |
| lab.sh를 못 찾음 | pwd와 ls로 CH10_Native 폴더인지 확인합니다. 파일이 보이는 창에서 다시 실행합니다. |
| Jazzy 또는 colcon 없음 | Ubuntu 24.04용 Jazzy와 개발 도구가 설치된 수업용 환경으로 옮깁니다. 아래 공식 안내를 참조하세요. |
| DENIED | 다른 실습과 시뮬레이터가 있는지 확인합니다. 전용 PC에서 본인이 94번 도메인에 띄운 노드만 종료합니다. 모르는 작업은 강사에게 알립니다. |
| work가 이미 있음 | 재설정하지 않습니다. 실행 중인 노드가 없는지 확인하고 check, build를 차례로 실행합니다. |
| NOT_READY 지속 | work/src에서 P5 또는 S3를 확인하고 저장, build 후 노드를 다시 실행합니다. |
| package not found | build의 첫 오류를 확인합니다. 성공하면 실습 폴더의 새 창에서 lab.sh를 사용합니다. |
| echo 대기 또는 시간 초과 | B00은 B부터 시작합니다. B01은 A를 켠 뒤 info에서 이름, 타입, 발행자 수와 QoS를 확인합니다. |
| TypeError 또는 들여쓰기 오류 | self.tick과 self.on_cmd 뒤에 괄호가 없는지, if 안의 줄이 한 단계 더 들어갔는지 봅니다. |
| stats 실패 | A를 종료한 다음 실행합니다. count 부족은 새로 15초 이상 기록합니다. payload 오류는 두 필드를 확인합니다. |

### 2 터미널에서 직접 확인하는 명령

B04의 환경 설정 후 B01의 A가 실행 중일 때만 연습합니다. hz는 Ctrl+C로 종료합니다.

```bash
ros2 node list
ros2 topic list -t
ros2 interface show geometry_msgs/msg/Twist
ros2 topic info /ch10/lesson/cmd_vel -v
ros2 topic echo /ch10/lesson/cmd_vel --once
ros2 topic hz /ch10/lesson/cmd_vel --wall-time
```

[Jazzy 설치 안내](https://docs.ros.org/en/jazzy/Installation/Ubuntu-Install-Debs.html) · [ROS 2 토픽 입문](https://docs.ros.org/en/jazzy/Tutorials/Beginner-CLI-Tools/Understanding-ROS2-Topics/Understanding-ROS2-Topics.html) · [학생용 원본 코드](https://github.com/silverbjin/ROS2_Executor_Lab/tree/96a3986b519dcd71508ccf93af11510774f482ab/student/ch10) · 첨부 10강의 Humble 예시를 Jazzy 환경에 맞췄습니다.

## 부록 A. GitHub에서 원본 확인하기 (선택)

ZIP으로 실습했다면 건너뛰어도 됩니다. 저장소는 코드와 변경 이력을 보관하는 곳입니다. 원본의 특정 버전을 가리키는 긴 문자열을 커밋 ID라고 합니다. 아래에는 학생용 원본의 ID를 미리 넣었습니다.

1. [학생용 저장소 10강](https://github.com/silverbjin/ROS2_Executor_Lab/tree/96a3986b519dcd71508ccf93af11510774f482ab/student/ch10)을 엽니다. 강사용 저장소 로그인은 필요하지 않습니다.
2. 코드를 읽으려면 ws → src → ch10_topic_py → ch10_topic_py → velocity_publisher.py 순으로 클릭합니다. TODO P1을 찾습니다.
3. 파일만 받으려면 [수업 기준 버전의 GitHub ZIP](https://github.com/silverbjin/ROS2_Executor_Lab/archive/96a3986b519dcd71508ccf93af11510774f482ab.zip)을 받습니다. 압축 안의 student/ch10이 원본입니다. **이 ZIP은 4절의 ZIP과 다릅니다.** 이름을 바꿔 4절에 사용하지 마세요.
4. Git을 배우려면 대신 Ubuntu에서 아래 명령을 실행합니다. 새 폴더에 복제하며 실습 폴더는 변경하지 않습니다. Git이 없다면 먼저 `sudo apt-get update && sudo apt-get install -y git`을 실행합니다.

```bash
(
  set -e
  repo=$(mktemp -d "$HOME/ch10-reference-XXXXXX")
  git clone --no-checkout https://github.com/silverbjin/ROS2_Executor_Lab.git "$repo"
  git -C "$repo" checkout --detach 96a3986b519dcd71508ccf93af11510774f482ab
  git -C "$repo" rev-parse HEAD
  echo "$repo/student/ch10"
  ls "$repo/student/ch10"
  if test -d "$HOME/CH10_Native/base/ws"; then
    diff -qr "$repo/student/ch10/ws" "$HOME/CH10_Native/base/ws"
    echo '원본 ws와 ZIP의 base/ws가 같습니다.'
  fi
)
```

detached HEAD는 특정 버전을 열었다는 뜻입니다. ZIP의 base/ws가 원본 작업 공간에 해당합니다. lab.sh, summary.py, queue_demo.py와 초심자용 기록지를 함께 쓰려면 1절의 수업용 ZIP이 필요합니다.

## 부록 B. 설치 문제와 다음 날 이어 하기

| 상황 | 대처 |
|---|---|
| ZIP이 보이지 않음 | Ubuntu에서 `ls -lh "$HOME"/*.zip`으로 실제 이름을 확인합니다. 다운로드 폴더에서 홈으로 복사했는지 확인합니다. |
| 파일 검사 실패 | 수업용 파일을 다시 받습니다. 강사가 수정했다면 수정본의 체크섬을 확인합니다. |
| curl 또는 apt 접속 실패 | 인터넷과 학교 네트워크 정책을 확인합니다. 인증서 검증을 끄지 않습니다. |
| apt 의존성 오류 | `grep '^Suites:' /etc/apt/sources.list.d/ubuntu.sources`로 noble-updates와 noble-backports 포함 여부를 확인합니다. 아래 설치 문서의 개발 도구 항목을 참고하고 기관 PC는 관리자에게 결과를 전달합니다. |
| AMENT_TRACE_SETUP_FILES 관련 unbound variable | `set +u`를 실행한 뒤 환경을 불러옵니다. 다른 ROS 배포판을 자동으로 불러오는 설정이 있는지 확인합니다. |
| nano가 새 빈 파일을 열었음 | Ctrl+X로 저장하지 않고 나옵니다. B00에서 work 폴더를 만들었는지, 현재 위치가 5절과 같은지 확인합니다. |
| 이전 실행 숫자가 보임 | count는 이름별 최신 기록을 읽습니다. B의 기록 경로와 run을 대조합니다. 새 B가 아직 수신하지 않았다면 pid가 ?로 보일 수 있습니다. |

### 다음 날 시작하는 법

기존 work와 results를 보존합니다. 5절대로 창을 다시 열고 **노드를 시작하기 전** D에서 한 번 실행합니다.

```bash
cd "$HOME/CH10_Native" && bash lab.sh check && bash lab.sh build
```

ADMITTED와 BUILD OK를 확인하고 마지막으로 마친 단계 다음부터 진행합니다. B02 도중 종료했다면 B02를 처음부터 다시 측정합니다.

### 제출 파일을 찾는 법

D에서 목록을 확인합니다. Ubuntu에서는 파일 관리자에서 홈 → CH10_Native → results로 들어갑니다.

```bash
cd "$HOME/CH10_Native"
find results -type f \( -name 'REPORT.md' -o -name '*.diff' -o -name '*.txt' \) | sort
```

B06 표에 있는 파일을 골라 제출합니다. 같은 이름의 파일은 실행 폴더별로 구분하세요. 제출 전 사용자명과 개인 경로를 점검합니다.

### 확인 자료

- [ROS 2 Jazzy 설치](https://docs.ros.org/en/jazzy/Installation/Ubuntu-Install-Debs.html) · [공식 설치 문서 원본](https://github.com/ros2/ros2_documentation/blob/jazzy/source/Installation/Ubuntu-Install-Debs.rst) · [저장소 설정 원본](https://github.com/ros2/ros2_documentation/blob/jazzy/source/Installation/_Apt-Repositories.rst)
- [ROS 2 Jazzy 토픽 명령 구현](https://github.com/ros2/ros2cli/tree/jazzy/ros2topic/ros2topic/verb)
- 이 워크북의 출력은 예상 예시입니다. 신규 OS 설치와 ROS 2 통신은 제작 환경에서 재실행하지 않았습니다.
