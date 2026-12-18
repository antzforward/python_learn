import numpy as np


def solve1(width, height, version):
    y, x = np.indices((height, width), dtype=np.uint32)
    rows = np.column_stack(
        [x.ravel(), y.ravel(), np.full(x.size, version, np.uint32), (100 * y + x).ravel()]
    )
    return rows, {"shape": (height, width), "stride": rows.strides[0], "version": version}


def solve2(count, guards, hits):
    intact = guards == (0xFEE1DEAD, 0xFEE1DEAD)
    return intact, np.flatnonzero(hits == 0).tolist(), np.flatnonzero(hits > 1).tolist()


def solve3(width, height, version, stride, rows):
    if stride != 16:
        return "STRIDE", -1
    for i, (x, y, v, label) in enumerate(rows):
        if v != version:
            return "VERSION", i
        if (x, y) != (i % width, i // width):
            return "AXIS", i
        if label != 100 * y + x:
            return "LABEL", i
    return "OK", -1
