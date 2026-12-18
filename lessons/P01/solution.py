def solve1(vertices, i, j):
    return vertices[i] == vertices[j], vertices[i] is vertices[j]


def solve2(vertices):
    return [row.copy() for row in vertices]


def solve3(frames, frame, index, axis, value):
    result = [[row[:] for row in part] for part in frames]
    result[frame][index][axis] = value
    return result
