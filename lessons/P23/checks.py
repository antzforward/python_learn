import numpy as np
from grading import require
from scipy.integrate import DOP853
from scipy.linalg import expm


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
    systems = [((1.0, 0.0), 2.0, 0.0), ((-0.5, 1.0), 1.5, 0.5)]
    if variant:
        systems = [
            ((0.25, -1.0), 1.0, 2.0),
            ((1.0, 1.0), 1.0, 3.0),
            ((0.75, 1.0), 2 + seed % 5, 0.25),
        ]
    for init, w, g in systems:
        op = np.array([[0, 1.0], [-w * w, -g]])
        if level == 1:
            verify(
                answer.solve1(init, w, g),
                np.r_[op @ init, np.linalg.norm([w * init[0], init[1]]) ** 2 / 2],
                "state derivative",
            )
        elif level == 2:
            for steps in (8, 21):
                t = np.linspace(0, 2, steps + 1)
                e, a = answer.solve2(init, w, g, t.copy())
                mat = np.eye(2) + op * (2 / steps)
                verify(
                    e, [np.linalg.matrix_power(mat, j) @ init for j in range(len(t))], "Euler order"
                )
                verify(a, [expm(op * r) @ init for r in t], "trajectory", 2e-8)
        else:
            counts = []
            probe = DOP853(
                lambda _, s, w=w, g=g: [s[1], -w * w * s[0] - g * s[1]],
                0.0,
                init,
                2.0,
                rtol=1e-10,
                atol=1e-12,
            )
            accepted = 0
            while probe.status == "running":
                probe.step()
                accepted += 1
            if probe.status != "finished":
                raise RuntimeError("DOP853 step-count calibration failed")
            for t in (np.array([0.0, 0.1, 0.45, 1.9, 2.0]), np.linspace(0.0, 2.0, 69)):
                states, n = answer.solve3(init, w, g, t.copy())
                require(
                    isinstance(states, np.ndarray) and states.shape == (len(t), 4),
                    "time and channel shape",
                )
                require(
                    isinstance(n, (int, np.integer)) and n == accepted,
                    f"internal steps: expected {accepted}, got {n}",
                )
                counts.append(n)
                exact = np.array([expm(op * r) @ init for r in t])
                verify(states[:, :2], exact, "time series", 2e-8)
                x, v = exact.T
                verify(
                    states[:, 2],
                    0.5 * np.sum(exact**2 * [w * w, 1], axis=1),
                    "mechanical energy",
                    2e-8,
                )
                phase = np.angle(x - 1j * v / w)
                verify(np.exp(1j * states[:, 3]), np.exp(1j * phase), "wrapped phase", 2e-8)
            require(counts[0] == counts[1], "output count mistaken for solver steps")


QUIZ = [
    ["x=0，速度 2，单位质量机械能？", 2, "初态含速度。", "指明两个状态分量的单位。"],
    ["0 到 1 秒等分成 5 步，含起点有几个状态？", 6, "计入初态。", "指出更新是否混用了新旧值。"],
    [
        "时间序列加密一倍但未改终点和控制参数，内部步数预期差？",
        0,
        "区分查询与积分。",
        "用求解器记录证明返回的步数。",
    ],
]
MUTANTS = [
    [
        1,
        "    return np.array([v, -gamma * v - omega**2 * x, (v * v + omega**2 * x * x) / 2])\n",
        "    return np.array([v, gamma * v - omega**2 * x, (v * v + omega**2 * x * x) / 2])\n",
    ],
    [
        2,
        "        approx[j + 1] = prev + step * np.asarray(rhs(times[j], prev))\n",
        "        approx[j + 1] = prev - step * np.asarray(rhs(times[j], prev))\n",
    ],
    [
        3,
        "    return np.column_stack((x, v, energy, phase)), len(result.t) - 1\n",
        "    return np.column_stack((x, v, energy, phase)), len(times) - 1\n",
    ],
]
