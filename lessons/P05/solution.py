import numpy as np


def solve1(width, height):
    y, x = np.indices((height, width))
    grid = (100 * y + x).astype(np.float32)
    return grid, grid.shape, grid.itemsize, grid.strides


def solve2(labels):
    tags = np.ascontiguousarray(labels, dtype=np.uint32)
    return tags, (tags % 17).astype(np.float32) / 16


def solve3(width, height, start):
    y, x = np.indices((height, width), dtype=np.uint32)
    ids = np.arange(start, start + width * height, dtype=np.uint32)
    return np.column_stack((x.ravel(), y.ravel(), ids))
