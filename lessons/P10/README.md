# P10 · 高度、矢量和等值线的共同坐标

前置 P05–P07、P09 L1。可用给定绘图骨架 new_axes()，返回 (Figure,Axes)。所有级别仅返回单轴 Figure，不调用 show。给定非方图 h 覆盖 [0,W]×[0,D]，列向右，默认第 0 行对应最小 Z。imshow 使用像素中心、物理边界与等物理比例，图像保持原数组顺序，插值取 nearest。

只改 [answer.py](answer.py)。三级使用独立输入，保留各级签名。

## L1 · 角点方向

solve1(h,W,D) 用 imshow 显示 h，恰好一张图，X 轴向右，Z 轴向上。把图像的覆盖边界与样本中心分开。

## L2 · 向量与等值线

solve2(h,field,W,D,levels) 在 L1 上叠加一组 quiver 与一组 contour。field 的最后一维是两个世界分量，单位米，箭头以纹素中心为尾，angles="xy"、scale_units="xy"、scale=1。等值线使用显式中心坐标，层级取给定 levels。

## L3 · 资源行反转

solve3(h,field,W,D,levels,flip) 在 flip=True 时第 0 行对应最大 Z。向量本身已是世界方向，不能随行翻转变号。保持所有图层对齐。

> [!warning]- 变式与复核
> 变式让横纵跨度与行列比例不同。手工确认等高线边界位置、轴向与箭头长度，不能只核对标题和绘图调用次数。

## 作答记录

保留一个预测、一处输入变化和一个可复现的失败样本。

## 作答与校准

只编辑 [answer.py](answer.py)，保留函数签名。每一级可以单独检查。从仓库根目录运行，--check 不记分，实练阶段才运行个人评分。

```powershell
.\learn.bat grade P10 --check --seed 17
.\learn.bat grade P10 --level 1
.\learn.bat grade P10 --quiz
```

[课程目录](../README.md) · [评分与异常处理](../../docs/python-assessment.md)

> [!note]- 作答后的复核入口
> [验收样本与预测题](checks.py) · [独立参考](solution.py)。记录一次错误预测、最小反例和换条件后的结论。通过数值检查仍需说明实现方法与适用范围。
