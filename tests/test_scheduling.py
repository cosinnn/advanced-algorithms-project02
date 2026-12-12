from __future__ import annotations

import random
import tempfile
import unittest
from bisect import bisect_right
from pathlib import Path
from unittest.mock import patch

from io_utils import read_tasks, write_result
from scheduler import (
    ScheduleResult,
    Task,
    solve_dp,
    solve_dp_quadratic,
    solve_exhaustive,
    solve_greedy_earliest_finish,
    verify_schedule,
)


class SchedulingTests(unittest.TestCase):
    def test_course_sample(self) -> None:
        tasks = [
            Task("T1", 0, 3, 5),
            Task("T2", 3, 5, 4),
            Task("T3", 0, 5, 8),
            Task("T4", 5, 6, 2),
        ]
        result = solve_dp(tasks)
        verify_schedule(tasks, result)
        self.assertEqual(result.max_value, 11)
        self.assertEqual(result.selected_ids, "T1,T2,T4")

    def test_backtracking_reuses_compatible_prefixes(self) -> None:
        tasks = [
            Task("A", 0, 2, 5),
            Task("B", 1, 3, 6),
            Task("C", 2, 4, 5),
            Task("D", 3, 5, 2),
            Task("E", 4, 6, 5),
        ]
        with patch("scheduler.bisect_right", wraps=bisect_right) as search:
            result = solve_dp(tasks)
        self.assertEqual(search.call_count, len(tasks))
        self.assertEqual(result.selected_ids, "A,C,E")
        self.assertEqual(result.max_value, 15)

    def test_backtracking_skips_tied_task(self) -> None:
        tasks = [Task("A", 0, 2, 5), Task("B", 1, 3, 5)]
        self.assertEqual(solve_dp(tasks).selected_ids, "A")

    def test_adjacent_tasks_are_compatible(self) -> None:
        tasks = [Task("A", 0, 2, 1), Task("B", 2, 4, 2)]
        result = solve_dp(tasks)
        self.assertEqual(result.selected_ids, "A,B")

    def test_earliest_finish_counterexample(self) -> None:
        tasks = [
            Task("A", 0, 2, 1),
            Task("B", 2, 4, 1),
            Task("C", 0, 4, 10),
            Task("D", 4, 5, 1),
        ]
        dynamic_result = solve_dp(tasks)
        greedy_result = solve_greedy_earliest_finish(tasks)
        self.assertEqual(dynamic_result.max_value, 11)
        self.assertEqual(greedy_result.max_value, 3)

    def test_empty_input(self) -> None:
        result = solve_dp([])
        self.assertEqual(result, ScheduleResult(0, ()))

    def test_random_instances_match_all_reference_methods(self) -> None:
        rng = random.Random(20261130)
        for _ in range(150):
            tasks: list[Task] = []
            for index in range(rng.randint(0, 10)):
                start = rng.randint(0, 20)
                end = rng.randint(start + 1, 25)
                tasks.append(Task(f"T{index}", start, end, rng.randint(1, 20)))
            fast = solve_dp(tasks)
            quadratic = solve_dp_quadratic(tasks)
            exhaustive = solve_exhaustive(tasks)
            verify_schedule(tasks, fast)
            self.assertEqual(fast.max_value, quadratic.max_value)
            self.assertEqual(fast.max_value, exhaustive.max_value)

    def test_invalid_task_rejected(self) -> None:
        with self.assertRaises(ValueError):
            Task("bad", 4, 4, 1)

    def test_parser_and_writer(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            input_path = Path(directory) / "tasks.tsv"
            output_path = Path(directory) / "result.tsv"
            input_path.write_text(
                "task_id\tstart\tend\tvalue\n"
                "A\t0\t2\t1\n"
                "B\t2\t4\t2\n",
                encoding="utf-8",
            )
            tasks = read_tasks(input_path)
            result = solve_dp(tasks)
            write_result(output_path, result)
            self.assertEqual(
                output_path.read_text(encoding="utf-8"),
                "max_value\tselected_count\tselected_ids\n3\t2\tA,B\n",
            )

    def test_overlap_is_rejected_by_validator(self) -> None:
        tasks = [Task("A", 0, 3, 2), Task("B", 2, 4, 3)]
        with self.assertRaises(ValueError):
            verify_schedule(tasks, ScheduleResult(5, tuple(tasks)))


if __name__ == "__main__":
    unittest.main()
