import json


def solve1(path):
    data = json.loads(path.read_text(encoding="utf8"))
    table = {}
    for item in data:
        name = item["name"]
        if name in table:
            raise ValueError(name)
        table[name] = tuple(sorted(set(item["depends"])))
    return sorted(table.items())


def solve2(records, store):
    return sorted((owner, key) for owner, deps in records for key in deps if not store.exists(key))


def solve3(records, store):
    made, failed = [], []
    for name in sorted({key for _, key in solve2(records, store)}):
        if store.create(name):
            made.append(name)
        else:
            failed.append(name)
    return made, failed
