"""Resolve policy cells by stable ID, with a position fallback for older snapshots."""

CORE_IDS = ("393c1f69", "3802a8f1", "policy")


def policy_index(cells):
    for index, cell in enumerate(cells):
        if cell.get("id") == "policy":
            return index
    return (35 if len(cells) == 42 else 39) - 1


def policy_cells(cells):
    if all(any(cell.get("id") == wanted for cell in cells) for wanted in CORE_IDS):
        by_id = {cell["id"]: cell for cell in cells}
        return [by_id[wanted] for wanted in CORE_IDS]
    return [cells[position - 1] for position in (6, 9, policy_index(cells) + 1)]


def exec_policy(cells, env):
    for cell in policy_cells(cells):
        exec("".join(cell["source"]), env)
    return env
