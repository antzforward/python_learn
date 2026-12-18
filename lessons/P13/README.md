# P13 · 精确值、假设与分段定义

前置 P03、P08 和基本代数。使用 SymPy。输入 p、q 是整数，q 非零。digits 是十进制有效数字数。只接收给定表达式，禁止从任意文本执行代码。

只改 [answer.py](answer.py)。三个函数分开验收，输入只读。除非题面另有说明，批量数值输出为 NumPy 数组，须保持约定形状，数值有限。

## L1 · 表示与假设

`solve1(p, q, digits, positive)` 返回三元组 (精确有理数 p/q，按 digits 位产生的 SymPy 浮点数，实符号 x)。positive 为真时将 x 限制为正，为假时不额外限制正负。

## L2 · 替换与精度

`solve2(expr, x, p, q, digits)` expr 是由符号 x 构成的多项式或 Piecewise。先精确代入 p/q，再求 digits 位近似，返回 (精确表达式，SymPy 数值)。测试含大整数相减后的微小余量。

## L3 · 边界与定义域

`solve3(p, q, mode)` mode 为 real 或 positive。对分段函数 f(x) 在 x<0 取 −x，x≥0 取 x²，但 x=1 始终无定义。positive 模式只接受严格正值。返回精确值，无定义或超出指定域返回 None。

> [!warning]- 变式与误判
> 不要把没声明正号的符号当作负数，也不要先做 Python 浮点除法再补精度。核验用数学等价与独立精度参考。

## 方法复核

- L1　说明精度在何处建立。
- L2　大数相减会怎样隐藏输入误差？
- L3　分别列出假设和函数定义限制。

## 作答与校准

只编辑 [answer.py](answer.py)，保留函数签名。每一级可以单独检查。从仓库根目录运行，--check 不记分，实练阶段才运行个人评分。

```powershell
.\learn.bat grade P13 --check --seed 17
.\learn.bat grade P13 --level 1
.\learn.bat grade P13 --quiz
```

[课程目录](../README.md) · [评分与异常处理](../../docs/python-assessment.md)

> [!note]- 作答后的复核入口
> [验收样本与预测题](checks.py) · [独立参考](solution.py)。记录一次错误预测、最小反例和换条件后的结论。通过数值检查仍需说明实现方法与适用范围。
