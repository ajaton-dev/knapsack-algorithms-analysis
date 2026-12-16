import csv
from pathlib import Path

import pytest

from src import common
from src import run_experiments as runner
from src.harness import append_record
from src.loader import Instance


def _instances(size: int, count: int = 2) -> list[Instance]:
    return [
        Instance(
            instance_id=f"n{size}-id{index}",
            family="tiny",
            n=size,
            replicate=index,
            capacity=1,
            weights=[1],
            profits=[5],
        )
        for index in range(count)
    ]


def _record(instance: Instance, status: str = "ok") -> dict[str, object]:
    return {
        "algo": "runner_fake_normal",
        "variant": "01",
        "instance_id": instance.instance_id,
        "family": instance.family,
        "n": instance.n,
        "capacity": instance.capacity,
        "status": status,
        "value": 5 if status == "ok" else None,
        "time_s": 0.01 if status == "ok" else None,
        "peak_mem_mb": None,
        "repeats_done": 1 if status == "ok" else 0,
        "verified": True if status == "ok" else None,
        "error": None,
        "selected": "0",
    }


def test_resume_skips_previously_recorded_instances(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    instances = _instances(10)
    monkeypatch.setitem(
        common.ALGORITHMS_01,
        "runner_fake_normal",
        "tests.harness_fake_normal",
    )
    monkeypatch.setattr(runner, "load_instances", lambda n, **kwargs: instances)
    first_record = _record(instances[0])
    append_record(first_record, tmp_path / "raw_runner_fake_normal.csv")
    calls: list[str] = []

    def fake_run_one(
        algo: str, instance: Instance, **kwargs: object
    ) -> dict[str, object]:
        calls.append(instance.instance_id)
        return _record(instance)

    monkeypatch.setattr(runner, "run_one", fake_run_one)

    exit_code = runner.run_experiments(
        algos=["runner_fake_normal"],
        variant="01",
        sizes=[10],
        resume=True,
        results_dir=tmp_path,
    )

    assert exit_code == 0
    assert calls == [instances[1].instance_id]
    with (tmp_path / "raw_runner_fake_normal.csv").open(
        "r", newline="", encoding="utf-8"
    ) as csv_file:
        rows = list(csv.DictReader(csv_file))
    assert [row["instance_id"] for row in rows] == [
        instances[0].instance_id,
        instances[1].instance_id,
    ]


def test_timeout_skip_rule_marks_larger_sizes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setitem(
        common.ALGORITHMS_01,
        "runner_fake_normal",
        "tests.harness_fake_normal",
    )
    instances_by_size = {10: _instances(10), 20: _instances(20)}
    monkeypatch.setattr(
        runner,
        "load_instances",
        lambda n, **kwargs: instances_by_size[n],
    )
    calls: list[tuple[str, int]] = []

    def fake_run_one(
        algo: str, instance: Instance, **kwargs: object
    ) -> dict[str, object]:
        calls.append((algo, instance.n))
        return _record(instance, status="timeout")

    monkeypatch.setattr(runner, "run_one", fake_run_one)

    exit_code = runner.run_experiments(
        algos=["runner_fake_normal"],
        variant="01",
        sizes=[10, 20],
        stop_after_timeouts=1,
        results_dir=tmp_path,
    )

    assert exit_code == 0
    assert calls == [("runner_fake_normal", 10), ("runner_fake_normal", 10)]
    with (tmp_path / "skipped.csv").open("r", newline="", encoding="utf-8") as csv_file:
        rows = list(csv.DictReader(csv_file))
    assert rows == [
        {
            "algo": "runner_fake_normal",
            "n": "20",
            "reason": "2 timeouts/memory errors reached threshold 1 at n=10",
        }
    ]


def test_dry_run_does_not_execute_or_write_results(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    instances = _instances(10)
    monkeypatch.setitem(
        common.ALGORITHMS_01,
        "runner_fake_normal",
        "tests.harness_fake_normal",
    )
    monkeypatch.setattr(runner, "load_instances", lambda n, **kwargs: instances)
    monkeypatch.setattr(
        runner,
        "run_one",
        lambda *args, **kwargs: pytest.fail("dry-run must not invoke run_one"),
    )

    exit_code = runner.run_experiments(
        algos=["runner_fake_normal"],
        variant="01",
        sizes=[10],
        timeout=2,
        dry_run=True,
        results_dir=tmp_path,
    )

    assert exit_code == 0
    output = capsys.readouterr().out
    assert "instances=2" in output
    assert "estimated_worst_case_s=4" in output
    assert list(tmp_path.iterdir()) == []
