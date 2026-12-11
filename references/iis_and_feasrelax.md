# 定位不可行与计算放宽量

保留原始模型与输入。给行、变量和指示约束保留业务名称，给 SOS 集合保留索引与业务对象的对应关系。以下代码先定位一个无法满足的交付量，再在单独的诊断模型中量化缺口。[不可行模型的处理](https://guide.coap.online/copt/zh-doc/infeasible.html)

## 提取 IIS

只在已确认不可行时计算 IIS。检查 `HasIIS` 和 `IsMinIIS`，分别判断是否有冲突集、是否已证实不可再删减。一个模型可能有多个冲突集。若状态为 `INF_OR_UNB`，先排查无界方向或在诊断副本上关闭预求解重新求解。[属性](https://guide.coap.online/copt/zh-doc/attribute.html)

```python
import coptpy as cp
from coptpy import COPT

def report_iis(model):
    model.solve()
    if model.status != COPT.INFEASIBLE:
        print("status", model.status)
        return
    model.computeIIS()
    if not model.getAttr(COPT.Attr.HasIIS):
        print("No IIS returned")
        return
    print("irreducible", model.getAttr(COPT.Attr.IsMinIIS))
    for var in model.getVars():
        lower = model.getVarLowerIIS(var)
        upper = model.getVarUpperIIS(var)
        if lower or upper:
            print("variable", var.name, "lower", lower, "upper", upper)
    for row in model.getConstrs():
        lower = model.getConstrLowerIIS(row)
        upper = model.getConstrUpperIIS(row)
        if lower or upper:
            print("row", row.name, "lower", lower, "upper", upper)
    for sos in model.getSOSs():
        if model.getSOSIIS(sos):
            print("SOS", sos.getIdx())
    for indicator in model.getGenConstrs():
        if model.getIndicatorIIS(indicator):
            print("indicator", indicator.getName())

with cp.Envr() as env, env.createModel("delivery") as model:
    units = model.addVar(ub=2, name="available")
    model.addConstr(units >= 3, name="delivery")
    report_iis(model)
```

本例冲突来自变量上界 2 和交付下界 3。要保留诊断证据，可在 `HasIIS` 成立时调用 `model.writeIIS("delivery.iis")`，选择新的输出路径。对于指示约束，传给 `getIndicatorIIS` 的是约束对象；`getGenConstrIndicators()` 返回的是约束构建器。[Python API](https://guide.coap.online/copt/zh-doc/pyapiref.html)

## 定量计算可行化松弛

假设可用库存是硬上限，只允许放宽交付要求，每少交一单位罚 1。用独立诊断模型保存这组假设。本例 `relaxlb` 返回有符号的边界改变量 −1，即交付下限从 3 降到 2。少交量为 1，惩罚目标为 1。

```python
import coptpy as cp
from coptpy import COPT

with cp.Envr() as env, env.createModel("delivery_relaxation") as model:
    units = model.addVar(ub=2, name="available")
    demand = model.addConstr(units >= 3, name="delivery")
    model.solve()
    if model.status == COPT.INFEASIBLE:
        model.setParam(COPT.Param.FeasRelaxMode, 0)
        model.feasRelax([units], None, None, [demand], [1.0])
        if model.getAttr(COPT.Attr.HasFeasRelaxSol):
            print("penalty", model.getAttr(COPT.Attr.FeasRelaxObj))
            print("lower-bound change", demand.relaxlb, "upper relaxation", demand.relaxub)
```

`feasRelax(vars, lbpen, ubpen, constrs, rhspen, uppen=None)` 可分别配置变量上下界和行的罚权。不同单位的罚权需有可解释的换算依据。报告受影响的边界、方向、数量和单位；原模型只有在业务允许调整并重新求解后才能给出可行方案。[可行化松弛](https://guide.coap.online/copt/zh-doc/infeasible.html)
