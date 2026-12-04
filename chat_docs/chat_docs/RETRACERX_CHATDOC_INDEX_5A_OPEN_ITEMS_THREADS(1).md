# ReTraceRx — Index to the conversation records — Part 5 of 7: open items — file 5A: what matters, and the threads across records

**What this part is.** Everything the fifteen chats of the `retracerx` project left open, and —
because each record was frozen when it was written — the place where an open point of an earlier
record is paired with what a later record found. Part 1
(`RETRACERX_CHATDOC_INDEX_1_START_HERE.md`) explains the project, the records and the words used
here.

**Part 5 is in two files.** Section numbers run through both.

| file | sections |
|---|---|
| `RETRACERX_CHATDOC_INDEX_5A_OPEN_ITEMS_THREADS.md` (this file) | §1 how to read this part · §2 the open points that matter most · §3 threads T1 to T34: an open point and what later records say to it |
| `RETRACERX_CHATDOC_INDEX_5B_OPEN_ITEMS_BY_RECORD.md` | §4 every open item, record by record |

---

## 1. How to read this part

**Three kinds of "open".** The records use the word for different things, and this part keeps
them apart:

1. **Work not done.** Something the chat decided to leave for later, or never got to. Example:
   retrieval over three hops.
2. **A check not made.** A statement the project relies on that no pasted output supports.
   Example: that the diseases for which the agent gives no answer really had nothing retrieved.
3. **A document not brought into line.** Something was settled in a chat, and a guide, a status
   document or the report still says the old thing. Example: two Phase D errata closed in the
   chat and still open in the status document.

**Where the items come from.** File 5B, §4, holds §9 of every record, unchanged: 216 rows. §2
below is a reading of them, with the documenter's observations (§8.5 of each record) and the
comparisons of chat against documents (§12.3) added. Everything in §2 and §3 points to a record.

**State on 2026-11-19** means: as far as the fifteen records and the project's documents show.
The last chat was updated on 2026-08-20. Anything the owner did afterwards outside the chats —
in the repository, in the report — is not known here.

**Pointers.** "B §9 #3" is item 3 of §9 of the Phase B record; "C §8.5 O108" is observation 108
of the Phase C record; "D §12.3 R7" is row R7 of the comparison table of the Phase D record.
OB-, ED- and E-numbers are those of the status documents (Part 1 §8).

---

## 2. The open points that matter most

### 2.1 What limits the result

These decide whether a next round of work can show more than this one did. Part 6 lists the ideas
that go with them.

| open point | why it matters | state on 2026-11-19 | where |
|---|---|---|---|
| **Retrieval over three hops** (OB-1 of Phase B) | The path search stops at disease → gene → drug. A true drug with no such two-step link can never be proposed. Of the held-out pairs the graph never held, none was retrieved | Deferred to the next round by the user, to be done "using DWPC" (a way of counting paths by matrix products instead of walking them). Tried in the chat: it timed out for 30 of 134 test diseases, and two attempts to cure that failed. What three hops would add was never measured | B §9 #1; B §8.2; B §8.5 #17, #31; C §9 |
| **The size of the retrieved pool** (OB-C2 of Phase C) | The agent reasons about 10 of 20 retrieved drugs per disease. Every other candidate is appended in alphabetical order, which shapes each of the agent's recovery figures | Deferred by the user to "the improvement iters" | C §9; C §8.5 O52, O55, O77, O85, O90, O95 |
| **The ranking weights** (OB-2, OB-C3) | One set of weights, chosen on one disease, is used for all three splits | Open | B §9 #2; B §8.5 #23; C §9 |
| **The size of the main test set** (OB-C8) | Stratum A — the held-out pairs the graph never held and whose drug can be reached — has 38, 31 and 24 pairs. No difference between systems can be shown on so few | Not enlarged. The trial run that decided it answers the question for the disease-cold split only | C §9; C §8.5 O86, O98; A8 §9 #13; D §9 |
| **What the candidate list contains** (OB-8 of Phase B) | Metabolites and hormones are on the list and come out on top: glutamic acid first for type 2 diabetes | Noted for the write-up; a check that they are ranked down was "not done in the chat" | B §9 #8; C §9; E §12.3 R20 |
| **Half of repoDB's diseases have no node** | Together with the drugs that find no node (one in five), this shrinks the answer list from 8,390 positive pairs to 3,943 that can be scored | A measured boundary; no translation table between vocabularies was built, by decision (Part 2, D9) | A2 §6; A6 §9 |

### 2.2 Checks never made

Statements that documents of the project rely on, with no output behind them in any chat.

| statement | what is missing | where |
|---|---|---|
| The diseases for which the agent abstains because nothing was retrieved (3, 11 and 13 per split) are true empty retrievals | Phase B's retrieval script falls back silently to a wrong path template when its settings file is not found, and then returns nothing. Whether that happened for these diseases was never looked at: the counts match, the diseases were not compared (OB-3, E-B8, OB-C6) | B §9 #3, #5; C §9; thread T21 |
| The holdout's negatives are not also "used for" edges of the graph | Never compared | D §9; D §8.5 O62 |
| The agent's explanations are plausible to a domain expert (step C7; D5(d)) | Scripts and scoring sheet were written; nothing ran. Deferred by the user | C §9 (OB-C1); D §9 |
| No split by date is possible because the two releases of the graph have the same indication edges | The comparison was written as a command in chat A1; no output of it exists in any chat | thread T28 |
| `description` is empty on every node (erratum E4 of Phase A) | No output shows it, and two pastes show a filled description inside the property text of disease nodes | thread T29 |
| The random split comes out the same on a re-run | The script's result depends on the order of rows; never tested | A7 §9 #11; thread T13 |
| The embedding model's training did not see held-out pairs (a leak check offered at turn 7 of the Phase D chat) | Never run | D §9; D §8.5 O5 |
| Each script's final version works | For several scripts the last version written in a chat has no run in that chat: the candidate-list script of A4, two A3 scripts, Phase E's input check, explorer and demo picker | A4 §9 #6; A3 §10.6; E §9; E §8.5 O66 |
| The 66 drug-target names that found no gene are really absent from the graph | The retry against alternative gene names was described and never built | thread T30 |

### 2.3 Documents not brought into line with what happened

| document | what it still says, or lacks | what happened | where |
|---|---|---|---|
| Phase D status document | ED9 "RESOLVED in harness; D3 re-run DEFERRED"; ED10-cand "OPEN — deferred verify" | Both checks were run in the Phase D chat (its turns 124 and 134) and declared closed there and in the Phase C chat. No status document says so | D §9; D §12.3 R2; C §12.3 R3; E §12.3 R12 |
| Phase D status document | ED3 open: an erratum to be filed against Phase A's figures for unreachable drugs | The Phase A status document already gives those figures by split and by unit; there is nothing to correct | D §12.3 R4 |
| Phase D status document | Nothing of the second period of the chat (turns 118 to 135). No run order for steps D2 to D8 | The run order is supplied by the record | D §9; D §12.3 R2, R3; D §10.2 |
| Phase D status document; the report | "Every AUROC 95% CI includes 0.5" | False for the random split on the chat's own figures | thread T27 |
| Phase D status document; the report | The metric of record | Reserved by the user for the report; never stated as a decision in any chat (Part 2 §11, note 12) | D §9; D §12.3 R16; E §12.3 R13 |
| Phase A status document | Errata E24 to E30 marked OPEN; its "next step" section still says A8; no run order for A8 | E24 and E25 were never taken up again (thread T32). For E26 to E30 the later phases use the corrected figures; the guide named in E28 was never patched | A6 §9; A7 §9 #10; A8 §9 |
| How-to v2 (Phase A guide) | Sections A4 to A8 as they stood before those steps ran: "7,236 compounds", 719, 69, the bare relation name in the A8 snippet | Left untouched by decision; "the status document wins" | A4 §9 #7; A5 §9 #7; A6 §9 #10; A7 §9 #9; A8 §9 #1 |
| The guides for single steps (A5, A6, A7, A8) | Each was written at the start of its chat and not corrected after the scripts changed | Not in the project; named in the status document's inventory | A5 §9 #6; A6 §9 #9; A7 §9 #8; A8 §9 #4 |
| Phase E | No status document | Offered twice, never written | E §9; E §12.3 R1 |
| The report and the README | Five references "not fully verified"; counts of Phase A to cross-check; the graph called "derived from PrimeKG"; an earlier wording on three-hop retrieval; two rows missing in a table; ED10-cand called open | The chat flagged each of these and ended with them open. From turn 80 of that chat the user edited the report alone, so its present state is not known | E §9; E §8.5 O49–O62; E §12.3 R6, R7, R14 |
| An issue for the makers of the graph (27 files with a wrong published fingerprint) | Drafted, never filed | — | A1 §9; A3 §9 |

### 2.4 Code and machine

| open point | detail | where |
|---|---|---|
| **Edits that exist only on the box** | The request the agent sends to the model server was changed by hand three times on the machine; the server's start script was changed by hand too (a flag removed, the image fixed by fingerprint). No delivered file contains these edits. A fresh checkout of the repository may not have them | C §9; C §8.5 O71; E §12.3 R3; Part 4 §6 |
| **The silent fallback in `b3_retrieve.py`** | Proposed for removal four times in the Phase B chat; still there after Phase C | B §9 #3; C §9 (OB-C6) |
| **A count file written by hand** | The edge counts in `b3_rel_types.json` were put in by a one-off command; running `b3_discover_types.py` again writes the file without them | B §8.5 #24; B §9 #11 |
| **The database container** | Three set-ups; whether one container can carry both add-ons (GDS for A8, APOC for Phase B) was never tried | thread T22; Part 4 §3 |
| **The two-container start-up of Phase E** | `e1_up.sh` failed on its only run; the Compose file was never used. The README names both as the way to start | E §9; E §8.5 O4, O13 |
| **The order of the four A6 scripts** | The first one rewrites the decisions file whole; run again on its own it wipes what the others added | A6 §8.5 #7; Part 4 §5 |
| **One result table per run** | The harness replaces a system's per-pair table at every run. All splits must go through in one invocation | D §9; C §8.1 F11 |
| **Whether work was committed** | For most Phase A chats and for Phases B and E no commit or push is shown | §9 of A2, A4, A5, A6, A7, A8, B; E §8.5 O67 |
| **A leftover training checkpoint is resumed** | A new training on a machine where `rotate_<split>.pt` still lies continues from it | D §8.5 O30; Part 4 §5 |

### 2.5 Loose ends of Phase A that later phases never needed

They did not affect any reported figure as far as the records can tell; each is a known unknown.

| open point | where |
|---|---|
| Where the frozen figure 719 came from (the reach of repoDB's diseases; measured as 717 ever since) | thread T4 |
| Errata E24 (69 or 75 groups of same-structure drug nodes) and E25 (34, 19 or 49) | thread T32 |
| 21 disease codes in the merge rule, but 22 identifiers rewritten in Phase D | thread T9 |
| A table of chosen drug nodes (`a6_drug_collapse.parquet`) that no script reads | thread T8 |
| The database carries no property text (decision D15) — flagged by the user to revisit | A3 §9 |
| The experiment on contraindication edges (remove them only for held-out pairs) | A7 §9 #5 |
| The figure of 7,776 pairs with approved trials only — never verified | thread T31 |
| The 13 undirected edge labels in the training file: said to be recorded, never shown or counted | thread T17 |
| The reachability files have no fingerprint in any manifest | thread T33 |
| About 11 nodes in the disease table that are not diseases | A6 §9 #6 |

---

## 3. Threads T1 to T34: an open point, and what later records say to it

A record could not know what a later chat would show. Each row pairs a point one record left open
with what later records found. Three answers are possible in the last column: **answered**,
**answered in part**, **still open**. "Still open" means: no chat documented here settles it.

Four of these threads (T6, T11, T20, T22) led to a correction of an earlier record itself. Their
last column names the entry, AM1 to AM7, under which Part 7 §1 lists the correction.

| T | the open point, and where | what later records say | state |
|---|---|---|---|
| T1 | Three steps of chat A2 have no output in that chat: the Broad join, the freezing of the keys, the fingerprinting of repoDB. Did they run? (A2 §8.5 #6; A2 §9 #15) | The keys file holds real values and the repoDB manifest was on the box at A5 (A5 §8.5 #13; A5 §12.3 R14, R15). The Broad table was *not* on disk at A4 and was rebuilt there; that rebuild is the only visible run of the join script (A4 §8.1; A4 §12.3 R12) | answered in part |
| T2 | The mapping of DrugBank numbers to drug nodes was checked in one direction only (A5 §8.5 #9) | It is one-to-one in both directions: 6,590 nodes carry exactly one DrugBank number each (A6 §8.5 #10; A6 §12.3 R21) | answered |
| T3 | One column is named `okg_dis_id` in some files and `okg_disease_id` in others (A5 §8.5 #14; A5 §12.3 R17; A6 §8.5 #20) | The renaming happens inside `a7_leakage_holdout.py` (A7 §8.5 #20; A7 §12.3 R20) | answered |
| T4 | Two figures for the same thing: 719 of repoDB's diseases found (frozen at A2) and 717 (measured at A5). Where did 719 come from? (A2 §8.5 #3; A5 §8.5 #1; A5 §12.3 R2) | A6 closed the erratum by a ruling — a second field of the node does not count as a key — written before any run. No script reads that field; which two codes make the difference was never looked at; the keys file still says 719 (A6 §8.5 #1; A6 §12.3 R2; A6 §9 #7) | still open as a fact; closed as a ruling |
| T5 | A5 hands A7 "3,969 evaluable positives" as the number to expect (A5 §7.3 C3; A5 §12.3 R3) | A7 reproduced 3,969 before merging duplicate disease nodes and 3,943 after; the holdout is cut from the 3,943 (A7 §12.3 R2) | answered |
| T6 | The graph was to be reloaded without the answer edges ("A3 Step 5"). The A3 chat ends before that. When and where was it done? (A3 §9) | In the A7 chat, turns 12 to 15; its output is known through a reply only (A7 §12.3 R7). The database's own marker dates the load 2026-07-26 05:24 UTC (B §12.3 R6). The status document's 27 July is a day late | answered — AM5 |
| T7 | A6's decisions file "feeds A7's manifest" — not checked when the A6 record was written (A6 §7.3 C3) | It does not. A7's manifest takes in six earlier manifests; A4's, A5's and A6's decisions file are not among them (A7 §8.5 #10; A7 §12.3 R19) | answered |
| T8 | Which script reads the table of chosen drug nodes, `a6_drug_collapse.parquet`? (A6 §12.3 R12; A6 §11 #8) | None was found in A7 (A7 §12.3 R18), in Phase B (B §12.3 R23), in Phase D, or in Phase E (E §12.3 R19) | still open: no reader in any chat |
| T9 | The merge rule covers 21 disease codes; Phase D reports "22 alternate ids rewritten". One code on three nodes, or something else? (A6 §8.5 #19; A6 §12.3 R9) | Not answered at A7 (A7 §12.3 R17). The Phase D script prints the 22; the chat does not remark on it (D §8.5 O7; D §12.3 R20) | still open |
| T10 | The Phase D status document doubts where the negative counts 319 and 323 come from (ED10-cand). The A7 run printed both (A7 §12.3 R4) | The Phase D record agrees with A7 (D §12.3 R5). A check script ran at turn 134 of the Phase D chat and passed; the erratum was declared closed in the chat and never in the document | answered; document not updated |
| T11 | Of the 784 held-out positives of the main split, how many were edges of the graph? By subtraction 751 (A7 §12.3 R8) | Confirmed twice: by Phase B's count (B §12.3 R13) and by Phase D's strata (D §12.3 R7) | answered — AM3 |
| T12 | "13 unavoidable misses" in the A7 chat counts drugs, not pairs (A7 §8.5 #11) | So it does (A8 §8.5 #23). The Phase D chat later treats this 13 and another 13 — test pairs of the drug-cold split that Phase D's first step left out — as one figure; they are different sets (D §8.5 O18; D §12.3 R6) | answered |
| T13 | The random split depends on the order of rows in a table; one exclusion list is built for the main split only (A7 §8.5 #5, #6; A7 §9 #11) | Never raised in a later chat. Later phases read the holdout and never rebuild it (D §12.3 R11) | still open |
| T14 | The A8x record was written before the A8 chat was read: only the unchanged body of the status document could be verified (A8x §8.5 #3, #4, #14; A8x §12.3 R1) | The A8 record has the update file: 133 of its 151 lines stand unchanged in the project's status document, which is an in-place merge and not A8x's appended version. Who merged it is not shown (A8 §12.3 R1, R2) | answered in part |
| T15 | No document gives a run order for step A8 (A8x §8.5 #6; A8 §8.5 #25) | The A8 record's §10.2 assembles one from the guide and two replies. The status document still lacks it | answered by the record |
| T16 | A8's "unreachable" figures for the holdout count drugs, though they are read as pairs (A8x §8.5 #16; A8 §8.5 #19) | Drugs: 20, 23, 16. Pairs: 22, 28, 32 (random, disease-cold, drug-cold) (C §12.3 R8; D §12.3 R10) | answered |
| T17 | The A8 decisions file is said to hold the 13 undirected edge labels with their counts; no paste shows it (A8 §8.5 #5; A8 §9 #7) | No later chat counts them. Phase D's training sets have 51 relations, 102 with the reverse ones added (D §12.3 R9) | still open |
| T18 | Who turned A8's update file into the project's Phase A status document, and when? (A8 §12.3 R1) | It existed by 2026-07-27 04:52 UTC, before Phase B, which read it (B §12.3 R4). Who made it is in no chat | open as to who |
| T19 | Turns 20 and 21 of the A8 chat discuss a quoted question — are 217 positives enough? Where does the quotation come from? (A8 §3.1; A8 §9 #13) | From the Phase C chat. Phase D's briefing raised the question (turn 117 there); a document the user attached to the Phase C chat carried it on; the sentence quoted is the assistant's at turn 139 of the Phase C chat (C §8.5 O64; C §12.3 R8; D §8.5 O71; D §12.3 R18) | answered |
| T20 | Phase B counts 38, 33 and 26 held-out pairs the graph never held; Phase D's Stratum A has 38, 31 and 24 (B §12.3 R8) | Phase D sets pairs with an unreachable drug apart first: 33 − 2 = 31 on disease-cold. For drug-cold only Phase B's 26 is on record. On the random split Phase D finds 39 such pairs, one of them unreachable; Phase B counts 38. That one pair is not explained (D §8.5 O44; D §12.3 R7) | answered in part — AM3, AM4 |
| T21 | Phase B's retrieval returns nothing for 3, 11 and 13 diseases (disease-cold, random, drug-cold). Real, or the silent fallback? (B §9 #3, #5; B §12.3 R15, R16) | The agent abstains for nothing-retrieved on the same numbers of diseases. The diseases themselves were not compared; "confirm one" was never done (C §8.5 O108; C §12.3 R6) | still open |
| T22 | Phase B re-created the database container without the GDS add-on. Is GDS still usable? (B §9 #20; B §8.5 #9, #10) | No later chat needs it: Phase D uses no database, Phases C and E test for APOC only. The A0 and A3 records' notes on the container knew only of the first re-creation; they were corrected at this index | still open — AM6, AM7 |
| T23 | What Phase E is: asked at the end of the Phase B chat and not answered (B §9 #17) | The Phase E record | answered |
| T24 | The Phase C chat reports two Phase D errata closed. Where were the checks run? (C §12.3 R3) | In the Phase D chat, turns 124 and 134 (D §12.3 R2) | answered |
| T25 | Which graphics card? Replies in the Phase C chat speak of a 24 GB card (C §12.3 R9) | An NVIDIA L40S: 47.7 GB in a Phase D paste (D §12.3 R17), 46,068 MiB in a Phase E paste (E §12.3 R15) | answered |
| T26 | Did the list of exact package versions for Phase C (`requirements-phaseC.lock`) exist? (C §8.5 O19, O109) | Yes; Phase E's set-up reads it (E §12.3 R17) | answered |
| T27 | "Every AUROC 95% CI includes 0.5" — the interval for the random split lies entirely below 0.5: 0.3998 to 0.475 in the Phase D chat's paste, 0.3977 to 0.4759 in the files pasted in the Phase E chat (C §12.3 R7; D §8.5 O59; D §12.3 R14) | The sentence went into the report as well (E §8.5 O49; E §12.3 R6) | still open: stands in the status document and the report |
| T28 | The comparison that would show a split by date to be impossible was given as a command; no output of it exists (A1 §9; A1 §12.3 R8) | No later chat shows it. The A7 decision quotes the status document's "temporal anti-join returns zero"; the user in the Phase C chat: "temporal holdout is a no go, this was found in phase 1." | still open: asserted, never shown |
| T29 | "`description` is null on every node" was never shown, and one paste shows a disease node with a description inside its property text (A2 §8.5 #2; A2 §12.3 R11) | The claim was carried into the A3 decision that the database loads no description (Part 2, D15). A Phase B paste lists `description` among the fields found inside the property text of disease nodes (B §6.1) **[I]** | still open; the evidence points against the claim for disease nodes |
| T30 | 66 names of drug targets found no gene; a retry against alternative names was described, not built (A4 §9 #3; A4 §7.3 C7) | No later record mentions them **[I]** | still open |
| T31 | "7,776 approved-only" pairs that "all resolve to positive": stated, not shown (A5 §8.5 #3) | Never verified in A7, Phase B or Phase E (A7 §12.3 R21; B §12.3 R23; E §12.3 R19) | still open |
| T32 | Errata E24 and E25 of Phase A: two documented counts of same-structure drug groups that did not reproduce (A6 §9 #1, #2) | Never taken up after A6. In later records "E24" and "E25" occur only as entry numbers of an appendix **[I]** | still open |
| T33 | The files that say which drugs can reach a disease have no fingerprint in any manifest (A8 §8.5 #22) | None was added. Phase E lists them in the holdout folder, every file stamped 31 July (E §8.5 O68; E §12.3 R19) | still open |
| T34 | The output of the load of the filtered graph was never stored; its figures are known through a reply (A7 §8.5 #12; A7 §12.3 R22) | The database's marker gives the time of the load and the fingerprint of the edge file (B §12.3 R6); one of the expected notices is seen in a Phase E paste (E §12.3 R5). The printed counts of the load itself remain unseen | answered in part |

**Counted:** 15 answered (T15 by the record itself, T10 with a document still to update), 4
answered in part, 13 still open, and two with a qualified state (T4, T18).
