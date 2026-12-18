import math

import numpy as np
from grading import require
from scipy.integrate import quad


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
    bounds = [(0.0, 1.0), (2.0, -1.0)] if not variant else [(-0.25, 2.0), (1.5, -2.0)]
    if level == 3:
        center = 0.137 + seed % 7 / 1000 if variant else 0.375
        for width in (0.0001, 0.03):

            def f(x, width=width):
                return math.exp(-(((x - center) / width) ** 2))

            true = (
                width
                * math.sqrt(math.pi)
                / 2
                * (math.erf((1 - center) / width) + math.erf(center / width))
            )
            y = answer.solve3(f, 0.0, 1.0, center, width, true)
            require(
                isinstance(y, np.ndarray) and y.shape == (4,) and np.isfinite(y).all(),
                "quadrature report",
            )
            require(
                abs(y[1] - true) < 1e-10 and y[2] >= 0 and y[2] < 1e-7, "peak or reported error"
            )
            require(abs(y[3] - abs(y[1] - true)) < 1e-15, "true error")
            # Check the reported observations against this SciPy version; the actual
            # error above comes from the analytic Gaussian integral, not from quad.
            default = quad(f, 0.0, 1.0)[0]
            _, reported = quad(
                f, 0.0, 1.0, points=[center - 8 * width, center, center + 8 * width], epsabs=1e-12
            )
            require(np.isclose(y[0], default, rtol=1e-10, atol=1e-15), "wrong default observation")
            require(np.isclose(y[2], reported, rtol=1e-6, atol=1e-17), "wrong estimated error")
        return
    for a, b in bounds:
        for A, B, C in [(0, 0, 3), (0, 2, -1), (1, -0.5, 2)]:
            exact = A * (b**3 - a**3) / 3 + B * (b**2 - a**2) / 2 + C * (b - a)
            n = 5 + seed % 3 if variant else 4
            if level == 1:
                ref = exact - A * (b - a) ** 3 / (12 * n * n)
                verify(answer.solve1((A, B, C), a, b, n), [ref, (b - a) / n], "oriented midpoint")
            else:
                samples = []

                def f(x, A=A, B=B, C=C, samples=samples):
                    samples.append(np.size(x))
                    return (A * x + B) * x + C

                result = answer.solve2(f, a, b, n)
                require(
                    samples
                    and samples[0] == n
                    and len(samples) > 1
                    and all(i == 1 for i in samples[1:]),
                    "fixed then adaptive calls",
                )
                verify(result, [exact, exact, n, sum(samples[1:])], "cost")


QUIZ = [
    ["区间 [2,−1] 划成六段，有向步长？", -0.5, "注意积分方向。", "给出一次函数的对照。"],
    ["一次向量调用含五个节点，预算增加多少？", 5, "区分调用与节点。", "指出如何建立独立计数。"],
    [
        "若真值为 0.125 而估计为 0，绝对误差？",
        0.125,
        "自报误差不能替代。",
        "说明分段点的作用及其他库版本下的限制。",
    ],
]
MUTANTS = [
    [1, "    dx = (b - a) / n\n", "    dx = abs(b - a) / n\n"],
    [
        2,
        "    return np.array([fixed, adaptive, fixed_count, counter - fixed_count])\n",
        "    return np.array([fixed, adaptive, fixed_count, counter])\n",
    ],
    [
        3,
        "    value, err = integrate.quad(f, a, b, points=breaks, epsabs=1e-12)\n",
        "    value, err = integrate.quad(f, a, b, points=None, epsabs=1e-12)\n",
    ],
]
