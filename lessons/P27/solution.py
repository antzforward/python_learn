import json
from collections import Counter
from pathlib import Path

import networkx as nx


def solve1(registry, name):
    def register(fn):
        if name in registry:
            raise ValueError(name)
        registry[name] = fn
        return fn

    return register


def scan(folder, extended):
    rows = []
    messages = set()
    for f in folder.glob("*.json"):
        try:
            rows.append((f.name, json.loads(f.read_text(encoding="utf8"))))
        except (UnicodeDecodeError, json.JSONDecodeError):
            messages.add(f"{f.name} BAD")
    count = Counter(rec["id"] for _, rec in rows)
    graph = nx.DiGraph()
    for filename, row in rows:
        if min(row["width"], row["height"]) <= 0:
            messages.add(f"{filename} SIZE")
        if row["format"] not in {"R32F", "RGBA8"}:
            messages.add(f"{filename} FORMAT")
        if any(v not in count for v in row["refs"]):
            messages.add(f"{filename} REF")
        if extended:
            u = row["id"]
            if count[u] > 1:
                messages.add(f"{filename} DUP")
            else:
                graph.add_node(u)
                graph.add_edges_from((u, v) for v in row["refs"] if count[v] == 1)
    cyclic = set(nx.nodes_with_selfloops(graph))
    for group in nx.strongly_connected_components(graph):
        if len(group) > 1:
            cyclic.update(group)
    for filename, row in rows:
        if row["id"] in cyclic:
            messages.add(f"{filename} CYCLE")
    return int(bool(messages)), sorted(messages)


def solve2(argv):
    status, lines = scan(Path(argv[0]), False)
    for line in lines:
        print(line)
    return status


def solve3(folder):
    return scan(folder, True)


if __name__ == "__main__":
    import sys

    sys.exit(solve2(sys.argv[1:]))
