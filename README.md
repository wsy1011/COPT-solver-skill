# COPT Solver Skill

基于杉数求解器 9.0 中文手册整理的独立 Codex 技能，适合用 `coptpy` 建模、用 `copt_cmd` 求解模型文件、排查不可行问题，以及将现有 Gurobi 项目迁移到 COPT。

- 技能入口见 [SKILL.md](skills/copt-solver/SKILL.md)。
- 在 Codex 的技能目录中放入或链接整个 `skills/copt-solver` 目录，再在对话中说「请使用 `$copt-solver` 检查当前模型并核对求解结果」。[Codex 技能安装说明](https://learn.chatgpt.com/docs/build-skills)
- 在已配置 COPT 的项目 Python 环境下，从仓库根目录运行 `python skills/copt-solver/scripts/smoke_test.py`。测试覆盖 LP、MIP、MPS 写入与读回，以及不可行模型的 IIS。

技能以 COPT 9.0 为文档基线，仍需安装所用接口并按官方说明配置许可。[杉数求解器中文手册](https://guide.coap.online/copt/zh-doc/)

需要复现旧版项目时，可查阅 2026 年 1 月 30 日归档的 COPT 8.0.1 英文手册。技能中的现行 API 示例以 9.0 手册和本机 9.0.1 实测为准。[arXiv:2208.14314v4](https://arxiv.org/abs/2208.14314v4)
