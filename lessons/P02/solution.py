from itertools import batched, islice


def solve1(source, count):
    return tuple(islice(source, count))


def solve2(source, width):
    yield from batched(source, width)


def solve3(source, width):
    for i, part in enumerate(batched(source, width)):
        yield i * width, part
