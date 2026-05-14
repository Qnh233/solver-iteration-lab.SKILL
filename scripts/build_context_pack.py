#!/usr/bin/env python3
"""为下一轮 solver 决策生成精简上下文包。

脚本从排行榜、成功经验、失败经验和策略库中抽取近期记录。
原因是每轮决策需要复用经验，但不应该把全部历史无差别塞进上下文。
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    """读取 JSONL；遇到空行会跳过，避免手工编辑后的空白影响运行。"""
    if not path.exists():
        return []
    records: list[dict[str, Any]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        records.append(json.loads(line))
    return records


def tail(records: list[dict[str, Any]], n: int) -> list[dict[str, Any]]:
    return records[-n:] if len(records) > n else records


def render_records(title: str, records: list[dict[str, Any]]) -> str:
    if not records:
        return f"## {title}\n\nNo records yet.\n"
    lines = [f"## {title}", ""]
    for item in records:
        compact = json.dumps(item, ensure_ascii=False, sort_keys=True)
        lines.append(f"- `{compact}`")
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Build .funsearch-runs/context_pack.md.")
    parser.add_argument("--project-root", default=".", help="Target project root.")
    parser.add_argument("--recent", type=int, default=8, help="Number of recent records to include.")
    args = parser.parse_args()

    root = Path(args.project_root).resolve()
    run_dir = root / ".funsearch-runs"
    if not run_dir.exists():
        raise SystemExit(f"Missing run directory: {run_dir}. Run init_lab.py first.")

    current_state = (run_dir / "current_state.md").read_text(encoding="utf-8") if (run_dir / "current_state.md").exists() else ""
    best_summary = (run_dir / "best_summary.md").read_text(encoding="utf-8") if (run_dir / "best_summary.md").exists() else ""
    active_strategy = (run_dir / "active_strategy.md").read_text(encoding="utf-8") if (run_dir / "active_strategy.md").exists() else ""

    leaderboard = tail(read_jsonl(run_dir / "leaderboard.jsonl"), args.recent)
    strategies = tail(read_jsonl(run_dir / "strategy_bank.jsonl"), args.recent)
    wins = tail(read_jsonl(run_dir / "wins.jsonl"), args.recent)
    failures = tail(read_jsonl(run_dir / "failures.jsonl"), args.recent)
    observations = tail(read_jsonl(run_dir / "observations.jsonl"), args.recent)

    output = "\n".join(
        [
            "# Context Pack",
            "",
            "This file is regenerated before a decision. Use it to avoid repeating failed attempts and to reuse proven patterns.",
            "",
            "## Current State",
            "",
            current_state.strip() or "No current state.",
            "",
            "## Best Summary",
            "",
            best_summary.strip() or "No best summary.",
            "",
            "## Active Strategy",
            "",
            active_strategy.strip() or "No active strategy.",
            "",
            render_records("Recent Leaderboard", leaderboard),
            render_records("Recent Strategies", strategies),
            render_records("Recent Wins", wins),
            render_records("Recent Failures", failures),
            render_records("Recent Observations", observations),
        ]
    )

    (run_dir / "context_pack.md").write_text(output, encoding="utf-8")
    print(f"Wrote {run_dir / 'context_pack.md'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
