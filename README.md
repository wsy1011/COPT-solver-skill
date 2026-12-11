# COPT Solver Skill

面向杉数求解器（COPT 9.0）的非官方 Agent Skill，适用于 Claude Code、Codex、Antigravity、WorkBuddy 等支持 Agent Skills 的工具。Agent 会沿用项目已有的语言和建模框架；新项目未指定接口时，默认使用 Python 的 `coptpy`。

## 为什么做这个项目

写过运筹优化论文或做过工程求解的同学大概都有同感：在国内，Gurobi 和 IBM ILOG CPLEX 的获取与使用门槛正变得越来越高。尤其是在 [Gurobi 停止受理中国内地、香港和澳门的免费学术许可申请](https://support.gurobi.com/hc/en-us/articles/33982552193937) 之后，将工作流迁移至国产高性能求解器已是大势所趋。

**杉数求解器（COPT）** 拥有出色的求解性能与完善的学术许可政策，但不少研究者在初次切换时，仍会在环境配置、API 细节差异以及日志排查上耗费额外时间。因此，我自发制作了这个 **COPT Solver Skill**——希望借助大家日常使用的 AI Agent，让每一次从零上手都更顺畅。

## 快速安装与调用

**下载 ZIP（v1.0.0）**：解压后，将整个 `copt-solver` 文件夹放入 Agent 的 `skills/` 目录。[下载 v1.0.0 安装包](https://github.com/wsy1011/COPT-solver-skill/releases/download/v1.0.0/copt-solver-v1.0.0.zip)

使用 Node.js 22.20+，在需要使用 Skill 的项目目录运行以下任一命令，按提示选择 Agent。跨项目安装可加 `-g`。[skills CLI](https://github.com/vercel-labs/skills#install-a-skill)

```sh
# 从本地仓库安装，将路径换成本机仓库位置
npx skills add "/path/to/COPT-solver-skill" --skill copt-solver

# 从 GitHub 安装
npx skills add wsy1011/COPT-solver-skill --skill copt-solver
```

安装后可在 Codex 中输入下面的请求。

> $copt-solver 这个模型返回 INFEASIBLE。请用 IIS 找出冲突的约束和变量边界，并解释它们为什么不能同时满足。

## 按任务查阅

[SKILL.md](SKILL.md) 提供可直接运行的 Python 线性规划示例。其他任务按需查阅对应专题。

| 任务 | 对应指南 |
| --- | --- |
| 在 C、C++、C#、Java、Fortran、Julia 或现有建模框架中调用 COPT | [多语言与建模平台](references/lang_non_python.md) |
| 核对 Gurobi / CPLEX 与 COPT 的 API、参数、回调和结果 | [迁移与等价核验](references/migration_gurobi.md) |
| 建立二阶锥、指数锥、半定、非线性或矩阵模型 | [特殊模型与矩阵建模](references/problem_types.md) |
| 找出冲突的约束和变量边界，计算恢复可行所需的放宽量 | [IIS 与可行化松弛](references/iis_and_feasrelax.md) |
| 看懂求解日志，提供 MIP 初始解，配置调优或 PDLP GPU | [求解日志与性能](references/tuning_and_gpu.md) |

已在 Windows 的 COPT 9.0.1 环境中实测原生 Python、Java、C#，以及 Pyomo、CVXPY、PuLP 的求解示例。

## 环境自检

在仓库根目录用项目的 Python 解释器运行[自检脚本](scripts/diagnose_env.py)，可检查 `coptpy` 版本、许可证路径和求解连通性。

```sh
python scripts/diagnose_env.py
```

通过时应看到 `LP: PASS (status=1, x=2, y=1, objective=5)`。限规模许可也能求解该小模型，具体授权模式见求解日志。

## 在论文中引用 COPT

Ge, D., Huangfu, Q., Wang, Z., Wu, J., & Ye, Y. (2023). *Cardinal Optimizer (COPT) user guide*. Cardinal Operations. [https://guide.coap.online/copt/en-doc/](https://guide.coap.online/copt/en-doc/)

## 参考资料

- [COPT 官网](https://copt.shanshu.ai/)
- [COPT 官方中文手册](https://guide.coap.online/copt/zh-doc/)
