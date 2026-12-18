# P05 · 非方形图像的轴与精度

前置 P01、P03。NumPy 数组的 shape 按轴记录长度，itemsize 是单个元素的字节数，strides 是各轴改变一个位置时跨过的字节数。坐标从 0 开始，行 y 向下，列 x 向右。

只改 [answer.py](answer.py)。三级使用独立输入，保留各级签名。

## L1 · 数组与布局报告

solve1(width,height) 返回 (grid,shape,itemsize,strides)，其中 grid 为 C 连续 float32 数组，值 100y+x。报告中的形状与步幅使用整数元组。

## L2 · 分开保存标签与权重

solve2(labels) 输入二维 int64 非负整数，最大值低于 2³²。返回两个同形 C 连续数组。其一为 uint32 原值，其二为 float32 权重，权重定义为 (标签对 17 取余) / 16。输入必须保持不变。

## L3 · 坐标清单

solve3(width,height,start) 生成 C 连续的 N×3 uint32 数组，按行从左到右记录 (x,y,id)，N=width×height。每次递增 1，从 start 开始。给定范围不会溢出 uint32。

> [!warning]- 变式与复核
> 若测试只用小整数，标签途经浮点数再转回可能碰巧正确。检查器会在任何自动转换之前读取原 dtype。

## 作答记录

保留一个预测、一处输入变化和一个可复现的失败样本。

## 作答与校准

只编辑 [answer.py](answer.py)，保留函数签名。每一级可以单独检查。从仓库根目录运行，--check 不记分，实练阶段才运行个人评分。

```powershell
.\learn.bat grade P05 --check --seed 17
.\learn.bat grade P05 --level 1
.\learn.bat grade P05 --quiz
```

[课程目录](../README.md) · [评分与异常处理](../../docs/python-assessment.md)

> [!note]- 作答后的复核入口
> [验收样本与预测题](checks.py) · [独立参考](solution.py)。记录一次错误预测、最小反例和换条件后的结论。通过数值检查仍需说明实现方法与适用范围。
