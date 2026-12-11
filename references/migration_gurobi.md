# 从 Gurobi 或 CPLEX 迁移到 COPT

先看导入语句。使用 Pyomo 等框架时，可先保留模型并更换后端。使用原生 API 时，按下表逐项迁移。CPLEX 一栏采用 DOcplex.MP；若项目直接使用 `cplex.Cplex`，先从 `variables`、`linear_constraints`、`indicator_constraints`、`objective` 还原数学模型。只有 LP/MPS 文件时，先用 `copt_cmd model.mps opt` 检查可交换部分。[DOcplex.MP](https://ibmdecisionoptimization.github.io/docplex-doc/mp/docplex.mp.model.html) · [COPT Python API](https://guide.coap.online/copt/zh-doc/pyapiref.html)

| 操作 | Gurobi | DOcplex.MP | COPT 9.0 原生 Python |
| --- | --- | --- | --- |
| 建模 | `gp.Model()` | `Model()` | `env = cp.Envr()`，`m = env.createModel()`，环境覆盖模型生命周期 |
| 二元变量、批量约束 | `addVars`、`addConstrs` | `binary_var_dict`、`add_constraints` | `addVars(keys, vtype=COPT.BINARY)`、`addConstrs`，核对索引键和默认下界 |
| 目标与求解 | `setObjective`、`optimize` | `minimize` / `maximize`、`solve` | `setObjective(expr, COPT.MINIMIZE)` 或 `MAXIMIZE`，再 `solve()` |
| 指示约束 | `addGenConstrIndicator` | `add_indicator` | `m.addGenConstrIndicator(b, 1, x <= 4)` 表示 b=1 时施加上限。核对触发值和蕴含方向 |
| 绝对值、最大值、分段线性 | `addGenConstrAbs/Max/PWL` | `abs/max/piecewise` 表达式 | `addGenConstrAbs/Max/PWL`，为结果建立变量，核对分段断点、定义域和外推规则 |
| 状态、原始解 | `Status`、`SolCount` | `solve_details`、`solve()` 返回解对象 | `m.status`、`m.getAttr(COPT.Attr.HasSol)`。有解后读取 `objval` 和变量 `x` |
| 提供初始解 | `Var.Start` | `add_mip_start` | `setMipStart(vars, values)`，再 `loadMipStart()` |

## 参数与回调

| 含义 | Gurobi 参数 | CPLEX Python 参数路径 | COPT 参数 |
| --- | --- | --- | --- |
| 时间上限（秒） | `TimeLimit` | `timelimit` | `TimeLimit` |
| 相对 / 绝对 MIP 间隙 | `MIPGap / MIPGapAbs` | `mip.tolerances.mipgap / absmipgap`（均在 `mip.tolerances` 下） | `RelGap / AbsGap` |
| 线程数 | `Threads` | `threads` | `Threads` |
| 原始可行性容差 | `FeasibilityTol` | `simplex.tolerances.feasibility` | `FeasTol` |
| 整数容差 | `IntFeasTol` | `mip.tolerances.integrality` | `IntTol` |

COPT 用 `m.setParam(COPT.Param.RelGap, 0.01)` 表示 1% 相对间隙。迁移时记录各自容差、间隙分母定义与近零目标行为，按原量纲复算残差。[COPT 参数](https://guide.coap.online/copt/zh-doc/parameter.html) · [Gurobi 参数](https://docs.gurobi.com/projects/optimizer/en/current/reference/parameters.html) · [CPLEX 可行性容差](https://www.ibm.com/docs/en/icos/22.1.2?topic=parameters-feasibility-tolerance)

Gurobi 的 `optimize(callback)` 或 CPLEX 的回调注册需要改写。COPT 继承 `cp.CallbackBase` 并实现 `callback(self)`。下面在 MIP 候选解上补入业务条件“两项不能同时选”。只在确有此条件时使用。节点松弛分离应按 `CBCONTEXT_MIPRELAX` 使用 `getRelaxSol()`，添加对所有整数可行解有效的 `addUserCut()`。[COPT 回调](https://guide.coap.online/copt/zh-doc/callback.html)

```python
import coptpy as cp
from coptpy import COPT

class ExclusivePair(cp.CallbackBase):
    def __init__(self, a, b):
        super().__init__()
        self.pair = [a, b]

    def callback(self):
        if self.where() == COPT.CBCONTEXT_MIPSOL:
            if sum(self.getSolution(self.pair)) > 1.000001:
                self.addLazyConstr(self.pair[0] + self.pair[1] <= 1)

with cp.Envr() as env, env.createModel("pair") as m:
    a, b = [m.addVar(vtype=COPT.BINARY) for _ in range(2)]
    m.setObjective(3*a + 2*b, COPT.MAXIMIZE)
    m.setParam(COPT.Param.LazyConstraints, 1)
    callback = ExclusivePair(a, b)
    m.setCallback(callback, COPT.CBCONTEXT_MIPSOL)
    m.solve()
    if m.getAttr(COPT.Attr.HasSol):
        print(m.status, m.objval)  # 已施加互斥条件，最优目标为 3
```

## 核验等价性

固定数据、单位、边界、离散类型与目标方向。检查回调是否实际触发，用原始约束独立检查候选解，再比较目标、界和终止原因。存在多解时，变量值可以不同。若旧许可证已过期，可使用留存的输入、日志与解作为基线，注明其版本和配置。旧的 [8.0.1 手册归档](https://arxiv.org/abs/2208.14314v4) 可辅助识别 `HasMipSol`、`BestBnd` 等旧结果字段；9.0 优先使用统一的 `HasSol`、`ObjBound`。[COPT 9.0 属性](https://guide.coap.online/copt/zh-doc/attribute.html)
