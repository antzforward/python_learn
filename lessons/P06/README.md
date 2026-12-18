# P06 · 视图、拷贝与非连续输入

前置 P05。绑定到同一片存储时，改动可能传播。题中所有行列下标合法，输入为二维数组。布局检查发生在任何自动转换之前。

只改 [answer.py](answer.py)。三级使用独立输入，保留各级签名。

## L1 · 三种取法

solve1(source) 返回三元组，依次为隔列取偶数列的基本切片视图、转置视图、按列表取第 0 和第 2 列的独立副本。最后一项需与前两项及源隔离。只使用可写输入，源至少三列。

## L2 · 序列化

solve2(source) 接收二维 uint16 逻辑图，返回 bytes。按资源行列次序、小端、每项两字节紧密打包，不能输出填充区。

## L3 · 独立快照

solve3(source) 返回 (snapshot,shape,strides,writeable)。snapshot 是 C 连续、独立可写的 float32 数组；其余三项分别记录原数组的形状、字节步幅和可写标志。输入可为只读、负步幅或连续数组。

> [!warning]- 变式与复核
> 检查源数组的填充、只读位和写入传播。仅仅观察两个对象的 id 不足以确认底层内存是否共享。

## 作答记录

保留一个预测、一处输入变化和一个可复现的失败样本。

## 作答与校准

只编辑 [answer.py](answer.py)，保留函数签名。每一级可以单独检查。从仓库根目录运行，--check 不记分，实练阶段才运行个人评分。

```powershell
.\learn.bat grade P06 --check --seed 17
.\learn.bat grade P06 --level 1
.\learn.bat grade P06 --quiz
```

[课程目录](../README.md) · [评分与异常处理](../../docs/python-assessment.md)

> [!note]- 作答后的复核入口
> [验收样本与预测题](checks.py) · [独立参考](solution.py)。记录一次错误预测、最小反例和换条件后的结论。通过数值检查仍需说明实现方法与适用范围。
