# ReTraceRx — Documentation task: handover for a new chat session

**What this is.** A briefing for a fresh chat session that continues documenting the project's chat
conversations. It is not a conversation record. It holds the agreed rules, the progress so far, the
record template, the working method, the tool pitfalls already met, and the check script. Written
2026-11-17, after the A5 record was saved. Last updated 2026-11-17 by the second session, after the
A7 record was saved. The second session documented A6 and A7; its chat history was compressed
once during A7, and the owner was advised to start the next chat in a new session. Updated
2026-11-17 by the third session, after the A8x record and again after the A8 record were saved;
that session documented the two-turn chat "Extending A7 document with A8 guidelines" (A8x) and
the A8 chat, with a long pause between the two. Updated 2026-11-17 by the fourth session, after
the Phase B record was saved; that session documented the Phase B chat only (142 turns, twelve
parts), and its chat history was compressed while the record was being written. Updated
2026-11-18 by the fifth session, after the Phase C record was saved; that session documented the
Phase C chat only (221 turns, fifteen parts), and its chat history was compressed more than once.
Updated 2026-11-18 by the sixth session, after the Phase D record was saved; that session
documented the Phase D chat only (136 turns, twelve parts); its chat history was compressed while
the record was being written, and the session was interrupted and resumed once. Updated
2026-11-19 by the seventh session, after the Phase E record was saved; that session documented
the Phase E chat only (94 turns, twelve parts); its chat history was compressed more than once,
and the session paused once for a long time. With that record every chat was documented. Updated
2026-11-19 by the eighth session, after the index was saved: seven parts in twelve files (§3).
Seven amendments were made to earlier records under rule 13, each approved by the owner first:
six before the index was written, a seventh after it (§3). **With the index the documentation
task is complete.**

**Keep it current:** after each record is saved, update §3 (progress) and, if something new was
learned, §2, §6 and §7.

---

## 1. The task

The project `retracerx` (a self-hosted drug-repurposing system built on a knowledge graph, phases
A–E) holds about 16 chat conversations. The project owner wants **comprehensive documentation of
each conversation**, one conversation record per chat, for two uses:

1. **A re-run** — re-executing the pipeline (the A0–E sequence of data and model steps) on a fresh
   machine without replaying the chats.
2. **A capability enhancement iteration** — seeing every decision, limitation and deferred idea.

Output: markdown files saved into this project under the path prefix `chat_docs/`.

---

## 2. Rules agreed with the project owner (all in force)

Quoted text is the owner's own wording.

1. **One go per chat.** "I will provide go for each chat documentation and only then you can
   execute." After each record: a short report, name the next chat in execution order, wait.
2. **Not documented:** the scoping chat ("Healthcare AI portfolio project for drug discovery"),
   discarded by the owner; and the documentation chats themselves.
3. **No repository access.** The owner has the GitHub repo; the documenter does not. Do not ask for
   the repo name (asked once; the answer was "No").
4. **Scripts and config files are not reprinted** ("You don't have access to the repo, but I do").
   Each script is listed with its role, the turns where it was written and edited, what each edit
   changed, and whether its final form ran.
5. **"Keep all files that are more decision than code."** Decision files and decision content are
   reprinted (Appendix A).
6. **An image of the chat.** "Leave the stale items of the chat as is, even if it fixed or
   contradicted at in a later conversation. The documentation is an image of what happened, as is."
7. **"Later status and clear labeling stays."** Information from later project documents appears
   only under "later status" headings or columns, in §10.6 and in §12.3 of a record.
8. **The documenter's observations stay**, tagged [I], in §8.5 of a record.
9. **Defaults accepted:** one-off commands and pasted outputs are kept (Appendices D and C).
   Handovers, runbooks, how-tos, status and known-issues versions produced inside a chat are listed
   and mapped, not reprinted. Turns that only maintain documents get the same treatment.
10. **Jargon is defined at first use** in every reply to the owner (a project instruction), and
    each record carries a jargon table in §0.
11. **No subagents** unless the owner asks.
12. **Prompt texts count as decision** — reprint them (Appendix A). Asked and answered on
    2026-11-17: "it counts as decision. Tell me if the size makes it untenable". Phase C had them: short
    strings inside its scripts. Their size was checked before the full read (the owner: "check
    that first and let me know if the size is untenable") and they are reprinted in the Phase C
    record (Part 6, App. A). The Phase D chat wrote none: its two language-model rankers are stubs.
    The Phase E chat wrote one, a single sentence sent to the model by its health check; the size
    was checked at the start and the text is reprinted (Phase E record, Part 6, its appendix A1).
13. **Saved records are frozen until the index.** When a later chat confirms or contradicts an
    earlier record, "the finding goes only into the new record and the saved ones stay untouched
    until the index" (the documenter's proposal; the owner: "yes"). Put it in the new record's
    §8.5 and §12.3, and carry the thread in §7 of this file.
    **At the index, earlier records are corrected** — the owner, seventh session: "I am leaning
    toward corrected at the index with labeling or parenthesis on the earlier state", and then
    "Agree on the limits for correcting earlier records at index." The five limits agreed:
    (i) only the documenter's layer is amended — observations tagged [I], later-status columns
    and notes, reconciliation rows, and re-run notes that rest on them; the account of the chat
    and the evidence appendices are never touched, since rule 6 holds;
    (ii) the corrected statement leads and the earlier wording follows in parentheses, with a
    label naming the source record and the date; nothing is deleted and nothing renumbered;
    (iii) the index carries a register of every amendment (record, place, before, after, source),
    and each amended part gets one line in its header saying that it was amended;
    (iv) in-place edits are only for statements that turned out wrong or misleading — an answer
    to a question a record left open goes into the index's merged list, not into the record;
    (v) the register is drawn up first and shown to the owner, and applied only after approval;
    each amended part is then read again in full, saved whole and checked again.
14. **A tool that behaves differently** from what this file describes: tell the owner before
    working around it (owner: "ok").
15. **The size of a part.** About 44 KB per file: "It is a working convention, essentially the
    shortening is so that the context window is managed well" (the owner, fifth session). A part
    may exceed it where sections must stay together (Phase C, Part 1: 54 KB).
16. **Phase E has no status document.** The owner, seventh session: "No Phase E status document
    exists to provide it. Go with your default". The default: the documents the chat itself wrote
    (a report and a README) are mapped and only their decision content is reprinted (rule 9); the
    record's decisions, failures and open items carry the record's own labels; and its
    "later status" columns mostly read "none on record" (the owner: "OK").
17. **The index** (eighth session). The owner: "The index needs to be clear to a reader with no
    context, and the index would be mandated to be first document a new reader goes to, therefore
    clarity to a new reader is the driver." Agreed before its go: two stops inside the one go —
    first the register of amendments is shown, then, after approval, the amendments are applied
    and the index is written (owner: "Yes"); file names
    `chat_docs/RETRACERX_CHATDOC_INDEX_<part>_<NAME>.md`; the merged lists as one line per item
    with a pointer to record and section, nothing dropped (owner: "OK"); the check script run
    unchanged on the index and its final error ignored (owner: "OK"). On size: "The 44KB is not a
    hard boundary, feel free for the parts to go bigger if needed for clarity." In practice a
    file must stay under about 60 KB to be saved from disk (§6, eighth session), so four of the
    seven parts are split into files marked A, B, C, with section numbers running through a part.

---

## 3. Progress

**Done** (all under `chat_docs/`):

| chat | files |
|---|---|
| A0 Environment setup | `RETRACERX_CHATDOC_A0_Environment_Setup.md` |
| A1 Acquire and pin OptimusKG | `RETRACERX_CHATDOC_A1_Acquire_Pin_OKG_1_RECORD.md`, `…_2_DECISIONS_RERUN.md`, `…_3_EVIDENCE.md` |
| A1x How-to errata merge (document maintenance) | `RETRACERX_CHATDOC_A1x_HowTo_Errata_Merge.md` |
| A2 Canonicalize | `RETRACERX_CHATDOC_A2_Canonicalize_1_RECORD.md`, `…_2_DELIVERABLES_DECISIONS.md`, `…_3_PROBLEMS_RERUN.md`, `…_4_EVIDENCE_FILES_COMMANDS.md`, `…_5_EVIDENCE_OUTPUT.md` |
| A3 Neo4j load | `RETRACERX_CHATDOC_A3_Neo4j_Load_1_RECORD.md`, `…_2_DECISIONS_RERUN.md`, `…_3_EVIDENCE.md` |
| A4 Broad candidate universe | `RETRACERX_CHATDOC_A4_Broad_Universe_1_RECORD.md`, `…_2_DECISIONS_RERUN.md`, `…_3_EVIDENCE.md` |
| A5 repoDB gold set | `RETRACERX_CHATDOC_A5_repoDB_Gold_Set_1_RECORD.md`, `…_2_DECISIONS_RERUN.md`, `…_3_EVIDENCE.md` |
| A6 Crosswalks and collapse rules (18 turns; chat `8eb6bbb2-2ba6-4750-85c7-54a5a7f5c2ca`) | `RETRACERX_CHATDOC_A6_Crosswalks_Collapse_1_RECORD.md`, `…_2_DECISIONS_PROBLEMS.md`, `…_3_RERUN_GAPS.md`, `…_4_EVIDENCE_DECISIONS_OUTPUT.md`, `…_5_EVIDENCE_CHAT_TEXTS.md` |
| A7 Leakage control and frozen holdout, with A3 Step 5 — the filtered re-import (30 turns; chat `936de8d2-0bd0-442c-892a-85aca8fc7e57`) | `RETRACERX_CHATDOC_A7_Leakage_Holdout_1_RECORD.md`, `…_2_DECISIONS_PROBLEMS.md`, `…_3_RERUN_GAPS.md`, `…_4_EVIDENCE_DECISIONS_OUTPUT.md`, `…_5_EVIDENCE_CHAT_TEXTS.md` |
| A8 KGE triples and DIS-reachability, with the status update written as a file of edits and a late question on statistical power (22 turns; chat `ecf521a1-337d-4278-85c6-0311cd5369b1`) | `RETRACERX_CHATDOC_A8_KGE_Triples_1_RECORD.md`, `…_2_DECISIONS_PROBLEMS.md`, `…_3_RERUN_GAPS.md`, `…_4_EVIDENCE_DECISIONS_OUTPUT.md`, `…_5_EVIDENCE_CHAT_TEXTS.md` |
| A8x The status document extended with A8's results — document maintenance; the chat titled "Extending A7 document with A8 guidelines" (2 turns; chat `654cabf9-5c05-4b94-a434-00b4b55672d2`). By content it comes **after** the A8 run, although it was documented before the A8 chat. | `RETRACERX_CHATDOC_A8x_Status_Extension_1_RECORD.md`, `…_2_DECISIONS_RERUN.md`, `…_3_EVIDENCE.md` |
| Phase B Graph-RAG retrieval, steps B0–B7, with the Phase B status document and a findings report written at its end (142 turns; chat `38605334-0545-4db4-88a5-6e6f451835a5`) | `RETRACERX_CHATDOC_B_GraphRAG_Retrieval_1_RECORD.md`, `…_2_DELIVERABLES.md`, `…_3_RESULTS_DECISIONS.md`, `…_4_PROBLEMS_OPEN.md`, `…_5_RERUN_GAPS.md`, `…_6_EVIDENCE_DECISIONS.md`, `…_7_EVIDENCE_OUTPUT_1.md`, `…_8_EVIDENCE_OUTPUT_2.md`, `…_9_EVIDENCE_COMMANDS.md`, `…_10_EVIDENCE_CHAT_TEXTS_1.md`, `…_11_EVIDENCE_CHAT_TEXTS_2.md`, `…_12_EVIDENCE_CHAT_TEXTS_3.md` |
| Phase C Grounded agent and faithfulness, steps C0–C8 (C7 written and deferred), with the Phase C status document, an addendum for the Phase D status document and a write-up report written at its end (221 turns; chat `869df596-7aef-4877-bcb3-33c28aa070dd`) | `RETRACERX_CHATDOC_C_Grounded_Agent_1_RECORD.md`, `…_2_DELIVERABLES.md`, `…_3_RESULTS_DECISIONS.md`, `…_4_PROBLEMS.md`, `…_5_OPEN_RERUN_GAPS.md`, `…_6_EVIDENCE_DECISIONS.md`, `…_7_EVIDENCE_OUTPUT_1.md`, `…_8_EVIDENCE_OUTPUT_2.md`, `…_9_EVIDENCE_CHAT_TEXTS_1.md` to `…_15_EVIDENCE_CHAT_TEXTS_7.md` (seven parts) |
| Phase D KGE baseline and evaluation: steps D1–D4, D5(b), D7, D8 for the KGE before Phase B, with the Phase D status document written as three files; then, after Phase C, the full D7 table, a re-run of D3 and a check of the holdout negatives (136 turns; chat `9a705596-7c4b-4dba-9ce7-713b79b54ef4`) | `RETRACERX_CHATDOC_D_Baseline_Evaluation_1_RECORD.md`, `…_2_DELIVERABLES.md`, `…_3_RESULTS_DECISIONS.md`, `…_4_PROBLEMS.md`, `…_5_OPEN_RERUN_GAPS.md`, `…_6_EVIDENCE_DECISIONS.md`, `…_7_EVIDENCE_OUTPUT.md`, `…_8_EVIDENCE_CHAT_TEXTS_1.md` to `…_12_EVIDENCE_CHAT_TEXTS_5.md` (five parts) |
| Phase E Deployment, demo and report: steps E0–E6 (input gate, serving environment, the two-container stack, a web API, a browser explorer, a picker of demo diseases, a dashboard that was dropped), then a written report, two diagrams and a repository README; the chat titled "ReTraceRx Phase E deployment instructions" (94 turns; chat `6f32f0a5-67ab-4ca6-a29e-a64ef979524a`). No status document was written. | `RETRACERX_CHATDOC_E_Deploy_Demo_Report_1_RECORD.md`, `…_2_DELIVERABLES.md`, `…_3_RESULTS_DECISIONS.md`, `…_4_PROBLEMS.md`, `…_5_OPEN_RERUN_GAPS.md`, `…_6_EVIDENCE_DECISIONS.md`, `…_7_EVIDENCE_OUTPUT_1.md`, `…_8_EVIDENCE_OUTPUT_2.md`, `…_9_EVIDENCE_CHAT_TEXTS_1.md` to `…_12_EVIDENCE_CHAT_TEXTS_4.md` (four parts) |
| **The index** — seven parts in twelve files; the first document for a new reader (rule 17) | `RETRACERX_CHATDOC_INDEX_1_START_HERE.md`, `…_2A_DECISIONS_OVERVIEW_PHASE_A.md`, `…_2B_DECISIONS_PHASES_B_TO_E.md`, `…_2C_HANDOFFS_CHOICES_NOTES.md`, `…_3A_ERRATA_FAILURES_OVERVIEW.md`, `…_3B_ERRATA_REGISTERS_FAILED_RUNS.md`, `…_4_RERUN_SEQUENCE.md`, `…_5A_OPEN_ITEMS_THREADS.md`, `…_5B_OPEN_ITEMS_BY_RECORD.md`, `…_6A_ENHANCEMENTS_BY_THEME.md`, `…_6B_ENHANCEMENTS_BY_RECORD.md`, `…_7_AMENDMENTS_METHOD_GAPS.md` |

The label A8x: A7x had been proposed to the owner before the chat was read. When the chat turned
out to follow the A8 run, the owner was told mid-run that the record would be named A8x (the
"x" record follows the step whose results it merges, as A1x does). The owner's next message was the go for the A8 chat, without objection, so A8x stands.

**Remaining chats:** none. Every chat of the project is documented (the scoping chat and the
documentation chats are left out by rule 2). The index is written too (the last row of the table
and the foot of this section).

The owner, 2026-11-17: "Phase B, C and D status documents were written inside their phase chats,
unlike Phase A." So each is mapped against its project copy (rule 9) and not looked for in another
chat. By the Phase C status document the work ran "A → D (first KGE run) → B → C → D (final
matrix)", so the Phase D chat may hold turns from before Phase B and from after Phase C; the order
of documentation stays C, D, E. The Phase C chat ends inside Phase D's document: it writes an
addendum to the Phase D status document (turn 208) and words the closing of the debts ED9 and
ED10-cand (turns 217–220) from results the user pasted. The Phase D chat, now documented, has
both periods: turns 0–117 before Phase B (27 July 2026) and turns 118–135 after Phase C; the two
checks behind those closures were run there (its turns 124 and 134). The Phase E chat, last
updated 2026-08-20, has turns 0–61 for the steps E0 to E6 (7 August 2026, inferred from one
dated line and two file listings) and turns 62–93 for the report, the diagrams and the README
(8 August or later).

**The index — done (2026-11-19).** Part 1 is the entry point: the project in one page, the
documents, the layout of a record, the fifteen records, the order of work, the dependency chain,
the numbering of labels, the main figures, a glossary. Part 2: every decision (2A overview and
Phase A, 2B Phases B to E, 2C hand-offs, smaller choices, notes on the registers). Part 3: 3A the
patterns behind the failures and the statements of the project's documents that the records
found wrong, 3B the errata registers and every failed run. Part 4: the master re-run sequence,
with the three set-ups of the database container. Part 5: 5A the open points that matter and
threads T1 to T34, 5B every open item by record. Part 6: 6A the 237 enhancement ideas in 37
themes, 6B every idea by record. Part 7: the register of amendments, method, gaps.

**Amended under rule 13 (2026-11-19).** The register of six amendments was shown first; the
owner: "Agree with proposed amendments." Then applied, each part read in full, changed with the
Edit tool, checked and saved whole: A8x Part 2 (§12.3 R10), Phase B Part 4 (§8.6, second
sentence), Phase B Part 5 (§12.3 R13), A8 Part 3 (§12.3 R14), A3 Part 2 (§9, first row, later
status), A0 (§7 row A0-7 and §10.3, fifth note). Each carries a header line "Amended at the index
(2026-11-19)". The register with before and after texts is the index's Part 7 §1.

**A seventh amendment, approved separately (2026-11-19).** While AM5 was applied, a seventh
passage of the same kind as AM6(b) was seen: A3 record, Part 2, §10.6, fourth point ("Later
phases needed a Neo4j plugin …"), which knew of one re-creation of the database container where
there were two. It was not in the approved register, so it was left as it was and put to the
owner after the index had been written. The owner: "Amend the same way." It was then amended as
AM6(b) had been (the header line of A3 Part 2 now names AM5 and AM7) and entered as AM7 in the
index: Part 7 §1.2 and §1.3, with §2 telling how it came about; Part 1 (§3, §8) and Part 5A (§3,
thread T22) were brought into line. Six files carry amendments; AM5 and AM7 are in the same one.

---

## 4. The record template

**The A5 record is the model.** Read its three parts in full before writing a new record, and copy
its header, wording conventions and table layouts.

- **Files.** Standard: three parts — `_1_RECORD.md` (§0–§6), `_2_DECISIONS_RERUN.md` (§7–§12),
  `_3_EVIDENCE.md` (appendices). Keep each file under about 44 KB; split a large chat further (A2
  has five parts). A short document-maintenance chat can be a single file (A1x). Name:
  `chat_docs/RETRACERX_CHATDOC_<step>_<Short_Title>_<n>_<PART>.md`. A five-part layout that
  worked (A6, A7): `_1_RECORD` (§0–§6), `_2_DECISIONS_PROBLEMS` (§7–§9), `_3_RERUN_GAPS` (§10–§12),
  `_4_EVIDENCE_DECISIONS_OUTPUT` (App. A, C, D), `_5_EVIDENCE_CHAT_TEXTS` (App. E). The check
  script needs §3, §4 and the heading of §5 in the `_1_` file.
- **A document-maintenance chat whose product is not a project doc (A8x).** Rules 5 and 9 were
  applied to the one text the chat wrote like this: reprint (a) what exists only in the chat and
  (b) decision content (decision rows, closed items, contracts, errata, corrections); map, with
  line numbers, the blocks that stand word for word in a project doc (fact tables, inventory,
  failure-log and changelog rows). The split was made by a script comparison with the project doc.
  The record took the standard three parts although the chat has two turns. In such a record a
  step table inside §4 must not begin its rows with a number range, or the check script counts
  them as turns (A8x labels its rows c1, c2, …).
- **How the A8 record chose what to reprint** (five-part layout, 136 KB for 22 turns). App. A:
  the how-to's decision section; the query that defines the measured quantity; listings of what
  the JSON files hold, made from the script text; and the decision blocks of a status update that
  the chat wrote as a file (128 of 218 lines — the rest stands word for word in a project doc).
  App. E: five of the eleven replies, the ones that hold something no file holds; the other six are
  summarised and quoted in the turn log, and their commands are in App. D. Scripts that exist only
  as code blocks inside a how-to are treated as scripts: described, not reprinted.
- **A twelve-part layout for a long build chat** (Phase B: 142 turns, 382 KB): `_1_RECORD`
  (§0–§4, with the heading of §5 and a pointer at its foot, for the check script),
  `_2_DELIVERABLES` (§5), `_3_RESULTS_DECISIONS` (§6–§7), `_4_PROBLEMS_OPEN` (§8–§9),
  `_5_RERUN_GAPS` (§10–§12), `_6_EVIDENCE_DECISIONS` (App. A), `_7_` and `_8_EVIDENCE_OUTPUT_n`
  (App. C), `_9_EVIDENCE_COMMANDS` (App. D), `_10_` to `_12_EVIDENCE_CHAT_TEXTS_n` (App. E).
  App. E took 30 of 71 replies. App. D holds the code blocks of the replies, cut out by script,
  each with the paste that shows it ran. The status document written inside the chat was not
  transcribed: it is mapped in §5.2 after a comparison of the chat's text with the project copy by
  headings, row counts and thirteen passages. Failures carry the record's own labels F1… beside
  the status document's IDs, because that document logs fewer of them.
- **A fifteen-part layout for a longer build chat** (Phase C: 221 turns, 574 KB): five analysis
  parts — `_1_RECORD` (§0–§4 and the heading of §5), `_2_DELIVERABLES` (§5),
  `_3_RESULTS_DECISIONS` (§6–§7), `_4_PROBLEMS` (§8), `_5_OPEN_RERUN_GAPS` (§9–§12) — and ten
  evidence parts: `_6_EVIDENCE_DECISIONS` (App. A and D), `_7_` and `_8_EVIDENCE_OUTPUT_n`
  (App. C), `_9_` to `_15_EVIDENCE_CHAT_TEXTS_n` (App. E, 107 texts). Part 1 is 54 KB: with 110
  user messages, §3.2 and §4 alone pass the convention, and the check script wants them in one
  file. App. A holds the prompt texts and the decision content of the addendum; the status
  document and the write-up report are mapped (rule 9). Failures are numbered F1… and the
  documenter's observations O1… in turn order (119 of them), so that other sections cite them.
- **The Phase D record** (136 turns, 388 KB, twelve parts): the five analysis parts as for
  Phase C; `_6_EVIDENCE_DECISIONS` (App. A and D), `_7_EVIDENCE_OUTPUT` (App. C, 34 pastes),
  `_8_` to `_12_EVIDENCE_CHAT_TEXTS_n` (App. E, 64 of the 68 replies). The status document was
  written in the chat as three files (a base and two extensions) that the owner merged offline.
  The base was transcribed in full and compared with the project copy by script; the extensions
  were read side by side with it and checked by typed passages; App. A reprints only the passages
  the project copy no longer holds. Convention chosen there and told to the owner: short code that
  a reply gave for editing a script by hand, and terminal commands, stay inside the reproduced
  replies (for most hand edits they are the only record); whole scripts and whole functions are
  left out with a bracket line. The observation numbers (O1–O82) were fixed in a file of their
  own before the first analysis part cited one.
- **The Phase E record** (94 turns, 389 KB, twelve parts): the five analysis parts as for
  Phase C; `_6_EVIDENCE_DECISIONS` (App. A, eight items, and App. D as one table of twelve rows
  d1–d12), `_7_` and `_8_EVIDENCE_OUTPUT_n` (App. C, 21 pastes), `_9_` to
  `_12_EVIDENCE_CHAT_TEXTS_n` (App. E, all 47 replies). With no status document (rule 16) every
  label is the record's own: decisions DE1–DE23, failures F1–F7, observations O1–O70, hand-offs
  C1–C11, reconciliation rows R1–R20. The two documents the chat wrote, a report and a README,
  were transcribed in full as working copies, mapped section by section in §5.2 — the report's
  later edits labelled RE1–RE7 — and only their decision passages reprinted, cut out of the
  working copies with `@@BETWEEN`. A §7.4 was added: the criteria table as the chat classified
  it. All labels, with the notes file and block of every appendix item, were fixed in one file
  before the analysis parts were written, and a generator script held the titles and lead-ins of
  App. C and E and wrote the skeletons.
- **Header of Part 1:** "What this is", the parts table, "Rules this record follows (agreed with
  the project owner, 2026-11-17)".
- **Sections:** §0 reading guide (evidence tags, jargon table) · §1 identity · §2 outcome in brief ·
  §3 inputs (3.1 files supplied, 3.2 every user message word for word with pastes referred to
  App. C, 3.3 inherited state) · §4 turn log (one row per exchange) · §5 deliverables (5.1 scripts
  and generated files, 5.2 documents mapped, 5.3 superseded within the chat) · §6 measured results ·
  §7 decisions (7.1 frozen, with the status document's D-numbers, rationale, alternatives, decided
  by, later status; 7.2 design choices; 7.3 hand-offs C1…) · §8 problems (8.1 failures with the
  status document's IDs, 8.2 step-by-step investigation, 8.3 statements the chat corrected,
  8.4 operational confusions, 8.5 documenter's observations [I], 8.6 errata numbering) · §9 open
  items with later status · §10 re-run recipe (10.1 prerequisites, 10.2 steps with expected output,
  10.3 checkpoints, 10.4 if a step stops, 10.5 traps handled, 10.6 later-status notes, 10.7 time
  and resources) · §11 enhancement hooks · §12 gaps and reconciliation (12.1 coverage ledger,
  12.2 not recoverable, 12.3 reconciliation R1… against project docs and earlier records,
  12.4 how checked).
- **Appendices:** A decision files and decision content · C pasted terminal output · D one-off
  commands · E texts that exist only as chat messages. There is no Appendix B.
- **Evidence tags:** [V] visible in the transcript · [I] the documenter's inference, re-computation
  or check · [U] not recoverable from the transcript. Inside quoted project material the project's
  own [V]/[I]/[U] (verified / inferred / unverified) keep their meaning.

---

## 5. Working method

1. Read the handover (this file), then the three parts of the A5 record.
2. On go: read the whole chat with the conversation tool, page by page. Write notes to a working
   file on disk after every page (turn by turn: what the user sent, what the reply did, every edit
   to every script, exact quotes worth keeping). Copy pasted outputs, decision texts, one-off
   commands and chat-only texts into draft files as they are read. Notes on disk survive a
   compression of the chat history; memory of a page does not. Copy into the notes every phrase
   that may later be quoted, including one-line remarks between two tool calls of a reply and
   sentences of a how-to: a phrase quoted from memory of a page has to be looked up again (§6).
3. Look up later status with targeted project searches (not whole-document reads):
   `RETRACERX_PHASE_A_STATUS_COMPLETED.md` (end of A8), the B, C and D status documents,
   `ReTraceRx_PhaseA_Data_Foundations_HowTo_v2.md`, and the earlier records in `chat_docs/`.
   There is no Phase E status document in the project. For exact wording, search the read-only
   copies under `/mnt/project/` (§6).
4. Write the parts. Put a phrase in quotation marks only if it is word for word in the notes or on
   screen; otherwise paraphrase without quotation marks. The evidence parts (pastes, decision
   texts, chat texts) can be assembled from the notes by script instead of retyped (§9.1).
5. Run the check script (§8) and, if wanted, the quote check (§9.2). Fix. Save each part to the
   project with `present_to_user` set.
6. Update §3 of this handover (and §2, §6, §7 where something was learned or decided). Edit a
   copy of this file with the Edit tool only, so that the scripts in §8 and §9 are not retyped.
7. Report briefly (jargon defined at first use; lead with what was saved; list the observations
   that matter), name the next chat, wait for go.

---

## 6. Tool mechanics and pitfalls already met

- **Reading a chat:** `read_conversation(conversation_id, page_token="t<N>", max_turns=…)` opens at
  turn N; follow `next_page_token`. Pages are size-limited, so a long turn may come alone. Tool
  calls inside a turn arrive with markup escapes (`&lt;`, `&gt;`, `&amp;`) — convert them back and
  check the finished files for leftovers.
- **Saving to the project from a file:** `project_write` with `local_path` is refused if the file
  was changed by a shell command or a script after the last Write, Edit or full Read. Remedy: Read
  the file in full (`allow_large: true`) — which doubles as proofreading — then change it only with
  the Edit tool, then save. A partial Read is not enough.
- **Escape sequences in pasted text:** typing a sequence such as backslash-u-2014 into the Write or
  Edit tool turns it into the character itself. Where a paste contains such sequences, write a
  placeholder, replace it with a short script, then Read the file in full before saving.
- **The workspace is not shared between chat sessions.** The check script and working notes of the
  earlier session are gone; recreate the script from §8 and start fresh notes per chat.
- **Sizes:** about 44 KB per file has worked; plan the split before writing.
- **Section references to other documents** (the status document's or the known-issues document's
  own § numbers) are reported by the check script as unknown sections. That is expected; check
  that each such number really belongs to the other document. The same happens with a reference
  to another record's appendix ("A3 record App. C18"); write "(its appendix C18)" instead.
- **Confirmed in the second session:** the first `read_conversation` call takes no `page_token`
  and opens at turn 0; its header gives `total_turns`; the next pages are `t1`, `t2`, … as
  described above.
- **A read-only copy of the project docs is in the workspace** at `/mnt/project/` from the start
  of a session, with the slash of a doc path turned into an underscore
  (`chat_docs__HANDOVER_DOCUMENTATION_TASK.md`). It is a snapshot taken at the start of each of
  the owner's messages: docs saved while answering one message appear in it only from the next
  message on. Use it to cut the scripts out of this file and for exact-text searches in
  the status documents and earlier records; read and save through the project tool as before.
- **A copy for editing this file** must sit under the working directory or under
  `/mnt/user-data/outputs/` to be saved with `local_path`; after copying it by shell command,
  Read it in full before the first Edit.
- **Turn count is a poor guide to size.** The 18-turn A6 chat needed five parts: four scripts,
  a how-to, a 20-edit status update and seven long replies. Estimate from the content.
- **After a compression of the chat history** the save tool no longer knows which files were
  written or read: `project_write` with `local_path` is refused even for an unchanged file written
  before the compression. Read each such file in full again. The same applies after a quick fix by
  script — make fixes to finished parts with the Edit tool only.
- **Replacing a doc that is already in the project** (this file, after every record): the save is
  also refused unless the conversation holds a `project_read` of the doc's current text. After a
  compression, call `project_read` on the path again — it prints the whole doc — then make one
  more Edit to the working copy and save.
- **Looking a phrase up again in a chat:** `conversation_search` with `within_conversation_id`
  set to the chat's ID finds the passage (used for five quotations of the A7 record that the notes
  did not hold). Each hit returns a long excerpt, so it is dearer than a note taken while reading.
  Add what was verified to a notes file so that the quote check passes on a re-run.
- **A replacement call that failed inside a chat and was redone** leaves two versions of the same
  text in the transcript. A search inside the chat can return either. Before treating a difference
  from the notes as a transcription slip, check which call went through (A7, turn 21).
- **One large chat per session.** A6 and A7 together filled the second session's working memory
  once. The notes, the skeleton files of the evidence parts and the parts already written, all on
  disk, carried the A7 record across the compression; plan for that, and suggest a new session to
  the owner before starting a large chat late in a session.
- **Backslash sequences other than the backslash-u form are stored as typed.** A test with the
  Write tool: backslash-t, backslash-n, backslash-@ and backslash-pipe arrive in the file
  unchanged; only backslash-u-2014 turns into the character. So a paste with tab or newline
  escapes needs no placeholder.
- **Placing a chat in time:** `project_info` lists the creation stamp of every project doc, and
  `recent_chats` with `after` and `before` lists the chats last updated in a window. The second
  returns a long excerpt of every chat it lists, so use a narrow window. The A8 chat was not
  among the chats last updated between 2026-07-25 and 2026-07-30.
- **A transcribed document can be checked against a project doc by script.** For A8x the appended
  text was compared line by line with `RETRACERX_PHASE_A_STATUS_COMPLETED.md`: identical lines
  confirm the transcription, and the lines that differ show what the chat itself wrote.
- **Splitting a finished part by script** (A8x: one file cut into Parts 1 and 2 when it came out
  at 48 KB) counts as a change by script: Read both pieces in full before any Edit or save.
- **A long pause inside a session** (between A8x and A8): the earlier tool results were no longer
  shown, but the workspace, the scripts and the notes were intact, and the Edit tool still accepted
  the working copy of this file. Parts written with the Write tool were saved without a new Read;
  parts assembled by script needed a full Read first, as before. Replacing this file in the project
  worked without a new `project_read`: the session had itself written the version it replaced.
- **This file has passed the 44 KB convention** (about 55 KB after the Phase D update, about
  66 KB after the Phase E update, which added the rules for the index and its work list). "Done"
  rows of §7 are cut to one line each with a pointer to the record; do the same for every further
  "done" row, and drop a pitfall when a later bullet repeats it. For the Phase D update the
  answered rows were replaced whole by a short script that finds each row by its opening words
  (retyping a long row as the old text of an Edit invites a mismatch); §8 and §9 were then
  compared with the project copy and found identical, and the file was Read in full before saving.
- **Notes that worked for A8:** one notes file per page read, plus per-page evidence files
  (`ev_*.md`) holding every paste, reply and decision text in fenced blocks; the skeletons name
  them with `@@BLOCK`. Replies that contain code blocks go into four-backtick blocks. Two derived
  files were made by script, not by typing: the command blocks cut out of the transcribed replies,
  and a long document cut into the pieces to be reprinted.
- **A document written inside a chat can be placed by script.** The status update of the A8 chat
  was transcribed whole and compared line by line with the A8x transcription and with the project
  doc: the differences show which later version was made from which.
- **Shell details:** `grep -o` with a pattern like `.{0,200}` can fail with "exceeds complexity
  limits"; a few lines of Python that print the text around a fixed string are safer. A chain of
  commands joined by `&&` stops at the first `grep` without a hit; join look-ups with `;`.
- **A blockquote in a transcribed text breaks a quotation across lines**: the quote check sees the
  `>` at the start of the next line. Quote a piece that sits on one line.
- **Fourth session (Phase B):** everything above behaved as described. The set-up reading and the
  whole record fit into one session, with a compression of the chat history after Parts 1–4 were
  written. What carried the work across it: the notes and evidence files per page, and a summary
  that named, for every appendix item, the notes file and the block it comes from. After the
  compression every part had to be Read in full before saving — also the one written with the
  Write tool just before it. The owner was advised to start Phase C in a new session.
- **Before writing skeletons, print an index of the outer fenced blocks** of every evidence file
  (file, number, size, first line) with a few lines of Python: a heading such as "block 3" in the
  notes need not be the third fence of the file.
- **Lead-ins in the evidence parts are claims too.** Check each against the notes or the paste it
  names (which command ran, which run a paste belongs to, which failure number); fifteen were
  corrected in the Phase B parts before saving.
- **The quote check is case-sensitive:** a quotation that opens a sentence with a capital letter
  the source does not have is reported. Quote as in the source.
- **A line in square brackets inside a reproduced reply** marks what was left out there (a tool
  call, a file, commands). Say so at the head of the appendix.
- **The check script lists `_10_` before `_1_`;** harmless.
- **Fifth session (Phase C):** the tools behaved as described, with one difference in the save
  rule. A part Read in full just before a compression was saved after it without a new Read; a
  part Read in full just before a break in the session (the session was resumed) was refused
  until it was Read again. So do not tie the rule to compressions: Read a part and save it in one
  uninterrupted stretch, one part at a time, and Read again whenever a save is refused.
- **Session load so far:** the set-up reading with A8x and A8 fit one session; Phase B (142
  turns) took one session with one compression; Phase C (221 turns, 62 pages to read) took one
  session with several; Phase D (136 turns) took one session with a compression and an
  interruption; Phase E (94 turns, 41 pages to read) took one session with more than one
  compression and a long pause. Start the index in a new session.
- **Writing the analysis parts of a long chat (Phase C).** While the notes were re-read in
  chunks, each finding went as one line into a bucket file per section (turn log, deliverables,
  results, decisions, problems, open items, re-run, gaps); short scripts composed the tables from
  the buckets, and skeletons with include lines joined them. The appendix labels were fixed in
  one table (notes file, block, label, title) before any analysis part cited them: dropping or
  moving an item later renumbers all that follow. A part corrected with the Edit tool after
  assembly must not be assembled again — its skeleton does not hold the correction.
- **A summary written at a compression should carry**, besides the plan, the save state of every
  part, the names of the generator scripts, and which parts were corrected after assembly.
- **Sixth session (Phase D):** the tools behaved as described, with these additions. (1) A page
  of `read_conversation` ends with a `<truncated/>` mark when more follows; the first call
  returned turns 0–2. (2) The save rule after an interruption: when the owner's "continue"
  followed an interrupted reply, every part had to be Read in full immediately before its save —
  also parts Read in full earlier in the same stretch of context. A part written with the Write
  tool after the interruption was saved without a Read; Edits made after the Read did not break
  it. Twelve parts were saved by Read, save, next. Keep a line per saved part in the plan notes.
  (3) In `/mnt/project/` a record is `chat_docs_<name>` with one underscore; only this file has
  two, because its name begins with one. (4) The quote check takes as its corpus every `*.md` of
  the notes folder except `skel_*`, plus the project docs: a gloss of one's own in double
  quotation marks is reported, so keep double quotation marks for quotations.
- **Project knowledge size:** `project_info` gave a knowledge size of 814,968 of 2,000,000
  before the Phase D record and 939,443 after it and this update. The counter is not bytes one
  for one: the record's twelve files are 388 KB. Before the Phase E record it stood at 939,480
  and after that record's twelve files (389 KB) at 1,060,625, with 95 docs in the project. Replacing
  this file by a version 11 KB longer raised it to 1,063,712: a doc saved again seems to count
  by its growth only, not twice (one observation). About 936,000 is left for the index and for
  the parts saved again under rule 13.
- **A question the notes cannot answer** (does any script read a certain file?) is cheaper to
  settle with one `conversation_search` inside the chat than by re-reading notes; done once for
  the Phase D record and named in its §12.4.
- **Seventh session (Phase E):** the tools behaved as described, with these additions.
  (1) The shell keeps the directory of the last `cd` from one command to the next, and the
  session's working directory is reported as moved with it (a `cd` to a folder outside the
  workspace is undone instead). Whether a `local_path` outside the moved directory is still
  accepted was not tested: give full paths, and end a command that used `cd` back in
  `/home/claude`.
  (2) An exact-text search of `/mnt/project/` once reported no hit for a passage that a second
  search found. Treat a miss as unproven until it is repeated with a shorter piece of the text.
  (3) The first `read_conversation` call returned turn 0 alone.
  (4) The save rule: a partial Read is refused with "Read the whole file at local_path first
  (again, if you read, wrote or edited it earlier in this chat), or pass its text as content."
  Parts written with the Write tool before a compression still took Edits but had to be Read in
  full before saving. A part changed by script (a label renamed in two parts) had to be Read in
  full again; make such fixes with the Edit tool after the Read. A part saved earlier in the
  session was replaced after an Edit without a `project_read`.
  (5) Two series of labels must not share a letter: the report's edits were first R1–R7, like
  the reconciliation rows, and became RE1–RE7.
  (6) The quote check skips pieces under 14 characters; the short quotations were checked with a
  few lines of Python. The titles and lead-ins of all appendix headings were compared with the
  notes by script.
  (7) A summary sentence of one's own is a claim about the chat like any other: several in the
  analysis parts (what a reply covered, in how many places a sentence recurs, how many runs
  failed, how many files were written) were found wrong against the transcriptions and
  rewritten before saving. Count by script, not from memory.
  (8) After the long pause the workspace, the notes and the written parts were intact.
- **Eighth session (the index):** the tools behaved as described, with these additions.
  (1) **One Read returns about 61 KB** (61,038 and 61,667 bytes in two cases); a longer file
  comes back as a partial view and cannot be saved with `local_path`. Files of 53.7 and 54.0 KB
  were read whole. Plan every file under about 55 KB; a part that comes out larger must be split
  by script and each piece Read whole. This file, at 66 KB, could no longer be read whole, which
  is why §7 was closed and cut in this update (the owner was told first, rule 14, and agreed).
  (2) After a `project_read` of a doc, the save went through without the further Edit named
  above. A doc first saved in this session was replaced after an Edit without a Read and without
  a `project_read`.
  (3) A file written with the Write tool and then changed only with the Edit tool was saved
  without a Read. A file put together by script with placeholders, Read whole once and then
  filled in with the Edit tool, also saved.
  (4) `/mnt/project/` showed the six amended parts in their old form for the rest of the
  owner's message. The index's lists were therefore cut from a copy of the snapshot with the
  six amended files laid over it; a first cut made before the amendments had to be repeated.
  (5) What worked for the index: every numbered section of every record cut into a file of its
  own by script; reading notes per record; the long lists (decision tables, §9, §11, §8.1, the
  status documents' errata) put into the index by script, not retyped; the text written for the
  index kept in files of its own (3A, 4, 5A, 6A) so that they needed no Read; counts and
  coverage by script (each of the 237 ideas cited once; every "Part n §m" reference resolved).
  (6) The quote check also reports a column name or a gloss of one's own in double quotation
  marks; the check script's last step fails on the index, as agreed.
  (7) Knowledge size after the index: 1,201,618 of 2,000,000, with 107 docs.
  (8) The session's chat history was compressed once, after the amendments and before the index
  was written, and a second time before AM7 was entered in the index; the notes and the cut
  section files carried the work across.
  (9) The owner's answers to the two questions left after the index: "Keep only the smaller
  version. It is unlikely that I will need more documentation, but happy to keep a copy just in
  case." and "Amend the same way." So this file is kept in its smaller form only, and AM7 was
  applied (§3).
  (10) After a new message of the owner, replacing a doc needed both a `project_read` of its
  path and a fresh whole Read of the local file, also for docs first saved earlier in the same
  session.

---

## 7. Threads — closed at the index

Until the index was written this section held a table of points that earlier records had left
for later chats, and a work list for the index. No chat remains and the index is written, so the
table is closed. Its rows were cut in the eighth session, partly because this file had grown
past what the tools can read in one step (§6); every row is carried by the index or by a record:

| what the rows held | where it is now |
|---|---|
| Points one record left open and what later records found | Index Part 5 §3, threads T1 to T34, each with the records and sections that answer it |
| The numbering of labels across phases | Index Part 1 §8 |
| The three set-ups of the database container; the one-off for `b3_rel_types.json`; the two periods of Phase D; the hand edits on the box; the two start paths of Phase E | Index Part 4 §3, §5, §6 |
| Claims of the status documents, the guides, the report and the README to set against the records | Index Part 3 §3 |
| Material for the enhancement list | Index Part 6 |
| The amendments to earlier records | Index Part 7 §1 (AM1 to AM7); how the seventh came about: Part 7 §2 and §3 above |

Two points of the old table that the index does not carry as items of their own:

- **The Polars warning about `empty_as_null`** comes from `explode`, not from `json_path_match`
  (tested for the A4 record). The chats misattributed it at A6 and three times at A7; it did not
  appear from A8 on (A4 record §8.5 #1; A5 §8.5 #5; A6 §8.5 #14; A7 §8.5 #9). The index lists
  only the remedy (Part 6 §2, theme 28).
- **The Phase A status document's §2 was never amended** for the later set-ups of the database
  container (Phase B record §12.3 R7).

---

## 8. The check script

Save as `/home/claude/checks/check_rec.py` and run as
`python3 /home/claude/checks/check_rec.py <filename-prefix> <number-of-turns>`, for example
`python3 /home/claude/checks/check_rec.py RETRACERX_CHATDOC_A6_ 40`. It expects the record's files
in `/mnt/user-data/outputs/`. It reports: file sizes; balance of code fences; tables whose rows
have differing column counts; leftover markup escapes; § references that match no heading; `App.`
references that match no appendix heading; the number of user-message rows in §3.2; turns missing
from the turn log in §4. It assumes a multi-part record with a `_1_` file.

Recreate it by cutting the fenced block out of this file with a short script, not by retyping it,
and confirm that it compiles before the first use.

````python
import re, sys
from pathlib import Path
base = Path("/mnt/user-data/outputs")
prefix, nturns = sys.argv[1], int(sys.argv[2])
names = sorted(p.name for p in base.glob(prefix + "*"))
allsecs=set(); texts={}
for name in names:
    t=(base/name).read_text(); texts[name]=t
    lines=t.split("\n"); fence=None; hdr=None; bad=0; nf=0
    for n,l in enumerate(lines,1):
        m=re.match(r"^(`{3,})",l)
        if m:
            ticks=len(m.group(1))
            if fence is None: fence=ticks; nf+=1
            elif ticks>=fence: fence=None
            hdr=None; continue
        if fence: continue
        if l.startswith("|"):
            c=len(re.split(r"(?<!\\)\|",l))
            if hdr is None: hdr=(n,c)
            elif c!=hdr[1]:
                bad+=1; print(f"  {name}: TABLE MISMATCH line {n}: {c} vs {hdr[1]} :: {l[:110]}")
        else: hdr=None
    secs=set(re.findall(r"^## (\d+)\.",t,flags=re.M))|set(re.findall(r"^### (\d+\.\d+) ",t,flags=re.M))
    allsecs|=secs
    print(f"{name}: {len(t.encode())} bytes, {len(lines)} lines, fences {nf} {'OK' if fence is None else 'UNBALANCED'}, table problems {bad}, entities {re.findall(r'&(?:lt|gt|amp|quot|#\d+);',t)[:4]}, tabs {t.count(chr(9))}")
for name,t in texts.items():
    # ignore refs inside fenced blocks
    body=re.sub(r"(?ms)^(`{3,}).*?^\1`*\s*$","",t)
    refs=set(re.findall(r"§(\d+(?:\.\d+)?)",body))
    miss=sorted(refs-allsecs)
    if miss: print("  § refs not among this record's sections in",name,":",miss)
apph=set()
for name,t in texts.items():
    apph|=set(re.findall(r"^### ([ACDE]\d+) —",t,flags=re.M))
print("appendix headings:",sorted(apph,key=lambda s:(s[0],int(s[1:]))))
for name,t in texts.items():
    refs=set()
    for m in re.finditer(r"App\. ([ACDE])(\d+)(?:[–-]([ACDE]?)(\d+))?((?:, [ACDE]?\d+)*)",t):
        L=m.group(1); a=int(m.group(2)); refs.add(f"{L}{a}")
        if m.group(4):
            for k in range(a,int(m.group(4))+1): refs.add(f"{L}{k}")
        for x in re.findall(r", ([ACDE]?)(\d+)",m.group(5) or ""):
            refs.add(f"{x[0] or L}{x[1]}")
    miss=sorted(refs-apph)
    if miss: print("  unresolved App refs in",name,":",miss)
t1=texts[[n for n in names if "_1_" in n][0]]
i=t1.index("### 3.2"); j=t1.index("### 3.3")
rows=re.findall(r"^\| (\d+) \|",t1[i:j],flags=re.M)
print("user message rows:",len(rows),[int(r) for r in rows])
i=t1.index("## 4. Turn log"); j=t1.index("## 5.")
tl=re.findall(r"^\| (\d+)–(\d+) \|",t1[i:j],flags=re.M)
cov=set()
for a,b in tl: cov|=set(range(int(a),int(b)+1))
print("turn-log rows:",len(tl),"turns covered:",len(cov),"missing:",sorted(set(range(nturns))-cov))
````

---

## 9. Two optional helper scripts

Written for the A6 record; neither is required. Cut each out of this file the same way as the
check script: each is the four-backtick block under its own heading (the check script is the first
such block after the §8 heading). Save them next to the check script.

### 9.1 `assemble.py` — build the evidence parts from the notes without retyping

While reading a chat, save every paste, snippet, decision text and reply text that will be
reproduced into a notes file, inside a fenced block, with the markup escapes already converted.
Write the evidence part as a skeleton: ordinary text, with a line of the form
`@@BLOCK <notes file> <n>@@` where the inside of the n-th fenced block of that file should go, or
`@@BETWEEN <notes file> <<<start>>> <<<end>>>@@` for the lines from the one starting with `start`
up to the one starting with `end` (`EOF` for the end of the file). Run
`python3 -I assemble.py <notes dir> <skeleton> <output file>`. Then Read the output in full and
change it only with the Edit tool (§6). A reply that itself contains three-backtick blocks goes
into a four-backtick block, in the notes and in the skeleton.

````python
# Assembles a record part from a skeleton: replaces include directives with text cut from
# the working notes, so that word-for-word material is not retyped.
#   @@BLOCK <file> <n>@@                      -> inside of the n-th fenced block of <file>
#   @@BETWEEN <file> <<<start>>> <<<end>>>@@  -> lines from the first line that starts with
#                                                <start>, up to (not including) the next line
#                                                that starts with <end>; <end> may be EOF
# usage: assemble.py <notes_dir> <skeleton> <output>
import re, sys
from pathlib import Path

notes_dir, skel, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])

def fenced_blocks(text):
    blocks, cur, fence = [], None, None
    for line in text.split("\n"):
        m = re.match(r"^(`{3,})", line)
        if m:
            ticks = len(m.group(1))
            if fence is None:
                fence, cur = ticks, []
                continue
            if ticks >= fence:
                blocks.append(cur); fence, cur = None, None
                continue
        if fence is not None:
            cur.append(line)
    if fence is not None:
        sys.exit("unbalanced fence in a notes file")
    return blocks

def strip_blank(lines):
    while lines and not lines[0].strip(): lines = lines[1:]
    while lines and not lines[-1].strip(): lines = lines[:-1]
    return lines

def between(text, start, end):
    lines = text.split("\n")
    starts = [i for i, l in enumerate(lines) if l.startswith(start)]
    if len(starts) != 1:
        sys.exit(f"start marker matches {len(starts)} lines: {start!r}")
    i = starts[0]
    if end == "EOF":
        j = len(lines)
    else:
        js = [k for k in range(i + 1, len(lines)) if lines[k].startswith(end)]
        if not js:
            sys.exit(f"end marker not found after start: {end!r}")
        j = js[0]
    return strip_blank(lines[i:j])

result, n_inc = [], 0
for line in skel.read_text(encoding="utf-8").split("\n"):
    m = re.fullmatch(r"@@BLOCK (\S+) (\d+)@@", line)
    if m:
        blocks = fenced_blocks((notes_dir / m.group(1)).read_text(encoding="utf-8"))
        n = int(m.group(2))
        if n > len(blocks):
            sys.exit(f"{m.group(1)} has only {len(blocks)} fenced blocks")
        result.extend(strip_blank(blocks[n - 1])); n_inc += 1
        continue
    m = re.fullmatch(r"@@BETWEEN (\S+) <<<(.*?)>>> <<<(.*?)>>>@@", line)
    if m:
        text = (notes_dir / m.group(1)).read_text(encoding="utf-8")
        result.extend(between(text, m.group(2), m.group(3))); n_inc += 1
        continue
    if "@@" in line:
        sys.exit(f"unparsed directive: {line!r}")
    result.append(line)

text = "\n".join(result)
out.write_text(text, encoding="utf-8")
print(f"{out.name}: {n_inc} includes, {len(text.encode())} bytes, {text.count(chr(10)) + 1} lines")
````

### 9.2 `check_quotes.py` — is every quoted phrase word for word?

Looks at every phrase in double quotation marks outside the fenced blocks of the given parts and
reports those that do not occur word for word in the notes or in the project documents. Emphasis
marks, backticks and line breaks are ignored; a quotation with an elision is checked piece by
piece; pieces under 14 characters are skipped. Run
`python3 -I check_quotes.py <notes dir> /mnt/project <part file> [<part file> …]`. It cannot tell
a transcription from a paraphrase inside the notes, and quotation marks nested inside a quotation
give false alarms; look at each report.

````python
# Checks that text placed in double quotation marks in the record's analysis parts occurs
# word for word in the working notes (transcriptions of the chat) or in the project documents.
# Markdown emphasis, backticks and runs of whitespace are ignored on both sides.
# usage: check_quotes.py <notes_dir> <project_dir> <part> [<part> ...]
import re, sys
from pathlib import Path

def norm(s):
    s = s.replace("**", "").replace("*", "").replace("`", "").replace("~~", "")
    s = s.replace("\\|", "|")
    return re.sub(r"\s+", " ", s).strip()

corpus = ""
for d in sys.argv[1:3]:
    for p in sorted(Path(d).glob("*.md")):
        if p.name.startswith("skel_"):
            continue
        corpus += "\n" + p.read_text(encoding="utf-8")
corpus = norm(corpus)

for part in sys.argv[3:]:
    text = Path(part).read_text(encoding="utf-8")
    text = re.sub(r"(?ms)^(`{3,}).*?^\1`*\s*$", "", text)   # skip fenced blocks
    missing, n = [], 0
    for ln, line in enumerate(re.split(r"\n\s*\n", text), 1):   # paragraph by paragraph
        segs = line.replace("\n", " ").split('"')
        for i in range(1, len(segs), 2):
            for piece in re.split(r"…|\.\.\.", segs[i]):
                q = norm(piece)
                if len(q) < 14:
                    continue
                n += 1
                if q not in corpus and q.rstrip(".,;:") not in corpus:
                    missing.append((ln, q))
    print(f"{Path(part).name}: {n} quoted pieces checked, {len(missing)} not found")
    for ln, q in missing:
        print(f"   paragraph {ln}: {q[:150]}")
````
