import os

import numpy as np
import taichi as ti
from grading import require

backend = os.getenv("LEARN_GPU", "cpu")
arch = ti.cuda if backend == "cuda" else ti.cpu
ti.init(arch=arch, enable_fallback=False, offline_cache=False)
if ti.lang.impl.current_cfg().arch != arch:
    raise RuntimeError("unexpected backend")
EVIDENCE = {"device": backend}
QUIZ = [
    ("速度 −2，dt=0.25，初值 1，一步后的位置？", 0.5, "检查时间单位。", "找出实际核调用。"),
    ("宽度 7，第 0 列向左一步是第几列？", 6, "周期边界。", "指出每一步的旧值。"),
    ("指定一次预热，计时阶段的预热次数？", 0, "预热不计入。", "检查设备与同步。"),
]
MUTANTS = [
    (
        1,
        "        out[i, 0] = p[i, 0] + dt * p[i, 1]\n",
        "        out[i, 0] = p[i, 0] + dt * p[i, 0]\n",
    ),
    (2, "    return a, b\n", "    return b, a\n"),
    (3, "    y = solve2(grid, steps)[0]\n", "    y = solve2(grid, steps)[1]\n"),
]


def check(answer, level, variant, seed, tmp):
    rng = np.random.default_rng(seed)
    a = (
        rng.integers(
            -32, 33, (65 if variant else 7, 2) if level == 1 else ((3, 13) if variant else (4, 7))
        ).astype(np.float32)
        / 8
    )
    a[0, 0] = 20
    a[0, 1] = -2
    saved = a.copy()

    def verify(y, expected):
        require(y.shape == a.shape and y.dtype == a.dtype and not np.shares_memory(y, a), "storage")
        require(np.allclose(y, expected, atol=2e-6, rtol=0), "state mismatch")

    if level == 1:
        dt = 0.125 if variant else 0.5
        verify(answer.solve1(a, dt), saved @ np.array([[1, 0], [dt, 1]]))
    else:
        n = 5 if variant else 2
        y = saved.astype(float)
        for _ in range(n):
            previous = y
            y = (np.roll(y, -1, 1) + 2 * y + np.roll(y, 1, 1)) / 4
        if level == 2:
            out, prev = answer.solve2(a, n)
            verify(prev, previous)
        else:
            out, elapsed, device = answer.solve3(a, n)
            require(
                device == backend and np.isfinite(elapsed) and elapsed >= 0, "backend or timing"
            )
            repeat, _, _ = answer.solve3(a, n)
            verify(repeat, y)
        verify(out, y)
    require(np.array_equal(a, saved), "input mutation")
