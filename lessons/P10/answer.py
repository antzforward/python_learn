from matplotlib.figure import Figure


def new_axes():
    fig = Figure()
    return fig, fig.subplots()


def solve1(h, W, D):
    raise NotImplementedError


def solve2(h, field, W, D, levels):
    raise NotImplementedError


def solve3(h, field, W, D, levels, flip):
    raise NotImplementedError
