# Algorithm contributions

Each 0/1 or Fractional Knapsack implementation is a Python module in this directory. Every module must expose:

```python
solve(weights, profits, capacity)
```

The implementation must not mutate `weights` or `profits`, read files, print output, time itself, or retain state between calls. A memo table or cache may be created inside `solve`.

## Registered modules

| Variant | Registered name | Module |
|---|---|---|
| 0/1 | `knapsack_dfs` | `knapsack_dfs.py` |
| 0/1 | `knapsack_dfs_iterative` | `knapsack_dfs_iterative.py` |
| 0/1 | `knapsack_bfs` | `knapsack_bfs.py` |
| 0/1 | `knapsack_dp_topdown` | `knapsack_dp_topdown.py` |
| 0/1 | `knapsack_dp_bottomup` | `knapsack_dp_bottomup.py` |
| Fractional | `knapsack_fractional_highest_value` | `knapsack_fractional_highest_value.py` |
| Fractional | `knapsack_fractional_lowest_weight` | `knapsack_fractional_lowest_weight.py` |
| Fractional | `knapsack_fractional_ratio` | `knapsack_fractional_ratio.py` |

## Return contracts

### 0/1 Knapsack

Return:

```python
(best_value, selected_indices)
```

- `best_value` is an integer.
- `selected_indices` is a sorted list of unique, zero-based item indices.
- Duplicate indices and out-of-range indices are invalid.

### Fractional Knapsack

Return:

```python
(best_value, fractions)
```

- `best_value` is a numeric value.
- `fractions` is a dictionary mapping zero-based item indices to fractions in `(0, 1]`.
- Zero-fraction entries are unnecessary and should not be included.

## Registration

Register a module in `src/common.py` using the exact import path relative to `src`:

```python
ALGORITHMS_01 = {
    "knapsack_dfs": "Algorithms.knapsack_dfs",
    # Add other 0/1 implementations here.
}

ALGORITHMS_FRAC = {
    "knapsack_fractional_ratio": "Algorithms.knapsack_fractional_ratio",
    # Add other fractional implementations here.
}
```

Use the same capitalization in filenames and registry paths. This project uses `src/Algorithms/`, with a capital `A`; Linux and GitHub imports are case-sensitive.

## Validation and execution

Run the contract and project tests from the repository root:

```powershell
python src/check_contract.py
python -m pytest
```

Once registered, run a small 0/1 experiment:

```powershell
python src/run_experiments.py --algo knapsack_dfs --variant 01 --sizes 10 --per_family 2
```

Or a fractional experiment:

```powershell
python src/run_experiments.py --algo knapsack_fractional_ratio --variant frac --sizes 10 --per_family 2
```

The runner writes raw results to `results/raw_<registered_name>.csv`. Solver modules must not hard-code output paths.
