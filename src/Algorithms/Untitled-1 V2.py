
def solve(weights: list[int], profits: list[int], capacity: int) -> tuple[int, list[int]]:

    n = len(weights)

    best_value = 0
    best_items = []

    def dfs(i, current_weight, current_value, selected):

        nonlocal best_value, best_items

        # Base case: all items have been considered
        if i == n:

            if current_value > best_value:
                best_value = current_value
                best_items = selected.copy()

            return

        # Choice 1: Exclude current item
        dfs(i + 1, current_weight, current_value, selected)

        # Choice 2: Include current item (if it fits)
        if current_weight + weights[i] <= capacity:

            selected.append(i)

            dfs(
                i + 1,
                current_weight + weights[i],
                current_value + profits[i],
                selected
            )

            # Backtracking
            selected.pop()

    dfs(0, 0, 0, [])

    return best_value, best_items


# Example test
if __name__ == "__main__":

    weights = [2, 3, 4]
    profits = [3, 4, 5]
    capacity = 5

    value, selected = solve(weights, profits, capacity)

    print("Maximum value:", value)
    print("Selected items:", selected)






def solve(weights: list[int], profits: list[int], capacity: int) -> tuple[int, list[int]]:

    n = len(weights)

    # 1. Create the DP table
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]

    # 2. Fill the table
    for i in range(1, n + 1):

        for w in range(capacity + 1):

            # Choice 1: Exclude the current item
            dp[i][w] = dp[i - 1][w]

            # Choice 2: Include the current item
            if weights[i - 1] <= w:

                include = profits[i - 1] + dp[i - 1][w - weights[i - 1]]

                dp[i][w] = max(dp[i][w], include)

    # 3. Reconstruct the selected items
    selected = []
    w = capacity

    for i in range(n, 0, -1):

        if dp[i][w] != dp[i - 1][w]:

            selected.append(i - 1)
            w -= weights[i - 1]

    selected.reverse()

    # 4. Return the result
    return dp[n][capacity], selected


# Example test
if __name__ == "__main__":

    weights = [2, 3, 4]
    profits = [3, 4, 5]
    capacity = 5

    value, selected = solve(weights, profits, capacity)

    print("Maximum value:", value)
    print("Selected items:", selected)
