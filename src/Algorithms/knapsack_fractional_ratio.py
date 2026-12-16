"""
Part II - Fractional Knapsack
Strategy 3: Highest value-to-weight ratio first
"""

def solve(weights, profits, capacity):
    """
    Apply the fractional-knapsack strategy of choosing the highest
    value-to-weight ratio first.

    Returns (best_value, fractions), where fractions maps 0-based item
    indices to fractions in [0, 1].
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

    # Zero-weight items with positive value are always worth taking.
    for index, (weight, profit) in enumerate(zip(weights, profits)):
        if weight == 0 and profit > 0:
            selected[index] = 1.0
            total_value += profit

    order = sorted(
        (index for index, weight in enumerate(weights) if weight > 0),
        key=lambda index: profits[index] / weights[index],
        reverse=True,
    )

    for index in order:
        if remaining_capacity == 0:
            break

        weight = weights[index]
        profit = profits[index]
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
