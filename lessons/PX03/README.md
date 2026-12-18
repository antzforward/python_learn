# PX03 · Taichi 状态推进与周期网格

先修 P07、P30。由夹具选择并初始化 Taichi 后端，作答不再次初始化。输入均为 C 连续 float32。使用真实 ti.kernel 处理数组，返回独立 NumPy 数组，不改变输入。默认记录 CPU；指定 --gpu cuda 时必须使用 CUDA，不允许回退。

## L1 · 粒子一步

solve1(particles,dt) 接收 N×2 的 (位置,速度)，速度不变，位置按给定 dt 前进。输出 N×2。测试跨越 64 的长度。

## L2 · 两个状态

solve2(grid,steps) 输入非方形二维标量图。左右是周期边界，每次更新为旧中心的一半、旧左邻的四分之一和旧右邻的四分之一。逐行独立。返回 (当前,上一步)，steps 至少 1。不得原地覆盖邻域。

## L3 · 完成后计时

solve3(grid,steps) 返回 (当前,耗时纳秒,实际后端名)。后端字符串为 cpu 或 cuda。先做一次独立预热，计时前后都执行 ti.sync；包括每步输出生成，排除预热。用相同输入重复运行。检查误差和后端，耗时不参与排名。

> [!warning]- 方法复核
> 数值一致不能证明使用了指定核、同步或计时范围。复核时标出核调用、缓存交换和两次同步。

## 作答与校准

只编辑 [answer.py](answer.py)，保留函数签名。每一级可以单独检查。从仓库根目录运行，--check 不记分，实练阶段才运行个人评分。先核对[专题运行条件](../../docs/python-assessment.md)。

```powershell
.\learn.bat grade PX03 --check --seed 17
.\learn.bat grade PX03 --level 1
.\learn.bat grade PX03 --quiz
.\learn.bat grade PX03 --check --gpu cuda
```

[课程目录](../README.md) · [评分与异常处理](../../docs/python-assessment.md)

> [!note]- 作答后的复核入口
> [验收样本与预测题](checks.py) · [独立参考](solution.py)。记录一次错误预测、最小反例和换条件后的结论。通过数值检查仍需说明实现方法与适用范围。
