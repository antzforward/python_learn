import numba
import numpy as np
from grading import require

QUIZ = [
    ("对 x=0 的输出？", -2, "保留常数项。", "指出标量基线的位置。"),
    (
        "首次单独计一次，加 4 次稳态测量，共调用几次？",
        5,
        "排除首轮。",
        "检查首次计时是否包含编译。",
    ),
    ("float32 数组隔一个取一个，正步幅多少字节？", 8, "步长按字节。", "找出尾项及负步幅的处理。"),
]
MUTANTS = [
    (1, "        out[i] = t * t + 3 * t - 2\n", "        out[i] = t * t + 3 * t\n"),
    (2, "    for _ in range(repeats):\n", "    for _ in range(repeats + 1):\n"),
    (3, "    return fn, fn(x)\n", "    return fn, fn(x[::-1])\n"),
]
EVIDENCE = {"numba": numba.__version__, "device": "CPU"}


def check(answer, level, variant, seed, tmp):
    rng = np.random.default_rng(seed)
    raw = rng.integers(-32, 33, 137).astype(np.float32 if variant else np.float64) / 8
    raw[:3] = [0, -2, 1]
    x = raw[:65] if level != 3 else raw[:: -3 if variant else 2]
    src = x.copy()

    def verify(a, b):
        require(isinstance(b, np.ndarray) and b.dtype == a.dtype and b.shape == a.shape, "layout")
        require(not np.shares_memory(a, b), "alias")
        require(
            np.allclose(b, np.polyval([1.0, 3.0, -2.0], a), atol=1e-6, rtol=0), "quadratic values"
        )

    if level == 1:
        out = answer.solve1(x)
    else:
        if level == 2:
            n = 5 if variant else 3
            fn, out, first, times = answer.solve2(x, n)
            require(
                len(times) == n and all(np.isfinite(t) and t >= 0 for t in [first, *times]),
                "timing boundaries",
            )
        else:
            fn, out = answer.solve3(x)
        require(bool(getattr(fn, "nopython_signatures", None)), "compiled signature missing")
        extra = raw[1:19:2].copy()
        verify(extra, fn(extra))
    compare = np.array_equal(src, x)
    require(compare, "changed input")
    verify(x, out)
