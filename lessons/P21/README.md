# P21 · 闭合轮廓的复频谱与格间重建

前置 P07、三角函数与复数。用 scipy.fft，正变换使用负指数，系数除以样本数 N，重建使用正指数且不再缩放。N 为奇数，二维轮廓用 x+iy 表示，每圈 j/N 取样，不重复末点。样本顺序固定，频率以每圈转数计。

只改 [answer.py](answer.py)。三个函数分开验收，输入只读。除非题面另有说明，批量数值输出为 NumPy 数组，须保持约定形状，数值有限。

## L1 · 有符号频率

`solve1(samples, period)` 输入复数一维 samples 和正的物理周期 period，返回 (频率轴,复系数)，两者都为长度 N 的数组，按 fftfreq 顺序。物理频率单位为每单位长度的周期数。

## L2 · 截断与重建

`solve2(samples, limit)` 只保留绝对转数不超过 limit 的频率。返回 (原格点的复数重建数组,复位置 RMS 误差)。limit 可为零，包含直流。

## L3 · 格间与相位

`solve3(samples, direction, shift, offset, query)` 先将参数换成 direction·u+shift，再给所有点统一加复数 offset。direction 为 ±1，shift 单位圈。返回 (新参数化曲线的全频复系数,在一维 query 处的复数重建值)。查询含非整数格间与跨周期位置。

> [!warning]- 变式与误判
> 闭合平面曲线是复信号，负频率不由正频率唯一确定。原点对称轮廓或只查原节点会掩盖符号错位。

## 方法复核

- L1　指出归一化发生处。
- L2　核对 RMS 量纲。
- L3　说明反向后带符号频率的对应。

## 作答与校准

只编辑 [answer.py](answer.py)，保留函数签名。每一级可以单独检查。从仓库根目录运行，--check 不记分，实练阶段才运行个人评分。

```powershell
.\learn.bat grade P21 --check --seed 17
.\learn.bat grade P21 --level 1
.\learn.bat grade P21 --quiz
```

[课程目录](../README.md) · [评分与异常处理](../../docs/python-assessment.md)

> [!note]- 作答后的复核入口
> [验收样本与预测题](checks.py) · [独立参考](solution.py)。记录一次错误预测、最小反例和换条件后的结论。通过数值检查仍需说明实现方法与适用范围。
