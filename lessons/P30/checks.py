from grading import require

QUIZ = [
    ["预热两次、正式五次，报告样本数？", 5, "预热不计入统计。", "说明超差值怎样记录。"],
    ["21 个升序值 1 到 21，最近秩 P95？", 20, "核对索引起点。", "检查原始绘图数据和坐标。"],
    [
        "同设备的提交时间和完整时间能否直接排名？能为 1，否则 0。",
        0,
        "核对测量范围。",
        "说明同步与预热边界。",
    ],
]
MUTANTS = [
    [1, 'kept = [r for r in rows if not r["warm"]]', "kept=rows"],
    [2, "times[ceil(0.95 * n) - 1]", "times[-1]"],
    [3, 'any(r["scope"] != "complete" for r in rows)', "False"],
]

import random

import numpy as np
from matplotlib.figure import Figure


def check(answer, level, variant, seed, tmp):
    rng = random.Random(seed)
    n = 21 if variant else 4

    def series(device, method, scope, offset):
        data = []
        for j in range(n + 1):
            v = 1000 if j == 0 else offset + j
            err = 7 if j == 0 else ((-1) ** j) * (0.125 if level != 2 else (j + offset) / 64)
            data.append(
                {
                    "device": device,
                    "method": method,
                    "scope": scope,
                    "time_ms": v,
                    "warm": (j == 0),
                    "sample": 3 * j,
                    "truth": j * 2.0,
                    "value": j * 2.0 + err,
                }
            )
        return data

    a = series("gpu", "A", "complete", 2)
    b = series("gpu", "B", "complete", 1 if variant else 2)
    if level == 1:
        a[1]["value"] -= 1
        if variant:
            a[-1]["value"] += 2
        rng.shuffle(a)
        got = answer.solve1(a, 0.125)
        require(got == (n, [3, n * 3] if variant else [3]), "warm-up, absolute error or boundary")
    elif level == 2:
        rows = a + b + series("gpu", "A", "submit", 0) + series("cpu", "A", "complete", 8)
        rng.shuffle(rows)
        stats, fig = answer.solve2(rows)
        require(isinstance(fig, Figure) and len(fig.axes) == 1, "missing figure")
        ax = fig.axes[0]
        require(ax.get_xlabel() == "sample" and ax.get_ylabel() == "abs_error", "axis semantics")
        labels = {line.get_label(): line for line in ax.lines}
        require(len(stats) == len(labels) == len(ax.lines) == 4, "mixed groups")
        for key, offset in [
            (("gpu", "A", "complete"), 2),
            (("gpu", "B", "complete"), 1 if variant else 2),
            (("gpu", "A", "submit"), 0),
            (("cpu", "A", "complete"), 8),
        ]:
            name = "/".join(key)
            require(key in stats and name in labels, "wrong key")
            expect = (n, offset + (n + 1) / 2, offset + (20 if n == 21 else 4))
            require(stats[key] == expect, f"{key} expected {expect}")
            require(
                np.array_equal(labels[name].get_xdata(), np.arange(1, n + 1) * 3),
                "sample alignment",
            )
            require(
                np.array_equal(labels[name].get_ydata(), (np.arange(1, n + 1) + offset) / 64),
                "error plot",
            )
        fig.clear()
    else:
        rows = a + b
        rng.shuffle(rows)
        require(
            answer.solve3(rows, 0.125) == (["B", "A"] if variant else ["A", "B"]), "tie or sort"
        )
        for field, value in [("device", "cpu"), ("scope", "submit"), ("value", 100)]:
            wrong = [dict(x) for x in a + b]
            wrong[-1][field] = value
            require(answer.solve3(wrong, 0.125) is None, "must reject " + field)
        require(answer.solve3(a + b[:-1], 0.125) is None, "unmatched IDs")
        wrong = [dict(x) for x in a + b]
        wrong[-1]["truth"] += 1
        wrong[-1]["value"] += 1
        require(
            answer.solve3(wrong, 0.125) is None,
            "different truth despite acceptable individual errors",
        )
        require(answer.solve3(a, 0.125) is None, "single method")
