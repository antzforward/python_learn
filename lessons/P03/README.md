# P03 · 图像参数记录与失败语义

前置 P01 和基础类。记录的字段按顺序为 width、height、unit、flip、tag。宽高是正的 Python int，unit 取 "m" 或 "cm"，flip 是 bool，tag 是非负 int。布尔值不作为整数。

只改 [answer.py](answer.py)。三级使用独立输入，保留各级签名。

## L1 · 不可变记录

solve1(width,height,unit,flip,tag) 接收合法字段，返回自定义 frozen dataclass 实例。字段名与输入相同。单独改变 flip，核对相等性及字段不可重新赋值。

## L2 · 不同来源

solve2(source) 接收合法的映射或具有同名属性的对象，统一返回五项元组。忽略额外字段。映射可以只读。

## L3 · 首个错误

solve3(source) 接收字段可能有误的映射。按上述次序依次检查单个字段的存在性、类型、取值范围。返回 (错误类型,字段名)，类型用 "missing"、"type"、"range"；合法时返回 None。

> [!warning]- 变式与复核
> 使用真值判断会混淆有效的 0、False 和字段缺失。变式把有效字段顺序打乱，并制造多个同时存在的问题。

## 作答记录

保留一个预测、一处输入变化和一个可复现的失败样本。

## 作答与校准

只编辑 [answer.py](answer.py)，保留函数签名。每一级可以单独检查。从仓库根目录运行，--check 不记分，实练阶段才运行个人评分。

```powershell
.\learn.bat grade P03 --check --seed 17
.\learn.bat grade P03 --level 1
.\learn.bat grade P03 --quiz
```

[课程目录](../README.md) · [评分与异常处理](../../docs/python-assessment.md)

> [!note]- 作答后的复核入口
> [验收样本与预测题](checks.py) · [独立参考](solution.py)。记录一次错误预测、最小反例和换条件后的结论。通过数值检查仍需说明实现方法与适用范围。
