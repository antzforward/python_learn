import json

import pytest


def load(path):
    with path.open("r", encoding="utf8") as stream:
        return json.load(stream)


def solve1(manifest):
    return [
        (r["id"], (manifest.parent / r["file"]).read_text(encoding="utf8"))
        for r in load(manifest)["samples"]
    ]


def solve2(manifest):
    return [
        pytest.param(manifest.parent / r["file"], r["expected"], id=r["id"])
        for r in load(manifest)["samples"]
    ]


def solve3(manifest):
    try:
        obj = load(manifest)
    except json.JSONDecodeError as error:
        return "json", (error.lineno, error.colno)
    if obj["version"] != 1:
        return "version", obj["version"]
    for record in obj["samples"]:
        file = manifest.parent / record["file"]
        if not file.is_file():
            return "file", record["id"]
        if file.read_text(encoding="utf8") != record["expected"]:
            return "value", record["id"]
    return "ok", None
