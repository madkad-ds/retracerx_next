# ReTraceRx — Index to the conversation records — Part 3 of 7: errata and failures — file 3A: what went wrong, and what the documents get wrong

**What this part is.** Three things about the `retracerx` project in one place: every numbered
correction ("erratum") the project recorded, every run that failed, and — the part a new reader
needs most — the statements in the project's own documents that the records found to be wrong,
stale or unsupported. Part 1 (`RETRACERX_CHATDOC_INDEX_1_START_HERE.md`) explains the project, the
records and the words used here.

**Part 3 is in two files.** Section numbers run through both.

| file | sections |
|---|---|
| `RETRACERX_CHATDOC_INDEX_3A_ERRATA_FAILURES_OVERVIEW.md` (this file) | §1 how to read this part · §2 the patterns behind the failures · §3 statements in the project's own documents that the records found wrong · §4 errata: which are open, and which were closed without the document saying so |
| `RETRACERX_CHATDOC_INDEX_3B_ERRATA_REGISTERS_FAILED_RUNS.md` | §5 the errata registers of the four status documents · §6 failed runs, record by record |

---

## 1. How to read this part

**Three words.**

- An **erratum** is a numbered correction of something a guide, an outside document or an earlier
  step said. The four status documents hold 59 of them: E1 to E30 (Phase A), E-B1 to E-B10,
  E-C1 to E-C9, ED1 to ED10-cand (Phase D). They are reprinted in §5.
- A **failure** is a run that stopped or produced something visibly wrong. The records list 76 of
  them across the fifteen chats (§6; that section has 81 rows because three rows of A6 are not
  failures and two of A8x repeat A8's).
- A **statement found wrong** is something else again: a sentence that stands in a status
  document, a guide or the report today, and that a record shows to be false, out of date, or
  without any output behind it. The project's own registers do not contain these. §3 collects
  them.

**Who found what.** Errata and failures were found in the chats, by a run that stopped or a
figure that looked wrong. The statements of §3 were found afterwards, while the records were
written, by comparing each chat with the project's documents (§12.3 of every record) and by
re-reading pasted output (§8.5). They are the documenter's findings and carry the tag **[I]** in
the records.

**What this part does not claim.** It does not say that any reported result is wrong because of
these points. Where a point bears on a figure, the row says so.

**Pointers** are to the records: "A6 §8.5 #1" is observation 1 in §8.5 of the A6 record;
"D §12.3 R4" is row R4 of the comparison table of the Phase D record.

---

## 2. The patterns behind the failures

The 76 failures are not 76 different things. The chats themselves named the first three patterns;
the others show when the lists of §6 are read side by side **[I]**.

| # | pattern | what it looks like | examples (labels as in §6) | what the project did about it |
|---|---|---|---|---|
| 1 | **A number or a name copied from a document and used as if it had been measured.** The project's own name for it: "prose treated as measurement" | A script expects 12 undirected labels because a sentence said so; the data has 13. A script expects 719 because a file says so; the join gives 717 | A2-5, A3-1, A4-3, A4-4, A5-3, A6-1, A7-1; in Phase D ED3 | Expected values are read from the files earlier steps wrote ("manifests"), not typed. The status document counts the pattern up to "an *eighth* time". It still recurs: typed constants remain in A7 and A8 (A7 §8.5 #4; A8 §8.5 #3) |
| 2 | **A path, a key or a column assumed and not read.** | A script looks for a file one folder too high, or for a key that the file does not have | A2-1, A3-2, A3-6, A5-1, A5-2; Phase B F6; Phase D F1, F2, F7; Phase E F1, F3 | Helper functions that stop and print what is really there (`pick()`, `dig()`). They turned most of these into failures of a few seconds |
| 3 | **A check that reports success without having checked.** In the chat's words: "a guard that reports partial coverage as success" | A line prints "OK" for 19 of 49 groups. A test compares a spelling that cannot occur. A fallback returns nothing and no error | A6-2; Phase B F5; Phase D F2 — and, found only by the documenter: A8's leakage check (A8 §8.5 #1), A7's attribution check (A7 §8.5 #2), Phase C's sampled check against the database (C §11 #17) | A rule was written into the Phase A status document: "A gate must fail on an incomplete denominator, not just on a mismatch within the sample it happened to cover". The checks found later were not changed |
| 4 | **The file on the box is not the file that was delivered.** | An old version is still in place; a hand edit is lost when a file is delivered again; an edit is made on the box and never reaches a delivered file | A1 F2; the repeat of A2-1; Phase C F5, F9, F10 | Nothing systematic. The hand edits of Phase C remain only on the box (Part 5 §2.4) |
| 5 | **A moving version of a library or a program.** | A keyword that the installed version lacks; a flag a newer program dropped; a model the fixed library does not know | A0 P3; A4-5; Phase C F1, F2, F3, F4, F9, F10; Phase D F3, F4, F6; Phase E F6 | Version lists ("lock files") per phase; the model server's image fixed by fingerprint |
| 6 | **Who owns a folder; how a container is replaced.** | The database's container takes ownership of folders the scripts must write to; a stopped container still holds its name; an add-on is lost when the container is re-created | A0 P4; A3-3 and the unnumbered row after A3-5; A8-2; Phase B F1, F2, F3; the unnumbered row of A7 (turn 24) | `chown` before every write; a plugins folder on the host. The set-up was still done by hand three times (Part 4 §3) |
| 7 | **A result replaced or lost.** | One system's result table is overwritten by the next run; a model is trained for three hours and the save step fails | Phase C F11; Phase D F5, F10 | All splits in one run; the model recovered from a checkpoint by hand. The harness was not changed |
| 8 | **A sample taken for the whole.** In the chat's words: "treating a fact measured on one slice as a fact about the dataset" | A data type guessed from the first 2,000 rows; a count of sample rows read as a count of drugs | A2-2, A2-3, A2-4, A2-7 | Shapes measured over every row; row counts asserted after a join |

**How the failures were distributed.** A0: 4. A1: 3. A2: 10. A3: 7. A4: 5. A5: 3. A6: none. A7: 4.
A8: 2. Phase B: 10. Phase C: 11. Phase D: 10. Phase E: 7. The two documents-only chats had none.

**What the failure logs of the status documents leave out.** Phase A's log starts at step A2: it
lacks the failures of A0 and A1 and four later ones, and it has three rows for A6 that were not
failures. Phase B's log has five entries for ten failures; Phase C's six for eleven; Phase D's
seven for ten. Phase E has no log. The records' §8.1 is the complete list.

---

## 3. Statements in the project's own documents that the records found wrong

Sorted by document. "Bears on" says whether a reported figure or a re-run is affected. Each of
these stands in the document as of 2026-11-19 unless the row says otherwise; the report and the
README are known only as the Phase E chat left them.

### 3.1 The Phase A status document (`RETRACERX_PHASE_A_STATUS_COMPLETED.md`)

| # | the statement | what the records show | bears on | where |
|---|---|---|---|---|
| 1 | The changelog dates "A7 + A3 Step 5" to 2026-07-27 | The graph was reloaded on 2026-07-26: the database's own marker says 05:24 UTC that day, and the A7 chat was last updated at 07:52 UTC. The row for A8, which came after, is dated 2026-07-26 | Dates only | A7 §8.5 #17; A7 §12.3 R15; B §12.3 R6; Part 7, AM5 |
| 2 | Erratum E4: "`description` is NULL on all 190,531 nodes" | No output shows it. Two pastes show a description inside the property text of disease nodes | A decision (D15) that the database loads no description; the display in the demo | A2 §8.5 #2; Part 5, thread T29 |
| 3 | Erratum E23 "RESOLVED": the 2 missing diseases were counted through a second field, `concept_ids` | A ruling written before any run. No script reads that field; the two codes were never identified; the keys file still says 719 | Nothing reported; the reach is 717 in every later step | A6 §8.5 #1; Part 5, thread T4 |
| 4 | E18's 69 groups, E24's 75; D18's 34 groups, E25's 49 and 19 | Three unreconciled counts of one thing each. The explanation offered fits, and was "Not verified against the file" | Nothing reported | A4 §12.3 R1; A6 §8.5 #2, #3, #4; Part 5, thread T32 |
| 5 | "Temporal split is viable" — superseded by "A1 recon: `DRG-DIS/INDICATION` identical across 1.0/2.0" | The comparison was given as a command in chat A1; no output of it exists. The stamp "[A2 confirmed]" that the known-issues file of the repository puts on it overstates: A2 read release 2.0 only | The decision to have no split by date (D32) | A1 §12.3 R8; A2 §8.5 #7; Part 5, thread T28 |
| 6 | Decision D31: the merge of duplicate disease nodes is "Verified" | The check named cannot fail | — | A7 §8.5 #2 |
| 7 | The A8 verify run "independently verified" the triples | One of its five checks compared a spelling that cannot occur; the expected values were typed in | The leakage test of the training file rests on Phase D's own check instead | A8 §8.5 #1, #3, #4; D §12.3 R9 |
| 8 | Failure A8-3: the excerpt "was read as runnable"; "A8 how-to §4a corrected" | The user asked before running anything. The A8 guide was never corrected | — | A8 §8.5 #10, #11 |
| 9 | "A7 never touched Neo4j at all" | The A7 chat reloaded the database (turns 12 to 15) and ran a path query against it (turns 24 to 27) | — | A8 §8.5 #13; A7 §6.6, §6.8 |
| 10 | Erratum E30 cites decision D15 for the marker node | D15 is about something else; the marker is a design choice of the A3 chat | — | A8 §8.5 #14; A8 §12.3 R12 |
| 11 | "WCC ran in seconds"; edgeless understates unreachable by "~57%"; what the 2,468 drugs with edges and no path are | No run was timed. The 57% fits one of the two pairs of figures it is given for (135 against 86; 23 against 13 is 77%). What the 2,468 hang on is a guess; no output shows their edges | — | A8 §8.5 #18, #20, #21; A8x §8.5 #9 |
| 12 | The figures 23, 16 and 20 "unreachable" for the three splits, read as held-out pairs | They count drugs. The pairs are 28, 32 and 22 | The coverage ceiling quoted in later documents | A8 §8.5 #19; D §12.3 R10 |
| 13 | Its failure log gives A6 three entries | Nothing failed in the A6 chat | — | A6 §8.1 |
| 14 | "Superseded beliefs" lists the 719 twice, with two different explanations | — | — | A6 §12.3 R20 |
| 15 | Its section on next steps: "Immediate next: **A8**"; no run order for A8; two files of the repository listed as "not yet written" after the chats had written them | These parts of the document were not brought up to the end of Phase A | Re-running A8 (Part 4 supplies the order) | A8 §9 #6; A8x §8.5 #6; A3 §9 |
| 16 | The Broad compound count 7,236 (corrected to 7,540 at A4, erratum E21) | Corrected in the document; still 7,236 in how-to v2 | — | A4 §8.1; A4 §9 #7 |

### 3.2 The Phase B status document (`RETRACERX_PHASE_B_STATUS_COMPLETED.md`)

| # | the statement | what the records show | bears on | where |
|---|---|---|---|---|
| 1 | Erratum E-B5: the add-on APOC 5.26.2 failed through a clash "with the GDS baked into `neo4j:5-community`"; "NOT a version-match-to-server issue" | GDS is not part of that image: it was added at A8 through a start-up setting. What cured the failure was the APOC file of the server's own version, 5.26.28. The chat gave three different explanations | **Re-running**: take the APOC file whose version equals the server's (Part 4 §3) | B §8.5 #9; B §8.2 |
| 2 | Erratum E-B6: A0 "mounted only data/import/logs" | By the A0 record the container was given two folders, data and import; a logs folder is not among them **[I]** | — | A0 §7 (A0-7); B §12.3 R7 |
| 3 | Erratum E-B4 "RESOLVED" | The script was not changed. The missing counts were written into a file by a one-off command; running the script again removes them | **Re-running** (Part 4 §5, Phase B) | B §8.5 #24; B §9 #11 |
| 4 | Erratum E-B9: three hops fail on dense diseases, and "dense diseases are the majority" | The count behind it: 3,027 of 36,345 disease nodes have more than 500 gene links — 8.3%, taken over all disease nodes and not over the test diseases or the 30 that failed. A likelier cause — the search wandering back through other diseases for the sparse ones — was never tested | The case made against three-hop retrieval | B §8.5 #17, #18 |
| 5 | The zero for graph-independent positives is "largely structural" | Not measured. 84 of the 97 such pairs have a drug that is not on the candidate list at all | How the zero is read | B §8.5 #2, #29 |
| 6 | No section on how to run Phase B | The commands exist only in the chat and in the record's §10.2 | **Re-running** | B §8.5 #32 |
| 7 | The contract's phrase "(underscore form)" for node identifiers | True of disease identifiers; 28 candidate drugs have a colon in theirs | A decision of Phase C (D-C10) | C §8.5 O40 |

### 3.3 The Phase C status document (`RETRACERX_PHASE_C_STATUS_COMPLETED.md`)

| # | the statement | what the records show | bears on | where |
|---|---|---|---|---|
| 1 | The scripts are under `phaseC/scripts/` | On the box every phase's scripts lie flat in `scripts/` | **Re-running** | C §8.5 O7; E §8.5 O1; E §12.3 R2 |
| 2 | Decision D-C10: recovery is matched on InChIKey | No delivered code does this any longer | — | C §8.5 O110; C §11 #16 |
| 3 | The baseline without the graph has a hallucination rate of 1.0; the "gap" is 0.74 to 0.77 | The 1.0 is a constant written by the script, and the gap is 1.0 minus the agent's own rate. Nothing is measured on the baseline | How the gap is read | C §8.5 O29, O88, O97, O102 |
| 4 | No citation failed in 7,304 picks | Guaranteed by the construction: the model can only write identifiers it was given, and the checker recomputes them from the same stored data. "it tests the plumbing" | How the zero is read | C §8.5 O96 |
| 5 | All systems are "at chance" on Stratum A | True of the disease-cold split. On the random split the agent and the embedding model score 0.0285 and 0.0282 (mean reciprocal rank), several times the random order's 0.0025 to 0.0046 | The summary sentence of the result | C §8.5 O86, O98 |
| 6 | The figures form one series | The chat holds two: from the model run inside the Python process and from the served model. The two give different outputs. Reported figures are from the served model | Any comparison with early figures of the chat | C §8.5 O70, O81, O109 |
| 7 | (not stated) the hand edits | Three edits of the request to the model server, and the edits of the server's start script, are in no delivered file | **Re-running**: a fresh checkout fails at the first served generation (C §11 #15) | C §8.5 O37, O71, O73 |
| 8 | Replies speak of a 24 GB graphics card | The card is an NVIDIA L40S with 48 GB | Sizing advice only | Part 5, thread T25 |
| 9 | The document is the state at turn 203 | The chat went on to turn 220; the closing of two Phase D errata is not in it | — | C §8.5 O119; C §12.3 R1 |

### 3.4 The Phase D status document (`RETRACERX_PHASE_D_STATUS_COMPLETED.md`)

| # | the statement | what the records show | bears on | where |
|---|---|---|---|---|
| 1 | "Every AUROC 95% CI includes 0.5" | On the random split the interval for all held-out pairs lies entirely below 0.5: the embedding model scores failed pairs above true ones there | **A reported conclusion**; repeated in the report | D §8.5 O59, O70; C §12.3 R7; E §8.5 O49; Part 5, thread T27 |
| 2 | AUPRC is "at or below" the share of positives on every split | True of one split of three | A reported conclusion | D §8.5 O60; E §8.5 O50 |
| 3 | "Stratum A (~217 graph-independent)" | 217 is a count over all positives, before the merge of duplicate disease nodes and before any split. Stratum A has 38, 31 and 24 pairs | How the size of the main test is understood | D §8.5 O35, O42; D §12.3 R8; E §12.3 R7; Part 7, AM4 |
| 4 | A held-out pair is unreachable "exactly when its true drug isn't in" the reachable candidate list | 229, 249 and 335 pairs have a true drug that is simply not a candidate — a different thing from unreachable | The two ceilings must be kept apart | D §8.5 O11 |
| 5 | The held-out pairs with a node the model never saw are "a strict subset of" the unreachable ones | Said three times in the first status file, when nothing had measured it. Support by count came only at turn 100 of the chat | — | D §8.5 O14, O58 |
| 6 | Two early quality figures are labelled "val carve" | They were measured on the test set | — | D §8.5 O36, O47 |
| 7 | Step D0 is complete; the four checks "GD1" passed | No D0 step is in the chat and no script holds the checks | — | D §8.5 O12, O13 |
| 8 | ED3 is open: an erratum is to be filed against the Phase A document | The Phase A document already gives the figures by split and by unit; there is nothing to correct there | — | D §12.3 R4 |
| 9 | ED9 "RESOLVED in harness; D3 re-run DEFERRED"; ED10-cand "OPEN — deferred verify" | Both were run and declared closed in the Phase D chat (turns 124 to 135). For ED9 the re-run repeated the conditions it was meant to vary, so it shows repeatability only; an earlier run of the harness is the better evidence | The document's list of open debts | D §8.5 O52, O75; D §12.3 R2; Part 5 §2.3 |
| 10 | A cross-reference to "D-D9" for the harness | D-D9 is about early stopping; the harness decisions are D-D16 and D-D17. The slip came with the Phase C addendum | — | C §8.5 O114; D §12.3 R13 |
| 11 | Its section on how to re-run stops at step D1 | D2 to D8 are only in the record's §10.2 | **Re-running** | D §12.3 R3 |
| 12 | The header: `plus_true` Stratum A "adopted as the capability metric" | No message of the user adopts it (Part 2 §11, note 12) | Which figure is "the" result | D §12.3 R16 |
| 13 | The table of final statistics (D7) | It joins two runs; its intervals move from run to run; the chance floor is one unrepeatable shuffle | The last digits of every interval | D §8.5 O49, O65, O66, O67 |

### 3.5 The two guides for Phase A

| # | the statement | what the records show | bears on | where |
|---|---|---|---|---|
| 1 | How-to v2, step A1: run the download script without options | That form stops with an error on the 27 files whose published fingerprint is wrong, and leaves a shortened list of files. What ran: `--all --allow-checksum-dispute` | **Re-running** (Part 4 §5, A1) | A1 §10.2; A1 §8.5 |
| 2 | How-to v2, steps A4 to A8 | Written before those steps ran and never updated: "7,236 compounds", 719, 69, a "DECISION REQUIRED" that was since decided, an A8 snippet that writes the bare relation name (erratum E28: about 33 merged relations instead of 50) | **Re-running**: do not follow v2 from A4 on | A4 §9 #7; A5 §9 #7; A6 §9 #10; A7 §9 #9; A8 §9 #1; A8x §11 #9 |
| 3 | The first guide (`…HowTo(1).md`): "982 drugs have no edges at all" | They have edges (erratum E16) | The reason given for a decision (D3); the decision stands | A3 §8.2; Part 2 §2, item 2 |
| 4 | The first guide: 18 further statements that later documents changed | Listed row by row | — | A1x §12.3 R1 to R18 |
| 5 | Two descriptions of the download script's behaviour that entered the first guide in the A1x chat | Not in the corrections they were merged from, and not verified against the script | — | A1x §8.4; A1 §12.3 R9, R10 |
| 6 | The guides written inside the chats for steps A5, A6, A7, A8 (not in the project) | Each describes the plan at the start of its chat, not what ran | **Re-running** | A5 §8.5 #10; A6 §8.5 #17; A7 §8.5 #19; A8 §8.5 #10 |

### 3.6 The report and the README (as the Phase E chat left them)

Neither file is in the project. The user edited the report alone from turn 80 of the Phase E chat,
so some of these points may since have been dealt with.

| # | the statement | what the records show | where |
|---|---|---|---|
| 1 | Every interval of the embedding model's AUROC includes 0.5 | False on the figures pasted in the same chat (§3.4, row 1) | E §8.5 O49; E §12.3 R6 |
| 2 | AUPRC is at or below the share of positives | Two of three values are above it | E §8.5 O50 |
| 3 | Every citation of the agent is verified | True by construction (§3.3, row 4) | E §8.5 O48 |
| 4 | The meaning given to 94.5%, to about 217, to about 49% and to 70,380 | Each figure is given a meaning other than the one it has in the Phase A records. In particular about 217 is called Stratum A | E §8.5 O52; E §12.3 R7 |
| 5 | Retrieval finds 20 to 25% of true drugs | Of the true drugs that are reachable candidates, which are 60 to 66% of all | E §8.5 O53; B §6.9 |
| 6 | The origin of the 319 and 323 negatives is open | Checked and passed in the Phase D chat | E §8.5 O57; E §12.3 R12 |
| 7 | README: the graph is "derived from PrimeKG" | That name is in no project document; the replies themselves doubt it | E §12.3 R14 |
| 8 | Both diagrams: the agent calls the embedding model as a tool | The agent takes the score from the retrieval result; it calls no scoring tool | E §8.5 O61; C §12.3 R8 |
| 9 | README: start the two services with `e1_up.sh` | That script failed on its only run | E §8.1 F4; E §8.5 O4 |
| 10 | Thirteen recovery values in the report's table | No paste in the transcript holds them; the value given for the random order, 0.0040, is a fourth value for a figure that already had three | E §8.5 O56; E §12.3 R8 |

---

## 4. Errata: which are open, and which were closed without the document saying so

The "status" column of the registers in §5 was written when each erratum was entered and, in
most cases, never touched again. This section says what each label is worth.

### 4.1 Phase A: 28 of 30 marked OPEN

"OPEN" in this register does not mean that the finding was ignored. For most entries the remedy
is in the scripts or in a decision; the label was simply never changed **[I]**.

| errata | marked | what the records show |
|---|---|---|
| E1, E2, E3, E5 to E13, E15 | OPEN | Facts about the data found at A2. The scripts were written to them: the checks read 13 undirected labels (A2-5); the whole drug–disease label is removed (D29); negatives are three kinds of failed trial (D21); rows are folded into pairs; the join keys follow E9, E10 and E15 (D10) |
| E4 | OPEN | The one A2 erratum that is itself doubtful (§3.1, row 2) |
| E14 | RESOLVED by E18 | Then reopened in substance by E24: the 69 of E18 is not the whole population |
| E16 to E20 | OPEN | Facts found at A3, built into later steps: the list of nodes outside the main body (E16), the filter that does not lose nodes without a prefix (E19), no index on relationships (E20). E17 — an island of adverse-reaction edges that nothing can reach — is a standing limit |
| E21, E22 | OPEN | The status document's own figures corrected at A4 |
| E23 | RESOLVED (A6, D27) | Closed by a ruling; the cause was never shown (§3.1, row 3) |
| E24, E25 | OPEN | **Open in fact.** Never taken up after A6 (Part 5, thread T32) |
| E26 | OPEN | Dealt with: the holdout is cut from the 3,943 pairs left after the merge (D34) |
| E27 | OPEN | Overtaken: the 4,333 drugs without any edge are part of the 6,801 that A8 found unreachable; the candidate list was cut to 1,565 (D35) |
| E28 | OPEN | **Open in fact**: how-to v2's A8 snippet was never patched (§3.5, row 2) |
| E29, E30 | OPEN | Facts later phases work with: 1,565 candidates; one marker node more in the database than in the tables |

### 4.2 Phase B: one OPEN

| errata | marked | what the records show |
|---|---|---|
| E-B8 | OPEN | **Open in fact**: the silent fallback is still in the retrieval script (Part 5, thread T21) |
| E-B9 | RESOLVED→`[U]` | Not resolved: three-hop retrieval was put off. The reason given is doubtful (§3.2, row 4) |
| E-B4, E-B5 | RESOLVED | See §3.2, rows 1 and 3 |
| the other six | RESOLVED | Nothing to add |

### 4.3 Phase C: all RESOLVED

| errata | marked | what the records show |
|---|---|---|
| E-C5 | RESOLVED | The remedy was applied by hand on the box and is in no delivered file (§3.3, row 7) |
| E-C6 | RESOLVED | The remedy it names (matching on InChIKey) is not in the final code (§3.3, row 2) |
| E-C9 | RESOLVED→S1 | Worked around by serving the model; the slow path itself was left |
| the other six | RESOLVED | Nothing to add. Two failures of the chat have no entry at all (C §8.1 F5, F7) |

### 4.4 Phase D: three not RESOLVED

| errata | marked | what the records show |
|---|---|---|
| ED3 | OPEN (Phase A erratum queued) | Nothing left to do: the Phase A document is already right (§3.4, row 8) |
| ED9 | RESOLVED in harness; D3 re-run DEFERRED | The re-run was done (turn 124 of the Phase D chat) and the erratum declared closed there and at turn 217 of the Phase C chat. Not entered in the document. What the re-run can and cannot show: §3.4, row 9 |
| ED10-cand | OPEN — deferred verify | A check script ran and passed (turn 134 of the Phase D chat); declared closed. Not entered in the document |
| the other seven | RESOLVED | Nothing to add |

### 4.5 Phase E

No register. The corrections the chat made to its own statements are in the Phase E record, §8.3;
the points it left standing in the report are in §3.6 above.
