import numpy as np
from grading import require


def verify(got, expected, name):
    require(
        isinstance(got, np.ndarray)
        and got.dtype == expected.dtype
        and got.shape == expected.shape
        and got.flags.c_contiguous,
        f"{name} shape, dtype or contiguity",
    )
    require(
        np.array_equal(got, expected),
        f"{name} first discrepancy {np.argwhere(got != expected)[:1]}",
    )


def check(answer, level, variant, seed, tmp):
    sizes = [(5, 3), (3, 5)] if not variant else [(7, 2), (2, 7), (8 + seed % 4, 3)]
    for w, h in sizes:
        start = 2**25 + 1 + 2 * (seed % 99) if variant else 101
        if level == 1:
            grid, shape, bytes_per, strides = answer.solve1(w, h)
            verify(
                grid,
                np.array([[100 * y + x for x in range(w)] for y in range(h)], np.float32),
                "grid",
            )
            require(shape == (h, w) and bytes_per == 4 and strides == (w * 4, 4), "byte metadata")
        elif level == 2:
            data = np.arange(start, start + w * h, dtype=np.int64).reshape(h, w)
            if variant:
                data = data[:, ::-1]
            before = data.copy()
            ids, weights = answer.solve2(data)
            verify(ids, before.astype(np.uint32), "integer labels")
            verify(
                weights,
                np.array([[(int(v) % 17) / 16 for v in r] for r in before], np.float32),
                "weight",
            )
            require(np.array_equal(data, before), "input changed")
        else:
            expected = np.array(
                [[x, y, start + y * w + x] for y in range(h) for x in range(w)], np.uint32
            )
            verify(answer.solve3(w, h, start), expected, "coordinate list")


QUIZ = [
    [
        "宽 7 的连续 float32 图像，行距多少字节？",
        28,
        "按一行实际字节数核对。",
        "解释形状轴的次序。",
    ],
    [
        "一个 uint32 和一个 float32 合计多少字节？",
        8,
        "标签与权重单独存放。",
        "大整数经过浮点表示是否保持？",
    ],
    ["宽 5，高 3，首 ID 为 8，最后记录 ID？", 22, "从 0 计偏移。", "指出第一条换行记录。"],
]

MUTANTS = [
    (1, "100 * y + x", "100*x+y"),
    (2, "labels, dtype=np.uint32", "labels.astype(np.float32),dtype=np.uint32"),
    (3, "x.ravel(), y.ravel()", "y.ravel(),x.ravel()"),
]
