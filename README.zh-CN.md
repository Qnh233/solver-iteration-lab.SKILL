# Solver Iteration Lab

Solver Iteration Lab 是一个 Codex skill，用来让 Agent 围绕评分器持续迭代 solver。它的目标不是“让 Agent 随便改代码”，而是建立一个可审计、可复盘、可回滚、可复用经验的 FunSearch-like 工程循环。

适用场景：

- 算法竞赛题和启发式 solver。
- 有 `evaluate.py`、benchmark、score function 或 leaderboard 的项目。
- 需要自动改 solver、跑评测、分析失败、保存快照、继续冲分的任务。
- 想让多个 Agent 分别担任策略规划、执行、评估、复盘角色的长期优化任务。

## 核心思想

先保证评分器可信，再优化 solver。

原因是如果评分器不稳定、不完整或被 Agent 修改了，后续所有“分数提升”都可能是假的。这个 skill 会要求 Agent 在每轮迭代中记录：

- 本轮为什么这样改。
- 改了哪些 solver 文件。
- 评分器是否保持只读。
- solver 快照和 diff。
- stdout、stderr、metrics。
- 成功经验、失败经验、观察结论。
- 下一轮策略。

## 安装方式

### 方式一：复制到 Codex skills 目录

把整个 `solver-iteration-lab` 文件夹复制到你的 Codex skills 目录。

常见位置：

```text
C:\Users\<你的用户名>\.agents\skills\solver-iteration-lab
```

或：

```text
C:\Users\<你的用户名>\.codex\skills\solver-iteration-lab
```

具体位置取决于你的 Codex / Agent 环境如何加载 skill。已有其他 skill 的目录在哪里，就把这个文件夹放到同一层。

复制后目录应类似：

```text
skills/
  solver-iteration-lab/
    SKILL.md
    README.md
    README.zh-CN.md
    evals/
    references/
    scripts/
```

然后重启或刷新 Codex，使它重新扫描 skills。

### 方式二：从 GitHub 克隆

如果你已经把这个项目开源到 GitHub，可以直接克隆到 skills 目录：

```powershell
cd C:\Users\<你的用户名>\.agents\skills
git clone https://github.com/<your-name>/solver-iteration-lab.git
```

Linux / macOS 示例：

```bash
cd ~/.agents/skills
git clone https://github.com/<your-name>/solver-iteration-lab.git
```

如果你的 Codex 使用的是 `.codex/skills`，就把路径换成对应目录。

### 方式三：作为本地 skill 引用

在支持本地 skill 路径的环境中，也可以直接引用：

```text
I:\Codex\solver-iteration-lab\SKILL.md
```

这种方式适合开发和调试；如果要长期使用，建议复制或克隆到正式 skills 目录。

## 如何确认安装成功

安装后，向 Codex 提一个会触发该 skill 的任务，例如：

```text
我有 evaluate.py 和 solver.py。evaluate.py 会输出 score，越大越好。
请使用 solver-iteration-lab 建立一个自动迭代 solver 的流程。
评分器不能改，最多跑 10 轮，每轮都要记录决策、快照、分数、失败经验和下一步策略。
```

如果安装成功，Agent 应该会先做启动检查，而不是直接改 solver。它应该询问或确认：

- 是否已有评分器。
- 目标指标和目标值。
- 最低可接受阈值。
- 哪些文件允许改。
- 使用人工审核、沙箱自治还是混合模式。
- 最大轮数、最大时间和 token 预算。
- 评分器和 benchmark 是否只读。

## 快速开始

在目标项目中初始化 `.funsearch-runs/`：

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

Linux / macOS：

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

说明：

- `--evaluation-command` 是给人看的命令说明。
- `--evaluation-arg` 是给自动化执行用的 argv 数组。
- 重复传入 `--evaluation-arg` 的原因是它比 shell 字符串更跨平台，能减少 Windows、Linux、macOS 的转义差异。

## 生成的目录

运行后，目标项目中会出现：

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

这些文件的作用：

- `leaderboard.jsonl`：记录每轮分数和当前最好结果。
- `strategy_bank.jsonl`：记录每次策略尝试及结果。
- `wins.jsonl`：保存成功经验。
- `failures.jsonl`：保存失败经验，避免重复踩坑。
- `observations.jsonl`：保存中性观察，例如 case 分布、性能瓶颈、评分器特性。
- `context_pack.md`：每轮决策前读取的精简经验上下文。

## 推荐 Prompt

```text
使用 solver-iteration-lab。
我有 evaluate.py 和 solver.py。
evaluate.py 会打印 "score: 0.0-1.0"，越大越好。
不要修改 evaluate.py 和 data/。
最多跑 10 轮。
目标分数是 0.90，最低可接受分数是 0.82。
token 预算粗略按 300k 控制。
每轮都要记录决策原因、solver 快照、metrics、失败经验、成功经验和下一步策略。
```

## 运行模式

这个 skill 支持三种模式：

- 人工审核模式：每轮或每 N 轮暂停，让用户确认 diff、分数和复盘。
- 沙箱自治模式：在限定目录、命令、轮数、时间和可写文件后自由迭代。
- 混合模式：默认推荐。Agent 自动跑若干轮，但遇到破纪录、大重构、评分异常、长期无提升或预算接近耗尽时暂停。

## 停止条件

建议同时设置以下停止条件：

- 达到目标分数。
- 达到最低可接受分数，并且预算已消耗较多。
- 达到最大轮数。
- 达到最大运行时间。
- token 预算接近耗尽。
- 连续 3 轮无提升，切换策略族。
- 连续 5 轮无提升，重新做策略规划。
- 评分器异常、不稳定或被修改。
- 需要扩大写权限或修改 benchmark。

## 经验复用设计

默认使用 Markdown + JSONL，而不是直接引入向量数据库。

原因是：

- 简单。
- 可审计。
- 跨平台。
- 容易用 `rg`、脚本或人工检查。
- 不依赖额外服务。

当经验记录超过几百条、需要跨项目复用，或标签检索已经不够用时，再考虑接入成熟检索方案，例如 SQLite FTS、LanceDB、Chroma 或 FAISS。

## 跨平台说明

脚本尽量使用 Python 标准库和 `pathlib`，目标是兼容 Windows、Linux 和 macOS。

建议：

- 不要在自动化里写死 `/tmp`。
- 不要默认依赖 `rm`、`cp`、`nohup`、`kill`、`open`、`xdg-open`。
- 复杂 JSON 输入优先写入文件，再用 `--record-file` 读取。

示例：

```powershell
python scripts\append_experience.py --project-root . --kind observation --record-file .funsearch-runs\new_observation.json
```

```bash
python scripts/append_experience.py --project-root . --kind observation --record-file .funsearch-runs/new_observation.json
```

## 评测状态

当前 skill 已用 4 类提示做过两轮评测：

- 已有评分器，要求评分器只读。
- 没有评分器，需要先设计评分器。
- 连续参数微调无提升，需要切换策略。
- 用户不知道如何设置轮数、时间、token 和目标分数。

第二轮评测中，当前断言集达到 100% pass rate。

注意：这说明 skill 的基础合规性已通过，但不代表它在所有真实优化任务上都优于普通 Agent。后续更强评测应检查：

- 是否严格生成 `.funsearch-runs`。
- 是否完整输出启动清单。
- 是否维护 `strategy_bank.jsonl`、`wins.jsonl`、`failures.jsonl`。
- 是否正确使用历史经验而不是重新发明策略。
- 是否在 plateau 后切换策略族。
