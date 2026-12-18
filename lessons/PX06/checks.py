import json
import os
import random

from grading import require

contract = bool(os.getenv("LEARN_CONTRACT"))
if not contract:
    import bpy
EVIDENCE = {"host": "contract only" if contract else bpy.app.version_string}
QUIZ = [
    ("源正 Z 单位向量变换后 Y 分量？", -1, "检查手性。", "说明 ID 是否等于数组下标。"),
    ("两个三角面共享一条边，共有几个面角？", 6, "区分共享点与角。", "核对两侧 UV。"),
    (
        "若四个点中两个位置重合但 ID 不同，应该保留几个点？",
        4,
        "身份不能按位置去重。",
        "检查实际重新加载的对象。",
    ),
]
MUTANTS = [
    (
        1,
        "    return [(i, (x, -z, y)) for i, (x, y, z) in vertices]\n",
        "    return [(i, (x, z, y)) for i, (x, y, z) in vertices]\n",
    ),
    (
        2,
        "    corners = [p for face in uv for p in face]\n",
        "    corners = [p for face in uv for p in reversed(face)]\n",
    ),
    (3, "        offset += len(poly)\n", "        offset += 0\n"),
]


class Adapter:
    def __init__(self):
        self.log = []
        self.loaded = None
        self.observed = False

    def build(self, points, indices, corner_uv):
        self.log.append("build")
        if contract:
            return (points, indices, corner_uv)
        mesh = bpy.data.meshes.new("CourseSurface")
        mesh.from_pydata([v for i, v in points], [], indices)
        mesh.update()
        tags = mesh.attributes.new("source_id", "INT", "POINT")
        for item, (i, v) in zip(tags.data, points):
            item.value = i
        layer = mesh.uv_layers.new(name="UVMap")
        for item, uv in zip(layer.data, corner_uv):
            item.uv = uv
        return mesh

    def extract(self, mesh):
        self.log.append("extract")
        self.observed = self.loaded is not None and mesh is self.loaded
        if contract:
            pts, polys, uv = mesh
            return (
                [(i, tuple(p)) for i, p in pts],
                [tuple(f) for f in polys],
                [tuple(x) for x in uv],
            )
        tags = mesh.attributes["source_id"].data
        pts = [(tags[v.index].value, tuple(v.co)) for v in mesh.vertices]
        return (
            pts,
            [tuple(f.vertices) for f in mesh.polygons],
            [tuple(x.uv) for x in mesh.uv_layers[0].data],
        )

    def write(self, mesh, path):
        self.log.append("write")
        if contract:
            path.write_text(json.dumps(mesh), encoding="utf8")
        else:
            bpy.data.libraries.write(str(path), {mesh}, fake_user=True)

    def read(self, path):
        self.log.append("read")
        if contract:
            self.loaded = json.loads(path.read_text(encoding="utf8"))
            return self.loaded
        with bpy.data.libraries.load(str(path), link=False) as (src, dst):
            dst.meshes = list(src.meshes)
        self.loaded = dst.meshes[0]
        return self.loaded


def check(answer, level, variant, seed, tmp):
    ids = [9, 32, 7, 15, 42]
    target = {
        9: (0.0, 0.0, 0.0),
        32: (1.0, 0.0, 0.0),
        7: (1.0, 2.0, 0.25),
        15: (0.0, 1.0, 0.5),
        42: (0.0, 0.0, 0.0),
    }
    if variant:
        random.Random(seed).shuffle(ids)
        target[7] = (-0.5, 3.0, 1.25)
    vertices = [(i, (x, z, -y)) for i in ids for x, y, z in [target[i]]]
    points = [(i, target[i]) for i in ids]
    faces = [(9, 32, 7), (9, 7, 15)]
    uv = [((0.0, 0.0), (1.0, 0.0), (1.0, 1.0)), ((0.25, 0.5), (0.75, 0.25), (0.0, 1.0))]
    if variant:
        faces.append((9, 32, 7, 15))
        uv.append(((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)))
        faces.reverse()
        uv.reverse()
    indices = [tuple(ids.index(i) for i in face) for face in faces]
    corners = [pair for group in uv for pair in group]
    api = Adapter()
    if level == 1:
        require(answer.solve1(vertices) == points, "orientation or ID")
    elif level == 2:
        mesh = answer.solve2(vertices, faces, uv, api)
        require(api.log == ["build"], "expected one mesh")
        require(api.extract(mesh) == (points, indices, corners), "mesh or corner UV")
    else:
        mesh = api.build(points, indices, corners)
        path = tmp / "surface.blend"
        result = answer.solve3(mesh, path, api)
        require(
            api.log == ["build", "write", "read", "extract"] and path.is_file() and api.observed,
            "missing round trip",
        )
        require(result == (target, faces, uv), "restored IDs or seam")
