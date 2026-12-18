from time import perf_counter_ns

import numpy as np
import taichi as ti


@ti.kernel
def advance(
    p: ti.types.ndarray(dtype=ti.f32, ndim=2),
    out: ti.types.ndarray(dtype=ti.f32, ndim=2),
    dt: ti.f32,
):
    for i in range(p.shape[0]):
        out[i, 0] = p[i, 0] + dt * p[i, 1]
        out[i, 1] = p[i, 1]


@ti.kernel
def sweep(a: ti.types.ndarray(dtype=ti.f32, ndim=2), b: ti.types.ndarray(dtype=ti.f32, ndim=2)):
    for y, x in a:
        w = a.shape[1]
        b[y, x] = 0.5 * a[y, x] + 0.25 * (a[y, (x + w - 1) % w] + a[y, (x + 1) % w])


def solve1(particles, dt):
    out = np.empty_like(particles)
    advance(particles, out, dt)
    return out


def solve2(grid, steps):
    a, b = grid.copy(), np.empty_like(grid)
    for _ in range(steps):
        sweep(a, b)
        a, b = b, a
    return a, b


def solve3(grid, steps):
    solve2(grid, 1)
    ti.sync()
    start = perf_counter_ns()
    y = solve2(grid, steps)[0]
    ti.sync()
    elapsed = perf_counter_ns() - start
    return y, elapsed, "cuda" if ti.lang.impl.current_cfg().arch == ti.cuda else "cpu"
