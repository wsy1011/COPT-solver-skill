# 解读日志、MIP 初始解与 GPU

先固定输入、机器、线程、终止条件与版本，记录默认设置下的用时、可行目标和界。可用 `model.setLogFile("baseline.log")` 保存一次运行。先看模型类型、规模、系数范围和终止状态，再读算法对应的列。[求解日志](https://guide.coap.online/copt/zh-doc/logging.html)

| 算法 | 应看什么 | 如何解释 |
| --- | --- | --- |
| 单纯形 | `Method`、`Iteration`、`Primal.NInf`、`Dual.NInf` | 后两列是原始与对偶不可行项数。结合最终状态判断是否收敛。 |
| 内点法 | `Primal.Obj`、`Dual.Obj`、`Primal.Inf`、`Dual.Inf`、`Compl` | 同时看两侧残差、目标差和互补性；因子分解过重时检查致密列和系数尺度。 |
| 分支切割 | 已搜节点、incumbent、best bound、gap、总时间 | 首个可行解出现的时间和界的改善速度反映不同瓶颈。节点数长时间为零可能仍在处理根节点。 |
| PDLP | `Iterations`、`Gap`、`Primal.Inf`、`Dual.Inf` 和 crossover 用时 | 判断原始与对偶残差能否达到目标精度。将后续交叉求基耗时计入端到端比较。 |

## 常用参数与初始解

用 `TimeLimit` 设置秒数、`Threads` 设置线程预算、`RelGap` 或 `AbsGap` 设置 MIP 停止精度。记录实际 `BestGap` 和 `ObjBound`。若有已知业务方案，按同一组变量及顺序提交初始值；部分赋值时，在日志中查看是否得到可行补全。[求解参数](https://guide.coap.online/copt/zh-doc/parameter.html) · [MIP 初始解](https://guide.coap.online/copt/zh-doc/mipstart.html)

```python
import coptpy as cp
from coptpy import COPT

with cp.Envr() as env, env.createModel("start") as model:
    a, b = [model.addVar(vtype=COPT.BINARY) for _ in range(2)]
    model.addConstr(a + b <= 1)
    model.setObjective(3*a + 2*b, COPT.MAXIMIZE)
    model.setMipStart([a, b], [0, 1])
    model.loadMipStart()
    model.solve()
    if model.getAttr(COPT.Attr.HasSol):
        print(model.status, model.objval)
```

## 自动调优

对项目已有的代表性模型 `model` 调用以下代码，输出目录须可写。保留基线参数，在其他实例上复测选出的配置。连续问题调优以运行时间为指标；离散问题还可按目标、界或间隙选择指标。[COPT 调优工具](https://guide.coap.online/copt/zh-doc/tuner.html)

```python
from coptpy import COPT

model.setParam(COPT.Param.TuneTimeLimit, 60)
model.tune()
if model.getAttr(COPT.Attr.TuneResults) > 0:
    model.writeTuneParam(0, "candidate.par")
    model.loadTuneParam(0)
```

## LP 使用 PDLP GPU

对已构建的 LP，在求解前设置以下参数。用于 MILP 时，GPU 支持范围涉及根节点的线性松弛。核对机器的 CUDA 库、设备、实际算法与设备日志；某些配置会回退到 CPU。macOS 发行包使用 CPU。以相同精度比较运行时间和最终残差。[GPU 参数](https://guide.coap.online/copt/zh-doc/parameter.html) · [PDLP 日志](https://guide.coap.online/copt/zh-doc/logging.html)

```python
from coptpy import COPT

model.setParam(COPT.Param.LpMethod, 6)
model.setParam(COPT.Param.GPUMode, 1)
model.solve()
```
