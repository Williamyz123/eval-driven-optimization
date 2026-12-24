# Optimization Decision Rules

> Stable norms extracted from the optimization tree. Update only the hard-constraint thresholds and tie-breaker line for your project.

## 1. Anchor Promotion Rules

### Quality Mode
- **Strict dominance**: every objective ≥ current anchor, at least one strictly better beyond noise, and all hard constraints satisfied → **eligible for automatic upgrade**.
- **Trade-off**: at least one objective better and at least one worse beyond noise → **requires explicit human approval**.
- **Noise tolerance**: differences within round-to-round sampling variance count as ties (`0`).
- **Hard constraints override metrics**: violating any hard constraint (`[e.g., precision < 0.85]`) disqualifies a node from becoming anchor.
- **No partial dominance claims**: 4 wins + 1 loss is a **trade-off**, never "4/5 dominate". Verify deterministically with `scripts/pareto_check.py`.

### Cost / Latency Mode
- **Cost anchor**: cheapest/fastest shippable node whose quality stays within noise of the floor.
- **Zero-loss cost win**: lower cost/latency with equal quality (within noise) strictly dominates on the cost axis—bank it immediately regardless of saving size, after verifying OOD buffers and excluded-row stress tests.
- **Drop below floor**: turns the saving into a trade-off requiring explicit human sign-off.

## 2. Tie-Breaker

When two nodes tie within noise on all primary quality metrics and both satisfy hard constraints: **prefer the lower cost / lower latency / simpler pipeline**. *(Edit or remove if your project uses a different tie-breaker.)*

## 3. Verification Tiers

| Tier | Description | Safe for anchor / ship decisions? |
|---|---|---|
| `sanity` | Small balanced sample (pos + neg) × 1 run | No — wiring & signal only |
| `subset multi-run` | Medium slice × multiple runs | Caution — stability check only |
| `full multi-run mean` | Representative full eval set × multiple runs | Yes — required for frontier & anchor |
| `production-like` | Shadow traffic / real operational sample | Yes — final ship gate |

## 4. Forbidden Actions

- Branching a new experiment off an `abandoned` node without explicitly documenting a new hypothesis or changed config.
- Promoting a `sanity` or `subset` node onto the Pareto frontier.
- Calling a candidate a "strict dominance" win without running `scripts/pareto_check.py`.
- Promoting a cascade/skip gate as default without running excluded-row negative stress testing.
