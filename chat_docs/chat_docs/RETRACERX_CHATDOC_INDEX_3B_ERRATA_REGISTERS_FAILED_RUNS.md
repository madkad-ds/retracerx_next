# ReTraceRx — Index to the conversation records — Part 3 of 7: errata and failures — file 3B: the registers

**What this file is.** The complete lists behind Part 3 of the index: every numbered correction
("erratum") in the four status documents of the `retracerx` project, and every failed run of the
fifteen chats. What they add up to — the recurring causes, and the statements in the project's
own documents that the records found wrong — is in file 3A. Part 1
(`RETRACERX_CHATDOC_INDEX_1_START_HERE.md`) explains the project, the records and the words used here.

**Part 3 is in two files.** Section numbers run through both.

| file | sections |
|---|---|
| `RETRACERX_CHATDOC_INDEX_3A_ERRATA_FAILURES_OVERVIEW.md` | §1 how to read this part · §2 the patterns behind the failures · §3 statements in the project's own documents that the records found wrong · §4 errata: which are open, and which were closed without the document saying so |
| `RETRACERX_CHATDOC_INDEX_3B_ERRATA_REGISTERS_FAILED_RUNS.md` (this file) | §5 the errata registers of the four status documents · §6 failed runs, record by record |

---

## 5. The errata registers of the four status documents

An erratum is a numbered correction: something a guide, an upstream document or an earlier step
said that measurement showed to be wrong. The four tables are the registers as they stand in the
project's status documents on 2026-11-19, cut by script and not reworded. A long entry is cut
short after about 330 characters and then ends in "…"; its full text is in the status document.
Bold type is the documents' own.

- **The "status" column is the status document's**, not this index's. Several entries marked OPEN
  were in fact dealt with, and two marked open in Phase D were closed in a chat without the
  document being updated. File 3A, §4, lists them.
- **"Stage"** is the step at which the erratum was raised.
- **Labels need their phase**: E1 to E30 are Phase A's; "E24" elsewhere in the records can also be
  entry 24 of a record's appendix E (Part 1 §8).
- **Where each erratum arose in a chat** is in the record of that step, §8.3 or §8.6.

### 5.1 Phase A — E1 to E30 (`RETRACERX_PHASE_A_STATUS_COMPLETED.md`)

| # | stage | status | finding |
|---|---|---|---|
| E1 | A2 | OPEN | **13 undirected edge labels, not 12.** The missed one is `DIS-PHE`. |
| E2 | A2 | OPEN | **36 relations, not 26.** PyPI is wrong; optimuskg.ai counts *labels*. |
| E3 | A2 | OPEN | **`DRG-DIS` is entirely leakage** — 70,380 = every row in the label. A7 deletes the label, not a subset. A8 then predicts drug–disease links from a graph with **zero** drug–disease edges. |
| E4 | A2 | OPEN | **`description` is NULL on all 190,531 nodes.** Display surface is `name`. |
| E5 | A2 | OPEN | **DIS is an ontology merge; ~30% are not diseases.** OBA/PATO/MP/OBI/OGMS are attributes. Only 2,466 DIS (6.8%) touch a drug. |
| E6 | A2 | OPEN | **`xrefs` has no single shape** — `List(String)` on 6 labels, `List(Struct)` on GEN, absent on DRG/EXP/PWY. |
| E7 | A2 | OPEN | **repoDB `status` has FOUR levels.** Using `Terminated` alone drops 1,235 rows (26.7% of non-approved) — real failures missing from the negative class. |
| E8 | A2 | OPEN | **repoDB rows are per-TRIAL, not per-pair.** 13,558 rows → 10,602 unique pairs. The paper's 6,677/4,123/1,571 are the 2017 build and will not match. |
| E9 | A2 | OPEN | **repoDB ships only DrugBank, no DrugCentral `struct_id`.** The how-to's "struct_id shortcut" is dead. |
| E10 | A2 | OPEN | **Broad drug-annotation file has NO InChIKey** — it is in the *sample* file. |
| E11 | A2 | OPEN | **The Broad FILENAME is not its version; `!File_date` is.** The two files carry independent dates — compare them. |
| E12 | A2 | OPEN | **Broad "sample" = physical specimen.** The sample file is a *superset*; a naïve join multiplies drug rows. |
| E13 | A2 | OPEN | **Broad InChIKeys are salted**; 148 compounds carry >1 distinct key. |
| E14 | A2 | **RESOLVED by E18** | OKG InChIKeys are not unique: 10,446 DRG nodes, 10,371 distinct keys. |
| E15 | A2 | OPEN | **repoDB DrugBank IDs live in OKG `properties.source_ids`, not the node id.** `source_ids` is an *unlabeled list*; DrugBank is identified by shape. |
| **E16** | **A3** | **OPEN** | **The "982 edgeless drugs" have edges.** Zero nodes of any label have degree 0. They are outside the LCC with 1,086 edges among themselves, degrees 1–63. An anti-join on `edges.parquet` to exclude them **excludes nobody**. Use `a3_lcc_excluded.parquet`. |
| **E17** | **A3** | **OPEN** | **The 226-node component is the complete RxNorm/MedDRA ADR subgraph** — 62 drugs × 164 phenotypes, all 574 `ADVERSE_DRUG_REACTION` edges, 0 InChIKeys, all 62 duplicated in the LCC under CHEMBL IDs. Exclusion costs **no candidate drug**. `DRG_PHE__ADVERSE_DRUG_REACTION` is unreachable from the main graph. |
| **E18** | **A3** | **OPEN** | **830 duplicate name groups / 1,665 LCC drugs (10.5%)** — 539 keyless, 127 salt/stereo, 95 partial, **69 true duplicates**. The 69 account for E14's ~75-node excess. **DrugBank duplication is zero.** |
| **E19** | **A3** | **OPEN** | **`name` NULL on 4,254 nodes** (2,699 DRG, which also lack `inchi_key` and `id_prefix` — inert). **`id_prefix` NULL on 40% of the graph** (CHEMBL + Ensembl). Trap: `NULL <> 'OBA'` is NULL, so `WHERE id_prefix <> 'OBA'` silently discards them. Use `NOT id STARTS WITH 'OBA'`. |
| **E20** | **A3** | **OPEN** | **Neo4j 5 relationship property indexes require a type.** Under composite TYPE, `r.relation` is constant within a type, so such an index is degenerate. Use type disjunction `[r:A\|B\|C]`. |
| **E21** | **A4** | **OPEN** | **Broad compound count is 7,540, not 7,236.** §4 recorded "7,236 compounds"; that is the count of compounds carrying ≥1 InChIKey (7,236 / 7,540 = 96.0%). The drug-annotation file is **7,540 rows, 1 per compound**. Same *prose-treated-as-measurement* pattern as A2-5 / A3-7. §4 corrected. Does not change any downstream count (all  … |
| **E22** | **A4** | **OPEN** | **Three A4 counts are frequently over-read; the whitelist is 1,700 nodes.** (a) The frozen **1,734** InChIKey reach (`a6_keys.json`) is *pre-LCC*; after excluding LCC-outsiders it is 1,713 compounds / 1,700 nodes. (b) The **982** LCC-excluded DRG is the *full* population — only **21** intersect the Launched-mapped set, so A4's a … |
| **E23** | **A5** | **RESOLVED (A6, D27)** | **The frozen disease reach of 719 is not reproducible as a pure native `umls_cui` join — A5 measures 717.** `a6_keys.json` records `reachable_native_and_xrefs = 719`; A5's native `umls_cui` exact match reaches **717 / 1,462**; the −2 was 2 CUIs counted via the secondary `concept_ids` field and mislabelled "native". **A6 ruling ( … |
| **E24** | **A6** | **OPEN** | **E18's "69 same-key groups" is NOT the full same-key population — it is LCC ∩ name-duplicate scoped.** E18 partitioned *830 duplicate-name groups*, so a group sharing an InChIKey but with different names is invisible to it. The full same-key DRG population, measured, is **75** (all in the LCC). The 6-group delta is same-key/dif … |
| **E25** | **A6** | **OPEN** | **Three different integers for the Launched-touching collision set — 34 vs 49 vs 19.** STATUS §4 / D18 recorded **34** ("collision groups collapsed"); `a4_inchikey_collisions.parquet` carries **49** `chosen` rows; the directly-measured Launched-touching collision count (Broad Launched keys ∩ same-key groups) is **19**. The ratif … |
| **E26** | **A7** | **OPEN** | **A5's evaluable positives (3,969) and the circularity denominator are PRE-collapse.** They were measured on `repodb_resolved.parquet`, which does not collapse the 21 two-node CUIs. A7's `a6_disease_collapse` (D31) merges **26** duplicate `(drug, same-disease-via-two-nodes)` positive pairs, so the operative evaluable set is **3, … |
| **E27** | **A3 Step 5** | **OPEN** | **A FOURTH distinct "unscoreable drug" integer: 4,333.** The three coincident integers were 982 (LCC-excluded), 984 (Broad unscoreable), and the `[U]` newly-edgeless — now measured at **4,333** drugs with zero edges in the *filtered* graph (their only edges were indications). ⚠️ **The D33 inference exclusion removes only the 982 … |
| **E28** | A8 | **OPEN** | **The how-to v2 §A8 snippet emits BARE `relation`, which conflates distinct edge types.** `relation` alone merges `INTERACTS_WITH` across `PWY-GEN` (46,977) and `GEN-GEN` (327,924) into one KGE relation — the same collapse D13 rejected for the Neo4j TYPE. Correct emission is composite `label__relation` (D-A8-1), ratified by GATE … |
| **E29** | A8 | **OPEN** | **"Edgeless" understates unscoreable by ~57%.** The pre-flight floor was 86 whitelist / 13 disease-cold holdout (degree-0). WCC measures **135** whitelist / **23** disease-cold holdout **unreachable**, because **2,468** drugs graph-wide have edges but no path to any DIS. STATUS §4's "[V→A8/writeup] Edgeless is a floor" correctly … |
| **E30** | A8 | **OPEN** | **The Neo4j / GDS store has 190,532 nodes, not 190,531.** The extra node is the `(:_Meta {singleton:true})` A3 variant marker (D15). Census/`canon_nodes` = 190,531 (canonical); the GDS `'*'` projection includes the marker → 190,532. Both correct at their scope. The marker carries no `DRG` label, so it never enters the unreachabl … |

**"Superseded beliefs (kept deliberately)"** — the same document's list of earlier statements it
no longer holds:

| belief | held in | superseded by |
|---|---|---|
| "Public DNS changes on every stop/start; update `HostName`" | A0, A1, how-to A0 | Elastic IP allocated |
| "Raise heap/page-cache to ~8G before the A3 import" | A0, how-to A0 | Import is offline with its own budget; peaked at 549 MiB |
| "982 drugs have no edges at all" | how-to A4, A1.5 rationale | **E16** |
| "~75 shared InChIKeys are unexplained" | A2 E14 | **E18** |
| "69 is the same-key duplicate population" | A3 E18, how-to A6, open rule 1 | **E24** — 69 is LCC∩name-dup scoped; full same-key population is **75** (all in LCC) |
| "disease reach is 719 (native `umls_cui`)" | a6_keys, STATUS §4, how-to v2 A6 | **E23 RESOLVED / D27** — re-frozen at **717**; native = `umls_cui` only |
| "Launched-touching collision set is 34" | STATUS §4, D18 | **E25** — measured operative set is **19** (34/49 over-read) |
| "RxNorm nodes are InChIKey duplicates" | A3 working hypothesis | measured: 0 InChIKeys — **E17** |
| "Prefer the stratified per-type files (Struct `properties`)" | how-to A2 | A2: both flat tables store `properties` as String; the fast path does not exist under D5 |
| "repoDB → OKG via UniChem InChIKey, or via `struct_id`" | how-to A6 | **E9** + D10 (DrugBank via `source_ids`, 80%) |
| "Temporal split is viable" | how-to A7 | A1 recon: `DRG-DIS/INDICATION` identical across 1.0/2.0 |
| "Broad has 7,236 compounds" | STATUS §4 (pre-A4) | **E21** — 7,236 is the with-key subset; 7,540 compounds |
| "`broad_compounds.parquet` is on disk from A2" | STATUS §1/§5 (pre-A4) | A4-1 — A2 output not persisted; rebuilt from raw sources at A4 |
| "repoDB → OKG disease reach is 719 (native `umls_cui`)" | a6_keys, STATUS §4, how-to v2 A6 | **E23** — pure native `umls_cui` reproduces 717; the frozen 719 includes 2 non-native (concept_ids) CUIs |
| "Circularity is [I], to be measured at A5" | STATUS §7 (pre-A5) | A5 measured it: **94.5%** of evaluable positives are already `DRG-DIS/INDICATION` edges |

### 5.2 Phase B — E-B1 to E-B10 (`RETRACERX_PHASE_B_STATUS_COMPLETED.md`)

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

### 5.3 Phase C — E-C1 to E-C9 (`RETRACERX_PHASE_C_STATUS_COMPLETED.md`)

| # | stage | status | finding |
|---|---|---|---|
| **E-C1** | C0/C1 | RESOLVED | The Phase C how-to scoped **vLLM serving + AWQ INT4** into C0/C1 as core. Corrected per plan scope: serving/quant is **stretch S1**; core reasoner = in-proc `transformers` FP16. vLLM was later pulled forward **only for report throughput**, still FP16 (E-C5). |
| **E-C2** | C1 | RESOLVED | Pinned `transformers 4.57.6` raised `KeyError: 'qwen3_5'` — the architecture postdates it. Upgraded `transformers` (torch pin held via constraint); added `accelerate` for `device_map`; replaced deprecated `torch_dtype=` with `dtype=`. |
| **E-C3** | C1 | RESOLVED | `lm-format-enforcer` imports `PreTrainedTokenizerBase` from `transformers.tokenization_utils`, which the newer transformers moved → `ImportError`. Switched guided backend to **xgrammar** (transformers path) — forward-compatible and what vLLM uses natively. |
| **E-C4** | C2 | RESOLVED | **xgrammar (and vLLM) enforce structure/enum/`required` but NOT string `maxLength`.** An unbounded `rationale` field ran to the token budget and truncated the guided JSON (C1-1). Removed free text from the guided object; rationale deferred to C7 via `generate_text` (D-C4/C5). |
| **E-C5** | C1 | RESOLVED | vLLM `:latest` **removed `--guided-decoding-backend`** and **ignores top-level `guided_json`**; Qwen3.5 also emits a "Thinking Process:" preamble → non-JSON output. Fixed with **`response_format: json_schema`** + **`enable_thinking=false`**; image **digest-pinned** to stop the CLI moving under us. |
| **E-C6** | C3/C5 | RESOLVED | Node ids are **mixed-form** (28/1,565 DrugBank colon-form). Graph key IS the colon form; holdout is 100% CHEMBL → raw-id recovery under-counts those drugs. Match recovery on **InChIKey**; **never normalize colons** (D-C10). Erratum-adjacent to the contract's "underscore form" phrasing. |
| **E-C7** | C3 | RESOLVED | `c3_faithfulness_eval.py` initially computed its **own recovery on a 10-disease sample** — a parallel eval path violating D-D16 and breaking D-D22 pairing. Rewritten to full-holdout, hallucination-only; recovery reads from the harness CSVs. |
| **E-C8** | C5 | RESOLVED | Pooled agent-vs-KGE full-universe MRR looked like "KGE beats grounding" (Δ −0.04/−0.07, CI excludes 0). **Artifact**: KGE ranks all 1,565; the agent ranks its top-20 pool and **sorts the ~1,545-drug tail alphabetically**. On Stratum-A the effect vanishes; the `graph_rag` baseline (same pool) isolates it (D-C12). |
| **E-C9** | C1 | RESOLVED→S1 | HF fast-path kernel (`flash-linear-attention`/`causal-conv1d`) absent → un-accelerated attention → sequential greedy generation was minutes-per-disease. Resolved for report runs by serving on **vLLM** (batched); kernel install is optional. |

### 5.4 Phase D — ED1 to ED10-cand (`RETRACERX_PHASE_D_STATUS_COMPLETED.md`)

The rows stand in the order of the document: ED9 and ED10-cand come before ED6.

| # | stage | status | finding |
|---|---|---|---|
| **ED1** | D1 | **RESOLVED (D-D2)** | **The how-to hardcodes the indication relation two different ways** — `DRG-DIS__INDICATION` (code, L51) and `DRG_DIS__INDICATION` (prose L42 / D9). The TSV/PyKEEN composite keeps the **hyphen**; Neo4j (A3 D13) uses the **underscore**. Root cause (b): a name treated as content. Fix: derive from the file; canonical form is the `(l … |
| **ED2** | D1 | **RESOLVED (D-D7)** | **`a8_reachability.json` has no `unreachable_positives` key**; the per-split counts live under **`holdout_unreachable_by_split`** and are **integers, not id-lists**. The how-to accessor returned `None` → `.get(split, [])` fell through to `[]` → **silent ceiling of 0**. Root cause (b). Fix: correct key + int-safe read. |
| **ED3** | D1 | **OPEN (Phase A erratum queued, §7)** | **The how-to prose "23/16/20 per random/drug_cold/disease_cold" reverses `random` and `disease_cold`.** The frozen artifact reads **random=20, drug_cold=16, disease_cold=23**. Root cause (a): prose treated as measurement — the artifact wins. **Consequence:** `disease_cold` (the headline split) has the **highest** reachability ce … |
| **ED4** | D1 | **RESOLVED (D-D3/D-D4)** | **The how-to D1 sketch omits the disease-collapse map and uses a per-row `map_elements` UDF for train/test separation**, and excludes only exact test pairs for *all* splits. Two defects: (i) a held-out pair can re-enter train under a non-chosen alternate disease id (leakage, the A7 G5 class); (ii) cold splits under-exclude, leak … |
| **ED5** | D1 | **RESOLVED (D1-2)** | **`a6_disease_collapse.parquet` is under `data/manifest/`, not `data/`** as the how-to's inline path implies. Root cause (b): a path assumed rather than read. Fix: `COLLAPSE_PQ = MANIFEST / "a6_disease_collapse.parquet"`. |
| **ED9** | D4 (re: D3) | **RESOLVED in harness; D3 re-run DEFERRED** | **`d3_evaluate_kge.load_reference` builds the `known` filter once and `evaluate_split` mutates it in place**, so running multiple splits in one process leaks each split's positives into the next split's filter. The harness takes a **per-split copy** (`known = {k: set(v) …}`). Effect on the D3 numbers is almost certainly negligib … |
| **ED10-cand** | D5(b) | **OPEN — deferred verify** | **Per-split negative counts random 319 / drug_cold 323 are unconfirmed provenance.** Only disease_cold (208) matches the frozen-bundle listing (784/208). The 319/323 came from `splits/{random,drug_cold}_holdout_negatives.csv`. **Action (script, later):** confirm these are the intended frozen artifacts, keyed `(okg_drug_id, okg_d … |
| **ED6** | D3 | **RESOLVED (D-D14)** | **The how-to's D3 assumes every held-out true drug is in the 1,565 whitelist.** ~84 % of graph-independent positives are not, so its snippet (a) would crash on the missing rank and (b) starves Stratum A to n=4–6. Root cause: an unstated population assumption. Fix: `--candidate-mode plus_true` (add the true drug to the pool) as t … |
| **ED7** | D3 | **RESOLVED (D-D13)** | **Same `["unreachable_positives"]["random"]` accessor as ED2 reappears in the how-to's D3 snippet** — wrong key, values are counts not pair-lists. Fix: derive Stratum C from `a8_unreachable_drugs.parquet`. Root cause (b). |
| **ED8** | D3 | **RESOLVED (D-D13)** | **Stratum-C checksum initially compared PAIRS to a8's DRUG counts** and falsely failed (22≠20, 28≠23, 32≠16). a8 counts distinct unreachable drugs; a positive is a pair. Fix: checksum on `n_unique(drug)` (20=20, 23=23, 16=16 ✅). Root cause: one count granularity (drugs) treated as another (pairs). |

**"Superseded beliefs (kept deliberately)"** of the Phase D status document:

| belief | held in | superseded by |
|---|---|---|
| "The KGE relation string is `DRG_DIS__INDICATION`" | how-to D1/D9 | **ED1 / D-D2** — TSV uses hyphen `DRG-DIS__INDICATION`; underscore is the Neo4j form only |
| "Unreachable holdout positives are 23/16/20 for random/drug_cold/disease_cold" | how-to D0/D3 | **ED3** — measured **20/16/23**; random and disease_cold reversed |
| "Excluding the listed test pairs is sufficient for every split" | how-to D1 code | **ED4 / D-D4** — cold splits require held-out-entity-set exclusion |
| "Use A5's `gold_negatives` (2,212) for AUROC" | pre-D5(b) guidance | **D-D18** — the frozen per-split holdout negatives are pre-resolved, split-scoped, and leak-free |
| "Rank the fixed 1,565 whitelist; every held-out drug is a candidate" | how-to D3 | **ED6 / D-D14** — ~84 % of Stratum-A drugs are non-candidates; `plus_true` is the capability eval |
| "Stratum C should equal the a8 count directly (22/28/32)" | first D3 run | **ED8** — those are pair counts; a8 is drug counts (20/23/16) |

Phase E has no status document and no errata register. What the Phase E chat corrected is in the
Phase E record, §8.3.

---

## 6. Failed runs, record by record

Each sub-section is §8.1 of one record ("Failures"), cut by script and not reworded: every run
that stopped or went wrong, in the order it happened, with its cause and its fix.

- **Two sets of labels.** Where a status document's failure log numbers a failure, the record
  gives that number (A2-1, B3-2, C1-4, D2-3 …). Records B, C, D and E number every failure
  themselves as F1, F2, … and name the status document's entry beside it. The status documents'
  logs are shorter than these tables: Phase B's log has five entries for ten failures, and Phase E
  has no log at all.
- **References inside a cell** — "§8.2", "App. C9", "turn 12" — point into the record the table
  comes from, not into this index.
- **The longer investigations** behind some of these rows are told step by step in §8.2 of the
  same record.

### 6.1 A0 — environment set-up (record A0, §8.1)

| # | turn | symptom | cause | fix |
|---|---|---|---|---|
| P1 | 2 | `ubuntu@…: Permission denied (publickey,gssapi-keyex,gssapi-with-mic).` | Wrong username: the AMI is Amazon Linux. Turn 1 had assumed an Ubuntu image. | `User ec2-user` in `~/.ssh/config`. |
| P2 | 8 | `bash: /home/ec2-user/.local/bin/env: No such file or directory` | The `uv` installer did not write the `env` file the instructions sourced. | `export PATH="$HOME/.local/bin:$PATH"` each session (or once in `~/.bashrc`). |
| P3 | 18 | `No solution found … current Python version (3.9.25) does not satisfy Python>=3.12 … all versions of optimuskg depend on Python>=3.12` | `uv venv` used the system Python 3.9. | Remove the venv; `uv venv .venv-data --python 3.12`; reinstall. |
| P4 | 36 | `warning: could not open directory 'neo4j/import/': Permission denied` on `git add .` | On first start the container took ownership of the mounted folders. | Add `neo4j/data/` and `neo4j/import/` to `.gitignore`. Do **not** `chown` them back. |

### 6.2 A1 — acquire and pin OptimusKG (record A1, §8.1)

| # | turn | symptom | cause | fix |
|---|---|---|---|---|
| F1 | 8 | `!! MD5 mismatch — corrupt/truncated download` at `nodes/gene.parquet`; the run stops after four files | As established by turn 25: in release 2.0 Dataverse publishes a wrong MD5 for every file whose content is unchanged since 1.0. | Script patched (turn 9); the full run uses `--all --allow-checksum-dispute` (turns 17, 22); all disputes adjudicated by `a1_audit_disputes.py` (turns 23–25). |
| F2 | 18 | `a1_pin_okg.py: error: unrecognized arguments: --allow-checksum-dispute` | The box still had the first version. The patched script had been re-presented under the same file name and the user had downloaded it once, before the patch. | Both patched scripts re-issued as `a1_pin_okg_v2.py` and `a1_census_okg_v2.py`, copied onto the real names, confirmed with `--help` and reference MD5s (turn 21, App. D5). |
| F3 | 26 | The census printout scrolls off the terminal | Scrollback limit, not truncation; the output was also in `logs/a1_census.log`. | `less` on the log, `jq` on the JSON (App. D6). |

Gaps in the instructions that were caught before they failed: turn 1 piped output into `logs/`
without creating the folder (fixed at turn 3); turn 1 wrote `cd ~/ReTraceRx` where the directory is
`~/retracerx` (the replies use the right name from turn 9).

### 6.3 A1x — the corrections applied to the guide (record A1x, §8.1)

*Not applicable.* Nothing was run.

### 6.4 A2 — canonical tables, outside sources, join keys (record A2, §8.1)

IDs A2-1 … A2-9 are the status doc's; the chat's second handover numbers the same nine #1–#9.

| ID | turn | symptom | cause | fix | cost |
|---|---|---|---|---|---|
| A2-1 | 5, 15 | `FATAL: could not find a file list in …okg_manifest.json`, after `WARN: unrecognised shape … treating all files as UNKNOWN` | The loaders guessed the layout of A1's files: `files` is an object keyed by path, and the audit stores evidence, not verdicts. | Loaders rewritten to the real layout; a missing audit made fatal (turn 12). The repeat at turn 15 was the old `a2_common.py` still on the box. | Two failed runs, two shape dumps |
| A2-2 | 21 | `ComputeError … "String("CGI")" as null` on the first edge label | A type inferred from 2,000 sample rows was used to decode the whole file; the first rows of `DIS-GEN` have empty `sources` lists. | Fixed-shape decode (turn 22). | One failed run, 1 s |
| A2-5 | 27 | `[FAIL] G5 … 13 undirected labels (census 12)` | The expected value 12 was copied from a sentence in A1's handover; the census array says 13. | G5 reads the census array (turn 32). | One diagnostic script |
| A2-3 | 45 | `ComputeError … "Object({"id": …, "source": …})" as string` | The turn-44 change assumed every label's `xrefs` holds text; genes hold objects. | Shape measured per label (turn 46). | One failed run |
| A2-4 | 47 | `WARN: DIS: xrefs present but not promoted`; M5 shows `via xrefs 0` | The first 2,000 `DIS` rows have no `xrefs`, so the shape could not be proven. | Node labels inventoried in full (turn 48). | One extra cycle |
| A2-6 | 49–50 | `https` listed as a vocabulary in M5 | URL-form cross-references split on the colon. | Vocabulary taken from the URL path (turn 52). | — |
| — | 71 | `FATAL: the two Broad files are different vintages: {'drug': '8/18/2025\t\t\t\t', 'sample': '8/18/2025\t…'}` | Header lines are padded with tabs to the table's width. | `.strip()` (turn 72). | One failed run |
| A2-7 | 75–78 | "Launched drugs: 9,009"; 98.1% and 72.1% | Launched drugs were joined to per-sample rows, multiplying each by its sample count. | Aggregate per compound, assert the row count (turn 78). | One probe run |
| A2-8 | 75–78 | `struct_id pubchem×754`, `cd_id pubchem×753` | Any 2–9 digit number was classed as a PubChem ID. | Class renamed `numeric`, "no vocabulary implied" (turn 78). | Same run |
| A2-9 | 92 | Keyless nodes under-counted (*sandbox*, before any box run) | `umls_cui_xrefs` is null, not an empty list, on a node without `xrefs`, and a length test on null is null. | Null treated as zero. | None on the box |

A2-6, A2-7 and A2-8 are known from the replies; the outputs that showed them are not stored (turns
49, 75). The assistant's summary of the pattern (turn 46): "treating a fact measured on one slice as a fact
about the dataset."

### 6.5 A3 — the graph database (record A3, §8.1)

IDs A3-1 … A3-8 are the project's own failure-log IDs.

| ID | turn | symptom | root cause | fix | cost |
|---|---|---|---|---|---|
| A3-1 | 1→3 | (caught before any run) | Counts hardcoded from prose into the first-draft emitter. | All expectations read from manifests. | none |
| A3-2 | 26 | `[A3][FATAL] could not locate total node count in okg_census.json`, listing the real keys | Totals assumed top-level; they are under `variants.<variant>`. | Variant-keyed lookup (turn 27). | one failed run, seconds |
| A3-3 | 28 | `PermissionError: Permission denied (os error 13): neo4j/import/nodes.csv` after the node estimate | Bind-mounted import dir owned by the container's user. | `sudo chown -R "$(id -u):$(id -g)" neo4j/import; chmod 755 neo4j/import` + writability preflight (turn 29). **Only the import dir** — `neo4j/data` must stay owned by the database. | one failed run |
| A3-4 | 30 | `AttributeError: 'str' object has no attribute 'open'` in `a2_common.sha256_file`, after both CSVs were written | The A3 wrapper passed `str(path)`; A2's helper expects a `Path`. | Pass `Path`; declared fallback (turn 31). Re-run redid the edge pass. | one full emit pass |
| A3-5 | 38 | `Invalid input ']': expected ':'` on `CREATE INDEX rel_relation … FOR ()-[r]-() ON (r.relation)` | Neo4j 5 relationship property indexes require a type. `set -euo pipefail` aborted the script after a successful import; `awaitIndexes`, marker and gate never ran. | Both relationship indexes removed (turn 39). Resume without re-import (constraints are `IF NOT EXISTS`) or simply re-run the script. | script aborted mid-way |
| — | 40 | `[A3][FATAL] missing …/neo4j/import/nodes.csv — run a3_emit_csvs.py first.` | Files existed. The Neo4j image's entrypoint re-chowns its mounted dirs on **every `docker start`**; the start at the end of the aborted run hid them from `ec2-user`. | `chown` again, re-run (turn 41). Script now tells unreadable from missing. | one failed start |
| A3-6 | 52 | `[A3][FATAL] no LCC node table found in the pinned file inventory` + inventory | Discovery looked for `lcc` in the filename; the file is `largest_connected_component_nodes.parquet`. | Ran with `--lcc-nodes <path>`; discovery widened (turn 53). | one failed run, seconds |

### 6.6 A4 — candidate drugs (record A4, §8.1)

IDs A4-1 … A4-5 are the ones the chat wrote into the status document at turn 19.

| ID | turn | what | surfaced as | fix | cost |
|---|---|---|---|---|---|
| A4-1 | 4 | `broad_compounds.parquet`, listed as an A2 output, was not on disk. | `FileNotFoundError` on the first run | Rebuilt from the raw files with the A2 script (turn 10); preflight added (turn 5). | One failed run, and the detour of turns 6–9 |
| A4-4 | 7–9 | The assistant's reconstruction of `a4_broad_join.py` stopped unless there were exactly 7,236 compounds, and overwrote `broad_manifest.json`. | Caught by comparison with the real script before anything ran | Reconstruction discarded. | None on the box |
| A4-3 | 10–11 | The status document called 7,236 the number of compounds; it is the number with any InChIKey. | The real script printed 7,540 | Status line corrected at turn 19; erratum E21. | — |
| A4-2 | 12 | The salt path selected `inchikeys` twice; and after the explode its column would have clashed with the other path's list column. | `DuplicateError`; the second fault was found while fixing the first | Both paths given one layout (turn 13). | One failed run |
| A4-5 | 16 | `empty_as_null=True` was added to `json_path_match`, which has no such argument in the installed Polars. | `TypeError` | Reverted (turn 17). | One failed run of an already-complete step |

The chat's own summary (turn 19, in the status document): A4-3 and A4-4 "are the same 'prose treated
as measurement' root cause biting a *fourth* time".

### 6.7 A5 — the answer list (record A5, §8.1)

IDs A5-1 … A5-3 are the ones the chat wrote into the status document at turn 17.

| ID | turn | what | surfaced as | fix | cost |
|---|---|---|---|---|---|
| A5-1 | 2 | The script read the expected pair count from a manifest key `pairs`; the key is `unique_drug_indication_pairs`. | A stop listing the manifest's real keys (App. C1) | One line (turn 3). | One failed run |
| A5-2 | 4–8 | The paths into `a6_keys.json` were guessed twice: first `repodb_to_okg.drug.reach_n`, then — from the user's paste of the two blocks — `repodb_drug.coverage.…`, without the enclosing `keys` level. | The second guess stopped the second run, listing the file's top-level keys (App. C3). No stop on the first guess is shown. | Paths rewritten (turn 5), then prefixed with `keys` (turn 9). | One failed run visible |
| A5-3 | 10 | The disease-reach gate expected the frozen 719; the join gives 717. | A stop (App. C4) | Whitespace stripped; the gate given a tolerance of 5 and a warning (turn 11); erratum E23 (turn 17). | One failed run; the difference remains |

The chat's own summary (turn 17, in the status document): "the two manifest-key guesses
(A5-1/A5-2) were caught in seconds by the loud `dig()` FATAL that prints the real structure, and
719-vs-717 (A5-3) is the measurement-corrects-prose family a *fifth* time."

### 6.8 A6 — identifier tables and merge rules (record A6, §8.1)

No script stopped and no run was repeated in this chat. The status document nevertheless gained
three failure-log rows at turn 17 (text in App. A7). They are listed here under the IDs it gave
them; what each one was in the chat is in the last column.

| ID | turn | what the status document logs | surfaced as | "fix" as logged | what it was in the chat |
|---|---|---|---|---|---|
| A6-1 | 4–5 | "E18's **69** (LCC∩name-dup scoped) treated as the full same-key population" | "reconciled at run: measured **75**, all in LCC" | Record the difference as E24; build the map on 75. | A count in a successful run that differed from a documented figure. Nothing was changed. |
| A6-2 | 4–13 | "Shallow ratification guard printed `19/49 ... OK` and **skipped 30 groups** with a green pass" | "partial coverage reported as success" | The fourth script; "partial coverage now FATALs". | The assistant read the line this way at turn 5. The guard itself was not changed (§8.5 #7). One more script and one more run. |
| A6-3 | 11 | "(caught, not shipped) "most edges" tiebreak can select an **LCC-island node** across the boundary" | "would point the whitelist at an unreachable node" | "`lcc_member` sorted first; measured moot (all 75 groups in LCC)". | A hazard reasoned out at turn 11. It did not occur in the data. |

The chat's own summary (turn 17, in the status document): "A6 makes it a *sixth* and *seventh*
time, and adds a new lesson." — the two discrepancies "are both prose-treated-as-measurement — but
A6-2 exposes a second failure shape: a **guard that reports partial coverage as success.**"

### 6.9 A7 — leakage filter and holdout (record A7, §8.1)

The IDs are the ones the chat wrote into the status document; two problems got none.

| ID | turn | what | surfaced as | fix | cost |
|---|---|---|---|---|---|
| A7-1 | 6 | The script collapsed the disease nodes and then compared the number of evaluable positives with A5's 3,969, which had been measured without the collapse. | A stop: "evaluable positives = 3,943, expected 3,969 (A5)" (App. C1) | The check is moved before the collapse; the reduced count is reported (turn 7). E26, D34. | One failed run. `removed_edge_ids.csv` had already been written. |
| — | 24 | The reachability script staged two CSV files in the database's import folder; the database could not load them. | "Cannot load from URL 'file:///reach_wl.csv'" (App. C6) | Three commands to run by hand (App. D1); the script's staging step extended (turn 25). The cause given — folder permissions after `chown` — was not confirmed by any output. | One failed run. |
| A8-1 | 26–27 | The bounded path query, one search per drug at up to 4 hops, did not finish. | No output after "at least" five minutes | "Yes — kill it." Deferred to A8 with GDS/WCC (turns 27–29). | No result in this chat. |
| — | 21 | One replacement in the status document did not match. | (tool output not stored; the reply moves on to locate the block) | Redone in two parts. | None. See §8.4. |

The chat's own summary of A7-1 (turn 21, in the status document): "3,969-vs-3,943 is the same
family, but the lesson is about **gate order under a transform**: a number measured *before* a
collapse must not gate the quantity *after* it."

### 6.10 A8 — training triples and reachability (record A8, §8.1)

IDs A8-2 and A8-3 are the ones the chat wrote into the status update at turn 19. A8-1 belongs to
the A7 chat.

| ID | turn | what | surfaced as | fix | cost |
|---|---|---|---|---|---|
| A8-2 | 6 | The how-to's commands recreated the container by `docker stop` followed by `docker run`. A stopped container still owns its name. | "Conflict. The container name "/retracerx-neo4j" is already in use" (App. C3) | `docker rm retracerx-neo4j` between the two (turn 7, App. E1). The database files sit in the mounted folder and are re-attached. | One failed command |
| A8-3 | 14 | `a8_reachability.py` stood in the how-to as an excerpt and, by the log row, "was read as runnable". | The user's question at turn 14 | The complete script (turn 15). | No failed run: the user asked before running it |

The chat's own summary (turn 19): "*Both are the recurring documentation-vs-artifact gap, not data
errors. No A8 measurement was affected.*" It adds that A8-1 "was **avoided** in this run".

### 6.11 A8x — the status document extended (record A8x, §8.1)

*None in this chat.* Nothing was run on the box, and no failed tool call is visible.

Part II carries two failure-log rows of the A8 run (not reprinted; later status: the project doc
has them at lines 716–717):

| ID | what, as carried | fix, as carried |
|---|---|---|
| A8-2 | When the database container was recreated for GDS, `docker run` followed `docker stop` without a `docker rm`, and the old container still owned the name. | `docker rm retracerx-neo4j` between the two; the database files sit in a mounted folder and are re-attached. "A8 how-to §4a corrected." |
| A8-3 | `a8_reachability.py` appeared in the A8 how-to as an excerpt, with its imports, the WCC query, the per-split loop and the writing of the Parquet file left out, "and was read as runnable". It was "caught on review". | The complete script was written. |

The paragraph after the rows calls both "the recurring documentation-vs-artifact gap, not data
errors" and says that A8-1, the failed path search of the A7 chat, was avoided in this run.

### 6.12 Phase B — retrieval (record B, §8.1)

F1 … F10 are this record's labels. The third column gives the entries of the status document
written at turn 133 that cover the failure; its failure log has five entries (B3-1 … B3-4, B4-1).

| # | turn | status doc | what | surfaced as | fix | cost |
|---|---|---|---|---|---|---|
| F1 | 38 | B3-2 | The container has no APOC plugin. | "APOC: MISSING" from the new preamble (App. C7) | F2. | — |
| F2 | 40, 50 | B3-2, E-B5 | With the APOC Core jar 5.26.2 in the plugins folder the server (5.26.28) stops at start: `NoSuchMethodError … ObjectUtils.getIfNull` in `apoc.ApocConfig` (App. C9, C15). | The preamble waits 120 s, then a connection error (App. C8, C13); container "Exited (1)". | After two re-creations of the container: jar 5.26.28 (turn 55). Bolt up at 09:06 (App. C16). | About 50 minutes by the log times (08:15 to 09:06) **[I]** |
| F3 | 48 | (in its §2) | `neo4j/plugins` on the host belongs to the container's user, so the download cannot be written. | "Permission denied", curl error 23 (App. C12) | `sudo chown` on the folder (turn 49). | One failed download |
| F4 | 58 | B3-4, E-B7 | `b3_discover_types.py` writes the `_Meta` properties to JSON; one is a date-time value. | `TypeError: Object of type DateTime is not JSON serializable` (App. C17) | `default=str` (turn 59). | One failed run |
| F5 | 66 | B3-3, E-B8 | `b3_metapath.json` was not on the box. `b3_retrieve.py` fell back to the how-to's four relation names, of which one exists: nine `INTERACTS_WITH` types. | **No error**: "metapath: 9 composite types" and "0 candidate drugs" (App. C21) | The file created by heredoc (turn 71). The fallback stays in the script. | One misleading run; three turns |
| F6 | 80 | B4-1, E-B4 | `b3_discover_types.py` looks for the type table under `data/`; it is under `data/manifest/`. No edge counts, so every edge got specificity 0.5. | A warning line; the specificity column shows two values only (App. C26) | Counts written into `b3_rel_types.json` by a one-off (turn 87). The script is not changed. | One ranking read on flat specificity; four turns to find the file |
| F7 | 100 | — | `jsonschema` is not installed; the schema file named in the snippet does not exist. | `ModuleNotFoundError` (App. C34) | `uv pip install jsonschema`; the schema cut out of the contract document (turn 101). | One failed run |
| F8 | 106 | B3-1 | One time-out in the path search ends `b7_eval.py`; nothing is written. | `TransactionTimedOutClientConfiguration` (App. C37) | try/except per disease (turn 107). | One failed run |
| F9 | 110 | B3-1, E-B9 | At three hops and 30 s, 30 of 134 diseases time out. | 30 warning lines; the run completes (App. C39) | Two hops (turn 115). | One evaluation discarded |
| F10 | 114 | E-B9 | "Option 2" — 27 types, three hops, 90 s — still times out for pneumonic plague. | Time-out after 1 min 34 s (App. C41) | Two hops. | One probe |

The status document's own summary of F9 and F10 (its E-B9): "3-hop metapath explodes on dense
`DIS_GEN` diseases (1,901 with >1,000 gene assocs); times out even at 90s and pathway-only
bridging." On that reading see §8.5 #17 and #18.

### 6.13 Phase C — the agent (record C, §8.1)

Eleven stops and failures, labelled F1–F11 by this record. The status document's own numbers are
given at the end of each row; F5 and F7 have none (§8.6).

| # | what failed, why, and what ended it |
|---|---|
| **F1** | turn 14 → fixed by turn 20. First load of the model: `KeyError: 'qwen3_5'`, then ValueError "model type `qwen3_5` but Transformers does not recognize this architecture". Cause (turn 15): "your pinned `transformers` (4.57.6 from Phase B) predates the `qwen3_5` architecture". Fix: upgrade `transformers` with torch held. Status document: E-C2, failure C1-2. |
| **F2** | turn 16 → 17. `uv pip install -U transformers torch==2.13.0+cu130` (the command of turn 15): "No solution found". Cause: "`+cu130` is a **local version tag** on a wheel that lives on PyTorch's CUDA index". Fix: upgrade `transformers` alone under `--constraint <(uv pip freeze \| grep -i '^torch==')`. Status document: failure C1-3. |
| **F3** | turn 18 → 19. `device_map` "requires `accelerate`". Fix: install `accelerate` under the same constraint. Status document: C1-4. Same paste: "`torch_dtype` is deprecated! Use `dtype` instead!" → hand edit. |
| **F4** | turns 20, 22 → 26–28. lm-format-enforcer cannot import `PreTrainedTokenizerBase` from `transformers.tokenization_utils` (reported, misleadingly, as transformers not installed). Upgrading it does not help: "the current *released* lmfe still hard-codes the old `transformers.tokenization_utils` import path". Way out chosen by the user: xgrammar. Status document: E-C3. |
| **F5** | turns 27–31, again at 35, 41, 47; ended at 51. Files re-delivered by the assistant revert edits the user had made by hand. The assistant edits its own sandbox copies, which never received the edits it had told the user to make on the box (model default, turn 5; `dtype=`, turn 19). First effect: the smoke test of turn 28 runs on `Qwen/Qwen3-8B`. Turn 42 (user): "the wrong model in the config file error persists btw. last two files contain wrong model.  only for logging." Turn 43 promises the fix at the next edit; turn 47 edits the file and does not fix it; turn 48 (user): "Yet again"; turn 51 fixes the default in the file. The `dtype=` edit is lost again at turn 41 (warning in the paste of turn 44) and is not mentioned by either side. Not in the status document. |
| **F6** | turns 40, 46, 50, 52 → 53. The guided JSON is cut off before it closes, four times: at character 6102 (20 candidates, 2048 tokens), 6794 (4096 tokens), 3413 (10 candidates), 260 (one candidate). Root cause (turn 53): "`maxLength: 160` isn't being enforced — **xgrammar constrains structure, types, enums, and `required`, but not string `minLength`/`maxLength`.**" "Every truncation this whole time traces to that one field." Fix: remove the rationale from the guided object. Status document: E-C4, failure C1-1. |
| **F7** | turns 107–115. The first C5 driver assumed how `evaluate` is called (keyword `name`, mode as a ranker property); the harness's real shape — four positional arguments, a `ref` object, rankers built as `(split, device)` — came out through the inspect step and two pastes, before anything ran. The wiring was redesigned three times (turns 113, 115, 121). Not in the status document. |
| **F8** | turns 122–127 → 147. The first harness cell with the agent prints nothing after the model loads and cannot be timed: "the harness reasons **silently in a per‑disease loop with no progress print.**" — ten sequential generations per disease over the whole holdout, on the un-accelerated attention path. "Rough time: (#diseases × ~REASON_TOP_K generations) on the slow fallback = many minutes to hours." Way out: serve the model with vLLM and batch the calls (turns 144–147). Status document: E-C9. |
| **F9** | turns 152–160. The vLLM container exits at once and `--rm` removes it with its logs ("Error response from daemon: No such container: retracerx-vllm"). Cause, found by running it attached: "vllm: error: unrecognized arguments: --guided-decoding-backend xgrammar" — a flag written into the scripts at turns 1 and 147 that the image of 2026-08-04 no longer has. Fix: the user removes the flag. Status document: failure C2-1, E-C5. |
| **F10** | turns 164–166. On that image the request field `guided_json` is ignored and the model answers with its reasoning text ("Thinking Process:"), so nothing parses. Fix (turn 165), by hand: `response_format` with a JSON schema, and `enable_thinking` False. Status document: E-C5. |
| **F11** | turns 172–173. The harness names its per-query CSV by ranker and mode only (`d4_perquery_{ranker}_{mode}.csv`), so a run for another split replaces the earlier rows; the agent's disease_cold rows of turn 166 were lost this way. Fix: several splits in one invocation; the split is a column. Status document: failure C5-1. |

### 6.14 Phase D — baseline and evaluation (record D, §8.1)

F1–F10 are this record's labels, in turn order. The second column gives the entry of the status
document's own failure log or errata where it has one; it logs seven of the ten.

| # | status doc | turn | what | surfaced as | fix | cost |
|---|---|---|---|---|---|---|
| F1 | D1-2, ED5 (the first half only) | 8 | Two paths of D1 did not fit the box: the collapse table is under `data/manifest/`, and the crosswalk's id column is `okg_dis_id`, not `okg_id`. | The user changed the script before pasting the first run and reported the first change only; the second is inferred at turn 71. No failure output was pasted. | Two edits by the user. | Not shown |
| F2 | D1-1, ED2 | 8–13 | D1 read the A8 figure under a key that does not exist; with defaults at both levels the read gave 0. | `(a8 unreachable for split=0)` on both splits; no stop. | A diagnostic script (turn 11); a patch in the reply (turn 13). | One re-run of D1 |
| F3 | D2-1 | 26–29 | The validation carve used `TriplesFactory.split()`, whose parts did not carry the inverse-triple flag. | An assertion in the user's patched script (App. C5), after the sanity pass. | Carve by permutation and `clone_and_exchange_triples` (turn 29). | One failed start |
| F4 | D2-2 | 29–31 | The same reply added `evaluator_kwargs=dict(automatic_memory_optimization=True)`. | "TypeError: Evaluator.__init__() got an unexpected keyword argument" (App. C6). | The line removed (turn 31). | One failed start |
| F5 | D2-3 | 27–44 | The carve snippets replaced the stretch of code that defined `out`; the save step still used it. | "NameError: name 'out' is not defined" after 2 h 52 min of training and the final evaluation (App. C9). The script stopped before disease_cold. | The model recovered from the checkpoint by a heredoc (App. D1); the line put back; the meta file regenerated (App. D2). | The random run's save, its smoke metrics as first measured, and its training log beyond what was pasted |
| F6 | D2-4 | 66–67 | `d2_verify_ranking.py` asserted on `tr.relations_to_ids`, a method. | "TypeError: argument of type 'method' is not iterable" (App. C17). | `assert IND in tr.relation_to_id` (turn 67). | One failed run |
| F7 | D3-1 | 70–71 | `d3_evaluate_kge.py` read the crosswalk column `okg_id` — the same line as in D1 (F1). | `ColumnNotFoundError`, listing the real columns (App. C19). | The column aliased from `okg_dis_id` (turn 71). | One failed run |
| F8 | ED8 | 74–79 | The checksum compared unreachable *pairs* with A8's count of *drugs*. | Three warnings, 22 ≠ 20, 28 ≠ 23, 32 ≠ 16 (App. C21); the run completed. | Checksum on distinct drugs in the rewritten script (turn 79). | None; the same run exposed the starved Stratum A (§8.2) |
| F9 | ED9; "D4/D3-known" | 63–85 | In D3 the map of known-true drugs is one object for all splits of a run and grows with each split's held-out pairs. | Not by any output: stated by the assistant when it wrote the harness (turn 85). | The harness copies the map per split. D3 itself was not changed. | None shown (§8.2) |
| F10 | — | 108 | The harness writes one per-query table per ranker and mode, anew at every run. The second mock run (two splits) replaced the first (random). | Not noticed: the second D7 run has no mock cell and no paired line for random (App. C31); D8 has no mock row for random (App. C32). | None. | The random paired result exists only in the first printout; the status table joins two runs |

The status document's log has two further rows that are not failures of a run: **D5-1** (the first
plan for the negatives, §8.2) and the paragraph on out-of-memory lines (§8.4).

### 6.15 Phase E — deployment and report (record E, §8.1)

| # | turn | step | what happened | cause as the chat gave it | what was done | evidence |
|---|---|---|---|---|---|---|
| F1 | 4 | gate, first run | 33 hard failures. Every path printed begins `/home/ec2-user/` without the repository's folder; the report file was written outside the repository | "That's a single bug from flattening out the `phaseE/` subfolder": the config took as root the folder two levels above itself — right under `phaseE/scripts/`, one too many under `scripts/` | The root is one level up. In the same turn the serve script's place and the image look-up were changed (11 edits, 5 files) | App. C1, E3 |
| F2 | 6 | gate, second run | `[FAIL] APOC jar in plugins bind: []` | "my glob only looked one level deep in `neo4j/plugins` for a lowercase `*apoc*.jar`" — a cause that does not fit what the Phase B documents say of that folder (§8.5 O8) | The check asks the running database instead | App. C2, E4 |
| F3 | 6 | gate, second run | `[FAIL] d7_percell_ci.csv`: not under `artifacts/d7_stats/` | The path was taken from the Phase D status document; the user: `paired_summary.csv` stands for it | Five places are searched; absence only warns when `paired_summary.csv` exists | App. C2, E4. The file is there on 8 August (App. C18) |
| F4 | 16 | `e1_up.sh` | By the user: it "threw up a "Run 'docker COMMAND --help' for more information on a command." error" | Two guesses: containers of the same names were already running; or `docker compose` in its second version is not installed. A trace was asked for and never pasted | **Not resolved.** The healthcheck was run on its own against the running containers (§7.1 DE5) | App. E9 |
| F5 | 18 | healthcheck | `[FAIL] vLLM serves pinned model: []` and `401 Unauthorized` on the chat call | Turn 19: "your running vLLM was started **with an API key**". Turn 21, after two look-ups: the key's default stands in a `${VAR:-default}` form the new resolver did not read, and the model is served as `reasoner`, not under its repository name | The key is sent; the served name is read from the server | App. C6, C7, E10, E11. Healthy at turn 22 (App. C8) |
| F6 | 44 | explorer | A warning that "keeps showing up on terminal": `st.components.v1.html` "will be removed after 2026-06-01" | The installed Streamlit has a newer call for the same thing | `st.iframe` is used when it exists | App. C14, E23 |
| F7 | 48 | explorer | "new e4_ui.py is very slow" | "the app builds a pyvis graph for **every** candidate on **every** rerun", each "a ~700 KB HTML blob with vis.js inlined". Reasoned, not timed | The drawing library from a CDN; the graph page cached; one selector, then (turn 51) an expander per candidate again | App. E25, E26. Whether it became fast is not reported |

No failure of this chat lost data or results. F4 is the one that was walked around, not solved.
