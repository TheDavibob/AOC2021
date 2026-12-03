from pathlib import Path

import numpy as np


with open(Path(__file__).parent / "data/day_03") as file:
    true_data = file.read()

MAPPING = {".": 0, "#": 1}

def parse_input(data):
    stacked_list = []
    for line in data.split("\n"):
        new_list = []
        if line == "":
            continue

        for char in line:
            new_list.append(MAPPING[char])

        stacked_list.append(new_list)

    return np.asarray(stacked_list, dtype=bool)


def find_square(data: np.ndarray, top_corner: tuple[int, int], dim: int) -> bool | None:
    right_coord = top_corner[1] + dim
    bottom_coord = top_corner[0] + dim

    if bottom_coord >= data.shape[0]:
        return None  # out of bounds flag

    if right_coord >= data.shape[1]:
        return None

    return bool(
        data[top_corner]
        & data[top_corner[0], right_coord]
        & data[bottom_coord, top_corner[1]]
        & data[bottom_coord, right_coord]
    )


def count_squares(data):
    row = 0
    col = 0

    count = 0
    while True:
        dim = 1
        while True:
            out = find_square(data, (row, col), dim)
            if out is None:
                break

            count += int(out)

            dim += 1

        col += 1
        if col == data.shape[1]:
            col = 0
            row += 1

        if row == data.shape[0]:
            break

    return count


def find_square_rot(data: np.ndarray, top_corner: tuple[int, int], dim_pair: tuple[int, int]) -> bool | None:
    right_corner = [top_corner[0] + dim_pair[0], top_corner[1] + dim_pair[1]]
    bottom_corner = [right_corner[0] + dim_pair[1], right_corner[1] - dim_pair[0]]
    left_corner = [bottom_corner[0] - dim_pair[0], bottom_corner[1] - dim_pair[1]]

    if bottom_corner[0] >= data.shape[0]:
        return None  # out of bounds flag

    if right_corner[1] >= data.shape[1]:
        return None

    if left_corner[1] < 0:
        return None

    return bool(
        data[top_corner]
        & data[tuple(right_corner)]
        & data[tuple(left_corner)]
        & data[tuple(bottom_corner)]
    )


def count_squares_rot(data):
    row = 0
    col = 0

    count = 0
    while True:
        dim_pair = [0, 1]
        while True:
            while True:
                out = find_square_rot(data, (row, col), dim_pair)
                if out is None:
                    break

                count += int(out)

                dim_pair[0] += 1
                if row + dim_pair[0] == data.shape[0]:
                    break
            dim_pair[0] = 0
            dim_pair[1] += 1
            if dim_pair[1] == data.shape[1]:
                break

        col += 1
        if col == data.shape[1]:
            col = 0
            row += 1
            print(row, col, count)

        if row == data.shape[0]:
            break

    return count


if __name__ == "__main__":
    input = parse_input(true_data)
    print("Part 1:",  count_squares(input))

    test = """..#....
....#..
.#....#
...#...
#....#.
..#....
....#.."""
    test_input = parse_input(test)
    print("Test (should be 6):", count_squares_rot(test_input))
    print("Part 2:",  count_squares_rot(input))