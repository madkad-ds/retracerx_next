# ReTraceRx — Index to the conversation records — Part 5 of 7: open items — file 5B: every open item, record by record

**What this file is.** The complete list behind Part 5 of the index: every item that a chat of
the `retracerx` project left open or deferred, as the fifteen records list them. The reading of
these lists — which points matter most, and which ones a later chat answered — is in file 5A.
Part 1
(`RETRACERX_CHATDOC_INDEX_1_START_HERE.md`) explains the project, the records and the words used here.

**Part 5 is in two files.** Section numbers run through both.

| file | sections |
|---|---|
| `RETRACERX_CHATDOC_INDEX_5A_OPEN_ITEMS_THREADS.md` | §1 how to read this part · §2 the open points that matter most · §3 threads T1 to T34: an open point and what later records say to it |
| `RETRACERX_CHATDOC_INDEX_5B_OPEN_ITEMS_BY_RECORD.md` (this file) | §4 every open item, record by record |

---

## 4. Every open item, record by record

Each sub-section is §9 of one record ("Open and deferred items at the end of the chat"), cut by
script and not reworded. Three things to know when reading the tables:

- **The column "state at end of chat"** is the item as the chat left it. **"Later status"** is what a later
  project document or chat says — it is not part of that chat. The records of Phases C and D have
  no later-status column; the Phase D section closes with a paragraph instead.
- **References inside a cell** — "§8.5 #3", "App. C2", "turn 12", "R4" — point into the record
  the table comes from, not into this index.
- **An item open here may be answered in a later record.** The records were frozen as they were
  written, so an earlier record cannot know. File 5A, §3, pairs each such item with its answer.

### 4.1 A0 — environment set-up (record A0, §9)

| item | state at end of chat | later status |
|---|---|---|
| A1 — acquire and pin OptimusKG | Next. The chat's preview: call `set_doi("doi:10.7910/DVN/IYNGEV")` before `load_graph(lcc=True)`; record `optimuskg.__version__`; the client "pulls latest by default" across "100+ releases". | A1 found that `set_doi` pins nothing, that `__version__` is the client's (stale) version, that two releases exist (1.0, 2.0), and froze the graph variant as `full`, not the LCC (how-to v2, A1 section). |
| Constraint `id_unique` / index `name_idx` | Not created. | A3 created a constraint on `(:Node).id` instead (§7 A0-9). |
| Elastic IP | Not allocated; `HostName` to be updated on each reconnect. | Allocated later. |
| Raise heap / page-cache before A3 | Carried forward as a to-do. | Not needed. |
| Pushing from the box | Needs a PAT; not set up in this chat. | The A1 chat ends with changes committed and pushed. |
| `git add .` at turn 36 | Mid-commit when the session moved on; whether it completed is **[U]**. | — |
| `a0_setup.sh` one-shot script | Offered, not requested. | Not in the status doc's script list. |
| `.python-version`, `~/.bashrc` PATH line | Suggested; **[U]** whether done. | Status doc still says to export PATH "every session". |

### 4.2 A1 — acquire and pin OptimusKG (record A1, §9)

| item | state at end of chat | later status |
|---|---|---|
| Commit | Done — "changes committed and pushed to remote branch" (turn 42). Branch name not stated. | — |
| `UPSTREAM_ISSUE.md` | Drafted, not filed (turn 41). | Still "drafted, not filed" at the end of A8. |
| `a1_keycoverage.py` | Written, not run; assigned to A6. | Never run; retired (D28). |
| Temporal split | Expected to be dead; the confirming anti-join (App. D7) was given but no output of it appears. | Dropped (D32). Whether the anti-join was ever run is **[U]**. |
| The 982 drugs outside the LCC | "Whether those 982 drugs are truly isolated or sit in small drug–drug components" left as a note for A4. | Measured at A3: none is isolated; 430 components; degrees 1–63 (E16). |
| Property-level check of the 27 disputed files | Not done (keys only), except genes. | A2 reads every label from the verified flat pair (D5), so the disputed files do not feed the canonical output. |
| A2 | Next: canonicalize against `['id', 'label', 'properties']`, provenance from `properties.sources.direct`. | Done. |
| Applying the errata to the how-to | Kept separate by choice. | Merged later, in a separate chat. |
| Gold-set circularity | Flagged for A5/A7. | Measured at A5 (94.5%). |
| OBA and other non-disease `DIS` nodes | To be excluded at A7 step 5. | Done (D33). |
| `CONTRAINDICATION` edges | Decision requested of A7. | D29. |
| Request for a `set_version()` option upstream | Part of the unfiled issue. | — |

### 4.3 A1x — the corrections applied to the guide (record A1x, §9)

| item | state at end of chat | later status |
|---|---|---|
| repoDB format, `status` values, counts | Unverified ([U]) in the document. | Measured at A2 (status doc E7–E9). |
| Broad file formats | Unverified ([U]) in the document. | Measured at A2 (status doc E10–E13). |
| Temporal split | "Confirm, then remove it from the plan." | Dropped at A7 (D32). |
| Coverage of `inchi_key` and `umls_cui` | To be reported by `a1_keycoverage.py`. | Measured at A2 by other scripts and frozen in `a6_keys.json`; `a1_keycoverage.py` was retired unrun (D28). |
| `CONTRAINDICATION` edges | "Decide explicitly"; recommendation given. | Decided at A7 (D29) — removed in full, not for held-out pairs only. |
| Undirected labels in the KGE triples | "Decide once, and record it." | Decided at A8 (D-A8-2). |
| The original how-to and the separate errata file | Not discussed. | The status doc lists `docs/HOWTO_ERRATA.md` in the repository; the A3 chat advised keeping how-to v1 under `docs/`. The original, pre-errata how-to is not in the project. |

### 4.4 A2 — canonical tables, outside sources, join keys (record A2, §9)

| # | item | state at end of chat | later status |
|---|---|---|---|
| 1 | Rule for about 75 `DRG` nodes that share an InChIKey | Open (A6) | Resolved: 75 same-key groups mapped (D23), rule ratified (D24); E14 explained by E18 and E24. |
| 2 | Rule for the 148 Broad compounds with more than one InChIKey | Open (A6) | Resolved: match on any key, no desalting (D26). |
| 3 | Rule for the 21 CUIs that map to two `DIS` nodes | Open (A6) | Resolved (D25); applied before keying the holdout (D31). |
| 4 | Neo4j relationship type; delete or re-import; shared `Node` label | Recommended, not frozen | Frozen at A3 (D12–D14). |
| 5 | A8: orientation of undirected edges; self-loops | Open | D-A8-2, D-A8-3. |
| 6 | Circularity between repoDB and the graph's indication edges — "measure and state it" | **[I]** in the project's sense | Measured at A5: 3,752 of 3,969 evaluable positives (94.5%). |
| 7 | Is a cross-reference CUI as trustworthy as a curated one? Does repoDB's UMLS version (2022AA) match OKG's? | Unverified | The cross-reference CUIs were not used (D27). The version question is not taken up in the status doc **[I]**. |
| 8 | `a1_keycoverage.py` as "the formal gate" | Never run | Retired (D28). |
| 9 | Recovering InChIKeys from structures for the 6,320 drugs without one (the test in App. D8) | Never run | How-to v2 keeps it as a fallback only. |
| 10 | Listing every drug property field (App. D9); an `a2_diag_drug_keys.py` script, offered at turns 58 and 60 | Never run / never written | Overtaken by `a5_key_probe.py`. |
| 11 | An `a4_pin_broad.py` script, offered at turn 68 | Never written; the one-off in App. D12 was used | No such script in the status doc's inventory. |
| 12 | OBA and other non-disease prefixes in `DIS` | Flagged, not excluded | Excluded from the disease crosswalk at A6. |
| 13 | `HOWTO_ERRATA.md` entries for the items the replies earmarked (§8.6) | Not shown | The status doc lists `docs/HOWTO_ERRATA.md`; its content after A1 is not described there. |
| 14 | Commit and push of this chat's files | Not shown **[U]** | The status doc inventories all the scripts and manifests. |
| 15 | Whether `a4_broad_join.py` and `a6_freeze_keys.py` ran (§8.5 #6) | Not shown **[U]** | `a6_keys.json` was read by A5; `broad_compounds.parquet` was absent at A4 and rebuilt (A4-1). |

### 4.5 A3 — the graph database (record A3, §9)

"Later status" from the project status doc.

| item | state at end of chat | later status |
|---|---|---|
| A3 Step 5 — filtered re-import | Blocked on A7's `removed_edge_ids.csv`. Two commands once it exists. | Done on 2026-07-26: the store's own marker, printed in the Phase B chat, stamps the import 2026-07-26 05:24 UTC, and the run is in the A7 chat (its turns 12–15), which was last updated that day. The status doc's changelog dates it 2026-07-27. Figures as the status doc has them: 190,531 / 21,733,867 / 87,689,669 properties, 50 types, gate 10/10 (amended at the index, 2026-11-19, after the A7 record, §8.5 #17 and §12.3 R7 there, and the Phase B record, §12.3 R6 there; earlier wording: "Done 2026-07-27: 190,531 / 21,733,867 / 87,689,669 properties, 50 types, gate 10/10."). |
| M-A3-1 on the filtered variant (drugs that lose their last edge) | Unmeasured; trivially 0 on `full`. | Measured: **4,333** (E27). |
| `DRG-DIS` contraindication ruling (C3) | Needs A7's confirmation. | D29. |
| Holdout key (C4) | Offered for review. | D30. |
| A6 collapse rule for same-key duplicates (C6) | Open. | Resolved; population re-measured as 75 (E24). |
| File E16–E20 into `docs/KNOWN_ISSUES.md` / `docs/HOWTO_ERRATA.md` | `KNOWN_ISSUES.md` extended at turn 87 (§17–§20). `HOWTO_ERRATA.md` not touched; how-to v2 absorbed the corrections. | Status doc §7 still lists both as "not yet written" — see §12.3. |
| Amend `a3_decisions.json` (stale warrants, §8.5) | Suggested twice, not done. | Not mentioned in the status doc. **[U]** |
| Reconnecting the ADR island by drug name | Recorded as an observation, deliberately not acted on (name matching is the fuzzy join the project ruled out). | Unchanged. |
| Staging directory for emitted CSVs (to end the chown contest) | Offered at turn 41 ("say the word"); not requested. | Not implemented. |
| `docker update --restart unless-stopped` | Suggested (turn 25); whether it was run is **[U]**. The status doc says "No restart policy set". | — |
| `a1_keycoverage.py` — run or retire | Deferred into A6. | Retired (D28). |
| `docs/UPSTREAM_ISSUE.md` | Drafted earlier, not filed. | Still not filed. |
| `properties_json` in Neo4j | User will "likely revisit post a full run" (turn 88). | Open — §11 H1. |

### 4.6 A4 — candidate drugs (record A4, §9)

| # | item | state at end of chat | later status |
|---|---|---|---|
| 1 | The collapse rule for nodes sharing an InChIKey | Provisional, for A6 | Ratified (D24). |
| 2 | The rule for salt forms | A6's | D26. |
| 3 | The 66 unmatched target symbols | Fallback described, not built | No later step reports it **[I]**. |
| 4 | Two `empty_as_null` warnings | Left; "needs a Polars bump to pin" | Unchanged in the status doc. See §8.5 #1. |
| 5 | A larger change offered at turn 17 (decode the properties once and read `is_approved` as a field) | Not taken | — |
| 6 | Whether the final script ran | Not shown **[U]** | The status doc's run order lists the script. |
| 7 | How-to v2's A4 section | Not touched in this chat; its A4 heading is still marked "⬜ **NEXT**" and it still says "7,236 compounds" | By the project's rule the status document wins. |
| 8 | Commit and push | Not shown **[U]** | — |

### 4.7 A5 — the answer list (record A5, §9)

| # | item | state at end of chat | later status |
|---|---|---|---|
| 1 | E23 — is the disease reach 717 or 719 | Open, for A6 | Resolved at A6 (D27): 717. |
| 2 | Which two CUIs, and by what route | Offered at turn 13; not done | The status doc attributes them to `concept_ids` (E23, D27). See §8.5 #1. |
| 3 | The collapse rule for the 21 CUIs on two nodes | A6's | D25; applied at A7 (D31). |
| 4 | The two further gates offered at turn 3 (row counts per status; distinct drug and CUI counts against the repoDB manifest) | Not taken up. Gates on the distinct counts were added at turn 5, but against `a6_keys.json`. | — |
| 5 | The `explode` warning | Left; called benign | Unchanged in the status doc. See §8.5 #5. |
| 6 | The A5 how-to | Not brought into line with the final script (§8.5 #10) | Listed in the status doc's document inventory; not among the project docs. |
| 7 | How-to v2's A5 section | Not touched in this chat | Its heading is still marked "⬜ pending" and its snippet reads `data/sources/repoDB_full.csv`. By the project's rule the status document wins. |
| 8 | Evaluable negatives | Not counted | 1,425, at A7. |
| 9 | The circularity statement in the write-up | Carried as a write-up item | Carried in the status doc. |
| 10 | Commit and push | Not shown **[U]** | — |

### 4.8 A6 — identifier tables and merge rules (record A6, §9)

| # | item | state at end of chat | later status |
|---|---|---|---|
| 1 | E24 — the six groups between 69 and 75 | OPEN; explained by elimination (§8.5 #4) | Still OPEN at the end of A8. |
| 2 | E25 — what A4's 49 flagged rows are; re-audit of `a4_inchikey_collisions.parquet` | OPEN; "suspected multiple `chosen` rows per group" | Still OPEN; D18 and the A4 facts table still say 34. See §8.5 #2. |
| 3 | The two inspection snippets of turn 5 | Not reported as run | — |
| 4 | The tighter guard in `a6_collapse_rules.py`; a tenth gate in `a6_verify.py` | Proposed at turns 5 and 9; not built | — |
| 5 | A one-line note on A4's count in `a6_decisions.json` | Proposed at turn 13; became an open item in the status document | Unchanged. |
| 6 | About 11 non-disease nodes in `disease_xwalk` | "recorded, not applied" | Unchanged. |
| 7 | Which two CUIs made 719, and by what route | Not looked at; E23 marked resolved | Unchanged (§8.5 #1). |
| 8 | A4's manifest still says `PROVISIONAL_pending_A6` **[I]** | Not touched (§8.5 #6) | The status doc's inventory still lists it so. |
| 9 | The A6 how-to | Not brought into line (§8.5 #17) | Listed in the status doc's document inventory; not among the project docs. |
| 10 | How-to v2's A6 section | Offered at turn 17; not done | Heading still "🟡 keys frozen, tables outstanding"; still 719 and 69. |
| 11 | The `explode` warning | Left; "leave alone until a Polars bump" | Unchanged. See §8.5 #14. |
| 12 | Degrees from Neo4j instead of the edge scan | Offered at turn 1 "if it's slow on the box" | — |
| 13 | The LCC term in the map-building script | Not added; "the fix is upstream in `a6_collapse_rules.py`" was conditional on a defect that did not occur | — |
| 14 | Commit and push | Not shown **[U]** | — |

### 4.9 A7 — leakage filter and holdout (record A7, §9)

| # | item | state at end of chat | later status |
|---|---|---|---|
| 1 | Reachability of whitelist and holdout drugs to any disease node | Deferred to "A8 or later"; GDS/WCC | Measured at A8 (§7.3 C3, C4). |
| 2 | D35 — excluding unreachable drugs from the whitelist | "Count TBD at A8" | 135 dropped; 1,565 remain. |
| 3 | Orientation of undirected edges; self-loops | For A8 | Decided at A8 (§7.3 C1, C2). |
| 4 | The edgeless check for the drug-cold and random splits | Not run | Superseded by the per-split reachability figures. |
| 5 | The contraindication ablation | "for the next" iteration | Still deferred. |
| 6 | `a8_reachability_check.sh` | Never completed a run (§8.5 #15) | Not in the status doc's script inventory; a script `a8_reachability.py` is listed for A8. |
| 7 | The `explode` warning; the `map_elements` warning | Left | Unchanged. See §8.5 #9. |
| 8 | The A7 how-to | Not brought up to the end of the chat (§8.5 #19) | Listed in the status doc's document inventory; not among the project docs. |
| 9 | How-to v2's A7 section | Not touched | Heading still "⬜ pending"; still "DECISION REQUIRED — the CONTRAINDICATION question". |
| 10 | E26, E27 | OPEN | Still OPEN at the end of A8. |
| 11 | The random split's dependence on row order (§8.5 #5); the exclusion list's dependence on the headline split (§8.5 #6) | Not raised in the chat | Not raised in the documents read. |
| 12 | Commit and push | Not shown **[U]** | — |

### 4.10 A8 — training triples and reachability (record A8, §9)

| # | item | state at end of chat | later status |
|---|---|---|---|
| 1 | E28 — how-to v2's A8 snippet writes the bare relation | OPEN; a patch was offered | Still OPEN in the status doc; how-to v2 unchanged. |
| 2 | E29 — the evaluation whitelist is 1,565, not 1,700 | OPEN | Still OPEN; the later phases use 1,565. |
| 3 | E30 — 190,532 nodes in the database | OPEN | Still OPEN. |
| 4 | The A8 how-to | Not corrected (§8.5 #10) | Named in the status doc's inventory; not among the project docs. |
| 5 | The status document itself | Not edited; a file of edits to apply | §12.3 R1. |
| 6 | A run order for A8 in the status document | None | None in the status doc: its §9 is still headed "Immediate next: **A8**". |
| 7 | The 13 undirected labels and their counts | Said to be recorded; not shown (§8.5 #5) | No later status document mentions them. |
| 8 | The labels of the 5,761 self-loops | Not inspected | — |
| 9 | Tabs or line breaks in the IDs | Not checked | — |
| 10 | The store checks and the projection by hand (turns 9–13) | Not reported | — |
| 11 | The deprecated field of `gds.graph.drop` | "no code change required" | Same text in the status doc (C-5). |
| 12 | The two-hop proxy | Not needed | — |
| 13 | Whether 217 positives are enough (turns 20–21) | Advice to run first; no decision | Phase C status doc, OB-C8: "Holdout-size decision"; no enlargement for the disease-cold split. |
| 14 | Remove the pairs on unreachable drugs from the 217; count their distinct drugs | Suggested | Phase D derives its "Stratum C" from `a8_unreachable_drugs.parquet`. |
| 15 | Next step named | "Phase A COMPLETE — proceed to Phase D (KGE baseline) / agent eval." | The project holds status documents for Phases B, C and D. |
| 16 | Commit and push | Not shown **[U]** | — |

### 4.11 A8x — the status document extended (record A8x, §9)

| # | item | state at end of chat | later status |
|---|---|---|---|
| 1 | E28 — how-to v2's A8 snippet writes the bare relation | OPEN (carried) | Still OPEN in the project doc; how-to v2 unchanged (§12.3 R9). |
| 2 | E29 — edgeless understates unscoreable; the evaluation whitelist is 1,565 | OPEN (carried) | Still OPEN in the project doc. |
| 3 | E30 — the database holds 190,532 nodes because of the marker node | OPEN (carried) | Still OPEN in the project doc. |
| 4 | The rows of the body that Part II supersedes | Left as they are, unmarked (X-3) | Rewritten in place in the project doc. |
| 5 | A run order for A8 in the status document | Not written (§8.5 #6) | Not in the project doc either: its §9 is still headed "Immediate next: **A8**". |
| 6 | The deprecation warning of `gds.graph.drop` (C-5) | "no code change required"; a newer call is named in case the warning is to be silenced | Same text in the project doc. |
| 7 | Whether the extend-only file was what the user wanted | No reply from the user | The project holds an in-place version, saved 36 minutes after the chat's last update (§12.3 R1). |
| 8 | Next step named by Part II | "Phase A COMPLETE — proceed to Phase D (KGE baseline) / agent eval." | The project holds status documents for Phases B, C and D. |
| 9 | Commit of the document to the repository | Not shown **[U]** | — |

### 4.12 Phase B — retrieval (record B, §9)

OB-numbers are the status document's.

| # | item | state at end of chat | later status |
|---|---|---|---|
| 1 | **Three-hop retrieval** (OB-1, "priority 1") | Deferred; to be done by another method. The user: "improvement using DWPC is next iter". | Phase C and D docs: next iteration. |
| 2 | **Re-tuning the ranking weights on the holdout** (OB-2) | Deferred; "low leverage". | Phase C doc OB-C3: per-split weights still open. |
| 3 | **Removing the `mech_relations` fallback** from `b3_retrieve.py` (OB-3, E-B8) | Proposed at turns 69, 73, 133, 139; not done. | Phase C doc OB-C6: still there; its zero-candidate abstentions (3 / 11 / 13) are to be checked against it. |
| 4 | **Intervals for the small strata** (OB-4) | Not computed. | Phase D doc: bootstrap intervals on every cell (D-D21). |
| 5 | **Diseases without any candidate** (OB-5): 3 / 11 / 13 | Not looked at. | The same counts reappear as abstentions in the Phase C doc. |
| 6 | **Direction per relation** (OB-6) | A "refinement". | — |
| 7 | **The sources join re-reads the edge files per disease** (OB-7) | "measure B7 first". B7 never calls it (§8.5 #31). | — |
| 8 | **Write-up caveats** (OB-8) | Listed. | — |
| 9 | The linker's thresholds (90; 0.85) and a middle tier | "a B7 decision on holdout data"; B7 does not use the linker. | — |
| 10 | The tie-break in `b2_link.py` | Offered twice; not applied; not in the status document. | — |
| 11 | `b3_discover_types.py` still looks under `data/` for the type table | Not changed (§8.5 #24). | — |
| 12 | `validate_contract.py` as a smoke test (turn 15) | Not written; a one-off validation ran once. | — |
| 13 | A drug dictionary; the typed two-direction contract ("v2.0") | Deferred by decision. | — |
| 14 | The count of dense diseases among the holdout diseases; a look at the 30 that failed | Not done (§8.5 #18). | — |
| 15 | The freeze date in the contract's change log | "(freeze date)" left open. | — |
| 16 | Cleaning up the old container and images | Advised; not shown **[U]**. | — |
| 17 | What Phase E is | Asked at turn 139; not answered. | No Phase E status document in the project. |
| 18 | Commit and push | Commands given at turn 135; not shown **[U]**. | — |
| 19 | A Word version of the report | Offered at turn 141; the chat ends. | — |
| 20 | Whether GDS is still usable in the new container | Not looked at (§8.5 #9, #10). | — |

### 4.13 Phase C — the agent (record C, §9)

OB-C1 to OB-C9 are the status document's open items (turn 203); the rows without a number are
items the chat raised and the status document does not list, or the documenter's **[I]**.

| item | raised at | state at the end of the chat |
|---|---|---|
| The quantisation environment ("env‑quant") is not built; the parked serve script points at an already-quantised repository | turn 9 | open (S1) |
| S3: TxGemma-Chat as an alternative reasoner behind `generate_json` | turns 11, 13 | open (stretch); the temporal-holdout half is ruled out |
| SMILES source for the TxGemma pre-computation ("wire in your Broad-annotation SMILES (A4) as the fallback join") | turn 1 | open (stretch; script never run) |
| Re-run the Phase B linker checks after the `transformers` upgrade ("re-run your B2/B7 smoke once") | turn 15 | not shown done [U] |
| Does the model mark every candidate supported ("if it rubber-stamps every candidate across many diseases, the calibration/abstention signal (C8) weakens") | turn 55 | answered by the later runs: about a quarter of picks are declined (§6) |
| Non-therapeutic entries at the top of the pool (GLUTAMIC ACID); demotion "is precisely the job of the stretch TxGemma property tool" | turn 47 | open (stretch) |
| Backlog as listed at turn 131 (App. E66): stretch S1 and S3; a larger retrieved pool; per-split weights; full-holdout faithfulness with intervals; split of the unfaithful rate; write-up caveats; remaining core C5, C7, C8, C9/C10 | turn 131 | see the items below for what happened to each |
| Phase B OB-3: a silently empty retrieval would make the agent abstain "for the *wrong reason*" | turns 135, 139 | never checked in the chat (see OB-C6) |
| Phase D ED9 (re-run D3 split by split) and ED10-cand (provenance of 319 / 323 negatives) | turns 135, 139 | both reported closed by the user at turns 217, 219 |
| Check that metabolites and hormones are down-ranked in core reasoning | turns 135, 137 | not done in the chat |
| OB-C1 C7 blinded plausibility (D5d) | turn 198 | deferred by the user to the next iteration; scripts and rubric written, never run |
| OB-C2 raise the retrieved pool for the capability run | turns 118, 179, 181 | open, post-MVP |
| OB-C3 per-split ranking weights | turn 119 | open |
| OB-C4 S1 proper: quantisation and the serving benchmark | turns 2, 147 | open; only FP16 serving was pulled forward |
| OB-C5 S3 TxGemma-Chat reasoner ablation; the property tool | turns 2, 11 | open (stretch; scripts parked, never run) |
| OB-C6 confirm that zero-candidate abstentions are empty retrievals | turns 201, 214 | open; "confirm one" never done in the chat |
| OB-C7 the calibration caveat for the write-up | turn 201 | carried into the report (turn 210) |
| OB-C8 holdout size | turns 139–142, 181 | answered for disease_cold: not enlarged |
| OB-C9 write-up caveats | turns 65, 75, 193 | carried into the report |
| The pseudo-score for a system-level AUROC on non-KGE systems | turns 135, 185 | function written, never used |
| The middle baseline (drugs without paths) | turns 69, 185 | built, then left out of every evaluation path |
| Hand edits that exist only on the box (request body for vLLM; the serve script's flag) | turns 160–165 | never taken into a delivered file |
| Phase D at the end of the chat: D5(d); ED3; the stale definition-of-done table; ratification of the metric of record | turn 220 | open |
| The status document after turn 203 | — | not updated in the chat |

### 4.14 Phase D — baseline and evaluation (record D, §9)

Rows with an ED number or a contract come from the three status files (turns 15, 83, 115). The
other rows are items the chat raised and no status file lists, or the documenter's **[I]**.

| item | raised at | state at the end of the chat |
|---|---|---|
| The metric of record: `plus_true` or `whitelist` (D-D14, contract C4) | turns 75–83 | Open. The user: "I will decide and include the metric of record in the report later." The briefing of turn 117: "Keep the metric of record undecided (`plus_true` vs `whitelist`) until the agent numbers exist". |
| ED3 — an erratum against the "23/16/20" wording, to be filed with Phase A; a note there on the hyphenated KGE form of the relation (contract C3) | turn 15 | Open: "**ED3 is left OPEN on purpose.**" Not done in the chat. |
| ED9 — re-run D3 split by split | turns 85, 115 | D3 re-run at turn 124 with the three splits in one process; declared closed at turn 125 ("**ED9 is closed clean.**"). Written into no status file. What the re-run can show: §8.5 O75. |
| ED10-cand — provenance of the 319 and 323 negatives | turns 101–103, 115 | Check script written and run (turns 133–134); declared closed at turn 135: "For the status record: mark **ED10-cand RESOLVED** (was OPEN — deferred verify), citing this run". Written into no status file. |
| A line reconciling 2,212, 1,425 and 1,763 negatives | turn 135 | Proposed ("worth a one-line note in the record reconciling them"); not written. |
| The "significant" paired line on four pairs: "Log it explicitly as suppressed-by-n, not as a finding." | turn 127 | Not logged in this chat. |
| The status document after turn 115 | — | Not updated. Its last word on ED9 is "RESOLVED in harness; D3 re-run DEFERRED", on ED10-cand "OPEN — deferred verify". Nothing of turns 118–135 is in any status file. |
| A reproduction section for D2 to D8 | — | None of the three files has one **[I]**. §10.2 supplies the run order. |
| D5(d), blinded plausibility | turns 85, 115 | "D5(d) plausibility is deferred." (the user, turn 120). |
| D5(c), D6 and the agent's columns in D4, D7, D8 ("pending-B", "pending-B+C" in the extension of turn 115) | turns 85, 115 | Done outside this chat, by the user's word: "The above columns are done." (turn 120). Their output never reached this chat, apart from a D7 table and two paired outputs that the transcript does not hold. The chat's last line is an offer: "Paste D5(c)/D6 when you want that read." |
| Best epoch of disease_cold and drug_cold; the entity count of disease_cold | turn 83 | Open, non-blocking: "recoverable from `~/.data/pykeen/checkpoints/rotate_<split>.pt` if needed for the writeup". |
| A proximity-only KGE baseline, trained without indications | turn 15 | Listed as non-blocking; never built. |
| The drug_cold data set ("not built" in the first status file) | turn 15 | Built at turn 18, trained by turn 64. |
| Training on a smaller subgraph if the full graph is too heavy | turn 15 | Not needed: all three models trained on the full set. |
| Stratum-B metrics; Hits@1 and Hits@3 | turn 80 | In the JSON files on the box; never pasted, never discussed. |
| The leak check offered at turn 7 | turn 7 | Never run (§8.5 O5). |
| Two checkpoint settings (`checkpoint_frequency=5`, `checkpoint_on_failure=True`) | turn 51 | Suggested; not shown applied. |
| Checklists or decision stubs for Phases B and C in the status record | turn 117 | Offered; not taken up. |
| Is the holdout large enough: "worth deciding now whether the current 217 graph-independent positives are enough or whether the holdout should be enlarged before C's final run" | turn 117 | Raised in the briefing; not discussed again here. |
| D3 still shares one known-true map across the splits of a run | turn 85 | The harness was written with a copy; D3 itself was not changed (§8.1 F9) **[I]**. |
| The per-query table of a ranker is replaced by every harness run | turn 108 | Not noticed in the chat (§8.1 F10) **[I]**. |
| The random model's folder holds one file and a meta file of another layout; the two cold-split runs recorded neither best nor stopping epoch | turns 44, 56, 64 | As left (§8.5 O28, O29, O32) **[I]**. |
| Statements of the status files that the chat's own output does not bear out: the "strict subset" (O14), the label "val carve" on two smoke figures (O47), "Every AUROC 95% CI includes 0.5" (O59, O70), AUPRC "at or below" baseline (O60) | turns 15, 83, 115 | Stand in the files as written **[I]**. |
| Are any holdout negatives also graph indications | — | Never checked (§8.5 O62) **[I]**. |
| The mock ranker gives another order in every process | turn 85 | Not noticed in the chat (§8.5 O49) **[I]**. |

**Later status** (the project document `RETRACERX_PHASE_D_STATUS_COMPLETED.md` and the Phase C
conversation record; not from this chat): the project document has D5(c), D5(d) and D6 from the
Phase C chat's addendum and D-D22 as "**DONE** — computed in Phase C"; its header calls
`plus_true` Stratum A the capability metric for the agent comparison, the final metric of record
still to be confirmed. ED3, ED9 and ED10-cand read there as they did at turn 115, each with a note
added. Details in §12.3.

### 4.15 Phase E — deployment and report (record E, §9)

No status document lists Phase E's open items. The rows are what the chat itself left open, and
the documenter's **[I]**. Phase E is the last chat of the project, so "later status" can only
draw on the project documents and the earlier records.

| item | raised at | state at the end of the chat | later status |
|---|---|---|---|
| The wording on 3-hop retrieval in the report's limitations and the README's roadmap | 88–91 | A new wording was offered at turn 91 ("Want me to update §11 of the report and the README roadmap with that grounded version?"). The user's next message asks for something else. Both files keep "the scoped lever" as far as the chat shows | none on record |
| Five references "not fully verified": an abstention survey, a leakage benchmark, PyKEEN, the model's own report, TransE | 73 | In a note under the reference list, to be completed "before submission" | none on record |
| The model's citation: "a distinct "Qwen3.5" report was not confirmed" | 71, 73 | Left to the user | none on record |
| Counts of Phase A to cross-check: nodes and edges, 70,380, ~217, 1,565 | 65, 67, 73, 77, 79 | Flagged five times, never done in the chat. They stand in the report, the README and both diagrams | The figures as the Phase A documents have them: §12.3 R7 |
| Is the graph derived from PrimeKG? Its licence | 68, 69, 71, 79 | The user's related-work table says so; the replies doubt it on the graph's size ("needs your confirmation"). The README states the derivation all the same | "PrimeKG" is in no project document (§12.3 R14) |
| The report's related-work section | 65, 67, 69, 71 | "still high-level and unverified"; not rewritten after the searches. The works of the reference list are not cited in the text **[I]** | none on record |
| The report's faithfulness table: two splits given as a band | 65 | Never filled in | The Phase C status document has both rows (§12.3 R10) |
| The report's paired table: no rows for drug_cold against graph-RAG and the baseline | 65 | Not added. Turn 65 names the two cells as not seen; turn 67 puts their MRR values into the recovery table, not their paired differences (§8.5 O44) | The Phase D status document has both (§12.3 R9) |
| `e1_up.sh` and the Compose file | 16–17 | Failed once; cause not found; never tried again. Both are in the README as the way to start the stack | none on record |
| The gate after its last edit | 7–8 | No run pasted | none on record |
| Which simple diagram the README embeds | 87 | "either rename this file over the original or tell me" — no answer | none on record |
| The three-part structure of the report | 80–85 | Discussed only; the user edits the file alone | none on record |
| A `NOTICE` file | 79 | Named in the README; not written | none on record |
| The demo recording; the diseases to show; the names of the nine picked diseases | 53, 64 | To be made by the user "as a screen recording separately". The query for the names is not shown run | none on record |
| A status document for Phase E | 27, 61 | Offered for "next session"; not written | The project holds none (owner, 2026-11-18) |
| The four parked criteria: linker accuracy, context precision and compression, semantic faithfulness, throughput | 63–64 | Parked by the user; not in the report | Throughput is OB-C4 of the Phase C status document |
| The two criteria set aside by the user: mechanistic plausibility, end-to-end latency | 62–63 | Not treated | Blinded plausibility is deferred in the Phase C and D status documents |
| A negative-control run: "fabricated diseases → expect abstention" | 63 | Suggested once | none on record |
| The provenance of the 319 and 323 negatives (ED10-cand) | 63, 65, 67 | Called open in the reply and three times in the report | Checked and declared closed in the Phase D chat, in no status document (§12.3 R12) |
| The dashboard | 59, 62, 72 | Written, dropped; the file remains, "optional" | none on record |
| Gene names on the graph's nodes; an on-demand explanation from the C7 generator; drawing a graph only when its expander is opened | 41, 43, 51 | Offered, not asked for | C7 was written and never run (Phase C record) |
| Word or PDF form of the report | 65 | Offered | none on record |
| The report file outside the repository, `/home/ec2-user/data/phaseE/` | 4 | Not mentioned in the chat **[I]** | none on record |
