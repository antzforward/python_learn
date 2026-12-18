import numpy as np


def solve1(x, frame, point, channel):
    return x * frame[:, None, None] * point[None, :, None] * channel


def solve2(x, ids, mask):
    return np.broadcast_to(ids, mask.shape)[mask], x[mask]


def solve3(x, eps):
    lengths = np.linalg.norm(x, axis=-1)
    valid = lengths > eps
    output = np.zeros_like(x)
    np.divide(x, lengths[..., None], out=output, where=valid[..., None])
    return output, valid
