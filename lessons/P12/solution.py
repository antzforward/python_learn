import json

import numpy as np
from PIL import Image


def solve1(spec, sampling):
    w, h = spec["shape"]
    width, depth = spec["metres"]
    a, b, c, s = spec["field"]

    def positions(size):
        return (
            np.linspace(0.0, 1.0, size)
            if sampling == "endpoints"
            else (np.arange(size) + 0.5) / size
        )

    x = positions(w) * width
    z = positions(h) * depth
    z = (z[::-1] if spec["flip"] else z)[:, None]
    return (a * x + b * z + c * x * z + s * spec["frame"]).astype(np.float32)


def solve2(spec, directory):
    data = solve1(spec, "endpoints")
    np.save(directory / "height.npy", data)
    pixels = np.rint(np.clip((data.astype(float) + 8) * 255 / 16, 0, 255)).astype(np.uint8)
    Image.fromarray(pixels).save(directory / "preview.png")
    metadata = dict(spec, sampling="endpoints", dtype="float32")
    (directory / "manifest.json").write_text(json.dumps(metadata), encoding="utf8")


def solve3(directory, points):
    spec = json.loads((directory / "manifest.json").read_text(encoding="utf8"))
    h = np.load(directory / "height.npy", allow_pickle=False).astype(np.float64)
    if spec["flip"]:
        h = h[::-1]
    height, width = h.shape
    result = []
    for x, z in np.asarray(points, dtype=float):
        along = [np.interp(x, np.linspace(0, spec["metres"][0], width), row) for row in h]
        result.append(np.interp(z, np.linspace(0, spec["metres"][1], height), along))
    return np.asarray(result, dtype=np.float64)
