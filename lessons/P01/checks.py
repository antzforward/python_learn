from grading import require


def check(answer, level, variant, seed, tmp):
    shared = [2 + seed % 23 if variant else 1, 2, 3]
    vertices = [shared, shared[:], shared, [-4, 5, 6]]
    if variant:
        vertices.reverse()
    saved = [r[:] for r in vertices]
    if level == 1:
        for i in range(4):
            for j in range(4):
                expected = (saved[i] == saved[j], id(vertices[i]) == id(vertices[j]))
                got = answer.solve1(vertices, i, j)
                require(
                    isinstance(got, tuple)
                    and all(type(x) is bool for x in got)
                    and got == expected,
                    f"identity pair {i},{j}: expected {expected}, got {got}",
                )
    else:
        frames = [vertices, vertices] if variant else [vertices, [[9, 8, 7]]]
        expected = [[list(row) for row in part] for part in frames]
        if level == 2:
            require(answer.solve2([]) == [], "empty copy")
            got = [answer.solve2(part) for part in frames]
        else:
            f, i, k = (1, 1, 2) if variant else (0, 0, 1)
            expected[f][i][k] = -107
            got = answer.solve3(frames, f, i, k, -107)
        require(type(got) is list and got == expected, "changed wrong frame, order or axis")
        rows = [r for part in got for r in part]
        src = [r for part in frames for r in part]
        require(all(type(v) is list for v in [*got, *rows]), "not editable")
        require(
            len(set(map(id, got))) == len(frames)
            and not set(map(id, got)).intersection(map(id, frames)),
            "frame alias",
        )
        require(
            len(set(map(id, rows))) == len(rows)
            and not set(map(id, rows)).intersection(map(id, src)),
            "row alias",
        )
        got[0][0][0] = -109
    require(vertices == saved, "source changed")


QUIZ = [
    [
        "两个新建的 [1] 列表是否为同一对象？是 1 否 0。",
        0,
        "分开比较值和身份。",
        "说明哪些输入共享一行。",
    ],
    [
        "五条记录都引用同一个顶点时，输出需要几条独立可写的行？",
        5,
        "每条输出需要独立修改。",
        "指出复制发生的层次。",
    ],
    [
        "新快照修改一个坐标后，旧帧改了几个坐标？",
        0,
        "核对跨帧别名。",
        "举例说明只复制外层为何不够。",
    ],
]

MUTANTS = [
    (1, "vertices[i] is vertices[j]", "vertices[i] == vertices[j]"),
    (2, "return [row.copy() for row in vertices]", "return vertices[:]"),
    (3, "result[frame][index][axis]", "result[frame][index][(axis+1)%3]"),
]
