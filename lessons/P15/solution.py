import numpy as np


def solve1(P, u, s):
    tangent = np.array(P.diff(u).subs(u, s), dtype=float).reshape(3)
    return np.r_[tangent, np.linalg.norm(tangent)]


def frame(P, u, v, uv):
    J = P.jacobian([u, v]).subs({u: uv[0], v: uv[1]})
    a, b = np.asarray(J, dtype=float).T
    n = np.cross(a, b)
    return a, b, n, np.linalg.norm(n)


def solve2(P, u, v, uv):
    a, b, n, d = frame(P, u, v, uv)
    return np.r_[a, b, n / d, d]


def solve3(P, u, v, uv, flip, eps):
    _, _, n, d = frame(P, u, v, uv)
    if d <= eps:
        return np.array([0.0, 0.0, 0.0, d, 0.0])
    return np.r_[(-n if flip else n) / d, d, 1.0]
