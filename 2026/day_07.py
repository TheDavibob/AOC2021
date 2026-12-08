from pathlib import Path

with open(Path(__file__).parent / "data/day_07") as file:
    true_data = file.read()


def parse_input(data):
    is_at = {}
    is_between = {}
    is_from = {}

    for line in data.split("\n"):
        if line == "":
            continue

        if "is at" in line:
            node, loc = line.split(" is at ")
            loc = loc.split(",")
            is_at[node] = (int(loc[0]), int(loc[1]))

        if "is between" in line:
            node, neighbours = line.split(" is between ")
            neighbours = neighbours.split(" and ")
            is_between[node] = tuple(neighbours)

        if "from" in line:
            node, other = line.split(" is ")
            coords, neighbour = other.split(" from ")
            coords = coords.split(",")
            is_from[node] = (neighbour, (int(coords[0]), int(coords[1])))

    return is_at, is_between, is_from


def parse_input_list(data):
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


def build_dependencies(is_at, is_between, is_from):
    dep_graph = {}

    for node in is_at:
        dep_graph[node] = ()

    for node, neighbours in is_between.items():
        dep_graph[node] = neighbours

    for node, (neighbours, _) in is_from.items():
        dep_graph[node] = (neighbours,)

    return dep_graph


def build_full_dependency_graph(is_at, is_between, is_from):  # list forms please
    dep_graph: dict[str, list[tuple]] = {}
    for node, _ in is_at:
        dep_graph[node] = []
    for node, neighbours in is_between:
        dep_graph[node] = []
        dep_graph[neighbours[0]] = []
        dep_graph[neighbours[1]] = []
    for node, (neighbours, _) in is_from:
        dep_graph[node] = []
        dep_graph[neighbours] = []

    for node, _ in is_at:
        dep_graph[node].append(())

    for node, neighbours in is_between:
        dep_graph[node].append(neighbours)
        dep_graph[neighbours[0]].append((node, neighbours[1]))
        dep_graph[neighbours[1]].append((node, neighbours[0]))

    for node, (neighbours, _) in is_from:
        dep_graph[node].append((neighbours,))
        dep_graph[neighbours].append((node,))

    return dep_graph


def resolve_dependency_tree(target_node, dep_graph):
    required_deps = [target_node]
    unresolved_deps = list(dep_graph[target_node])
    while unresolved_deps:
        to_try = unresolved_deps.pop()
        for neighbour in dep_graph[to_try]:
            if neighbour in required_deps:
                continue

            if neighbour in unresolved_deps:
                continue

            unresolved_deps.append(neighbour)
        required_deps.append(to_try)

    # Now, establish resolution order
    resolution_order = []
    n_deps = len(required_deps)
    while len(resolution_order) < n_deps:
        i = 0
        while True:
            to_try = required_deps[-(i+1)]
            can_try = True
            for neighbour in dep_graph[to_try]:
                if neighbour not in resolution_order:
                    can_try = False

            if can_try:
                resolution_order.append(to_try)
                required_deps.remove(to_try)
                break
            else:
                i += 1

    return resolution_order


def build_path(is_at, is_between, is_from, resolution_order):
    locations = {}
    for node in resolution_order:
        if node in is_at:
            locations[node] = is_at[node]
        if node in is_from:
            neighbour, delta = is_from[node]
            neighbour_loc = locations[neighbour]
            locations[node] = (neighbour_loc[0] + delta[0], neighbour_loc[1] + delta[1])
        if node in is_between:
            neighbours = is_between[node]
            location_0 = locations[neighbours[0]]
            location_1 = locations[neighbours[1]]

            locations[node] = ((location_0[0] + location_1[0]) // 2, (location_0[1] + location_1[1]) // 2)
    return locations


def resolve_full_dependency_graph(target_node, dep_graph):
    # BUG: Assumes we can evaluate between with a single lookup, which is not true.
    # BLEUGH
    required_deps = [target_node]
    unresolved_deps = []
    for path in dep_graph[target_node]:
        unresolved_deps.extend(path)

    while unresolved_deps:
        to_try = unresolved_deps.pop()
        for path in dep_graph[to_try]:
            for neighbour in path:
                if neighbour in required_deps:
                    continue

                if neighbour in unresolved_deps:
                    continue

                unresolved_deps.append(neighbour)
        required_deps.append(to_try)

        print(unresolved_deps, required_deps)

    print(f"Resolved dependencies, there are {len(required_deps)}")

    return required_deps


def optimise_path(target, required_deps, is_at, is_between, is_from):
    # Sort out the order in which we need to resolve the dependences
    # Getting there but hangs, not clear why
    # EVEN THIS APPROACH CANNOT RESOLVE...
    required_deps = []
    for node, _ in is_at:
        required_deps.append(node)
    for node, (neighbour, _) in is_from:
        required_deps.append(node)
        required_deps.append(neighbour)
    for node, (neighbour_0, neighbour_1) in is_between:
        required_deps.append(node)
        required_deps.append(neighbour_0)
        required_deps.append(neighbour_1)

    required_deps = list(set(required_deps))

    sequence = []
    for node, _ in is_at:
        if node in required_deps:
            sequence.append(node)

    reduced_is_from = []
    for node, (neighbour, payload) in is_from:
        if node in required_deps and neighbour in required_deps:
            reduced_is_from.append((node, (neighbour, payload)))

    reduced_is_between = []
    for node, (neighbour_0, neighbour_1) in is_between:
        if node in required_deps and neighbour_0 in required_deps and neighbour_1 in required_deps:
                reduced_is_between.append((node, (neighbour_0, neighbour_1)))

    # Hack some additional combinations
    for supernode, (node0, node1) in is_between:
        if node0 in [x[0] for x in is_between] and node1 in [x[0] for x in is_between]:
            # Look for pairs which have common modes. Sadly this doesn't find owt
            for subnode, neighbours in is_between:
                if subnode != node0:
                    continue

                for other_submode, other_neighbours in is_between:
                    if other_submode != node1:
                        continue

                    if neighbours[0] == other_neighbours[0]:
                        reduced_is_between.append((supernode, (neighbours[1], other_neighbours[1])))

                    if neighbours[0] == other_neighbours[1]:
                        reduced_is_between.append((supernode, (neighbours[1], other_neighbours[0])))

                    if neighbours[1] == other_neighbours[0]:
                        reduced_is_between.append((supernode, (neighbours[0], other_neighbours[1])))

                    if neighbours[1] == other_neighbours[1]:
                        reduced_is_between.append((supernode, (neighbours[0], other_neighbours[0])))

    print(reduced_is_from)
    print(reduced_is_between)
    print(sequence)

    while len(sequence) < len(required_deps):
        prior_length = len(sequence)
        for node, (neighbour, _) in reduced_is_from:
            if node in sequence and neighbour not in sequence:
                sequence.append(neighbour)

            if neighbour in sequence and node not in sequence:
                sequence.append(node)

        for node, (neighbour_0, neighbour_1) in reduced_is_between:
            if node in sequence and neighbour_0 in sequence and neighbour_1 not in sequence:
                sequence.append(neighbour_1)
            if node in sequence and neighbour_0 not in sequence and neighbour_1 in sequence:
                sequence.append(neighbour_0)
            if node not in sequence and neighbour_0 in sequence and neighbour_1 in sequence:
                sequence.append(node)

        print(f"Sequence length: {len(sequence)} of {len(required_deps)}")

        if target in sequence:
            break

        if len(sequence) == prior_length:
            print("STUCK")
            break

    print(sequence)


if __name__ == "__main__":
    bits = parse_input(true_data)
    dep_graph = build_dependencies(*bits)
    resolution_order = resolve_dependency_tree("SHOVEL", dep_graph)

    locations = build_path(*bits, resolution_order)
    print(locations["SHOVEL"])

    bits = parse_input_list(true_data)
    dep_graph = build_full_dependency_graph(*bits)
    full_path = resolve_full_dependency_graph("X", dep_graph)
    optimise_path("X", full_path, *bits)

    # resolution_order = resolve_dependency_tree("X", dep_graph)
    # locations = build_path(*bits, resolution_order)
    # print(locations["X"])