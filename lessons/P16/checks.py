from itertools import product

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


def boundary(coef, rect):
    l, d, r, t = rect
    a, b, c = coef
    p = np.array([[l, d], [r, d], [r, t], [l, t]])
    q = np.roll(p, -1, axis=0)
    out = []
    for u, v in zip(p, q):
        dx, dz = v - u
        w = np.array([(u + v) / 2 + i * (v - u) for i in [-0.5 / np.sqrt(3), 0.5 / np.sqrt(3)]])
        x, z = w.T
        fx, fz = np.mean(a * x * x - c * z), np.mean(b * z * z + c * x)
        out.append([fx * dz - fz * dx, fx * dx + fz * dz])
    return np.array(out)


def check(answer, level, variant, seed, tmp):
    coeff = (-2, seed % 4 + 1, -3) if variant else (1, 2, 3)
    a, b, c = coeff
    for box in [(0, 0, 2, 1), (-1, -2, 3, 1), (-2, 1, -1, 3)]:
        x, z, r, t = box
        if level == 1:
            verify(answer.solve1(coeff, (x, z)), [[2 * a * x, -c], [c, 2 * b * z]], "jacobian")
        elif level == 2:
            area = (r - x) * (t - z)
            verify(
                answer.solve2(coeff, box),
                [area * (a * (x + r) + b * (z + t)), 2 * c * area, *boundary(coeff, box).sum(0)],
                "integrals",
            )
        else:
            for sign, outer in product([1, -1], [True, False]):
                ref = boundary(coeff, box) * [1 if outer else -1, sign]
                verify(answer.solve3(coeff, box, sign, outer), ref, "signed edges")


QUIZ = [
    ["F=(x²−3z,z²+3x)，Jacobian 第一行第二列？", -3, "辨认输入列。", "说明轴次序。"],
    ["常量场的闭合净通量？", 0, "分开查看单条边。", "分别说明两条验算路径。"],
    ["环流正向为 6，反向时为多少？", -6, "只变遍历。", "说明法向与切向的独立性。"],
]
MUTANTS = [
    [
        1,
        "    return np.array(matrix.subs({x: point[0], z: point[1]}), float)\n",
        "    return np.array(matrix.subs({x: point[0], z: point[1]}), float).T\n",
    ],
    [2, "    curl = g.diff(x) - f.diff(z)\n", "    curl = f.diff(z) - g.diff(x)\n"],
    [
        3,
        "    return edges(coeff, bounds) * np.array([1 if outward else -1, orientation])\n",
        "    return edges(coeff, bounds) * np.array([orientation if outward else -orientation, orientation])\n",
    ],
]
