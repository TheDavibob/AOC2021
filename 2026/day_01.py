from pathlib import Path

import numpy as np

with open(Path(__file__).parent / "data/day_01") as file:
    data = file.read()

test_data = """57
57
55
57
76
78
57
45
43
78
43
76
43
78
57
45
57
76
43
43
76"""


def parse_input(data):
    data = [int(x) for x in data.split("\n") if data != ""]
    return np.array(data)


def counter(data):
    count = {}
    for d in data:
        if int(d) in count:
            count[int(d)] += 1
        else:
            count[int(d)] = 1

    return count


def max_three(count):
    vals, counts = zip(*count.items())

    sort = np.argsort(counts)
    vals = np.array(vals)[sort][-3:]

    print(f"Part 1: {np.prod(vals)}")


def min_three(count):
    vals, counts = zip(*count.items())

    sort = np.argsort(counts)
    vals = np.array(vals)[sort][:3]

    print(f"Part 2: {np.prod(vals)}")


if __name__=="__main__":
    data = parse_input(data)
    count = counter(data)
    max_three(count)
    min_three(count)