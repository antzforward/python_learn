import random
import re
from copy import deepcopy
from pathlib import Path

import plotly.io as pio
from grading import require

QUIZ = [
    ("两个设备各有五帧，按设备分组应有几条线？", 2, "一组一条。", "检查 ID 的去向。"),
    ("窗口 [2,4] 包含几个整数帧？", 3, "核对闭区间。", "换成无数据窗口。"),
    ("完全离线 HTML 允许几个外部脚本文件？", 0, "脚本也要随文件交付。", "检查脱网后能否交互。"),
]
MUTANTS = [
    (
        1,
        '            ids=[r["id"] for r in seq],\n',
        '            ids=[r["device"] for r in seq],\n',
    ),
    (
        2,
        '    return solve1([r for r in rows if r["device"] in devices and start <= r["frame"] <= end])\n',
        '    return solve1([r for r in rows if r["device"] in devices and start <= r["frame"] < end])\n',
    ),
    (
        3,
        '    fig.write_html(path, include_plotlyjs=True, full_html=True, div_id="course-plot")\n',
        '    fig.write_html(path, include_plotlyjs="cdn", full_html=True, div_id="course-plot")\n',
    ),
]


def check(answer, level, variant, seed, tmp):
    rng = random.Random(seed)
    rows = [
        {"id": f"{dev}-{i}", "device": dev, "frame": i // 2, "error": (i + len(dev)) / 8}
        for dev in (["gpu", "CPU", "节点甲"] if variant else ["v", "dx"])
        for i in range(10)
    ]
    rng.shuffle(rows)
    before = deepcopy(rows)

    def verify(fig, selected):
        groups = sorted({r["device"] for r in selected})
        require([t.name for t in fig.data] == groups, "device order")
        for t in fig.data:
            require(t.type == "scatter" and t.mode == "lines", "line type")
            expected = sorted(
                (r["frame"], r["id"], r["error"]) for r in selected if r["device"] == t.name
            )
            require(len(t.ids) == len(t.x) == len(t.y) == len(expected), "column sizes")
            require(list(zip(t.x, t.ids, t.y)) == expected, "frame or ID mismatch")

    if level == 1:
        verify(answer.solve1(rows), before)
    elif level == 2:
        devs = {before[0]["device"]}
        verify(
            answer.solve2(rows, devs, 1, 3),
            [r for r in before if r["device"] in devs and 1 <= r["frame"] <= 3],
        )
        verify(answer.solve2(rows, devs, 6, 7), [])
    else:
        path = tmp / "离线 图.html"
        require(Path(answer.solve3(rows, path)) == path and path.is_file(), "HTML missing")
        html = path.read_text("utf8")
        require(not re.search(r"<script\b[^>]*\bsrc\s*=", html, re.IGNORECASE), "external script")
        require(
            'id="course-plot"' in html
            and "Plotly.newPlot" in html
            and "plotly.js v" in html.lower(),
            "inline plot",
        )
        hit = re.search(r'Plotly\.newPlot\(\s*"course-plot"\s*,\s*', html)
        require(hit is not None, "plot payload missing")
        import json

        payload, _ = json.JSONDecoder().raw_decode(html[hit.end() :])
        verify(pio.from_json(json.dumps({"data": payload})), before)
        require(path.with_suffix(".json").is_file(), "missing JSON")
        verify(pio.read_json(path.with_suffix(".json")), before)
    require(before == rows, "input changed")
