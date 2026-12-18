# PX02 · Numba 与两段计时

先修 P07、P30。在 taichi 专题解释器里使用 Numba。给定非空一维浮点数组。核的目标为逐项 x²+3x−2，返回同形同类型的独立数组。输入不可修改。

## L1 · 标量基线

solve1(x) 按标量顺序逐项计算，覆盖常量、负值和重复项。分别检查精度与输入是否共享内存。

## L2 · 编译核与计时

solve2(x,repeats) 返回 (CPUDispatcher 对象,最后一次输出,首次调用纳秒数,稳态耗时列表)。用 njit 创建未预编译的核，单独计时第一次调用，然后测 repeats 次同形状运行。使用单调时钟，计时区间包含输出生成。首次调用可能受机器状态影响，不要求比稳态慢。

## L3 · 步幅与尾项

solve3(x) 返回 (CPUDispatcher 对象,输出)。核须直接支持给定的正负步幅视图和不同精度，检查器会再次传入长度不同的数组。记录输入步幅、实际编译签名和首个不匹配的下标。

> [!warning]- 编译证据
> 检查 nopython 签名与可重复执行；人工检查计时位置和是否偷偷复制。耗时绝对值不计分。

## 作答与校准

只编辑 [answer.py](answer.py)，保留函数签名。每一级可以单独检查。从仓库根目录运行，--check 不记分，实练阶段才运行个人评分。先核对[专题运行条件](../../docs/python-assessment.md)。

```powershell
.\learn.bat grade PX02 --check --seed 17
.\learn.bat grade PX02 --level 1
.\learn.bat grade PX02 --quiz
```

[课程目录](../README.md) · [评分与异常处理](../../docs/python-assessment.md)

> [!note]- 作答后的复核入口
> [验收样本与预测题](checks.py) · [独立参考](solution.py)。记录一次错误预测、最小反例和换条件后的结论。通过数值检查仍需说明实现方法与适用范围。
