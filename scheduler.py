"""Algorithms for the weighted interval scheduling problem."""

from __future__ import annotations

from bisect import bisect_right
from dataclasses import dataclass
from typing import Iterable, Sequence


@dataclass(frozen=True, slots=True)
class Task:
    task_id: str
    start: int
    end: int
    value: int

    def __post_init__(self) -> None:
        if not self.task_id:
            raise ValueError("task_id must not be empty")
        if self.start < 0:
            raise ValueError(f"task {self.task_id!r}: start must be non-negative")
        if self.start >= self.end:
            raise ValueError(f"task {self.task_id!r}: start must be smaller than end")
        if self.value <= 0:
            raise ValueError(f"task {self.task_id!r}: value must be positive")


@dataclass(frozen=True, slots=True)
class ScheduleResult:
    max_value: int
    selected: tuple[Task, ...]

    @property
    def selected_count(self) -> int:
        return len(self.selected)

    @property
    def selected_ids(self) -> str:
        return ",".join(task.task_id for task in self.selected)

    def tsv_row(self) -> str:
        return f"{self.max_value}\t{self.selected_count}\t{self.selected_ids}"


def _sorted_tasks(tasks: Iterable[Task]) -> list[Task]:
    return sorted(tasks, key=lambda task: (task.end, task.start, task.task_id))


def solve_dp(tasks: Sequence[Task]) -> ScheduleResult:
    """Solve weighted interval scheduling in O(n log n) time.

    Tasks are sorted by finish time. For each task, binary search finds the
    largest prefix of tasks that finish no later than this task's start.
    """

    ordered = _sorted_tasks(tasks)
    if not ordered:
        return ScheduleResult(0, ())

    ends = [task.end for task in ordered]
    # dp[i] is the best value using only ordered[:i].
    dp = [0] * (len(ordered) + 1)
    for i, task in enumerate(ordered, start=1):
        compatible_count = bisect_right(ends, task.start, 0, i - 1)
        take = task.value + dp[compatible_count]
        dp[i] = take if take > dp[i - 1] else dp[i - 1]

    selected_reversed: list[Task] = []
    i = len(ordered)
    while i > 0:
        task = ordered[i - 1]
        compatible_count = bisect_right(ends, task.start, 0, i - 1)
        take = task.value + dp[compatible_count]
        if take > dp[i - 1]:
            selected_reversed.append(task)
            i = compatible_count
        else:
            i -= 1

    selected = tuple(reversed(selected_reversed))
    return ScheduleResult(dp[-1], selected)


def solve_dp_quadratic(tasks: Sequence[Task]) -> ScheduleResult:
    """Reference O(n^2) DP used only for small-instance cross-checks."""

    ordered = _sorted_tasks(tasks)
    if not ordered:
        return ScheduleResult(0, ())

    dp = [0] * (len(ordered) + 1)
    previous = [0] * len(ordered)
    for i, task in enumerate(ordered):
        compatible_count = i
        while compatible_count > 0 and ordered[compatible_count - 1].end > task.start:
            compatible_count -= 1
        previous[i] = compatible_count
        take = task.value + dp[compatible_count]
        dp[i + 1] = max(dp[i], take)

    selected_reversed: list[Task] = []
    i = len(ordered)
    while i > 0:
        task = ordered[i - 1]
        take = task.value + dp[previous[i - 1]]
        if take > dp[i - 1]:
            selected_reversed.append(task)
            i = previous[i - 1]
        else:
            i -= 1

    return ScheduleResult(dp[-1], tuple(reversed(selected_reversed)))


def solve_exhaustive(tasks: Sequence[Task], limit: int = 22) -> ScheduleResult:
    """Enumerate all subsets for an independent correctness reference."""

    if len(tasks) > limit:
        raise ValueError(f"exhaustive search is limited to {limit} tasks")

    best_value = 0
    best_mask = 0
    for mask in range(1 << len(tasks)):
        value = 0
        chosen: list[Task] = []
        for index, task in enumerate(tasks):
            if mask & (1 << index):
                chosen.append(task)
                value += task.value
        if value <= best_value:
            continue
        chosen.sort(key=lambda task: (task.start, task.end, task.task_id))
        if all(left.end <= right.start for left, right in zip(chosen, chosen[1:])):
            best_value = value
            best_mask = mask

    chosen = [task for index, task in enumerate(tasks) if best_mask & (1 << index)]
    chosen.sort(key=lambda task: (task.start, task.end, task.task_id))
    return ScheduleResult(best_value, tuple(chosen))


def solve_greedy_earliest_finish(tasks: Sequence[Task]) -> ScheduleResult:
    """Earliest-finish greedy, used to demonstrate why DP is necessary."""

    ordered = _sorted_tasks(tasks)
    selected: list[Task] = []
    previous_end = -1
    for task in ordered:
        if task.start >= previous_end:
            selected.append(task)
            previous_end = task.end
    return ScheduleResult(sum(task.value for task in selected), tuple(selected))


def verify_schedule(tasks: Sequence[Task], result: ScheduleResult) -> None:
    """Raise ValueError unless the reported schedule is legal and consistent."""

    task_by_id = {task.task_id: task for task in tasks}
    if len(task_by_id) != len(tasks):
        raise ValueError("input contains duplicate task IDs")

    if len({task.task_id for task in result.selected}) != len(result.selected):
        raise ValueError("result contains a task more than once")

    try:
        selected = [task_by_id[task.task_id] for task in result.selected]
    except KeyError as error:
        raise ValueError(f"result contains unknown task {error.args[0]!r}") from error

    selected.sort(key=lambda task: (task.start, task.end, task.task_id))
    for left, right in zip(selected, selected[1:]):
        if left.end > right.start:
            raise ValueError(
                f"tasks {left.task_id!r} and {right.task_id!r} overlap"
            )

    actual_value = sum(task.value for task in selected)
    if actual_value != result.max_value:
        raise ValueError(
            f"reported value {result.max_value} does not equal sum {actual_value}"
        )
