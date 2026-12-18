from grading import require

QUIZ = [
    ["轨迹含两个端点，取 9 个位置有几个间隔？", 8, "查端点约定。", "指出生成公式的单位与形状。"],
    [
        "读回顺序为 5、2、1，5 与 2 出错，首错 ID？",
        2,
        "按 ID 报告。",
        "说明为何预览图不能用作真值。",
    ],
    [
        "全部差值为零但含一项 NaN，可否通过？1 可以、0 不可以。",
        0,
        "检查有限性。",
        "给出没有复用生产代码的证据。",
    ],
]
MUTANTS = [
    [1, "values, allow_pickle=False", "values.astype(np.float32),allow_pickle=False"],
    [2, "first = min(", "first=max("],
    [3, "not np.isfinite(value) or ", ""],
]

import json
import math
import random
import shutil

import numpy as np
from PIL import Image


def oracle(spec):
    w, h = spec["width"], spec["height"]
    a, b = spec["gain"], spec["offset"]
    if spec["kind"] == "curve":
        start = np.array([0.0, b])
        direction = np.array([1.0, 2.0]) / math.sqrt(5)
        return start + np.linspace(0, math.sqrt(5) * a, w)[:, None] * direction
    grid = np.indices((h, w), dtype=float)
    return np.polyval([a, 0, b], grid[1] * 4 / (w - 1)) + grid[0] * 6 / (h - 1)


def check(answer, level, variant, seed, tmp):
    kind = answer.TRACK
    require(kind in ("height", "curve"), "unknown TRACK")
    rng = random.Random(seed)
    specs = (
        [(5, 3, 1.0, 0.0), (9, 5, 0.25, 1.0)]
        if not variant
        else [(7, 4, 2.0, -3.0), (12, 3, 0.625, rng.randint(1, 4) / 4)]
    )
    for index, (w, h, a, b) in enumerate(specs):
        spec = {"kind": kind, "width": w, "height": h, "gain": a, "offset": b}
        values = oracle(spec)
        f = tmp / f"test {index}"
        f.mkdir()
        if level == 1:
            require(answer.solve1(f, spec.copy()) is None, "L1 return value")
            require(
                (f / "spec.json").is_file() and (f / "values.npy").is_file(), "missing input files"
            )
            actual = np.load(f / "values.npy", allow_pickle=False)
            require(json.loads((f / "spec.json").read_text(encoding="utf8")) == spec, "metadata")
            require(
                actual.shape == values.shape
                and actual.dtype == np.float64
                and actual.flags.c_contiguous,
                "layout",
            )
            require(np.allclose(actual, values, rtol=0, atol=1e-10), "samples")
            continue
        (f / "spec.json").write_text(json.dumps(spec), encoding="utf8")
        np.save(f / "values.npy", values, allow_pickle=False)
        if level == 2:
            for damaged in (False, True):
                rows = [
                    {"id": i, "value": float(v), "complete_ms": (i + 1) / 8}
                    for i, v in enumerate(values.flat)
                ]
                if variant:
                    rows[0]["complete_ms"] = 10001.0
                first = rng.randrange(values.size - 1) if variant else 1
                if damaged:
                    rows[first]["value"] += 0.25
                    rows[-1]["value"] -= 2
                rng.shuffle(rows)
                out = answer.solve2(f, rows)
                ref = {
                    "count": values.size,
                    "first_bad": first if damaged else None,
                    "max_error": 2.0 if damaged else 0.0,
                    "median_ms": (values.size + 1) / 16 + (0.125 if variant else 0.0),
                }
                require(isinstance(out, dict) and out.keys() == ref.keys(), "report keys")
                for key, v in ref.items():
                    if key in ("max_error", "median_ms"):
                        require(math.isclose(out[key], v, abs_tol=1e-10, rel_tol=0), key)
                    else:
                        require(out[key] == v, key)
                require(
                    (f / "report.json").is_file() and (f / "preview.png").is_file(),
                    "missing export",
                )
                require(
                    json.loads((f / "report.json").read_text(encoding="utf8")) == out,
                    "report mismatch",
                )
                with Image.open(f / "preview.png") as image:
                    expected = np.array(
                        [[round(min(255, max(0, 10 * v))) for v in row] for row in values]
                    )
                    require(
                        image.mode == "L" and np.array_equal(np.asarray(image), expected), "preview"
                    )
                require(
                    np.array_equal(np.load(f / "values.npy", allow_pickle=False), values),
                    "destructive reporting",
                )
        else:
            folder = tmp / f"复验 数据 {index}"
            shutil.copytree(f, folder)
            changed = values.copy()
            first = rng.randrange(values.size - 1) if variant else 1
            changed.flat[first] += 0.125
            changed.flat[-1] += 1.0
            nan = values.copy()
            nan.flat[-1] = np.nan
            drift = values.copy()
            drift.flat[0] += 5e-11
            for sample, expected in [
                (drift, ("OK", None)),
                (values, ("OK", None)),
                (values.T, ("SHAPE", None)),
                (values.astype(np.float32), ("DTYPE", None)),
                (changed, ("DATA", first)),
                (nan, ("DATA", values.size - 1)),
            ]:
                np.save(folder / "values.npy", sample, allow_pickle=False)
                before = {p.name: p.read_bytes() for p in folder.iterdir()}
                require(answer.solve3(folder) == expected, f"expected {expected}")
                require(
                    {p.name: p.read_bytes() for p in folder.iterdir()} == before,
                    "verification mutated input",
                )
