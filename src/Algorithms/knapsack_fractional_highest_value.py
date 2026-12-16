"""
Part II - Fractional Knapsack
Strategy 1: Highest value first
"""

def solve(weights, profits, capacity):
    """
    Solve the fractional knapsack using the highest-value-first strategy.

    Returns
    -------
    Returns (value_obtained, fractions), where fractions maps 0-based item
    indices to fractions in [0, 1]. This strategy is not always optimal.
    """
    if len(weights) != len(profits):
        raise ValueError("weights and profits must have the same length")
    if capacity < 0:
        raise ValueError("capacity must be non-negative")
    if any(weight < 0 for weight in weights):
        raise ValueError("weights must be non-negative")
    if any(profit < 0 for profit in profits):
        raise ValueError("profits must be non-negative")

    remaining_capacity = capacity
    total_value = 0.0
    selected = {}

    order = sorted(range(len(weights)),
                   key=lambda index: profits[index],
                   reverse=True)

    for index in order:
        weight = weights[index]
        profit = profits[index]

        if weight == 0:
            fraction = 1.0
            if profit != 0:
                selected[index] = fraction
                total_value += profit
            continue

        if remaining_capacity == 0:
            break

        if weight <= remaining_capacity:
            fraction = 1.0
            remaining_capacity -= weight
        else:
            fraction = remaining_capacity / weight
            remaining_capacity = 0

        if fraction > 0:
            total_value += profit * fraction
            selected[index] = fraction

    return total_value, selected


if __name__ == "__main__":
    total_value, fractions = solve(
        [10, 20, 30], [60, 100, 120], 50
    )
    print("value obtained:", total_value)
    print("fractions by item index (0-based):", fractions)
