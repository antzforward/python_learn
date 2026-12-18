import numpy as np
from scipy.optimize import least_squares


def solve1(x, a, b, hold):
    table = np.column_stack((x, a * x + b))
    return table[~hold], table[hold]


def solve2(x, y, bounds):
    result = least_squares(lambda v: v[0] * x - y, [np.mean(bounds)], bounds=bounds, gtol=1e-13)
    return result.x[0], result.fun, result.success, result.status


def solve3(y, initial, extra):
    def residual(v):
        a, b = v
        return [a * b - y] + ([] if extra is None else [a - extra])

    fit = least_squares(
        residual, initial, bounds=(1e-12, np.inf), gtol=1e-13, xtol=1e-13, ftol=1e-13
    )
    a, b = fit.x
    return np.array([a, b, fit.fun @ fit.fun, a + 2 * b])
