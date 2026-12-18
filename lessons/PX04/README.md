# PX04 · PyTorch 的参数梯度与样本归约

先修 P14、P20。输入是 NumPy float64 向量，设备由函数参数指定。默认用 CPU，--gpu cuda 只在实际 CUDA 可用时验收。不能用手写解析梯度替代 autograd。

## L1 · 独立张量

solve1(x,device) 返回同形、同值的 float64 Tensor。参数 x 可以是负步幅视图，必须保留逻辑顺序，之后修改调用方原数组时结果不变。

## L2 · 标量损失与输出权重

solve2(x,y,a,weight,device) 用模型 a·x 拟合 y，损失为各残差平方和的一半。weight 仅用于反传。返回 (未加权损失,回传给 a 的梯度)，均为目标设备的零维 float64 Tensor。每次从无累积状态开始。

## L3 · 同一批贡献的三种合并

solve3(x,y,w,a,device) 每个样本的损失是 w 乘残差平方的一半。返回长度 3 的 float64 Tensor，依次放损失总和的参数梯度、按样本数平均的梯度、按权重和平均的梯度。w 非负且总和为正。比较复制、重排和加入零权重样本后的三项变化。

> [!warning]- 独立复核
> 检查实际 Tensor 的设备与精度，指出每次反向传播前梯度的状态。GPU 计时需同步，本课不评测性能。

## 作答与校准

只编辑 [answer.py](answer.py)，保留函数签名。每一级可以单独检查。从仓库根目录运行，--check 不记分，实练阶段才运行个人评分。先核对[专题运行条件](../../docs/python-assessment.md)。

```powershell
.\learn.bat grade PX04 --check --seed 17
.\learn.bat grade PX04 --level 1
.\learn.bat grade PX04 --quiz
.\learn.bat grade PX04 --check --gpu cuda
```

[课程目录](../README.md) · [评分与异常处理](../../docs/python-assessment.md)

> [!note]- 作答后的复核入口
> [验收样本与预测题](checks.py) · [独立参考](solution.py)。记录一次错误预测、最小反例和换条件后的结论。通过数值检查仍需说明实现方法与适用范围。
