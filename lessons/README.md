# Python 40 课 · 逐课入口

32 门主线和 8 门选修，共 120 级。当前只走读习题，个人掌握程度未测。每课打开题面查看输入输出和验收边界，学习者只改自己的 answer.py。旧目录、个人笔记和旧脚本保留。已会的部分可凭独立变式与解释跳过。

- [先修与穿插顺序](../docs/python-roadmap.md) · [评分工具与专题环境](../docs/python-assessment.md)
- 以数据为目标可先走 P01–P12，以数学参考为目标接 P13–P24，以资产工具为目标按前置选 P25–P32。P32 可任选高度场或轨迹。
- 以下命令只校准，不生成个人报告。批量运行若缺专题依赖，对应项会单列未测。

```powershell
.\learn.bat grade P01 --check --seed 17
.\learn.bat grade P01:P12 --check --seed 17
.\learn.bat grade core --check --seed 17
.\learn.bat grade extras --check --contract --seed 17
```


## 对象、迭代与文件

| 课程 | 三级任务 | 作答 |
| --- | --- | --- |
| [P01 · 同值顶点与跨帧副本](P01/README.md) | 值相同还是同一行 → 可写的顶点副本 → 只改一个坐标 | [answer.py](P01/answer.py) |
| [P02 · 只能读取一次的采样流](P02/README.md) | 读取前缀 → 按需分批 → 记录原始起点 | [answer.py](P02/answer.py) |
| [P03 · 图像参数记录与失败语义](P03/README.md) | 不可变记录 → 不同来源 → 首个错误 | [answer.py](P03/answer.py) |
| [P04 · 跨目录的样本清单与回归输入](P04/README.md) | 文件定位 → 参数化检查 → 环境与错误定位 | [answer.py](P04/answer.py) |

## NumPy 与数据布局

| 课程 | 三级任务 | 作答 |
| --- | --- | --- |
| [P05 · 非方形图像的轴与精度](P05/README.md) | 数组与布局报告 → 分开保存标签与权重 → 坐标清单 | [answer.py](P05/answer.py) |
| [P06 · 视图、拷贝与非连续输入](P06/README.md) | 三种取法 → 序列化 → 独立快照 | [answer.py](P06/answer.py) |
| [P07 · 权重广播与批量向量](P07/README.md) | 每个权重属于哪一轴 → 筛选后保留身份 → 安全归一化 | [answer.py](P07/answer.py) |
| [P08 · 非对称矩阵、仿射变换与法线](P08/README.md) | 先命名操作 → 点与方向 → 法线与退化 | [answer.py](P08/answer.py) |

## 可视化与纹理生产

| 课程 | 三级任务 | 作答 |
| --- | --- | --- |
| [P09 · 可复核的数值曲线](P09/README.md) | 一条曲线 → 原值和误差分开 → 缺失样本的诊断 | [answer.py](P09/answer.py) |
| [P10 · 高度、矢量和等值线的共同坐标](P10/README.md) | 角点方向 → 向量与等值线 → 资源行反转 | [answer.py](P10/answer.py) |
| [P11 · RGBA、线性颜色与透明边缘](P11/README.md) | 拆出原始通道 → 预乘数据 → 换底与写回 | [answer.py](P11/answer.py) |
| [P12 · 高度场离线数据包](P12/README.md) | 两类采样位置 → 输出资源 → 只读文件重建 | [answer.py](P12/answer.py) |

## 符号计算

| 课程 | 三级任务 | 作答 |
| --- | --- | --- |
| [P13 · 精确值、假设与分段定义](P13/README.md) | 表示与假设 → 替换与精度 → 边界与定义域 | [answer.py](P13/answer.py) |
| [P14 · 符号导数到批量参考](P14/README.md) | 只换求导变量 → 固定波形 → 更换表达式与参数顺序 | [answer.py](P14/answer.py) |
| [P15 · 参数曲线与曲面的几何量](P15/README.md) | 切向量 → 参数面 → 翻向与退化 | [answer.py](P15/answer.py) |
| [P16 · 向量场、矩形边界与面积积分](P16/README.md) | Jacobian → 内部与边界 → 逐边检查 | [answer.py](P16/answer.py) |

## 数值求积与拟合

| 课程 | 三级任务 | 作答 |
| --- | --- | --- |
| [P17 · 求积预算、截断与真实误差](P17/README.md) | 固定步长 → 固定节点和自适应 → 窄峰 | [answer.py](P17/answer.py) |
| [P18 · 非均匀插值、过冲与端点](P18/README.md) | 线性 → 三个重建器 → 可检测过冲 | [answer.py](P18/answer.py) |
| [P19 · 弧长表与匀速路径反查](P19/README.md) | 累计路程 → 查表与求根 → 停驻与多解 | [answer.py](P19/answer.py) |
| [P20 · 拟合、留出点与参数歧义](P20/README.md) | 分离观测 → 带界估计 → 同一乘积不唯一 | [answer.py](P20/answer.py) |

## 信号与模拟

| 课程 | 三级任务 | 作答 |
| --- | --- | --- |
| [P21 · 闭合轮廓的复频谱与格间重建](P21/README.md) | 有符号频率 → 截断与重建 → 格间与相位 | [answer.py](P21/answer.py) |
| [P22 · 卷积方向、补零与循环边界](P22/README.md) | 偏置脉冲 → 直接与频域 → 同尺寸重建 | [answer.py](P22/answer.py) |
| [P23 · 从振子状态到可核对的时间序列](P23/README.md) | 状态与导数 → 同时间比较 → 相位、能量与输出网格 | [answer.py](P23/answer.py) |
| [P24 · 稀疏矩阵与非方形高度场重建](P24/README.md) | 一维稀疏算子 → 二维 Dirichlet 问题 → 制造解与误差 | [answer.py](P24/answer.py) |

## 拓扑与资产工具

| 课程 | 三级任务 | 作答 |
| --- | --- | --- |
| [P25 · 顶点、边与面角的身份](P25/README.md) | 从边表恢复图 → 连通分量与共享边 → 识别 UV 接缝 | [answer.py](P25/answer.py) |
| [P26 · 带权路径与任务依赖](P26/README.md) | 核对一条路线 → 多条等价最优路径 → 找出可执行顺序 | [answer.py](P26/answer.py) |
| [P27 · 从单条诊断到批量资产检查](P27/README.md) | 登记规则 → 命令行入口 → 故障分组 | [answer.py](P27/answer.py) |
| [P28 · 可控的异步资产批处理](P28/README.md) | 顺序处理 → 受限并发 → 失败和取消 | [answer.py](P28/answer.py) |

## 实验报告与重放

| 课程 | 三级任务 | 作答 |
| --- | --- | --- |
| [P29 · 实验记录对齐与错误定位](P29/README.md) | 保留原始记录身份 → 按键匹配 → 完整性诊断 | [answer.py](P29/answer.py) |
| [P30 · 性能测量与误差报告](P30/README.md) | 可信的有效样本 → 分组统计与误差图 → 何时拒绝给出名次 | [answer.py](P30/answer.py) |
| [P31 · 一份缓冲区，两条独立证据](P31/README.md) | 主机端输入 → 覆盖和保护区 → 定位第一条错误 | [answer.py](P31/answer.py) |
| [P32 · 从参数到可重放的实验包](P32/README.md) | 冻结输入与参考 → 对齐、诊断与导出 → 在另一目录复验 | [answer.py](P32/answer.py) |

## 选修 · 按宿主与工具链进入

| 课程 | 三级任务 | 作答 |
| --- | --- | --- |
| [PX01 · Plotly 的离线实验看板](PX01/README.md) | 轨迹对象 → 联动筛选 → 离线交付 | [answer.py](PX01/answer.py) |
| [PX02 · Numba 与两段计时](PX02/README.md) | 标量基线 → 编译核与计时 → 步幅与尾项 | [answer.py](PX02/answer.py) |
| [PX03 · Taichi 状态推进与周期网格](PX03/README.md) | 粒子一步 → 两个状态 → 完成后计时 | [answer.py](PX03/answer.py) |
| [PX04 · PyTorch 的参数梯度与样本归约](PX04/README.md) | 独立张量 → 标量损失与输出权重 → 同一批贡献的三种合并 | [answer.py](PX04/answer.py) |
| [PX05 · C++23 边界上的复制、借用与延迟读取](PX05/README.md) | 两种读取 → 只在原地写 → 延迟消费 | [answer.py](PX05/answer.py) |
| [PX06 · Blender 网格的点、面角和 UV](PX06/README.md) | 世界坐标与身份 → 从面 ID 到面角 → 导出再加载 | [answer.py](PX06/answer.py) |
| [PX07 · Houdini 中的点、面角和图元属性](PX07/README.md) | 属性归属 → 创建几何 → 几何缓存往返 | [answer.py](PX07/answer.py) |
| [PX08 · Unreal 临时资产清单与可重复校验](PX08/README.md) | 清单 → 只读诊断 → 修复与二次运行 | [answer.py](PX08/answer.py) |
