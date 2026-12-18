import numpy as np
from scipy.integrate import solve_ivp


def solve1(initial, omega, gamma):
    x, v = initial
    return np.array([v, -gamma * v - omega**2 * x, (v * v + omega**2 * x * x) / 2])


def dynamics(w, g):
    return lambda t, r: (r[1], -w * w * r[0] - g * r[1])


def solve2(initial, omega, gamma, times):
    rhs = dynamics(omega, gamma)
    approx = np.empty((len(times), 2))
    approx[0] = initial
    for j, step in enumerate(np.diff(times)):
        prev = approx[j]
        approx[j + 1] = prev + step * np.asarray(rhs(times[j], prev))
    result = solve_ivp(rhs, (0, times[-1]), initial, t_eval=times, rtol=1e-11, atol=1e-13)
    return approx, result.y.T


def solve3(initial, omega, gamma, times):
    result = solve_ivp(
        dynamics(omega, gamma),
        (0.0, times[-1]),
        initial,
        method="DOP853",
        dense_output=True,
        rtol=1e-10,
        atol=1e-12,
    )
    x, v = result.sol(times)
    energy = 0.5 * (v * v + omega**2 * x * x)
    phase = np.arctan2(-v / omega, x)
    return np.column_stack((x, v, energy, phase)), len(result.t) - 1
