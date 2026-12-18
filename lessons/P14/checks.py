import numpy as np
import sympy as sp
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
    x, t, a = sp.symbols("x t a", real=True)
    if level == 1:
        for e, axis, ref in [
            (x * x * t, x, 2 * x * t),
            (x * x * t, t, x * x),
            (sp.sin(2 * x - 3 * t), t, -3 * sp.cos(2 * x - 3 * t)),
            (x, t, 0),
        ]:
            if variant:
                factor = seed % 5 + 2
                e, ref = e * factor, ref * factor
            y = answer.solve1(e, axis)
            require(
                isinstance(y, sp.Expr) and sp.simplify(y - ref) == 0,
                f"derivative of {e} along {axis}",
            )
        return
    u = np.array([[0.0], [0.3], [-1.0]])
    v = np.array([0.1, 0.6]) if not variant else np.array([1, 0.5, 0, 0.125])
    if level == 2:
        for amp, k, w in [(2, 3, 5), (0.75, -2, 1.5), (0, 4, 7)]:
            theta = k * u - w * v
            ref = np.stack(
                [amp * np.sin(theta), amp * k * np.cos(theta), -amp * w * np.cos(theta)], -1
            )
            result = answer.solve2(u, v, amp, k, w)
            verify(result, ref, "wave")
            h = 1e-5
            fd = amp * (np.sin(k * (u + h) - w * v) - np.sin(k * (u - h) - w * v)) / (2 * h)
            verify(result[..., 1], fd, "independent difference", 1e-7)
    else:
        k = 0.75 + seed % 3 if variant else 2
        order, values = ((t, a, x), (v, k, u)) if variant else ((x, t, a), (u, v, k))
        for e, f, dx, dt in [
            (a * x + t, k * u + v, k, 1),
            (x * x * a * t, u * u * k * v, 2 * u * k * v, k * u * u),
            (a * x, k * u, k, 0),
        ]:
            ref = np.stack(np.broadcast_arrays(f, dx, dt, u, v)[:3], -1)
            verify(answer.solve3(e, order, values), ref, "parameter order")


QUIZ = [
    ["f=xt，在 x=2,t=3 对 t 求偏导？", 2, "明确固定量。", "指出符号假设如何保留。"],
    ["相位 3x−5t 对 t 的偏导？", -5, "留意负号。", "指出链式因子。"],
    ["输入 (3,1) 与 (1,4)，广播后有几个采样点？", 12, "沿不同轴扩展。", "补一个常量导数的样本。"],
]
MUTANTS = [
    [1, "    return sp.diff(expr, axis)\n", "    return sp.diff(expr, axis) * 2\n"],
    [
        2,
        "    return evaluate(a * sp.sin(k * u - w * v), (u, v), (x, t))\n",
        "    return evaluate(a * sp.sin(k * u + w * v), (u, v), (x, t))\n",
    ],
    [
        3,
        "    return evaluate(expr, order, values)\n",
        "    return evaluate(expr, order, values)[..., [0, 2, 1]]\n",
    ],
]
