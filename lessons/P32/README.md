# P32 · 从参数到可重放的实验包

前置 P04、P08–P12、P17、P27、P29–P31。选 P24 的高度场或 P19 的轨迹，在 answer.py 顶部指定 TRACK = "height" 或 "curve"。每级提供独立输入，无需引入其他课程的答案。只操作传入的临时目录，无需 GPU。

## L1 · 冻结输入与参考

solve1(folder,spec) 向现有空目录写入 UTF-8 的 spec.json 和 values.npy，返回 None。JSON 精确保留字典。数组为 C 连续 float64，不允许 pickle。

- 两类共用字段为 kind、width、height、gain、offset，宽 W、高 H 均大于 2。第 0 行和列下标均从 0 开始。
- height 是以米为单位的解析制造解，适合校准 P24。x 与 z 的端点区间分别是 [0,4] 和 [0,2]，x 沿列、z 沿行增加。数组形状 (H,W)，格点高度为 gain·x²+3z+offset。
- curve 沿用 P19 的等弧长规则。曲线 P(u)=(gain·u²,2gain·u²+offset)，0≤u≤1，gain>0。含首尾均匀取 W 个弧长样本，写入 (W,2) 位置数组，height 只作清单字段。注意参数匀速与弧长匀速的区别。

## L2 · 对齐、诊断与导出

solve2(folder,rows) 接收由测试预先生成的正确数据包和乱序读回记录列表。每条记录含 id（按 C 顺序展开的标量下标）、value 和 complete_ms（该条真实完成范围的毫秒数）。每个 ID 恰好出现一次。返回字典，count 为条数，first_bad 为首个绝对误差大于 1e-6 的 ID，全对为 None，max_error 为最大绝对误差，median_ms 为所有完成耗时的中位数。

在同一目录另写 report.json，与返回字典相同。另写 preview.png，模式 L，使用参考数组的二维形状，不转置；每项先按米乘 10，裁剪到 [0,255] 后四舍六入五成双。预览图仅用于展示，不参与真值计算。

## L3 · 在另一目录复验

solve3(folder) 只依赖该目录的 spec.json 和 values.npy，返回 (代码,首错标量 ID 或 None)。根据连续定义独立复算。依次检查形状 SHAPE、类型 DTYPE、数据不符 DATA，正常为 OK；仅 DATA 返回 ID，任一非有限数据也视为错误。绝对容差 1e-10。输入包不含对象数组，无其他损坏或恶意输入。不可改写任何源文件。测试会迁移到含空格和中文的路径，删除所有派生输出并替换参数或注入单个坏值。

> [!warning]- 防止两端重复同一个错误
> L2 只考 CPU 模拟读回数据；主张 GPU 性能须另留 P31 实测证据。L3 不得复用 L1 的生产函数验自己。讲评检查独立推导、测量口径和第一处分歧。

## 作答与校准

只编辑 [answer.py](answer.py)，保留函数签名。每一级可以单独检查。从仓库根目录运行，--check 不记分，实练阶段才运行个人评分。

```powershell
.\learn.bat grade P32 --check --seed 17
.\learn.bat grade P32 --level 1
.\learn.bat grade P32 --quiz
```

[课程目录](../README.md) · [评分与异常处理](../../docs/python-assessment.md)

> [!note]- 作答后的复核入口
> [验收样本与预测题](checks.py) · [独立参考](solution.py)。记录一次错误预测、最小反例和换条件后的结论。通过数值检查仍需说明实现方法与适用范围。
