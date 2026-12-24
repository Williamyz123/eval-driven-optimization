# Dual-Track Reporting Guide

Split reports by audience using **separate filenames** (e.g., `executive-summary.md` vs `technical-defense.md`). Never mix both audiences in one bloated document.

## Shared Hard Rules (Both Tracks)

1. **Compare against the original ship baseline**—never an intermediate checkpoint unless the reader explicitly requests a step-by-step evolution view.
2. **One metric per column.** Always split confusion matrices into separate `TP | FP | FN | TN` columns. Never cram four numbers into a single cell. Put dataset size, positive/negative ratio, and round count in a table note.
3. **ASCII-safe Mermaid diagrams.** Failed Mermaid parses silently render as blank boxes. Wrap node labels in `["..."]`, avoid colons, quotes, parentheses, `<br/>`, and full-width punctuation inside edge labels or unquoted nodes, and keep arrows simple (`-->|label|`).
4. **Honest cost reporting.**
   - Separate **token/call volume** from **unit price** changes.
   - **If you do not know the exact pricing formula or billing rule, stop and ask.** Never invent or estimate dollar costs.
   - If the reader only asked for tokens/call counts, do not convert to currency without an explicit pricing source.
   - Report cost *increases* as honestly as cost *savings*.

---

## Track 1: Executive Summary (Decision-Maker View)

Audience: leaders who want conclusions only—no raw prompts, JSON dumps, or internal parameter shelves.

**Structure (keep it tight):**
- **Quality-only**: (1) Metric comparison table + (2) Plain-language solution diagram & explanation.
- **Quality + Cost**: (1) Cost comparison table (vs original ship baseline) + (2) Metric comparison table + (3) Plain-language solution diagram & explanation.

**Rules:**
- **Subtract process clutter**: show only the baseline and the recommended ship candidate(s). Leave intermediate anchors, failed probes, and fallback experiments inside `optimization/`.
- **Example table:**

| Option | Precision | Recall | F1 | TP | FP | FN | TN | Cost / 1k |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Baseline: strong-v1 | 0.82 | 0.78 | 0.80 | 78 | 17 | 22 | 883 | $4.80 |
| Recommended: cascade-fast-to-strong | **0.88** | **0.85** | **0.86** | **85** | **12** | **15** | **888** | **$1.95** |

*Note: synthetic example, 1,000-item representative eval set (100 pos / 900 neg), 5-run mean.*

- **Solution explanation**: one ASCII-safe Mermaid diagram showing *where* the pipeline changed, plus 2–4 plain sentences explaining *what* it does and *why* it helps.

---

## Track 2: Technical Defense (Peer-Review View)

Audience: engineers and reviewers who will challenge every number, reproduce runs, and audit negative results.

**Required 7-Section Skeleton (fixed order):**

1. **Conclusions First**: summary table of all candidate options, metrics, cost vs baseline, and recommended choice on one screen.
2. **System Overview**: ASCII-safe Mermaid diagram showing the full pipeline and which stage each candidate modifies.
3. **Baseline**: exact ship-candidate definition, config/prompt paths, and measured full-set metrics.
4. **Per-Candidate Breakdown** (one subsection per candidate, 4 items each):
   - Change summary + Mermaid diff
   - Verbatim key config or prompt snippet + file path (show exact lines changed vs parent)
   - Complete, uncompressed real dataflow example (real ID, raw outputs, vote/gate breakdown—or an exact file + field pointer if too large; never compress into one table cell)
   - Cost/token delta vs ship baseline (separating volume vs unit price)
5. **Complete Ledger of All Tried Methods**: include *negative* and dominated results (`Method | Metrics | Cost | Verdict | Evidence Path`). Tag every evidence path as either **tracked in git** or **local raw artifact (gitignored, reproducible)**.
6. **Bottleneck & Ceiling Analysis**: why progress stopped (precision/recall trade-off, signal ceiling, or spec ambiguity) and what upstream change would unlock the next jump.
7. **Reproducibility & Caveats** (always last): copy-pasteable commands for both the recommended option and the baseline (model, prompt path, params, dataset path, scoring command + required flags, aggregation rule), plus variance caveats (e.g., multi-run requirement).

*Standalone script rule*: if attaching an end-to-end reproduction script, it must be self-contained (prompts, API calls, orchestration, resume logic, scoring, and cost accounting—not a thin wrapper hiding logic in another runner) and verified via syntax check, `--dry-run`, and a real smoke or existing-output verification run.

---

## Pre-Delivery Checklist

- [ ] Baseline is the original ship-candidate baseline (not an intermediate checkpoint).
- [ ] Every metric and confusion-matrix count (`TP | FP | FN | TN`) has its own column.
- [ ] Executive track excludes intermediate exploration shelves.
- [ ] Mermaid diagrams use quoted ASCII-safe labels and render cleanly.
- [ ] Cost formula is verified (no guessed pricing; volume and unit price separated).
- [ ] Technical track includes negative results with tracked vs local-raw source tags, and places reproducibility commands last.
