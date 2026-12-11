---
name: copt-solver
description: Use when working with Cardinal Optimizer (COPT/杉数求解器), coptpy, or copt_cmd, including modeling, solving, checking results, diagnosing infeasibility, and migrating Gurobi models to COPT.
---

# 杉数求解器 COPT

优先沿用项目现有建模层和 Python 环境。已有 LP/MPS 模型文件时可直接用 `copt_cmd`，需要构造、修改或程序化读取模型时用 `coptpy`，现有 Pyomo、PuLP、CVXPY 项目可先核对其 COPT 后端。使用 COPT 9.0 手册定位 API；若实际版本不同，按该环境中的示例、类型声明和小模型验证行为。[官方中文手册](https://guide.coap.online/copt/zh-doc/)

## 按任务查阅

- 安装、许可证、命令行、文件导入导出 → [运行环境与命令行](references/runtime-cli.md)。
- 原生 Python、结果检查、不可行诊断、其他接口与高级功能入口 → [Python API 与结果](references/python.md)。
- Gurobi API、参数、回调或既有项目迁移 → [迁移与等价核验](references/gurobi-migration.md)。
- 要确认项目所用 Python 能实际求解时，用该解释器运行 [自检脚本](scripts/smoke_test.py)。自检结果只适用于运行测试的环境和所测用例。

## 求解与交付

1. 识别模型类型和入口，核对目标方向、变量类型与边界，以及约束方向。先在代表性小实例上验证，再按任务需要运行完整实例。
2. 调用求解后读取 `model.status`，并以 `model.getAttr(COPT.Attr.HasSol)` 判断能否读取目标值和变量值。对 MIP，按可用性记录界、相对间隙、时间和求解设置。区分容差范围内最优、局部最优、达到限制后仅有可行解和无可读解。
3. 用原始业务约束复核重要解值和目标分项。迁移时用同一输入对比模型和结果，说明基线来自实测、既有归档还是尚待获取。[求解状态](https://guide.coap.online/copt/zh-doc/constant.html) · [结果属性](https://guide.coap.online/copt/zh-doc/attribute.html)
