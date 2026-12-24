# python_learn

跨项目走读请打开[140 课统一顺序](file:///H:/slang-quicklearn-examples/docs/learning-order-140.md)与[新会话交接](file:///H:/slang-quicklearn-examples/docs/session-handoff.md)。本地总表在 Slang 仓库，运行本项目仍用原课号。

Python 库与科学计算练习。主环境使用 Windows x64、CPython 3.13 和 uv。依赖由 [pyproject.toml](pyproject.toml) 声明，[uv.lock](uv.lock) 固定解析结果。原来使用的 Conda 环境可以继续保留。

## 40 课走读与实练

[逐课目录与作答入口](lessons/README.md)包含 32 门主线、8 门选修和 120 个级别。[工程与图形计算路线](docs/python-roadmap.md)列出先修和穿插顺序。前 12 门从已有脚本走到可复验的高度场数据包，之后按数学参考、信号处理、资产工具和实验报告逐步展开。[评分说明](docs/python-assessment.md)列出各类练习如何识别误判。

每课只改 answer.py。走读时可用前两条命令校准，不记录个人分数。开始实练后再使用第三条。首次使用需先安装 uv，见下节。

```powershell
.\learn.bat grade P01 --check --seed 17
.\learn.bat grade core --check --seed 17
.\learn.bat grade P01 --quiz
```

[选修课环境和验收边界](docs/python-assessment.md)单独列出。未装 DCC 宿主时可运行数据检查，不可用它替代宿主成绩。

## 第一次运行

在已安装 uv 的 PowerShell 或 CMD 中进入仓库根目录，运行以下命令。首次同步需要网络；后续无需手动激活虚拟环境。

```powershell
.\learn.bat sync
.\learn.bat doctor
.\learn.bat test
.\learn.bat run "03Numpy\01 Numpy Quick Start\01 Quick Start.py"
```

默认环境保存在 `.venv`，包含 NumPy、SciPy、SymPy、Matplotlib、Pillow、NetworkX、pandas、Plotly、seaborn、SlangPy、pybind11、nanobind 等。命令行入口启用 Python UTF-8 模式，并提供本仓库的 `07networkx/graph_utils` 导入路径。运行脚本时保留调用者的工作目录，图像等相对路径输出会写在该目录。需要脚本旁的数据文件时，可先进入相应目录，再用启动器的完整路径调用。

VS Code 默认解释器为 `.venv\Scripts\python.exe`。若工作区已缓存旧 Conda 解释器，可用 **Python: Select Interpreter** 切换至上述路径，重新打开终端。批处理入口独立选择本项目环境。

## 自检

| 命令 | 验证范围 |
| --- | --- |
| `.\learn.bat doctor` | 实际解释器、UTF-8 状态和主要包版本 |
| `.\learn.bat audit` | 编译检查历史练习目录和根目录的 Python 文件，空文件单独列出，不执行示例 |
| `.\learn.bat test` | 导入基础库、运行选定科学计算示例，并在临时副本里自检评分器，无需显示窗口 |
| `.\learn.bat gpu vulkan` | 使用 Vulkan 运行 [Slang 缓冲区探针](tools/buffer_probe.slang) |
| `.\learn.bat gpu d3d12` | 使用 D3D12 运行同一探针 |
| `uv pip check` | 检查已安装包的版本依赖 |

GPU 自检把 5 行、13 列坐标传给 Slang，按每组 64 个线程调度并逐项回读。它只覆盖这台设备上的基础 Compute 通路。普通示例的语法检查、运行能力和数学正确性需分别判断。

## 专题隔离环境

专题依赖已写入锁文件，在首次调用相应命令时按需下载到 `.venvs/<专题名>`。每个专题带有基础科学计算依赖，不修改默认的 `.venv`。以下命令中的文件名可换成自己的脚本。

| 命令 | 使用场景 |
| --- | --- |
| `.\learn.bat taichi "19Taichi\01 Get Started\count_primes_ti.py"` | Taichi 和 Numba |
| `.\learn.bat torch "11sympy\Step01-Sympy\HeatEq-Module-04.py"` | PyTorch CUDA 12.8 与 NVIDIA 管理接口，首次下载较大 |
| `.\learn.bat interop "19Taichi\01 Get Started\tile_pad_ti.py"` | 同时导入 Taichi 与 PyTorch 的示例 |
| `.\learn.bat animation "01Python-Cookbook\Python-Cookbook3rd\01 Data Structures and Algorithms\Video\huffman_tree.py"` | 使用 Manim 环境执行脚本。定义场景类不等于渲染视频 |

CUDA 驱动、图形窗口和外部渲染程序各有独立要求。Blender、Unreal、Houdini 等内嵌解释器按宿主版本单独管理。

## 维护依赖

用 `uv add 包名` 添加基础依赖，或用 `uv add --group 组名 包名` 添加专题依赖。更新后保留项目清单与锁文件，重新运行自检。日常启动器使用 `--locked`，发现清单与锁文件不一致会直接报错。环境目录和缓存不进入 Git。
