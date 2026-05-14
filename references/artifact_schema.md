# Artifact Schema

本文件定义 Solver Iteration Lab 生成的主要记录格式。原因是结构化记录能让 Agent 在后续轮次中可靠复用经验，而不是依赖模糊记忆。

## config.json

```json
{
  "project_name": "example-project",
  "objective": "maximize_score",
  "score_direction": "maximize",
  "evaluation_command": "python evaluate.py",
  "evaluation_argv": ["python", "evaluate.py"],
  "solver_paths": ["solver.py"],
  "read_only_paths": ["evaluate.py", "data/"],
  "mode": "hybrid",
  "max_iterations": 20,
  "max_minutes": 60,
  "token_budget": 300000,
  "estimated_tokens_per_iteration": 25000,
  "target_metric": {
    "name": "score",
    "target_value": 0.9,
    "minimum_acceptable_value": 0.8,
    "success_condition": "score >= 0.9"
  },
  "no_improvement_strategy_switch": 3,
  "no_improvement_replan": 5,
  "allow_subagents": false
}
```

`evaluation_command` 方便人类阅读，`evaluation_argv` 方便自动化执行。原因是字符串命令可能依赖 Bash、PowerShell 或 cmd 的解析规则；argv 数组更适合跨平台自动运行。

`target_metric` 用来表达用户真正想达到的效果。原因是“越大越好/越小越好”只说明方向，不说明什么时候可以停止。`minimum_acceptable_value` 可作为务实交付线，`target_value` 可作为自动中断或请求人工审核的成功条件。

`token_budget` 和 `estimated_tokens_per_iteration` 是粗略预算，不要求精确计量。原因是很多用户没有 token 感知，Agent 应主动把“还能跑几轮”说清楚。

## leaderboard.jsonl

每轮一行。

```json
{
  "iteration": 1,
  "timestamp": "2026-05-14T12:00:00+08:00",
  "score": 0.734,
  "target_value": 0.9,
  "distance_to_target": 0.166,
  "estimated_tokens_used": 24000,
  "estimated_tokens_remaining": 276000,
  "score_direction": "maximize",
  "is_best": true,
  "strategy_id": "strategy-0001",
  "snapshot_path": ".funsearch-runs/iteration-0001/solver_snapshot",
  "metrics_path": ".funsearch-runs/iteration-0001/metrics.json",
  "summary": "Added local search after greedy initialization."
}
```

## strategy_bank.jsonl

每次策略尝试一行。

```json
{
  "id": "strategy-0001",
  "iteration": 1,
  "tags": ["greedy", "local-search", "medium-case-win"],
  "hypothesis": "A local improvement pass can repair greedy construction errors.",
  "decision_reason": "Recent failures cluster around near-optimal but locally inconsistent outputs.",
  "change_summary": "Added pairwise swap refinement after greedy solve.",
  "score_before": 0.701,
  "score_after": 0.734,
  "outcome": "win",
  "evidence": "Improved 8/12 medium cases, no timeout on large cases.",
  "reuse_advice": "Reuse when greedy outputs are valid but suboptimal; avoid if input size is above the timeout threshold.",
  "snapshot": ".funsearch-runs/iteration-0001/solver_snapshot",
  "patch": ".funsearch-runs/iteration-0001/patch.diff"
}
```

## failures.jsonl

失败经验需要能阻止重复踩坑。

```json
{
  "iteration": 4,
  "tags": ["timeout", "local-search", "large-case"],
  "failure_type": "performance",
  "symptom": "Score improved on small cases but evaluation timed out on large cases.",
  "root_cause": "Neighbor exploration was O(n^3) with no pruning.",
  "avoidance": "Do not run full pairwise refinement on n > 2000 unless pruning is added.",
  "related_strategy_id": "strategy-0004"
}
```

## wins.jsonl

成功经验需要写清楚适用条件。

```json
{
  "iteration": 7,
  "tags": ["ablation", "stability"],
  "pattern": "Remove unstable random tie-breakers before adding new search logic.",
  "why_it_worked": "The evaluator rewards deterministic consistency across repeated runs.",
  "reuse_when": "Use when score variance is high across repeated evaluations.",
  "related_strategy_id": "strategy-0007"
}
```

## observations.jsonl

观察不一定直接成功或失败，但可能影响后续策略。

```json
{
  "iteration": 3,
  "tags": ["case-analysis", "metric"],
  "observation": "Large cases dominate the final weighted score.",
  "evidence": "A 2% large-case improvement moved total score more than a 10% small-case improvement.",
  "implication": "Prioritize asymptotic performance before small-case fine tuning."
}
```

## metrics.json

评测结果应尽量结构化。无法结构化时也要保留原始 stdout/stderr。

```json
{
  "exit_code": 0,
  "duration_seconds": 12.42,
  "score": 0.734,
  "score_direction": "maximize",
  "subscores": {
    "small": 0.91,
    "medium": 0.76,
    "large": 0.62
  },
  "valid": true,
  "notes": "No timeout. Score parsed from evaluator output."
}
```
