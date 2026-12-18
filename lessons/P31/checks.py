from grading import require

QUIZ = [
    [
        "四个 uint32 紧密排列，一条多少字节？",
        16,
        "每个字段独立计入。",
        "说明为何标签不能用 float32 保存。",
    ],
    ["65 个逻辑任务、每组 64 线程，需几组？", 2, "核对最后一组。", "指出原子计数的位置。"],
    [
        "宽度 5，第 2 行第 1 列，从 0 计扁平下标？",
        11,
        "核对行列。",
        "分开记录 CPU 与真实 GPU 证据。",
    ],
]
MUTANTS = [
    [1, '"shape": (height, width)', '"shape": (width, height)'],
    [2, "hits > 1", "hits>2"],
    [3, 'return "AXIS", i', 'return "AXIS",0'],
]

import os
from collections import Counter

import numpy as np

SENTINEL = 0xFEE1DEAD
EVIDENCE = {"backend": "CPU fixture only"}
SHADER = """
StructuredBuffer<uint4> source;
StructuredBuffer<uint> routes;
RWStructuredBuffer<uint4> copied;
RWStructuredBuffer<uint> counts;
[shader("compute")]
[numthreads(64,1,1)]
void computeMain(uint3 id: SV_DispatchThreadID, uniform uint count) {
    if (id.x >= count) return;
    uint dst=routes[id.x];
    if (dst < count) InterlockedAdd(counts[dst+1],1u);
    copied[id.x]=source[id.x];
}
"""
_backend = None


def transport(rows, routes, tmp):
    global _backend
    n = len(rows)
    expected = np.zeros(n + 2, dtype=np.uint32)
    expected[0] = expected[-1] = SENTINEL
    for index, occurrences in Counter(routes.tolist()).items():
        expected[index + 1] = occurrences
    requested = os.environ.get("LEARN_GPU")
    if requested is None:
        return rows.copy(), expected
    import slangpy as spy

    if _backend is None:
        dev = spy.create_device(type=getattr(spy.DeviceType, requested), enable_hot_reload=False)
        src = tmp / "p31_probe.slang"
        src.write_text(SHADER, encoding="utf8")
        kernel = dev.create_compute_kernel(dev.load_program(str(src), ["computeMain"]))
        _backend = (dev, kernel)
    dev, kernel = _backend
    flags = spy.BufferUsage

    def upload(a, stride, write=False):
        return dev.create_buffer(
            data=a,
            struct_size=stride,
            usage=flags.unordered_access if write else flags.shader_resource,
        )

    initial = expected.copy()
    initial[1:-1] = 0
    counts = upload(initial, 4, True)
    copied = upload(np.full_like(rows, 0xFFFFFFFF), 16, True)
    kernel.dispatch(
        thread_count=[n, 1, 1],
        count=n,
        vars={
            "source": upload(rows, 16),
            "routes": upload(routes, 4),
            "copied": copied,
            "counts": counts,
        },
    )
    gpu_rows = copied.to_numpy().view(np.uint32).reshape(-1, 4).copy()
    actual = counts.to_numpy().view(np.uint32).copy()
    if not np.array_equal(actual, expected) or not np.array_equal(gpu_rows, rows):
        raise RuntimeError("P31 GPU control readback mismatch")
    EVIDENCE.update(backend=requested, adapter=dev.info.adapter_name)
    EVIDENCE["batch_sizes"] = sorted(set(EVIDENCE.get("batch_sizes", [])) | {n})
    return gpu_rows, actual


def check(answer, level, variant, seed, tmp):
    w, h = (7, 3) if variant else (13, 5)
    version = 2**25 + 1 + 2 * (seed % 23) if variant else 7
    expected = np.array(
        [(x, y, version, 100 * y + x) for y in range(h) for x in range(w)], dtype="<u4"
    )
    if level == 1:
        rows, layout = answer.solve1(w, h, version)
        require(
            isinstance(rows, np.ndarray)
            and rows.shape == (w * h, 4)
            and rows.dtype == np.dtype("<u4"),
            "dtype/shape",
        )
        require(rows.flags.c_contiguous and rows.strides == (16, 4), "packing")
        require(layout == {"shape": (h, w), "stride": 16, "version": version}, "layout metadata")
        require(np.array_equal(rows, expected), "input does not match coordinates")
        back, _ = transport(rows, np.arange(len(rows), dtype=np.uint32), tmp)
        require(np.array_equal(back, expected), "roundtrip")
    elif level == 2:
        for n in [1, 63, 64, 65, 129] if variant else [63, 64, 65]:
            src = np.array([(i, 0, version, i) for i in range(n)], np.uint32)
            for redirect in [False, True] if n > 1 else [False]:
                route = np.arange(n, dtype=np.uint32)
                target = seed % (n - 1) if redirect else 0
                if redirect:
                    route[-1] = target
                _, out = transport(src, route, tmp)
                for guard in [(out[0], out[-1]), (out[0], 0), (1, out[-1])]:
                    wanted = (
                        guard == (SENTINEL, SENTINEL),
                        [n - 1] if redirect else [],
                        [target] if redirect else [],
                    )
                    got = answer.solve2(n, guard, out[1:-1].copy())
                    require(got == wanted, f"coverage {n}: expected {wanted}, got {got}")
            if variant and n >= 63:
                route = np.arange(n, dtype=np.uint32)
                route[[1, 3, 7]] = [4, 4, 9]
                _, out = transport(src, route, tmp)
                got = answer.solve2(n, (out[0], out[-1]), out[1:-1].copy())
                require(got == (True, [1, 3, 7], [4, 9]), "several gaps or count above two")
    else:
        back, _ = transport(expected, np.arange(len(expected), dtype=np.uint32), tmp)
        for code, k, channel in [
            ("OK", -1, None),
            ("STRIDE", -1, None),
            ("AXIS", w + 1, 0),
            ("VERSION", len(back) - 1, 2),
            ("LABEL", seed % len(back), 3),
        ]:
            a = back.copy()
            if channel is not None:
                a[k, channel] += 1
            if code == "AXIS" and variant:
                a[-1, 2] += 1
                a[k, 3] += 1
            stride = 20 if code == "STRIDE" else 16
            require(
                answer.solve3(w, h, version, stride, a) == (code, k), f"first mismatch: {code} {k}"
            )
