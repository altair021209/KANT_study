# TODO-5 수식 (`src/axis_angle.py`)

## 1. `quaternion_from_axis_angle` : 축-각 → 쿼터니언

TODO-1의 `quat_from_axis_angle`과 같은 식이다.

$$
\hat{\mathbf n}=\frac{\mathbf a}{\lVert\mathbf a\rVert},
\qquad
q=\left(\cos\frac{\theta}{2},\;\hat{\mathbf n}\,\sin\frac{\theta}{2}\right)
$$

$$
\theta=0\;\Rightarrow\;q=(1,0,0,0)
$$

## 2. `axis_angle_from_rotation` : 회전행렬 → 축·각

**① 각도: 대각합(trace)에서 구하기**

$$
\operatorname{tr}R=R_{11}+R_{22}+R_{33}=1+2\cos\theta
$$

$$
c=\frac{\operatorname{tr}R-1}{2},
\qquad
\theta=\arccos\bigl(\min(1,\max(-1,c))\bigr)
$$

수치 오차로 $c$가 $[-1,1]$을 살짝 벗어날 수 있어 클립이 필요하다. 결과는 $0\le\theta\le\pi$ (라디안).

**② 회전이 없는 경우: 축을 정할 수 없음**

$$
\theta<10^{-8}\;\Rightarrow\;\hat{\mathbf n}=(0,0,0)
$$

**③ 축의 방향: 고유값 1의 고유벡터**

회전축 위의 벡터는 회전해도 그대로다.

$$
R\,\hat{\mathbf n}=\hat{\mathbf n}
\;\Longleftrightarrow\;
\hat{\mathbf n}\text{은 }\lambda=1\text{의 고유벡터},
\qquad \lVert\hat{\mathbf n}\rVert=1
$$

나머지 두 고유값은 $\cos\theta\pm i\sin\theta$이다.

**④ 축의 부호: 반대칭 부분으로 확정**

$R\hat{\mathbf n}=\hat{\mathbf n}$은 $-\hat{\mathbf n}$도 만족하므로 부호를 따로 정해야 한다.

$$
\mathbf s=
\begin{bmatrix}
R_{32}-R_{23}\\
R_{13}-R_{31}\\
R_{21}-R_{12}
\end{bmatrix}
=2\sin\theta\;\hat{\mathbf n}
$$

$$
\hat{\mathbf n}\cdot\mathbf s<0\;\Rightarrow\;\hat{\mathbf n}\leftarrow-\hat{\mathbf n}
$$

수식의 첨자는 1부터, 코드의 인덱스는 0부터 시작한다. ($R_{32}$ → `R[2, 1]`)

**⑤ $\theta=\pi$ (180도)**

$$
\sin\pi=0\;\Rightarrow\;\mathbf s=\mathbf 0
$$

부호를 정할 수 없지만, 180도 회전은 $\hat{\mathbf n}$과 $-\hat{\mathbf n}$이 같은 회전이라 어느 쪽이든 정답이다.

**검산**

$$
(\hat{\mathbf n},\theta)\text{와 }(-\hat{\mathbf n},-\theta)\text{는 같은 회전},
\qquad
(-\hat{\mathbf n},\theta)\text{는 역회전 }R^{\mathsf T}
$$
