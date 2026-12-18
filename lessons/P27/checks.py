from grading import require

QUIZ = [
    ["登记一个规则而不检查资产时，规则执行次数？", 0, "区分登记和执行。", "说明重复注册如何处理。"],
    ["一个文件的两条引用都丢失，输出几条 REF？", 1, "同类去重。", "核对输出次序和调用者的退出码。"],
    [
        "A 与 B 互相依赖，C 仅依赖 A，环内节点几个？",
        2,
        "跟踪可返回原点的路径。",
        "重跑是否污染源数据？",
    ],
]
MUTANTS = [
    [1, "if name in registry:", "if False:"],
    [
        2,
        "status, lines = scan(Path(argv[0]), False)",
        "status,lines=scan(Path(argv[0]),False)\n    lines=lines[::-1]",
    ],
    [3, "cyclic = set(nx.nodes_with_selfloops(graph))", "cyclic=set()"],
]

import contextlib
import io
import json


def check(answer, level, variant, seed, tmp):
    suffix = str(seed % 1000) if variant else ""
    if level == 1:
        rules = {}
        name = "size" + suffix
        called = []

        def fn(x):
            called.append(x)
            return x

        returned = answer.solve1(rules, name)(fn)
        require(returned is fn and rules.get(name) is fn and not called, "decorator identity")
        x = object()
        require(rules[name](x) is x and len(called) == 1, "diagnostic changed")
        try:
            answer.solve1(rules, name)(lambda x: None)
        except ValueError:
            require(rules[name] is fn, "overwrote old function")
        else:
            require(False, "duplicate accepted")
        return
    root = tmp / ("assets x" + suffix)
    root.mkdir()

    def add(key, id, refs=(), fmt="R32F", w=3, h=5):
        payload = {"id": id, "width": w, "height": h, "format": fmt, "refs": refs}
        (root / f"{key}.json").write_text(json.dumps(payload), encoding="utf8")

    def run(expected):
        original = {f.name: f.read_bytes() for f in root.iterdir()}
        for _ in range(2):
            if level == 2:
                stream = io.StringIO()
                with contextlib.redirect_stdout(stream):
                    status = answer.solve2([str(root)])
                got = status, stream.getvalue().splitlines()
            else:
                got = answer.solve3(root)
            require(
                got == (int(bool(expected)), sorted(expected)),
                f"diagnostics: expected {expected} got {got}",
            )
            require({f.name: f.read_bytes() for f in root.iterdir()} == original, "input mutation")

    add("z", "base" + suffix)
    (root / "skip.txt").write_text("ignore", encoding="utf8")
    run([])
    add("c", "mat", ["missing", "missing2"], "bad", 0 if not variant else 2, -1)
    add("b", "obj", ["base" + suffix])
    errors = ["c.json SIZE", "c.json FORMAT", "c.json REF"]
    if variant:
        add("only_width", "width", w=0)
        add("only_height", "height", h=0)
        add("only_format", "format", fmt="bad")
        add("only_ref", "ref", ["missing"])
        add("valid", "valid", fmt="RGBA8")
        errors += [
            "only_width.json SIZE",
            "only_height.json SIZE",
            "only_format.json FORMAT",
            "only_ref.json REF",
        ]
    if level == 3:
        add("a", "aa", ["bb"])
        add("e", "bb", ["aa"])
        add("t", "tail", ["bb"])
        add("k", "duplicate")
        add("j", "duplicate")
        add("s", "self", ["self"])
        (root / "x.json").write_bytes(b"\xff" if variant else b"{")
        errors += [
            "a.json CYCLE",
            "e.json CYCLE",
            "s.json CYCLE",
            "j.json DUP",
            "k.json DUP",
            "x.json BAD",
        ]
    run(errors)
