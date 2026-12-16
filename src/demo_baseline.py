"""A demonstration-only no-selection baseline, not a knapsack solver."""


def solve(
    weights: list[int], profits: list[int], capacity: int
) -> tuple[int, list[int]]:
    """Return the empty feasible selection so the harness demo can run."""
    return 0, []
