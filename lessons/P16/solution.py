import numpy as np
import sympy as sp

x, z = sp.symbols("x z", real=True)


def field(coeff):
    a, b, c = coeff
    return sp.Matrix([a * x * x - c * z, b * z * z + c * x])


def solve1(coeff, point):
    matrix = field(coeff).jacobian((x, z))
    return np.array(matrix.subs({x: point[0], z: point[1]}), float)


def edges(coeff, bounds):
    l, b, r, t = bounds
    f, g = field(coeff)

    def ix(v, h):
        return sp.integrate(v.subs(z, h), (x, l, r))

    def iz(v, h):
        return sp.integrate(v.subs(x, h), (z, b, t))

    return np.array(
        [
            [-ix(g, b), ix(f, b)],
            [iz(f, r), iz(g, r)],
            [ix(g, t), -ix(f, t)],
            [-iz(f, l), -iz(g, l)],
        ],
        float,
    )


def solve2(coeff, bounds):
    l, b, r, t = bounds
    f, g = field(coeff)
    div = f.diff(x) + g.diff(z)
    curl = g.diff(x) - f.diff(z)
    area = [float(sp.integrate(v, (x, l, r), (z, b, t))) for v in (div, curl)]
    return np.r_[area, edges(coeff, bounds).sum(0)]


def solve3(coeff, bounds, orientation, outward):
    return edges(coeff, bounds) * np.array([1 if outward else -1, orientation])
