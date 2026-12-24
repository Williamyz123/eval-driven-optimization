# [Project Name] — Optimization Goal & Constraints

> Version: v0.1 · Updated: YYYY-MM-DD  
> Phase 0 artifact. Locks the rules of the game so later iterations stay honest and aligned.

## 0. Active Optimization Mode

Check one before starting a round. Both modes share the same optimization tree (`optimization/`).

- [ ] **Quality Mode**: climb primary quality metric(s) above baseline without violating hard constraints.
- [ ] **Cost / Latency Mode**: reduce cost, tokens, or latency while quality stays within noise of the acceptable floor.

*Cost / Latency mode extras (skip if Quality-only):*
- Cost baseline: `[current ship cost + explicit unit, e.g., USD / 1k items, tokens / item, p95 ms]`
- Per-call usage logging confirmed in results artifacts: `[yes / no]`
- Success criterion: lower cost/latency **and** quality stays within noise of the floor.
- Stress-test requirement: excluded/skipped rows verified against the strong model (`cost-and-routing.md`).

## 1. Objective

- **Primary metric**: `[e.g., precision / F1 / pass rate / cost_per_1k_usd]`
- **Secondary metrics**: `[e.g., recall / p95_latency_ms]`
- **One-line goal**: `[Move X from A to B while keeping Y within ...]`

## 2. Hard Constraints vs Soft Goals

> Violating any hard constraint disqualifies a node from becoming anchor, regardless of other gains.

- Hard constraint 1: `[e.g., precision >= 0.85]`
- Hard constraint 2: `[e.g., cost_per_1k_usd <= 4.0]`
- Soft goal: `[e.g., higher recall is preferred when constraints hold]`

## 3. Baseline (Ship-Candidate Tier)

> Use the tier the team would *actually ship*, never an obsolete prototype.

- Baseline node: `[e.g., strong-v1]`
- Re-measured full-set metrics: `[P=.. R=.. F1=.. cost=.. (N runs)]`
- Why this is the ship-candidate tier: `[one sentence]`

## 4. Locked Evaluation Protocol

- Eval dataset: `[path + size + class balance, e.g., 1,000 items (100 pos / 900 neg)]`
- Metric definition: `[exact formula / pass criterion]`
- Required scoring flags: `[e.g., --strict-json --include-edge-cases]`
- Multi-run count: `[e.g., 5 runs averaged to smooth sampling variance]`
- Scoring script: `[e.g., scripts/eval.py]`
- Signal-pipeline audit done: `[timestamps / units / truncation / IDs checked?]`

## 5. Decision Table (Locked Control Variables)

| Variable | Locked Value | Notes |
|---|---|---|
| Provider / endpoint | `[e.g., primary API]` | Identical across arms |
| Model / version | `[e.g., model-id]` | |
| Decoding / sampling | `[temp, max_tokens, reasoning]` | |
| Data split / IDs | `[manifest hash / path]` | Exact immutable IDs |
| Scoring command | `[command + flags]` | |
| Failure / abort rule | `[e.g., abandon after 2 failed sanity runs]` | |
| Runs per full eval | `[e.g., 5]` | |

## 6. Autonomy Boundaries

- **Proceed autonomously**: controlled experiments within locked protocol, abandoning clearly failed sanity probes, updating `optimization/` and `findings/`.
- **Pause and ask**: anchor promotion involving a trade-off, relaxing a hard constraint, switching providers/pricing assumptions, deleting data, or changing the eval protocol.

## Phase 0 Verify Gate

- [ ] Eval set has enough negatives for realistic FP/precision and ≥20 positives for stable recall.
- [ ] Ship-candidate baseline re-measured on representative full eval set.
- [ ] Underlying signal/preprocessing pipeline audited.
- [ ] Scoring flags locked and spot-checked on one example by hand.
- [ ] Decision table and autonomy boundaries locked.
