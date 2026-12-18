from dataclasses import FrozenInstanceError, asdict, is_dataclass
from types import MappingProxyType, SimpleNamespace

from grading import require


def check(answer, level, variant, seed, tmp):
    values = {
        "width": 9 + seed % 5 if variant else 5,
        "height": 3,
        "unit": "cm" if variant else "m",
        "flip": variant,
        "tag": 0,
    }
    if level == 1:
        obj = answer.solve1(**values)
        require(
            is_dataclass(obj) and not isinstance(obj, type) and asdict(obj) == values,
            "dataclass fields",
        )
        same = answer.solve1(**values)
        other = answer.solve1(**{**values, "flip": not variant})
        require(obj == same and obj != other, "field equality")
        try:
            obj.width = 1
        except FrozenInstanceError:
            return
        require(False, "width must be frozen")
    elif level == 2:
        rev = dict(reversed(list(values.items())))
        rev["note"] = 99
        for src in [rev, MappingProxyType(rev), SimpleNamespace(**rev)]:
            got = answer.solve2(src)
            require(
                got == tuple(values.values()) and type(got[4]) is int and type(got[3]) is bool,
                "normalization",
            )
    else:
        require(answer.solve3(values.copy()) is None, "valid zero tag")
        for k in values:
            partial = values.copy()
            del partial[k]
            require(answer.solve3(partial) == ("missing", k), f"missing {k}")
        for name, wrong in [
            ("tag", False),
            ("width", True),
            ("flip", 1),
            ("unit", None),
            ("height", 0.5),
        ]:
            require(answer.solve3({**values, name: wrong}) == ("type", name), f"type {name}")
        for name, wrong in [("width", 0), ("height", -2), ("tag", -1), ("unit", "mm")]:
            require(answer.solve3({**values, name: wrong}) == ("range", name), f"range {name}")
        require(answer.solve3({"width": 0}) == ("range", "width"), "first invalid field")


QUIZ = [
    [
        "只改变非忽略的 flip，两份同类记录还相等吗？是 1 否 0。",
        0,
        "核对字段相等性。",
        "指出不可变记录的边界。",
    ],
    ["另有两个无关字段，输出元组长度？", 5, "键顺序由契约决定。", "验证只读映射。"],
    ["tag 为 0，其余合法，共多少处错误？", 0, "有效零值。", "说明 bool 与 int 的判定顺序。"],
]

MUTANTS = [
    (1, "@dataclass(frozen=True)", "@dataclass(frozen=False)"),
    (2, "for name in FIELDS", "for name in reversed(FIELDS)"),
    (3, 'name == "tag" and value < 0', 'name=="tag" and value<=0'),
]
