"""Spawn-importable infeasible-result fake used by harness tests."""


def solve(
    weights: list[int], profits: list[int], capacity: int
) -> tuple[int, list[int]]:
    return profits[1], [1]
