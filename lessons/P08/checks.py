import numpy as np
from grading import require


def vector(got, ref, name):
    require(
        isinstance(got, np.ndarray) and got.dtype == np.float64 and got.shape == ref.shape,
        f"{name}: expected float64 {ref.shape}",
    )
    require(np.allclose(got, ref, atol=1e-10, rtol=0), f"{name}: expected {ref} got {got}")


def check(answer, level, variant, seed, tmp):
    k = seed % 4 + 2 if variant else 2
    A = np.array([[k, 1, 0], [0, -1 if variant else 1, 2], [1, 0, 3]], float)
    if abs(np.linalg.det(A)) < 0.5:
        A[1, 1] = -3
    B = np.array([[1, 3, 1], [-2, 4, 1], [1, 0.5, 0]], float)
    a = np.array([2, -1, k], float)
    b = np.array([1, 3, 2], float)
    if level == 1:
        for m, n, u, v in [(A, B, a, b), (B, A, b, a)]:
            elem, dot, prod, cross = answer.solve1(m.copy(), n.copy(), u.copy(), v.copy())
            vector(elem, np.multiply(m, n), "elementwise")
            require(np.ndim(dot) == 0 and dot == sum(x * y for x, y in zip(u, v)), "inner product")
            vector(prod, np.einsum("ij,jk->ik", m, n), "matrix")
            vector(
                cross,
                np.array([u[i - 2] * v[i - 1] - u[i - 1] * v[i - 2] for i in range(3)]),
                "cross",
            )
    elif level == 2:
        mat = np.eye(4)
        mat[:3, :3] = A
        mat[:3, 3] = [5, 7, -3]
        for size in (0, 4, 7):
            xyz = np.arange(size * 3, dtype=float).reshape(size, 3) - 2
            w = (np.arange(size) % 2).astype(float)
            ref = np.zeros_like(xyz)
            for i, j in np.ndindex(xyz.shape):
                ref[i, j] = sum(x * y for x, y in zip(xyz[i], A[j])) + mat[j, 3] * w[i]
            vector(answer.solve2(mat.copy(), xyz, w), ref, "affine")
    else:
        for m in (A, np.diag([1.0, 2.0, 3.0]), np.diag([-2.0, 1.0, 4.0])):
            original = np.cross(a, b)
            n, ok = answer.solve3(m.copy(), original)
            require(bool(ok), "invertible")
            ref = np.cross(m @ a, m @ b) * np.sign(np.linalg.det(m))
            vector(n, ref / np.linalg.norm(ref), "orientation or inverse transpose")
            require(abs(n @ (m @ a)) < 1e-10 and abs(n @ (m @ b)) < 1e-10, "not perpendicular")
        n, ok = answer.solve3(np.diag([1.0, 0.0, 2.0]), a)
        require(not ok, "singular")
        vector(n, np.zeros(3), "invalid result")


QUIZ = [
    ["+X 与 +Y 的右手叉积 Z 分量？", 1, "检查运算方向。", "矩阵积与逐项乘法怎样区分？"],
    ["纯平移 12 米，方向向量 X 分量改变量？", 0, "确认齐次分量。", "行批次如何对应列向量约定？"],
    [
        "同一个三维变换把 Y 轴压成零，能否唯一求逆？是 1 否 0。",
        0,
        "考虑退化。",
        "说明方向与绕序的区别。",
    ],
]

MUTANTS = [
    (1, "A @ B", "B@A"),
    (2, "xyz, w))", "xyz,np.ones_like(w)))"),
    (3, "np.linalg.solve(linear.T, normal)", "linear@normal"),
]
