# 特殊模型与矩阵建模

以下五段可分别放在同一段初始化代码之后运行。每个模型使用独立的空模型，在片段末尾调用 `m.solve()`，先检查状态与 `m.getAttr(COPT.Attr.HasSol)`，再读取目标。小例子的解析解可用于检查锥分量顺序、目标方向和矩阵形状。

```python
import coptpy as cp
from coptpy import COPT

env = cp.Envr()
m = env.createModel("example")
```

## 二阶锥

约束为 `t ≥ √(3² + 4²)`，最优值为 5。标准锥第一个变量是范数上界。若原变量允许为负，要显式指定下界。[锥规划](https://guide.coap.online/copt/zh-doc/modeling.html)

```python
t = m.addVar(name="radius")
a = m.addVar(lb=3, ub=3)
b = m.addVar(lb=4, ub=4)
m.addCone([t, a, b], COPT.CONE_QUAD)
m.setObjective(t, COPT.MINIMIZE)
```

## 原始指数锥

COPT 按 `[z, y, x]` 传参，当 `y > 0` 时表示 `z ≥ y·exp(x/y)`。令 `y=1, x=0`，最优值为 1。若从其他建模层转写，要按数学定义核对坐标次序。[指数锥建模](https://guide.coap.online/copt/zh-doc/modeling.html)

```python
z = m.addVar()
one = m.addVar(lb=1, ub=1)
zero = m.addVar(lb=0, ub=0)
m.addExpCone([z, one, zero], COPT.EXPCONE_PRIMAL)
m.setObjective(z, COPT.MINIMIZE)
```

## 半定规划

令一个 2×2 半正定矩阵的迹至少为 2，再最小化迹。最优目标为 2，最优矩阵可以有多个。`addPsdVars` 支持按维度列表建立多个半定块；`addEyeMat` 提供单位矩阵系数。[半定变量 API](https://guide.coap.online/copt/zh-doc/pyapiref.html)

```python
X = m.addPsdVars(2, "X")
identity = m.addEyeMat(2)
m.addConstr(identity * X >= 2)
m.setObjective(X * identity, COPT.MINIMIZE)
```

## 显式非线性表达式

9.0 可以用 `cp.nl` 描述非线性函数。下例在正数域求满足 `log(x) ≥ 0` 的最小值，解析解为 1。为对数、除法等表达式给出有业务含义的定义域。对一般 NLP，按实际终止状态和约束残差报告解。[非线性规划](https://guide.coap.online/copt/zh-doc/modeling.html)

```python
x = m.addVar(lb=0.5, ub=3, name="x")
m.addNlConstr(cp.nl.log(x) >= 0, "log_floor")
m.setObjective(x, COPT.MINIMIZE)
```

## MVar 矩阵建模

一行两列的矩阵乘以两个变量，得到一维约束向量。下例的最优值为 6。大模型可按手册使用 SciPy 稀疏系数矩阵，先核对行列顺序与业务索引。[矩阵建模](https://guide.coap.online/copt/zh-doc/matrix.html)

```python
import numpy as np

x = m.addMVar(2, lb=0, nameprefix="x")
A = np.array([[1.0, 1.0]])
m.addConstr(A @ x <= np.array([3.0]))
m.setObjective(np.array([2.0, 1.0]) @ x, COPT.MAXIMIZE)
```
