## Benchmark data

Benchmark CSVs are intentionally excluded from Git because the datasets are large. Obtain the data archive from the project team/shared drive and place the extracted files in this directory, preserving the names and structure below.

For each supported item count `N`, the loader expects:

```text
data/
	knapsack_nNNNN/
		instances_nNNNN.csv
		items_nNNNN.csv
```

`NNNN` is the item count padded to at least four digits (for example, `10` becomes `0010`; larger counts such as `10000` are not truncated).

### Required columns

`instances_nNNNN.csv`:

| Column | Meaning |
|---|---|
| `instance_id` | Unique identifier for this instance |
| `family` | Instance family name |
| `n` | Number of items; must match the directory size |
| `replicate` | Replicate/order identifier |
| `capacity` | Non-negative knapsack capacity |

`items_nNNNN.csv`:

| Column | Meaning |
|---|---|
| `instance_id` | Parent instance identifier |
| `item_index` | Item index used to order items within the instance |
| `weight` | Non-negative item weight |
| `profit` | Non-negative item profit/value |

Each instance must have exactly `n` item rows with unique item indices. The loader sorts each instance's weights and profits by `item_index`, so algorithms receive aligned lists and return zero-based positions into those lists.

By default, the loader reads this directory. To use a different local dataset location, set the `KNAPSACK_DATA_DIR` environment variable to its absolute path before running the tools.

Do not place experiment output CSVs here; those belong in the repository-level `results/` directory.
