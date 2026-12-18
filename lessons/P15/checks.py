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
    u, v = sp.symbols("u v", real=True)
    a = 2 if not variant else -(seed % 4 + 1)
    if level == 1:
        for P, point in [
            (sp.Matrix([a * u, u * u, 3 * u]), lambda z: [a, 2 * z, 3]),
            (sp.Matrix([0, u**2, u**3]), lambda z: [0, 2 * z, 3 * z * z]),
        ]:
            for s in [0.0, -0.5, 0.25, 1.0]:
                tangent = point(s)
                verify(
                    answer.solve1(P, u, s),
                    [*tangent, np.sqrt(sum(x * x for x in tangent))],
                    "tangent",
                )
    elif level == 2:
        P = sp.Matrix([a * u + v, u * v, 3 * v])
        for x, y in [(0.0, 0.0), (0.5, -1.0), (1.5, 0.25)]:
            normal = np.array([3 * y, -3 * a, a * x - y])
            d = np.linalg.norm(normal)
            verify(answer.solve2(P, u, v, (x, y)), np.r_[a, y, 0, 1, x, 3, normal / d, d], "patch")
            verify(
                answer.solve2(P, v, u, (y, x)), np.r_[1, x, 3, a, y, 0, -normal / d, d], "swapped"
            )
    else:
        for x in [0.0, 0.125, -0.5, 2.0, 1e-8]:
            for flip in (True, False):
                n = -a * x
                for eps in [1e-6, abs(n)]:
                    valid = abs(n) > eps
                    sign = np.sign(n) * (-1 if flip else 1) if valid else 0
                    verify(
                        answer.solve3(sp.Matrix([a * u, 0, u * v]), u, v, (x, 0.5), flip, eps),
                        [0, sign, 0, abs(n), int(valid)],
                        "degenerate",
                    )


QUIZ = [
    ["P=(3u,4u,0) 的速率？", 5, "检查长度。", "展示静止点。"],
    ["两条垂直切向量长为 2 和 3，面积密度？", 6, "注意长度。", "说明参数方向。"],
    ["面积密度恰等于阈值，有效位？", 0, "检查等号。", "展示退化时没有除以零。"],
]
MUTANTS = [
    [
        1,
        "    return np.r_[tangent, np.linalg.norm(tangent)]\n",
        "    return np.r_[tangent, np.dot(tangent, tangent)]\n",
    ],
    [2, "    return np.r_[a, b, n / d, d]\n", "    return np.r_[a, b, -n / d, d]\n"],
    [3, "    return np.r_[(-n if flip else n) / d, d, 1.0]\n", "    return np.r_[n / d, d, 1.0]\n"],
]
