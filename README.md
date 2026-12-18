# Knapsack Algorithms Analysis

Python project for comparing five 0/1 Knapsack algorithms and three Fractional Knapsack greedy strategies. It provides a benchmark loader, isolated experiment harness, solution verification, raw result files, summary tables, graphs, and the academic report.

## Important: submitted vs. full benchmark report

There are two PDF/report artifacts. Their purposes and benchmark coverage are different:

| Artifact | Location | Status |
|---|---|---|
| Submitted/paper report | `Submitted_report.pdf` (repository root) | The PDF version handed out as the assignment submission. It is retained for the paper copy and does **not** execute the complete benchmark suite. It should not be used to infer that every benchmark case was run. |
| Full benchmark report | `report/FULL_BENCHMARK_REPORT.pdf` | The ready, complete report generated from the project benchmark sources in this repository. Use this PDF for the full experimental analysis and for reviewing the complete report workflow. |

The editable full report source is `report/report.tex`. It also uses the summary CSVs and graphs stored under `report/`.

## Project context

| | |
|---|---|
| University | USTHB, Bab-Ezzouar |
| Faculty | Computer Science |
| Program | SOFT.ENG-ING3 |
| Course | Advanced Algorithms and Complexity, 2026/2027 |
| Supervisor | Dr. D. Anane |

## Algorithms

### 0/1 Knapsack

| Registered name | Implementation | Theoretical time | Space |
|---|---|---|---|
| `knapsack_dfs` | Recursive DFS | $\Oh(2^n)$ | $\Oh(n)$ |
| `knapsack_dfs_iterative` | Iterative DFS | $\Oh(2^n)$ | $\Oh(n)$ |
| `knapsack_bfs` | Breadth-first search | $\Oh(2^n)$ | $\Oh(2^n)$ |
| `knapsack_dp_topdown` | Memoized dynamic programming | $\Oh(nW)$ | $\Oh(nW)$ |
| `knapsack_dp_bottomup` | Tabulated dynamic programming | $\Oh(nW)$ | $\Oh(nW)$ |

### Fractional Knapsack

| Registered name | Sorting/selection strategy |
|---|---|
| `knapsack_fractional_highest_value` | Highest profit first |
| `knapsack_fractional_lowest_weight` | Lowest weight first |
| `knapsack_fractional_ratio` | Highest profit-to-weight ratio first |

The implementations are in `src/Algorithms/`. Import and registration details are in `src/Algorithms/README.md`.

## Repository guide

| Path | Purpose |
|---|---|
| `src/common.py` | Shared algorithm registry, contracts, and solution verifiers |
| `src/loader.py` | Loads benchmark instances and aligned item lists |
| `src/harness.py` | Runs a solver in an isolated process and records time, memory, status, and verification |
| `src/run_experiments.py` | Selects instances and runs, resumes, and records experiments |
| `src/check_contract.py` | Checks algorithm-module contracts |
| `src/Algorithms/` | Eight algorithm implementations |
| `data/` | Benchmark CSV files and data-format documentation |
| `results/` | Raw experiment CSVs and selected-instance lists |
| `report/` | Full report source, graphs, summaries, and final PDF |
| `tests/` | Loader, harness, runner, and contract tests |

## Setup

Python 3.10 or newer and `pytest` are required. The benchmark runner itself uses the Python standard library.

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install pytest
```

Run all tests from the repository root:

```powershell
python -m pytest
```

The benchmark files are already present in this workspace. For a clean clone, retrieve the CSV data described in `data/README.md` before running experiments.

## Running experiments

Run one or more registered algorithms with the runner:

```powershell
python src/run_experiments.py --algo knapsack_dfs --variant 01 --sizes 10 20 --per_family 5 --timeout 30 --repeats 3
python src/run_experiments.py --algo knapsack_fractional_ratio --variant frac --sizes 10 20 --dry_run
```

Useful options:

- `--algo`: one or more registered algorithm names
- `--variant`: `01` or `frac`
- `--sizes`: item counts to benchmark
- `--per_family`: number of instances selected from each family
- `--timeout`: per-process solver timeout in seconds
- `--repeats`: repeated timed calls per instance
- `--resume`: skip instance IDs already completed in the raw CSV
- `--dry_run`: show the workload and estimated cost without executing solvers

By default, data is loaded from `data/`. Set `KNAPSACK_DATA_DIR` to an absolute alternate data directory if needed.

## Outputs and report coverage

- `results/raw_<algorithm>.csv` contains one flushed row per algorithm-instance run, including status, result, timing, memory, and verification.
- `results/skipped.csv` records experiments skipped by timeout or configured stopping rules.
- `results/selected_instances_n*.txt` records the instances selected for each item count.
- `report/Summary_CSVs/` contains processed tables used in the full report.
- `report/Graphs/` contains the figures used in the full report.

`Submitted_report.pdf` is the paper-handout artifact and should not be presented as the executable benchmark report. For the complete report, open `report/FULL_BENCHMARK_REPORT.pdf` or compile `report/report.tex`.

## Algorithm contract

All modules expose:

```python
solve(weights, profits, capacity)
```

The inputs must not be mutated or read from files, and each module must not print or retain state between calls.

- 0/1: `(best_value, selected_indices)`; indices are sorted, unique, and zero-based.
- Fractional: `(best_value, fractions)`; `fractions` maps zero-based indices to fractions in `(0, 1]`.

`src/common.py` verifies feasibility and value consistency. It verifies correctness of a returned solution, but not the optimality of a solution against an independent oracle.


## Team

| Member | Student ID | GitHub account | Responsibility |
|---|---|---|---|
| Ben Yahia Zakaria Abderrahim | 242431757316 | ajaton-dev | Experiment framework, benchmarking, results analysis, and report preparation |
| Bouadma Mohamed Abderrahmane | 242431448608 | abdoummm |  Algorithm design and implementation |
| Derouaz Youcef Islam | 242431707016 | youcefdr2006-lgtm | Algorithm design and implementation |
