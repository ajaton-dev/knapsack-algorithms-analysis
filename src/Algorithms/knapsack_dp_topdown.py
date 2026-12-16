"""Top-down memoized dynamic programming for 0/1 knapsack.

State f(i, c) is the best profit using the first i items within capacity c.
Each state is memoized. The function returns (best_value, selected_indices),
where indices are 0-based.
"""

import sys
from functools import lru_cache


def solve(weights, profits, capacity):
    """Solve 0/1 knapsack by top-down DP; return value and 0-based indices."""
    if len(weights) != len(profits):
        raise ValueError("weights and profits must have the same length")
    if capacity < 0:
        raise ValueError("capacity must be non-negative")
    if any(weight < 0 for weight in weights):
        raise ValueError("weights must be non-negative")

    n = len(weights)
    old_recursion_limit = sys.getrecursionlimit()
    sys.setrecursionlimit(max(old_recursion_limit, n + 1000))

    @lru_cache(maxsize=None)
    def f(i, c):
        if i == 0:
            return 0

        best_without = f(i - 1, c)
        wi = weights[i - 1]
        if wi <= c:
            best_with = f(i - 1, c - wi) + profits[i - 1]
            return max(best_without, best_with)
        return best_without

    try:
        best_value = f(n, capacity)
        selected_indices = []
        remaining_capacity = capacity

        for i in range(n, 0, -1):
            if f(i, remaining_capacity) != f(i - 1, remaining_capacity):
                selected_indices.append(i - 1)
                remaining_capacity -= weights[i - 1]

        selected_indices.reverse()
        return best_value, selected_indices
    finally:
        sys.setrecursionlimit(old_recursion_limit)


if __name__ == "__main__":
    best_value, selected_indices = solve([10, 20, 30], [60, 100, 120], 50)
    print("best value:", best_value)
    print("selected indices (0-based):", selected_indices)
