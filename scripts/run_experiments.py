#!/usr/bin/env python3
"""Reproduce the scheduling experiments and write result files."""

from __future__ import annotations

import argparse
import statistics
import sys
import time
import tracemalloc
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from io_utils import read_tasks, write_result, write_task_results
from scheduler import (
    solve_dp,
    solve_greedy_earliest_finish,
    verify_schedule,
)


DATASETS = (
    "medium_1k/tasks.tsv",
    "large_10k/tasks.tsv",
    "stress_100k/tasks.tsv",
    "dense_10k/tasks.tsv",
    "sparse_10k/tasks.tsv",
)


def measure(tasks, repeats: int) -> tuple[float, float, int, int]:
    durations: list[float] = []
    result = None
    for _ in range(repeats):
        start = time.perf_counter()
        result = solve_dp(tasks)
        durations.append((time.perf_counter() - start) * 1000.0)
    assert result is not None

    tracemalloc.start()
    memory_result = solve_dp(tasks)
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    verify_schedule(tasks, memory_result)
    if memory_result.max_value != result.max_value:
        raise RuntimeError("timing and memory runs produced different optima")

    verify_schedule(tasks, result)
    return statistics.median(durations), peak / (1024 * 1024), result.max_value, result.selected_count


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--data-root",
        type=Path,
        default=Path("student_data/02_scheduling"),
    )
    parser.add_argument("--out-dir", type=Path, default=Path("results"))
    args = parser.parse_args()

    args.out_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    for relative_path in DATASETS:
        tasks = read_tasks(args.data_root / relative_path)
        repeats = 3 if len(tasks) >= 100_000 else 5
        median_ms, peak_mib, max_value, selected_count = measure(tasks, repeats)
        dataset = Path(relative_path).parent.name
        write_result(args.out_dir / f"{dataset}_result.tsv", solve_dp(tasks))
        rows.append(
            (
                dataset,
                len(tasks),
                max_value,
                selected_count,
                f"{median_ms:.3f}",
                f"{peak_mib:.3f}",
            )
        )
        print(
            f"{dataset}: n={len(tasks)}, value={max_value}, "
            f"selected={selected_count}, median={median_ms:.3f} ms, "
            f"peak={peak_mib:.3f} MiB"
        )
    write_task_results(args.out_dir / "experiments.tsv", rows)

    counterexample = read_tasks(
        args.data_root / "greedy_counterexample.tsv"
    )
    greedy = solve_greedy_earliest_finish(counterexample)
    optimal = solve_dp(counterexample)
    print(
        f"greedy_counterexample: greedy={greedy.max_value} "
        f"({greedy.selected_ids}), optimal={optimal.max_value} "
        f"({optimal.selected_ids})"
    )
    write_result(args.out_dir / "greedy_counterexample_result.tsv", optimal)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
