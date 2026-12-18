import numpy as np
from PIL import Image


def solve1(image):
    raw = np.asarray(image)
    rgb = raw[..., :3].copy()
    alpha = raw[..., 3] / 255.0
    return rgb, alpha, (alpha == 0) & np.any(rgb != 0, axis=-1)


def solve2(image):
    rgb, alpha, _ = solve1(image)
    c = rgb / 255.0
    linear = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return np.concatenate([linear * alpha[..., None], alpha[..., None]], axis=-1)


def solve3(image, background, path):
    src = solve2(image)
    final = src[..., :3] + (1 - src[..., 3:]) * np.asarray(background)
    coded = np.where(final <= 0.0031308, 12.92 * final, 1.055 * final ** (1 / 2.4) - 0.055)
    Image.fromarray(np.rint(coded * 255).astype(np.uint8)).save(path)
    return final
