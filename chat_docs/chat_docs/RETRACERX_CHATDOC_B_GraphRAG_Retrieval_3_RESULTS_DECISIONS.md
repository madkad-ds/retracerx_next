# ReTraceRx — Conversation record: Phase B (Graph-RAG retrieval) — Part 3 of 12: measured results, decisions

Continues Parts 1 and 2 (§0–§5). The rules this record follows, the evidence tags and the jargon
are set out at the top and in §0 of Part 1. In brief: **[V]** = visible in the chat transcript ·
**[I]** = the documenter's own inference or observation · **[U]** = not recoverable from the
transcript. *App.* references point into Parts 6–12.

This part is the chat as it stood. Information from later project documents appears only where it
is headed "later status".

---

## 6. Measured results

**[V]** from the user's pasted output (*box*) unless marked.

### 6.1 The disease dictionary (B1) — App. C2–C4

| item | first run (turn 18) | final (turns 22, 24) |
|---|---|---|
| `DIS` nodes → after the OBA drop | 36,345 → 25,348 (10,997 removed) | the same |
| Surface rows | 86,651 | **83,347** |
| by source | name 25,344 · synonym 88,867 (before de-duplication) | name 25,344 · `synonym:exact` 57,485 · `concept_name` 481 · `snomed_full_name` 37 |
| Strings under the three excluded scopes | — | 24,934 |
| Distinct nodes with a surface | 25,344 | 25,344 |
| Surfaces that belong to more than one node | 2,879 | **2,494** |
| Kept nodes by id prefix | EFO 11,960 · MONDO 11,724 · Orphanet 1,637 · OTAR 9 · DOID 6 · OBI 4 · NCIT 3 · PATO 2 · MP 2 · OGMS 1 | the same |

Final run only: 0 parse errors; `norm_column_used: id_norm`; "type 2 diabetes" is one row, node
`MONDO_0005148`, source `synonym:exact`. The keys found inside `properties_json` (first 500 rows):
`ancestors`, `broad_synonyms`, `children`, `code`, `concept_ids`, `concept_names`,
`cui_semantic_type`, `descendants`, `description`, `exact_synonyms`, `is_leaf`, `name`,
`narrow_synonyms`, `obsolete_terms`, `obsolete_xrefs`, `parents`, `related_synonyms`,
`snomed_concept_ids`, `snomed_full_names`, `sources`, `therapeutic_areas`, `umls_cui`, `xrefs`.

Re-computed **[I]**: the prefix counts add up to 25,348; the four sources add up to 83,347;
25,348 − 25,344 = 4 kept nodes have no surface at all; 2,879 − 2,494 = 385 (13.4%).

### 6.2 Environment and linker (B0, B2) — App. C1, C4–C6, C23

| item | value |
|---|---|
| torch before and after B0 | 2.13.0+cu130, CUDA available |
| Packages | faiss 1.14.3 · rapidfuzz 3.14.5 · transformers 4.57.6; `uv` reports only "Checked" (nothing installed by the script's run) |
| Index file | `faiss_disease.index`, 256,042,029 bytes, written 07:45; metadata 2,401,629 bytes (the size of the dictionary file) |

256,042,029 bytes = 83,347 × 768 × 4 + 45 **[I]**: the file holds 83,347 vectors of dimension 768.

The eight strings tried:

| query | layer | link | score | alternatives |
|---|---|---|---|---|
| type 2 diabetes | exact | `MONDO_0005148` | 0.98 | none |
| T2DM | exact | `MONDO_0005148` | 0.98 | none |
| asthma | exact | `MONDO_0004979` | 1.0 | none |
| chronic kidney disease | exact | `MONDO_0005300` | 1.0 | `EFO_0003884` at 1.0 |
| sugar diabetes | embedding | none | 0.8403 | 4: diabetes mellitus (`MONDO_0005015`, `EFO_0000400`, both 0.8403), type 1 (0.8106), type 2 (0.8077) |
| diabetis | embedding | none | 0.671 | 4, led by type 2 diabetes mellitus |
| hydradendritis supparativa | embedding | none | 0.7992 | 3, led by hidradenitis suppurativa (`EFO_1000710`) |
| nonsense zzzq disease | embedding | none | 0.6966 | 4, led by Wieacker-Wolff syndrome |

Four went through the exact layer, four through the embedding layer, none through the fuzzy
layer **[I]**.

### 6.3 The store and its vocabulary (B3) — App. C7, C18, C19, C29

| item | value |
|---|---|
| Server / APOC at the end | 5.26.28 / "APOC 5.26.28" |
| `_Meta` marker | `graph_variant` filtered · `expected_nodes` 190531 · `expected_edges` 21733867 · `expected_types` 50 · `removed_edge_count` 79949 · `dataset_version` '2.0' · `imported_at` 2026-07-26 05:24:27 UTC · `edges_csv_sha256` e6ef2071…03daa |
| Relationship types | 50 |
| Labels | `ANA`, `BPO`, `CCO`, `DIS`, `DRG`, `EXP`, `GEN`, `MFN`, `Node`, `PHE`, `PWY`, `_Meta` |
| Relation names | 33; four span several types: `INTERACTS_WITH` 9 · `PARENT` 6 · `ASSOCIATED_WITH` 3 · `IS_A` 3 |
| Types touching `DIS` | `DIS_DIS__PARENT`, `DIS_GEN__ASSOCIATED_WITH`, `DIS_PHE__PHENOTYPE_PRESENT`, `EXP_DIS__LINKED_TO` |
| `DRG_GEN__*` types | 23 |

The 50 types are listed in App. C19; the two pastes agree with each other (checked by script
**[I]**). Edge counts of the 31 types first chosen (from the A3 type table, 57 rows):

| type | edges | type | edges |
|---|---|---|---|
| `DIS_GEN__ASSOCIATED_WITH` | 9,734,774 | `DRG_GEN__TARGET` | 9,465 |
| `PHE_GEN__ASSOCIATED_WITH` | 793,279 | `DRG_GEN__ENZYME` | 4,857 |
| `GEN_GEN__INTERACTS_WITH` | 327,924 | `DRG_GEN__TRANSPORTER` | 2,764 |
| `BPO_GEN__INTERACTS_WITH` | 158,410 | `DRG_GEN__INHIBITOR` | 845 |
| `DIS_PHE__PHENOTYPE_PRESENT` | 157,144 | `DRG_GEN__CARRIER` | 711 |
| `CCO_GEN__INTERACTS_WITH` | 105,309 | `DRG_GEN__AGONIST` | 499 |
| `MFN_GEN__INTERACTS_WITH` | 90,933 | `DRG_GEN__BLOCKER` | 241 |
| `PWY_GEN__INTERACTS_WITH` | 46,977 | the other 16 `DRG_GEN` types | 564 down to 2 (App. C29) |

Re-computed **[I]**: the 31 types hold 11,435,444 edges; the 23 drug–gene types together 20,694, of
which `TARGET` is 45.7% and the four ADME types 8,335; `DIS_GEN__ASSOCIATED_WITH` alone is 44.8% of
the store's 21,733,867 edges.

### 6.4 Hubs (B3) — App. C20

Degree over all edge types, drug and disease nodes left out:

| label | maximum | 99.9th percentile | 99th percentile | blacklisted at ≥ 3,000 |
|---|---|---|---|---|
| `ANA` | 55,841 | 53,729 | 20,276 | 280 |
| `PHE` | 18,246 | 6,925 | 1,133 | 78 |
| `MFN` | 13,191 | 1,215 | 137 | 2 |
| `CCO` | 8,367 | 5,527 | 408 | 6 |
| `GEN` | 7,875 | 3,672 | 2,243 | 194 |
| `BPO` | 2,070 | 541 | 98 | 0 |
| `EXP` | 785 | 785 | 159 | 0 |
| `PWY` | 479 | 366 | 128 | 0 |

560 nodes in all. The ten largest are anatomy nodes (`UBERON_…`).

Density of gene associations (turn 122, App. C44): of 36,345 `DIS` nodes, 3,027 have more than 500
`DIS_GEN__ASSOCIATED_WITH` edges and 1,901 more than 1,000 — 8.3% and 5.2% **[I]**.

### 6.5 Retrieval for single diseases (B3) — App. C21, C24, C40–C42

| turn | disease | config on the box | result |
|---|---|---|---|
| 66 | `MONDO_0005148` type 2 diabetes mellitus | none (fallback: 9 types) | 0 drugs |
| 72 | the same | 31 types, 3 hops, 30 s | **233 drugs, 296 paths**; every sample path has 2 hops |
| 112 | `EFO_0007204` chickenpox | 31 types, 2 hops, 90 s | 83 drugs, 86 paths |
| 114 | `MONDO_0001024` pneumonic plague | 27 types, 3 hops, 90 s | time-out after 1 min 34 s |
| 116 | the same | 27 types, 2 hops, 90 s | 20 drugs, 20 paths, in 0.66 s |

Each header line reads "hubs blacklisted: 560 | whitelist: 1565". Drug ids carry no underscore
(`CHEMBL2103830`), gene ids are Ensembl accessions (`ENSG00000137764`).

### 6.6 Ranking for type 2 diabetes (B4) — App. C26, C30, C31

Split `disease_cold`; "190284 entities, relation=DRG-DIS__INDICATION"; 20 of 20 candidates have a
KGE score in every run.

| run | specificity | weights | first five |
|---|---|---|---|
| turn 80 | no counts: 0.500 or 0.375 | 0.6 / 0.3 / 0.1 | GLUTAMIC ACID 0.7586 · ESTRADIOL ACETATE 0.6975 · DEXTROTHYROXINE 0.6812 · FOSTAMATINIB 0.6763 · PROLINE 0.6734 |
| turn 90 "Before" | counts, mean over edges: 0.123–0.344 | 0.6 / 0.3 / 0.1 | GLUTAMIC ACID 0.7312 · ESTRADIOL ACETATE · DEXTROTHYROXINE · FOSTAMATINIB · PROLINE |
| turn 90 "After" | counts, maximum over edges: 0.247–0.689 | 0.6 / 0.3 / 0.1 | GLUTAMIC ACID 0.7537 · ESTRADIOL ACETATE · FOSTAMATINIB · DEXTROTHYROXINE · PROLINE |
| turn 92 | the same | **0.2 / 0.4 / 0.4** | GLUTAMIC ACID 0.7164 · FOSTAMATINIB 0.6889 · VALPROIC ACID 0.6027 · PROPOXYCAINE 0.5891 · TETRACAINE 0.5771 |

Raw KGE scores of the candidates shown lie between −20.268 and −18.517. Candidates whose best path
runs through an ADME edge ("tier2") among the 20: 9, 9, 8, then 1 (METHOTREXATE).

Checked by script **[I]**: all 80 printed scores are reproduced, to within 0.0002, by
weight × normalised KGE + weight × min(support, 5)/5 + weight × specificity, with the highest raw
score of the pool at −18.517 and the lowest at about −20.97. The specificity values name the
relation on the drug side: 0.450 `TARGET`, 0.607 `INHIBITOR`, 0.642 `AGONIST`, 0.689 `BLOCKER`;
0.265 and 0.247 are `TRANSPORTER` and `ENZYME` after halving.

### 6.7 The contract for type 2 diabetes (B5) — App. C32, C33, C35

Both runs (from the text "type 2 diabetes", link score 0.98; and from the id, link score 1.0) give
the same 20 candidates and the same path identifiers. Each first path lists the sources
`DRUG_BANK` and `OPEN_TARGETS`. One path object in full: identifier `p_3905c8dc9d`, triples
[`MONDO_0005148`, `DIS_GEN__ASSOCIATED_WITH`, `ENSG00000137764`] and [`ENSG00000137764`,
`DRG_GEN__TARGET`, `CHEMBL2103830`], sentence "type 2 diabetes mellitus is associated with
mitogen-activated protein kinase kinase 5; mitogen-activated protein kinase kinase 5 is a target of
FOSTAMATINIB." The written contract "validates against v1.0 schema".

Re-computed **[I]**: the recipe of App. A10 applied to those two triples gives `p_3905c8dc9d`; applied
to the sandbox example of turn 95 it gives `p_70a5e04253`, the value the reply quotes.

### 6.8 The tools (B6) — App. C36, C38

`link_entity` → `MONDO_0005148`, `MONDO:0005148`, 0.98; `retrieve_candidates` with k = 5 → 5
candidates, first GLUTAMIC ACID at 0.716389; `score_pair` for that drug → −19.299406051635742;
"calls logged to logs/b6_calls.jsonl". Two calls with the same arguments return the same object.

### 6.9 Retrieval recall on the holdout (B7) — App. C39, C43, C46, C47

Final configuration: 27 types, **2 hops**, limit 500, time-out 90 s, 560 hubs, weights
0.2 / 0.4 / 0.4, each split with its own KGE model.

| | disease_cold | random | drug_cold |
|---|---|---|---|
| Positives / diseases | 784 / 134 | 732 / 295 | 916 / 353 |
| Entities in the KGE model | 190,284 | 190,490 | 190,486 |
| True drug in the reachable whitelist | 507 (64.7%) | 481 (65.7%) | 549 (59.9%) |
| Pool recall, all / reachable | 0.165 / **0.2544** | 0.152 / **0.2308** | 0.117 / **0.1949** |
| recall@5, all / reachable | 0.0115 / 0.0178 | 0.0164 / 0.0249 | 0.0098 / 0.0164 |
| recall@10 | 0.0128 / 0.0197 | 0.0219 / 0.0333 | 0.0142 / 0.0237 |
| recall@20 | 0.0217 / 0.0335 | 0.0314 / 0.0478 | 0.0229 / 0.0383 |
| recall@50 | 0.051 / 0.0789 | 0.0478 / 0.0728 | 0.0415 / 0.0692 |
| recall@100 | 0.1033 / 0.1598 | 0.0833 / 0.1268 | 0.0688 / 0.1148 |
| Median rank of a found drug | 77 | 83 | 85 |
| Diseases with no candidate | 3 | 11 | 13 |
| Diseases whose retrieval failed | none shown | none shown | none shown |

The counts behind the rates **[I]** (each printed rate is reproduced exactly):

| | disease_cold | random | drug_cold |
|---|---|---|---|
| Found at any rank | 129 | 111 | 107 |
| in the first 5 / 10 / 20 / 50 / 100 | 9 / 10 / 17 / 40 / 81 | 12 / 16 / 23 / 35 / 61 | 9 / 13 / 21 / 38 / 63 |
| Reachable but not found | 378 | 370 | 442 |
| Not on the reachable whitelist | 277 | 251 | 367 |

The earlier run for `disease_cold` (turn 110; 31 types, **3 hops**, 30 s): 30 of 134 diseases failed
with a time-out and 3 more returned nothing; pool recall 0.153 / 0.2367; recall@20 0.0166 / 0.0256;
median rank 86.5 — that is 120 found, 13 in the first 20 **[I]**. The failed ids: 2 `DOID`, 20
`EFO`, 8 `MONDO` (App. C39).

### 6.10 The graph-independent positives (B7) — App. C45, C47

| | disease_cold | random | drug_cold |
|---|---|---|---|
| Positives | 784 | 732 | 916 |
| Not joined by a removed `DRG-DIS` edge ("Stratum A") | **33** | **38** | **26** |
| … of these with a reachable drug | 4 | 5 | 4 |
| … of these found at any rank | 0 | 0 | 0 |

97 pairs in all, 13 with a returnable drug, none retrieved. The complements — 751, 694 and 890 —
are the circular positives **[I]**.

### 6.11 Files seen on the box for the first time **[I]**

| file | what the chat shows |
|---|---|
| The `_Meta` node of the filtered store | All its properties (App. C7) — first sight of what the filtered import wrote. |
| `data/manifest/a3_type_table.parquet` | Columns and types (App. C28); 57 rows; 31 of its counts (App. C29). |
| `data/gold/repodb_resolved.parquet` | Its twelve columns (App. C44) — those the A5 record lists from the script text. |
| `data/holdout/removed_edge_ids.csv` | Its five columns (App. C45). |
| `data/holdout/splits/*_holdout_positives.csv` | Row counts and key columns, through `b7_eval.py`. |
| `artifacts/kge_data/disease_cold/train_factory/` | `base.pth`, `entity_to_id.tsv.gz`, `numeric_triples.tsv.gz`, `relation_to_id.tsv.gz` (App. C25). |
| The container | Mounts (App. C11); creation "4 days ago" on 2026-07-31; a start-up log that shows GDS loading (App. C9). |

---

## 7. Decisions

"Later status" is taken from the project docs `RETRACERX_PHASE_C_STATUS_COMPLETED.md` ("Phase C
doc") and `RETRACERX_PHASE_D_STATUS_COMPLETED.md` ("Phase D doc"), not from this chat. D-B1 … D-B23
are the numbers the chat gave these decisions when it wrote the status document at turn 133; no
number was used before that turn. The wording in the second column is this record's.

### 7.1 Frozen decisions

| ID | decision | rationale (the chat's) | alternatives rejected | decided by | later status |
|---|---|---|---|---|---|
| D-B1 | **The retrieval contract, version 1.0, is an interface frozen before B2–B5 are written.** Over the how-to's shape it adds a version, `link_score` and `alternatives`, a composite `score` with `rank`, a `kge_score` that may be null, the split into graph id and display CURIE, and `sources` always as a list. | "Phase C is built against it"; "statically defined interface, iteratively tuned contents." | The how-to's shape (App. A1); a typed shape for both directions (App. A2), kept as "a **known future v2.0**". | Assistant proposed (turn 11); **user** accepted (turn 12): "Use this as the retrieval contract shape going forward." | Pinned by Phase C ("retrieval contract **v1.0**"). |
| D-B2 | **A disease that exists as two nodes is returned with the second as an alternative; nothing is merged.** | "forcing a merge risks linking to a node with worse graph connectivity than its twin". | Option 2: prefer one ontology at link time. | **User**, turn 24: "Let us go with option 1." | Phase C doc does not mention alternatives. |
| D-B3 | **The link key is the node's `id` as stored; the CURIE is for display only.** Both are carried everywhere. | "Neo4j keys on `id` (D4)"; one `id_curie` field "makes the B3 Cypher silently match nothing." | The how-to's single `id_curie`. | Assistant, turn 1. | — |
| D-B4 | **Surfaces = name + exact synonyms + `concept_names` + `snomed_full_names`; broad, narrow and related synonyms are dropped.** | "For entity linking that hurts precision"; "Standard biomedical-linking practice is name + exact only." | All four scopes (the first run); name + exact only. | Assistant proposed (turn 19); **user**: "yes" (turn 20). | — |
| D-B5 | **OBA nodes are left out of the dictionary.** | Parity with A6's disease crosswalk (25,348). | Dropping the four small attribute ontologies as well (a switch, left off). | Assistant, turn 1. | — |
| D-B6 | **Three layers: exact, then fuzzy, then embedding;** the score reflects where the surface came from (1.00 / 0.98 / 0.95), fuzzy at most 0.95, embedding = cosine. | "cheap exact match first, learned embeddings only when needed". | — | Assistant, turn 29. | — |
| D-B7 | **An embedding match below 0.85 gives no link; the candidates go into `alternatives`.** | "a confident wrong link poisons everything after it". | A middle tier between 0.70 and 0.85 (floated at turn 33, left for B7). | Assistant, turn 29. | Thresholds never tuned (§9 #9). |
| D-B8 | **`link_entity` returns the contract's whole `query_disease` block,** not the how-to's pair of CURIE and score. | "it feeds `query_disease` directly and carries the disambiguation set". | The how-to's signature. | Assistant, turn 29. | Phase C uses `b6_tools.link_entity`. |
| D-B9 | **The metapath is built from the types found in the store, never from the how-to's names; an empty metapath stops the script.** | "a silent empty retrieval looks identical to \"this disease has no candidates\"". | Running with the how-to's names. | Assistant, turn 35. | See §8.5 #13: the guard did not stop the run of turn 66. |
| D-B10 | **The metapath is an explicit list of composite types.** | Relation names such as `ASSOCIATED_WITH` cover type pairs that are not wanted (`DRG_PHE__ASSOCIATED_WITH`). | A list of relation names (kept as a fallback). | Assistant, turn 63. | — |
| D-B11 | **Two hops for the MVP; three hops deferred.** | Three hops timed out for 30 of 134 diseases and still with four bridge types removed; "This is a principled MVP choice, not a retreat." | Option 2 (27 types, three hops) — tried, failed; option 3 (all 31 at three hops); a per-disease fallback. | Assistant ("for this B7 pass", turn 115); the user set the value and ran (turns 116–120). | Phase C doc: recovery "is retrieval-bound; the lever is 3-hop"; deferred to the next iteration. |
| D-B12 | **Edges are walked in both directions; paths must end on the reachable whitelist (1,565).** | "13 undirected labels are stored single-orientation (D16)"; the 135 unreachable drugs "can never yield a path". | Directed traversal; the full whitelist of 1,700. | Assistant, turn 35. | Phase C doc: whitelist = 1,565. |
| D-B13 | **Hubs: degree ≥ 3,000, never a drug or a disease.** | "you must never remove a candidate answer or the query itself". | A threshold per label (turn 65: "a refinement"); a lower value near 2,200 (turn 65), withdrawn at turn 73. | Assistant, turn 35; kept at turn 73 ("**3,000 looks fine after all.**"). | — |
| D-B14 | **`score_pair` is Phase D's trained model for the split in question; it is never retrained; no score if a node is outside its vocabulary.** | Phase D's D-D10, D-D8, D-D6. | — | Phase D; taken over at turn 77. | Phase C doc: "`kge_score` inherited from the B4-ranked contract (no live re-score)". |
| D-B15 | **Score = weighted sum of normalised KGE score, support and specificity; weights 0.2 / 0.4 / 0.4 for `disease_cold`; "Provisional".** | "Phase D having *proven* KGE is at chance here"; raw scores are unbounded, so they are min-max normalised within the pool. | 0.6 / 0.3 / 0.1 (the first weights; "current MVP weights" in the contract document); 0.3 / 0.4 / 0.3 (an example at turn 81). | **Assistant**, turn 91 ("I picked 0.2/0.4/0.4"). The user placed the file (turn 92); no word of acceptance. | Phase C doc, open item OB-C3: the file "holds the disease_cold set (0.2/0.4/0.4)"; "`random` may warrant restoring KGE weight (not at chance there)." |
| D-B16 | **Specificity of a path = that of its rarest edge type (inverse frequency from the A3 type table), halved for the four ADME types, times 2 / hops.** | The disease–gene edge is on every path and "can't dilute the drug-side signal" under the maximum. | The mean over edges (first form). | **Assistant**, turn 89, in the same reply that raised the question. The ADME tier: assistant proposed (turn 73), **user**: "Yes, drop ADME edges to second tier" (turn 74). | — |
| D-B17 | **Support = number of distinct sets of intermediate nodes, capped at 5.** | "\"10 paths through 3 genes\" counts as 3, not 10". | The raw path count. | Assistant, turn 77. | — |
| D-B18 | **One function, `compute_path_id`, makes the path identifier; Phase C imports it.** | "If the two derivations ever diverge, every path looks fabricated to the verifier." | Two copies of the recipe. | Assistant, turn 95. | Phase C doc: "shared `compute_path_id` (imported, never reimplemented; D-B18)". |
| D-B19 | **Triples are written in path order, disease first, with the composite type; a verifier must match edges in either direction.** | Composite types are "verifier-grade"; undirected labels are stored one way. | The relation name alone in the triple. | Assistant, turn 95. | Phase C doc: "UNDIRECTED (D-B19)", plus a sampled re-check against Neo4j. |
| D-B20 | **Sources are joined from `canon_edges/<LABEL>.parquet`.** | "Neo4j carries no provenance, D15". | — | Assistant, turns 35, 95. | — |
| D-B21 | **The tools are deterministic, cached for the life of the process, and logged; what they return is read-only.** | "the agent's reliability and your eval harness both depend on it". | A cache on disk (turn 109: not "until the tuning loop actually annoys you"). | Assistant, turns 103, 109. | Phase C consumes `b6_tools.{link_entity, retrieve_candidates}`. |
| D-B22 | **Metrics: pool recall and recall@K, over all positives and over the reachable ones; the graph-independent cut is the headline.** | "the gap tells you whether misses are retrieval failures or ranking failures". | A single aggregate. | Assistant, turn 103; the stratum cut at turn 123. | Phase D doc measures recovery on its own cut: `plus_true`, Stratum A n = 38 / 31 / 24 (§12.3 R8). |
| D-B23 | **APOC sits in a plugins folder bound from the host, on a container made from the stock image.** | "plugins should have been a volume all along". | Copying the jar into the container; `NEO4J_PLUGINS`; a commons-lang3 jar added by hand. | Assistant, turns 47–55; the user ran the commands. | — |

### 7.2 Design choices recorded in the scripts or the replies

| choice | rationale | turn |
|---|---|---|
| Merge the A and D branches to `main`, then branch `phase-b` | "B consumes A's artifacts, not D's in-progress work". | 3 |
| B0 pins torch inside every install; a separate lock file for Phase B | "a naive `uv pip install torch` … can pull a different or CPU-only wheel". Reversed at turn 17 for the user's hand-run. | 1, 17 |
| `faiss-cpu`, not a GPU build | "you'll index ~25k disease vectors". | 1 |
| A drug dictionary is optional and was not built | "candidate drugs come from the whitelist by ID, not by linking free text". | 1 |
| The embedding index is built once and stored; the raw surface is embedded, not the normalised one | The how-to's own "persist the index"; "SapBERT handles casing". | 29 |
| Retrieve for the primary link only, not for the alternatives | "running B3 across every alternative multiplies graph traversal for little MVP gain". "a B3/B4 policy call". | 29 |
| The two linker thresholds are left as set | "Tune `FUZZY_MIN` and `EMB_THRESHOLD` once, on B7 recall, rather than against anecdotes now." | 31, 33 |
| Excluded from the metapath: ontology hierarchy (`PARENT`, `IS_A`), drug–drug, adverse reactions, `DRG_PHE__ASSOCIATED_WITH`, everything on `EXP` | "a path could hop disease→parent-disease→gene→drug and \"explain\" a candidate via taxonomy, not biology." The two `ANA_GEN` expression types are left out without a word. | 63 |
| The phenotype route (`DIS_PHE`, `PHE_GEN`) is kept | "phenotype-mediated links are legitimate mechanism". | 63 |
| A transaction time-out and a `limit` of 500 | "an uncapped 3-hop expansion on a 21M-edge graph will hang." | 35 |
| ADME edges are kept and penalised, not removed | "so the evidence still surfaces when a drug has no Tier-1 path". | 75, 77 |
| A candidate without a KGE score is ranked on the other two terms | The contract's "never coerce to 0". | 77 |
| The contract carries the raw KGE score; the normalised one stays inside | "only their relative order matters." | 77 |
| GLUTAMIC ACID stays first | "sup=6 means six independent diabetes-associated targets"; flagging metabolites "is a job for the whitelist or the agent's judgment". | 93 |
| The evidence sentence is passive on the drug edge | "the triple is stored gene→drug but the semantic is drug-targets-gene." | 95 |
| A failed disease counts as a disease without candidates | "a *retrieval outcome* … not a reason to abort the whole eval." | 107 |
| The graph-independent cut uses the removed-edge list | "`repodb_resolved` doesn't carry a direct \"was this an indication edge\" flag". | 123 |
| The status document follows the Phase A one; the report is a separate, narrative document | The user's requests at turns 132 and 140. | 133, 141 |

### 7.3 Hand-offs and contracts created for later steps

| ID | for | content | status at end of chat | later status |
|---|---|---|---|---|
| C1 | Phase C | Build against contract 1.0; import `compute_path_id`; check cited paths in three ways (the identifier was in the contract handed over; it recomputes from the triples; the triples exist in the graph in either direction). | Stated (turns 95, 139). | Phase C doc: done so; "citation_failure = 0". |
| C2 | Phase C | The tools return cached objects: "treat contracts as **read-only**", copy before changing. | Stated (turn 109); "A one-line caveat in the Phase C tool docstring covers it." | Not mentioned in the Phase C doc. |
| C3 | Phase C | "The agent cannot discover": its candidates are the contract's; its measurable gain is re-ranking and filtering within the pool. | Stated (turn 139). | Phase C doc: no re-ranking "recovers novel drugs, because **2-hop retrieval does not contain them**". |
| C4 | Phase C | "**close OB-3 (the `mech_relations` fallback) before C leans on the retriever**". | Open. | Still open after Phase C (its item OB-C6). |
| C5 | Phase C | Keep property predictions (TxGemma) apart from graph evidence; temperature 0; log every generation. | Stated (turn 139). | Phase C doc: reasoner Qwen, greedy and seeded; TxGemma parked. |
| C6 | Phase D | Graph retrieval as one more ranker on the same splits, the same candidate set and the same stratum cut, with intervals; "Resist reporting the aggregate 0.25". | Stated (turn 139). | Phase D doc: a `graph_rag` ranker was added through Phase C's `c5_run.py`; all systems "indistinguishable at chance on Stratum-A". |
| C7 | Phase D | The per-query files of B7 "in your D-D17 schema". | Written for three splits. | The Phase D doc's schema has a `stratum` column; B7's files have `reachable` and `in_pool` instead (§12.3 R9). |
| C8 | next iteration | Three-hop retrieval by another method; in order: threshold disease–gene edges by confidence, degree-weighted path counts by matrix products, embedding-first candidates. | The **user** at turn 138: "improvement using DWPC is next iter". | Phase C and D docs: "3-hop" is the lever, next iteration. Neither names DWPC. |
| C9 | status document | Items the replies asked to be recorded: the fix of the APOC failure and the plugins bind (57); the frozen B3 state (73); the B4 decisions (93); the B5 decisions (97); the conclusions (131). | Written at turn 133. | — |
| C10 | write-up | Lead with the graph-independent cut; state the whitelist's ceiling; say that the whitelist holds metabolites and hormones. | Stated (turns 81, 91, 131). | Carried in the status document (OB-8, C-1, C-2). |
