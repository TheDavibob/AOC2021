# /// script
# dependencies = [
#   "numpy>=2.0.0"
# ]
# ///
from itertools import product

import numpy as np


with open("data/day_12_test") as f:
    TEST_INPUT = f.read()


with open("data/day_12") as f:
    REAL_INPUT = f.read()


def parse_input(puzzle_input):
    blocks = puzzle_input.split("\n\n")

    pieces = {}
    for i_shape, shape_block in enumerate(blocks[:-1]):
        height = len(shape_block.split("\n"))-1
        width = len(shape_block.split("\n")[1])
        piece = np.zeros((height, width), dtype=bool)

        for i_line, line in enumerate(shape_block.split("\n")[1:]):
            for i_char, char in enumerate(line):
                if char == ".":
                    piece[i_line, i_char] = False
                elif char == "#":
                    piece[i_line, i_char] = True
                else:
                    raise ValueError("Odd character seen")

        pieces[i_shape] = piece

    puzzles = []
    for puzzle in blocks[-1].split("\n"):
        shape, counts = puzzle.split(": ")
        shape = tuple(int(x) for x in shape.split("x"))
        counts = tuple(int(x) for x in counts.split(" "))
        puzzles.append((shape, counts))

    return pieces, puzzles


def get_piece_count(pieces):
    return {i: int(piece.sum()) for i, piece in pieces.items()}


def get_leeway(puzzle, pieces):
    # Mostly indicative
    piece_count = get_piece_count(pieces)

    lower_bound = 0
    upper_bound = 0

    for i_piece, required in enumerate(puzzle[1]):
        lower_bound += piece_count[i_piece] * required
        upper_bound += pieces[i_piece].size * required

    return lower_bound, upper_bound


def bucket_puzzles(pieces, puzzles):
    non_viable = []
    viable = []
    easy = []

    for p in puzzles:
        l, u = get_leeway(p, pieces)
        m = p[0][0] * p[0][1]  # available spaces

        m2 = p[0][0] // 3 * p[0][1] // 3

        if m < l:
            non_viable.append(p)
        elif 9 * m2 > u:
            easy.append(p)
        else:
            viable.append(p)

    # Non-viable: blocks alone cover more spaces than available spaces
    # Easy: Can just chop into a set of 3x3 tiles and fill them up individually
    # Only viable matters

    return non_viable, viable, easy


def get_m_by_n(piece_0, piece_1, m, n):
    # wlog piece_0 sits in the upper right corner
    big_piece = np.zeros((m, n), dtype=bool)
    big_piece[:piece_0.shape[0], :piece_0.shape[1]] = piece_0

    for i in range(m-piece_1.shape[0]+1):
        for j in range(n-piece_1.shape[1]+1):
            if not np.any(
                    big_piece[
                        i:i+piece_1.shape[0],
                        j:j+piece_1.shape[1]
                    ].astype(int) + piece_1.astype(int)
                    == 2):
                big_piece[
                    i:i+piece_1.shape[0],
                    j:j+piece_1.shape[1]
                ] += piece_1
                return big_piece

    return None


def merge_all_pieces(pieces):
    big_list = []
    for i_piece, piece in pieces.items():
        big_list.append((i_piece, piece))
        big_list.append((i_piece, piece[:, ::-1]))
        big_list.append((i_piece, piece[::-1, ::-1]))
        big_list.append((i_piece, piece[::-1]))
        piece = piece.T
        big_list.append((i_piece, piece))
        big_list.append((i_piece, piece[:, ::-1]))
        big_list.append((i_piece, piece[::-1, ::-1]))
        big_list.append((i_piece, piece[::-1]))

    all_combos = []
    for (i_0, piece_0), (i_1, piece_1) in product(big_list, big_list):
        if i_1 < i_0:
            continue
        combo = get_m_by_n(piece_0, piece_1, 3,4)
        if combo is None:
            combo = get_m_by_n(piece_0, piece_1, 3, 5)
        if combo is None:
            combo = get_m_by_n(piece_0, piece_1, 4, 4)
        if combo is None:
            combo = get_m_by_n(piece_0, piece_1, 4, 5)
        if combo is None:
            combo = get_m_by_n(piece_0, piece_1, 5, 5)

        if combo is not None:
            all_combos.append(((i_0, i_1), combo))

    # Probably want to reduce to some extent, but it's essentially really
    # promising. Easy tweaks of viable upper bound. E.g. viable[0]: if use
    # 12 4s and 0s to reduce to a ((42, 36)) problem, we have 156 numbers
    # which can trivially be gridded in.
    return all_combos



if __name__ == "__main__":
    pieces, puzzles = parse_input(REAL_INPUT)
    print(get_piece_count(pieces))

    print(len(puzzles))
    nonviable, viable, easy = bucket_puzzles(pieces, puzzles)

    print(f"Non-viable puzzles (can't be solved): {len(nonviable)}")
    print(f"Easy puzzles (trivially solved): {len(easy)}")
    print(f"Viable puzzles: {len(viable)}")

    # 470 is too low
    # 490 is too low, oddly
    # 495: you guessed it, too low
    # 500 is wrong and now I'm rate limited
    # 496 is wrong
    # 497 is wrong
    # 498 is wrong

    # 510 is correct... Is this problem just trivial?

    cccombo = merge_all_pieces(pieces)
    print(len(cccombo))
    # 4 and 0 can essentially be arbitrarily paired up as a 4x3.
    # Various 3x5s exist too
    # We can do similar for 4x4s...

    print(viable[0])
    print(sum(viable[0][1]) - 24, 42*36 / 9)