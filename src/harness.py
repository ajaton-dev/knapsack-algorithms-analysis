"""Isolated, repeatable measurement harness for registered knapsack algorithms."""

from __future__ import annotations

import csv
import math
import multiprocessing
import queue
import time
import tracemalloc
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

try:
    from . import common
    from .common import get_algorithm, verify_01, verify_frac
    from .loader import Instance
except ImportError:  # Support direct execution as ``python src/harness.py``.
    import common
    from common import get_algorithm, verify_01, verify_frac
    from loader import Instance


_RECORD_FIELDS = (
    "algo",
    "variant",
    "instance_id",
    "family",
    "n",
    "capacity",
    "status",
    "value",
    "time_s",
    "peak_mem_mb",
    "repeats_done",
    "verified",
    "error",
    "selected",
)


def _status_for_exception(error: Exception) -> tuple[str, str]:
    if isinstance(error, MemoryError):
        status = "memory_error"
    elif isinstance(error, RecursionError):
        status = "recursion_error"
    else:
        status = "error"
    return status, f"{type(error).__name__}: {error}"


def _send_failure(output: Any, error: Exception) -> None:
    status, message = _status_for_exception(error)
    output.put(("failure", status, message))


def _worker(
    algo_name: str,
    module_path: str | None,
    variant: str,
    weights: list[int],
    profits: list[int],
    capacity: int,
    repeats: int,
    measure_memory: bool,
    output: Any,
) -> None:
    """Resolve and run the algorithm in an isolated child process."""
    try:
        # A temporary parent-side registration (as used by tests and the demo)
        # is not inherited under spawn. Transfer only its import path, never a
        # callable, and let get_algorithm perform the actual resolution here.
        if module_path is not None:
            registry = (
                common.ALGORITHMS_FRAC if variant == "frac" else common.ALGORITHMS_01
            )
            registry.setdefault(algo_name, module_path)
        solve = get_algorithm(algo_name)
    except Exception as error:
        _send_failure(output, error)
        return

    last_value: Any = None
    last_solution: Any = None
    for _ in range(repeats):
        run_weights = weights.copy()
        run_profits = profits.copy()
        try:
            started = time.perf_counter()
            result = solve(run_weights, run_profits, capacity)
            elapsed = time.perf_counter() - started
            value, solution = result
        except Exception as error:
            _send_failure(output, error)
            return

        last_value = value
        last_solution = solution
        output.put(("timing", elapsed, value, solution))

    if measure_memory:
        # tracemalloc counts only Python-allocated memory, not total process RSS.
        run_weights = weights.copy()
        run_profits = profits.copy()
        try:
            tracemalloc.start()
            try:
                solve(run_weights, run_profits, capacity)
                _, peak = tracemalloc.get_traced_memory()
            finally:
                tracemalloc.stop()
        except Exception as error:
            _send_failure(output, error)
            return
        output.put(("memory", peak / 1024 / 1024))

    output.put(("done", last_value, last_solution))


def _stop_process(process: multiprocessing.Process) -> None:
    if process.is_alive():
        process.terminate()
        process.join(timeout=0.25)
    if process.is_alive():
        process.kill()
        process.join(timeout=0.25)
    elif process.exitcode is None:
        process.join(timeout=0.25)


def _receive_event(
    output: Any, process: multiprocessing.Process, timeout_s: float
) -> tuple[Any | None, str | None]:
    """Read one child event, enforcing a parent-side deadline."""
    deadline = time.monotonic() + timeout_s
    while True:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            if process.is_alive():
                _stop_process(process)
                return None, "timeout"
            return None, "crashed"
        try:
            return output.get(timeout=min(remaining, 0.05)), None
        except queue.Empty:
            # Keep polling until the deadline: a child that has just exited may
            # still have a message being flushed from its multiprocessing Queue.
            continue


def _format_solution(variant: str, solution: Any) -> str:
    if variant == "01":
        return " ".join(str(index) for index in solution)
    return " ".join(
        f"{index}:{float(fraction)}" for index, fraction in sorted(solution.items())
    )


def run_one(
    algo_name: str,
    instance: Instance,
    variant: str = "01",
    timeout_s: float = 30.0,
    repeats: int = 3,
    measure_memory: bool = True,
) -> dict[str, Any]:
    """Run one registered algorithm on one instance in a spawned child.

    Each timed solve receives fresh copies of the input lists. ``time_s`` is the
    mean of completed timed calls; memory measurement, when enabled, is a
    separate untimed call.
    """
    if variant not in {"01", "frac"}:
        raise ValueError("variant must be '01' or 'frac'")
    if isinstance(timeout_s, bool) or not isinstance(timeout_s, (int, float)):
        raise TypeError("timeout_s must be a positive finite number")
    if not math.isfinite(timeout_s) or timeout_s <= 0:
        raise ValueError("timeout_s must be a positive finite number")
    if type(repeats) is not int or repeats <= 0:
        raise ValueError("repeats must be a positive integer")

    record: dict[str, Any] = {
        "algo": algo_name,
        "variant": variant,
        "instance_id": instance.instance_id,
        "family": instance.family,
        "n": instance.n,
        "capacity": instance.capacity,
        "status": "error",
        "value": None,
        "time_s": None,
        "peak_mem_mb": None,
        "repeats_done": 0,
        "verified": None,
        "error": None,
        # Solution output is retained in this extra CSV field as required by
        # the result contract: indices for 0/1, idx:fraction pairs otherwise.
        "selected": "",
    }

    registry = common.ALGORITHMS_FRAC if variant == "frac" else common.ALGORITHMS_01
    module_path = registry.get(algo_name)
    context = multiprocessing.get_context("spawn")
    output = context.Queue()
    process = context.Process(
        target=_worker,
        name=f"knapsack-harness-{algo_name}",
        args=(
            algo_name,
            module_path,
            variant,
            list(instance.weights),
            list(instance.profits),
            instance.capacity,
            repeats,
            measure_memory,
            output,
        ),
    )

    completed_times: list[float] = []
    result_available = False
    last_solution: Any = None
    try:
        process.start()
    except Exception as error:
        record["status"], record["error"] = _status_for_exception(error)
        output.close()
        return record

    try:
        for _ in range(repeats):
            event, wait_status = _receive_event(output, process, float(timeout_s))
            if wait_status is not None:
                record["status"] = wait_status
                record["error"] = (
                    f"timed run exceeded timeout of {timeout_s} seconds"
                    if wait_status == "timeout"
                    else "child process exited without a result message"
                )
                break
            if event[0] == "failure":
                record["status"] = event[1]
                record["error"] = event[2]
                break
            if event[0] != "timing":
                record["status"] = "crashed"
                record["error"] = f"unexpected child message: {event[0]!r}"
                break

            completed_times.append(event[1])
            record["value"] = event[2]
            last_solution = event[3]
            result_available = True
            record["selected"] = _format_solution(variant, last_solution)
        else:
            record["status"] = "ok"
            if measure_memory:
                event, wait_status = _receive_event(output, process, float(timeout_s))
                if wait_status is not None:
                    record["status"] = wait_status
                    record["error"] = (
                        f"memory measurement exceeded timeout of {timeout_s} seconds"
                        if wait_status == "timeout"
                        else "child process exited without a memory result"
                    )
                elif event[0] == "memory":
                    record["peak_mem_mb"] = event[1]
                elif event[0] == "failure":
                    record["status"] = event[1]
                    record["error"] = event[2]
                else:
                    record["status"] = "crashed"
                    record["error"] = f"unexpected child message: {event[0]!r}"
    finally:
        record["repeats_done"] = len(completed_times)
        if completed_times:
            record["time_s"] = sum(completed_times) / len(completed_times)
        _stop_process(process)
        output.close()
        output.join_thread()

    if result_available:
        try:
            if variant == "01":
                verified, message = verify_01(
                    instance.weights,
                    instance.profits,
                    instance.capacity,
                    record["value"],
                    last_solution,
                )
            else:
                verified, message = verify_frac(
                    instance.weights,
                    instance.profits,
                    instance.capacity,
                    record["value"],
                    last_solution,
                )
            record["verified"] = verified
            if not verified and record["error"] is None:
                record["error"] = message
        except Exception as error:
            record["verified"] = False
            if record["error"] is None:
                record["error"] = (
                    f"verification failed: {type(error).__name__}: {error}"
                )

    return record


def append_record(record: dict[str, Any], path: str | Path) -> Path:
    """Append a record to an explicit CSV path or a directory's raw_<algo>.csv."""
    target = Path(path)
    if target.suffix.lower() != ".csv":
        target = target / f"raw_{record['algo']}.csv"
    target.parent.mkdir(parents=True, exist_ok=True)
    write_header = not target.exists() or target.stat().st_size == 0

    with target.open("a", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(
            csv_file, fieldnames=_RECORD_FIELDS, extrasaction="ignore"
        )
        if write_header:
            writer.writeheader()
        writer.writerow({field: record.get(field) for field in _RECORD_FIELDS})
        csv_file.flush()
    return target


def compare_algorithms(csv_paths: list[str | Path]) -> list[dict[str, Any]]:
    """Report same-instance value differences among successful CSV records.

    For repeated rows of an algorithm/instance, the last ``status=ok`` row in
    the input files is used. Fractional values use a 1e-9 comparison tolerance.
    """
    rows_by_instance: dict[tuple[str, str], dict[str, dict[str, str]]] = {}
    for csv_path in csv_paths:
        with Path(csv_path).open("r", newline="", encoding="utf-8") as csv_file:
            for row in csv.DictReader(csv_file):
                if row.get("status") != "ok":
                    continue
                instance_id = row.get("instance_id", "")
                variant = row.get("variant", "01")
                algo = row.get("algo", "")
                if not instance_id or not algo or not row.get("value"):
                    continue
                rows_by_instance.setdefault((instance_id, variant), {})[algo] = row

    mismatches: list[dict[str, Any]] = []
    for (instance_id, variant), algorithms in sorted(rows_by_instance.items()):
        names = sorted(algorithms)
        for position, algo_a in enumerate(names):
            for algo_b in names[position + 1 :]:
                row_a, row_b = algorithms[algo_a], algorithms[algo_b]
                try:
                    value_a = Decimal(row_a["value"])
                    value_b = Decimal(row_b["value"])
                except (InvalidOperation, KeyError):
                    continue
                if not value_a.is_finite() or not value_b.is_finite():
                    continue
                differs = (
                    value_a != value_b
                    if variant == "01"
                    else abs(value_a - value_b) > Decimal("1e-9")
                )
                if differs:
                    mismatches.append(
                        {
                            "instance_id": instance_id,
                            "variant": variant,
                            "algo_a": algo_a,
                            "algo_b": algo_b,
                            "value_a": row_a["value"],
                            "value_b": row_b["value"],
                        }
                    )
    return mismatches


def _demo() -> None:
    try:
        from .loader import load_instances
    except ImportError:
        from loader import load_instances

    instances = load_instances(n=10, limit=1)
    if not instances:
        print("No n=10 instances are available for the harness demo.")
        return

    algo_name = "demo_no_selection"
    registry = common.ALGORITHMS_01
    previous_path = registry.get(algo_name)
    registry[algo_name] = "demo_baseline"
    try:
        print(run_one(algo_name, instances[0], variant="01"))
    finally:
        if previous_path is None:
            registry.pop(algo_name, None)
        else:
            registry[algo_name] = previous_path


if __name__ == "__main__":
    multiprocessing.freeze_support()
    _demo()
