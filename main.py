#!/usr/bin/env python3
"""Command-line entry point for the weighted task scheduling tool."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from io_utils import read_tasks, write_result
from scheduler import (
    solve_dp,
    solve_dp_quadratic,
    solve_exhaustive,
    solve_greedy_earliest_finish,
    verify_schedule,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Select non-overlapping tasks with maximum total value."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    schedule = subparsers.add_parser("schedule", help="solve one tasks.tsv file")
    schedule.add_argument("--tasks", required=True, help="input tasks TSV")
    schedule.add_argument("--out", required=True, help="output result TSV")
    schedule.add_argument(
        "--method",
        choices=("dp", "dp-quadratic", "exhaustive", "greedy"),
        default="dp",
        help="default: O(n log n) dynamic programming",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command != "schedule":
        raise AssertionError(f"unexpected command: {args.command}")

    try:
        tasks = read_tasks(Path(args.tasks))
        if args.method == "dp":
            result = solve_dp(tasks)
        elif args.method == "dp-quadratic":
            result = solve_dp_quadratic(tasks)
        elif args.method == "exhaustive":
            result = solve_exhaustive(tasks)
        else:
            result = solve_greedy_earliest_finish(tasks)
        verify_schedule(tasks, result)
        write_result(args.out, result)
    except (OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2

    print(
        f"max_value={result.max_value} "
        f"selected_count={result.selected_count} "
        f"method={args.method}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
