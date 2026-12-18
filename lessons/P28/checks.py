from grading import require

QUIZ = [
    ["空输入调用读取函数几次？", 0, "检查是否提前启动。", "如何判断恰好一次？"],
    [
        "7 项、上限 3，所有读回调阻塞时，第一个窗口最大在途数？",
        3,
        "等待仍占名额。",
        "完成顺序如何与索引分离？",
    ],
    [
        "两个回调打开资源后均被取消，完成清理后还剩几项打开？",
        0,
        "核对 finally。",
        "检查 CancelledError 的传播。",
    ],
]
MUTANTS = [
    [1, "return results", "return results[::-1]"],
    [
        2,
        "return list(await asyncio.gather(*(fetch(k) for k in ids)))",
        "return list(await asyncio.gather(*(fetch(k) for k in ids)))[::-1]",
    ],
    [3, "return k, None", "return k,'failed'"],
]

import asyncio
from collections import Counter


async def exercise(answer, level, variant, seed):
    count = 5 if not variant else 7 + seed % 4
    names = [f"sample-{count - i}" for i in range(count)]
    limit = 1 if level == 1 else (3 if variant else 2)
    for cancel in [False, True] if level == 3 else [False]:
        await run_case(answer, level, names, limit, cancel)


async def run_case(answer, level, names, limit, cancel):
    opened = []
    closed = []
    slots = {k: asyncio.Event() for k in names}
    ready = asyncio.Event()
    fail = names[-2] if level == 3 else None
    peak = 0

    async def read(k):
        nonlocal peak
        opened.append(k)
        peak = max(peak, len(opened) - len(closed))
        if len(opened) >= limit:
            ready.set()
        try:
            if level != 1:
                await slots[k].wait()
            if k == fail:
                raise ValueError(k)
            return "value-" + k
        finally:
            closed.append(k)

    fn = getattr(answer, f"solve{level}")
    args = (names.copy(), read) if level == 1 else (names.copy(), read, limit)
    job = asyncio.create_task(fn(*args))
    try:
        if level != 1:
            for _ in range(100):
                if ready.is_set() or job.done():
                    break
                await asyncio.sleep(0)
            if job.done():
                await job
            require(ready.is_set(), "first window underfilled")
            if cancel:
                job.cancel()
                try:
                    await job
                except asyncio.CancelledError:
                    require(Counter(opened) == Counter(closed), "resource leak on cancellation")
                    require(peak == limit and len(opened) == len(set(opened)), "cancelled window")
                else:
                    require(False, "cancellation swallowed")
                return
            for k in reversed(opened[:limit]):
                slots[k].set()
                await asyncio.sleep(0)
            for gate in slots.values():
                gate.set()
        actual = await job
        expected = [(k, None if k == fail else "value-" + k) for k in names]
        require(actual == expected, "result order, missing key, or failed value")
        require(peak == limit, "wrong concurrency")
        require(Counter(opened) == Counter(closed) == Counter(names), "lost or duplicated work")
        if level == 1:
            require(opened == names and closed == names, "sequential order")
    finally:
        for gate in slots.values():
            gate.set()
        if not job.done():
            job.cancel()
            await asyncio.gather(job, return_exceptions=True)
    require(await fn([], read, *(() if level == 1 else (limit,))) == [], "empty")
    require(Counter(opened) == Counter(names), "spurious reads")


def check(answer, level, variant, seed, tmp):
    asyncio.run(asyncio.wait_for(exercise(answer, level, variant, seed), timeout=4))
