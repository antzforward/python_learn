import json
import os
import re
import uuid
from pathlib import Path

from grading import require

CONTRACT = os.getenv("LEARN_CONTRACT") == "1"
if not CONTRACT:
    import unreal

    root = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())).resolve()
    if (
        root != Path(os.environ["LEARN_WORK"]).resolve()
        or not (root / "CourseLab.uproject").exists()
    ):
        raise RuntimeError("Only run inside the temporary CourseLab project")
EVIDENCE = {"host": "contract only" if CONTRACT else unreal.SystemLibrary.get_engine_version()}
QUIZ = [
    (
        "同一资产依赖列表中 A 出现三次，清单应保留几次？",
        1,
        "按名称去重。",
        "演示重复资产名如何处理。",
    ),
    ("两个资产都缺 A，缺失引用数？", 2, "分别定位使用者。", "核对没有修改资产。"),
    ("已全部补齐，再次运行应创建几个？", 0, "区分查询和创建。", "给出一次失败后如何恢复。"),
]
MUTANTS = [
    (
        1,
        '        table[name] = tuple(sorted(set(item["depends"])))\n',
        '        table[name] = tuple(sorted(list(item["depends"])))\n',
    ),
    (
        2,
        "    return sorted((owner, key) for owner, deps in records for key in deps if not store.exists(key))\n",
        "    return sorted((owner, key) for owner, deps in records for key in deps if store.exists(key))\n",
    ),
    (3, "    return made, failed\n", "    return failed, made\n"),
]


class Store:
    def __init__(self):
        self.folder = "/Game/Check" + uuid.uuid4().hex
        self.names = set()
        self.calls = []
        self.deny = set()

    def exists(self, name):
        if not CONTRACT:
            return unreal.EditorAssetLibrary.does_asset_exist(self.folder + "/" + name)
        return name in self.names

    def create(self, name):
        require(bool(re.fullmatch("[a-zA-Z][a-zA-Z0-9]*", name)), "invalid test name")
        self.calls.append(name)
        if name in self.deny:
            return False
        require(not self.exists(name), "duplicate creation")
        if not CONTRACT:
            asset = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
                name, self.folder, unreal.Material, unreal.MaterialFactoryNew()
            )
            if not asset or not unreal.EditorAssetLibrary.save_loaded_asset(asset):
                raise RuntimeError("UE material creation/save unavailable")
        self.names.add(name)
        return True


def check(answer, level, variant, seed, tmp):
    suffix = str(seed % 987) if variant else ""
    key = "Ash" + suffix
    data = [
        {"name": "Stone", "depends": [key, "Blue", key]},
        {"name": "Lake", "depends": ["Blue", "Cloud", key]},
    ]
    if variant:
        data.reverse()
        data.append({"name": "Tree", "depends": ["Cloud", "Deep"]})
    records = [("Lake", (key, "Blue", "Cloud")), ("Stone", (key, "Blue"))]
    if variant:
        records.append(("Tree", ("Cloud", "Deep")))
    if level == 1:
        path = tmp / "assets.json"
        path.write_text(json.dumps(data), encoding="utf8")
        require(answer.solve1(path) == records, "sorted dependencies")
        path.write_text(json.dumps(data + data[:1]), encoding="utf8")
        try:
            answer.solve1(path)
        except ValueError:
            require(True, "duplicate rejected")
        else:
            require(False, "duplicate name accepted")
        return
    store = Store()
    store.create("Blue")
    store.calls.clear()
    if level == 2:
        ref = [("Lake", key), ("Lake", "Cloud"), ("Stone", key)]
        if variant:
            ref.extend([("Tree", "Cloud"), ("Tree", "Deep")])
        require(answer.solve2(records, store) == ref, "missing references")
        require(not store.calls, "unexpected write")
    else:
        store.deny = {"Cloud"}
        expected = [key] + (["Deep"] if variant else [])
        require(answer.solve3(records, store) == (expected, ["Cloud"]), "repair result")
        require(store.calls == sorted(expected + ["Cloud"]), "write ordering")
        require(
            all(store.exists(k) for k in expected) and not store.exists("Cloud"), "partial state"
        )
        store.deny.clear()
        store.calls.clear()
        require(
            answer.solve3(records, store) == (["Cloud"], []) and store.calls == ["Cloud"],
            "recovery",
        )
        store.calls.clear()
        require(answer.solve3(records, store) == ([], []) and not store.calls, "idempotence")
        require(store.exists("Cloud"), "asset not saved")
