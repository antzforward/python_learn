import numpy as np
from grading import require
from PIL import Image


def verify(actual, ref, label):
    require(
        isinstance(actual, np.ndarray) and actual.dtype == ref.dtype and actual.shape == ref.shape,
        f"{label}: shape or dtype",
    )
    require(np.allclose(actual, ref, atol=1e-12, rtol=0), f"{label}: channel or numeric mismatch")


def check(answer, level, variant, seed, tmp):
    rows = [
        [(17, 0, 40, 0), (0, 0, 0, 0), (10, 11, 128, 255)],
        [(255, 0, 0, 128), (0, 255, 128, 64), (0, 0, 255, 255)],
    ]
    if variant:
        rows.append([(1, 2, 3, 1), (seed % 256, 28, 190, 207), (0, 11, 250, 254)])
        rows[0].reverse()
    raw = np.asarray(rows, np.uint8)
    image = Image.fromarray(raw)
    alpha = raw[..., 3].astype(float) / 255.0
    if level == 1:
        rgb, a, m = answer.solve1(image)
        verify(rgb, raw[..., :3], "RGB")
        verify(a, alpha, "alpha")
        verify(m, (alpha == 0) & (raw[..., :3].max(axis=-1) > 0), "transparent colors")
        require(
            not any(np.shares_memory(i, j) for i, j in [(rgb, a), (rgb, m), (a, m)]),
            "shared outputs",
        )
    else:

        def decode(x):
            return x / 255 / 12.92 if x <= 10 else ((x / 255 + 0.055) / 1.055) ** 2.4

        linear = np.asarray(
            [
                [[decode(c) * a / 255 for c in (r, g, b)] + [a / 255] for r, g, b, a in line]
                for line in rows
            ]
        )
        if level == 2:
            verify(answer.solve2(image), linear, "premultiplied")
        else:
            for i, bg in enumerate([(0, 0, 0), (0.002, 0.17, 0.8), (0.9, 0.35, 0.07)]):
                path = tmp / f"composite-{i}.png"
                ref = linear[..., :3] + np.outer(1 - alpha, bg).reshape(linear.shape[:2] + (3,))
                verify(answer.solve3(image, bg, path), ref, "linear RGB")
                require(path.is_file(), "missing output")

                def code(v):
                    return round(
                        255 * (12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055)
                    )

                expected = np.asarray(
                    [[[code(c) for c in pixel] for pixel in row] for row in ref], np.uint8
                )
                with Image.open(path) as png:
                    require(png.format == "PNG" and png.mode == "RGB", "PNG mode")
                    verify(np.asarray(png), expected, "display RGB")
    require(np.array_equal(np.asarray(image), raw), "input changed")


QUIZ = [
    [
        "RGB=(10,0,0)，Alpha=0，mask 值为几？用 1 或 0。",
        1,
        "透明像素仍可能保存颜色。",
        "指出应保留的原始通道。",
    ],
    [
        "直通线性红为 1，覆盖率 0.25，预乘后红为多少？",
        0.25,
        "覆盖率只乘一次。",
        "说明 Alpha 处理与 RGB 的区别。",
    ],
    ["完全透明红覆盖在线性蓝底上，最终蓝分量？", 1, "注意目标是线性结果。", "如何查出二次编码？"],
]

MUTANTS = [
    (1, "np.any(rgb != 0, axis=-1)", "np.all(rgb!=0,axis=-1)"),
    (2, "linear * alpha[..., None]", "linear*alpha[...,None]**2"),
    (3, "np.rint(coded * 255)", "np.rint(final*255)"),
]
