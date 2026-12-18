import numpy as np
from grading import require


def verify(value, ref, tag, tol=1e-9):
    expected = np.asarray(ref)
    require(
        isinstance(value, np.ndarray) and value.shape == expected.shape,
        f"{tag}: expected shape {expected.shape}",
    )
    require(
        np.isfinite(value).all() and np.allclose(value, expected, rtol=tol, atol=tol),
        f"{tag}: expected {expected.ravel()[:5]}, got {value.ravel()[:5]}",
    )


def check(answer, level, variant, seed, tmp):
    if level == 1:
        for i in [0, 2, 4]:
            a = np.zeros(5)
            a[i] = 1.0
            k = np.array([3.0, 0.0, 1.0, -2.0]) if variant else np.array([1.0, 2.0, -1.0])
            ref = np.zeros(len(a) + len(k) - 1)
            ref[i : i + len(k)] = k
            verify(answer.solve1(a, k), ref, "impulse position")
        return
    h, w = (7, 4) if variant else (4, 6)
    rng = np.random.default_rng(seed if variant else 123)
    k = np.array([[0.0, 1.0, -1.0], [0.25, 0.5, 0.0], [2.0, 0.0, 3.0]])
    if variant:
        k = k[::-1].T.copy()
    for image in [np.eye(h, w), rng.normal(size=(h, w))]:
        full = np.zeros((h + 2, w + 2))
        cyclic = np.zeros((h, w))
        for i, j in np.ndindex(image.shape):
            full[i : i + 3, j : j + 3] += image[i, j] * k
            for y, x in np.ndindex(k.shape):
                cyclic[(i + y - 1) % h, (j + x - 1) % w] += image[i, j] * k[y, x]
        if level == 2:
            direct, frequency = answer.solve2(image.copy(), k.copy())
            verify(direct, full, "direct")
            verify(frequency, full, "linear FFT")
        else:
            plain, repeat, spectrum = answer.solve3(image.copy(), k.copy())
            verify(plain, full[1:-1, 1:-1], "zero")
            verify(repeat, cyclic, "wrap")
            verify(spectrum, cyclic, "periodic FFT")


QUIZ = [
    ["输入长度 7，核长度 3，完整卷积长度？", 9, "包括两侧。", "非对称脉冲如何暴露翻转？"],
    ["宽 8 的图与宽 4 的核，完整结果宽度？", 11, "检查宽度轴。", "指出频域为何需要补零。"],
    ["宽 7，周期延拓的 −1 列映射到下标几？", 6, "处理负偏移。", "如何检查频域核的中心？"],
]
MUTANTS = [
    [
        1,
        '    return signal.convolve(a, k, mode="full", method="direct")\n',
        '    return signal.convolve(a, k[::-1], mode="full", method="direct")\n',
    ],
    [
        2,
        '        signal.fftconvolve(image, kernel, mode="full"),\n',
        '        signal.fftconvolve(image, kernel[::-1], mode="full"),\n',
    ],
    [
        3,
        "    k = np.roll(k, (-(h // 2), -(w // 2)), axis=(0, 1))\n",
        "    k = np.roll(k, (0, 0), axis=(0, 1))\n",
    ],
]
