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


def arc(a, b, u):
    k = abs(2 * b)
    if k == 0:
        return a * u
    return 0.5 * (u * np.hypot(a, k * u) + a * a * np.arcsinh(k * u / a) / k)


def check(answer, level, variant, seed, tmp):
    if level == 3:
        L = 3 if not variant else 5 + seed % 7
        for power in [1, 2, 3] if variant else [1, 2]:
            dist = L * np.array([1.5, 0.5**power, 0, 0.03125, 0.25, 0.5, 0.75, 1, -1])
            result = answer.solve3(L, power, dist)
            require(
                isinstance(result, np.ndarray) and result.shape == (len(dist), 2), "expected N x 2"
            )
            u, x = result.T
            require(np.all((u >= 0) & (u <= 1)), "parameter out of bounds")
            physical = L * np.interp(u, [0, 0.25, 0.75, 1], [0, 0.5, 0.5, 1]) ** power
            verify(x, np.clip(dist, 0, L), "travel distance")
            verify(x, physical, "independent plateau residual")
        return
    nodes = (
        np.array([0.0, 0.125, 0.5, 0.625, 1.0])
        if not variant
        else np.array([0.0, 0.0625, 0.25, 0.8, 0.875, 1.0])
    )
    for a, b in [(1.0, 0.0), (1.0, 2.0), (0.5, -1.0)]:
        lengths = arc(a, b, nodes)
        if level == 1:
            verify(answer.solve1(a, b, nodes), lengths, "arc table")
        else:
            d = lengths[-1] * np.array([-0.125, 0.125, 0.5, 0.75, 0.95, 1.0, 1.25])
            result = answer.solve2(a, b, nodes, lengths.copy(), d.copy())
            require(
                isinstance(result, np.ndarray) and result.shape == (len(d), 2), "expected N x 2"
            )
            table, roots = result.T
            require(
                np.all((roots >= 0) & (roots <= 1)) and np.all((table >= 0) & (table <= 1)),
                "root outside domain",
            )
            verify(arc(a, b, roots), np.clip(d, 0, lengths[-1]), "arc residual")
            verify(np.interp(table, nodes, lengths), np.clip(d, 0, lengths[-1]), "linear inverse")


QUIZ = [
    ["曲线速率恒为 3，参数从 0 到 2，路程？", 6, "核对区间。", "指出弦长何时会偏小。"],
    ["总长 5 米，前进 7 米，钳制后路程？", 5, "注意端点。", "怎样独立判断反查精度？"],
    ["停驻段参数区间的宽度？", 0.5, "同路程可有多个参数。", "说明多解验收的条件。"],
]
MUTANTS = [
    [
        1,
        "    return np.array([arc(a, b, x) for x in nodes])\n",
        "    return np.array([np.hypot(a * x, b * x * x) for x in nodes])\n",
    ],
    [
        2,
        "    return np.column_stack([table, roots])\n",
        "    return np.column_stack([table, table])\n",
    ],
    [
        3,
        "    u = np.where(t <= 0.5, 0.5 * t, 0.5 * (1 + t))\n",
        "    u = np.where(t <= 0.5, 0.5 * t, t)\n",
    ],
]
