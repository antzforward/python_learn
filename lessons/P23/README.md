# P23 · 从振子状态到可核对的时间序列

前置 P08、P17。单位质量，初始时刻 t=0，位移 x 为米，速度 v 为米每秒。方程 x″+γx′+ω²x=0。ω>0，γ≥0。初态 initial=(x,v)，时间序列 times 从零严格递增，至少两点。

只改 [answer.py](answer.py)。三个函数分开验收，输入只读。除非题面另有说明，批量数值输出为 NumPy 数组，须保持约定形状，数值有限。

## L1 · 状态与导数

`solve1(initial, omega, gamma)` 输入单个状态。返回一维 (位移的时间导数,速度的时间导数,单位质量机械能)。

## L2 · 同时间比较

`solve2(initial, omega, gamma, times)` times 等间距。分别实现显式 Euler（每步使用同一旧状态）和 scipy.integrate.solve_ivp。返回 (Euler 状态,自适应解状态)，两者形状均为 (len(times),2)，列为 (x,v)。严格按 times 输出，参考轨迹误差要求 atol=rtol=2e−8。

## L3 · 相位、能量与输出网格

`solve3(initial, omega, gamma, times)` times 可不等距。用 DOP853、rtol=1e−10、atol=1e−12，取连续插值供查询。返回 (N×4 数组,内部接受步数)，列为 x、v、能量和相位。能量为 (v²+ω²x²)/2，诊断相位为 atan2(−v/ω,x)，单位弧度；输入不含零初态。步数指积分器实际接受的时间区间数，不计初始点。

> [!warning]- 变式与误判
> 只改变输出点密度，固定初态、终止时间和积分配置，内部步数应不变。相位按圆周距离比较；有阻尼时的诊断相位不等同于匀速增加的相角。

## 方法复核

- L1　指明两个状态分量的单位。
- L2　指出更新是否混用了新旧值。
- L3　用求解器记录证明返回的步数。

## 作答与校准

只编辑 [answer.py](answer.py)，保留函数签名。每一级可以单独检查。从仓库根目录运行，--check 不记分，实练阶段才运行个人评分。

```powershell
.\learn.bat grade P23 --check --seed 17
.\learn.bat grade P23 --level 1
.\learn.bat grade P23 --quiz
```

[课程目录](../README.md) · [评分与异常处理](../../docs/python-assessment.md)

> [!note]- 作答后的复核入口
> [验收样本与预测题](checks.py) · [独立参考](solution.py)。记录一次错误预测、最小反例和换条件后的结论。通过数值检查仍需说明实现方法与适用范围。
