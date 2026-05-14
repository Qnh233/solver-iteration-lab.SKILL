# Solver Iteration Lab

[简体中文说明](README.zh-CN.md)

Solver Iteration Lab is a Agent skill for evaluation-driven solver improvement. It helps an Agent run a controlled FunSearch-like loop: verify or build an evaluator, improve a solver, run the benchmark, record the result, analyze the failure or win, and reuse that experience in later iterations.

The skill is designed for algorithm contests, benchmark optimization, heuristic solvers, code-generation evals, automatic tuning, leaderboard chasing, and any workflow where the solver should improve against a repeatable scoring function.

## Why This Exists

Evaluation-driven iteration gets messy quickly. Without a protocol, Agents tend to repeat failed attempts, forget why a change helped, overwrite useful solver versions, or optimize against an unstable evaluator.

This skill makes the loop explicit:

- Verify the evaluator before changing the solver.
- Keep evaluator and benchmark files read-only by default.
- Ask for target metrics, target values, acceptable thresholds, time limits, iteration limits, and token budget.
- Save every decision, solver snapshot, patch, metric, and retrospective.
- Maintain reusable experience in `wins`, `failures`, `observations`, and `strategy_bank`.
- Switch strategy after repeated no-improvement rounds.

## What It Produces

When used inside a target project, the skill creates a `.funsearch-runs/` workspace:

```text
.funsearch-runs/
  config.json
  current_state.md
  best_summary.md
  active_strategy.md
  context_pack.md
  leaderboard.jsonl
  strategy_bank.jsonl
  wins.jsonl
  failures.jsonl
  observations.jsonl
  iteration-0001/
    decision.md
    solver_snapshot/
    patch.diff
    evaluation_stdout.txt
    evaluation_stderr.txt
    metrics.json
    retrospective.md
```

The reason for this structure is auditability. Every score should trace back to a concrete solver snapshot, a decision reason, and evaluator output.

## Repository Layout

```text
solver-iteration-lab/
  SKILL.md
  README.md
  evals/
    evals.json
  references/
    artifact_schema.md
    loop_protocol.md
  scripts/
    init_lab.py
    build_context_pack.py
    append_experience.py
```

- `SKILL.md` contains the Agent-facing workflow.
- `scripts/init_lab.py` initializes `.funsearch-runs/`.
- `scripts/build_context_pack.py` creates a compact decision context from recent history.
- `scripts/append_experience.py` appends structured JSON records to the experience library.
- `references/artifact_schema.md` documents the generated files.
- `references/loop_protocol.md` documents the iteration protocol.
- `evals/evals.json` contains test prompts used to evaluate the skill.

## Quick Start

Copy this folder into your Codex skills directory, then reload Codex so the skill appears in the available skills list.

Example target-project setup:

```powershell
python scripts\init_lab.py `
  --project-root . `
  --project-name my-project `
  --evaluation-command "python evaluate.py" `
  --evaluation-arg python `
  --evaluation-arg evaluate.py `
  --solver-path solver.py `
  --target-metric-name score `
  --target-value 0.9 `
  --minimum-acceptable-value 0.8 `
  --token-budget 300000 `
  --estimated-tokens-per-iteration 25000
```

```bash
python scripts/init_lab.py \
  --project-root . \
  --project-name my-project \
  --evaluation-command "python evaluate.py" \
  --evaluation-arg python \
  --evaluation-arg evaluate.py \
  --solver-path solver.py \
  --target-metric-name score \
  --target-value 0.9 \
  --minimum-acceptable-value 0.8 \
  --token-budget 300000 \
  --estimated-tokens-per-iteration 25000
```

Use repeated `--evaluation-arg` values for automation because argv arrays are safer across Windows, Linux, and macOS than shell-specific command strings.

## Example Prompt

```text
Use solver-iteration-lab. I have evaluate.py and solver.py.
evaluate.py prints "score: 0.0-1.0", and higher is better.
Do not modify evaluate.py or data/.
Run at most 10 iterations.
Target score is 0.90, minimum acceptable score is 0.82.
Use a rough budget of 300k tokens.
Record every decision, solver snapshot, metric, failure, win, and next strategy.
```

## Core Workflow

1. Confirm evaluator status.
   Reason: optimizing against an unreliable evaluator produces misleading progress.

2. Confirm target metric and stopping conditions.
   Reason: "higher is better" is not enough; the Agent needs a target value, acceptable threshold, budget, and stop rules.

3. Generate a context pack.
   Reason: each decision should reuse recent wins and avoid known failures without loading the entire history.

4. Make one clear solver change.
   Reason: small, hypothesis-driven changes make score movement explainable.

5. Run the evaluator.
   Reason: only benchmark evidence should decide whether a solver change is useful.

6. Record the result.
   Reason: every win, failure, and observation should improve future decisions.

7. Switch strategy after a plateau.
   Reason: repeated parameter tweaks with no improvement usually mean the current strategy family is exhausted.

## Experience Reuse

The skill uses plain Markdown and JSONL by default instead of a vector database. This keeps the workflow simple, inspectable, and portable.

Recommended files:

- `leaderboard.jsonl`: score history and best-solver tracking.
- `strategy_bank.jsonl`: every attempted strategy and its outcome.
- `wins.jsonl`: reusable successful patterns.
- `failures.jsonl`: failed patterns that should not be repeated.
- `observations.jsonl`: neutral findings such as case distributions or evaluator quirks.
- `context_pack.md`: compact memory for the next decision.

If the experience library grows beyond a few hundred records or needs cross-project reuse, consider adding mature retrieval tools such as SQLite FTS, LanceDB, Chroma, or FAISS.

## Cross-Platform Notes

The bundled scripts use Python standard library modules and `pathlib`. They are intended to run on Windows, Linux, and macOS.

Avoid hardcoding platform-specific commands such as `rm`, `cp`, `nohup`, `kill`, `/tmp`, `open`, or `xdg-open` in downstream automation. Prefer Python scripts or explicit per-platform alternatives.

For complex JSON input, prefer `--record-file`:

```powershell
python scripts\append_experience.py --project-root . --kind observation --record-file .funsearch-runs\new_observation.json
```

```bash
python scripts/append_experience.py --project-root . --kind observation --record-file .funsearch-runs/new_observation.json
```

## Evaluation Status

This skill has been tested with four evaluation prompts:

- Existing evaluator and read-only benchmark boundary.
- Missing evaluator that must be designed before solver optimization.
- Plateau after repeated parameter tuning.
- Budget, token, target-value, and stopping-condition setup.

Iteration 2 reached 100% pass rate on the current assertion set. The current evals verify compliance, but they are intentionally not a complete proof of usefulness. Stronger future evals should check exact artifact names, startup checklist completeness, reusable scripts, and experience-library behavior.
