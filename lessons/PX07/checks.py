import json
import os
import random

from grading import require

contract = bool(os.getenv("LEARN_CONTRACT"))
if not contract:
    import hou
EVIDENCE = {"host": "contract only" if contract else hou.applicationVersionString()}
QUIZ = [
    ("一张三角面和一张四边面合计几个面角？", 7, "按图元计数。", "指出属性域。"),
    (
        "两个三角面共享两点且没有其他重合，共几个不同点？",
        4,
        "共享几何位置。",
        "说明为什么角 UV 可不同。",
    ),
    (
        "面角数依次 4、3、4，第三面从第几个角开始？从 0 编号。",
        7,
        "以先前角数累加。",
        "验证实际回读对象。",
    ),
]
MUTANTS = [
    (
        1,
        "    return len(ids), sum(map(len, faces)), len(faces)\n",
        "    return len(ids), len(ids), len(faces)\n",
    ),
    (
        2,
        "    return api.create(points, indices, [v for f in uv for v in f], materials)\n",
        "    return api.create(points, indices, [v for f in uv for v in reversed(f)], materials)\n",
    ),
    (3, "        start += len(poly)\n", "        start += 3\n"),
]


class GeometryAPI:
    def __init__(self):
        self.loaded = None
        self.observed = False
        self.created = 0

    def create(self, points, indices, uv, materials):
        self.created += 1
        if contract:
            return (points, indices, uv, materials)
        geo = hou.Geometry()
        tag = geo.addAttrib(hou.attribType.Point, "source_id", 0)
        tex = geo.addAttrib(hou.attribType.Vertex, "uv", (0.0, 0.0, 0.0))
        mat = geo.addAttrib(hou.attribType.Prim, "material_id", 0)
        table = []
        for i, xyz in points:
            point = geo.createPoint()
            point.setPosition(xyz)
            point.setAttribValue(tag, i)
            table.append(point)
        stream = iter(uv)
        for face, material in zip(indices, materials):
            poly = geo.createPolygon()
            poly.setAttribValue(mat, material)
            for index in face:
                poly.addVertex(table[index]).setAttribValue(tex, (*next(stream), 0.0))
        return geo

    def records(self, g):
        self.observed = self.loaded is not None and g is self.loaded
        if contract:
            pts, polys, uv, mat = g
            return (
                [(i, tuple(v)) for i, v in pts],
                [tuple(f) for f in polys],
                [tuple(v) for v in uv],
                mat,
            )
        points = [(p.intAttribValue("source_id"), tuple(p.position())) for p in g.points()]
        ids = []
        uv = []
        mats = []
        for face in g.prims():
            ids.append(tuple(v.point().number() for v in face.vertices()))
            uv.extend(tuple(v.attribValue("uv"))[:2] for v in face.vertices())
            mats.append(face.intAttribValue("material_id"))
        return points, ids, uv, mats

    def write(self, g, path):
        if contract:
            path.write_text(json.dumps(g), encoding="utf8")
        else:
            g.saveToFile(str(path))

    def read(self, path):
        if contract:
            self.loaded = json.loads(path.read_text(encoding="utf8"))
        else:
            self.loaded = hou.Geometry()
            self.loaded.loadFromFile(str(path))
        return self.loaded


def check(answer, level, variant, seed, tmp):
    pts = [
        (31, (0.0, 0.0, 0.0)),
        (11, (1.0, 0.0, 0.0)),
        (47, (1.0, 1.0, 0.0)),
        (26, (0.0, 1.0, 0.0)),
        (71, (2.0, 0.0, 0.0)),
    ]
    faces = [(31, 11, 47, 26), (11, 71, 47)]
    uv = [((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)), ((0.0, 0.5), (1.0, 0.5), (0.0, 1.0))]
    mats = [5, 2]
    if variant:
        pts.append((53, (-1.0, 0.0, 1.0)))
        random.Random(seed).shuffle(pts)
        faces.append((26, 47, 71))
        uv.append(((0.0, 0.25), (0.25, 0.75), (1.0, 0.0)))
        mats.append(5)
    ids = [i for i, v in pts]
    api = GeometryAPI()
    indices = [tuple(ids.index(i) for i in f) for f in faces]
    flat = [pt for f in uv for pt in f]
    if level == 1:
        require(
            answer.solve1(ids, faces, uv, mats) == (len(ids), len(flat), len(faces)),
            "attribute domain",
        )
        try:
            answer.solve1([i for i in ids if i != 31], faces, uv, mats)
        except ValueError:
            require(True, "invalid ID")
        else:
            require(False, "unknown point accepted")
    elif level == 2:
        g = answer.solve2(pts, faces, uv, mats, api)
        require(
            api.created == 1 and api.records(g) == (pts, indices, flat, mats),
            "point index or vertex UV",
        )
    else:
        g = api.create(pts, indices, flat, mats)
        path = tmp / "course.bgeo.sc"
        result = answer.solve3(g, path, api)
        require(path.is_file() and api.observed, "file or object identity")
        require(result == list(zip(mats, faces, uv)), "material or seam")
