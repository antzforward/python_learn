import numpy as np
from grading import require
from scipy import sparse


def verify(value, ref, tag, tol=1e-9):
    expected = np.asarray(ref)
    require(
        isinstance(value, np.ndarray) and value.shape == expected.shape,
        f"{tag}: expected shape {expected.shape}",
    )
    require(
        np.isfinite(value).all() and np.allclose(value, expected, rtol=tol, atol=tol),
        f"{tag}: expected {expected.ravel()[:5]}, got {value.ravel()[:5]}",
    )


def operator_test(op, exact):
    require(sparse.issparse(op) and op.format == "csr", "expected CSR matrix")
    verify(op.toarray(), exact, "operator")


def check(answer, level, variant, seed, tmp):
    if level == 1:
        for n, h in [(1, 0.25), (3, 0.5)] if not variant else [(2, 2.0), (5 + seed % 5, 0.125)]:
            G = np.diff(np.pad(np.eye(n), ((1, 1), (0, 0))), axis=0) / h
            operator_test(answer.solve1(n, h), G.T @ G)
        return
    for nx, nz, W, D in (
        [(5, 3, 3.0, 1.0), (3, 4, 2.0, 3.0)]
        if not variant
        else [(4, 7, 2.0, 1.0), (6 + seed % 3, 5, 1.5, 3.0)]
    ):
        if level == 2:
            for w, h in ((nx, nz), (1, nz), (nx, 1)):
                boundary = (1.0, -1.0, 0.75, 2.0)
                vals = np.arange(h * w).reshape(h, w).astype(float) / 3
                original = vals.copy()
                mat = np.zeros((w * h, w * h))
                b = vals.ravel().copy()
                for r, c in np.ndindex(h, w):
                    i = r * w + c
                    for j, (dr, dc) in enumerate(((0, -1), (0, 1), (-1, 0), (1, 0))):
                        weight = ((w + 1) / W if dc else (h + 1) / D) ** 2
                        mat[i, i] += weight
                        if 0 <= r + dr < h and 0 <= c + dc < w:
                            mat[i, (r + dr) * w + c + dc] -= weight
                        else:
                            b[i] += boundary[j] * weight
                op, load, u = answer.solve2(vals, W, D, boundary)
                verify(vals, original, "read-only rhs")
                operator_test(op, mat)
                verify(load, b, "boundary contributions")
                verify(u, np.linalg.solve(mat, b).reshape(h, w), "interior")
        else:

            def exact_discrete(w, h, W=W, D=D):
                # Sine mode is an eigenvector of the discrete operator.
                z, x = np.indices((h, w)) + 1
                u = np.sin(np.pi * x / (w + 1)) * np.sin(2 * np.pi * z / (h + 1))
                eig = (
                    4 * ((w + 1) / W * np.sin(np.pi / (2 * w + 2))) ** 2
                    + 4 * ((h + 1) / D * np.sin(np.pi / (h + 1))) ** 2
                )
                d = u * ((np.pi / W) ** 2 + (2 * np.pi / D) ** 2) / eig
                return d, np.max(np.abs(d - u))

            u, diag = answer.solve3(nx, nz, W, D)
            coarse, e0 = exact_discrete(nx, nz)
            _, e1 = exact_discrete(2 * nx + 1, 2 * nz + 1)
            verify(u, coarse, "discrete solution")
            verify(diag, [0.0, 0.0, e0, e1], "residual vs discretization error", 1e-8)
            require(np.all(diag >= 0) and diag[3] < diag[2], "error did not decrease")


QUIZ = [
    ["长度 4，内部点数 3，边界也取样，间距？", 1, "数间隔。", "说明符号约定。"],
    ["5 列 3 行的内部点共有多少未知数？", 15, "边界已知。", "指出窄网格如何合并两侧边界。"],
    [
        "3 个内部点，保持端点并加倍区间数，新内部点数？",
        7,
        "不要将点数直接乘二。",
        "说明解析误差和代回残差的区别。",
    ],
]
MUTANTS = [
    [
        1,
        '    return sparse.diags([-1.0, 2.0, -1.0], [-1, 0, 1], shape=(n, n), format="csr") / dx**2\n',
        '    return sparse.diags([-1.0, 2.0, -1.0], [-1, 0, 1], shape=(n, n), format="csr") / dx\n',
    ],
    [2, "    b[:, 0] += left / dx**2\n", "    b[:, 0] += right / dx**2\n"],
    [
        3,
        "    _fine, r1, e1 = measure(2 * nx + 1, 2 * nz + 1)\n",
        "    _fine, r1, e1 = measure(2 * nx, 2 * nz)\n",
    ],
]
