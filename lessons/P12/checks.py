import copy
import json

import numpy as np
from grading import require
from PIL import Image


def expected(spec, centers):
    w, h = spec["shape"]
    width, depth = spec["metres"]
    a, b, c, s = spec["field"]

    def sample(i, j):
        if spec["flip"]:
            j = h - 1 - j
        x = width * ((i + 0.5) / w if centers else i / (w - 1))
        z = depth * ((j + 0.5) / h if centers else j / (h - 1))
        return (a + c * z) * x + b * z + s * spec["frame"]

    return np.array([[sample(i, j) for i in range(w)] for j in range(h)], np.float32)


def verify(grid, ref):
    require(
        isinstance(grid, np.ndarray)
        and grid.dtype == np.float32
        and grid.flags.c_contiguous
        and grid.shape == ref.shape,
        "layout or dtype",
    )
    require(np.allclose(grid, ref, atol=2e-5, rtol=0), "height samples")


def check(answer, level, variant, seed, tmp):
    sizes = [(5, 3), (9, 5)] if not variant else [(7, 4), (13, 7)]
    for w, h in sizes:
        for flip in (False, True):
            spec = {
                "shape": [w, h],
                "metres": [8, 5] if variant else [4, 2],
                "field": [-0.75, 2, 0.25, -0.5] if variant else [2, -1, 0.125, 0.5],
                "frame": seed % 5 + 2 if variant else 1,
                "flip": flip,
            }
            ref = expected(spec, False)
            folder = tmp / f"图 {w} {int(flip)}"
            folder.mkdir()
            meta = dict(spec, sampling="endpoints", dtype="float32")
            npy = folder / "height.npy"
            png = folder / "preview.png"
            manifest = folder / "manifest.json"
            if level == 1:
                for kind in ("endpoints", "centers"):
                    verify(
                        answer.solve1(copy.deepcopy(spec), kind), expected(spec, kind == "centers")
                    )
            elif level == 2:
                answer.solve2(copy.deepcopy(spec), folder)
                require(
                    {p.name for p in folder.iterdir()}
                    == {"manifest.json", "height.npy", "preview.png"},
                    "unexpected resource files",
                )
                verify(np.load(npy, allow_pickle=False), ref)
                require(json.loads(manifest.read_text("utf8")) == meta, "resource metadata")
                pixels = np.array(
                    [
                        [round(255 * max(0, min(1, (float(v) + 8) / 16))) for v in row]
                        for row in ref
                    ],
                    np.uint8,
                )
                with Image.open(png) as image:
                    require(
                        image.mode == "L"
                        and image.format == "PNG"
                        and np.array_equal(np.asarray(image), pixels),
                        "preview values or orientation",
                    )
            else:
                width, depth = spec["metres"]
                if variant:
                    ref[1, 1] += 1.75
                np.save(npy, ref)
                Image.new("L", (w, h), 42).save(png)
                manifest.write_text(json.dumps(meta), encoding="utf8")
                before = {p.name: p.read_bytes() for p in folder.iterdir()}
                xz = np.array(
                    [
                        [0, 0],
                        [1, 1],
                        [1, 0],
                        [0, 1],
                        [0.25, 0.75],
                        [0.65, 0.21],
                        [1 / (w - 1), 1 - 1 / (h - 1) if flip else 1 / (h - 1)],
                    ],
                    float,
                )

                def value(u, v, w=w, h=h, flip=flip, ref=ref):
                    x = u * (w - 1)
                    y = (1 - v if flip else v) * (h - 1)
                    return sum(
                        float(ref[j, i]) * max(0, 1 - abs(x - i)) * max(0, 1 - abs(y - j))
                        for j in range(h)
                        for i in range(w)
                    )

                target = np.array([value(u, v) for u, v in xz])
                got = answer.solve3(folder, xz * [width, depth])
                require(
                    isinstance(got, np.ndarray)
                    and got.shape == target.shape
                    and got.dtype == np.float64,
                    "query format",
                )
                require(
                    np.allclose(got, target, rtol=0, atol=2e-5),
                    f"world queries: expected {target} got {got}",
                )
                require(
                    {p.name: p.read_bytes() for p in folder.iterdir()} == before,
                    "input files modified",
                )


QUIZ = [
    ["宽 8 米的端点网格，5 列相邻间距是多少米？", 2, "留意区间个数。", "比较中心网格与端点网格。"],
    [
        "宽 5 高 3 的 float32 高度图，原始数据占多少字节？",
        60,
        "不计文件头。",
        "指出预览不可逆的步骤。",
    ],
    [
        "若模拟只改变文件中的一个高度，原场公式的输出是否改变？改变 1，不变 0。",
        0,
        "区分生成规则与实际数据。",
        "说明怎样检出忽略 height.npy 的实现。",
    ],
]

MUTANTS = [
    (1, 'if sampling == "endpoints"', 'if sampling=="centers"'),
    (2, "Image.fromarray(pixels)", "Image.fromarray(pixels[::-1])"),
    (3, "h = h[::-1]", "h=h.copy()"),
]
