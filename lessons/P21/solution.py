import numpy as np
from scipy import fft


def solve1(samples, period):
    n = len(samples)
    return fft.fftfreq(n, d=period / n), fft.fft(samples) / n


def solve2(samples, limit):
    n = len(samples)
    k = np.rint(fft.fftfreq(n) * n)
    filtered = fft.fft(samples)
    filtered[np.abs(k) > limit] = 0
    z = fft.ifft(filtered)
    return z, np.sqrt(np.mean(np.abs(z - samples) ** 2))


def solve3(samples, direction, shift, offset, query):
    n = len(samples)
    k = np.rint(fft.fftfreq(n) * n).astype(int)
    c = fft.fft(samples) / n
    c *= np.exp(2j * np.pi * k * shift)
    c = c[(direction * k) % n]
    c[0] += offset
    return c, np.exp(2j * np.pi * np.outer(query, k)) @ c
