import csv
from pathlib import Path

import pytest

from src import loader


@pytest.fixture
def dataset(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[Path, Path]:
    data_dir = tmp_path / "data"
    folder = data_dir / "knapsack_n0003"
    folder.mkdir(parents=True)
    instances_path = folder / "instances_n0003.csv"
    items_path = folder / "items_n0003.csv"

    with instances_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["instance_id", "family", "n", "replicate", "capacity"])
        writer.writerow(["KB000001", "alpha", 3, 2, 20])
        writer.writerow(["KB000002", "alpha", 3, 1, 25])

    with items_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["instance_id", "item_index", "weight", "profit"])
        writer.writerows(
            [
                ["KB000001", 3, 30, 300],
                ["KB000002", 2, 22, 220],
                ["KB000001", 1, 10, 100],
                ["KB000002", 3, 33, 330],
                ["KB000001", 2, 20, 200],
                ["KB000002", 1, 11, 110],
            ]
        )

    monkeypatch.setattr(loader, "DATA_DIR", data_dir)
    return instances_path, items_path


def test_loads_items_in_item_index_order_and_preserves_capacity(dataset) -> None:
    instances = loader.load_instances(3)

    assert len(instances) == 2
    assert instances[0].instance_id == "KB000001"
    assert instances[0].capacity == 20
    assert instances[0].weights == [10, 20, 30]
    assert instances[0].profits == [100, 200, 300]
    assert instances[1].capacity == 25
    assert instances[1].weights == [11, 22, 33]
    assert instances[1].profits == [110, 220, 330]


def test_missing_item_raises_error(dataset) -> None:
    _, items_path = dataset
    with items_path.open("r", newline="", encoding="utf-8") as file:
        rows = list(csv.reader(file))
    rows = [row for row in rows if row[:2] != ["KB000002", "2"]]
    with items_path.open("w", newline="", encoding="utf-8") as file:
        csv.writer(file).writerows(rows)

    with pytest.raises(ValueError, match="items"):
        loader.load_instances(3)


def test_family_filter_per_family_and_limit(dataset) -> None:
    assert [
        item.instance_id for item in loader.load_instances(3, families=["alpha"])
    ] == [
        "KB000001",
        "KB000002",
    ]
    assert [item.instance_id for item in loader.load_instances(3, per_family=1)] == [
        "KB000002"
    ]
    assert [item.instance_id for item in loader.load_instances(3, limit=1)] == [
        "KB000001"
    ]
    assert loader.load_instances(3, families=["missing"]) == []
