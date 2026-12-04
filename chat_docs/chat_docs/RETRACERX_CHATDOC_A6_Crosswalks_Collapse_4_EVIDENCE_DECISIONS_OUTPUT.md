# ReTraceRx — Conversation record: A6 (crosswalks and collapse rules) — Part 4 of 5: evidence — decision content, terminal output, commands

Word-for-word material for the A6 conversation record (Parts 1 to 3, files
`RETRACERX_CHATDOC_A6_Crosswalks_Collapse_1_RECORD.md`, `…_2_DECISIONS_PROBLEMS.md` and
`…_3_RERUN_GAPS.md`). Nothing here is new analysis, and everything is reproduced as the chat left
it.

| appendix | contents |
|---|---|
| **A** | The decision content of `a6_decisions.json` and `a6_coverage.json`; the decision sections of the A6 how-to as first written; decisions D23–D28; errata E23 (as resolved), E24 and E25; the open rules as resolved, with the extended contract point and the open items added; the failure-log rows A6-1 … A6-3 |
| **C** | Terminal output the user pasted during the run (re-run checkpoints) |
| **D** | One-off commands — two inspection snippets |
| **E** | Texts that exist only as chat messages — in Part 5 |

(There is no Appendix B.) The four scripts the chat wrote — `a6_collapse_rules.py`,
`a6_emit_crosswalks.py`, `a6_verify.py`, `a6_ratify_drug_collapse.py` — are **not** reprinted: the
repository is their source. They are described in §5.1 of Part 1. The two documents the chat wrote
or extended are mapped in §5.2 of Part 1.

---

## Appendix A — Decision content

### A1 — `data/manifest/a6_decisions.json`: what the scripts write (turns 1 and 11)

Three scripts write to this file in turn. `a6_collapse_rules.py` writes it whole on every run;
`a6_emit_crosswalks.py` then fills in `frozen_disease_reach`; `a6_ratify_drug_collapse.py` then
changes rule 1's status and adds a block. The decision-bearing fields are fixed text in the
scripts and are reproduced exactly; the stamped fields are named. The layout is a listing, not the
JSON file itself. The file as it stands on the box was never pasted.

As the first script writes it (turn 1):

```text
stage: "A6"
rule_1_drug_inchikey_collapse:
  status:             "RATIFIED_from_A4"        (script comment: set to "REPLACED" if you change the rule (then re-run A4))
  rule:               "most edges > is_approved True > lowest id"
  n_groups_measured:  <stamped>
  warrant:            "InChIKey is not unique on the graph (E18/E14); row order must not pick the node."
  artifact:           "data/manifest/a6_drug_collapse.parquet"
  supersedes_open_rule: 1
rule_2_broad_salt_forms:
  status:   "FROZEN"
  rule:     "match a Broad compound on ANY key in its `inchikeys` list; do not desalt to a parent structure. A4's salt fallback already explodes `inchikeys` and joins on any key."
  warrant:  "148 Broad compounds carry >1 distinct InChIKey (E13); 127 different-key OKG groups (E18). Connectivity-block (first-14) matching is NOT used — ChEMBL registers salt forms separately, so the block collapses distinct nodes and a 1:1 join duplicates gold pairs."
  supersedes_open_rule: 2
rule_3_disease_cui_collapse:
  status:           "FROZEN"
  rule:             "most edges > id_prefix EFO>MONDO>other > lowest id"
  n_cuis_measured:  <stamped>
  warrant:          "21 CUIs -> 2 DIS nodes (EFO+MONDO); left as duplicates, A7's holdout double-counts (D22)."
  artifact:         "data/manifest/a6_disease_collapse.parquet"
  supersedes_open_rule: 3
rule_4_dis_multi_cui:
  status:   "CLEAN_no_rule"
  warrant:  "0 DIS nodes carry >1 CUI (STATUS §7)."
rule_5_drugbank_dup:
  status:   "CLEAN_no_rule"
  warrant:  "DrugBank duplication is 0 on the graph side (E18)."
e23_native_key_ruling:
  decision:                      "native disease key = the promoted `umls_cui` column ONLY"
  concept_ids_counts_as_native:  false
  frozen_disease_reach:          null   (script comment: filled by a6_emit_crosswalks after re-measurement (expect 717/1462))
  supersedes:                    "a6_keys.json reach=719 (counted 2 CUIs via secondary `concept_ids` and labelled them native — see E23). umls_cui_xrefs add 0 net repoDB matches."
a1_keycoverage_decision: "SUPERSEDED by a6_collapse_rules.py + a6_emit_crosswalks.py; a1_keycoverage.py is retired (STATUS §7 non-blocking)."
```

In the Python source the last two values of the E23 block are `False` and `None`; the JSON file
shows them as `false` and `null`. Values stamped in the chat's runs: `n_groups_measured` 75 and
`n_cuis_measured` 21 (turn 4); `frozen_disease_reach` becomes `{"reached": 717, "of": 1462}` when
the second script runs (turn 6).

What the fourth script changes inside `rule_1_drug_inchikey_collapse` when the outcome is RATIFIED
(turn 11):

```text
status: "RATIFIED"                      (replaces "RATIFIED_from_A4")
ratification:
  definition:                 "candidate_whitelist is derivable from a6_drug_collapse on every Launched-touching collision group"
  operative_groups:           <stamped>   (number of Launched-touching collision keys)
  agree:                      <stamped>   (keys where the whitelist holds exactly the map's node)
  a4_rerun_used:              <stamped>   (true if any drift was found and the re-run branch ran)
  collision_population_full:  <stamped>   (all same-key DRG groups)
  collision_population_note:  "full same-key DRG population (superset); E18's 69 is LCC AND name-duplicate scoped and is not the map population"
  lcc_aware_rule:             "lcc_member > most edges > is_approved > lowest id"
```

Values stamped in the chat's run (turn 12): `operative_groups` 19, `agree` 19, `a4_rerun_used`
false, `collision_population_full` 75. Nothing is written when the script stops on a map defect or
on unresolved drift. Rule 1's own `rule` field is not touched, so after this run the block holds
two rule texts **[I]** (Part 2, §8.5 #5).

Later status (not from this chat): the decisions this file carries stand at the end of A8 as
D23–D28 of the status document.

### A2 — `data/manifest/a6_coverage.json`: the fixed texts (turn 1)

Generated by `a6_emit_crosswalks.py`. Same conventions as A1. Its values were never pasted; the
printed output gives the disease reach (717 of 1462) and the gate output gives the drug reach
(1905).

```text
note: "denominators explicit; these are measured boundaries, not failures"
repodb_disease_reach_native_umls_cui: {reached: <stamped>, of: <stamped>, pct: <stamped>, ruling: "native = promoted umls_cui only; concept_ids NOT counted (E23)"}
repodb_drug_reach_drugbank:           {reached: <stamped>, of: <stamped>, pct: <stamped>}
broad_launched_reach_inchikey:        {reached_keys: <stamped>, of_launched: <stamped>, note: "pre-LCC key reach; final whitelist is 1,700 nodes (A4, E22)"}
disease_space:                        {dis_nodes_total: <stamped>, oba_excluded: <stamped>, non_oba: <stamped>, with_umls_cui: <stamped>, caveat: "only ~6.8% of DIS nodes touch a drug (STATUS §4); '36,345 diseases' overstates ~14x"}
```

The first two blocks are written only if A5's two files are present.

### A3 — The decision sections of `ReTraceRx_PhaseA_A6_HowTo.md`, as first written (turn 1)

Four sections of the how-to carry decisions. They were written before any script had run and were
not revised afterwards: the 69 groups and the 34 Launched-touching groups named here were measured
at turns 4 and 12 as 75 and 19 (Part 2, §8.5 #17).

"Collapse rules — what's open and how A6 closes each":

```text
| rule | what | A6 action | artifact |
|---|---|---|---|
| **1 drug** | 69 same-InChIKey groups (E18); one Broad key → >1 OKG node | **Ratify A4's provisional rule** (*most edges > `is_approved` > lowest id*, D18) and extend to all groups; FATAL if A6's choice disagrees with A4 on any of the 34 Launched-touching groups | `a6_drug_collapse.parquet` |
| **2 salt** | 148 Broad salt forms (E13) + 127 different-key OKG groups | Freeze: **match on any key in Broad's `inchikeys` list**; do **not** desalt via the first-14 connectivity block (ChEMBL registers salt forms separately — the block collapses distinct nodes and a 1:1 join duplicates pairs) | recorded in `a6_decisions.json` |
| **3 disease** | **21 CUIs → 2 DIS nodes** (EFO + MONDO); A5 flagged, did not collapse (D22) | Freeze: **most edges > prefix EFO>MONDO>other > lowest id**; emit one chosen node per CUI so A7's holdout can't double-count | `a6_disease_collapse.parquet` |
| 4 | 0 DIS nodes carry >1 CUI | clean — no rule | — |
| 5 | 0 DrugBank-side duplication | clean — asserted by G2, no rule | — |

**Why rule 3 is not optional:** `repodb_resolved.parquet` left-joins the 21 two-node CUIs and
flags them (D22). If A7 keys the holdout on those unresolved CUIs, each becomes two pairs — a
silent double-count in the evaluable-positive denominator (STATUS A5→A7 warning).
```

"E23 — reconcile the disease reach, then re-freeze":

```text
`a6_keys.json` froze reach = **719**; A5's native `umls_cui` match measured **717**. The −2 is not
whitespace and not xrefs — `a5_key_probe.py` counted 2 CUIs via a **secondary field**
(`concept_ids`) and labelled them "native".

**Ruling (frozen in `a6_decisions.json`): native = the promoted `umls_cui` column only.**
`concept_ids` does **not** count. `a6_emit_crosswalks.py` re-measures and re-freezes the reach at
the observed value (expected **717 / 1,462 = 49.0%**), superseding the 719. Immaterial to the ~49%
ceiling; it just makes the single number clean and reproducible. The gate (G7) enforces ±5 of 717.
```

"`a1_keycoverage.py` — the decision STATUS asked for":

```text
STATUS §7 flags `a1_keycoverage.py` as *written but never run — decide, don't leave ambiguous.*
**Decision: retire it.** Its purpose (coverage of the frozen keys against `canon_nodes`) is now
served by `a6_emit_crosswalks.py` (coverage) and `a6_collapse_rules.py` (the 1–3 collapse sets),
both of which measure against `canon_nodes` directly. This is recorded in `a6_decisions.json`
(`a1_keycoverage_decision: SUPERSEDED`).
```

"What A6 hands to A7 (the contract)":

```text
- **`data/holdout/drug_xwalk.parquet`** and **`data/holdout/disease_xwalk.parquet`** — both keyed
  on the OKG node id.
- **`a6_drug_collapse.parquet`** / **`a6_disease_collapse.parquet`** — the representative node per
  colliding key. A7 **must apply the disease collapse before keying the holdout** (STATUS A5→A7),
  or the 21 two-node CUIs double-count.
- **`a6_decisions.json`** — rules 1–5, the E23 ruling, and the frozen reach; feeds A7's
  `MANIFEST.json` alongside the A2/A4/A5 manifests.
- **Ratification note:** A4's whitelist collapse rule is now **ratified**, so
  `candidate_whitelist.parquet` (1,700 nodes) stands and A4 does **not** need re-running. If you
  instead *replace* the rule in `a6_decisions.json`, set its status to `REPLACED` and re-run
  `scripts/a4_candidate_universe.py` so the whitelist agrees (D18).

**Carry to the writeup (not A6's to fix, but A6 confirms the numbers):** disease coverage is
bounded at ~49% by the graph, not by mapping (D9); and the A5 circularity caveat — 94.5% of
evaluable positives are already `DRG-DIS/INDICATION` edges, only ~217 graph-independent — still
governs how recovery is reported.
```

### A4 — Decisions D23–D28 as first written (turn 17)

Rows added to the status document's decisions table (§3 of that document), after D22:

```text
| D23 | A6 | **Drug collapse map = the FULL same-key DRG population (75 groups), not E18's 69** | A superset can't silently miss a needed key; the drug InChIKey collapse is consumed by exactly one join (Broad→OKG). E18's 69 is LCC **and** name-duplicate scoped and drops same-key/different-name collisions (E24). All 75 are in the LCC. | `a6_decisions.json`, `a6_drug_collapse.parquet` |
| D24 | A6 | **Ratification = the shipped whitelist is derivable from the frozen map, tested over the LAUNCHED-TOUCHING subset (19 groups)** — not against A4's `chosen` flags | Tests the artifact that shipped, not A4's bookkeeping (whose `chosen`-count 49 is inflated, E25). LCC-aware rule: **`lcc_member` > most edges > `is_approved` > lowest id** — plain "most edges" can pick an island node across the LCC boundary (E16/E17). Result: 19/19 agree; A4's 1,700-node whitelist stands, no re-run. | `a6_decisions.json` (`collapse_rule_status: RATIFIED`) |
| D25 | A6 | **Disease CUI→2-node collapse rule** (the 21 EFO+MONDO CUIs): most edges > prefix EFO>MONDO>other > lowest id | 21 CUIs resolve to 2 DIS nodes; unhandled, A7's holdout double-counts. A6 emits one chosen node per CUI. | `a6_disease_collapse.parquet`, `a6_decisions.json` |
| D26 | A6 | **Salt rule**: match a Broad compound on ANY key in its `inchikeys` list; **no first-14 connectivity-block desalting** | 148 Broad compounds carry >1 key (E13). ChEMBL registers salt forms as separate nodes, so the connectivity block collapses distinct nodes and a 1:1 join duplicates gold pairs. | `a6_decisions.json` |
| D27 | A6 | **E23 ruling: native disease key = the promoted `umls_cui` column ONLY** (`concept_ids` does not count); reach re-frozen at **717/1,462 = 49.0%** | `a6_keys.json`'s 719 counted 2 CUIs via the secondary `concept_ids` field and labelled them native (E23). One clean definition; `umls_cui_xrefs` add 0 net repoDB matches. Immaterial to the ~49% ceiling. | `a6_decisions.json`, `a6_coverage.json` |
| D28 | A6 | **`a1_keycoverage.py` retired** (never run) | Its purpose — coverage of the frozen keys and the 1–3 collapse sets against `canon_nodes` — is now served by `a6_emit_crosswalks.py` + `a6_collapse_rules.py`, which measure directly. Closes the STATUS §7 "decide, don't leave it ambiguous" item. | `a6_decisions.json` |
```

Later status (not from this chat): D23–D28 are unchanged in the status document at the end of A8.

### A5 — Errata E23 (as resolved), E24 and E25, and three "Superseded beliefs" rows, as first written (turn 17)

Rows of the status document's errata table (§6 of that document). The E23 row replaces the longer
OPEN text that the A5 chat had written (reproduced in the A5 conversation record, App. A3).

```text
| **E23** | **A5** | **RESOLVED (A6, D27)** | **The frozen disease reach of 719 is not reproducible as a pure native `umls_cui` join — A5 measures 717.** `a6_keys.json` records `reachable_native_and_xrefs = 719`; A5's native `umls_cui` exact match reaches **717 / 1,462**; the −2 was 2 CUIs counted via the secondary `concept_ids` field and mislabelled "native". **A6 ruling (D27): native = the promoted `umls_cui` column ONLY; `concept_ids` does not count. Reach re-frozen at 717 / 1,462 = 49.0%**, verified by `a6_verify.py` G7. |
| **E24** | **A6** | **OPEN** | **E18's "69 same-key groups" is NOT the full same-key population — it is LCC ∩ name-duplicate scoped.** E18 partitioned *830 duplicate-name groups*, so a group sharing an InChIKey but with different names is invisible to it. The full same-key DRG population, measured, is **75** (all in the LCC). The 6-group delta is same-key/different-name collisions the name-first partition never counted. The collapse map is built on the **75** (superset, D23); it is not drift. |
| **E25** | **A6** | **OPEN** | **Three different integers for the Launched-touching collision set — 34 vs 49 vs 19.** STATUS §4 / D18 recorded **34** ("collision groups collapsed"); `a4_inchikey_collisions.parquet` carries **49** `chosen` rows; the directly-measured Launched-touching collision count (Broad Launched keys ∩ same-key groups) is **19**. The ratification denominator is **19**; 34 and 49 are over-reads. Ratification is defined against the shipped whitelist (D24), so this is immaterial to correctness — but `a4_inchikey_collisions.parquet` should be re-audited to explain the 49 (suspected multiple `chosen` rows per group). Same *prose-treated-as-measurement* family as A2-5 / A4-3 / A5-3. |
```

Rows added to its table "Superseded beliefs (kept deliberately)":

```text
| "69 is the same-key duplicate population" | A3 E18, how-to A6, open rule 1 | **E24** — 69 is LCC∩name-dup scoped; full same-key population is **75** (all in LCC) |
| "disease reach is 719 (native `umls_cui`)" | a6_keys, STATUS §4, how-to v2 A6 | **E23 RESOLVED / D27** — re-frozen at **717**; native = `umls_cui` only |
| "Launched-touching collision set is 34" | STATUS §4, D18 | **E25** — measured operative set is **19** (34/49 over-read) |
```

Later status (not from this chat): E24 and E25 are still OPEN in the status document at the end
of A8, with this wording. On what the 49 rows are, see Part 2, §8.5 #2; on the six groups, §8.5 #4;
on where the 719 came from, §8.5 #1.

### A6 — The open rules as resolved, the extended contract point and the open items added (turn 17)

In the status document's open items (§7 of that document). The block of open rules, which until
then was headed "A6 open rules (must resolve before A7 builds holdouts)":

```text
**A6 open rules — ALL RESOLVED (A6)**
1. ✅ **RESOLVED (D23/D24).** Population is **75** same-key groups, not 69 (E24). A4's provisional rule was **RATIFIED**, not replaced: ratification defined as *whitelist-reflects-map* over the **19** Launched-touching groups (E25), verified **19/19** by `a6_ratify_drug_collapse.py`. Rule is LCC-aware (`lcc_member` first) to prevent island-node selection (E16/E17); moot here as all 75 are in the LCC. `candidate_whitelist.parquet` (1,700) stands, **no A4 re-run**.
2. ✅ **RESOLVED (D26).** Salt rule frozen: match on any key in Broad's `inchikeys` list; **no** first-14 connectivity-block desalting.
3. ✅ **RESOLVED (D25).** 21 CUIs → 2 DIS nodes collapsed by rule (most edges > EFO>MONDO>other > lowest id) → `a6_disease_collapse.parquet`. A7 **must apply this before keying the holdout** (contract below).
4. **[V] 0 OKG DIS nodes carry >1 CUI** — this direction is clean, no rule needed. (Confirmed.)
5. **[V] No DrugBank-side duplication** — confirmed by `a6_verify.py` G2 (0 DrugBank ids → >1 node).
```

The last point of the "A5 → A7" contract, extended (its first two sentences are the A5 chat's,
with "before A6 ratifies the rule" changed to "before applying the rule"):

```text
- **⚠️ A7 must apply A6's disease-collapse rule first.** The 21 two-node CUIs (open rule 3) are
  **not** collapsed in `repodb_resolved.parquet`; keying the holdout before applying the rule
  will double-count those pairs. **A6 has now emitted `a6_disease_collapse.parquet`** — A7 joins
  on it (`umls_cui` → `chosen_okg_dis_id`) before keying. `a6_verify.py` G9 confirms every
  repoDB multi-node CUI is covered by the map.
```

Under "Non-blocking" — one item marked resolved and two new ones:

```text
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
```

And the E23 item, marked resolved:

```text
- ✅ **RESOLVED (D27): E23 reconciliation.** A6 ruled native = promoted `umls_cui` only
  (`concept_ids` excluded) and re-froze the reach at **717 / 1,462 = 49.0%**, superseding the 719.
  Verified by `a6_verify.py` G7.
```

Later status (not from this chat): all of this stands unchanged at the end of A8; the contract
point then carries a note that A7 applied the map (Part 3, §12.3 R9).

### A7 — Failure-log rows A6-1 … A6-3 and the "new lesson" paragraph, as first written (turn 17)

Rows added to the status document's failure log (§8 of that document); its columns are number,
stage, "what", "surfaced as" and "fix". None of the three was a failed run (Part 2, §8.1).

```text
| A6-1 | A6 | E18's **69** (LCC∩name-dup scoped) treated as the full same-key population | reconciled at run: measured **75**, all in LCC | measure the full key population; record the delta as **E24**, not drift; map built on 75 (superset) |
| A6-2 | A6 | Shallow ratification guard printed `19/49 ... OK` and **skipped 30 groups** with a green pass | partial coverage reported as success | `a6_ratify_drug_collapse.py` redefines ratification as *whitelist-reflects-map* over the **measured** operative set (19); partial coverage now FATALs. The "30 unratified" were phantom rows in an inflated denominator (**E25**), not real gaps |
| A6-3 | A6 | (caught, not shipped) "most edges" tiebreak can select an **LCC-island node** across the boundary (E16/E17: island degrees up to 63) | would point the whitelist at an unreachable node | LCC-aware rule: `lcc_member` sorted first; measured moot (all 75 groups in LCC) but the guard stays and `MAP_DEFECT` FATALs before any A4 re-run |
```

Paragraph appended to the "pattern" text that follows the log:

```text
**A6 makes it a *sixth* and *seventh* time, and adds a new lesson.** The 69-vs-75 (A6-1/E24) and
34-vs-49-vs-19 (A6-2/E25) discrepancies are both prose-treated-as-measurement — but A6-2 exposes a
second failure shape: a **guard that reports partial coverage as success.** The `19/49 ... OK`
line was not wrong about the 19; it was silent about the 30 it never checked. **A gate must fail on
an incomplete denominator, not just on a mismatch within the sample it happened to cover** — measure
the operative population directly and assert full coverage of it. A6-3 reinforces the LCC lesson from
A3: a rule that reasons about "edges" must know which side of the LCC boundary a node sits on.
```

---

## Appendix C — Terminal output as the user pasted it

No paste in this chat includes the command line that produced it. Each block is the whole of the
user's message.

### C1 — `a6_collapse_rules.py` (turn 4)

```
[a6] measured same-InChIKey drug groups: 75
[a6] drug collapse ratified against A4 on 19/49 Launched groups: OK
[a6] wrote data/manifest/a6_drug_collapse.parquet  (75 groups)
[a6] measured CUIs mapping to >1 DIS node: 21
[a6] wrote data/manifest/a6_disease_collapse.parquet  (21 CUIs collapsed)
[a6] wrote data/manifest/a6_decisions.json
[a6] collapse rules frozen. Next: a6_emit_crosswalks.py
```

### C2 — `a6_emit_crosswalks.py` (turn 6)

```
[a6] wrote data/holdout/drug_xwalk.parquet  (16766 DRG nodes; 6590 distinct DrugBank ids; 3395 Broad-annotated)
[a6] wrote data/holdout/disease_xwalk.parquet  (25348 non-OBA DIS nodes)
[a6] E23 re-froze disease reach at 717/1462 in data/manifest/a6_decisions.json
[a6] wrote data/manifest/a6_coverage.json
[a6] wrote data/manifest/a6_manifest.json
[a6] crosswalks emitted. Next: a6_verify.py, then A7.
```

### C3 — `a6_verify.py` (turn 8)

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

### C4 — `a6_ratify_drug_collapse.py` (turn 12)

The table in the middle is how Polars prints a one-row result.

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
/home/ec2-user/retracerx/scripts/a6_ratify_drug_collapse.py:150: DeprecationWarning: In Polars 2.0, the default behavior for `empty_as_null` will change to `False`. To keep the current behavior, explicitly set `empty_as_null=True`.
  salt = launched.filter(pl.col("inchi_key").is_null()).select("inchikeys").explode("inchikeys")
[ratify] Launched-touching collision groups (the ratification denominator): 19
/home/ec2-user/retracerx/scripts/a6_ratify_drug_collapse.py:166: DeprecationWarning: In Polars 2.0, the default behavior for `empty_as_null` will change to `False`. To keep the current behavior, explicitly set `empty_as_null=True`.
  op_nodes = (operative.explode("ids").rename({"ids": "id"}).select(["inchi_key", "id"])
[ratify] agree (whitelist reflects map): 19/19
[ratify] wrote RATIFIED status + full denominator to data/manifest/a6_decisions.json
[ratify] RATIFIED: 19 Launched-touching group(s), whitelist reflects the map.
```

---

## Appendix D — One-off commands

Two snippets, both written at turn 5 to inspect A4's collision file after the first run printed
"19/49". No output of either was pasted, and whether they were run is not known **[U]**. They also
appear, in context, inside the reply reproduced as App. E2 (Part 5).

### D1 — How many rows, distinct keys and flagged rows does A4's file hold? (turn 5)

```python
import polars as pl
a4 = pl.read_parquet("data/manifest/a4_inchikey_collisions.parquet")
print("rows:", a4.height, "| distinct keys:", a4["inchi_key"].n_unique(),
      "| chosen rows:", a4.filter(pl.col("chosen")).height)
print(a4.filter(pl.col("chosen")).group_by("inchi_key").len().sort("len", descending=True).head())
```

### D2 — How many of A4's keys are not same-key groups of drug nodes? (turn 5)

Continues D1's session: it uses the table `a4` loaded there.

```python
nodes = pl.read_parquet("data/canon/canon_nodes.parquet")
allg = (nodes.filter(pl.col("label")=="DRG").filter(pl.col("inchi_key").is_not_null())
             .group_by("inchi_key").len().filter(pl.col("len")>1))
a4keys, allkeys = set(a4["inchi_key"].unique().to_list()), set(allg["inchi_key"].to_list())
print("A4 keys NOT in all-DRG collision set:", len(a4keys - allkeys))  # expect ~30
```

The only other command lines in the chat are the session lines and the run lines, given in §10.2
of Part 3.
