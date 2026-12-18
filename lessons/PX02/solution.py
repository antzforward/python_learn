from time import perf_counter_ns

import numpy as np
from numba import njit


def solve1(x):
    out = np.empty_like(x)
    for i, t in enumerate(x):
        out[i] = t * t + 3 * t - 2
    return out


def kernel(x):
    out = np.empty(x.size, dtype=x.dtype)
    for i in range(x.size):
        out[i] = x[i] * (x[i] + 3) - 2
    return out


def solve2(x, repeats):
    fn = njit(kernel)
    begin = perf_counter_ns()
    out = fn(x)
    first = perf_counter_ns() - begin
    times = []
    for _ in range(repeats):
        begin = perf_counter_ns()
        out = fn(x)
        times.append(perf_counter_ns() - begin)
    return fn, out, first, times


def solve3(x):
    fn = njit(kernel)
    return fn, fn(x)
