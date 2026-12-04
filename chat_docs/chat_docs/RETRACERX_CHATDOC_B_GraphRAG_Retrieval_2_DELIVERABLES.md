# ReTraceRx — Conversation record: Phase B (Graph-RAG retrieval) — Part 2 of 12: deliverables

Continues `RETRACERX_CHATDOC_B_GraphRAG_Retrieval_1_RECORD.md` (§0–§4). The rules this record
follows, the evidence tags and the jargon are set out at the top and in §0 of Part 1. In brief:
**[V]** = visible in the chat transcript · **[I]** = the documenter's own inference or observation ·
**[U]** = not recoverable from the transcript. *App.* references point into Parts 6–12.

This part holds §5, whose heading stands at the foot of Part 1.

---

### 5.1 Scripts and data files

The scripts are **not reprinted** in this record; the repository is their source. All were written
in the assistant's sandbox, where the only check was that they parse; none was run there. All live
in `scripts/` on the box.

| file | role | written | edited | ran on the box in its final form? |
|---|---|---|---|---|
| `b0_env_phaseB.sh` | Adds the linker's packages to `.venv-data` and warms the SapBERT download. | 1 | — | Yes **[V]** (App. C4) — with nothing left to install. |
| `b1_build_link_dict.py` | Builds the dictionary of disease surface forms. | 1 | 21 (rewritten whole) | Yes **[V]** (App. C3, C4). |
| `b2_build_index.py` | Embeds every surface form and stores a FAISS index. | 29 | — | Its output was never pasted **[U]**; the index file shows it ran (§6.2). |
| `b2_link.py` | The linker: `link_entity(text)`. | 29 | — | Yes **[V]** (App. C5, C6). A change proposed at turns 31 and 33 was not made. |
| `b3_discover_types.py` | Lists the store's relationship types and labels; checks APOC and the store marker. | 35 | 59 | Yes **[V]** (App. C18). |
| `b3_compute_hubs.py` | Ranks nodes by degree and writes the hub blacklist. | 35 | — | Yes **[V]** (App. C20). |
| `b3_retrieve.py` | The path search: `retrieve_paths(disease_id)`. | 35 | 63 | Yes **[V]** (App. C24, C40, C42). |
| `neo4j_env.sh` | Session preamble for the database, to be `source`d. | 37 | — | Yes **[V]** (App. C7, C12). |
| `b4_rank.py` | Ranks candidates and prunes paths: `rank_candidates`, `score_pair`. | 77 | 89 | Yes **[V]** (App. C30, C31). |
| `b5_serialize.py` | Turns paths into the contract's path objects and assembles the contract: `build_contract`, `compute_path_id`. | 95 | — | Yes **[V]** (App. C32). |
| `b6_tools.py` | The three tools for Phase C, cached and logged. | 103 | — | Yes **[V]** (App. C36, C38). |
| `b7_eval.py` | Retrieval recall on a holdout split. | 103 | 107 | Yes **[V]** (App. C43, C46, C47). |
| `b7_stratumA.py` | Recall on the graph-independent positives of one split. | 123 | — | Yes **[V]** (App. C45); for the other splits through `sed` copies in `/tmp` (App. C47). |

**What each script does, with its constants** **[V]** (script text):

**`b0_env_phaseB.sh`** — `set -euo pipefail`; the session lines; asserts that torch's version
starts with 2.13; `uv pip install "torch==2.13.0" faiss-cpu rapidfuzz "transformers>=4.40,<5"`;
`uv pip install sentence-transformers || true`; installs the torch pin once more; imports the four
packages and asserts again; `uv pip freeze > requirements-phaseB.lock`; loads the tokenizer and
model `cambridgeltl/SapBERT-from-PubMedBERT-fulltext` inside a try/except.

**`b1_build_link_dict.py`** (final form, turn 21) — reads `data/canon/canon_nodes.parquet`; keeps
`label == "DIS"`; drops ids starting with `OBA`; from each node takes the `name` and, out of the
parsed `properties_json`, every string under the keys in the table; normalises each (Unicode NFKC,
trimmed, lower case, runs of whitespace collapsed); keeps one row per (normalised surface, node).

| name | value | effect |
|---|---|---|
| `DISEASE_LABEL`, `OBA_PREFIX` | `"DIS"`, `"OBA"` | Which nodes enter. |
| `STRICT_ATTR_DROP`, `ATTR_PREFIXES` | `False`; `PATO`, `MP`, `OBI`, `OGMS` | If set, also drops the nine nodes of four small attribute ontologies. Left off. |
| `SURFACE_KEYS` | `exact_synonyms` → source tag `synonym:exact` | Kept. |
| `RECALL_KEYS`, `INCLUDE_RECALL_SURFACES` | `concept_names` → `concept_name`; `snomed_full_names` → `snomed_full_name`; `True` | Kept "for recall". |
| `EXCLUDED_SCOPE_KEYS` | `broad_synonyms`, `narrow_synonyms`, `related_synonyms` | Counted, never emitted. |
| display CURIE | the `id_norm` column if present; else the first `_` of a prefixed id becomes `:`; else the id unchanged | The `curie` column. |

No gate: the script stops only if the input file is missing.

**`b2_build_index.py`** — reads the dictionary in its stored row order; embeds the raw `surface`
strings with SapBERT (first-token vector, length-normalised; batches of 256; at most 32 tokens;
GPU if available); adds them to a `faiss.IndexFlatIP(768)`; writes the index and a copy of the
dictionary as its row-aligned metadata; asserts that both have the same length — after both files
are written **[I]**.

**`b2_link.py`** — `link_entity(text, k, emb_threshold, margin, fuzzy_min, max_alts)` returns
`{text, graph_id, curie, link_score, alternatives}`.

| name | value | effect |
|---|---|---|
| `SCOPE` | name 1.00 · `synonym:exact` 0.98 · `concept_name` 0.95 · `snomed_full_name` 0.95 | Score of an exact match, by where the surface came from. |
| layer 1 (exact) | normalised query equals a normalised surface | Every node carrying that surface becomes a candidate. |
| layer 2 (fuzzy), `FUZZY_MIN`, `FUZZY_CAP` | 90; 0.95 | Only if layer 1 finds nothing: the 10 nearest surfaces by token-sort ratio, kept at 90 or more; score = ratio/100 × scope score, at most 0.95. |
| layer 3 (embedding), `K`, `EMB_THRESHOLD` | 5; 0.85 | Only if layer 2 finds nothing: the 5 nearest vectors; score = cosine. Below 0.85 no node is returned as the link; the candidates go into `alternatives`. |
| `ALT_MARGIN`, `MAX_ALTS` | 0.03; 5 | Other candidates within 0.03 of the best become `alternatives`, at most five. |
| logging | logger `retracerx.b2`, one line per call | Shown with `--debug`. |
| command line | a query; `--selftest` (six fixed strings); `--debug` | — |

The SapBERT model is loaded only when layer 3 is first needed. Candidates are sorted by score
alone; equal scores keep dictionary order (§8.5 #5).

**`b3_discover_types.py`** — connection from `NEO4J_URI`, `NEO4J_USER`, `NEO4J_PASSWORD`,
`NEO4J_DB` (defaults `bolt://localhost:7687`, `neo4j`, `retracerx`, `neo4j`); asks for
`apoc.version()`, the properties of the `_Meta` node, all relationship types and all labels; splits
each type at the first `__`; optionally adds edge counts from `data/a3_type_table.parquet` — a path
that does not exist (§8.1 F6); writes `data/retrieval/b3_rel_types.json` with the keys `apoc`,
`meta_marker`, `n_relationship_types`, `relationship_types`, `bare_relations`, `node_labels`,
`census_counts`. "expect 50" is printed text, not a gate.

**`b3_compute_hubs.py`** — `DEGREE_THRESHOLD = 3000`; `NEVER_BLACKLIST_LABELS = ("DRG", "DIS")`.
Counts every node's edges of any type (`COUNT { (n)--() }`), keeps nodes at or above the threshold
that are neither drug nor disease, and prints per label the maximum, the 99.9th and the 99th
percentile. Writes `data/retrieval/hub_nodes.parquet` (`id`, `label`, `degree`).

**`b3_retrieve.py`** (final form, turn 63) — `retrieve_paths(disease_id)` returns, per drug, its
paths as raw lists (`node_ids`, `node_labels`, `node_names`, `rel_types`, `rel_relations`,
`rel_starts`, `n_hops`).

| name | value | effect |
|---|---|---|
| `WHITELIST` | `data/holdout/candidate_whitelist_reachable.csv` | Paths must end on one of these drugs. |
| `HUBS`, `REL_TYPES` | `data/retrieval/hub_nodes.parquet`, `data/retrieval/b3_rel_types.json` | The blacklist; the list the config is checked against. |
| `CONFIG` | `data/retrieval/b3_metapath.json` (optional) | Overrides the defaults below. |
| `composite_types` (config only) | — | The edge types the walk may use. A name not in the store stops the script. |
| `MECH_RELATIONS` (default, used when the config has no `composite_types`) | `AFFECTS`, `INTERACTS_WITH`, `PARTICIPATES_IN`, `GENE_ASSOCIATED_WITH_CONDITION` | The how-to's names; expanded to every type with that relation. Three do not exist; the fourth gives nine types (§8.1 F5). |
| `MIN_LEVEL`, `MAX_LEVEL`, `LIMIT`, `TIMEOUT_S` | 2, 3, 500, 30 | Path length; number of paths the procedure returns; transaction time-out in seconds. |
| the query | `apoc.path.expandConfig` from the disease node: the type list without direction marks, `labelFilter: '/DRG'`, breadth-first, `uniqueness: 'NODE_PATH'`, the hubs as `blacklistNodes`, `limit`; then only paths whose last node is on the whitelist; then `LIMIT` again | — |
| stop conditions | whitelist or type file missing; a configured type not in the store; no type selected | — |
| command line | a disease id; `--show N` | Prints the number of drugs and paths and sample chains. |

**`neo4j_env.sh`** — exports `NEO4J_CONTAINER`, `NEO4J_URI`, `NEO4J_USER`, `NEO4J_PASSWORD`,
`NEO4J_DB` (same defaults); starts the container if it is not running; waits up to about 120
seconds for a query to succeed; prints the APOC version, the number of relationship types and the
`_Meta` properties, with a warning if APOC is missing or the count is not 50. The warnings do not
stop anything (§8.5 #8).

**`b4_rank.py`** (final form, turn 89) — `rank_candidates(disease_id, split, k, m)`:

| name | value in the script | effect |
|---|---|---|
| `W_KGE`, `W_SUP`, `W_SPEC` | 0.6, 0.3, 0.1 | Weights of the three terms. Overridden by `data/retrieval/b4_config.json` (App. A8: 0.2, 0.4, 0.4). |
| KGE term | `model.score_hrt` on [drug, `DRG-DIS__INDICATION`, disease] with the split's model; min-max normalised over all candidates of the disease; `None` if drug or disease is not in the model's vocabulary | A candidate without a KGE score is scored on the other two terms, re-weighted to sum to 1. |
| `SUP_CAP` | 5 | Support = number of distinct tuples of intermediate nodes among the drug's paths, capped at 5, divided by 5. |
| specificity of an edge type | 1 − (log count − log min) / (log max − log min) over the counts in `census_counts`; 0.5 for every type if there are no counts | Rare type → 1, common type → 0. |
| `TIER2_TYPES`, `TIER2_PENALTY` | `DRG_GEN__TRANSPORTER`, `…CARRIER`, `…SUBSTRATE`, `…ENZYME`; 0.5 | The specificity of these edges is halved. |
| specificity of a path | the **maximum** over its edges (the mean until turn 89) × 2 / number of hops | A candidate's specificity is that of its best path. |
| `TOP_K`, `TOP_M` | 20, 3 | Candidates returned; paths kept per candidate, best specificity first. |
| `DEFAULT_SPLIT` | `disease_cold` | — |
| model files | `artifacts/kge_rotate_<split>/trained_model.pkl`, `artifacts/kge_data/<split>/train_factory`, `…/d1_meta.json` (key `ind_relation`) | If model or factory is missing: a warning, and ranking without the KGE term. A relation missing from the factory stops the script. |
| command line | a disease id; `--split`, `--k`, `--m` | One line per candidate: score, raw KGE score, support, specificity, paths kept, tier. |

**`b5_serialize.py`** — `compute_path_id(triples)`; `build_contract(query, is_id, split, k, m)`.
Triples are written in path order, disease first, with the composite type as the relation; the
evidence sentence uses a fixed phrase per relation (App. A10); the sources of a path are the union
of `sources_direct` over its edges, looked up in `data/canon/canon_edges/<LABEL>.parquet` by the
two ends in either order plus the relation. With `--id` the query is taken as a graph id and the
linker is skipped. `_assert_shape` checks the keys and recomputes every path identifier. Command
line: a query; `--id`, `--split`, `--k`, `--m`, `--out`.

**`b6_tools.py`** — `link_entity(text)`, `retrieve_candidates(disease_id, k=20, split)`,
`score_pair(drug_id, disease_id, split)`, `link_and_retrieve(text, k, split)`. Results are kept in
a dictionary for the life of the process; each call of the first three appends a line to
`logs/b6_calls.jsonl` (time, tool, arguments, a summary).

**`b7_eval.py`** (final form, turn 107) — reads `data/holdout/splits/<split>_holdout_positives.csv`
and the reachable whitelist; ranks every disease once with `b4_rank.rank_candidates(…, k=10**9)`;
for each positive records whether its drug is on the whitelist, whether it is among the candidates,
and at what rank. A disease whose ranking raises any error is recorded with no candidates. Cut-offs
5, 10, 20, 50, 100. Writes `<prefix>_metrics.json` and `<prefix>_perquery.csv`; default prefix
`data/retrieval/b7_<split>`. Options `--split` (default `disease_cold`), `--out-prefix`. Metric
definitions: App. A11.

**`b7_stratumA.py`** — reads `data/retrieval/b7_disease_cold_perquery.csv` (the split is fixed in
the path) and `data/holdout/removed_edge_ids.csv`; calls a positive *circular* if its drug and
disease are the two ends of a removed edge whose label contains `DRG-DIS`; prints, for all
positives, for the non-circular ones and for the non-circular ones with a reachable drug: the
count, pool recall and recall at 10, 20, 50. Writes nothing.

**Files the scripts generate** (under `data/retrieval/` unless a path is given):

| file | contents |
|---|---|
| `requirements-phaseB.lock` (repo root) | `uv pip freeze` at the time B0 ran. |
| `link_dict_disease.parquet` | 83,347 rows: `surface`, `surface_norm`, `graph_id`, `curie`, `label`, `src`. |
| `b1_link_dict_stats.json` | Counts of the run (pasted whole in App. C4). |
| `faiss_disease.index`, `faiss_disease_meta.parquet` | 83,347 vectors of dimension 768; the dictionary again, in index order. |
| `b3_rel_types.json` | The 50 types, the relation-to-types map, the 12 labels, the marker. Its `census_counts` were put in by a one-off command (App. D16), not by the script. |
| `hub_nodes.parquet` | 560 rows. |
| `b7_<split>_metrics.json`, `b7_<split>_perquery.csv` | For the three splits. Per-query columns: `ranker`, `split`, `candidate_mode`, `disease`, `drug`, `reachable`, `in_pool`, `rank`. |
| `logs/b6_calls.jsonl` | The tool-call log. |
| `/tmp/t2d_contract.json` | One contract, for type 2 diabetes (outside the repo). |

**Files written by hand or by one-off command** — decision content, reprinted in Part 6:

| file | origin |
|---|---|
| `docs/retrieval_contract_v1.md` | Turn 15 (App. A4). |
| `docs/retrieval_contract_v1.schema.json` | Cut out of the contract document by the one-off of turn 101 (App. D17). |
| `data/retrieval/b3_metapath.json` | Presented at turn 63 with 31 types (App. A6); created on the box by heredoc at turn 71; then changed three times — by a one-off command, a second heredoc and another one-off command (§5.3). Final state: 27 types, 2 hops, time-out 90 s (App. A9). |
| `data/retrieval/b4_config.json` | Turn 91 (App. A8). |

**What each edit changed:**

| file | turn | change | why |
|---|---|---|---|
| `b1_build_link_dict.py` | 21 | Rewritten. The pattern that took every key containing `syn` or `alias` is replaced by the three lists above; excluded strings are counted; the source tag names the scope; statistics by source replace the name and synonym counters. | The first run harvested all four synonym scopes (App. E1). |
| `b3_discover_types.py` | 59 | `json.dumps(…, default=str)`. | §8.1 F4. |
| `b3_retrieve.py` | 63 | If the config holds `composite_types`, exactly those are used and a name missing from the store stops the script; otherwise the old expansion of `mech_relations` remains as a fallback. | "`mech_relations` alone is too blunt" (App. E11). |
| `b4_rank.py` | 89 | Path specificity: maximum over edges instead of the mean. | App. E16. |
| `b7_eval.py` | 107 | The ranking of each disease is wrapped in try/except; failed ids are printed and written into the metrics (`diseases_retrieval_failed`, `…_ids`). | §8.1 F8. |

Three replacement calls in the chat lack the file path and are repeated with it (turns 63, 89,
107); the two versions are identical, so one edit took effect each time **[I]**.

### 5.2 Documents produced

| document | turn | what it is |
|---|---|---|
| `docs/retrieval_contract_v1.md` | 15 | The contract: annotated example, eleven rules, JSON Schema, versioning policy, change log with the date left open. **Reprinted**, App. A4. |
| `RETRACERX_PHASE_B_STATUS_COMPLETED.md` | 133 | The Phase B status document. A project document; mapped below. |
| `RETRACERX_PHASE_B_FINDINGS_REPORT.md` | 141 | A narrative report. Not a project document; mapped below. |

**`RETRACERX_PHASE_B_STATUS_COMPLETED.md` (turn 133) — contents.** Written in one piece, "in the
same structure and format" as the Phase A status document. The copy in the project (318 lines,
28,494 bytes, created 2026-08-01 05:20 UTC) has the same headings in the same order, the same
numbers of rows, and thirteen passages checked word for word, among them its first and last lines
**[I]** (§12.4). § numbers in the first column are that document's own.

| part | content |
|---|---|
| Header | "**Living document.**" Where it and the how-to disagree, "**this document wins**"; on a frozen Phase A fact "**the Phase A record wins**"; Phase D facts "are consumed from `RETRACERX_PHASE_D_STATUS.md`". Last updated "end of B7"; stages complete B0–B7; next: Phase C, with "Two `[U]` carried". |
| §1 Status board | Eight rows B0–B7 with deliverable and gate; the how-to's definition of done, six items, "all ✅"; a headline caveat on the zero for Stratum A. |
| §2 Environment state | Python additions; "Neo4j (B3) — materially changed from A0"; the session preamble. |
| §3 Frozen decisions register | **D-B1 … D-B23** — listed in §7.1 of this record. |
| §4 Measured facts register | B1 dictionary; B2 linker with the probe results; B3 retrieval; B4 ranking; "B7 retrieval recall — **the result**"; "B7 Stratum-A … — **the headline**"; "The compounding pincer". The figures are those of §6 of this record. |
| §5 Artifact inventory | The 13 scripts; the data files; the documents; what is consumed from Phases A and D; the contract's shape in one line. |
| §6 Errata register | **E-B1 … E-B10** — §8.6 of this record. E-B8 is the only one left "OPEN". |
| §7 Open items | **OB-1 … OB-8** — §9 of this record. |
| §8 Failure log | **B3-1, B3-2, B3-3, B3-4, B4-1** — §8.1 of this record. |
| (no §9) | The Phase A document's run-order section has no counterpart; the numbering goes from 8 to 10. |
| §10 Changelog | One row, dated 2026-07-31, for B0–B7. |
| §C Corrections and interpretation call-outs | **C-1 … C-6**: the central result; lead with Stratum A; ranking is second-order; two hops are "data-justified"; "A0's container is superseded"; the contract and the shared path-identifier function. |

**`RETRACERX_PHASE_B_FINDINGS_REPORT.md` (turn 141) — contents.** "A findings report is a different
document from the status record — narrative and analytical".

| part | content |
|---|---|
| Executive summary | "**Retrieval functions but does not generalise to novel prediction.**" Pool recall over the reachable set about 0.20–0.25; on Stratum A "**recall is 0.0 on all three splits, at every rank.**" |
| 1 Objective and scope | Depth "fixed at **two hops** for this iteration"; the deeper-path improvement deferred. |
| 2 What was built | Entity linker; metapath retriever; ranker; evidence serializer; tools and evaluation. |
| 3 Evaluation design | Coverage, pool recall, recall@K; the cut by circularity; three splits. |
| 4 Results | 4.1 Linker · 4.2 Retrieval recall (the table of §6.9) · 4.3 Stratum A (the table of §6.10, with the KGE baseline's 0.053 / 0.0 / 0.042) · 4.4 The compounding pincer · 4.5 Qualitative evidence. |
| 5 Findings and interpretation | 5.1 the zero is "structural, not a bug" · 5.2 aggregate recall inflated by circularity · 5.3 the embedding signal uninformative on cold splits · 5.4 retrieval depth the binding constraint · 5.5 why depth cannot be added cheaply · 5.6 non-therapeutic entries among the candidates. |
| 6 Limitations | Small strata; two hops; the whitelist's ceiling; the KGE term; diseases without any path. |
| 7 Conclusions and recommendations | Degree-weighted path counts by sparse matrix products; thresholding disease–gene edges by confidence; embedding-first candidate generation; what Phases C and D can and cannot add. |
| Appendix | Ten key parameters in a table. No commands. |

Observations on both documents are in §8.5 (#32, #33).

### 5.3 Superseded within the chat — not reproduced

| superseded | replaced by |
|---|---|
| `b1_build_link_dict.py` as first written (turn 1): every key matching `syn` or `alias` | the rewrite of turn 21 |
| The dictionary of the first run: 86,651 rows, 2,879 ambiguous surfaces | the second run: 83,347 rows, 2,494 |
| `b3_discover_types.py` without `default=str` | turn 59 |
| `b3_retrieve.py` that expands relation names only | turn 63 |
| `b4_rank.py` with the mean over a path's edges | turn 89 |
| `b7_eval.py` that stops on the first failed disease | turn 107 |
| The provisional list of 18 relation names (turn 61) | the 31 composite types of turn 63 |
| `b3_metapath.json` on the box: (a) 31 types, 3 hops, 30 s (turn 71) → (b) the same with 2 hops, 90 s (one-off, turn 111) → (c) 27 types, 3 hops, 90 s (heredoc, turn 113) | (d) 27 types, **2 hops**, 90 s (one-off, turn 115) — the state in which all three evaluations ran |
| Ranking weights 0.6 / 0.3 / 0.1 (script defaults) | 0.2 / 0.4 / 0.4 (`b4_config.json`, turn 91) |
| `b3_rel_types.json` without edge counts | the same file with `census_counts` filled in by one-off (turn 87) |
| The first container (image `neo4j:5-community`, renamed `retracerx-neo4j-broken`) and the second (image `retracerx-neo4j:prefix`) | a third, from `neo4j:5-community`, with `neo4j/plugins` bound from the host (§8.2) |
| APOC Core 5.26.2 | APOC 5.26.28 |
| The evaluation of turn 110 (three hops; 30 of 134 diseases failed) | the run of turn 120 (two hops; none failed) |
