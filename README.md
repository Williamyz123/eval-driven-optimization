# eval-driven-optimization

[中文文档](README.zh-CN.md)

![Eval-Driven Optimization — Pareto Frontier & Optimization Tree](assets/hero-banner.png)

**A lightweight playbook and Agent Skill for eval-driven AI, ML, LLM, RAG, and agent metric optimization.**

Most AI engineering work sits between two extremes: binary feature delivery (done when it ships) and open-ended research (looking for novelty). Whenever you already have a **measurable baseline** and **quantitative targets**—precision/recall/F1, pass rate, hallucination rate, latency, or token cost—you need a disciplined way to climb the metric frontier without fooling yourself, retrying dead ends, or blowing your API budget.

`eval-driven-optimization` gives humans and coding agents a shared, self-contained system with zero framework lock-in.

## Core Ideas

### 1. Dual-Axis Pareto (Quality and Cost Share One Tree)

Quality optimization and cost/latency optimization are not separate workflows. Cost is a **first-class Pareto axis** on the same tree:

| Mode | Goal | Hard Constraint | Anchor Semantics |
|---|---|---|---|
| **Quality** | Push primary metric up (precision, recall, F1, pass rate) | Never violate floor/safety constraints | Best-scoring shippable node |
| **Cost / Latency** | Push cost, tokens, or latency down | Quality stays within noise of the floor | Cheapest shippable node meeting the floor |

The typical rhythm is: climb the quality frontier first, then reduce cost along the frontier. Any strictly zero-loss cost or latency improvement enters the tree immediately—do not invent arbitrary thresholds (like "must save ≥40%") to discard free wins.

### 2. The Optimization Tree (Single Source of Truth)

Every experiment lives in a compact directory (`optimization/`) that tracks **lineage**, **frontier position**, **verification tier**, and **anchor promotions**:

```text
baseline(strong-v1)
├── prompt-v2
│   ├── prompt-v2+fewshot ⭐ frontier
│   ├── prompt-v2-regex-filter
│   └── cascade-fast-to-strong 📦 anchor
└── cascade-vote-margin ⭐ frontier
```

In the ASCII tree, **only active nodes carry badges** (`📦 anchor`, `⭐ frontier`, `📜 prev-anchor`). Abandoned and blocked nodes remain in the tree as plain names so lineage is never lost, while `❌` / `⏸` markers and failure reasons live in the status table.

### 3. 4-Phase Climbing Loop with Blocking Gates

```text
Phase 0: Frame & Gate     → Lock goal.md; audit eval validity & signal pipeline; re-measure ship baseline
Phase 1: Diagnose & Plan  → Cluster failure modes first; ground hypotheses in prior art → roadmap.md
Phase 2: Hill-Climb       → Progressive validation (sanity → subset → full multi-run); augment over replace
Phase 3: Converge & Report → Multi-run stats, deterministic Pareto check, adversarial gates, two-track report
```

### 4. Hard-Won Engineering Disciplines

- **Signal-pipeline audit before climbing**: check timestamps, units, coordinates, normalization, and scoring flags before optimizing top-line numbers.
- **Augment over replace**: build on the current anchor (`anchor` vs `anchor + change`), not against an obsolete prototype.
- **Leverage ladder**: mine failure rationales and prompts first, then add peripheral orchestration (ensembles, voting, routing), and only then invest in fine-tuning or data augmentation.
- **Adversarial convergence gates**: sweep continuous parameters (≥3 points), run an unanchored fresh-think check when stuck, and require falsifiable executable tests before declaring a ceiling.
- **Excluded-row negative stress testing**: for tiered cascades or skip gates, always stress-test the *skipped* rows with the strong model—not just the kept path.

## Quick Install (as an Agent Skill)

Clone or copy this repository into your agent's skills directory.

**Claude Code:**

```bash
git clone https://github.com/Williamyz123/eval-driven-optimization.git ~/.claude/skills/eval-driven-optimization
```

**Antigravity / Codex / generic `.agents` skills directory:**

```bash
git clone https://github.com/Williamyz123/eval-driven-optimization.git ~/.agents/skills/eval-driven-optimization
```

**Project-local install:**

```bash
git clone https://github.com/Williamyz123/eval-driven-optimization.git .agents/skills/eval-driven-optimization
```

Once installed, the agent reads `SKILL.md` automatically whenever you start a metric-optimization, prompt-tuning, eval-driven iteration, or LLM cost-routing task, and loads `references/` only when needed.

## CLI Tools Quickstart

### Deterministic Pareto & Hard-Constraint Check (stdlib only)

Never eyeball multi-metric dominance—one worse metric turns "dominate" into "trade-off". Use `scripts/pareto_check.py`:

```bash
python3 scripts/pareto_check.py examples/routing-nodes.json \
  --hard "precision>=0.85,cost_per_1k_usd<=4.0"
```

Add `--json` for machine-readable output that agents can parse directly.

### Parameter Sweep Plotting (requires `matplotlib`)

Plot any single-parameter sweep JSON with left/right axes, horizontal anchor/constraint lines, and a knee marker:

```bash
python3 scripts/plot_sweep.py examples/threshold-sweep.json -o /tmp/threshold-sweep.png
```

![Sample confidence threshold sweep](assets/threshold-sweep.png)

### Run Unit Tests

```bash
python3 -m unittest discover -s tests -v
```

## Repository Map

| Path | Purpose |
|---|---|
| [`SKILL.md`](SKILL.md) | Concise Agent Skill entry point (workflow, gates, routing table) |
| [`references/optimization-tree.md`](references/optimization-tree.md) | Optimization tree spec, state machine, verification tiers, anchor rules |
| [`references/experiment-disciplines.md`](references/experiment-disciplines.md) | Control variables, attribution, prompt mining, adversarial convergence gates |
| [`references/cost-and-routing.md`](references/cost-and-routing.md) | Dependency DAGs, cascades, vote-margin routing, excluded-row stress tests |
| [`references/reporting.md`](references/reporting.md) | Executive summary vs technical defense templates and hard rules |
| [`templates/goal.md`](templates/goal.md) | Phase 0 goal, constraint, baseline, and decision-table template |
| [`templates/optimization/`](templates/optimization/README.md) | Drop-in `optimization/` directory (`README.md`, `rules.md`, `nodes/node.md`) |
| [`scripts/pareto_check.py`](scripts/pareto_check.py) | Zero-dependency Pareto frontier and dominance checker (`--hard`, `--json`) |
| [`scripts/plot_sweep.py`](scripts/plot_sweep.py) | JSON-driven parameter sweep plotter (`matplotlib`) |
| [`examples/routing-nodes.json`](examples/routing-nodes.json) | Sample multi-objective tiered-routing Pareto dataset |
| [`examples/threshold-sweep.json`](examples/threshold-sweep.json) | Sample single-parameter confidence-threshold sweep dataset |
| [`assets/`](assets/hero-banner.png) | README hero banner and rendered example sweep chart |
| [`tests/test_pareto_check.py`](tests/test_pareto_check.py) | Unit and CLI tests for `pareto_check.py` |

## License

MIT © 2026 [Williamyz123](LICENSE)
