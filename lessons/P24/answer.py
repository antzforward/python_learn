import numpy as np  # noqa: F401
from scipy import sparse  # noqa: F401
from scipy.sparse.linalg import spsolve  # noqa: F401


def solve1(n, dx):
    raise NotImplementedError


def solve2(rhs, W, D, boundary):
    raise NotImplementedError


def solve3(nx, nz, W, D):
    raise NotImplementedError
