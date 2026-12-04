# ReTraceRx — Index to the conversation records — Part 7 of 7: amendments, method, gaps

**What this part is.** Three things a careful reader of the `retracerx` documentation needs once:
the register of the seven corrections that this index made to earlier conversation records; how the
index was built and checked; and what it does not cover. Part 1
(`RETRACERX_CHATDOC_INDEX_1_START_HERE.md`) explains the project, the records and the words used
here.

| section | contents |
|---|---|
| §1 | The register of amendments: AM1 to AM7 |
| §2 | How the seventh amendment came about |
| §3 | Looked at and not amended |
| §4 | How the index was built |
| §5 | How it was checked |
| §6 | What the index does not cover |

---

## 1. The register of amendments

### 1.1 Why records were changed at all

Each conversation record was written as an image of one chat and frozen when it was saved. A
record written early could not know what a later chat would show. The rule agreed with the project
owner was therefore: a finding about an earlier record goes into the *new* record, and the earlier
one is left alone — until the index. At the index, earlier records may be corrected, within five
limits (handover document, rule 13):

1. **Only the documenter's own layer is touched**: observations tagged [I], "later status" cells
   and notes, comparison rows, and re-run notes that rest on them. The account of the chat and the
   appendices with pasted evidence are never changed.
2. **The corrected statement comes first; the earlier wording follows in parentheses**, with a
   label naming the record it is corrected after and the date. Nothing is deleted or renumbered.
3. **Every amendment is listed in this register**, and each amended file says so in one line of
   its header.
4. **Only statements that turned out wrong or misleading are amended.** An *answer* to a question
   that a record left open is not an amendment; it goes into the threads of Part 5 §3.
5. **The register is shown to the owner first and applied only after approval.**

The register, then with six entries, was shown on 2026-11-19. The owner's answer:
"Agree with proposed amendments." The six amendments were applied the same day; each amended file
was read in full, changed, checked with the check script and saved whole. A seventh passage was
found while they were being applied. It was put to the owner separately, approved, and applied
in the same way on the same day (§2).

**How an amended place looks.** The new wording, then in parentheses "(amended at the index,
2026-11-19, after … ; earlier wording: "…")". Each amended file carries, near its top, a line that
begins "**Amended at the index (2026-11-19).**" and names the entry of this register.

### 1.2 The seven amendments at a glance

| entry | record | file (under `chat_docs/`) | place | what was wrong | corrected after |
|---|---|---|---|---|---|
| AM1 | A8x | `RETRACERX_CHATDOC_A8x_Status_Extension_2_DECISIONS_RERUN.md` | §12.3, row R10, note | Said the Phase C status document numbers its call-outs C-1 to C-6; they run to C-8 | Phase C record §8.6; the status documents |
| AM2 | Phase B | `RETRACERX_CHATDOC_B_GraphRAG_Retrieval_4_PROBLEMS_OPEN.md` | §8.6, second sentence | The same slip | Phase C record §8.6; the status documents |
| AM3 | Phase B | `RETRACERX_CHATDOC_B_GraphRAG_Retrieval_5_RERUN_GAPS.md` | §12.3, row R13, note | Said one of two counts must be "off by 2"; the two agree once pairs with an unreachable drug are set apart | Phase D record §12.3 R7 |
| AM4 | A8 | `RETRACERX_CHATDOC_A8_KGE_Triples_3_RERUN_GAPS.md` | §12.3, row R14, note | Set 38, 31 and 24 against 217 as if they counted the same thing | Phase D record §8.5 O35, §12.3 R7, R8 |
| AM5 | A3 | `RETRACERX_CHATDOC_A3_Neo4j_Load_2_DECISIONS_RERUN.md` | §9, first row, later-status cell | Dated the reload of the filtered graph 2026-07-27, after the status document; it was done on 2026-07-26 | A7 record §8.5 #17, §12.3 R7; Phase B record §12.3 R6 |
| AM6 | A0 | `RETRACERX_CHATDOC_A0_Environment_Setup.md` | (a) §7, row A0-7, later-status cell; (b) §10.3, fifth note | Said the container set-up of A0 "stands", and knew of one later re-creation; there were two, and the last dropped an add-on | Phase B record §8.5 #9, #10, §9 #20, §12.3 R7 |
| AM7 | A3 | `RETRACERX_CHATDOC_A3_Neo4j_Load_2_DECISIONS_RERUN.md` | §10.6, fourth point | The same gap as AM6 (b): advised creating the container with one add-on from the start, and did not know that Phase B re-created it with another add-on and without the first | Phase B record §8.5 #9, #10, §9 #20, §12.3 R7 |

No section, row or observation was renumbered. AM5 and AM7 are in the same file, so six files
were amended. Outside the amended places and the header line, those six files are as they were.

### 1.3 The entries in full

"Before" is the earlier wording, as the amended place now quotes it. "After" is the whole amended
cell, sentence or note as it stands in the file. Both are cut from the saved files by script.

**AM1 — A8x record, §12.3 R10.** The row compares how documents cite the Phase A call-outs.

Before:

> The Phase B and Phase C status documents have their own C-1 to C-6

After:

> Phase D status doc cites "Phase A §C-3" and "§C-6 there". The Phase B status document has its own C-1 to C-6, the Phase C status document its own C-1 to C-8 (amended at the index, 2026-11-19, after the Phase C record, §8.6 there, and the §C sections of the two status documents; earlier wording: "The Phase B and Phase C status documents have their own C-1 to C-6")

Why an amendment: the documenter's note stated a fact about another document, and the fact was
wrong. The Phase C status document has eight call-outs, C-1 to C-8.

**AM2 — Phase B record, §8.6.** The same statement, made in the section on how labels are
numbered.

Before:

> The Phase A and Phase C status documents also have call-outs C-1 … C-6 of their own.

After:

> Set by the status document at turn 133: decisions **D-B1 … D-B23** (§7.1); errata **E-B1 … E-B10**; open items **OB-1 … OB-8** (§9); failures **B3-1 … B3-4, B4-1** (§8.1); call-outs **C-1 … C-6**. The Phase A status document also has call-outs C-1 … C-6 of its own, and the Phase C status document call-outs C-1 … C-8 (amended at the index, 2026-11-19, after the Phase C record, §8.6 there, and the §C sections of the status documents; earlier wording: "The Phase A and Phase C status documents also have call-outs C-1 … C-6 of their own.").

**AM3 — Phase B record, §12.3 R13.** The row counts how many of the 784 held-out positives of the
main split were edges of the graph (751), and compares the remaining 33 with Phase D's Stratum A
of 31.

Before:

> The same 751 by a second route; by R8 one of the two is off by 2 against Phase D's 31.

After:

> The same 751 by a second route, and it agrees with Phase D's 31: Phase D's D3 takes pairs with an unreachable drug out before it forms Stratum A, and by the Phase D record's reckoning **[I]** 2 of this split's 33 graph-independent pairs are among the 28 unreachable ones, so 33 − 2 = 31 (amended at the index, 2026-11-19, after the Phase D record, §12.3 R7 there; earlier wording: "The same 751 by a second route; by R8 one of the two is off by 2 against Phase D's 31.").

Why an amendment: the note said a figure must be wrong. The Phase D record shows that neither is:
they count different sets.

**AM4 — A8 record, §12.3 R14.** The row is about turns 20 and 21 of the A8 chat, where 217
positives are discussed as the size of the test.

Before:

> By the Phase D status doc, the graph-independent stratum holds 38, 31 and 24 positives in the three splits, not 217.

After:

> The two figures count different things. 217 is A5's count over all evaluable positives, before the disease collapse and before any split. A split's holdout holds 39, 33 and, by Phase B's count, 26 graph-independent pairs (random, disease-cold, drug-cold), of which Phase D's Stratum A ranks 38, 31 and 24: pairs with an unreachable drug are set apart first (amended at the index, 2026-11-19, after the Phase D record, §8.5 O35 and §12.3 R7, R8 there; earlier wording: "By the Phase D status doc, the graph-independent stratum holds 38, 31 and 24 positives in the three splits, not 217.").

Why an amendment: not wrong in its figures, but misleading. It read as if the true size were 38,
31 and 24 *instead of* 217. The two are counts of different things at different stages.

**AM5 — A3 record, §9, first row.** The row is the open item "A3 Step 5 — filtered re-import"; the
cell is its later status.

Before:

> Done 2026-07-27: 190,531 / 21,733,867 / 87,689,669 properties, 50 types, gate 10/10.

After:

> Done on 2026-07-26: the store's own marker, printed in the Phase B chat, stamps the import 2026-07-26 05:24 UTC, and the run is in the A7 chat (its turns 12–15), which was last updated that day. The status doc's changelog dates it 2026-07-27. Figures as the status doc has them: 190,531 / 21,733,867 / 87,689,669 properties, 50 types, gate 10/10 (amended at the index, 2026-11-19, after the A7 record, §8.5 #17 and §12.3 R7 there, and the Phase B record, §12.3 R6 there; earlier wording: "Done 2026-07-27: 190,531 / 21,733,867 / 87,689,669 properties, 50 types, gate 10/10.").

Why an amendment: the cell repeated a date from the Phase A status document that two later
records show to be a day late. This is the one amendment in which the earlier wording reported
its source correctly and the source was wrong; the owner approved it knowing that.

**AM6 — A0 record, two places.** Both concern the database container that A0 set up.

(a) §7, row A0-7, later status. Before:

> Stands. Status doc: no restart policy was set.

After:

> The settings stand, but this `docker run` line was superseded twice: the container was re-created at A8 to add the Graph Data Science plugin, and again in Phase B with a plugins folder bound from the host for the APOC jar (Phase B status doc: "A0's container is superseded"). Status doc: no restart policy was set (amended at the index, 2026-11-19, after the Phase B record, §8.5 #9, #10 and §12.3 R7 there; earlier wording: "Stands. Status doc: no restart policy was set.").

(b) §10.3, fifth note. Before:

> A8 later had to recreate the container to add Neo4j's Graph Data Science plugin (status doc, failure A8-2). **[I]** If the whole pipeline is being re-run, adding it when the container is first created avoids that.

After:

> A8 later had to recreate the container to add Neo4j's Graph Data Science plugin (status doc, failure A8-2), and Phase B recreated it again: its final `docker run` line binds a plugins folder from the host, holding an APOC jar of the server's own version, and no longer has the setting that fetched the Graph Data Science plugin at A8. **[I]** If the whole pipeline is being re-run, adding the Graph Data Science plugin when the container is first created avoids the first re-creation; whether one container can carry both plugins was not shown in any chat, so the two set-ups have to be used one after the other as in the original run, or tested together first — the project index's master re-run sequence sets this out (amended at the index, 2026-11-19, after the Phase B record, §8.5 #9, #10, §9 #20 and §12.3 R7 there; earlier wording: "A8 later had to recreate the container to add Neo4j's Graph Data Science plugin (status doc, failure A8-2). **[I]** If the whole pipeline is being re-run, adding it when the container is first created avoids that.").

Why an amendment: incomplete to the point of misleading a re-run. A reader of the A0 record alone
would have built the container once, with one add-on, and found Phase B failing. The amended note
points to "the project index's master re-run sequence"; that is Part 4 §3.

**AM7 — A3 record, §10.6, fourth point.** §10.6 of a record lists what may differ on a fresh
machine. The point concerns the same database container as AM6.

Before:

> **Later phases needed a Neo4j plugin.** The status doc records that A8 recreated the container to add the Graph Data Science plugin (failure A8-2). If the whole pipeline is being re-run, creating the container with that plugin from the start avoids the recreate.

After:

> **Later phases needed two Neo4j plugins, one after the other.** The status doc records that A8 recreated the container to add the Graph Data Science plugin (failure A8-2), and Phase B recreated it again: its final `docker run` line binds a plugins folder from the host, holding an APOC jar of the server's own version, and no longer has the setting that fetched the Graph Data Science plugin at A8. If the whole pipeline is being re-run, creating the container with the Graph Data Science plugin from the start avoids the first recreate; whether one container can carry both plugins was not shown in any chat, so the two set-ups have to be used one after the other as in the original run, or tested together first — the project index's master re-run sequence sets this out (amended at the index, 2026-11-19, after the Phase B record, §8.5 #9, #10, §9 #20 and §12.3 R7 there; earlier wording: "**Later phases needed a Neo4j plugin.** The status doc records that A8 recreated the container to add the Graph Data Science plugin (failure A8-2). If the whole pipeline is being re-run, creating the container with that plugin from the start avoids the recreate.").

Why an amendment: the same reason as for AM6 (b). The advice as it stood leads to a container
that Phase B cannot use. This entry was not in the register first shown; §2 tells how it was
added.

---

## 2. How the seventh amendment came about

AM7 was not in the register that the owner approved first. While the A3 record was being amended
for AM5, one more passage of the same kind as AM6 (b) was seen in the same file: the fourth point
of §10.6. Limit 5 of §1.1 allows only amendments the owner has approved, so the passage was left
as it was and put to the owner as a separate question, with its wording, what it lacked and the
source. The other parts of this index were written and saved in the meantime; Part 4 §3 gave the
complete picture of the container throughout.

The owner's answer, on the same day: "Amend the same way." The passage was then amended exactly
as the other six had been: the file read in full, the statement corrected with the earlier
wording kept in parentheses, the header line of the file extended to name both AM5 and AM7, the
file checked with the check script and saved whole.

---

## 3. Looked at and not amended

Four passages were examined as candidates and left as they are, each for a reason that follows
from the five limits.

| passage | why it stays |
|---|---|
| A3 record, Part 1, §1: Step 5 "was run later (project status doc: 2026-07-27)" | It names its source, and the sentence is true as a statement about the status document. The date itself is corrected by AM5 |
| A8 record and A8x record, §7.3, hand-off C4: the Phase D status document's "Stratum A (~217 graph-independent) is **primary**" | An exact quotation. The phrase quoted is misleading, but that is a fault of the status document; it is listed in Part 3 §3.4, row 3 |
| Phase B record, §12.3 R8: "Not resolved in any chat read so far" | True when written. The Phase D record answered it in part; an answer is a thread (Part 5, T20), not an amendment |
| A3 record, §7.1, D13, later status: "reused for the KGE relation at A8 (D-A8-1)" | Not wrong: the same composite idea was reused. That the spelling differs (hyphen against underscore) is noted in Part 2 §11, note 2 |

---

## 4. How the index was built

**Date and place.** 2026-11-19, in the eighth session of the documentation task, by the same
documenter (an AI assistant) that wrote the records, working only from the project's documents.
The repository, the data and the machine were not available.

**Sources.** The 88 files of the fifteen records; the four status documents; the two Phase A
guides; the handover document. For the six amended files, the amended versions. (AM7 was applied
after the other parts of the index had been written. The passage it changes is reprinted nowhere
in the index except in §1.3 above, so no list in another part is out of date.)

**Reading.** Of every record: §1, §2, §7, §8.1, §8.5, §8.6, §9, §10, §11 and §12.3. They were cut
out of the record files by a script, section by section, and read in that form. The other
sections (the turn logs, the results, the appendices) had been read when the records were written
and were consulted here only where a statement had to be verified.

**Two kinds of text in the index.**

| kind | where | how made |
|---|---|---|
| Lists cut from the records and status documents, not reworded | Part 2 §4 to §10; Part 3 §5, §6; Part 5 §4; Part 6 §3; the before and after texts of §1.3 above | By script from the section files. Columns were selected (Part 2 keeps three of the five or six columns of a decision table); cells were not changed, except that long errata cells are cut short and marked "…", and the smaller choices of Part 2 §10 are given without their reasons |
| Text written for the index | Part 1; Part 2 §1 to §3, §11; Part 3 §1 to §4; Part 4; Part 5 §1 to §3; Part 6 §1, §2; this part | By the documenter, from the lists above, from the records' sections and from working notes taken while reading. Every statement carries a pointer to a record |

**Files.** Twelve. The owner allowed parts to exceed the 44 KB that the records keep to. A
technical limit set the ceiling instead: a file can only be saved to the project from disk after
it has been read back whole in one step, and one such step returns about 60 KB. So Parts 2, 3, 5
and 6 are split into lettered files, with section numbers running through each part.

---

## 5. How it was checked

| check | result |
|---|---|
| The record check script of the handover document, run unchanged on every file of the index: fences closed, every table row as wide as its header, no stray tabs or character entities | No problem in any file. Its last step (which looks for a record's table of user messages) stops with an error on the index, as agreed with the owner beforehand |
| The quotation check of the handover document: every piece of text in double quotation marks must occur word for word in the records, the status documents, the guides or the working notes | Every quotation found, after the documenter's own glosses had been taken out of quotation marks |
| Counts by script | 145 decision rows and the 30 rows of Phase C in Part 2; 59 errata and 81 failure rows in Part 3; 216 open items in Part 5; 237 ideas in Part 6 |
| Every idea of Part 6 §3 cited in the themes of Part 6 §2 | All 237, each exactly once |
| The cut pieces of Part 2 against the unsplit file | No line missing |
| Script and file names in Part 4 | Each occurs in the records |
| Every file that was put together by script | Read in full by the documenter before it was saved |
| After the seventh amendment: the amended A3 file, and the three index files that were changed for it (Part 1, the first file of Part 5, this part) | Checked again with the same two scripts; no problem |

**What was not checked.** The sentences written for the index were not each traced back to the
transcripts a second time; they rest on the records. Nothing was run: the sequence of Part 4 is
untested as a whole. The repository was not consulted, so a script named here may since have been
changed.

---

## 6. What the index does not cover

- **The results (§6 of each record) are not merged.** Part 1 §9 and Part 4 §7 give the figures a
  reader meets everywhere; every other figure is in the record.
- **The documenter's observations (§8.5) are not listed one by one.** There are several hundred.
  The index uses them by pointer: in Part 3 where they show a document to be wrong, in Part 5
  where they leave something open, in Part 6 where they suggest a change.
- **The comparison tables (§12.3) are not merged**, for the same reason.
- **The investigations told step by step (§8.2), the statements each chat took back itself (§8.3)
  and the small confusions (§8.4)** are in the records only.
- **The status documents' failure logs are not reprinted.** They are shorter than the records'
  lists, which name the log entries (Part 3 §6).
- **Sixteen long errata entries are cut short** in Part 3 §5; the full text is in the status
  documents.
- **Two chats are not documented at all**, by the owner's rule: the scoping chat that preceded
  A0, and the documentation chats.
- **Nothing after 2026-08-20** — the last update of the last chat — is known here, except what the
  project's documents show. The report in particular was being edited by the user alone when the
  Phase E chat ended.
- **Phase E has no status document**, so its decisions and open items exist only in its record
  and in this index.
