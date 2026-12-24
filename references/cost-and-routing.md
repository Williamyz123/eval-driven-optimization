# Cost, Latency & Tiered Routing Optimization

When switching to **Cost / Latency Mode**, quality becomes a floor constraint and cost/latency becomes the primary Pareto axis being pushed down. The same optimization tree tracks both axes.

## 1. Measure Cost Share by Layer — Not Raw Call Count

Break spend down by stage using **actual billed tokens, GPU seconds, or wall-clock time** before choosing a lever. Cutting 95% of cheap text-only calls may only trim 5% of total spend if 90%+ of tokens sit in media-heavy, long-context, or reasoning calls.

- **Log per-call usage in every experiment artifact.** Store input tokens, output tokens, cache hits, model tier, and latency per sample/stage in results files. Without per-call records, cost claims cannot be independently audited or recomputed later.

## 2. Reorder Execution by Dependency DAG

Exploration pipelines often run expensive judgments on *everything* first and filter later during offline analysis. Do not price exploration order as production cost.

1. Draw the execution dependency DAG: which fields come from cheap metadata/rules/fast models, and which require heavy extraction or strong models?
2. Move cheap deterministic filters ahead of expensive calls and materialize stage manifests so expensive tiers only run on surviving rows.

## 3. Two Safe Cascade & Skip Patterns

### Pattern A: Provably-Overridden Skip (Safest)
Find inputs where downstream deterministic rules guarantee the same final outcome *regardless* of what the expensive upstream model outputs. Skip the expensive call completely and prove zero loss both analytically (trace the rule chain) and empirically (verify 0 flipped positives on historical data).

### Pattern B: High-Recall Cheap Pre-Filter & Vote-Margin Routing
When a cheaper model tier achieves recall ≥ the strong model on the eval set, route in stages:
- Run the cheap model first and escalate only candidate or uncertain items to the strong model.
- **Offline containment check**: compute the overlap on existing data; zero loss requires `cheap_positives ⊇ strong_positives` (no strong-model TP dropped by the gate).
- **Vote-margin confidence routing**: when running a cheap model multiple times, use agreement margin as a routing signal:
  - Unanimous high-confidence votes (e.g., 5/5 negative) short-circuit immediately—implement **early stopping** once the remaining votes can no longer change the routing outcome, or extra votes eat the savings.
  - Borderline margins (e.g., 3/5 or 4/5) escalate to the mid/strong tier.
  - Calibrate thresholds on a validation split and run negative stress testing before shipping.

*Caution*: never put a **low-recall** cheap detector in front of a high-recall strong model hoping to save money—every missed case becomes an unrecoverable false negative.

## 4. Search Routing Policies Offline Before Paying for Runs

If quality iterations already produced predictions from multiple model tiers (`fast`, `mid`, `strong`) on the same eval set:

1. Assemble a single offline cross-tier table joined by immutable sample ID.
2. Sweep routing thresholds, skip rules, and vote-margin policies offline (near-zero API cost).
3. Spend API budget only on full multi-run verification of the top 1–3 candidate policies.

## 5. Excluded-Row Negative Stress Testing (Mandatory Gate)

Validating a cascade or skip gate only on the *selected/kept* rows proves nothing about safety—it hides false negatives silently discarded by the gate.

- Always send the **excluded / skipped rows** (or a statistically adequate stratified sample) to the strong model as a negative stress test.
- If excluded rows flip into valid positives (`supported` / true-positive flips), **do not promote** that profile as the default zero-loss ship configuration. Mark it clearly as a trade-off or overfit/stress-failed candidate and adjust the gate or escalate to humans.

## 6. Watch Local Compute & OOD Safety Buffers

- **Gates are not free.** If a "cheap" pre-filter runs a heavy local extractor over every input, you may only shift cost from API bills to GPU/CPU bills. Measure end-to-end cost (API + local compute + latency).
- **Leave OOD safety margins.** In-sample "zero loss" often hinges on a dataset quirk (e.g., all current positives fall in a narrow length bucket). Avoid tuning a skip gate right to the knife edge; keep conservative buffers, favor high-recall triggers, and re-verify on held-out or shifted distributions.

## 7. Config-Aware Resume Keys & Honest Cost Units

- **Config-aware cache/resume keys**: hash every factor that affects output—model ID, prompt hash, input mode, dataset manifest digest, selected IDs, decoding/thinking parameters, and candidate profile. If a complete matching artifact already exists, reuse it *without initializing the API client*. Stale path-only keys silently mix configs or burn duplicate spend.
- **Lock the cost unit and production call graph**: choose one explicit unit (`USD / 1k items`, `tokens / item`, `strong-model-call equivalents`, or `p95 latency ms`). Evaluate cost strictly over the production call graph—do not inflate the baseline to match a candidate's extra voting rounds, and do not report a candidate's single-round cost if production runs 3 rounds.
- **Separate token volume from unit price**: changing prompt wording or model tier changes *price*, not necessarily *token count*; adding multi-round voting or cascades changes *token count*.
