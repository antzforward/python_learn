def solve1(ids, faces, uv, materials):
    if any(i not in ids for f in faces for i in f):
        raise ValueError("unknown point")
    return len(ids), sum(map(len, faces)), len(faces)


def solve2(points, faces, uv, materials, api):
    position = {i: k for k, (i, _) in enumerate(points)}
    indices = [tuple(position[i] for i in f) for f in faces]
    return api.create(points, indices, [v for f in uv for v in f], materials)


def solve3(geometry, path, api):
    api.write(geometry, path)
    points, indices, uv, mats = api.records(api.read(path))
    start = 0
    result = []
    for poly, mat in zip(indices, mats):
        f = tuple(points[i][0] for i in poly)
        result.append((mat, f, tuple(uv[start : start + len(poly)])))
        start += len(poly)
    return result
