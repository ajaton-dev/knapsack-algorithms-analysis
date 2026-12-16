def solve(weights: list[int], profits: list[int], capacity: int) -> tuple[int, list[int]]:
    n = len(weights)
    best_value = 0
    best_items: list[int] = []

    def dfs(i: int, current_weight: int, current_value: int, selected: list[int]) -> None:
        nonlocal best_value, best_items

        if i == n:
            if current_value > best_value:
                best_value = current_value
                best_items = selected.copy()
            return

        dfs(i + 1, current_weight, current_value, selected)
        if current_weight + weights[i] <= capacity:
            selected.append(i)
            dfs(
                i + 1,
                current_weight + weights[i],
                current_value + profits[i],
                selected,
            )
            selected.pop()

    dfs(0, 0, 0, [])
    return best_value, best_items


if __name__ == "__main__":
    value, selected = solve([2, 3, 4], [3, 4, 5], 5)
    print("Maximum value:", value)
    print("Selected items:", selected)