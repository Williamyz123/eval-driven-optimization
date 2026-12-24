# [Project Name] — Optimization Tree

> Version: v0.1 · Updated: YYYY-MM-DD  
> Single source of truth for lineage, Pareto frontier position, verification tier, and status.  
> Keep this entry thin (~100–130 lines). Put parameter sweeps and deep diagnostics in `nodes/`. Rules live in [`rules.md`](rules.md).

## TL;DR — Current Ship Choices

| Line | Node | Full Set (N-run mean) | Status | Details |
|---|---|---|---|---|
| Primary | `[anchor-node]` | `P=.. R=.. F1=.. cost=..` | 📦 anchor | [`nodes/..`](nodes/node.md) |
| Alternative | `[frontier-node]` | `P=.. R=.. F1=.. cost=..` | ⭐ frontier | [`nodes/..`](nodes/node.md) |

## 1. Anchor & Pareto Frontier (Decision View)

**Recommended ship config**: `[one sentence stating which node to ship and why.]`  
**Do best quality and best cost combine?** `[Yes — zero-loss cascade / No — trade-off X vs Y.]`

| Node | Role | Precision (≥..) | Recall | F1 | Cost / 1k (≤..) | p95 Latency |
|---|---|---:|---:|---:|---:|---:|
| `[baseline-node]` | baseline (origin) | .. | .. | .. | .. | .. |
| **`[anchor-node]`** | **📦 anchor** | .. | .. | .. | .. | .. |
| `[frontier-node]` | ⭐ frontier | .. | .. | .. | .. | .. |

*Note: always keep the original ship baseline on the first row so net delta is immediately visible.*

## 2. Lineage Tree (Complete, ASCII)

Every node—active, intermediate, abandoned, and blocked—stays in the tree to preserve lineage. **Only active nodes carry badges** (`📦 anchor`, `⭐ frontier`, `📜 prev-anchor`). Abandoned/blocked markers (`❌` / `⏸`) and reasons live in `§3.2`, never here.

```text
baseline-node
├── failed-idea-a
├── improved-prompt-v2
│   ├── improved-prompt-v2+fewshot ⭐ frontier
│   └── cascade-fast-to-strong 📦 anchor
└── blocked-idea-b
```

## 3. Node Tables (Complete)

### 3.1 Active & Upgrade Chain

| Node | Parent | Transform | Full Metrics | Status | Verification | Details |
|---|---|---|---|---|---|---|
| `baseline-node` | `(root)` | ship-candidate start | `P=.. R=.. cost=..` | baseline | full N-run | — |
| `anchor-node` | `parent` | `+delta` | `P=.. R=.. cost=..` | 📦 anchor | full N-run | [`nodes/..`](nodes/node.md) |

### 3.2 Abandoned & Blocked

| Node | Parent | Status & Reason | Untried / Reopen Condition | Evidence |
|---|---|---|---|---|
| `failed-idea-a` | `baseline-node` | ❌ `[why it failed]` | `[config failed; what remains untried]` | `findings/..` |
| `blocked-idea-b` | `baseline-node` | ⏸ Blocked (`[dependency]`) | `[what clears the block]` | `roadmap.md` |

## 4. Maintenance Protocol

1. Never delete or collapse abandoned/blocked nodes from `§2` or `§3.2`.
2. Offload sweep tables, plots (`scripts/plot_sweep.py`), and diagnostics to `nodes/<node>.md`.
3. Only active nodes carry badges in `§2`; `❌` and `⏸` live only in `§3.2`.
4. Before updating anchor numbers, grep all occurrences in this file so TL;DR, `§1`, `§2`, and `§3` stay synced.
5. When adding a new candidate, run `scripts/pareto_check.py` and demote any newly dominated frontier node to `mid-node`.

## 5. Tree Version Log (Append-Only)

- YYYY-MM-DD: v0.1 — Initialized tree with baseline node.
