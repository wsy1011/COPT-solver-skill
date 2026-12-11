# COPT 运行环境与命令行

## 定位接口和版本

- 在实际运行项目的 Python 中用 `python -m pip show coptpy` 或 `importlib.metadata.version("coptpy")` 核对版本。导入成功只证明 Python 接口可以加载，创建 `Envr()` 并跑小模型才能验证求解入口。
- Windows 使用 `Get-Command copt_cmd` 定位 CLI。已开启的终端可能继承旧的环境变量。检查当前进程值和用户级配置，例如 `[Environment]::GetEnvironmentVariable("COPT_HOME", "User")`，必要时新开终端。若未加入 PATH，可直接调用安装目录下 `bin/copt_cmd.exe`。
- 安装包自带的 `docs/copt-userguide_cn/index.html`、`examples` 和 Python 包中的 `coptcore.pyi` 可用于离线确认当前构建行为。独立 CLI 和 Python wheel 分别报告版本，遇到行为差异时记录两边的版本和构建日期。
- Python 依赖装到项目选择的解释器中。优先按项目版本约束安装官方 wheel。Windows ZIP 安装、环境变量配置和离线 Python 接口见官方说明。[安装与授权](https://guide.coap.online/copt/zh-doc/install.html) · [Python 接口](https://guide.coap.online/copt/zh-doc/pythoninterface.html)

## 旧版复现

Ge 等人在 arXiv 归档的英文手册 v4（2026 年 1 月 30 日）对应 **COPT 8.0.1**，可用于核对旧脚本和归档日志。具体差异可查两版手册的 *Attributes* 章节。8.0.1 文档分别列出 `HasLpSol`、`HasMipSol`，并以 `BestBnd` 表示整数求解中的界。9.0 文档优先使用 `HasSol` 和 `ObjBound`，本技能的结果检查采用这套接口。复现旧项目时记录实际求解器版本，并用对应版本的接口验证。[8.0.1 英文归档](https://arxiv.org/abs/2208.14314v4) · [9.0 属性说明](https://guide.coap.online/copt/zh-doc/attribute.html)

## 本地许可

成对配置 `license.dat` 和 `license.key`。可以在同时存放两个文件的目录中运行 `copt_licgen -v`，并检查本地校验结果。`COPT_LICENSE_DIR` 指向许可证目录。遇到授权警告或仅有限规模求解时，核实当前进程看到的许可目录和实际加载行为。交付日志时仅摘录状态，许可证文件及密钥留在本机许可目录。[许可证配置和常见问题](https://guide.coap.online/copt/zh-doc/install.html) · [常见问题](https://guide.coap.online/copt/zh-doc/faq.html)

## 命令行示例

```powershell
copt_cmd "model.mps" opt
copt_cmd -c "read model.lp; set TimeLimit 60; opt"
```

多步流程也可写入脚本再用 `copt_cmd -i commands.txt` 执行。以下是一个包含解文件导出的脚本，文件名按实际输入调整。使用新输出路径，并在求解日志确认有解后核验输出。

```text
read model.lp
opt
write run.sol
```

读取日志中的终止状态和目标值，MIP 进一步核对 incumbent、bound 和 gap。进程退出码只用于判断命令运行结果。用 LP 阅读代数结构，用 MPS 交换受支持的模型，并核验读回后的目标方向、整数变量、边界和系数。特殊约束、多目标和求解器扩展需要单独验证。[命令行工具](https://guide.coap.online/copt/zh-doc/cmdline.html) · [文件格式](https://guide.coap.online/copt/zh-doc/fileformats.html) · [求解日志](https://guide.coap.online/copt/zh-doc/logging.html)
