# ReTraceRx — Index to the conversation records — Part 2 of 7: every decision — file 2C: hand-offs, smaller choices, notes

**What this file is.** The last file of Part 2 of the index: what each chat promised the later
ones (§9), the smaller design choices in one line each (§10), and notes on the registers of the
status documents (§11). The decision tables themselves are in files 2A and 2B. Part 1
(`RETRACERX_CHATDOC_INDEX_1_START_HERE.md`) explains the project and the words used here.

**Part 2 is in three files.** Section numbers run through all three, so "Part 2 §9" means the
same place wherever it is cited.

| file | sections |
|---|---|
| `RETRACERX_CHATDOC_INDEX_2A_DECISIONS_OVERVIEW_PHASE_A.md` | §1 how to read this part · §2 the decisions that shape everything else · §3 the decisions the user made · §4 Phase A, record by record |
| `RETRACERX_CHATDOC_INDEX_2B_DECISIONS_PHASES_B_TO_E.md` | §5 Phase B · §6 Phase C · §7 Phase D · §8 Phase E |
| `RETRACERX_CHATDOC_INDEX_2C_HANDOFFS_CHOICES_NOTES.md` (this file) | §9 hand-offs and contracts · §10 the smaller design choices · §11 notes on the status documents' registers |

---

## 9. Hand-offs and contracts: what each chat promised the later ones

A "hand-off" is something a chat left for a later step to do or to decide; a "contract" is a
property of its output that a later step relies on. The records list them in §7.3. They are the
fine print of the dependency chain in Part 1 §7. The tables below are those sections, cut by
script; "later status" says whether the later step took the hand-off up. A0 and A1x have no such
section.

### 9.1 A1 → later steps (record A1, §7.2)

| for | what the chat said | turn | later status |
|---|---|---|---|
| A2 | Real columns are `id, label, properties` and `from, to, label, relation, undirected, properties`; the how-to's canonicalization code will fail with a `KeyError`; write A2 against the census. | 1, 17, 37 | A2 built on the real columns and kept `id` verbatim (status doc D4). |
| A2 | Provenance is in `properties.sources.direct` and `.indirect` — lists, not one value. | 1, 39 | Carried as `sources_direct` / `sources_indirect` in the canonical edges. |
| A2, A6 | Always name the columns when reading drug nodes — they carry `mol_file_base64` and `mol_image_base64` blobs (about 2.2 KB per drug). | 7 | — |
| A3 | Corrected CSV headers; the how-to's constraint on `(:Node).id_curie` matches nothing; run the importer inside the container on a stopped database; add a Parquet-to-CSV step. | 39 | See the A3 conversation record. |
| A4 | Broad targets are HGNC symbols; bridge to the graph's Ensembl genes through `properties.symbol`. | 39 | Done at A4: 99.68% of `GEN` nodes carry `symbol`; 16,015 drug→target edges. |
| A4 | The graph already carries approval status; treat Broad's "Launched" as a cross-check. | 39 | Measured at A4: 345 of 1,700 disagree. |
| A4 | Exclude the 982 drugs by an anti-join on `edges.parquet` `from`/`to`; check whether they are isolated or sit in small drug–drug components. | 35, 39 | Status doc E16: they have edges (degree 1–63) and that anti-join "excludes nobody"; the exclusion list is `a3_lcc_excluded.parquet`. |
| A5 | Possible circularity: the graph's `DRG-DIS` edges and repoDB both derive from DrugCentral; measure the overlap. | 37, 39 | Measured at A5: 3,752 of 3,969 evaluable positives (94.5%) are already an indication edge. |
| A6 | Drug key is InChIKey (`properties.inchi_key`); repoDB's DrugBank IDs reach it through UniChem; an untested shortcut through DrugCentral `struct_id`. | 1, 27, 29, 39 | Broad joins by InChIKey (63.8% of Launched compounds). repoDB joins by DrugBank IDs found inside `properties.source_ids` (80.0%) — status doc D10, E15. The `struct_id` shortcut is "dead" (E9). |
| A6 | Disease key is `properties.umls_cui`, not MONDO; no OxO mapping needed "if the coverage is there". | 29, 39 | `umls_cui` only (D9, D10, D27); reach 717 of 1,462 repoDB concepts (49.0%). |
| A6 | InChIKeys may collide across nodes; the first-14-characters fallback needs a collision check. | 29, 39 | 75 same-key groups; no first-14 desalting (D23, D26). |
| A7 | The leakage surface is 7 label/relation pairs, 79,949 edges; removing only `DRG-DIS/INDICATION` leaves 22,348 behind. | 1, 37, 39 | All seven pairs removed (D29); `DRG-DIS` is leakage in its entirety (E3). |
| A7 | Decide `CONTRAINDICATION` explicitly; recommended removing it for held-out pairs only. | 39 | Removed in full for both labels (D29). |
| A7 | Exclude the 10,997 OBA nodes from the candidate diseases; review PATO, MP, OBI. | 29, 37, 39 | OBA excluded by `NOT id STARTS WITH 'OBA'` (D33); about 11 other attribute nodes remain, recorded. |
| A7 | The frozen bundle's `MANIFEST.json` must carry `dataset_version` and `graph_variant`; key on graph disease IDs, not MONDO. | 39 | Done; the holdout is keyed on node IDs (D30). |
| A8 | Join on `from, to, relation`; decide once how to treat undirected labels ("12 of the 27"). | 39 | 13 labels are undirected (E1); the join is on `endpoint_key`; one orientation on disk (D-A8-2). |
| how-to A0 | Heap and page-cache do not govern the offline bulk import. | 39 | Confirmed at A3: the import peaked at 549 MiB. |
| all | `DRG-GEN` is sparse: 20,694 edges across 16,766 drugs — "deserves a reality check". | 39 | — |

### 9.2 A2 → later steps (record A2, §7.3)

| ID | for | content | status at end of chat | later status |
|---|---|---|---|---|
| C1 | A3 | The constraint must key on `id`. `description` is null everywhere — use `name`. All 27 edge files can be read as one table with a `*.parquet` scan. | Stated. | Constraint on `(:Node).id` (D14). `name` itself is null on 4,254 nodes (E19). |
| C2 | A3 | Relationship type: **recommended, not frozen** — a composite of label and relation named like `DRG_DIS__INDICATION`; also ship `label`, `relation`, `undirected`, `endpoint_key` as properties; consider a shared `Node` label; settle delete-in-place versus re-import first; freeze in `a3_decisions.json` with the 57 count as the reason. Full text in App. E1. | Open. | Frozen at A3: re-import (D12), composite type, 57 types (D13), shared `Node` label (D14). |
| C3 | A3 | Queries over undirected labels must not use a directed pattern. | Stated. | D16. |
| C4 | A4 | Candidate universe = Launched compounds reaching OKG by InChIKey (1,734). Gene bridge: Broad's HGNC symbols to OKG genes through `symbol` (99.68%). Use `broad_compounds.parquet`. "Do NOT confuse 984 unscoreable with A1's 982 edgeless drugs". | Stated. | Whitelist is 1,700 nodes (E22). The parquet was not on disk at A4 and was rebuilt (A4-1). |
| C5 | A5 | Collapse rows to pairs before any comparison. Negative class = Terminated **+ Withdrawn + Suspended**. Measure and state the circularity with the graph's own indication edges. | Recommended. | D21; "Approved wins" for mixed pairs (D20); circularity measured at 94.5%. |
| C6 | A6 | Rules owed: (1) about 75 shared InChIKeys; (2) 148 salt-form compounds; (3) 21 CUIs that map to two nodes. (4) No node has more than one CUI — no rule needed. | Open. | All resolved at A6 (D23–D26). |
| C7 | A7 | Anti-join on `endpoint_key`, not (`from`, `to`). `DRG-DIS` goes as a whole label. Removing only `DRG-DIS`/`INDICATION` leaves 22,348 edges. Inherit the SHA-256 rows of `a2_canon_manifest.json`. | Stated. | Applied (D29–D31). |
| C8 | A8 | Decide explicitly whether to emit both orientations of undirected edges and whether to keep self-loops. Do not rely on `sources_indirect`. | Open. | D-A8-2 (single orientation), D-A8-3 (self-loops dropped from the triples only). |
| C9 | A6 | "`a1_keycoverage.py` is the formal gate against `canon_nodes.parquet`." | Not run. | Retired, never run (D28). |
| C10 | A7 | Temporal split: "Treat it as dead; do not implement." | Stated (`KNOWN_ISSUES.md` stamp). | Dropped (D32). |
| C11 | write-up | Report 49.2% disease coverage as a measured boundary; state the circularity; ship the Broad download script, not the file. | Stated. | Carried in the status doc (as 49.0%). |

### 9.3 A3 → later steps (record A3, §7.3 and §7.4)

| ID | contract / ruling | status at end of chat | later status |
|---|---|---|---|
| C1 | A7's `removed_edge_ids.csv` must carry `endpoint_key` (with `from, to, label, relation`), **copied from `canon_edges`, never rebuilt**; separator U+241F. | Open, blocking A3 Step 5. | Satisfied at A7; 79,949 edges removed. |
| C2 | A4's whitelist and A7's inference exclusion must anti-join `a3_lcc_excluded.parquet` on `id`, not filter on degree. | Open. | Applied (A4 dropped 21 nodes; A7 excludes 982). |
| C3 | **`DRG-DIS` contraindication conflict.** A3's gate FATALs on partial `DRG-DIS` removal; how-to v1 recommended removing contraindications for held-out pairs only. Ruling adopted by the assistant: delete the whole `DRG-DIS` label; held-out-only stays possible for `DRG-PHE`. If A7 decides otherwise, `load_removed()` in `a3_emit_csvs.py` must be relaxed in the same commit. | Assistant's judgement call (turn 83), marked for A7 to confirm. | Resolved as D29: `DRG-DIS` whole label **and** `DRG-PHE` removed in full; contraindication-as-a-factor deferred to an ablation. |
| C4 | Key the holdout on `(okg_drug_id, okg_disease_id)` instead of `(inchikey, okg_disease_id)`. | Assistant's inference (turn 83), offered for review. | Adopted as D30. |
| C5 | Inference exclusion must be *known indications minus the holdout set*; the reverse silently zeroes recall. | Noted in how-to v2 (turn 83). | Adopted (D19, D33). |
| C6 | A6 collapse rule should target the 69 same-key duplicate groups; salt handling the 127 different-key groups; no rule needed on the DrugBank side. | Open. | Resolved at A6 — but the full same-key population was measured as **75**, not 69 (E24). |

**Sequence decided for the remaining steps (record A3 §7.4)**

1. **A4** — whitelist (Broad Launched ∩ OKG by InChIKey, minus `a3_lcc_excluded`), drug→target via `symbol`, known indications from the graph's own edges, approval cross-check.
2. **A5** — repoDB gold set (independent of A4): collapse per-trial rows to pairs, status-conflict rule, negatives = Terminated + Withdrawn + Suspended, circularity measurement.
3. **A6** — crosswalks keyed on OKG node id; collapse rules; decide whether to run or retire `a1_keycoverage.py`.
4. **A7** — freeze the contraindication ruling; emit `removed_edge_ids.csv` with `endpoint_key`; splits; frozen bundle.
5. **A3 Step 5** — filtered re-import.
6. **A8** — KGE triples; anti-join on `endpoint_key`; decide the undirected orientation.

### 9.4 A4 → later steps (record A4, §7.3)

| ID | for | content | status at end of chat | later status |
|---|---|---|---|---|
| C1 | A6 | Ratify or replace the provisional collapse rule against `a4_inchikey_collisions.parquet`; "if replaced, re-run A4 so `candidate_whitelist.parquet` agrees." | Open. | Ratified (D24); no re-run. |
| C2 | A6 | The rule for salt forms is still A6's to state. | Open. | D26: match on any key, no desalting — the same as A4's fallback. |
| C3 | A7 | The whitelist enters the frozen bundle as `candidate_whitelist.csv`, keyed on `okg_drug_id` to match a holdout keyed on (`okg_drug_id`, `okg_disease_id`). | Stated. | Done (D30; the bundle). |
| C4 | A7 | Inference exclusion = known indications **minus** the holdout set. | Stated ("A4 records this rule; A7 enforces it"). | D33. |
| C5 | later steps | "Downstream expect **1,700**, not 1,734 / 982 / 984." (E22) | Stated. | For evaluation the whitelist became 1,565 after drugs with no path to any disease were dropped (D35); 86 of the 1,700 have no edges once leakage edges are removed (E27). |
| C6 | write-up | State the 345 of 1,700 approval disagreement; state the 984 Launched compounds with no node as a coverage fact; ship the download script. | Stated. | Carried in the status doc. |
| C7 | — | Retry the 66 unmatched target symbols against `symbol_synonyms` / `obsolete_symbols` "before concluding a gene is absent". | Not done. | The status doc repeats the note; no later step reports doing it **[I]**. |

### 9.5 A5 → later steps (record A5, §7.3)

C3–C5 are the "A5 → A7" contract of App. A4.

| ID | for | content | status at end of chat | later status |
|---|---|---|---|---|
| C1 | A6 | Settle E23: "decide whether `concept_ids` counts as a native key, and re-freeze the reach with one definition." | Open. | D27: the native key is the `umls_cui` column only; reach re-frozen at 717 / 1,462 = 49.0%. |
| C2 | A6 | Freeze a collapse rule for the 21 CUIs on two disease nodes (open rule 3). | Open. | D25; `a6_disease_collapse.parquet`. |
| C3 | A7 | "Evaluable positives = 3,969"; the holdout is drawn from these and keyed on (`okg_drug_id`, `okg_disease_id`). | Stated. | Keyed on node IDs (D30). The 3,969 was reproduced as a check of the join and then collapsed to 3,943, from which the holdout was drawn (E26, D34); the first A7 run stopped on this (A7-1). |
| C4 | A7 | Negatives for scoring are `gold_negatives.parquet` (2,212). | Stated. | 1,425 of them evaluable. |
| C5 | A7 | "A7 must apply A6's disease-collapse rule first", or pairs on the two-node CUIs are counted twice. | Stated. | Applied (D31): 26 duplicate pairs merged. |
| C6 | write-up | Lead with circularity (94.5%; about 217 independent); state the disease coverage as a boundary of about 49%. | Stated. | Carried in the status doc; the 3,969 is labelled "pre-collapse" there (E26). |

### 9.6 A6 → later steps (record A6, §7.3)

C1–C3 are "What A6 hands to A7 (the contract)" in the A6 how-to (App. A3) and the extended point
in the status document (App. A6).

| ID | for | content | status at end of chat | later status |
|---|---|---|---|---|
| C1 | A7 | Apply the disease collapse map (`umls_cui` → `chosen_okg_dis_id`) before keying the holdout; key on (`okg_drug_id`, `okg_disease_id`). | Stated. "`a6_verify.py` G9 confirms every repoDB multi-node CUI is covered by the map." | Applied (D31): 26 duplicate positive pairs merged; A7's gate G5 "confirms 0 collapsed-alternate ids leak into the holdout". |
| C2 | A7 | The two crosswalks, "both keyed on the OKG node id". | Emitted. | CSV copies of both are in A7's frozen bundle. |
| C3 | A7 | `a6_decisions.json` "feeds A7's `MANIFEST.json` alongside the A2/A4/A5 manifests". | Stated (how-to). | Not checked for this record. |
| C4 | A4 / the whitelist | The provisional rule is ratified, so the whitelist of 1,700 nodes stands and A4 is not re-run. If the rule were replaced: "set its status to `REPLACED` and re-run `scripts/a4_candidate_universe.py`". | Ratified 19/19. | The whitelist stands; for evaluation a smaller one (1,565 nodes) is used from A8 on, for an unrelated reason (D35). |
| C5 | a follow-up | "Re-audit `a4_inchikey_collisions.parquet` (E25)" and "add a one-line note so the next reader does not re-chase the 19/49/34 discrepancy." | Open. | Still listed, unchanged, at the end of A8. |
| C6 | write-up | Disease coverage is "bounded at ~49% by the graph, not by mapping (D9)"; the A5 circularity caveat still governs; about 11 non-disease nodes are in `disease_xwalk`. | Stated. | Carried in the status doc. |
| C7 | A7, A8 | "**A gate must fail on an incomplete denominator, not just on a mismatch within the sample it happened to cover**". | Written into the status document's pattern text. | The text continues at A7 ("an *eighth* time"). |

### 9.7 A7 → later steps (record A7, §7.3)

C1–C5 are the block "A8 open items [new]" of the status document (App. A5).

| ID | for | content | status at end of chat | later status |
|---|---|---|---|---|
| C1 | A8 | Decide and record how undirected edges are given to the embedding library: both directions or one. "**13** undirected labels (E1, not 12)". Expect 21,733,867 triples; anti-join on `endpoint_key`. | Open. | One direction on disk; inverses added inside the library (D-A8-2). 21,733,867 filtered edges reproduced. |
| C2 | A8 | Decide whether the 5,761 self-loops are kept. | Open. | Dropped from the triples (D-A8-3): 21,728,106 emitted. |
| C3 | A8 / evaluation | Measure reachability to a disease with GDS/WCC; exclude unreachable drugs from the whitelist (D35); "freeze the excluded-drug id list (⊇ the 86 edgeless) in the eval bundle". | Open; D35 "pending measure". | Done at A8 with GDS 2.13.11: 6,801 drugs unreachable graph-wide, 2,468 of them not edgeless; whitelist 135 of 1,700. |
| C4 | evaluation | The 13 unavoidable misses are for the disease-cold holdout only; repeat for the other splits. | Open. | 23 of 466, 16 of 318 and 20 of 480 drugs unreachable (disease-cold, drug-cold, random). |
| C5 | evaluation | "whitelist hygiene": drop the edgeless drugs or keep and report. | Open (and overtaken by D35 at turn 29). | Dropped; `candidate_whitelist_reachable.csv`, 1,565 rows. |
| C6 | the next iteration | A contraindication ablation: "**Vary only `DRG-PHE/CONTRAINDICATION`**", same holdout, seed and negatives; read it "mainly on the agent, and on drug-cold/random". | Deferred by the user (turn 4). | Still deferred. |
| C7 | Phase D, evaluation | The frozen bundle; "Never regenerate the split"; negatives per split; the circularity caveat written into `a7_decisions.json`. | Delivered. | Used by Phases B, C and D. Phase D takes the per-split holdout negatives as its negative set (D-D18). |
| C8 | write-up | Report 86 / 13 "as coverage boundaries"; negatives 1,425; the 3,969 as a pre-collapse denominator. | Stated. | The edgeless figures are superseded by the reachability figures (E29). |

### 9.8 A8 → later steps (record A8, §7.3)

**Closed here** — the five open items the A7 chat left for A8 (A7 record, §7.3 C1–C5), as the
status update closes them (App. A6):

| # | item | closed by |
|---|---|---|
| 1 | Undirected orientation | D-A8-2 |
| 2 | Self-loops | D-A8-3 |
| 3 | DIS-reachability and whitelist exclusion (D35) | The WCC run of turn 16 |
| 4 | Split-specific unscoreable | The per-split counts 23 / 16 / 20 — unreachable drugs; edgeless drugs were not counted per split |
| 5 | Whitelist hygiene | "**DROP** declared"; the reachable whitelist of 1,565 |

**Created here** (IDs are this record's):

| ID | for | content | status at end of chat | later status |
|---|---|---|---|---|
| C1 | Phase D | Use `candidate_whitelist_reachable.csv` (1,565), not the 1,700, for the evaluation denominator. | Stated (turn 19). | Phase D status doc: rank over the 1,565 only, "never the 1,700 or the 86 or the 982 (Phase A §C-3)". |
| C2 | Phase D | Create inverse triples in PyKEEN's `TriplesFactory`, not by duplicating rows on disk. | Stated. | "inverse triples in-factory (D-D5)". |
| C3 | Phase D | The triples carry no provenance; join back to the edge tables. `sources_indirect` is empty on `ANA-GEN` and `DRG-DRG`. | Stated. | Not looked up. |
| C4 | Phase D, write-up | The circularity caveat of A5: about 217 of 3,969 evaluable positives are independent of the graph. | Stated. | Phase D status doc: "Stratum A (~217 graph-independent) is **primary**". |
| C5 | Whoever merges the status document | Apply the edits of the update file in place (App. A5, "How to use this file"). | Not done in this chat. | The A8x chat produced an appended version instead; the project doc is an in-place merge (§12.3 R1). |
| C6 | How-to v2 | Patch its A8 code block to the composite relation; the assistant offers "that one-block diff". | Offered; not taken up. | E28 still OPEN; how-to v2 unchanged. |
| C7 | Phase C evaluation | Run both systems on the 217 first; test the discordant pairs with McNemar's exact test; only then decide on a larger holdout. Before that: count the distinct drugs among the 217, remove those on unreachable drugs, fix one primary endpoint. | Advice (turn 21); no decision. | Phase C status doc, OB-C8: "do NOT enlarge for disease_cold". Phase D: "`plus_true` Stratum A n = 38/31/24" (§12.3 R14). |

### 9.9 A8x (record A8x, §7.3)

Carried. Text in App. A5.

The five A8 open items of the A7 document, in the order the A7 chat wrote them (A7 record, §7.3
C1–C5):

| # | item | closed by |
|---|---|---|
| 1 | Undirected orientation | D-A8-2 |
| 2 | Self-loops | D-A8-3 |
| 3 | DIS-reachability and whitelist exclusion (D35) | GDS WCC: 6,801 unreachable graph-wide, 135 in the whitelist, 23 / 16 / 20 per split; "WCC ran in seconds" |
| 4 | Split-specific unscoreable | "measured per split (23 / 16 / 20)" |
| 5 | Whitelist hygiene | "**DROP** declared"; the holdout positives are not dropped |

The forward contract for Phase D (IDs are this record's):

| ID | content | later status |
|---|---|---|
| C1 | Use `candidate_whitelist_reachable.csv` (1,565), not the 1,700, for the evaluation denominator. | Phase D status doc: rank over the 1,565 only, "never the 1,700 or the 86 or the 982 (Phase A §C-3)". |
| C2 | Create inverse triples in PyKEEN's `TriplesFactory`, not by duplicating rows on disk. | Phase D status doc: "inverse triples in-factory (D-D5)". |
| C3 | The triples carry no provenance; join back to `canon_edges`. `sources_indirect` is empty on `ANA-GEN` and `DRG-DRG`. | Not looked up. |
| C4 | The circularity caveat of A5 stands: about 217 of 3,969 evaluable positives are independent of the graph. | Phase D status doc: stratify by circularity; "Stratum A (~217 graph-independent) is **primary**". |

### 9.10 Phase B → later phases (record B, §7.3)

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

### 9.11 Phase C → later phases (record C, §7.3)

- **Turn 33 → C5.** "the first real decision is reconciling the agent's `rank()` with the harness signature your preflight printed".
- **Turn 35 → C5.** "**how `split`/`mode` reach it is a C5 decision** … Don't wire it into `evaluate()` yet."
- **Turn 99 → C5.** "confirm the agent ranks over the harness‑provided universe, not its own top‑20 retrieval, or plus_true capability will be capped the same way."
- **Turn 119 (→ OB-C3).** Per-split ranking weights, added by the assistant as a "Companion item": "`random` may warrant restoring KGE weight since it's not at chance there."
- **Turn 139.** Debts of other phases named as conditions: ED9 and ED10-cand (Phase D), OB-3 (Phase B: "Close it … *before* C leans on the retriever at full‑holdout scale").
- **Turn 208 (→ Phase D record).** The addendum proposes three decisions for the Phase D register — D-D24 (the hallucination metric), D-D25 (how the D6 matrix is built; graph-RAG as the fair baseline), D-D26 (the pseudo-score) — and replacement texts for existing lines, among them the metric of record: "`plus_true` Stratum-A adopted as the capability metric for the agent comparison (D6/paired)". The user's adoption of that sentence is not in the chat; turn 220 still lists "Metric‑of‑record ratification" as open.
- **Turn 220.** Left for Phase D at the end of the chat: D5(d) plausibility, deferred by choice; ED3; the stale definition-of-done table; ratification of the metric of record. Left for Phase C: the check of a zero-candidate disease (OB-C6).

### 9.12 Phase D → later phases (record D, §7.3)

C1–C8 are in the status files (their "forward contract" sections); C9 is the reply of turn 117.

| ID | for | content | status at end of chat | later status |
|---|---|---|---|---|
| C1 | D2 (turn 15) | Load the saved sets; the trained model is also Phase B's scoring tool; inverse relations are already in the set. | Met within the chat. | — |
| C2 | D3 (turn 15) | Rank over the 1,565 only; report the A8 ceiling as a cap; stratify by circularity. | Met, with a second candidate mode added. | — |
| C3 | Phase A's record (turn 15) | File ED3 as an erratum against the "23/16/20" wording; add a note on the hyphenated KGE form of the relation. | Queued; not done in this chat. | ED3 still open in the project document (§12.3). |
| C4 | D4 and the report (turn 83) | One candidate mode is to be the metric of record, the other a ceiling. | Open. | See D-D14. |
| C5 | D7 (turn 83) | "No Stratum-A delta may be called significant without D7 bootstrap CIs." | Met for KGE against the mock ranker. | The agent's paired figures were computed in Phase C. |
| C6 | Phase B (turn 115) | The ungrounded ranker needs a name-to-identifier linker; rank-derived pseudo-scores with a caveat; the retrieval-miss bucket. | Stated. | Built in Phases B and C. |
| C7 | Phase C (turn 115) | The agent's ranker into the same schema; then hallucination, plausibility, the matrix, the paired test. "The KGE baseline is the FLOOR." | Stated. | Done in Phase C, except plausibility (deferred there). |
| C8 | before the final matrix (turn 115) | ED9: re-run D3 split by split. ED10-cand: a script on the provenance of 319 and 323. | Both run and read at turns 124–135; not written into any status file. | The project document still lists both as deferred (§12.3). |
| C9 | Phases B and C (turn 117) | The briefing: invariants (one holdout, no held-out pair in retrieval, fixed candidates), disease_cold as the split that matters, the small Stratum A, the linker, per-query retrieval instrumentation, rubric before generation, one pseudo-score convention, the two debts, the undecided metric of record. | A reply only (App. E56). | A document with an item on the 217 positives was attached to the Phase C chat (§8.5 O71). |

### 9.13 Phase E (record E, §7.3)

Phase E feeds no later phase. These are what the chat leaves for the user's own finishing of the
submission, or for a next iteration.

| # | what | for | where |
|---|---|---|---|
| C1 | The session preamble of Phase E and `serve_env.sh`: "the session contract E2 onward assumes" | anyone running the demo | App. A2 |
| C2 | The README's run order by phase and its two preambles | anyone re-running the project | App. A7 |
| C3 | Five references to complete before submission | the report | App. A6 |
| C4 | Counts of Phase A to cross-check: nodes and edges, 70,380, ~217, 1,565 — they stand in the report, the README and both diagrams | the user | turns 65, 67, 73, 77, 79 |
| C5 | The origin and licence of the graph: is OptimusKG "PrimeKG-derived"? | the README's attribution line; the related-work rows | turns 68–71, 79 |
| C6 | The wording on 3-hop retrieval for the report's limitations and the README's roadmap | the user | App. E46 |
| C7 | Which simple diagram the README embeds: the file of turn 77 or the cleaned copy of turn 87 | the user | turn 87 |
| C8 | The three-part structure and its markdown | the user's own copy of the report | App. E41–E43 |
| C9 | A `NOTICE` file with the upstream sources | the repository | README, last section but one |
| C10 | The demo: a screen recording; nine diseases from the picker, two of them with the contrast | the user | §6.5; turns 53, 64 |
| C11 | Six criteria of the user's table that the report does not report: two set aside by the user, four parked | a next iteration | §7.4 |

---

## 10. The smaller design choices, one line each

Below the level of a frozen decision every record lists the design choices that are written into
a script or a reply (§7.2 of each record). They are given here in one line each — the choice and
the turn or place — so that none is lost from view; the reason for each is in the record. Lines of
the Phase C record are cut after about 220 characters ("…"). A0, A1, A1x and A8x have no such
list.

### 10.1 A2 (record A2, §7.2)

- A2 "canonicalizes; it does not edit the graph": no de-duplication (none exist), self-loops kept, no re-orientation, no leakage removal, no OBA exclusion, no merging of key columns (turn 1, 27, 56)
- Provenance as two list columns, `sources_direct` and `sources_indirect` (turn 1)
- One output file per edge label, built in 27 passes over `edges.parquet` (turn 1, 14)
- Decode only what is needed, at a fixed shape; the sampled inventory decides whether a field is present, never its type (turn 14, 22)
- Gates read the census file; G5 compares the label set with the census array (turn 32)
- The shape of `xrefs` is measured per label; a shape that cannot be proven is not promoted, with a warning (turn 46)
- Node labels are inventoried over every row; edges over 2,000 (turn 48)
- For URL-form cross-references the vocabulary is read from the path; CUIs are never taken from URLs (turn 52)
- A missing dispute audit is fatal; `source_tables` entries are matched by exact relative path (turn 1, 12)
- Broad and repoDB are pinned by SHA-256 plus their own date (`!File_date`; fetch date), in manifests beside `okg_manifest.json` (turn 64, 70)
- The Broad join stops if the two files' `!File_date` differ (turn 70, 86)
- `broad_compounds.parquet` has one row per compound; `inchi_key` is left empty when a compound has more than one key, with all keys kept in `inchikeys` (turn 86)
- `a6_keys.json` is generated from the two probe files, not typed by hand (turn 96)
- Diagnostics are separate read-only scripts (turn 30, 38)
- `KNOWN_ISSUES.md` is extended, not rewritten (turn 106)

### 10.2 A3 (record A3, §7.2)

- `graph_variant` is read from `a1_decisions.json`, never assumed (turn 13, 27)
- Node properties loaded: `id, label, id_prefix, name, inchi_key, umls_cui, symbol` (turn 15)
- Relationship properties loaded: `label, relation, undirected, endpoint_key` (turn 13, 15)
- Declared transformation: CR/LF/TAB in node `name` flattened to a space in `nodes.csv` only (turn 15)
- `nodes.csv` emitted once; `edges_full.csv` and `edges_filtered.csv` both kept (turn 13)
- `(:_Meta {singleton:true})` variant marker, without the `:Node` label (turn 13, 15)
- `--variant` is mandatory on `a3_import.sh` (turn 15)
- Missing `endpoint_key` in the removed set is a hard FATAL (turn 13, 15)
- Removed set must lie inside the census leakage surface; every key must match an edge; **partial `DRG-DIS` coverage is FATAL**, partial coverage elsewhere is a warning (turn 15)
- `a3_lcc_excluded.py` uses the release's own LCC node file; local recomputation only behind `--compute-lcc`, recorded as a different method (turn 49)
- Drift gate on the LCC-excluded counts (turn 49)
- Disk guard before each CSV is written: bytes-per-row measured on a 10,000-row sample, free space must be ≥ 3× the estimate (`--headroom-factor`) (turn 13, 15)
- No guessing of manifest layouts: every lookup goes through `pick()`, which exits listing the keys actually present (turn 13, 15)
- All output of `a3_import.sh` is also written to `logs/` (turn 15)

### 10.3 A4 (record A4, §7.2)

- A4 reads only finished A2 and A3 outputs; it never joins the raw Broad files itself (turn 1, 5)
- Nodes outside the LCC are removed by anti-join against A3's file, on `id` — never by a degree filter (turn 1)
- Compounds with several InChIKeys are matched on **any** of their keys (the "salt fallback") (turn 1, 19, 21)
- The gate is written first: Launched count, gene-symbol coverage, one row per node, no LCC-excluded node (turn 1)
- The approval disagreement is measured and stated; the whitelist stays Broad-defined (turn 1, 21)
- Every colliding node is written to a report with the chosen one flagged (turn 1)
- The drug→target table covers every Broad compound and keeps symbols that found no gene (turn 1)
- A missing Broad table stops the script with the command that rebuilds it (turn 5)
- Use the real A2 join script; discard the reconstruction; leave `broad_manifest.json` untouched (turn 9, 11)
- Fix the warnings that can be fixed without changing results; leave the rest; do not upgrade Polars for it (turn 15, 17)
- Neo4j is not needed; the container "should stay stopped, not running" (turn 3)
- In both documents, inconsistencies with earlier points are written as **separate, numbered points**, and the earlier text is kept (turn 19, 21)
- "Ship the download script, not the file" (turn 1)

### 10.4 A5 (record A5, §7.2)

- Every expected number is read from a manifest file; none is typed into a script (turn 1)
- A wrong key path stops the script and prints the keys that are there (`dig()`) (turn 1)
- DrugBank IDs are taken from `source_ids` by their shape; other elements of the list are ignored (turn 1)
- The script stops if one DrugBank ID is found on two drug nodes (turn 1)
- Diseases are joined on the `umls_cui` column alone (turn 1)
- The 21 CUIs on two nodes are counted and left alone; a pair on such a CUI is listed once per node in `repodb_resolved.parquet` (turn 1)
- Evaluable positives are counted as distinct graph pairs with both sides resolved (turn 1)
- Circularity is matched on the two endpoint IDs in sorted order — not on (`from`, `to`), not on a rebuilt `endpoint_key` (turn 1)
- The circularity script first gates the number of indication edges against `a2_integrity.json` (turn 1)
- Whitespace is stripped on both sides of the disease join (turn 11)
- The disease-reach gate tolerates a difference of up to 5 and prints a warning; the drug-reach gate stays exact (turn 11)
- The 717-versus-719 difference is written up as an erratum; the 719 stays in the status document, annotated (turn 17)
- In both documents, inconsistencies with earlier points are written as separate points, and the earlier text is kept (turn 17, 19)
- The changelog row for A5 is dated 2026-07-25 (turn 17)
- The evaluation write-up should lead with the circularity figure (turn 15, 17, 19)

### 10.5 A6 (record A6, §7.2)

- Both crosswalks are keyed on the graph node ID and list every node; the collapse maps are separate tables (turn 1)
- Counts are measured from the node and edge tables, not copied (turn 1)
- Degree is counted from `canon_edges/`, for the nodes in question only (turn 1)
- `is_approved` and `source_ids` are read from the properties text at a fixed shape (turn 1)
- DrugBank IDs are taken from `source_ids` by shape; other elements are ignored (turn 1)
- OBA nodes are left out by the ID string, and `id_prefix` is kept only as a column (turn 1)
- MONDO is an annotation column (`mondo_if_present`), not a key (turn 1)
- The first script compares its picks with A4's and stops on any disagreement (turn 1)
- The frozen keys are not re-decided; the re-measured reach goes into `a6_decisions.json` and `a6_coverage.json`, and `a6_keys.json` is left as it is (turn 1)
- The disease-reach and drug-reach checks allow a difference of 5 (turn 1)
- Ratification is tested against the whitelist file, over groups measured from Broad's Launched keys (turn 11)
- A map defect is checked before whitelist drift, and stops the script before any re-run (turn 11)
- The A4 re-run sits behind an option, and the whitelist's SHA-256 is compared before and after (turn 11)
- The roughly 11 non-disease nodes stay in `disease_xwalk` (turn 7, 17)
- In the status document, inconsistencies with earlier points are written as separate points (E24, E25, A6-2) (turn 17)
- How-to v2 is left untouched (turn 17)
- The changelog row for A6 is dated 2026-07-26 (turn 17)

### 10.6 A7 (record A7, §7.2)

- `endpoint_key` is copied from the edge table and its separator is asserted (turn 1)
- Column names are looked up among alternatives (`pick()`) (turn 1)
- The bundle's `holdout_positives.csv` and `holdout_negatives.csv` are the disease-cold split (turn 1)
- Cold-split negatives are the negatives on the same held-out drugs or diseases (turn 1)
- Known indications are the graph's own `DRG-DIS` indication edges, with the disease collapsed (turn 1)
- The manifest carries `dataset_version` and `graph_variant` and the checksums of earlier manifests (turn 1)
- Both evaluable counts, and the number merged, are written to `a7_decisions.json` (turn 7)
- The Polars warning and the `map_elements` warning are left alone (turn 7, 11)
- The seven `01N51` notifications are left visible (turn 15)
- The edgeless check rebuilds the filtered edge set itself (turn 17)
- The reachability query traverses edges in both directions (turn 23)
- Reachability is to be measured with connected components, not per-drug path search (turn 27, 29)
- "A6 completion" in the user's request is read as A7 completion (turn 21)
- The status document's 3,969 rows are re-labelled, not replaced (turn 21)

### 10.7 A8 (record A8, §7.2)

- The anti-join key is (`endpoint_key`, `relation`), with the key read from the removed-edges file and never rebuilt (turn 1)
- Every transform is counted before and after (turn 1)
- The relation is spelled label, two underscores, relation (turn 1)
- Expected values are typed into the scripts as constants (turn 1, 15)
- A self-loop count other than 5,761 warns and does not stop (turn 1)
- The triples file has no header and no provenance columns (turn 1)
- Reachability is decided by connected components, not by a path search per drug (turn 1)
- The whole graph is projected, every node and relationship type, without direction (turn 1, 15)
- GDS is added by recreating the container with the plugin setting (turn 1, 7)
- A two-hop query serves as fallback without the plugin, labelled a proxy (turn 1)
- The memory need is estimated before projecting (turn 9)
- The script checks the relationship count before anything else (turn 15)
- Two guards: a hard one (unreachable contains edgeless) and a warning (the two sets equal in size) (turn 13, 15)
- The query collects component numbers, never nodes (turn 15)
- The script projects, queries and drops the projection itself, with a drop at both ends (turn 15)
- The unreachable list is written for the whole graph with flags; the reachable whitelist is a new file; the whitelist of 1,700 is left as it is (turn 15)
- Holdout figures count distinct drugs per split (turn 15)
- The status update is a file of edits, not the edited document (turn 19)
- Inconsistencies with earlier points form a block "§C" of separate points (turn 19)
- The changelog row is dated 2026-07-26 (turn 19)

### 10.8 Phase B (record B, §7.2)

- Merge the A and D branches to `main`, then branch `phase-b` (turn 3)
- B0 pins torch inside every install; a separate lock file for Phase B (turn 1, 17)
- `faiss-cpu`, not a GPU build (turn 1)
- A drug dictionary is optional and was not built (turn 1)
- The embedding index is built once and stored; the raw surface is embedded, not the normalised one (turn 29)
- Retrieve for the primary link only, not for the alternatives (turn 29)
- The two linker thresholds are left as set (turn 31, 33)
- Excluded from the metapath: ontology hierarchy (`PARENT`, `IS_A`), drug–drug, adverse reactions, `DRG_PHE__ASSOCIATED_WITH`, everything on `EXP` (turn 63)
- The phenotype route (`DIS_PHE`, `PHE_GEN`) is kept (turn 63)
- A transaction time-out and a `limit` of 500 (turn 35)
- ADME edges are kept and penalised, not removed (turn 75, 77)
- A candidate without a KGE score is ranked on the other two terms (turn 77)
- The contract carries the raw KGE score; the normalised one stays inside (turn 77)
- GLUTAMIC ACID stays first (turn 93)
- The evidence sentence is passive on the drug edge (turn 95)
- A failed disease counts as a disease without candidates (turn 107)
- The graph-independent cut uses the removed-edge list (turn 123)
- The status document follows the Phase A one; the report is a separate, narrative document (turn 133, 141)

### 10.9 Phase C (record C, §7.2)

- **Turn 3.** Guided-decoding library default = lm-format-enforcer ("has the most stable transformers logits-processor API"); alternatives named: outlines, xgrammar. Superseded at turn 27.
- **Turn 3.** One interface for the reasoner, `generate_json(prompt, schema)`, so that a served model can replace the in-process one later ("only the transport changes").
- **Turn 3.** No system message: each prompt is sent as a single user message through the model's chat template.
- **Turn 1.** Phase C scripts are delivered under `phaseC/scripts/` and import Phase B and D modules from `scripts/` through `PYTHONPATH`.
- **Turn 1 (README).** The harness interface is `rank(disease, universe)` (Phase D), not the how-to's `rank(self, disease_graph_id, split, mode)`: "reconcile the two in C5 — not now."
- **Turns 17, 22, 25.** When adding a package, hold torch with `--constraint <(uv pip freeze | grep -i '^torch==')`. The file form (`/tmp/torch.pin`) errored on the box and was withdrawn at turn 25.
- **Turn 35.** Agent as a fixed plan, not an open loop: "a fixed plan beats an open ReAct loop for a scored eval, plan step 8". Its stated job: "it CANNOT recover novel candidates absent from the 2-hop pool — that ceiling …
- **Turn 35.** Tool output is deep-copied before use ("DEEP-COPIED; caches are read-only"). The embedding score is taken from the retrieved candidates; no live call of the scoring tool.
- **Turn 35.** An abstaining agent returns an empty ranking to the harness: "honest miss; abstention tracked separately (C8)".
- **Turns 47, 51, 53.** Reasoned candidates per disease: 10 (`REASON_TOP_K`, was 20); at most 3 citations per drug; 128 new tokens per call (2048 → 4096 → 256 → 128).
- **Turn 51.** Faithful drugs are ordered by the model's confidence, descending (version 1 kept the model's own order); ties keep the retrieval order.
- **Turn 51.** Abstention on the whole disease when no candidate is marked supported: "exactly the calibrated-abstention behavior C8 measures."
- **Turn 59.** Two rates: pick-level hallucination = share of picks without a verified path; claim-level = hallucinated citations over all citations.
- **Turn 59.** The ungrounded baseline names drugs freely and is mapped to the whitelist (exact, then fuzzy at 90); the evaluation takes the alphabetically first n diseases of the holdout ("deterministic").
- **Turns 66–68.** Two baselines for two claims: "KGE is the fair recovery baseline, ungrounded‑LLM is the fair faithfulness baseline." After the user's challenge ("this feels a bit like stacking the deck") the assistant …
- **Turn 65.** The unfaithful picks should be split into declined support ("the C8 signal") and failed citations ("the C3 signal"). Done by hand at turn 73; built into the script at turn 185 (D-C13).
- **Turn 75.** The reading that shapes the rest of the phase: "**grounding buys faithfulness, not recovery; the recovery ceiling is retrieval, and 2‑hop retrieval is the bottleneck (Phase B OB‑1, the 3‑hop fix).**"
- **Turn 87.** The id question is "an **eval‑scoring correction**, scope = `c3_faithfulness_eval.recovery()` only, no retraining, no re‑run of Phase A/B/D artifacts required."
- **Turns 93–94.** Reported figures come from the full frozen holdout of each split, with bootstrap intervals; ten diseases are the development loop ("The reason you're sampling at all right now is **compute, not …
- **Turns 107 → 113 → 115.** How the rankers reach the harness, three stages: a Phase C driver with one ranker per (split, mode); then "register your two rankers in the harness's `RANKERS` dict and invoke its own …
- **Turn 135.** From the cross-check against the synthesized document, seven changes: the standalone evaluation must stop being "a parallel eval path — the one clear invariant violation" (full frozen holdout, recovery …
- **Turn 141.** The paired statistic: per held-out pair the difference of reciprocal ranks (continuous), with a paired bootstrap; Hits@k pairing is binary and goes to a McNemar test.
- **Turn 147.** Batch concurrency 16; a failed request ends the batch (no retry).
- **Turn 169.** No strict mode on the server: "Determinism holds on vLLM. Byte‑identical rerun … No need for `STRICT`/`--enforce-eager`."
- **Turns 173–177.** All splits of a ranker go through the harness in one invocation; the paired script filters by split.
- **Turn 181.** Raising the retrieval `k`, pulled forward at turn 179, goes back to the post-MVP list: "The TOP_K=20 fix is no longer urgent for the disease_cold verdict."
- **Turns 189, 191.** Order of the report runs: recovery matrix, then faithfulness, then the paired comparisons, the determinism check last ("don't run Block 4 … before Block 3"); the paired figures go to a CSV by the …
- **Turn 195.** The C7 protocol is fixed before anything is generated: a seeded sample of 10 diseases per stratum; the scored unit "is the systems' *top pick*, not the held‑out true drug."; explanations held to the single …
- **Turns 199, 201.** C8 reports three things — abstention with causes, picks supported yet unverifiable, confidence against faithfulness — and carries its own caveat in the output. Wording fixed at turn 201: "*the …

### 10.10 Phase D (record D, §7.2)

- The set-level branch for the cold splits also covers `drug_cold` (turn 7)
- All three splits built in one D1 run (turn 17)
- Training sets are loaded from disk, not rebuilt, in D2 and after (turn 21)
- A three-epoch TransE pass before the real run (turn 21)
- Batch size 8,192 instead of the default 4,096 (turn 21)
- The validation part is cut by a seeded permutation and rebuilt with the inverse-triple flag forced on (turn 29)
- The random model is recovered from the checkpoint, not retrained (turn 37–43)
- The smoke figures of the recovered model are measured on the test triples (turn 59)
- Classification is ceiling-first (turn 63)
- One scoring call per disease (turn 63)
- Output names carry the candidate mode (turn 79)
- The harness imports D3's reference builders (turn 85)
- The two language-model rankers are stubs that raise on construction (turn 85)
- A mock ranker as the chance floor (turn 85)
- No D3 numbers into the status document before Stratum A is large enough (turn 75)
- The status document is extended by separate files, merged by the user (turn 82, 114)
- A "significant" paired line on four pairs is not reported (turn 127)
- Paired differences of a ten-thousandth are not read as an effect (turn 129)
- The negatives check fails only on keys, collapse and overlap; counts are printed (turn 133)

### 10.11 Phase E (record E, §7.2)

- GPU thresholds: 22,000 MiB in all; 14 GB in use; 3 GB free (config, healthcheck)
- The Compose database service takes the container name the Phase B tooling uses (compose)
- No `--guided-decoding-backend`, no top-level `guided_json` for the model server (compose)
- The probe switches the model's thinking off (healthcheck)
- `serve_env.sh` sets no stop-on-error option (session script)
- The API returns deep copies (API)
- A time limit of 180 s per call; one warm-up call at start (API)
- The API listens on 127.0.0.1; the browser reaches it through an SSH port-forward (replies of turns 29, 43)
- The explorer calls the API and nothing else (explorer)
- The explorer's calls are cached for the session (explorer)
- Three badges: fabricated citation caught; verified citations; abstained at pick (explorer)
- The baseline's picks are labelled as uncited by construction (explorer)
- Gene nodes show their ids (explorer)
- The picker matches recovery on node ids (picker)
- The dashboard never shows Stratum-A cells of mode `whitelist` as single values (reply of turn 55)
- The report marks two paired rows `yes°` and calls them degenerate (report)
- Five references kept apart as not fully verified (report)
- The cleaned diagram is saved under a new name (turn 87)

---

## 11. Notes on the status documents' registers

The four status documents each hold a register of decisions. The tables of §4 to §8 follow the
records, which checked every register entry against the chat. Where the two differ, or where a register
entry needs a word of caution, it is said here. Pointers are to the records.

| # | register entry | note | source |
|---|---|---|---|
| 1 | D-D24, D-D25, D-D26 (Phase D status document) | Not decisions of the Phase D chat. They were proposed in an addendum written in the Phase C chat and are Phase C's D-C13 (the hallucination measure over the whole holdout), D-C12 (retrieval alone as the fair baseline) and D-C11 (1/rank as a stand-in score). They stand in §6 under those numbers | D §8.6; C §7.3, turn 208 |
| 2 | D13 and D-A8-1 (Phase A) | D13's later status says the composite type was "reused for the KGE relation at A8". The spelling is not the same: the database writes `DRG_DIS__INDICATION`, the training file `DRG-DIS__INDICATION`. A check in A8's verify script compared the wrong spelling and could not fail | A8 §8.5 #1, #2; A8 §12.3 R3; D §12.3 R9 |
| 3 | D35 (Phase A) | Two chats made it: the user ruled at A7 that unreachable drugs leave the candidate list; the A8 chat measured them and added that held-out pairs with such a drug stay in the test | A7 §7.1; A8 §8.5 #8 |
| 4 | D24, D26 (Phase A) | Both stand as text more than as code: the term that puts membership of the main body first is in the checking script only, and no A6 script enforces the salt rule | A6 §8.5 #5, #12 |
| 5 | D27 (Phase A) | Closes the 717-against-719 question by a ruling written before any run. Where the 719 came from was never shown, and the keys file still holds 719 | A6 §8.5 #1; Part 5, thread T4 |
| 6 | D-B15 (Phase B) | Marked "Provisional" in the register; set on one disease; one set of weights is used for all three splits | B §8.5 #23; C §12.3 R8(e) |
| 7 | D-B9 (Phase B) | The guard it describes — an empty path template stops the script — did not stop the one run in which the template was empty | B §8.5 #13 |
| 8 | The Phase C register (D-C1 to D-C14) | Fourteen numbers for thirty rulings (§6). Three rulings of the user are not in it. Two errata, E-C3 and E-C5, are decisions in content | C §7.1; C §8.6 |
| 9 | D-C10 (Phase C) | Describes code that no longer exists in the final scripts. Phase E's demo picker reads it the wrong way round | C §8.5 O110; E §8.5 O37; E §12.3 R11 |
| 10 | D-D6 (Phase D) | The row was left unchanged although the method it names was replaced at turn 63 of that chat | D §8.5 O34 |
| 11 | D-D9 (Phase D) | The decision itself stands. A wrong cross-reference to "D-D9" entered the Phase D status document with the Phase C addendum: the harness decisions are D-D16 and D-D17 | C §8.5 O114; C §12.3 R4; D §12.3 R13 |
| 12 | D-D14 (Phase D) | The metric of record was never ratified in any chat. The status document's header sentence came with the Phase C addendum | D §12.3 R16; E §12.3 R13 |
| 13 | D-D22 (Phase D) | Rewritten in the project document as "**DONE** — computed in Phase C". The table it refers to was produced by a block of shell commands, not by a delivered script | C §8.5 O93; E §8.5 O11 |
| 14 | "Stratum A (~217 graph-independent)" (Phase D status document; quoted in §9.8 and §9.9 above) | Misleading. 217 is A5's count over all positives before any split; Stratum A has 38, 31 and 24 pairs | D §12.3 R8; E §12.3 R7; Part 7, AM4 |
| 15 | A6 hand-off C3 (§9.6: "Not checked for this record") | Checked since: A6's decisions file does not feed A7's manifest | A7 §8.5 #10; A7 §12.3 R19 |
| 16 | A0-7 (§4.1) | The later-status cell was corrected at this index | Part 7, AM6 |
| 17 | Phase E | There is no register. DE1 to DE23 exist only in the Phase E record | E §12.3 R1 |

What the registers do not contain at all — the smaller choices of §10 and several rulings of the
user in Phases C and E — is the reason this part follows the records and not the registers.
