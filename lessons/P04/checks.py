import json
from contextlib import chdir

import pytest
from grading import require


def check(answer, level, variant, seed, tmp):
    base = tmp / "中文 测试"
    base.mkdir()
    path = base / "index.json"
    records = [
        {"id": f"label-{i}", "file": f"样本 {i}.txt", "expected": f"帧 {seed % 19 + i}\n"}
        for i in ([4, 0, 2] if variant else [1, 2])
    ]
    for r in records:
        (base / r["file"]).write_bytes(r["expected"].encode())

    def write(samples, version=1):
        path.write_text(
            json.dumps({"version": version, "samples": samples}, ensure_ascii=False),
            encoding="utf8",
        )

    write(records)
    if variant and level == 1:
        (base / records[0]["file"]).write_text("不同于清单的实际文本", encoding="utf8")
    actual = [(r["id"], (base / r["file"]).read_text(encoding="utf8")) for r in records]
    saved = {f: f.read_bytes() for f in base.iterdir()}
    other = tmp / "elsewhere"
    other.mkdir()
    with chdir(other):
        if level == 1:
            got = answer.solve1(path)
            require(got == actual, "label, content or order")
        elif level == 2:
            got = answer.solve2(path)
            require(isinstance(got, list) and len(got) == len(records), "case count")
            for item, r in zip(got, records):
                require(
                    isinstance(item, type(pytest.param(1)))
                    and item.id == r["id"]
                    and item.values == (base / r["file"], r["expected"])
                    and not item.marks,
                    "pytest id or values",
                )
        else:
            require(answer.solve3(path) == ("ok", None), "valid manifest")
            write(records, 2)
            require(answer.solve3(path) == ("version", 2), "unsupported version")
            write(
                [
                    {**records[0], "expected": "wrong"},
                    {"id": "missing", "file": "none", "expected": ""},
                ]
            )
            require(answer.solve3(path) == ("value", records[0]["id"]), "first mismatch")
            write([{"id": "missing", "file": "none", "expected": ""}])
            require(answer.solve3(path) == ("file", "missing"), "missing file")
            broken = '{\n  "version": 1,\n  "samples": ['
            path.write_bytes(broken.encode())
            require(answer.solve3(path) == ("json", (3, 15)), "line and column of truncated JSON")
            write(records)
    require({f: f.read_bytes() for f in base.iterdir()} == saved, "input changed")
    require(not list(other.iterdir()), "unexpected output in current directory")


QUIZ = [
    ["两个清单目录各有同名文件，应区分几个路径？", 2, "文件相对清单目录。", "检查不同 cwd。"],
    ["清单含三行相同文本且 ID 不同，应生成几项参数？", 3, "保持逐记录身份。", "核对测试 ID。"],
    ["JSON 的第一个字符所在的列号？", 1, "记录解析错误位置。", "区分解析失败和回归值错误。"],
]

MUTANTS = [
    (1, '(r["id"], (manifest.parent', '(r["file"],(manifest.parent'),
    (2, 'id=r["id"]', 'id=r["file"]'),
    (3, 'return "json", (error.lineno, error.colno)', 'return "json",(error.lineno,1)'),
]
