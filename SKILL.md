---
name: eval-driven-optimization
description: "Structured methodology and optimization-tree workflow for eval-driven AI, ML, LLM, RAG, and agent metric optimization. Use whenever a task has a measurable baseline and quantitative targets (precision, recall, F1, accuracy, pass rate, latency, or token/API cost) requiring multi-iteration hill-climbing, Pareto trade-offs, tiered model routing/cost reduction, or anchor promotion decisions—even if the user does not explicitly mention 'Pareto' or 'optimization tree'. Do not use for open-ended academic novelty research, binary feature delivery, or one-off bug fixes."
---

# Eval-Driven Optimization

A lean, domain-agnostic operating system for iterative metric optimization. It sits between binary feature delivery (done when built) and open-ended research (seeking novelty): you know what metric to move, you start from a measurable baseline, and you need disciplined iteration without fooling yourself or losing lineage.

## Core Philosophy

**Humans lock goals, hard constraints, and trade-off promotions; the agent runs controlled hill-climbing, maintains the optimization tree, and grounds hypotheses in failure analysis and prior art.**

Three artifacts separate this workflow from ad-hoc tweaking:

1. **Optimization Tree** — single source of truth for lineage, metrics, abandoned attempts, and anchor promotions.
2. **Pareto Frontier** — honest multi-objective comparison (checked deterministically with `scripts/pareto_check.py`).
3. **Blocking Gates** — stop bad baselines, weak eval sets, premature ceilings, and unverified cost shortcuts early.

## Two Optimization Modes on One Tree

Declare the active mode in `goal.md §0` before starting a round. Quality and cost share one tree because cost and latency are **first-class Pareto axes**, not footnotes.

| Mode | Goal | Hard Constraint | Anchor Semantics |
|---|---|---|---|
| **Quality** | Push primary metric up (P / R / F1 / pass rate) | Never violate floor or safety limits | Highest-scoring shippable node |
| **Cost / Latency** | Push cost, tokens, or latency down | Quality stays within noise of the floor | Cheapest shippable node meeting the floor |

- **Typical rhythm**: climb the quality frontier first, then reduce cost along that frontier.
- **Zero-loss rule**: whenever a change reduces cost or latency with no metric degradation beyond noise, add it to the optimization tree immediately—even if the saving is small. Thresholds decide whether to *keep digging*, never whether to *bank a free win*.

## When to Use / Skip

| Task shape | Use |
|---|---|
| Measurable baseline + quantitative targets + multi-iteration trade-offs | **This skill** |
| Model routing / cascade / prompt optimization for cost or latency | **This skill** |
| Open-ended novelty research / paper writing | A research workflow instead |
| Binary feature delivery or one-off bug fix / refactor | Handle directly |

Quick check: *Is there a numeric metric to improve starting from a known baseline?* If yes, use this skill.

## Lean Project Layout

Keep the workspace minimal so bookkeeping never outweighs experimentation:

```text
<project>/
├── goal.md                  # Mode, metrics, hard constraints, baseline, eval protocol, decision table
├── roadmap.md               # Failure-driven hypotheses anchored to prior art
├── optimization/            # Optimization tree (SSOT)
│   ├── README.md            #   Thin entry (~100 lines): frontier table + ASCII lineage + status tables
│   ├── rules.md             #   Anchor promotion rules, tie-breakers, verification tiers
│   └── nodes/               #   Per-node sweep & diagnostic notes (+ assets/*.png plots)
├── findings/                # First-hand evidence from specific experiments or audits
└── experiments/             # Per-run configs, raw outputs, metrics, and logs
```

Add `data/` (with manifests/checksums) or `scenes/<name>/` (shared engine + per-task tree) only when the project genuinely grows beyond one dataset or task. Start templates live in `templates/`.

## 4-Phase Optimization Loop

### Phase 0: Frame & Gate (`goal.md`)

Copy `templates/goal.md`, lock the active mode, evaluation protocol, exact scoring flags, hard constraints vs soft goals, and autonomy boundaries.

Pass **two blocking gates** before making candidate claims:

1. **Eval Validity Gate**: Do you have enough negative examples to estimate precision / false positives realistically? Enough positives (≥20 for classification rates) to keep recall variance bounded? Are labels audited? If not, stop and fix the eval set first.
2. **Baseline Reality & Signal Gate**: Re-measure the *ship-candidate* baseline on the representative full eval set (never trust a small-set brief headline), and audit the underlying signal/preprocessing pipeline (timestamps, units, coordinates, normalization, truncation, exact sample IDs). Climbing top-line metrics on a broken signal pipeline wastes the entire cycle.

*Tip*: while a slow baseline runs, it is fine to precompute diagnostic artifacts or explore tooling in `experiments/`—just do not declare wins, edit candidate prompts as promoted nodes, or change the eval protocol until Phase 0 passes.

### Phase 1: Diagnose → Prior Art → `roadmap.md`

Inspect failure cases **before** brainstorming moves. Categorize each bottleneck:

| Failure mode | Signal | Route to |
|---|---|---|
| Extractable from input | Evidence exists in input but missed/miscounted | Better extractor, deterministic features, or preprocessing |
| Semantic / prompt gap | System sees the evidence but misjudges | Two-sided failure-reasoning mining + prompt iteration |
| Missing signal / GT ambiguity | Evidence absent from input or label spec ambiguous | Cross-modal signal or escalate to data/spec owner |
| Data / eval gap | Cannot compute reliable metric | Return to Phase 0 gate |

Map candidate hypotheses in `roadmap.md` to existing academic or industrial prior art (search before reinventing).

### Phase 2: Iterative Hill-Climbing

Run controlled, one-change-at-a-time experiments on the tree:

1. **Pick a parent & frontier line**: clarify whether you are climbing High-Precision, High-Recall, Balanced, or Low-Cost.
2. **Augment rather than replace**: compare `parent` vs `parent + change`, not an obsolete raw baseline vs a standalone prototype.
3. **Follow the Leverage Ladder** (cheapest to heaviest):
   - *Tier 1*: Prompt & failure-reasoning mining (read both TP and hard-negative rationales; inspect raw inputs on confusable cases).
   - *Tier 2*: Peripheral orchestration (heterogeneous-viewpoint ensemble, voting, deterministic rules, cascades/routing).
   - *Tier 3*: Fine-tuning, data collection, or data augmentation (only after Tier 1–2 saturate and small-scale probes show signal).
4. **Progressive 3-tier validation** (do not jump straight to expensive full runs):
   - *Sanity*: small balanced sample (pos + neg) × 1 run — verifies wiring and signal direction.
   - *Subset*: medium slice × multiple runs — checks directional stability.
   - *Full*: full representative eval set × multiple runs (e.g., 3–5) — required before frontier/anchor promotion.
5. **Update the optimization tree** after every completed node (record both wins and abandoned dead ends).

### Phase 3: Verify, Converge & Report

1. **Separate treatment from noise**: average multiple runs for stochastic LLM/agent pipelines. Record round-to-round variance in `nodes.json`.
2. **Check dominance deterministically**: run `scripts/pareto_check.py <nodes.json> --hard "..."`. Never eyeball dominance—any single degraded metric beyond noise makes a change a *trade-off*, not a *dominate*.
3. **Plot parameter sweeps**: for any continuous or ordinal parameter sweep (≥3 points), generate a curve with `scripts/plot_sweep.py` and embed it in `optimization/nodes/<node>.md`.
4. **Pass Adversarial Convergence Gates** before declaring "we hit the ceiling" (see `references/experiment-disciplines.md` §D).
5. **Promote anchors & report**: strict dominance auto-promotes on its axis; trade-offs require explicit human approval. Write audience-appropriate summaries per `references/reporting.md`.

## Reference Routing

Read only the reference needed for your current step:

| When you are... | Read / Run |
|---|---|
| Creating or updating `optimization/`, promoting an anchor, or handling abandoned nodes | `references/optimization-tree.md` |
| Auditing baselines, attributing failures, mining prompts, or checking whether optimization truly converged | `references/experiment-disciplines.md` |
| Optimizing tokens, API spend, latency, tiered model routing, cascades, or caching/resume keys | `references/cost-and-routing.md` |
| Writing an executive summary or technical defense report | `references/reporting.md` |
| Checking dominance, trade-offs, Pareto frontier, or hard constraints | `python3 scripts/pareto_check.py <nodes.json> [--hard "..."] [--json]` |
| Plotting a threshold / parameter sweep curve | `python3 scripts/plot_sweep.py <sweep.json> -o <out.png>` |
| Initializing a new project | Copy `templates/goal.md` and `templates/optimization/` |
