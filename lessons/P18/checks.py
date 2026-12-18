from itertools import pairwise

import numpy as np
from grading import require


def verify(value, ref, tag, tol=1e-9):
    expected = np.asarray(ref)
    require(
        isinstance(value, np.ndarray) and value.shape == expected.shape,
        f"{tag}: expected shape {expected.shape}",
    )
    require(
        np.isfinite(value).all() and np.allclose(value, expected, rtol=tol, atol=tol),
        f"{tag}: expected {expected.ravel()[:5]}, got {value.ravel()[:5]}",
    )


def reference(x, y, z):
    # Four nodes with not-a-knot give a single cubic. PCHIP slopes use weighted harmonics.
    q = np.clip(z, x[0], x[-1])
    cubic = np.polyval(np.linalg.solve(np.vander(x), y), q)
    h = np.diff(x)
    m = np.diff(y) / h
    d = np.zeros(4)
    for j in (1, 2):
        if m[j - 1] * m[j] > 0:
            a, b = 2 * h[j] + h[j - 1], h[j] + 2 * h[j - 1]
            d[j] = (a + b) / (a / m[j - 1] + b / m[j])
    for i, j, k in [(0, 0, 1), (3, 2, 1)]:
        end = ((2 * h[j] + h[k]) * m[j] - h[j] * m[k]) / (h[j] + h[k])
        if end * m[j] > 0:
            d[i] = np.sign(end) * min(abs(end), 3 * abs(m[j]))
    j = np.clip(np.searchsorted(x, q) - 1, 0, 2)
    t = (q - x[j]) / h[j]
    p = (1 - t) ** 2 * ((1 + 2 * t) * y[j] + t * h[j] * d[j]) + t**2 * (
        (3 - 2 * t) * y[j + 1] - (1 - t) * h[j] * d[j + 1]
    )
    linear = y[j] * (1 - t) + y[j + 1] * t
    return np.column_stack((linear, cubic, p))


def check(answer, level, variant, seed, tmp):
    x = (
        np.array([0.0, 1.0, 2.0, 4.0])
        if not variant
        else np.array([-0.5, 0.25, 1.0 + (seed % 7) / 8, 4.5])
    )
    z = np.r_[x, 0.3, x[-1] + 2, 0.2, x[0] - 1, x.mean(), (x[:-1] + x[1:]) / 2]
    ys = [[0, 1, 1, 1], [0, 0, 0, 1], [0, 1, 2, 4]]
    if level != 3:
        ys.append([3, -2, 0, -1])
    for v in ys:
        y = np.asarray(v, float)
        if level == 1:
            verify(answer.solve1(x, y, z), reference(x, y, z)[:, 0], "linear")
        elif level == 2:
            verify(answer.solve2(x, y, z), reference(x, y, z), "three curves")
        else:
            n = 9 if variant else 5
            grid = np.array(
                [a + (b - a) * k / n for a, b in pairwise(x) for k in range(n)] + [x[-1]]
            )
            vals = reference(x, y, grid)
            stats = [
                [max(0, max(s) - max(y), min(y) - min(s)), max(0, max(s[:-1] - s[1:]))]
                for s in vals.T
            ]
            verify(answer.solve3(x, y, n), stats, "overshoot and drop")


QUIZ = [
    ["区间 [0,2]，值 [2,8]，中点线性值？", 5, "核对坐标。", "给出端点外策略。"],
    ["重建器在四个输入节点应匹配几个值？", 4, "还要测格间。", "哪类样本能区分三种方法？"],
    [
        "4 个起始节点，每区间分 5 段，合并端点后有几个点？",
        16,
        "只计一次公共端点。",
        "区分全域连续性质和离散观测。",
    ],
]
MUTANTS = [
    [
        1,
        "    return np.interp(z, x, y)\n",
        "    return np.interp(z, np.linspace(x[0], x[-1], len(x)), y)\n",
    ],
    [
        2,
        "    return np.column_stack((np.interp(q, x, y), CubicSpline(x, y)(q), PchipInterpolator(x, y)(q)))\n",
        "    return np.column_stack((np.interp(q, x, y), CubicSpline(x, y)(q), CubicSpline(x, y)(q)))\n",
    ],
    [
        3,
        "    return np.column_stack((overshoot, drop))\n",
        "    return np.column_stack((overshoot, overshoot))\n",
    ],
]
