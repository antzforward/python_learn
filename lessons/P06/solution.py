def solve1(source):
    return source[:, ::2], source.T, source[:, [0, 2]]


def solve2(source):
    return source.astype("<u2", copy=False).tobytes(order="C")


def solve3(source):
    snapshot = source.copy(order="C")
    return snapshot, source.shape, source.strides, source.flags.writeable
