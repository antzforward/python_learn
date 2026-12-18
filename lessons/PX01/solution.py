import plotly.graph_objects as go


def solve1(rows):
    fig = go.Figure()
    for dev in sorted({r["device"] for r in rows}):
        seq = sorted((r for r in rows if r["device"] == dev), key=lambda r: (r["frame"], r["id"]))
        fig.add_scatter(
            name=dev,
            mode="lines",
            x=[r["frame"] for r in seq],
            y=[r["error"] for r in seq],
            ids=[r["id"] for r in seq],
        )
    return fig


def solve2(rows, devices, start, end):
    return solve1([r for r in rows if r["device"] in devices and start <= r["frame"] <= end])


def solve3(rows, path):
    fig = solve1(rows)
    fig.write_html(path, include_plotlyjs=True, full_html=True, div_id="course-plot")
    fig.write_json(path.with_suffix(".json"))
    return path
