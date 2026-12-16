"""Spawn-importable timeout fake used by harness tests."""

import time


def solve(
    weights: list[int], profits: list[int], capacity: int
) -> tuple[int, list[int]]:
    while True:
        time.sleep(1)
