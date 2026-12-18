import numpy as np
from grading import require
from matplotlib.figure import Figure
from PIL import Image


def check(answer, level, variant, seed, tmp):
    x = (
        np.array([0, 0.25, 1.0, 1.5, 3.0])
        if not variant
        else np.array([0, 0.1, 0.23, 0.25, 1.0, 4.0, 5.0])
    )
    y = x * x + seed % 7
    curves = [[y]]
    if level == 1:
        fig = answer.solve1(x.copy(), y.copy())
    elif level == 2:
        a, b = y - 0.25 * x, y + 2 - 2 * x
        curves = [[y, a, b], [a - y, b - y]]
        fig = answer.solve2(x.copy(), y.copy(), a.copy(), b.copy())
    else:
        y[2] = np.nan
        if variant:
            y[-2] = np.inf
        path = tmp / "轨迹 结果.png"
        fig, indices = answer.solve3(x.copy(), y.copy(), path)
        require(indices == [i for i, v in enumerate(y) if np.isfinite(v)], "source indices")
        require(path.is_file(), "missing PNG")
        with Image.open(path) as image:
            require(
                image.format == "PNG"
                and min(image.size) >= 32
                and image.convert("L").getextrema()[0] < image.convert("L").getextrema()[1],
                "PNG empty or invalid",
            )
        y[~np.isfinite(y)] = np.nan
    require(isinstance(fig, Figure) and len(fig.axes) == len(curves), "axis count")
    for ax, series in zip(fig.axes, curves):
        require(len(ax.lines) == len(series), "line count")
        for line, values in zip(ax.lines, series):
            require(np.array_equal(line.get_xdata(), x), "nonuniform X lost")
            require(
                np.array_equal(line.get_ydata(), values, equal_nan=True),
                "wrong samples or error sign",
            )
    if level == 2:
        require(
            fig.axes[1].get_ylabel() == "error (m)"
            and fig.axes[0].get_position().y0 > fig.axes[1].get_position().y0,
            "error axis",
        )
    else:
        ax = fig.axes[0]
        require(
            ax.get_xlabel() == "t (s)"
            and ax.get_ylabel() == "h (m)"
            and ax.lines[0].get_label() == "height",
            "labels or units",
        )
    fig.clear()


QUIZ = [
    [
        "4 个非均匀时刻画成曲线，需保留多少个原始横坐标？",
        4,
        "不可用行号替代时间。",
        "核对单位和数值。",
    ],
    ["参考为 5，近似为 3，有符号误差？", -2, "按近似减参考。", "解释 L2 为什么需要两个轴。"],
    [
        "五个点有一个 NaN 和一个正无穷，有效点数？",
        3,
        "注意非有限输入。",
        "为何删掉无效点可能产生假连线？",
    ],
]

MUTANTS = [
    (1, "ax.plot(x, y,", "ax.plot(np.arange(len(x)),y,"),
    (2, "line - reference", "reference-line"),
    (3, "np.where(ok, y, np.nan)", "np.where(ok,y,0.0)"),
]
