from grading import require


def check(answer, level, variant, seed, tmp):
    width = 3 if not variant else (2, 4, 5, 6, 7)[seed % 5]
    for n in (0, width - 1, width, 2 * width, 2 * width + 1):
        values = tuple((i * 7 + seed) % 4 for i in range(n))
        reads = []

        def stream(values=values, reads=reads):
            for i, v in enumerate(values):
                reads.append(i)
                yield v

        if level == 1:
            for take in [0, 1, width, n + 2]:
                reads.clear()
                got = answer.solve1(stream(), take)
                require(
                    got == values[:take] and len(reads) == min(n, take),
                    f"prefix n={n}, take={take}, reads={reads}",
                )
            continue
        it = (answer.solve2 if level == 2 else answer.solve3)(stream(), width)
        require(iter(it) is it and not reads, "batch iterator must be lazy")
        for start in range(0, n, width):
            batch = values[start : start + width]
            expected = batch if level == 2 else (start, batch)
            require(next(it, None) == expected, f"missing or wrong batch at {start}")
            require(len(reads) == start + len(batch), "consumed past batch")
        end = object()
        require(next(it, end) is end and len(reads) == n, "extra batch or lost data")
        if level == 3 and n > width:
            reads.clear()
            it = answer.solve3(stream(), width)
            next(it, None)
            require(len(reads) == width, "early stop read past first batch")


QUIZ = [
    ["输入够长时取 0 项，应消费几项？", 0, "注意上界。", "说明前缀读取何时停止。"],
    ["7 条输入，每批 3 条，批次数？", 3, "保留余项。", "如何识别提前全量展开？"],
    ["每批 4 条，第三批起始下标？", 8, "区分批号与原下标。", "与重复值混在一起如何验序？"],
]

MUTANTS = [
    (1, "islice(source, count)", "islice(source, count+1)"),
    (2, "yield from batched(source, width)", "yield from batched(tuple(source), width)"),
    (3, "yield i * width, part", "yield i, part"),
]
