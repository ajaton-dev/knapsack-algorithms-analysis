# Algorithm contributions

Add each algorithm as a Python module in this directory (or a descriptive subdirectory). Every module must expose `solve(weights, profits, capacity)` and return the result shape for its variant:

- **0/1:** `(best_value, selected_indices)`, where the selected item indices are sorted, zero-based Python integers.
- **Fractional:** `(best_value, fractions)`, where `fractions` maps zero-based indices to values in `(0, 1]` and contains no zero-fraction entries.

Example module layout:

```text
src/Algorithms/
  recursive_dfs.py
  iterative_dfs.py
  bfs.py
  dp_topdown.py
  dp_bottomup.py
  greedy_value.py
  greedy_weight.py
  greedy_ratio.py
```

Register each module in `src/common.py`. Registry paths are import paths relative to `src`, for example:

```python
ALGORITHMS_01 = {
    "recursive_dfs": "Algorithms.recursive_dfs",
    "iterative_dfs": "Algorithms.iterative_dfs",
    "bfs": "Algorithms.bfs",
    "dp_topdown": "Algorithms.dp_topdown",
    "dp_bottomup": "Algorithms.dp_bottomup",
}

ALGORITHMS_FRAC = {
    "greedy_value": "Algorithms.greedy_value",
    "greedy_weight": "Algorithms.greedy_weight",
    "greedy_ratio": "Algorithms.greedy_ratio",
}
```

Keep the capitalization consistent in filenames and registry paths; GitHub/Linux imports are case-sensitive. The project currently uses `src/Algorithms/`, with a capital `A`.

The runner loads benchmark instances and the harness invokes the registered `solve` function with fresh weights/profits lists and the capacity. Algorithm code must not read dataset files, print, mutate inputs, time itself, or keep state between calls. Use `src/check_contract.py` and `python -m pytest` from the repository root to check the interface. Once registered, run experiments from the repository root, for example:

```powershell
python src/run_experiments.py --algo recursive_dfs --variant 01 --sizes 10 --per_family 2
python src/run_experiments.py --algo greedy_ratio --variant frac --sizes 10 --per_family 2
```

Raw result CSVs are written to `results/raw_<algorithm>.csv`; do not hard-code output paths in solver modules.
