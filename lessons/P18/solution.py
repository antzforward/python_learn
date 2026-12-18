import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator


def solve1(x, y, z):
    return np.interp(z, x, y)


def solve2(x, y, z):
    q = np.clip(z, x[0], x[-1])
    return np.column_stack((np.interp(q, x, y), CubicSpline(x, y)(q), PchipInterpolator(x, y)(q)))


def solve3(x, y, n):
    grid = np.r_[np.linspace(x[:-1], x[1:], n, endpoint=False, axis=1).ravel(), x[-1]]
    curves = solve2(x, y, grid)
    violation = np.maximum(curves - y.max(), y.min() - curves)
    overshoot = np.maximum(0, violation.max(axis=0))
    drop = np.maximum(0, -np.diff(curves, axis=0).min(axis=0))
    return np.column_stack((overshoot, drop))
