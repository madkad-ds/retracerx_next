# ReTraceRx — Conversation record: A6 (crosswalks and collapse rules) — Part 3 of 5: re-run recipe, enhancement hooks, gaps and reconciliation

Continues Parts 1 and 2 (§0–§9). The rules this record follows, the evidence tags and the jargon
are set out at the top and in §0 of Part 1. In brief: **[V]** = visible in the chat transcript ·
**[I]** = the documenter's own inference or observation · **[U]** = not recoverable from the
transcript. *App.* references point into Part 4 (A, C, D) and Part 5 (E).

Information from later project documents appears only where it is headed "later status", in §10.6
and in §12.3.

---

## 10. Re-run recipe — A6 on a fresh machine

Commands are the chat's. Expected output is what the user's pastes showed.

### 10.1 What must exist before A6

| item | from | note |
|---|---|---|
| The repo clone, `.venv-data` (Polars 1.42.1), `scripts/okg_env.sh` | A0, A1 | — |
| `data/canon/canon_nodes.parquet`, `data/canon/canon_edges/*.parquet` | A2 | The edge files are read only to count edges per node. |
| `data/manifest/a2_canon_manifest.json` | A2 | Supplies `dataset_version` and `graph_variant`. Without it the A6 manifest says "UNKNOWN" and a warning prints. |
| `data/manifest/a3_lcc_excluded.parquet` | A3 | Read by the ratification script. |
| `data/canon/broad_compounds.parquet` | A4's run order (A4 record, §10.2) | Read by the second and fourth scripts. |
| `data/canon/candidate_whitelist.parquet`, `data/manifest/a4_inchikey_collisions.parquet` | A4 | The whitelist is what ratification is tested against. Without the collision file the first script warns and goes on. |
| `data/gold/repodb_pairs.parquet`, `data/gold/repodb_resolved.parquet` | A5 | Without them the disease reach is not re-frozen and gates G7–G9 are skipped — with a warning, not a stop. |
| `scripts/a6_collapse_rules.py`, `a6_emit_crosswalks.py`, `a6_ratify_drug_collapse.py`, `a6_verify.py` | the repository | Each ran once in the chat, in the form first written. |

Neo4j and Docker are not needed **[I]**. `a6_keys.json` is not read **[I]**.

### 10.2 Steps

**Every session** (repo root; the three lines of the A6 how-to's "Session preamble"):

```bash
export PATH="$HOME/.local/bin:$PATH"
source .venv-data/bin/activate && source scripts/okg_env.sh
export PYTHONPATH="$PWD/scripts"
```

The four steps below are in the order of the status document's "A6 run order" (turn 17). In the
chat the gate script (step 4 here) ran third and the ratification script fourth; nothing depends
on which of the two comes first **[I]**. Step 1 must come first, and must not be repeated on its
own afterwards: it rewrites `a6_decisions.json` and so removes what steps 2 and 3 add to it
(§8.5 #7).

**Step 1 — the collapse maps and the decisions file.**

```bash
python scripts/a6_collapse_rules.py
```

Expect (App. C1):

```
[a6] measured same-InChIKey drug groups: 75
[a6] drug collapse ratified against A4 on 19/49 Launched groups: OK
[a6] wrote data/manifest/a6_drug_collapse.parquet  (75 groups)
[a6] measured CUIs mapping to >1 DIS node: 21
[a6] wrote data/manifest/a6_disease_collapse.parquet  (21 CUIs collapsed)
[a6] wrote data/manifest/a6_decisions.json
[a6] collapse rules frozen. Next: a6_emit_crosswalks.py
```

The second line is not the ratification (§8.2); step 3 is.

**Step 2 — the crosswalks, the coverage file and the manifest.**

```bash
python scripts/a6_emit_crosswalks.py
```

Expect (App. C2):

```
[a6] wrote data/holdout/drug_xwalk.parquet  (16766 DRG nodes; 6590 distinct DrugBank ids; 3395 Broad-annotated)
[a6] wrote data/holdout/disease_xwalk.parquet  (25348 non-OBA DIS nodes)
[a6] E23 re-froze disease reach at 717/1462 in data/manifest/a6_decisions.json
[a6] wrote data/manifest/a6_coverage.json
[a6] wrote data/manifest/a6_manifest.json
[a6] crosswalks emitted. Next: a6_verify.py, then A7.
```

Two `DeprecationWarning`s about `empty_as_null` may print above the first line; the chat's paste
has none (§6.6).

**Step 3 — ratification of the drug collapse map.**

```bash
python scripts/a6_ratify_drug_collapse.py
```

The status document's line carries the comment "deep ratification; --allow-a4-rerun enables the
last-resort A4 rebuild". Run it without the option (§8.5 #9). Expect (App. C4, shown here
without its two warnings):

```
[ratify] collision groups (all same-key DRG): 75
shape: (1, 2)
┌────────────┬─────┐
│ lcc_class  ┆ len │
│ ---        ┆ --- │
│ str        ┆ u32 │
╞════════════╪═════╡
│ all_in_lcc ┆ 75  │
└────────────┴─────┘
[ratify] E18's 69 is LCC AND name-duplicate scoped; 75 is the full key population (superset — the safe scope). The delta is recorded, not treated as drift.
[ratify] Launched-touching collision groups (the ratification denominator): 19
[ratify] agree (whitelist reflects map): 19/19
[ratify] wrote RATIFIED status + full denominator to data/manifest/a6_decisions.json
[ratify] RATIFIED: 19 Launched-touching group(s), whitelist reflects the map.
```

Two `DeprecationWarning`s about `empty_as_null` print among these lines (not errors).

**Step 4 — the gate.**

```bash
python scripts/a6_verify.py
```

Expect (App. C3):

```
[PASS] G1 drug_xwalk 1:1: 16766 rows / 16766 unique okg_drug_id
[PASS] G2 DrugBank 1:1: 0 DrugBank ids map to >1 node (expect 0)
[PASS] G3 disease_xwalk 1:1 & no OBA: 25348 rows / 25348 unique / 0 OBA leaked
[PASS] G4 MONDO annotation-only: 0 non-MONDO values in mondo_if_present
[PASS] G5 drug collapse one-per-group: 75 groups / 75 unique keys
[PASS] G6 disease collapse one-per-CUI: 21 CUIs / 21 unique
[PASS] G7 disease reach ~717: reach=717 (A5 native 717, ±5)
[PASS] G8 drug reach ~1905: reach=1905 (frozen 1,905, ±5)
[PASS] G9 multi-node CUIs collapsed: 0 multi-node repoDB CUI(s) missing from disease collapse map (A7 would double-count)
[a6_verify] all gates pass. A6 complete — proceed to A7.
```

### 10.3 Checkpoints at a glance

| checkpoint | value |
|---|---|
| Same-InChIKey drug groups | 75, all inside the LCC |
| First script's comparison with A4 | 19 of 49, no disagreement |
| CUIs on more than one disease node | 21 |
| `drug_xwalk` rows / distinct DrugBank IDs / nodes with a Broad name | 16,766 / 6,590 / 3,395 |
| `disease_xwalk` rows | 25,348 |
| Disease reach | 717 of 1,462 |
| Drug reach (G8) | 1,905 |
| Launched-touching groups; whitelist agrees with the map | 19; 19 of 19 |
| Gates | 9 of 9 |

### 10.4 If a step stops

None of these occurred in the chat; all are read from the script text. `{…}` stands for a value
the script fills in.

| message | meaning | do |
|---|---|---|
| `[FATAL a6_collapse_rules] missing required input: {path}  (run the stage that produces it first)` | `canon_nodes.parquet` is missing. | Complete A2. |
| `[FATAL a6_collapse_rules] A6 rule disagrees with A4 on {n} Launched-touching group(s). Either the rule changed (then REPLACE, and re-run A4) or a4_inchikey_collisions is stale. Do not ratify silently.` | For a key in both tables, this script and A4 picked different nodes. | The script prints the rows. Compare `canon_nodes.parquet`, `canon_edges/` and A4's file with the A4 run; do not go on. |
| `[a6][WARN] … a4_inchikey_collisions.parquet absent — cannot ratify against A4; rule applied fresh.` | Not a stop. The comparison was skipped; the decisions file still says `RATIFIED_from_A4` (§8.5 #7). | Rely on step 3. |
| `[FATAL a6_emit_crosswalks] missing required input: {path}` | `canon_nodes.parquet`, `broad_compounds.parquet` or `a6_decisions.json` is missing. | Run A4's Broad join, or step 1. |
| `[FATAL a6_emit_crosswalks] {n} DrugBank id(s) map to >1 DRG node — STATUS §7 says this is 0. …` | A DrugBank-shaped value sits on two drug nodes. | The graph is not the pinned one, or the shape pattern matched something else. Go back to A2. |
| `[FATAL a6_emit_crosswalks] drug_xwalk not 1:1 on okg_drug_id — a join fanned out. Check drugbank/pert_iname joins.` | A node carries two DrugBank-shaped values. | As above. |
| `[FATAL a6_emit_crosswalks] disease_xwalk not 1:1 on okg_dis_id.` | Duplicate node IDs. | Go back to A2. |
| `[a6][WARN] disease reach {n} deviates from A5 native 717 by >5 — investigate before freezing.` | Not a stop — and the script freezes the value anyway. | Treat as a stop **[I]**: compare with A5's output. |
| `[a6][WARN] repoDB drug reach {n} deviates from frozen 1,905 by >5.` | Not a stop. | As above. |
| `[a6][WARN] … repodb_pairs.parquet absent — disease reach not re-measured (E23 left unresolved).` | A5's output is missing. | Run A5, then steps 2–4. |
| `[a6][WARN] dataset_version UNKNOWN — a2_canon_manifest.json not found; fill before A7 MANIFEST.` | The A2 manifest is missing. | Restore it and repeat step 2. |
| `[FATAL a6_ratify] missing required input: {path}` | One of the five inputs is missing. | See §10.1. |
| `[FATAL a6_ratify] {n} map defect(s). The frozen collapse map disagrees with the LCC-aware rule (or chose an island node). Fix the rule in a6_collapse_rules.py (rank lcc_member first), re-emit a6_drug_collapse.parquet, then re-run this. Do NOT re-run A4 — it would propagate the defect.` | For a Launched-touching group the map's node is not the one the LCC-aware order picks, or the key is not in the map. Would mean some group now has a node outside the LCC. | As the message says. The map-building script has no LCC term (§8.5 #5). |
| `[FATAL a6_ratify] {n} group(s): whitelist does not reflect the frozen map. Re-run with --allow-a4-rerun to invoke the last-resort A4 rebuild, or regenerate the whitelist manually from a6_drug_collapse.parquet.` | The whitelist holds a different node than the map for some group. | The option's branch calls A4 with an argument A4 does not have (§8.5 #9); expect one of the next two messages. The disagreement itself must be resolved between the A4 script and the map. |
| `[FATAL a6_ratify] A4 re-run exited non-zero. Whitelist unchanged; not ratified.` / `… left candidate_whitelist.parquet byte-identical. …` / `… did not reconcile every group. Not ratified.` | The re-run failed, changed nothing, or left drift. | — |
| `[FATAL] missing {path} — run a6_collapse_rules.py then a6_emit_crosswalks.py` | The gate script lacks one of the four tables. | Run steps 1 and 2. |
| `[FAIL] G{n} …` and `[a6_verify] {n} FAIL(s): … — do NOT proceed to A7.` | A gate failed; exit 1. | G1–G6: the tables are malformed — repeat steps 1–2 on clean inputs. G7, G8: the reach moved by more than 5. G9: a repoDB CUI on two nodes is not in the disease map. |
| `[SKIP] G7 — repodb_pairs.parquet absent` / `[SKIP] G8/G9 — repodb_resolved.parquet absent` | Not a failure; the gate still reports "all gates pass". | Run A5 first; G9 is the gate that protects A7. |

### 10.5 Traps already handled — do not re-solve

- Do not key a crosswalk on InChIKey or on Broad's `pert_iname`; key on the node ID.
- Do not exclude OBA with `id_prefix <> 'OBA'`; use the ID string.
- Do not look for DrugBank IDs in the node ID; they are in `source_ids`, recognised by shape.
- Do not expect 69 same-key groups or 34 Launched-touching groups. The measured figures are 75
  and 19.
- Do not read "ratified against A4 on 19/49 Launched groups: OK" as a problem to chase, nor as
  the ratification. The 30 rows that did not join are not node collisions (§8.5 #2).
- Do not scope the drug map to the 69.
- Do not desalt by the connectivity block.
- Do not expect `a6_keys.json` to change: it keeps 719. The re-frozen 717 is in
  `a6_decisions.json` and `a6_coverage.json`.
- Do not add `empty_as_null` to `json_path_match` (A4); the warning is from `explode`.
- Do not merge disease nodes beyond the 21 CUIs here.

### 10.6 Later-status notes and what could differ on a fresh machine

- **E24 and E25 are still open** at the end of A8; the re-audit of A4's collision file is still
  listed as a follow-up. The status doc's D18 row and A4 facts table still say 34.
- **717 is the project's figure** (status doc D27). `a6_keys.json` still carries 719, so A5's
  script — which runs before A6 and reads that file — is expected to print its warning again
  (A5 record, §10.6).
- **A7 applied the disease collapse map** before keying the holdout (status doc D31): 26 duplicate
  positive pairs merged, 3,969 → 3,943. **Phase D applies it again** to the reconstructed
  indication edges (D-D3: 22 alternate IDs rewritten, 41 duplicate edges merged); its script first
  looked for the file under `data/` — it is under `data/manifest/` (ED5).
- **`disease_xwalk`'s node column is `okg_dis_id`**; a Phase D script that read it as `okg_id`
  failed (D3-1).
- **Phase B** drops OBA the same way and reconciles to the same 25,348 (D-B5); it leaves the wider
  EFO/MONDO overlap unmerged, noting that A6's rule covers "only the 21 CUI-keyed duplicates"
  (D-B2).
- **The whitelist of 1,700 stands** in A6's sense; from A8 on the evaluation uses 1,565 of them
  (D35).
- **A4's manifest** is still listed with `collapse_rule_status: PROVISIONAL_pending_A6`, and the
  status doc's "A4 → A6/A7" block still calls the A4 rule provisional (§8.5 #6, #16).
- **Fixed texts that can mislead** in the scripts as the chat left them: the first script's
  "ratified … OK" line and its status `RATIFIED_from_A4`; the fourth script's sentence about E18's
  69, which prints whatever is measured; the gate script's "A6 complete".
- **The A6 how-to** is out of line with what ran (§8.5 #17); follow this recipe or the status
  document's run order.
- **Polars.** Pinned at 1.42.1. Under Polars 2 the default of `explode` changes. In these scripts
  every exploded list is either never empty or is followed by a step that drops the empty rows, so
  the outputs should not change **[I]**.
- **Other data.** G7 and G8 compare with 717 and 1,905 typed into the scripts; on another graph
  release or repoDB export they would fail or warn by design.
- **Order.** A6 needs A2, A3's LCC file, A4 and A5.

### 10.7 Time and resources

No run was timed in the chat **[U]**. The edge tables (about 21.8 million rows) are scanned twice
by the first script and once by the fourth, each time for a few hundred node IDs. No GPU, no
network, no database.

---

## 11. Enhancement hooks

Ideas, limits and unanswered questions this chat leaves for a capability iteration. "(chat)" marks
ones the chat itself raised; the rest are the documenter's **[I]**.

| # | hook | why it matters |
|---|---|---|
| 1 | **The two CUIs behind 719 were never identified**, and nothing measured what counting `concept_ids` would give (§8.5 #1). | E23 is closed on an assumption. One query would turn it into a fact, or show another cause. |
| 2 | **Re-audit A4's collision file** (chat: E25) — and make A4's report count groups of nodes rather than keys on several rows (§8.5 #2). | Three figures for one thing are still in the status document; the explanation is one query away. |
| 3 | **List the six groups between 69 and 75** (§8.5 #4). | E24 is open on an explanation by elimination. |
| 4 | **One rule, in one place.** The rule the documents state (LCC membership first) is not the rule the map-building script applies; A4 applies its own copy of the older rule; the fourth script holds a third (§8.5 #5). (chat: "Wire A4 to consume data/manifest/a6_drug_collapse.parquet".) | On data where a group crosses the LCC boundary the three would disagree. A4 reading the map would also make the re-run branch real (§8.5 #9). |
| 5 | **The first script's comparison with A4's flags** should be made complete or removed (chat: turns 5, 9); as it stands it prints "OK" for 19 of 49 on every run and writes a status of `RATIFIED_from_A4` (§8.5 #7). | A green line that the project itself has logged as misleading (A6-2). |
| 6 | **A gate for ratification** (chat: "a G10"), or the ratification check folded into the gate script. | "all gates pass" and "A6 complete" do not cover the one thing the chat argued about. |
| 7 | **The ratification script should count what it skips**: keys with no whitelist row; and print the agree count in its closing line (§8.5 #8). | Otherwise RATIFIED can be reported on a subset. |
| 8 | **The drug collapse map has no reader.** 56 of its 75 groups are not Launched-touching (chat: "computed for completeness and never read"), and no later step is recorded as reading the map at all (§12.3). The whitelist was built by A4's own rule. | Either the map should be what A4 consumes, or it is documentation only. |
| 9 | **The tie-breaks were chosen, not examined.** Nobody looked at the 21 disease pairs or the 19 drug pairs: how far apart the degrees are, how often the prefix or approval tie-break decides, whether "most edges" favours the less specific twin. | The representative decides which node the gold pairs and candidates sit on. |
| 10 | **The disease rule merges only nodes that share a CUI.** Two nodes for one disease where one has no CUI stay separate. | Later status: Phase B returns such twins as alternatives instead of merging (D-B2). |
| 11 | **About 11 (or 9) nodes in `disease_xwalk` are not diseases** (chat: "a one-line filter extension"; §8.5 #15). | Small, but the table is called a disease crosswalk and feeds later steps. |
| 12 | **The salt rule is a sentence.** Nothing in A6 tests A4's fallback against it, and the crosswalk's Broad column uses the key list only for compounds without a single key (§8.5 #12). | D26 is recorded as frozen with no check behind it. |
| 13 | **The crosswalks are thin.** One DrugBank ID and one Broad name per drug node (which name, where compounds share a key, is not fixed by the script); no ChEMBL or other drug identifiers; on the disease side only the CUI and a MONDO flag. | By decision (D9) no further vocabularies were joined; half of repoDB's diseases stay unreachable. |
| 14 | **Typed reach values and a gate that re-reads A5** (§8.5 #11): read 717 and 1,905 from A5's files, and re-derive the drug reach from `drug_xwalk`. | The gates would then test A6's own tables against measured values. |
| 15 | **`a6_coverage.json` holds numbers nobody looked at**: the Launched Broad key reach, the drug-reach denominator, the counts of the disease space (§6.7). | A free cross-check of the frozen 1,734 and of 2,381. |
| 16 | **Degrees from Neo4j** instead of scanning the edge tables (chat, turn 1). | Speed only; no run was timed. |
| 17 | **The warning can be silenced now** by one argument on each `explode` call (§8.5 #14). | Removes a known trap before any Polars upgrade. |
| 18 | **No test data exists for these scripts** (chat: "I can't execute them here"). All four ran correctly the first time; the branches that did not run (map defect, whitelist drift, the re-run) have never been exercised. | The untested branches are the ones a changed dataset would reach. |
| 19 | **Regenerate or retire the A6 how-to; bring how-to v2's A6 section into line** (chat: offered at turn 17). | Both still describe 69, 34 and — in v2 — 719. |

---

## 12. Gaps and reconciliation

### 12.1 Coverage ledger

| what | count | where in this record |
|---|---|---|
| Turns read | 18 of 18 (0–17) | §4, one row per exchange |
| User messages | 9 | §3.2 — instruction messages word for word; pastes in App. C |
| Pasted outputs | 4 | App. C1–C4, complete |
| One-off commands | 2 (inspection snippets; not reported as run) | App. D1–D2 |
| Scripts written | 4 | §5.1 — listed, not reprinted |
| Decision content | 2 JSON files; 4 sections of the A6 how-to; 6 decisions; 3 errata and 3 "Superseded beliefs" rows; the resolved open rules, 1 contract point and 3 open items; 3 failure-log rows and 1 paragraph | App. A1–A7 |
| Documents | 2 (the A6 how-to, the status document) | §5.2 — mapped, not reprinted |
| Chat-only texts | 7 of the assistant's 9 replies | App. E1–E7. The replies at turns 1 and 17 summarise the files they wrote; they are covered in §4 and §5.2 |

### 12.2 Not recoverable from the transcript **[U]**

| item | turn | effect |
|---|---|---|
| The status document as uploaded (end of A5) | 0 | Its edited passages are quoted at turn 17; the rest is known through the A5 record and its later version in the project. |
| The command lines the user ran | 4–12 | No paste includes one. Whether `--allow-a4-rerun` was passed at turn 12 is not shown; it would have made no difference. |
| Whether the two inspection snippets of turn 5 were run, and their output | 5–6 | E25 stays open on what they would have shown. |
| Whether the emit run printed the `explode` warning | 6 | §6.6. |
| The contents of the generated files | — | Only the printed counts are known (§6.7). |
| What showed, before turn 12, that the 75 groups are inside the LCC | 14 | The user's turn-14 message says this was the reason for the turn-10 wording. No earlier message or paste in this chat shows the LCC class of the groups. |
| Sandbox tool output (file views, compile checks, the counts taken at turn 17) | 1, 11, 17 | Known from the replies only. |
| Run times; commit and push | — | Not shown. |

### 12.3 Reconciliation against the project documents

Compared with `RETRACERX_PHASE_A_STATUS_COMPLETED.md` (status doc, end of A8), the Phase B and
Phase D status documents, `ReTraceRx_PhaseA_Data_Foundations_HowTo_v2.md` (how-to v2) and the A2,
A3, A4 and A5 conversation records.

| # | topic | this chat | project documents | note |
|---|---|---|---|---|
| R1 | Disease reach | 717 of 1,462, re-frozen; E23 resolved | Same (D27; E23 "RESOLVED (A6, D27)") | Consistent. |
| R2 | Where the 719 came from | `a5_key_probe.py`, through `concept_ids` — stated at turn 1, not tested | Status doc: the same statement. A2 record: the probe gave 717; `a6_dis_headroom.py` gave 719 | **[I]** The question the A2 and A5 records left for this chat is not answered by it (§8.5 #1). |
| R3 | `a6_keys.json` | Not rewritten | The status doc's table is still headed "Key coverage (frozen, `a6_keys.json`)", with the 719 struck through | Consistent with the A5 record's expectation that A5's warning prints again. |
| R4 | Same-key groups | 75; E24 OPEN | E24 unchanged. How-to v2: "69 same-name-same-InChIKey duplicate groups". The A3 and A4 records point here | See §8.5 #3, #4. |
| R5 | Launched-touching groups | 19 measured; 49 flagged rows; 34 documented; E25 OPEN | E25 unchanged; D18, the A4 facts table and the inventory still say 34 | **[I]** The A4 record's reading of A4's report fits all three figures and this chat's outputs (§8.5 #2). |
| R6 | Decisions | D23–D28 | Same numbers and wording | Consistent. |
| R7 | `collapse_rule_status` | Attributed to `a6_decisions.json` at turn 17 | The inventory lists `a4_manifest.json` with `PROVISIONAL_pending_A6` and `a6_decisions.json` with `RATIFIED` | See §8.5 #6. |
| R8 | The "A4 → A6/A7" block | Not edited | Still: "The A4 collapse rule is PROVISIONAL. `candidate_whitelist.parquet` (1,700 nodes) is only final once A6 ratifies open rule 1." | Stale against D24 **[I]**. |
| R9 | Disease collapse map | 21 CUIs | D31 (A7): "merged exactly 26 duplicate positive pairs, fully attributable to the 21 CUIs". Phase D, D-D3: "**22** alternate ids rewritten, **41** duplicate edges merged (57,601 → 57,560)" | Applied twice later. **[I]** Twenty-one CUIs on two nodes each would leave 21 alternate IDs; Phase D counts 22. The documents read do not explain the difference; the map's `n_nodes` was never shown (§8.5 #19). |
| R10 | Crosswalk sizes | 16,766 and 25,348 | Same. Phase B: "OBA-drop reconciles to A6 non-OBA (25,348)". Phase D, D3-1: "`disease_xwalk` read as `okg_id`" — "real column `okg_dis_id`" | Consistent; see §8.5 #20. |
| R11 | Drug reach | 1,905 (G8) | "1,905 / 2,381 = 80.0%", "reproduced exactly by G8" | Consistent; see §8.5 #11, #16. |
| R12 | Reader of the drug collapse map | "A7 depends on it" (turns 7, 9), then "exactly one join: Broad → OKG" (turn 11) | No later line of the status doc names a step that reads `a6_drug_collapse.parquet` | **[I]** §11 #8. |
| R13 | Failure log | A6-1 … A6-3; "a *sixth* and *seventh* time" | Same rows; continued at A7 ("an *eighth* time") | Carried forward. |
| R14 | Run order | Four commands, with expected values | The same block, unchanged | Consistent; used in §10.2. |
| R15 | How-to v2, A6 section | Not touched | Heading "🟡 keys frozen, tables outstanding"; "719 / 1,462 = **49.2%**"; 69 groups; a suggested rule ending "lowest CHEMBL id"; "Also review PATO, MP, OBI, OGMS." | Written before A6 ran. The status doc wins by the project's rule. |
| R16 | A6 how-to | Written at turn 1 | In the status doc's document inventory; not among the project docs | Not available to check; see §8.5 #17. |
| R17 | Polars warning | Tied to the status document's note on `json_path_match` | The note and A4-5 are unchanged | Both differ from the A4 record's test (§8.5 #14). |
| R18 | Non-disease nodes | "~11" | The same open item, unchanged; the prefix table gives OBI 4, MP 2, PATO 2, OGMS 1 | See §8.5 #15. |
| R19 | `a1_keycoverage.py` | Retired (D28) | A1 record: written at A1, "an A6 gate, not an A1 step"; A2 record: "the formal gate", never run | Consistent; the thread ends here. |
| R20 | "Superseded beliefs" | One row added on the 719 | The later document has two rows on the 719 — one from A5's edit, one from this chat's | A duplicate **[I]**. |
| R21 | DrugBank mapping | One ID per node and one node per ID (§8.5 #10) | A5 record §8.5 #9: checked one way only | Answered here. |
| R22 | Whitelist | 1,700 stands | 1,565 used for evaluation (D35) | Refined later, for another reason. |
| R23 | Date | Changelog row dated 2026-07-26 | Same row | Consistent with the chat's last update, 2026-07-26 02:47 UTC. |

### 12.4 How this record was checked

- All 18 turns were read through the conversation tool, page by page, and noted to disk as each
  page was read.
- The four pastes, the two snippets and the seven chat texts were transcribed as each page was
  read; markup escapes introduced by the tool were converted back and checked for. Parts 4 and 5
  were then assembled from those transcriptions by a script, not retyped, and read in full.
- Every count in §6 was traced to a paste; what each count measures was taken from the script
  text in the chat.
- Re-computed: 36,345 − 10,997 = 25,348; 717 / 1,462 = 49.0%; 1,905 / 2,381 = 80.0%;
  6,590 / 16,766 = 39.3%; 3,395 / 16,766 = 20.2%; 75 − 69 = 6; 49 − 19 = 30; 75 − 19 = 56;
  34 − 19 = 15; 19 + 2 × 15 = 49; 10,446 − 10,371 = 75; 539 + 127 + 95 + 69 = 830;
  1,665 − 2 × 830 = 5; 4 + 2 + 2 + 1 = 9.
- Where the A5 conversation record reproduces a passage that this chat's edits replaced (the D22
  row, the E23 row and its open item, the last contract point, the note on the disease-reach
  row), the old text quoted at turn 17 was compared with it and matches.
- Nothing of the project's was run, and nothing was tested while documenting; the remark on
  `explode` relies on the test recorded in the A4 conversation record.
- Later-status notes were taken from the status documents of Phases A, B and D and from how-to
  v2 as read in this session, and appear only in the "later status" columns, §10.6 and §12.3.
- Tables were checked mechanically for column counts; section and appendix references were
  checked against the headings of all five parts.
