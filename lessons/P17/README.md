# P17 · 求积预算、截断与真实误差

前置 P13–P15 和一元定积分。区间允许反向，N 为正整数。函数 f 接收标量或数组并按位置返回等形状值。一次向量调用中的每个采样点都计入预算。

只改 [answer.py](answer.py)。三个函数分开验收，输入只读。除非题面另有说明，批量数值输出为 NumPy 数组，须保持约定形状，数值有限。

## L1 · 固定步长

`solve1(coeff, a, b, n)` 用 N 个子区间的复合中点规则积分 Ax²+Bx+C；coeff=(A,B,C)。返回长度 2 的数组 (估计值,子区间有向宽度)。

## L2 · 固定节点和自适应

`solve2(f, a, b, n)` 对同一个 f 先调用 scipy.integrate.fixed_quad 的 N 点求积，再调用 quad（epsabs=epsrel=1e−10）。返回 (固定值,自适应值,固定采样点数,自适应采样点数)。不得绕开给定 f。测试函数为光滑低次多项式。

## L3 · 窄峰

`solve3(f, a, b, center, width, truth)` f 为单位高的窄高斯 exp(−((x−center)/width)²)，width>0。truth 为独立数学参考，仅用于计算误差。复核时检查积分值是否实际来自函数采样，直接返回 truth 不满足方法要求。对给定正向区间分别使用默认 quad 与带中心及两侧 8 倍宽度处分段点的 quad，绝对容差 1e−12。返回 (默认值,分段值,分段方法自报误差,分段值与 truth 的绝对差)。

> [!warning]- 变式与误判
> 自适应程序可能在窄峰附近没有取样。自报误差不能当真实误差。实际调用次数由夹具记录，不允许仅报告 N 次 Python 调用。

## 方法复核

- L1　给出一次函数的对照。
- L2　指出如何建立独立计数。
- L3　说明分段点的作用及其他库版本下的限制。

## 作答与校准

只编辑 [answer.py](answer.py)，保留函数签名。每一级可以单独检查。从仓库根目录运行，--check 不记分，实练阶段才运行个人评分。

```powershell
.\learn.bat grade P17 --check --seed 17
.\learn.bat grade P17 --level 1
.\learn.bat grade P17 --quiz
```

[课程目录](../README.md) · [评分与异常处理](../../docs/python-assessment.md)

> [!note]- 作答后的复核入口
> [验收样本与预测题](checks.py) · [独立参考](solution.py)。记录一次错误预测、最小反例和换条件后的结论。通过数值检查仍需说明实现方法与适用范围。
