# ReTraceRx — Conversation record: A4 (Broad candidate universe) — Part 2 of 3: decisions, problems, re-run recipe, enhancement hooks

Continues `RETRACERX_CHATDOC_A4_Broad_Universe_1_RECORD.md` (§0–§6). The rules this record follows,
the evidence tags and the jargon are set out at the top and in §0 of Part 1. In brief:
**[V]** = visible in the chat transcript · **[I]** = the documenter's own inference or observation ·
**[U]** = not recoverable from the transcript. *App.* references point into
`RETRACERX_CHATDOC_A4_Broad_Universe_3_EVIDENCE.md` (Part 3).

This part is the chat as it stood. Information from later project documents appears only where it
is headed "later status", and in §12.3.

The re-run recipe is **§10**; the list for the capability iteration is **§11**.

---

## 7. Decisions

"Later status" is taken from the project docs `RETRACERX_PHASE_A_STATUS_COMPLETED.md` ("status doc",
as of the end of A8) and `ReTraceRx_PhaseA_Data_Foundations_HowTo_v2.md` ("how-to v2"), not from
this chat. D18 and D19 are the numbers the chat itself gave these decisions when it wrote them into
the status document at turn 19.

### 7.1 Frozen decisions

| ID | decision | rationale | alternatives rejected | decided by | later status |
|---|---|---|---|---|---|
| D18 | The whitelist is **keyed on the graph node ID** (`okg_drug_id`). Nodes that share an InChIKey are collapsed to one by a **provisional** rule: most edges, then `is_approved`, then lowest ID. | "Node IDs are globally unique and 1:1 (A2 G2); InChIKey is not (E18). Row order must not decide the representative node." The rule "is A6's to freeze (open rule 1)"; A4 applied it and wrote out the groups so A6 could ratify "against real groups rather than prose". | Letting row order pick (a plain `unique`); how-to v2's snippet, which only asserts the join is one-to-one; fixing the rule at A4. | Assistant, turn 1; written up as D18 at turn 19. The rule's wording matches how-to v2's suggestion **[I]**. | **Ratified at A6** (D24) in a form that puts LCC membership first; checked as "the shipped whitelist is derivable from the frozen map" over 19 groups, 19 of 19; no A4 re-run. The "34 groups" was later called an over-read (E25) — §12.3 R1. |
| D19 | The known-indication set is **the graph's own `DRG-DIS`/`INDICATION` edges** (removed at A7), **not a mapping of Broad's free text**. Broad's `indication` and `disease_area` are kept as annotation only. At inference the exclusion is **known indications minus the holdout set**. | Broad's text has no keys; the keyed set already exists in the graph and A7 captures it. Excluding the holdout pairs too "silently zeroes recall". | Mapping Broad's free-text indications onto graph diseases. | How-to v2, adopted by the assistant at turn 1; written up as D19 at turn 19. | Stands. Applied at A7 (D33: 56,809 known indications minus holdout). |

### 7.2 Design choices recorded in the script or the replies

| choice | rationale | turn |
|---|---|---|
| A4 reads only finished A2 and A3 outputs; it never joins the raw Broad files itself | The row-per-vial sample file multiplies drug rows if joined naively; the A2 script already handles it. | 1, 5 |
| Nodes outside the LCC are removed by anti-join against A3's file, on `id` — never by a degree filter | No node has degree 0 (E16), so an anti-join on the edge table "excludes **nobody**". Degree is computed only for colliding nodes, as a tie-breaker. | 1 |
| Compounds with several InChIKeys are matched on **any** of their keys (the "salt fallback") | Their single-key column is empty by design. This is a fallback, "not a resolution of the desalting rule", which stays with A6. | 1, 19, 21 |
| The gate is written first: Launched count, gene-symbol coverage, one row per node, no LCC-excluded node | "the STATUS §8 lesson: *write the gate first*". | 1 |
| The approval disagreement is measured and stated; the whitelist stays Broad-defined | "Launched" and `is_approved` "answer different questions". | 1, 21 |
| Every colliding node is written to a report with the chosen one flagged | So A6 ratifies against data. | 1 |
| The drug→target table covers every Broad compound and keeps symbols that found no gene | Unmatched symbols are to be retried against synonyms before a gene is called absent. | 1 |
| A missing Broad table stops the script with the command that rebuilds it | "fails with a legible message … instead of a raw traceback". | 5 |
| Use the real A2 join script; discard the reconstruction; leave `broad_manifest.json` untouched | The reconstruction "would clobber your A2 pin". | 9, 11 |
| Fix the warnings that can be fixed without changing results; leave the rest; do not upgrade Polars for it | "functionally you're already done with A4". | 15, 17 |
| Neo4j is not needed; the container "should stay stopped, not running" | A4 reads tables on disk; a running container holds memory and re-takes ownership of its import folder. | 3 |
| In both documents, inconsistencies with earlier points are written as **separate, numbered points**, and the earlier text is kept | The user's instruction at turns 18 and 20; the documents' own convention ("Never delete a superseded row"). | 19, 21 |
| "Ship the download script, not the file" | Broad's page says CC-BY 4.0; the files' own restriction line says non-commercial. | 1 |

### 7.3 Hand-offs and contracts created for later steps

| ID | for | content | status at end of chat | later status |
|---|---|---|---|---|
| C1 | A6 | Ratify or replace the provisional collapse rule against `a4_inchikey_collisions.parquet`; "if replaced, re-run A4 so `candidate_whitelist.parquet` agrees." | Open. | Ratified (D24); no re-run. |
| C2 | A6 | The rule for salt forms is still A6's to state. | Open. | D26: match on any key, no desalting — the same as A4's fallback. |
| C3 | A7 | The whitelist enters the frozen bundle as `candidate_whitelist.csv`, keyed on `okg_drug_id` to match a holdout keyed on (`okg_drug_id`, `okg_disease_id`). | Stated. | Done (D30; the bundle). |
| C4 | A7 | Inference exclusion = known indications **minus** the holdout set. | Stated ("A4 records this rule; A7 enforces it"). | D33. |
| C5 | later steps | "Downstream expect **1,700**, not 1,734 / 982 / 984." (E22) | Stated. | For evaluation the whitelist became 1,565 after drugs with no path to any disease were dropped (D35); 86 of the 1,700 have no edges once leakage edges are removed (E27). |
| C6 | write-up | State the 345 of 1,700 approval disagreement; state the 984 Launched compounds with no node as a coverage fact; ship the download script. | Stated. | Carried in the status doc. |
| C7 | — | Retry the 66 unmatched target symbols against `symbol_synonyms` / `obsolete_symbols` "before concluding a gene is absent". | Not done. | The status doc repeats the note; no later step reports doing it **[I]**. |

---

## 8. Problems and corrections

### 8.1 Failures and near-misses (in order)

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

### 8.2 The missing Broad table, step by step

| step | turn | what happened |
|---|---|---|
| 1 | 4 | The script stops: `data/canon/broad_compounds.parquet` does not exist. The user also lists four paths, suspecting a path problem. |
| 2 | 5 | The reply: the paths are right; the file is missing. Search for it, or rebuild it with `a4_broad_join.py`. |
| 3 | 6–7 | The user asks for that script. The assistant does not have it and writes a reconstruction from the status document's description. |
| 4 | 8–9 | The user finds the real script among the A2 files and uploads it. The comparison finds six differences (App. E1). Reconstruction discarded. |
| 5 | 10–11 | The real script runs: 7,540 compounds. The status document's "7,236 compounds" is identified as a mislabelled figure. |

### 8.3 Statements the chat itself corrected

| said at | statement | corrected at | correction |
|---|---|---|---|
| 1 | The Broad table and the other inputs "are frozen on disk" | 5 | The Broad table "isn't on disk". |
| 7 | The reconstruction is "faithful" | 9 | Six differences; "discard my `a4_broad_join.py`". |
| 7 | "if the gate FATALs, the files drifted from what A2 pinned" | 9, 11 | The real script has no such gates; the reconstruction's gate "would have **false-FATAL'd**" on correct data. |
| 1 (from the status document) | Broad has 7,236 compounds | 11 | 7,540; 7,236 have a key. |
| 13 | "expect ~1,734 mapped compounds"; the node count "can come in slightly above" the compound count | 15 | 1,713 compounds and 1,700 nodes; the reply reconciles both with the frozen 1,734 (App. E2) without calling the earlier expectation wrong. |
| 13 | The collision count "is where the ~69 true-duplicate groups (E18) surface" | 15 | 34, "a *subset*" — only those involving a Launched compound. |
| 15 | Adding `empty_as_null=True` to `json_path_match` "should clear" the remaining warnings | 17 | The argument does not exist in this version; the warnings stay. |

### 8.4 Small operational confusions

| turn | what happened | resolution |
|---|---|---|
| 2 | Whether Docker or Neo4j had to be started. | No. |
| 4 | The failure was read as a path problem. | It was a missing file. |
| 6–8 | The A2 join script existed but was not at hand; it was asked for, reconstructed, then found. | The real one was used. |
| 0, 20 | File names: the status document was uploaded as `RETRACERX_PHASE_A_STATUS.md` and the known-issues document as `KNOWN_ISSUES_A3.md`; the outputs were named `RETRACERX_PHASE_A_STATUS.md` and `KNOWN_ISSUES.md`. | — |

### 8.5 The documenter's observations **[I]**

Things noticed while documenting; none is stated in the chat.

| # | observation | basis |
|---|---|---|
| 1 | **The two remaining warnings come from `explode`, not from `json_path_match`.** They are printed against the two `.explode(...)` lines, one of which (line 186, the targets table) has no `json_path_match` anywhere in its chain. Checked while documenting with Polars 1.42.1 installed in a scratch folder: `DataFrame.explode()` called without the argument raises exactly this warning; `explode(..., empty_as_null=True)` raises none; `json_path_match` takes one argument and raises nothing. So the fix was applied to the wrong call, and the right one — one argument on each `explode` — is available without upgrading. The same misattribution is in the status document's note on Polars. In this script the change of default would not alter the output: one explode feeds an inner join and the other is followed by a drop of empty rows. | App. C4, C5; a check in the documenter's sandbox |
| 2 | **"34 collision groups" counts keys that occur on more than one *row*, not on more than one *node*.** Rows are compound–node pairs, so a key shared by two Broad compounds that both map to the same single node is counted as a collision, though no node is in competition. Every row of the winning node is flagged `chosen`, so such a key contributes two chosen rows. | Script text, turn 1 |
| 3 | **The reconciliation "1,734 − 21 = 1,713" is not shown by the output.** 1,713 counts compounds after the LCC step; 21 counts nodes dropped. The run printed no compound count before the LCC step. Likewise "1,700 = 1,713 minus the nodes collapsed away by resolving those 34 collisions" subtracts nodes from compounds; 1,713 − 1,700 is 13, not 34. The two totals differ for two opposite reasons the script allows — several compounds reaching one node, and one multi-key compound reaching several nodes. | App. C4, E2; script text |
| 4 | **"One node per compound" is not enforced.** The gate checks one row per node. A compound with several keys can match several nodes, and each stays in the whitelist. | Script text; D18 wording |
| 5 | **984 is typed in, not measured.** The manifest's `unscoreable_launched` is a constant; the reply's "match STATUS exactly" compares the constant with its own source. 2,718 − 1,713 = 1,005 Launched compounds are not in the mapped set after the LCC step. | Script text; App. C4 |
| 6 | **16,015 is a row count, not a count of drug–gene links.** The targets table is a left join over all 7,540 compounds: it includes the rows whose symbol found no gene, compounds of every clinical phase, and compounds with no InChIKey; its drug side is the Broad name and key, not a graph node ID. The number of rows with a matched gene was not printed. | Script text; App. C4 |
| 7 | **345 leaves out drugs with no `is_approved` value.** The test is "text not equal to `true`"; an empty value is neither counted as a disagreement nor as agreement. The cross-check file would show how many there are; it was not pasted. | Script text |
| 8 | **The whitelist keeps one Broad name per node, picked by row order** (`unique` on the node ID, keep first), when several compounds reach the node. The node set is unaffected. | Script text |
| 9 | **The script's last version has no run in the chat**, and its first version was delivered without any test run. | Turns 1, 14–17 |
| 10 | "a degree filter would have dropped **0**" (`KNOWN_ISSUES.md`, "confirmed live") was not run in this chat; it restates A3's finding. | Turn 21 |

### 8.6 Errata and log numbering

Raised in this chat, with the numbers the status document keeps: **E21** (7,540 compounds, not 7,236),
**E22** (the whitelist is 1,700 nodes; 1,734, 982 and 984 are other things), failure-log entries
**A4-1 … A4-5**, decisions **D18**, **D19**.

---

## 9. Open and deferred items at the end of the chat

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

---

## 10. Re-run recipe — A4 on a fresh machine

Commands are the chat's. Expected output is what the user's pastes showed.

### 10.1 What must exist before A4

| item | from | note |
|---|---|---|
| The repo clone, `.venv-data` (Polars 1.42.1), `scripts/okg_env.sh` | A0, A1 | — |
| `data/canon/canon_nodes.parquet`, `data/canon/canon_edges/*.parquet` | A2 | — |
| `data/manifest/a3_lcc_excluded.parquet` | **A3** (`a3_lcc_excluded.py`) | So A3 must run before A4. |
| `data/sources/repo-drug-annotation-20200324.txt`, `data/sources/repo-sample-annotation-20240610.txt`, `data/manifest/broad_manifest.json` | A2 (see the A2 record, §10.2 step 5) | The manifest is read, never written, here. |
| `scripts/a4_broad_join.py` (the A2 chat's), `scripts/a4_candidate_universe.py` | the repository | See §10.4 for how to recognise the discarded reconstruction. |

Neo4j and Docker are not needed. The reply at turn 3 advises leaving the container stopped.

### 10.2 Steps

**Every session** (repo root):

```bash
export PATH="$HOME/.local/bin:$PATH"
source .venv-data/bin/activate && source scripts/okg_env.sh
export PYTHONPATH="$PWD/scripts"
```

**Step 1 — only if `data/canon/broad_compounds.parquet` is absent.**

```bash
python scripts/a4_broad_join.py \
  --drug   data/sources/repo-drug-annotation-20200324.txt \
  --sample data/sources/repo-sample-annotation-20240610.txt
```

Expect (App. C2): both files `!File_date='8/18/2025'`; `7,540 compounds, 16 columns`;
`with >=1 InChIKey : 7,236/7,540`; `with NO sample row : 18`; `AMBIGUOUS (>1 InChIKey) : 148`;
`Launched compounds : 2,718,  2,548 with a key`.

**Step 2 — the A4 build.**

```bash
python scripts/a4_candidate_universe.py
```

Expect (App. C4) the ten counts of §6.2 and the line
`[OK] A4 complete. Collapse rule 'degree_desc > is_approved_desc > id_asc' is PROVISIONAL — A6 must ratify.`
With the script's final version the `is_in` and `streaming` warnings should be gone and two
`empty_as_null` warnings remain, as the reply at turn 17 says; that run is not in the chat **[U]**.

It writes the six files of §5.1.

### 10.3 Checkpoints at a glance

| checkpoint | value |
|---|---|
| Broad table | 7,540 compounds; 7,236 with a key; 148 with several; 2,718 Launched |
| Mapped compounds after the LCC step | 1,713 |
| Nodes dropped as outside the LCC | 21 |
| Whitelist | 1,700 nodes |
| "Collision groups" | 34 |
| Target rows / unmatched symbols | 16,015 / 66 |
| Gene symbol coverage | 0.9968 |
| Approval disagreement | 345 |

### 10.4 If a step stops

| message | meaning | do |
|---|---|---|
| `[FATAL] data/canon/broad_compounds.parquet not found` | The Broad table is missing. | Step 1. |
| `FileNotFoundError … broad_compounds.parquet` (a raw traceback) | Same, from a copy of the script older than turn 5. | Use the repository version; step 1. |
| `[FATAL] missing inputs: …` | Another input is missing. | Run the step that produces it (§10.1). |
| `DuplicateError … 'inchikeys'` | A copy of the script older than turn 13. | Use the repository version. |
| `TypeError … json_path_match() got an unexpected keyword argument 'empty_as_null'` | The turn-15 copy. | Use the repository version. |
| `[GATE] Launched drifted: … != 2718` | The Broad table was built from different files. | Compare the raw files with `broad_manifest.json`; do not edit the constant. |
| `[GATE] GEN symbol coverage collapsed` | `canon_nodes.parquet` is not the A2 output. | Go back to A2. |
| A `[FATAL]` line saying `broad_compounds` has no `targets` column | The table was not built by the A2 join script. | Step 1 with the right script. |
| `[GATE] whitelist not 1:1 on okg_drug_id`, or `[GATE] LCC-excluded node leaked into whitelist` | The collapse or the exclusion failed. | Stop; this did not occur in the chat. |
| In step 1: a stop on a `!File_date` mismatch | The two raw files are not a matching pair. | Download both again (A2 record). |
| In step 1: `[GATE] compounds: 7540 != 7236` | **The discarded reconstruction is being run.** It also has `--manifest` and `--allow-date-mismatch` options and would overwrite `broad_manifest.json`. | Replace it with the A2 chat's script. |

### 10.5 Traps already handled — do not re-solve

- Do not exclude drugs by degree; use `a3_lcc_excluded.parquet`.
- Do not join the raw Broad files inside A4, and do not de-duplicate on the drug name.
- Do not treat 7,236 as the number of compounds.
- Do not let the reconstruction of `a4_broad_join.py` run; do not let anything rewrite
  `broad_manifest.json`.
- Do not add `empty_as_null` to `json_path_match`.
- Do not map Broad's free-text indications onto graph diseases.
- Do not read 1,734, 982 or 984 as the size of the candidate set.

### 10.6 Later-status notes and what could differ on a fresh machine

- **The rule was ratified, not replaced** (status doc D24), in a form that prefers nodes inside the
  LCC first. A4 was not re-run; the 1,700-node whitelist stands.
- **The whitelist used for evaluation is smaller**: 1,565, after 135 drugs with no path to any
  disease in the leakage-filtered graph were dropped at A8 (D35).
- **"34" is not the number of true collision groups.** The status doc later measured 19 and found 49
  `chosen` rows in the report (E25) — §12.3 R1.
- **Polars.** The environment is pinned at 1.42.1. Under Polars 2 the default of `explode` changes
  (§8.5 #1); the output of this script should not change, but the warning is the cue to set the
  argument.
- **A fresh Broad download** may carry other counts; then the Launched gate stops the script. Record
  the difference; do not force the old numbers.
- **Order.** If the A2 re-run already ran its Broad join (A2 record, §10.2 step 7), step 1 here is
  unnecessary.

### 10.7 Time and resources

No run was timed in the chat **[U]**. No GPU, no network, no database.

---

## 11. Enhancement hooks

Ideas, limits and unanswered questions this chat leaves for a capability iteration. "(chat)" marks
ones the chat itself raised; the rest are the documenter's **[I]**.

| # | hook | why it matters |
|---|---|---|
| 1 | **The drug→target table is not yet a graph-side reference** (§8.5 #6): it is keyed on Broad names, covers every phase, and keeps unmatched rows. A version keyed on `okg_drug_id`, with matched links counted, was not built. | The chat itself says it "matters more than it looks": the graph has only 20,694 drug–gene edges for 16,766 drugs, so Broad's targets are the densest mechanism evidence available. |
| 2 | **66 target symbols found no gene**; retrying against `symbol_synonyms` and `obsolete_symbols` was described and not done (chat). | Lost drug–target links for no data reason. |
| 3 | **About 1,000 of 2,718 Launched compounds are not candidates** — no InChIKey, or no node with that key (chat: "a coverage fact"). | The candidate set is 63% of marketed drugs in Broad; other keys (names, other identifiers) were not tried here. |
| 4 | **Only Launched compounds are candidates.** 4,822 Broad compounds in other phases are in the annotation and target tables but not in the whitelist. | A wider candidate set (late-phase drugs) is a setting, not a rebuild. |
| 5 | **Broad's indication, disease-area and mechanism text is stored and unused** (chat: annotation only). | Material for case studies, for prompts, or as weak labels. |
| 6 | **Broad "Launched" and the graph's `is_approved` disagree on 345 of 1,700** (chat). The direction and causes were not examined; drugs with no value are not counted (§8.5 #7). | A choice of candidate definition, and a data-quality signal for the write-up. |
| 7 | **The collision report mixes two things** (§8.5 #2). A report per key with the number of distinct nodes would separate true node collisions from Broad-side duplicates. | It would settle the 34 / 49 / 19 question the status doc leaves open. |
| 8 | **One Broad name per node is kept by row order** (§8.5 #8); a multi-key compound can add several nodes (§8.5 #4). | Traceability from a proposed node back to Broad's record. |
| 9 | **984 should be measured**, with its two parts (no key; key but no node). | The manifest currently repeats a typed constant. |
| 10 | **The warnings can be silenced now** by one argument on each `explode` (§8.5 #1), and the status document's Polars note corrected. | Removes a known trap before any Polars upgrade. |
| 11 | **No test data exists for this script**; it was first run on the real data (§8.5 #9). | Two of the three failures were code faults a small test would have caught. |

---

## 12. Gaps and reconciliation

### 12.1 Coverage ledger

| what | count | where in this record |
|---|---|---|
| Turns read | 22 of 22 (0–21) | §4, one row per exchange |
| User messages | 11 | §3.2 — instruction messages word for word; pastes in App. C |
| Pasted outputs | 5 | App. C1–C5, complete |
| One-off commands | 1 | App. D1 |
| Scripts written | 1 kept, 1 discarded | §5.1, §5.3 — listed, not reprinted |
| Decision file | 1 | App. A1 — the decision content of `a4_manifest.json` |
| Documents | 2 (status document, `KNOWN_ISSUES.md`) | §5.2 — mapped, not reprinted |
| Chat-only texts | 2 | App. E1 (turn 9), App. E2 (turn 15) |

### 12.2 Not recoverable from the transcript **[U]**

| item | turn | effect |
|---|---|---|
| The status document as uploaded (end of A3, 474 lines) | 0 | Its edited passages are quoted at turn 19; the rest is known through its later version in the project. |
| The real `a4_broad_join.py` as uploaded | 8 | Known from the reply's comparison (App. E1), its output (App. C2) and the A2 record. |
| `KNOWN_ISSUES_A3.md` as uploaded (735 lines) | 20 | Its edited passages are quoted at turn 21. |
| A run of the final `a4_candidate_universe.py` | after 17 | The last visible run is of the turn-13 version. |
| The contents of the five output files and of `a4_manifest.json` on the box | — | Only the counts were pasted. |
| Sandbox tool output | 13, 15, 17, 19, 21 | Known from the replies. |
| Run times; commit and push | — | Not shown. |

### 12.3 Reconciliation against the project documents

Compared with `RETRACERX_PHASE_A_STATUS_COMPLETED.md` (status doc, end of A8),
`ReTraceRx_PhaseA_Data_Foundations_HowTo_v2.md` (how-to v2) and the A2 and A3 conversation records.

| # | topic | this chat | project documents | note |
|---|---|---|---|---|
| R1 | Collision groups | 34, read as "a subset of E18's 69" that involve a Launched compound | E25: three integers — **34** (this chat's figure), **49** `chosen` rows in the report, **19** Launched-touching collision groups measured directly; ratification used 19; "suspected multiple `chosen` rows per group", re-audit pending | **[I]** The script's counting (§8.5 #2) fits all three: 34 − 19 = 15 keys shared by two compounds on one node, each giving two chosen rows; 19 + 2 × 15 = 49. Not verified against the file. The status doc's D18 row and facts table still say 34. |
| R2 | "69 true duplicate groups" | Taken from the status document as the full collision set | E24: 69 was scoped to the LCC and to same-name groups; the full same-key population is 75 groups | Superseded later. |
| R3 | Collapse rule | Provisional: edges, approved, lowest ID | D24: ratified with LCC membership first; 19 of 19 | Adopted with one addition. |
| R4 | Whitelist | 1,700 nodes | 1,700 stands; 1,565 used for evaluation (D35); 86 have no edges in the filtered graph (E27) | Refined later. |
| R5 | Mapped compounds | 1,713, explained as 1,734 − 21 | Same wording kept: "1,734 − 21 LCC-excluded nodes dropped" | Carried forward unchanged; see §8.5 #3. |
| R6 | Broad compound count | 7,540; 7,236 with a key; 18 with no sample row (E21) | Same | Consistent. The A2 record notes the earlier "7,236 compounds" and "~304 with no sample row". |
| R7 | Target table | 16,015 "edges", 66 unmatched | Same figures, same word | Consistent; see §8.5 #6. |
| R8 | Approval disagreement | 345 of 1,700 | Same | Consistent. |
| R9 | 984 | "match STATUS exactly" | "984 are unscoreable vs OKG (no OKG node)" | The same figure throughout; first reported in the A2 chat as 170 without a key plus 814 without a node. Not re-measured here (§8.5 #5). |
| R10 | Known indications | D19 | D33 applies it: 56,809 | Consistent. |
| R11 | Polars warning | Attributed to `json_path_match` | Status doc §2: "Polars 2.0 will change `empty_as_null` default on `str.json_path_match`"; A4-5: "needs a Polars bump to pin" | Both differ from the check in §8.5 #1. |
| R12 | Broad table on disk | Missing; rebuilt | A4-1; "rebuilt at A4" | Consistent. App. C2 is the only visible run of the A2 join script in any chat documented so far. |
| R13 | How-to v2, A4 section | — | Written before A4 ran: "A2 already **pinned both files and built `data/canon/broad_compounds.parquet`**"; "7,236 compounds (~3.1 vials each)"; its snippet asserts the join is one-to-one | Stale against this chat on all three; the status doc wins by the project's rule. |
| R14 | `KNOWN_ISSUES.md` | The uploaded version already had A3's sections 17–20; this chat added 21–23 | Status doc §7: "E16–E20 not yet written into `docs/KNOWN_ISSUES.md`" | That status line is stale relative to this chat's input. |
| R15 | Date | Changelog row dated 2026-07-25 | Same row | Consistent. |
| R16 | Decisions, errata, log | D18, D19; E21, E22; A4-1 … A4-5 | Same numbers and wording | Consistent. |

### 12.4 How this record was checked

- All 22 turns were read through the conversation tool and noted as they were read.
- The five pasted outputs and the one command were transcribed into App. C and App. D as each page
  was read; markup escapes introduced by the tool were converted back and checked for.
- Every count in §6 was traced to a paste; what each count measures was taken from the script text
  in the chat.
- Re-computed: 7,236 / 7,540 = 96.0%; 2,548 / 2,718 = 93.7%; 22,612 / 7,540 = 3.0; 1,713 / 2,718 =
  63.0%; 345 / 1,700 = 20.3%; 2,718 − 1,713 = 1,005; 7,540 − 2,718 = 4,822; 34 − 19 = 15 and
  19 + 30 = 49.
- One behaviour was tested while documenting (§8.5 #1): Polars 1.42.1 in a scratch folder, `explode`
  with and without the argument, and `json_path_match`. Nothing of the project's was run.
- Later-status notes were taken from the status doc and how-to v2 as read in this session, and
  appear only in the "later status" columns, §10.6 and §12.3.
- Tables were checked mechanically for column counts; section and appendix references were checked
  against the headings of all three parts.
