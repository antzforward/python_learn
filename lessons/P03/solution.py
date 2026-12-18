from collections.abc import Mapping
from dataclasses import dataclass

FIELDS = ("width", "height", "unit", "flip", "tag")


@dataclass(frozen=True)
class ImageSpec:
    width: int
    height: int
    unit: str
    flip: bool
    tag: int


def solve1(width, height, unit, flip, tag):
    return ImageSpec(width, height, unit, flip, tag)


def solve2(source):
    return tuple(
        source[name] if isinstance(source, Mapping) else getattr(source, name) for name in FIELDS
    )


def solve3(source):
    for name, kind in zip(FIELDS, (int, int, str, bool, int)):
        if name not in source:
            return "missing", name
        value = source[name]
        if type(value) is not kind:
            return "type", name
        if name in ("width", "height") and value < 1:
            return "range", name
        if name == "unit" and value not in ("m", "cm"):
            return "range", name
        if name == "tag" and value < 0:
            return "range", name
    return None
