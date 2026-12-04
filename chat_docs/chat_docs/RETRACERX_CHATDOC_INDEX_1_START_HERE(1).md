# ReTraceRx — Index to the conversation records — Part 1 of 7: start here

**What this is.** The first document a new reader of the `retracerx` project should open. The
project was built in fifteen chat conversations; each has a written record under `chat_docs/`.
This index ties the fifteen records together: what the project is, what each chat did, in what
order, what depends on what, and — in the later parts — every decision, every correction, the
order of commands for a complete re-run, everything left open and every idea for the next round.

**Nobody needs to have read anything else first.** Every special word is explained where it first
appears and again in the glossary (§10). Every statement points to the record and section it comes
from, so it can be checked.

**The index is in seven parts and twelve files.** Four parts are too long for one file and are
split into files marked A, B, C. The section numbers of a part run through all its files, so a
pointer such as "Part 2 §9" means one place. All files are under `chat_docs/`.

| part | file | read it for |
|---|---|---|
| 1 — start here | `RETRACERX_CHATDOC_INDEX_1_START_HERE.md` (this file) | The project in one page · the documents and which to trust · how a record is laid out · the fifteen records · what each step did · the order of work · what depends on what · how the labels are numbered · the main figures · glossary |
| 2 — every decision | `RETRACERX_CHATDOC_INDEX_2A_DECISIONS_OVERVIEW_PHASE_A.md` | §1 how to read the part · §2 the twenty-one decisions that shape everything else · §3 the decisions the user made · §4 the decisions of Phase A, chat by chat |
| | `RETRACERX_CHATDOC_INDEX_2B_DECISIONS_PHASES_B_TO_E.md` | §5 to §8 the decisions of Phases B, C, D and E |
| | `RETRACERX_CHATDOC_INDEX_2C_HANDOFFS_CHOICES_NOTES.md` | §9 what each chat promised the later ones · §10 the smaller design choices · §11 notes on the status documents' registers |
| 3 — errata and failures | `RETRACERX_CHATDOC_INDEX_3A_ERRATA_FAILURES_OVERVIEW.md` | §1 how to read the part · §2 the patterns behind the failures · **§3 the statements in the project's own documents that the records found wrong** · §4 which corrections are really open |
| | `RETRACERX_CHATDOC_INDEX_3B_ERRATA_REGISTERS_FAILED_RUNS.md` | §5 every numbered correction (erratum) of the four status documents · §6 every failed run, chat by chat |
| 4 — re-run | `RETRACERX_CHATDOC_INDEX_4_RERUN_SEQUENCE.md` | One sequence for rebuilding everything on a fresh machine, with the numbers each step should print, the three set-ups of the database container, and what is in no script |
| 5 — open items | `RETRACERX_CHATDOC_INDEX_5A_OPEN_ITEMS_THREADS.md` | §1 how to read the part · §2 the open points that matter most · §3 threads T1 to T34: a point one record left open, and what later records say to it |
| | `RETRACERX_CHATDOC_INDEX_5B_OPEN_ITEMS_BY_RECORD.md` | §4 every open item, chat by chat |
| 6 — enhancements | `RETRACERX_CHATDOC_INDEX_6A_ENHANCEMENTS_BY_THEME.md` | §1 how to read the part · §2 the 237 ideas for a next round, sorted into 37 themes |
| | `RETRACERX_CHATDOC_INDEX_6B_ENHANCEMENTS_BY_RECORD.md` | §3 every idea in full, chat by chat |
| 7 — amendments, method, gaps | `RETRACERX_CHATDOC_INDEX_7_AMENDMENTS_METHOD_GAPS.md` | The seven corrections this index made to earlier records · how the index was built and checked · what it does not cover |

A reader with an hour should read this file, then Part 3 §3 and Part 5 §2.

**Rules the index follows** (agreed with the project owner, 2026-11-19):

- **Clarity to a reader with no context comes first.** The index is the entry point; the records
  are the evidence.
- **Nothing is measured here.** Every figure is carried from a record, with a pointer. Where two
  records disagree, both figures are given and the disagreement is named.
- **The long lists are complete.** One line per item, nothing dropped. Their cells are cut from
  the records by script, so the wording is the records' own.
- **The index's own conclusions are marked.** A statement that no record makes, but that follows
  from comparing records, carries the tag **[I]** (inferred).
- **Pointers have one form.** "A5 §8.5 #9" means: the record of chat A5, section 8.5, item 9.
  §4.2 below says which file of a record holds which section.
- **As of when.** The chats ran from 14 July to 20 August 2026. The records were written in
  November 2026, this index on 2026-11-19. "Later status" in this index means: as far as the
  fifteen records and the project's documents show on that day.

---

## 1. The project in one page

**What ReTraceRx is.** A system for *drug repurposing* — proposing a medicine that is already on
the market for a disease it is not yet used for. It works on a *knowledge graph*: a large network
of biomedical facts in which the nodes are things (drugs, diseases, genes, …) and the edges are
typed statements about them (for example: this drug acts on this gene). The graph used is **OptimusKG**, a
public graph of 190,531 nodes and 21,813,816 edges. Everything runs on one rented machine with one
graphics card (the records call it "the box"): the graph, the models and the data stay there.

**The system under test** is called the *grounded agent*. For a disease it (1) fetches from the
graph the short chains of edges that link the disease to candidate drugs — in this build always
disease → gene → drug — and (2) hands them to a language model, which ranks the drugs and must name
the chains it relies on. The model can only name chains that were actually fetched; that is what
"grounded" means here.

**It is compared with three simpler systems** ("baselines"):

| name in the documents | what it is |
|---|---|
| `kge` / RotatE | A *knowledge-graph embedding*: a statistical model trained on the graph's edges that gives every possible drug–disease link a score. No language model. |
| `graph_rag` | The fetched candidates in the order the retrieval step itself gives them. No language model. |
| `ungrounded_llm` | The same language model asked for drugs from memory, with no graph. |
| `mock` | A random order — the floor that chance alone reaches. |

**How it is tested.** A public list of drug–disease pairs with known trial outcomes (**repoDB**)
supplies the answers: approved pairs are *positives*, failed trials are *negatives*. A part of the
positives is set aside (the *holdout*); every direct drug–disease edge is taken out of the graph
so that the answers are not in it; each system is then asked to rank the candidate drugs for each
held-out disease, and the position of the true drug is scored.

**How the work was done.** In chat conversations between the project owner (the records say "the
user") and an AI assistant. The assistant wrote scripts and instructions in the chat; the user ran
them on the box and pasted the output back. The assistant never had access to the box. That is why
the records distinguish what a paste shows from what a reply merely says.

**The five phases:**

| phase | steps | what it produced |
|---|---|---|
| A — data foundations | A0–A8 | The machine set up; the graph downloaded and fixed to an exact version; one clean set of tables; the graph loaded into a graph database; the list of candidate drugs; the answer list; the holdout; the graph with the answers removed; the training file for the embedding model |
| D — baseline and evaluation, first run | D1–D4, D5(b), D7, D8 | The embedding model trained and scored; the shared scoring program (the "harness") |
| B — retrieval | B0–B7 | Name-to-node matching for diseases; the path search; a ranking of the fetched drugs; a fixed output format |
| C — the agent | C0–C8 | The language model served on the box; the agent; the checker of its citations; the comparison of all systems |
| D — second run | D7, D3 again | The final table of statistics over all systems |
| E — deployment and report | E0–E6, then the report | A web interface and a browser explorer on the box; then a written report instead of a dashboard |

Phase D was started *before* Phases B and C and finished after them (§6).

**What came out** — as the records have it, with the caution each record attaches:

1. **The graph already holds most of the answers.** 3,752 of the 3,969 positives that can be
   scored (94.5%) are present in the graph as "this drug is used for this disease" edges; 217 are
   not (A5 §6.3). Recovering the 94.5% would be looking the answer up. So all such edges were
   removed (79,949 edges, A7 §6), and the pairs the graph never held — **Stratum A** — are the
   honest test. Only 38, 31 and 24 such pairs can be ranked in the three ways the holdout was cut
   (D §6.3).
2. **Candidate drugs.** 1,700 marketed compounds could be matched to graph nodes (A4 §6); 1,565
   remain once the drugs with no path to any disease are dropped (A8 §6).
3. **The embedding baseline is close to chance.** On Stratum A it puts 2, 0 and 1 of the true
   drugs in its first ten (D §6.3).
4. **Retrieval reaches a minority of the true drugs.** Of the true drugs that are candidates at
   all, 19–25% are fetched at any rank; of the pairs the graph never held, none is (B §6.9, §6.10).
   The search stops at two hops; three hops timed out (B §8.2).
5. **The agent cannot be told apart from the baselines** on Stratum A on any split; on the main
   split none of the systems has the true drug in its first ten (C §6.15; D §6.8).
6. **What the agent does deliver is traceability.** No citation failed in 7,304 picks — which the
   construction guarantees (C §8.5 O96) — and in about a quarter of its picks the model
   itself says the fetched chains do not support the drug (0.23–0.26; C §6.15).
7. **Targets.** Of the criteria the user tabled in Phase E, the two recovery targets (true drug in
   the first ten for at least 30% of pairs; mean reciprocal rank of at least 0.20) were not met;
   the target on verifiable citations (at least 95%) was reported met (E §7.4).

---

## 2. The documents, and which to trust for what

On 2026-11-19 the project holds 107 documents: the 95 listed here and the 12 files of this index.

| kind | how many | file names | what it is | use it for |
|---|---|---|---|---|
| Conversation records | 88 files for 15 chats | `chat_docs/RETRACERX_CHATDOC_<step>_…` | One record per chat: what was asked, written, run and decided, as it happened, with the pasted output and with the documenter's observations | What happened and why; the evidence behind any figure; re-running a step |
| Status documents | 4 | `RETRACERX_PHASE_A_STATUS_COMPLETED.md`, and the same for `B`, `C`, `D` | The project's own statement of what is true at the end of a phase, written by the assistant inside the chats. Each holds numbered registers of decisions, errata, failures and open items | The standing rulings of a phase — read together with Parts 2 and 3 of this index, which say where the records found a status document wrong or silent |
| How-tos for Phase A | 2 | `ReTraceRx_PhaseA_Data_Foundations_HowTo(1).md` and `ReTraceRx_PhaseA_Data_Foundations_HowTo_v2.md` | Step-by-step guides. The first is the original guide with the corrections of chat A1 applied (the output of chat A1x). The second, "how-to v2", was written at the end of chat A3 | The intent of each Phase A step. **Not** a safe basis for re-running: in several steps what ran differs from the guides (Part 3 §3.5). Use Part 4 and the records' §10 |
| Handover of the documentation task | 1 | `chat_docs/_HANDOVER_DOCUMENTATION_TASK.md` | The briefing the documentation sessions passed to each other: rules, the template of a record, the check scripts, pitfalls of the tools | Only if the documentation itself is to be continued or audited |
| This index | 12 files in 7 parts | `chat_docs/RETRACERX_CHATDOC_INDEX_<part>_…` | — | Finding one's way |

**Not in the project** — a reader should not look for them here:

- **The repository** with all scripts, and the documents the chats wrote into it
  (`KNOWN_ISSUES.md`, `HOWTO_ERRATA.md`, `ReTraceRx_Report.md`, `README.md`, …). The records list
  every script with its role and history but do not reprint code (each record's §5.1).
- **The guides for Phases B, C, D and E.** They were uploaded to the chats; the records quote
  them only as far as the chats did.
- **A status document for Phase E.** None was written (E §12.3 R1).
- **The Phase B findings report and the Phase C write-up** (B §5.2, C §5.2).
- **The data and the box itself.**

**When documents disagree:**

- On *what happened in a chat*, the record wins: it quotes the transcript.
- On *a figure*, follow the pointer to the record's §6 and its appendix C, where the pasted
  output is reproduced. A figure without a paste behind it is marked **[U]** in the record.
- On *what the project decided*, the status document's register is the project's wording; Part 2
  gives each decision with who made it and what later chats did to it.
- The status documents and the how-tos contain statements the records found wrong, stale or
  unsupported. They are collected in Part 3 §3, document by document.

**The three evidence tags.** Every record marks its statements:

| tag | meaning in the records and in this index |
|---|---|
| **[V]** | Visible in the chat's transcript: output the user pasted, or text and code written in the chat |
| **[I]** | Inferred by the documenter — by reasoning, by re-computing, or by comparing documents. The chat did not say it |
| **[U]** | Not recoverable from the transcript: an attachment that was not stored, or a run whose output was never pasted |

The project's own documents use the same three letters with another meaning (*verified against
real data / inferred / unverified*). Inside quoted project text the letters keep that meaning.

---

## 3. How one record is laid out

All fifteen records have the same sections with the same numbers, so "§10.2" means the same kind
of thing everywhere.

| section | what it holds | go there when you want to know |
|---|---|---|
| §0 Reading guide | The evidence tags; the jargon of that chat | what a word means in that chat |
| §1 Identity | Chat title, link, dates, size, what it depends on and feeds | when and in what context the chat took place |
| §2 Outcome in brief | Ten to fifteen lines | what the chat achieved — **start here in any record** |
| §3 Inputs | Files the user supplied; every message of the user, word for word; the state the chat inherited | what the user actually asked |
| §4 Turn log | One row per exchange ("turn"), with pointers | the course of the chat |
| §5 Deliverables | Every script, data file and document the chat produced; what each edit changed; whether the final form ever ran | which file does what, and whether it was tested |
| §6 Measured results | The figures, each with the paste it comes from | any number |
| §7 Decisions | §7.1 decisions that were fixed, with reason, alternatives and who decided; §7.2 smaller design choices; §7.3 promises made to later steps ("hand-offs", "contracts") | why something is the way it is |
| §8 Problems and corrections | §8.1 failed runs; §8.2 the main investigations step by step; §8.3 statements the chat itself took back; §8.5 the documenter's observations; §8.6 how the chat's labels are numbered | what went wrong, and what a careful reader noticed that the chat did not |
| §9 Open and deferred items | What the chat left undone, with its later status where known | what is still to do |
| §10 Re-run recipe | §10.1 what must exist first; §10.2 the commands in order; §10.3 the figures to expect; §10.4 what to do if a step stops; §10.5 traps already solved; §10.6 what may differ on a fresh machine; §10.7 time and resources | how to repeat the step |
| §11 Enhancement hooks | Ideas for improvement, each with its origin | what to do better next time |
| §12 Gaps and reconciliation | §12.1 which turns were read; §12.2 what could not be recovered; §12.3 the chat compared with the project's documents and with earlier records, row by row (R1, R2, …); §12.4 how the record was checked | where the chat and the project's documents disagree |
| Appendix A | Files that are more decision than code, reprinted (decision files, prompt texts, register entries as first written) | the exact wording of a ruling |
| Appendix C | Terminal output exactly as the user pasted it | the evidence |
| Appendix D | One-off commands that exist in no script | commands a re-run needs and the repository lacks |
| Appendix E | Replies of the assistant that exist only as chat messages | the reasoning, in the chat's own words |

There is no Appendix B. Small differences: the two one-file records (A0, A1x) have the
documenter's observations in §8.4, not §8.5; in the A3 record §8.5 lists stale text left in the
deliverables and §8.6 the lessons the chat drew from its own failures.

**Two rules of the records that a reader must know:**

1. **A record is an image of the chat as it happened.** If a later chat corrected something, the
   record of the earlier chat still shows the earlier state. What came later appears only in
   columns headed "later status" and in §12.3.
2. **Records were frozen once saved**, with one exception made at this index: seven amendments
   were made to statements of the documenter's own that later records showed to be wrong or
   incomplete. Each was corrected in place, with the earlier wording kept beside it. Part 7 lists
   them.

---

## 4. The fifteen records

### 4.1 The chats

Thirteen chats are steps of the pipeline. Two (A1x, A8x) are short document-maintenance chats and
are named after the step they follow. The scoping chat that preceded A0 and the documentation
chats themselves are not documented, by the owner's rule.

| record | what the chat was for | chat title | conversation ID | work on the box | turns |
|---|---|---|---|---|---|
| A0 | Set up the machine: remote access, the repository, the Python environment, the graph database | "Retracerx - Data Foundations - A0" | `1c7df46c-4b71-4813-8400-6b4665869de9` | 2026-07-14 | 44 |
| A1 | Download OptimusKG and fix it to an exact version; count it; choose the graph variant | "Retracerx Data Foundations A1" | `d96701d4-c949-4f73-9382-54dfce56c292` | 2026-07-15 | 44 |
| A1x | Apply A1's corrections to the Phase A guide (documents only) | "Applying errata to RetraceRx documentation" | `a3c5feb8-0568-49bf-9155-ef05b7ce06ec` | none; done by 2026-07-22 | 2 |
| A2 | Rewrite the downloaded tables into one fixed layout; fix the two outside data sources; measure and freeze the join keys | "A2 implementation steps and code" | `545d24df-d44e-4ad4-b476-a2521fe3ef36` | date clues of 2026-07-15 and 07-17 | 107 |
| A3 | Load the graph into the graph database (Neo4j) | "A3 implementation instructions and code" | `77cce4d1-316e-4dd8-922e-4e81b252fff2` | 2026-07-23 | 90 |
| A4 | Build the list of candidate drugs from the Broad Repurposing Hub | "A4 step-by-step instructions and code" | `5689db14-3c0c-468c-8151-1b05031edaf6` | 2026-07-25 | 22 |
| A5 | Build the answer list from repoDB; measure how much of it the graph already holds | "A5 step-by-step instructions and code" | `2702afa8-d8a6-4377-9930-d866d4c54b78` | 2026-07-25 | 20 |
| A6 | Tables that translate identifiers; rules for nodes that stand for the same thing | "A6 step by step instructions with code" | `8eb6bbb2-2ba6-4750-85c7-54a5a7f5c2ca` | 2026-07-26 | 18 |
| A7 | List the edges that would give the answers away; cut and freeze the holdout; reload the graph without those edges | "A7 step-by-step instructions and code" | `936de8d2-0bd0-442c-892a-85aca8fc7e57` | 2026-07-26 (chat last updated 07:52 UTC) | 30 |
| A8 | Write the training file for the embedding model; measure which drugs can reach a disease at all | "A8 implementation instructions and setup" | `ecf521a1-337d-4278-85c6-0311cd5369b1` | 2026-07-26; turns 20–21 about 2026-08-04 | 22 |
| A8x | Append A8's results to the Phase A status document (documents only) | "Extending A7 document with A8 guidelines" | `654cabf9-5c05-4b94-a434-00b4b55672d2` | none; by 2026-07-27 04:16 UTC | 2 |
| B | Phase B: retrieval | "Phase B iter 1" | `38605334-0545-4db4-88a5-6e6f451835a5` | 2026-07-31 | 142 |
| C | Phase C: the agent and its faithfulness | "Phase C" | `869df596-7aef-4877-bcb3-33c28aa070dd` | model server 2026-08-04; chat last updated 2026-08-08 | 221 |
| D | Phase D: embedding baseline and evaluation, in two periods | "Phase D iter 1" | `9a705596-7c4b-4dba-9ce7-713b79b54ef4` | first period 2026-07-27; turns 118–135 after B and C | 136 |
| E | Phase E: deployment, demo, report | "ReTraceRx Phase E deployment instructions" | `6f32f0a5-67ab-4ca6-a29e-a64ef979524a` | 2026-08-07 and 08-08; chat last updated 2026-08-20 | 94 |

A chat's link is `https://claude.ai/chat/` followed by its conversation ID. A "turn" is one
message, the user's or the assistant's; turns are numbered from 0.

### 4.2 The files of each record, and which file holds which section

Every file name begins `chat_docs/RETRACERX_CHATDOC_` and ends `.md`. A0 and A1x are one file
each. In the others the middle of the name is the stem below, then `_<part number>_<PART NAME>`.

| record | stem | files | §0–§4 | §5 | §6 | §7 | §8 | §9 | §10–§12 | App. A | App. C | App. D | App. E |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A0 | `A0_Environment_Setup` | 1 | the one file | same | same | same | same | same | same | none | same | same | same |
| A1 | `A1_Acquire_Pin_OKG` | 3 | 1 | 1 | 1 | 2 | 2 | 2 | 2 | 3 | 3 | 3 | 3 |
| A1x | `A1x_HowTo_Errata_Merge` | 1 | the one file | same | same | same | same | same | same | none | none | none | same |
| A2 | `A2_Canonicalize` | 5 | 1 | 2 | 2 | 2 | 3 | 3 | 3 | 4 | 5 | 4 | 4 |
| A3 | `A3_Neo4j_Load` | 3 | 1 | 1 | 1 | 2 | 2 | 2 | 2 | 3 | 3 | 3 | none |
| A4 | `A4_Broad_Universe` | 3 | 1 | 1 | 1 | 2 | 2 | 2 | 2 | 3 | 3 | 3 | 3 |
| A5 | `A5_repoDB_Gold_Set` | 3 | 1 | 1 | 1 | 2 | 2 | 2 | 2 | 3 | 3 | 3 | 3 |
| A6 | `A6_Crosswalks_Collapse` | 5 | 1 | 1 | 1 | 2 | 2 | 2 | 3 | 4 | 4 | 4 | 5 |
| A7 | `A7_Leakage_Holdout` | 5 | 1 | 1 | 1 | 2 | 2 | 2 | 3 | 4 | 4 | 4 | 5 |
| A8 | `A8_KGE_Triples` | 5 | 1 | 1 | 1 | 2 | 2 | 2 | 3 | 4 | 4 | 4 | 5 |
| A8x | `A8x_Status_Extension` | 3 | 1 | 1 | 1 | 2 | 2 | 2 | 2 | 3 | 3 | 3 | 3 |
| B | `B_GraphRAG_Retrieval` | 12 | 1 | 1 and 2 | 3 | 3 | 4 | 4 | 5 | 6 | 7, 8 | 9 | 10–12 |
| C | `C_Grounded_Agent` | 15 | 1 | 1 and 2 | 3 | 3 | 4 | 5 | 5 | 6 | 7, 8 | 6 | 9–15 |
| D | `D_Baseline_Evaluation` | 12 | 1 | 1 and 2 | 3 | 3 | 4 | 5 | 5 | 6 | 7 | 6 | 8–12 |
| E | `E_Deploy_Demo_Report` | 12 | 1 | 1 and 2 | 3 | 3 | 4 | 5 | 5 | 6 | 7, 8 | 6 | 9–12 |

The numbers in the section columns are part numbers. Example: the decisions of Phase C (§7) are in
`chat_docs/RETRACERX_CHATDOC_C_Grounded_Agent_3_RESULTS_DECISIONS.md`. Each file begins with a
table of the record's parts and their full names.

---

## 5. What each step did — the pipeline in one page

Steps are given in the order of the pipeline. Each line ends with the record to open; its §2 has
the fuller summary and its §6 the figures.

**Phase A — data foundations**

- **A0 — the machine.** Remote access to one rented GPU machine; the repository cloned; a Python
  environment (`.venv-data`, Python 3.12.13); the graph database Neo4j 5.26.28 in a container
  (a packaged, isolated copy of a program) named `retracerx-neo4j`. → record A0.
- **A1 — the graph, fixed to a version.** OptimusKG release 2.0 was downloaded (41 files) and
  every file's fingerprint recorded, so that a later run gets the same bytes or stops. The guide's
  own instruction would have fixed nothing. 27 of the 41 files carry a published fingerprint that
  does not match; investigated and judged harmless. The graph was counted: 190,531 nodes,
  21,813,816 edges. The *full* graph was chosen over its largest connected part. → record A1.
- **A1x — the guide corrected.** A1's 55 corrections were written into the Phase A guide as 70
  changes. Nothing was run. → record A1x.
- **A2 — one clean set of tables.** The download was rewritten into two "canonical" tables that
  every later step reads (`canon_nodes.parquet`, `canon_edges/`), with nothing dropped. The two
  outside sources were fixed to exact files: the **Broad Repurposing Hub** (a curated list of
  drugs) and **repoDB**. The keys for matching them to the graph were measured and frozen: drugs
  by chemical-structure fingerprint (InChIKey) or DrugBank number, diseases by UMLS concept code
  (CUI). Only about half of repoDB's diseases find a node. → record A2.
- **A3 — the graph database.** The full graph was loaded into Neo4j: 190,531 nodes, 21,813,816
  relationships, 57 relationship types. A claim of the guide proved wrong on the way: the 982
  drugs outside the graph's main body do have edges. They and 185 other nodes were listed in
  `a3_lcc_excluded.parquet`. → record A3.
- **A4 — the candidate drugs.** From 2,718 marketed ("Launched") Broad compounds, 1,700 graph
  drug nodes: the *whitelist*, the only drugs any system may propose. → record A4.
- **A5 — the answer list.** repoDB gave 8,390 positive and 2,212 negative pairs; 3,969 positives
  have both drug and disease in the graph. 94.5% of those are already edges of the graph (the
  *circularity*). → record A5.
- **A6 — identifier tables and merge rules.** Two tables that translate graph nodes to outside
  identifiers; one chosen node for each of 75 groups of drug nodes with the same structure and for
  each of 21 disease codes that sit on more than one node. → record A6.
- **A7 — the holdout, and the graph without the answers.** The 79,949 edges that would give
  answers away were listed. The holdout was cut three ways (three *splits*) and frozen. Then, in
  the same chat, the graph database was reloaded without the listed edges — the step the documents
  call "A3 Step 5": 21,733,867 relationships in 50 types. → record A7.
- **A8 — the training file, and reachability.** The filtered edges were written as 21,728,106
  *triples* (head, relation, tail) for the embedding model. A graph-analysis add-on (GDS) showed
  that 135 of the 1,700 whitelist drugs have no path to any disease; they were dropped, leaving
  **1,565**. → record A8.
- **A8x — the status document extended.** A8's results appended to the Phase A status document.
  The project's status document is a different, merged version of the same content. → record A8x.

**Phase D, first period — the embedding baseline** (run before Phase B)

- **D1–D2.** Training data assembled per split; three RotatE models trained, about 11 hours in
  all. **D3.** Scored by *stratum* (class of held-out pair): A = pairs the graph never held, and
  whose drug can be reached; B = pairs the graph held; C = pairs whose drug cannot be reached.
  **D4.** A shared scoring program, the *harness*, into which any system can be plugged.
  **D5(b), D7, D8.** Separation of positives from negatives, statistics, error analysis.
  → record D, turns 0–117.

**Phase B — retrieval**

- **B0–B7.** A linker (disease name → node); a path search in Neo4j from the disease to
  whitelisted drugs, two hops deep; a ranking that mixes the embedding model's score, the number
  of independent paths and a rarity term; a fixed output format (the "contract", version 1.0);
  three tools for Phase C; an evaluation. The database container had to be re-created for another
  add-on (APOC). → record B.

**Phase C — the agent**

- **C0–C8.** The language model (Qwen 3.5-9B) run first inside the Python process, then as a
  server (vLLM); the agent, which reasons about one candidate drug at a time; a checker
  ("verifier") of its citations; the baselines without the graph; all systems run through Phase
  D's harness; a paired comparison; faithfulness over the whole holdout; abstention and
  calibration. Step C7, scoring by a domain expert, was written and never run. → record C.

**Phase D, second period** (after B and C)

- The final statistics table over all systems; D3 repeated; a check of the holdout's negatives.
  The table is known only through the replies. → record D, turns 118–135.

**Phase E — deployment and report**

- **E0–E6.** An input check, a second Python environment, a web interface (`e2_api.py`) and a
  browser explorer (`e4_ui.py`), both run on the box against the containers Phase C had left
  running; a picker of demonstration diseases. The planned two-container start-up failed on its
  only run and a dashboard was written but never shown run. **From turn 62** the deliverable is a
  written report (`ReTraceRx_Report.md`), with diagrams and a `README.md`. → record E.

---

## 6. The order in which things happened

The file names sort A, B, C, D, E. The work did not run in that order. The user's own statement of
it (C §1, turn 134 of that chat): "A -> D (first run to generate metrics using available assets)
-> B -> C -> D (final run)".

| when (2026) | what | evidence |
|---|---|---|
| 14 July | A0 | database start-up log (A0 §1) |
| 15 July | A1 | date written into its decisions file (A1 §1) |
| 15–17 July | A2 | two date clues only (A2 §1) |
| by 22 July | A1x | creation stamp of its output (A1x §1) |
| 23 July | A3 — full graph loaded | import log (A3 §1) |
| 25 July | A4, then A5 | changelog lines (A4 §1, A5 §1) |
| 26 July | A6, then A7 | changelog; the A7 chat was last updated at 07:52 UTC (A7 §1) |
| 26 July, 05:24 UTC | **A3 Step 5** — the graph reloaded without the answer edges, inside the A7 chat | the database's own marker, printed in the Phase B chat (B §12.3 R6). The Phase A status document dates this step 27 July; see Part 7, AM5 |
| 26 July, 12:38 UTC | A8 — database container re-created with the GDS add-on | container log (A8 §1) |
| by 27 July, 04:16 UTC | A8x | chat's last update (A8x §1) |
| 27 July, 04:52 UTC | The merged Phase A status document is created | its creation stamp (B §12.3 R4). Who merged it is not shown in any chat |
| 27 July, 11:22–14:33 | **Phase D, first period** — training of the first model | library log lines (D §1) |
| 31 July | Phase B, including the third set-up of the database container | file times and database log (B §1) |
| 4 August | Phase C — the model server; the rest of Phase C carries no date | container log, call log (C §1) |
| about 4 August | A8, turns 20–21: a late question in the A8 chat about the size of the test set | chat's last update (A8 §1) **[I]** |
| 7 August | Phase E, turns 0–61 (steps E0–E6) | one dated warning, file dates (E §1) **[I]** |
| 8 August, 09:32–09:35 | **Phase D, second period** — the files of the final statistics | file dates seen in the Phase E chat (E §1; E §8.5 O46) |
| 8 August | Phases C and D: both chats last updated within a minute of each other (09:49 and 09:48 UTC) | C §1, D §1 |
| 8 August or later, to 20 August | Phase E, turns 62–93: the report | E §1 |

Two consequences for a reader:

- **Phase D straddles B and C.** Its record covers both periods; nothing in between is in that
  chat. Phase B needs Phase D's trained models; Phase C needs Phase D's harness; Phase D's final
  table needs Phase C's results.
- **A3 was finished inside A7.** The A3 record ends with the full graph. The reload without the
  answer edges is in the A7 record (its turns 12–15).

---

## 7. What depends on what

### 7.1 By step

"Needs" lists what must be finished before a step can run. The files are named in §7.2.

| step | needs | gives to |
|---|---|---|
| A0 | a machine, a repository | every later step |
| A1 | A0 | A2 and everything after (the pinned download, the counts, the choice of the full graph) |
| A2 | A1 | A3 (tables), A4 (Broad table and key), A5 (repoDB file and keys), A6 (frozen keys), A7 and A8 (the edge key) |
| A3 (full load) | A0, A1, A2 | A4, A6, A7 (the list of nodes outside the main body); A7 (the loading scripts) |
| A4 | A2, A3 | A6 (rule to confirm), A7, A8 (the whitelist) |
| A5 | A2 | A6 (two open questions), A7 (the answer list) |
| A6 | A2, A3, A4, A5 | A7 (the disease merge map), Phase D (the same map) |
| A7 | A2, A3, A4, A5, A6 | A3 Step 5; A8; Phases B, C, D, E (the holdout, the list of removed edges) |
| A3 Step 5 (filtered load) | A7's list of removed edges; A3's scripts | A8 (reachability), Phases B, C, E (the database they query) |
| A8 | A2, A3 Step 5, A4, A7 | Phase D (triples, reachability files); Phases B, C, E (the 1,565 reachable candidates) |
| D, first period | A6, A7, A8. No database | Phase B (one trained model per split); Phase C (the harness) |
| B | all of Phase A; D's first period | Phase C (tools, output format, the shared function that names a path); Phase E |
| C | B; D's first period | D's second period; Phase E |
| D, second period | C's results | the report |
| E | A, B, C, D | the report, the demonstration |

The main line, as a sketch (the table is the exact statement):

```text
A0 → A1 → A2 ─┬→ A3 (full load) ─┬→ A4 ─┐
              │                  └──────┼→ A6 → A7 → A3 Step 5 (filtered load) → A8
              └→ A5 ────────────────────┘

A8 ─┬→ D, first period ─┬→ B → C → D, second period → E (report)
    │                   └→ C (the harness)
    └→ B, C, E (the 1,565 candidates and the filtered database)
```

The order the Phase A steps were actually run in was fixed at the end of the A3 chat: A4, A5, A6,
A7, A3 Step 5, A8 (A3 §7.4).

### 7.2 By file — the files that carry the project from step to step

Paths are relative to the repository root on the box.

| file or object | written by | read by | what it is |
|---|---|---|---|
| `data/manifest/okg_manifest.json` | A1 | A2, A3 | The list of the 41 downloaded files with their fingerprints: the "pin" |
| `okg_census.json` | A1 | A2, A3 | The counts of the pinned graph |
| `a1_decisions.json` | A1 | A2, A3 | Among others the choice `graph_variant = full` |
| `data/canon/canon_nodes.parquet`, `data/canon/canon_edges/<LABEL>.parquet` | A2 | A3–A8, B | The canonical node and edge tables. Every edge carries `endpoint_key`, a key built from its two ends that works whichever way round the edge is stored |
| pinned Broad and repoDB files with `broad_manifest.json`, `repodb_manifest.json` | A2 (downloaded and fingerprinted by hand) | A4, A5 | The two outside sources |
| `a6_keys.json` | A2 | A5 | The frozen join keys with their measured reach. Still holds the 719 that later steps measure as 717 (Part 3 §3.1, row 3) |
| `broad_compounds.parquet` | A2's script `a4_broad_join.py` | A4, A6 | Broad compounds matched to graph nodes. Was missing on disk at A4 and had to be rebuilt (A4 §8.1) |
| the Neo4j store, *full* | A3 | A3's own checks | Replaced by the filtered store at A3 Step 5 |
| `a3_lcc_excluded.parquet` | A3 | A4, A6, A7 | The 1,167 nodes outside the graph's main body |
| `data/canon/candidate_whitelist.parquet` | A4 | A6, A7, A8 | The 1,700 candidate drug nodes |
| `data/gold/gold_positives.parquet`, `gold_negatives.parquet`, `repodb_resolved.parquet` | A5 | A6, A7 | The answer list and its mapping to graph nodes |
| `a5_circularity.json` | A5 | no script (D §8.5 O34) | The circularity figures |
| `drug_xwalk.parquet`, `disease_xwalk.parquet` | A6 | A7 | Graph node → outside identifiers |
| `a6_disease_collapse.parquet` | A6 | A7, D | One chosen node for each disease code that sits on several nodes |
| `a6_drug_collapse.parquet` | A6 | no reader found in any chat (Part 5, thread T8) | One chosen node per group of same-structure drug nodes |
| `data/holdout/` — `removed_edge_ids.csv`, the split files, the exclusion lists, `MANIFEST.json` | A7 | A3 Step 5, A8, B, C, D, E | The frozen test bundle |
| the Neo4j store, *filtered* | A3 Step 5 (in the A7 chat) | A8, B, C, E | The graph without the answer edges: 21,733,867 relationships |
| `data/kge_triples.tsv` | A8 | D | 21,728,106 triples for training |
| the reachability files under `data/holdout/` (`a8_unreachable_drugs.parquet`, `candidate_whitelist_reachable.csv`, `a8_reachability.json`) | A8 | B, C, D, E | Which drugs can reach a disease; the 1,565 |
| per split: the trained model (`trained_model.pkl`), its training set, `d1_meta.json` | D, first period | B, C, E | The embedding baseline, also used by Phase B as one term of its ranking |
| `d4_harness.py` | D, first period | C | The shared scoring program. Not edited by Phase C; a runner replaces two entries at run time (Part 2 §6, D-C9) |
| the linker's dictionary and index; `b3_metapath.json`, `b4_config.json`; the contract and its schema; `b5_serialize.py`, `b6_tools.py`; `neo4j_env.sh` | B | C, E | Retrieval and its settings |
| `c2_agent.py`, `c6_ungrounded.py`, `c1_serve_vllm_fp16.sh`, `c5_run.py`; the result files of C3, C8 and the paired comparison; `requirements-phaseC.lock` | C | D (second period), E | The agent, the baselines, the model server's start script, the results |

**One thing no file carries: the database container.** It was set up three times, each time
differently — at A0 (plain), at A8 (with the GDS add-on), in Phase B (with the APOC add-on, and
without GDS). Whether one container can carry both add-ons was never tried. Part 4 §3 sets out
what a re-run has to do about it.

---

## 8. Numbering: every label needs its document

The chats and the status documents numbered their decisions, corrections and failures as they
went, phase by phase. **The same label can mean different things in different documents.** A label
is only safe together with its phase or its record.

| label | what it is | whose | beware |
|---|---|---|---|
| D1 … D35, D-A8-1 … D-A8-3 | Decisions of Phase A | Phase A status document; the A-records' §7.1 | "D3" is also step D3 of Phase D (scoring), "D4" also the harness step, and so on up to D9 |
| D-B1 … D-B23 | Decisions of Phase B | Phase B status document | — |
| D-C1 … D-C14 | Decisions of Phase C | Phase C status document | — |
| D-D1 … D-D26 | Decisions of Phase D | Phase D status document | D-D24 to D-D26 were not made in the Phase D chat; they are Phase C's, added with a Phase C addendum (D §8.6) |
| DE1 … DE23 | Decisions of Phase E | **the Phase E record only** — Phase E has no status document | — |
| A0-1 … A0-12; A1-4 … A1-14; X-1 … X-8 (A1x); X-1 … X-6 (A8x) | Decisions the chat did not number, labelled by the documenter | records A0, A1, A1x, A8x | "X-1" exists twice; "A1-4" (a decision of chat A1) looks like a failure label (next row) |
| A2-1 … A8-3 | Failed runs of Phase A, as *step–number* | Phase A status document, failure log | — |
| B3-1 … B4-1; C1-1 … C5-1; D1-1 … D5-1, "D4/D3-known" | Failed runs of Phases B, C, D | their status documents | — |
| F1, F2, … | Failed runs, numbered by the documenter | records C, D, E (§8.1) | Each record starts at F1 |
| E1 … E30 | Corrections (errata) of Phase A | Phase A status document | "E1" is also step E1 of Phase E; "App. E24" is entry 24 of a record's appendix E, **not** erratum E24 |
| E-B1 … E-B10; E-C1 … E-C9; ED1 … ED9, ED10-cand | Errata of Phases B, C, D | their status documents | "ED10-cand" is a candidate erratum that was never confirmed |
| OB-1 … OB-8; OB-C1 … OB-C9 | Open items of Phases B and C | their status documents | — |
| **C-1 … C-6** | Corrections of earlier statements ("call-outs") | **both** the Phase A status document and the Phase B status document have a series C-1 … C-6 | The Phase C status document has its own **C-1 … C-8**. A bare "C-3" is therefore ambiguous; the Phase D status document writes "Phase A §C-3" (A8x §12.3 R10) |
| C-D1 … C-D9 | Call-outs of Phase D | Phase D status document | — |
| C1, C2, … | Hand-offs and contracts to later steps, numbered by the documenter | the records' §7.3 | Not the call-outs above, and not the steps C0–C10 of Phase C |
| GD1-1 … GD1-4 | Checks named in the Phase D status document | Phase D status document | — |
| A0–A8, B0–B7, C0–C10, D0–D9, E0–E6 | Steps of the five phases | the guides | A3 Step 5 ran inside chat A7. Script names carry their step, with exceptions: `a4_broad_join.py`, `a5_key_probe.py`, `a6_dis_headroom.py` and `a6_freeze_keys.py` were written and run in chat **A2**; `a8_edgeless_check.py` belongs to chat A7; `e6_pick_demos.py` is not the guide's step E6 |
| S1, S3 | Optional extras ("stretch") of Phase C: S1 serving and compressing the model, S3 a specialised model | Phase C status document | — |
| #1, #2, … and O1, O2, … | The documenter's observations | the records' §8.5 (O-numbers in records C, D, E; no numbers in A0, A1, A1x, A3) | Each record starts at 1 |
| R1, R2, … | Rows comparing a chat with the project's documents | every record's §12.3 | Each record starts at R1 |
| H1, H2, … or plain numbers | Enhancement ideas | every record's §11 | Each record starts at 1 |
| T1 … T34 | Threads across records: an open point and what later records say to it | this index, Part 5 §3 | — |
| AM1 … AM7 | The seven corrections (amendments) this index made to earlier records | this index, Part 7 §1 | — |

The order of the three splits also varies from table to table (random / disease-cold / drug-cold in
some, disease-cold / random / drug-cold in others). In the Phase D chat one set of three figures
was read in the wrong order three times (D §8.5 O4). In this index the order is always stated.

---

## 9. The figures a reader meets everywhere

Each figure is given with the record that measured it and the caution that record attaches. The
three splits are always in the order **random / disease-cold / drug-cold**.

| figure | value | measured in | caution |
|---|---|---|---|
| The graph | 190,531 nodes; 21,813,816 edges; 27 edge labels; 36 relations; 57 (label, relation) pairs | A1 §6, A2 §6 | 13 of the edge labels are undirected and stored one way only (A2 §6) |
| Nodes outside the main body | 1,167, of them 982 drugs | A1 §6, A3 §6 | They have edges; the guide called them "edgeless" (Part 3 §5.1, E16) |
| Edges that give answers away ("leakage surface") | 79,949 in 7 (label, relation) pairs; 70,380 of them the whole drug–disease label | A1 §6, A7 §6 | — |
| The filtered graph | 21,733,867 relationships in 50 types | A7 §6.6 | The output of that load was never pasted; it is known through a reply and through later queries (A7 §8.5 #12) |
| Training triples | 21,728,106 = filtered edges minus 5,761 self-loops; 50 relations | A8 §6 | — |
| Broad compounds | 7,540 in all; 2,718 "Launched"; 1,734 of those matched by structure (63.8%) | A2 §6, A4 §6 | The status document's 7,236 counts compounds with any structure key (Part 3 §5.1, E21) |
| Candidate drugs ("whitelist") | 1,700 nodes; **1,565** reachable | A4 §6; A8 §6 | 135 have no path to any disease |
| Answer list | 10,602 pairs: 8,390 positives, 2,212 negatives | A5 §6.1 | — |
| repoDB items found in the graph | drugs 1,905 of 2,381 (80.0%); diseases **717** of 1,462 | A5 §6.2; A6 §6 | Frozen at A2 as 719; where 719 came from was never shown (Part 5, thread T4) |
| Positives that can be scored | 3,969; 3,943 after the disease merge | A5 §6.2; A7 §6 | — |
| Negatives that can be scored | 1,425 | A7 §6 | — |
| Circularity | 3,752 of 3,969 = 94.5% already edges; **217** not | A5 §6.3 | 217 is counted before the disease merge and before any split. It is never the size of a test set (D §12.3 R8) |
| Holdout, positives / negatives | 732 / 319 · 784 / 208 · 916 / 323 | A7 §6 | Disease-cold is the main ("headline") split. The random split may not come out the same on a re-run (A7 §8.5 #5) |
| Drugs that cannot reach a disease | 6,801 nodes: 4,333 without any edge, 2,468 with edges | A8 §6 | — |
| Held-out pairs with such a drug | 22 · 28 · 32 pairs (20 · 23 · 16 drugs) | D §6; D §12.3 R10 | A8's figures count drugs, not pairs |
| Held-out pairs the graph never held | 39 · 33 · 26 | D §8.5 O44, D §12.3 R7, R8; B §6.10 | Phase B counts 38 for the random split; one pair apart, not resolved (Part 5, thread T20) |
| **Stratum A** — of those, the ones whose drug can be reached | **38 · 31 · 24** | D §6.3 | In the stricter mode where only whitelist drugs are ranked: 6 · 4 · 4 |
| Embedding baseline on Stratum A: share in first ten / mean reciprocal rank | 0.0526, 0.0282 · 0.0, 0.0036 · 0.0417, 0.0111 | D §6.3 | One hit moves these figures by 3–4 points |
| Retrieval: share of reachable true drugs fetched at any rank | 0.2308 · 0.2544 · 0.1949 | B §6.9 | Of the pairs the graph never held: none fetched (B §6.10) |
| Agent: share of picks without verified support | 0.2316 · 0.2465 · 0.2564 | C §6.15 | Every such pick is one the model itself declined to support; the 1.0 printed for the baseline without the graph is a constant, not a measurement (C §8.5 O88) |
| Agent: diseases it gives no answer for | 5.8% · 2.2% · 6.0% | C §6.16 | — |

---

## 10. Glossary

Words are explained as this project uses them.

| term | meaning |
|---|---|
| abstention | The agent giving no answer for a disease |
| add-on (plugin), APOC, GDS | Extra program parts loaded by the graph database. **APOC** supplies the bounded path search Phase B uses. **GDS** (Graph Data Science) supplies the analysis A8 uses to find drugs with no path to a disease |
| agent, grounded agent | The system under test: fixed steps (match the disease name, fetch paths, reason, check, assemble) around a language model that may only cite fetched paths |
| AUROC | A score from 0 to 1 of how well a ranking separates two groups; 0.5 means not at all |
| baseline | A simpler system used for comparison: `kge`, `graph_rag`, `ungrounded_llm`, `mock` (§1) |
| the box | The one rented machine everything ran on: an Amazon EC2 instance of type `g6e.xlarge` with an NVIDIA L40S graphics card |
| bootstrap, 95% interval | Re-drawing the test pairs many times to see how much a score would vary; the range that holds the middle 95% of the results |
| Broad Repurposing Hub ("Broad") | A curated public list of drugs with their clinical phase and targets. Source of the candidate drugs |
| candidate mode: `plus_true`, `whitelist` | Two ways to form the list a true drug is ranked in: the 1,565 candidates plus the true drug ("capability"), or the 1,565 alone ("deployment") |
| canonical tables | The one fixed layout of the graph's nodes and edges that every step after A2 reads |
| checksum, SHA-256, MD5 | A short fingerprint of a file's bytes; two kinds of fingerprint |
| ChEMBL, DrugBank | Two drug databases whose numbers serve as identifiers |
| circularity | The share of the answer pairs that the graph already holds as its own edges (94.5%) |
| citation | A path identifier the agent names as evidence for a drug |
| collapse rule, collapse map | When several graph nodes stand for the same outside identifier, the rule that picks one of them, and the table of the picks |
| composite relationship type | The name of an edge kind in the graph database: the two node types and the relation, as in `DRG_GEN__TARGET`. The training file writes it with a hyphen: `DRG-DIS__INDICATION` |
| container, image, bind mount | A packaged, isolated running copy of a program (here the graph database and the model server); its template; a folder of the box made visible inside it |
| contract | (1) The fixed shape of Phase B's output. (2) In the records' §7.3: any promise a chat made to a later step |
| crosswalk | A table that translates one system of identifiers to another |
| CUI | Concept Unique Identifier of the UMLS vocabulary: a code for one medical concept. repoDB's key for diseases |
| disease-cold, drug-cold, random | The three splits: all pairs of some diseases set aside; all pairs of some drugs; pairs at random |
| edgeless, unreachable | A drug node with no edge left in the filtered graph; a drug with no path to any disease node. Every edgeless drug is unreachable |
| `endpoint_key` | A key A2 added to every edge, built from its two ends so that it is the same whichever way round an undirected edge is stored |
| erratum (plural errata) | A numbered correction of something a document or an earlier step said |
| evaluable | Said of an answer pair whose drug and disease both resolve to a graph node |
| faithfulness; hallucination (pick-level) | Whether a pick's citations hold up; the share of picks that lack verified support |
| FP16; quantisation (AWQ) | Model weights stored as 16-bit numbers; storing them more coarsely to save memory (one method: AWQ). All reported figures are from the FP16 model |
| full / filtered graph | The graph as loaded at A3, and the graph after the answer edges were removed (A3 Step 5) |
| gate | A check inside a script that stops the script when a measured value is not what was expected |
| gold set | The answer list: positives (approved pairs) and negatives (failed trials) from repoDB |
| graph-independent | Said of a held-out pair that the graph did not hold as an edge. Also "novel" |
| guided decoding | Forcing the language model's output into a given shape (here JSON) while it is being written |
| harness | Phase D's shared scoring program, `d4_harness.py`; any system plugs into it as a "ranker" |
| Hits@10; MRR | The share of test pairs whose true drug is in the first ten; the mean of 1/rank of the true drug |
| holdout | The answer pairs set aside for testing |
| hop | One edge of a path. The retrieval follows two: disease → gene → drug |
| how-to | A step-by-step guide for a phase |
| InChIKey | A 27-character fingerprint of a chemical structure. The key that matches Broad compounds to graph drugs |
| indication | The statement that a drug is used for a disease. In the graph an edge of label `DRG-DIS` and relation `INDICATION` |
| KGE, RotatE, PyKEEN | Knowledge-graph embedding: a model that learns a vector for every node and relation and scores possible edges. RotatE is the kind used; PyKEEN the library |
| label, relation | Two columns of every OptimusKG edge: which two node types it joins (`DRG-DIS`), and what it says (`INDICATION`). Node type codes: `DRG` drug, `DIS` disease, `GEN` gene, `PHE` phenotype, `PWY` pathway, and others |
| later status | In a record: what a later document or chat says about an item. Always kept apart from the account of the chat |
| LCC | Largest connected component: the main body of the graph, in which every node can reach every other |
| leakage, leakage surface | Test answers present in what a system can read; the edges that carry them |
| linker | The step that turns a disease name typed by a person into a graph node |
| manifest | A small file recording what a step read and wrote, with fingerprints |
| metapath | A template saying which edge types a path may use |
| mock ranker | A system that returns a random order: the chance floor |
| MONDO, EFO, OBA | Vocabularies behind the graph's disease nodes. OBA entries are traits and measurements, not diseases, though stored under the disease type |
| Neo4j, Cypher | The graph database, and its query language |
| OptimusKG (OKG) | The public biomedical knowledge graph the project builds on |
| paired comparison | Comparing two systems on the same test pairs |
| Parquet, Polars | A table file format; the Python library used to read it |
| path identifier | A short fingerprint of a fetched path, computed by the shared function `compute_path_id` |
| pin | To fix exactly which bytes of a data source are used, so that a later run gets the same or stops |
| pool, pool recall | The drugs retrieval returns for a disease; the share of true drugs that are among them at any rank |
| positives, negatives | Answer pairs known to be true (approved) and pairs whose trials failed |
| ratify | To confirm a provisional rule as final |
| reasoner | The language model inside the agent: Qwen 3.5-9B |
| record | The written account of one chat (§3) |
| repoDB | A public list of drug–disease pairs with trial outcomes. Source of the answer list |
| sandbox | The assistant's own working environment. It never had the project's data |
| self-loop | An edge from a node to itself |
| split, seed | One way of cutting the holdout; the number that fixes the random choice (20260727) |
| status document | The project's own record of what is true at the end of a phase (§2) |
| Stratum A, B, C | Classes of held-out pairs in the scoring. **A**: the graph never held the pair and its drug can be reached — the main test. **B**: the graph held the pair. **C**: the drug cannot be reached at all |
| tmux | A terminal tool that keeps a session alive when the connection drops |
| triple | One edge written as (head, relation, tail) |
| turn | One message of a chat |
| `uv`, venv | The Python package installer used; an isolated Python environment (`.venv-data`, later also `.venv-serve`) |
| verifier | The code that checks the agent's citations against what was fetched |
| vLLM | The server program that runs the language model and answers requests over HTTP |
| whitelist | The candidate drugs: 1,700 nodes, 1,565 of them reachable |

---

## 11. Where to go next

| if you want to | read |
|---|---|
| understand one step | that record's §2, then §6 and §7 |
| know why something is the way it is | Part 2, then the record's §7 it points to |
| rebuild the project | Part 4, with each record's §10 open beside it |
| know what is unfinished | Part 5 |
| plan the next round of work | Part 6, then Part 5 |
| check a figure in the report or in a status document | §9 above for the common ones; Part 3 §3 for statements found wrong |
| cite a decision or erratum by its label | §8 above first — the label needs its phase |
| audit the documentation itself | Part 7, then the handover document |
