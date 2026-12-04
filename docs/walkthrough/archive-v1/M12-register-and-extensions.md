# M12 · Discrepancy register & extension map — closing the tour

> **ReTraceRx walkthrough, module 12 of 12.** Prev: [M11 · Serving & demo](M11-serving-and-demo.md) · Index: [M0 · Orientation](M00-orientation.md).

---

## Big picture

Two closing questions: **what can you trust, and what would you build next?** The short answers: trust anything a gate measured (manifests, verify outputs, the determinism machinery — these held up everywhere this walkthrough checked); verify before relying on anything in the *missing-file families* or the *stale-example family* below. And the one extension the whole project points at is 3-hop retrieval — the only lever that can move novel recovery off zero.

## The consolidated register

### Group A — gaps that block reproduction or deployment (fix first)

| # | finding | where | suggested fix |
|---|---|---|---|
| A1 | 🔴 `data/phaseC/paired/paired_summary.csv` **has no producer in the tree** — `c5_paired_delta.py` only prints; yet `e0_preflight` gates on the file (HARD) and the report quotes it | M9 | write a small driver that loops `c5_paired_delta` over (split, baseline) and emits the CSV |
| A2 | 🔴 **D8 error analysis is documented but absent**: no `d8_error_analysis.py`, no `artifacts/d8_error/`; its results survive only in the Phase D STATUS. The agent-vs-graph_rag paired JSON is missing from `d7_stats/` too | M10 | recover from git history if it ever was committed; else re-author from the STATUS spec |
| A3 | 🔴 **Phase E can't come up as committed**: `docker-compose.phaseE.yml`, `e5_dashboard.py`, `e6_pick_demos.py` missing; `e1_up.sh` depends on the compose file and prints wrong next-steps (`api.main:app`, `ui/app.py`) | M11 | either restore the compose file or rewrite `e1_up.sh` around `c1_serve_vllm_fp16.sh` + `neo4j_env.sh` (the stack that actually works) |
| A4 | 🔴 **C7 and the stretch tree are gone**: `c7_generate/aggregate/rubric` + `S1_serving/property_tool` files listed as "built and parked" in the Phase C STATUS are absent; `e0_config` still probes the legacy path | M2 | recover or mark deferred-and-lost; prune the legacy path probe |
| A5 | 🔴 **Retraining with `d2_train_kge.py` defaults (50 epochs / batch 4096) will not reproduce the shipped models (300 / 8192)** — truth lives only in `d2_meta.json` | M6 | set the defaults to the shipped values, or gate on d2_meta at load |

### Group B — things that will mislead a reader

| # | finding | where | suggested fix |
|---|---|---|---|
| B1 | 🔴 README links the deleted report (recover: `git show cf4ef46:ReTraceRx_Report.md`); the STATUS docs (tier-2 truth, cited by code comments as D-*/E-* IDs) aren't in the repo at all | M0 | restore the report; commit the four STATUS records under `docs/` |
| B2 | 🔴 **Contract doc's example is stale three ways**: drug-first triples, relation names that don't exist in this graph, 0.6/0.3/0.1 weights vs live **0.2/0.4/0.4** — and `b4_rank.py`'s in-code defaults match the stale weights | M7 | fix the example; make b4 fail loudly without `b4_config.json` |
| B3 | 🔴 "Undirected handled inside `compute_path_id`" (docstrings in `c2_agent.py`, `c3_verify.py`) is **false** — it's a plain ordered-JSON SHA-1; only `sampled_graph_assert` is undirected. Bites anyone verifying paths from a second source | M8 | fix docstrings now; add orientation canonicalization *with a version bump* if a second path source ever lands |
| B4 | 🔴 README's "reachable whitelist (1,565)" is **drugs** (1,700 − 135), not diseases; README also claims torch `+cu130` is "pinned in the lockfiles" (locks carry plain 2.13.0) | M4, M2 | one-line doc fixes |
| B5 | 🔴 Stratum-A n: B7 reports 38/33/26, the harness (canonical) 38/31/24 — same concept, two operationalizations | M9 | note in b7 output or docs; always quote the harness numbers |

### Group C — latent traps (know before you edit)

| # | finding | where |
|---|---|---|
| C1 | ⚠ **E-B8/OB-3 still open**: missing `b3_metapath.json` → silent placeholder fallback → 0 candidates with no error. A healthy retriever logs ~27 types at startup, not 9 | M7 |
| C2 | 🔴 `c8` buckets abstention causes by **substring-matching** `c2_agent`'s reason strings — rewording silently misclassifies | M9 |
| C3 | 🔴 The agent's `mode` arg is silently dropped before retrieval (introspection; `b6.retrieve_candidates` has no such param) | M8 |
| C4 | 🔴 `a8_verify` G3 is vacuous (greps the underscore spelling in a hyphen-spelled file); real enforcement is `a8_emit_kge` Gates A/B + D1's assertion | M4 |
| C5 | 🔴 `b4_rank.py:118` hardcodes the hyphen indication literal as a fallback, against the derive-never-hardcode rule (D-C2) | M5 |
| C6 | 🔴 Script generations with inconsistent suffix convention: `a1_*_2.py` are live, but plain `a2_source_policy.py` is newer than its `_2` — check `a2_common`/manifests before running duplicated stages | M3 |
| C7 | ⚠ C5-1: the per-query CSV filename omits the split — run all splits in one invocation or you overwrite | M9 |
| C8 | ⚠ ED9/ED10 open: re-run D3 one split per process; confirm the 319/323 negative provenance before quoting D5b denominators | M10 |
| C9 | 🔴 Phase E trio: `NEO4J_PASS` vs `NEO4J_PASSWORD`; unauthenticated readiness poll vs keyed server; `--rm` vs `docker start` recovery; plus dead code in the serve script | M11 |
| C10 | ⚠ Hardcoded local credentials; preflight checks code by regex, not import; the UI always answers the `whitelist` (deployment) question while headlines are `plus_true` | M11 |
| C11 | ⚠ pyarrow 25 vs 24 across locks — the two venvs don't read parquet with identical code | M2 |

### The recorded-errata canon (read, don't re-litigate)

The project's own registers remain the richest safety documentation: Phase A **E1–E30** (especially E3 whole-label leakage, E16/E22/E27 the population confusions, E19 the NULL-prefix trap) and §C-6 ("'edgeless' has meant three things — attach the scope"); Phase B **E-B1–E-B10**; Phase C **E-C1–E-C9** (especially E-C4 no-free-text and E-C8 the tail artifact); Phase D **ED1–ED10**. The meta-lesson, stated by the project itself: *prose treated as measurement* — gate on files, never on numbers copied from sentences.

## Reading order (if you read only six things)

1. `git show cf4ef46:ReTraceRx_Report.md` — the why.
2. `docs/retrieval_contract_v1.md` — the B↔C interface (semantics table; ignore the example, B2).
3. `scripts/c2_agent.py` — the whole agent, 323 lines; `_build_candidate_prompt` is the thesis.
4. `scripts/b5_serialize.py` + `scripts/c3_verify.py` — the faithfulness pair.
5. `scripts/a7_leakage_holdout.py` — exam integrity.
6. `scripts/d4_harness.py` (+ `c5_run.py`, 8 lines) — measurement integrity.

## The extension map: 3-hop retrieval (OB-1)

**Why it's the lever**: Stratum-A pool recall is 0 *by construction* at 2 hops (M4's pincer); the Phase B STATUS notes every Stratum-A miss is plausibly a drug one interaction away from a disease gene (e.g. `disease → gene → pathway/gene → drug`).

**What's already known** (don't re-learn it): naive `expandConfig` at 3 hops times out past 90 s — 1,901 diseases have >1,000 gene associations, and dense diseases are the *majority*, so a per-query 2-hop fallback is ruled out (E-B9/D-B11). The viable shapes named in the registers: strict per-level BFS limits, or precomputed mechanism subgraphs.

**What changes, and what deliberately doesn't:**

| touchpoint | change |
|---|---|
| `data/retrieval/b3_metapath.json` | `max_level: 3`; the currently-inert bridge types (`PWY_GEN__INTERACTS_WITH`, `PHE_GEN__ASSOCIATED_WITH`, `DIS_PHE__PHENOTYPE_PRESENT`) become live |
| `scripts/b3_retrieve.py` | the real work: per-level capped BFS or precomputed subgraphs; remove the silent fallback (OB-3) while you're in there; revisit the hub threshold per level |
| `scripts/b4_rank.py` | mostly ready: the `2/n_hops` length factor and max-edge specificity generalize; support counts intermediate *tuples*, so 3-hop tuples work; re-tune weights after (OB-2 — strictly second-order) |
| `scripts/b5_serialize.py` | `compute_path_id` handles any path length unchanged — **but** honor B3's finding: if a new retrieval path serializes triples in a different orientation, hashes diverge and real paths look fabricated (B3 above). Keep one serializer, or bump the contract version |
| contract v1.0 | **no change** — the shape was frozen for exactly this day; only contents (path lengths) change |
| `scripts/c2_agent.py` | no structural change; watch the per-candidate token budget as `nl_evidence` grows |
| evaluation | re-run B7 (expect Stratum-A pool recall > 0 as the success criterion), then C3/C5/C8 and D6/D7; add the queued Stratum-A bootstrap CIs (OB-4); C7 blinded plausibility un-defers once recovery > chance (OB-C1) |

**Secondary levers, in order**: raise retrieval `k` past 20 for capability runs (OB-C2 — irrelevant until the pool contains the drugs); per-split B4 weights (OB-C3); contraindication-as-signal ablation (deferred at D29).

## Where to go from here

This tour's modules live in `docs/walkthrough/M00–M12`. Three low-cost repo improvements would make the next person's onboarding trivial: restore `ReTraceRx_Report.md`, commit the four STATUS records under `docs/`, and fix the Group A items — A1 and A3 are an afternoon each.

---

*Tour complete. Index: [M0](M00-orientation.md) · [M1](M01-thirty-second-system.md) · [M2](M02-repo-anatomy.md) · [M3](M03-sources-and-identity.md) · [M4](M04-leakage-circularity-holdouts.md) · [M5](M05-database-physically.md) · [M6](M06-kge-baseline.md) · [M7](M07-retrieval-and-contract.md) · [M8](M08-agent-and-citations.md) · [M9](M09-baselines-harness-calibration.md) · [M10](M10-evaluation-matrix.md) · [M11](M11-serving-and-demo.md) · M12 (this file).*
