"""Shared contracts and utilities for knapsack algorithm implementations.

Every algorithm accepts the same inputs: ``solve(weights: list[int],
profits: list[int], capacity: int)``. Implementations must not mutate either
input list, print output, read files, time themselves, or retain state between
calls. Per-call memo tables, caches, and other mutable state belong inside
``solve``.

0/1 algorithms return ``(best_value: int, selected: list[int])`` where
``selected`` contains sorted, zero-based item indices as plain Python ints.
Fractional algorithms return ``(best_value: float, fractions:
dict[int, float])``; the mapping contains only items with a fraction in
``(0, 1]``. Verifiers check feasibility and consistency, not optimality: when
multiple solutions tie, any feasible solution with the correct value is valid.
"""

from __future__ import annotations

from collections.abc import Callable
import importlib
import math
import sys
from types import ModuleType
from typing import Any


# Add implementations here as they become available. Importing this module
# never imports algorithm modules, so an unfinished teammate implementation
# cannot prevent the rest of the project from loading.
ALGORITHMS_01: dict[str, str] = {
    "knapsack_dfs": "Algorithms.knapsack_dfs",
    "knapsack_dfs_iterative": "Algorithms.knapsack_dfs_iterative",
    "knapsack_bfs": "Algorithms.knapsack_bfs",
    "knapsack_dp_topdown": "Algorithms.knapsack_dp_topdown",
    "knapsack_dp_bottomup": "Algorithms.knapsack_dp_bottomup",
}

ALGORITHMS_FRAC: dict[str, str] = {
    "knapsack_fractional_highest_value": "Algorithms.knapsack_fractional_highest_value",
    "knapsack_fractional_lowest_weight": "Algorithms.knapsack_fractional_lowest_weight",
    "knapsack_fractional_ratio": "Algorithms.knapsack_fractional_ratio",
}


def _import_algorithm(module_path: str) -> ModuleType:
    """Import a registry path in either package or direct-script context."""
    if __package__:
        package_prefix = f"{__package__}."
        if module_path.startswith(package_prefix):
            candidates = [module_path]
        else:
            candidates = [f"{package_prefix}{module_path}", module_path]
    elif not module_path.startswith("src."):
        candidates = [module_path, f"src.{module_path}"]
    else:
        candidates = [module_path]

    last_error: ModuleNotFoundError | None = None
    for candidate in dict.fromkeys(candidates):
        try:
            return importlib.import_module(candidate)
        except ModuleNotFoundError as error:
            last_error = error
            # Only try the alternate spelling when the candidate itself (or
            # its package prefix) is absent, not when its own dependency is.
            if not (error.name == candidate or candidate.startswith(f"{error.name}.")):
                raise ImportError(
                    f"Could not import algorithm module {candidate!r}: "
                    f"missing dependency {error.name!r}"
                ) from error

    raise ImportError(
        f"Could not import algorithm module {module_path!r}; tried "
        f"{', '.join(repr(path) for path in dict.fromkeys(candidates))}"
    ) from last_error


def get_algorithm(name: str) -> Callable[..., Any]:
    """Return a registered algorithm's ``solve`` function.

    Raises:
            ValueError: If ``name`` is not registered.
            ImportError: If its module cannot be imported or has no ``solve``.
            TypeError: If its ``solve`` attribute is not callable.
    """
    module_path = ALGORITHMS_01.get(name)
    if module_path is None:
        module_path = ALGORITHMS_FRAC.get(name)
    if module_path is None:
        raise ValueError(f"Unknown algorithm {name!r}; it is not registered")

    try:
        module = _import_algorithm(module_path)
    except ImportError as error:
        raise ImportError(
            f"Algorithm {name!r} is registered as {module_path!r}, but its "
            "module could not be loaded"
        ) from error

    solve = getattr(module, "solve", None)
    if solve is None:
        raise ImportError(
            f"Algorithm module {module_path!r} for {name!r} has no solve function"
        )
    if not callable(solve):
        raise TypeError(f"Algorithm module {module_path!r} has a non-callable solve")
    return solve


def list_registered() -> list[str]:
    """Return registered names whose modules expose an importable ``solve``."""
    names: list[str] = []
    for name in (*ALGORITHMS_01, *ALGORITHMS_FRAC):
        if name in names:
            continue
        try:
            get_algorithm(name)
        except (ImportError, TypeError, ValueError):
            continue
        names.append(name)
    return names


def raise_recursion_limit(n: int) -> None:
    """Ensure recursion can reach at least ``n`` levels plus a safety margin."""
    sys.setrecursionlimit(max(sys.getrecursionlimit(), n + 1000))


def _valid_problem(
    weights: list[int], profits: list[int], capacity: int
) -> tuple[bool, str]:
    if len(weights) != len(profits):
        return False, "weights and profits must have the same length"
    if capacity < 0:
        return False, "capacity must be non-negative"
    return True, ""


def verify_01(
    weights: list[int],
    profits: list[int],
    capacity: int,
    value: int,
    selected: list[int],
) -> tuple[bool, str]:
    """Check a 0/1 result for valid unique indices, feasibility, and value."""
    valid, message = _valid_problem(weights, profits, capacity)
    if not valid:
        return False, message
    if not isinstance(selected, list):
        return False, "selected must be a list of item indices"

    seen: set[int] = set()
    for index in selected:
        if type(index) is not int:
            return False, f"item index {index!r} is not a plain Python int"
        if not 0 <= index < len(weights):
            return False, f"item index {index} is out of range"
        if index in seen:
            return False, f"item index {index} is duplicated"
        seen.add(index)

    total_weight = sum(weights[index] for index in selected)
    if total_weight > capacity:
        return False, f"selected items weigh {total_weight}, over capacity {capacity}"

    expected_value = sum(profits[index] for index in selected)
    if value != expected_value:
        return False, f"reported value {value!r} does not match {expected_value}"
    return True, "ok"


def verify_frac(
    weights: list[int],
    profits: list[int],
    capacity: int,
    value: float,
    fractions: dict[int, float],
    tol: float = 1e-9,
) -> tuple[bool, str]:
    """Check fractional bounds, capacity feasibility, and value consistency."""
    valid, message = _valid_problem(weights, profits, capacity)
    if not valid:
        return False, message
    if not isinstance(tol, (int, float)) or isinstance(tol, bool):
        return False, "tol must be a finite non-negative number"
    if not math.isfinite(tol) or tol < 0:
        return False, "tol must be a finite non-negative number"
    if not isinstance(fractions, dict):
        return False, "fractions must be a dictionary of item indices to fractions"

    total_weight = 0.0
    expected_value = 0.0
    for index, fraction in fractions.items():
        if type(index) is not int or not 0 <= index < len(weights):
            return False, f"item index {index!r} is out of range or not a plain int"
        if not isinstance(fraction, (int, float)) or isinstance(fraction, bool):
            return False, f"fraction for item {index} must be a real number"
        if not math.isfinite(fraction) or not 0 < fraction <= 1:
            return False, f"fraction for item {index} must be in (0, 1]"
        total_weight += fraction * weights[index]
        expected_value += fraction * profits[index]

    if total_weight > capacity + tol:
        return False, f"selected items weigh {total_weight}, over capacity {capacity}"
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        return False, "reported value must be numeric"
    if not math.isfinite(value):
        return False, "reported value must be finite"
    difference = abs(value - expected_value)
    if difference > tol:
        return False, (
            f"reported value {value!r} does not match {expected_value} "
            f"within tolerance {tol}"
        )
    return True, "ok"
