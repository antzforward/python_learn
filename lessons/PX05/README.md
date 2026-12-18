# PX05 · C++23 边界上的复制、借用与延迟读取

先修 P06、P08。夹具在临时目录用 MSVC x64 和 pybind11 编译 [原生模块](bridge.cpp)。从 answer.py 使用已导入的 course_bridge。全部数据为一维 float64。调用前先判断类型、维度、C 连续性及对齐。不得通过读取已失效地址来检验寿命。

## L1 · 两种读取

solve1(x,copy) 返回 course_bridge.hold 持有的原生 Reader。copy 为真时 Reader 必须保留独立快照；为假时它应借用原数组，允许只读输入，后续经原始可写所有者改值须可观察。此级输入已连续，Reader 的 values() 返回数值列表。

## L2 · 只在原地写

solve2(x,delta) 只对类型、维度、对齐和连续性均合格且可写的数组调用 course_bridge.shift。成功返回 True。只读、错误类型与非连续输入返回 False，所有字节保持不变，不得隐式复制后谎报成功。

## L3 · 延迟消费

solve3(x) 返回 (Reader,是否重新打包)。可安全借用时保留原数组，不符合连续性或对齐时先生成独立的连续对齐快照。Reader 内部持有 Python 强引用，调用方释放变量后仍可读。输入均为一维 float64。检查打包与借用是否符合约定，人工说明为什么不能只保存指针。

> [!warning]- 借用期限
> 本题约定持有 Reader 时不强制重分配底层存储。读取前重查布局，禁止绕开数组的所有权检查。原生模块的编译与链接失败属于环境异常。

## 作答与校准

只编辑 [answer.py](answer.py)，保留函数签名。每一级可以单独检查。从仓库根目录运行，--check 不记分，实练阶段才运行个人评分。给定 [C++ 绑定](bridge.cpp) 在临时目录编译。

```powershell
.\learn.bat grade PX05 --check --seed 17
.\learn.bat grade PX05 --level 1
.\learn.bat grade PX05 --quiz
```

[课程目录](../README.md) · [评分与异常处理](../../docs/python-assessment.md)

> [!note]- 作答后的复核入口
> [验收样本与预测题](checks.py) · [独立参考](solution.py)。记录一次错误预测、最小反例和换条件后的结论。通过数值检查仍需说明实现方法与适用范围。
