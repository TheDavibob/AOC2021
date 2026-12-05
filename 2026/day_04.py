from pathlib import Path

import numpy as np
from tqdm import tqdm

sequence = "roygbv"


with open(Path(__file__).parent / "data/day_04") as file:
    true_data = file.read()


def parse_input(data):
    return [d for d in data.split("\n") if d != ""]


def gen_all_inputs(up_to_length: int):
    if up_to_length == 1:
        return [x for x in sequence]

    suffix = gen_all_inputs(up_to_length-1)

    full_list = suffix.copy()

    for s in suffix:
        for x in sequence:
            full_list.append(s + x)

    return full_list


def is_match(pattern: str, target: str):
    """
    Returns True if pattern and target match
    """
    rep = len(pattern)
    for i, c in enumerate(pattern):
        subtarget = target[i::rep]
        is_match = [s == c or s == "?" for s in subtarget]
        if not all(is_match):
            return False

    return True


def shortest_instruction(
        instruction_bank,
        target,
):
    for i in instruction_bank: # assumed sorted
        if is_match(i, target):
            print(f"Pattern for {target}: {i}")
            return len(i)

    msg = "Failed to find a match."
    raise ValueError(msg)


def megamatch(pattern, debug=False):
    # Get the length of a match, don't try and find it.
    eliminated = []
    if debug:
        big_set = set(i+1 for i in range(len(pattern)))
    for i_char, char in enumerate(pattern):
        if debug:
            print(f"Character {i_char}: {char}")
            print(f"Eliminated {len(eliminated)} of {len(pattern)}")
            print(f"Remaining: {sorted(big_set-set(eliminated))[:5]} ...")

        if char == "?":
            continue

        search_pair = (char, "?")

        repetition_period = 1
        while True:
            if repetition_period in eliminated:
                repetition_period += 1
                continue

            pos = i_char
            while True:
                if pattern[pos] not in search_pair:
                    eliminated.append(repetition_period)
                    break

                pos += repetition_period
                if pos >= len(pattern):
                    break

            repetition_period += 1
            if repetition_period + i_char >= len(pattern):
                break

    minimum = 1
    while True:
        if minimum in eliminated:
            minimum += 1
        else:
            break

    return minimum


if __name__ == "__main__":
    this_input = parse_input(true_data)
    # seq = gen_all_inputs(8)

    # count = 0
    # for line in this_input:
    #     count += shortest_instruction(seq, line)

    # print(f"Part 1: {count}")

    print("Test (should be 16):", megamatch("rro???g?g?????r???????g???yy?v?o???vb?g???y??v?or????r?o????????r??v?r"))

    count = 0
    for line in this_input:
        count += megamatch(line)

    print(f"Part 1: {count}")

    squashed = "".join(this_input)
    print(len(squashed))
    print(f"Part 2: {megamatch(squashed, debug=True)}")  # This doesn't finish but the debug answer makes it clear.
