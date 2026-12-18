# P09 · 可复核的数值曲线

前置 P04、P07。每级返回 Matplotlib 的 Figure，可使用 Figure().subplots() 准备坐标轴。不要调用 show。每个 x 值单位为秒，y 为米。曲线下标按绘制顺序计。

只改 [answer.py](answer.py)。三级使用独立输入，保留各级签名。

## L1 · 一条曲线

solve1(x,y) 返回恰有一个 Axes 的 Figure，包含一条标为 height 的折线。横纵轴标签分别为 t (s)、h (m)。必须保留原始横坐标。

## L2 · 原值和误差分开

solve2(x,reference,a,b) 返回上下两轴。上轴三线依次为 reference、a、b，下轴两线为各近似相对 reference 的有符号误差，次序 a、b，纵轴标签 error (m)。两个轴均沿用原 x，子图标题自选。

## L3 · 缺失样本的诊断

solve3(x,y,path) 返回 (Figure,有效点的原始索引列表)。图中按 L1 约定画一条曲线，保留全部 x，非有限 y 用 NaN 断线，不能靠直接删点跨越空隙。保存该图至给定 PNG 路径。

> [!warning]- 变式与复核
> 相同纵值换成不均匀时间轴，删除无效点和保留断线的图形因果不同。检查曲线数据和图像可读性，选色、遮挡、导出的图是否与返回图一致另行复核。

## 作答记录

保留一个预测、一处输入变化和一个可复现的失败样本。

## 作答与校准

只编辑 [answer.py](answer.py)，保留函数签名。每一级可以单独检查。从仓库根目录运行，--check 不记分，实练阶段才运行个人评分。

```powershell
.\learn.bat grade P09 --check --seed 17
.\learn.bat grade P09 --level 1
.\learn.bat grade P09 --quiz
```

[课程目录](../README.md) · [评分与异常处理](../../docs/python-assessment.md)

> [!note]- 作答后的复核入口
> [验收样本与预测题](checks.py) · [独立参考](solution.py)。记录一次错误预测、最小反例和换条件后的结论。通过数值检查仍需说明实现方法与适用范围。
