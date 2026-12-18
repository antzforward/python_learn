# P31 · 一份缓冲区，两条独立证据

前置 P05–P08、P29。固定数据布局为小端 uint32，记录依次是列 x、行 y、版本和位置标签，标签定义为 100y+x。CPU 对照默认运行。真实后端需显式选 --gpu vulkan 或 --gpu d3d12，分别记录，不允许将 CPU 结果当作 GPU 结果。

## L1 · 主机端输入

solve1(width,height,version) 返回 (rows, layout)。rows 是形状 (width×height,4) 的紧密 C 连续小端 uint32 数组，按行从左到右、从上到下展开。layout 是字典，包含 shape=(height,width)、stride（每条字节数）、version。先验原数组再上传。原题宽 13、高 5。

## L2 · 覆盖和保护区

solve2(count,guards,hits) 处理给定的实际或模拟读回。guards 是首、尾两个哨兵值的元组，正常均为 0xFEE1DEAD。hits 为一维数组，位置对应全局 ID，值为写入次数。返回 (哨兵完好布尔值,所有未写 ID 升序列表,所有重复写 ID 升序列表)。样本包含线程组边界 63、64、65，另测混合错误。GPU 模式每条记录按给定路由选择目标 ID，探针检查地址后原子计数；不执行越界写。

## L3 · 定位第一条错误

solve3(width,height,version,stride,rows) 接收与 L1 相同布局的读回和元数据。返回 (代码,首错下标)。步长错误优先返回 ("STRIDE",-1)，此时不按错误步长解析数组。否则从头扫描，每行依次检查版本、坐标、位置标签，代码依次为 VERSION、AXIS、LABEL。全对返回 ("OK",-1)。数值故障发生在读回副本上。

> [!warning]- 验收边界
> 固定 Shader 只验证给定设备、布局与下发数量。哨兵被破坏的负例由测试在 CPU 副本构造。人工复核原始行距、版本与 ID 约定，说明为何最终像素正确也可能发生重复写。

## 作答与校准

只编辑 [answer.py](answer.py)，保留函数签名。每一级可以单独检查。从仓库根目录运行，--check 不记分，实练阶段才运行个人评分。

```powershell
.\learn.bat grade P31 --check --seed 17
.\learn.bat grade P31 --level 1
.\learn.bat grade P31 --quiz
.\learn.bat grade P31 --check --gpu vulkan
.\learn.bat grade P31 --check --gpu d3d12
```

[课程目录](../README.md) · [评分与异常处理](../../docs/python-assessment.md)

> [!note]- 作答后的复核入口
> [验收样本与预测题](checks.py) · [独立参考](solution.py)。记录一次错误预测、最小反例和换条件后的结论。通过数值检查仍需说明实现方法与适用范围。
