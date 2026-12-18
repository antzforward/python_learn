# P14 · 符号导数到批量参考

前置 P07、P13 与偏导数。使用 SymPy diff、lambdify 和 NumPy。批量输出的最后一轴固定为 (函数值, 对 x 的偏导, 对 t 的偏导)。

只改 [answer.py](answer.py)。三个函数分开验收，输入只读。除非题面另有说明，批量数值输出为 NumPy 数组，须保持约定形状，数值有限。

## L1 · 只换求导变量

`solve1(expr, axis)` expr 为实符号表达式，axis 为其中一个实符号。返回精确的符号偏导，不要自行按名字重建变量。

## L2 · 固定波形

`solve2(x, t, a, k, w)` x、t 可广播，a、k、w 为标量。波形为 a sin(kx−wt)，相位单位弧度。以符号运算构造参考，返回形状 broadcast(x,t)+(3,) 的结果。

## L3 · 更换表达式与参数顺序

`solve3(expr, order, values)` order 是符号元组，含名为 x、t 的两个实符号及额外参数。values 与之逐项对应，允许标量。返回广播后追加三通道的数组，常数导数也按所有输入的共同形状展开。

> [!warning]- 变式与误判
> 对称系数掩盖 x 与 t 的交换。验收保留非单位频率、负号、零导数、额外参数顺序和交叉项。

## 方法复核

- L1　指出符号假设如何保留。
- L2　指出链式因子。
- L3　补一个常量导数的样本。

## 作答与校准

只编辑 [answer.py](answer.py)，保留函数签名。每一级可以单独检查。从仓库根目录运行，--check 不记分，实练阶段才运行个人评分。

```powershell
.\learn.bat grade P14 --check --seed 17
.\learn.bat grade P14 --level 1
.\learn.bat grade P14 --quiz
```

[课程目录](../README.md) · [评分与异常处理](../../docs/python-assessment.md)

> [!note]- 作答后的复核入口
> [验收样本与预测题](checks.py) · [独立参考](solution.py)。记录一次错误预测、最小反例和换条件后的结论。通过数值检查仍需说明实现方法与适用范围。
