import numpy as np
import pandas as pd

KEY = ["lesson", "sample", "device", "repeat"]


def solve1(path):
    return pd.read_csv(
        path,
        keep_default_na=False,
        dtype={
            "lesson": str,
            "sample": str,
            "device": str,
            "unit": str,
            "repeat": "int64",
            "value": "float64",
        },
    )


def solve2(reference, measured):
    left = reference.set_index(KEY)["value"]
    right = measured.set_index(KEY)["value"]
    return list((right - left).sort_index().items())


def solve3(reference, measured):
    left = reference.set_index(KEY)
    right = measured.set_index(KEY)
    dup = set(left.index[left.index.duplicated()]) | set(right.index[right.index.duplicated()])
    issues = []
    for k in sorted(set(left.index) | set(right.index)):
        if k in dup:
            code = "DUP"
        elif k not in left.index:
            code = "EXTRA"
        elif k not in right.index:
            code = "MISSING"
        elif left.loc[[k], "unit"].iat[0] != right.loc[[k], "unit"].iat[0]:
            code = "UNIT"
        elif not all(np.isfinite(t.loc[[k], "value"].iat[0]) for t in (left, right)):
            code = "NONFINITE"
        else:
            continue
        issues.append((k, code))
    return issues
