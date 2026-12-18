import numpy as np
from scipy import sparse
from scipy.sparse.linalg import spsolve


def solve1(n, dx):
    return sparse.diags([-1.0, 2.0, -1.0], [-1, 0, 1], shape=(n, n), format="csr") / dx**2


def solve2(rhs, W, D, boundary):
    nz, nx = rhs.shape
    dx, dz = W / (nx + 1), D / (nz + 1)
    op = sparse.kronsum(solve1(nx, dx), solve1(nz, dz), format="csr")
    b = rhs.astype(float, copy=True)
    left, right, top, bottom = boundary
    b[:, 0] += left / dx**2
    b[:, -1] += right / dx**2
    b[0, :] += top / dz**2
    b[-1, :] += bottom / dz**2
    return op, b.ravel(), spsolve(op, b.ravel()).reshape(nz, nx)


def solve3(nx, nz, W, D):
    def measure(w, h):
        x = np.arange(1, w + 1) / (w + 1)
        z = np.arange(1, h + 1)[:, None] / (h + 1)
        u = np.sin(np.pi * x) * np.sin(2 * np.pi * z)
        f = ((np.pi / W) ** 2 + (2 * np.pi / D) ** 2) * u
        op, b, v = solve2(f, W, D, (0.0, 0.0, 0.0, 0.0))
        residual = np.max(np.abs(op @ v.ravel() - b))
        return v, residual, np.max(np.abs(v - u))

    coarse, r0, e0 = measure(nx, nz)
    _fine, r1, e1 = measure(2 * nx + 1, 2 * nz + 1)
    return coarse, np.array([r0, r1, e0, e1])
