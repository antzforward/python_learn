import json
from statistics import median

import numpy as np
from PIL import Image

TRACK = "height"


def solve1(folder, spec):
    n = spec["width"]
    a = spec["gain"]
    b = spec["offset"]
    if spec["kind"] == "height":
        x = np.linspace(0, 4, n)
        z = np.linspace(0, 2, spec["height"])
        values = a * x**2 + 3 * z[:, None] + b
    else:
        u = np.sqrt(np.linspace(0, 1, n))
        values = np.column_stack((a * u**2, 2 * a * u**2 + b))
    (folder / "spec.json").write_text(json.dumps(spec), encoding="utf8")
    np.save(folder / "values.npy", values, allow_pickle=False)


def solve2(folder, rows):
    ref = np.load(folder / "values.npy", allow_pickle=False)
    flat = ref.ravel()
    errors = {r["id"]: abs(r["value"] - flat[r["id"]]) for r in rows}
    first = min((k for k, v in errors.items() if v > 1e-6), default=None)
    result = {
        "count": len(flat),
        "first_bad": first,
        "max_error": float(max(errors.values())),
        "median_ms": median(r["complete_ms"] for r in rows),
    }
    Image.fromarray(np.rint(np.clip(ref * 10, 0, 255)).astype(np.uint8)).save(
        folder / "preview.png"
    )
    (folder / "report.json").write_text(json.dumps(result), encoding="utf8")
    return result


def solve3(folder):
    spec = json.loads((folder / "spec.json").read_text(encoding="utf8"))
    arr = np.load(folder / "values.npy", allow_pickle=False)
    w, h = spec["width"], spec["height"]
    curve = spec["kind"] == "curve"
    if arr.shape != ((w, 2) if curve else (h, w)):
        return "SHAPE", None
    if arr.dtype != np.float64:
        return "DTYPE", None
    for i, value in enumerate(arr.flat):
        if curve:
            j, k = divmod(i, 2)
            x = spec["gain"] * j / (w - 1)
            expected = x if k == 0 else 2 * x + spec["offset"]
        else:
            y, x = divmod(i, w)
            expected = 16 * spec["gain"] * x * x / (w - 1) ** 2 + 6 * y / (h - 1) + spec["offset"]
        if not np.isfinite(value) or abs(value - expected) > 1e-10:
            return "DATA", i
    return "OK", None
