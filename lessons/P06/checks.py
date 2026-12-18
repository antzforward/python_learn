import struct

import numpy as np
from grading import require


def check(answer, level, variant, seed, tmp):
    w, h = (7, 4) if variant else (5, 3)
    raw = (np.arange(h * (w + 3)).reshape(h, w + 3) + 257 + seed % 500).astype(np.float32)
    src = raw[:, 1 : w + 1]
    if variant:
        src = src[::-1, ::-1]
    before = raw.copy()
    if level == 1:
        a, b, c = answer.solve1(src)
        require(all(isinstance(x, np.ndarray) for x in (a, b, c)), "expected ndarrays")
        require(
            np.array_equal(a, src[:, ::2])
            and np.array_equal(b, src.T)
            and np.array_equal(c, src[:, [0, 2]]),
            "wrong logical indices",
        )
        require(
            np.shares_memory(src, a) and np.shares_memory(src, b) and not np.shares_memory(src, c),
            "view versus copy",
        )
        require(np.array_equal(raw, before), "input modified early")
        saved = c.copy()
        a[0, 0] = -33
        require(
            b[0, 0] == -33 and src[0, 0] == -33 and np.array_equal(c, saved), "write propagation"
        )
    elif level == 2:
        numeric = raw.astype(">u2" if variant else "<u2")
        view = numeric[:, 1 : w + 1]
        if variant:
            view = view[::-1, ::-1]
        expected = b"".join(struct.pack("<H", int(value)) for row in view for value in row)
        got = answer.solve2(view)
        require(
            type(got) is bytes and got == expected, "serialization order, padding or endianness"
        )
    else:
        for view in (src, raw.copy()):
            view.flags.writeable = not variant
            shape, strides, access = view.shape, view.strides, view.flags.writeable
            snap, reported, steps, writable = answer.solve3(view)
            require(
                (reported, steps, writable) == (shape, strides, access), "pre-conversion metadata"
            )
            require(
                isinstance(snap, np.ndarray)
                and snap.dtype == np.float32
                and snap.flags.c_contiguous
                and snap.flags.writeable,
                "snapshot layout",
            )
            require(
                np.array_equal(snap, view) and not np.shares_memory(view, snap),
                "independent snapshot",
            )
            snap[0, 0] = 0
            require(view[0, 0] != 0 and view.flags.writeable == access, "mutable alias")
        require(np.array_equal(raw, before), "input changed")


QUIZ = [
    [
        "二维矩阵转置后再转置，若全程为视图，是否仍共享存储？是 1 否 0。",
        1,
        "判断共享存储。",
        "指出一次改动会传播到哪些结果。",
    ],
    ["3×5 的 uint16 紧密打包，长度是多少字节？", 30, "不计填充。", "核对字节序与逻辑顺序。"],
    [
        "每项 float32，反向逐项遍历时列步幅是多少字节？",
        -4,
        "区分步幅符号。",
        "解释连续输入仍要拷贝的原因。",
    ],
]

MUTANTS = [
    (1, "source[:, [0, 2]]", "source[:,:4:2]"),
    (2, '"<u2"', '">u2"'),
    (3, 'snapshot = source.copy(order="C")', "snapshot=source"),
]
