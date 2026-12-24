# Experiment Disciplines

Rules for making comparisons trustworthy, diagnosing bottlenecks accurately, choosing the right leverage, and avoiding premature ceilings.

---

## A. Measurement & Validity

### 1. Control Variables
Keep every non-treatment variable locked across comparison arms: model version, API endpoint/provider, SDK version, decoding/sampling parameters (temperature, reasoning budget, max tokens), exact evaluation sample IDs, and scoring flags.

- **Lock exact sample IDs, never fuzzy filters.** When re-evaluating a subset or failure bucket, filter by immutable IDs—not duration, length, or filename substrings that can match a different split.
- Provider/endpoint differences are themselves variables (different quantization, defaults, or rate limits).

### 2. Choose the Ship-Candidate Baseline
Measure "% improvement" against the baseline the team would *actually deploy*, never an obsolete prototype or weaker placeholder model. Keep earlier prototypes in the tree for history, labeled as non-ship references, and exclude them from headline gain claims.

### 3. Re-Measure the Baseline on a Representative Full Set
Never trust a headline metric from a brief or small balanced slice without checking the class distribution:
- **Too few negatives inflate precision** (`P = TP / (TP + FP)`—fewer negatives mean fewer chances for false positives).
- **Too few positives destabilize recall** and can falsely kill strong conservative candidates.
- **Apply re-evaluation uniformly.** If you discover a small subset misled you about one candidate, re-test *all* candidates killed by that subset—not just your favorite—to prevent confirmation bias.

### 4. Audit the Underlying Signal Pipeline First
Before climbing top-line metrics, inspect the raw signal feeding your evaluator and model: timestamps, frame/sample rates, units, coordinate frames, tokenization/truncation limits, and normalization. Top-line aggregates (P/R/F1) can look fine on a narrow eval set while hiding systemic bugs that break in production or on new distributions.

### 5. Augment Over Replace
Design new ideas as `anchor + change` rather than throwing away everything already proven to work (`raw` vs `standalone prototype`). Comparing against a stripped-down pipeline hides regressions and breaks comparability.

### 6. Honest Accounting & Offline Replay Gates
- **Distinguish treatment effect from sampling variance.** Stochastic LLM/agent outputs vary run to run. If a single-run delta is smaller than the round-to-round spread, report it as noise until multi-run means confirm it.
- **Import official scoring functions for offline replay.** When simulating post-processing or gating rules on frozen outputs, import the canonical evaluation/verdict function directly (e.g., via `importlib`) rather than re-implementing it by hand, and pass an **identity gate**: zero mismatches across every `(sample_id, round)` pair on the unmodified baseline before trusting any variant.

---

## B. Attribution & Diagnostics

### 7. Upstream Inseparability vs Downstream Tuning
Before sweeping thresholds, voting rules, or filters to suppress false positives, identify which component introduced the error:
- If positives and hard negatives are **indistinguishable in the upstream outputs**, no downstream rule or threshold sweep can separate them (downstream information is a subset of upstream information).
- Before investing heavily in a new signal or extractor, check two gates in order:
  1. **Quality gate**: is the signal itself reliable/clean?
  2. **Discriminative-power gate**: does it actually separate positives from hard negatives?

### 8. Check Per-Stage Metrics (Avoid Absorbed Gains)
In multi-stage pipelines (extract → filter → judge → aggregate), local improvements in a middle stage can be completely erased by downstream stages. Check per-stage metrics before tuning a component to confirm it actually drives the final bottleneck.

### 9. Three-Way Bottleneck Diagnosis
When the primary model fails on hard cases, do not jump straight to "data limitation." Test three possibilities:

1. **Operator weakness** (fixable in same modality): a stronger independent model inspecting the *same raw input* gets it right. → Improve prompting, preprocessing, or extractor.
2. **Cross-modal / missing feature** (fixable by adding a new input channel): the primary modality lacks the cue, but another modality or structured metadata carries it. → Run a small probe before scaling.
3. **True information absence / GT ambiguity**: even an independent strong model fails on raw inputs, or label criteria conflict. → Escalate to data/spec owners; stop burning compute on tweaks.

*Diagnostic hygiene*:
- **Always include known-positive controls** in diagnostic probes. If controls also fail, your probe harness or input formatting is broken—invalidate the negative result and fix the harness first.
- **Diagnose per task/slice**; do not generalize one task's conclusion ("stronger model solved it") to another without testing.

### 10. Anti-Spurious Feature Combinations
When searching combinations of deterministic cues/features (AND-rules, heuristics, metadata filters), apply two filters before promoting any combination:
- **Single-cue shadow**: discard any combination whose support set equals one of its constituent single cues (it is just the single cue wearing decoration).
- **Dominated superset**: discard any larger combination when a smaller subset achieves equal or better target coverage with equal or fewer counterexamples.

---

## C. Prompt & Leverage Discipline

### 11. Follow the Leverage Ladder
Exhaust cheaper, higher-leverage variables before building heavier machinery:

1. **Tier 1 — Prompt & error-reasoning mining**: read actual model rationales on failure cases, iterate hypotheses as single-change tree nodes (minimum 3 targeted variants before moving up).
2. **Tier 2 — Peripheral orchestration**: heterogeneous-viewpoint ensembles (use genuinely *different* reasoning angles, not paraphrased copies that fail in lockstep), voting, deterministic post-processing, and tiered routing.
3. **Tier 3 — Data & model investment**: fine-tuning, new labeled data, or heavy data augmentation—only after Tiers 1–2 saturate and small probes confirm headroom.

### 12. Two-Sided Failure Mining
- **Read both TP and hard-negative rationales.** Checking only positives invents fake separating cues that actually occur verbatim on hard negatives.
- **Inspect raw inputs on confusable cases.** Models can produce identical, confident text rationales for very different raw inputs (hallucinated evidence vs genuine cases). Text mining hits a ceiling; inspecting actual inputs breaks it.

### 13. Keep Injected Prompt Files Clean
Files loaded verbatim into model context must contain *only* instructions for the model. Strip:
- Version changelogs or inline diffs (`# v4 changes vs v2`)
- Downstream architecture leaks (`"a reviewer step will catch FPs downstream"`—encourages reckless predictions)
- Evaluation sample IDs (`"fix case #142"`)

Keep those notes in design docs or `optimization/nodes/`.

---

## D. Adversarial Convergence Gates (Anti-Premature Ceiling)

Agents systematically confuse "I ran out of ideas" with "no better solution exists." Require these gates before declaring a task converged or abandoned.

### Gate 1: Sweep Curves Before Declaring Saturation
Never declare a continuous or ordinal parameter (threshold, top-k, duration, vote count, temperature) maxed out from a single point. Run ≥3 points to observe the curve (monotonic gain vs plateau vs inverted-U) and plot it via `scripts/plot_sweep.py`.

### Gate 2: Exhaustiveness Self-Checklist
Verify every item before declaring a ceiling:
- [ ] All non-obvious candidates were evaluated uniformly on the full set (no cherry-picked re-tests).
- [ ] Three-way bottleneck diagnosis (§9) ran with known-positive controls.
- [ ] Cross-modal / extra-metadata signals were considered (not just same-input tweaks).
- [ ] Candidates were tested in **augment** mode on top of the anchor, not standalone.
- [ ] Actual end-to-end optimization runs completed (diagnostics and oracle upper bounds alone are *not* optimization).
- [ ] You did not dismiss an entire method family based on one weak variant (e.g., same-prompt self-consistency failing does not refute heterogeneous-viewpoint ensembling).
- [ ] Oracle/windowed upper bounds checked for localization errors before blaming label ambiguity.

### Gate 3: Independent Backstop (High-Stakes Decisions)
Before shipping, abandoning a major direction, or declaring a hard ceiling, ask an independent reviewer (fresh context, *no* exposure to your reasoning chain—only problem spec, current best, tried methods, and failure modes) to propose missed levers. Require **falsifiable, executable tests** ("if test X separates these cases, headroom remains"), not opinions.

### Gate 4: Unanchored Fresh-Think (Suspected Local Optimum)
When multiple incremental levers fail in a row, stop incremental tweaking. Spin up a clean context with **only** the requirements, eval protocol, data traits, and constraints—**omit** your current pipeline and tried methods (sharing them anchors the thinker). Ask it to propose 2–3 architecturally distinct approaches:
- A novel approach gives you a cheap probe to run.
- Independently re-deriving your current architecture is strong evidence you are near a global optimum.
- Always deduplicate suggestions against `optimization/README.md` (including abandoned nodes) before executing—cheap models often re-propose already-refuted ideas.

### Gate 5: Per-Lever Abandon Bar & Zero-Loss Rule
- **Shallow probes kill configs, not levers.** If you only tried default settings, list the untried standard toolbox items before reopening or closing the lever. Record exactly *what config failed* and *what remains untried* in the tree's abandoned table.
- **Zero-loss rule**: never invent arbitrary minimum-gain thresholds (e.g., "skip if savings <40%") to judge whether to *keep* a strictly zero-loss improvement. Separate two questions: *"Should we bank this risk-free win?"* (always yes) vs *"Should we spend more cycles pushing it further?"* (prioritize with thresholds).
