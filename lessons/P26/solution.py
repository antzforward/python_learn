import itertools

import networkx as nx


def solve1(edges, path):
    weights = {(a, b): w for a, b, w in edges}
    try:
        return sum(weights[a, b] for a, b in itertools.pairwise(path))
    except KeyError:
        return None


def solve2(nodes, edges, start, end):
    graph = nx.DiGraph()
    graph.add_nodes_from(nodes)
    graph.add_weighted_edges_from(edges)
    try:
        return nx.single_source_dijkstra(graph, start, end)
    except nx.NetworkXNoPath:
        return None


def solve3(nodes, deps):
    graph = nx.DiGraph()
    graph.add_nodes_from(nodes)
    graph.add_edges_from(deps)
    try:
        return list(nx.topological_sort(graph))
    except nx.NetworkXUnfeasible:
        return None
