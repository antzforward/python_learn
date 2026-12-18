import numpy as np
from matplotlib.figure import Figure


def solve1(x, y):
    fig = Figure()
    ax = fig.subplots()
    ax.plot(x, y, label="height")
    ax.set(xlabel="t (s)", ylabel="h (m)")
    return fig


def solve2(x, reference, a, b):
    fig = Figure()
    overview, errors = fig.subplots(2, 1)
    for line in (reference, a, b):
        overview.plot(x, line)
    for line in (a, b):
        errors.plot(x, line - reference)
    errors.set_ylabel("error (m)")
    return fig


def solve3(x, y, path):
    ok = np.isfinite(y)
    fig = solve1(x, np.where(ok, y, np.nan))
    fig.savefig(path, format="png")
    return fig, np.flatnonzero(ok).tolist()
