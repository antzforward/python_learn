from math import hypot

import numpy as np
from grading import require


def compare(got, ref, label):
    require(
        isinstance(got, np.ndarray) and got.shape == ref.shape and got.dtype == ref.dtype,
        f"{label}: expected {ref.dtype} {ref.shape}",
    )
    require(np.allclose(got, ref, atol=1e-12, rtol=1e-12), f"{label} unexpected values")


def check(answer, level, variant, seed, tmp):
    rng = np.random.default_rng(seed)
    for f, n in [(3, 3), (2, 5), (1, 0)] if not variant else [(4, 3), (2, 7), (3, 0)]:
        x = rng.integers(-5, 6, (f, n, 3)).astype(np.float64)
        if n:
            x[0, :2] = [[0, 0, 0], [0.125, 0, 0]]
        saved = x.copy()
        if level == 1:
            frames = np.arange(1, f + 1, dtype=float)
            points = np.arange(2, n + 2, dtype=float)
            rgb = np.array([0.5, 2.0, -1.5])
            ref = np.zeros_like(x)
            for t, i, k in np.ndindex(x.shape):
                ref[t, i, k] = x[t, i, k] * frames[t] * points[i] * rgb[k]
            compare(answer.solve1(x, frames, points, rgb), ref, "broadcast")
        elif level == 2:
            ids = (rng.permutation(n) * 31 + 5).astype(np.uint32)
            mask = np.fromfunction(lambda t, i: (2 * t + i) % 3 != 0, (f, n), dtype=int)
            pairs = [(t, i) for t in range(f) for i in range(n) if mask[t, i]]
            got, xyz = answer.solve2(x, ids, mask)
            compare(got, np.array([ids[i] for _, i in pairs], np.uint32), "IDs")
            compare(
                xyz, np.array([saved[t, i] for t, i in pairs], np.float64).reshape(-1, 3), "coords"
            )
        else:
            eps = 0.125 if variant else 0.0
            ref = np.zeros_like(x)
            flags = np.zeros((f, n), bool)
            for t, i in np.ndindex(f, n):
                length = hypot(*x[t, i])
                if length > eps:
                    ref[t, i] = x[t, i] / length
                    flags[t, i] = True
            with np.errstate(divide="raise", invalid="raise"):
                xyz, ok = answer.solve3(x, eps)
            compare(xyz, ref, "normalization")
            compare(ok, flags, "validity")
        require(np.array_equal(x, saved), "input modified")


QUIZ = [
    [
        "4 帧各有 9 个点，每帧一个权重需要多少个值？",
        4,
        "用逻辑轴核对长度。",
        "解释如何防止错轴广播。",
    ],
    ["同一 ID 在 3 帧都被选中，结果保留几条？", 3, "按帧记录。", "空掩码的输出形状是什么？"],
    ["长度恰好等于 eps 是否有效？是 1 否 0。", 0, "区别严格边界。", "指出在哪里避免了除零。"],
]

MUTANTS = [
    (1, "* channel", "*channel[::-1]"),
    (2, "np.broadcast_to(ids, mask.shape)", "np.broadcast_to(ids[::-1],mask.shape)"),
    (3, "lengths > eps", "lengths>0"),
]
