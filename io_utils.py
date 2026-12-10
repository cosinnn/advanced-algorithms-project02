"""Input and output helpers for TSV task files."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Iterable

from scheduler import ScheduleResult, Task


REQUIRED_COLUMNS = ("task_id", "start", "end", "value")


def read_tasks(path: str | Path) -> list[Task]:
    tasks: list[Task] = []
    seen_ids: set[str] = set()
    with Path(path).open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        if reader.fieldnames is None:
            raise ValueError(f"{path}: missing header")
        missing = [name for name in REQUIRED_COLUMNS if name not in reader.fieldnames]
        if missing:
            raise ValueError(f"{path}: missing columns: {', '.join(missing)}")

        for line_number, row in enumerate(reader, start=2):
            task_id = (row.get("task_id") or "").strip()
            if not task_id:
                raise ValueError(f"{path}:{line_number}: empty task_id")
            if task_id in seen_ids:
                raise ValueError(f"{path}:{line_number}: duplicate task_id {task_id!r}")
            seen_ids.add(task_id)
            try:
                task = Task(
                    task_id=task_id,
                    start=int(row["start"]),
                    end=int(row["end"]),
                    value=int(row["value"]),
                )
            except (KeyError, TypeError, ValueError) as error:
                raise ValueError(f"{path}:{line_number}: invalid task data") from error
            tasks.append(task)
    return tasks


def write_result(path: str | Path, result: ScheduleResult) -> None:
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        "max_value\tselected_count\tselected_ids\n" + result.tsv_row() + "\n",
        encoding="utf-8",
    )


def write_task_results(
    path: str | Path,
    rows: Iterable[tuple[str, int, int, float, float, int]],
) -> None:
    """Write the experiment table used by the report."""

    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(
            [
                "dataset",
                "task_count",
                "max_value",
                "selected_count",
                "solve_ms_median",
                "peak_mib",
            ]
        )
        writer.writerows(rows)
