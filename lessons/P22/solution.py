import numpy as np
from scipy import fft, ndimage, signal


def solve1(a, k):
    return signal.convolve(a, k, mode="full", method="direct")


def solve2(image, kernel):
    return (
        signal.convolve(image, kernel, mode="full", method="direct"),
        signal.fftconvolve(image, kernel, mode="full"),
    )


def solve3(image, kernel):
    zero = ndimage.convolve(image, kernel, mode="constant", cval=0.0)
    wrap = ndimage.convolve(image, kernel, mode="wrap")
    k = np.zeros_like(image, dtype=float)
    h, w = kernel.shape
    k[:h, :w] = kernel
    k = np.roll(k, (-(h // 2), -(w // 2)), axis=(0, 1))
    freq = fft.ifft2(fft.fft2(image) * fft.fft2(k)).real
    return zero, wrap, freq
