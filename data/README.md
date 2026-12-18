# Benchmark data

The benchmark files are CSV inputs used by `src/loader.py`. They are organized by item count and instance family.

## Availability in this repository

The benchmark CSVs are intentionally excluded by the repository `.gitignore` because they are large. This workspace copy includes the data so the project can be demonstrated and experiments can be reproduced immediately. In a clean clone, obtain the data archive from the project team/shared drive and place the extracted files here, preserving the directory names and columns described below.

Do not move raw result files into `data/`; generated experiment data belongs under `results/`.

## Required directory structure

For each supported item count `N`, the loader expects:

```text
data/
  knapsack_nNNNN/
    instances_nNNNN.csv
    items_nNNNN.csv
```

`NNNN` is the item count padded to at least four digits. For example:

```text
data/knapsack_n0010/
data/knapsack_n10000/
```

The available benchmark directories include sizes from 10 through 10000 items.

## `instances_nNNNN.csv`

| Column | Meaning |
|---|---|
| `instance_id` | Unique identifier for this instance |
| `family` | Instance family name |
| `n` | Number of items; must match the directory size |
| `replicate` | Replicate/order identifier |
| `capacity` | Non-negative knapsack capacity |

## `items_nNNNN.csv`

| Column | Meaning |
|---|---|
| `instance_id` | Parent instance identifier |
| `item_index` | Item index used to order items within the instance |
| `weight` | Non-negative item weight |
| `profit` | Non-negative item profit/value |

Every instance must have exactly `n` item rows and unique item indices. The loader sorts weights and profits by `item_index`, so all algorithms receive aligned lists and must interpret indices as positions in those lists. The base position is zero.

## Selecting data location

By default, `src/loader.py` and `src/run_experiments.py` read this directory. To use another local dataset location, set:

```powershell
$env:KNAPSACK_DATA_DIR = "C:\absolute\path\to\data"
```

The alternate directory must preserve the `knapsack_nNNNN/instances_nNNNN.csv` and `knapsack_nNNNN/items_nNNNN.csv` structure.
