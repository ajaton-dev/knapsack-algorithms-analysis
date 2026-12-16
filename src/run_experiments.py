"""CLI for running registered knapsack algorithms across benchmark instances."""

from __future__ import annotations

import argparse
import csv
import sys
from collections import Counter
from pathlib import Path
from statistics import mean
from typing import Any, Sequence

try:
    from . import common, loader
    from .common import list_registered
    from .harness import append_record, run_one
    from .loader import Instance, list_available_sizes, load_instances
except ImportError:  # Support ``python src/run_experiments.py``.
    import common
    import loader
    from common import list_registered
    from harness import append_record, run_one
    from loader import Instance, list_available_sizes, load_instances


REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
RESULTS_DIR = REPOSITORY_ROOT / "results"


def _already_recorded(path: Path, algo: str) -> set[str]:
    if not path.is_file():
        return set()
    with path.open("r", newline="", encoding="utf-8") as csv_file:
        return {
            row.get("instance_id", "")
            for row in csv.DictReader(csv_file)
            if row.get("algo") == algo and row.get("instance_id")
        }


def _records_for_instances(
    path: Path, algo: str, instance_ids: set[str]
) -> dict[str, dict[str, str]]:
    records: dict[str, dict[str, str]] = {}
    if not path.is_file():
        return records
    with path.open("r", newline="", encoding="utf-8") as csv_file:
        for row in csv.DictReader(csv_file):
            instance_id = row.get("instance_id", "")
            if row.get("algo") == algo and instance_id in instance_ids:
                records[instance_id] = row
    return records


def _log_selected_instances(
    results_dir: Path, size: int, instances: list[Instance]
) -> None:
    path = results_dir / f"selected_instances_n{size}.txt"
    if path.exists():
        return
    results_dir.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as selection_file:
        for instance in instances:
            selection_file.write(f"{instance.instance_id}\n")
        selection_file.flush()


def _append_skipped(results_dir: Path, algo: str, size: int, reason: str) -> None:
    path = results_dir / "skipped.csv"
    results_dir.mkdir(parents=True, exist_ok=True)
    existing: set[tuple[str, str]] = set()
    if path.exists() and path.stat().st_size:
        with path.open("r", newline="", encoding="utf-8") as csv_file:
            existing = {
                (row.get("algo", ""), row.get("n", ""))
                for row in csv.DictReader(csv_file)
            }
    if (algo, str(size)) in existing:
        return
    with path.open("a", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=("algo", "n", "reason"))
        if path.stat().st_size == 0:
            writer.writeheader()
        writer.writerow({"algo": algo, "n": size, "reason": reason})
        csv_file.flush()


def _summary_line(algo: str, size: int, records: list[dict[str, Any]]) -> str:
    counts = Counter(record.get("status", "error") for record in records)
    times = [
        float(record["time_s"])
        for record in records
        if record.get("status") == "ok" and record.get("time_s") not in (None, "")
    ]
    return (
        f"SUMMARY algo={algo} n={size} instances_run={len(records)} "
        f"ok={counts['ok']} timeouts={counts['timeout']} "
        f"errors={sum(count for status, count in counts.items() if status in {'error', 'memory_error', 'recursion_error', 'crashed'})} "
        f"verified={sum(record.get('verified') is True or record.get('verified') == 'True' for record in records)} "
        f"mean_time_s={mean(times) if times else 'n/a'}"
    )


def run_experiments(
    algos: Sequence[str],
    variant: str,
    sizes: Sequence[int] | None = None,
    per_family: int = 5,
    limit: int | None = None,
    timeout: float = 30.0,
    repeats: int = 3,
    resume: bool = False,
    stop_after_timeouts: int = 3,
    dry_run: bool = False,
    results_dir: str | Path | None = None,
) -> int:
    """Run the selected algorithms and return a process-style exit code."""
    if variant not in {"01", "frac"}:
        raise ValueError("variant must be '01' or 'frac'")
    if per_family < 0:
        raise ValueError("per_family must be non-negative")
    if limit is not None and limit < 0:
        raise ValueError("limit must be non-negative")
    if timeout <= 0:
        raise ValueError("timeout must be positive")
    if repeats <= 0:
        raise ValueError("repeats must be positive")
    if stop_after_timeouts <= 0:
        raise ValueError("stop_after_timeouts must be positive")

    registered = set(list_registered())
    invalid = [algo for algo in algos if algo not in registered]
    if invalid:
        print(
            "Error: algorithm(s) are not registered and importable: "
            + ", ".join(invalid),
            file=sys.stderr,
        )
        return 2

    selected_sizes = sorted(set(sizes if sizes is not None else list_available_sizes()))
    if not selected_sizes:
        print("No dataset sizes selected or available.", file=sys.stderr)
        return 2
    results_path = Path(results_dir) if results_dir is not None else RESULTS_DIR

    instances_by_size: dict[int, list[Instance]] = {}
    for size in selected_sizes:
        try:
            instances = load_instances(size, per_family=per_family, limit=limit)
        except (OSError, ValueError) as error:
            print(f"Error loading n={size}: {error}", file=sys.stderr)
            return 2
        instances_by_size[size] = instances

    if dry_run:
        total_instances = sum(len(items) for items in instances_by_size.values())
        for algo in algos:
            for size in selected_sizes:
                print(
                    f"DRY RUN algo={algo} n={size} instances={len(instances_by_size[size])}"
                )
        worst_case = total_instances * len(algos) * timeout
        print(
            f"DRY RUN total_instances={total_instances * len(algos)} "
            f"estimated_worst_case_s={worst_case}"
        )
        return 0

    for size, instances in instances_by_size.items():
        _log_selected_instances(results_path, size, instances)

    interrupted = False
    try:
        for algo in algos:
            stop_larger_sizes = False
            for size in selected_sizes:
                instances = instances_by_size[size]
                instance_ids = {instance.instance_id for instance in instances}
                raw_path = results_path / f"raw_{algo}.csv"
                prior_records = (
                    _records_for_instances(raw_path, algo, instance_ids)
                    if resume
                    else {}
                )
                already_recorded = (
                    _already_recorded(raw_path, algo) if resume else set()
                )
                size_records: list[dict[str, Any]] = list(prior_records.values())
                timeout_count = sum(
                    row.get("status") == "timeout" for row in size_records
                )
                memory_error_count = sum(
                    row.get("status") == "memory_error" for row in size_records
                )

                if stop_larger_sizes:
                    reason = stop_larger_sizes
                    _append_skipped(results_path, algo, size, reason)
                    print(f"SKIPPED algo={algo} n={size} reason={reason}")
                    continue

                for instance in instances:
                    if resume and instance.instance_id in already_recorded:
                        continue
                    try:
                        record = run_one(
                            algo,
                            instance,
                            variant=variant,
                            timeout_s=timeout,
                            repeats=repeats,
                        )
                    except KeyboardInterrupt:
                        record = {
                            "algo": algo,
                            "variant": variant,
                            "instance_id": instance.instance_id,
                            "family": instance.family,
                            "n": instance.n,
                            "capacity": instance.capacity,
                            "status": "interrupted",
                            "value": None,
                            "time_s": None,
                            "peak_mem_mb": None,
                            "repeats_done": 0,
                            "verified": None,
                            "error": "run interrupted by user",
                            "selected": "",
                        }
                        append_record(record, raw_path)
                        size_records.append(record)
                        interrupted = True
                        break

                    append_record(record, raw_path)
                    size_records.append(record)
                    status = record.get("status", "error")
                    if status == "timeout":
                        timeout_count += 1
                    elif status == "memory_error":
                        memory_error_count += 1
                    print(
                        f"algo={algo} n={size} instance_id={instance.instance_id} "
                        f"status={status} time_s={record.get('time_s')}"
                    )

                print(_summary_line(algo, size, size_records))
                if interrupted:
                    break

                failure_count = timeout_count + memory_error_count
                if failure_count >= stop_after_timeouts:
                    stop_larger_sizes = (
                        f"{failure_count} timeouts/memory errors reached threshold "
                        f"{stop_after_timeouts} at n={size}"
                    )
                elif instances and timeout_count == len(instances):
                    stop_larger_sizes = (
                        f"all {len(instances)} instances timed out at n={size}"
                    )

            if interrupted:
                break
    except KeyboardInterrupt:
        # Ctrl+C between instances: all completed records have already been
        # flushed, so the run can be resumed safely.
        interrupted = True
        print("Interrupted; completed records are saved.", file=sys.stderr)

    return 130 if interrupted else 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--algo", nargs="+", required=True, metavar="NAME")
    parser.add_argument("--variant", choices=("01", "frac"), required=True)
    parser.add_argument("--sizes", nargs="+", type=int, default=None)
    parser.add_argument("--per_family", type=int, default=5)
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--timeout", type=float, default=30.0)
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--stop_after_timeouts", type=int, default=3)
    parser.add_argument("--dry_run", action="store_true")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return run_experiments(
            algos=args.algo,
            variant=args.variant,
            sizes=args.sizes,
            per_family=args.per_family,
            limit=args.limit,
            timeout=args.timeout,
            repeats=args.repeats,
            resume=args.resume,
            stop_after_timeouts=args.stop_after_timeouts,
            dry_run=args.dry_run,
        )
    except KeyboardInterrupt:
        print("Interrupted; completed records are saved.", file=sys.stderr)
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
