from pathlib import Path

with open(Path(__file__).parent / "data/day_07") as file:
    true_data = file.read()


def parse_input(data):
    is_at = []
    is_between = []
    is_from = []

    for line in data.split("\n"):
        if line == "":
            continue

        if "is at" in line:
            node, loc = line.split(" is at ")
            loc = loc.split(",")
            is_at.append((node, (int(loc[0]), int(loc[1]))))

        if "is between" in line:
            node, neighbours = line.split(" is between ")
            neighbours = neighbours.split(" and ")
            is_between.append((node, tuple(neighbours)))

        if "from" in line:
            node, other = line.split(" is ")
            coords, neighbour = other.split(" from ")
            coords = coords.split(",")
            is_from.append((node, (neighbour, (int(coords[0]), int(coords[1])))))

    return is_at, is_between, is_from


def build_tree(is_at, is_between, is_from):
    all_nodes = [x[0] for x in is_at]
    all_nodes.extend([x[0] for x in is_between])
    all_nodes.extend([x[0] for x in is_from])
    all_nodes.extend([x[1][0] for x in is_between])
    all_nodes.extend([x[1][1] for x in is_between])
    all_nodes.extend([x[1][0] for x in is_from])

    all_nodes = set(all_nodes)
    print(f"{len(all_nodes)} nodes in total")

    node_location = {}
    for x in is_at:
        node_location[x[0]] = x[1]

    print(f"{len(node_location)} nodes immediately placed")

    found_shovel = False
    while True:
        pre_loop = len(node_location)
        for x in is_from:
            node, (neighbour, delta) = x
            if neighbour in node_location and node in node_location:
                continue
            elif neighbour in node_location and node not in node_location:
                node_location[node] = add(node_location[neighbour], delta)
                print("F", end="")
            elif neighbour not in node_location and node in node_location:
                node_location[neighbour] = add(node_location[node], neg(delta))
                print("T", end="")

        print(f"\n{len(node_location)} nodes placed after FROM rule")

        for x in is_between:
            node, (neighbour0, neighbour1) = x
            n_placed = (
                int(node in node_location)
                + int(neighbour0 in node_location)
                + int(neighbour1 in node_location)
            )
            if n_placed != 2:
                continue

            if node not in node_location:
                node_location[node] = half(add(node_location[neighbour0], node_location[neighbour1]))
                print("N", end="")
            elif neighbour0 not in node_location:
                node_location[neighbour0] = add(double(node_location[node]), neg(node_location[neighbour1]))
                print("0", end="")
            elif neighbour1 not in node_location:
                node_location[neighbour1] = add(double(node_location[node]), neg(node_location[neighbour0]))
                print("1", end="")

        print(f"\n{len(node_location)} nodes placed after BETWEEN rule")

        if not found_shovel and "SHOVEL" in node_location:
            found_shovel = True
            print(f"SHOVEL found at {node_location['SHOVEL']}")

        post_loop = len(node_location)
        if post_loop == pre_loop:
            print("No increase, breaking")
            break

    # Reduce rules to remaining ones, which is still quite a lot
    reduced_is_from = []
    for x in is_from:
        node, (neighbour, delta) = x
        if neighbour in node_location and node in node_location:
            continue

        reduced_is_from.append(x)

    reduced_is_between = []
    for x in is_between:
        node, (neighbour0, neighbour1) = x
        n_placed = (
                int(node in node_location)
                + int(neighbour0 in node_location)
                + int(neighbour1 in node_location)
        )
        if n_placed < 2:
            reduced_is_between.append(x)

    # print("Outstanding FROM rules:")
    # for x in reduced_is_from:
    #     print(f"\t{x}")
    #
    # print("Outstanding BETWEEN rules:")
    # for x in reduced_is_between:
    #     print(f"\t{x}")

    # What nodes appear multiple times?
    counter = {y: 0 for y in all_nodes}
    for x in reduced_is_from:
        node, (neighbour, _) = x
        counter[node] += 1
        counter[neighbour] += 1

    # Some points appear twice in the from rules, so can be "skipped".
    print({x: y for x, y in counter.items() if y > 1})

    # from_rules = set(reduced_is_from)
    from_rules = set(is_from)
    print(f"Initial (reduced) number of FROM rules: {len(from_rules)}")
    while True:
        before_count = len(from_rules)
        new_from_rules = []
        for x, y in counter.items():
            if y <= 1:
                continue

            # Find where x occurs
            containing_rules = []
            for z in reduced_is_from:
                node, (neighbour, _) = z
                if node == x:
                    containing_rules.append(z)
                elif neighbour == x:
                    containing_rules.append(z)

            for i0, rule0 in enumerate(containing_rules):
                for rule1 in containing_rules[i0+1:]:
                    new_from_rules.append(
                        combine_from_rule(rule0, rule1)
                    )

        from_rules = from_rules.union(set(new_from_rules))

        # Additionally loads of silly equivalences from the other rules
        equivalences = []
        for x, (n0, m0) in is_between:
            for y, (n1, m1) in is_between:
                if (x, (n0, m0)) == (y, (n1, m1)):
                    continue

                if (n0, m0) == (n1, m1):
                    equivalences.append((x, (y, (0, 0))))

                if (m0, n0) == (n1, m1):
                    equivalences.append((x, (y, (0, 0))))

                if (x, n0) == (y, n1):
                    equivalences.append((m0, (m1, (0, 0))))
                if (x, n0) == (y, m1):
                    equivalences.append((m0, (n1, (0, 0))))
                if (x, m0) == (y, n1):
                    equivalences.append((m1, (m1, (0, 0))))
                if (x, m0) == (y, m1):
                    equivalences.append((m1, (n1, (0, 0))))


        from_rules = from_rules.union(set(equivalences))
        after_count = len(from_rules)
        print(f"Current (reduced) number of FROM rules: {after_count}")
        if before_count == after_count:
            break

    reduced_is_from = list(from_rules)

    x_found = False
    while True:
        pre_loop = len(node_location)
        for x in reduced_is_from:
            node, (neighbour, delta) = x
            if neighbour in node_location and node in node_location:
                continue
            elif neighbour in node_location and node not in node_location:
                node_location[node] = add(node_location[neighbour], delta)
                print("F", end="")
            elif neighbour not in node_location and node in node_location:
                node_location[neighbour] = add(node_location[node], neg(delta))
                print("T", end="")

        print(f"\n{len(node_location)} nodes placed after FROM rule")

        for x in is_between:
            node, (neighbour0, neighbour1) = x
            n_placed = (
                int(node in node_location)
                + int(neighbour0 in node_location)
                + int(neighbour1 in node_location)
            )
            if n_placed != 2:
                continue

            if node not in node_location:
                node_location[node] = half(add(node_location[neighbour0], node_location[neighbour1]))
                print("N", end="")
            elif neighbour0 not in node_location:
                node_location[neighbour0] = add(double(node_location[node]), neg(node_location[neighbour1]))
                print("0", end="")
            elif neighbour1 not in node_location:
                node_location[neighbour1] = add(double(node_location[node]), neg(node_location[neighbour0]))
                print("1", end="")

        print(f"\n{len(node_location)} nodes placed after BETWEEN rule")

        if not x_found and "X" in node_location:
            x_found = True
            print(f"X found at {node_location['X']}")

        post_loop = len(node_location)
        if post_loop == pre_loop:
            print("No increase, breaking")
            break

    # Let's explicitly count equivalent nodes now
    equivalences = set()
    for node in node_location:
        for other_node in node_location:
            if node == other_node:
                continue

            if node_location[node] == node_location[other_node]:
                equivalences.add((node, other_node))
                equivalences.add((other_node, node))

    for node, (neighbour, delta) in from_rules:
        if node == neighbour:
            continue

        if delta == (0, 0):
            equivalences.add((node, neighbour))
            equivalences.add((neighbour, node))

    print(f"Equivalence pairs: {len(equivalences) // 2}")
    print(f"Unresolved equivalence pairs: {len([e for e in equivalences if e[0] not in node_location]) // 2}")

    # Loop "backwards" from X
    rel_x_locations = {"X": (0, 0)}

    while True:
        pre_loop = len(rel_x_locations)
        for x in reduced_is_from:
            node, (neighbour, delta) = x
            if neighbour in rel_x_locations and node in rel_x_locations:
                continue
            elif neighbour in rel_x_locations and node not in rel_x_locations:
                rel_x_locations[node] = add(rel_x_locations[neighbour], delta)
                print("F", end="")
            elif neighbour not in rel_x_locations and node in rel_x_locations:
                rel_x_locations[neighbour] = add(rel_x_locations[node], neg(delta))
                print("T", end="")

        print(f"\n{len(rel_x_locations)} nodes placed after FROM rule [from X]")

        for x in is_between:
            node, (neighbour0, neighbour1) = x
            n_placed = (
                int(node in rel_x_locations)
                + int(neighbour0 in rel_x_locations)
                + int(neighbour1 in rel_x_locations)
            )
            if n_placed != 2:
                continue

            if node not in rel_x_locations:
                rel_x_locations[node] = half(add(rel_x_locations[neighbour0], rel_x_locations[neighbour1]))
                print("N", end="")
            elif neighbour0 not in rel_x_locations:
                rel_x_locations[neighbour0] = add(double(rel_x_locations[node]), neg(rel_x_locations[neighbour1]))
                print("0", end="")
            elif neighbour1 not in rel_x_locations:
                rel_x_locations[neighbour1] = add(double(rel_x_locations[node]), neg(rel_x_locations[neighbour0]))
                print("1", end="")

        print(f"\n{len(rel_x_locations)} nodes placed after BETWEEN rule [from X]")

        post_loop = len(rel_x_locations)
        if post_loop == pre_loop:
            print("No increase, breaking")
            break

    # OK, the reverse X loop tells me nothing as it can't resolve anything by itself.
    # Define a "stranded node" to be one which only occurs in a single rule. These cannot give any useful information.

    counter = {x: 0 for x in all_nodes}
    for x, _ in is_at:
        counter[x] += 1
    for x, (n, _) in is_from:
        counter[x] += 1
        counter[n] += 1
    for x, (n, m) in is_between:
        counter[x] += 1
        counter[n] += 1
        counter[m] += 1

    print("Orphaned nodes:", len([x for x,y in counter.items() if y == 1]))

    # Trying to combine is_between better
    for a0, (a1, a2) in reduced_is_between:
        for b0, (b1, b2) in reduced_is_between:
            if (a0, a1, a2) == (b0, b1, b2):
                continue

            # if a0 == b0:
            #     print((a0, a1, a2), (b0, b1, b2))
            common = 0
            for a in (a0, a1, a2):
                if a in (b0, b1, b2):
                    common += 1

            if not common:
                continue

            print(f"common={common}", (a0, a1, a2), (b0, b1, b2))

def add(tuple0, tuple1):
    return (tuple0[0] + tuple1[0], tuple0[1]+tuple1[1])


def neg(tup):
    return (-tup[0], -tup[1])

def double(tup):
    return (2*tup[0], 2*tup[1])

def half(tup):
    return (tup[0]//2, tup[1]//2)


def combine_from_rule(rule0, rule1):
    # Find the common node
    node0, (neighbour0, delta0) = rule0
    node1, (neighbour1, delta1) = rule1

    if node0 == node1:
        rule = (neighbour0, (neighbour1, add(delta1, neg(delta0))))
    elif neighbour0 == neighbour1:
        rule = (node1, (node0, add(delta1, neg(delta0))))
    elif node0 == neighbour1:
        rule = (node1, (neighbour0, add(delta0, delta1)))
    elif node1 == neighbour0:
        rule = (node0, (neighbour1, add(delta0, delta1)))

    return rule


if __name__ == "__main__":
    bits = parse_input(true_data)
    build_tree(*bits)