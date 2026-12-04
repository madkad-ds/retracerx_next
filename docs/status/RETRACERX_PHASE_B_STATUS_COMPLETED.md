# ReTraceRx — Phase B Status & Completion Record

**Living document.** Updated at the end of every sub-stage. Read alongside
`ReTraceRx_PhaseB_GraphRAG_Retrieval_HowTo.md` — the how-to says *how*, this says *what is true
now*. Where they disagree, **this document wins** and the how-to is out of date. Where *this*
document and `RETRACERX_PHASE_A_STATUS_COMPLETED.md` disagree on any frozen Phase A fact, **the
Phase A record wins** (it is the upstream source of truth; Phase B only consumes its artifacts).
Phase D facts (KGE model, splits) are consumed from `RETRACERX_PHASE_D_STATUS.md`.

| | |
|---|---|
| **Last updated** | end of B7 |
| **Consumes** | Phase A **COMPLETE** (`A0…A8`) + Phase D **KGE baseline** (`D1/D2` per-split RotatE models) |
| **Pinned inputs** | OptimusKG **2.0** (filtered variant), `kge_triples`-derived per-split models, reachable whitelist **1,565** |
| **Contract** | retrieval contract **v1.0** — FROZEN shape (`docs/retrieval_contract_v1.md`) |
| **Stages complete** | `B0 · B1 · B2 · B3 · B4 · B5 · B6 · B7` |
| **Next** | **Phase B COMPLETE — proceed to Phase C (agent + faithfulness verifier).** Two `[U]` carried: tractable 3-hop retrieval (priority 1), B4 weight retune (priority 2). |

### Confidence tags (used throughout)

| tag | meaning |
|---|---|
| **[V]** | Verified — measured by a script in this repo against real data |
| **[I]** | Inferred from verified data, not executed |
| **[U]** | Unverified — depends on work not yet done |

### Update convention

At the end of each sub-stage, edit **§1** (status board), **§3** (decisions), **§4** (facts),
**§5** (artifacts), **§6** (errata), **§7** (open items), **§8** (failure log), **§10** (changelog).
Never delete a superseded row — mark it `SUPERSEDED` with a pointer.

---

## 1. Status board

| stage | state | deliverable | gate |
|---|---|---|---|
| **B0** Environment additions | ✅ complete | `faiss-cpu 1.14.3`, `rapidfuzz 3.14.5`, `transformers 4.57.6`, `jsonschema`; SapBERT cached; `requirements-phaseB.lock` | torch 2.13.0+cu130 preserved (verified pre/post) |
| **B1** Linkable disease dictionary | ✅ complete | `link_dict_disease.parquet` (83,347 surfaces / 25,344 nodes), `b1_link_dict_stats.json` | OBA-drop reconciles to A6 non-OBA (25,348); parse errors 0 |
| **B2** Entity linker | ✅ complete | `faiss_disease.index` (83,347×768), `faiss_disease_meta.parquet`, `b2_link.link_entity` | 3-layer escalation verified; deterministic; contract `query_disease` block emitted |
| **B3** Metapath retrieval | ✅ complete | `b3_rel_types.json`, `hub_nodes.parquet`, `b3_metapath.json`, `b3_retrieve.retrieve_paths` | discovery = 50 types / filtered variant; APOC 5.26.28; `MONDO_0005148` → 233 candidates |
| **B4** Rank & prune | ✅ complete | `b4_rank.rank_candidates`, `score_pair`, `b4_config.json` | KGE loads (per-split RotatE); specificity spread verified; ADME demoted |
| **B5** Evidence serializer | ✅ complete | `b5_serialize.build_contract` → full contract v1.0; `compute_path_id` (shared) | `_assert_shape` passes; sources join populated; schema-validates |
| **B6** Agent tools | ✅ complete | `b6_tools.{link_entity, retrieve_candidates, score_pair, link_and_retrieve}` | deterministic + cached (same-object) + logged (`logs/b6_calls.jsonl`) |
| **B7** Retrieval recall@K | ✅ complete | `b7_<split>_{metrics.json,perquery.csv}`, `b7_stratumA.py` | 3 splits, **0 hard failures**; Stratum-A cut computed |

**Phase B Definition of Done — current state** *(from how-to)*

| item | state |
|---|---|
| free-text disease → CURIE linker with embedding fallback, index cached | ✅ **B2** — exact→fuzzy→SapBERT/FAISS; index persisted |
| metapath retriever over leakage-filtered graph, whitelist-restricted, capped + hub-aware paths | ✅ **B3** — **2-hop** (D-B11), reachable whitelist 1,565, 560 hubs blacklisted, `limit 500` + timeout |
| candidate & path ranking | ✅ **B4** — composite `0.2·kge_norm + 0.4·support + 0.4·spec` (disease_cold), path pruning top-M |
| evidence serializer `(path_id, triples, nl_evidence, sources)` | ✅ **B5** — deterministic `path_id`, sources joined from `canon_edges` |
| tools packaged for the agent | ✅ **B6** — three importable, cached, logged, deterministic tools |
| retrieval recall@K measured on holdout | ✅ **B7** — 3 splits + Stratum-A cut |

**Phase B Definition of Done: all ✅.** Result is honest and sobering — see §4 and §C-1.

> ⚠️ **Headline caveat.** Retrieval works (pool_recall_reachable ≈ 0.20–0.25) but **Stratum-A
> (graph-independent, novel-prediction) recall = 0.0 on all three splits**. This is a structural
> property of 2-hop retrieval on this data, not a code fault — see §C-1. The 3-hop `[U]` is the only
> lever that could move it off zero.

---

## 2. Environment state

Inherits Phase A/D environment verbatim (`.venv-data`, Python 3.12.13, torch 2.13.0+CUDA13, same box
g6e.xlarge). B0 adds retrieval-linker dependencies **without disturbing the pinned GPU torch**.

### Python additions (B0)
- **[V]** `faiss-cpu==1.14.3`, `rapidfuzz==3.14.5`, `transformers==4.57.6`, `jsonschema` (B7 schema
  validation). `sentence-transformers` optional (B2 uses raw `transformers`). Frozen in
  **`requirements-phaseB.lock`** (NOT the Phase A `requirements-data.lock`).
- **[V]** torch verified `2.13.0+cu130`, `cuda?=True` before and after installs; the pin is restored
  in the same resolve so `uv` cannot move it.
- **[V]** SapBERT (`cambridgeltl/SapBERT-from-PubMedBERT-fulltext`) cached; B2 encoder runs on CUDA.

### Neo4j (B3) — materially changed from A0
- **[V]** Container recreated from **stock `neo4j:5-community`** (server 5.26.28) after the APOC/GDS
  saga (§8, E-B5/E-B6). Same data bind `neo4j/data:/data`, `neo4j/import`, **plus a new host
  plugins bind** `neo4j/plugins:/var/lib/neo4j/plugins`.
- **[V] APOC 5.26.28** installed into the host plugins bind (`apoc-core.jar`). Coexists with the
  image-baked GDS. `apoc.path.expandConfig` is unrestricted APOC Core — no config allowlist needed.
- **[V]** `_Meta` marker confirms the store: `graph_variant=filtered`, `expected_edges=21,733,867`,
  `expected_types=50`, `dataset_version=2.0`. `CALL db.relationshipTypes()` returns **50**.
- **[V]** Plugins bind chowns to uid 7474 on boot (same footgun as `neo4j/import`): `sudo chown -R
  "$(id -u):$(id -g)" neo4j/plugins` before swapping the jar. **Never chown `neo4j/data`.**
- **[V]** `bolt://localhost:7687`, auth `neo4j`/`retracerx`, DB `neo4j`. Preamble `neo4j_env.sh`
  starts the container, waits for Bolt, exports `NEO4J_*`, pings APOC + variant.

### Repo
- **[V]** Session preamble: Phase A preamble + `source scripts/neo4j_env.sh`.

---

## 3. Frozen decisions register

| # | stage | decision | warrant | file |
|---|---|---|---|---|
| **D-B1** | B0 | **Retrieval contract v1.0 is an INTERFACE, frozen before B2–B5 are coded.** Adds over the how-to draft: `contract_version`; `link_score`+`alternatives`; composite `score`+`rank`; **nullable** `kge_score`; `graph_id`(key)/`curie`(display) split; list-valued `sources` | Phase C is built against it; the `path_id→triples` anchor must be exact/stable. Content iterates; shape version-bumps only | `docs/retrieval_contract_v1.md`, `.schema.json` |
| **D-B2** | B0 | **EFO/MONDO (and general) disease ambiguity is RETURNED as `alternatives` (option 1), never merged** | A6's D25 collapses only the 21 CUI-keyed duplicates; the general EFO/MONDO overlap is left to the agent. Forcing a merge risks linking to the worse-connected twin; retrieval reveals which twin has paths | — |
| **D-B3** | B1/B2 | **Link key = verbatim `id` (`graph_id`); `curie` is colon-form DISPLAY only.** Both carried on every row/return | Neo4j keys on `id` (A2 D4); the how-to's single `id_curie` would make B3 Cypher match nothing | `link_dict_disease.parquet` |
| **D-B4** | B1 | **Surface scoping = `name` + `exact_synonyms` + `concept_names` + `snomed_full_names`; DROP `broad/narrow/related_synonyms`.** `src` records scope | OBO synonym scopes are not concept-equivalent; broad/narrow wreck linking precision (dropped 24,934 surfaces, cut ambiguity 2,879→2,494) | `b1_link_dict_stats.json` |
| **D-B5** | B1 | **Exclude OBA disease nodes from the link dictionary** | E5 parity with A6 (`NOT id STARTS WITH 'OBA'`); OBA are biological-attribute nodes, not diseases. 36,345 → 25,348 | — |
| **D-B6** | B2 | **Three-layer escalation: exact → fuzzy → SapBERT/FAISS.** `link_score` folds the B1 scope (name 1.00 > exact-synonym 0.98 > concept/snomed 0.95); fuzzy capped 0.95; embedding = cosine | Cheap-first; a name match must beat a synonym match; embedding only for paraphrase | `b2_link.py` |
| **D-B7** | B2 | **Low-confidence embedding (< `EMB_THRESHOLD` 0.85) returns `graph_id=None` + candidates in `alternatives`** — never a silent wrong link | High precision on auto-links protects everything downstream; recall preserved via alternatives | `b2_link.py` |
| **D-B8** | B2 | **`link_entity` returns the full `query_disease` contract block**, superseding the how-to's `-> (curie, score)` tuple | Feeds the contract directly; carries the disambiguation set | `b2_link.py` |
| **D-B9** | B3 | **Metapath built from DISCOVERED composite types, never how-to placeholders; empty metapath FAILS LOUD** | The how-to's `AFFECTS`/`PARTICIPATES_IN`/`GENE_ASSOCIATED_WITH_CONDITION` do not exist (E-B3); a silent-empty retrieval looks identical to "no candidates" | `b3_rel_types.json` |
| **D-B10** | B3 | **Metapath = explicit `composite_types` whitelist** (not bare `mech_relations`) for exact endpoint control | Bare `INTERACTS_WITH`/`ASSOCIATED_WITH` span endpoints you don't all want (e.g. `DRG_PHE__ASSOCIATED_WITH`) | `b3_metapath.json` |
| **D-B11** | B3 | **`max_level = 2` for the MVP.** 3-hop deferred `[U]` | 3-hop explodes on dense `DIS_GEN` fan-out (1,901 diseases >1,000 gene assocs, E-B9); intractable even at 90s. 2-hop `disease→gene→drug` is the dominant, highest-quality evidence anyway | `b3_metapath.json` |
| **D-B12** | B3 | **Undirected traversal (no `>/<`); terminus = reachable whitelist 1,565** | 13 undirected labels stored single-orientation (A3 D16); directed misses half. D35: the 135 DIS-unreachable drugs can never yield a path | `candidate_whitelist_reachable.csv` |
| **D-B13** | B3 | **Hub blacklist: `DEGREE_THRESHOLD 3000`; NEVER blacklist DRG or DIS** | Never remove a candidate answer or the query; hubs are promiscuous intermediates (GEN/PHE/ANA). 560 hubs | `hub_nodes.parquet` |
| **D-B14** | B4 | **`score_pair` = the Phase D per-split RotatE model, never retrained** (inherits D-D10). Split-scoped; **nullable** on transductive miss | Eval on split S must score with model S or it leaks (D-D8); a drug absent from the factory vocab cannot be scored (D-D6) | `artifacts/kge_rotate_<split>/trained_model.pkl` |
| **D-B15** | B4 | **Composite score `W_KGE·kge_norm + W_SUP·support + W_SPEC·spec`; disease_cold weights = 0.2/0.4/0.4** (KGE demoted). Provisional | Phase D D5(b): KGE AUROC ≈ 0.44 (CI spans 0.5) on cold splits — at chance. Raw RotatE is unbounded → min-max normalized within the candidate pool before combining | `b4_config.json` |
| **D-B16** | B4 | **Specificity = MAX (rarest) edge, inverse-frequency from `a3_type_table` census; Tier-2 ADME ×0.5; length factor `2/n_hops`** | `max` not `mean` so the mandatory common `DIS_GEN__ASSOCIATED_WITH` terminus (~0 specificity, on every path) can't dilute the drug-side signal | `b3_rel_types.json.census_counts` |
| **D-B17** | B4 | **Support = distinct intermediate-node tuples (independence), capped at 5** | "10 paths through 3 genes" counts as 3, not 10 — de-inflates promiscuous multi-target drugs | `b4_rank.py` |
| **D-B18** | B5 | **`compute_path_id(triples) = "p_" + sha1(compact-canonical-JSON)[:10]`; ONE shared function Phase C imports** | The verifier re-derives it; two implementations would drift and make every path look fabricated | `b5_serialize.py` |
| **D-B19** | B5 | **`triples` are path-oriented (disease-first), RELATION = COMPOSITE type; verifier matches UNDIRECTED** | Composite is verifier-grade/unambiguous (A3 D13); undirected match because undirected labels are single-orientation (D16) | `b5_serialize.py` |
| **D-B20** | B5 | **`sources` joined from `canon_edges/<LABEL>.parquet` `sources_direct`** | Neo4j carries no provenance (A3 D15); label = composite split with `_`→`-` | `data/canon/canon_edges/` |
| **D-B21** | B6 | **Tools deterministic + in-process cached + logged; cached objects are READ-ONLY** | Same input→same output (eval mode, no dropout); the same-object cache is also a determinism guarantee the verifier benefits from | `logs/b6_calls.jsonl` |
| **D-B22** | B7 | **Metric = `pool_recall` (any rank) + `recall@K`, over ALL and REACHABLE subsets; Stratum-A (graph-independent) is the headline cut** | `pool − recall@K` = ranking loss; reachable subset = the retriever's true reach; circular positives (~95%) dilute the aggregate | `b7_<split>_metrics.json` |
| **D-B23** | B3 | **APOC installed into a host plugins bind on the STOCK image** (not the GDS-baked commit); plugins is now a volume | Recreating the container lost the layer-baked jar (E-B6); APOC 5.26.28 coexists with baked GDS (E-B5) | `neo4j/plugins/` |

---

## 4. Measured facts register

All **[V]** unless tagged.

### B1 link dictionary
| fact | value |
|---|---|
| DIS nodes total → after OBA drop | 36,345 → **25,348** (10,997 OBA removed; reconciles A6 non-OBA `disease_xwalk` 25,348) |
| surface rows | **83,347** — `name` 25,344 · `synonym:exact` 57,485 · `concept_name` 481 · `snomed_full_name` 37 |
| excluded (broad/narrow/related) surfaces skipped | **24,934** |
| distinct disease nodes | **25,344** (4 null-name DIS have no `name` surface) |
| ambiguous surfaces (same string → >1 node) | **2,494** (was 2,879 with all synonym scopes) |
| normalized-curie column used | `id_norm`; parse errors **0** |

### B2 linker
| fact | value |
|---|---|
| FAISS index | `IndexFlatIP(768)`, **83,347** vectors, ~256 MB |
| scope base scores | name 1.00 · exact-synonym 0.98 · concept/snomed 0.95 · fuzzy cap 0.95 |
| thresholds | `FUZZY_MIN 90` · `EMB_THRESHOLD 0.85` · `ALT_MARGIN 0.03` |
| probe results | `type 2 diabetes`→MONDO_0005148 (0.98, exact-synonym) · `T2DM`→exact · `asthma`→1.00 · `chronic kidney disease`→MONDO_0005300 **+ EFO_0003884 alt** (both 1.0) · `sugar diabetes`→embedding 0.8403 (null+4 alts) · `hydradendritis supparativa`→EFO_1000710 0.7992 (null+alts) |

### B3 retrieval
| fact | value |
|---|---|
| composite relationship types (filtered store) | **50** (12 node labels incl. `Node`, `_Meta`) |
| metapath types | **27** in config; effective 2-hop backbone = `DRG_GEN__*` + `DIS_GEN__ASSOCIATED_WITH` (+ inert bridges) |
| hubs blacklisted (`degree ≥ 3000`, excl. DRG/DIS) | **560** — ANA 280 · GEN 194 · PHE 78 · CCO 6 · MFN 2 |
| GEN degree distribution (intermediates) | max 7,875 · p99.9 3,672 · p99 2,243 |
| reachable whitelist | **1,565** |
| `MONDO_0005148` (T2D) retrieval | **233 candidate drugs / 296 paths** (2-hop dominant) |
| dense-disease population | **3,027** DIS with >500 `DIS_GEN` assocs · **1,901** with >1,000 (of 36,345 DIS nodes) |

### B4 ranking (census-backfilled specificity)
| fact | value |
|---|---|
| specificity spread (census inverse-freq) | `DIS_GEN__ASSOCIATED_WITH` 9,734,774 (spec≈0) … `DRG_GEN__DEGRADER` 2 (spec≈1) |
| KGE entities per split | disease_cold **190,284** · random **190,490** · drug_cold **190,486** |
| indication relation | `DRG-DIS__INDICATION` (**hyphen**; D-D2) |
| T2D top-5 (disease_cold, 0.2/0.4/0.4) | GLUTAMIC ACID · FOSTAMATINIB · VALPROIC ACID · PROPOXYCAINE · TETRACAINE (ADME collapsed out of top; 1 Tier-2 in top-20) |

### B7 retrieval recall — **the result** (2-hop, `max_level 2`)
| split | positives | unique dis | reachable (coverage) | pool_recall (all / reachable) | recall@20 (reachable) | median hit rank | 0-cand dis | failed |
|---|---|---|---|---|---|---|---|---|
| **random** | 732 | 295 | 481 (**65.7%**) | 0.152 / **0.231** | 0.048 | 83 | 11 | 0 |
| **disease_cold** | 784 | 134 | 507 (**64.7%**) | 0.165 / **0.254** | 0.034 | 77 | 3 | 0 |
| **drug_cold** | 916 | 353 | 549 (**59.9%**) | 0.117 / **0.195** | 0.038 | 85 | 13 | 0 |

### B7 Stratum-A (graph-independent) — **the headline** — recall = 0.0 everywhere
| split | Stratum-A n | ∩ reachable n | pool_recall | recall@10/20/50 | KGE baseline Hits@10 (D3) |
|---|---|---|---|---|---|
| random | 38 | 5 | **0.0** | 0.0 / 0.0 / 0.0 | 0.0526 |
| disease_cold | 33 | 4 | **0.0** | 0.0 / 0.0 / 0.0 | 0.0 |
| drug_cold | 26 | 4 | **0.0** | 0.0 / 0.0 / 0.0 | 0.0417 |

**[V→writeup] The compounding pincer (disease_cold example):** 784 positives → 33 graph-independent
(circularity, −95.8%) → 4 reachable (whitelist coverage, −88%) → 2-hop retriever finds **0**. Each
filter is individually justified; stacked, almost nothing remains to score. Both graph-RAG and the
KGE baseline are at/near zero on genuinely novel prediction.

---

## 5. Artifact inventory

### Scripts (`scripts/`)
`b0_env_phaseB.sh` · `b1_build_link_dict.py` · `b2_build_index.py` · `b2_link.py` ·
`b3_discover_types.py` · `b3_compute_hubs.py` · `b3_retrieve.py` · `b4_rank.py` ·
`b5_serialize.py` · `b6_tools.py` · `b7_eval.py` · `b7_stratumA.py` · `neo4j_env.sh`

### Data / artifacts (`data/retrieval/` unless noted)
| path | contents |
|---|---|
| `link_dict_disease.parquet` | 83,347 rows: `surface, surface_norm, graph_id, curie, label, src` |
| `b1_link_dict_stats.json` | counts, surfaces_by_src, ambiguity, excluded scopes |
| `faiss_disease.index` | `IndexFlatIP(768)`, 83,347 vectors (~256 MB) |
| `faiss_disease_meta.parquet` | row-aligned metadata (index i ↔ row i) |
| `b3_rel_types.json` | 50 composite types, bare-relation map, node labels, **`census_counts` (backfilled from `data/manifest/a3_type_table.parquet`)** |
| `hub_nodes.parquet` | 560 hubs: `id, label, degree` |
| `b3_metapath.json` | 27 composite types, `min_level 2`, `max_level 2`, `limit 500`, `timeout_s 90` |
| `b4_config.json` | weights 0.2/0.4/0.4, SUP_CAP 5, TIER2_PENALTY 0.5, TOP_K 20, TOP_M 3, DEFAULT_SPLIT disease_cold |
| `b7_{random,disease_cold,drug_cold}_metrics.json` | per-split recall, ceilings, failed-ids |
| `b7_{random,disease_cold,drug_cold}_perquery.csv` | D-D17 long-table schema (`ranker, split, candidate_mode, disease, drug, reachable, in_pool, rank`) |
| `logs/b6_calls.jsonl` | every tool call (tool, args, summary) |

### Docs
`docs/retrieval_contract_v1.md` · `docs/retrieval_contract_v1.schema.json` · this document ·
`requirements-phaseB.lock`

### Consumed from Phase A / D (read-only)
`data/canon/canon_nodes.parquet` · `data/canon/canon_edges/<LABEL>.parquet` (sources) ·
`data/manifest/a3_type_table.parquet` (census) · `data/holdout/candidate_whitelist_reachable.csv`
(1,565) · `data/holdout/splits/<split>_holdout_positives.csv` · `data/holdout/removed_edge_ids.csv`
(circularity) · `artifacts/kge_rotate_<split>/trained_model.pkl` ·
`artifacts/kge_data/<split>/{train_factory,d1_meta.json}`

### Contract schema (v1.0 — frozen)
`query_disease{text, graph_id, curie, link_score, alternatives[]}` +
`candidates[]{rank, drug_graph_id, drug_curie, drug_name, score, kge_score|null, support_count,
specificity, paths[]{path_id, triples, nl_evidence, sources[]}}`. `contract_version="1.0"`.

---

## 6. Errata register

Status: **OPEN** (still true, act on it) · **RESOLVED** · **SUPERSEDED**.

| # | stage | status | finding |
|---|---|---|---|
| **E-B1** | B1 | RESOLVED | How-to B1 is wrong on four counts: `data/canon_nodes.parquet`→`data/canon/…`; `category=="Disease"`→`label=="DIS"`; `id_curie`→`id`; synonyms in a `text` column→inside `properties_json`. All corrected. |
| **E-B2** | B3 | RESOLVED | How-to B3 Cypher: `id_curie`→`id`; bare relations→**composite** types; `/Drug`→`/DRG`; `size((n)--())`→`COUNT{(n)--()}` (removed in Neo4j 5). |
| **E-B3** | B3 | RESOLVED | How-to `mech_relations` (`AFFECTS`, `PARTICIPATES_IN`, `GENE_ASSOCIATED_WITH_CONDITION`) **do not exist** in the graph. Real terminus = `DIS_GEN__ASSOCIATED_WITH`; drug-side = `DRG_GEN__{TARGET,INHIBITOR,…}`. |
| **E-B4** | B3/B4 | RESOLVED | `b3_discover_types.py` looked for `a3_type_table.parquet` under `data/`; it lives under **`data/manifest/`** (same class as Phase D ED5). `census_counts` came back empty → specificity was neutral (0.5) until backfilled. |
| **E-B5** | B3 | RESOLVED | APOC **5.26.2** threw `NoSuchMethodError: ObjectUtils.getIfNull` — a `commons-lang3` clash with the GDS baked into `neo4j:5-community`. Fixed by upgrading to APOC **5.26.28** (rebuilt against the newer commons-lang3). NOT a version-match-to-server issue. |
| **E-B6** | B3 | RESOLVED | Neo4j `plugins` was in the **container layer, not a volume** (A0 mounted only data/import/logs). Recreating the container lost APOC. Now a host bind `neo4j/plugins`. **Erratum against A0 container setup.** |
| **E-B7** | B3 | RESOLVED | `b3_discover_types.py` `json.dumps` failed on the Neo4j `DateTime` in the `_Meta` marker; fixed with `default=str`. |
| **E-B8** | B3 | **OPEN** | `b3_metapath.json` not found at the expected path → retriever silently fell back to bare `mech_relations` → expanded to 9 `INTERACTS_WITH` types → **0 candidates**. Two incidents. **Remove the `mech_relations` fallback so a missing config RAISES** (§7). |
| **E-B9** | B3 | RESOLVED→`[U]` | 3-hop metapath explodes on dense `DIS_GEN` diseases (1,901 with >1,000 gene assocs); times out even at 90s and pathway-only bridging. **Per-query 2-hop fallback ruled out** (dense diseases are the majority). MVP = `max_level 2`; proper 3-hop is `[U]`. |
| **E-B10** | B4 | RESOLVED | The KGE indication relation is `DRG-DIS__INDICATION` with a **hyphen** (D-D2); the Neo4j composite uses an underscore. Read from `d1_meta.json`; never cross-use. |

---

## 7. Open items

| # | priority | item | note |
|---|---|---|---|
| **OB-1** | **1** | **Tractable 3-hop retrieval** | The only lever that could move Stratum-A recall off 0.0. Must be BFS with strict per-level `limit`, or precomputed mechanism subgraphs — **NOT** a per-query 2-hop fallback (dense diseases are the majority, §4). Every Stratum-A miss is plausibly a drug one interaction from the disease gene. |
| **OB-2** | 2 | **B4 weight retune on holdout** | Median hit rank ~80 → ranking barely lifts true drugs. Low leverage: ranking ≤ retrieval ceiling (~0.25), and can't move Stratum-A off 0 since the drugs aren't in the pool. Do after any retrieval work. |
| **OB-3** | 2 | **Remove `mech_relations` fallback in `b3_retrieve.py`** (E-B8) | A missing/misplaced config should RAISE, not silently retrieve the wrong 9-type metapath. |
| **OB-4** | 3 | **Stratum-A bootstrap CIs** | n = 26–38 per split (∩reachable only 4–5). Point estimates uninterpretable (D-D21). Add per-query bootstrap before quoting. |
| **OB-5** | 3 | **Zero-candidate diseases** | 11 (random) / 3 (disease_cold) / 13 (drug_cold) return no 2-hop path — a genuine retrieval gap, partly addressed by OB-1. |
| **OB-6** | 3 | **Per-hop directed traversal** | Currently all-undirected (D16-safe). Refinement: honor Biolink direction per predicate to cut path noise. |
| **OB-7** | 4 | **B7 sources-join efficiency** | `build_sources_map` re-scans `canon_edges` per disease; hoist to one pass for large B7 loops. |
| **OB-8** | — | **Writeup caveats** | (a) whitelist coverage ceiling ~60–66%; (b) circularity leaves Stratum-A n only 26–38; (c) whitelist contains metabolites/hormones (GLUTAMIC ACID etc. surface on raw top-K). |

---

## 8. Failure log

| # | stage | failure | resolution |
|---|---|---|---|
| **B3-1** | B3/B7 | 3-hop expansion timed out mid-B7 and **crashed the whole run** (uncaught `TransactionTimedOutClientConfiguration`) | Patched B7 with per-disease `try/except` → a timeout is recorded as a 0-candidate outcome, not a crash. Then `max_level 2` (D-B11) removed the timeouts entirely. |
| **B3-2** | B3 | Neo4j `Exited (1)` loop: APOC 5.26.2 ↔ GDS `commons-lang3` clash (E-B5); container-layer plugins unreachable with container down (E-B6) | Recreated from stock image with host plugins bind; APOC 5.26.28. `Bolt enabled` clean. |
| **B3-3** | B3 | Metapath config silently unloaded → 0 candidates (E-B8) | Placed `b3_metapath.json` at `data/retrieval/`; retriever header must read `31/27 composite types`, not `9`. Fallback removal queued (OB-3). |
| **B3-4** | B3 | `b3_discover_types.py` `json.dumps` DateTime crash (E-B7) | `default=str`. |
| **B4-1** | B4 | Specificity flat (0.375/0.5 only) — `census_counts` empty (E-B4) | Backfilled from `data/manifest/a3_type_table.parquet`; specificity now spans full inverse-freq range. |

---

## 10. Changelog

| date | stage | change |
|---|---|---|
| **2026-07-31** | **B0–B7** | **Phase B built and evaluated in one pass.** Contract v1.0 frozen (D-B1) with schema. B1 link dict (83,347 surfaces / 25,344 nodes, OBA-excluded, scope-tagged; E-B1). B2 3-layer SapBERT/FAISS linker (D-B6/7/8), option-1 alternatives (D-B2). B3 metapath retrieval: discovery→hubs→retrieve; **Neo4j APOC/GDS saga resolved** (E-B5/E-B6, B3-2), `max_level 2` after 3-hop explosion (D-B11, E-B9). B4 KGE+support+specificity ranking, weights 0.2/0.4/0.4 (D-B15), max-edge specificity + census backfill (D-B16, E-B4, B4-1), ADME Tier-2 demoted (D-B10). B5 serializer + shared `compute_path_id` (D-B18), sources from `canon_edges` (D-B20). B6 three cached/logged tools (D-B21). **B7: 3 splits, 0 failures — pool_recall_reachable 0.20–0.25, Stratum-A recall 0.0 everywhere (§C-1).** New scripts b0–b7 + `neo4j_env.sh`; `requirements-phaseB.lock`. Errata E-B1…E-B10, failures B3-1…B4-1. **Phase B DoD all ✅.** |

---

## §C — Corrections & interpretation call-outs

**C-1 — The central Phase B result, stated honestly.** Retrieval *functions*: pool_recall over
reachable true drugs is ≈ 0.20–0.25 across splits. But **Stratum-A (graph-independent, novel)
recall is 0.0 on all three splits** — 2-hop `disease→gene→drug` recovers none of the ~97 genuinely
novel positives, at any rank. This is **structural, not a defect**: novel repurposing candidates are
precisely those whose mechanism is *not* a direct shared disease-gene (else they'd already be known
indications), so the 2-hop metapath is blind to them. The findable cases are the circular ones we're
not allowed to count. Both graph-RAG and the KGE baseline sit at/near zero here. This is a
*publishable* diagnosis that scopes the remaining work (OB-1) precisely — not a failure to hide.

**C-2 — Aggregate recall is diluted by circularity; lead with Stratum-A.** ~95% of holdout positives
are removed indication edges (A5/A7). The aggregate pool_recall ≈ 0.25 mostly reflects re-finding the
graph's own DrugCentral-sourced indications via mechanism — not independent validation. The writeup
must lead with the Stratum-A cut (n = 26–38), with CIs (OB-4), not the aggregate.

**C-3 — Ranking is second-order.** Median hit rank ~80 and recall@20 ≪ pool_recall show the ranker
buries true drugs. But retuning B4 (OB-2) **cannot exceed the retrieval ceiling** and cannot move
Stratum-A off 0 (the drugs aren't in the pool). Retrieval (OB-1) is the binding constraint; ranking
is the second. Do them in that order.

**C-4 — `max_level 2` is data-justified, not a shortcut.** The density diagnostic (1,901 diseases
with >1,000 gene associations) shows 3-hop is intractable without proper machinery and a per-query
fallback would fire for the majority. 2-hop is the correct MVP; 3-hop is OB-1, and it is plausibly
the difference between 0 and nonzero on Stratum-A.

**C-5 — The Neo4j environment changed; A0's container is superseded.** APOC now lives in a host
plugins **bind** (E-B6), the container is a fresh stock-image instance (E-B5), and the plugins dir
chowns to uid 7474 on boot. Any A0/A3 runbook step that assumes the original container or a
non-volume plugins dir is out of date.

**C-6 — The contract is the Phase C interface; `compute_path_id` is shared.** Phase C's faithfulness
verifier MUST `from b5_serialize import compute_path_id` (never reimplement) and match paths
UNDIRECTED (D-B19). The B6 tools return cached objects — treat as read-only (D-B21).
