def dispatch(command: str | None):
    if command is None:
        return no_op, ()
    elif command == "[oct]":
        return to_oct, ()
    elif command == "[bksp]":
        return backspace, ()
    elif "*" in command:
        return multiply, (command[-2],)
    elif "/" in command:
        return divide, (command[-2],)
    elif "->" in command:
        return replace, (command[1], command[-2])
    else:
        return append, (command[1],)


def no_op(val: str):
    return val


def to_oct(val: str) -> str:
    return str(oct(int(val)))[2:]


def backspace(val: str) -> str:
    val = val[:-1]
    if len(val) == 0:
        val = "0"
    return val


def append(val: str, arg: str) -> str:
    if val == "0":
        return arg
    else:
        return val + arg


def replace(val: str, arg0: str, arg1: str) -> str:
    val = val.replace(arg0, arg1)
    return val


def multiply(val: str, arg: str):
    return str(int(val) * int(arg))


def divide(val: str, arg: str):
    return str(int(val) // int(arg))


def operate(current_value, operation):
    fun, args = dispatch(operation)
    new_value = fun(current_value, *args)
    if len(new_value) > 4:
        return current_value

    return new_value


def all_operation_combos(operations_list, n_reps):
    if n_reps == 1:
        return [[op] for op in operations_list]

    prev_ops = all_operation_combos(operations_list, n_reps-1)

    these_ops = []
    for prev_op in prev_ops:
        for op in operations_list:
            these_ops.append(prev_op + [op])

    return these_ops


def step(operations_list, n_reps=3):
    seen_values = set()

    op_combos = all_operation_combos(operations_list + [None], n_reps)
    for op_combo in op_combos:
        value = "0"
        for op in op_combo:
            value = operate(value, op)

        seen_values.add(value)

    return seen_values


def all_possible_targets(operator_list):
    achieved = ["0"]
    explored = []

    while True:
        if len(achieved) == 0:
            break
        to_explore = achieved.pop(0)
        if to_explore in explored:
            continue

        for op in operator_list:
            result = operate(to_explore, op)
            if (result in achieved) or (result in explored):
                continue

            achieved.append(result)

        explored.append(to_explore)

        print(f"Achieved: {achieved[:5]}..., {len(achieved)} to explore")
        print(f"Explored: {explored[:5]}..., {len(explored)} explored")

    return explored


if __name__ == "__main__":
    test_operations = ("[9] [*9] [/2] [1->9] [oct] [bksp]").split(" ")

    out = step(test_operations, 3)
    print("Test (should be 4268):", sum(int(x) for x in out))

    input_operations = ("[*5] [oct] [7] [0->9] [bksp] [8] [1->9] [/3] [*6]").split(" ")
    out = step(input_operations, 3)
    print("Part 1:", sum(int(x) for x in out))

    out = all_possible_targets(test_operations)
    print("Test (should be 35332647):", sum(int(x) for x in out))

    out = all_possible_targets(input_operations)
    print("Part 2:", sum(int(x) for x in out))