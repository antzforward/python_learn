import course_bridge
import numpy as np


def solve1(x, copy):
    return course_bridge.hold(x.copy() if copy else x)


def solve2(x, delta):
    if (
        x.dtype != np.float64
        or x.ndim != 1
        or not (x.flags.c_contiguous and x.flags.aligned and x.flags.writeable)
    ):
        return False
    course_bridge.shift(x, delta)
    return True


def solve3(x):
    pack = not (x.flags.c_contiguous and x.flags.aligned)
    src = np.array(x, copy=True, order="C") if pack else x
    return course_bridge.hold(src), pack
