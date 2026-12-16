****# Knapsack Algorithms Analysis

Implementation and experimental performance analysis of the **0/1 Knapsack** and **Fractional Knapsack** problems: exhaustive search (DFS and BFS), dynamic programming, and greedy strategies, evaluated on the provided benchmark datasets.

## Context

| | |
|---|---|
| **University** | USTHB, Bab-Ezzouar |
| **Faculty** | Computer Science |
| **Program** | SOFT.ENG-ING3 |
| **Course** | Advanced Algorithms and Complexity, 2026/2027 |
| **Supervisor** | Dr. D. Anane |
| **Report deadline** | 17 December 2026, 10:00 AM |

## Team

| Member | Student ID | Responsibility |
|---|---|---|
| Ben Yahia Zakaria Abderrahim | 242431757316 | TBD |
| Bouadma Mohamed Abderrahmane | 242431448608 | TBD |
| Derouaz Youcef Islam | 242431707016 | TBD |

## Project Scope

**Part 1: 0/1 Knapsack**
- Exhaustive search: recursive DFS, iterative DFS, iterative BFS
- Dynamic programming: top-down (memoization), bottom-up (tabulation)

**Part 2: Fractional Knapsack**
- Greedy strategy 1: highest value first
- Greedy strategy 2: lowest weight first
- Greedy strategy 3: highest value-to-weight ratio first

Every algorithm returns both the optimal value and the corresponding solution (selected items, and fractions for the fractional variant).

**Experimental evaluation**
- Execution time comparison across all algorithms and instance sizes
- Verification of solutions against the reference results
- Report of timeouts and resource limits (no estimated times)
- Comparison of theoretical complexity and empirical behavior

## Repository Structure
```
knapsack-algorithms-analysis/
src/
├── loader.py
├── run_experiments.py
└── exhaustive/
    ├── recursive_dfs.py
    ├── iterative_dfs.py
    └── bfs.py       # Algorithms, dataset loader, and experiment runner
├── data/       # Benchmark datasets (not tracked by Git, see data/README.md)
├── results/    # Measurements, tables, and graphs
├── report/     # Technical report
└── README.md
```
## Getting Started

> TBD once the code is written: Python version, required packages, and the commands to reproduce the experiments.

## Experimental Setup

> TBD: language and version, hardware, repetitions per measurement, and timeout policy. These will be identical for every comparison.

## Results

> TBD: tables and graphs are stored in `results/`, and the full analysis is in the report under `report/`.

## Status

- [ ] Recursive DFS
- [ ] Iterative DFS
- [ ] BFS
- [ ] Dynamic programming, top-down
- [ ] Dynamic programming, bottom-up
- [ ] Greedy strategies (3)
- [ ] Experiment runner
- [ ] Results and graphs
- [ ] Technical report
