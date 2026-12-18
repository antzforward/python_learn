from grading import require

QUIZ = [
    ["单向边 1→2 能否直接走 2→1？1 能，0 不能。", 0, "核对方向。", "指出零代价与缺边的区别。"],
    [
        "直达费用为 5，另一条路两段费用分别为 1 和 2，最低费用？",
        3,
        "比较权重和。",
        "检查同价最优路径是否都能通过。",
    ],
    ["含一条自环时有几个完整拓扑序？", 0, "局部循环会阻止完整排序。", "举一个多解的依赖图。"],
]
MUTANTS = [
    [1, "weights[a, b]", "weights[b,a]"],
    [
        2,
        "return nx.single_source_dijkstra(graph, start, end)",
        "return nx.single_source_dijkstra(graph,start,end,weight=None)",
    ],
    [3, "list(nx.topological_sort(graph))", "list(reversed(list(nx.topological_sort(graph))))"],
]

import itertools
import random


def check(answer, level, variant, seed, tmp):
    rng = random.Random(seed)
    nodes = rng.sample(range(100), 6) if variant else list(range(6))
    a, b, c, d, e, f = nodes
    t = rng.randrange(2, 9) if variant else 3
    edges = [(a, d, 3 * t), (a, b, 0), (b, d, t), (a, c, 1), (c, d, t - 1), (e, a, 2)]
    if variant:
        rng.shuffle(edges)
    table = {(u, v): w for u, v, w in edges}
    if level == 1:
        for path, expect in [([e, a, b, d], 2 + t), ([d, b], None), ([a, b], 0), ([a], 0)]:
            require(answer.solve1(edges.copy(), path.copy()) == expect, f"path {path}")
    elif level == 2:
        for start, end, cost in [(a, d, t), (e, d, t + 2), (f, a, None), (a, a, 0), (d, a, None)]:
            result = answer.solve2(nodes.copy(), edges.copy(), start, end)
            if cost is None:
                require(result is None, "unreachable")
                continue
            require(isinstance(result, tuple) and len(result) == 2, "need cost and path")
            weight, path = result
            require(
                weight == cost
                and isinstance(path, list)
                and path
                and path[0] == start
                and path[-1] == end,
                "cost or endpoints",
            )
            hops = list(itertools.pairwise(path))
            require(
                all(h in table for h in hops) and sum(table[h] for h in hops) == cost,
                "illegal path",
            )
    else:
        for deps in [[(c, a), (d, a), (a, b)], [], [(c, a), (a, b), (e, f), (f, e)], [(b, b)]]:
            result = answer.solve3(nodes.copy(), deps.copy())
            if (f, e) in deps or (b, b) in deps:
                require(result is None, "cycle")
            else:
                require(
                    isinstance(result, list)
                    and len(result) == len(nodes)
                    and set(result) == set(nodes),
                    "task coverage",
                )
                require(all(result.index(u) < result.index(v) for u, v in deps), "dependency order")
