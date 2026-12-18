from collections import defaultdict

import networkx as nx


def solve1(vertices, edges):
    graph = nx.Graph()
    graph.add_nodes_from((i, {"pos": p}) for i, p in vertices.items())
    graph.add_edges_from(edges)
    return graph


def solve2(vertices, faces):
    graph = nx.Graph()
    graph.add_nodes_from(vertices)
    owners = defaultdict(set)
    for face, ids in faces:
        for a, b in zip(ids, ids[1:] + ids[:1]):
            graph.add_edge(a, b)
            owners[tuple(sorted((a, b)))].add(face)
    shared = {edge: tuple(sorted(ids)) for edge, ids in owners.items() if len(ids) >= 2}
    return nx.number_connected_components(graph), shared


def solve3(corners):
    faces = defaultdict(list)
    uv_by_id = defaultdict(set)
    for face, index, v, uv in sorted(corners):
        faces[face].append((v, uv))
        uv_by_id[v].add(uv)
    return {f: tuple(row) for f, row in faces.items()}, {
        i for i, uvs in uv_by_id.items() if len(uvs) > 1
    }
