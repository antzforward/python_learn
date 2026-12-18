# P11 · RGBA、线性颜色与透明边缘

前置 P05–P07。样本是 Pillow 的 RGBA 图像，四通道均为 8 位无符号数。RGB 为直通 sRGB 编码，Alpha 只表示线性覆盖率。所有数组按 (H,W) 排列，通道在最后一维。

只改 [answer.py](answer.py)。三级使用独立输入，保留各级签名。

## L1 · 拆出原始通道

solve1(image) 返回三个独立数组。RGB 是 H×W×3 的 uint8 原始值；alpha 是 float64 的 H×W 归一化覆盖率；mask 是 H×W 的 bool，标记 Alpha 为零但任一颜色通道不为零的位置。保留透明区 RGB。

## L2 · 预乘数据

solve2(image) 返回 H×W×4 的 float64 线性预乘 RGBA。对归一化颜色 c，若 c≤0.04045 则解码为 c/12.92，否则为 ((c+0.055)/1.055)^2.4。对解码后的颜色按覆盖率预乘一次。Alpha 不作色彩传递。

## L3 · 换底与写回

solve3(image,background,path) 把原图覆盖在不透明的线性 RGB 背景上，保存 RGB 模式 PNG，输出最终线性 RGB 的 float64 数组。线性通道 v≤0.0031308 时编码为 12.92v，否则为 1.055v^(1/2.4)−0.055。乘 255 后舍入到最近整数，恰好居中取偶，再转 uint8。浮点验收绝对误差 1e−12。

> [!warning]- 变式与复核
> 用一个黑背景很难区分透明区污染和背景权重错误。变式包含接近零的小分量、透明有色像素与不止一种底色。

## 作答记录

保留一个预测、一处输入变化和一个可复现的失败样本。

## 作答与校准

只编辑 [answer.py](answer.py)，保留函数签名。每一级可以单独检查。从仓库根目录运行，--check 不记分，实练阶段才运行个人评分。

```powershell
.\learn.bat grade P11 --check --seed 17
.\learn.bat grade P11 --level 1
.\learn.bat grade P11 --quiz
```

[课程目录](../README.md) · [评分与异常处理](../../docs/python-assessment.md)

> [!note]- 作答后的复核入口
> [验收样本与预测题](checks.py) · [独立参考](solution.py)。记录一次错误预测、最小反例和换条件后的结论。通过数值检查仍需说明实现方法与适用范围。
