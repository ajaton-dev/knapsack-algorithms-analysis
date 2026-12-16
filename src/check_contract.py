"""Run tiny contract checks against every registered algorithm.

Run from the repository root with ``python src/check_contract.py``. The
reference implementations in this file are intentionally limited to tiny
test cases and are not production knapsack solvers.
"""

from __future__ import annotations

import itertools
import io
import math
import sys
from contextlib import redirect_stdout
from pathlib import Path
from typing import Any

# Running this file directly places ``src`` rather than the repository root at
# the front of sys.path. Add the root so both ``common`` and registry package
# imports work consistently.
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

try:
    from common import (
        ALGORITHMS_01,
        ALGORITHMS_FRAC,
        get_algorithm,
        verify_01,
        verify_frac,
    )
except ImportError:  # Also support ``python -m src.check_contract``.
    from src.common import (
        ALGORITHMS_01,
        ALGORITHMS_FRAC,
        get_algorithm,
        verify_01,
        verify_frac,
    )


TOL = 1e-9


def brute_force_01(weights: list[int], profits: list[int], capacity: int) -> int:
    """Return the optimum value for a tiny instance by enumerating subsets."""
    best_value = 0
    for choices in itertools.product((False, True), repeat=len(weights)):
        total_weight = sum(weight for weight, chosen in zip(weights, choices) if chosen)
        if total_weight <= capacity:
            best_value = max(
                best_value,
                sum(profit for profit, chosen in zip(profits, choices) if chosen),
            )
    return best_value


def fractional_reference(
    weights: list[int], profits: list[int], capacity: int
) -> float:
    """Return the fractional optimum using a test-only ratio-greedy reference."""
    remaining = capacity
    value = 0.0
    # Zero-weight items can be taken in full; positive weights are ordered by
    # non-increasing profit-to-weight ratio with deterministic tie breaking.
    for index, weight in enumerate(weights):
        if weight == 0 and profits[index] > 0:
            value += profits[index]
    order = sorted(
        (index for index, weight in enumerate(weights) if weight > 0),
        key=lambda index: (-profits[index] / weights[index], index),
    )
    for index in order:
        if remaining <= 0:
            break
        fraction = min(1.0, remaining / weights[index])
        value += fraction * profits[index]
        remaining -= fraction * weights[index]
    return value


CASES: dict[str, tuple[list[int], list[int], int, bool]] = {
    "reference_instance": ([1, 2, 3], [6, 10, 12], 5, True),
    "zero_capacity": ([1, 2, 3], [6, 10, 12], 0, True),
    "all_items_heavier": ([4, 5, 6], [8, 11, 13], 3, False),
    "all_items_fit": ([1, 2, 3], [6, 10, 12], 6, True),
    "single_item_partial": ([4], [9], 2, True),
    "ties_equal_ratio": ([2, 3, 4], [4, 6, 8], 5, True),
    "ties_equal_weight": ([2, 2, 3], [9, 5, 7], 3, True),
}


def _check_algorithm(name: str, solve: Any, fractional: bool) -> bool:
    passed_all = True
    for case_name, (weights, profits, capacity, include_fractional) in CASES.items():
        if fractional and not include_fractional:
            continue
        original_weights = weights.copy()
        original_profits = profits.copy()
        captured_output = io.StringIO()
        try:
            with redirect_stdout(captured_output):
                value, solution = solve(weights, profits, capacity)
        except (
            Exception
        ) as error:  # A broken implementation should report FAIL, not abort.
            print(
                f"FAIL {name} [{case_name}]: solve raised {type(error).__name__}: {error}"
            )
            passed_all = False
            continue

        if weights != original_weights or profits != original_profits:
            print(f"FAIL {name} [{case_name}]: solve mutated an input list")
            passed_all = False
            continue
        if captured_output.getvalue():
            print(f"FAIL {name} [{case_name}]: solve wrote to standard output")
            passed_all = False
            continue

        if fractional:
            ok, message = verify_frac(
                weights, profits, capacity, value, solution, tol=TOL
            )
            if not ok:
                print(f"FAIL {name} [{case_name}]: verifier: {message}")
                passed_all = False
                continue

            expected = fractional_reference(weights, profits, capacity)
            if name in {"greedy_value", "greedy_weight"}:
                if value > expected + TOL:
                    print(
                        f"FAIL {name} [{case_name}]: value {value} exceeds "
                        f"fractional optimum {expected}"
                    )
                    passed_all = False
                    continue
            elif not math.isclose(value, expected, rel_tol=0.0, abs_tol=TOL):
                print(
                    f"FAIL {name} [{case_name}]: value {value} != "
                    f"fractional optimum {expected}"
                )
                passed_all = False
                continue
        else:
            ok, message = verify_01(weights, profits, capacity, value, solution)
            if not ok:
                print(f"FAIL {name} [{case_name}]: verifier: {message}")
                passed_all = False
                continue

            expected = brute_force_01(weights, profits, capacity)
            if value != expected:
                print(f"FAIL {name} [{case_name}]: value {value} != optimum {expected}")
                passed_all = False
                continue

        print(f"PASS {name} [{case_name}]")
    return passed_all


def main() -> int:
    failures = 0
    registered: list[tuple[str, bool]] = []
    registered.extend((name, False) for name in ALGORITHMS_01)
    registered.extend(
        (name, True) for name in ALGORITHMS_FRAC if name not in ALGORITHMS_01
    )

    for name, fractional in registered:
        try:
            solve = get_algorithm(name)
        except (ImportError, ValueError) as error:
            # Missing or unfinished teammate implementations are skipped.
            print(f"SKIP {name}: {error}")
            continue
        if not _check_algorithm(name, solve, fractional):
            failures += 1

    if not registered:
        print("No algorithms registered; no implementations to check.")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
