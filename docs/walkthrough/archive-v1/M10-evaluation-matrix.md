# M10 · The evaluation matrix (D3–D8) — what the numbers honestly say

> **ReTraceRx walkthrough, module 10 of 12.** Prev: [M9 · Baselines, harness, calibration](M09-baselines-harness-calibration.md) · Next: [M11 · Serving & demo](M11-serving-and-demo.md).

---

## Big picture

This is where the project's intellectual honesty pays out. The matrix (systems × splits × strata × modes) could have been reported as "the agent matches a strong KGE baseline" — instead it is reported as what it is: **on novel (Stratum-A) recovery, every system is statistically indistinguishable from every other, and from chance**; the KGE can't even tell trial failures from approvals (discrimination at chance); and the differentiation between systems lives *entirely* in faithfulness and abstention (M8–M9). The finding is the diagnosis, and the statistics are built to prevent over-claiming in either direction.

## Concept 1: how a recovery number is actually computed (D3)

For each held-out disease, score every candidate (for the KGE: head prediction via the learned inverse of the indication relation), restrict to the mode's universe, then apply the **filtered ranking protocol**: remove *other known-true drugs* for that disease (the stripped indication edges ∪ this split's positives) before reading the true drug's rank — a correct-but-different drug must not push the target down. Report Hits@1/3/10 and MRR (a miss counts as 0) **per stratum**, with a reconciliation gate: A + B + C_unreachable + C_not_candidate = total positives, and the Stratum-C checksum counts **distinct drugs** against A8's figure (an earlier version compared pairs to drug-counts and falsely failed — erratum ED8; granularity is itself a fact to track).

The D3 ↔ D4 relationship is the integrity proof from M9: the harness reproduces D3 to the digit. One recorded subtlety (ED9): D3's own `known` filter is *mutated across splits* if you run several splits in one process — the harness fixed this with a per-split copy; the D3-side confirmation re-run is still deferred (non-adverse: the leak could only remove competitors, never the target).

## Concept 2: the recovery result, and how not to over-read it

**Stratum-A `plus_true` MRR** (95% bootstrap CIs, 2,000 resamples, seed 20260727):

| system | disease_cold (n=31) | random (n=38) | drug_cold (n=24) |
|---|---|---|---|
| grounded agent | 0.0018 [0.0012, 0.0026] | 0.0285 [0.0018, 0.0814] | 0.0051 [0.0024, 0.0095] |
| KGE (RotatE) | 0.0036 [0.0015, 0.0066] | 0.0282 [0.0045, 0.0612] | 0.0111 [0.0028, 0.0226] |
| graph-RAG | 0.0019 | 0.0110 | 0.0052 |
| ungrounded LLM | 0.0020 | 0.0287 | 0.0082 |
| mock (chance) | 0.0033 | 0.0040 | 0.0014 |

Every cell sits in the same near-zero band; on the zero-shot disease_cold split, every system's Stratum-A Hits@10 is exactly **0**. Three statistical disciplines keep this honest:

- **Bootstrap the per-query values, never the aggregate** (D-D21) — and never quote the `whitelist` Stratum-A cells (n = 4–6; CIs span most of the achievable range) as point estimates.
- **Paired deltas on identical query indices** (D-D22) isolate the system effect: agent − KGE, agent − graph_rag, agent − ungrounded. Every non-degenerate CI includes 0.
- **Recognize degenerate significance.** Two agent-vs-ungrounded cells have CIs excluding 0 at |ΔMRR| ≈ 0.0001–0.0002 with **zero discordant pairs** — both systems miss everything, and the "difference" is only *where in the alphabetical deep tail* each buries the unrecovered drug. Reported as artifacts, not effects. (The lone directional hint anywhere: on `random`, agent vs graph_rag ΔMRR +0.0175 — LLM re-ranking lifting the true drug within the shared pool — but the CI grazes 0 with discordance 1. Underpowered, noted, not claimed.)

The paired machinery also supports the **"don't enlarge the holdout" conclusion** (C-8): zero discordance at every k means there is no signal to power — a bigger n would only tighten a CI around zero. The ceiling is retrieval, and the lever is 3-hop.

## Concept 3: discrimination and the error taxonomy

**D5b — true-negative discrimination.** Against the frozen per-split holdout negatives (random 319 / disease_cold 208 / drug_cold 323 — the pre-resolved, split-scoped sets, deliberately *not* A5's broader 2,212), the KGE scores positives vs trial failures with `score_hrt` on the forward indication relation. Result: **AUROC 0.437–0.540, every 95% CI includes 0.5** — chance, on every split and stratum. Because the reachable holdouts are *positive-heavy* (prevalence 0.69–0.78), AUPRC is read only against its prevalence baseline — and on the honest `A_only` stratum it sits at or below prevalence. No precision signal either. This is why B4 demoted the KGE weight (M7).

**D8 — error taxonomy.** Misses decompose into the structural ceiling (unreachable pairs — a data property) and ranking misses; the agent adds an explicit **abstention** bucket (2–6%); retrieval/reasoning/hallucination buckets are N/A for the KGE by construction (it ranks the whole pool — every reachable error is a ranking miss). The measured shape: deep misses dominate (the 101+ rank band holds ~85–100% of ranking misses vs 2–3 near-misses at 11–50) — **weak global signal, not top-k miscalibration**; re-ranking the top 50 wouldn't help. But see the first callout: the D8 code and artifacts are gone from the tree.

## Technical detail

- `d7_bootstrap_ci.py`: loads *all* `d4_perquery_*.csv`, dedupes, computes per-query RR + hit indicators, resamples with one shared index per iteration (N_BOOT=2,000, seed 20260727), writes `d7_percell_ci.csv`; paired mode resamples the same indices for both systems. The shipped paired JSONs cover agent-vs-KGE, agent-vs-ungrounded, and KGE-vs-mock (where `random`/`drug_cold` exclude 0 but `disease_cold` does not — the KGE is genuinely ≈ chance on the zero-shot split, which is the floor the agent "must beat" and doesn't need to).
- `d5b_auroc_kge.py`: vocabulary-missing pairs dropped and counted; 2,000-iteration bootstrap per pair (seed 0 — the one bootstrap not on 20260727); emits `full_AB` and `A_only`.
- Where everything lands: `artifacts/d3_eval/`, `artifacts/d4_harness/`, `artifacts/d5_discrimination/`, `artifacts/d7_stats/`, `data/phaseC/paired/`.

## Files to read

1. `scripts/d3_evaluate_kge.py` — the filtered protocol, strata, reconciliation (and remember it's secretly a library, M2).
2. `scripts/d7_bootstrap_ci.py` — per-query bootstrap + paired delta mechanics.
3. `scripts/d5b_auroc_kge.py` + `artifacts/d5_discrimination/d5b_discrimination_disease_cold.json`.
4. `artifacts/d7_stats/d7_percell_ci.csv` — the full matrix with CIs; report §8 reads straight off it.
5. `scripts/c5_paired_delta.py` — the Stratum-A paired test (reciprocal-rank bootstrap + exact McNemar).

## Discrepancy callouts

- 🔴 **D8 is documented but absent.** The Phase D STATUS lists `scripts/d8_error_analysis.py` and `artifacts/d8_error/{d8_ranking_miss_by_stratum.csv, d8_ceiling_buckets.csv, d8_error_summary.json}` as complete deliverables (with measured results quoted above), and the README's layout line says "D8 errors" — but **no `d8_*` script or artifact exists in the tree** (verified). Same flattening-casualty family as the missing `paired_summary.csv` producer (M9) and the C7/stretch files (M2). The D8 *numbers* survive only in the STATUS document.
- 🔴 **The agent-vs-graph_rag paired JSON is also missing**: `artifacts/d7_stats/` holds agent-vs-KGE, agent-vs-ungrounded, and KGE-vs-mock, but the agent-vs-graph_rag deltas quoted in the report exist only in `paired_summary.csv` — the file with no producer (M9). The report's paired table is thus only partially reproducible from committed code + artifacts.
- ⚠ **ED9 (recorded, open)**: the D3 cross-split `known`-filter mutation — harness-side fixed, D3-side confirmation re-run still deferred. Non-adverse by analysis, but if you ever re-run D3 standalone, do it **one split per process**.
- ⚠ **ED10 (recorded, open)**: the `random`/`drug_cold` negative counts (319/323) are unconfirmed provenance (only disease_cold's 208 matches the frozen-bundle listing). The qualitative D5b result is robust to this; confirm before quoting AUROC denominators.

---

*Next: [M11 · Serving & demo (E)](M11-serving-and-demo.md) — the gate chain, the two containers, the API, the evidence-subgraph UI, and the largest cluster of unrecorded discrepancies in the repo.*
