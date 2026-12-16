import csv
import multiprocessing
import time
from pathlib import Path

import pytest

from src import common
from src.harness import append_record, run_one
from src.loader import Instance


@pytest.fixture
def tiny_instance() -> Instance:
    return Instance(
        instance_id="tiny-01",
        family="test",
        n=2,
        replicate=1,
        capacity=1,
        weights=[1, 2],
        profits=[5, 4],
    )


def _register(monkeypatch: pytest.MonkeyPatch, name: str, module_path: str) -> None:
    monkeypatch.setitem(common.ALGORITHMS_01, name, module_path)


def test_run_one_normal_algorithm(
    tiny_instance: Instance, monkeypatch: pytest.MonkeyPatch
) -> None:
    _register(monkeypatch, "harness_fake_normal", "tests.harness_fake_normal")

    record = run_one(
        "harness_fake_normal",
        tiny_instance,
        timeout_s=5,
        repeats=2,
        measure_memory=False,
    )

    assert record["status"] == "ok"
    assert record["value"] == 5
    assert record["selected"] == "0"
    assert record["repeats_done"] == 2
    assert record["verified"] is True
    assert record["time_s"] >= 0
    assert record["peak_mem_mb"] is None


def test_run_one_sleeping_algorithm_times_out_and_is_killed(
    tiny_instance: Instance, monkeypatch: pytest.MonkeyPatch
) -> None:
    name = "harness_fake_sleep"
    _register(monkeypatch, name, "tests.harness_fake_sleep")
    started = time.monotonic()

    record = run_one(
        name,
        tiny_instance,
        timeout_s=0.5,
        repeats=1,
        measure_memory=False,
    )
    elapsed = time.monotonic() - started

    assert record["status"] == "timeout"
    assert record["time_s"] is None
    assert record["repeats_done"] == 0
    assert 0.5 <= elapsed < 4.0
    assert not any(
        process.name == f"knapsack-harness-{name}"
        for process in multiprocessing.active_children()
    )


def test_run_one_reports_algorithm_exception(
    tiny_instance: Instance, monkeypatch: pytest.MonkeyPatch
) -> None:
    _register(monkeypatch, "harness_fake_error", "tests.harness_fake_error")

    record = run_one(
        "harness_fake_error",
        tiny_instance,
        timeout_s=5,
        repeats=1,
        measure_memory=False,
    )

    assert record["status"] == "error"
    assert "expected test failure" in record["error"]
    assert record["repeats_done"] == 0
    assert record["time_s"] is None


def test_run_one_records_infeasible_answer(
    tiny_instance: Instance, monkeypatch: pytest.MonkeyPatch
) -> None:
    _register(monkeypatch, "harness_fake_infeasible", "tests.harness_fake_infeasible")

    record = run_one(
        "harness_fake_infeasible",
        tiny_instance,
        timeout_s=5,
        repeats=1,
        measure_memory=False,
    )

    assert record["status"] == "ok"
    assert record["verified"] is False
    assert "capacity" in record["error"]


def test_append_record_writes_header_once_and_appends_rows(tmp_path: Path) -> None:
    record = {
        "algo": "sample",
        "variant": "01",
        "instance_id": "tiny-01",
        "family": "test",
        "n": 2,
        "capacity": 1,
        "status": "ok",
        "value": 5,
        "time_s": 0.01,
        "peak_mem_mb": None,
        "repeats_done": 1,
        "verified": True,
        "error": None,
        "selected": "0",
    }

    path = append_record(record, tmp_path)
    append_record(record, tmp_path)

    with path.open("r", newline="", encoding="utf-8") as csv_file:
        rows = list(csv.DictReader(csv_file))
    with path.open("r", newline="", encoding="utf-8") as csv_file:
        raw_rows = list(csv.reader(csv_file))

    assert len(rows) == 2
    assert raw_rows[0].count("algo") == 1
    assert rows[0]["selected"] == "0"
