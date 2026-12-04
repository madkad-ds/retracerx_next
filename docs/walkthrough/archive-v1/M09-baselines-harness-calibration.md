# M9 · Baselines, harness discipline, calibration (C5–C8) — proving five systems were measured identically

> **ReTraceRx walkthrough, module 9 of 12.** Prev: [M8 · The agent & un-fakeable citations](M08-agent-and-citations.md) · Next: [M10 · The evaluation matrix](M10-evaluation-matrix.md).

---

## Big picture

An ablation is only as good as the guarantee that every system saw identical data. This project makes that guarantee **structural**: one metric engine owns the holdout, the candidate universe, the strata, and the filtering; each system is reduced to a single function, `rank(disease, universe) → best-first drug ids`. A ranker *cannot* diverge the metric. The proof that the refactor is faithful: the KGE ranker reproduces the standalone D3 evaluation **to the digit**, and a seeded mock ranker reproduces the chance floor.

## Concept 1: the harness is frozen; Phase C injects into it

`d4_harness.py` is a **frozen Phase D artifact** — it ships with the KGE and mock rankers working and the LLM rankers as `NotImplementedError` stubs. Phase C does not edit it (D-C9: *C consumes D, never the reverse*; editing would void the reproduces-D3 guarantee). Instead, `c5_run.py` does `import d4_harness as H`, overwrites entries in `H.RANKERS` with the real classes from `c5_rankers.py`, and calls `H.main()`. Three injected systems:

- **`grounded_agent`** — wraps `run_agent`; abstention returns `[]`, which the harness scores as a miss (an honest one; abstention is tracked separately by C8).
- **`ungrounded_llm`** — the same Qwen model with **no graph** (`c6_ungrounded.py`): guided to emit drug *names*, which are mapped to whitelist IDs (exact match, then rapidfuzz `WRatio ≥ 90`). It always answers, never cites — pick-hallucination 1.0 *by construction*. (A second variant, `run_ungrounded_pool`, sees the retrieved drug names but no paths — the "fair middle" the API's contrast view uses.)
- **`graph_rag`** — the retrieved pool in B4 order with **no LLM at all** (D-C12). This is the fair within-pool baseline: agent-vs-graph_rag isolates exactly what LLM re-ranking adds, on the same pool.

Every ranker ends with `_cover()`: its ordering restricted to the universe, then the **unranked remainder appended in sorted order** — a deterministic full permutation, so ranks replay exactly.

## Concept 2: two universes, one artifact to beware

- **`plus_true`** (capability): universe = the 1,565 whitelist ∪ {the true drug}. Asks "can the system rank the true drug above 1,565 distractors?" — and keeps Stratum A at a usable n (24–38), since ~84% of novel true drugs aren't whitelist members.
- **`whitelist`** (deployment): universe = the 1,565 only. Asks "what could a fixed-shortlist product recover?" — with an explicit coverage ceiling. Its Stratum-A cells have n = 4–6 and are **never quoted as point estimates** (D-D21).

The two answer different questions and are **never averaged** (D-D14). Now the artifact (erratum E-C8): the agent reasons over its top-20 retrieved pool and `_cover` sorts the remaining ~1,545 drugs **alphabetically**. Full-universe MRR therefore punishes the agent for a tail it never ranked — an early pooled comparison made it look like "KGE beats grounding" purely through tail placement. The valid recovery comparisons are *within-pool* (agent vs graph_rag) and *Stratum-A paired* (M10). Recovery matching itself is done on **InChIKey**, not raw node ids, because 28 of the 1,565 are DrugBank colon-form ids while the holdout is 100% ChEMBL (D-C10 — and never normalize the colons: the colon form *is* the graph key for those nodes).

## Concept 3: calibration that knows its own limits (C8)

`c8_calibration_eval.py` measures the *decline* behavior: abstention rate by cause, **confident-invention** (`supported` but not faithful — the dangerous quadrant), and AUROC of the model's stated confidence against faithfulness (a hand-written Mann-Whitney with tie handling; 5 reliability bins):

| split | abstain rate | causes | confident-invention | AUROC(conf→faithful) | mean conf faithful / unfaithful |
|---|---|---|---|---|---|
| disease_cold | 0.0224 | zero_candidate 3 | **0** | 0.9924 | 0.756 / 0.101 |
| random | 0.0576 | zero_candidate 11 · no_faithful_support 6 | **0** | 0.9879 | 0.733 / 0.119 |
| drug_cold | 0.0595 | zero_candidate 13 · no_faithful_support 8 | **0** | 0.9900 | 0.737 / 0.116 |

Reliability is monotone (low-confidence bins ~0% faithful, high ~100%); the ungrounded baseline abstains 0% (always answers). **The caveat the code itself states** (and the report repeats): under guided decoding `faithful ≈ supported`, and confidence is emitted *alongside* the support decision — so AUROC ≈ 0.99 measures the agent's **self-consistency with its own support call**, a trustworthy decline signal, *not* calibration to clinical ground truth. There is no self-consistency *sampling* here either — decoding is greedy; "self-consistency" names what is measured, not a sampling method. `--reaggregate` recomputes from the per-pick dump without re-running the agent (and reproduces byte-identically — determinism doing real work).

## Technical detail

- **The per-query long table is the shared substrate** (D-D17): every run appends rows `(ranker, split, candidate_mode, disease, drug, stratum, rank)` to `artifacts/d4_harness/d4_perquery_<ranker>_<mode>.csv`. D6/D7/D8 and the paired tests are straight reads of this one schema — no per-system metric code anywhere.
- **Agent results are cached per (disease, split) and reused across both modes** — consistent because retrieval is mode-blind anyway (M8's second callout).
- **Pseudo-scores**: non-KGE systems emit no calibrated score, so any AUROC-style use takes `1/rank`, one convention for all (D-C11) — using the agent's confidence would be asymmetric (ungrounded has none).
- **Known operational trap (recorded, C5-1)**: the per-query CSV name carries ranker and mode but **not split** — split is a column. Run all splits in one invocation (`--splits a b c`); re-running a single split overwrites the file.

## Files to read

1. `scripts/d4_harness.py` — `evaluate()` and `KGERanker`/`MockRanker`; notice the stubs for the LLM rankers.
2. `scripts/c5_run.py` — eight lines that explain the whole dependency discipline.
3. `scripts/c5_rankers.py` — `_cover()`, the caching, `pseudo_scores`.
4. `scripts/c6_ungrounded.py` — both variants and the name→ID mapping.
5. `scripts/c8_calibration_eval.py` — the cause classifier (~L56) and the AUROC (~L67).

## Discrepancy callouts

- 🔴 **C8 classifies abstention causes by substring-matching the agent's reason strings.** `c2_agent` writes free-text `abstain_reason` messages; `c8_calibration_eval.py` buckets them (`zero_candidate`, `no_faithful_support`, `link_fail`) by matching substrings of those messages. Reword an abstain message in the agent and the calibration breakdown silently misclassifies. If you touch `c2_agent`'s abstention strings, grep c8 first — or better, refactor to an enum field.
- 🔴 **`paired_summary.csv` has no producer in the tree.** `c5_paired_delta.py` computes paired deltas but only **prints** them; nothing writes `data/phaseC/paired/paired_summary.csv` — yet `e0_config` points at it and `e0_preflight` gates on it as a **HARD** check, and the report quotes it. The committed CSV was evidently assembled outside the surviving scripts (likely a casualty of the repo flattening, M2). Reproducing it today means re-running `c5_paired_delta` per (split, baseline) and re-tabulating by hand.
- 🔴 **Stratum-A n differs between B7 and the harness.** `b7_stratumA.py` / the Phase B STATUS report n = 38/33/26 (random/disease_cold/drug_cold); the harness and everything downstream use **38/31/24**. Same concept ("graph-independent"), two operationalizations at different pipeline points (B7's retrieval-side cut vs the harness's post-resolution strata). The canonical numbers are the harness's; don't mix the two when quoting.
- ⚠ **E-C8 (recorded)**: never compare agent-vs-KGE on the full universe — the alphabetical-tail artifact. Within-pool or paired Stratum-A only.

---

*Next: [M10 · The evaluation matrix (D3–D8)](M10-evaluation-matrix.md) — the results themselves: why "everything ≈ chance on novel pairs" is the finding, degenerate significance, discrimination at chance, and the error taxonomy.*
