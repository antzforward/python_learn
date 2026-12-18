import asyncio


async def solve1(ids, read):
    results = []
    for key in ids:
        results.append((key, await read(key)))
    return results


async def solve2(ids, read, limit):
    sem = asyncio.Semaphore(limit)

    async def fetch(k):
        async with sem:
            return k, await read(k)

    return list(await asyncio.gather(*(fetch(k) for k in ids)))


async def solve3(ids, read, limit):
    sem = asyncio.Semaphore(limit)

    async def fetch(k):
        async with sem:
            try:
                return k, await read(k)
            except ValueError:
                return k, None

    async with asyncio.TaskGroup() as group:
        tasks = [group.create_task(fetch(k)) for k in ids]
    return [task.result() for task in tasks]
