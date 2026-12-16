"""Iterative depth-first search for the 0/1 knapsack problem."""


def solve(weights: list[int], profits: list[int], capacity: int) -> tuple[int, list[int]]:
    """Return the best value and selected 0-based item indices."""
    if len(weights) != len(profits):
        raise ValueError("weights and profits must have the same length")
    if capacity < 0:
        raise ValueError("capacity must be non-negative")
    if any(weight < 0 for weight in weights):
        raise ValueError("weights must be non-negative")

    n = len(weights)
    best_value = 0
    best_mask = 0
    stack = [(0, 0, 0, 0)]

    while stack:
        i, current_weight, current_value, mask = stack.pop()

        if i == n:
            if current_value > best_value:
                best_value = current_value
                best_mask = mask
            continue

        stack.append((i + 1, current_weight, current_value, mask))

        next_weight = current_weight + weights[i]
        if next_weight <= capacity:
            stack.append((
                i + 1,
                next_weight,
                current_value + profits[i],
                mask | (1 << i),
            ))

    selected_indices = [i for i in range(n) if (best_mask >> i) & 1]
    return best_value, selected_indices


if __name__ == "__main__":
    best_value, selected_indices = solve([10, 20, 30], [60, 100, 120], 50)
    print("best value:", best_value)
    print("selected indices (0-based):", selected_indices)
