# ReTraceRx — Phase A Status & Completion Record

**Living document.** Updated at the end of every sub-stage. Read alongside
`ReTraceRx_PhaseA_Data_Foundations_HowTo_v2.md` — the how-to says *how*, this says *what is
true now*. Where they disagree, **this document wins** and the how-to is out of date.

| | |
|---|---|
| **Last updated** | end of A8 |
| **Pinned release** | OptimusKG **2.0**, `doi:10.7910/DVN/IYNGEV`, published 2026-05-06, 41 files / 877 MB |
| **Graph variant** | `full` (frozen A1.5); **`filtered` variant now also imported (A3 Step 5)** |
| **Stages complete** | `A0 · A1 · A2 · A3 · A4 · A5 · A6 · A7 · A3 Step 5 · **A8**` |
| **Next** | **Phase A COMPLETE — proceed to Phase D (KGE baseline) / agent eval.** |

### Confidence tags (used throughout)

| tag | meaning |
|---|---|
| **[V]** | Verified — measured by a script in this repo against real data |
| **[I]** | Inferred from verified data, not executed |
| **[U]** | Unverified — depends on work not yet done |

### Update convention

At the end of each sub-stage, edit **§1** (status board), **§3** (decisions), **§4** (facts),
**§5** (artifacts), **§6** (errata), **§7** (open items), **§8** (failure log), **§10**
(changelog). Never delete a superseded row — mark it `SUPERSEDED` with a pointer. The value of
this document is that it records what was believed as well as what is true.

---

## 1. Status board

| stage | state | deliverable | gate |
|---|---|---|---|
| **A0** Environment & Neo4j | ✅ complete | box, venv, Docker, Neo4j container | manual |
| **A1** Acquire & pin OKG | ✅ complete | `okg_manifest.json`, `okg_census.json`, `a1_decisions.json` | drift check, exit non-zero |
| **A1.5** Variant decision | ✅ frozen | `graph_variant = full` | — |
| **A2** Canonicalize | ✅ complete | `canon_nodes.parquet`, `canon_edges/*.parquet`, `a6_keys.json` | `a2_verify_canon.py` G1–G8 |
| **A3** Neo4j load | ✅ complete | Neo4j store (full variant), `a3_lcc_excluded.parquet` | `a3_verify.py` **8/8** |
| **A3 Step 5** filtered re-import | ✅ complete | Neo4j store (filtered variant): 190,531 / **21,733,867** / 87,689,669 props, **50** composite types | `a3_verify.py` **10/10** (incl. G-A3-6/7) |
| **A4** Broad candidate universe | ✅ complete | `candidate_whitelist.parquet`, `drug_targets.parquet`, known-indication annotation | `a4_candidate_universe.py` gate (whitelist 1:1 on `okg_drug_id`, no LCC-excluded leak) |
| **A5** repoDB gold set | ✅ complete | `gold_positives.parquet` (8,390) · `gold_negatives.parquet` (2,212) · `repodb_resolved.parquet` · `a5_circularity.json` (94.5%) | `a5_gold_set.py` + `a5_circularity.py`, manifest-driven gates |
| **A6** Crosswalks | ✅ complete | `drug_xwalk.parquet` (16,766) · `disease_xwalk.parquet` (25,348) · `a6_drug_collapse.parquet` (75) · `a6_disease_collapse.parquet` (21) · `a6_decisions.json` · `a6_coverage.json` | `a6_verify.py` **9/9** + `a6_ratify_drug_collapse.py` **RATIFIED 19/19** |
| **A7** Leakage & holdout | ✅ complete | `removed_edge_ids.csv` (79,949 + `endpoint_key`), frozen holdout bundle, `a7_decisions.json`, `MANIFEST.json` | `a7_verify.py` **10/10** |
| **A8** KGE triples | ✅ **complete** | `kge_triples.tsv` (**21,728,106**), `a8_decisions.json`, `a8_manifest.json`; `a8_unreachable_drugs.parquet` (**6,801**), `candidate_whitelist_reachable.csv` (**1,565**), `a8_reachability.json` | `a8_verify.py` **5/5** + `a8_reachability.py` guards (unreachable ⊇ edgeless; strictly larger) |

**Phase A Definition of Done — current state**

| item | state |
|---|---|
| Neo4j graph up + indexed (leakage-filtered) | ✅ **A3 Step 5** — filtered variant imported & gated 10/10 (all 7 leakage types return zero; no `DRG_DIS__*` survives) |
| Canonical node/edge Parquet with provenance | ✅ A2 |
| Broad whitelist + drug→target mapped | ✅ A4 (`candidate_whitelist.parquet` 1,700 nodes · `drug_targets.parquet` 16,015 edges) |
| Drug & disease crosswalks + coverage stats | ✅ A6 — `drug_xwalk` 16,766 · `disease_xwalk` 25,348; disease reach re-frozen 717/1,462 = 49.0% (E23 resolved) |
| Frozen holdout bundle + logged DOI/checksums | ✅ **A7** — `data/holdout/` bundle + `MANIFEST.json` (dataset_version + graph_variant + split seed + sha256) |
| Release version + per-file sha256 | ✅ A1 |
| Graph variant decision frozen | ✅ A1.5 |
| KGE triples emitted | ✅ **A8** — `kge_triples.tsv` = **21,728,106** (single-orientation, self-loops dropped); verified 5/5 |
| *(new)* Candidate whitelist scoreability | ✅ **A8/D35** — unreachable drugs measured (135/1,700) and dropped → `candidate_whitelist_reachable.csv` (1,565) |

**Phase A Definition of Done: all ✅.**

> ⚠️ **Reconcile the A8 deliverable count.** The pre-A8 board listed A8 as `kge_triples.tsv
> (~21,733,867)`. **21,733,867 is the filtered-edge / join-proof count, not the emitted triple
> count.** The delivered file is **21,728,106**, because D-A8-3 drops the 5,761 self-loops. Both are
> correct at their scope; see §C-1.

---

## 2. Environment state

### Box
- **[V]** g6e.xlarge, Amazon Linux GPU AMI, user `ec2-user`, **30.90 GiB RAM**, 4 worker threads
  visible to the importer, ~135 GB free disk.
- **[V] Elastic IP allocated.** `HostName` in `~/.ssh/config` is **stable**.
  ⚠️ **SUPERSEDES A0/A1 handover note** "public DNS changes on every stop/start — update HostName".
- **[V]** Security group opens **port 22 only**. Neo4j Browser needs an SSH tunnel with
  `LocalForward 7474 localhost:7474` **and** `LocalForward 7687 localhost:7687` (both — the
  browser is served on 7474 but opens its own bolt connection to 7687 from the laptop).
  Connect URL `bolt://localhost:7687`, not `neo4j://`.
- **[V]** Docker 25.0.14, daemon `enabled` at boot and socket-activated, `ec2-user` in the
  `docker` group. ⚠️ **SUPERSEDES** any advice to `systemctl start docker`.

### Python
- **[V]** `.venv-data`, Python **3.12.13** (system 3.9 is too old for `optimuskg`). `uv` at
  `~/.local/bin`; `export PATH="$HOME/.local/bin:$PATH"` every session.
- **[V]** `optimuskg==1.0.0` (client — **not** the graph release), `polars==1.42.1`,
  `pyarrow==25.0.0`, `rdkit==2026.3.3`, `duckdb==1.5.4`, `neo4j==6.2.0` (driver, works against
  server 5.26), `pykeen==1.11.1`, `torch==2.13.0` + CUDA 13, `requests==2.34.2`. Locked in
  `requirements-data.lock`.
- **[I]** Polars 2.0 will change `empty_as_null` default on `str.json_path_match`. Pin
  explicitly in any script that uses it.

### Neo4j
- **[V]** Container `retracerx-neo4j`, image `neo4j:5-community`, server **5.26.28**, auth
  `neo4j`/`retracerx`, heap 4G, page-cache 4G, volumes `<repo>/neo4j/data` and
  `<repo>/neo4j/import`.
- **[V] The heap/page-cache raise to 8G was never needed and the container was not recreated.**
  `neo4j-admin database import` runs **offline with its own off-heap budget**; the real import
  peaked at **549 MiB** and finished in **49 s**. ⚠️ **SUPERSEDES A0's** "how-to wants
  heap/page-cache raised to ~8G before the A3 bulk import". Heap/page-cache matter only for
  Cypher *after* import, and 4G/4G has been sufficient.
- **[V] `NEO4J_AUTH` only sets the password on an empty data volume.** Recreating the container
  against the existing `neo4j/data` will **not** reset it.
- **[V] No restart policy set.** After every EC2 stop/start: `docker start retracerx-neo4j`.
  `docker update --restart unless-stopped` helps, but an explicit `docker stop` still suppresses
  it on the next daemon start.
- **[V] The neo4j entrypoint reclaims `neo4j/import` as uid 7474 on every `docker start`.**
  Before each emit/import cycle: `sudo chown -R "$(id -u):$(id -g)" neo4j/import`.
  **Never chown `neo4j/data`** — the database must own it. Both A3 scripts detect this and
  distinguish "unreadable" from "missing".
- **[V]** Shut down with `docker stop -t 120 retracerx-neo4j`; the 10 s default can kill a
  checkpoint mid-flush. `channel N: open failed` messages afterwards are a browser tab polling a
  dead tunnel, not an error.

### Repo
- **[V]** Public repo cloned over HTTPS. **Push requires a PAT** (Contents: Write) — laptop
  credential manager does not carry over.
- **[V]** `.gitignore` covers `.venv-data/`, `neo4j/data/`, `neo4j/import/`, `data/okg_cache/`,
  `logs/`. The `neo4j/` mounts are container-owned, so `git add .` fails without these.
- **[V]** Session preamble for every stage:
  ```bash
  export PATH="$HOME/.local/bin:$PATH"
  source .venv-data/bin/activate && source scripts/okg_env.sh
  export PYTHONPATH="$PWD/scripts"
  ```

---

## 3. Frozen decisions register

| # | stage | decision | warrant | file |
|---|---|---|---|---|
| D1 | A1 | Pin by **resolved version + per-file sha256**, not DOI | The DOI names a *dataset*; `fetch_metadata()` always resolves `latestVersion`. The dataset silently moved 1.0→2.0 before anything ran. | `okg_manifest.json` |
| D2 | A1 | 27 checksum disputes **recorded, adjudicated benign** — not suppressed | Clean partition: 27 disputed = 0/27 changed since 1.0; 14 verified = 14/14 changed. Two independent tests. | `okg_dispute_audit.json` |
| D3 | A1.5 | `graph_variant = **full**` | Not to "save the 982 edgeless drugs" (that premise was wrong — see E16) but so their exclusion is **counted at A6/A7** rather than vanishing silently. The decision is more correct than its original rationale. | `a1_decisions.json` |
| D4 | A2 | `id` **never renamed**; normalization ships as derived columns | A3's constraint and A7's removed-edge rows key on `id`. The how-to's `id_curie` alias would make the constraint a silent no-op. | `a2_decisions.json` |
| D5 | A2 | Source policy = **verified bytes win**; all labels route to the flat pair | 41 files: 14 verified, 27 disputed-benign, 0 unadjudicated. The dispute never touches canonical output. | `a2_source_policy.json` |
| D6 | A2 | **`endpoint_key`** on every edge, unordered when undirected | Orientation is not safe to assume; all 13 undirected labels are stored exactly once. | `a2_decisions.json` |
| D7 | A2 | Promotion is a **copy, not a move**; `properties_json` retains everything | Nothing is lost; downstream can always re-derive. | — |
| D8 | A2 | Native vs cross-reference keys in **separate columns** | A2 records, A6 decides. | — |
| D9 | A2/A6 | **No MeSH/OMIM/MedDRA/MONDO → UMLS crosswalk** | 86% of unmatched CUIs are absent from OKG entirely. Decisive, measured. | `a6_dis_headroom.json` |
| D10 | A2/A6 | Join keys frozen: Broad→OKG **InChIKey**; repoDB→OKG drug **DrugBank via `source_ids`**; repoDB→OKG disease **`umls_cui`** | Two sources, two drug keys, deliberately. Measured coverage, §4. | `a6_keys.json` |
| D11 | A2 | **drugrepurposing.info dropped** (user decision) | Removes CC BY-SA / ToS / A7-amendment burden; costs only qualitative case-study material. A5 is repoDB alone. | — |
| D12 | A3 | Leakage filter by **re-import**, not delete-in-place | Keeps the anti-join in Polars on `endpoint_key`. Store becomes a pure function of sha256-pinned inputs. Delete-in-place defers the rebuild rather than avoiding it. | `a3_decisions.json` |
| D13 | A3 | **Composite relationship TYPE** `LABEL__RELATION` (57 types) | 57 measured pairs. `relation` alone collapses INDICATION across 3 labels; `label` alone merges INDICATION with CONTRAINDICATION. The pair is the unit of meaning — the leakage surface is 7 pairs. | `a3_decisions.json` |
| D14 | A3 | Shared `Node` label via `GEN;Node`; constraint on `(:Node).id` | One constraint replaces ten; proven enforcing by duplicate-insert probe. | `a3_decisions.json` |
| D15 | A3 | Neo4j carries **no** `properties_json`, provenance, or `description` | Traversal runtime, not a second copy. `properties_json` is the only field that could force `--multiline-fields`. | `a3_decisions.json` |
| D16 | A3 | Query convention: **`-[r]-` by default** | 13 undirected labels stored one-way only; directed patterns silently miss half the graph. | `a3_decisions.json` |
| D17 | A3 | **No relationship property indexes** | Neo4j 5 requires a type; under composite TYPE `r.relation` is constant within a type, so a per-type index is degenerate. Type disjunction is index-backed and better. | `a3_constraints.cypher` |
| D18 | A4 | Whitelist keyed on **`okg_drug_id`**, one node per compound; InChIKey collisions collapsed by a **PROVISIONAL** rule *(most edges > `is_approved` > lowest id)* | Node IDs are globally unique and 1:1 (A2 G2); InChIKey is not (E18). Row order must not decide the representative node. **The rule is A6's to freeze (open rule 1) — A4 applied it provisionally and emitted the 34 Launched-touching collision groups for ratification.** | `a4_manifest.json` (`collapse_rule_status: PROVISIONAL_pending_A6`), `a4_inchikey_collisions.parquet` |
| D19 | A4 | Known-indication set = the graph's own `DRG-DIS/INDICATION` edges (removed at A7), **not** a Broad free-text mapping; Broad `indication`/`disease_area` kept as annotation only | Broad's free text is unkeyed; the keyed set already exists in the graph and A7 captures it. Inference exclusion = **known indications MINUS the holdout set** (getting it backwards zeroes recall). | `broad_known_indications.parquet` |
| D20 | A5 | **Status-conflict rule = Approved wins** | 614 pairs carry >1 trial status; Approved is the strongest evidence a pair is a true positive. Frozen with the conflict count as its warrant. | `a5_decisions.json` |
| D21 | A5 | **Negative class = Terminated + Withdrawn + Suspended** (not Terminated alone) | E7: `status` has four levels; Terminated alone drops 1,235 rows (26.7% of the non-approved set) — real failures missing from the negative class. | `a5_decisions.json` |
| D22 | A5 | A5 **resolves repoDB→OKG for measurement only** (coverage + circularity); crosswalk emission and all collapse rules stay A6 | Keeps A5 scoped. Nothing is collapsed here — the 21 two-node CUIs (open rule 3) are left-joined and flagged, not merged. | `a5_decisions.json` |
| D23 | A6 | **Drug collapse map = the FULL same-key DRG population (75 groups), not E18's 69** | A superset can't silently miss a needed key; the drug InChIKey collapse is consumed by exactly one join (Broad→OKG). E18's 69 is LCC **and** name-duplicate scoped and drops same-key/different-name collisions (E24). All 75 are in the LCC. | `a6_decisions.json`, `a6_drug_collapse.parquet` |
| D24 | A6 | **Ratification = the shipped whitelist is derivable from the frozen map, tested over the LAUNCHED-TOUCHING subset (19 groups)** — not against A4's `chosen` flags | Tests the artifact that shipped, not A4's bookkeeping (whose `chosen`-count 49 is inflated, E25). LCC-aware rule: **`lcc_member` > most edges > `is_approved` > lowest id** — plain "most edges" can pick an island node across the LCC boundary (E16/E17). Result: 19/19 agree; A4's 1,700-node whitelist stands, no re-run. | `a6_decisions.json` (`collapse_rule_status: RATIFIED`) |
| D25 | A6 | **Disease CUI→2-node collapse rule** (the 21 EFO+MONDO CUIs): most edges > prefix EFO>MONDO>other > lowest id | 21 CUIs resolve to 2 DIS nodes; unhandled, A7's holdout double-counts. A6 emits one chosen node per CUI. | `a6_disease_collapse.parquet`, `a6_decisions.json` |
| D26 | A6 | **Salt rule**: match a Broad compound on ANY key in its `inchikeys` list; **no first-14 connectivity-block desalting** | 148 Broad compounds carry >1 key (E13). ChEMBL registers salt forms as separate nodes, so the connectivity block collapses distinct nodes and a 1:1 join duplicates gold pairs. | `a6_decisions.json` |
| D27 | A6 | **E23 ruling: native disease key = the promoted `umls_cui` column ONLY** (`concept_ids` does not count); reach re-frozen at **717/1,462 = 49.0%** | `a6_keys.json`'s 719 counted 2 CUIs via the secondary `concept_ids` field and labelled them native (E23). One clean definition; `umls_cui_xrefs` add 0 net repoDB matches. Immaterial to the ~49% ceiling. | `a6_decisions.json`, `a6_coverage.json` |
| D28 | A6 | **`a1_keycoverage.py` retired** (never run) | Its purpose — coverage of the frozen keys and the 1–3 collapse sets against `canon_nodes` — is now served by `a6_emit_crosswalks.py` + `a6_collapse_rules.py`, which measure directly. Closes the STATUS §7 "decide, don't leave it ambiguous" item. | `a6_decisions.json` |
| D29 | A7 | **Contraindication policy: `DRG-DIS` whole label removed; `DRG-PHE` removed in FULL** (not held-out-only) | E3 governs `DRG-DIS` (the label is entirely leakage). For `DRG-PHE` the held-out-only option is a genuine judgement call but (a) can only be scoped by *drug* — PHE≠DIS, so it does nothing for the disease-cold headline — and (b) held-out-only leaves the type alive, requiring a coordinated relaxation of `a3_emit_csvs.py:load_removed()` + the A3 gate. Full removal is the conservative choice and keeps A3 Step 5 turnkey (50 types). **Contraindication-as-a-factor deferred to an ablation** (vary only `DRG-PHE/CONTRAINDICATION`, read on agent + drug-cold/random). | `a7_decisions.json` |
| D30 | A7 | **Holdout keyed on `(okg_drug_id, okg_disease_id)`**, not `(inchikey, …)`; inchikey/drugbank carried as annotations | E15 (repoDB reaches OKG via DrugBank), E18 (69 InChIKey collisions), 984 keyless Broad compounds. Node IDs are globally unique and 1:1. | `a7_decisions.json` |
| D31 | A7 | **Apply `a6_disease_collapse` (umls_cui → chosen node) BEFORE keying** | The 21 two-node CUIs are un-collapsed in `repodb_resolved.parquet`; keying first double-counts. Verified: it merged exactly 26 duplicate positive pairs, fully attributable to the 21 CUIs. | `a7_decisions.json` |
| D32 | A7 | **Split = headline `disease_cold`; also emit `drug_cold` + `random`; seed `20260727`, `TEST_FRAC 0.20`; temporal DROPPED** | 2.0 is a property-only refresh (DRG-DIS/INDICATION identical across releases) → temporal anti-join returns zero. Cold-split negatives aligned to the same held-out entity set. Seed frozen — never regenerate. | `a7_decisions.json` |
| D33 | A7 | **Inference exclusions:** known indications **MINUS holdout** (D19); OBA via `NOT id STARTS WITH 'OBA'` (E19); LCC-excluded drugs by artifact `a3_lcc_excluded.parquet` (E16, never by degree) | Excluding the holdout too zeroes recall (D19); `id_prefix <> 'OBA'` silently drops 40% of the graph (E19); the 982 have degree 1–63, not 0 (E16). | `a7_decisions.json`, `data/holdout/inference_exclusions/` |
| D34 | A7 | **Evaluable set is POST-collapse (3,943)**; the gate first reproduces A5's **3,969 pre-collapse** to prove the join, then collapses | A5's 3,969 was measured pre-collapse. Gating on 3,969 *after* the collapse would be prose-treated-as-measurement (see A7-1); the correct keyed/deduped set is 3,943. | `a7_decisions.json` |
| **D-A8-1** | A8 | **KGE relation = composite `label__relation`** (e.g. `PWY_GEN__INTERACTS_WITH`), not bare `relation` | Same unit-of-meaning logic as the composite Neo4j TYPE (D13). Bare `relation` merges `INTERACTS_WITH` across `PWY-GEN` (46,977) and `GEN-GEN` (327,924) into one KGE relation. Ratified by GATE B = **50** == A3 Step 5 surviving composite types (bare would be ~33). | `a8_decisions.json` |
| **D-A8-2** | A8 | **Undirected orientation = single** on disk; symmetry handled at training via PyKEEN `create_inverse_triples=True` | 13 undirected labels (E1); `DRG-DIS` already gone. Emitting both orientations at file level double-counts only the undirected labels in loss/metrics. Single-orientation keeps the count clean and gate-able at 21,733,867; the 13 labels + post-filter counts are recorded so the Phase-D config references a frozen fact. | `a8_decisions.json` |
| **D-A8-3** | A8 | **Self-loops = drop from the KGE triples** (kept in the graph & `canon_edges`) | 5,761 self-loops, none in the removed set. A `(h,r,h)` triple is an uninformative free hit that inflates MRR/Hits\@k. Emitted count recorded on **both** sides (21,733,867 → 21,728,106). **Does not reverse A2's keep-in-graph choice** — different artifact. | `a8_decisions.json` |
| **D35** | A8 (**RESOLVED** — was "pending measure") | **Drop DIS-unreachable drugs from the candidate whitelist for eval; KEEP unreachable holdout positives and report as a coverage ceiling** | Measured via GDS WCC: 135/1,700 whitelist unreachable (guaranteed non-answers — leaving them in depresses recall by inflating the denominator); 23/16/20 holdout positives unreachable per split are *unavoidable misses*, a data property, not model failures (removing them would inflate recall the other way). | `a8_reachability.json`, `candidate_whitelist_reachable.csv`, `a8_unreachable_drugs.parquet` |

---

## 4. Measured facts register

Numbers downstream stages depend on. All **[V]** unless tagged.

### Graph shape
| fact | value | source |
|---|---|---|
| nodes / edges (`full`) | **190,531 / 21,813,816** | census, confirmed by Neo4j import |
| nodes / edges (`lcc`) | 189,364 / 21,812,730 | census |
| properties imported to Neo4j (`full`) | 88,009,465 | A3 import |
| properties imported to Neo4j (`filtered`) | **87,689,669** | A3 Step 5 — = 88,009,465 − 79,949×4 props (label/relation/undirected/endpoint_key); reconciles exactly |
| node labels | 10 | census |
| edge labels | **27** | census |
| distinct relations | **36** | census |
| **(label, relation) pairs** | **57** | `a2_integrity.json` — the composite TYPE count |
| undirected labels | **13** | census `directionality` |
| self-loops / duplicate tuples | 5,761 / **0** | A2 M-series |
| leakage surface | **7 pairs / 79,949 edges** | census |
| `DRG-DIS` total | **70,380** = every row in the label | census |
| filtered edge count | **21,733,867** | **[V] confirmed by A3 Step 5 import** (was derived) |
| composite types after full filtering | **50** (57 − 7) | **[V] confirmed by A3 Step 5 gate G-A3-3** |

### Nodes by label
GEN 61,306 · DIS 36,345 · BPO 25,754 · PHE 19,341 · DRG 16,766 · ANA 13,120 · MFN 10,161 ·
CCO 4,052 · PWY 2,805 · EXP 881

### Key coverage (frozen, `a6_keys.json`)
| join | key | reach |
|---|---|---|
| Broad → OKG (drug) | InChIKey | **1,734 / 2,718 Launched = 63.8%** |
| repoDB → OKG (drug) | DrugBank via `source_ids` | **1,905 / 2,381 = 80.0%** |
| repoDB → OKG (disease) | `umls_cui` | ~~**719 / 1,462 = 49.2%**~~ **SUPERSEDED → 717 / 1,462 = 49.0%** ← honest ceiling. **A6 re-froze at 717**: native = promoted `umls_cui` only, `concept_ids` excluded (E23 **RESOLVED**, D27). The old 719 double-counted 2 CUIs via `concept_ids`. |

### Identifier populations
| fact | value |
|---|---|
| DRG prefixes | 92% CHEMBL (15,477) · 7% DrugBank (1,227) · 62 RxNorm |
| DRG with InChIKey | 10,446 nodes / **10,371 distinct keys** (~75 collide) |
| GEN with `symbol` | 61,108 / 61,306 = **99.68%** (HGNC→Ensembl bridge is safe) |
| DIS prefixes | EFO 11,960 · MONDO 11,724 · **OBA 10,997** · ORPHANET 1,637 · OTAR 9 · OBI 4 · NCIT 3 · MP 2 · PATO 2 · OGMS 1 |
| DIS touching a drug | **2,466 (6.8%)** — "36,345 diseases" overstates by ~14× |
| `name` NULL | 4,254 nodes: DRG 2,699 · GEN 1,549 · DIS 4 · PWY 2 |
| `id_prefix` NULL | **76,585 (40%)**: all 15,477 CHEMBL DRG + all 61,108 Ensembl GEN |
| `description` NULL | **all 190,531** |

### LCC-excluded population (A3, `a3_lcc_excluded.parquet`)
| fact | value |
|---|---|
| excluded nodes | **1,167** — DRG 982 · PHE 164 · DIS 15 · EXP 6 |
| edges among them | **1,086**, all internal (zero cross the LCC boundary) |
| components | **430** — sizes {2:364, 3:55, 4:3, 5:6, 6:1, **226:1**} |
| degree range | **1 – 63** (not zero — see E16) |
| the 226-component | 62 RXNORM DRG × 164 MEDDRA PHE, all 574 `ADVERSE_DRUG_REACTION` edges, **0 InChIKeys**, all 62 name-match CHEMBL nodes already in the LCC |
| remaining 429 components | 941 nodes / 512 edges — a **perfect forest** |

### Duplication among LCC drugs (A3)
830 name groups / **1,665 of 15,784 drugs (10.5%)** — 539 keyless · 127 different keys
(salt/stereo) · 95 one key + nulls · **69 same key (true duplicates)**.
**DrugBank duplication: 0** — the repoDB join is 1:1 on the graph side.

### Broad (pinned, `!File_date 8/18/2025`)
22,612 samples / **7,540 compounds** (~3.0 vials each; drug-annotation file is 7,540 rows,
1 per compound) · 2,718 Launched · **7,236 (96.0%) carry any InChIKey** · 18 compounds have no
sample row (no key obtainable) · 148 compounds carry >1 distinct InChIKey (E13).
Of the 2,718 Launched, **2,548 (93.7%) carry a key**; **984 are unscoreable vs OKG** (no OKG node).
⚠️ **SUPERSEDES the earlier "7,236 compounds" line** — 7,236 is the *with-key subset*, not the
compound total (E21).

### A4 whitelist & drug→target (measured, `a4_manifest.json`)
| fact | value | note |
|---|---|---|
| Launched compounds | 2,718 | gate input |
| InChIKey reach (pre-LCC) | 1,734 / 2,718 = 63.8% | frozen in `a6_keys.json` |
| mapped compounds (post-LCC) | **1,713** | 1,734 − 21 LCC-excluded nodes dropped |
| **whitelist nodes** | **1,700** | distinct `okg_drug_id`, after collapsing 34 collision groups |
| LCC-excluded nodes dropped | 21 | of the 982 LCC-excluded DRG, only 21 were Launched-mapped (E22) |
| InChIKey collision groups collapsed | **34** | subset of E18's 69 that touch a Launched compound |
| drug→target edges | **16,015** | Broad HGNC `target` → OKG Ensembl GEN via promoted `symbol` |
| unmatched target symbols | 66 | fall back to `symbol_synonyms`/`obsolete_symbols` before concluding absent |
| GEN `symbol` coverage | 99.68% | bridge is safe |
| **approval-disagreement nodes** | **345 / 1,700 (~20%)** | Broad `Launched` but OKG `is_approved != true` — cross-check, `a4_approval_crosscheck.parquet`, → writeup |

### repoDB (2022 export)
13,558 rows (**per-trial**) / **10,602 unique (drugbank_id, ind_id) pairs** / 2,381 drugs /
1,462 CUIs. Status: Approved 8,931 · Terminated 3,392 · Withdrawn 1,108 · Suspended 127.
Columns: `drug_name, drugbank_id, ind_name, ind_id, NCT, status, phase, DetailedStatus`.

### A5 gold set (measured, `a5_decisions.json` / `a5_manifest.json`)
| fact | value | note |
|---|---|---|
| pairs | **10,602** | == `repodb_manifest.unique_drug_indication_pairs` |
| **positives** | **8,390** | pairs whose `statuses` contains `Approved` |
| **negatives** | **2,212** | Terminated/Withdrawn/Suspended, no Approved (E7) |
| status-conflict pairs | **614** | >1 trial status; **Approved wins** (D20) — all resolve to positive |
| decomposition | 7,776 approved-only · 614 conflict · 2,212 negative | = 10,602 ✓ |
| drug reach (repoDB→OKG) | **1,905 / 2,381 = 80.0%** | reproduced `a6_keys` exactly; DrugBank map 1:1 on graph side (E18) |
| disease reach (repoDB→OKG) | **717 / 1,462 = 49.0%** | A5 native `umls_cui`; a6_keys froze 719 (**E23**) |
| **evaluable positives (pre-collapse)** | **3,969** | distinct OKG `(drug, disease)` pairs where BOTH sides resolve. **⚠️ PRE-collapse — A7 collapses to 3,943 (E26).** |
| CUIs → >1 DIS node (open rule 3) | **21** | left-joined + flagged, **not** collapsed — A6's to freeze (**A7 applies `a6_disease_collapse`, D31**) |

### Circularity (A5, `a5_circularity.json`) — the headline caveat for the writeup
| fact | value |
|---|---|
| evaluable positives tested (pre-collapse) | **3,969** (⚠️ pre-collapse denominator — E26) |
| **already a `DRG-DIS/INDICATION` edge** | **3,752 (94.5%)** |
| **NOT already an edge (independent signal)** | **217 (5.5%)** |
| `sources_direct` on the matched edges | **DRUG_CENTRAL 3,713** (98.9% of matches) · OPEN_TARGETS 1,519 *(lists, so they co-occur)* |

**[V→writeup] Interpretation.** repoDB is DrugCentral-built and OKG `DRG-DIS` carries DrugCentral
IDs, so 94.5% of the gold positives are the graph's own indication edges. **A7 removes those edges
by construction**, so this is not model leakage — but a "novel" recovery of one of the 3,752 is
recovering a fact the graph already held **via the same upstream source**, not independent
validation. **Lead the evaluation writeup with this: only ~217 evaluable positives are genuinely
graph-independent. Do not report raw recovery as if it were.**

### A6 crosswalks & collapse (measured, `a6_coverage.json` / `a6_decisions.json`)
| fact | value | note |
|---|---|---|
| `drug_xwalk` rows | **16,766** | every DRG node; keyed on `okg_drug_id` (unique, 1:1) |
| distinct DrugBank ids in `drug_xwalk` | **6,590** | from `source_ids` by shape `DB#####` (E15); graph-wide, not the 1,905 repoDB∩ figure |
| Broad-annotated drug rows | **3,395** | all phases joined on InChIKey (⊇ the 2,548 keyed-Launched) |
| `disease_xwalk` rows (non-OBA) | **25,348** | = 36,345 − 10,997 OBA, excluded via `NOT id STARTS WITH 'OBA'` (E19) |
| same-InChIKey DRG collision groups | **75** | full same-key population, **all_in_lcc = 75** (0 span the boundary, 0 fully excluded). E18's 69 is LCC∩name-dup scoped (E24) |
| CUIs → 2 DIS nodes (collapsed) | **21** | matches open rule 3; `a6_disease_collapse.parquet` |
| **Launched-touching collision groups** | **19** | the ratification denominator — measured, not 34/49 (E25) |
| drug collapse ratification | **19/19 agree** | whitelist reflects the map (D24); `collapse_rule_status: RATIFIED` |
| disease reach (re-frozen) | **717 / 1,462 = 49.0%** | native `umls_cui` only (D27, E23 resolved) |
| repoDB drug reach (re-verified) | **1,905 / 2,381 = 80.0%** | reproduced exactly by G8 |
| `a6_verify.py` gates | **9/9 PASS** | G1–G9 |

### A7 leakage & holdout (measured, `a7_decisions.json` / `MANIFEST.json`)
| fact | value | note |
|---|---|---|
| leakage edges removed | **79,949** (7 pairs) | 100% coverage of each type at A3 Step 5 |
| `DRG-DIS` removed | **70,380** = whole label | E3 |
| evaluable positives — pre-collapse | **3,969** | reproduces A5 exactly (gate) |
| **evaluable positives — post-collapse** | **3,943** | **−26 duplicate pairs merged** by `a6_disease_collapse` (D31); the keyed set |
| **evaluable negatives** | **1,425** | of 2,212 gold negatives (Term+Withdrawn+Susp). Note 1,425/2,212 = 64% > the 47% positive rate — negatives resolve at a higher rate; base rate in the evaluable set ≠ raw gold ratio |
| headline holdout (`disease_cold`) | **784 pos / 208 neg** | distinct drugs among positives: **466** |
| split `random` | 732 pos / 319 neg | seed `20260727`+0 |
| split `drug_cold` | 916 pos / 323 neg | seed `20260727`+1 |
| split `disease_cold` (headline) | 784 pos / 208 neg | seed `20260727`+2 |
| known indications MINUS holdout | **56,809** | inference exclusion (D33) |
| OBA excluded | **10,997** | `NOT id STARTS WITH 'OBA'` (E19) |
| LCC-excluded drugs excluded | **982** | by artifact `a3_lcc_excluded.parquet` (E16) |

### A3 Step 5 — filtered variant (measured, import + `a3_verify.py` 10/10)
| fact | value | note |
|---|---|---|
| nodes / relationships / properties | 190,531 / **21,733,867** / **87,689,669** | import peaked 549 MiB, 43.8 s |
| composite types | **50** | 57 − 7 leakage pairs |
| all 7 leakage types | **return zero** | G-A3-6; the seven `01N51` "type does not exist" warnings ARE the pass condition |
| `DRG_DIS__*` types surviving | **0** | G-A3-7 (E3) |
| **newly-edgeless drugs (filtered)** | **4,333** | **resolves the `[U]` in §7**; 16,766 → 12,433. Distinct from A1's 982 and A4's 984 (coincident integers, different populations) |
| whitelist drugs edgeless in filtered | **86 / 1,700 (5.1%)** | A8 pre-flight — candidate-coverage ceiling; these can never be *proposed* |
| holdout-positive drugs edgeless (disease-cold) | **13 / 466 (2.8%)** | unavoidable misses → `holdout_positives_unscoreable_drugs.csv`; report as coverage boundary, not model failure |

### A8 KGE triples (measured, `a8_decisions.json` / `a8_manifest.json`, `a8_verify.py` 5/5)
| fact | value | note |
|---|---|---|
| filtered edges (join proof) | **21,733,867** | GATE A; == A3 Step 5 import (anti-join on `endpoint_key`, U+241F) |
| self-loops on filtered set | **5,761** | none are leakage; all survive filtering |
| **emitted triples** | **21,728,106** | = 21,733,867 − 5,761 (D-A8-3); the deliverable |
| distinct composite relations | **50** | GATE B; == A3 Step 5 surviving types (D-A8-1) |
| `DRG_DIS__*` triples | **0** | G3 — E3; Phase D predicts drug–disease from a graph with zero DRG-DIS edges |
| bare-relation triples | **0** | G5 — every relation is composite |

### A8/D35 DIS-reachability (measured, `a8_reachability.json`; GDS 2.13.11 WCC over filtered store)
| fact | value | note |
|---|---|---|
| DIS-unreachable drugs, graph-wide | **6,801** | drug reaches a DIS **iff** its WCC contains a DIS node |
| edgeless (degree-0) drugs | **4,333** | reconciles E27; the *floor* |
| **has edges but no path to any DIS** | **2,468** | = 6,801 − 4,333 — the population the edgeless count silently misses |
| whitelist unreachable | **135 / 1,700** | → clean whitelist **1,565** (`candidate_whitelist_reachable.csv`) |
| holdout-positive drugs unreachable — disease_cold | **23 / 466** | ⊇ the 13 pre-flight edgeless floor |
| holdout-positive drugs unreachable — drug_cold | **16 / 318** | 318 = distinct drugs among 916 drug_cold positives |
| holdout-positive drugs unreachable — random | **20 / 480** | 480 = distinct drugs among 732 random positives |
| GDS projection | **190,532 nodes / 43,467,734 rels** | undirected ~2× stored; +1 node = the `(:_Meta)` marker (E30) |
| guards | unreachable ⊇ edgeless ✓; strictly larger ✓ | 6,801 > 4,333 confirms WCC caught the non-edgeless unreachable set |

### Distinct drugs per split (new — measured at A8)
disease_cold **466** · drug_cold **318** · random **480** (denominators for the per-split
unreachable figures above; positives counts remain 784 / 916 / 732 from D32)

**[V→A8/writeup] "Edgeless" is a floor, not a ceiling.** With `DRG-DIS` entirely gone, a drug now
needs a *path to a DIS node* (drug→gene/pathway/phenotype→disease) to be scoreable. A drug with only
`DRG-DRG` edges is non-edgeless yet still unreachable. 86 / 13 are lower bounds; the sharper
"no-path-to-any-DIS" reachability query is an A8/eval follow-up (§7).

---

## 5. Artifact inventory

### Manifests (`data/manifest/`)
| file | stage | contents |
|---|---|---|
| `okg_manifest.json` | A1 | DOI, `dataset_version`, `releaseTime`, per-file ID/size/MD5/**sha256** |
| `okg_dispute_audit.json` | A1 | all 27 checksum disputes + evidence |
| `okg_census.json` | A1 | schema, per-label counts, **variant-keyed totals**, label×relation census, directionality, leakage surface, ID samples |
| `a1_decisions.json` | A1.5 | `graph_variant`, `source_tables`, rationale, frozen |
| `a2_source_policy.json` | A2 | per-label routing + `property_fields` inventory |
| `a2_decisions.json` | A2 | frozen A2 choices |
| `a2_canon_manifest.json` | A2 | `dataset_version` + `graph_variant` + sha256 of every output |
| `a2_integrity.json` | A2 | gates G1–G8, measurements M1–M5, **`edges_by_label_relation`** |
| `broad_manifest.json` | A2 | both Broad files: URL, filename, `!File_date`, sha256, rows |
| `repodb_manifest.json` | A2 | repoDB: fetch date, sha256, rows, pairs, status counts |
| `a5_key_probe.json` | A2 | every candidate key, Broad ∩ OKG, repoDB ∩ OKG |
| `a6_dis_headroom.json` | A2 | disease-coverage ceiling + no-crosswalk evidence |
| `a6_keys.json` | A2 | **frozen join-key decisions** |
| `a3_decisions.json` | A3 | frozen A3 choices (hand-authored, static) |
| `a3_manifest.json` | A3 | sha256 of every CSV + per-variant expectations |
| `a3_type_table.parquet` | A3 | 57 rows: label, relation, composite type, census count |
| `a3_lcc_excluded.parquet` | A3 | **1,167 rows**: id, label, degree, component_id, component_size |
| `a3_lcc_excluded.json` | A3 | counts, per-label, histogram, method, sha256, drift pins |
| `a4_manifest.json` | A4 | input+output sha256, counts, **`collapse_rule_status: PROVISIONAL_pending_A6`** |
| `a4_inchikey_collisions.parquet` | A4 | 34 Launched-touching collision groups (of E18's 69): inchi_key, id, name, is_approved, degree, chosen |
| `a4_approval_crosscheck.parquet` | A4 | Broad `Launched` × OKG `is_approved` — 345 disagreements |
| `a5_decisions.json` | A5 | status-conflict rule (Approved wins) + 614 count, positive/negative class, reach, evaluable-positive count |
| `a5_manifest.json` | A5 | input+output sha256 + counts (pairs, positives, negatives, conflicts, evaluable positives) |
| `a5_circularity.json` | A5 | overlap of gold positives with `DRG-DIS/INDICATION` (3,752/3,969 = 94.5%) + `sources_direct` share |
| `broad_manifest.json` | A2 (validated A4) | read-only in A4; File_date/sha256 confirmed, **not overwritten** |
| `a6_decisions.json` | A6 | collapse rules 1–5, LCC-aware rule, E23 ruling, ratification denominator (19), `collapse_rule_status: RATIFIED`, `a1_keycoverage` retirement |
| `a6_drug_collapse.parquet` | A6 | **75 groups**: `collision_key`, `chosen_id`, `all_ids`, `n_nodes` — one representative per same-InChIKey group |
| `a6_disease_collapse.parquet` | A6 | **21 CUIs**: `umls_cui`, `chosen_okg_dis_id`, `all_okg_dis_ids`, `n_nodes` |
| `a6_coverage.json` | A6 | reach with denominators: disease 717/1,462, drug 1,905/2,381, Broad Launched, disease-space shape |
| `a6_manifest.json` | A6 | `dataset_version` + `graph_variant` + sha256 of both crosswalks |
| `a3_manifest.json` (filtered) | A3 Step 5 | updated with the `filtered` variant CSV sha256 + per-variant expectations |
| `data/holdout/a7_decisions.json` | A7 | contra policy (D29), holdout key (D30), disease collapse (D31), split+seed (D32), exclusions (D33), evaluable pre/post-collapse (D34), circularity caveat |
| `data/holdout/MANIFEST.json` | A7 | `dataset_version` + `graph_variant` + `split_seed` + per-output sha256; inherits sha256 rows from okg/a2/broad/repodb/a3/a6 manifests |
| `a8_decisions.json` | A8 | D-A8-1/2/3, counts on both sides of each transform, Phase-D inverse-triples note |
| `a8_manifest.json` | A8 | `kge_triples.tsv` sha256 + rows + input shas |

### Data
| path | contents |
|---|---|
| `data/canon/canon_nodes.parquet` | 190,531 rows, 10 labels |
| `data/canon/canon_edges/<LABEL>.parquet` | 27 files, 21,813,816 rows |
| `data/canon/broad_compounds.parquet` | one row per compound (7,540), drug ⋈ sample, keys aggregated — **rebuilt at A4** (A2 output was not persisted; see A4-1) |
| `data/canon/candidate_whitelist.parquet` | 1,700 rows: `okg_drug_id`, name, inchi_key, is_approved, clinical_phase, pert_iname, map_via |
| `data/canon/drug_targets.parquet` | 16,015 rows: pert_iname, inchi_key, hgnc_symbol, okg_gene_id |
| `data/canon/broad_known_indications.parquet` | Broad `indication`/`disease_area`/`moa` — annotation only (D19) |
| `data/gold/repodb_pairs.parquet` | 10,602 pairs: statuses(list), n_trials, phases, resolved_class, status_conflict, ind_id_norm |
| `data/gold/gold_positives.parquet` | 8,390 positive pairs (statuses contains Approved) |
| `data/gold/gold_negatives.parquet` | 2,212 negative pairs (Terminated/Withdrawn/Suspended, no Approved) |
| `data/gold/repodb_resolved.parquet` | pairs annotated with `okg_drug_id` / `okg_dis_id` where they resolve — for A5 circularity + A7 |
| `data/holdout/drug_xwalk.parquet` | 16,766 rows: `okg_drug_id`, `inchi_key`, `drugbank_id`, `broad_pert_iname`, `name` (A6) |
| `data/holdout/disease_xwalk.parquet` | 25,348 rows: `okg_dis_id`, `umls_cui`, `id_prefix`, `name`, `mondo_if_present` (non-OBA; A6) |
| `data/okg_cache/doi_10_7910_DVN_IYNGEV/2.0/` | the pinned 41-file snapshot |
| `neo4j/import/nodes.csv` | 190,531 rows, ~62 B/row |
| `neo4j/import/edges_full.csv` | 21,813,816 rows, ~99 B/row, ~2.16 GB |
| `neo4j/import/edges_filtered.csv` | **21,733,867 rows, ~2.15 GB (A3 Step 5)** |
| `neo4j/import/a3_meta_filtered.cypher` | filtered variant marker |
| `neo4j/data/` | the live store — **now the `filtered` variant (A3 Step 5)** |
| `data/holdout/removed_edge_ids.csv` | **79,949 rows**: `from,to,label,relation,`**`endpoint_key`** (U+241F) |
| `data/holdout/holdout_positives.csv` / `holdout_negatives.csv` | headline `disease_cold`: 784 / 208; keyed `(okg_drug_id, okg_disease_id)` + inchikey/drugbank annotations |
| `data/holdout/splits/{random,drug_cold,disease_cold}_holdout_{positives,negatives}.csv` | all three split assignments (A7) |
| `data/holdout/inference_exclusions/{known_indications_minus_holdout,oba_disease_ids,lcc_excluded_drug_ids}.csv` | 56,809 / 10,997 / 982 (D33) |
| `data/holdout/candidate_whitelist.csv` / `drug_xwalk.csv` / `disease_xwalk.csv` | CSV copies for the frozen bundle |
| `data/holdout/holdout_positives_unscoreable_drugs.csv` | **13 rows** — holdout positives whose drug is edgeless in the filtered graph (A8 pre-flight) |
| `data/kge_triples.tsv` | **21,728,106** rows: `head\trelation\ttail`, no header; relation = composite `label__relation` |
| `data/holdout/a8_unreachable_drugs.parquet` | **6,801** rows: `okg_drug_id` + flags `in_whitelist`, `is_edgeless`, `holdout_{disease_cold,drug_cold,random}` |
| `data/holdout/candidate_whitelist_reachable.csv` | **1,565** rows — whitelist minus the 135 unreachable (D35 hygiene) |
| `data/holdout/a8_reachability.json` | counts per population / per split; guard results; whitelist policy = DROP |

### Scripts
`scripts/okg_env.sh` · `a1_pin_okg.py` · `a1_census_okg.py` · `a1_diag_gene.py` ·
`a1_audit_disputes.py` · `a1_keycoverage.py` *(not yet run)* · `a2_common.py` ·
`a2_source_policy.py` · `a2_canon_nodes.py` · `a2_canon_edges.py` · `a2_verify_canon.py` ·
`a2_diag_undirected.py` · `a2_diag_dis_keys.py` · `a4_broad_join.py` · `a4_candidate_universe.py` · `a5_key_probe.py` ·
`a5_gold_set.py` · `a5_circularity.py` ·
`a6_dis_headroom.py` · `a6_freeze_keys.py` · `a3_common.py` · `a3_emit_csvs.py` ·
`a3_constraints.cypher` · `a3_import.sh` · `a3_verify.py` ·
`a3_lcc_excluded.py` · `a6_collapse_rules.py` · `a6_emit_crosswalks.py` ·
`a6_verify.py` · `a6_ratify_drug_collapse.py` · `a7_leakage_holdout.py` ·
`a7_verify.py` · `a8_edgeless_check.py` · ~~`a1_keycoverage.py`~~ *(retired, D28)*
`a8_emit_kge.py` · `a8_verify.py` · `a8_reachability.py`
*(supersede the STATUS §5 note that `a8_reachability.py` shipped as an "excerpt" — see §C-4; the
complete script is now authored.)*

### Docs
`docs/KNOWN_ISSUES.md` · `docs/HOWTO_ERRATA.md` · `docs/UPSTREAM_ISSUE.md` *(drafted, not filed)*
· `A3_RUNBOOK.md` · `A3_HANDOVER.md` · **this document** ·
`ReTraceRx_PhaseA_Data_Foundations_HowTo_v2.md` · `ReTraceRx_PhaseA_A5_HowTo.md` ·
`ReTraceRx_PhaseA_A6_HowTo.md` · `ReTraceRx_PhaseA_A7_HowTo.md`
`ReTraceRx_PhaseA_A8_HowTo.md` (new).

### Canonical schemas

**Nodes**
```
id              str        VERBATIM. Never rewritten. A3's constraint keys on this.
label           str        GEN/DIS/DRG/BPO/PHE/ANA/MFN/CCO/PWY/EXP
id_prefix/local/norm       derived (DOID_0050890 -> DOID:0050890). NULL for delimiter-free IDs (E19)
name            str|null   promoted — NULL on 4,254 nodes (E19)
description     str|null   promoted — ALWAYS NULL (E4)
inchi_key       str|null   promoted — Broad drug key
umls_cui        str|null   promoted — repoDB disease key
symbol          str|null   promoted — Broad HGNC gene bridge
umls_cui_xrefs  list[str]  CUIs recovered from properties.xrefs
xref_vocabs     list[str]
properties_json str        the WHOLE blob, verbatim
src_file/src_checksum
```

**Edges**
```
from, to         str       VERBATIM, stored orientation preserved
label, relation  str
undirected       bool
endpoint_key     str       unordered when undirected — separator U+241F. A7 anti-joins on THIS
sources_direct   list[str] properties.sources.direct (LIST — there is no provided_by)
sources_indirect list[str] properties.sources.indirect (LIST)
properties_json  str
src_file/src_checksum
```

**Neo4j (A3)** — nodes `id, label, id_prefix, name, inchi_key, umls_cui, symbol` + labels
`<LABEL>;Node`; relationships type `LABEL__RELATION` + properties `label, relation, undirected,
endpoint_key`. Plus one `(:_Meta {singleton:true})` variant marker.

---

## 6. Errata register

Status: **OPEN** (still true, act on it) · **RESOLVED** (explained/closed) · **SUPERSEDED**.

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
| **E21** | **A4** | **OPEN** | **Broad compound count is 7,540, not 7,236.** §4 recorded "7,236 compounds"; that is the count of compounds carrying ≥1 InChIKey (7,236 / 7,540 = 96.0%). The drug-annotation file is **7,540 rows, 1 per compound**. Same *prose-treated-as-measurement* pattern as A2-5 / A3-7. §4 corrected. Does not change any downstream count (all A4 joins key on InChIKey or node id, not the compound total). |
| **E22** | **A4** | **OPEN** | **Three A4 counts are frequently over-read; the whitelist is 1,700 nodes.** (a) The frozen **1,734** InChIKey reach (`a6_keys.json`) is *pre-LCC*; after excluding LCC-outsiders it is 1,713 compounds / 1,700 nodes. (b) The **982** LCC-excluded DRG is the *full* population — only **21** intersect the Launched-mapped set, so A4's anti-join drops 21, not 982. (c) The **984** unscoreable Launched (no OKG node) is a third, distinct integer. Downstream expect **1,700**, not 1,734 / 982 / 984. |
| **E23** | **A5** | **RESOLVED (A6, D27)** | **The frozen disease reach of 719 is not reproducible as a pure native `umls_cui` join — A5 measures 717.** `a6_keys.json` records `reachable_native_and_xrefs = 719`; A5's native `umls_cui` exact match reaches **717 / 1,462**; the −2 was 2 CUIs counted via the secondary `concept_ids` field and mislabelled "native". **A6 ruling (D27): native = the promoted `umls_cui` column ONLY; `concept_ids` does not count. Reach re-frozen at 717 / 1,462 = 49.0%**, verified by `a6_verify.py` G7. |
| **E24** | **A6** | **OPEN** | **E18's "69 same-key groups" is NOT the full same-key population — it is LCC ∩ name-duplicate scoped.** E18 partitioned *830 duplicate-name groups*, so a group sharing an InChIKey but with different names is invisible to it. The full same-key DRG population, measured, is **75** (all in the LCC). The 6-group delta is same-key/different-name collisions the name-first partition never counted. The collapse map is built on the **75** (superset, D23); it is not drift. |
| **E25** | **A6** | **OPEN** | **Three different integers for the Launched-touching collision set — 34 vs 49 vs 19.** STATUS §4 / D18 recorded **34** ("collision groups collapsed"); `a4_inchikey_collisions.parquet` carries **49** `chosen` rows; the directly-measured Launched-touching collision count (Broad Launched keys ∩ same-key groups) is **19**. The ratification denominator is **19**; 34 and 49 are over-reads. Ratification is defined against the shipped whitelist (D24), so this is immaterial to correctness — but `a4_inchikey_collisions.parquet` should be re-audited to explain the 49 (suspected multiple `chosen` rows per group). Same *prose-treated-as-measurement* family as A2-5 / A4-3 / A5-3. |
| **E26** | **A7** | **OPEN** | **A5's evaluable positives (3,969) and the circularity denominator are PRE-collapse.** They were measured on `repodb_resolved.parquet`, which does not collapse the 21 two-node CUIs. A7's `a6_disease_collapse` (D31) merges **26** duplicate `(drug, same-disease-via-two-nodes)` positive pairs, so the operative evaluable set is **3,943**, and the holdout is drawn from 3,943, not 3,969. Immaterial to the circularity *story* (94.5% / ~217), whose denominator should simply be stated as **pre-collapse 3,969**. §4 rows re-labelled. Same *prose-treated-as-measurement* family; caught by the A7 gate (A7-1). |
| **E27** | **A3 Step 5** | **OPEN** | **A FOURTH distinct "unscoreable drug" integer: 4,333.** The three coincident integers were 982 (LCC-excluded), 984 (Broad unscoreable), and the `[U]` newly-edgeless — now measured at **4,333** drugs with zero edges in the *filtered* graph (their only edges were indications). ⚠️ **The D33 inference exclusion removes only the 982 LCC-outsiders — it does NOT cover the 4,333.** So the candidate whitelist (1,700), though clean of LCC-outsiders, still contains **86 drugs that are unscoreable in the filtered graph**, and the disease-cold holdout contains **13 unavoidable-miss positive drugs**. Do not read "LCC exclusion applied" as "all candidates are scoreable". Report 86 / 13 as coverage boundaries. |
| **E28** | A8 | **OPEN** | **The how-to v2 §A8 snippet emits BARE `relation`, which conflates distinct edge types.** `relation` alone merges `INTERACTS_WITH` across `PWY-GEN` (46,977) and `GEN-GEN` (327,924) into one KGE relation — the same collapse D13 rejected for the Neo4j TYPE. Correct emission is composite `label__relation` (D-A8-1), ratified by GATE B = **50** (== A3 Step 5 surviving types); bare would give ~33. Same *prose/convenience-code treated as measurement* family. |
| **E29** | A8 | **OPEN** | **"Edgeless" understates unscoreable by ~57%.** The pre-flight floor was 86 whitelist / 13 disease-cold holdout (degree-0). WCC measures **135** whitelist / **23** disease-cold holdout **unreachable**, because **2,468** drugs graph-wide have edges but no path to any DIS. STATUS §4's "[V→A8/writeup] Edgeless is a floor" correctly anticipated this; A8 measures the exact figures. **The eval whitelist is 1,565, not 1,700**, and the operative unscoreable-in-whitelist count is **135**, not 86. |
| **E30** | A8 | **OPEN** | **The Neo4j / GDS store has 190,532 nodes, not 190,531.** The extra node is the `(:_Meta {singleton:true})` A3 variant marker (D15). Census/`canon_nodes` = 190,531 (canonical); the GDS `'*'` projection includes the marker → 190,532. Both correct at their scope. The marker carries no `DRG` label, so it never enters the unreachable-drug result. Flag so a future reader doesn't read 190,532 as drift. |

### Superseded beliefs (kept deliberately)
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

---

## 7. Open items & inter-stage contracts

### Blocking contracts

**A7 → A3 Step 5 [V, hard] — ✅ SATISFIED (A3 Step 5 imported & gated 10/10).**
- `removed_edge_ids.csv` **must carry `endpoint_key`** alongside `from, to, label, relation`.
  `a3_emit_csvs.py` FATALs without it; there is deliberately no `(from, to)` fallback because it
  under-removes on the 13 undirected labels with no visible symptom. ✅ *carried; A7 gate G3 + A3
  anti-join both verified the U+241F separator.*
- **Copy `endpoint_key` from `canon_edges`; do not rebuild it.** Separator is **U+241F**
  (UTF-8 `E2 90 9F`), not ASCII `\x1f`, not `|`. A wrong separator matches nothing and removes
  zero edges silently. ✅ *copied verbatim; anti-join removed exactly 79,949.*

**✅ RESOLVED (D29) — `DRG-DIS` CONTRAINDICATION conflict**
A3's gate FATALs on partial `DRG-DIS` coverage; the original how-to recommends removing
contraindications "for held-out pairs only". These are incompatible. **Ruling adopted (D29):** A2's
E3 governs — A7 deletes the whole `DRG-DIS` label (all 70,380). For **`DRG-PHE`**, A7 chose **full
removal too** (not held-out-only): held-out-only can only be scoped by *drug* (PHE≠DIS, so it does
nothing for the disease-cold headline) and would require relaxing `a3_emit_csvs.py:load_removed()` +
the A3 gate. **Contraindication-as-a-factor deferred to an ablation** (next iteration). Frozen in
`a7_decisions.json`; A3 Step 5 gated 10/10 with all 7 pairs removed → 50 types.

**A4 / A7 → `a3_lcc_excluded.parquet` [V]**
Anti-join on `id`. **Do not filter on degree** (E16). Do not confuse the three populations:
| population | count | meaning |
|---|---|---|
| A1/A3 LCC-excluded DRG | **982** | outside the largest connected component |
| A4 unscoreable Launched | **984** | Broad compound with no OKG node at all |
| A3 newly-edgeless after filtering | **4,333** | ✅ **measured at A3 Step 5** (was `[U]`) — drugs whose only edges were indications; 16,766 → 12,433. See E27. |
Coincident/near-coincident integers, **four distinct populations**. ⚠️ The D33 inference exclusion
removes the 982; it does NOT cover the 4,333 (E27) — hence 86 whitelist + 13 holdout drugs remain
unscoreable despite passing LCC exclusion.

**A6 open rules — ALL RESOLVED (A6)**
1. ✅ **RESOLVED (D23/D24).** Population is **75** same-key groups, not 69 (E24). A4's provisional rule was **RATIFIED**, not replaced: ratification defined as *whitelist-reflects-map* over the **19** Launched-touching groups (E25), verified **19/19** by `a6_ratify_drug_collapse.py`. Rule is LCC-aware (`lcc_member` first) to prevent island-node selection (E16/E17); moot here as all 75 are in the LCC. `candidate_whitelist.parquet` (1,700) stands, **no A4 re-run**.
2. ✅ **RESOLVED (D26).** Salt rule frozen: match on any key in Broad's `inchikeys` list; **no** first-14 connectivity-block desalting.
3. ✅ **RESOLVED (D25).** 21 CUIs → 2 DIS nodes collapsed by rule (most edges > EFO>MONDO>other > lowest id) → `a6_disease_collapse.parquet`. A7 **must apply this before keying the holdout** (contract below).
4. **[V] 0 OKG DIS nodes carry >1 CUI** — this direction is clean, no rule needed. (Confirmed.)
5. **[V] No DrugBank-side duplication** — confirmed by `a6_verify.py` G2 (0 DrugBank ids → >1 node).

**A4 → A6/A7 [new]**
- **The A4 collapse rule is PROVISIONAL.** `candidate_whitelist.parquet` (1,700 nodes) is only final once A6 ratifies open rule 1. A7's `candidate_whitelist.csv` inherits it.
- **A4's known-indication list is the graph's `DRG-DIS/INDICATION` edges** (removed at A7), not a Broad mapping (D19). A7's inference exclusion must be **known indications MINUS the holdout set**.
- **[V→writeup] Approval cross-check: 345 / 1,700 Launched-mapped nodes (~20%)** disagree with OKG `is_approved`. Measured (`a4_approval_crosscheck.parquet`); state it, don't reconcile silently.

**A7 holdout key [I, recommended change]**
The original how-to keys `holdout_positives.csv` on `(inchikey, okg_disease_id)`. Given E15
(repoDB reaches OKG via DrugBank, not InChIKey), E18 (69 InChIKey collisions) and the 984
keyless Broad compounds, **key the holdout on `(okg_drug_id, okg_disease_id)`** and carry
`inchikey` / `drugbank_id` as annotations. Node IDs are globally unique and 1:1 by construction.

**A5 → A7 [new] — ✅ ALL SATISFIED (A7)**
- **Evaluable positives = 3,969 (pre-collapse) → 3,943 (post-collapse, E26).** A7's holdout is drawn
  from the **3,943**, keyed on `(okg_drug_id, okg_disease_id)` (D30). ✅
- **Negatives = `gold_negatives.parquet` (2,212)** — Term+Withdrawn+Susp (D21); **evaluable = 1,425**. ✅
- **[V] Circularity (94.5%)** — caveat carried into `a7_decisions.json`; the evaluation report must
  not treat recovery of the 3,752 already-edge pairs as independent (~217 graph-independent). ✅
- **⚠️ A7 must apply A6's disease-collapse rule first.** The 21 two-node CUIs (open rule 3) are
  **not** collapsed in `repodb_resolved.parquet`; keying the holdout before applying the rule
  will double-count those pairs. **A6 has now emitted `a6_disease_collapse.parquet`** — A7 joins
  on it (`umls_cui` → `chosen_okg_dis_id`) before keying. `a6_verify.py` G9 confirms every
  repoDB multi-node CUI is covered by the map. ✅ *applied (D31); merged 26 duplicate positive pairs;
  A7 gate G5 confirms 0 collapsed-alternate ids leak into the holdout.*

**A8 open items — ✅ ALL RESOLVED (A8):**
1. ✅ **undirected orientation** → D-A8-2 (single on disk; inverses in PyKEEN, Phase D).
2. ✅ **self-loops** → D-A8-3 (dropped from KGE; kept in graph).
3. ✅ **DIS-reachability + whitelist exclusion (D35)** → GDS WCC: 6,801 graph-wide, **135** whitelist,
   **23/16/20** holdout per split. `a8_reachability.py` guards passed. **A8-1 (bounded-path blow-up)
   avoided** — WCC ran in seconds.
4. ✅ **split-specific unscoreable** → measured per split (23 / 16 / 20).
5. ✅ **whitelist hygiene** → **DROP** declared; `candidate_whitelist_reachable.csv` (1,565) is the
   eval whitelist. **Holdout positives NOT dropped** — kept and reported as ceiling.

**New forward contract → Phase D:**
- **Use `candidate_whitelist_reachable.csv` (1,565), not the 1,700 whitelist,** for the eval
  denominator. The 135 dropped are guaranteed non-answers (D35).
- **Emit inverse triples in the `TriplesFactory` (`create_inverse_triples=True`)**, not by
  duplicating rows on disk (D-A8-2). The 13 undirected labels + counts are in `a8_decisions.json`.
- **KGE triples carry no provenance by design.** `sources_direct/indirect` live in `canon_edges`;
  join back there, never reconstruct from the TSV. And `sources_indirect` is **0% on `ANA-GEN`
  (8.8M) and `DRG-DRG` (1.3M)** — any indirect-provenance weighting silently treats the two largest
  mechanism families as unsourced.
- **Circularity caveat stands (A5):** only **~217 / 3,969 (5.5%)** evaluable positives are
  graph-independent; 94.5% are `DRG-DIS/INDICATION` edges the graph knew via the same DrugCentral
  source. Do not report raw recovery as independent validation.

### Non-blocking
- ✅ **RESOLVED (D28): `a1_keycoverage.py` retired.** Its purpose is now served by
  `a6_collapse_rules.py` + `a6_emit_crosswalks.py`, which close open rules 1–3 and measure
  coverage directly against `canon_nodes.parquet`. The "decide, don't leave it ambiguous" item
  is closed.
- **[U→A6 follow-up] Re-audit `a4_inchikey_collisions.parquet` (E25).** Its `chosen`-row count is
  49 against a true operative set of 19 — suspected multiple `chosen` rows per group. Cosmetic
  (ratification is defined against the whitelist, D24), but add a one-line note so the next reader
  does not re-chase the 19/49/34 discrepancy.
- **[V→writeup] `disease_xwalk` (25,348) still includes ~11 attribute-ontology nodes**
  (PATO, MP, OBI, OGMS). They are immaterial to coverage — they carry no repoDB CUI — but are not
  strictly diseases. A one-line prefix filter would remove them if strictness is wanted; recorded,
  not applied.
- `docs/UPSTREAM_ISSUE.md` drafted, not filed with `mims-harvard/optimuskg`.
- E16–E20 not yet written into `docs/KNOWN_ISSUES.md` / `docs/HOWTO_ERRATA.md`.
- **[V→writeup] Disease coverage is bounded at ~49%** by the graph, not by key mapping (a6_keys
  49.2% / A5 native 49.0%, E23). ~half of repoDB's indications describe conditions OKG does not
  contain. Report as a measured boundary.
- **[V→writeup] Circularity (A5) — MEASURED.** repoDB is DrugCentral-built; OKG `DRG-DIS` carries
  DrugCentral IDs. **3,752 / 3,969 evaluable positives (94.5%) are already a `DRG-DIS/INDICATION`
  edge** (`DRUG_CENTRAL` on 3,713 of them). A7 removes those edges, so it is not model leakage, but
  only **~217 (5.5%)** of evaluable positives are graph-independent. Lead the evaluation writeup with
  this; do not report raw recovery as independent validation. `a5_circularity.json`.
- ✅ **RESOLVED (D27): E23 reconciliation.** A6 ruled native = promoted `umls_cui` only
  (`concept_ids` excluded) and re-froze the reach at **717 / 1,462 = 49.0%**, superseding the 719.
  Verified by `a6_verify.py` G7.
- **[V→writeup] Licensing:** Broad annotations are CC-BY 4.0 but the file's `!Restrictions` says
  non-commercial — a conflict inside Broad's own materials; moot for research. Ship the download
  script, not the file. repoDB is clean CC-BY 4.0. OKG integrates 65 resources under mixed terms.
- **[I] Reconnecting the ADR island** by name is possible but is exactly the fuzzy join D9 ruled
  out. Recorded as an observation, not a plan.

---

## 8. Consolidated failure log

Two root causes recur across every stage. Everything below is one of them.

**(a) Prose treated as measurement.** A number written in a document, then used as a fact.
**(b) A filename, field name, or slice treated as its content.**

| # | stage | what | surfaced as | fix |
|---|---|---|---|---|
| A2-1 | A2 | Guessed A1's JSON shapes (`files` is a dict keyed by relpath) | loud FATAL | read real shapes; missing audit fatal, never "UNKNOWN" |
| A2-2 | A2 | Sample-inferred dtype used as a *decode* dtype | `ComputeError` | decode at A1's fixed shape |
| A2-3 | A2 | Hardcoded ONE `xrefs` shape; GEN's are objects | `ComputeError` | shape measured per label |
| A2-4 | A2 | 2,000-row sample window applied to a 190K-row node file | refusal warning | node labels read in full |
| A2-5 | A2 | `undirected_labels = 12` copied from A1 **prose** | `[FAIL] G5` | G5 reads `census.directionality` |
| A2-6 | A2 | URI scheme `https` reported as a vocabulary | bogus histogram | recover vocab from URL path |
| A2-7 | A2 | Broad Launched joined onto sample-level rows: 2,718 → 9,009 | wrong percentage | aggregate per compound, assert row count |
| A2-8 | A2 | `^\d{2,9}$` classified any number as `pubchem` | false lines | `numeric` = "no vocabulary implied" |
| A2-9 | A2 | `umls_cui_xrefs` NULL not `[]` → keyless nodes dropped | undercount | `fill_null(0)` |
| A3-1 | A3 | Counts hardcoded from prose into the emitter | caught pre-run | all expectations read from manifests |
| A3-2 | A3 | Census totals assumed top-level; really `variants.<variant>` | loud FATAL listing real keys | variant-keyed resolution — safer than the guess |
| A3-3 | A3 | Import dir owned by uid 7474; emit failed after a full node pass | `PermissionError` | writability preflight |
| A3-4 | A3 | `sha256_file` passed `str`; `a2_common` expects `Path` | `AttributeError` after both CSVs written | pass `Path`, declared fallback |
| A3-5 | A3 | Untyped relationship indexes invalid in Neo4j 5 | syntax error aborting constraints | removed entirely (E20) |
| A3-6 | A3 | LCC discovery assumed `lcc` in filename; it is `largest_connected_component` | loud FATAL listing inventory | widened pattern |
| A3-7 | A3 | Estimated "~81 components" assuming a forest | measurement said **430** | — |
| A3-8 | A3 | Hypothesised RxNorm nodes explain E14 | measured 0 InChIKeys | E14 explained by E18 instead |
| A4-1 | A4 | Assumed `broad_compounds.parquet` was on disk from A2; it was not persisted | `FileNotFoundError` at first run | rebuilt from raw sources via `a4_broad_join.py`; added an input preflight naming the fix |
| A4-2 | A4 | Salt-fallback branch projected `inchikeys` twice, and its post-`explode` scalar clashed with the primary branch's list column | `DuplicateError`, then a latent `diagonal`-concat schema clash | one shared branch schema; `inchikeys` used only to explode+join, then dropped |
| A4-3 | A4 | `7,236` (with-key subset) treated as the compound total in §4 | surfaced as 7,540 at run | corrected §4; raised **E21** |
| A4-4 | A4 | (caught, not shipped) a reconstructed `a4_broad_join.py` hard-gated `EXPECT_COMPOUNDS = 7236` | would have false-FATAL'd on the correct 7,540 | used the real A2 script, which prints the count as a diagnostic, not a gate |
| A4-5 | A4 | Pinned `empty_as_null=True` on `json_path_match` per §2 note | `TypeError` — kwarg absent in Polars 1.42.1 | reverted; warning is benign (field is boolean, never empty); needs a Polars bump to pin |
| A5-1 | A5 | Gate read `repodb_manifest['pairs']`; the real key is `unique_drug_indication_pairs` | loud FATAL listing the real manifest keys | read the printed keys, set the path once |
| A5-2 | A5 | `a6_keys` reach path guessed flat (`repodb_to_okg.drug.reach_n`); really nested under a `keys` wrapper (`keys.repodb_drug.coverage.reachable_via_properties`) | two loud FATALs, each listing the real structure | corrected the `dig()` path; no data change |
| A5-3 | A5 | Frozen disease reach 719 assumed reproducible as native `umls_cui`; A5 measures 717 | gate FATAL, then WARN after whitespace-normalization failed to move it | tolerance ≤5 + **E23**; the −2 is a `concept_ids` nuance in `a5_key_probe`, not drift — **resolved at A6 (D27): re-frozen at 717** |
| A6-1 | A6 | E18's **69** (LCC∩name-dup scoped) treated as the full same-key population | reconciled at run: measured **75**, all in LCC | measure the full key population; record the delta as **E24**, not drift; map built on 75 (superset) |
| A6-2 | A6 | Shallow ratification guard printed `19/49 ... OK` and **skipped 30 groups** with a green pass | partial coverage reported as success | `a6_ratify_drug_collapse.py` redefines ratification as *whitelist-reflects-map* over the **measured** operative set (19); partial coverage now FATALs. The "30 unratified" were phantom rows in an inflated denominator (**E25**), not real gaps |
| A6-3 | A6 | (caught, not shipped) "most edges" tiebreak can select an **LCC-island node** across the boundary (E16/E17: island degrees up to 63) | would point the whitelist at an unreachable node | LCC-aware rule: `lcc_member` sorted first; measured moot (all 75 groups in LCC) but the guard stays and `MAP_DEFECT` FATALs before any A4 re-run |
| A7-1 | A7 | Gate asserted evaluable positives **== 3,969** *after* applying the disease collapse; 3,969 is A5's **pre-collapse** number | loud FATAL `3,943 != 3,969` at first run | gate now reproduces 3,969 **pre-collapse** (proves the join), THEN collapses, reports **3,943**, and asserts the −26 is fully attributable to the 21 CUIs' alternate nodes. **E26**; the pre-collapse figure is retained as the join gate |
| A8-1 | A8 | DIS-reachability probed with per-drug bounded `shortestPath((d)-[*1..4]-(:DIS))` ×1,700 | ran >5 min, killed — unreachable drugs force full 4-hop undirected expansion through DIS-GEN/ANA-GEN hubs | switch to **GDS WCC** (component-with-a-DIS test, exact + seconds); bounded K only as a K=2 proxy if GDS absent (D35 / §7) |
| **A8-2** | A8 | GDS container-recreate went `docker stop` → `docker run` with no `docker rm`; the stopped container still owns the name | `Conflict. The container name "/retracerx-neo4j" is already in use` | `docker rm retracerx-neo4j` between stop and run — the DB is safe in the `neo4j/data` bind mount; recreation re-attaches the same filtered store. A8 how-to §4a corrected. |
| **A8-3** | A8 | `a8_reachability.py` shipped in the A8 how-to as an **`(excerpt)`** — imports, the WCC Cypher, per-split loop and parquet freeze elided — and was read as runnable | caught on review (the top comment said "excerpt"; A7 had no GDS lines to inherit) | complete script authored (`scripts/a8_reachability.py`); §C-4 |

*Both are the recurring documentation-vs-artifact gap, not data errors. No A8 measurement was
affected.* `A8-1` (bounded-path blow-up → WCC) remains the substantive A8 lesson and was **avoided**
in this run.

**Pattern worth carrying into A6–A8:** every guard written *before* the first run failed loudly
and specifically, costing minutes. The two analytical estimates (A3-7, A3-8) were only corrected
by measurement, and A4-3/A4-4 are the same "prose treated as measurement" root cause biting a
*fourth* time (12-vs-13, 6,677-vs-10,602, "982 edgeless", now 7,236-vs-7,540). **A5 confirms it
holds under load:** the two manifest-key guesses (A5-1/A5-2) were caught in seconds by the loud
`dig()` FATAL that prints the real structure, and 719-vs-717 (A5-3) is the measurement-corrects-prose
family a *fifth* time. Write the gate first — but gate on the census/file, never on a number copied
from a sentence, and make a wrong path FATAL with the real keys attached.

**A6 makes it a *sixth* and *seventh* time, and adds a new lesson.** The 69-vs-75 (A6-1/E24) and
34-vs-49-vs-19 (A6-2/E25) discrepancies are both prose-treated-as-measurement — but A6-2 exposes a
second failure shape: a **guard that reports partial coverage as success.** The `19/49 ... OK`
line was not wrong about the 19; it was silent about the 30 it never checked. **A gate must fail on
an incomplete denominator, not just on a mismatch within the sample it happened to cover** — measure
the operative population directly and assert full coverage of it. A6-3 reinforces the LCC lesson from
A3: a rule that reasons about "edges" must know which side of the LCC boundary a node sits on.

**A7 makes it an *eighth* time (A7-1/E26), with a sharper variant.** 3,969-vs-3,943 is the same
family, but the lesson is about **gate order under a transform**: a number measured *before* a
collapse must not gate the quantity *after* it. The fix is not to weaken the gate but to split it —
reproduce the pre-transform number as a join proof, apply the transform, then assert the delta is
*fully explained* by the transform (here, the 21 collapsed CUIs). That the gate FATAL'd rather than
silently writing a double-counted holdout is the pattern working as intended: **write the gate first,
gate on the file, and when a transform moves a number, gate both sides of it.** Carrying into A8: the
`undirected`/self-loop decisions are the same shape — a choice that *changes a count*, so record the
count on both sides of the choice.

---

## 9. Run order & next actions

### Immediate next: **A8**

A7 and A3 Step 5 are complete. A8 emits the leakage-filtered KGE triples from the filtered edges.

```
A4  Broad candidate universe    ->  DONE: whitelist (1,700), drug->target (16,015), known-indication annotation
A5  repoDB gold set             ->  DONE: positives (8,390) / negatives (2,212), circularity 94.5% (3,752/3,969 pre-collapse)
A6  Crosswalks + collapse rules ->  DONE: drug_xwalk (16,766), disease_xwalk (25,348), drug collapse (75) RATIFIED 19/19,
                                     disease collapse (21), E23 re-frozen 717/1,462, a6_verify 9/9
A7  Leakage + holdout           ->  DONE: removed_edge_ids.csv (79,949, WITH endpoint_key), frozen bundle, a7_verify 10/10.
                                     evaluable 3,969 pre / 3,943 post-collapse; disease-cold headline 784/208
A3  Step 5 filtered re-import   ->  DONE: 21,733,867 / 50 types, a3_verify 10/10; 4,333 newly-edgeless drugs measured
A8  KGE triples                 ->  NEXT: kge_triples.tsv from filtered edges; anti-join on endpoint_key; expect 21,733,867.
                                     DECIDE undirected orientation (13 labels, E1) + self-loops (5,761)
```

**A7 run order (for reproduction):**
```bash
python scripts/a7_leakage_holdout.py     # removed_edge_ids.csv, holdout bundle, a7_decisions.json, MANIFEST.json
python scripts/a7_verify.py              # G1-G10; exit 1 => do not proceed
python scripts/a8_edgeless_check.py      # cross-checks 4,333; writes whitelist/holdout edgeless counts
```
Expect: pre-collapse positives 3,969, post-collapse 3,943 (−26), negatives 1,425; splits random
732/319, drug_cold 916/323, disease_cold 784/208; exclusions 56,809 / 10,997 / 982; gate **10/10**.
Then edgeless: 4,333 total, whitelist 86/1,700, holdout 13/466.

**A6 run order (for reproduction):**
```bash
python scripts/a6_collapse_rules.py            # drug (75) + disease (21) collapse maps, a6_decisions.json
python scripts/a6_emit_crosswalks.py           # drug_xwalk, disease_xwalk, a6_coverage.json, a6_manifest.json; re-freezes E23 reach
python scripts/a6_ratify_drug_collapse.py      # deep ratification; --allow-a4-rerun enables the last-resort A4 rebuild
python scripts/a6_verify.py                    # G1-G9; exit 1 => do not proceed to A7
```
Expect: 75 same-key groups (all in LCC), 21 two-node CUIs, 19 Launched-touching groups **19/19** ratified,
disease reach **717/1,462**, drug reach **1,905/2,381**, gates **9/9**.

**A5 run order (for reproduction):**
```bash
python scripts/a5_gold_set.py --repodb data/sources/repodb_full.csv   # pairs, pos/neg, coverage, decisions, manifest
python scripts/a5_circularity.py                                      # overlap with DRG-DIS/INDICATION
```
Expect: 10,602 pairs → 8,390 / 2,212, 614 conflicts; drug reach 1,905, disease reach 717 (WARN vs
frozen 719, E23); evaluable positives 3,969; circularity 3,752/3,969 = 94.5%.

**A4 run order (for reproduction):**
```bash
# broad_compounds.parquet is an A2 artifact; rebuild it first if absent (A4-1):
python scripts/a4_broad_join.py \
  --drug   data/sources/repo-drug-annotation-20200324.txt \
  --sample data/sources/repo-sample-annotation-20240610.txt
python scripts/a4_candidate_universe.py     # whitelist, drug_targets, known-indication annotation, gate
```

### A3 Step 5 — ✅ DONE (reproduction)
```bash
sudo chown -R "$(id -u):$(id -g)" neo4j/import
python scripts/a3_emit_csvs.py --removed data/holdout/removed_edge_ids.csv --skip-nodes
bash   scripts/a3_import.sh --variant filtered
```
Delivered **21,733,867** relationships / **50** composite types; gate **10/10** — every leakage type
returns zero, no `DRG_DIS__*` survives. The seven `01N51` "type does not exist" notifications ARE the
G-A3-6 pass condition (a `MATCH` on a now-empty type), not errors. `M-A3-1`: **4,333** newly-edgeless
drugs.

### Re-running earlier stages
See §8 of `A3_HANDOVER.md` and §8 of the A2 handover; both are reproduced in the how-to v2 §11.

---

## 10. Changelog

| date | stage | change |
|---|---|---|
| — | A0 | Environment stood up; Neo4j container created; repo cloned. |
| — | A1 | Release pinned at 2.0 with per-file sha256; 27 checksum disputes adjudicated; census written; A1.5 froze `graph_variant = full`. Errata merged into how-to v1. |
| — | A2 | Canonical graph built and gated; Broad + repoDB pinned; join keys frozen in `a6_keys.json`; E1–E15 raised; crosswalk ruled out on evidence; drugrepurposing.info dropped. |
| **2026-07-23** | **A3** | Full graph imported to Neo4j (190,531 / 21,813,816 / 88,009,465 props) and gated **8/8**. Composite TYPE and re-import frozen. `a3_lcc_excluded.parquet` pinned. **E16–E20 raised; E14 resolved.** A0's Elastic-IP and 8G-heap notes superseded. `DRG-DIS` contraindication conflict surfaced for A7. This status document and how-to **v2** created. |
| **2026-07-25** | **A4** | Broad candidate universe built: `candidate_whitelist.parquet` (**1,700** OKG drug nodes), `drug_targets.parquet` (**16,015** edges via promoted `symbol`, 66 unmatched), known-indication annotation (D19). `broad_compounds.parquet` **rebuilt** (A2 output not persisted, A4-1). Provisional InChIKey-collision collapse rule applied and emitted for A6 (D18, `a4_inchikey_collisions.parquet`, 34 groups). Approval cross-check: **345/1,700 (~20%)** disagree with OKG `is_approved`. **E21 raised** (Broad is 7,540 compounds, not 7,236 — §4 corrected) **and E22** (1,700 whitelist; the 1,734/982/984 integers are distinct and over-read). Failure log A4-1…A4-5 added. |
| **2026-07-27** | **A7 + A3 Step 5** | **Leakage controlled and holdout frozen.** `removed_edge_ids.csv` (**79,949** edges, 7 pairs, WITH `endpoint_key`), holdout bundle keyed `(okg_drug_id, okg_disease_id)` (D30), `a6_disease_collapse` applied before keying (D31, merged 26 dup pairs), splits random/drug_cold/disease_cold with frozen seed `20260727` (D32), inference exclusions 56,809/10,997/982 (D33), `a7_verify` **10/10**. **Contraindication ruling frozen (D29):** DRG-DIS whole label + DRG-PHE full removal; contraindication-as-factor deferred to an ablation. Evaluable positives **3,969 pre-collapse → 3,943 post-collapse** (**E26**), evaluable negatives **1,425**. **A3 Step 5:** filtered variant imported (190,531 / **21,733,867** / 87,689,669 props / **50** types), gated **10/10**; **4,333** newly-edgeless drugs measured (resolves the §7 `[U]`; **E27** — a fourth distinct integer). A8 pre-flight (`a8_edgeless_check.py`): **86/1,700** whitelist and **13/466** holdout-positive drugs unscoreable in the filtered graph. New scripts `a7_leakage_holdout.py`, `a7_verify.py`, `a8_edgeless_check.py`; `ReTraceRx_PhaseA_A7_HowTo.md`. Failure log **A7-1** (3,969 gated post-collapse → fixed). Phase A DoD now all ✅ except A8 (KGE triples). |
| **2026-07-26** | **A6** | Crosswalks emitted and gated **9/9**: `drug_xwalk` (**16,766**; 6,590 DrugBank ids, 3,395 Broad-annotated), `disease_xwalk` (**25,348** non-OBA). Collapse rules frozen: drug **75**-group map (all in LCC), disease **21**-CUI map, salt rule (D23/D25/D26). **Drug rule RATIFIED** via whitelist-reflects-map over the **19** Launched-touching groups (**19/19**), LCC-aware rule (D24); A4's 1,700 whitelist stands, no re-run. **E23 resolved (D27):** disease reach re-frozen **717/1,462 = 49.0%** (native `umls_cui` only). `a1_keycoverage.py` **retired** (D28). New scripts `a6_collapse_rules.py`, `a6_emit_crosswalks.py`, `a6_verify.py`, `a6_ratify_drug_collapse.py`; `ReTraceRx_PhaseA_A6_HowTo.md`. **E24** (69 is LCC∩name-dup, real population 75) and **E25** (Launched-touching set is 19, not 34/49) raised. Failure log A6-1…A6-3 added. A6→A7 contract: apply `a6_disease_collapse` before keying the holdout. |
| **2026-07-25** | **A5** | repoDB gold set built (repoDB alone, D11): **10,602** pairs → **8,390** positives / **2,212** negatives, **614** status-conflict pairs resolved Approved-wins (D20). Negative class = Terminated+Withdrawn+Suspended (D21). Resolved repoDB→OKG for measurement only (D22): drug reach **1,905/2,381 (80.0%)** reproduced exactly, disease reach **717/1,462 (49.0%)**. **Circularity measured: 3,752/3,969 evaluable positives (94.5%) are already `DRG-DIS/INDICATION` edges** (`DRUG_CENTRAL` on 3,713) — only ~217 graph-independent; carried to the writeup. Artifacts: `data/gold/*`, `a5_decisions.json`, `a5_circularity.json`, `a5_manifest.json`; scripts `a5_gold_set.py`, `a5_circularity.py`; `ReTraceRx_PhaseA_A5_HowTo.md`. **E23 raised** (frozen disease reach 719 not reproducible as pure native `umls_cui` = 717; `concept_ids` nuance — A6 to reconcile). Failure log A5-1…A5-3 added. A5→A7 contract recorded. |
| **2026-07-26** | **A8** | **KGE triples emitted and verified.** `kge_triples.tsv` = **21,728,106** (filtered 21,733,867 − 5,761 self-loops), relation = composite `label__relation`, single-orientation; `a8_verify.py` **5/5** (G1–G5); `a8_emit_kge.py`, `a8_decisions.json`, `a8_manifest.json`. **Decisions frozen:** D-A8-1 composite relation (ratified by GATE B = 50 == A3 Step 5 types), D-A8-2 undirected single + PyKEEN inverses deferred to Phase D, D-A8-3 self-loops dropped from KGE (kept in graph). **D35 RESOLVED:** GDS WCC reachability — **6,801** unreachable graph-wide (**4,333** edgeless + **2,468** has-edges-no-path), **135/1,700** whitelist → `candidate_whitelist_reachable.csv` (**1,565**), holdout unreachable **23/16/20** per split; whitelist DROP, holdout positives KEPT-as-ceiling. New scripts `a8_emit_kge.py`, `a8_verify.py`, `a8_reachability.py`; artifacts `a8_unreachable_drugs.parquet`, `a8_reachability.json`; `ReTraceRx_PhaseA_A8_HowTo.md`. **E28–E30 raised**; failure log **A8-2/A8-3**. **Phase A Definition of Done now ALL ✅.** |

### §C — Corrections to earlier points (the separate call-outs)
**C-1 — A8 deliverable count was mislabelled on the status board.** The pre-A8 board listed
`kge_triples.tsv (~21,733,867)`. That figure is the **filtered-edge / anti-join count**, reproduced
exactly by GATE A. The **emitted triple count is 21,728,106** — the self-loop drop (D-A8-3) removes
5,761. Every prior "expect 21,733,867" reference for A8 (STATUS §7/§9, how-to v2 §A8) should read:
*21,733,867 is the join proof; 21,728,106 is the deliverable.* Not a data error — a scope conflation,
now reconciled (§1, §4). *(Same family as A7-1: a count measured before a transform must not label the
quantity after it.)*

**C-2 — the how-to v2 A8 code would have shipped bare relations (E28).** Left unamended, Phase D
would have trained on ~33 conflated relations instead of 50, silently merging pathway→gene and
gene→gene interactions. Corrected to composite at A8 and verified by GATE B/G5. Flagging because the
how-to v2 is otherwise the authoritative "how"; its A8 code block is the one place it is wrong.

**C-3 — the inference-exclusion chain does not yet reach the 135.** A7's D33 excludes the **982**
LCC-outsiders; E27 flagged that it does **not** cover the **4,333** newly-edgeless; A8 now sharpens
this a third step: the operative "guaranteed non-answer" set in the *whitelist* is the **135
unreachable**, of which 86 are edgeless and 49 have edges but no DIS path. **Phase D must exclude the
135 (use `candidate_whitelist_reachable.csv`), not the 86 and not the 982.** Four related integers
— 982 / 984 / 4,333 / 135 — four distinct scopes; do not substitute one for another (cf. E16/E22/E27).

**C-4 — `a8_reachability.py` was published as an excerpt (A8-3).** The A8 how-to's inline script was
labelled `(excerpt)` and elided the WCC Cypher, imports, per-split loop and parquet freeze; it was at
risk of being run as-is. The complete script is now authored and its guards executed (unreachable ⊇
edgeless; strictly larger). No measurement depended on the excerpt.

**C-5 — GDS `gds.graph.drop` emits a benign deprecation, not an error.** GDS 2.13.11 warns that the
`schema` return field of `gds.graph.drop()` is deprecated (`01N03`). The drop still executes and heap
is released. Recorded so it is not mistaken for a failure; no code change required. If silenced later,
switch to the newer projection-management call, but it is cosmetic.

**C-6 — "982 edgeless drugs" lineage, for the record.** The original how-to's "982 edgeless drugs"
was corrected to "982 LCC-outsiders with degree 1–63" at E16. A8 closes the loop: the *actual*
degree-0 population in the **filtered** graph is **4,333** (E27), and the *unscoreable* population
(no DIS path) is **6,801**. The word "edgeless" has now meant three different things across the
project — always attach the scope (LCC / filtered-degree-0 / no-DIS-path).
