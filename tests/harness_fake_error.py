"""Spawn-importable error fake used by harness tests."""


def solve(
    weights: list[int], profits: list[int], capacity: int
) -> tuple[int, list[int]]:
    raise RuntimeError("expected test failure")
