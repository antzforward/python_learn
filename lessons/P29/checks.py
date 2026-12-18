from grading import require

QUIZ = [
    [
        "sample 为 007，作为字符串应该保留几个字符？",
        3,
        "标识符不是数量。",
        "给出 NA 作为标签的风险。",
    ],
    ["参考值 7、实测 3，要求的差值？", -4, "核对方向。", "展示复合键顺序。"],
    [
        "同一键重复且单位冲突，本题返回几条诊断？",
        1,
        "按优先级报告。",
        "说明为何不能直接 inner join。",
    ],
]
MUTANTS = [
    [1, "keep_default_na=False", "keep_default_na=True"],
    [2, "right - left", "left-right"],
    [3, "set(left.index) | set(right.index)", "set(left.index)&set(right.index)"],
]

import csv
import random

import numpy as np
import pandas as pd


def check(answer, level, variant, seed, tmp):
    keys = ["lesson", "sample", "device", "repeat"]
    columns = keys + ["unit", "value"]
    rng = random.Random(seed)
    tag = "007" if not variant else "00" + str(10 + seed % 36)
    ids = [
        ("P", "1", "cpu", 0),
        ("P", tag, "cpu", 0),
        ("P", tag, "cpu", 1),
        ("P", tag, "gpu", 0),
        ("Q", tag, "gpu", 0),
        ("Q", "NA", "gpu", 1),
    ]
    rows = [(*k, "ms", float(i) + 0.25) for i, k in enumerate(ids)]
    if level == 1:
        path = tmp / "run.csv"
        with path.open("w", encoding="utf8", newline="") as f:
            csv.writer(f).writerows([columns, *rows])
        table = answer.solve1(path)
        require(isinstance(table, pd.DataFrame) and list(table.columns) == columns, "column order")
        require(
            pd.api.types.is_integer_dtype(table["repeat"])
            and pd.api.types.is_float_dtype(table["value"]),
            "wrong dtypes",
        )
        require(list(table.itertuples(index=False, name=None)) == rows, "values/IDs changed")
        return
    diff = {k: (i - 1) * 0.5 for i, k in enumerate(ids)}
    values = [(*k, "ms", i + 0.25 + diff[k]) for i, k in enumerate(ids)]
    if variant:
        rng.shuffle(rows)
        values.reverse()
    if level == 2:
        ref = sorted(diff.items())
        answer_fn = answer.solve2
    else:
        extra = ("A", "NA", "gpu", 0)
        values = [r for r in values if r[:4] != ids[0]]
        values = [
            (*r[:4], "s", r[5])
            if r[:4] == ids[1]
            else (*r[:5], np.inf if variant else np.nan)
            if r[:4] == ids[2]
            else r
            for r in values
        ]
        values.extend([(*ids[3], "s", 9.0), (*extra, "ms", 1.0)])
        ref = [
            (ids[0], "MISSING"),
            (ids[1], "UNIT"),
            (ids[2], "NONFINITE"),
            (ids[3], "DUP"),
            (extra, "EXTRA"),
        ]
        if variant:
            rows.append((*ids[5], "ms", 7.5))
            ref.append((ids[5], "DUP"))
        ref.sort()
        answer_fn = answer.solve3
    a = pd.DataFrame(rows, columns=columns)
    b = pd.DataFrame(values, columns=columns)
    ac, bc = a.copy(), b.copy()
    actual = answer_fn(a, b)
    require(actual == ref, f"expected {ref}, got {actual}")
    require(a.equals(ac) and b.equals(bc), "input mutated")
