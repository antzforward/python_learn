import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq


def arc(a, b, u):
    return quad(lambda x: np.hypot(a, 2 * b * x), 0, u, epsabs=1e-12)[0]


def solve1(a, b, nodes):
    return np.array([arc(a, b, x) for x in nodes])


def solve2(a, b, nodes, lengths, distances):
    d = np.clip(distances, 0, lengths[-1])
    table = np.interp(d, lengths, nodes)
    roots = [
        0.0
        if x <= 0
        else 1.0
        if x >= lengths[-1]
        else brentq(lambda u, x=x: arc(a, b, u) - x, 0, 1)
        for x in d
    ]
    return np.column_stack([table, roots])


def solve3(L, power, distances):
    d = np.clip(distances, 0, L)
    t = (d / L) ** (1 / power)
    u = np.where(t <= 0.5, 0.5 * t, 0.5 * (1 + t))
    x = L * np.where(u < 0.25, 2 * u, np.where(u > 0.75, 2 * u - 1, 0.5)) ** power
    return np.column_stack([u, x])
