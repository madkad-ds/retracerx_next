# ReTraceRx — Conversation record: A5 (repoDB gold set) — Part 2 of 3: decisions, problems, re-run recipe, enhancement hooks

Continues `RETRACERX_CHATDOC_A5_repoDB_Gold_Set_1_RECORD.md` (§0–§6). The rules this record follows,
the evidence tags and the jargon are set out at the top and in §0 of Part 1. In brief:
**[V]** = visible in the chat transcript · **[I]** = the documenter's own inference or observation ·
**[U]** = not recoverable from the transcript. *App.* references point into
`RETRACERX_CHATDOC_A5_repoDB_Gold_Set_3_EVIDENCE.md` (Part 3).

This part is the chat as it stood. Information from later project documents appears only where it
is headed "later status", and in §12.3.

The re-run recipe is **§10**; the list for the capability iteration is **§11**.

---

## 7. Decisions

"Later status" is taken from the project docs `RETRACERX_PHASE_A_STATUS_COMPLETED.md` ("status doc",
as of the end of A8) and `ReTraceRx_PhaseA_Data_Foundations_HowTo_v2.md` ("how-to v2"), not from
this chat. D20–D22 are the numbers the chat itself gave these decisions when it wrote them into the
status document at turn 17 (text in App. A3).

### 7.1 Frozen decisions

| ID | decision | rationale | alternatives rejected | decided by | later status |
|---|---|---|---|---|---|
| D20 | **Approved wins.** A pair whose trials carry more than one status is a positive if any trial was approved. | "614 pairs carry >1 trial status; Approved is the strongest evidence a pair is a true positive. Frozen with the conflict count as its warrant." | None is discussed in the chat **[I]**. | How-to v2 ("Freeze the resolution rule"), adopted by the assistant at turn 1; written up as D20 at turn 17. | Stands. |
| D21 | **The negative class is Terminated + Withdrawn + Suspended** — pairs with at least one such trial and none approved. | "E7: `status` has four levels; Terminated alone drops 1,235 rows (26.7% of the non-approved set) — real failures missing from the negative class." | Terminated alone. | The status document (E7) and how-to v2, adopted at turn 1; written up as D21 at turn 17. | Stands. 1,425 of the 2,212 negatives proved evaluable at A7. |
| D22 | **A5 resolves repoDB to the graph for measurement only** (coverage and circularity). Emitting the crosswalks and every collapse rule stay with A6; the 21 CUIs on two disease nodes are "left-joined and flagged, not merged". | "Keeps A5 scoped." | Collapsing the 21 CUIs at A5; assuming the disease join is one-to-one. | Assistant, turn 1 ("Scope boundary"); written up as D22 at turn 17. | Stands. A6 emitted the crosswalks and froze the disease collapse rule (D25); A7 applied it (D31), which took the evaluable positives from 3,969 to 3,943 (E26, D34). |

### 7.2 Design choices recorded in the scripts or the replies

| choice | rationale | turn |
|---|---|---|
| Every expected number is read from a manifest file; none is typed into a script | "Gates read expected numbers from manifests, never from a copied sentence". | 1 |
| A wrong key path stops the script and prints the keys that are there (`dig()`) | The exact key paths "I could not verify from here"; "a loud, specific FATAL costs seconds; a silent wrong number costs the phase." | 1 |
| DrugBank IDs are taken from `source_ids` by their shape; other elements of the list are ignored | The list is unlabelled; "the bare numeric element must not be read as any vocabulary". | 1 |
| The script stops if one DrugBank ID is found on two drug nodes | E18 says there is none; otherwise "a drug-side collapse rule would be required". | 1 |
| Diseases are joined on the `umls_cui` column alone | Adding the cross-reference CUIs "produces **zero** extra matches (D9) — skip it". | 1 |
| The 21 CUIs on two nodes are counted and left alone; a pair on such a CUI is listed once per node in `repodb_resolved.parquet` | "A **1:1 join assumption would silently duplicate gold pairs and corrupt holdout counts** downstream, so flag the count and defer." | 1 |
| Evaluable positives are counted as distinct graph pairs with both sides resolved | "A7's definition; measured here". | 1 |
| Circularity is matched on the two endpoint IDs in sorted order — not on (`from`, `to`), not on a rebuilt `endpoint_key` | `DRG-DIS` edges are stored once, in the source's direction; "rebuilding the key with the wrong separator matches nothing, silently". | 1 |
| The circularity script first gates the number of indication edges against `a2_integrity.json` | Same rule as the first row. | 1 |
| Whitespace is stripped on both sides of the disease join | "the how-to's A6 rule — likely the exact cause". | 11 |
| The disease-reach gate tolerates a difference of up to 5 and prints a warning; the drug-reach gate stays exact | It "records the measured value, still FATALs on real drift"; "Drug side stays strict since it matched exactly." | 11 |
| The 717-versus-719 difference is written up as an erratum; the 719 stays in the status document, annotated | "I flagged it rather than silently overwriting the 719, since your convention is to record what was believed alongside what's true." | 17 |
| In both documents, inconsistencies with earlier points are written as separate points, and the earlier text is kept | The user's instruction at turns 16 and 18; "never deleting superseded rows". | 17, 19 |
| The changelog row for A5 is dated 2026-07-25 | "(same as A4)"; flagged as a judgment call. | 17 |
| The evaluation write-up should lead with the circularity figure | "don't report raw recovery rate as if it were independent". | 15, 17, 19 |

### 7.3 Hand-offs and contracts created for later steps

C3–C5 are the "A5 → A7" contract of App. A4.

| ID | for | content | status at end of chat | later status |
|---|---|---|---|---|
| C1 | A6 | Settle E23: "decide whether `concept_ids` counts as a native key, and re-freeze the reach with one definition." | Open. | D27: the native key is the `umls_cui` column only; reach re-frozen at 717 / 1,462 = 49.0%. |
| C2 | A6 | Freeze a collapse rule for the 21 CUIs on two disease nodes (open rule 3). | Open. | D25; `a6_disease_collapse.parquet`. |
| C3 | A7 | "Evaluable positives = 3,969"; the holdout is drawn from these and keyed on (`okg_drug_id`, `okg_disease_id`). | Stated. | Keyed on node IDs (D30). The 3,969 was reproduced as a check of the join and then collapsed to 3,943, from which the holdout was drawn (E26, D34); the first A7 run stopped on this (A7-1). |
| C4 | A7 | Negatives for scoring are `gold_negatives.parquet` (2,212). | Stated. | 1,425 of them evaluable. |
| C5 | A7 | "A7 must apply A6's disease-collapse rule first", or pairs on the two-node CUIs are counted twice. | Stated. | Applied (D31): 26 duplicate pairs merged. |
| C6 | write-up | Lead with circularity (94.5%; about 217 independent); state the disease coverage as a boundary of about 49%. | Stated. | Carried in the status doc; the 3,969 is labelled "pre-collapse" there (E26). |

---

## 8. Problems and corrections

### 8.1 Failures (in order)

IDs A5-1 … A5-3 are the ones the chat wrote into the status document at turn 17.

| ID | turn | what | surfaced as | fix | cost |
|---|---|---|---|---|---|
| A5-1 | 2 | The script read the expected pair count from a manifest key `pairs`; the key is `unique_drug_indication_pairs`. | A stop listing the manifest's real keys (App. C1) | One line (turn 3). | One failed run |
| A5-2 | 4–8 | The paths into `a6_keys.json` were guessed twice: first `repodb_to_okg.drug.reach_n`, then — from the user's paste of the two blocks — `repodb_drug.coverage.…`, without the enclosing `keys` level. | The second guess stopped the second run, listing the file's top-level keys (App. C3). No stop on the first guess is shown. | Paths rewritten (turn 5), then prefixed with `keys` (turn 9). | One failed run visible |
| A5-3 | 10 | The disease-reach gate expected the frozen 719; the join gives 717. | A stop (App. C4) | Whitespace stripped; the gate given a tolerance of 5 and a warning (turn 11); erratum E23 (turn 17). | One failed run; the difference remains |

The chat's own summary (turn 17, in the status document): "the two manifest-key guesses
(A5-1/A5-2) were caught in seconds by the loud `dig()` FATAL that prints the real structure, and
719-vs-717 (A5-3) is the measurement-corrects-prose family a *fifth* time."

### 8.2 The 717-versus-719 gap, step by step

| step | turn | what happened |
|---|---|---|
| 1 | 10 | Third run. Every earlier gate passes, including the exact drug reach. The disease gate stops: 717 against 719. |
| 2 | 11 | The reply calls it "a 2-CUI reproduction gap against a6's probe, not drift" and suspects whitespace around a CUI. Two changes: strip both sides of the join; let the gate tolerate up to 5. "If it was whitespace, you'll now hit exactly 719." (App. E1) |
| 3 | 12 | Fourth run: still 717. The warning prints "(-2)". The run completes. |
| 4 | 13 | "so it's not whitespace; it's a genuine methodology nuance": the probe "almost certainly matched those 2 via the secondary `concept_ids` field". "Immaterial at 2/1462". The assistant offers to chase the two CUIs; the user sends the circularity output instead. (App. E2) |
| 5 | 17 | Erratum E23 is written. A6 is to decide whether `concept_ids` counts and to re-freeze. The 719 stays in the status document with a note. (App. A3) |
| 6 | 19 | The known-issues document repeats it as a correction to three of its sections and asks A6 for "a diagnostic to attribute the 2". |

What this sequence did and did not establish is in §8.5 #1.

### 8.3 Statements the chat itself corrected

| said at | statement | corrected at | correction |
|---|---|---|---|
| 1 | The manifest holds the pair count under `pairs` (script; how-to Step 1) | 3 | `unique_drug_indication_pairs`. The how-to was not changed. |
| 1, 3 | The frozen reach is under `repodb_to_okg.drug.reach_n` and `repodb_to_okg.disease.reach_n` | 5 | `repodb_drug.coverage.reachable_via_properties` and `repodb_disease.coverage.reachable_native_and_xrefs`. |
| 5 | "no more guessed paths in this script" | 9 | One level was missing: "`keys` wraps them." Then: "That was the last guessed path in this script." |
| 1 | The repoDB file is `data/sources/repoDB_full.csv` | 5 | `repodb_full.csv` (the user, turn 4). |
| 1 | The disease reach to gate on is 719 (49.2%) | 11, 13, 17 | 717 measured; gate loosened; the frozen figure questioned (E23). |
| 11 | Whitespace is "likely the exact cause" | 13 | "so it's not whitespace". |
| 5 | The reach line prints "(49.2% — the honest ceiling, bounded by the graph)" | 11 | "(~49% — honest ceiling, bounded by the graph)". |
| 1 (from the status document) | "Circularity is [I], to be measured at A5" | 15, 17 | Measured: 94.5%. |

### 8.4 Small operational confusions

| turn | what happened | resolution |
|---|---|---|
| 4 | The user asks for the fixed "a6_gold_set.py". | The script meant, and delivered, is `a5_gold_set.py`. |
| 4 | The file on the box is `repodb_full.csv`; the script's default and the how-to said `repoDB_full.csv`. | Default changed at turn 5; the how-to was not. No failure from this is shown (§8.5 #8). |
| 6 | After receiving the full script at turn 5, the user asks whether the turn-3 fix is in it. | Yes: "Line 107". |
| 3, 13, 15 | Three closing offers by the assistant: two further gates (turn 3); chasing the 2 CUIs (turn 13); drafting status entries or moving to A6 (turn 15). | The first two were not taken up. The third was answered by the request at turn 16. |
| 0, 18 | File names: the status document was uploaded as `RETRACERX_PHASE_A_STATUS(1)` and the known-issues document as `KNOWN_ISSUES_A4.md`; the outputs were named `RETRACERX_PHASE_A_STATUS.md` and `KNOWN_ISSUES_A5.md`. | — |

### 8.5 The documenter's observations **[I]**

Things noticed while documenting; none is stated in the chat.

| # | observation | basis |
|---|---|---|
| 1 | **The 719 did not come from `a5_key_probe.py`.** E23, the failure-log row A5-3, the script's warning text and the replies at turns 11 and 13 all name the key probe as the origin of the frozen 719 and suppose it matched two CUIs through `concept_ids`. By the A2 conversation record, the probe reported **717** — with and without the cross-reference CUIs — and the 719 was the "reachable today" figure of another script, `a6_dis_headroom.py`, which `a6_freeze_keys.py` stamps into `reachable_native_and_xrefs`. So A5's 717 *reproduces* the probe; the odd one out is the headroom script. The file's sentence that native and native-plus-cross-references are identical is fixed text of the freeze script, not a measurement that came with the 719. Nothing in this chat tested the `concept_ids` explanation. | A2 record, §8.5 #3 and its App. A1 (the source of each stamped field); App. C2, E1, E2 |
| 2 | **The warning states a cause that was not established, and would state it for any small difference.** "Normalization nuance vs a5_key_probe, not drift." is fixed text. It prints for any difference of 1 to 5 in either direction, including a real change in the data of that size. | Turn-11 edit; App. C5 |
| 3 | **"7,776 approved-only" and "all resolve to positive" are not shown by the output.** `status_conflict` marks every pair with more than one distinct status. A pair with, say, a terminated and a withdrawn trial and none approved is a conflict too — and a negative. The run printed only the total, 614. 8,390 − 614 = 7,776 is the number of approved-only pairs only if all 614 include an approval. `repodb_pairs.parquet` would settle it; it was not queried. | Script text; App. C5; turns 17, 19 |
| 4 | **For A5-2 the status document says "two loud FATALs"; the chat shows one.** The first guess was replaced at turn 5 after the user pasted the file's blocks; whether a stop on the first guess came before that paste is not shown. | App. C2, C3; turn 17 |
| 5 | **The warning comes from `explode`, as at A4.** It is printed against the `.explode("db")` line. The reply ties it to the status document's note on `json_path_match`; the A4 conversation record (its §8.5 #1) found by test that `explode` raises it, and that the argument `empty_as_null=True` on the `explode` call removes it under Polars 1.42.1. Here the rows from empty lists are dropped on the very next call, so the change of default would not alter the output. | App. C3–C5; A4 record |
| 6 | **The percentages on the reach line are text, not arithmetic.** "(80.0%)" and "(~49% …)" are typed into the print statement and would appear unchanged for any counts. | Turn-5 and turn-11 edits |
| 7 | **`DRUG_CENTRAL` 3,713 counts matched edge rows, not pairs.** The tally is taken over the rows of the join between positives and edges. It is a count of pairs only if no matched pair has more than one indication edge row. "DrugCentral is on all but 39 matches" rests on that. | Script text; turn 19 |
| 8 | **The first run already shows that the pin held and that the right file name was passed.** The stop at turn 2 comes after the script has hashed the repoDB file and compared it with the manifest. The default path was then still `repoDB_full.csv`, so the lower-case path must have been given on the command line; and the SHA-256 matched. No command line is in any paste. | Script text (turn 1); App. C1 |
| 9 | **The drug-map check runs one way only.** It stops if one DrugBank ID is found on two nodes. It does not look for a node carrying two DrugBank IDs. In that case two repoDB pairs resolve to one graph pair — which is why evaluable positives are counted as *distinct* graph pairs — and such a graph pair could be a positive under one ID and a negative under the other. The chat did not look for this. | Script text |
| 10 | **The A5 how-to no longer describes the script that ran.** Written at turn 1 and not touched again, it still gives `data/sources/repoDB_full.csv`, asserts `repodb_manifest["pairs"]`, lists "disease reach == `a6_keys` (719)" among the gates, gives 719 / 1,462 (49.2%) as the reach, and its file listing lacks `ind_id_norm`. The script's own line "see circularity (A5 step 5)" points at what the how-to calls Step 4. | Turns 1–11; App. C5 |
| 11 | **The known-issues document says more than the run showed about the repoDB counts.** Its fourth correction point has §14's counts "all reproduced on the build — 10,602 pairs, four status levels, 8,931 Approved rows". The 10,602 was gated and printed, and no pair fell outside the four levels; but no per-status row count was printed or gated — the gate on `status_counts` offered at turn 3 was never added. | Turns 3, 19 |
| 12 | **Only positives were compared with the graph.** Negatives were not checked against indication or contraindication edges, and the number of *evaluable negatives* was not counted. | Script text |
| 13 | **Two pastes answer open points of the A2 record.** App. C2 is the first visible content of `a6_keys.json` from the box: its coverage fields hold real values, so `a6_freeze_keys.py` did run on real probe output. App. C1 is the first evidence that `repodb_manifest.json` exists on the box, with the keys the A2 chat's pin command writes. | A2 record, §8.5 #6 and §9 #15; App. C1, C2 |
| 14 | **A column name differs between the file and the contract.** `repodb_resolved.parquet` has `okg_dis_id`; the contract tells A7 to key on (`okg_drug_id`, `okg_disease_id`). | Script text; App. A4 |

### 8.6 Errata and log numbering

Raised in this chat, with the numbers the status document keeps: **E23** (the frozen disease reach
719 against A5's 717), failure-log entries **A5-1 … A5-3**, decisions **D20**, **D21**, **D22**. In
the known-issues document: sections **24** and **25**.

---

## 9. Open and deferred items at the end of the chat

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

---

## 10. Re-run recipe — A5 on a fresh machine

Commands are the chat's. Expected output is what the user's pastes showed.

### 10.1 What must exist before A5

| item | from | note |
|---|---|---|
| The repo clone, `.venv-data` (Polars 1.42.1), `scripts/okg_env.sh` | A0, A1 | — |
| `data/canon/canon_nodes.parquet`, `data/canon/canon_edges/*.parquet`, `data/manifest/a2_integrity.json` | A2 | The integrity file supplies the expected number of indication edges. |
| `data/sources/repodb_full.csv`, `data/manifest/repodb_manifest.json` | A2 (the repoDB pin; A2 record, §10.2) | Lower-case file name. A5 stops if the file's SHA-256 differs from the manifest. |
| `data/manifest/a6_keys.json` | A2 (`a5_key_probe.py`, `a6_dis_headroom.py`, then `a6_freeze_keys.py`; A2 record, §10.2) | Four gates read it. It carries 719 for the disease reach. |
| `scripts/a5_gold_set.py`, `scripts/a5_circularity.py` | the repository | The final forms; §10.4 shows how older copies give themselves away. |

Neither script reads anything from A3 or A4 **[I]**; Neo4j and Docker are not needed. The status
document as uploaded to this chat said "A5 is independent of A4".

### 10.2 Steps

**Every session** (repo root; the three lines of the A5 how-to's Step 5):

```bash
export PATH="$HOME/.local/bin:$PATH"
source .venv-data/bin/activate && source scripts/okg_env.sh
export PYTHONPATH="$PWD/scripts"
```

**Step 1 — the gold set.**

```bash
python scripts/a5_gold_set.py --repodb data/sources/repodb_full.csv
```

This is the line of the status document's "A5 run order" (turn 17). Expect (App. C5):

```
pairs=10,602  positives=8,390  negatives=2,212  conflicts(Approved-wins)=614
[open-rule-3] CUIs mapping to >1 DIS node: 21 (expected ~21 EFO+MONDO pairs) — deferred to A6, not collapsed here
[WARN] disease reach 717 vs a6_keys 719 (-2) — within tolerance; A5 records its measured value. Normalization nuance vs a5_key_probe, not drift.
reach: drug 1905/2381 (80.0%)  disease 717/1462 (~49% — honest ceiling, bounded by the graph)
evaluable positives (distinct OKG pairs, both sides resolve): 3,969 — will look artificially high; see circularity (A5 step 5)
```

plus one `DeprecationWarning` about `empty_as_null` (not an error). By the script text the run ends
with `[A5] gold set emitted -> data/gold/ ; decisions + manifest written. Run a5_circularity.py next.`;
the user's paste stops before that line **[U]**.

It writes the four tables under `data/gold/` and `a5_decisions.json`, `a5_manifest.json` under
`data/manifest/` (§5.1).

**Step 2 — circularity.**

```bash
python scripts/a5_circularity.py
```

Expect (App. C6):

```
circularity: 3,752/3,969 evaluable positives (94.5%) already a DRG-DIS/INDICATION edge
sources_direct on matched: {'DRUG_CENTRAL': 3713, 'OPEN_TARGETS': 1519}
[A5] wrote data/manifest/a5_circularity.json
```

### 10.3 Checkpoints at a glance

| checkpoint | value |
|---|---|
| Pairs / positives / negatives | 10,602 / 8,390 / 2,212 |
| Pairs with more than one status | 614 |
| CUIs on more than one disease node | 21 |
| Drug reach | 1,905 of 2,381 |
| Disease reach | 717 of 1,462, with a warning against the frozen 719 |
| Evaluable positives | 3,969 |
| Already an indication edge | 3,752 (94.5%) |
| Sources on the matched edges | `DRUG_CENTRAL` 3,713; `OPEN_TARGETS` 1,519 |

### 10.4 If a step stops

Only the first four rows occurred in the chat; the others are read from the script text.

| message | meaning | do |
|---|---|---|
| `[A5 FATAL] repodb_manifest: path ['pairs'] missing at 'pairs'. …` | A copy of the script older than turn 3. | Use the repository version. |
| `[A5 FATAL] a6_keys: path ['repodb_drug', 'coverage', …] missing at 'repodb_drug'. …` | The turn-5 copy. | Use the repository version. |
| `[A5 FATAL] disease reach 717 != a6_keys 719 — umls_cui join changed` | A copy older than turn 11. | Use the repository version. |
| `[WARN] disease reach 717 vs a6_keys 719 (-2) …` | Not a stop. The known difference (E23). | Go on. |
| A stop naming the path `['repodb_to_okg', …]` | The turn-1 or turn-3 copy. | Use the repository version. |
| `FileNotFoundError` for `repoDB_full.csv` | A copy older than turn 5, run without `--repodb`. | Pass `--repodb data/sources/repodb_full.csv`. |
| `[A5 FATAL] repoDB sha256 drift: …` | The repoDB file is not the pinned one. | Restore the pinned file, or pin again at A2 and expect other counts. Do not edit the manifest by hand. |
| `[A5 FATAL] row count … != manifest …` or `pair count … != manifest …` | The file and its manifest disagree. | As above. |
| `[A5 FATAL] … pairs carry a status outside …` | A fifth status level. | Stop and look; the classes were defined for four. |
| `[A5 FATAL] … DrugBank IDs map to >1 OKG node …` | `canon_nodes.parquet` is not the A2 output, or the graph release changed. | Go back to A2. |
| A stop saying the number of distinct repoDB drugs or CUIs differs from `a6_keys.json` | `a6_keys.json` was frozen from another repoDB file. | Re-run the A2 key freeze. |
| `[A5 FATAL] drug reach … != a6_keys … — source_ids extraction changed` | The drug reach is no longer 1,905. | Compare `canon_nodes.parquet` and `a6_keys.json` with A2. |
| `[A5 FATAL] disease reach … != a6_keys … (delta …) — umls_cui join changed` | The disease reach is more than 5 away from the frozen value. | As above. |
| `[A5-circ FATAL] DRG-DIS/INDICATION edge count … != a2_integrity …` | `canon_edges/` is not the A2 output. | Go back to A2. |
| `[A5-circ FATAL] … not found in edges_by_label_relation`, or a stop on that path | `a2_integrity.json` has another layout. | The stop prints what is there; this did not occur in the chat. |

### 10.5 Traps already handled — do not re-solve

- Do not treat repoDB rows as pairs, and do not compare with the 2017 paper's counts.
- Do not use Terminated alone as the negative class.
- Do not look for a DrugCentral ID in repoDB; DrugBank IDs are found in `source_ids` by shape.
- Do not type expected numbers into the script. The manifest keys are
  `unique_drug_indication_pairs`, and in `a6_keys.json`
  `keys.repodb_drug.coverage.{repodb_drugs, reachable_via_properties}` and
  `keys.repodb_disease.coverage.{repodb_cuis, reachable_native_and_xrefs}`.
- The repoDB file is `repodb_full.csv`, lower case.
- Do not expect 719, and do not widen the join to reach it. Stripping whitespace was tried and
  changes nothing.
- Do not collapse the 21 two-node CUIs here.
- Do not rebuild `endpoint_key` to compare with edges; sort the two endpoint IDs.
- Do not add `empty_as_null` to `json_path_match` (A4); the warning is from `explode`.

### 10.6 Later-status notes and what could differ on a fresh machine

- **717 is the project's figure** (status doc D27, E23 resolved at A6). In pipeline order A5 still
  runs before A6 and reads the `a6_keys.json` frozen at A2, which carries 719 — so the warning is
  expected to print again.
- **3,969 is a pre-collapse figure** (status doc E26). A7 first reproduces it as a check of the
  join, then applies A6's disease collapse and works with **3,943**. The circularity figures keep
  their meaning but their denominator is pre-collapse. The status doc gives no circularity figure
  recomputed after the collapse **[I]**.
- **Evaluable negatives**: 1,425 of 2,212, counted at A7.
- **Two fixed texts are stale** in the script as the chat left it: the warning's "Normalization
  nuance vs a5_key_probe, not drift" (§8.5 #1, #2) and "see circularity (A5 step 5)".
- **The A5 how-to** is out of line with the script (§8.5 #10); follow this recipe or the status
  document's run order.
- **Polars.** Pinned at 1.42.1. Under Polars 2 the default of `explode` changes; the output of
  this script should not (§8.5 #5).
- **A fresh repoDB download** is a different pin: the SHA-256 gate stops the script. That is a
  decision for A2, not something to force here.
- **Order.** A5 needs A2 complete, including the key freeze. It does not need A3 or A4.

### 10.7 Time and resources

No run was timed in the chat **[U]**. No GPU, no network, no database.

---

## 11. Enhancement hooks

Ideas, limits and unanswered questions this chat leaves for a capability iteration. "(chat)" marks
ones the chat itself raised; the rest are the documenter's **[I]**.

| # | hook | why it matters |
|---|---|---|
| 1 | **Only about 217 evaluable positives are independent of the graph** (chat). Scores were not planned separately for the 217 and the 3,752, and no second, independent gold source was added (drugrepurposing.info had been dropped earlier, D11). | The chat's own words: "Your genuinely-independent evaluation signal is small." Any headline metric is dominated by pairs the graph already held. |
| 2 | **The 217 were not listed or looked at.** They are the positives the graph did not carry as an indication edge. | The natural material for case studies and for a stricter test. |
| 3 | **39 matched pairs do not list DrugCentral; 1,519 list Open Targets** (§8.5 #7 on what the tally counts). | Splitting the overlap by source would say how much of the circularity is the DrugCentral lineage specifically. |
| 4 | **Half of repoDB's diseases have no node**: 745 of 1,462 CUIs. The chat treats this as a property of the two data sets (the A2 record holds the analysis and the `if_revisited_later` note on CUI-to-CUI synonymy). | It caps what can be evaluated; under half of the positive pairs end up evaluable. |
| 5 | **476 of 2,381 repoDB drugs have no node by DrugBank ID.** No other drug key was tried here. | Same cap on the drug side. |
| 6 | **Negatives are every failed trial, whatever the reason.** `DetailedStatus` is not carried into the pair table; `phases` is carried and unused. | A trial stopped for funding is not evidence that a drug does not work. A stricter negative class is a setting away. |
| 7 | **The conflict rule was adopted without looking at the 614** — which statuses co-occur, in which order in time (§8.5 #3). Alternatives such as setting conflicting pairs aside were not weighed. | 614 pairs are 7% of the positives if all include an approval. |
| 8 | **Negatives were never compared with the graph** (§8.5 #12). | A gold negative that the graph lists as an indication, or as a contraindication, is a different kind of test case. |
| 9 | **The two CUIs behind 717 versus 719 were not identified here** (chat: offered at turn 13). | Closed later at A6 by decision; the route was never demonstrated in this chat (§8.5 #1). |
| 10 | **The disease gate's tolerance and fixed message** (§8.5 #2). With 717 frozen at A6, the gate could be exact again and read the newer file. | A tolerance of 5 with a message saying "not drift" can hide a real change. |
| 11 | **Gates offered and not built**: per-status row counts and distinct drug and CUI counts against the repoDB manifest (chat, turn 3). | The manifest already holds these numbers. |
| 12 | **The drug map is checked in one direction** (§8.5 #9); pairs that merge on the graph side are not reported. | A graph pair with both a positive and a negative repoDB pair would need a rule. |
| 13 | **Trial-level detail is dropped.** The trial identifier (`NCT`) is not carried; `n_trials` and `phases` are carried and unused; the names kept are the first by row order. | Weighting by evidence, or a time-based split built from trial dates, would need them. |
| 14 | **Printed percentages are fixed text** (§8.5 #6), and the frozen value and difference are not written to `a5_decisions.json`. | A run on other data would print the old percentages. |
| 15 | **The warning can be silenced now** by one argument on the `explode` call (§8.5 #5). | Removes a known trap before any Polars upgrade. |
| 16 | **No test data exists for these scripts**; three of the four runs of the first one stopped on a path or a gate (chat: "the scripts themselves are untested"). | A small fixture with the manifests' real layout would have caught two of the three. |
| 17 | **The A5 how-to should be regenerated or retired** (§8.5 #10). | It contradicts the script on the file name, a manifest key and the gate value. |

---

## 12. Gaps and reconciliation

### 12.1 Coverage ledger

| what | count | where in this record |
|---|---|---|
| Turns read | 20 of 20 (0–19) | §4, one row per exchange |
| User messages | 10 | §3.2 — instruction messages word for word; pastes in App. C |
| Pasted outputs | 6 | App. C1–C6, complete |
| One-off commands | 0 | App. D |
| Scripts written | 2 | §5.1 — listed, not reprinted |
| Decision content | 2 files, 3 decisions, 1 erratum, 1 contract | App. A1–A4 |
| Documents | 3 (the A5 how-to, the status document, the known-issues document) | §5.2 — mapped, not reprinted |
| Chat-only texts | 3 | App. E1 (turn 11), E2 (turn 13), E3 (turn 15) |

### 12.2 Not recoverable from the transcript **[U]**

| item | turn | effect |
|---|---|---|
| The status document as uploaded (end of A4) | 0 | Its edited passages are quoted at turn 17; the rest is known through the A4 record and its later version in the project. |
| `KNOWN_ISSUES_A4.md` as uploaded | 18 | Its edited passages are quoted at turn 19. |
| The command lines the user ran | 2–14 | No paste includes one. The recipe uses the status document's run order. |
| The end of the fourth run's output | 12 | The paste stops before the script's closing line. That the files were written is known from the next step reading one of them. |
| Whether a stop on the first guessed `a6_keys.json` path occurred | before 4 | §8.5 #4. |
| The contents of the four tables and three JSON files on the box; the repoDB SHA-256; the row count 13,558 and the edge count 57,601 as measured | — | Only the printed counts are known; the two numbers passed their gates without being printed. |
| Sandbox tool output (file views, line counts) | 1, 5, 17, 19 | Known from the replies only. |
| Run times; commit and push | — | Not shown. |

### 12.3 Reconciliation against the project documents

Compared with `RETRACERX_PHASE_A_STATUS_COMPLETED.md` (status doc, end of A8),
`ReTraceRx_PhaseA_Data_Foundations_HowTo_v2.md` (how-to v2) and the A2 and A4 conversation records.

| # | topic | this chat | project documents | note |
|---|---|---|---|---|
| R1 | Disease reach | 717 measured; 719 frozen; E23 open, for A6 | E23 "RESOLVED (A6, D27)": native = the promoted `umls_cui` column only; "Reach re-frozen at 717 / 1,462 = 49.0%", verified by `a6_verify.py` | Superseded later in A5's favour. |
| R2 | Where the 719 came from | `a5_key_probe.py`, through `concept_ids` (supposed) | D27: "`a6_keys.json`'s 719 counted 2 CUIs via the secondary `concept_ids` field and labelled them native"; the A5-3 row still says "a `concept_ids` nuance in `a5_key_probe`". A2 record: the probe gave 717, the headroom script 719 | **[I]** The script named in this chat and in A5-3 is not the one that produced 719 (§8.5 #1). Whether the A6 chat demonstrated the `concept_ids` route belongs to its own record. |
| R3 | Evaluable positives | 3,969; "A7's holdout is drawn from these" | E26: 3,969 and the circularity denominator "are PRE-collapse"; A7 merges 26 duplicate pairs; "the holdout is drawn from 3,943, not 3,969"; failure A7-1 | Refined later. The contract's warning (C5) anticipated the collapse; its first point did not. |
| R4 | Circularity | 3,752 / 3,969 = 94.5%; 217; `DRUG_CENTRAL` 3,713 | Same figures; the denominator labelled "pre-collapse" | Consistent. See §8.5 #7. |
| R5 | Decisions | D20, D21, D22 | Same numbers and wording | Consistent. |
| R6 | Gold-set counts | 10,602 / 8,390 / 2,212 / 614 | Same (changelog row for A5) | Consistent. On "7,776 approved-only" see §8.5 #3. |
| R7 | Drug reach | 1,905 / 2,381 | "reproduced exactly" again at A6 | Consistent. |
| R8 | CUIs on two nodes | 21, flagged | D25; `a6_disease_collapse.parquet` holds 21 CUIs | Consistent. |
| R9 | Failure log | A5-1 … A5-3; A5-2 "two loud FATALs" | Same rows; A5-3 extended with the A6 resolution | See §8.5 #4. |
| R10 | Negatives | 2,212; evaluable negatives not counted | 1,425 evaluable, "of 2,212 gold negatives" | Completed later. |
| R11 | Run order | Two commands, with expected values | The same block, unchanged | Consistent; used in §10.2. |
| R12 | How-to v2, A5 section | — | Heading "⬜ pending"; reads `data/sources/repoDB_full.csv`; asserts the pair count against a typed 10,602; its frozen-keys table gives 719 / 1,462 = 49.2% | Written before A5 ran; stale on the file name and the reach. The status doc wins by the project's rule. |
| R13 | A5 how-to | Written at turn 1 | In the status doc's document inventory; not among the project docs | Not available to check; see §8.5 #10. |
| R14 | `repodb_manifest.json` | 15 keys (App. C1) | A2 record: the same 15 keys, from the pin command's text | Consistent; first sight of the file on the box. |
| R15 | `a6_keys.json` | Two blocks and the top-level keys (App. C2, C3) | A2 record, App. A1: the same wording; the same five values | Consistent; resolves the A2 record's open point (§8.5 #13). |
| R16 | Polars warning | Tied to the status document's note on `json_path_match` | The note is unchanged | Both differ from the A4 record's test (§8.5 #5). |
| R17 | Contract column name | `okg_dis_id` in the file; `okg_disease_id` in the contract | D30 keys the holdout on (`okg_drug_id`, `okg_disease_id`) | A rename happens somewhere between A5's file and A7's key (§8.5 #14). |
| R18 | "Pattern" paragraph | The measurement-corrects-prose family "a *fifth* time" | Continued at later steps ("an *eighth* time" at A7) | Carried forward. |
| R19 | Date | Changelog row dated 2026-07-25, as a judgment call | Same row | Consistent with the chat's last update, 2026-07-25 15:05 UTC. |

### 12.4 How this record was checked

- All 20 turns were read through the conversation tool and noted as they were read. Turns 1, 4, 11,
  13, 15 and 17 were read a second time while writing, for the word-for-word material.
- The six pastes were transcribed into App. C as each page was read; markup escapes introduced by
  the tool were converted back and checked for. The backslash-u-2014 escape sequences in App. C2 are
  the paste's own.
- Every count in §6 was traced to a paste; what each count measures was taken from the script text
  in the chat.
- Re-computed: 8,390 + 2,212 = 10,602; 8,390 − 614 = 7,776; 8,390 / 10,602 = 79.1%;
  614 / 10,602 = 5.8%; 1,905 / 2,381 = 80.0%; 717 / 1,462 = 49.0%; 2,381 − 1,905 = 476;
  1,462 − 717 = 745; 3,752 / 3,969 = 94.5%; 3,969 − 3,752 = 217; 3,713 / 3,752 = 98.96%;
  3,752 − 3,713 = 39; 8,931 + 3,392 + 1,108 + 127 = 13,558.
- The pasted blocks of `a6_keys.json` and the key list of `repodb_manifest.json` were compared with
  the A2 conversation record.
- Nothing of the project's was run, and nothing was tested while documenting; the remark on
  `explode` relies on the test recorded in the A4 conversation record.
- Later-status notes were taken from the status doc and how-to v2 as read in this session, and
  appear only in the "later status" columns, §10.6 and §12.3.
- Tables were checked mechanically for column counts; section and appendix references were checked
  against the headings of all three parts.
