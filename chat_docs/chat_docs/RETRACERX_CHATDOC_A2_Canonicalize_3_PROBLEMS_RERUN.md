# ReTraceRx — Conversation record: A2 (canonicalize the graph; pin Broad and repoDB; freeze the join keys) — Part 3 of 5: problems, open items, re-run recipe, enhancement hooks

Continues `RETRACERX_CHATDOC_A2_Canonicalize_1_RECORD.md` (§0–§4) and
`RETRACERX_CHATDOC_A2_Canonicalize_2_DELIVERABLES_DECISIONS.md` (§5–§7). The rules this record
follows, the evidence tags and the jargon are set out at the top and in §0 of Part 1. In brief:
**[V]** = visible in the chat transcript · **[I]** = the documenter's own inference or observation ·
**[U]** = not recoverable from the transcript. *App. A, D, E* are in Part 4; *App. C* is in Part 5.

This part is the chat as it stood. Information from later project documents appears only where it
is headed "later status", and in §12.3. Those documents are
`RETRACERX_PHASE_A_STATUS_COMPLETED.md` ("status doc") and
`ReTraceRx_PhaseA_Data_Foundations_HowTo_v2.md` ("how-to v2"). IDs of the form D4 or E23 are the
status doc's.

The re-run recipe is **§10**; the list for the capability iteration is **§11**.

---

## 8. Problems and corrections

### 8.1 Failures hit while running (in order)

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

### 8.2 The disease-key question, step by step

| step | turn | what was known | conclusion drawn |
|---|---|---|---|
| 1 | 27–28 | M3: `umls_cui` on 1,073 of 36,345 `DIS` (2.95%) | "the real news"; the assistant bets the IDs sit in `concept_ids`. |
| 2 | 37–38 | `concept_ids` is non-empty on 3.0% — the same nodes | "My hypothesis was wrong." And 36,345 is the wrong denominator: only diseases with drug edges matter. |
| 3 | 41–42 | 2,466 `DIS` touch a drug; 1,073 of them have `umls_cui` (43.5%); 422 more have `xrefs` | `xrefs` is a second route; estimate about 60%. |
| 4 | 44–50 | After three fixes: 811 via `xrefs`, 1,479 by either route (60.0%), 406 added | 987 drug-touched diseases stay keyless. |
| 5 | 78–82 | Against repoDB: 717 of 1,462 CUIs by native key; still 717 with the cross-reference CUIs | The extra CUIs are for diseases repoDB never names. |
| 6 | 93 | Headroom: 106 unmatched CUIs have a name-alike; 637 have none; the keyless nodes are 897 EFO, 35 MONDO, 2 DOID | A MONDO/DOID bridge "is close to useless here". |
| 7 | 94–96 | — | No crosswalk (D9); 49.2% recorded as a boundary. |

### 8.3 Statements the chat itself corrected

| said at | statement | corrected at | correction |
|---|---|---|---|
| 2 | Drugs, diseases and `DRG-DIS` will "take the stratified struct path" | 12–13 | Everything is read from the flat pair; the typed path does not exist under A1's decision. |
| 6 | The first shape-dump command | 10 | "badly written — it only descended into the first two keys". |
| 12, 14 | Decoding 21.8M rows of JSON will be the long step | 26 | 9.6 s for the largest label; no rewrite needed. |
| 1 | 12 undirected labels | 32 | 13; "The 12 is mine". |
| 28 | UMLS IDs probably live in `concept_ids` | 38 | "My hypothesis was wrong, and cleanly so." |
| 28, 36 | `umls_cui` coverage is 2.95% | 42 | "43.5%, not 2.95%. M3's denominator was wrong". |
| 38 | The drug-touched figure may be about 3% too (a guess) | 42 | 43.5%. |
| 42 | `xrefs` would bring it to "roughly 60% (1,495/2,466)" | 50 | Measured 1,479 of 2,466 (60.0%). |
| 44 | `xrefs` holds text on every label | 46 | "Real regression, mine": per-label shape. |
| 48, 58 | InChIKey is "the only drug bridge"; a DrugCentral `struct_id` shortcut might serve repoDB | 62, 78 | repoDB's export has no `struct_id`; DrugBank IDs in `source_ids` reach 80.0%. |
| 60 | DrugBank as a cross-reference: possible but unmeasured, set among cautions | 80 | "Your instinct was right and my framing buried it under a caveat." |
| 62 | Both Broad files are "dated 8/19/2025" | 68–70 | Three different dates exist — file name, page label, header; the header (`8/18/2025`) is the version. |
| 66 | "those two Broad files are different vintages" | 70 | "My mismatch warning was wrong; ignore it." |
| 62–70 | InChIKey is Broad's only bridge | 74 | "I was wrong": the sample file has `pubchem_cid`. (Turn 78 then found no PubChem ID on OKG drugs, so the route yields nothing.) |
| 75–78 | Launched 9,009; 72.1% reach OKG | 78–82 | 2,718 compounds; 63.8%. |
| 62 | Broad's FAQ forbids redistribution for commercial purposes | 86 | The annotations are CC-BY 4.0; the restriction attaches to the physical library — but the files' own `!Restrictions` line still says non-commercial. |

### 8.4 Small operational confusions

| turn | what happened | resolution |
|---|---|---|
| 15 | After the turn-12 fix, only some of the changed files were replaced on the box; the error repeated. | Both messages come from `a2_common.py`; checks in App. D4. |
| 17 | The script on the box was named `a2_source_policy_2.py` — **[I]** a second download of a file of the same name. | None discussed; the run succeeded. |
| 29 | The inline check of turn 28 "doesn't run well as is". | Rewritten as a script. |
| 33 | Three files were handed over at turn 32; which to run? | Only the gate script; the others are a module and the test harness. |
| 65 | The probe command was pasted on one line with its line-continuation backslashes. | A one-line command. |
| 65–73 | The drug file is `repurposing_drugs_20200324.txt` at turn 65 and `repo-drug-annotation-20200324.txt` in the manifest at turn 73. | Not discussed. The pin command of turn 70 names the first; the manifest shows the second. |
| 75 | The probe's output was too long to see in full; the visible part was pasted. | The reply worked from the part it had. |
| 85 | The user understood that InChIKeys could only be had from a Broad public API. | There is no API; the sample file has them. |
| 87 | "sample" had been read as a statistical sample. | It is a physical specimen. |
| 89 | The question places the cross-references in the per-type disease file. | They are also in the flat `nodes.parquet`, which is what A2 reads. |

### 8.5 The documenter's observations **[I]**

Things noticed while documenting; none is stated in the chat.

| # | observation | basis |
|---|---|---|
| 1 | **The census cross-check reads the wrong block and passes anyway.** Every run prints `census cross-check OK: nodes_total = 190,531 (.reference_release.nodes)`. `reference_release` is the census's copy of the published 1.0 figures; the pinned graph's own totals are under `variants.full`. The check passes because the two releases have equal totals. | App. C1, C7, C11, C16, C17; A1 record §5.1. |
| 2 | **"`description` is null on every node" is not shown by any output in the chat, and one paste points the other way.** The claim first appears at turn 36 ("came back absent from every label's properties"), whose input is the empty turn 35. The one disease node printed at turn 37 has a filled `description` inside `properties_json`. Either the promoted column is empty although the source text has descriptions, or the claim came from something not stored. The chat never returns to it; both handovers and `KNOWN_ISSUES.md` §12 carry it as verified. | App. C13; turns 36, 50, 56, 98, 106. |
| 3 | **717 and 719 are both called the native disease reach.** The probe gives 717 (turn 82); the headroom script gives 719 (turn 93) and that is the figure stamped into `a6_keys.json`. The chat does not remark on the difference; the handover's self-check uses 719 throughout. | App. C22; turns 82, 94, 98. |
| 4 | **The `DIS` prefix list is six nodes short.** The ten listed prefixes sum to 36,339, not 36,345; the display hid one row (`…`), which by A1's histogram is `DOID` with 6. The handover's self-check passes because it tests "≤ 36,345". | App. C14; turn 98. |
| 5 | **Two different compound counts.** The drug file has 7,540 rows (App. C21); turn 88 speaks of "22,612 physical vials of 7,236 compounds". Turn 86 also says about 304 compounds are missing from the sample file; 7,540 − 7,236 = 304. | App. C21; turns 86, 88. |
| 6 | **Three steps have no output in the chat**: `a4_broad_join.py`, `a6_freeze_keys.py` and the repoDB pin (App. D10). The handover lists all three results as produced. At turn 96 the assistant remarks that the box's probe file was written with "the *older* result keys" and then tests only on the fixture; if that were so, `a6_keys.json` would carry empty coverage values until the probe is re-run. Nothing in the chat shows the file. | Turns 86, 96, 98. |
| 7 | **The "[A2 confirmed]" stamp on the temporal split overstates what A2 did.** A2 read release 2.0 only; "70,380 in both releases" is A1's comparison. A2 confirmed that the canonical tables reproduce the census of 2.0. | Turn 106. |
| 8 | **IDs without a `:` or `_` get no `id_prefix`.** The split pattern requires one of the two. ChEMBL and Ensembl IDs have neither. The chat does not mention it; its prefix tables are for `DIS` only. | Script text, turn 1. |
| 9 | **`a2_decisions.json` and `a6_keys.json` change on every run** (a fresh `generated_at` / `decided_on`), so their bytes are not stable even when their content is. | Script text, turns 1, 96. |
| 10 | The decision text for `undirected` in `a2_decisions.json` calls the column `edge_key`; the column is `endpoint_key`. | App. A2. |
| 11 | Small slips in the replies: the handover's self-check has 19 named checks, the reply says 20; "11 manifests" where the table lists 9 (11 with the two graph outputs); turn 30 describes the 13 undirected labels as "all *-GEN plus DRG-* plus GEN-GEN" (the list has `DIS-PHE` and three `EXP-*` labels and no `GEN-GEN`); turn 102 says "21 or so labels" are one-to-one where the count is 22. | Turns 30, 98, 102. |
| 12 | `fetched_utc` in both source manifests is the time the pin command ran, not the time of download. | App. D10, D12. |
| 13 | The second handover was written twice in turn 98 (a file-creation call, then a shell overwrite); the two texts differ only in a few symbols in §8–§9. | Turn 98. |
| 14 | The identifier inventory in Part 1 of the probe is a 4,000-node sample ("drugbank×2,114 in a 4,000-node sample"); the 39.8% for `source_ids` in the handover is not traceable to a stored output. | Turns 78, 98. |

### 8.6 Errata numbering

The chat's second handover numbers its errata E1–E15; the status doc keeps those numbers. Where each
was first stated:

| erratum | first stated | erratum | first stated | erratum | first stated |
|---|---|---|---|---|---|
| E1 | turn 32 | E6 | turns 46, 50 | E11 | turn 68 |
| E2 | turn 36 (gate G4 since turn 27) | E7 | turn 62 | E12 | turns 74, 88 |
| E3 | turn 42 | E8 | turn 62 | E13 | turns 74, 78 |
| E4 | turn 36 | E9 | turn 62 | E14 | turn 82 |
| E5 | turn 42 | E10 | turn 86 (the user's observation, turn 85) | E15 | turn 78 |

Several replies say an item is "for HOWTO_ERRATA" (turns 2, 32, 48, 68). The chat does not show
`HOWTO_ERRATA.md` being edited; the items reached the handover's errata list.

---

## 9. Open and deferred items at the end of the chat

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

---

## 10. Re-run recipe — A2 and the key measurements on a fresh machine

Commands are the chat's (the second handover's §8 and the turns named). Expected output is what the
user's pastes showed. Notes marked "later status" come from later project documents.

### 10.1 What must exist before A2

| item | from | check |
|---|---|---|
| The repo clone, `.venv-data`, `scripts/okg_env.sh` | A0, A1 | `source .venv-data/bin/activate && source scripts/okg_env.sh` succeeds |
| The 41-file snapshot under `data/okg_cache/doi_10_7910_DVN_IYNGEV/2.0/` | A1 | `a1_pin_okg.py` (see the A1 record §10) |
| `data/manifest/okg_manifest.json`, `okg_census.json`, `okg_dispute_audit.json`, `a1_decisions.json` | A1 | `ls data/manifest/{okg_manifest,okg_census,okg_dispute_audit,a1_decisions}.json` |
| The twelve scripts of §5.1 and `tests/a2_fixture.py` | the repository | — |

### 10.2 Steps

**Every session** (repo root):

```bash
export PATH="$HOME/.local/bin:$PATH"
source .venv-data/bin/activate && source scripts/okg_env.sh
export PYTHONPATH="$PWD/scripts"          # a2_common is imported by the a2_* scripts
```

**Steps 1–4 — canonicalize.**

```bash
python scripts/a2_source_policy.py        # -> a2_source_policy.json, a2_decisions.json
python scripts/a2_canon_nodes.py          # -> canon_nodes.parquet        (seconds)
python scripts/a2_canon_edges.py          # -> canon_edges/*.parquet       (~17s)
python scripts/a2_verify_canon.py         # gates + M1-M5; exit 1 => do not proceed
```

| step | expect | see |
|---|---|---|
| 1 | `41 files, 27 with a published-MD5 dispute`; `14 verified / 27 disputed-but-benign / 0 unadjudicated`; `restricted to 2/41`; `routed 10 node labels / 27 edge labels`; `labels sourced from non-verified files: 0` | App. C7 |
| 2 | An `xrefs` line under `ANA`, `BPO`, `CCO`, `DIS`, `MFN`, `PHE` ("List(String), parsed as VOCAB:LOCAL") and under `GEN` ("List(Struct) with .source/.id"); none under `DRG`, `EXP`, `PWY`; **no WARN line**; `190,531 rows` | App. C17 |
| 3 | 27 lines of per-label counts as in §6.3; `wrote 27 label files, 21,813,816 rows` | App. C11 |
| 4 | Nine `[PASS]` lines; G5 reads `13 undirected labels (census .directionality: 13)`; M1 lists 13 labels stored once and none both ways; M3 0.623 / 0.0295 / 0.9968; M4 5,761 self-loops, 0 duplicates; M5 as in §6.6; `A2 gates all pass.` | App. C16 (M5 there predates the final fix; final values in §6.6) |

Optional, read-only: `python scripts/a2_diag_undirected.py` (App. C12),
`python scripts/a2_diag_dis_keys.py` (App. C14), and `python scripts/a2_canon_edges.py --only <LABEL>`
to rebuild one label. The fixture: `python tests/a2_fixture.py /tmp/a2fix`.

**Step 5 — get and pin the Broad files.** From the Repurposing Hub page
(`https://repo-hub.broadinstitute.org/repurposing`), download the "Drug Information" and "Sample
Information" latest-version files into `data/sources/`. The chat gave `curl -fLO <link>`; the sample
link was `https://repo-hub.broadinstitute.org/public/data/repo-sample-annotation-20240610.txt`
**[V]** (turn 67), and the drug file on the box was `repo-drug-annotation-20200324.txt` **[V]**
(App. C21) — by the chat's URL pattern the same folder **[I]**.

```bash
grep -i -m1 'file_date' data/sources/repo-sample-annotation-20240610.txt
grep -i -m1 'file_date' data/sources/repo-drug-annotation-20200324.txt
```

(Adapted from App. D11, which names the drug file `repurposing_drugs_20200324.txt`.) Both files gave
`8/18/2025` in the chat. Then run the pin command of App. D12 **after changing its
`"drug"` path to the real file name** — it writes `data/manifest/broad_manifest.json`; compare with
App. C21 (SHA-256 values, 7,540 and 22,612 rows).

**Step 6 — get and pin repoDB.** Manual: `https://unmtid-shinyapps.net/shiny/repodb/` → "Download
the full repoDB Dataset" → `full.csv`; copy it to `data/sources/repodb_full.csv`; run the pin command
of App. D10 — it writes `data/manifest/repodb_manifest.json`. Expect 13,558 rows, 10,602 unique
pairs, 2,381 drugs, 1,462 CUIs, and the four status counts of §6.9. The chat never showed this
file's SHA-256 **[U]**.

**Steps 7–10 — keys.**

```bash
python scripts/a4_broad_join.py   --drug data/sources/repo-drug-annotation-20200324.txt --sample data/sources/repo-sample-annotation-20240610.txt
python scripts/a5_key_probe.py    --broad-drug data/sources/repo-drug-annotation-20200324.txt --broad-sample data/sources/repo-sample-annotation-20240610.txt --repodb data/sources/repodb_full.csv
python scripts/a6_dis_headroom.py --repodb data/sources/repodb_full.csv
python scripts/a6_freeze_keys.py          # reads the two probes -> a6_keys.json
```

Keep each command on one line, or end every continued line with a backslash as the last character.

| step | expect | see |
|---|---|---|
| 7 | `data/canon/broad_compounds.parquet`, one row per compound ("expect ~7,540 rows", turn 86) | no output in the chat **[U]** |
| 8 | Launched 2,718; reaching OKG 1,734 (63.8%); repoDB drugs 2,381, by node ID 422, by properties 1,905; repoDB CUIs 1,462, native 717, with cross-references 717; 148 multi-key compounds | reply at turn 82; output **[U]** |
| 9 | Every figure of §6.10 | App. C22 |
| 10 | `wrote …/a6_keys.json` and three summary lines: 1,734/2,718, 1,905/2,381, 719/1,462 | reply at turn 96; output **[U]** |

After step 10, open `a6_keys.json` and confirm no coverage value is empty **[I]** (§8.5 #6).

### 10.3 Checkpoints at a glance

| checkpoint | value |
|---|---|
| Canonical nodes / edges | 190,531 / 21,813,816 in 27 files |
| Gates | 9 of 9 pass |
| Undirected labels | 13, each stored once |
| Leakage surface | 7 pairs, 79,949 edges; `DRG-DIS` = 70,380 |
| Self-loops / duplicates | 5,761 / 0 |
| Key coverage inside OKG | `inchi_key` 62.3% of `DRG`; `umls_cui` 2.95% of `DIS` (43.5% of the 2,466 drug-touched; 60.0% with cross-references); `symbol` 99.68% of `GEN` |
| (label, relation) pairs | 57 (App. D13) |
| Broad | 7,540 / 22,612 rows; `!File_date` 8/18/2025 |
| repoDB | 13,558 rows; 10,602 pairs |
| Frozen reach | 1,734 / 2,718 · 1,905 / 2,381 · 719 / 1,462 |

### 10.4 If a step stops

| message | meaning | do |
|---|---|---|
| `FATAL: could not find a file list in …okg_manifest.json`, or `WARN: unrecognised shape … UNKNOWN` | An early `a2_common.py` is being imported. | App. D4: check which copy is imported; clear `__pycache__`. |
| `ComputeError … as null` in the edge step | An early `a2_canon_edges.py` (before turn 22). | Use the repository version. |
| `ComputeError … "Object(…)" as string` in the node step | The turn-44 `a2_canon_nodes.py`. | Use the repository version. |
| `WARN: <label>: xrefs present but not promoted` | The policy file was written with a small node sample. | Re-run step 1 with the current script, then step 2. |
| `[FAIL] G5 … (census 12)` | An early gate script or constant. | Use the repository versions; do not edit the expected value by hand. |
| Node or edge step stops on a row count; G1 or G3 fails | The cache holds a different release from the one the census describes. | Stop; go back to A1's drift check. |
| `FATAL: the two Broad files are different vintages` | If the two dates differ only by trailing tab characters: the pin command lacks `.strip()`. If they truly differ: the files are not a matching pair. | Use App. D12 as printed; otherwise download both again. |
| `error: unrecognized arguments` | Backslashes pasted mid-line. | One line. |
| `FATAL: … missing. Run its probe first` | `a6_freeze_keys.py` found no probe file. | Run steps 8 and 9. |

### 10.5 Traps already handled — do not re-solve

- Do not prefer the per-type files: A1's `source_tables` excludes them, and the flat pair is the
  verified one. `--stratified-policy` changes nothing on this pin.
- Do not take a decode type from a sample, and do not assume one `xrefs` shape.
- Do not join edges on (`from`, `to`); use `endpoint_key`, copied, not rebuilt.
- Do not read 2.95% as the disease-key coverage that matters; the population is the 2,466
  drug-touched diseases.
- Do not join Broad's drug file to its sample file row by row; aggregate per compound first.
- Do not treat the file-name date or the page label as Broad's version; `!File_date` is.
- Do not read the numeric item in `source_ids` as any particular vocabulary.
- Do not use `Terminated` alone as the negative class; do not compare row counts with the repoDB
  paper's pair counts.
- Do not build a MONDO or MeSH crosswalk to lift the disease reach (D9).
- Do not confuse the 984 Launched compounds with no OKG node with A1's 982 drugs outside the LCC.

### 10.6 Later-status notes and what could differ on a fresh machine

- **Disease reach.** `a6_freeze_keys.py` will stamp 719 again. The project's operative figure is
  717 of 1,462 (49.0%), re-frozen at A6 with the native `umls_cui` column only (status doc D27, E23).
  Do not alter `a6_keys.json` to match; the A6 scripts carry the correction.
- **`broad_compounds.parquet` must be on disk before A4** (status doc A4-1: it was not, and was
  rebuilt with the step-7 command).
- **Broad's files can change behind the same links.** A fresh download may carry another
  `!File_date` and SHA-256; then every Broad figure here (7,540, 2,718, 1,734, 148) may move, and the
  difference should be recorded, not forced to match. The same holds for a new repoDB build.
- **The compound total is 7,540**, not 7,236 (status doc E21); 7,236 is the number with any InChIKey.
- **Paths.** The status doc's A4 and A5 run orders use the file names of steps 5–7. The how-to v2's
  A5 snippet reads `data/sources/repoDB_full.csv` (different capitals) — §12.3 R9.
- **How-to v2's appendix** lists the commands of steps 1–4 and 7–10, with placeholders for the file
  names. It has no download or pin step for Broad and repoDB: the two pin commands exist only in
  this chat (App. D10, D12).
- **`a1_keycoverage.py`**: the gate script still prints "a1_keycoverage.py is the A6 gate"; it was
  retired without being run (D28).
- **Script copies.** On the original box at least one script carried a `_2` suffix (§8.4). Use the
  repository's names; if a run reproduces a failure of §8.1, suspect an old copy first.
- **Polars.** Replies at turns 44 and 62 mention deprecation warnings about a changing default
  (`empty_as_null`) and code written to avoid them; the environment is the one locked in A0/A1.
- **The census cross-check** compares with the `reference_release` block (§8.5 #1). With the same
  pinned release this is harmless.
- **Next in execution order** was A3 (Neo4j), then A4.

### 10.7 Time and resources

Edge step 17.4 s; largest label 9.6 s; node step "seconds". The probe, headroom and join scripts
were not timed in the chat. Output sizes on disk were not stated **[U]**. No GPU, no network except
for the two downloads.

---

## 11. Enhancement hooks

Ideas, limits and unanswered questions this chat leaves for a capability iteration. "(chat)" marks
ones the chat itself raised; the rest are the documenter's **[I]**.

| # | hook | why it matters |
|---|---|---|
| 1 | **Check `description`** by counting nodes whose `properties_json` has a non-empty description and comparing with the promoted column (§8.5 #2). | If the text exists, the graph database and the demo lost a display and retrieval field through a promotion fault, not a data gap. |
| 2 | **The ~106 name-alike CUIs** are diseases present under a different CUI — "a UMLS synonymy problem"; the tool would be UMLS concept-to-concept links (MRREL / MRCONSO), not an ontology bridge (chat). | The only measured route to lift the 49% disease ceiling — by about 7 points at most. |
| 3 | **637 repoDB conditions are absent from the graph** (symptoms, organism-specific infections, clinical states) (chat). | A different or supplementary gold set, or added condition nodes, would be needed to evaluate them. |
| 4 | **6,320 drugs have no InChIKey**; biologics cannot have one, so the Broad route excludes them by construction (chat). The structure-recovery test (App. D8) was never run. | Candidate coverage; a stated limitation for the write-up. |
| 5 | **The numeric item in `source_ids`** is unattributed (chat). Identifying it could open a second drug key. | 20% of repoDB drugs and 36% of Launched compounds do not reach the graph. |
| 6 | **Cross-reference vocabularies on disease nodes** (MedGen, MeSH, OMIM, Orphanet, SNOMED …) are promoted as `xref_vocabs` but unused. | Ready bridges to gold sets keyed on those vocabularies. |
| 7 | **Only `sources` is promoted from edge properties.** Everything else on an edge stays inside `properties_json`. | Evidence scores or other edge attributes may be useful as path context or weights. |
| 8 | **`sources_indirect` is empty on the two largest labels** (`ANA-GEN`, `DRG-DRG`) (chat). | Any provenance weighting would treat them as unsourced. |
| 9 | **drugrepurposing.info** was dropped for licence and effort reasons, not for lack of value (chat): 888 compound–indication links with literature references. | Qualitative case studies; an independent evaluation set. |
| 10 | **Negatives are four-level and per trial** (chat). `phase` and `DetailedStatus` are untouched. | Graded negatives (for example by phase or reason for termination). |
| 11 | **OBA and other attribute nodes** sit under the `DIS` label (chat). | Any "all diseases" loop or statistic is inflated about 14-fold relative to drug-touched diseases. |
| 12 | **The census cross-check** should read the pinned variant's totals (§8.5 #1). | It would not catch a real difference on a release whose counts moved. |
| 13 | **Source pins are pasted one-off commands**, not repository scripts; `fetched_utc` is the run time (§8.5 #12). | A re-run depends on this record's appendix. |
| 14 | **Generated decision files are re-stamped on every run** (§8.5 #9). | A byte-level pin of the decision files is impossible as written. |
| 15 | **The probe's identifier inventory is a 4,000-node sample.** | Rare identifier fields could be missed. |
| 16 | **The fixture** reproduces every failure in §8.1 but there is no record of it running on the box or in an automated check. | A regression suite for the next change to these scripts. |
| 17 | **Broad's licence line** ("non-commercial use only") conflicts with the page's CC-BY 4.0 (chat). | Matters if the project's outputs are redistributed. |
| 18 | **Trust and version of CUIs**: cross-reference CUIs versus curated ones; repoDB's UMLS 2022AA versus whatever OKG used (chat, unverified). | A source of silent mismatches on the disease join. |

---

## 12. Gaps and reconciliation

### 12.1 Coverage ledger

| what | count | where in this record |
|---|---|---|
| Turns read | 107 of 107 (0–106) | §4, one row per exchange |
| User messages | 53 | §3.2 — instruction messages word for word; pastes in App. C |
| Pasted outputs | 23 | App. C1–C23 (elisions marked: the repeated file list in C17, M1–M4 in C16) |
| One-off commands | 13 | App. D1–D13 |
| Scripts written | 12, plus the fixture | §5.1 — listed, with edit history; not reprinted |
| Decision files | 2 | App. A1 (`a6_keys.json`), App. A2 (`a2_decisions.json`) — the wording held by the generating scripts |
| Documents | 3 (two handover versions, `KNOWN_ISSUES.md`) | §5.2 — mapped, not reprinted |
| Chat-only texts | 1 | App. E1 (relationship-type record, turn 104) |
| Assistant explanations not reprinted | turns 4, 24, 40, 58, 60, 84, 88, 100, 102 | summarized in §4, §7, §8 |

### 12.2 Not recoverable from the transcript **[U]**

| item | turn | effect |
|---|---|---|
| The A1 handover checklist and the how-to as uploaded | 0 | The how-to exists as a project doc; the handover is known only by one quoted sentence. |
| User message, empty in the stored chat (passing gate output) | 35 | The first full pass is known from the reply; the same gates are visible at turn 47. |
| Gate output after the node rebuilds | 49, 53 | Final M5 figures and the vocabulary ranking are taken from the replies and the handover. |
| The first probe output ("what is visible") | 75 | The two faults and the 80.0% finding are known from the reply at turn 78. |
| Assistant message and user message, empty in the stored chat | 76, 77 | Unknown. |
| User message, empty (corrected probe output) | 81 | All Broad and repoDB reach figures are quoted from the reply at turn 82. |
| The Broad browser screenshot | 85 | The reply's column table shows what it contained. |
| `KNOWN_ISSUES.md` as uploaded | 105 | Three passages and the header are quoted in the edits. |
| Output of `a4_broad_join.py`, `a6_freeze_keys.py`, the repoDB pin; the content of `repodb_manifest.json`, `a5_key_probe.json`, `a6_keys.json` on the box | — | Whether and when they ran is not shown; the repoDB SHA-256 is unknown. |
| All sandbox tool output | throughout | Sandbox results are the replies' statements. |
| Web pages the assistant fetched | 40, 62, 86 | The facts taken from them are as the replies state them. |
| Dates of most of the work; commit and push | — | Two date clues only (§1). |

### 12.3 Reconciliation against the project documents

Compared with `RETRACERX_PHASE_A_STATUS_COMPLETED.md` (status doc),
`ReTraceRx_PhaseA_Data_Foundations_HowTo_v2.md` (how-to v2) and the A1 and A3 conversation records.

| # | topic | this chat | project documents | note |
|---|---|---|---|---|
| R1 | repoDB disease reach | 717 (probe, turn 82), then 719 (headroom, turn 93), frozen as 719 = 49.2% | 717 of 1,462 = 49.0%; "the old 719 double-counted 2 CUIs via `concept_ids`" (E23, D27) | Superseded later. How-to v2 still prints 719. |
| R2 | Broad compound count | "7,236 compounds" (turn 88; handover E12) | 7,540 compounds; 7,236 carry any InChIKey (E21) | Superseded later. The 7,540 is visible in this chat (App. C21). |
| R3 | Compounds with no sample row | "~304" (turn 86) | 18 have no sample row; 304 is the number without any key **[I]** (7,540 − 7,236) | The chat's sentence conflates the two. |
| R4 | Shared InChIKeys | "~75 OKG DRG nodes share an inchi_key" (10,446 nodes, 10,371 keys) | E14 resolved by E18 (A3: 69 same-name duplicate groups); full population 75 same-key groups (E24) | Consistent; refined later. |
| R5 | `broad_compounds.parquet` | Listed as produced in both handovers | "A2 output was not persisted"; rebuilt at A4 (A4-1) | The chat shows no run of the join. |
| R6 | A6 open rules | Three open, one clean | All resolved (D23–D26) | Consistent. |
| R7 | Relationship type | Recommended composite, "not yet frozen" | D13 (composite, 57), D12 (re-import), D14 (shared `Node` label) | Recommendation adopted at A3. |
| R8 | Negative class | Recommendation (handover §4) | D21 | Adopted at A5. |
| R9 | repoDB file name | `data/sources/repodb_full.csv` | Status doc: same. How-to v2 A5 snippet: `data/sources/repoDB_full.csv` | How-to v2 differs in capitals. |
| R10 | `a1_keycoverage.py` | "the formal gate"; printed by the gate script | Retired, never run (D28) | Superseded later. |
| R11 | `description` | Null on every node — asserted, not shown (§8.5 #2) | E4 OPEN: "NULL on all 190,531 nodes"; A3 did not load it (D15) | Carried forward unchanged; the contrary paste (App. C13) is unexplained. |
| R12 | `id_prefix` | Derived for every node (schema); not examined beyond `DIS` | Null on 76,585 nodes (40%): all ChEMBL drugs and Ensembl genes (E19) | Found at A3; follows from the split pattern (§8.5 #8). |
| R13 | `name` | "promoted"; "use `name`" | Null on 4,254 nodes (E19) | Found at A3. |
| R14 | "984 unscoreable" | 170 without a key + 814 with a key but no node | "984 are unscoreable vs OKG (no OKG node)"; 2,548 carry a key | Consistent. |
| R15 | Candidate universe | 1,734 Launched compounds | 1,734 is before removing drugs outside the LCC; whitelist 1,700 nodes (E22) | Refined later. |
| R16 | Failure log | Nine entries (#1–#9) | A2-1 … A2-9, same order | Consistent. The tab-padding failure (turn 71) is in neither list; `KNOWN_ISSUES.md` §14 mentions it. |
| R17 | Census cross-check | Reads `.reference_release` (§8.5 #1) | A3-2: "Census totals assumed top-level; really `variants.<variant>`" — fixed in A3's own module | Whether `a2_common.py` was changed is not stated. |
| R18 | Circularity | To be measured | 94.5% (A5) | Done later. |
| R19 | Temporal split | "Treat it as dead" | Dropped (D32) | Consistent. |
| R20 | Self-loops, orientation | Kept; left to A8 | Dropped from the triples only (D-A8-3); single orientation (D-A8-2) | Consistent with "A2 does not edit". |
| R21 | Errata E1–E15 | Raised here | Same numbers; all OPEN except E14 (resolved by E18) | Consistent. |
| R22 | Decision register | Six "frozen decisions (A2)" plus the keys and the ruling | D4–D11 | D4–D8 are the handover's six (its items 2 and 3 are both D5); D9–D11 come from the key work. |
| R23 | Edge-step time | 17.4 s | "17.4 s" (how-to v2), "~17s" | Consistent. |
| R24 | Dates | Clues: 2026-07-15, 2026-07-17 | Status doc's changelog gives no date for A2; A3 is dated 2026-07-23 | Consistent. |

### 12.4 How this record was checked

- All 107 turns were read through the conversation tool, page by page, and noted as they were read;
  the notes list every turn.
- Pasted outputs and one-off commands were transcribed into App. C and App. D as each page of the
  transcript was read; markup escapes introduced by the tool were converted back and checked for.
- Every count in §6 was traced to a paste (App. C) or, where the paste is not stored, to the reply
  that quotes it, and marked accordingly.
- Re-computed: the 27 per-label edge counts sum to 21,813,816; 57,601 + 11,718 + 1,061 = 70,380;
  the ten listed `DIS` prefixes sum to 36,339; 57 − (23 + 5 + 3 + 2 + 2) = 22; 2,718 − 1,734 = 984;
  1,108 + 127 = 1,235 and 1,235 / 4,627 = 26.7%; 743 − 106 = 637; 10,446 − 10,371 = 75; the 13
  `true` entries in the census array printed in App. C12.
- Later-status notes were taken from the status doc and how-to v2 as read in this session, and
  appear only in the "later status" columns, §10.6 and §12.3.
- Tables were checked mechanically for column counts; section references were checked against the
  headings of all five parts.
