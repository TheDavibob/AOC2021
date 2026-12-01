# /// script
# dependencies = [
# ]
# ///
from functools import cache

TEST_INPUT = """aaa: you hhh
you: bbb ccc
bbb: ddd eee
ccc: ddd eee fff
ddd: ggg
eee: out
fff: out
ggg: out
hhh: ccc fff iii
iii: out"""


NEW_TEST_INPUT = """svr: aaa bbb
aaa: fft
fft: ccc
bbb: tty
tty: ccc
ccc: ddd eee
ddd: hub
hub: fff
eee: dac
dac: fff
fff: ggg hhh
ggg: out
hhh: out"""


with open("data/day_11") as f:
    REAL_INPUT = f.read()


def create_graph(puzzle_input):
    graph = {}
    for line in puzzle_input.split("\n"):
        from_node, to_node = line.split(": ")
        graph[from_node] = tuple(n for n in to_node.split(" "))

    # hashable graph
    hash_graph = (tuple(graph.keys()), tuple(graph.values()))

    return hash_graph


@cache
def paths_to_out(graph, this_node):
    if this_node == "out":
        return 1

    idx = graph[0].index(this_node)
    total_paths = 0
    for that_node in graph[1][idx]:
        total_paths += paths_to_out(graph, that_node)

    return total_paths


@cache
def paths_to_other_skipping(graph, this_node, other_node, skipping):
    if this_node == other_node:
        return 1

    idx = graph[0].index(this_node)
    total_paths = 0
    for that_node in graph[1][idx]:
        if that_node in skipping:
            continue
        total_paths += paths_to_other_skipping(graph, that_node, other_node, skipping)

    return total_paths


@cache
def full_paths_to_out(graph, this_node):
    if this_node == "out":
        return (("out",),)

    idx = graph[0].index(this_node)
    paths = []
    for that_node in graph[1][idx]:
        new_paths = full_paths_to_out(graph, that_node)
        for path in new_paths:
            paths.append((this_node,) + path)

    return tuple(paths)


def part_one(puzzle_input):
    graph = create_graph(puzzle_input)
    return paths_to_out(graph, "you")


def part_two(puzzle_input):
    graph = create_graph(puzzle_input)

    svr_to_dac = paths_to_other_skipping(graph, "svr", "dac", skipping=("fft", "out"))
    svr_to_fft = paths_to_other_skipping(graph, "svr", "fft", skipping=("dac", "out"))
    dac_to_fft = paths_to_other_skipping(graph, "dac", "fft", skipping=("svr", "out"))
    fft_to_dac = paths_to_other_skipping(graph, "fft", "dac", skipping=("svr", "out"))
    fft_to_out = paths_to_other_skipping(graph, "fft", "out", skipping=("svr", "dac"))
    dac_to_out = paths_to_other_skipping(graph, "dac", "out", skipping=("svr", "fft"))

    return svr_to_dac * dac_to_fft * fft_to_out + svr_to_fft * fft_to_dac * dac_to_out



if __name__ == "__main__":
    assert part_one(TEST_INPUT) == 5
    print(f"Part 1: {part_one(REAL_INPUT)}")

    assert part_two(NEW_TEST_INPUT) == 2
    print(f"Part 2: {part_two(REAL_INPUT)}")