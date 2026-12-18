import numpy as np
from grading import require
from matplotlib.contour import QuadContourSet
from matplotlib.figure import Figure
from matplotlib.quiver import Quiver


def check(answer, level, variant, seed, tmp):
    rows, cols, W, D = (4, 7, 5.0, 11.0) if variant else (3, 5, 10.0, 3.0)
    for flip in [False, True] if level == 3 else [False]:
        x = np.linspace(0, W, 2 * cols + 1)[1::2]
        z = np.linspace(0, D, 2 * rows + 1)[1::2]
        if flip:
            z = z[::-1]
        X, Z = np.meshgrid(x, z)
        h = X + 2 * Z
        field = np.stack([0.2 * X - 0.3, 0.1 * Z - 0.01 * (seed % 17)], axis=-1)
        levels = np.array([0.31, 0.66]) * (W + 2 * D)
        if level == 1:
            fig = answer.solve1(h.copy(), W, D)
        elif level == 2:
            fig = answer.solve2(h.copy(), field.copy(), W, D, levels.copy())
        else:
            fig = answer.solve3(h.copy(), field.copy(), W, D, levels.copy(), flip)
        require(
            isinstance(fig, Figure) and len(fig.axes) == 1 and len(fig.axes[0].images) == 1,
            "expected a single image axis",
        )
        ax = fig.axes[0]
        image = ax.images[0]
        require(
            image.origin == ("upper" if flip else "lower")
            and image.get_interpolation() == "nearest",
            "row convention",
        )
        require(
            np.allclose(image.get_extent(), [0, W, 0, D]) and np.array_equal(image.get_array(), h),
            "image coverage",
        )
        require(
            ax.get_aspect() == 1 and not ax.yaxis_inverted() and not ax.xaxis_inverted(),
            "world axes",
        )
        if level > 1:
            qs = [c for c in ax.collections if isinstance(c, Quiver)]
            cs = [c for c in ax.collections if isinstance(c, QuadContourSet)]
            require(len(qs) == 1 and len(cs) == 1, "missing layers")
            q = qs[0]
            require(
                np.allclose(q.get_offsets(), np.column_stack([X.ravel(), Z.ravel()])),
                "arrow origins",
            )
            require(
                np.allclose(q.U, field[..., 0].ravel()) and np.allclose(q.V, field[..., 1].ravel()),
                "vector signs",
            )
            require(
                q.scale == 1 and q.angles == "xy" and q.scale_units == "xy" and q.pivot == "tail",
                "vector units",
            )
            require(np.array_equal(cs[0].levels, levels), "contour levels")
            for path, v in zip(cs[0].get_paths(), levels, strict=True):
                xy = path.vertices
                require(
                    len(xy) >= 2 and np.allclose(xy[:, 0] + 2 * xy[:, 1], v), "contour misaligned"
                )
        fig.clear()


QUIZ = [
    ["W=8，图宽 4 列，第一列中心横坐标？", 1, "从覆盖边界起算。", "解释为何保留原数组。"],
    ["高度 h=x+2z，位置 (2,3) 属于哪一条等高线？", 8, "检查叠加图层。", "指出向量的坐标单位。"],
    [
        "仅反转存储行序，原向量世界 Z 分量为 3，反转后是多少？",
        3,
        "区分方向与采样位置。",
        "手工核对一个角点的三层数据。",
    ],
]

MUTANTS = [
    (1, "extent=(0, W, 0, D)", "extent=(0,D,0,W)"),
    (2, 'angles="xy"', 'angles="uv"'),
    (3, "z = z[::-1]", "z=z.copy()"),
]
