#!/usr/bin/env python3
"""向经验库追加一条 JSON 记录。

这个脚本提供轻量、可审计的记录入口。原因是策略、成功和失败经验都应该结构化保存，
后续才能被 context_pack 和人工复盘复用。
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from datetime import datetime, timezone
from typing import Any


ALLOWED_KIND_TO_FILE = {
    "leaderboard": "leaderboard.jsonl",
    "strategy": "strategy_bank.jsonl",
    "win": "wins.jsonl",
    "failure": "failures.jsonl",
    "observation": "observations.jsonl",
}


def main() -> int:
    parser = argparse.ArgumentParser(description="Append a structured record to .funsearch-runs.")
    parser.add_argument("--project-root", default=".", help="Target project root.")
    parser.add_argument("--kind", choices=sorted(ALLOWED_KIND_TO_FILE), required=True)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--record-json", help="JSON object to append.")
    source.add_argument("--record-file", help="Path to a JSON file containing one object to append.")
    args = parser.parse_args()

    root = Path(args.project_root).resolve()
    run_dir = root / ".funsearch-runs"
    if not run_dir.exists():
        raise SystemExit(f"Missing run directory: {run_dir}. Run init_lab.py first.")

    if args.record_file:
        record_text = Path(args.record_file).read_text(encoding="utf-8")
    else:
        record_text = args.record_json

    try:
        record: dict[str, Any] = json.loads(record_text)
    except json.JSONDecodeError as exc:
        raise SystemExit(f"record input is not valid JSON: {exc}") from exc
    if not isinstance(record, dict):
        raise SystemExit("record-json must be a JSON object.")

    record.setdefault("timestamp", datetime.now(timezone.utc).isoformat())
    target = run_dir / ALLOWED_KIND_TO_FILE[args.kind]
    with target.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")

    print(f"Appended {args.kind} record to {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
