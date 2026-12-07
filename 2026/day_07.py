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


def build_dependencies(is_at, is_between, is_from):
    dep_graph = {}
    for node in is_at:
        dep_graph[node] = ()

    for node, neighbours in is_between.items():
        dep_graph[node] = neighbours

    for node, (neighbours, _) in is_from.items():
        dep_graph[node] = (neighbours,)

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

    print(resolution_order)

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


if __name__ == "__main__":
    bits = parse_input(true_data)
    dep_graph = build_dependencies(*bits)
    resolution_order = resolve_dependency_tree("SHOVEL", dep_graph)

    locations = build_path(*bits, resolution_order)
    print(locations["SHOVEL"])

    resolution_order = resolve_dependency_tree("X", dep_graph)
    locations = build_path(*bits, resolution_order)
    print(locations["X"])