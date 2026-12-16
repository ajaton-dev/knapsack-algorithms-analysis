"""
Task 1 - Part B : Iterative Breadth-First Search (BFS) for the 0/1 Knapsack Problem
-------------------------------------------------------------------------------------
The decision tree has n+1 levels. Level i contains every *feasible* partial
solution obtained after deciding items 0..i-1 (item taken / not taken).
BFS builds the tree level by level using a FIFO queue (here: the current level
list -> the next level list). After the last level, every node in the queue is
a complete feasible solution and we keep the best one.

Node representation : (weight, value, mask)
    weight : total weight of the chosen items
    value  : total value of the chosen items
    mask   : integer bitmask, bit k = 1  <=>  item k (0-based) is selected
             (compact: one int instead of a list per node -> less memory)

Only infeasible branches (weight > W) are discarded; there is NO bounding /
dominance pruning, so the algorithm remains a true exhaustive search
(worst case O(2^n) time and O(2^n) memory: the last level may hold 2^n nodes).
"""

from collections import deque


def solve(weights, profits, capacity):
    """
    Solve 0/1 knapsack by breadth-first search.

    Returns (best_value, selected_indices), with 0-based item indices.
    """
    if len(weights) != len(profits):
        raise ValueError("weights and profits must have the same length")
    if capacity < 0:
        raise ValueError("capacity must be non-negative")
    if any(weight < 0 for weight in weights):
        raise ValueError("weights must be non-negative")

    n = len(weights)
    queue = deque([(0, 0, 0)])          # root: empty selection

    for i in range(n):                  # level i : decide item i
        wi, pi, bit = weights[i], profits[i], 1 << i
        next_level = deque()
        append = next_level.append

        while queue:
            w, profit, mask = queue.popleft()     # dequeue (FIFO)

            append((w, profit, mask))             # branch 1: exclude item i
            if w + wi <= capacity:                # branch 2: include item i
                append((w + wi, profit + pi, mask | bit))

        queue = next_level

    # last level = all complete feasible solutions
    _, best_value, best_mask = max(queue, key=lambda node: node[1])
    selected = [k for k in range(n) if (best_mask >> k) & 1]
    return best_value, selected


if __name__ == "__main__":
    best_value, selected_indices = solve([10, 20, 30], [60, 100, 120], 50)
    print("best value:", best_value)
    print("selected indices (0-based):", selected_indices)
