from pathlib import Path

import numpy as np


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


if __name__ == "__main__":
    this_input = parse_input(true_data)
    seq = gen_all_inputs(8)

    count = 0
    for line in this_input:
        count += shortest_instruction(seq, line)

    print(f"Part 1: {count}")