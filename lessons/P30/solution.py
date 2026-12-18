from collections import defaultdict
from math import ceil
from statistics import median

from matplotlib.figure import Figure


def solve1(rows, tolerance):
    kept = [r for r in rows if not r["warm"]]
    bad = sorted(r["sample"] for r in kept if abs(r["value"] - r["truth"]) > tolerance)
    return len(kept), bad


def solve2(rows):
    groups = defaultdict(list)
    for r in rows:
        if not r["warm"]:
            groups[(r["device"], r["method"], r["scope"])].append(r)
    fig = Figure()
    ax = fig.subplots()
    ax.set(xlabel="sample", ylabel="abs_error")
    stats = {}
    for key, items in groups.items():
        items.sort(key=lambda r: r["sample"])
        times = sorted(r["time_ms"] for r in items)
        n = len(times)
        stats[key] = (n, median(times), times[ceil(0.95 * n) - 1])
        ax.plot(
            [r["sample"] for r in items],
            [abs(r["value"] - r["truth"]) for r in items],
            label="/".join(key),
        )
    return stats, fig


def solve3(rows, tolerance):
    rows = [r for r in rows if not r["warm"]]
    if len({r["device"] for r in rows}) != 1 or any(r["scope"] != "complete" for r in rows):
        return None
    ids = defaultdict(dict)
    times = defaultdict(list)
    for row in rows:
        if abs(row["value"] - row["truth"]) > tolerance:
            return None
        method = row["method"]
        ids[method][row["sample"]] = row["truth"]
        times[method].append(row["time_ms"])
    if len(times) < 2 or any(v != next(iter(ids.values())) for v in ids.values()):
        return None
    return sorted(times, key=lambda m: (median(times[m]), m))
