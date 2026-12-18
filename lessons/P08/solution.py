import numpy as np


def solve1(A, B, u, v):
    return A * B, u @ v, A @ B, np.cross(u, v)


def solve2(matrix, xyz, w):
    return (np.column_stack((xyz, w)) @ matrix.T)[:, :3]


def solve3(linear, normal):
    try:
        n = np.linalg.solve(linear.T, normal)
    except np.linalg.LinAlgError:
        return np.zeros(3), False
    return n / np.linalg.norm(n), True
