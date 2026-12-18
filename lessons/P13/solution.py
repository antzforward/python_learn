import sympy as sp


def solve1(p, q, digits, positive):
    r = sp.Rational(p, q)
    x = sp.Symbol("x", positive=True) if positive else sp.Symbol("x", real=True)
    return r, r.evalf(digits), x


def solve2(expr, x, p, q, digits):
    exact = expr.subs(x, sp.Rational(p, q))
    return exact, exact.evalf(digits)


def solve3(p, q, mode):
    x = sp.Rational(p, q)
    if x == 1 or (mode == "positive" and x <= 0):
        return None
    return -x if x < 0 else x**2
