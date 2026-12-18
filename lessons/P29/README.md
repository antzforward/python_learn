# P29 · 实验记录对齐与错误定位

前置 P04、P08。用 pandas 处理真实 CSV 和 DataFrame。六列依次为 lesson、sample、device、repeat、unit、value。前四项组成复合键。lesson、sample、device、unit 是非空字符串；repeat 是非负整数；value 是有限浮点数。调用方输入不可修改。

## L1 · 保留原始记录身份

solve1(path) 读取 UTF-8 CSV，返回原列序与原行序的 DataFrame，字符串保持原文，特别注意前导零和字面标签 NA。repeat 用整数类型，value 用浮点类型。输入符合上述契约，仅检查读取正确性。

## L2 · 按键匹配

solve2(reference, measured) 处理键唯一、两侧覆盖完全相同且单位匹配的表。返回按复合键升序排列的 (键元组, 实测减参考) 列表。单独重排实测行或修改同一个样本的重复轮次，不应混淆设备和课号。

## L3 · 完整性诊断

solve3(reference, measured) 返回按键、错误码升序的 (键元组, 错误码) 列表。每个键只返回一项，按优先级依次判定：任一侧键重复为 DUP，缺参考为 EXTRA，缺实测为 MISSING，单位不同为 UNIT，任一数值非有限为 NONFINITE。正常键不输出。只有 value 允许出现 NaN 或无穷。

> [!warning]- 误判与复核
> 内连接可能丢掉关键异常。只检测 sample 会把同一测量对象在不同设备或重复轮次的记录混在一起。复核检查是否先处理重复键，再做一对一对齐。

## 作答与校准

只编辑 [answer.py](answer.py)，保留函数签名。每一级可以单独检查。从仓库根目录运行，--check 不记分，实练阶段才运行个人评分。

```powershell
.\learn.bat grade P29 --check --seed 17
.\learn.bat grade P29 --level 1
.\learn.bat grade P29 --quiz
```

[课程目录](../README.md) · [评分与异常处理](../../docs/python-assessment.md)

> [!note]- 作答后的复核入口
> [验收样本与预测题](checks.py) · [独立参考](solution.py)。记录一次错误预测、最小反例和换条件后的结论。通过数值检查仍需说明实现方法与适用范围。
