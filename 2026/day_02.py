from pathlib import Path


with open(Path(__file__).parent / "data/day_02") as file:
    data = file.read()


indexing = "roygbv"
flip_indexing = "rbvgyo"

def step(instruction):
    loc = 0
    count = 0
    for key in instruction:
        next_occ = indexing.index(key)

        count += (next_occ - loc) % len(indexing)
        if next_occ == loc:
            count += len(indexing)

        loc = next_occ

    print(f"Step: {count}")


def rearrange(instruction):
    new_instruction = ""
    for index in flip_indexing:
        this_count = instruction.count(index)
        new_instruction += index * this_count

    return new_instruction

if __name__ == "__main__":
    step(data)

    new_instruction = rearrange(data)
    step(new_instruction)
