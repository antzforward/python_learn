# P12 · 高度场离线数据包

前置 P04–P07、P10–P11。跨项目只做离线对照，无需运行 Slang。spec 是 JSON 兼容字典，含 shape=[W,H]、metres=[宽,深]、field=[a,b,c,s]、整数 frame 和布尔 flip。覆盖域从 (0,0) 到 (宽,深)，单位米。标量场为 ax+bz+cxz+s·frame。列向右增大，flip 为真时首行在最大 Z。

只改 [answer.py](answer.py)。三级使用独立输入，保留各级签名。

## L1 · 两类采样位置

solve1(spec,sampling) 接收 "endpoints" 或 "centers"。前者每轴包含物理域两端，后者每格仅存中心。返回 C 连续 float32，数组形状 (H,W)。各维不少于 2。

## L2 · 输出资源

solve2(spec,directory) 只写到给定的已存在临时目录。使用 endpoints，分别写 height.npy（与 L1 同约定）、preview.png（L 模式）和 manifest.json。后者为 UTF-8 的 spec 原字段加 sampling="endpoints" 和 dtype="float32"。预览保持资源行序，用固定区间 [−8,8] 米作线性映射，截到 [0,255] 后最近整数舍入，居中取偶。

## L3 · 只读文件重建

solve3(directory,points) 读取独立夹具提供的同格式端点包。points 是合法 N×2 米制 (x,z) 世界坐标，返回 N 个双线性重建值的 float64 数组。测试会更换分辨率、行方向、帧号，并提供故意改变个别浮点样本而不改变 field 的文件。必须从磁盘读取真实浮点值，禁止用预览图或按 field 重算。误差限 2e−5 米。

> [!warning]- 变式与复核
> 文件可打开无法证明方向与精度正确。输出对应 D06 的端点约定，旧 D06 无现成文件导入，这里验证独立读取器，不声称完成跨仓库联调。

## 作答记录

保留一个预测、一处输入变化和一个可复现的失败样本。

## 作答与校准

只编辑 [answer.py](answer.py)，保留函数签名。每一级可以单独检查。从仓库根目录运行，--check 不记分，实练阶段才运行个人评分。

```powershell
.\learn.bat grade P12 --check --seed 17
.\learn.bat grade P12 --level 1
.\learn.bat grade P12 --quiz
```

[课程目录](../README.md) · [评分与异常处理](../../docs/python-assessment.md)

> [!note]- 作答后的复核入口
> [验收样本与预测题](checks.py) · [独立参考](solution.py)。记录一次错误预测、最小反例和换条件后的结论。通过数值检查仍需说明实现方法与适用范围。
