from math import sqrt
from pathlib import Path

import numpy as np

with open(Path(__file__).parent / "data/day_06") as file:
    true_data = file.read()


def parse_input(data):
    monodir_graph = {}
    for line in data.split("\n"):
        if line == "":
            continue

        from_node, to_nodes = line.split("-")
        to_nodes = to_nodes.split(",")

        monodir_graph[int(from_node)] = [int(to_node) for to_node in to_nodes]

    return monodir_graph


def make_bidi_graph(monodir_graph):
    bidir_graph = {k: v.copy() for k, v in monodir_graph.items()}
    for node, vals in monodir_graph.items():
        for val in vals:
            if val not in bidir_graph:
                bidir_graph[val] = [node]
            elif node not in bidir_graph[val]:
                bidir_graph[val].append(node)

    return bidir_graph


def find_corners_and_edges(bidir_graph):
    corners = []
    edges = []
    inner = []

    for node, connections in bidir_graph.items():
        if len(connections) == 4:
            inner.append(node)
        elif len(connections) == 3:
            edges.append(node)
        elif len(connections) == 2:
            corners.append(node)

    print(f"{len(corners)} corners")
    print(f"{len(edges)} edges")
    print(f"{len(inner)} other pieces")

    print(f"Puzzle size from edges: {(len(edges) / 4 + 2)**2}")
    print(f"Puzzle size from other pieces: {((sqrt(len(inner))) + 2)**2}")

    return corners, edges, inner


def build_map(graph):
    corners, edges, inner = find_corners_and_edges(graph)

    start_corner = corners[1]
    long_edge = [start_corner]
    tail = graph[start_corner][0]
    long_edge.append(tail)
    while True:
        tail_neighbours = graph[tail]
        for n in tail_neighbours:
            if n in inner:
                continue
            if n in long_edge:
                continue

            break

        if n == start_corner:
            break

        long_edge.append(n)
        tail = n

    long_edge.append(start_corner)

    map_size = len(edges) // 4 + 2
    grid = np.zeros((map_size, map_size), dtype=int)
    grid[0, :] = long_edge[:map_size]
    grid[:, -1] = long_edge[map_size-1:2*map_size-1]
    grid[-1, :] = long_edge[2*map_size-2:3*map_size-2][::-1]
    grid[:, 0] = long_edge[3*map_size-3:][::-1]

    # Now fill in
    remaining = inner.copy()
    for i_row in range(1, grid.shape[0]-1):
        for i_col in range(1, grid.shape[1]-1):
            above = grid[i_row-1, i_col]
            left = grid[i_row, i_col-1]

            for r in remaining:
                if above in graph[r] and left in graph[r]:
                    break

            remaining.remove(r)
            grid[i_row, i_col] = r

    return grid


def targetted_flip(grid):
    id_locs = [(47, 30), (29, 59), (56, 35)]

    grid_options = [
        grid,
        grid[::-1],
        grid[:, ::-1],
        grid[::-1, ::-1],
        grid.T,
        grid.T[::-1],
        grid.T[:, ::-1],
        grid.T[::-1, ::-1],
    ]

    def find(this_grid, id):
        loc = np.where(this_grid==id)
        return loc[0][0], loc[1][0]

    for option in grid_options:
        id1 = find(option, 1)
        delta = np.array(id1) - np.array(id_locs[0])

        success = True
        for this_id in (2, 3):
            loc = find(option, this_id)
            this_delta = np.array(loc) - np.array(id_locs[this_id-1])
            if not np.all(this_delta == delta):
                success = False

        if success:
            loc = find(option, 2026)
            print(loc, delta)
            final_loc = loc[0] - delta[0], loc[1] - delta[1]
            print(f"{final_loc[0]},{final_loc[1]}")


if __name__ == "__main__":
    graph = make_bidi_graph(parse_input(true_data))
    grid = build_map(graph)

    centre_point = grid.shape[0] // 2
    centre_value = grid[centre_point, centre_point]
    print(f"Part 1: {centre_value}")

    print("Part 2:")
    targetted_flip(grid)