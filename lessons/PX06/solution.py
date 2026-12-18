def solve1(vertices):
    return [(i, (x, -z, y)) for i, (x, y, z) in vertices]


def solve2(vertices, faces, uv, api):
    points = solve1(vertices)
    ids = {i: k for k, (i, _) in enumerate(points)}
    indices = [tuple(ids[i] for i in f) for f in faces]
    corners = [p for face in uv for p in face]
    return api.build(points, indices, corners)


def solve3(mesh, path, api):
    api.write(mesh, path)
    pts, polys, uv = api.extract(api.read(path))
    offset = 0
    corners = []
    for poly in polys:
        corners.append(tuple(uv[offset : offset + len(poly)]))
        offset += len(poly)
    return dict(pts), [tuple(pts[i][0] for i in f) for f in polys], corners
