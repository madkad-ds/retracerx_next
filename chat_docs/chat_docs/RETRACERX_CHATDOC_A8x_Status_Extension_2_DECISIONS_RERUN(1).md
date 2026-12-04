# ReTraceRx — Conversation record: A8x (the status document extended with A8's results; document maintenance, after A8) — Part 2 of 3: decisions, problems, re-run notes, enhancement hooks, gaps

Continues `RETRACERX_CHATDOC_A8x_Status_Extension_1_RECORD.md` (§0–§6). The rules this record
follows, the evidence tags and the jargon are set out at the top and in §0 of Part 1. In brief:
**[V]** = visible in the chat transcript · **[I]** = the documenter's own inference or observation ·
**[U]** = not recoverable from the transcript. *App.* references point into
`RETRACERX_CHATDOC_A8x_Status_Extension_3_EVIDENCE.md` (Part 3).

This part is the chat as it stood. Information from later project documents appears only where it
is headed or labelled "later status", and in §12.3.

**Amended at the index (2026-11-19).** One statement of the documenter's, in the row §12.3 R10,
was corrected; the earlier wording stands beside it in parentheses. See entry AM1 of the register
of amendments in the project index (`RETRACERX_CHATDOC_INDEX_…`). Nothing else in this part was
changed.

Two words used throughout: *Part II* is the block of 237 lines the chat appended to the status
document, and *carried* marks content that Part II takes over from the A8 document — it was not
produced, measured or decided in this chat.

---

## 7. Decisions

### 7.1 Decisions of this chat

IDs are this record's. "Later status" is taken from the project docs, not from this chat.

| ID | decision | rationale | alternatives | decided by | later status |
|---|---|---|---|---|---|
| X-1 | **Extend only.** The A7 document is kept as it is; the A8 content is appended. | The user's instruction: "do not modify in place, only extend". | Editing in place, which the A8 document's own instructions assume. | User, turn 0. | The project's end-of-A8 status document is an in-place merge (§12.3 R1). |
| X-2 | **The A8 document's instructions serve as an outline, not as steps.** Part II keeps their order by section (§1, §3, §4, §5, §7, §8, §10, §6/§C) "so a reader can see exactly which section each addition belongs to". | The user's "as guidelines"; the instructions themselves could not be followed without editing in place. | Carrying out each replace instruction. | Assistant, on the user's wording. | — |
| X-3 | **Supersession is declared inside the appended part.** "Where a §1/DoD row here supersedes one above, **this appended part wins** (it is later)." The superseded rows are named in Part II; the rows themselves get no mark. | "This keeps the document's "never delete a superseded belief" convention intact while remaining purely additive." | Marking the old rows `SUPERSEDED`, which would be an edit in place. | Assistant. | Moot in the project doc, where the rows were rewritten. |
| X-4 | **Copy first, then append, then prove the copy.** The body is produced by `cp`; the first 781 lines of the result are compared with the upload. | "to guarantee the base is untouched". | Rewriting the whole document in one pass. | Assistant. | — |
| X-5 | **One block, one append.** All of Part II is written by a single command; an empty line is added first to "ensure a clean newline boundary". | — | — | Assistant. | — |
| X-6 | **Output name** `RETRACERX_PHASE_A_STATUS_updated_to_A8_full.md`. | Not discussed. | — | Assistant (implicit). | The project doc is named `RETRACERX_PHASE_A_STATUS_COMPLETED.md`. |

### 7.2 Decisions Part II carries

Not made in this chat. Who made them, and on what evidence, belongs to the record of the A8 chat.
Text in App. A3.

| ID | decision | rationale as carried | alternative rejected | later status |
|---|---|---|---|---|
| D-A8-1 | The KGE relation is the composite `label__relation`, not the bare relation. | The same reasoning as the composite relationship type in Neo4j (D13); the bare name merges `INTERACTS_WITH` across `PWY-GEN` and `GEN-GEN`. GATE B counts 50 relations. | The bare relation ("would be ~33"). | Same row in the project doc. How-to v2's A8 snippet still selects the bare relation (§12.3 R9). |
| D-A8-2 | Undirected edges are written once; symmetry is handled in training with `create_inverse_triples=True`. | Writing both orientations to the file would double-count the undirected labels only. | Both orientations on disk. | Same row. The Phase D status doc records "inverse triples in-factory (D-D5)". |
| D-A8-3 | Self-loops are dropped from the triples and kept in the graph. | A triple from a node to itself is "an uninformative free hit" for the ranking scores. 5,761 dropped. | Keeping them. | Same row. |
| D35 (resolved) | Unreachable drugs are dropped from the whitelist for evaluation; unreachable holdout positives are kept and reported as a coverage ceiling. | 135 of 1,700 whitelist drugs are guaranteed non-answers; the 23 / 16 / 20 unreachable holdout drugs are "*unavoidable misses*, a data property, not model failures". | Leaving the 135 in; removing the unreachable holdout positives. | Same wording in the project doc. The Phase B and Phase D status docs work with the whitelist of 1,565. |

### 7.3 Open items closed and hand-offs created by Part II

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

---

## 8. Problems and observations

### 8.1 Failures

*None in this chat.* Nothing was run on the box, and no failed tool call is visible.

Part II carries two failure-log rows of the A8 run (not reprinted; later status: the project doc
has them at lines 716–717):

| ID | what, as carried | fix, as carried |
|---|---|---|
| A8-2 | When the database container was recreated for GDS, `docker run` followed `docker stop` without a `docker rm`, and the old container still owned the name. | `docker rm retracerx-neo4j` between the two; the database files sit in a mounted folder and are re-attached. "A8 how-to §4a corrected." |
| A8-3 | `a8_reachability.py` appeared in the A8 how-to as an excerpt, with its imports, the WCC query, the per-split loop and the writing of the Parquet file left out, "and was read as runnable". It was "caught on review". | The complete script was written. |

The paragraph after the rows calls both "the recurring documentation-vs-artifact gap, not data
errors" and says that A8-1, the failed path search of the A7 chat, was avoided in this run.

### 8.2 Points the chat itself flagged

| point | what the reply said |
|---|---|
| The instructions do not fit the request | "The A8 document's own instructions assume in-place editing"; so the old rows are kept and the superseded ones are named inside the appended part (App. E2). |
| The count reconciliation is not the reply's own | The note that 21,733,867 is the join-proof count and 21,728,106 the deliverable is "carried faithfully from the A8 source, not introduced by me". |

### 8.3 Statements the chat itself corrected

*None.* (On "782-line" against "lines 1–781", see §8.5 #2.)

### 8.4 Small operational notes

| call | what happened |
|---|---|
| c1–c7 | The first view of each upload was cut in the middle, and so were two of the follow-up views; the reply read the gaps with further views before starting. |
| after c7 | The reply writes "Let me confirm my understanding of the task before building the output." It does not wait for an answer: the copy follows in the same reply. |
| c9 | The whole of Part II sits in one shell command, so the text is in the transcript in full. |

### 8.5 The documenter's observations **[I]**

Things noticed while documenting; none is stated in the chat. Nothing was run to obtain them except
line counts and text comparisons on the transcript and the project docs.

| # | observation | basis |
|---|---|---|
| 1 | **The chat comes after the A8 run, not between A7 and A8.** Part II holds A8's results and was written from a finished A8 status update. The documentation task's list placed this chat before the A8 chat; by content it follows the A8 work. Hence the label A8x. | Part II; §1 |
| 2 | **The line counts fit 781, not 782.** The reply first calls the A7 document a "782-line" record, then compares and reports "lines 1–781". The appended text has 237 lines and one line end is added before it: 781 + 1 + 237 = 1,019, the reply's total. Had the upload held a 782nd line without a line end, the comparison of the first 781 lines would have reported a difference. So by the reply's own results the upload has 781 lines, and the output has two empty lines (782, 783) before the first divider. | Calls c8–c11; App. D |
| 3 | **Only the body was verified.** The comparison at c11 shows that lines 1–781 are the upload. Nothing compares Part II with the A8 document: that every instruction was carried, and carried correctly, rests on the reply's statement. The check at c10 counts the lines holding one figure and lists lines holding nine labels — presence, not correctness. Its output is not visible either. | Calls c10, c11 |
| 4 | **Where it can be checked, the transfer is word for word** (a comparison with a later document). Of the 163 content lines of Part II, 110 stand unchanged in the project's end-of-A8 status document. The other 53 are the opening block (24), the eight block headings, and 21 lines that carry the extend-only wording — pointers such as "above", the superseding sentences and two notes. This supports "carried faithfully" on the assumption that the project doc and the A8 document share their wording; the A8 document itself is not available. | Line-by-line comparison by script; §12.3 R1 |
| 5 | **The body goes on saying the opposite.** By design nothing above Part II is touched: the header still gives the end of A7 as the last update and A8 as next, the board shows A8 as `⬜ NEXT`, D35 is "pending measure", the five A8 items are open, and §9 expects 21,733,867 triples. Part II says these are superseded, but no row carries a mark, while the document's own rule is to mark the row itself. A reader who stops before line 784 gets the state before A8. The reply names the trade-off. | App. A1, A2; App. E2 |
| 6 | **No block for §9: Part II gives no run order for A8.** The A5 and A7 chats each added a "run order (for reproduction)" for their step to the status document. Part II adds none for A8, and C-1 only says how the old references in §7 and §9 "should read". The commands and their order for A8 are not in this chat. | §5.2; App. A6; A5 record, §5.2; A7 record, §5.2 |
| 7 | **One pointer has no visible target.** The Scripts paragraph says it supersedes a note "above", in §5, that `a8_reachability.py` shipped as an excerpt. By the A7 record the A7 chat wrote a shell script, `a8_reachability_check.sh`, and no `a8_reachability.py`; and — later status — the §5 of the project doc holds no such note apart from this sentence. A8-3 and C-4 place the excerpt in the A8 how-to, not in the status document. | App. A4; A7 record, §9 #6; §12.3 R6 |
| 8 | **The closing of D35 changes the decision, not only its count.** The A7 row said unreachable holdout positives are "not counted against the model". The row appended here says to keep them and report them as a coverage ceiling, and gives a reason against removing them. Part II presents the row as the closure of the old one and does not mention the change. | App. A3; A7 record, its appendix A3 and §12.3 R5 |
| 9 | **"~57%" fits one of the two pairs, and one direction.** E29 says edgeless "understates unscoreable by ~57%". 135 is 57% above 86 (whitelist). For the disease-cold holdout, 23 is 77% above 13. Taken the other way, 86 is 36% below 135. | App. A6 |
| 10 | **"13 undirected labels" is a count of the full graph.** D-A8-2 reads "13 undirected labels (E1); `DRG-DIS` already gone", and the contract says "The 13 undirected labels + counts are in `a8_decisions.json`". How-to v2 counts `DRG-DIS` among the 13. How many undirected labels remain in the triples — 13, 12 or fewer — is not stated. | App. A3, A5; how-to v2, A8 section |
| 11 | **"~2×" is exactly 2×.** The projection's 43,467,734 relationships are 2 × 21,733,867, the number of filtered edges including the self-loops. | §6.2 |
| 12 | **The two out-of-order dates meet in this file.** The appended changelog row dates A8 2026-07-26. The body's row for "A7 + A3 Step 5" is dated 2026-07-27 (A7 record). The chat itself was last updated on 2026-07-27. Nothing in the chat remarks on dates. | §6.3; A7 record, §8.5 #17 |
| 13 | **The decision numbers leave the running series.** The body ends at D35; the three new decisions are D-A8-1 to D-A8-3, not D36 to D38. The corrections form a new series, C-1 to C-6, in a section "§C" that the status document did not have. | App. A3, A6 |
| 14 | **The origin of the opening block is not shown.** The three header lines and the table "Measured this stage" are not, later, in the project doc in that form. Whether the A8 document supplied them or the reply wrote them is not visible. | App. A1; §12.3 R1 |
| 15 | **The circularity figure is given without its label.** The contract repeats "~217 / 3,969 (5.5%)". Erratum E26, written at A7, asks that 3,969 be stated as a pre-collapse figure. | App. A5; A7 record, its appendix A4 |
| 16 | **The ceilings count drugs, not pairs.** 23 of 466, 16 of 318 and 20 of 480 are distinct drugs among the holdout positives. How many of the 784, 916 and 732 positive pairs fall on those drugs is not given. | §6.2 |

### 8.6 Errata and log numbering

Brought into the status document by Part II, all first written elsewhere: decisions **D-A8-1**,
**D-A8-2**, **D-A8-3**; **D35** as resolved; errata **E28**, **E29**, **E30**; failure-log entries
**A8-2**, **A8-3**; corrections **C-1** to **C-6**. This chat raised none of its own.

---

## 9. Open and deferred items at the end of the chat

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

---

## 10. Re-run recipe

*Not applicable as a pipeline step.* This chat changes no data, script or decision. A re-run of the
pipeline on a fresh machine skips it.

### 10.1 What a re-run can take from it

Checkpoints for step A8, as Part II carries them. The commands that produce them are **not** in
this chat (§8.5 #6).

| checkpoint | value |
|---|---|
| Filtered edges (GATE A) | 21,733,867 |
| Triples in `kge_triples.tsv` | 21,728,106, after dropping 5,761 self-loops |
| Distinct composite relations (GATE B) | 50 |
| `a8_verify.py` | G1–G5 pass |
| Unreachable drugs, graph-wide | 6,801, of which 4,333 edgeless and 2,468 with edges |
| Whitelist | 135 of 1,700 unreachable; 1,565 left |
| Unreachable holdout drugs | disease_cold 23 of 466; drug_cold 16 of 318; random 20 of 480 |
| GDS projection | 190,532 nodes / 43,467,734 relationships |

### 10.2 To reproduce the document itself

Give the two uploads and the instruction of §3.2. The reply's four commands are in App. D; the
appended text is spread over App. A and the project doc as mapped in §5.2.

### 10.3 Later-status notes

- **Use the project doc, not this file's layout.** `RETRACERX_PHASE_A_STATUS_COMPLETED.md` holds the
  same A8 content merged in place, and it is the document the Phase B and Phase D status documents
  name.
- **Neither document holds a run order for A8.** Look for it in the record of the A8 chat.
- **The whitelist for evaluation is the file of 1,565**, as the later phases use it.

### 10.4 Time and resources

Not shown **[U]**. No GPU, no network, no database.

---

## 11. Enhancement hooks

"(carried)" marks points that Part II takes from the A8 document; the rest are the documenter's
**[I]**.

| # | hook | why it matters |
|---|---|---|
| 1 | **Two ways of superseding now exist** — rewriting rows in place, and appending a part that "wins". A log that is only ever appended to, with the current view generated from it, would remove the choice. | The same update exists in two shapes (§12.3 R1), and an appended part leaves the body contradicting it (§8.5 #5). |
| 2 | **Check a merge against its source mechanically.** Here the base was proved unchanged; the appended content was not compared with the document it came from. | A dropped or altered row would not have been noticed (§8.5 #3). |
| 3 | **The status document has no run order for A8** (§8.5 #6). | It is the one step from A4 on without a reproduction block. |
| 4 | **One numbering across phases.** D-A8-n beside D1–D35; C-n restarting in each phase's document. | "C-3" is ambiguous without its phase (§12.3 R10). |
| 5 | **Date changelog rows from the run's own files**, not by judgment. | A7 is dated a day after A8 (§8.5 #12). |
| 6 | **Name the versions of the status document.** `(3)_updated_to_A7`, `_updated_to_A8`, `_updated_to_A8_full` and `_COMPLETED` are four names for stages of one document. | Which file is current cannot be read from the names. |
| 7 | **The coverage ceiling in pairs** (§8.5 #16). | Recall is counted over pairs; the ceiling is given in drugs. |
| 8 | **2,468 drugs have edges but no path to a disease** (carried). What they are connected to is not described. | They are over a third of the 6,801 unreachable drugs, and 49 of them sit in the whitelist. |
| 9 | **How-to v2's A8 snippet** still writes the bare relation (carried, E28). | Anyone following the how-to gets about 33 merged relations instead of 50. |
| 10 | **Always attach the scope to "edgeless"** (carried, C-6), and keep 982, 984, 4,333 and 135 apart (carried, C-3). | Four close integers with four meanings. |
| 11 | **Indirect provenance is empty on the two largest edge families** (carried, contract C3). | Any weighting by indirect sources would treat them as unsourced. |
| 12 | **How many undirected labels are in the triples** (§8.5 #10). | The Phase D configuration is meant to refer to that count. |
| 13 | **The deprecated return field of `gds.graph.drop`** (carried, C-5). | Cosmetic now; a break at a later GDS version. |

---

## 12. Gaps and reconciliation

### 12.1 Coverage ledger

| what | count | where in this record |
|---|---|---|
| Turns read | 2 of 2 (0–1) | §4, one row |
| User messages | 1 | §3.2, word for word |
| Tool calls in the reply | 12 | §4.1, one row each |
| Pasted outputs | 0 | no Appendix C |
| One-off commands | 4, run by the reply in the sandbox | App. D1–D4 |
| Scripts written | 0 | §5.1 |
| Documents | 1 | §5.2 — mapped; 237 appended lines, of which 149 are reprinted in App. A1–A6 |
| Decision content | 4 decision rows, 5 closed items, 1 contract, 3 errata, 6 corrections, the opening block and the superseding sentences | App. A1–A6 |
| Chat-only texts | 2 | App. E1, E2 |

### 12.2 Not recoverable from the transcript **[U]**

| item | effect |
|---|---|
| The A7 document as uploaded | Its content is known through the A7 record and, for the passages Part II points at, through Part II. |
| The A8 document as uploaded | Not known. Its wording can be inferred only where Part II and the project doc agree (§8.5 #4). |
| The output of all 12 tool calls | The line counts, the boundary lines, the figure count and the result of the comparison are known from the reply's sentences only. |
| The output file | Its last 237 lines are in the transcript; its first 781 are not. |
| What the user did with the file | The chat ends at turn 1. |
| When the work was done | Only the chat's last update is known. |

### 12.3 Reconciliation against the project documents and earlier records

Compared with `RETRACERX_PHASE_A_STATUS_COMPLETED.md` ("project doc", the status document at the
end of A8), `ReTraceRx_PhaseA_Data_Foundations_HowTo_v2.md` (how-to v2), the Phase B and Phase D
status documents, and the A5 and A7 conversation records. All of it is later status or comparison
**[I]**.

| # | topic | this chat | project documents and earlier records | note |
|---|---|---|---|---|
| R1 | The output and the project doc | A7 body plus Part II; 1,019 lines | 872 lines; no "Part II"; the header table gives the end of A8 as last update; the A8 rows are merged into each section; "§C" is placed after the changelog. Created in the project on 2026-07-27 at 04:52 UTC, 36 minutes after this chat's last update. | **Two different documents with the same A8 content.** 110 of Part II's 163 content lines are in the project doc word for word. Where they differ, the project doc has "STATUS §7/§9" for "§7/§9 above", "(§1, §4)" for "(§1, §4 above)", and no "(from §7 above)". Which chat produced the project doc is not shown here. |
| R2 | Which document was extended | The upload `…STATUS_3__updated_to_A7.md`; "782-line" | A7 record: delivered as `RETRACERX_PHASE_A_STATUS(3)_updated_to_A7.md`; 768 lines after its turn 21, then three edits at its turn 29 adding D35, a longer third A8 item and A8-1 | Consistent: Part II points at a D35 row marked "pending measure", at five A8 items and at A8-1, so the base is the version after turn 29. The three edits add about a dozen lines by the A7 record's reprint. |
| R3 | The five A8 open items | All five closed | A7 record, §7.3 C1–C5: the same five, in the same order | Consistent. The loose end "whitelist hygiene" is settled as DROP. |
| R4 | D35 | A second, complete row; the old row stays | A7 record: the old row has four cells in a five-column table. Project doc: one row, with the new wording | See §8.5 #8. The A7 record already noted that the wording changed. |
| R5 | Unreachable per split | 23 / 16 / 20, by WCC; edgeless only for disease-cold (13) | A7 record: the edgeless check was to be repeated for the drug-cold and random splits | Item 4 is closed by the unreachable counts. Edgeless counts for the other two splits are not given. |
| R6 | `a8_reachability` | `a8_reachability.py` listed; a note "above" said to be superseded | A7 record: `a8_reachability_check.sh` never completed a run. Project doc, §5: no `.sh`, no earlier note; the sentence reads "the STATUS §5 note" | See §8.5 #7. The shell script of the A7 chat is not mentioned in Part II. |
| R7 | Changelog dates | A8 row dated 2026-07-26 | Project doc: the same row, last in the table, below "A7 + A3 Step 5" dated 2026-07-27 | The order the A7 record found. This chat is one place where the A8 row was written into the document. |
| R8 | A3 Step 5 figures | 21,733,867 filtered edges; 50 types | A7 record: "190,531 / 21,733,867 / 87,689,669 properties, 50 types, gate 10/10" | Consistent. |
| R9 | How-to v2, A8 section | E28: the snippet writes the bare relation | Heading still "⬜ pending"; the snippet selects `from`, `relation`, `to`; "21,733,867 triples" | E28 fits the text. The how-to was not amended after A8. |
| R10 | The corrections' numbers | C-1 to C-6 | Phase D status doc cites "Phase A §C-3" and "§C-6 there". The Phase B status document has its own C-1 to C-6, the Phase C status document its own C-1 to C-8 (amended at the index, 2026-11-19, after the Phase C record, §8.6 there, and the §C sections of the two status documents; earlier wording: "The Phase B and Phase C status documents have their own C-1 to C-6") | Carried forward; ambiguous without the phase. |
| R11 | Splits and positives | 784 / 916 / 732 positives; 466 distinct drugs in disease-cold | A7 record: random 732, drug_cold 916, disease_cold 784; holdout edgeless 13 of 466 | Consistent. 318 and 480 are new here. |
| R12 | Circularity | "~217 / 3,969 (5.5%)" | A5 record: 3,752 of 3,969 are edges, 217 are not | Consistent. See §8.5 #15. |
| R13 | Undirected labels | "13 undirected labels (E1)" | Project doc, E1: 13, not 12. How-to v2: 13 of 27, "including `DRG-DIS`". Phase B status doc: "13 undirected labels stored single-orientation" | See §8.5 #10. |
| R14 | Place in the sequence | Uses finished A8 results | The documentation task's list placed this chat before the A8 chat | See §8.5 #1. |

### 12.4 How this record was checked

- Both turns were read through the conversation tool and noted as they were read. The appended
  text was transcribed from the call into the working notes; the markup escapes introduced by the
  tool were converted back and checked for.
- The transcription was compared line by line, by script, with the project's end-of-A8 status
  document: 110 of 163 content lines are identical, and every difference was looked at (§8.5 #4).
  That also serves as a check of the transcription.
- Part 3 was assembled from the notes by script, not retyped.
- Re-computed: the sums and ratios of §6.1 and §6.2; 135 / 86 = 1.57 and 23 / 13 = 1.77.
- Nothing of the project's was run. Later-status notes were taken from the project docs and the
  earlier records as read in this session, and appear only where they are labelled.
- Tables were checked mechanically for column counts; section and appendix references were checked
  against the headings of all three parts; quoted phrases were checked against the notes.
