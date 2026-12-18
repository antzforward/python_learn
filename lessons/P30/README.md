# P30 · 性能测量与误差报告

前置 P09、P29。输入是字典列表，字段 device、method、scope 为字符串；scope 取 submit（提交）或 complete（完成）。time_ms 为非负耗时，warm 为布尔预热标记，value、truth 为有限的同单位结果和参考值。sample 为同一组内唯一整数。所有接口保持源记录不变。

## L1 · 可信的有效样本

solve1(rows,tolerance) 排除预热样本。用绝对误差与非负 tolerance 比较，边界相等可接受。返回 (有效样本数,超差样本 ID 升序列表)。有效表示已经排除预热，仍包含超差项。本级只有一个测量组。

## L2 · 分组统计与误差图

solve2(rows) 返回 (统计字典,Matplotlib Figure)。按 (device,method,scope) 分组，仅统计非预热样本。值为 (样本数,中位数毫秒,P95 毫秒)。P95 采用最近秩，1 起编号 ceil(0.95n)，无插值。

图只含一个 Axes，每组一条 Line2D，label 为以 / 连接的三个键。横轴名 sample，纵轴名 abs_error。每条线按 sample 递增绘出对应绝对误差。返回 Figure，不弹窗。预热后没有样本的组不绘制。

## L3 · 何时拒绝给出名次

solve3(rows,tolerance) 只比较同一设备、同一完成计时范围、相同非空样本集合、各样本参考值匹配且全部非预热结果合格的两种或更多方法。排除预热后任一要求不满足，返回 None。满足则返回按中位数递增排列的方法名列表，同值按方法名字典序。夹具给定同一问题规模与单位，不允许静默过滤实测失败项。

> [!warning]- 误判与复核
> 不计算不同时间范围之间的加速比。检查是否将提交耗时当作完成耗时，核对异常时是否仍输出排名。真实硬件耗时受环境影响，本题只考可复现的统计处理。

## 作答与校准

只编辑 [answer.py](answer.py)，保留函数签名。每一级可以单独检查。从仓库根目录运行，--check 不记分，实练阶段才运行个人评分。

```powershell
.\learn.bat grade P30 --check --seed 17
.\learn.bat grade P30 --level 1
.\learn.bat grade P30 --quiz
```

[课程目录](../README.md) · [评分与异常处理](../../docs/python-assessment.md)

> [!note]- 作答后的复核入口
> [验收样本与预测题](checks.py) · [独立参考](solution.py)。记录一次错误预测、最小反例和换条件后的结论。通过数值检查仍需说明实现方法与适用范围。
