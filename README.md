# Knapsack Algorithms Analysis

This project compares algorithms for the **0/1 Knapsack** and **Fractional Knapsack** problems using the benchmark instances in `data/`. The experiment runner loads an instance, invokes a registered algorithm through an isolated harness process, verifies its returned solution, and appends a result row to `results/`.

## Project context

| | |
|---|---|
| University | USTHB, Bab-Ezzouar |
| Faculty | Computer Science |
| Program | SOFT.ENG-ING3 |
| Course | Advanced Algorithms and Complexity, 2026/2027 |
| Supervisor | Dr. D. Anane |

## Algorithms in scope

**0/1 Knapsack:** recursive DFS, iterative DFS, BFS, dynamic programming top-down, and dynamic programming bottom-up.

**Fractional Knapsack:** greedy by highest profit, greedy by lowest weight, and greedy by highest profit-to-weight ratio.

Algorithm implementations are contributed under `src/Algorithms/`. The directory's README describes the expected file layout and integration steps. Algorithms are not discoverable merely by adding a file: register each import path in `ALGORITHMS_01` or `ALGORITHMS_FRAC` in `src/common.py`.

## Setup

Requires Python 3.10 or newer and pytest for tests. The runner and harness use the Python standard library. The dataset files are not tracked in Git; obtain them as described in `data/README.md`.

Create and activate a virtual environment, then install pytest if it is not already available:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install pytest
```

Run the test suite from the repository root:

```powershell
python -m pytest
```

## Algorithm contract

Every module exposes `solve(weights, profits, capacity)` and must not mutate inputs, print, access files, or retain state between calls.

- 0/1 algorithms return `(best_value, selected_indices)`, with sorted, zero-based indices.
- Fractional algorithms return `(best_value, fractions)`, a mapping from zero-based indices to fractions in `(0, 1]`.

See `src/common.py` for verifiers and the registry. See `src/Algorithms/README.md` for a template and detailed integration guidance.

## Running experiments

After the algorithm has been implemented and registered, run one or more algorithms. For example:

```powershell
python src/run_experiments.py --algo recursive_dfs --variant 01 --sizes 10 20 --per_family 5 --timeout 30 --repeats 3
python src/run_experiments.py --algo greedy_ratio --variant frac --sizes 10 20 --dry_run
```

The runner validates algorithm names before running. `--resume` skips instance IDs already present in an algorithm's raw CSV. `--dry_run` lists selected workload sizes and estimated worst-case time without running solvers. Instance IDs selected per size are logged in `results/selected_instances_n<size>.txt`.

## Outputs

- `results/raw_<algorithm>.csv`: one flushed row per algorithm-instance run, including status, value, timing, memory, and verification.
- `results/skipped.csv`: larger sizes skipped after the configured timeout/memory-error threshold.
- `results/tables/` and `results/figures/`: reserved for generated analysis tables and plots when the analysis tool is available.

Result files are generated locally and should not be committed unless the team explicitly decides to publish them. Dataset CSVs are likewise excluded from Git.

## Team

| Member | Student ID | Responsibility |
|---|---|---|
| Ben Yahia Zakaria Abderrahim | 242431757316 | To be assigned |
| Bouadma Mohamed Abderrahmane | 242431448608 | To be assigned |
| Derouaz Youcef Islam | 242431707016 | To be assigned |
