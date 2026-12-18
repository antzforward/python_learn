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
    n = 11 if variant else 7
    tag = 0.25 * (1 + seed % 7) if variant else 1.0
    t = np.arange(n) / n
    ks = np.arange(n)
    ks[ks > n // 2] -= n
    for waves in [{-2: 1j * tag}, {0: 2 - 0.75j, 1: 0.25j, 3: tag - 0.5j, -1: -0.25 + 1j}]:

        def curve(u, limit=n, waves=waves):
            return sum(
                (a * np.exp(2j * np.pi * f * u) for f, a in waves.items() if abs(f) <= limit),
                start=np.zeros_like(u, dtype=complex),
            )

        samples = curve(t)
        if level == 1:
            for period in (2.0, 0.5):
                freq, c = answer.solve1(samples.copy(), period)
                verify(freq, ks / period, "physical frequency")
                verify(c, [waves.get(f, 0) for f in ks], "normalized coefficients")
        elif level == 2:
            for limit in (0, 1, 2, n // 2):
                z, error = answer.solve2(samples.copy(), limit)
                verify(z, curve(t, limit), "preserved modes")
                energy = sum(abs(a) ** 2 for f, a in waves.items() if abs(f) > limit)
                require(
                    np.isclose(error, np.sqrt(energy), atol=1e-10, rtol=1e-9), "RMS versus energy"
                )
        else:
            query = np.array([0.125, -0.25, 0.43, 1.125])
            for direction, shift, delta in [(1, 0.0, 2j), (1, 0.25, 0j), (-1, 0.3, -1 + 0.125j)]:
                c, z = answer.solve3(samples.copy(), direction, shift, delta, query.copy())
                y = curve(direction * t + shift) + delta
                ref = np.array([sum(y * np.exp(-2j * np.pi * k * t)) / n for k in ks])
                verify(c, ref, "reparameterized spectrum")
                verify(z, curve(direction * query + shift) + delta, "off-grid")


QUIZ = [
    ["每圈负两转，周期长 4，物理频率？", -0.5, "保留符号。", "指出归一化发生处。"],
    ["保留 −2 到 2 频率，含直流，共几个槽？", 5, "两侧都要计入。", "核对 RMS 量纲。"],
    ["平移 +3i，直流系数虚部增量？", 3, "区分平移与时移。", "说明反向后带符号频率的对应。"],
]
MUTANTS = [
    [
        1,
        "    return fft.fftfreq(n, d=period / n), fft.fft(samples) / n\n",
        "    return fft.fftfreq(n, d=1 / n), fft.fft(samples) / n\n",
    ],
    [2, "    filtered[np.abs(k) > limit] = 0\n", "    filtered[k > limit] = 0\n"],
    [3, "    c *= np.exp(2j * np.pi * k * shift)\n", "    c *= np.exp(-2j * np.pi * k * shift)\n"],
]
