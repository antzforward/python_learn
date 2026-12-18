import numpy as np
import sympy as sp


def solve1(expr, axis):
    return sp.diff(expr, axis)


def evaluate(expr, variables, values):
    named = {s.name: s for s in variables}
    parts = (expr, sp.diff(expr, named["x"]), sp.diff(expr, named["t"]))
    func = sp.lambdify(variables, parts, modules="numpy")
    shape = np.broadcast_shapes(*(np.shape(v) for v in values))
    return np.stack([np.broadcast_to(r, shape) for r in func(*values)], axis=-1).astype(np.float64)


def solve2(x, t, a, k, w):
    u, v = sp.symbols("x t", real=True)
    return evaluate(a * sp.sin(k * u - w * v), (u, v), (x, t))


def solve3(expr, order, values):
    return evaluate(expr, order, values)
