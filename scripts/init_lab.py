#!/usr/bin/env python3
"""初始化 Solver Iteration Lab 的运行目录。

这个脚本只创建记录和配置骨架，不修改用户的 solver 或评分器。
原因是自迭代开始前必须先有稳定的日志、快照和经验库位置。
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from datetime import datetime, timezone


def write_if_missing(path: Path, content: str) -> None:
    """仅在文件不存在时写入，避免覆盖用户已经填写的配置。"""
    if not path.exists():
        path.write_text(content, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Initialize .funsearch-runs for solver iteration.")
    parser.add_argument("--project-root", default=".", help="Target project root.")
    parser.add_argument("--project-name", default=None, help="Human-readable project name.")
    parser.add_argument("--evaluation-command", default="", help="Command used to score the solver.")
    parser.add_argument("--evaluation-arg", action="append", default=[], help="One argv item for the evaluator. Repeatable.")
    parser.add_argument("--solver-path", action="append", default=[], help="Writable solver file path. Repeatable.")
    parser.add_argument("--score-direction", choices=["maximize", "minimize"], default="maximize")
    parser.add_argument("--mode", choices=["human-review", "sandbox-auto", "hybrid"], default="hybrid")
    parser.add_argument("--max-iterations", type=int, default=20)
    parser.add_argument("--max-minutes", type=int, default=60)
    parser.add_argument("--token-budget", type=int, default=300_000, help="Approximate total token budget.")
    parser.add_argument("--estimated-tokens-per-iteration", type=int, default=25_000, help="Rough planning estimate.")
    parser.add_argument("--target-metric-name", default="score", help="Metric name used for stopping decisions.")
    parser.add_argument("--target-value", type=float, default=None, help="Stop or review when this value is reached.")
    parser.add_argument("--minimum-acceptable-value", type=float, default=None, help="Practical delivery threshold.")
    args = parser.parse_args()

    root = Path(args.project_root).resolve()
    run_dir = root / ".funsearch-runs"
    run_dir.mkdir(parents=True, exist_ok=True)

    now = datetime.now(timezone.utc).isoformat()
    config = {
        "project_name": args.project_name or root.name,
        "created_at": now,
        "objective": "improve_solver_against_evaluator",
        "score_direction": args.score_direction,
        "evaluation_command": args.evaluation_command,
        "evaluation_argv": args.evaluation_arg,
        "solver_paths": args.solver_path,
        "read_only_paths": [],
        "mode": args.mode,
        "max_iterations": args.max_iterations,
        "max_minutes": args.max_minutes,
        "token_budget": args.token_budget,
        "estimated_tokens_per_iteration": args.estimated_tokens_per_iteration,
        "target_metric": {
            "name": args.target_metric_name,
            "target_value": args.target_value,
            "minimum_acceptable_value": args.minimum_acceptable_value,
        },
        "no_improvement_strategy_switch": 3,
        "no_improvement_replan": 5,
        "allow_subagents": False,
    }

    write_if_missing(run_dir / "config.json", json.dumps(config, ensure_ascii=False, indent=2) + "\n")
    write_if_missing(
        run_dir / "current_state.md",
        "# Current State\n\n"
        "- Goal: improve the solver according to the evaluator.\n"
        f"- Evaluation command: `{args.evaluation_command or 'TODO'}`\n"
        f"- Solver paths: {', '.join(args.solver_path) if args.solver_path else 'TODO'}\n"
        f"- Score direction: {args.score_direction}\n"
        f"- Target metric: {args.target_metric_name}\n"
        f"- Target value: {args.target_value if args.target_value is not None else 'TODO'}\n"
        f"- Minimum acceptable value: {args.minimum_acceptable_value if args.minimum_acceptable_value is not None else 'TODO'}\n"
        f"- Token budget: {args.token_budget}\n"
        f"- Estimated tokens per iteration: {args.estimated_tokens_per_iteration}\n"
        f"- Mode: {args.mode}\n",
    )
    write_if_missing(run_dir / "best_summary.md", "# Best Summary\n\nNo evaluated solver yet.\n")
    write_if_missing(
        run_dir / "active_strategy.md",
        "# Active Strategy\n\n"
        "Strategy family: initial-baseline\n\n"
        "Reason: establish a trustworthy baseline before making exploratory changes.\n",
    )
    write_if_missing(run_dir / "context_pack.md", "# Context Pack\n\nRun build_context_pack.py after the first evaluation.\n")

    for name in ["leaderboard.jsonl", "strategy_bank.jsonl", "wins.jsonl", "failures.jsonl", "observations.jsonl"]:
        write_if_missing(run_dir / name, "")

    print(f"Initialized {run_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
