# 多语言与建模平台

先识别项目当前的语言、建模 API 和 COPT 版本。已有 `.lp` / `.mps` 文件时，可用 `copt_cmd model.mps opt` 做独立复核。已有建模层时，优先保留该框架。用适配器前核对其支持的模型类别和求解器版本，尤其是二次、锥、非线性、回调和多目标功能。[COPT 9.0 接口总览](https://guide.coap.online/copt/zh-doc/intro.html) · [官方发布仓库](https://github.com/COPT-Public/COPT-Release)

## 官方语言接口

| 语言 | 入口和依赖 | 安装包示例与手册 |
| --- | --- | --- |
| C | `copt.h`。Windows MSVC 链接 `lib/copt.lib`，运行时加载 `bin/copt.dll`。 | `examples/c/lp_ex1.c`、`examples/c/solvemps.c`。[C 入门](https://guide.coap.online/copt/zh-doc/cinterface.html) · [API](https://guide.coap.online/copt/zh-doc/capiref.html) |
| C++ | `coptcpp.h`。示例还引用 `include/coptcpp_inc`。Windows MSVC 用 `lib/copt_cpp.lib`。MinGW 从示例 Makefile 核对 MSVCRT/UCRT 对应的 DLL。 | `examples/cpp/lp_ex1.cpp`。[C++ 入门](https://guide.coap.online/copt/zh-doc/cppinterface.html) · [API](https://guide.coap.online/copt/zh-doc/cppapiref.html) |
| C# | Windows .NET Framework 示例引用 `bin/copt_cs.dll`，同一进程从 `bin` 加载原生依赖。其他 .NET 目标用安装包自带的项目文件核对程序集和运行时。 | `examples/vscsharp/lp_ex1.cs`、`examples/csharp/dotnetprojects`。[C# 入门](https://guide.coap.online/copt/zh-doc/csharpinterface.html) · [API](https://guide.coap.online/copt/zh-doc/csharpapiref.html) |
| Java | 编译和运行的 classpath 都包含 `lib/copt.jar`，JNI 与原生求解库取自同一套 SDK。 | `examples/java/Lp_ex1.java`。[Java 入门](https://guide.coap.online/copt/zh-doc/javainterface.html) · [API](https://guide.coap.online/copt/zh-doc/javaapiref.html) |
| Fortran | 按安装包的 `examples/fortran/Makefile` 或 Visual Fortran 项目配置，核对 `copt_fortran` 与 `copt` 库和编译器。 | `examples/fortran/lp_ex1.f`、`examples/fortran/runmps.f`。[官方发布仓库](https://github.com/COPT-Public/COPT-Release) |
| Python | 在项目解释器中用 `coptpy` 建模或操作已有模型。 | [默认 Python 主线](../SKILL.md) |
| Julia | 在项目环境中安装 `COPT.jl`，JuMP 中用 `Model(COPT.Optimizer)`。SDP 示例使用 `COPT.ConeOptimizer`。核对 wrapper 实际加载的求解器版本。 | [官方 COPT.jl](https://github.com/COPT-Public/COPT.jl) · [JuMP 用法](https://jump.dev/JuMP.jl/stable/packages/COPT/) |

Windows 原生接口需要编译器、运行时和 COPT 库的架构匹配。编译期找不到头文件、链接期找不到符号、运行期加载失败、许可证失败及模型无解需要分别诊断。C/C++ 在 Visual Studio 中可从 `examples/c/vsprojects` 或 `examples/cpp/vsprojects` 打开 `lp_ex1.vcxproj`，选择已安装的 x64 工具集。Linux 和 macOS 的共享库名和加载方式按对应发行包的示例核对。

## Windows 首次运行

以下命令使用已设置的 `COPT_HOME` 和许可。请在可写的空目录中执行，示例会生成编译产物和模型文件。

```powershell
$bin = Join-Path $env:COPT_HOME 'bin'
$env:Path = "$bin;$env:Path"
$jar = Join-Path $env:COPT_HOME 'lib\copt.jar'
javac -cp $jar -d . (Join-Path $env:COPT_HOME 'examples\java\Lp_ex1.java')
java "-Djava.library.path=$bin" -cp ".;$jar" Lp_ex1
```

使用 Windows .NET Framework 自带的 x64 C# 编译器时，可运行安装包自带的 Visual Studio 版示例。

```powershell
$bin = Join-Path $env:COPT_HOME 'bin'
$env:Path = "$bin;$env:Path"
Copy-Item -LiteralPath (Join-Path $bin 'copt_cs.dll') -Destination .
$csc = Join-Path $env:WINDIR 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
& $csc /nologo /platform:x64 /reference:copt_cs.dll /out:lp_ex1.exe (Join-Path $env:COPT_HOME 'examples\vscsharp\lp_ex1.cs')
.\lp_ex1.exe
```

两个官方 LP 示例的最优目标值约为 `3.5783333333`。核对日志中报告的版本、终止状态和目标值。以上 Java 与 C# 命令已在 Windows x64 的 COPT 9.0.1 验证。[官方 LP 模型](https://guide.coap.online/copt/zh-doc/modeling.html)

## 各接口怎样判断求解结果

- **C** 用 `COPT_CreateEnv`、`COPT_CreateProb` 建立模型，按需用 `COPT_ReadLp` 或 `COPT_ReadMps` 导入，再调用 `COPT_Solve`。逐次检查 API 返回值，随后另读 `COPT_INTATTR_STATUS` 和 `COPT_INTATTR_HASSOL`，确认有解再读 `COPT_DBLATTR_OBJVAL`。清理时先释放模型，再释放环境。[C API](https://guide.coap.online/copt/zh-doc/capiref.html)
- **C++、C#、Java** 使用各 SDK 的建模对象和常量。按示例匹配 `Solve()` 或 `solve()` 的大小写，按实际 SDK 读 `Status`、`HasSol`、`ObjVal`。在 C# 与 Java 中通过相应的整数和浮点属性访问方法获取这些值。MIP 进一步检查 `ObjBound` 和 `BestGap` 是否可用。[求解结果属性](https://guide.coap.online/copt/zh-doc/attribute.html)
- **JuMP** 分别检查 `termination_status(model)` 和 `primal_status(model)`，确认有可用原始解后再取 `objective_value(model)` 和变量值。[JuMP COPT 接口](https://jump.dev/JuMP.jl/stable/packages/COPT/)

## 建模平台与社区接口

- **AMPL** 在环境中找到安装包的 `coptampl`，模型中用 `option solver coptampl;` 选择求解器。检查 AMPL 返回的求解状态和选项是否生效。[AMPL 接口](https://guide.coap.online/copt/zh-doc/amplinterface.html)
- **GAMS** 使用 GAMS 自带的 COPT 集成，按版本检查求解器是否可用。对 MIP 可用 `option mip = copt;` 选择求解器，重点区分求解器状态和模型状态。[GAMS COPT 手册](https://www.gams.com/latest/docs/S_COPT.html)
- **AIMMS** 在求解器配置中选择 COPT，按 AIMMS 的映射核对模型类型和选项。[AIMMS COPT 手册](https://documentation.aimms.com/user-guide/aimms-ide/Solvers/COPT/COPT.html)
- **MATLAB** 的 COPT 安装包 `lib/matlab/matlab-en.txt` 指向社区项目，例如 COPT-MATLAB 和 YALMIP。按社区项目文档核对 MATLAB、COPT 和二进制运行库版本。[社区 COPT-MATLAB](https://github.com/leavesgrp/COPT-MATLAB)
## C++、Java、C# 调用已有模型

下列是各自程序入口内的最小求解片段，使用同一个可读的 `model.mps`。C++ 包含 `coptcpp.h`，Java 导入 `copt.*` 并处理 `CoptException`，C# 使用 `using Copt;`。在上文列出的官方示例工程中可以复用对应的编译、链接与异常处理设置。

```cpp
Envr env;
Model m = env.CreateModel("check");
m.Read("model.mps");
m.Solve();
if (m.GetIntAttr(COPT_INTATTR_HASSOL))
    std::cout << m.GetDblAttr(COPT_DBLATTR_OBJVAL) << '\n';
```

```java
Envr env = new Envr();
Model m = env.createModel("check");
m.read("model.mps");
m.solve();
if (m.getIntAttr(copt.IntAttr.HasSol) != 0)
    System.out.println(m.getDblAttr(copt.DblAttr.ObjVal));
```

```csharp
Envr env = new Envr();
Model m = env.CreateModel("check");
m.Read("model.mps");
m.Solve();
if (m.GetIntAttr(Copt.IntAttr.HasSol) != 0)
    System.Console.WriteLine(m.GetDblAttr(Copt.DblAttr.ObjVal));
```

## 框架最小调用

以下三个 Python 框架各自求解同一 LP，即在 `0 ≤ x ≤ 2` 上最大化 `x`。分别在安装了该框架及适配器的环境运行，预期最优值均为 2。

**Pyomo** 使用安装包的 `lib/pyomo/copt_pyomo.py`。将其放在脚本目录或加入项目的模块搜索路径，导入时会注册 `copt_direct`，依赖项目解释器中的 `coptpy`。[Pyomo 接口](https://guide.coap.online/copt/zh-doc/pyomointerface.html)

```python
import pyomo.environ as pyo
import copt_pyomo

m = pyo.ConcreteModel()
m.x = pyo.Var(bounds=(0, 2))
m.obj = pyo.Objective(expr=m.x, sense=pyo.maximize)
result = pyo.SolverFactory("copt_direct").solve(m)
if pyo.check_optimal_termination(result):
    print(pyo.value(m.obj))
```

**CVXPY** 在当前解释器的 `installed_solvers()` 中核对 `COPT`。用框架的状态字段区分精确最优与精度受限的解。[CVXPY 接口](https://guide.coap.online/copt/zh-doc/cvxpyinterface.html)

```python
import cvxpy as cvx

x = cvx.Variable()
problem = cvx.Problem(cvx.Maximize(x), [x >= 0, x <= 2])
problem.solve(solver=cvx.COPT)
if problem.status == cvx.OPTIMAL:
    print(problem.value)
```

**PuLP** 的 `COPT_DLL` 需要可加载的 COPT 原生库。用 `pulp.listSolvers(onlyAvailable=True)` 检查当前 PuLP 版本能发现的后端。[PuLP 接口](https://guide.coap.online/copt/zh-doc/pulpinterface.html)

```python
import pulp

m = pulp.LpProblem("capacity", pulp.LpMaximize)
x = pulp.LpVariable("x", 0, 2)
m += x
status = m.solve(pulp.COPT_DLL())
if status == pulp.LpStatusOptimal:
    print(pulp.value(m.objective))
```

**AMPL** 确认 `coptampl` 位于可执行路径后，可在 AMPL 会话中运行。[AMPL 接口](https://guide.coap.online/copt/zh-doc/amplinterface.html)

```ampl
var x >= 0, <= 2;
maximize revenue: x;
option solver coptampl;
solve;
display solve_result, x;
```
