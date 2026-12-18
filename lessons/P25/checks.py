from grading import require

QUIZ = [
    ["同位置、不同 ID 的两个孤立点有几个连通分量？", 2, "核对身份。", "指出保留孤立点的步骤。"],
    ["三角面围成的无向边有几条？", 3, "检查末点回到起点。", "展示共享边的面号顺序。"],
    ["同一顶点在三张面上分配了两种不同 UV，接缝顶点数？", 1, "按顶点去重。", "如何保存绕序？"],
]
MUTANTS = [
    [1, "return graph", "graph.remove_nodes_from(list(nx.isolates(graph)))\n    return graph"],
    [2, "if len(ids) >= 2", "if len(ids)==2"],
    [3, "if len(uvs) > 1", "if len(uvs)>2"],
]

import random

import networkx as nx


def check(answer, level, variant, seed, tmp):
    rng = random.Random(seed)
    a, b, c, d, e, f = sorted(rng.sample(range(2, 100), 6)) if variant else (0, 1, 2, 3, 4, 5)
    v = {k: (k, 0, 1) for k in [a, b, c, d, e, f]}
    v[f] = v[a]
    if level == 1:
        pairs = [(a, b), (b, c), (c, d), (b, a)]
        if variant:
            pairs += [(d, e)]
            pairs.reverse()
        g = answer.solve1(dict(v), list(pairs))
        require(type(g) is nx.Graph and set(g) == set(v), "simple graph / isolated vertex")
        require(all(g.nodes[k].get("pos") == p for k, p in v.items()), "coordinates and ID")
        require({frozenset(x) for x in g.edges} == {frozenset(x) for x in pairs}, "edge set")
    elif level == 2:
        faces = [(30, (a, b, c)), (2, (a, c, d))]
        if variant:
            faces.append((13, (c, e, a)))
            rng.shuffle(faces)
        got = answer.solve2(v, faces)
        ref = (2 if variant else 3, {(a, c): (2, 13, 30) if variant else (2, 30)})
        require(got == ref, f"expected {ref}, got {got}")
    else:
        by_face = {
            12: ((a, (0, 0)), (b, (1, 0)), (c, (1, 1))),
            1: ((c, (1, 1)), (a, (1, 0)), (d, (0, 1))),
        }
        if variant:
            by_face[7] = ((e, (0, 0)), (c, (0, 1)), (f, (1, 1)))
        rows = [(k, i, v, uv) for k, face in by_face.items() for i, (v, uv) in enumerate(face)]
        rng.shuffle(rows)
        got = answer.solve3(rows)
        require(got == (by_face, {a, c} if variant else {a}), "corner order or seam")
