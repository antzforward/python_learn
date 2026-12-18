# P04 · 跨目录的样本清单与回归输入

前置 P02、P03。所有路径由夹具传入，数据编码为 UTF-8。清单是 JSON 对象，含 version=1 与 samples 列表。每条记录含 id、file 和 expected。文件名相对清单目录，标签均为字符串。只读取给定文件，不写入源目录。

只改 [answer.py](answer.py)。三级使用独立输入，保留各级签名。

## L1 · 文件定位

solve1(manifest) 以 pathlib.Path 接收绝对清单路径，返回列表 [(id,完整文本)]，按清单记录顺序保留换行。文件只含 LF 换行。

## L2 · 参数化检查

solve2(manifest) 读取完整清单，按原次序返回 pytest.param 参数集列表。每项有两个位置值，即绝对 Path 和 expected 字符串，测试 id 用记录 id，不设置 marks。人工复核时用 pytest.mark.parametrize 接入一个临时回归用例。

## L3 · 环境与错误定位

solve3(manifest) 返回 (状态,错误标识)。成功为 ("ok",None)。截断 JSON 返回 ("json",(行号,列号))，按标准 JSONDecodeError 从 1 计数；不支持的版本返回 ("version",版本值)；首个缺文件返回 ("file",id)；首个文本不等返回 ("value",id)。先检查版本，再按记录顺序检查。其他字段由题面保证合法。

> [!warning]- 变式与复核
> 临时测试在另一个工作目录中启动。一个绝对路径写死的测试可能仅在原机器上通过。额外检查错误记录是否在首项停止。

## 作答记录

保留一个预测、一处输入变化和一个可复现的失败样本。

## 作答与校准

只编辑 [answer.py](answer.py)，保留函数签名。每一级可以单独检查。从仓库根目录运行，--check 不记分，实练阶段才运行个人评分。

```powershell
.\learn.bat grade P04 --check --seed 17
.\learn.bat grade P04 --level 1
.\learn.bat grade P04 --quiz
```

[课程目录](../README.md) · [评分与异常处理](../../docs/python-assessment.md)

> [!note]- 作答后的复核入口
> [验收样本与预测题](checks.py) · [独立参考](solution.py)。记录一次错误预测、最小反例和换条件后的结论。通过数值检查仍需说明实现方法与适用范围。
