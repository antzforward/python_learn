# PX06 · Blender 网格的点、面角和 UV

先修 P08、P25。评分器以后台模式打开全新的 Blender 会话。作答使用给定 api，不改用户场景。输入 vertices 为 (原始 ID, (x,y,z)) 序列，faces 为按绕序排列的 ID 元组，uv 为各面逐角坐标。源为右手 Y 朝上，目标为右手 Z 朝上，源正 Z 指向目标负 Y。长度统一用米。

## L1 · 世界坐标与身份

solve1(vertices) 依输入顺序返回 (ID,目标坐标三元组) 列表，禁止按坐标合并 ID。变式会改变输入次序与各轴的数值。

## L2 · 从面 ID 到面角

solve2(vertices,faces,uv,api) 调用 api.build(points,indices,corner_uv)，返回其产生的对象。points 采用 L1 格式；indices 以 points 中的位置索引表达各面；corner_uv 按输入的面序、角序展平，每项为二元组。相邻面共享几何点但可以有不同 UV。每级可独立作答。

## L3 · 导出再加载

solve3(mesh,path,api) 调用 api.write(mesh,path) 与 api.read(path)，再通过 api.extract(加载对象) 获取 (points,indices,corner_uv)。按原始 ID 返回 (坐标字典,有序面列表,每面逐角 UV 列表)。面列表中的各面为 ID 元组，UV 列表中每面为二元组构成的元组。检查磁盘往返与读取事件。

> [!warning]- 数据模式的边界
> 真实模式使用 bpy 网格、POINT 属性、逐角 UV 和临时 .blend 文件。--contract 仅在 Python 中验证同一输入约定，不代表 Blender 已工作。实际编辑器 API 封装由夹具提供。

## 作答与校准

只编辑 [answer.py](answer.py)，保留函数签名。每一级可以单独检查。从仓库根目录运行，--check 不记分，实练阶段才运行个人评分。先核对[专题运行条件](../../docs/python-assessment.md)。第一条命令仅校验纯数据。第二条需要真实宿主。指定 --contract 时禁止个人评分。

```powershell
.\learn.bat grade PX06 --check --contract --seed 17
.\learn.bat grade PX06 --check --seed 17 --timeout 240
.\learn.bat grade PX06 --quiz --timeout 240
```

[课程目录](../README.md) · [评分与异常处理](../../docs/python-assessment.md)

> [!note]- 作答后的复核入口
> [验收样本与预测题](checks.py) · [独立参考](solution.py)。记录一次错误预测、最小反例和换条件后的结论。通过数值检查仍需说明实现方法与适用范围。
