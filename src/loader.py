"""Load benchmark instances from the repository's CSV dataset layout."""

import collections
import csv
import dataclasses
import os
import pathlib
import re
import typing


_REPOSITORY_ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA_DIR = (
    pathlib.Path(os.environ.get("KNAPSACK_DATA_DIR", _REPOSITORY_ROOT / "data"))
    .expanduser()
    .resolve()
)


@dataclasses.dataclass
class Instance:
    instance_id: str
    family: str
    n: int
    replicate: int
    capacity: int
    weights: list[int]
    profits: list[int]


def _data_files(n: int) -> tuple[pathlib.Path, pathlib.Path]:
    folder_name = f"knapsack_n{n:04d}"
    file_suffix = f"n{n:04d}.csv"
    folder = DATA_DIR / folder_name
    return folder / f"instances_{file_suffix}", folder / f"items_{file_suffix}"


def _required_int(value: str | None, field: str, instance_id: str) -> int:
    try:
        if value is None:
            raise ValueError
        return int(value)
    except ValueError as error:
        raise ValueError(
            f"Instance {instance_id!r} has a non-integer {field}: {value!r}"
        ) from error


def _open_csv(
    path: pathlib.Path, required_columns: set[str]
) -> tuple[typing.TextIO, csv.DictReader]:
    handle = path.open("r", newline="", encoding="utf-8-sig")
    reader = csv.DictReader(handle)
    missing_columns = required_columns.difference(reader.fieldnames or [])
    if missing_columns:
        handle.close()
        raise ValueError(
            f"CSV file {path} is missing required columns: "
            f"{', '.join(sorted(missing_columns))}"
        )
    return handle, reader


#! --- !#
def load_instances(
    n: int,
    limit: int | None = None,
    families: list[str] | None = None,
    per_family: int | None = None,
) -> list[Instance]:
    """Load instances of size ``n`` from their paired CSV files."""
    if not isinstance(n, int) or isinstance(n, bool) or n <= 0:
        raise ValueError("n must be a positive integer")
    if limit is not None and (not isinstance(limit, int) or limit < 0):
        raise ValueError("limit must be a non-negative integer or None")
    if per_family is not None and (not isinstance(per_family, int) or per_family < 0):
        raise ValueError("per_family must be a non-negative integer or None")

    instances_path, items_path = _data_files(n)
    for path in (instances_path, items_path):
        if not path.is_file():
            raise FileNotFoundError(f"Benchmark CSV file not found: {path}")

    metadata: list[tuple[int, str, str, int, int, int]] = []
    handle, reader = _open_csv(
        instances_path,
        {"instance_id", "family", "n", "replicate", "capacity"},
    )
    try:
        for row_number, row in enumerate(reader, start=2):
            instance_id = (row.get("instance_id") or "").strip()
            if not instance_id:
                raise ValueError(
                    f"CSV file {instances_path} has an empty instance_id "
                    f"on row {row_number}"
                )
            row_n = _required_int(row.get("n"), "n", instance_id)
            replicate = _required_int(row.get("replicate"), "replicate", instance_id)
            capacity = _required_int(row.get("capacity"), "capacity", instance_id)
            if row_n != n:
                raise ValueError(
                    f"Instance {instance_id!r} declares n={row_n}, expected n={n}"
                )
            if capacity < 0:
                raise ValueError(
                    f"Instance {instance_id!r} has negative capacity: {capacity}"
                )
            family = (row.get("family") or "").strip()
            metadata.append(
                (row_number, instance_id, family, row_n, replicate, capacity)
            )
    finally:
        handle.close()

    allowed_families = set(families) if families is not None else None
    candidates = [
        record
        for record in metadata
        if allowed_families is None or record[2] in allowed_families
    ]

    if per_family is not None:
        grouped_metadata: dict[str, list[tuple[int, str, str, int, int, int]]] = (
            collections.defaultdict(list)
        )
        for record in candidates:
            grouped_metadata[record[2]].append(record)
        retained_ids: set[str] = set()
        for family_records in grouped_metadata.values():
            ordered = sorted(family_records, key=lambda record: (record[4], record[0]))
            retained_ids.update(record[1] for record in ordered[:per_family])
        candidates = [record for record in candidates if record[1] in retained_ids]

    if limit is not None:
        candidates = candidates[:limit]

    selected = {record[1]: record for record in candidates}
    if not selected:
        return []

    grouped_items: dict[str, list[tuple[int, int, int]]] = collections.defaultdict(list)
    handle, items_reader = _open_csv(
        items_path, {"instance_id", "item_index", "weight", "profit"}
    )
    try:
        for row in items_reader:
            instance_id = (row.get("instance_id") or "").strip()
            if instance_id not in selected:
                continue
            item_index = _required_int(row.get("item_index"), "item_index", instance_id)
            weight = _required_int(row.get("weight"), "weight", instance_id)
            profit = _required_int(row.get("profit"), "profit", instance_id)
            if weight < 0:
                raise ValueError(
                    f"Instance {instance_id!r} has negative weight: {weight}"
                )
            if profit < 0:
                raise ValueError(
                    f"Instance {instance_id!r} has negative profit: {profit}"
                )
            grouped_items[instance_id].append((item_index, weight, profit))
    finally:
        handle.close()

    result: list[Instance] = []
    for _, instance_id, family, row_n, replicate, capacity in candidates:
        item_rows = grouped_items.get(instance_id, [])
        if not item_rows:
            raise ValueError(f"Instance {instance_id!r} is missing items")

        indexes = [item[0] for item in item_rows]
        if len(indexes) != len(set(indexes)):
            raise ValueError(
                f"Instance {instance_id!r} has duplicate item_index values"
            )
        if len(item_rows) != n:
            raise ValueError(
                f"Instance {instance_id!r} has {len(item_rows)} items; expected {n}"
            )

        item_rows.sort(key=lambda item: item[0])
        result.append(
            Instance(
                instance_id=instance_id,
                family=family,
                n=row_n,
                replicate=replicate,
                capacity=capacity,
                weights=[item[1] for item in item_rows],
                profits=[item[2] for item in item_rows],
            )
        )

    return result


def list_available_sizes() -> list[int]:
    """Return sizes with both expected benchmark files present."""
    sizes: set[int] = set()
    if not DATA_DIR.is_dir():
        return []

    for folder in DATA_DIR.iterdir():
        match = re.fullmatch(r"knapsack_n(\d+)", folder.name)
        if not folder.is_dir() or match is None:
            continue
        size = int(match.group(1))
        instances_path, items_path = _data_files(size)
        if instances_path.is_file() and items_path.is_file():
            sizes.add(size)
    return sorted(sizes)


def describe(instances: list[Instance]) -> None:
    """Print a compact summary of instances and their item values."""
    families = collections.Counter(instance.family for instance in instances)
    capacities = [instance.capacity for instance in instances]
    weights = [weight for instance in instances for weight in instance.weights]
    profits = [profit for instance in instances for profit in instance.profits]

    def bounds(values: list[int]) -> str:
        return f"min={min(values)}, max={max(values)}" if values else "min=n/a, max=n/a"

    print(f"Count: {len(instances)}")
    family_summary = (
        ", ".join(f"{family}: {count}" for family, count in sorted(families.items()))
        or "none"
    )
    print(f"Families: {family_summary}")
    print(f"Capacity: {bounds(capacities)}")
    print(f"Weight: {bounds(weights)}")
    print(f"Profit: {bounds(profits)}")


if __name__ == "__main__":
    loaded_instances = load_instances(n=10, limit=3)
    describe(loaded_instances)
    if loaded_instances:
        first = loaded_instances[0]
        print(f"First instance capacity: {first.capacity}")
        print(f"First instance weights: {first.weights}")
        print(f"First instance profits: {first.profits}")
