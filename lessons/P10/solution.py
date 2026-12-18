import numpy as np
from matplotlib.figure import Figure


def new_axes():
    fig = Figure()
    return fig, fig.subplots()


def draw(h, W, D, flip):
    fig, ax = new_axes()
    ax.imshow(
        h,
        origin="upper" if flip else "lower",
        extent=(0, W, 0, D),
        aspect="equal",
        interpolation="nearest",
    )
    return fig, ax


def solve1(h, W, D):
    return draw(h, W, D, False)[0]


def overlays(h, field, W, D, levels, flip):
    fig, ax = draw(h, W, D, flip)
    rows, cols = h.shape
    x = (np.arange(cols) + 0.5) * W / cols
    z = (np.arange(rows) + 0.5) * D / rows
    if flip:
        z = z[::-1]
    X, Z = np.meshgrid(x, z)
    ax.quiver(X, Z, field[..., 0], field[..., 1], angles="xy", scale_units="xy", scale=1)
    ax.contour(X, Z, h, levels=levels)
    return fig


def solve2(h, field, W, D, levels):
    return overlays(h, field, W, D, levels, False)


def solve3(h, field, W, D, levels, flip):
    return overlays(h, field, W, D, levels, flip)
