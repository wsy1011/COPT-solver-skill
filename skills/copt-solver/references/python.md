# COPT Python API 与结果

## 常用入口

```python
from coptpy import COPT, Envr

with Envr() as env, env.createModel("selection") as model:
    a = model.addVar(vtype=COPT.BINARY, name="a")
    b = model.addVar(vtype=COPT.BINARY, name="b")
    model.addConstr(a + b <= 1, name="select_at_most_one")
    model.setObjective(3 * a + 2 * b, COPT.MAXIMIZE)
    model.setParam(COPT.Param.TimeLimit, 30)
    model.solve()

    print("status", model.status)
    if model.getAttr(COPT.Attr.HasSol):
        print("objective", model.objval, "a", a.x, "b", b.x)
        print("bound", model.getAttr(COPT.Attr.ObjBound))
        print("relative gap", model.getAttr(COPT.Attr.BestGap))
```

- 用 `addVars()`、`quicksum()` 构建索引模型，先验证键、边界和约束数量。用 `model.read(str(path))` 导入模型，用 `model.write(str(path))` 按扩展名写出。
- 批量运算中可复用同一线程上的环境，及时释放各模型。多进程中让工作进程创建自己的环境，结合并发任务数设置 `Threads`。按需要用 `setLogFile()` 保存求解日志。模型及环境的释放方式见最佳实践。[Python 入门](https://guide.coap.online/copt/zh-doc/pythoninterface.html) · [Model API](https://guide.coap.online/copt/zh-doc/pyapiref.html) · [参数](https://guide.coap.online/copt/zh-doc/parameter.html)

## 状态与核验

| 结果 | 处理 |
| --- | --- |
| `COPT.OPTIMAL` | 报告求解器在当前容差下返回最优，核对目标值、约束残差与整数性。 |
| `COPT.LOCAL_OPTIMAL` | 报告局部最优。 |
| `COPT.TIMEOUT` 等限制状态 | 检查 `HasSol`。有解时报告当前可行解及可用界、间隙；无解时报告本次未取得可行解。 |
| `COPT.INFEASIBLE` | 检查数据、单位、变量上下界和约束。必要时计算 IIS。 |
| `COPT.INF_OR_UNB` | 保留原始状态，根据手册和模型类型进一步区分不可行与无界。 |
| 数值异常或结果不够精确 | 检查系数量级、偏大的 Big-M、残差和容差。 |

对最小化问题，MIP 的 best bound 是下界；对最大化问题是上界。保留日志中的实际终止原因，记录 `RelGap`、`AbsGap` 或 `TimeLimit` 等影响结果解读的设置。需要 LP 对偶值或灵敏度时，确认当前模型类型和相应结果可用性，再读约束的 `getInfo(COPT.Info.Dual)` 和变量的 `getInfo(COPT.Info.RedCost)`。[常数与状态](https://guide.coap.online/copt/zh-doc/constant.html) · [属性](https://guide.coap.online/copt/zh-doc/attribute.html) · [模型与解信息](https://guide.coap.online/copt/zh-doc/information.html)

## 不可行诊断

确认 `COPT.INFEASIBLE` 后，按需调用 `model.computeIIS()`。对线性约束用 `getConstrLowerIIS()` 和 `getConstrUpperIIS()` 检查两侧边界，对变量用 `getVarLowerIIS()` 和 `getVarUpperIIS()`。需要复核时写出 `.iis` 文件，定位到原始数据和有业务含义的约束名。IIS 表示一组不可约冲突。若用户要看可行化松弛，保留原模型并说明放宽了哪些边界、幅度和代价。[IIS 与可行化松弛](https://guide.coap.online/copt/zh-doc/infeasible.html)

## 按需查手册

- QP、QCP、锥规划、SDP、非线性模型按当前版本核对凸性要求、建模接口和解状态。[各类模型](https://guide.coap.online/copt/zh-doc/modeling.html)
- 矩阵接口确认数组形状、广播、切片和稀疏约束构造。[矩阵建模](https://guide.coap.online/copt/zh-doc/matrix.html)
- 热启动、回调和多目标分别核对加载时机、允许的回调上下文、目标优先级和目标容差。[MIP 初始解](https://guide.coap.online/copt/zh-doc/mipstart.html) · [回调](https://guide.coap.online/copt/zh-doc/callback.html) · [多目标](https://guide.coap.online/copt/zh-doc/multiobj.html)
- 既有框架保留其模型结构，并检查安装版本和所选适配器。[Pyomo](https://guide.coap.online/copt/zh-doc/pyomointerface.html) · [PuLP](https://guide.coap.online/copt/zh-doc/pulpinterface.html) · [CVXPY](https://guide.coap.online/copt/zh-doc/cvxpyinterface.html)
