# Composition
- 노드를 한 프로세스에 합치면?: 통신 비용은 줄지만, 조건이 붙는다.
- 장점: 연산 부하가 줄어든다.
    - 원래 노드간의 통신은 데이터의 복사이기 때문에, CPU의 연산량이 높아진다.
    - 그래서 한 프로세스에 합치면, 포인터로 데이터를 전달하기에 연산량이 확 줄어든다.
    - 영상 데이터, 이미지 데이터 등 하나의 데이터가 큰 경우 최적화 단계에서 씀

# CMake
- find_packages: 의존성 찾기
- add_library: 컴포넌트 빌드
- ament_target_dependencies: 라이브러리 연결
- install: 설치

# 런치파일
- 노드를 한번에 실행시킬 때 사용함 
`.launch.py`

```py
def genetate_launch_description():
    params = PathJoinSubstitution([FindPackageShare('ch15_basic'), 'config', 'params.yaml'])
    
    return LaunchDescription([
        Node(package = 'ch15_basic', executable='talker', parameters=[params]),
        Node(pacakge='ch15_basic', executable='listener'),
    ]) 
    
```

```bash
ros2 launch ch15_basic demo.launch.py
#==  lanunch package launch file
```

```yaml
/**: #노드 이름에 대한 와일드카드
    ros__parameters:
        message_prefix: "from-yaml" #문자열 파라미터
        period_sec: 0.2 #주기 설정 파라미터

```

namespace 별로 다르게 하고 싶다면 다음과 같이 설정한다.

```yaml
/robot1/talker:
  ros__parameters:
    message_prefix: "robot1"
    period_sec: 0.2
```




```bash
ros2 param get /talker message_prefix
ros2 param set /talker message_prefix
```

- 파일에만 저장하면안되고, 노드 안에서도 선언을 해야함.
- 파라미터를 바꿀 때마다 빌드를 해줘야하는 불편함을 없앨 수 있다.

- 오늘 알아낸 것: ROS_DOMAIN_ID는 232가 최대이다.
- 중간에 꼬여서 다른 사람이 방송한 것을 받았다. hello 쓴 사람 누구일까

- F03: CMake파일에서 install부분 주석 처리하고 리빌드했음.
    근데 이전에 빌드 다 해놨으면 그거 주석처리해도 그냥 원래대로 된다네? 그래서 rm -rf 로 build에 있는 install 지우고 다시 해보니까 이거 뜸
    ```bash
    # [ERROR] [1798006651.149383131] [talker_component_node]: Class rclcpp_components::NodeFactoryTemplate<ch15_components::TalkerComponent> not found in library libtalker_component.so
    #[ros2run]: Process exited with failure 1
    ``` 

# 컴포넌트 합성 관찰

일단 컨테이너를 올려야한다.
```bash
ros2 run rclcpp_component component_container
```

그리고 노드들을 컨테이너에 로드하는 과정이 필요하다.

```bash
ros2 component load /ComponentManager ch15_components ch15_components::ListenerComponent 
#ros2 component load <컨테이너 노드> <패키지> <플러그인(개별 노드)>

ros2 component load /ComponentManager ch15_components ch15_components::TalkerComponent

```

이때 `/ComponentManager`는 기본제공되는 컨테이너 노드의 이름