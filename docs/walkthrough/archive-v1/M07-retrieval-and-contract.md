# M7 · Retrieval & the contract (B1–B7) — from a disease name to citable evidence

> **ReTraceRx walkthrough, module 7 of 12.** Prev: [M6 · The KGE baseline](M06-kge-baseline.md) · Next: [M8 · The agent & un-fakeable citations](M08-agent-and-citations.md).

---

## Big picture

Phase B turns free text ("type 2 diabetes") into a **retrieval contract**: a linked disease node, a ranked list of candidate drugs, and — the part everything downstream depends on — each candidate's supporting **paths**, serialized with deterministic IDs so a later citation can be verified byte-for-byte. The pipeline is linker → retriever → ranker → serializer, packaged as three tools the agent calls. Its honest self-measurement (B7) is also where the project's central limitation was first quantified: the pool contains the true drug for ~20–25% of reachable queries overall, and for **0%** of the genuinely novel ones.

## Concept 1: linking — escalate from cheap to clever, never guess silently

The linker resolves a mention to a `graph_id` in three layers, cheapest first (`b2_link.py`):

1. **Exact match** on a normalized surface, against an 83,347-surface dictionary built from 25,344 disease nodes (OBA excluded; broad/narrow/related synonyms deliberately dropped — they wreck precision; ambiguity fell 2,879 → 2,494 surfaces). The score encodes *provenance*: a name match (1.00) beats an exact-synonym match (0.98) beats a concept/SNOMED name (0.95).
2. **Fuzzy match** (rapidfuzz `token_sort_ratio` ≥ 90), score capped at 0.95 so it can never beat an exact hit.
3. **SapBERT/FAISS embeddings** — biomedical-entity BERT [CLS] vectors, L2-normalized in a flat inner-product index — for paraphrases ("sugar diabetes").

The crucial behavior: below the embedding threshold (0.85), the linker returns **`graph_id = None` plus ranked `alternatives`** — a disambiguation set, never a silent wrong link (D-B7). Confident links still carry near-ties (within 0.03) as alternatives. This propagates all the way to the UI, where "Which disease did you mean?" is a first-class outcome.

## Concept 2: retrieval — one metapath, a hub blacklist, and the measured 3-hop wall

The retriever (`b3_retrieve.py`) runs APOC `path.expandConfig` from the disease node: composite-type whitelist as the relationship filter with **no direction arrows** (undirected store, M5), `labelFilter '/DRG'` (paths must end on a drug), BFS, node-path uniqueness, terminus restricted to the 1,565 reachable whitelist, and **560 hub nodes blacklisted** (any intermediate with degree ≥ 3000 — promiscuous genes/anatomy; drugs and diseases are never blacklisted, since you must not remove the query or a potential answer). The live config (`data/retrieval/b3_metapath.json`) pins **`min_level: 2, max_level: 2`**, limit 500, timeout 90 s.

Two consequences:

- Although the config lists 27 relation types (including pathway/phenotype bridges), at exactly 2 hops the only path that can complete is **disease –ASSOCIATED_WITH– gene –(drug-gene relation)– drug**. The bridges would only matter at 3 hops.
- **3-hop was attempted and is intractable here, measured, not assumed**: 1,901 diseases have >1,000 gene associations, the third hop fans out combinatorially, and runs timed out past 90 s. A per-query "fall back to 2-hop when too big" was ruled out because dense diseases are the *majority*. `max_level 2` is a data-justified decision (D-B11), and 3-hop is the project's scoped next lever (M12).

## Concept 3: ranking and the contract — what a candidate carries

**Ranking (`b4_rank.py`)**: `score = W_kge·kge_norm + W_sup·support + W_spec·specificity`, with the **live weights 0.2 / 0.4 / 0.4** (`data/retrieval/b4_config.json` — KGE demoted after Phase D measured it at chance on disease_cold; see callouts). The components are biology-aware:

- `kge_norm`: the M6 model's raw scores, min-max normalized *within the disease's candidate pool*; a drug the KGE can't score gets **`null`, never 0** (0 silently sinks a candidate; null means "no score exists"), and the weights renormalize over the other two terms.
- `support`: the number of **distinct intermediate genes** (tuples), capped at 5 — "10 paths through 3 genes" counts as 3, de-inflating promiscuous multi-target drugs.
- `specificity`: inverse log-frequency of the path's **rarest** edge type (max, not mean — the mandatory, ubiquitous disease–gene terminus would otherwise dilute every path identically), with the four drug-handling ADME types (transporter/carrier/substrate/enzyme) penalized ×0.5.

Pruning keeps the top **20 candidates × 3 paths each** — a cap that matters later (M9's tail artifact).

**Serialization (`b5_serialize.py`)**: each path becomes `{path_id, triples, nl_evidence, sources}` where `path_id = "p_" + sha1(compact-canonical-JSON of the ordered triples)[:10]` — **the single shared function** (`compute_path_id`, D-B18) that Phase C imports and re-derives; triples run disease-first with composite relation types; `nl_evidence` is templated prose; `sources` is joined back from layer 2 (`canon_edges` `sources_direct`), since Neo4j carries no provenance (M5).

**The contract (v1.0, `docs/retrieval_contract_v1.md`)** is a *frozen interface*, not a discovered output format: `query_disease {text, graph_id, curie, link_score, alternatives[]}` + `candidates[]` pre-sorted by score (`rank == index+1`), each with the scoring components surfaced and its `paths`. Content (weights, K, phrasing) may change freely; any field add/remove/rename/retype requires a version bump. Phase C pins `contract_version == "1.0"`.

**The tools (`b6_tools.py`)**: `link_entity`, `retrieve_candidates` (returns a full contract; default k=20), `score_pair` — deterministic, memoized in-process, and every call appended to `logs/b6_calls.jsonl`. Cached objects are **read-only by convention** (D-B21); consumers deep-copy (M8).

## Technical detail: B7, the retrieval self-measurement

`b7_eval.py` measures retrieval alone, before any LLM — pool recall (true drug anywhere in the pool) and recall@K, over all positives and the reachable subset, plus the coverage ceiling:

| split | coverage ceiling | pool recall (reachable) | recall@20 (reachable) | median hit rank | 0-candidate diseases |
|---|---|---|---|---|---|
| random | 0.657 | 0.231 | 0.048 | 83 | 11 |
| disease_cold | 0.647 | 0.254 | 0.034 | 77 | 3 |
| drug_cold | 0.599 | 0.195 | 0.038 | 85 | 13 |

And the headline cut: **Stratum-A pool recall = 0.0 on all three splits.** The Phase B STATUS calls it the compounding pincer, disease_cold version: 784 positives → 33 graph-independent (circularity, −95.8%) → 4 whose true drug is even in the whitelist (−88%) → 2-hop retriever pools **0**. Every filter is individually justified; stacked, almost nothing novel remains findable. Two readings follow: ranking is strictly second-order (it cannot exceed the pool, and median hit rank ~80 says the composite buries true drugs anyway — a known open item, OB-2), and the only lever that can move Stratum-A off zero is retrieval depth, not any scorer.

## Files to read

1. `docs/retrieval_contract_v1.md` — the frozen semantics table is excellent; read the example with the first callout below in hand.
2. `scripts/b2_link.py` — the three-layer escalation and thresholds (L41–47).
3. `scripts/b3_retrieve.py` — the Cypher (L96–119) — plus `data/retrieval/b3_metapath.json` (the *live* config).
4. `scripts/b4_rank.py` + `data/retrieval/b4_config.json` — defaults vs live weights, null-KGE handling.
5. `scripts/b5_serialize.py` — `compute_path_id` (L38) and the sources join.
6. `data/retrieval/b7_disease_cold_metrics.json` — the measured ceiling.

## Discrepancy callouts

- 🔴 **The contract doc's worked example contradicts the shipped system three ways.** It shows (a) drug-first triples — real contracts are disease-first (D-B19); (b) relation names that **do not exist in this graph** (`AFFECTS`, `GENE_ASSOCIATED_WITH_CONDITION` — the very placeholders erratum E-B3 records as fictitious); and (c) `score = 0.6·kge + 0.3·support + 0.1·spec ("current MVP weights")` — the live weights are **0.2/0.4/0.4**, demoted precisely because the KGE measures at chance. The *semantics table and schema* are authoritative; the example is a fossil of the how-to era. Compounding it: `b4_rank.py`'s in-code defaults are also 0.6/0.3/0.1, so if `b4_config.json` ever went missing, scoring would silently revert to the stale weights.
- 🔴 **Nothing validates contracts against the shipped JSON Schema.** `retrieval_contract_v1.schema.json` exists and `jsonschema` is in the Phase-B lock, but no script calls it: `b5_serialize._assert_shape()` (keys + path_id re-derivation) runs only from B5's own CLI, not inside `b6.retrieve_candidates`, and `c0_preflight` merely checks the schema file's version constant. The contract is enforced by convention and by Phase C's verifier, not by the schema.
- ⚠ **E-B8 / OB-3 (recorded, still open): the silent-fallback hazard is still in the code.** If `b3_metapath.json` is missing or misplaced, `b3_retrieve.py` falls back to built-in placeholder relations and returns **0 candidates with no error** — indistinguishable from "disease has no candidates", and it has already caused two incidents. The STATUS queues removing the fallback (OB-3); it hasn't been removed. Until it is: a healthy retriever logs ~27 metapath types at startup, not 9, and any surprising zero-candidate result should be checked against this first (Phase C's OB-C6 makes the same point about "zero-candidate" abstentions).

---

*Next: [M8 · The agent & un-fakeable citations (C1–C4)](M08-agent-and-citations.md) — the fixed LangGraph plan, the guided-JSON schema that makes fabrication impossible, abstention, and the verifier.*
