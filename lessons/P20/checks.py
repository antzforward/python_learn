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


def check(answer, level, variant, seed, tmp):
    if level == 1:
        x = (
            np.array([3.0, 1.0, 1.0, -1.0])
            if not variant
            else np.array([0.0, 1.0, -2.0, 0.5, 8.0, seed % 17])
        )
        for mask in (x > 1, x < 0, np.zeros(len(x), bool), np.ones(len(x), bool)):
            before = x.copy()
            train, test = answer.solve1(x, -2, 0.5, mask.copy())
            verify(x, before, "unchanged x")
            for actual, take in ((train, False), (test, True)):
                ref = np.array(
                    [[v, 0.5 - 2 * v] for v, b in zip(before, mask) if b == take]
                ).reshape(-1, 2)
                verify(actual, ref, "partition")
    elif level == 2:
        x = np.array([0.0, 1.0, -2.0, 3.0])
        for slope in (1.0, 5.0, -4.0):
            y = x * slope + np.array([0.125, 0.25, 0.5, -0.25])
            bounds = (-1.0, 2.0) if not variant else (-2.0, 1.75)
            truth = np.clip(x @ y / (x @ x), *bounds)
            k, res, ok, status = answer.solve2(x.copy(), y.copy(), bounds)
            require(
                bool(ok) and isinstance(status, (int, np.integer)) and status > 0,
                "solver did not report success",
            )
            require(abs(k - truth) < 1e-7, "bounded coefficient")
            verify(res, x * truth - y, "signed residual", 1e-7)
    else:
        a, b = (2.0, 3.0) if not variant else (1.25, 4.0 + seed % 3)
        for init in [(a, b), (b, a)]:
            for extra in (None, a):
                x, z = init if extra is None else (a, b)
                verify(
                    answer.solve3(a * b, init, extra),
                    [x, z, 0.0, x + 2 * z],
                    "parameter ambiguity",
                    1e-7,
                )


QUIZ = [
    ["5 个样本中 2 个被留出，训练样本数？", 3, "分组不能交叉。", "说明重复点与数据泄漏的区别。"],
    ["观测 4，预测 5，按本题残差定义为多少？", 1, "注意残差符号。", "指出停止状态的来源。"],
    ["a=1,b=3，保留预测 a+2b 等于几？", 7, "目标与保留观测分开。", "解释单一乘积为何不足。"],
]
MUTANTS = [
    [1, "    return table[~hold], table[hold]\n", "    return table[hold], table[~hold]\n"],
    [
        2,
        "    return result.x[0], result.fun, result.success, result.status\n",
        "    return result.x[0], -result.fun, result.success, result.status\n",
    ],
    [
        3,
        "    return np.array([a, b, fit.fun @ fit.fun, a + 2 * b])\n",
        "    return np.array([a, b, fit.fun @ fit.fun, a + b])\n",
    ],
]
