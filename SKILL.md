---
name: copt-solver
metadata:
  version: "1.0.0"
description: 使用 COPT（杉数求解器）或 coptpy 进行运筹优化求解，处理 Gurobi 替代或 Gurobi/CPLEX 到 COPT 的迁移、LP/MIP/SOCP/SDP/NLP 建模、IIS 不可行诊断、许可证与求解日志。
---

# COPT 9.0

## 先选接口

沿用用户指定的语言或项目已有的建模框架。遇到 C、C++、C#、Java、Fortran、Julia、MATLAB、Pyomo、CVXPY、PuLP 或 AMPL 等，先读[对应接口](references/lang_non_python.md)，按该接口写代码和判断状态。只有 LP/MPS 文件时，可直接运行 `copt_cmd model.mps opt`。新建项目且未指定接口时，默认用 Python 的 `coptpy`。

## 按任务加载

路径均相对于本文件。使用项目的 Python 解释器；从项目工作目录调用脚本时传入脚本的实际路径，以便反映项目环境。

| 遇到的任务或信号 | 下一步 |
| --- | --- |
| 安装、导入失败、许可证、动态库或环境不一致 | 运行 `python scripts/diagnose_env.py`，对照失败阶段和原始错误。[安装说明](https://guide.coap.online/copt/zh-doc/install.html) |
| 改写 Gurobi / CPLEX 代码、回调或参数 | [迁移对照与等价核验](references/migration_gurobi.md) |
| SOCP、指数锥、SDP、显式非线性表达式、MVar | [特殊模型与矩阵建模](references/problem_types.md) |
| 返回 `COPT.INFEASIBLE`，需要定位冲突或计算松弛 | [IIS 与可行化松弛](references/iis_and_feasrelax.md) |
| 日志、调参、MIP 初始解、PDLP/GPU | [求解日志与性能](references/tuning_and_gpu.md) |

## Python 最小闭环

把四单位资源分给两项活动，单位收益分别为 3 和 2，每项最多分得三单位。以下连续 LP 的最优解为 `(3, 1)`，收益为 11。

```python
import coptpy as cp
from coptpy import COPT

with cp.Envr() as env, env.createModel("allocation") as model:
    profit = [3, 2]
    x = model.addVars(2, lb=0, vtype=COPT.CONTINUOUS, nameprefix="x")
    model.setObjective(cp.quicksum(profit[i] * x[i] for i in range(2)), COPT.MAXIMIZE)
    model.addConstrs((x[i] <= 3 for i in range(2)), nameprefix="cap")
    budget = model.addConstr(x[0] + x[1] <= 4, name="budget")
    model.solve()

    print("status", model.status)
    if model.getAttr(COPT.Attr.HasSol):
        print("objective", model.objval, "allocation", [x[i].x for i in range(2)])
        if model.status == COPT.OPTIMAL:  # 此例是连续 LP
            print("budget dual", budget.pi, "activity", budget.slack)
```

## 高频防错

1. COPT 调用 `solve()`，模型状态与 `COPT.OPTIMAL`、`COPT.TIMEOUT` 等符号比较。遇到 `INF_OR_UNB` 先区分不可行与无界，再决定是否计算 IIS。
2. 9.0 用 `HasSol` 判断有无可读原始解。超时有解时报告当前可行目标及可用的 `ObjBound`、`BestGap`。非凸问题返回 `LOCAL_OPTIMAL` 时标明局部最优。
3. LP 的 `pi` 是对偶值，`slack` 是行活动值。上侧裕量用上界减活动值，下侧裕量用活动值减下界。MIP 的 incumbent 不能提供原问题的 LP 对偶价格。
4. Gurobi 的 `MIPGap` 作为停止参数对应 `COPT.Param.RelGap`，结果间隙读 `COPT.Attr.BestGap`。最小化的界是下界，最大化的界是上界。
5. 给一组变量命名用 `addVars(..., nameprefix="x")`，给单个变量命名用 `addVar(..., name="x")`。自由变量显式指定负无穷下界。
6. MIP 初始解先 `setMipStart()` 再 `loadMipStart()`。回调通过 `setCallback()` 注册，并按上下文选择读取候选解或松弛解的函数。

交付结果时记录模型版本、终止状态和目标方向，用原始数据复算关键约束和目标分项。[Python API](https://guide.coap.online/copt/zh-doc/pyapiref.html) · [属性](https://guide.coap.online/copt/zh-doc/attribute.html) · [信息](https://guide.coap.online/copt/zh-doc/information.html)
