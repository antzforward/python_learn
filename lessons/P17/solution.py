import numpy as np
from scipy import integrate


def solve1(coeff, a, b, n):
    dx = (b - a) / n
    x = a + (np.arange(n) + 0.5) * dx
    return np.array([np.polyval(coeff, x).sum() * dx, dx])


def solve2(f, a, b, n):
    counter = 0

    def counted(x):
        nonlocal counter
        counter += np.size(x)
        return f(x)

    fixed = integrate.fixed_quad(counted, a, b, n=n)[0]
    fixed_count = counter
    adaptive = integrate.quad(counted, a, b, epsabs=1e-10, epsrel=1e-10)[0]
    return np.array([fixed, adaptive, fixed_count, counter - fixed_count])


def solve3(f, a, b, center, width, truth):
    default = integrate.quad(f, a, b)[0]
    breaks = [x for x in (center - 8 * width, center, center + 8 * width) if a < x < b]
    value, err = integrate.quad(f, a, b, points=breaks, epsabs=1e-12)
    return np.array([default, value, err, abs(value - truth)])
