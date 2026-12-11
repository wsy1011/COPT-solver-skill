# 从 Gurobi 迁移到 COPT

先识别项目是直接调用 `gurobipy`，还是在 Pyomo、PuLP、CVXPY 等框架中选择求解器。后者优先保留建模层，按框架版本验证 COPT 后端的能力。只需重求普通 LP/MIP 且已有模型导出文件时，可先用 COPT 读入文件验证模型及求解结果。

## 常见映射

| Gurobi | COPT 原生 Python |
| --- | --- |
| `gp.Model()` | `Envr().createModel()`，持有环境至模型使用结束 |
| `GRB.BINARY`、`GRB.MINIMIZE` | `COPT.BINARY`、`COPT.MINIMIZE` |
| `model.optimize()` | `model.solve()` |
| `GRB.OPTIMAL`、`GRB.TIME_LIMIT` | `COPT.OPTIMAL`、`COPT.TIMEOUT`。状态使用各自符号常量。 |
| `SolCount > 0`、`ObjVal`、`ObjBound`、`MIPGap`（结果属性） | `HasSol`、`ObjVal`、`ObjBound`、`BestGap`。先判断可读性。 |
| `TimeLimit`、`Threads`、`MIPGap`、`MIPGapAbs`（参数） | `TimeLimit`、`Threads`、`RelGap`、`AbsGap`。按实际版本核对单位、定义和默认值。 |
| `Var.Start` | 为相应变量调用 `model.setMipStart(...)`，然后用 `model.loadMipStart()` 加载，检查日志中的接受或拒绝情况。 |
| `computeIIS()` 与线性约束 IIS 标记 | `computeIIS()`，通过 `getConstrLowerIIS()` 和 `getConstrUpperIIS()` 读两侧边界。 |

[Python API](https://guide.coap.online/copt/zh-doc/pyapiref.html) · [参数](https://guide.coap.online/copt/zh-doc/parameter.html) · [状态常数](https://guide.coap.online/copt/zh-doc/constant.html) · [Gurobi 结果属性](https://docs.gurobi.com/projects/optimizer/en/current/reference/attributes/model.html) · [Gurobi 参数](https://docs.gurobi.com/projects/optimizer/en/current/reference/parameters.html)

对 lazy constraints、user cuts、指示约束、分段线性、解池和多目标，查各自 API 和模型语义。回调检查触发上下文、读取的是 incumbent 还是节点松弛解、添加的约束属于 lazy constraint 还是 user cut。用会触发相应行为的实例回归。算法选择、参数整数值和日志字段按 COPT 的定义处理。[回调](https://guide.coap.online/copt/zh-doc/callback.html) · [模型类型与特殊约束](https://guide.coap.online/copt/zh-doc/modeling.html) · [多目标](https://guide.coap.online/copt/zh-doc/multiobj.html)

## 等价核验

1. 固定输入、索引范围、数据预处理、单位和目标方向。对比约束族、变量类型与边界、目标常数项和分项系数；对可交换的 LP/MIP 可检查 MPS/LP 读回结果。
2. 先跑有已知答案的小实例，然后跑代表性项目实例。对候选解独立重算目标及约束残差。若最优解有多种，比较可行性与目标，再说明变量值是否唯一。
3. 记录两个结果的状态、目标、界、间隙、时限和容差。只有归档的 Gurobi 结果时，明确基线对应的数据与配置；基线缺失时，保留 COPT 的独立验证结果，并说明跨求解器对照的缺口。
