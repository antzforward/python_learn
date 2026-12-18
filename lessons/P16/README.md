# P16 · 向量场、矩形边界与面积积分

前置 P14、P15，需偏导与定积分。二维平面 X 向右、Z 向上，矩形 bounds=(x0,z0,x1,z1) 下界严格小于上界。给定实系数 (a,b,c)，场 F=(ax²−cz,bz²+cx)。

只改 [answer.py](answer.py)。三个函数分开验收，输入只读。除非题面另有说明，批量数值输出为 NumPy 数组，须保持约定形状，数值有限。

## L1 · Jacobian

`solve1(coeff, point)` point=(x,z)。返回形状 (2,2)，行按输出 (Fx,Fz)，列按输入 (x,z)。用 SymPy 生成。

## L2 · 内部与边界

`solve2(coeff, bounds)` 按逆时针遍历，先下边再右、上、左。返回 (散度面积积分, 二维旋度面积积分, 外通量, 环流)。旋度取 ∂Fz/∂x−∂Fx/∂z。分别用符号积分计算面域与四条边，禁止复用总数。

## L3 · 逐边检查

`solve3(coeff, bounds, orientation, outward)` orientation 为 ±1，正值逆时针，负值顺时针；outward 为真用外法向，否则内法向。两者独立。返回 4×2 数组，始终按下右上左标记边，列为法向通量和有向环流。

> [!warning]- 变式与误判
> 只比总和无法识别边号错位。翻转遍历不自动改变题给法向。保留一组通量与环流不同且非零的输入。

## 方法复核

- L1　说明轴次序。
- L2　分别说明两条验算路径。
- L3　说明法向与切向的独立性。

## 作答与校准

只编辑 [answer.py](answer.py)，保留函数签名。每一级可以单独检查。从仓库根目录运行，--check 不记分，实练阶段才运行个人评分。

```powershell
.\learn.bat grade P16 --check --seed 17
.\learn.bat grade P16 --level 1
.\learn.bat grade P16 --quiz
```

[课程目录](../README.md) · [评分与异常处理](../../docs/python-assessment.md)

> [!note]- 作答后的复核入口
> [验收样本与预测题](checks.py) · [独立参考](solution.py)。记录一次错误预测、最小反例和换条件后的结论。通过数值检查仍需说明实现方法与适用范围。
