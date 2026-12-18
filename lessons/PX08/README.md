# PX08 · Unreal 临时资产清单与可重复校验

先修 P04、P27。评分器在临时目录创建独立项目，启用编辑器 Python 插件，通过无界面 Commandlet 工作。用给定的 store 适配器操作该项目内的 Material 资产。不要打开其他项目，禁止访问个人资产。--contract 只能验证纯数据，不代替编辑器。

## L1 · 清单

solve1(path) 读取 UTF-8 JSON 列表。每项含 name 和 depends，后者为资产名列表。输入名称只含 ASCII 字母和数字，依赖名可能尚未在项目中存在。返回按名称排序的 (名称,去重且排序的依赖名元组) 列表，不允许重复名称，重复时抛 ValueError。

## L2 · 只读诊断

solve2(records,store) 接收 L1 格式记录。store.exists(name) 只查当前测试目录。按字典序返回所有 (使用者,缺失的依赖名)；不改变已有资产。即使同一个缺失项被多处使用，也要保留全部引用者。

## L3 · 修复与二次运行

solve3(records,store) 只补齐当前缺失的依赖，调用 store.create(name)，每个名字最多一次。若创建成功返回 True，失败返回 False。先按名字排序处理，返回 (新建名列表,失败名列表)。失败不能阻断其他项。再次运行不得重建已存在项。解除注入的失败后再检查恢复和第三次无操作。

> [!warning]- 验收范围
> 真实宿主检查资产是否存在和保存、提交次数及依赖状态。清单描述的是本题给定的依赖，不检测 Unreal 中任意对象的真实引用关系。数据模式不创建任何 UE 资产。

## 作答与校准

只编辑 [answer.py](answer.py)，保留函数签名。每一级可以单独检查。从仓库根目录运行，--check 不记分，实练阶段才运行个人评分。先核对[专题运行条件](../../docs/python-assessment.md)。第一条命令仅校验纯数据。第二条需要真实宿主。指定 --contract 时禁止个人评分。

```powershell
.\learn.bat grade PX08 --check --contract --seed 17
.\learn.bat grade PX08 --check --seed 17 --timeout 240
.\learn.bat grade PX08 --quiz --timeout 240
```

[课程目录](../README.md) · [评分与异常处理](../../docs/python-assessment.md)

> [!note]- 作答后的复核入口
> [验收样本与预测题](checks.py) · [独立参考](solution.py)。记录一次错误预测、最小反例和换条件后的结论。通过数值检查仍需说明实现方法与适用范围。
