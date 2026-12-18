# PX01 · Plotly 的离线实验看板

先修 P09、P29。输入为字典列表，字段是唯一字符串 id、设备 device、整数 frame 和有限数值 error。所有视图都要保留能追回原始行的 ID，不能调用 show 或联网。

## L1 · 轨迹对象

solve1(rows) 返回 Plotly Figure。设备名按字典序排列，每台设备一条 Scatter 折线。设备内按 (frame,id) 排序，x、y 分别放帧号与误差，ids 保存原始 ID。输入不可变。

## L2 · 联动筛选

solve2(rows,devices,start,end) 按给出的设备集合和闭区间筛选，沿用 L1 的顺序和轨迹格式。无匹配设备不保留空轨迹。只改变窗口，不改变原始数据。

## L3 · 离线交付

solve3(rows,path) 写一个内嵌 Plotly JS 的完整 HTML 文件并返回文件路径。将同一张图的 JSON 保存于同名 .json 供核对。HTML 内用固定容器 ID course-plot。复测换工作目录、设备名与乱序输入。

> [!warning]- 可读性与数据正确性分别检查
> 自动检查轨迹、ID、离线脚本与 JSON。缩放、图例、字号和实际浏览器交互留待人工复核。

## 作答与校准

只编辑 [answer.py](answer.py)，保留函数签名。每一级可以单独检查。从仓库根目录运行，--check 不记分，实练阶段才运行个人评分。

```powershell
.\learn.bat grade PX01 --check --seed 17
.\learn.bat grade PX01 --level 1
.\learn.bat grade PX01 --quiz
```

[课程目录](../README.md) · [评分与异常处理](../../docs/python-assessment.md)

> [!note]- 作答后的复核入口
> [验收样本与预测题](checks.py) · [独立参考](solution.py)。记录一次错误预测、最小反例和换条件后的结论。通过数值检查仍需说明实现方法与适用范围。
