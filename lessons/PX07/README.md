# PX07 · Houdini 中的点、面角和图元属性

先修 P08 与 P25。正式校准使用 Houdini 的 hython，在独立 hou.Geometry 上运行，无需打开场景。可通过 HYTHON_EXE 提供解释器路径。数据检查模式只用临时 JSON 对照，不会给出真实宿主成绩。

## L1 · 属性归属

solve1(ids,faces,uv,materials) 接收唯一的点 ID 列表、每面依次引用的点 ID、每面逐角 UV 和每面材质号。返回 (点数,面角数,面数)。点数包含未被面引用的孤立点。引用未知 ID 时抛出 ValueError。面序和角序均有意义，两个面可引用同一几何点。

## L2 · 创建几何

solve2(points,faces,uv,materials,api) 中 points 为有序 (ID,xyz) 列表。调用 api.create(points,index_faces,flat_uv,materials)，返回其对象。index_faces 中每面为从零开始的位置下标元组。flat_uv 逐面逐角展平为二元组列表。适配器将 source_id 存于点、uv 存于面角、material_id 存于图元。

## L3 · 几何缓存往返

solve3(geometry,path,api) 使用 api.write(geometry,path)、api.read(path)，对重新加载的对象调用 api.records(g)。records 返回与 create 参数相同格式的四元组。输出按面排序的列表，每项为 (材质号,有向点 ID 元组,该面 UV 元组)。这里的顺序是源图元顺序，不按材质号重排。必须按各面真实角数拆分。

> [!warning]- 真实模式与数据检查
> 实际模式使用 .bgeo.sc 文件与 Houdini 属性，要求带许可的 Python 3.11 或更新 hython。数据模式只检查编号、属性域与序列化约定，不能证明宿主 API 可用。不得把同一点不同角的 UV 合成一个值。

## 作答与校准

只编辑 [answer.py](answer.py)，保留函数签名。每一级可以单独检查。从仓库根目录运行，--check 不记分，实练阶段才运行个人评分。先核对[专题运行条件](../../docs/python-assessment.md)。第一条命令仅校验纯数据。第二条需要真实宿主。指定 --contract 时禁止个人评分。

```powershell
.\learn.bat grade PX07 --check --contract --seed 17
.\learn.bat grade PX07 --check --seed 17 --timeout 240
.\learn.bat grade PX07 --quiz --timeout 240
```

[课程目录](../README.md) · [评分与异常处理](../../docs/python-assessment.md)

> [!note]- 作答后的复核入口
> [验收样本与预测题](checks.py) · [独立参考](solution.py)。记录一次错误预测、最小反例和换条件后的结论。通过数值检查仍需说明实现方法与适用范围。
