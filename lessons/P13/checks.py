from fractions import Fraction

import sympy as sp
from grading import require


def exact_value(value, ref):
    require(
        isinstance(value, sp.Expr) and not value.has(sp.Float) and sp.simplify(value - ref) == 0,
        f"exact expected {ref}, got {value}",
    )


def approx(value, ref, digits):
    require(isinstance(value, sp.Float) and value.is_finite, "expected finite SymPy Float")
    require(value._prec >= 3.3 * digits, "insufficient precision")
    delta = abs(sp.Rational(value) - ref)
    require(
        delta <= sp.Rational(1, 10 ** (digits - 2)) * abs(ref),
        f"precision mismatch at {digits} digits",
    )


def check(answer, level, variant, seed, tmp):
    digits = 55 if variant else 32
    samples = (
        [(1, 3), (13, -7)] if not variant else [(-1, 7), (19, 11), (10**20 + 1 + seed % 31, 10**20)]
    )
    if level == 1:
        for p, q in samples:
            for pos in (True, False):
                r, f, x = answer.solve1(p, q, digits, pos)
                ref = sp.Rational(Fraction(p, q))
                exact_value(r, ref)
                approx(f, ref, digits)
                require(
                    isinstance(x, sp.Symbol)
                    and x.name == "x"
                    and x.is_real is True
                    and x.is_positive is (True if pos else None),
                    "symbol assumptions",
                )
    elif level == 2:
        x = sp.Symbol("x", real=True)
        for p, q in samples + [(0, 1), (1, 1)]:
            a = Fraction(p, q)
            for expr, ref in [
                (x * x - 2 * x + 1, (a - 1) ** 2),
                (sp.Piecewise((x + 2, x < 0), (x**2 + 3, True)), a + 2 if a < 0 else a * a + 3),
            ]:
                r, f = answer.solve2(expr, x, p, q, digits)
                exact_value(r, sp.Rational(ref))
                if ref:
                    approx(f, sp.Rational(ref), digits)
                else:
                    require(f == 0, "zero after substitution")
    else:
        for p, q in samples + [(0, 1), (2, 2), (-4, 3), (1, 2)]:
            for mode in ("real", "positive"):
                got = answer.solve3(p, q, mode)
                a = Fraction(p, q)
                if a == 1 or (mode == "positive" and a <= 0):
                    require(got is None, f"{mode}, {a} is outside domain")
                else:
                    exact_value(got, sp.Rational(abs(a) if a < 0 else a * a))


QUIZ = [
    ["1/3 与 2/3 精确相加的结果？", 1, "检查分数表示。", "说明精度在何处建立。"],
    ["(x−1)² 在 x=1 处的值？", 0, "先代入再检查。", "大数相减会怎样隐藏输入误差？"],
    ["positive 模式下 0 是否可用？是 1 否 0。", 0, "检查端点。", "分别列出假设和函数定义限制。"],
]
MUTANTS = [
    [1, "    return r, r.evalf(digits), x\n", "    return r, r.evalf(12), x\n"],
    [2, "    return exact, exact.evalf(digits)\n", "    return exact, exact.evalf(12)\n"],
    [
        3,
        '    if x == 1 or (mode == "positive" and x <= 0):\n',
        '    if x == 1 or (mode == "positive" and x < 0):\n',
    ],
]
