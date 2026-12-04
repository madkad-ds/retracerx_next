# ReTraceRx codebase walkthrough — complete edition

All thirteen parts of the walkthrough in one file, followed by a combined glossary. The same content is available as separate files, listed in [README.md](README.md).

**Who this is for.** Someone opening the repository for the first time, with a life-sciences background and some experience using language models. Machine learning, graph databases and statistics are not assumed. Every technical term is defined where it first appears in each part, each part opens with a list of the words it uses, and all of those lists are merged into the glossary at the end.

**How each part is laid out.** The short version (the question and its answer); words used; numbered sections covering what was done, how, why, what was found and why it matters later; how the code does it; files to read; discrepancies and traps; and where each point is recorded in the project's own documents.

**Two marks.** ⚠ means the project's own STATUS documents already record the problem. 🔴 means this walkthrough found it and it is recorded nowhere else.

**How it was checked.** Written on 2026-11-14 against commit `57edc92`. Every number, file reference and identifier was re-checked against, in order of trust: the stored files under `data/` and `artifacts/` and the code; the four STATUS documents in [docs/status/](../status/); and the project report (`git show cf4ef46:ReTraceRx_Report.md`) and README. Nothing in the pipeline was run, because no graph database, graphics card or model server was available; statements about behaviour come from reading code and stored outputs. Nothing was fixed: problems are described and left as found.

**If you have ten minutes,** read the short version at the top of each part, then sections 2 to 4 of the last part (the register of problems).

<!-- register-addition:start -->

**Corrections and additions made on 4 December 2026.**

After this version was written, the records of the chat sessions in which the project was built became available. They were compared with the code, the stored files and this walkthrough, and the result is the reconciled register in [docs/reconciliation/](../reconciliation/REGISTER.md): 397 checked points, each with its evidence.

The walkthrough was then corrected from that register **by adding to it only**. Nothing written on 14 November 2026 was removed or reworded. The unchanged files of that date are kept in [archive-v2/](archive-v2/). What was added:

- **54 correction notes.** Where a statement was found wrong, true only in part, or since settled, a note beginning "Correction added 4 December 2026" stands directly below the paragraph, list or table that holds the statement. The original sentence is still there, so read the note with it.
- **142 further points**, which this walkthrough did not have. They are listed at the end of the part each belongs to, in a section headed "Corrections and additions from the reconciled register". A point that bears on two parts is listed in both, so the lists hold 151 lines in all. A further 7 points of the register were found to be said already by a part in its own words, and are not repeated.
- **A notice at the top of each part** saying how many of each it contains.
- **A third mark.** ⚠ and 🔴 keep the meanings given above. In the added sections, 💬 means the point was first written down in the chat records, and 🔴 means it was found while the register was being built.

Every added block sits between two marker lines that are invisible on the rendered page (`<!-- register-addition:start -->` and `<!-- register-addition:end -->`), so the additions can be told from the original text in the file itself. They are written by `docs/reconciliation/tools/apply_walkthrough.py` and should be changed through that tool, not by hand.

The limits stated above still apply to the additions: nothing in the pipeline was run, and nothing was fixed.

<!-- register-addition:end -->

## Contents

- [M0 · Orientation — which document to believe, and why the documents disagree](#m00)
- [M1 · The thirty-second system — what ReTraceRx does, and the one thing it guarantees](#m01)
- [M2 · Repo anatomy & run order — how one flat folder holds a five-phase pipeline](#m02)
- [M3 · Data sources and identity (A1–A6) — three sources that name the same things differently](#m03)
- [M4 · Leakage, circularity, holdouts (A7–A8) — removing the answer key, then measuring what is left](#m04)
- [M5 · The database, physically — four stored copies of one graph, and which one to trust](#m05)
- [M6 · The KGE baseline (D1/D2) — the non-LLM model the agent is measured against](#m06)
- [M7 · Retrieval and the contract (B1–B7) — from a typed disease name to evidence that can be cited](#m07)
- [M8 · The agent and citations that cannot be faked (C1–C4) — the mechanism at the centre of the project](#m08)
- [M9 · Baselines, harness, calibration (C5–C8) — one scorer for every system, and what the confidence check really measures](#m09)
- [M10 · The evaluation matrix (D3–D8) — what the scores are, and what they do and do not show](#m10)
- [M11 · Serving and demo (Phase E) — how the system is started, checked, and shown to a person](#m11)
- [M12 · Discrepancy register & extension map — what to trust, what to fix, what to build next](#m12)
- [Glossary (all modules)](#glossary)

---

<a id="m00"></a>

## M0 · Orientation — which document to believe, and why the documents disagree

<!-- register-addition:start -->

> **Added 4 December 2026.** This module has been compared with the reconciled register in [docs/reconciliation/](../reconciliation/REGISTER.md). 2 statements below carry a correction note directly underneath, and 10 further points are listed in the last section, "Corrections and additions from the reconciled register". The text written on 14 November 2026 is unchanged.

<!-- register-addition:end -->


### The short version

ReTraceRx is a research project that suggests existing drugs for new diseases and backs every suggestion with evidence it can prove is real. Before you read any of its code you need one rule: **when two sources in this repository disagree, believe the one that was measured most directly.** In order of trust, that is the data files a script wrote, then the four "STATUS" documents the author kept while building, then the report and the README, and last the original build instructions.

The rule is needed because the sources really do disagree in places. The project itself worked out why: a number gets written into a sentence, and later someone treats that sentence as if it were a measurement. This module explains the trust order, shows that mistake with real examples, and lists every document you will meet and where it lives.

### Words used in this module

- **Pipeline**: a series of processing steps run in a fixed order, each one reading files the previous one wrote.
- **Phase and stage**: the project is divided into five phases, lettered A to E. Each phase is divided into numbered stages, so "A7" is the seventh stage of Phase A.
- **Artifact**: any file a script produces. In this guide it usually means a small results or bookkeeping file under [data/](../../data/) or [artifacts/](../../artifacts/).
- **Manifest**: a bookkeeping file that lists what a stage produced, how many rows each file has, and a fingerprint of each file.
- **Checksum (sha256)**: a short fingerprint calculated from a file's contents. If one character of the file changes, the fingerprint changes, so a stored fingerprint proves whether a file is still the one that was measured.
- **Gate**: a check at the end of a stage that stops the pipeline with an error message if a count or condition is not what it should be.
- **STATUS document**: one of four long records, one per phase A to D, in which the author logged what was decided, what was measured and what went wrong.
- **How-to**: the original step-by-step build instructions for a phase, written before the work was done. Several parts of them turned out to be wrong.
- **Decision**: a judgment call that was written down with its reason and then not changed again ("frozen").
- **Erratum** (plural errata): a recorded correction, where something that was believed or written turned out to be wrong.
- **Commit**: one saved snapshot in the repository's version history. Each has a short identifier such as `57edc92`.
- **Knowledge graph**: a database of things (drugs, genes, diseases) and the known relationships between them. M1 explains it properly.

### 1. When two sources disagree, which one do you believe?

There are four kinds of source in this project. Trust them in this order.

| rank | source | what it is | why it sits at this rank |
|---|---|---|---|
| 1 | Measured files and the code as written | The files under [data/manifest/](../../data/manifest/), [data/holdout/](../../data/holdout/) and [artifacts/](../../artifacts/), and the scripts in [scripts/](../../scripts/) | A script counted something and wrote the count down. Nobody retyped it. |
| 2 | The four STATUS documents | [Phase A](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md), [Phase B](../status/RETRACERX_PHASE_B_STATUS_COMPLETED.md), [Phase C](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md), [Phase D](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) | Written by the author at the end of each stage, with numbers copied from the measured files. Very detailed, but a person typed them. |
| 3 | The report and the README | `ReTraceRx_Report.md` (not in the current tree, see below) and [README.md](../../README.md) | Written for outside readers. They summarise and sometimes simplify. |
| 4 | The how-to documents | The original build instructions | Written before the work. The STATUS documents list many places where they were wrong. None of them is in this repository. |

This order was not invented for this guide. Three of the four STATUS documents state it in their opening lines. The Phase A document says that where it and its how-to disagree, "this document wins and the how-to is out of date". The Phase B and Phase D documents say the same, and add that if they disagree with the Phase A document about a Phase A fact, the Phase A document wins. The Phase C document does not carry such a sentence, but it follows the same practice.

#### A worked example

After the project removed some relationships from its graph, a number of drugs were left with no remaining connection to any disease (M4 explains this). The project tested its system on three separate sets of held-back questions, called splits. A script counted how many stranded drugs were among the correct answers in each split and wrote the result to [a8_reachability.json](../../data/holdout/a8_reachability.json):

- disease-cold split: 23 drugs
- drug-cold split: 16 drugs
- random split: 20 drugs

The Phase A STATUS document then wrote this in prose as "23/16/20 per split", without saying which number belongs to which split. A later how-to for Phase D attached the labels in the wrong order, giving the random split 23 and the disease-cold split 20. The Phase D STATUS document caught this and recorded it as a correction.

The difference matters. The disease-cold split is the one the project treats as its main result, and under the wrong labels it would appear to have the fewest unanswerable questions when it actually has the most. The data file settles it, because the data file names each split next to its number.

That is the trust order in action: the file beats the STATUS sentence, and the STATUS document beats the how-to.

### 2. The mistake this project keeps making, and the habit that fixes it

The Phase A STATUS document names two root causes behind almost every failure it logged:

1. **A sentence treated as a measurement.** A number is written in a document, and later it is used as a fact without being re-counted.
2. **A name treated as its contents.** A file name, a column name or a sample of a file is assumed to describe the whole thing.

The same document counts the first mistake happening at least eight times during Phase A alone. Some examples, each recorded in the STATUS documents:

| what was written | what counting showed | what went wrong |
|---|---|---|
| 12 kinds of relationship in the graph have no direction | 13 do | The 12 was copied from an earlier sentence into a check, and the check failed |
| 982 drugs "have no connections at all" | All 982 have between 1 and 63 connections. They are just cut off from the main body of the graph | A filter looking for drugs with zero connections would have removed nobody |
| One source dataset contains 7,236 compounds | It contains 7,540. The 7,236 is the subset that carries a particular chemical identifier | A subset was reported as the total |
| 719 diseases can be matched between two sources | 717 can | Two matches had been counted through a secondary field |
| 3,969 usable drug–disease pairs | 3,943 after duplicates were merged | A check compared the "after" count with the "before" number and stopped the pipeline |
| Stranded drugs per split are 23, 16, 20 for random, drug-cold, disease-cold | 20, 16, 23 in that order | The labels were attached in the wrong order (the example above) |

None of these is a large error. The point is the pattern, and what the project did about it. Three habits became its house style, and you should follow them in anything you add:

- **Expected numbers are read from files, not from sentences.** When a script needs to know how many rows to expect, it reads the previous stage's manifest. If the key it looks for is missing, it stops and prints the keys that do exist, so the mistake is obvious in seconds.
- **Every stage ends with a gate.** Most stages have a companion script whose name ends in `_verify` that re-counts the outputs and exits with an error if anything is off.
- **When a step changes a count, check both sides.** If a step is supposed to turn 3,969 pairs into 3,943, the script first proves it starts with 3,969, then applies the step, then proves that the 26 that disappeared are exactly the ones the step was meant to merge.

A practical consequence for you as a reader: whenever you see a number in the README or the report, ask "which file is this from?" Modules M3 to M11 of this guide give the file for every number they quote.

### 3. How to read the labels: tags, identifiers and this guide's two marks

**Confidence tags in the STATUS documents.** Each claim is tagged with how it is known:

| tag | meaning |
|---|---|
| `[V]` | Verified: a script in this repository measured it against real data |
| `[I]` | Inferred: worked out from verified numbers, but not measured directly |
| `[U]` | Unverified: depends on work that had not been done yet |

**Identifiers.** The STATUS documents number every decision, correction, failure and open task. Comments in the code cite these identifiers, for example "(D-B18)", so it helps to recognise the patterns.

| what | Phase A | Phase B | Phase C | Phase D |
|---|---|---|---|---|
| Decisions | `D1` to `D35`, plus `D-A8-1` to `D-A8-3` | `D-B1` to `D-B23` | `D-C1` to `D-C14` | `D-D1` to `D-D26` |
| Errata (corrections) | `E1` to `E30` | `E-B1` to `E-B10` | `E-C1` to `E-C9` | `ED1` to `ED10` |
| Failure-log entries | `A2-1` to `A8-3` | `B3-1` to `B4-1` | `C1-1` to `C5-1` | `D1-1` onward |
| Open tasks | listed in section 7, unnumbered | `OB-1` to `OB-8` | `OB-C1` to `OB-C9` | listed in section 7 |

Two things to watch. Each STATUS document also ends with a section of numbered interpretation notes called `C-1`, `C-2` and so on, and those numbers restart in each document, so "C-1" on its own is ambiguous. And a failure-log entry such as `C5-1` (a failure in stage C5) looks similar to a note such as `C-5` but is a different thing.

To keep the explanations readable, this guide leaves identifiers out of the running text. Each module ends with a table called "Where this is recorded" that maps its statements to the identifiers and documents.

**This guide's two marks.** Wherever this guide points out that two sources disagree, it uses one of two marks:

- ⚠ means the project already recorded the problem in one of its STATUS documents. The guide points to it and does not re-argue it.
- 🔴 means this walkthrough found the problem and it is not recorded in any project document. These deserve the most care, because nothing else will warn you about them.

All of them are collected in the [M12 register](#m12).

### How the code does it

There is no special framework behind the habits in section 2. They are ordinary lines of code that you will see in almost every script.

- **A check that proves both sides of a change.** In [a7_leakage_holdout.py](../../scripts/a7_leakage_holdout.py#L199-L205), the script first confirms it has reproduced the 3,969 pairs an earlier stage measured, and stops with a message beginning `[A7 FATAL]` if not. Only then does it merge duplicates and report the new count, on [lines 215 to 222](../../scripts/a7_leakage_holdout.py#L215-L222).
- **A guard that compares two independent counts.** In [a8_reachability.py](../../scripts/a8_reachability.py#L114-L124), the list of drugs that cannot reach any disease must contain every drug that has no connections at all. If one is missing, the method must be wrong and the script stops.
- **A decision file written next to the data.** Each stage that made a judgment call writes a small file recording it with the reason. Examples: [a1_decisions.json](../../data/manifest/a1_decisions.json), [a6_decisions.json](../../data/manifest/a6_decisions.json), [a7_decisions.json](../../data/holdout/a7_decisions.json).
- **A manifest with fingerprints.** [MANIFEST.json](../../data/holdout/MANIFEST.json) lists every file in the test bundle with its sha256 checksum, so a later change to any of them can be detected.

#### Where each document lives

| document | where it is now | what it is for |
|---|---|---|
| [README.md](../../README.md) | repository root | Public summary. Mostly accurate; M2 lists where it is out of date |
| `ReTraceRx_Report.md` | **Not in the current tree.** Removed in commit `54d51e7`. Read it with `git show cf4ef46:ReTraceRx_Report.md` | The full project report, dated 9 August 2026 |
| The four STATUS documents | [docs/status/](../status/) | The author's running record for Phases A to D. Saved into the repository on 2026-11-14 during this walkthrough and not yet committed. There is no STATUS document for Phase E |
| [retrieval_contract_v1.md](../retrieval_contract_v1.md) and [its schema](../retrieval_contract_v1.schema.json) | [docs/](../) | The agreed format in which the search step hands evidence to the reasoning step (M7) |
| Decision files | [data/manifest/](../../data/manifest/) (stages A1, A2, A3, A5, A6, A8) and [data/holdout/a7_decisions.json](../../data/holdout/a7_decisions.json) | The judgment calls, each with its reason |
| The how-to documents | Not in the repository | The original build instructions, superseded by the STATUS documents |
| Other documents the STATUS files mention (`docs/KNOWN_ISSUES.md`, `docs/HOWTO_ERRATA.md`, `docs/UPSTREAM_ISSUE.md`, `A3_RUNBOOK.md`, `A3_HANDOVER.md`) | Not in the repository | Working notes from Phase A. An early version of the known-issues notes survives in history: `git show b10f8de^:docs` |
| This walkthrough | [docs/walkthrough/](.) | Modules M0 to M12. The previous version is kept in [archive-v1/](archive-v1/) |

### Files to read, in order

1. [README.md](../../README.md): a ten-minute overview. Read it for the shape of the project, and hold its numbers loosely until you have seen the files they come from.
2. The report, sections 1 to 3: run `git show cf4ef46:ReTraceRx_Report.md`. These set up M1.
3. [Phase A STATUS](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md), sections 6 and 8: the errata list and the failure log. Skim them to see the recording style and the recurring mistake described above.
4. [a7_decisions.json](../../data/holdout/a7_decisions.json) and [a8_reachability.json](../../data/holdout/a8_reachability.json): two small examples of what "a measured file" looks like.

### Discrepancies and traps

Marks: ⚠ = already recorded in the project's STATUS documents; 🔴 = found by this walkthrough and recorded nowhere else.

- 🔴 **The README points to a report that is not in the repository.** [README.md](../../README.md#L20) names `ReTraceRx_Report.md` as the full write-up on line 20, lists it in the file layout on line 58 and links to it on line 206. The file was added in commit `cf4ef46` and removed in commit `54d51e7` ("del report"). Anyone who clones the repository gets a broken link and no report. Checked with `git log --diff-filter=D --name-only`. This is M12 register item B1.
- 🔴 **The STATUS documents are in the working folder but not yet in version history.** They are the second-ranked source of truth and the code's comments cite their identifiers constantly, yet until this walkthrough saved them to [docs/status/](../status/) they were not in the repository at all. `git status` still shows that folder as untracked, so a fresh clone will not contain them until someone commits it. Also part of M12 register item B1.
- 🔴 **The Phase C STATUS document does not state its own precedence.** The Phase A, B and D documents each open by saying which source wins a disagreement. The Phase C document does not. This is harmless in practice, but do not quote Phase C as the authority for the trust order. Checked by searching all four files for the phrase "document wins".
- ⚠ **The how-to documents are absent, so references to them cannot be followed.** The STATUS documents often say things like "the how-to v2 section A8 is wrong". The how-tos were never committed. Because the STATUS documents supersede them this loses nothing, but you cannot look the original up.
- ⚠ **The same three numbers are written without labels in several places.** "23/16/20" appears in the Phase A STATUS document and in comments in [d1_assemble_kge_data.py](../../scripts/d1_assemble_kge_data.py#L19) and [check_a8_reachability.py](../../scripts/check_a8_reachability.py#L3) with no split names attached. The order there is disease-cold, drug-cold, random, which is the order the measuring script uses ([a8_reachability.py line 40](../../scripts/a8_reachability.py#L40)). Read the labelled values from [a8_reachability.json](../../data/holdout/a8_reachability.json) instead. The mislabelling this caused is recorded as erratum ED3 in the Phase D STATUS document.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "with no split names attached. The order there is disease-cold, drug-cold, random, which is the order the measuring script uses". This is true only in part. This holds for the comment on line 3 of check_a8_reachability.py, but line 21 of the same script does attach split names, in the wrong order: it expects 23 stranded drugs for the random split and 20 for disease-cold, the reverse of the stored summary a8_reachability.json (20 and 23). Its last section also looks up a key, unreachable_positives, that the summary does not contain, so it prints every split as differing from the expected value. Do not treat this script's output as a check. Register row: [R-A8-17](../reconciliation/register/A8.md#r-a8-17).

<!-- register-addition:end -->

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "Because the STATUS documents supersede them this loses nothing, but you cannot look the original up.". This is true only in part. Something is lost: the order of commands for the early stages. The Phase A STATUS document gives commands only for stages A4 to A7 and for the second load of the graph (A3 step 5). For re-running earlier stages it refers to two handover notes and to section 11 of how-to v2, none of which is in the repository or its history; the README gives only the order of the phases. For stages A1 to A3 the commands must be rebuilt from each script's usage text and the chat records. Register row: [R-A1x-01](../reconciliation/register/A1x.md#r-a1x-01).

<!-- register-addition:end -->

### Where this is recorded

| statement | ID | document |
|---|---|---|
| A STATUS document beats its how-to | opening paragraph | [Phase A](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md), [Phase B](../status/RETRACERX_PHASE_B_STATUS_COMPLETED.md), [Phase D](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| The Phase A document beats later documents on Phase A facts | opening paragraph | [Phase B](../status/RETRACERX_PHASE_B_STATUS_COMPLETED.md), [Phase D](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| The two root causes of failures; the "eighth time" count | section 8 | [Phase A](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| Meaning of `[V]`, `[I]`, `[U]` | "Confidence tags" | all four STATUS documents |
| 12 versus 13 undirected relationship kinds | E1, A2-5 | [Phase A](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| The 982 drugs have connections | E16 | [Phase A](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| 7,236 versus 7,540 compounds | E21, A4-3 | [Phase A](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| 719 versus 717 matched diseases | E23, D27 | [Phase A](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| 3,969 versus 3,943 pairs; check both sides of a change | E26, A7-1, D34 | [Phase A](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| Stranded-drug counts mislabelled | ED3, C-D1 | [Phase D](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| Stranded-drug counts as measured | section 4, "A8/D35 DIS-reachability" | [Phase A](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| A missing key must stop the script and print the real keys | A5-1, A5-2 | [Phase A](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |

<!-- register-addition:start -->

### Corrections and additions from the reconciled register (added 4 December 2026)

This section was added after the module was written. Nothing above it has been removed or reworded. Where a statement above needed a correction, a note beginning "Correction added" stands directly below the paragraph, list or table that holds it. The source is the reconciled register in [docs/reconciliation/](../reconciliation/REGISTER.md): a list of 397 checked points, made by comparing the records of the chats in which the project was built with the code, the stored files and this walkthrough. Each point has an identifier such as R-A7-01, which links to the full entry and its evidence.

#### Statements in this module that are corrected

| Where | The module says | What is right | Register row |
|---|---|---|---|
| "Discrepancies and traps" | "with no split names attached. The order there is disease-cold, drug-cold, random, which is the order the measuring script uses" | This holds for the comment on line 3 of check_a8_reachability.py, but line 21 of the same script does attach split names, in the wrong order: it expects 23 stranded drugs for the random split and 20 for disease-cold, the reverse of the stored summary a8_reachability.json (20 and 23). Its last section also looks up a key, unreachable_positives, that the summary does not contain, so it prints every split as differing from the expected value. Do not treat this script's output as a check. | [R-A8-17](../reconciliation/register/A8.md#r-a8-17) |
| "Discrepancies and traps" | "Because the STATUS documents supersede them this loses nothing, but you cannot look the original up." | Something is lost: the order of commands for the early stages. The Phase A STATUS document gives commands only for stages A4 to A7 and for the second load of the graph (A3 step 5). For re-running earlier stages it refers to two handover notes and to section 11 of how-to v2, none of which is in the repository or its history; the README gives only the order of the phases. For stages A1 to A3 the commands must be rebuilt from each script's usage text and the chat records. | [R-A1x-01](../reconciliation/register/A1x.md#r-a1x-01) |

#### Points this module did not have

Each line is the title of a register entry that is still open, which means the problem is still in the repository or could not be ruled out without running the project. Three marks say where the point was first written down: ⚠ in the project's own STATUS documents; 💬 in the chat records; 🔴 nowhere, it was found while the register was being built. "Stops or misleads a re-run" means that someone rebuilding the project from a fresh copy would be halted, or would get a different result without being told.

**Belongs with section 1, "When two sources disagree, which one do you believe?"**

- 💬 The reload of the graph without answer-revealing edges happened on 26 July 2026, not 27 July as the status document says. ([R-A3-16](../reconciliation/register/A3.md#r-a3-16))
- 💬 The status document dates A7 and the filtered reload a day late; the stored files say 2026-07-26. ([R-A7-12](../reconciliation/register/A7.md#r-a7-12))
- 💬 The status document in the repository is not the one this chat produced; it is a merged version of unknown authorship. ([R-A8x-01](../reconciliation/register/A8x.md#r-a8x-01))
- 💬 A sentence in the status document says it replaces an earlier note that the document does not contain. ([R-A8x-02](../reconciliation/register/A8x.md#r-a8x-02))
- 💬 The change log dates step A8 one day before the step that came before it. ([R-A8x-03](../reconciliation/register/A8x.md#r-a8x-03))
- 💬 The report's reference list was only partly verified, and the searches are not in the transcript. ([R-E-62](../reconciliation/register/E.md#r-e-62))

**Belongs with no single section**

- 💬 The merged guide describes the download script's manifest and change check in ways the script does not match. ([R-A1x-02](../reconciliation/register/A1x.md#r-a1x-02))
- 💬 The A2 handover, the known-issues notes, the how-to corrections file and the Phase A guide are not in the repository. ([R-A2-28](../reconciliation/register/A2.md#r-a2-28))
- 💬 The A5 guide, the Phase A guide and the known-issues document named by the status document are not in the repository. ([R-A5-11](../reconciliation/register/A5.md#r-a5-11))
- 💬 The A6 guide named in the status document's inventory is not in the repository. ([R-A6-18](../reconciliation/register/A6.md#r-a6-18))

<!-- register-addition:end -->

---
*Re-checked on 2026-11-14 against commit `57edc92`, the files under `data/` and `artifacts/`, and the four STATUS documents in `docs/status/`.*

---

<a id="m01"></a>

## M1 · The thirty-second system — what ReTraceRx does, and the one thing it guarantees

<!-- register-addition:start -->

> **Added 4 December 2026.** This module has been compared with the reconciled register in [docs/reconciliation/](../reconciliation/REGISTER.md). 2 statements below carry a correction note directly underneath, and 1 further point is listed in the last section, "Corrections and additions from the reconciled register". The text written on 14 November 2026 is unchanged.

<!-- register-addition:end -->


### The short version

You type in a disease. ReTraceRx returns a ranked list of existing drugs that might treat it, and for each drug it points to specific chains of known biological facts that connect the drug to the disease. If it cannot find such evidence, it says so and returns nothing. It never returns a drug with made-up evidence.

That last sentence is the whole point of the project. The system was tested on three sets of exam diseases (134, 295 and 353 diseases). Across them it judged 7,304 drug suggestions, and not one cited evidence that failed to check out. What it does **not** do is find genuinely new drug uses better than chance, and neither does any system it was compared with. The project measured that honestly and worked out why. This module explains the system from start to finish, the mechanism behind the guarantee, and the reason new uses stay out of reach.

### Words used in this module

- **Drug repurposing**: finding a new disease that an already-approved drug could treat.
- **Indication**: a disease a drug is approved to treat. "Metformin is indicated for type 2 diabetes."
- **Knowledge graph**: a database made of **nodes** (things such as drugs, genes and diseases) and **edges** (known relationships between two things, such as "this drug blocks this gene's protein").
- **Path**: a chain of edges that leads from one node to another. A path from a disease to a drug is a piece of evidence that the two are biologically connected.
- **Hop**: one edge along a path. "Disease to gene to drug" is a two-hop path.
- **Large language model (LLM)**: a text-generating program such as the one used here, Qwen 3.5-9B. It produces fluent text and can state false things confidently.
- **Fabricated citation**: a reference to evidence that does not exist. The project's documents also call this hallucination.
- **Grounded**: restricted to answering from supplied evidence. The **grounded agent** is the system this project built. The **ungrounded LLM** is the same language model asked the same question with no graph to consult.
- **Retrieval**: the search step that collects candidate drugs and their paths from the graph before the language model sees anything.
- **Holdout**: a set of known-correct drug–disease pairs hidden from the system and used as exam questions. The project made three, called **splits**: random, drug-cold and disease-cold (M4).
- **Candidate list**: the 1,565 marketed drugs the system is allowed to suggest. The code calls it the whitelist.
- **Stratum A**: the exam questions whose answer was *not* already written in the original graph as an indication. These are the only fair test of finding something new. Stratum B is the rest.
- **Baseline**: a simpler system run on the same exam for comparison.
- **Abstention**: the system declining to answer.

### 1. What goes in and what comes out

The running system is a fixed sequence of five steps. Nothing in it loops or improvises.

| step | what happens | example |
|---|---|---|
| 1. Link | The disease text is matched to one node in the graph. Exact name match is tried first, then near-spellings, then a meaning-based match. If the match is weak the system offers alternatives or stops. | "type 2 diabetes" becomes node `MONDO_0005148` |
| 2. Retrieve | A graph search walks two hops out from the disease: first to genes associated with the disease, then to drugs that act on those genes. Only drugs on the candidate list are kept. The drugs are scored and the top 20 are kept, each with up to 3 of its best paths. | 233 drugs found for type 2 diabetes, per the Phase B record |
| 3. Reason | The language model is shown the top 10 drugs one at a time, each with its own paths, and must answer three things: which of these paths it cites, how confident it is (0 to 1), and whether the paths support the drug (yes or no). | one small answer per drug |
| 4. Verify | A separate piece of code re-checks every cited path. | see section 3 |
| 5. Assemble | Drugs the model supported, with checked citations, are returned in ranked order. If there are none, the system abstains and gives the reason. | ranked list, or "no candidate had support" |

The model is Qwen 3.5-9B, an openly downloadable language model, run on the project's own machine rather than through a commercial service. It is used as downloaded, with no extra training. It is run with settings that remove all randomness, so the same question gives exactly the same answer every time.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "It is run with settings that remove all randomness, so the same question gives exactly the same answer every time.". This is true only in part. The settings make one request repeatable, and a recorded check confirmed that for one pair of requests. Two complete runs over the same exam questions were not identical. The stored fabrication files count 314, 634 and 843 picks marked 'not supported' (disease-cold, random, drug-cold); the stored per-pick files of the confidence measurement, from a second run, count 315, 632 and 841. The way the model is loaded matters too: for the same ten diseases, the model loaded inside the Python process supported 62 of 100 picks, the served model 73. Register rows: [R-C-24](../reconciliation/register/C.md#r-c-24), [R-C-04](../reconciliation/register/C.md#r-c-04).

<!-- register-addition:end -->

The whole project is five phases of work, of which the running system above is the end product:

| phase | what it builds | covered in |
|---|---|---|
| A. Data | The knowledge graph, the exam questions, the candidate list | M3, M4, M5 |
| D, first part | A statistical baseline that predicts drug–disease links from the graph's shape alone | M6 |
| B. Retrieval | Steps 1 and 2 above | M7 |
| C. Agent | Steps 3 to 5 above, plus the ungrounded comparison | M8, M9 |
| D, second part | The exam results for every system | M10 |
| E. Serving | A web page and programming interface for trying it | M11 |

### 2. One graph has to do two jobs, and they conflict

The knowledge graph is called OptimusKG. The version used has 190,531 nodes and 21,813,816 edges. The project needs it for two things at once.

**Job one: the evidence library.** The system may only claim what it can cite, and a citation is a path through this graph.

**Job two: the exam.** To test whether the system can discover drug uses, you hide some known uses and see whether it finds them. The list of known uses comes from a public dataset called repoDB: 8,390 drug–disease pairs with an approved use, of which 3,943 could be matched to nodes in this graph.

The conflict is that the graph arrives with the answers already in it. It contains edges that directly say "this drug is indicated for this disease". A system allowed to read those would score perfectly by looking the answer up. So the project removed every edge saying that a drug treats, is used off-label for, or must not be used for a disease or symptom: 79,949 edges, including all 70,380 edges of any kind between a drug and a disease. The graph the system searches has no direct drug-to-disease edge left.

Removing the answers stops the system from reading them. It does not make the exam independent of the graph, and this is the subtle part. The project checked how many of its exam answers had been sitting in the graph as indication edges before removal:

- 3,752 of 3,969 matched pairs, which is 94.5%, were already indication edges.
- Those edges and the exam answers trace back to the same upstream database (DrugCentral is named as a source on 3,713 of the 3,752).
- Only 217 pairs, 5.5%, were not.

The project calls this **circularity**. When the system "finds" one of the 94.5%, it is rebuilding a fact the graph's makers already knew, using the genes and other facts that sit around that drug and disease in the graph. That is a real test of something, but it is not discovery. The small remainder, Stratum A, is the only place where finding the answer would mean finding something the graph did not already state. After the pairs are divided into the three exams, Stratum A contains 38 questions in the random exam, 31 in the disease-cold exam and 24 in the drug-cold exam.

Every result in this project has to be read with that split in mind. M4 covers how it was done.

### 3. The guarantee: a citation cannot be invented

Most systems that try to keep a language model honest either ask it nicely in the instructions or check its output afterwards and discard bad answers. ReTraceRx does something stricter. It makes an invented citation impossible to write in the first place. There are three parts.

**Part one: every path gets a fingerprint.** When the retrieval step collects a path, it computes a short identifier from the path's exact contents, such as `p_3fa9c1d2e0`. The same path always gets the same identifier, and any change to the path changes the identifier. The code is five lines in [b5_serialize.py](../../scripts/b5_serialize.py#L38-L42).

**Part two: the model can only pick from a list.** A language model writes its answer one small piece at a time. A technique called **guided decoding** lets the surrounding software restrict which pieces are allowed next, so that the finished answer is forced to fit a template. Here the template says the citations must be chosen from a fixed list (programmers call such a list an **enum**), and the list is exactly the identifiers of the paths retrieved for the one drug being judged. The model cannot type an identifier that is not on the list, because the software will not let those characters come out. It cannot even cite a real path that belongs to a different drug. The template is built in [c2_agent.py](../../scripts/c2_agent.py#L114-L143).

The template has no free-text field at all. The model returns only a list of up to three identifiers, a confidence number and a yes or no. The project learned the hard way that a free-text field can run on until the answer is cut off mid-way, so it removed it.

**Part three: a second check anyway.** After the model answers, separate code confirms that each cited identifier is one that was retrieved and that it still matches its path's contents ([c3_verify.py](../../scripts/c3_verify.py#L41-L53)). During testing, a sample of the retrieved paths is also looked up edge by edge in the graph database to confirm they exist ([c3_verify.py](../../scripts/c3_verify.py#L141-L153)). This is a safety net. Part two is what does the work.

**What was measured.** A "pick" is one drug judged for one disease.

| exam | diseases | picks | picks with a citation that failed checking | picks the model itself marked "not supported" | diseases where the system abstained |
|---|---|---|---|---|---|
| disease-cold | 134 | 1,290 | 0 | 314 | 3 |
| random | 295 | 2,733 | 0 | 634 | 17 |
| drug-cold | 353 | 3,281 | 0 | 843 | 21 |

Sources: the three files named `c3_faithfulness_<exam>_plus_true.json` in [data/phaseC/](../../data/phaseC/).

Three things about these numbers are easy to misread.

1. **About a quarter of picks are reported as "unfaithful", and that does not mean fabricated.** The result files give a figure of 0.23 to 0.26 per exam. Every one of those picks is the model saying "these paths do not support this drug". That is the model declining to vouch for a candidate, which is the behaviour you want. The count of picks where it claimed support and the citation failed is zero in all three exams.
2. **The ungrounded comparison scores 1.0 by definition.** The same language model asked without the graph has no paths to cite, so every one of its picks counts as uncited. The gap of 0.74 to 0.77 between the two systems shows that grounding makes checking possible. It does not show that the underlying model is poor.
3. **The confidence score is consistent with the model's own verdict, not with medical truth.** The model's confidence separates its supported picks from its unsupported ones almost perfectly (a score of 0.99 on a scale where 0.5 is coin-flipping and 1.0 is perfect; see [c8_calibration_disease_cold.json](../../data/phaseC/c8/c8_calibration_disease_cold.json)). But confidence and verdict are produced together by the same model in the same answer. The figure shows the model is self-consistent. Nobody has checked the confidence against whether the drug actually works.

What the guarantee covers, then, is narrow and solid: **every cited path is a real path in the graph.** It does not promise that the path is a good reason to use the drug.

### 4. Why no system finds genuinely new uses

Section 2 said Stratum A is the fair test of discovery. Here is how every system did on it. The measure is **mean reciprocal rank (MRR)**: for each exam question, find the position of the correct drug in the system's ranked list, take one divided by that position, and average over all questions. A system that always ranks the correct drug first scores 1.0. Each ranking is over the 1,565 candidate drugs, plus the correct drug when it is not one of them.

| system | random exam (38 questions) | disease-cold exam (31) | drug-cold exam (24) |
|---|---|---|---|
| Grounded agent | 0.0285 | 0.0018 | 0.0051 |
| Graph search and scoring only, no language model | 0.0110 | 0.0019 | 0.0052 |
| Statistical baseline (M6) | 0.0282 | 0.0036 | 0.0111 |
| Ungrounded LLM | 0.0287 | 0.0020 | 0.0082 |
| Drugs in shuffled order | 0.0040 | not run | not run |

Source: [d7_percell_ci.csv](../../artifacts/d7_stats/d7_percell_ci.csv), rows for stratum `A_independent` and mode `plus_true`.

All of these are close to zero. On the disease-cold exam, which the project treats as its main result, no system placed a single Stratum-A answer in its top 10. When the agent is compared with each other system question by question, none of the differences is statistically meaningful ([paired_summary.csv](../../data/phaseC/paired/paired_summary.csv); M10 explains how to read it).

For the two systems that rely on the graph search, the agent and the search-only baseline, the cause is that the correct drug almost never reaches the list the model gets to judge. Two limits stack on top of each other.

**Limit one: most of the answers are not on the candidate list.** The search only returns drugs on the 1,565-drug candidate list ([b3_retrieve.py line 109](../../scripts/b3_retrieve.py#L109)). Of the 93 Stratum-A questions across the three exams, the correct drug is on that list for only 14: 6 in the random exam, 4 in disease-cold and 4 in drug-cold. For the other 79 the search cannot return the right answer however far it walks.

**Limit two: the two-hop search misses the rest.** The search follows one pattern: disease to an associated gene, then gene to a drug that acts on it. A drug connected to the disease only through a longer chain, for example through a second gene or a biological pathway, is invisible to it. Of the 14 questions that survive limit one, the search found the correct drug for 1.

That single find is worth a closer look, because it is the agent's only Stratum-A success (it ranked the drug first). The pair is valproic acid for epilepsy. It counts as Stratum A because it was not an *indication* edge in the original graph, but it *was* present as an "off-label use" edge, which was also removed. So even the one hit is not a new discovery.

The statistical baseline and the ungrounded model do not depend on the search, and they are near zero for their own reasons, which M6 and M9 cover.

The project's stated next step is to extend the search to three hops. A plain three-hop search was tried and did not finish in the 90-second time limit, because many diseases are linked to more than a thousand genes and each extra hop multiplies the work. M7 and M12 discuss what a workable version would need. Note what limit one implies, though: a longer search can only help with questions whose answer is on the candidate list.

### How the code does it

- The five steps are five functions in [c2_agent.py](../../scripts/c2_agent.py): `link_node`, `retrieve_node`, `reason_node`, `verify_node` and `assemble_node`. The file's opening comment ([lines 2 to 33](../../scripts/c2_agent.py#L2-L33)) states the agent's job in the author's words: to justify, re-order, demote and abstain, not to recover new drugs.
- The agent reaches the graph only through helper functions in [b6_tools.py](../../scripts/b6_tools.py#L44-L69) (`link_entity`, `retrieve_candidates`, `score_pair`), which wrap the linking, search and scoring code from Phase B.
- The search pattern and its limits are settings in [b3_metapath.json](../../data/retrieval/b3_metapath.json): minimum and maximum path length are both 2, at most 500 paths, 90-second time limit. The numbers "top 20 drugs, 3 paths each" are `TOP_K` and `TOP_M` in [b4_config.json](../../data/retrieval/b4_config.json). "Top 10 judged" is `REASON_TOP_K` in [c0_config.py](../../scripts/c0_config.py#L114).
- Randomness is removed by two settings sent with every request to the model: temperature 0, which makes it always choose its single most likely next piece of text, and a fixed starting number for any remaining random choices (a **seed**, here 20260727). See [c1_reasoner.py](../../scripts/c1_reasoner.py#L188). A recorded check confirmed two identical requests gave byte-for-byte identical answers ([e1_healthcheck.json](../../data/phaseE/e1_healthcheck.json)).
- Whether an exam question is Stratum A is decided in one line of the scoring code ([d3_evaluate_kge.py line 84](../../scripts/d3_evaluate_kge.py#L84)): a pair is "circular" only if it was a removed edge of the kind `INDICATION` between a drug and a disease.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "Randomness is removed by two settings sent with every request to the model". This is true only in part. The two settings are sent only when the model is reached through the vLLM server. That happens only if the setting REASONER_BACKEND is set to vllm by hand; the Phase E session file serve_env.sh sets it, and the session lines for Phases A to D do not. Otherwise the Phase C scripts load the model inside the Python process, which gives different answers. The recorded check compares one pair of identical requests; two complete runs stored in the repository differ by one or two picks per exam. Register rows: [R-C-03](../reconciliation/register/C.md#r-c-03), [R-C-24](../reconciliation/register/C.md#r-c-24).

<!-- register-addition:end -->

### Files to read, in order

1. [ReTraceRx_architecture_simple_clean.svg](../../ReTraceRx_architecture_simple_clean.svg): a one-picture view of the agent and its tools. [ReTraceRx_architecture.svg](../../ReTraceRx_architecture.svg) shows all five phases.
2. The report, sections 1 to 3: `git show cf4ef46:ReTraceRx_Report.md`.
3. [c2_agent.py](../../scripts/c2_agent.py#L2-L33), the opening comment, then the function `_build_candidate_prompt` on [lines 114 to 143](../../scripts/c2_agent.py#L114-L143). Those thirty lines are the guarantee.
4. [c3_faithfulness_disease_cold_plus_true.json](../../data/phaseC/c3_faithfulness_disease_cold_plus_true.json): the top of the file holds the totals quoted in section 3.
5. [a5_circularity.json](../../data/manifest/a5_circularity.json): the 94.5% measurement, in a file short enough to read in full.

### Discrepancies and traps

Marks: ⚠ = already recorded in the project's STATUS documents; 🔴 = found by this walkthrough and recorded nowhere else.

- 🔴 **"Stratum-A retrieval is zero on all three exams" is not what the scoring files show.** The Phase B STATUS document, the report (section 6) and the [README](../../README.md#L187) say the two-hop search finds none of the Stratum-A answers, and present this as true by definition because such a drug "lacks a shared disease-gene". Under the definition the scoring code actually uses, one of the 38 Stratum-A answers in the random exam is found (valproic acid for epilepsy), and the agent ranks it first. That is why the agent's top-10 rate on that exam is 1 in 38 and not zero. The cause is two different definitions. The scoring code treats a pair as already-known only if it was an `INDICATION` edge ([d3_evaluate_kge.py line 84](../../scripts/d3_evaluate_kge.py#L84)). The Phase B script that produced the "zero" treats a pair as already-known if it was any removed drug–disease edge, including off-label use ([b7_stratumA.py lines 12 to 21](../../scripts/b7_stratumA.py#L12-L21); the comment on line 12 says "indication rows" but the filter on line 14 keeps every drug–disease row). Why it matters: "Stratum A" does not mean exactly the same set of questions in Phase B as in the final results, and "zero by definition" overstates it. Checked by joining [d4_perquery_kge_plus_true.csv](../../artifacts/d4_harness/d4_perquery_kge_plus_true.csv) with [b7_random_perquery.csv](../../data/retrieval/b7_random_perquery.csv) and looking the pair up in [removed_edge_ids.csv](../../data/holdout/removed_edge_ids.csv). Listed in the [M12 register](#m12).
- 🔴 **Stratum A is "not an indication edge", not "no shared gene".** The report describes a circular pair as one where the drug and disease share a gene, and a Stratum-A pair as one that does not. The measurement in [a5_circularity.json](../../data/manifest/a5_circularity.json) and the scoring code define it purely by whether the pair existed as an indication edge. The shared-gene description is an explanation of why two-hop search tends to find circular pairs. It is not how pairs were sorted.
- ⚠ **Most Stratum-A answers are outside the candidate list, which a longer search cannot fix.** The STATUS documents record the counts (Phase D notes that about 84% of these answers are not candidates; Phase B lists the same narrowing step by step). They still describe three-hop search as the only way to raise Stratum-A retrieval above zero. That holds for the 14 answers on the list and not for the other 79, because the search discards any drug not on the list. Checked against [candidate_whitelist_reachable.csv](../../data/holdout/candidate_whitelist_reachable.csv) and [b3_retrieve.py line 109](../../scripts/b3_retrieve.py#L109).
- ⚠ **The ungrounded model's 1.0 is a definition, not a measurement of how often it is wrong.** The result files label it "by construction (no paths)". Do not quote the 0.74 to 0.77 gap as "the grounded system is that much more accurate".
- ⚠ **The 0.99 confidence score measures self-consistency.** The STATUS documents and the report both say so. It is not evidence that confident picks are medically correct.

### Where this is recorded

| statement | ID | document |
|---|---|---|
| All drug–disease edges removed, 79,949 edges in total | E3, D29 | [Phase A](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| 94.5% circularity; lead with the 217 | section 4 "Circularity"; D22 | [Phase A](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| Stratum A is the primary result | D-D12 | [Phase D](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| Citations restricted to a list at generation time | D-C3 | [Phase C](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| One drug per model call | D-C5 | [Phase C](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| No free-text field in the template | D-C4, E-C4 | [Phase C](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| One shared fingerprint function | D-B18 | [Phase B](../status/RETRACERX_PHASE_B_STATUS_COMPLETED.md) |
| The three verifier checks | D-C6 | [Phase C](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| "Unfaithful" split into declined versus failed citation | D-D24; C-2 | [Phase D](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md); [Phase C](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| Ungrounded 1.0 is by construction | C-3 | [Phase C](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| Confidence score is self-consistency | OB-C7, C-6 | [Phase C](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| No randomness: temperature 0 and seed 20260727 | D-C14 | [Phase C](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| Search limited to two hops; three hops timed out | D-B11, E-B9 | [Phase B](../status/RETRACERX_PHASE_B_STATUS_COMPLETED.md) |
| Search returns only candidate-list drugs | D-B12 | [Phase B](../status/RETRACERX_PHASE_B_STATUS_COMPLETED.md) |
| Stratum-A retrieval reported as zero | section 4 "B7 Stratum-A"; C-1 | [Phase B](../status/RETRACERX_PHASE_B_STATUS_COMPLETED.md) |
| About 84% of Stratum-A answers are not candidates | ED6, D-D14 | [Phase D](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| Three-hop search as the next step | OB-1 | [Phase B](../status/RETRACERX_PHASE_B_STATUS_COMPLETED.md) |

<!-- register-addition:start -->

### Corrections and additions from the reconciled register (added 4 December 2026)

This section was added after the module was written. Nothing above it has been removed or reworded. Where a statement above needed a correction, a note beginning "Correction added" stands directly below the paragraph, list or table that holds it. The source is the reconciled register in [docs/reconciliation/](../reconciliation/REGISTER.md): a list of 397 checked points, made by comparing the records of the chats in which the project was built with the code, the stored files and this walkthrough. Each point has an identifier such as R-A7-01, which links to the full entry and its evidence.

#### Statements in this module that are corrected

| Where | The module says | What is right | Register row |
|---|---|---|---|
| "How the code does it" | "Randomness is removed by two settings sent with every request to the model" | The two settings are sent only when the model is reached through the vLLM server. That happens only if the setting REASONER_BACKEND is set to vllm by hand; the Phase E session file serve_env.sh sets it, and the session lines for Phases A to D do not. Otherwise the Phase C scripts load the model inside the Python process, which gives different answers. The recorded check compares one pair of identical requests; two complete runs stored in the repository differ by one or two picks per exam. | [R-C-03](../reconciliation/register/C.md#r-c-03), [R-C-24](../reconciliation/register/C.md#r-c-24) |
| Section 1 | "It is run with settings that remove all randomness, so the same question gives exactly the same answer every time." | The settings make one request repeatable, and a recorded check confirmed that for one pair of requests. Two complete runs over the same exam questions were not identical. The stored fabrication files count 314, 634 and 843 picks marked 'not supported' (disease-cold, random, drug-cold); the stored per-pick files of the confidence measurement, from a second run, count 315, 632 and 841. The way the model is loaded matters too: for the same ten diseases, the model loaded inside the Python process supported 62 of 100 picks, the served model 73. | [R-C-24](../reconciliation/register/C.md#r-c-24), [R-C-04](../reconciliation/register/C.md#r-c-04) |

#### Points this module did not have

Each line is the title of a register entry that is still open, which means the problem is still in the repository or could not be ruled out without running the project. Three marks say where the point was first written down: ⚠ in the project's own STATUS documents; 💬 in the chat records; 🔴 nowhere, it was found while the register was being built. "Stops or misleads a re-run" means that someone rebuilding the project from a fresh copy would be halted, or would get a different result without being told.

**Belongs with section 1, "What goes in and what comes out"**

- 💬 The served model and the in-process model give different answers, although documents and comments call them numerically consistent. *Stops or misleads a re-run.* ([R-C-04](../reconciliation/register/C.md#r-c-04))

<!-- register-addition:end -->

---
*Re-checked on 2026-11-14 against commit `57edc92`, the files under `data/` and `artifacts/`, and the four STATUS documents in `docs/status/`.*

---

<a id="m02"></a>

## M2 · Repo anatomy & run order — how one flat folder holds a five-phase pipeline

<!-- register-addition:start -->

> **Added 4 December 2026.** This module has been compared with the reconciled register in [docs/reconciliation/](../reconciliation/REGISTER.md). 5 statements below carry a correction note directly underneath, and 7 further points are listed in the last section, "Corrections and additions from the reconciled register". The text written on 14 November 2026 is unchanged.

<!-- register-addition:end -->


### The short version

All the code is in one folder, [scripts/](../../scripts/), with no sub-folders. Each file's name starts with a letter and a number that say which phase and stage of the project it belongs to, so `a7_leakage_holdout.py` is Phase A, stage 7. The phases are not run in alphabetical order. The real order is **A, then the first two stages of D, then B, then C, then the rest of D, then E**.

The repository stores the code, the settings and the small result files. It does not store the large things: the knowledge graph, the graph database, the trained models or the search index. So after downloading the repository you can read every result the project reported, but you cannot re-run any stage until you rebuild those large files from Phase A onward on a machine with a suitable graphics card.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "you cannot re-run any stage until you rebuild those large files from Phase A onward". This is true only in part. Some late analysis steps can be re-run straight after a download, because they read only the stored per-question tables in the folder artifacts/d4_harness (one row per exam question and system, giving the rank of the true drug). They are d7_bootstrap_ci.py, which works out the uncertainty ranges, and c5_paired_delta.py, which compares two systems question by question and only prints its result. The error-analysis script d8_error_analysis.py is the same, once it has been committed. These need the Python environment, but no graph, graph database or trained model.

<!-- register-addition:end -->

### Words used in this module

- **Script**: one file of code that is run as a single step.
- **Virtual environment**: a private folder of installed Python software, so that one project's software versions do not interfere with another's. This project uses two, called `.venv-data` and `.venv-serve`.
- **Lockfile**: a text file listing the exact version of every installed software package, so the same set can be installed again later. An exact version in such a file is called a **pin**.
- **Import**: one code file loading and using code from another. If file X imports file Y, changing Y can break X.
- **Seed**: a fixed starting number given to anything that uses randomness, so it makes the same "random" choices every time.
- **Container**: a packaged, self-contained program run by a tool called Docker. This project runs two programs that way.
- **Neo4j**: the graph database program that stores the knowledge graph and answers path searches (M5).
- **vLLM**: the program that loads the language model onto the graphics card and answers requests to it (M8, M11).
- **GPU**: a graphics card, needed here to run the language model and to train the statistical baseline. Its memory is called VRAM.
- **Tracked file**: a file that Git, the version-history tool, saves in the repository. A file listed in `.gitignore` is deliberately not saved.
- **Repository root**: the top folder of the repository, the one that contains `README.md`.
- **Embedding model (KGE)**: the statistical baseline from M1 that learns a list of numbers for every node in the graph and predicts missing edges from them. The project's documents call it the KGE, for knowledge-graph embedding (M6).
- **Harness**: the single piece of scoring code that every system is tested with (M9).

### 1. Everything is in one folder, and the file name tells you where it belongs

The top level of the repository:

| folder or file | what it holds |
|---|---|
| [scripts/](../../scripts/) | All 86 code files, in one flat list |
| [data/](../../data/) | Small input files, bookkeeping files, the exam questions, and results from Phases B, C and E |
| [artifacts/](../../artifacts/) | Results and small metadata files from Phase D |
| [docs/](../) | The format agreement between search and reasoning (M7), the four STATUS documents, and this walkthrough |
| `requirements-*.lock` | Four lockfiles (section 3) |
| [README.md](../../README.md), two `.svg` pictures | The public summary and two architecture diagrams |

Inside [scripts/](../../scripts/), read the first letter and number of a file name as "phase and stage":

| phase | files | what the phase produces | modules |
|---|---|---|---|
| A. Data | `a1_` to `a8_` (39 files) | The cleaned graph, loaded into Neo4j with the answer edges removed; the exam questions; the list of 1,565 candidate drugs; lookup tables between naming systems | M3, M4, M5 |
| D, early. Baseline model | `d1_assemble_kge_data.py`, `d2_train_kge.py`, `d2_verify_ranking.py` | One trained embedding model per exam | M6 |
| B. Retrieval | `b0_` to `b7_` (12 files) | Disease-name matcher, two-hop graph search, scoring, the evidence format, three helper functions for the agent | M7 |
| C. Agent | `c0_` to `c8_` (14 files) | The agent, the citation checker, the comparison systems, and the measurements of fabrication and abstention | M8, M9 |
| D, late. Results | `d3_evaluate_kge.py`, `d4_harness.py`, `d5b_auroc_kge.py`, `d7_bootstrap_ci.py` | Scores for every system, with their uncertainty ranges | M10 |
| E. Serving | `e0_` to `e4_` (8 files) | Start-up checks, the two containers, a programming interface and a web page | M11 |

Four things about the naming will otherwise confuse you.

**Some stage numbers have no file.** There is no `c4`, `c7`, `d6`, `e3`, `e5` or `e6` file. (The `d8` file, `d8_error_analysis.py`, was missing until the project's author supplied it on 2026-11-14.) Stage C4 (the citation restriction) is a few lines inside `c1_reasoner.py` and `c2_agent.py`, not a file of its own. Stage D6 (the table comparing all systems) was put together by hand from what the other Phase D scripts printed to the screen. Stage C7 (people scoring the agent's suggestions without knowing which system made them), the Phase E dashboard (`e5`) and the one-off demo picker (`e6`) were dropped on purpose. The others are described in project documents but are not in the repository. See the discrepancies section for each.

**A prefix names what the file is for, not always when it ran.** `a5_key_probe.py`, `a6_dis_headroom.py` and `a6_freeze_keys.py` were run during stage A2, because they measure things that stages A5 and A6 would later depend on. The Phase A STATUS document lists their output files under stage A2.

**A few files exist in two versions.** `a1_pin_okg.py` and `a1_pin_okg_2.py`, `a1_census_okg.py` and `a1_census_okg_2.py`, `a2_source_policy.py` and `a2_source_policy_2.py`. M3 explains which of each pair is the one to use.

**Some files are not pipeline stages at all:**

| kind | files |
|---|---|
| Settings loaded into your command-line session | `okg_env.sh`, `neo4j_env.sh`, `serve_env.sh` |
| Environment builders | `b0_env_phaseB.sh`, `e0_bootstrap.sh` |
| Shared code that other scripts import | `a2_common.py`, `a3_common.py`, `c0_config.py`, `e0_config.py` |
| One-off investigations kept for the record | `a1_diag_gene.py`, `a2_diag_undirected.py`, `a2_diag_dis_keys.py`, `a8_edgeless_check.py`, `a8_reachability_check.sh`, `check_a8_reachability.py`, `check_holdout_negatives.py`, `dump_c5_evaluate_head.sh` |
| Quick "does it start" tests | `c1_smoke_reasoner.py`, `c2_smoke_agent.py`, `e2_smoke_api.py`, `d2_verify_ranking.py` |
| A builder of a miniature fake dataset for testing stage A2 | `a2_fixture.py` |

### 2. The run order, and the two places it is not what you would guess

The order is: **A, then D1 and D2, then B, then C, then D3 to D7, then E.**

Phase D is split in two, and there are two reasons.

**The embedding model has to exist before Phase B.** The scoring step in Phase B ([b4_rank.py](../../scripts/b4_rank.py)) combines three numbers for each candidate drug, and one of them is the embedding model's score for that drug and disease. So the model must be trained first. That is why stages D1 (prepare its training data) and D2 (train it) run straight after Phase A. The project trains each model once and reuses the same saved file everywhere a score is needed, so there is never a second copy that could differ.

**The results table cannot be finished until Phase C.** Two of the systems being compared, the grounded agent and the ungrounded language model, are built in Phase C. So the scoring stages of Phase D run last.

The way those Phase C systems are scored is worth knowing now. The scoring code, [d4_harness.py](../../scripts/d4_harness.py), was written in Phase D and then treated as finished. Phase C does not edit it. A small separate file, [c5_run.py](../../scripts/c5_run.py), loads the scoring code, adds the Phase C systems to its list of things it can score, and then runs it unchanged. The benefit is that the embedding model's scores from before Phase C can be reproduced exactly afterwards, which shows the scoring did not quietly change. M9 covers this.

### 3. Two Python environments, four lockfiles, two containers

**Two environments.** `.venv-data` is used for Phases A to D. `.venv-serve` is used for Phase E. Both use Python 3.12. Neither folder is stored in the repository; you create them.

**Four lockfiles.** Each phase added software, and a new lockfile was saved each time, so each file contains everything in the one before it plus more.

| lockfile | packages | what it added | notable versions |
|---|---|---|---|
| [requirements-data.lock](../../requirements-data.lock) | 78 | Phase A and D: data handling, the Neo4j connector, the embedding-model library | `polars 1.42.1`, `pykeen 1.11.1`, `torch 2.13.0`, `neo4j 6.2.0`, `pyarrow 25.0.0` |
| [requirements-phaseB.lock](../../requirements-phaseB.lock) | 92 | Disease-name matching | `faiss-cpu 1.14.3`, `rapidfuzz 3.14.5`, `transformers 4.57.6` |
| [requirements-phaseC.lock](../../requirements-phaseC.lock) | 132 | The agent and the citation restriction | `langgraph 1.2.10`, `xgrammar 0.2.3`, `transformers 5.14.1` |
| [requirements-serve.lock](../../requirements-serve.lock) | 166 | The web page and programming interface | `fastapi 0.141.1`, `streamlit 1.61.1`, `openai 2.53.0`, `pyarrow 24.0.0` |

Two points about how these files come to exist. First, they are snapshots, not recipes: each was produced by installing software and then asking the installer to list what ended up installed. Second, one package matters more than the rest. `torch` is the library that runs models on the GPU, and installing other packages can silently replace it with a different build. Every environment-building script therefore checks the `torch` version before and after it installs anything, and stops if it moved ([b0_env_phaseB.sh](../../scripts/b0_env_phaseB.sh#L14-L26), [e0_bootstrap.sh](../../scripts/e0_bootstrap.sh#L35-L53)).

Notice also that `transformers`, the library that loads language models, jumps from version 4.57.6 to 5.14.1 between Phase B and Phase C. The language model used in Phase C was too new for the older version.

**Two containers.** Neo4j runs in a container named `retracerx-neo4j`, and vLLM runs in one named `retracerx-vllm`. Everything else runs directly on the machine from the Python environments and talks to the containers over local network ports. The vLLM container is started from an exact, fingerprinted copy of its software, so that a later update to vLLM cannot change the system's behaviour ([c1_serve_vllm_fp16.sh line 24](../../scripts/c1_serve_vllm_fp16.sh#L24)).

**Hardware.** The README asks for one GPU with at least 24 GB of memory, and the start-up check refuses anything under about 22 GB ([e0_config.py line 29](../../scripts/e0_config.py#L29)). The language model's weights take about 18 GB. The machine the project was actually built on had a larger card: the recorded start-up check shows 45.0 GB ([e1_healthcheck.json](../../data/phaseE/e1_healthcheck.json)).

### 4. What is stored in the repository, and what you must rebuild

The file [.gitignore](../../.gitignore) lists what is deliberately left out. The table shows both sides.

| stored in the repository | not stored; must be rebuilt or downloaded |
|---|---|
| [data/manifest/](../../data/manifest/): 31 bookkeeping and decision files | `data/okg_cache/`: the downloaded knowledge graph (877 MB per the Phase A record) |
| [data/holdout/](../../data/holdout/): the exam questions, the list of removed edges, the candidate lists, the lookup tables | `data/canon/`: the cleaned copy of the graph |
| [data/gold/](../../data/gold/): the known drug–disease pairs | `data/kge_triples.tsv`: the graph written out as 21.7 million lines for training |
| [data/sources/](../../data/sources/): three downloaded source files | `neo4j/`: the graph database's own storage |
| [data/retrieval/](../../data/retrieval/): search settings and search results | `data/retrieval/faiss_disease.index` and its companion table: the index used for meaning-based name matching |
| [data/phaseC/](../../data/phaseC/), [data/phaseE/](../../data/phaseE/): fabrication, abstention and start-up check results | any file ending `.pkl`: the trained embedding models |
| [artifacts/](../../artifacts/): per-system scores, per-question ranks, uncertainty ranges, training metadata | any file ending `.tsv.gz`: the compressed tables the model library writes inside each model's data folder |
| | `logs/`, `.venv-data/` |

What this means in practice:

- **You can check every reported number without running anything.** The result files are all there. M1 and M10 point to them.
- **You cannot re-run retrieval, the agent or any scoring from a fresh download.** Each of those needs the graph database and a trained model, and neither is stored. The model data folders under [artifacts/kge_data/](../../artifacts/kge_data/) look complete but each contains only a 1.4 KB header file named `base.pth`. Nothing else in those folders was ever committed.
- **Rebuilding starts at Phase A.** The graph is downloaded again from its public archive and checked against the fingerprints stored in [okg_manifest.json](../../data/manifest/okg_manifest.json) (M3).

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "The graph is downloaded again from its public archive and checked against the fingerprints stored in [okg_manifest.json]". This is not right. No script compares a fresh download with the SHA-256 fingerprints stored in the download manifest okg_manifest.json. The download script that works, a1_pin_okg_2.py, compares only the release number with the stored manifest, checks each file against the checksum the public archive publishes (which disagrees for 27 of the 41 files), and then writes the manifest afresh. It needs the options --all (the default set is 9 files, the stored manifest lists 41) and --allow-checksum-dispute. To confirm the bytes are unchanged, compare the rewritten manifest's sha256 values with the committed ones. Register rows: [R-A1-01](../reconciliation/register/A1.md#r-a1-01), [R-A1-03](../reconciliation/register/A1.md#r-a1-03), [R-A1-04](../reconciliation/register/A1.md#r-a1-04).

<!-- register-addition:end -->

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "each contains only a 1.4 KB header file named `base.pth`. Nothing else in those folders was ever committed.". This is true only in part. Each of the three folders (one per exam) holds three committed files: a header file base.pth of about 1.4 KB in a train_factory sub-folder, a second one in a test_factory sub-folder, and a small summary file d1_meta.json written by the data-assembly script, which records the number of training rows and of exam pairs that can and cannot be scored. The large tables the headers belong to end in .tsv.gz and are not stored. The conclusion stands: the folders cannot be used for training or ranking as they are.

<!-- register-addition:end -->

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "You cannot re-run retrieval, the agent or any scoring from a fresh download.". This is true only in part. This is true of the steps that produce a system's ranks: d3_evaluate_kge.py, d5b_auroc_kge.py and the scoring code d4_harness.py load a trained embedding model, and the agent needs the graph database and the language model. It is not true of the steps that work on ranks already stored. The uncertainty-range script d7_bootstrap_ci.py and the system-comparison script c5_paired_delta.py read only the stored per-question tables in artifacts/d4_harness, so they run from a fresh download once the Python environment is installed. So will the error-analysis script d8_error_analysis.py, once committed.

<!-- register-addition:end -->

### 5. The files that other files depend on

Most scripts stand alone: they read files and write files. A few are loaded by other scripts, so a change to one of them reaches further than it looks. Know these before you edit anything.

| shared file | who loads it | why it matters |
|---|---|---|
| [a2_common.py](../../scripts/a2_common.py), [a3_common.py](../../scripts/a3_common.py) | The stage A2 and A3 scripts and their checkers | The scripts that write files and the scripts that check them take names and helper functions from the same place, so the two cannot drift apart |
| [b5_serialize.py](../../scripts/b5_serialize.py) | [c2_agent.py](../../scripts/c2_agent.py#L44), [c3_verify.py](../../scripts/c3_verify.py#L31), [b6_tools.py](../../scripts/b6_tools.py#L24) | Holds `compute_path_id`, the function that fingerprints an evidence path (M1, section 3). The agent and the checker must use this one copy. If there were two copies and they differed slightly, every real citation would look invented |
| [b6_tools.py](../../scripts/b6_tools.py) | The agent, the fabrication measurement, the ungrounded comparison, the programming interface | The only doorway from Phases C and E into the search code |
| [d3_evaluate_kge.py](../../scripts/d3_evaluate_kge.py) | [d4_harness.py](../../scripts/d4_harness.py#L39), [d5b_auroc_kge.py](../../scripts/d5b_auroc_kge.py#L30), [check_holdout_negatives.py](../../scripts/check_holdout_negatives.py#L23) | It is a stage, but the later scoring scripts reuse its loading and scoring functions. Loading it also loads the heavy model libraries |
| [d4_harness.py](../../scripts/d4_harness.py) | [c5_run.py](../../scripts/c5_run.py#L14) | The scoring code described in section 2 |
| [c0_config.py](../../scripts/c0_config.py) | The Phase C scripts | Phase C's file locations, model name, seed and limits |
| [e0_config.py](../../scripts/e0_config.py) | The Phase E checks and the programming interface | Phase E's file locations, ports and limits |

The last two do the same job for different phases and **do not share anything**. `e0_config.py` repeats Phase C's values by typing them out again, and it finds the vLLM software fingerprint, the access key and the model's served name by searching the text of the start-up script ([e0_config.py lines 83 to 141](../../scripts/e0_config.py#L83-L141)). If you change one of those values in one place, check the other.

### 6. The fixed starting numbers (seeds)

| seed | where it is used |
|---|---|
| 20260727 | Choosing the exam questions ([a7_leakage_holdout.py line 68](../../scripts/a7_leakage_holdout.py#L68)); every request to the language model ([c0_config.py line 75](../../scripts/c0_config.py#L75), [c1_serve_vllm_fp16.sh line 37](../../scripts/c1_serve_vllm_fp16.sh#L37)); the uncertainty ranges on recovery scores, fabrication rates and system-versus-system differences ([d7_bootstrap_ci.py line 35](../../scripts/d7_bootstrap_ci.py#L35), [c3_faithfulness_eval.py line 54](../../scripts/c3_faithfulness_eval.py#L54), [c5_paired_delta.py line 51](../../scripts/c5_paired_delta.py#L51)); choosing which paths to spot-check in the graph ([c3_verify.py line 141](../../scripts/c3_verify.py#L141)) |
| 42 | Training the embedding models ([d2_train_kge.py line 131](../../scripts/d2_train_kge.py#L131)) |
| 0 | The uncertainty ranges on the embedding model's ability to tell true pairs from failed ones ([d5b_auroc_kge.py line 60](../../scripts/d5b_auroc_kge.py#L60)); the shuffled-order comparison system ([d4_harness.py line 77](../../scripts/d4_harness.py#L77)) |

### How the code does it

**Start every session the same way.** The scripts assume a specific set-up, given in the [README](../../README.md#L108-L122):

```bash
# Phases A to D
export PATH="$HOME/.local/bin:$PATH"
source .venv-data/bin/activate && source scripts/okg_env.sh
export PYTHONPATH="$PWD/scripts"
docker start retracerx-neo4j && source scripts/neo4j_env.sh   # when the graph is needed
```

For Phase E, activate `.venv-serve` instead and also run `source scripts/serve_env.sh`, which starts both containers and waits for them.

What each line is for:

- `source .venv-data/bin/activate` switches to the project's private Python software.
- `source scripts/okg_env.sh` sets three values that say where to download the graph from and where to keep it ([okg_env.sh](../../scripts/okg_env.sh)).
- `export PYTHONPATH="$PWD/scripts"` is what lets one script import another by its bare file name. Without it, the imports in section 5 fail.
- `source scripts/neo4j_env.sh` starts the database container if it is stopped, waits until it answers, and then prints two checks: that the path-search add-on (called APOC) is installed, and that the database holds exactly 50 kinds of relationship. Fifty means it is the version with the answer edges removed. Any other number triggers a printed warning that you may be on the unfiltered graph ([neo4j_env.sh lines 39 to 64](../../scripts/neo4j_env.sh#L39-L64)).

**Always run from the repository root.** Scripts in Phases A, B and D refer to files by paths such as `data/holdout/...`, which only resolve from the top folder. `c0_config.py` takes "the folder you are standing in" as the project location ([line 28](../../scripts/c0_config.py#L28)). `e0_config.py` instead works out the location from where the file itself sits ([line 18](../../scripts/e0_config.py#L18)), so only Phase E is safe to run from elsewhere.

**How the serving environment is built.** [e0_bootstrap.sh](../../scripts/e0_bootstrap.sh) creates `.venv-serve`, installs everything in the Phase C lockfile, records the `torch` version, installs the web packages while forbidding any change to `torch`, confirms `torch` did not move, and finally writes `requirements-serve.lock`.

### Files to read, in order

1. [README.md, "Reproduce the pipeline"](../../README.md#L104-L133): the run order in the author's words.
2. [.gitignore](../../.gitignore): fourteen lines that define what is missing from a fresh download.
3. [c0_config.py](../../scripts/c0_config.py) and [e0_config.py](../../scripts/e0_config.py): read both from the top. Notice they repeat each other.
4. [c5_run.py](../../scripts/c5_run.py): 23 lines showing how Phase C systems are added to the Phase D scoring code without editing it.
5. [e0_bootstrap.sh](../../scripts/e0_bootstrap.sh): how an environment is built so that `torch` cannot change.

### Discrepancies and traps

Marks: ⚠ = already recorded in the project's STATUS documents; 🔴 = found by this walkthrough and recorded nowhere else.

- 🔴 **The README lists files that are not in the repository.** Its layout section and run table name `e6_pick_demos.py`, `e5_dashboard.py`, `docker-compose.phaseE.yml`, scripts for stages D6 and D8 (written as `d3..d8_*.py`) and `ReTraceRx_Report.md` ([README lines 43 to 58](../../README.md#L43-L58), [line 152](../../README.md#L152)). None was present when this walkthrough was checked; the D8 script was supplied by the author afterwards and is now in `scripts/`. Two of these absences are deliberate, according to the project's author (2026-11-14): the dashboard (`e5_dashboard.py`) was judged unnecessary and dropped, and `e6_pick_demos.py` was a one-off helper used to prepare the demo examples and then removed because it was not needed afterwards. It was committed and deleted in commit `3ad9e38`, so it can still be read with `git show 3ad9e38^:scripts/e6_pick_demos.py`. The compose file and a D6 script appear in no commit, so they cannot be recovered from this repository. What needs correcting is therefore the README, which still lists all of them. The compose file matters more, because [e1_up.sh](../../scripts/e1_up.sh#L12) starts the containers through the missing compose file, so the README's Phase E instructions fail at that step. Checked with `git log --all --name-only`. See M12 register items A2 and A3.
- 🔴 **The README says `data/` and `artifacts/` are not stored; most of them are.** [README line 55](../../README.md#L55) labels both "generated / mounted (gitignored)". In fact 91 files under `data/` and 77 under `artifacts/` are tracked, and [.gitignore](../../.gitignore) excludes only the specific large items in section 4. The practical trap runs the other way: because the folders are there, the embedding-model data folders look usable when they hold only a header file. Checked with `git ls-files`.
- 🔴 **The Phase C STATUS document describes a folder layout that does not exist.** It places the Phase C code under `phaseC/scripts/` and extra material under `phaseC/stretch/`. The repository has only the flat [scripts/](../../scripts/) folder. The project's author confirms (2026-11-14) that a `phaseC/` folder was never created and the Phase C scripts have always lived directly in `scripts/`, so the paths in the STATUS document and in the comments below describe a layout that was planned and not used; nothing was moved or lost. Separately, the same document lists files as "built and parked" that are absent: `c7_generate.py`, `c7_aggregate.py`, `c7_rubric.md`, the files under `S1_serving/` other than the one start-up script, and the `property_tool/` files. None of them appears anywhere in the repository's history, so they were never committed here. For the three `c7_` files this is deliberate: the author confirms (2026-11-14) that the blinded-plausibility step (C7) was dropped, because the agent's results with a two-hop search did not justify it. The STATUS document still describes it as "deferred" with scripts ready. References to the unused layout remain in comments and usage notes: [c0_config.py lines 10, 97 and 99](../../scripts/c0_config.py#L97-L99), [c0_preflight.py line 28](../../scripts/c0_preflight.py#L28), [c1_smoke_reasoner.py line 15](../../scripts/c1_smoke_reasoner.py#L15), [c2_smoke_agent.py line 22](../../scripts/c2_smoke_agent.py#L22), [c1_serve_vllm_fp16.sh line 12](../../scripts/c1_serve_vllm_fp16.sh#L12). [e0_config.py line 80](../../scripts/e0_config.py#L80) still looks for a settings file at that location. Following any of those usage lines literally gives "file not found". This is M12 register item A4.
- 🔴 **The README says `torch 2.13.0+cu130` is pinned in the lockfiles; the lockfiles say `torch==2.13.0`.** See [README line 69](../../README.md#L69) and [line 181](../../README.md#L181). The suffix `+cu130` (meaning "built for version 13.0 of the GPU software") appears in none of the four lockfiles. What they do pin, next to `torch`, is the matching set of GPU libraries: fifteen `nvidia-…` packages in each file. The Phase C failure log explains that the suffix is a local label that an install command cannot request directly. The risk is small, but someone who copies `torch==2.13.0+cu130` from the README into an install command will get an error. This is the lockfile half of M12 register item B4.
- 🔴 **`pyarrow` is at a different version in the serving environment.** The data, Phase B and Phase C lockfiles pin `pyarrow 25.0.0`; the serving lockfile has `24.0.0` ([requirements-serve.lock line 106](../../requirements-serve.lock#L106)). `pyarrow` is the library that reads the project's `.parquet` data files. Nothing is known to break, but the two environments do not read those files with the same code. This is M12 register item C11.
- 🔴 **The serving lockfile is a record of one build, and re-running the builder overwrites it.** [e0_bootstrap.sh](../../scripts/e0_bootstrap.sh#L44-L46) installs the web packages (`fastapi`, `uvicorn`, `streamlit`, `pyvis`, `openai` and others) by name with no versions, then writes whatever was installed over `requirements-serve.lock` on [line 57](../../scripts/e0_bootstrap.sh#L57). So running the script on a later date can install newer web packages and replace the stored file. Only `torch` is protected. That is also how the `pyarrow` version came to differ: the script starts from the Phase C lockfile, which has 25.0.0, and the file it wrote afterwards has 24.0.0. To reproduce the serving environment exactly, install from the stored `requirements-serve.lock` directly. Listed in the [M12 register](#m12).
- 🔴 **Third-party source files are stored in the repository, against the project's own notes.** [data/sources/](../../data/sources/) contains two annotation files from the Broad Institute and the full repoDB table. The Phase A STATUS document's licensing note says of the Broad files, "Ship the download script, not the file", because the file's own header restricts it to non-commercial use. The [README](../../README.md#L194-L200) says to bundle a `NOTICE` file with attributions and not to redistribute data without a licence to do so. There is no `NOTICE` or `LICENSE` file in the repository. Worth resolving before the repository is shared more widely. Listed in the [M12 register](#m12).
- 🔴 **Code comments describe a smaller graphics card than the one the recorded run used.** Comments in [c0_config.py](../../scripts/c0_config.py#L73), [e0_config.py](../../scripts/e0_config.py#L24) and [c1_serve_vllm_fp16.sh](../../scripts/c1_serve_vllm_fp16.sh#L7), and the Phase C STATUS document, speak of a 24 GB card. The Phase A and D STATUS documents and the README name a larger one, and [e1_healthcheck.json](../../data/phaseE/e1_healthcheck.json) recorded 45.0 GB in total with 39.6 GB in use. The start-up script tells vLLM to reserve 90% of whatever card it finds ([line 36](../../scripts/c1_serve_vllm_fp16.sh#L36)), which accounts for the 39.6. So "runs in 24 GB" is the stated requirement, and no stored file shows a run on a card that size.
- 🔴 **"Seed 20260727 for all bootstraps" is not quite true.** The report (sections 8 and 9) says the uncertainty ranges use seed 20260727. The ranges for the embedding model's true-versus-failed-pair score use seed 0 ([d5b_auroc_kge.py lines 60 and 111](../../scripts/d5b_auroc_kge.py#L60)). The number of repetitions also differs between scripts: 2,000 in two of them, 10,000 in the other two. The results are still repeatable, since every seed is fixed; only the description is loose.
- ⚠ **The Phase A STATUS document's list of scripts is older than the folder.** It includes `a1_keycoverage.py`, which that same document records as retired and which is not present. Trust the folder listing.
- 🔴 **Small README slips.** The layout block names two of the four lockfiles. [Line 180](../../README.md#L180) has a stray file name pasted onto the end of a sentence. Neither affects use.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "The results are still repeatable, since every seed is fixed; only the description is loose.". This is true only in part. A fixed seed does not make every result repeat here. The uncertainty-range script d7_bootstrap_ci.py removes duplicate rows without keeping their order before it resamples, so the ends of its ranges move in about the third decimal place from one run to the next; the scores themselves do not move. The script that chooses the exam questions, a7_leakage_holdout.py, has the same weakness: a re-run with seed 20260727 gives a random exam of the same size (732 true pairs) but different pairs, so the stored files under data/holdout/splits are the only copy. Register rows: [R-D-39](../reconciliation/register/D.md#r-d-39), [R-A7-01](../reconciliation/register/A7.md#r-a7-01).

<!-- register-addition:end -->

### Where this is recorded

| statement | ID | document |
|---|---|---|
| Overall order: A, first part of D, B, C, rest of D | opening paragraph | [Phase C](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| One trained model, reused wherever a score is needed | D-D10, D-B14 | [Phase D](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md), [Phase B](../status/RETRACERX_PHASE_B_STATUS_COMPLETED.md) |
| Scoring code left unedited; Phase C systems added from outside | D-C9, C-7 | [Phase C](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| One scoring engine for all systems | D-D16, D-D17 | [Phase D](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| One shared path-fingerprint function | D-B18, D-C6 | [Phase B](../status/RETRACERX_PHASE_B_STATUS_COMPLETED.md), [Phase C](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| Exam-question seed 20260727 | D32 | [Phase A](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| Model-training seed 42 | D-D8 | [Phase D](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| Language-model seed and no randomness | D-C14 | [Phase C](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| `torch` protected during installs; `+cu130` is a local label | section 2; C1-3 | [Phase B](../status/RETRACERX_PHASE_B_STATUS_COMPLETED.md); [Phase C](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| `transformers` upgraded for the Phase C model | E-C2 | [Phase C](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| vLLM software fingerprinted | E-C5 | [Phase C](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| What `.gitignore` excludes | section 2 "Repo" | [Phase A](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| The three probe scripts ran at stage A2 | section 5 "Manifests" | [Phase A](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| `a1_keycoverage.py` retired | D28 | [Phase A](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| Phase C folder layout and "built and parked" files | sections 2 and 5 | [Phase C](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| Broad licensing note | section 7 "Non-blocking" | [Phase A](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| Development machine | section 2 "Box" | [Phase A](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |

<!-- register-addition:start -->

### Corrections and additions from the reconciled register (added 4 December 2026)

This section was added after the module was written. Nothing above it has been removed or reworded. Where a statement above needed a correction, a note beginning "Correction added" stands directly below the paragraph, list or table that holds it. The source is the reconciled register in [docs/reconciliation/](../reconciliation/REGISTER.md): a list of 397 checked points, made by comparing the records of the chats in which the project was built with the code, the stored files and this walkthrough. Each point has an identifier such as R-A7-01, which links to the full entry and its evidence.

#### Statements in this module that are corrected

| Where | The module says | What is right | Register row |
|---|---|---|---|
| Section 4 | "The graph is downloaded again from its public archive and checked against the fingerprints stored in [okg_manifest.json]" | No script compares a fresh download with the SHA-256 fingerprints stored in the download manifest okg_manifest.json. The download script that works, a1_pin_okg_2.py, compares only the release number with the stored manifest, checks each file against the checksum the public archive publishes (which disagrees for 27 of the 41 files), and then writes the manifest afresh. It needs the options --all (the default set is 9 files, the stored manifest lists 41) and --allow-checksum-dispute. To confirm the bytes are unchanged, compare the rewritten manifest's sha256 values with the committed ones. | [R-A1-01](../reconciliation/register/A1.md#r-a1-01), [R-A1-03](../reconciliation/register/A1.md#r-a1-03), [R-A1-04](../reconciliation/register/A1.md#r-a1-04) |
| Section 4 | "each contains only a 1.4 KB header file named `base.pth`. Nothing else in those folders was ever committed." | Each of the three folders (one per exam) holds three committed files: a header file base.pth of about 1.4 KB in a train_factory sub-folder, a second one in a test_factory sub-folder, and a small summary file d1_meta.json written by the data-assembly script, which records the number of training rows and of exam pairs that can and cannot be scored. The large tables the headers belong to end in .tsv.gz and are not stored. The conclusion stands: the folders cannot be used for training or ranking as they are. | none |
| "The short version" | "you cannot re-run any stage until you rebuild those large files from Phase A onward" | Some late analysis steps can be re-run straight after a download, because they read only the stored per-question tables in the folder artifacts/d4_harness (one row per exam question and system, giving the rank of the true drug). They are d7_bootstrap_ci.py, which works out the uncertainty ranges, and c5_paired_delta.py, which compares two systems question by question and only prints its result. The error-analysis script d8_error_analysis.py is the same, once it has been committed. These need the Python environment, but no graph, graph database or trained model. | none |
| Section 4 | "You cannot re-run retrieval, the agent or any scoring from a fresh download." | This is true of the steps that produce a system's ranks: d3_evaluate_kge.py, d5b_auroc_kge.py and the scoring code d4_harness.py load a trained embedding model, and the agent needs the graph database and the language model. It is not true of the steps that work on ranks already stored. The uncertainty-range script d7_bootstrap_ci.py and the system-comparison script c5_paired_delta.py read only the stored per-question tables in artifacts/d4_harness, so they run from a fresh download once the Python environment is installed. So will the error-analysis script d8_error_analysis.py, once committed. | none |
| "Discrepancies and traps" | "The results are still repeatable, since every seed is fixed; only the description is loose." | A fixed seed does not make every result repeat here. The uncertainty-range script d7_bootstrap_ci.py removes duplicate rows without keeping their order before it resamples, so the ends of its ranges move in about the third decimal place from one run to the next; the scores themselves do not move. The script that chooses the exam questions, a7_leakage_holdout.py, has the same weakness: a re-run with seed 20260727 gives a random exam of the same size (732 true pairs) but different pairs, so the stored files under data/holdout/splits are the only copy. | [R-D-39](../reconciliation/register/D.md#r-d-39), [R-A7-01](../reconciliation/register/A7.md#r-a7-01) |

#### Points this module did not have

Each line is the title of a register entry that is still open, which means the problem is still in the repository or could not be ruled out without running the project. Three marks say where the point was first written down: ⚠ in the project's own STATUS documents; 💬 in the chat records; 🔴 nowhere, it was found while the register was being built. "Stops or misleads a re-run" means that someone rebuilding the project from a fresh copy would be halted, or would get a different result without being told.

**Belongs with section 1, "Everything is in one folder, and the file name tells you where it belongs"**

- 💬 The miniature test dataset builder is in scripts/, not in the tests/ folder the re-run recipe names. ([R-A2-11](../reconciliation/register/A2.md#r-a2-11))

**Belongs with section 2, "The run order, and the two places it is not what you would guess"**

- 💬 The status document gives no order of commands for this step, and its next-steps section still treats it as not done. *Stops or misleads a re-run.* ([R-A8-18](../reconciliation/register/A8.md#r-a8-18))
- 💬 The Phase B status document has no run-order section; the commands exist only in chat replies. *Stops or misleads a re-run.* ([R-B-29](../reconciliation/register/B.md#r-b-29))
- 💬 Status document's re-run section stops after the first step and covers two of the three splits. *Stops or misleads a re-run.* ([R-D-35](../reconciliation/register/D.md#r-d-35))

**Belongs with section 4, "What is stored in the repository, and what you must rebuild"**

- 💬 The working download command is in no usage text or guide; one script prints it under the wrong file name. *Stops or misleads a re-run.* ([R-A1-03](../reconciliation/register/A1.md#r-a1-03))
- 💬 A re-run with the same seed gives a different random split, with the same row counts. *Stops or misleads a re-run.* *Fixing it would change a reported figure.* ([R-A7-01](../reconciliation/register/A7.md#r-a7-01))

**Belongs with no single section**

- 💬 Unless REASONER_BACKEND=vllm is set by hand, every Phase C script loads the model inside the Python process. *Stops or misleads a re-run.* ([R-C-03](../reconciliation/register/C.md#r-c-03))

<!-- register-addition:end -->

---
*Re-checked on 2026-11-14 against commit `57edc92`, the files under `data/` and `artifacts/`, and the four STATUS documents in `docs/status/`.*

---

<a id="m03"></a>

## M3 · Data sources and identity (A1–A6) — three sources that name the same things differently

<!-- register-addition:start -->

> **Added 4 December 2026.** This module has been compared with the reconciled register in [docs/reconciliation/](../reconciliation/REGISTER.md). 6 statements below carry a correction note directly underneath, and 41 further points are listed in the last section, "Corrections and additions from the reconciled register". The text written on 14 November 2026 is unchanged.

<!-- register-addition:end -->


### The short version

This module answers: where does the data come from, and how are three unrelated datasets lined up so that "this drug" and "this disease" mean the same thing in all of them?

A knowledge graph (OptimusKG) supplies the biology. A clinical-trial table (repoDB) supplies the known right and wrong answers. A drug catalogue (the Broad Repurposing Hub) supplies the list of drugs the system may suggest. Each identifies drugs and diseases with a different kind of ID. The first six data stages (A1 to A6) lock each source to an exact copy, choose which ID to use for each match and measure how much is lost, and write every judgement call into a decision file. The main losses: only 64% of marketed Broad drugs and 49% of repoDB's diseases can be found in the graph. Everything later inherits those limits.

### Words used in this module

- **Knowledge graph**: a database of things (nodes) and typed relationships between them (edges), for example "drug X targets gene Y".
- **Label, relation**: every edge has a label naming the two kinds of node it joins (`DRG-GEN` is drug to gene) and a relation naming the relationship (`TARGET`). The two together are the unit of meaning.
- **Phase A, stages A1–A8**: the project's name for its data preparation and its eight numbered steps. This module covers A1 to A6.
- **Pin**: to record exactly which copy of a dataset was used, so a later run can prove it has the same bytes.
- **Checksum (MD5, sha256)**: a short fingerprint computed from a file's contents. If one byte changes, the fingerprint changes.
- **Manifest**: a small file listing a stage's inputs and outputs with their checksums and row counts.
- **Gate**: a check in a script that stops the pipeline with an error if a count or property is wrong.
- **Join, anti-join**: a join matches rows of two tables on a shared ID. An anti-join keeps only the rows with no match.
- **InChIKey**: a 27-character code derived from a molecule's chemical structure.
- **UMLS CUI**: a "concept unique identifier" from the Unified Medical Language System, a large medical vocabulary. repoDB names diseases this way.
- **Largest connected component**: the biggest group of nodes in which every node can be reached from every other by following edges. Called "the main component" below.
- **Collapse rule**: a fixed rule for choosing one node when several nodes are the same real-world thing.
- **Crosswalk**: a lookup table listing, for each graph node, its IDs in other naming systems.
- **Whitelist**: the fixed list of drugs the system is allowed to propose.

Two marks are used in the last section: ⚠ means the project's own STATUS documents already record the problem; 🔴 means this walkthrough found it and it is recorded nowhere else.

### 1. Three sources, one job each

| Source | Its job | Size (checked against the files) | How it names things |
|---|---|---|---|
| **OptimusKG 2.0** | The biology: which drugs act on which genes, which genes are linked to which diseases | 190,531 nodes and 21,813,816 edges | Its own node IDs, mostly ChEMBL codes for drugs and ontology codes for diseases |
| **repoDB** | The answer key: which drug–disease pairs were approved and which trials failed | 13,558 trial rows covering 10,602 distinct drug–disease pairs, 2,381 drugs and 1,462 diseases | DrugBank IDs for drugs, UMLS CUIs for diseases |
| **Broad Repurposing Hub** | The list of candidate drugs | 7,540 compounds, of which 2,718 are marked "Launched" (on the market) | InChIKeys, stored in a second file that lists 22,612 physical samples |

The graph has ten kinds of node. The largest are 61,306 genes, 36,345 "disease" nodes (section 5 explains the quotation marks), 19,341 phenotypes (observable traits and symptoms) and 16,766 drugs; the rest are biological processes, anatomy terms, molecular functions, cellular components, pathways and exposures. Its edges come in 27 labels and 36 relations, which combine into 57 label-and-relation pairs. The pair matters because one relation word means different things under different labels: `INDICATION` appears under three labels, and one label can carry both `INDICATION` and `CONTRAINDICATION`.

repoDB lists one row per clinical trial, not per pair, so its 13,558 rows have to be grouped before anything is counted. Each row has one of four statuses: Approved (8,931 rows), Terminated (3,392), Withdrawn (1,108) or Suspended (127).

Sources for these figures: [okg_census.json](../../data/manifest/okg_census.json), [repodb_manifest.json](../../data/manifest/repodb_manifest.json), [broad_manifest.json](../../data/manifest/broad_manifest.json) and the raw files in [data/sources/](../../data/sources/).

### 2. Pinning: making sure the data cannot change underneath you (A1)

**What was done.** Each source was locked to an exact copy by recording a sha256 checksum for every file.

**Why it was needed.** OptimusKG is published under a DOI, a permanent web identifier. The DOI names the dataset, not a particular release, and the download client always fetches the newest release. The dataset moved from release 1.0 to 2.0 before the project ran anything, so a DOI alone would not give a later reader the same data. The pin is the release number ("2.0", published 2026-05-06) plus a sha256 for each of the 41 files, stored in [okg_manifest.json](../../data/manifest/okg_manifest.json). If the pin script is re-run and the server offers a different release, it stops with an error.

**A complication.** For 27 of the 41 files, the MD5 checksum the server publishes does not match the bytes it sends. A second download gives identical bytes, so the download is not corrupt; the published checksum is wrong. Two independent tests are recorded in [okg_dispute_audit.json](../../data/manifest/okg_dispute_audit.json):

- All 27 disputed files have exactly the checksum that release 1.0 published for the same file, so they are unchanged since 1.0.
- All 27 are per-type slices of the two big "flat" tables (`nodes.parquet` and `edges.parquet`), which did pass their checksums, and each slice matches the corresponding rows of the flat tables.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "each slice matches the corresponding rows of the flat tables". This is true only in part. The second test compares identifiers only. For a node slice it checks that its set of node IDs equals the IDs of that node type in the verified flat node table; for an edge slice it checks the set of (first node, second node, relation) triples. The other columns (names, properties, source lists) are not compared. The test shows that each slice holds the same nodes or edges as the flat table, not that every value is identical. The audit file okg_dispute_audit.json stores the result under the name `keys_match`. Register row: [R-A1-07](../reconciliation/register/A1.md#r-a1-07).

<!-- register-addition:end -->

Having shown the 27 files are harmless, the project still does not read them: every node and edge is taken from the two verified flat tables. The decision file gives the reason: "adjudicated benign" is a judgement, "checksum-verified" is a fact, and where both exist the fact wins.

**The other two sources.** The Broad file names carry dates (2020 and 2024), but Broad replaces the content behind the same web address. The real version marker is a `!File_date` line inside each file (both say 8/18/2025); that plus a sha256 is the pin. repoDB can only be downloaded by hand from a web page, so its pin is the sha256 of the file fetched on 2026-07-17.

**One early decision: keep the whole graph.** OptimusKG ships the full graph and a version containing only the largest connected component. The smaller version leaves out 1,167 nodes, of which 982 are drugs. The project froze the choice "full" so that those drugs are excluded later by an explicit, counted step instead of silently never appearing. The 1,167 nodes are not isolated: they sit in 430 small groups with 1,086 edges among themselves, and each has between 1 and 63 edges. Section 4 returns to this.

### 3. One clean copy of the graph, and the column that makes edge removal safe (A2)

**What was done.** Stage A2 rewrites the graph into a tidy "canonical" form: one table of nodes and one table of edges per label. These tables live in `data/canon/`, which is excluded from version control; the repository holds only the record of the checks they passed ([a2_integrity.json](../../data/manifest/a2_integrity.json)).

**The rules, and why each exists.**

- **The node ID is never altered.** The database and the later edge-removal step both look nodes up by this exact string. Tidied versions of the ID are added as extra columns and never used as the key.
- **The IDs needed for joining are copied into their own columns.** Upstream, most information sits in one bundle of properties per node. A2 copies the InChIKey (drugs), the UMLS CUI (diseases) and the gene symbol (genes) into ordinary columns and keeps the full bundle alongside. Nothing is thrown away.
- **Every edge records where it came from**: the list of upstream databases that asserted it.
- **Every edge gets an `endpoint_key`.** This is the one to remember.

**Why `endpoint_key` exists.** Thirteen of the 27 edge labels are undirected, meaning the relationship has no direction ("this drug is indicated for this disease" is the same fact from either end). The graph stores each such edge once, in whichever order the upstream build wrote it. Module 4 removes about 80,000 edges by matching them against a list. A match on (first node, second node) would miss any edge stored the other way round, and a missed removal lets the system read an answer it was meant to be denied, with no error. The `endpoint_key` joins the two node IDs with a rare separator character (Unicode U+241F), in alphabetical order when the edge is undirected. Removals always match on `endpoint_key` plus relation, and the key is always copied from the canonical table, never rebuilt: a rebuilt key with the wrong separator matches nothing and removes nothing.

**What the checks found.** The verification script confirmed the node and edge totals, that every node ID is unique, that 13 labels are undirected, that no edge points at a missing node and that no edge is duplicated. It also counted the edges Module 4 will remove (79,949 edges across seven label-and-relation pairs) before they are removed, so the removal can be checked against a number measured in advance.

### 4. The same drug has several names

There is no single ID that all three sources use for a drug.

**In the graph.** Of the 16,766 drug nodes, 15,477 (92%) are named by a ChEMBL code, 1,227 (7%) by a DrugBank code and 62 by an RxNorm code. An InChIKey is present on 10,446 of them (62%).

**Broad to graph: match on InChIKey.** This is the only shared ID, and it has two wrinkles.

- *Salt forms.* A drug is often sold as a salt (for example a hydrochloride), which has a different structure code from the bare molecule. 148 Broad compounds list more than one InChIKey. The frozen rule accepts a match on any of a compound's keys and does not strip salts down to a common parent structure, because stripping would merge nodes the graph keeps separate and then duplicate answer-key pairs.
- *Shared keys.* The 10,446 keyed drug nodes carry only 10,371 different keys: 75 keys each sit on two nodes, so a match would return two nodes for one drug. A collapse rule picks one: the node with the most edges, then the one flagged as approved, then the lower ID. The choices are stored in `a6_drug_collapse.parquet` (75 rows).

**repoDB to graph: match on DrugBank ID.** repoDB names drugs only by DrugBank ID. Matching on node IDs alone would reach just 422 of repoDB's 2,381 drugs (18%). But many ChEMBL-named nodes carry a DrugBank ID inside an unlabelled list of "source IDs" in their properties. Picking out the entries shaped like `DB` plus five digits reaches 1,905 drugs (80.0%). No DrugBank ID maps to two nodes, so this side needs no collapse rule.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "`DB` plus five digits reaches 1,905 drugs (80.0%)". This is true only in part. The 422 and the 1,905 are different drugs; neither group contains the other. The script that builds the answer key (a5_gold_set.py) looks for a DrugBank ID only in the source-ID list, so the 422 repoDB drugs whose graph node is itself named `DRUGBANK:<id>` stay unmatched. Using both routes would reach 2,327 of repoDB's 2,381 drugs (97.7%). The 422 drugs appear in 903 positive and 289 negative repoDB pairs; in 517 and 227 of those the disease is also found in the graph. Register row: [R-A5-14](../reconciliation/register/A5.md#r-a5-14).

<!-- register-addition:end -->

**Why two different keys.** Each source is joined on the ID it natively publishes. One universal key would have meant converting through a third database and losing drugs on the way. The DrugBank route also reaches biological drugs such as antibodies, which have no InChIKey.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "The DrugBank route also reaches biological drugs such as antibodies, which have no InChIKey.". This is not right. The route the code uses does not reach them. All 1,905 graph nodes matched to a repoDB drug are ChEMBL-named nodes that carry an InChIKey. Biological drugs such as cetuximab, etanercept, adalimumab and trastuzumab sit on nodes named `DRUGBANK:<id>`, which have no InChIKey and which the answer-key script does not match, so every repoDB pair for those four drugs has no graph drug. The frozen keys file a6_keys.json makes the same claim as this sentence; the stored tables do not support it. Register row: [R-A5-14](../reconciliation/register/A5.md#r-a5-14).

<!-- register-addition:end -->

**Where the 982 off-component drugs come back in.** The original build instructions said those drugs had "no edges" and should be dropped by filtering on edge count. Measured, each has 1 to 63 edges, so that filter would have dropped nobody. They are instead excluded by ID, using the saved list [a3_lcc_excluded.parquet](../../data/manifest/a3_lcc_excluded.parquet). The same concern touches the collapse rule: "most edges" alone could choose a node from a small disconnected group, so the script that confirms the rule ranks "is in the main component" first. All 75 shared-key groups lie wholly inside the main component, so the extra step changes nothing today.

### 5. "Disease" nodes are a mixture, and half of repoDB's diseases are not in the graph

**The disease label is several vocabularies merged.** The 36,345 nodes labelled as diseases come from different naming systems: 11,960 from EFO, 11,724 from MONDO, 1,637 from Orphanet, and 10,997 from OBA. OBA is an ontology of measurable biological attributes (things like a blood measurement), not diseases. Those 10,997 nodes are excluded wherever diseases are listed, leaving 25,348.

**The exclusion has to be written one particular way.** The safe test is "the node ID does not start with `OBA`". The tempting alternative is "the tidied prefix column is not `OBA`". That column is empty for about 40% of the graph (all ChEMBL drug IDs and all gene IDs), and in a database query an empty value compared with anything gives "unknown", which counts as "no". Applied to the whole graph, the tempting version silently drops every ChEMBL drug and every gene. (The 40% is from the Phase A STATUS; the node table is not in the repository.)

**repoDB to graph: match on UMLS CUI.** This is repoDB's only disease ID. Just 1,073 disease nodes carry one. The result is that 717 of repoDB's 1,462 diseases (49.0%) have a node in the graph.

**Why that was accepted and not fixed.** The obvious repair is a conversion table from other disease vocabularies into CUIs. Before building one, the project measured the possible gain ([a6_dis_headroom.json](../../data/manifest/a6_dis_headroom.json)). Of the 743 repoDB diseases unmatched at the time, 637 (86%) have no similarly named node anywhere in the graph: they are trial conditions such as symptoms and specific infections that the graph does not model. A conversion table cannot reach a node that does not exist, and the best possible outcome was 56% coverage. The 49% is therefore reported as a property of the two datasets.

**Duplicates on the disease side.** 21 CUIs match more than one disease node, because the same disease was imported from two vocabularies. Twenty match two nodes and one matches three, so there are 22 surplus nodes. A second collapse rule (most edges, then EFO before MONDO before others, then lower ID) picks one node per CUI and is stored in `a6_disease_collapse.parquet`. Module 4 applies it before building the test sets, and it merges 26 duplicated pairs there.

**A sense of scale.** Only 2,466 of the 36,345 disease nodes (6.8%) have any direct edge to a drug, so "36,345 diseases" greatly overstates the disease space the project works in.

### 6. The three frozen outputs: candidate list, answer key, lookup tables (A4–A6)

**The candidate whitelist (A4).** Start from Broad's 2,718 Launched compounds. 1,734 of them (63.8%) match a graph node by InChIKey; the other 984 have no node and can never be proposed. Dropping the 21 matched nodes that are off-component drugs leaves 1,713 compounds, and after the shared-key collapse the list is **1,700 graph drug nodes**: 1,654 matched on the compound's main key and 46 through the salt rule. The graph's own approval flag says "approved" for 1,285 of them, "not approved" for 345, and is missing for 70; the disagreement is recorded, not resolved. The same stage maps Broad's listed target genes onto graph gene nodes by gene symbol (16,015 drug–target rows, with 66 symbols unmatched).

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "Dropping the 21 matched nodes that are off-component drugs leaves 1,713 compounds". This is true only in part. This sentence mixes two counts. Counted as Broad compounds: 1,734 Launched compounds match, and 1,713 still have a node after the off-component drugs are excluded. Counted as graph nodes: the 1,734 compounds reach 1,740 nodes, removing 21 off-component nodes leaves 1,719, and the shared-key collapse removes 19 more (one from each of the 19 two-node groups) to give 1,700. The collapse therefore removes 19 nodes, not the 13 that subtracting 1,700 from 1,713 suggests. Register row: [R-A4-12](../reconciliation/register/A4.md#r-a4-12).

<!-- register-addition:end -->

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "(16,015 drug–target rows, with 66 symbols unmatched)". This is true only in part. The 16,015 is the row count of a table built for every Broad compound that lists a target (5,508 of the 7,540 compounds), not only for the 1,700 drugs on the whitelist. The script keeps the rows whose target name found no gene node, so the figure includes unmatched rows; 66 different names are unmatched. The Broad file itself lists 15,964 compound–target entries, 51 fewer than the table has rows. How many rows carry a gene node cannot be recounted, because the table is kept out of the repository. Register row: [R-A4-13](../reconciliation/register/A4.md#r-a4-13).

<!-- register-addition:end -->

**The answer key (A5).** repoDB's trial rows group into 10,602 pairs. A pair is a **positive** if any of its trials is Approved (8,390 pairs) and a **negative** if all its trials were Terminated, Withdrawn or Suspended (2,212 pairs). All three failure statuses are used because Withdrawn and Suspended make up 27% of the non-approved rows. When a pair has both an approved and a failed trial, approval wins; 371 pairs were decided that way. A pair is **evaluable** only if both its drug and its disease are found in the graph: 3,969 positives and 1,425 negatives. Module 4 reduces the 3,969 to 3,943 by merging duplicated disease nodes.

**The crosswalks (A6).** [drug_xwalk](../../data/holdout/drug_xwalk.csv) has one row for each of the 16,766 drug nodes, with its InChIKey (10,446 rows), DrugBank ID (6,590 rows) and Broad name (3,395 rows) where known. [disease_xwalk](../../data/holdout/disease_xwalk.csv) has one row for each of the 25,348 non-OBA disease nodes, with its CUI where known (1,073 rows). Both are keyed on the graph node ID; the other IDs are annotations.

**Why this matters later.** Three limits set here cap everything downstream: 1,700 candidate drugs (Module 4 cuts this to 1,565), 49% of repoDB's diseases, and 3,969 evaluable positives.

### How the code does it

- **Pinning.** [a1_pin_okg_2.py](../../scripts/a1_pin_okg_2.py#L168-L181) compares the server's current release with the manifest and exits on a mismatch; the retry-and-record logic for disputed checksums is at [lines 219–272](../../scripts/a1_pin_okg_2.py#L219-L272). [a1_audit_disputes.py](../../scripts/a1_audit_disputes.py#L5-L15) runs the two tests.
- **Canonical edges.** The `endpoint_key` is built at [a2_canon_edges.py:131-137](../../scripts/a2_canon_edges.py#L131-L137). The checks are in [a2_verify_canon.py](../../scripts/a2_verify_canon.py#L110-L200); the expected totals in [a2_common.py](../../scripts/a2_common.py#L48-L60) are compared with the census file at run time.
- **Whitelist.** [a4_candidate_universe.py](../../scripts/a4_candidate_universe.py#L129-L163) asserts exactly 2,718 Launched compounds, applies the salt rule, anti-joins the off-component list and collapses shared keys. Its two final checks (one row per node; no off-component drug) run at [lines 249–252](../../scripts/a4_candidate_universe.py#L249-L252), after the output files are written.
- **Answer key.** [a5_gold_set.py](../../scripts/a5_gold_set.py#L134-L141) classifies pairs, after checking repoDB's sha256, row count and pair count against the manifest.
- **Collapse rules and crosswalks.** The chooser is [a6_collapse_rules.py:71-77](../../scripts/a6_collapse_rules.py#L71-L77); the OBA exclusion is [a6_emit_crosswalks.py:124](../../scripts/a6_emit_crosswalks.py#L124). [a6_verify.py](../../scripts/a6_verify.py) holds nine checks. [a6_ratify_drug_collapse.py](../../scripts/a6_ratify_drug_collapse.py) confirms the shipped whitelist agrees with the collapse map on the 19 shared-key groups that involve a Launched drug (I re-checked this against the stored files: 19 of 19 agree).
- **Stage numbers are not run order.** `a6_keys.json` is dated 2026-07-22, before the database load and before A4 and A5, and `a5_gold_set.py` reads it. The run order is in section 9 of the [Phase A STATUS](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md).
- **What is not in the repository.** `data/canon/` and the downloaded graph are excluded from version control, and stages A4 to A8 read from `data/canon/`. Reproducing them means re-running A1 and A2 first. Counts in this module that depend on the node or edge tables are taken from the manifests.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "The run order is in section 9 of the". This is true only in part. Section 9 of the Phase A STATUS gives commands only for stages A4, A5, A6 (four scripts) and A7, and for the last step of A3 (re-importing the filtered graph into the database). For A1, A2 and the first import of A3 it refers the reader to two handover documents and a how-to guide, none of which is in the repository. The three scripts that produced `a6_keys.json` and the two measurement files behind it (a5_key_probe.py, a6_dis_headroom.py, a6_freeze_keys.py) appear only in the STATUS script list, with no place in the order. Register row: [R-A1x-01](../reconciliation/register/A1x.md#r-a1x-01).

<!-- register-addition:end -->

### Files to read, in order

1. [okg_manifest.json](../../data/manifest/okg_manifest.json) and [a1_decisions.json](../../data/manifest/a1_decisions.json): what a pin and a frozen decision look like.
2. [a2_canon_edges.py](../../scripts/a2_canon_edges.py): read the header comment on `endpoint_key`, then lines 131–137.
3. [a6_keys.json](../../data/manifest/a6_keys.json): the three joins, their measured reach and the reasoning for not building a conversion table.
4. [a5_gold_set.py](../../scripts/a5_gold_set.py): how trial rows become a labelled table.
5. [a6_decisions.json](../../data/manifest/a6_decisions.json): the collapse rules.
6. [a5_circularity.json](../../data/manifest/a5_circularity.json): read it now; Module 4 explains it.

### Discrepancies and traps

- ⚠ **Several near-identical numbers mean different things** (errata E16, E21, E22, E24, E25). 982 is drugs outside the main component (they have edges). 984 is Launched Broad compounds with no graph node. 1,734 is Launched compounds that match before the off-component exclusion, 1,713 after, and 1,700 is the final node count. 7,236 is Broad compounds that have an InChIKey, not the 7,540 total. 75 is all shared-key drug groups; 69 was an earlier, narrower count. Checked against [a4_manifest.json](../../data/manifest/a4_manifest.json), [a3_lcc_excluded.json](../../data/manifest/a3_lcc_excluded.json) and the raw Broad files.
- ⚠ **Disease reach is 717, but one frozen file still says 719** (erratum E23). [a6_keys.json](../../data/manifest/a6_keys.json) records 719; the later ruling, 717, is in [a6_coverage.json](../../data/manifest/a6_coverage.json). `a5_gold_set.py` still compares against 719 and passes with a warning because it tolerates a difference of 5.
- 🔴 **Three scripts exist in two versions and the suffix does not tell you which is current.** For the pin and census scripts the `_2` file produced the stored outputs: only [a1_pin_okg_2.py](../../scripts/a1_pin_okg_2.py) writes the `checksum_dispute` entries found in the manifest, and only [a1_census_okg_2.py](../../scripts/a1_census_okg_2.py) writes the `variants` block that [a3_emit_csvs.py](../../scripts/a3_emit_csvs.py#L74-L80) requires. For the source-policy script it is the reverse: only the un-suffixed [a2_source_policy.py](../../scripts/a2_source_policy.py) writes the `infer_rows_nodes` field present in [a2_source_policy.json](../../data/manifest/a2_source_policy.json). The STATUS script list names only un-suffixed files. This is M12 register item C6.
- 🔴 **"614 status conflicts, all resolved to positive" is wrong.** The Phase A STATUS (section 4) says so and breaks the pairs down as 7,776 + 614 + 2,212. In [repodb_pairs.parquet](../../data/gold/repodb_pairs.parquet) the flag only means "more than one distinct status": 371 of the 614 include an approval and are positive; 243 mix failure statuses only and are negative. The true breakdown is 8,019 approved-only plus 371 mixed positives, and 1,969 single-status plus 243 mixed negatives. The 8,390 and 2,212 totals are unaffected.
- 🔴 **The "34 collision groups" in the A4 output are 19 real ones plus 15 false ones.** Erratum E25 notes three counts (34, 49, 19) and leaves the cause open. In [a4_inchikey_collisions.parquet](../../data/manifest/a4_inchikey_collisions.parquet), 19 groups hold two different nodes with one marked chosen. The other 15 hold the same node listed twice, both marked chosen, which is not a collision; 19 + 2 × 15 gives the 49 "chosen" rows. All 19 real choices agree with the frozen map.
- 🔴 **The "21 two-node CUIs" include one three-node CUI**, and several involve Orphanet nodes, not only EFO plus MONDO ([a6_disease_collapse.parquet](../../data/manifest/a6_disease_collapse.parquet)). The rule handles them correctly; only the wording in the STATUS and code comments is loose.
- 🔴 **The report names the wrong join keys.** Section 5 of the report (`git show cf4ef46:ReTraceRx_Report.md`) says entities are resolved on "InChIKey (drugs) and MONDO (diseases)". In the code, repoDB drugs match on DrugBank ID and diseases on UMLS CUI; MONDO is only an annotation, and [a6_verify.py](../../scripts/a6_verify.py#L61-L64) checks it is never the key. The same section describes the 49% as the share of held-out diseases present in the graph; it is the share of all repoDB diseases.
- 🔴 **The script that builds the whitelist never reads the frozen collapse map.** `a4_candidate_universe.py` applies its own three-step rule and takes no command-line options, yet the "last resort" in [a6_ratify_drug_collapse.py](../../scripts/a6_ratify_drug_collapse.py#L53-L54) calls it with a `--collapse-map` option. The main-component-first step also exists only in the ratify script. Today both rules give the same 19 answers; a changed rule would not propagate.
- 🔴 **Some recorded values are typed-in constants or stale pointers.** `unscoreable_launched: 984` in `a4_manifest.json` is written from a constant ([line 228](../../scripts/a4_candidate_universe.py#L228)), and that file still calls the collapse rule provisional. `a6_verify.py` compares against literal 717 and 1,905. The header of `a2_verify_canon.py` says "exactly 12 labels are undirected" while its check enforces 13. Two A2 scripts point the reader to `a1_keycoverage.py`, which was retired and is not in the repository.

### Where this is recorded

All IDs are in the [Phase A STATUS](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md): decisions in its section 3, errata in its section 6.

| Statement | ID |
|---|---|
| Pin by release number plus per-file sha256; disputes recorded and shown harmless | D1, D2 |
| Full graph chosen over the main-component version | D3 |
| Node ID never renamed; join IDs copied, not moved | D4, D7, D8 |
| Verified files win; `endpoint_key` on every edge | D5, D6 |
| No conversion table for disease vocabularies; the three join keys | D9, D10 |
| Whitelist keyed on graph node; collapse rule provisional, then ratified | D18, D23, D24 |
| Approval wins; three failure statuses form the negative class | D20, D21 |
| Disease collapse rule; salt rule; the 717 ruling | D25, D26, D27 |
| 13 undirected labels; 36 relations | E1, E2 |
| OBA nodes are not diseases; the empty-prefix trap | E5, E19 |
| repoDB rows are per trial, with four statuses | E7, E8 |
| Broad keys live in the sample file and are salted | E10, E12, E13 |
| DrugBank IDs sit in the source-ID list | E15 |
| The "982 edgeless drugs" have edges | E16 |

<!-- register-addition:start -->

### Corrections and additions from the reconciled register (added 4 December 2026)

This section was added after the module was written. Nothing above it has been removed or reworded. Where a statement above needed a correction, a note beginning "Correction added" stands directly below the paragraph, list or table that holds it. The source is the reconciled register in [docs/reconciliation/](../reconciliation/REGISTER.md): a list of 397 checked points, made by comparing the records of the chats in which the project was built with the code, the stored files and this walkthrough. Each point has an identifier such as R-A7-01, which links to the full entry and its evidence.

#### Statements in this module that are corrected

| Where | The module says | What is right | Register row |
|---|---|---|---|
| Section 2 | "each slice matches the corresponding rows of the flat tables" | The second test compares identifiers only. For a node slice it checks that its set of node IDs equals the IDs of that node type in the verified flat node table; for an edge slice it checks the set of (first node, second node, relation) triples. The other columns (names, properties, source lists) are not compared. The test shows that each slice holds the same nodes or edges as the flat table, not that every value is identical. The audit file okg_dispute_audit.json stores the result under the name `keys_match`. | [R-A1-07](../reconciliation/register/A1.md#r-a1-07) |
| Section 4 | "`DB` plus five digits reaches 1,905 drugs (80.0%)" | The 422 and the 1,905 are different drugs; neither group contains the other. The script that builds the answer key (a5_gold_set.py) looks for a DrugBank ID only in the source-ID list, so the 422 repoDB drugs whose graph node is itself named `DRUGBANK:<id>` stay unmatched. Using both routes would reach 2,327 of repoDB's 2,381 drugs (97.7%). The 422 drugs appear in 903 positive and 289 negative repoDB pairs; in 517 and 227 of those the disease is also found in the graph. | [R-A5-14](../reconciliation/register/A5.md#r-a5-14) |
| Section 4 | "The DrugBank route also reaches biological drugs such as antibodies, which have no InChIKey." | The route the code uses does not reach them. All 1,905 graph nodes matched to a repoDB drug are ChEMBL-named nodes that carry an InChIKey. Biological drugs such as cetuximab, etanercept, adalimumab and trastuzumab sit on nodes named `DRUGBANK:<id>`, which have no InChIKey and which the answer-key script does not match, so every repoDB pair for those four drugs has no graph drug. The frozen keys file a6_keys.json makes the same claim as this sentence; the stored tables do not support it. | [R-A5-14](../reconciliation/register/A5.md#r-a5-14) |
| Section 6 | "Dropping the 21 matched nodes that are off-component drugs leaves 1,713 compounds" | This sentence mixes two counts. Counted as Broad compounds: 1,734 Launched compounds match, and 1,713 still have a node after the off-component drugs are excluded. Counted as graph nodes: the 1,734 compounds reach 1,740 nodes, removing 21 off-component nodes leaves 1,719, and the shared-key collapse removes 19 more (one from each of the 19 two-node groups) to give 1,700. The collapse therefore removes 19 nodes, not the 13 that subtracting 1,700 from 1,713 suggests. | [R-A4-12](../reconciliation/register/A4.md#r-a4-12) |
| "How the code does it" | "The run order is in section 9 of the" | Section 9 of the Phase A STATUS gives commands only for stages A4, A5, A6 (four scripts) and A7, and for the last step of A3 (re-importing the filtered graph into the database). For A1, A2 and the first import of A3 it refers the reader to two handover documents and a how-to guide, none of which is in the repository. The three scripts that produced `a6_keys.json` and the two measurement files behind it (a5_key_probe.py, a6_dis_headroom.py, a6_freeze_keys.py) appear only in the STATUS script list, with no place in the order. | [R-A1x-01](../reconciliation/register/A1x.md#r-a1x-01) |
| Section 6 | "(16,015 drug–target rows, with 66 symbols unmatched)" | The 16,015 is the row count of a table built for every Broad compound that lists a target (5,508 of the 7,540 compounds), not only for the 1,700 drugs on the whitelist. The script keeps the rows whose target name found no gene node, so the figure includes unmatched rows; 66 different names are unmatched. The Broad file itself lists 15,964 compound–target entries, 51 fewer than the table has rows. How many rows carry a gene node cannot be recounted, because the table is kept out of the repository. | [R-A4-13](../reconciliation/register/A4.md#r-a4-13) |

#### Points this module did not have

Each line is the title of a register entry that is still open, which means the problem is still in the repository or could not be ruled out without running the project. Three marks say where the point was first written down: ⚠ in the project's own STATUS documents; 💬 in the chat records; 🔴 nowhere, it was found while the register was being built. "Stops or misleads a re-run" means that someone rebuilding the project from a fresh copy would be halted, or would get a different result without being told.

**Belongs with section 1, "Three sources, one job each"**

- 💬 The README states that the graph is derived from PrimeKG, which no project document supports. ([R-E-54](../reconciliation/register/E.md#r-e-54))

**Belongs with section 2, "Pinning: making sure the data cannot change underneath you (A1)"**

- 💬 The working download command is in no usage text or guide; one script prints it under the wrong file name. *Stops or misleads a re-run.* ([R-A1-03](../reconciliation/register/A1.md#r-a1-03))
- 💬 The download script's change check compares only the release number, not the file fingerprints already recorded. ([R-A1-04](../reconciliation/register/A1.md#r-a1-04))
- 💬 Every successful run of the download script replaces the manifest with only the files of that run. ([R-A1-05](../reconciliation/register/A1.md#r-a1-05))
- 💬 The download script's count of checksum-verified files is really the count of files with no recorded dispute. ([R-A1-06](../reconciliation/register/A1.md#r-a1-06))
- 💬 The dispute audit compares identifiers only, while its closing message says the files agree exactly. ([R-A1-07](../reconciliation/register/A1.md#r-a1-07))
- ⚠ The bug report for the graph's makers was drafted and never filed, and the draft is not in the repository. ([R-A1-09](../reconciliation/register/A1.md#r-a1-09))
- 💬 The file that fixes the graph variant was written by hand, from counts produced by a one-off command. ([R-A1-11](../reconciliation/register/A1.md#r-a1-11))
- 💬 If the data host moves past release 2.0, the download script stops and no script can fetch 2.0 by name. ([R-A1-17](../reconciliation/register/A1.md#r-a1-17))
- 💬 The command that records the fingerprints of the two Broad files is in no script. ([R-A2-06](../reconciliation/register/A2.md#r-a2-06))
- 💬 repoDB is fetched by a button on a web page and recorded by a one-off command; its fingerprint was unknown. ([R-A2-07](../reconciliation/register/A2.md#r-a2-07))
- 💬 The fetch time stored for the Broad and repoDB files is when they were recorded, not when they were downloaded. ([R-A2-27](../reconciliation/register/A2.md#r-a2-27))
- 🔴 The Broad join compares only the internal file date with the recorded one, and only warns. ([R-A2-33](../reconciliation/register/A2.md#r-a2-33))

**Belongs with section 3, "One clean copy of the graph, and the column that makes edge removal safe (A2)"**

- 💬 The check of graph totals against the census reads the block for the older published release and passes anyway. ([R-A2-02](../reconciliation/register/A2.md#r-a2-02))
- 💬 The A2 decision file calls the direction-free edge column edge_key; the column is endpoint_key. ([R-A2-13](../reconciliation/register/A2.md#r-a2-13))
- 💬 The A2 decision file and the frozen keys file get a new time stamp on every run, so their fingerprints change. ([R-A2-26](../reconciliation/register/A2.md#r-a2-26))

**Belongs with section 4, "The same drug has several names"**

- 🔴 422 repoDB drugs whose graph node is named by its DrugBank number are never matched to the graph. *Fixing it would change a reported figure.* ([R-A5-14](../reconciliation/register/A5.md#r-a5-14))
- 💬 The probe's table of identifier kinds on drug nodes comes from the first 4,000 nodes only. ([R-A2-34](../reconciliation/register/A2.md#r-a2-34))

**Belongs with section 5, ""Disease" nodes are a mixture, and half of repoDB's diseases are not in the graph"**

- 💬 The status document's list of disease identifier prefixes leaves out six DOID entries. ([R-A1-15](../reconciliation/register/A1.md#r-a1-15))
- 💬 Identifier-prefix counts came from a one-off command; the counting script stores one example per label. ([R-A1-16](../reconciliation/register/A1.md#r-a1-16))
- 🔴 The key probe prints its disease match counts but stores neither; its count with cross-reference codes is in no file. ([R-A2-05](../reconciliation/register/A2.md#r-a2-05))

**Belongs with section 6, "The three frozen outputs: candidate list, answer key, lookup tables (A4–A6)"**

- 💬 The last version of the candidate-list script was never shown running; the stored figures are from the version before. ([R-A4-05](../reconciliation/register/A4.md#r-a4-05))
- 💬 'One graph node per compound' is not enforced: two Broad compounds each keep two nodes in the candidate list. ([R-A4-10](../reconciliation/register/A4.md#r-a4-10))
- 💬 When several Broad compounds reach one graph node, the candidate list keeps one name, chosen by row order. ([R-A4-11](../reconciliation/register/A4.md#r-a4-11))
- 💬 The figure 16,015 'drug-target edges' is a count of table rows that includes names matching no gene. ([R-A4-13](../reconciliation/register/A4.md#r-a4-13))
- ⚠ The retry of 66 unmatched drug-target names against alternative gene names was described and never built. ([R-A4-14](../reconciliation/register/A4.md#r-a4-14))
- 💬 Which Broad name a drug node gets is not fixed when several compounds share a structure key. ([R-A6-13](../reconciliation/register/A6.md#r-a6-13))

**Belongs with no single section**

- 💬 The probe's usage text and the chat's recording command name Broad files that do not exist under those names. *Stops or misleads a re-run.* ([R-A2-29](../reconciliation/register/A2.md#r-a2-29))
- ⚠ The script that lists nodes outside the graph's main body cannot find its input file unless told where it is. *Stops or misleads a re-run.* ([R-A3-01](../reconciliation/register/A3.md#r-a3-01))
- 💬 Running the first A6 script again on its own wipes what the later A6 scripts wrote into the decisions file. *Stops or misleads a re-run.* ([R-A6-01](../reconciliation/register/A6.md#r-a6-01))
- 🔴 The keys file says cross-references add no repoDB disease, yet the two extra diseases can only come from them. ([R-A2-04](../reconciliation/register/A2.md#r-a2-04))
- ⚠ The statement that the description field is empty on all 190,531 nodes was never shown, and a stored file points against it. ([R-A2-15](../reconciliation/register/A2.md#r-a2-15))
- 🔴 A warning in the node script tells the user to raise an option that does not affect nodes. ([R-A2-31](../reconciliation/register/A2.md#r-a2-31))
- 💬 The frozen keys file still marks as open four matching rules that step A6 later settled. ([R-A2-32](../reconciliation/register/A2.md#r-a2-32))
- 💬 The status document blames the wrong Polars call for two warnings the script still prints. ([R-A4-06](../reconciliation/register/A4.md#r-a4-06))
- 💬 The script's warning and the status document name the wrong script as the origin of the frozen 719. ([R-A5-02](../reconciliation/register/A5.md#r-a5-02))
- 💬 The status document ties a library warning to a function the A5 and A6 scripts never call. ([R-A5-10](../reconciliation/register/A5.md#r-a5-10))
- ⚠ The first A6 script still prints a green 'ratified ... OK' line for 19 of 49 and records a ratified status. ([R-A6-02](../reconciliation/register/A6.md#r-a6-02))
- 💬 The ratification script can print RATIFIED when some groups were neither confirmed nor refuted. ([R-A6-07](../reconciliation/register/A6.md#r-a6-07))
- 💬 The status document lists the old 719 twice among superseded beliefs, with two different explanations. ([R-A6-11](../reconciliation/register/A6.md#r-a6-11))
- 💬 The A6 scripts define file names they never read, and the frozen keys file is opened by none of them. ([R-A6-17](../reconciliation/register/A6.md#r-a6-17))

<!-- register-addition:end -->

---
*Re-checked on 2026-11-14 against commit `57edc92`, the files under `data/` and `artifacts/`, and the four STATUS documents in `docs/status/`.*

---

<a id="m04"></a>

## M4 · Leakage, circularity, holdouts (A7–A8) — removing the answer key, then measuring what is left

<!-- register-addition:start -->

> **Added 4 December 2026.** This module has been compared with the reconciled register in [docs/reconciliation/](../reconciliation/REGISTER.md). 7 statements below carry a correction note directly underneath, and 14 further points are listed in the last section, "Corrections and additions from the reconciled register". The text written on 14 November 2026 is unchanged.

<!-- register-addition:end -->


### The short version

This module answers: how is the test kept honest, and how much can the test actually tell us?

Think of the evaluation as an exam. The questions are "which drug treats this disease?", and the knowledge graph is the textbook the system may consult. The textbook originally contains the answers, as edges that say "drug X is indicated for disease Y". Stage A7 removes all 79,949 such edges and sets aside three fixed sets of exam questions. Two measurements then say how far the exam can be trusted. First, 94.5% of the exam questions are facts the textbook itself held before the removal, taken from the same upstream database as the answer key, so only about 217 questions test anything new. Second, removing the edges leaves some answer drugs with no route to any disease, so a perfect score is impossible; that gap is counted and reported, not hidden. Every result in Modules 9 and 10 is read through these two measurements.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "so only about 217 questions test anything new". This is true only in part. The 94.5% and the 217 were measured on the whole pool of 3,969 known treatments (positives), before any exam was cut from it and before duplicated disease identifiers were merged; after the merge the figure is 216. They are not counts of exam questions. Each exam is about a fifth of the pool, so the questions that were not already a treatment edge in the graph (Stratum A, section 3) number 38 in the random exam, 24 in the drug-cold exam and 31 in the disease-cold exam. Register rows: [R-A8-23](../reconciliation/register/A8.md#r-a8-23), [R-A5-05](../reconciliation/register/A5.md#r-a5-05).

<!-- register-addition:end -->

### Words used in this module

- **Pair**: one drug plus one disease.
- **Positive / negative**: a positive is a pair where the drug is an approved treatment for the disease. A negative is a pair whose clinical trials were terminated, withdrawn or suspended.
- **Edge, label, relation**: an edge is one stated relationship between two things in the graph. Its label names the two kinds of thing it joins (`DRG-DIS` is drug to disease); its relation names the relationship (`INDICATION` means "treats").
- **Leakage**: the system being able to look up a test answer instead of working it out.
- **Holdout**: the pairs set aside as exam questions.
- **Split**: one way of choosing the holdout. The project builds three.
- **Seed**: the starting number for a random-number generator. The same seed gives the same "random" choices every time.
- **Cold**: a drug or disease about which the system has been given no treatment information at all.
- **Circular**: a positive pair that was already written in the graph as a treatment edge before the removal.
- **Stratum** (plural strata): a named subset of the exam questions that is scored separately. There are three: A, B and C.
- **Hop**: one step along one edge. "Disease to gene to drug" is two hops.
- **Connected component**: a group of nodes in which you can get from any one to any other by following edges. This module calls it an island.
- **Whitelist**: the fixed list of drugs the system may propose (1,700 marketed drugs from Module 3).
- **Recall**: the share of correct answers a system finds. A **ceiling** is the highest recall that is possible at all.
- **Gate**: a check in a script that stops the pipeline if a count is wrong.
- **Fingerprint (sha256 checksum)**: a short code computed from a file's contents; if the file changes, the code changes.
- **Stages A5, A7, A8**: the project's numbered data-preparation steps. A5 built the answer key, A7 removes the edges and builds the exams, A8 measures what is still reachable.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "The same seed gives the same "random" choices every time.". This is true only in part. A seed fixes the sequence of random numbers, and nothing else. The choices repeat only if the items being chosen from arrive in the same order each time. Stage A7 picks the random exam by row position in a table whose row order is not fixed (it changes from one run to the next), so the same seed, 20260727, picks different pairs on each run. The two cold exams sort their drugs or diseases before drawing, so for them the same seed does give the same choice. Register row: [R-A7-01](../reconciliation/register/A7.md#r-a7-01).

<!-- register-addition:end -->

Two marks are used in the last section: ⚠ means the project's own STATUS documents already record the problem; 🔴 means this walkthrough found it and it is recorded nowhere else.

### 1. The answer key is seven kinds of edge, and all 79,949 are removed

**What was done.** Every edge that directly states a clinical use of a drug was deleted from the graph the system searches. That is seven label-and-relation combinations:

| Edge joins | Relation | Edges removed |
|---|---|---|
| drug and disease | `INDICATION` (treats) | 57,601 |
| drug and disease | `CONTRAINDICATION` (must not be used in) | 11,718 |
| drug and disease | `OFF_LABEL_USE` | 1,061 |
| drug and phenotype | `CONTRAINDICATION` | 8,279 |
| drug and phenotype | `INDICATION` | 1,027 |
| drug and phenotype | `OFF_LABEL_USE` | 201 |
| drug and biological process | `INDICATION` | 62 |
| | **Total** | **79,949** |

A phenotype here is an observable trait or symptom. The counts were re-read from [removed_edge_ids.csv](../../data/holdout/removed_edge_ids.csv).

**Why more than the treatment edges.** The first three rows are every drug–disease edge in the graph, 70,380 in all. Removing only the 57,601 treatment edges would have left 12,779 other drug–disease edges, and 22,348 clinical-use edges in all. A drug's contraindications and off-label uses come from the same body of prescribing knowledge as its approved uses, so they give the answer away almost as well. After the removal, the searchable graph has no direct drug–disease edge of any kind.

**The judgement call.** For the drug–phenotype edges there was a narrower option: remove contraindications only for the drugs in the exam. The project removed all three clinical relations in full instead (9,507 edges). Two reasons are recorded: the narrow option can only be scoped by drug, so it does nothing for the main exam, which holds out diseases; and it would have left that edge type partly alive, which the database-loading check is written to reject. Other drug–phenotype edges (4,251 association and side-effect edges) stay. Whether contraindications would help as evidence was deferred to a later experiment.

**How.** The script matches the seven combinations against the clean edge tables and writes the matches to a ledger, `removed_edge_ids.csv`. Each row carries the two node IDs, the label, the relation and the `endpoint_key`. The `endpoint_key` (Module 3) is an order-independent ID for an edge; it is copied, never rebuilt, because every later step removes edges by matching on it, and a wrongly rebuilt key matches nothing without raising an error. The script stops unless exactly 79,949 edges are found, exactly 70,380 of them are drug–disease, and the key contains its special separator character. The database is then rebuilt from scratch without these edges (Module 5): 21,813,816 edges become 21,733,867, and the 57 label-and-relation combinations become 50.

**Why it matters later.** After removal a drug is attached to the graph only through drug–gene edges (20,694), drug–drug edges (1.3 million) and the remaining drug–phenotype edges. Any route from a disease to a drug must pass through something else, usually a gene. The comparison model in Module 6 (a statistical model trained on the graph's edges) is given some treatment edges back under strict control; the searchable graph never is.

### 2. Circularity: most exam questions were already written in the textbook

**What was measured.** Before removing anything, stage A5 took the 3,969 positives whose drug and disease both exist in the graph and asked: how many of these pairs were already a treatment edge in the graph? The answer is **3,752 of 3,969, or 94.5%**. Only 217 were not ([a5_circularity.json](../../data/manifest/a5_circularity.json)).

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "stage A5 took the 3,969 positives whose drug and disease both exist in the graph". This is true only in part. The 3,969 are the positives whose drug and disease stage A5 managed to match to a graph node, which is fewer than those that exist in the graph. Of the 476 answer-key drugs A5 left unmatched, 422 have a graph node whose identifier is the text DRUGBANK: followed by the drug's DrugBank number, a form A5 never tries. Those 422 drugs carry 517 further positive pairs (and 227 negative pairs) whose disease was matched. These pairs are in no exam and are not part of the 94.5% measurement. Register row: [R-A5-14](../reconciliation/register/A5.md#r-a5-14).

<!-- register-addition:end -->

**Why it happens.** The answer key, repoDB, is built from a drug-information database called DrugCentral. The graph's treatment edges also come largely from DrugCentral: 3,713 of the 3,752 matching edges list it as a source. The exam and the textbook share an author.

**Why removal does not cure it.** Removing the edges stops the system from reading the answer directly. It does not make the answer independent. If the system "rediscovers" one of those 3,752 pairs by walking from the disease through a gene to the drug, it has reconstructed a fact the graph's own sources already asserted. That is a useful check that the machinery works, but it is not evidence that the system can find a treatment nobody has recorded. The project's rule is therefore: results on the 94.5% are reported but never used as the headline. The headline is the small remainder.

**A note on the number.** The 94.5% was measured before the 21 duplicated disease identifiers were merged (Module 3). After the merge the pool is 3,943 pairs; by my recomputation from the stored files, 3,727 are circular and 216 are not. No project file records the after-merge figure, and the conclusion is unchanged.

### 3. The three strata, and why "Stratum A" has several counts

**The definition the code uses.** The scoring code sorts every exam question into one of three strata, in this order:

1. **Stratum C (ceiling)**: the answer drug has no route to any disease in the searchable graph (section 5). Counted, not scored.
2. **Stratum B (circular)**: otherwise, the pair was one of the removed treatment edges. Scored, reported, not headlined.
3. **Stratum A (independent)**: everything else. The only test of finding something new.

Per exam, from the scoring output in [artifacts/d4_harness/](../../artifacts/d4_harness/) (I reproduced the same numbers from the holdout files):

| Exam | Positives | Stratum A | Stratum B | Stratum C |
|---|---|---|---|---|
| random | 732 | 38 | 672 | 22 pairs (20 drugs) |
| drug_cold | 916 | 24 | 860 | 32 pairs (16 drugs) |
| disease_cold | 784 | 31 | 725 | 28 pairs (23 drugs) |

**Why other numbers appear elsewhere.** Five different "Stratum A" counts are in circulation. They are all correct for what they count:

| Count | What it counts | Where it comes from |
|---|---|---|
| 217 | all non-circular positives, project-wide, before the disease merge | `a5_circularity.json` |
| 216 | the same after the merge | recomputed here |
| 38 / 24 / 31 | per exam, as scored (random / drug_cold / disease_cold) | the scoring code |
| 38 / 26 / 33 | per exam, in the retrieval report of Module 7 | [b7_stratumA.py](../../scripts/b7_stratumA.py) |
| 6 / 4 / 4 | per exam, when the answer drug must also be on the candidate list | the scoring code, "whitelist" mode |

The scored and retrieval-report counts differ for two reasons, which I confirmed by recomputing both. The retrieval script does not set aside pairs whose drug is stranded (that adds 1, 3 and 2 pairs). It also treats a pair as circular if it matches any removed drug–disease edge, including contraindication and off-label edges, where the scoring code looks only at treatment edges (that removes 1, 1 and 0 pairs). The two effects cancel for the random exam, which is why both say 38. Quote the scored counts.

The last row comes from a second scoring mode that only accepts answer drugs on the 1,565-drug candidate list. In that mode the pairs whose drug is reachable but not on the list form an extra "not a candidate" group: 229, 335 and 249 pairs for the random, drug_cold and disease_cold exams.

**What Stratum A is not.** The report says a Stratum A pair is "defined" by the drug sharing no disease gene with the disease, and the README and Phase B STATUS argue the same way: a two-hop search cannot find such pairs by construction. The code defines Stratum A only as "not a removed treatment edge". Nothing in the repository tests whether these pairs share a gene. What was measured is narrower: in the retrieval output, only 5, 4 and 4 Stratum A pairs per exam have an answer drug that is on the candidate list at all, and none of those 13 was retrieved. Most Stratum A pairs are out of reach because their drug is not a candidate. Of the 216 project-wide, only 47 have a drug on the final candidate list.

### 4. The frozen holdout: three exams from one pool

**What was done.** From the 3,943 usable positives the project builds three separate exams. They overlap (195 pairs are in both the drug-cold and disease-cold exams), so they are three different tests of one pool, not three slices of it.

| Exam | How questions are chosen | What it tests | Positives / negatives |
|---|---|---|---|
| random | each pair independently has a 20% chance | the easiest case: the drug and the disease both still appear in other pairs | 732 / 319 |
| drug_cold | each drug has a 20% chance; if chosen, every pair containing it is held out (318 of 1,445 drugs) | "here is a drug with no treatment record; what does it treat?" | 916 / 323 |
| disease_cold (headline) | the same, by disease (134 of 619 diseases) | "here is a disease with no known treatment; what might treat it?" | 784 / 208 |

**Why disease-cold is the headline.** It is the real repurposing question: a disease for which the system has been told nothing about treatments.

**Why the sizes are not exactly 20%.** Selection is a separate random draw per item, not "take exactly one fifth". In the cold exams a chosen drug or disease brings all its pairs with it, so drug_cold ends up with 23% of the pairs. Negatives for the cold exams are the failed-trial pairs that involve the same held-out drugs or diseases. Negatives for the random exam are drawn separately, with their own generator.

**What "frozen" means.** The random draws use a fixed seed, 20260727, with a small offset per exam so the three draws differ; re-running gives identical exams. Every output file's sha256 fingerprint is written to [MANIFEST.json](../../data/holdout/MANIFEST.json), so any later change is detectable. The code comment says: freeze once, never regenerate "to be safe".

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "re-running gives identical exams". This is true only in part. Re-running stage A7 with the same seed gives the same drug_cold and disease_cold exams (the same pairs, in a different row order, so the file fingerprints differ). It does not give the same random exam: that exam keeps rows by their position in a table whose row order changes from run to run, so a re-run holds 732 positives and 319 negatives again but mostly different pairs (about 130 to 150 of the 732 positives are shared). The stored files under data/holdout/splits/ are the only copy of the random exam. Register row: [R-A7-01](../reconciliation/register/A7.md#r-a7-01).

<!-- register-addition:end -->

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "Every output file's sha256 fingerprint is written to". This is true only in part. The record file MANIFEST.json holds fingerprints for the 16 files stage A7 itself wrote, and all 16 still match. Four files added to data/holdout/ later are in no record file: the three reachability outputs of stage A8 (a8_reachability.json, a8_unreachable_drugs.parquet and the 1,565-drug candidate list candidate_whitelist_reachable.csv) and holdout_positives_unscoreable_drugs.csv from the edgeless check. A change to any of these four cannot be detected from a stored fingerprint. No script compares fingerprints; the A7 check script only tests that the entries exist. Register rows: [R-A7-10](../reconciliation/register/A7.md#r-a7-10), [R-A8-06](../reconciliation/register/A8.md#r-a8-06).

<!-- register-addition:end -->

**Two details.** The files `holdout_positives.csv` and `holdout_negatives.csv` at the top of [data/holdout/](../../data/holdout/) are the disease-cold exam; their fingerprints equal those of the disease-cold files under `splits/`. And a fourth exam based on dates (test on treatments approved after a cut-off) was dropped, because the two releases of the graph contain identical treatment edges, so there is nothing newer to test on.

**The count that moved.** Stage A5 had measured 3,969 usable positives. Merging the duplicated disease identifiers removes 26 double-counted pairs, giving 3,943. The first version of the script checked for 3,969 after the merge and correctly stopped with an error. The fix checks 3,969 before the merge (which proves the tables were matched correctly), applies the merge, then checks that the loss is fully explained by pairs that involved a merged identifier. The project's lesson: when a step changes a count, check the count on both sides of the step.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "then checks that the loss is fully explained by pairs that involved a merged identifier". This is true only in part. The check after the merge cannot fail. It stops the script only if more positive pairs disappeared than the number of pairs that sat on one of the 22 alternate disease identifiers, and a pair can only disappear if it sat on one. It prints neither number and does not look at the negatives at all. For the stored data the claim it was meant to prove is nonetheless true: 26 positive pairs sat on an alternate identifier and 26 were merged away, and the negatives stay at 1,425. Register row: [R-A7-05](../reconciliation/register/A7.md#r-a7-05).

<!-- register-addition:end -->

### 5. The reachability ceiling

**The problem.** Removing 79,949 edges leaves some drugs with no route to any disease. A system that works by following edges can never propose such a drug, whatever its quality.

**How it is measured.** The graph is divided into islands (connected components, ignoring edge direction). A drug can reach some disease if and only if its island contains at least one disease. This is exact and takes seconds. An earlier attempt searched for a path drug by drug, ran past five minutes and was abandoned.

**What was found** ([a8_reachability.json](../../data/holdout/a8_reachability.json) and `a8_unreachable_drugs.parquet`):

| Group | Stranded drugs |
|---|---|
| All 16,766 drugs in the graph | 6,801 |
| of which have no edges left at all | 4,333 |
| of which still have edges, but on an island with no disease | 2,468 |
| The 1,700 candidate drugs | 135 (86 with no edges, 49 on a disease-free island) |
| Answer drugs in the random exam | 20 of 480 |
| Answer drugs in the drug_cold exam | 16 of 318 |
| Answer drugs in the disease_cold exam | 23 of 466 |

The per-exam figures count distinct drugs. One stranded drug can be the answer to several questions, so the affected pairs are 22, 32 and 28.

**Two lists, two opposite treatments.**

- **Candidate list: stranded drugs are dropped.** They can never be supported by evidence, so keeping them only adds noise. The list used from here on is [candidate_whitelist_reachable.csv](../../data/holdout/candidate_whitelist_reachable.csv), with **1,565 drugs**.
- **Exam: stranded answers are kept.** Deleting questions after discovering they cannot be answered would make the score look better than it is. They become Stratum C and set the ceiling: in the disease-cold exam the best possible recall is 96.4%.

The headline exam carries the largest number of stranded answer drugs (23).

**Two cautions.** "No edges left" undercounts: an earlier quick check found 86 candidate drugs and 13 disease-cold answer drugs with no edges, but the island method found 135 and 23, because a drug can keep edges and still be cut off from every disease. And the ceiling is generous. "Reachable" means a path of any length to any disease. The search in Module 7 walks two hops to the one disease being asked about, so what it can actually find is far less than this ceiling suggests.

### 6. Inference exclusions

Stage A7 also writes three lists of things a deployed system should never present as a new discovery:

| List | Rows | What it is |
|---|---|---|
| Known treatments, minus the holdout | 56,809 pairs | The treatment edges that were removed from the graph. The exam's own answers are left off the list, because forbidding them would force the score to zero. |
| OBA identifiers | 10,997 | Entries filed as diseases that are measurable traits, not diseases (Module 3). |
| Off-main-graph drugs | 982 | Drugs outside the main connected body of the original graph (Module 3). |

Two facts about these lists are in the discrepancy section: nothing reads them, and the first one is correct for only one of the three exams.

### How the code does it

- **Removal.** The seven combinations are listed at [a7_leakage_holdout.py:74-82](../../scripts/a7_leakage_holdout.py#L74-L82); the match and its three checks are at [lines 113–136](../../scripts/a7_leakage_holdout.py#L113-L136). The expected counts (79,949; 70,380; 3,969; 1,700) are constants typed into the script at [lines 83–86](../../scripts/a7_leakage_holdout.py#L83-L86).
- **The before-and-after check on 3,969.** [Lines 199–222](../../scripts/a7_leakage_holdout.py#L199-L222).
- **Splits.** [Lines 245–266](../../scripts/a7_leakage_holdout.py#L245-L266); the headline copy and the exclusion lists follow at [lines 273–312](../../scripts/a7_leakage_holdout.py#L273-L312).
- **A7 checks.** [a7_verify.py](../../scripts/a7_verify.py) runs ten checks. Those about the holdout itself (unique keys, merged disease IDs, no overlap between positives and negatives, no overlap with the exclusion list) read only the top-level files, that is, only the disease-cold exam.
- **Edge list for the comparison model.** [a8_emit_kge.py](../../scripts/a8_emit_kge.py#L53-L71) re-applies the removal and stops unless exactly 21,733,867 edges and 50 edge types remain. It then drops 5,761 edges that join a node to itself, writing 21,728,106 rows.
- **Islands.** The query is at [a8_reachability.py:54-63](../../scripts/a8_reachability.py#L54-L63). It needs the running database with its graph-algorithms plugin, so it cannot be re-run here. One safety check is a hard stop (every edgeless drug must be in the stranded set); the other only prints a warning.
- **Strata.** The circular set is built at [d3_evaluate_kge.py:77-91](../../scripts/d3_evaluate_kge.py#L77-L91) and applied at [d4_harness.py:127-131](../../scripts/d4_harness.py#L127-L131).

### Files to read, in order

1. [a7_leakage_holdout.py](../../scripts/a7_leakage_holdout.py): the list of seven, the before-and-after check, the splits.
2. [a7_decisions.json](../../data/holdout/a7_decisions.json): the judgement calls in the project's own words.
3. [a5_circularity.json](../../data/manifest/a5_circularity.json): a short file holding the most important measurement in the project.
4. [a8_reachability.py](../../scripts/a8_reachability.py) and [a8_reachability.json](../../data/holdout/a8_reachability.json).
5. [data/holdout/splits/](../../data/holdout/splits/) and [candidate_whitelist_reachable.csv](../../data/holdout/candidate_whitelist_reachable.csv).

### Discrepancies and traps

- ⚠ **The stranded-drug counts are often quoted in the wrong order (erratum ED3, still open).** The measured values are random 20, drug_cold 16, disease_cold 23. The [Phase A STATUS](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) writes "23/16/20 per split" without labels in four places (decision D35, section 7 items 3 and 4, and the A8 changelog entry). That order matches its own section 4 table (disease_cold, drug_cold, random) but not the usual order (random first), and, according to the Phase D STATUS, a how-to document (not in the repository) attached the usual labels to it. The unlabelled triple also survives in comments at [d1_assemble_kge_data.py:19](../../scripts/d1_assemble_kge_data.py#L19) and [check_a8_reachability.py:3](../../scripts/check_a8_reachability.py#L3). The same STATUS rows call these "holdout positives"; they are drugs. Checked against `a8_reachability.json`.
- ⚠ **Drugs and pairs are different counts (erratum ED8).** 20/16/23 are drugs; 22/32/28 are pairs. Checked in `artifacts/d4_harness/`.
- 🔴 **Nothing reads the three exclusion lists.** No script except the one that writes them and `a7_verify.py` mentions `inference_exclusions/` (searched across `scripts/`), and the retrieval, agent and serving scripts contain no other filter for known treatments. Nothing stops the deployed system presenting a known treatment as new.
- 🔴 **The known-treatments list is valid for the disease-cold exam only.** It subtracts just the headline holdout ([line 277](../../scripts/a7_leakage_holdout.py#L277)). 574 of the 732 random-exam positives and 698 of the 916 drug-cold positives are still on it, so applying it to those exams would forbid most of their correct answers. The check that guards against this reads only the disease-cold files.
- 🔴 **Check G3 in [a8_verify.py](../../scripts/a8_verify.py#L19) can never fail.** It looks for relation names starting `DRG_DIS__` (underscore), but the file it checks spells them `DRG-DIS__` (hyphen). Removal is really enforced by the two counts in `a8_emit_kge.py` and by an assertion at [d1_assemble_kge_data.py:64](../../scripts/d1_assemble_kge_data.py#L64). This is M12 register item C4, still true.
- 🔴 **"Stratum A pairs share no disease gene by definition" is an interpretation, not something the code checks.** See section 3. The zero in the retrieval report rests on 13 pairs across three exams.
- 🔴 **Two Stratum A counts, 38/24/31 and 38/26/33.** See section 3 for the cause. `b7_stratumA.py` also has the disease-cold file name typed in, so it reports one exam per edit. This is M12 register item B5.
- 🔴 **`holdout_positives_unscoreable_drugs.csv` has 15 rows, not 13.** It lists 15 pairs covering 13 drugs. The Phase A STATUS and a comment at [a8_reachability.py:42](../../scripts/a8_reachability.py#L42) say "13 rows", and the script that writes it prints the drug count as the row count ([a8_edgeless_check.py:55-60](../../scripts/a8_edgeless_check.py#L55-L60)).
- 🔴 **"1,565" in the README has no unit.** [README.md](../../README.md) line 126 says "reachable whitelist (1,565)". It is 1,565 drugs (1,700 minus 135). This is half of M12 register item B4; the README does not say "diseases", it just does not say.
- 🔴 **The abandoned path-search script is still in the tree.** [a8_reachability_check.sh](../../scripts/a8_reachability_check.sh) is the drug-by-drug search that ran past five minutes. Use `a8_reachability.py`.
- 🔴 **Not re-runnable from the repository alone.** The A7 and A8 scripts read `data/canon/`, which is excluded from version control, and `a8_reachability.py` needs the live database. The exclusion is deliberate: the project's author confirms (2026-11-14) that the cleaned graph was too bulky to store on the remote Git host. To re-run these stages, rebuild `data/canon/` with stages A1 and A2 first.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "To re-run these stages, rebuild `data/canon/` with stages A1 and A2 first.". This is true only in part. Stages A1 and A2 are not enough. Stage A4 (a4_candidate_universe.py) must also be re-run, because it writes the candidate list data/canon/candidate_whitelist.parquet (1,700 drugs), which the A7 script, the edgeless check and the reachability script all read. And re-running A7 is not harmless: it overwrites the stored exam files, and the random exam would come back with mostly different pairs (see the note in section 4), so the published random-exam results could no longer be reproduced. Keep a copy of data/holdout/ first. Register rows: [R-A7-16](../reconciliation/register/A7.md#r-a7-16), [R-A8-10](../reconciliation/register/A8.md#r-a8-10), [R-A7-01](../reconciliation/register/A7.md#r-a7-01).

<!-- register-addition:end -->

### Where this is recorded

Decisions are in section 3 and errata in section 6 of each STATUS document; failures are in section 8.

| Statement | ID | Document |
|---|---|---|
| The whole drug–disease label is leakage | E3 | [Phase A STATUS](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| Drug–phenotype clinical relations removed in full | D29 | Phase A STATUS |
| Holdout keyed on graph node IDs; disease merge applied first | D30, D31 | Phase A STATUS |
| Three splits, seed, 20%, date-based split dropped | D32 | Phase A STATUS |
| The three exclusion lists | D19, D33 | Phase A STATUS |
| 3,969 before the merge, 3,943 after | D34, E26, A7-1 | Phase A STATUS |
| Drop stranded candidates, keep stranded answers | D35 | Phase A STATUS |
| "Edgeless" undercounts; path search abandoned | E27, E29, A8-1 | Phase A STATUS |
| 94.5% circularity | section 4 | Phase A STATUS |
| Stratum A is primary; strata built from the stranded-drug file | D-D12, D-D13 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| Order of 20/16/23; drugs versus pairs | ED3, ED8 | Phase D STATUS |
| Retrieval report's Stratum A counts | section 4 | [Phase B STATUS](../status/RETRACERX_PHASE_B_STATUS_COMPLETED.md) |

<!-- register-addition:start -->

### Corrections and additions from the reconciled register (added 4 December 2026)

This section was added after the module was written. Nothing above it has been removed or reworded. Where a statement above needed a correction, a note beginning "Correction added" stands directly below the paragraph, list or table that holds it. The source is the reconciled register in [docs/reconciliation/](../reconciliation/REGISTER.md): a list of 397 checked points, made by comparing the records of the chats in which the project was built with the code, the stored files and this walkthrough. Each point has an identifier such as R-A7-01, which links to the full entry and its evidence.

#### Statements in this module that are corrected

| Where | The module says | What is right | Register row |
|---|---|---|---|
| Section 4 | "re-running gives identical exams" | Re-running stage A7 with the same seed gives the same drug_cold and disease_cold exams (the same pairs, in a different row order, so the file fingerprints differ). It does not give the same random exam: that exam keeps rows by their position in a table whose row order changes from run to run, so a re-run holds 732 positives and 319 negatives again but mostly different pairs (about 130 to 150 of the 732 positives are shared). The stored files under data/holdout/splits/ are the only copy of the random exam. | [R-A7-01](../reconciliation/register/A7.md#r-a7-01) |
| "The short version" | "so only about 217 questions test anything new" | The 94.5% and the 217 were measured on the whole pool of 3,969 known treatments (positives), before any exam was cut from it and before duplicated disease identifiers were merged; after the merge the figure is 216. They are not counts of exam questions. Each exam is about a fifth of the pool, so the questions that were not already a treatment edge in the graph (Stratum A, section 3) number 38 in the random exam, 24 in the drug-cold exam and 31 in the disease-cold exam. | [R-A8-23](../reconciliation/register/A8.md#r-a8-23), [R-A5-05](../reconciliation/register/A5.md#r-a5-05) |
| "Words used in this module" | "The same seed gives the same "random" choices every time." | A seed fixes the sequence of random numbers, and nothing else. The choices repeat only if the items being chosen from arrive in the same order each time. Stage A7 picks the random exam by row position in a table whose row order is not fixed (it changes from one run to the next), so the same seed, 20260727, picks different pairs on each run. The two cold exams sort their drugs or diseases before drawing, so for them the same seed does give the same choice. | [R-A7-01](../reconciliation/register/A7.md#r-a7-01) |
| Section 2 | "stage A5 took the 3,969 positives whose drug and disease both exist in the graph" | The 3,969 are the positives whose drug and disease stage A5 managed to match to a graph node, which is fewer than those that exist in the graph. Of the 476 answer-key drugs A5 left unmatched, 422 have a graph node whose identifier is the text DRUGBANK: followed by the drug's DrugBank number, a form A5 never tries. Those 422 drugs carry 517 further positive pairs (and 227 negative pairs) whose disease was matched. These pairs are in no exam and are not part of the 94.5% measurement. | [R-A5-14](../reconciliation/register/A5.md#r-a5-14) |
| Section 4 | "then checks that the loss is fully explained by pairs that involved a merged identifier" | The check after the merge cannot fail. It stops the script only if more positive pairs disappeared than the number of pairs that sat on one of the 22 alternate disease identifiers, and a pair can only disappear if it sat on one. It prints neither number and does not look at the negatives at all. For the stored data the claim it was meant to prove is nonetheless true: 26 positive pairs sat on an alternate identifier and 26 were merged away, and the negatives stay at 1,425. | [R-A7-05](../reconciliation/register/A7.md#r-a7-05) |
| "Discrepancies and traps" | "To re-run these stages, rebuild `data/canon/` with stages A1 and A2 first." | Stages A1 and A2 are not enough. Stage A4 (a4_candidate_universe.py) must also be re-run, because it writes the candidate list data/canon/candidate_whitelist.parquet (1,700 drugs), which the A7 script, the edgeless check and the reachability script all read. And re-running A7 is not harmless: it overwrites the stored exam files, and the random exam would come back with mostly different pairs (see the note in section 4), so the published random-exam results could no longer be reproduced. Keep a copy of data/holdout/ first. | [R-A7-16](../reconciliation/register/A7.md#r-a7-16), [R-A8-10](../reconciliation/register/A8.md#r-a8-10), [R-A7-01](../reconciliation/register/A7.md#r-a7-01) |
| Section 4 | "Every output file's sha256 fingerprint is written to" | The record file MANIFEST.json holds fingerprints for the 16 files stage A7 itself wrote, and all 16 still match. Four files added to data/holdout/ later are in no record file: the three reachability outputs of stage A8 (a8_reachability.json, a8_unreachable_drugs.parquet and the 1,565-drug candidate list candidate_whitelist_reachable.csv) and holdout_positives_unscoreable_drugs.csv from the edgeless check. A change to any of these four cannot be detected from a stored fingerprint. No script compares fingerprints; the A7 check script only tests that the entries exist. | [R-A7-10](../reconciliation/register/A7.md#r-a7-10), [R-A8-06](../reconciliation/register/A8.md#r-a8-06) |

#### Points this module did not have

Each line is the title of a register entry that is still open, which means the problem is still in the repository or could not be ruled out without running the project. Three marks say where the point was first written down: ⚠ in the project's own STATUS documents; 💬 in the chat records; 🔴 nowhere, it was found while the register was being built. "Stops or misleads a re-run" means that someone rebuilding the project from a fresh copy would be halted, or would get a different result without being told.

**Belongs with section 2, "Circularity: most exam questions were already written in the textbook"**

- 🔴 422 repoDB drugs whose graph node is named by its DrugBank number are never matched to the graph. *Fixing it would change a reported figure.* ([R-A5-14](../reconciliation/register/A5.md#r-a5-14))

**Belongs with section 4, "The frozen holdout: three exams from one pool"**

- 💬 A re-run with the same seed gives a different random split, with the same row counts. *Stops or misleads a re-run.* *Fixing it would change a reported figure.* ([R-A7-01](../reconciliation/register/A7.md#r-a7-01))
- 💬 The check behind "fully attributable to the 21 codes" can never fail and skips the negatives. ([R-A7-05](../reconciliation/register/A7.md#r-a7-05))
- 💬 The disease merge is recorded as by disease code but is done by node; a leftover table is unused. ([R-A7-06](../reconciliation/register/A7.md#r-a7-06))
- 🔴 Two checksums tied to the holdout manifest cannot match later even when nothing is wrong. ([R-A7-09](../reconciliation/register/A7.md#r-a7-09))
- 💬 Files added to the holdout folder after A7 are not covered by its manifest. ([R-A7-10](../reconciliation/register/A7.md#r-a7-10))

**Belongs with section 5, "The reachability ceiling"**

- 💬 The three files that say which drugs can reach a disease have no fingerprint in any record file. ([R-A8-06](../reconciliation/register/A8.md#r-a8-06))
- 💬 Three statements about the reachability result in the status document rest on no measurement. ([R-A8-21](../reconciliation/register/A8.md#r-a8-21))

**Belongs with no single section**

- 💬 The status document gives no order of commands for this step, and its next-steps section still treats it as not done. *Stops or misleads a re-run.* ([R-A8-18](../reconciliation/register/A8.md#r-a8-18))
- 💬 The comparison said to rule out a split by date was never shown run, and no script performs it. ([R-A1-12](../reconciliation/register/A1.md#r-a1-12))
- 💬 The A7 how-to and how-to v2 named by the status document are not in the repository. ([R-A7-22](../reconciliation/register/A7.md#r-a7-22))
- 💬 The calls behind two library warnings are unchanged; the status note blames a different call. ([R-A7-23](../reconciliation/register/A7.md#r-a7-23))
- 💬 The status document says the step's own guide was corrected; the guide was never corrected and is not in the repository. ([R-A8-08](../reconciliation/register/A8.md#r-a8-08))
- ⚠ The reachability run prints a deprecation notice from the add-on that is not an error. ([R-A8-24](../reconciliation/register/A8.md#r-a8-24))

<!-- register-addition:end -->

---
*Re-checked on 2026-11-14 against commit `57edc92`, the files under `data/` and `artifacts/`, and the four STATUS documents in `docs/status/`.*

---

<a id="m05"></a>

## M5 · The database, physically — four stored copies of one graph, and which one to trust

<!-- register-addition:start -->

> **Added 4 December 2026.** This module has been compared with the reconciled register in [docs/reconciliation/](../reconciliation/REGISTER.md). No statement below needed a correction, and 18 further points are listed in the last section, "Corrections and additions from the reconciled register". The text written on 14 November 2026 is unchanged.

<!-- register-addition:end -->


### The short version

"The database" in this project is four stored copies of the same graph, each shaped for one job. The downloaded files are the starting point, a cleaned set of tables is the copy every other copy is built from, the Neo4j graph database is the copy the retriever walks, and a plain three-column text file is the copy the baseline model trains on. When two copies disagree, the cleaned tables win, because they are the only copy that keeps where each fact came from.

Two naming decisions cause most of the confusion a newcomer will meet. First, every connection in the graph is named by a pair of things glued together (which two kinds of entity it joins, plus what the connection means). Second, that glued name is spelled with an underscore in Neo4j and with a hyphen in the training file. Mixing the two spellings does not raise an error. It quietly matches nothing.

None of the four copies is stored in this repository. What the repository holds is the scripts that build them and the small record files that describe exactly what was built.

### Words used in this module

- **Graph**: data stored as things and the connections between them, rather than as rows in a table.
- **Node**: one thing in the graph (one drug, one gene, one disease).
- **Edge** (Neo4j calls it a **relationship**): one connection between two nodes.
- **Node label**: the kind of thing a node is. This graph has ten, each a three-letter code such as `DRG` (drug), `DIS` (disease), `GEN` (gene).
- **Edge label**: which two kinds of node an edge joins, written as two codes with a hyphen, such as `DRG-GEN`.
- **Relation**: what the edge means, such as `TARGET` or `INDICATION` (an approved use of a drug for a disease).
- **Composite type**: the edge label and the relation glued into one name, such as `DRG_GEN__TARGET`.
- **Graph database**: software built to store a graph and answer "follow the connections" questions quickly. The one used here is **Neo4j**; its query language is called **Cypher**.
- **Parquet**: a compact file format for large tables.
- **Triple**: one edge written as three values: start node, connection name, end node.
- **Manifest**: a small record file listing what a step read and wrote, with counts and checksums.
- **Checksum (sha256)**: a fingerprint of a file. Two files with the same fingerprint are identical byte for byte.
- **Gate**: a check that stops the pipeline with an error if a count or condition is wrong.
- **Container**: a packaged, isolated copy of a program (here Neo4j) run by the tool Docker.
- **Bind mount**: a folder on the host machine that a container uses as if it were its own.

### 1. Why is there a graph database at all?

The central question the system asks is a path question: "starting from this disease, which drugs can I reach by following a gene?" Answering that from ordinary tables means joining a table of 21.7 million edges to itself for every step of the path. A graph database stores each node together with direct pointers to its neighbours, so following a connection is a lookup rather than a search through a table. That is the whole reason Neo4j is in the project.

Three parts of the system use it:

- **The retriever** ([M7](#m07)) walks from a disease to candidate drugs.
- **The citation checker** ([M8](#m08)) re-checks that an edge the agent cited really exists.
- **The reachability measurement** ([M4](#m04)) finds which drugs can no longer reach any disease.

Everything else, including building the exam, filtering the answer key and training the baseline model, is done on plain files without the database.

### 2. One graph, four stored forms

The same graph exists in four forms. Each later form is built from the earlier ones by a script, so each can be thrown away and rebuilt.

| # | Where it lives | What it is | What it is for | What only this copy has |
|---|---|---|---|---|
| 1 | `data/okg_cache/` | The 41 files downloaded from the OptimusKG 2.0 release, untouched | The fixed starting point | The original bytes, each with a recorded checksum |
| 2 | `data/canon/` (Parquet tables) | One cleaned node table and 27 edge tables, one per edge label | The copy everything else is built from | Where each edge came from (its sources), every original property, and the matching key used to remove edges safely |
| 3 | `neo4j/data/` (the Neo4j store) | The graph loaded into the database | Walking paths | Lookup structures for fast search, the composite type on every edge, and a marker saying which version is loaded |
| 4 | `data/kge_triples.tsv` | A three-column text file, one triple per line | Training the baseline model ([M6](#m06)) | Nothing extra, on purpose |

**Which copy is the source of truth.** Copy 2. Copies 3 and 4 are stripped-down extracts of it. In particular, copy 2 is the only place that records provenance (which upstream data source asserted each edge). When the system later shows evidence with its sources, it looks them up in copy 2, not in Neo4j.

**None of these four is in the repository.** All four paths are excluded from version control in [.gitignore](../../.gitignore), and none exists in a fresh clone. What is committed is the description of them: the checksums of the 41 downloaded files in [okg_manifest.json](../../data/manifest/okg_manifest.json), the measured counts in [a2_integrity.json](../../data/manifest/a2_integrity.json), and the expected size of the Neo4j store in [a3_manifest.json](../../data/manifest/a3_manifest.json). "Reproducible from pinned inputs" means exactly this: re-download the same 41 files, check their fingerprints against the manifest, and re-run the scripts.

**Two versions of copy 3 have existed.** Neo4j's free edition holds one database at a time, so only one version is loaded at once:

| Version | Nodes | Edges | Composite types | Used for |
|---|---|---|---|---|
| full | 190,531 | 21,813,816 | 57 | Early exploration, before the answer key was removed |
| filtered | 190,531 | 21,733,867 | 50 | Everything from retrieval onward |

The difference is the 79,949 answer-key edges removed in [M4](#m04). These counts are from [a3_manifest.json](../../data/manifest/a3_manifest.json). The same manifest records one side effect: 4,333 of the 16,766 drugs lose their last edge when the answer key is removed, leaving 12,433 drugs with at least one edge.

### 3. A connection's name is a pair glued together

Every edge in the source data carries two separate descriptions:

- the **edge label**, which says what kinds of node it joins (`DRG-DIS` is drug to disease), and
- the **relation**, which says what the connection means (`INDICATION`).

Neither one alone identifies a kind of connection. The project's own record gives two examples:

- The relation `INDICATION` appears under three different edge labels: drug to disease (57,601 edges), drug to phenotype, meaning an observable trait or symptom (1,027), and drug to biological process (62). Using the relation alone would treat these as one thing.
- The edge label `DRG-DIS` contains `INDICATION` and also `CONTRAINDICATION` (a condition where the drug must not be used). Using the label alone would merge "treats" with "must not be given for".

So the unit of meaning is the pair. Measured on the data there are 27 edge labels, 36 relations and 57 pairs that actually occur. The answer key in M4 is defined as 7 of these pairs.

Neo4j allows an edge exactly one type name. The project therefore glues the pair into a single name, the **composite type**: the edge label with its hyphen turned into an underscore, then two underscores, then the relation. `DRG-GEN` plus `TARGET` becomes `DRG_GEN__TARGET`.

For this to be safe, the glued name must be reversible (you can always split it back into the original pair) and must be a name Cypher accepts without special quoting. The script that builds the table of 57 names proves both before writing anything, and stops with an error otherwise:

- no edge label contains an underscore,
- no relation contains a double underscore,
- every glued name uses only letters, digits and underscores,
- splitting each name gives back exactly the pair it was built from,
- no two pairs produce the same name.

After the 7 answer-key pairs are removed, 50 composite types remain, covering 25 edge labels and 33 distinct relations. The "50" is used as a quick identity check all through the project: a database that reports 57 types is the unfiltered one.

### 4. The same pair is spelled two ways

The hyphen in an edge label such as `DRG-DIS` is the problem. In Cypher, an edge type is written inside a pattern like `-[:TYPE]->`, where hyphens are part of the arrow. A type name containing a hyphen would have to be wrapped in backticks every time it is used, so the Neo4j copy replaces the hyphen with an underscore.

The training file (copy 4) is built by a different script that simply joins the original edge label and relation with two underscores, leaving the hyphen in place. The result is two spellings of one pair:

| Where | Spelling of "drug to disease, indication" |
|---|---|
| Source data and copy 2 | two separate columns: `DRG-DIS` and `INDICATION` |
| Neo4j (copy 3) | `DRG_DIS__INDICATION` |
| Training file (copy 4) and the baseline model | `DRG-DIS__INDICATION` |

**What goes wrong if you mix them.** Nothing visible. Asking Neo4j for edges of type `DRG-DIS__INDICATION`, or asking the baseline model to score the relation `DRG_DIS__INDICATION`, is a request for a name that does not exist in that system. Depending on the call you get an empty result or a lookup failure far from the cause. An empty result is the dangerous case, because "no edges of this type" is also the correct answer in the filtered graph. A check written with the wrong spelling therefore always passes. One of the project's own checks has exactly this flaw (see the last section).

**The rule the project adopted.** Never type either spelling into code. Derive it for the system you are talking to:

- For the baseline model, read the string from the file `d1_meta.json` that the training-data step writes ([M6](#m06)).
- For Neo4j, convert that string by replacing the hyphen with an underscore, using `to_neo4j_type()` in [c0_config.py](../../scripts/c0_config.py#L83-L94).

Only the edge-label half differs. The relation half (`INDICATION`) is identical in both.

### 5. What the Neo4j copy leaves out, and the habits that follow

The Neo4j copy is deliberately thin. It is built for walking, not for looking things up in detail.

**What each node carries**: its identifier, its label, a name, and four fields used for matching against outside data (an identifier prefix, a chemical structure key for drugs, a medical vocabulary code for diseases, a gene symbol).

**What each edge carries**: the edge label, the relation, a true/false flag saying whether the edge has a direction, and the matching key described below.

**What is left behind in copy 2**: the sources of each edge, the full original properties, and descriptions. Three consequences are worth knowing:

- To show where an edge came from, the system joins back to copy 2. Sources are complete for "direct" sources on every edge label, but the "indirect" source list is empty for two very large groups, anatomy-to-gene edges (8.8 million) and drug-to-drug edges (1.3 million), and nearly empty (0.26%) for the largest group, disease-to-gene edges (9.7 million). Anyone tempted to weight evidence by indirect sources should read these figures in [a2_integrity.json](../../data/manifest/a2_integrity.json) first.
- The `description` field is empty on all 190,531 nodes in the source data, according to the Phase A STATUS record. The text shown to users is the `name` field.
- Keeping long free-text fields out of the import is also what lets the import run in under a minute.

**One uniqueness rule instead of ten.** A database constraint is a rule the database enforces on every write. Here the rule is "no two nodes share an identifier". Because a constraint attaches to one node label, and there are ten labels, every node is given a second, shared label called `Node`, and the rule is declared once on that. A constraint declared on a label or field that does not exist is accepted by Neo4j and enforces nothing, so the check script does not just look for the rule. It tries to insert a duplicate inside a transaction that is always cancelled, and passes only if the database refuses.

**No lookup structures on edge properties.** Neo4j 5 requires such a structure to name one edge type, and within one composite type the relation is always the same value, so it would be pointless. To ask for "all indication edges regardless of what they join", list the composite types, as in `[r:DRG_DIS__INDICATION|DRG_PHE__INDICATION]`. Neo4j keeps a built-in lookup by type that makes this fast.

**Symmetric edges are stored once, so never write an arrowhead by default.** Neo4j stores every edge with a direction. Of the 27 edge labels, 13 describe connections that have no real direction ("gene is associated with disease" is the same statement from either end). Each such edge is stored once, in whichever direction the source file happened to list it. A query that insists on a direction, written `-[r]->`, finds such an edge from one end and silently misses it from the other. The house rule is to write `-[r]-` with no arrowhead. The check script demonstrates this on a real edge: the reversed directed pattern must match nothing and the undirected pattern must match. Two of the 13 undirected labels (drug to disease, drug to biological process) consist entirely of answer-key edges, so 11 of them still have edges in the filtered graph.

**Filtering means rebuilding, not deleting.** To produce the filtered version, the project does not delete 79,949 edges from a running database. It filters the tables of copy 2, writes a fresh set of import files, and builds the database again from nothing. The reasons recorded:

- The filter runs where its safety was measured. An undirected edge might be listed drug-first in one file and disease-first in another, so matching on the two endpoint columns as written would miss some. Copy 2 gives every edge an **endpoint key**: the two node identifiers joined by an unusual separator character (Unicode U+241F), sorted first when the edge is undirected, so both orderings give the same key. The removal matches on this key together with the relation.
- The database becomes a pure result of fingerprinted inputs. The manifest fully describes it.
- Deleting does not shrink Neo4j's files, so file size could not be used to tell the versions apart.

**A marker node says which version is loaded.** Since nothing else inside the database says "this is the filtered one", the build writes a single special node labelled `_Meta` carrying the version name, the expected node, edge and type counts, and the checksum of the edge file that was imported. The check script refuses to pass unless the marker agrees with what it counts. The marker does not carry the shared `Node` label, so it never appears in a path.

**Size and speed.** According to the Phase A STATUS record, the filtered import produced 190,531 nodes, 21,733,867 edges and 87,689,669 stored property values, used at most 549 MiB of memory, and finished in about 44 seconds. The import logs are not in the repository, so the memory and time figures cannot be re-read here; the node, edge and type counts match the committed manifest.

### 6. Running the Neo4j container: what trips people up

The facts in this section come from the Phase A and Phase B STATUS records and from [neo4j_env.sh](../../scripts/neo4j_env.sh). No database can be started in the environment where this walkthrough was checked, so they are reported, not re-tested.

**What is running.** A container named `retracerx-neo4j`, made from the stock image `neo4j:5-community` (server version 5.26.28), login `neo4j` / `retracerx`. Three host folders are bind-mounted into it: `neo4j/data` (the database files), `neo4j/import` (the files to load) and `neo4j/plugins` (add-ons).

**Two add-ons matter.** A plugin is an add-on library loaded by the database. **APOC** supplies the path-expansion procedure the retriever calls. **GDS** (Graph Data Science) supplies the "which nodes are connected at all" algorithm used for the reachability measurement in M4. The working combination is APOC 5.26.28 as a file in the host `neo4j/plugins` folder. This is the result of two recorded failures: APOC 5.26.2 crashed against a library bundled with GDS, and the original container kept its plugins inside the container itself, so recreating the container lost them.

**The rules, each learned from a failure:**

- **Reclaim `neo4j/import` and `neo4j/plugins` before writing to them.** Each time the container starts, it changes the owner of these folders to its own internal user (numeric id 7474). The host user can then no longer write there. Fix with `sudo chown -R "$(id -u):$(id -g)" neo4j/import` (and the same for `neo4j/plugins`). The import-file script tests for this in its first second so that it does not fail after a long run.
- **Never change the owner of `neo4j/data`.** The database must own its own files or it will not start.
- **The password is set only once.** The `NEO4J_AUTH` setting takes effect only when the data folder is empty. Recreating the container on top of existing data does not reset the password.
- **Start it yourself after a reboot.** The container has no automatic restart: `docker start retracerx-neo4j`.
- **Stop it patiently.** Use `docker stop -t 120 retracerx-neo4j`. The default wait of 10 seconds can interrupt the database while it is writing its state to disk.
- **Connect with `bolt://localhost:7687`**, not an address starting `neo4j://`. Bolt is Neo4j's own network protocol.
- **Expect 190,532 nodes from the GDS tool, not 190,531.** The extra one is the `_Meta` marker.

**The session helper.** `source scripts/neo4j_env.sh` starts the container if needed, waits up to about two minutes for it to answer, sets the connection settings as environment variables, and prints the APOC version, the number of edge types (it expects 50) and the marker's contents. It prints a line starting `!!!` if APOC is missing or the type count is not 50. It only warns. It never stops your session, so read its output.

### How the code does it

Building the Neo4j copy is three steps: write the import files, load them, check the result.

**Step 1: write the import files** ([a3_emit_csvs.py](../../scripts/a3_emit_csvs.py)).

- It reads every expected count from the manifests and cross-checks them against each other before touching data. No count is typed into the script ([lines 60-162](../../scripts/a3_emit_csvs.py#L60-L162)).
- `build_type_table()` builds the 57 composite names and runs the five safety checks from section 3 ([lines 168-202](../../scripts/a3_emit_csvs.py#L168-L202)). The naming function itself, `composite_type()`, and its reverse, `parse_composite()`, are in [a3_common.py](../../scripts/a3_common.py#L175-L184).
- `emit_nodes()` writes one row per node and adds the shared `Node` label ([line 263](../../scripts/a3_emit_csvs.py#L263)).
- `load_removed()` reads the list of answer-key edges and refuses to continue if the endpoint key column is missing or if the drug-to-disease label is not removed in full ([lines 279-323](../../scripts/a3_emit_csvs.py#L279-L323)).
- `emit_edges()` removes those edges by matching on endpoint key plus relation, and first confirms that every removal key matches a real edge ([lines 345-365](../../scripts/a3_emit_csvs.py#L345-L365)). The endpoint key itself is built in [a2_canon_edges.py](../../scripts/a2_canon_edges.py#L131-L137).
- `write_meta_cypher()` writes the marker node's contents ([lines 430-448](../../scripts/a3_emit_csvs.py#L430-L448)).

**Step 2: load** ([a3_import.sh](../../scripts/a3_import.sh)). The script stops the database, runs Neo4j's offline bulk loader in a throwaway container against the same folders ([lines 75-84](../../scripts/a3_import.sh#L75-L84)), restarts the database, applies the uniqueness rule and the node lookup structures from [a3_constraints.cypher](../../scripts/a3_constraints.cypher), writes the marker, and runs the check. The word `full` in the loader command means "build from scratch"; it is unrelated to the full-versus-filtered version, which must always be passed explicitly with `--variant`.

**Step 3: check** ([a3_verify.py](../../scripts/a3_verify.py)). Eight checks run on the full version and ten on the filtered one:

| Check | What it proves | Lines |
|---|---|---|
| G-A3-1, 2, 3 | Node, edge and type counts equal the manifest | [78-89](../../scripts/a3_verify.py#L78-L89) |
| G-A3-4 | No type name needs backticks | [91-93](../../scripts/a3_verify.py#L91-L93) |
| G-A3-5a, 5b | The uniqueness rule exists and rejects a real duplicate | [95-114](../../scripts/a3_verify.py#L95-L114) |
| G-A3-6, 7 (filtered only) | All 7 answer-key types are empty and no drug-to-disease type exists | [116-132](../../scripts/a3_verify.py#L116-L132) |
| G-A3-8 | An undirected edge is found only by the pattern with no arrowhead | [134-150](../../scripts/a3_verify.py#L134-L150) |
| G-A3-9 | The marker agrees with the measured counts and the edge-file checksum | [152-164](../../scripts/a3_verify.py#L152-L164) |

The Phase A STATUS notes that on the filtered version Neo4j prints seven warnings saying a relationship type does not exist while G-A3-6 runs. Those warnings are the expected outcome, because the query asks for types that were removed.

**Copy 4, the training file** ([a8_emit_kge.py](../../scripts/a8_emit_kge.py)). It repeats the same removal on copy 2 and must reproduce 21,733,867 edges exactly (Gate A, [lines 53-58](../../scripts/a8_emit_kge.py#L53-L58)). It builds the hyphen-spelled name by joining label and relation ([line 62](../../scripts/a8_emit_kge.py#L62)) and must find exactly 50 distinct names (Gate B, [lines 66-71](../../scripts/a8_emit_kge.py#L66-L71)). It then drops 5,761 self-loops (edges from a node to itself, which would give a model free correct answers) and writes 21,728,106 lines with no header. Undirected edges are written once; [M6](#m06) explains how the model learns both directions. All four counts are recorded in [a8_decisions.json](../../data/manifest/a8_decisions.json).

**The columns of copy 2**, for reference (from the Phase A STATUS record and the script headers; the tables themselves are not in the repository):

- Nodes: `id` (never altered), `label`, three derived identifier fields, `name`, `description` (always empty), the promoted matching fields (`inchi_key`, `umls_cui`, `symbol`), two lists of cross-references, the complete original properties as text, and which source file the row came from.
- Edges: `from`, `to`, `label`, `relation`, `undirected`, `endpoint_key`, `sources_direct`, `sources_indirect` (both lists), the complete original properties, and the source file.

### Files to read, in order

1. [a3_decisions.json](../../data/manifest/a3_decisions.json): the design choices of this module, each with its written reason. The best single file to read.
2. [a3_common.py](../../scripts/a3_common.py#L169-L184): the composite naming function and its reverse.
3. [a3_emit_csvs.py](../../scripts/a3_emit_csvs.py#L168-L202): the safety checks on the names, then `load_removed()` and `emit_edges()`.
4. [a3_import.sh](../../scripts/a3_import.sh): the load sequence end to end.
5. [a3_verify.py](../../scripts/a3_verify.py): the ten checks, especially the duplicate-insert test and the undirected test.
6. [a3_manifest.json](../../data/manifest/a3_manifest.json): what each version of the store is expected to contain.
7. [a8_emit_kge.py](../../scripts/a8_emit_kge.py): how the training file is produced, and where the hyphen spelling comes from.
8. [neo4j_env.sh](../../scripts/neo4j_env.sh): the session helper. Compare its warnings with the hard checks in `a3_verify.py`.

### Discrepancies and traps

Two marks are used. ⚠ means the project's own STATUS documents already record the issue. 🔴 means this walkthrough found it and it is recorded nowhere else.

- 🔴 **A script types in the spelling that the project's rule says must never be typed in.** The header of [c0_config.py](../../scripts/c0_config.py#L18-L20) states that neither spelling may be hardcoded. [b4_rank.py line 118](../../scripts/b4_rank.py#L118-L123) sets the relation to the literal `"DRG-DIS__INDICATION"` and only replaces it if `d1_meta.json` exists and has the key. The literal is the correct spelling for the model, so results are unaffected today, but a missing or renamed `d1_meta.json` is hidden instead of reported. Two more literals exist: [e0_config.py line 49](../../scripts/e0_config.py#L49) (underscore spelling, used to probe Neo4j) and [c0_preflight.py line 134](../../scripts/c0_preflight.py#L134) (hyphen spelling, used as the expected value in a check). Both are correct for the system they address. This is M12 register item C5. Checked by searching all scripts for both spellings.
- 🔴 **One check uses the wrong spelling and can never fail.** [a8_verify.py line 19](../../scripts/a8_verify.py#L19) counts lines in the training file whose relation starts with `DRG_DIS__` (underscore). The training file uses the hyphen spelling, so the count is zero whether or not answer-key edges are present. The real protection is Gate A and Gate B in `a8_emit_kge.py` and a separate assertion in the next phase. This is M12 register item C4, covered in [M4](#m04); it is repeated here because it is the clearest example of section 4.
- 🔴 **The conversion between spellings is written in four separate places.** The comment in [a3_common.py](../../scripts/a3_common.py#L169-L170) says the naming lives in one place so that users of it cannot drift apart. That holds inside this stage. Later stages each carry their own one-line conversion: [c0_config.py line 94](../../scripts/c0_config.py#L94), [b5_serialize.py line 50](../../scripts/b5_serialize.py#L50), [a7_verify.py line 42](../../scripts/a7_verify.py#L42), and the inline join in [a8_emit_kge.py line 62](../../scripts/a8_emit_kge.py#L62). They agree today. A change to the naming scheme would have to be made in all of them. Listed in the [M12 register](#m12).
- 🔴 **The README says the session helper "asserts" the filtered version; it only prints warnings.** [README.md line 90](../../README.md#L90) says `neo4j_env.sh` asserts APOC and the filtered variant and that "a leakage edge type must return 0". The script counts edge types and compares with 50; it does not query any answer-key type, and on a mismatch it prints a `!!!` line and carries on ([lines 40-64](../../scripts/neo4j_env.sh#L40-L64)). Because the file is meant to be run with `source`, even its "database did not start" exit code does not stop the shell. The check that actually queries the seven answer-key types is G-A3-6 in `a3_verify.py`. Someone relying on the README could run retrieval against the unfiltered graph and see only a warning line. Listed in the [M12 register](#m12).
- 🔴 **The helper's advice for a missing APOC is not the recorded working setup.** If APOC is missing, [neo4j_env.sh lines 58-60](../../scripts/neo4j_env.sh#L58-L60) tells you to recreate the container with the setting `NEO4J_PLUGINS='["apoc"]'`, which asks the image to fetch APOC itself. The Phase B STATUS records the working arrangement as a specific APOC 5.26.28 file placed in the host `neo4j/plugins` folder, adopted after a different APOC version crashed. Follow the STATUS record, not the hint. Listed in the [M12 register](#m12).
- 🔴 **A record file does not hold what the STATUS says it holds.** The Phase A STATUS says the list of 13 undirected edge labels and their counts after filtering are recorded in `a8_decisions.json` for the model-training phase to refer to. [a8_decisions.json](../../data/manifest/a8_decisions.json) contains the three choices, four counts and one note; no label list. The list of 13 is in [a2_integrity.json](../../data/manifest/a2_integrity.json) under `undirected_labels`, and it describes the unfiltered graph. Listed in the [M12 register](#m12).
- ⚠ **Early container instructions are out of date.** The Phase B STATUS records that the container was recreated from the stock image with plugins in a host folder. Any instruction that assumes the original container, or plugins stored inside it, no longer applies. The advice to raise Neo4j's memory settings to 8 GB before importing was also withdrawn: the offline loader has its own memory budget.
- ⚠ **190,532 versus 190,531 nodes is not an error.** The extra node is the `_Meta` marker (Phase A erratum E30).
- ⚠ **[a3_import.sh line 70](../../scripts/a3_import.sh#L70) stops the database with the default 10-second wait**, not the 120 seconds the STATUS recommends. This is harmless at that point, because the next command overwrites the whole store, but do not copy the line for an ordinary shutdown.

### Where this is recorded

| Statement | ID | Document |
|---|---|---|
| The filtered version is produced by re-importing, not deleting | D12 | [Phase A STATUS](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| Edge type is the composite of label and relation; 57 types | D13 | [Phase A STATUS](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| Shared `Node` label with one uniqueness rule | D14 | [Phase A STATUS](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| Neo4j carries no sources, full properties or descriptions | D15 | [Phase A STATUS](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| Query with no arrowhead by default | D16 | [Phase A STATUS](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| No lookup structures on edge properties | D17, E20 | [Phase A STATUS](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| Endpoint key on every edge, sorted when undirected | D6 | [Phase A STATUS](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| 13 undirected edge labels, not 12 | E1 | [Phase A STATUS](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| `description` is empty on every node | E4 | [Phase A STATUS](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| The whole drug-to-disease label is answer key | E3 | [Phase A STATUS](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| 4,333 drugs lose their last edge after filtering | E27 | [Phase A STATUS](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| Training file uses the composite name, one direction, no self-loops | D-A8-1, D-A8-2, D-A8-3 | [Phase A STATUS](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| 21,733,867 is the edge count before self-loops are dropped; 21,728,106 is the file | section C-1 | [Phase A STATUS](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| 190,532 nodes in the GDS tool is the marker node | E30 | [Phase A STATUS](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| Container facts, folder ownership, password, stop timeout | section 2 | [Phase A STATUS](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| Hyphen spelling for the model, underscore for Neo4j; derive, never type in | D-D2, section C-D2 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| Same rule restated for the agent's configuration | D-C2 | [Phase C STATUS](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| Same rule met again in ranking | E-B10 | [Phase B STATUS](../status/RETRACERX_PHASE_B_STATUS_COMPLETED.md) |
| APOC version crash and its fix | E-B5 | [Phase B STATUS](../status/RETRACERX_PHASE_B_STATUS_COMPLETED.md) |
| Plugins were inside the container and were lost; now a host folder | E-B6, D-B23 | [Phase B STATUS](../status/RETRACERX_PHASE_B_STATUS_COMPLETED.md) |
| Early container instructions superseded | section C-5 | [Phase B STATUS](../status/RETRACERX_PHASE_B_STATUS_COMPLETED.md) |

<!-- register-addition:start -->

### Corrections and additions from the reconciled register (added 4 December 2026)

This section was added after the module was written. Nothing above it has been removed or reworded. Where a statement above needed a correction, a note beginning "Correction added" stands directly below the paragraph, list or table that holds it. The source is the reconciled register in [docs/reconciliation/](../reconciliation/REGISTER.md): a list of 397 checked points, made by comparing the records of the chats in which the project was built with the code, the stored files and this walkthrough. Each point has an identifier such as R-A7-01, which links to the full entry and its evidence.

#### Points this module did not have

Each line is the title of a register entry that is still open, which means the problem is still in the repository or could not be ruled out without running the project. Three marks say where the point was first written down: ⚠ in the project's own STATUS documents; 💬 in the chat records; 🔴 nowhere, it was found while the register was being built. "Stops or misleads a re-run" means that someone rebuilding the project from a fresh copy would be halted, or would get a different result without being told.

**Belongs with section 2, "One graph, four stored forms"**

- 💬 The ignore file has duplicate lines from repeated appends; they are harmless, and it also hides the run logs. ([R-A0-06](../reconciliation/register/A0.md#r-a0-06))

**Belongs with section 5, "What the Neo4j copy leaves out, and the habits that follow"**

- 💬 The index script still builds an index on a node field that is empty for four nodes in ten. ([R-A3-12](../reconciliation/register/A3.md#r-a3-12))
- 💬 The import time is given as 49 seconds in the status document and 52 seconds in the only visible output. ([R-A3-18](../reconciliation/register/A3.md#r-a3-18))
- ⚠ The filtered emit needs a hand command first and the node file left by the full import. ([R-A7-15](../reconciliation/register/A7.md#r-a7-15))

**Belongs with section 6, "Running the Neo4j container: what trips people up"**

- 💬 The status document's cause for the failed add-on install does not fit the evidence, which points to a version mismatch. *Stops or misleads a re-run.* ([R-B-07](../reconciliation/register/B.md#r-b-07))
- 💬 The import uses a database image name that can point to a newer version on another day. ([R-A3-05](../reconciliation/register/A3.md#r-a3-05))
- 💬 The final container set-up drops the add-on that the Phase A reachability script needs. ([R-B-08](../reconciliation/register/B.md#r-b-08))

**Belongs with no single section**

- 💬 Phase B status document says A0 bound a logs folder to the container; A0 bound only two folders. ([R-A0-03](../reconciliation/register/A0.md#r-a0-03))
- 💬 The import script's 'verification FAILED' message can never be printed. ([R-A3-09](../reconciliation/register/A3.md#r-a3-09))
- 💬 Two A3 scripts still call the 982 off-main-body drugs 'edgeless', which the same chat disproved. ([R-A3-13](../reconciliation/register/A3.md#r-a3-13))
- 💬 The A3 decisions file keeps three reasons the chat later overturned, and lists five marker fields where eight are written. ([R-A3-14](../reconciliation/register/A3.md#r-a3-14))
- 🔴 The stored export manifest no longer holds the node file's statistics, because the later partial re-run overwrote them. ([R-A3-15](../reconciliation/register/A3.md#r-a3-15))
- 💬 The runbook, the handover and the known-issues document written in the chats are not in the repository. ([R-A3-17](../reconciliation/register/A3.md#r-a3-17))
- 💬 The measurements behind four A3 corrections were made with one-off commands that no script repeats. ([R-A3-20](../reconciliation/register/A3.md#r-a3-20))
- 💬 The last version of the import script never ran in the A3 chat; its later run left no output. ([R-A3-21](../reconciliation/register/A3.md#r-a3-21))
- 💬 The record file of the training file holds no fingerprints of the 27 edge tables it was built from. ([R-A8-05](../reconciliation/register/A8.md#r-a8-05))
- 💬 Edges from a node to itself were dropped without looking at their kinds, and identifiers were never checked for tab characters. ([R-A8-22](../reconciliation/register/A8.md#r-a8-22))
- 💬 The A8 decisions and corrections use their own numbering, and the correction numbers repeat in the other status documents. ([R-A8x-04](../reconciliation/register/A8x.md#r-a8x-04))

<!-- register-addition:end -->

---
*Re-checked on 2026-11-14 against commit `57edc92`, the files under `data/` and `artifacts/`, and the four STATUS documents in `docs/status/`.*

---

<a id="m06"></a>

## M6 · The KGE baseline (D1/D2) — the non-LLM model the agent is measured against

<!-- register-addition:start -->

> **Added 4 December 2026.** This module has been compared with the reconciled register in [docs/reconciliation/](../reconciliation/REGISTER.md). 2 statements below carry a correction note directly underneath, and 6 further points are listed in the last section, "Corrections and additions from the reconciled register". The text written on 14 November 2026 is unchanged.

<!-- register-addition:end -->


### The short version

Before claiming that a language-model agent adds anything, the project needs to know how well a standard method without a language model does on the same exam. That method is a knowledge-graph embedding model: it learns a list of numbers for every node in the graph and uses them to score how plausible a missing connection is. One such model, of a type called RotatE, was trained for each of the three exams from [M4](#m04).

Four things in this module decide whether the comparison is fair:

- The baseline is given known treatment facts to learn from, but only those outside the exam. The graph the agent reads keeps none.
- For the two "cold" exams, everything known about each held-out drug or disease is withheld, not just the exam pairs.
- The model can only score drugs and diseases it met during training, which creates a small group of questions it cannot attempt.
- Training ran until the model stopped improving on a small check set, not for a fixed length.

How the baseline scored is the subject of [M10](#m10). In brief, it is weak on the questions that matter. The trained model files are not in this repository; only their record files are.

### Words used in this module

- **Triple**: one fact written as start node, connection name, end node. Example: (a drug, `DRG-GEN__TARGET`, a gene).
- **Indication**: an approved use of a drug for a disease. An indication triple is a "this drug treats this disease" fact.
- **Mechanism triples**: every triple in the filtered graph. They describe biology (drug acts on gene, gene is linked to disease) and contain no treatment facts.
- **Embedding**: a list of numbers a model learns to stand for one node or one kind of connection.
- **Knowledge-graph embedding model (KGE)**: a model that learns embeddings so that true triples score higher than made-up ones.
- **Held-out pair**: a drug–disease pair set aside as an exam question ([M4](#m04)).
- **Split**: one of the three exams: `random`, `drug_cold`, `disease_cold`.
- **Cold**: the model has seen no treatment facts at all about the held-out drug (drug-cold) or disease (disease-cold).
- **Vocabulary**: the set of nodes and connection names that appear in a model's training data.
- **Factory**: the name the PyKEEN library (the toolkit used for training) gives to a packaged set of triples plus the numbering of every node and connection name.
- **Epoch**: one full pass over all the training triples.
- **Loss**: the number the training process tries to make smaller; it measures how badly the model currently separates true triples from made-up ones.
- **Validation set**: a small sample of data kept aside during training and used only to check progress.
- **Early stopping**: ending training when the check on the validation set stops improving.
- **MRR and Hits@10**: two ways to score a ranked list. Both are defined in section 6.

### 1. What is a knowledge-graph embedding model, and why does the project need one?

**The idea.** Give every node a position in a mathematical space, and give every kind of connection a rule for moving between positions. Adjust all of these until, for every true triple, applying the connection's rule to the start node's position lands near the end node's position. Once trained, the model can be asked about a triple it never saw: apply the rule, see how close you land, and report that closeness as a score. A high score means "this would fit the pattern of the graph".

**RotatE** is one such model. Each node's position is a list of 256 complex numbers, and each connection's rule is a rotation of that list. A triple scores well when rotating the start node's position lands near the end node's position.

**How it learns.** For each true triple the model is also shown a corrupted copy, with one end replaced by a randomly chosen node. It is adjusted so that the true triple scores higher than the corrupted one. Here, one corrupted copy is made per true triple.

**Why the project needs it.** Two reasons:

- **As the comparison.** A result such as "the agent recovers few new treatments" means little without knowing what a standard, well-understood method recovers on the same questions. This model is that reference point.
- **As an ingredient.** The retrieval stage ([M7](#m07)) uses this model's score as one of three inputs when it orders candidate drugs. This is why the baseline is trained before retrieval is built, even though it is labelled "Phase D" and retrieval is "Phase B". The same saved model file serves both purposes; a second copy is never trained.

### 2. What the baseline is allowed to see

The filtered graph contains no drug–disease edges at all ([M4](#m04)). An embedding model trained on that graph alone would never see an example of "treats", so it would have no rule for that connection and could not score a single exam question.

The project resolves this with a deliberate difference between the two systems:

| | Baseline model | Agent's retrieval graph |
|---|---|---|
| Mechanism triples (21,728,106) | yes | yes |
| Treatment facts outside the exam | **yes, added back** | no |
| Treatment facts in the exam | no | no |

**Why the baseline gets treatment facts back.** It learns from examples. Without examples of the "treats" connection there is nothing to learn.

**Why the retrieval graph does not.** The agent does not learn from the graph; it reads it at question time. Any drug–disease edge left in the graph would be a one-step path from a disease straight to a drug, which is reading an answer rather than reasoning through biology.

**Why this is still a fair comparison.** Neither system ever sees an exam pair. That is the one condition both must meet, and both do.

**Where the treatment facts come from.** They are rebuilt from the list of edges that M4 removed, [removed_edge_ids.csv](../../data/holdout/removed_edge_ids.csv):

1. Take the 57,601 rows that are drug-to-disease indications.
2. Rewrite disease identifiers that are duplicates of another disease node to the one chosen identifier. The graph has 21 medical concepts that each appear as two disease nodes ([M3](#m03)), and the exam uses only the chosen one. This step rewrites 22 identifiers and merges 41 rows that become identical, leaving **57,560** treatment facts.
3. Remove the exam's share (next section).
4. Add what remains to the mechanism triples.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "The graph has 21 medical concepts that each appear as two disease nodes". This is true only in part. Of the 21 medical concepts in the disease merge table, 20 appear as two disease nodes and one appears as three. That is why the rewrite covers 22 identifiers although there are 21 concepts: each two-node concept has one identifier that is not the chosen one, and the three-node concept has two. Register row: [R-D-15](../reconciliation/register/D.md#r-d-15).

<!-- register-addition:end -->

Step 2 must come before step 3. If the exam's share were removed first, an exam pair written with the other identifier of the same disease would not match, would stay in the training data, and the model would be trained on an exam answer under a different name. The numbers in steps 1 and 2 were recomputed for this walkthrough from the committed files and match.

### 3. What "cold" requires: withholding everything about the held-out drug or disease

How much is removed in step 3 depends on the exam, and the rule is different for the cold exams.

| | random | drug_cold | disease_cold |
|---|---|---|---|
| Exam pairs | 732 | 916 | 784 |
| What is withheld from training | those exact pairs | every treatment fact about any of the 318 held-out drugs | every treatment fact about any of the 134 held-out diseases |
| Treatment facts removed | 693 | 5,493 | 5,707 |
| Treatment facts kept for training | 56,867 | 52,067 | 51,853 |
| Total training triples | 21,784,973 | 21,780,173 | 21,779,959 |

The kept and total figures are from each exam's `d1_meta.json`; the removed figures are 57,560 minus the kept figure.

**Why the cold rule is wider.** The disease-cold exam asks: "here is a disease with no known treatments; what might treat it?" Suppose only the 784 exam pairs were withheld. The 134 exam diseases have many other known treatments that are not exam questions. Those would stay in training, and the model would learn where each exam disease sits relative to drugs. It would then be answering a much easier question than the one posed. The exam would look cold and not be.

The numbers show the size of the difference. For disease-cold, 5,707 treatment facts are removed. Only 751 of them are exam pairs. The other 4,956 are other known treatments of the same 134 diseases. For drug-cold, 5,493 are removed, of which 889 are exam pairs.

**Why "removed" is smaller than "exam pairs" for the random exam.** 693 were removed although there are 732 exam pairs. The other 39 exam pairs were never in the graph's own list of treatments, so there was nothing to remove. These are pairs of the kind M4 calls graph-independent.

Because each exam withholds a different set, each exam needs its own trained model. Using the random exam's model on the disease-cold exam would hand it thousands of withheld facts.

### 4. Why the model cannot score what it never saw

An embedding model has a position only for nodes that appeared in at least one training triple. A drug or disease that appeared in none has no position, and no score can be computed for it. Models with this limit are called **transductive**: they can reason about new connections between known nodes, but not about new nodes.

When the exam questions are packaged, any pair whose drug or disease is missing from the training vocabulary is set aside. The count per exam, from `d1_meta.json`:

| | random | drug_cold | disease_cold |
|---|---|---|---|
| Exam pairs | 732 | 916 | 784 |
| Pairs the model can be asked | 727 | 903 | 783 |
| Pairs set aside (missing from vocabulary) | 5 | 13 | 1 |

**This is not the same group as the "unreachable" drugs from M4, and the two must not be swapped.**

| Group | What defines it | random | drug_cold | disease_cold |
|---|---|---|---|---|
| Missing from vocabulary | Drug or disease appears in no training triple | 5 pairs | 13 pairs | 1 pair |
| Unreachable (M4) | Drug has no route of any length to any disease in the filtered graph | 22 pairs, 20 drugs | 32 pairs, 16 drugs | 28 pairs, 23 drugs |

The unreachable figures are from the evaluation outputs in `artifacts/d3_eval/`. Note the units: 20, 16 and 23 are counts of drugs; one unreachable drug can appear in several exam pairs, which is why the pair counts are larger.

Why the first group is so much smaller: a drug left with no edges in the filtered graph is unreachable, but if some of its treatment facts are in the training share, it still appears in training triples and so has a position. It is "known" to the model while being a drug the graph offers no evidence about. Checked for this walkthrough: every pair in the first group has a drug that is also in the second group, so the first group sits entirely inside the second.

**Which one caps the score.** The larger one. The evaluation ([M10](#m10)) treats every exam pair with an unreachable drug as a question nobody could answer from the graph, counts it as a ceiling, and does not score it. It finds those pairs by looking the drug up in the list of unreachable drugs that M4 saved, `a8_unreachable_drugs.parquet`. Using the smaller group instead would make the achievable score look higher than it is.

### 5. One stored direction, two questions: mirrored triples

The training file stores each edge once, in one direction ([M5](#m05)). Two things need the other direction as well:

- Some kinds of edge have no real direction ("gene is associated with disease" reads the same from either end), so the model should treat them the same both ways.
- The exam asks "which drug for this disease?", which runs from the end of an indication triple back to its start.

The PyKEEN library handles both with an option called inverse triples. For every connection name it creates a mirrored twin, and for every training triple (start, connection, end) it also trains on (end, mirrored connection, start). Nothing is duplicated on disk; the mirroring happens in memory when the training data is packaged.

The consequence you will see in the logs: the training data has 51 connection names (50 from the filtered graph plus the indication name), and the model works with 102.

### 6. How training ran and how it was stopped

**Settings.** The same for all three models: RotatE, 256 numbers per node, the Adam optimiser with a step size of 0.001, one corrupted triple per true triple, 8,192 triples per update step, and a fixed random starting number (seed) of 42. This seed is separate from the seed 20260727 that fixed the exams.

**The check set.** 5,000 triples are picked at random from the training data and kept out of training. They are never taken from the exam questions, so the exam plays no part in deciding when to stop.

**The stopping rule.** Every 10 epochs the model is tested on the check set. If the result has not improved by at least 0.2% for three tests in a row, training ends and the model is restored to the state at its best test (the restoring is as described in the Phase D STATUS record; the model files are not here to inspect). An upper limit of 300 epochs was set and never reached.

**What happened**, from `results.json` for the two cold models and from the Phase D STATUS record for the random model:

| | random | drug_cold | disease_cold |
|---|---|---|---|
| Best test at epoch | 60 | 80 | 100 |
| Training ended at epoch | 90 | 110 | 130 |
| Check-set score at best (MRR) | about 0.198 | 0.197 | 0.190 |
| Final loss | 0.0443 | 0.0439 | 0.0436 |
| Training time | not recorded | 234 minutes | 276 minutes |

**The scores printed at the end of training are a health check only.** The training tool reports two standard scores:

- **MRR (mean reciprocal rank)**: for each test question, find the position of the correct answer in the model's ranked list, take one divided by that position, and average. An answer ranked first contributes 1, tenth contributes 0.1.
- **Hits@10**: the share of test questions whose correct answer is in the top 10.

As computed by the training tool, the correct answer competes against all of roughly 190,000 nodes in the graph, including genes and anatomy terms that could never be a drug. The project's real evaluation ranks only candidate drugs and separates questions by type. So these figures show that training worked. They are not results.

| Recorded in `d2_meta.json` | random | drug_cold | disease_cold |
|---|---|---|---|
| MRR against all nodes | 0.0673 | 0.0300 | 0.0282 |
| Hits@10 against all nodes | 0.1389 | 0.0537 | 0.0549 |

### How the code does it

**Building the training data** ([d1_assemble_kge_data.py](../../scripts/d1_assemble_kge_data.py)).

- `derive_indication_relation()` works out how the indication connection must be spelled by copying the spelling pattern from a surviving drug connection in the training file, giving `DRG-DIS__INDICATION` with a hyphen ([lines 50-67](../../scripts/d1_assemble_kge_data.py#L50-L67)). [M5](#m05) explains why the spelling matters. The function also asserts that this name is absent from the mechanism triples, which confirms that the treatment edges really were removed.
- `build_disease_remap()` and `apply_remap()` do the duplicate-disease rewrite ([lines 71-91](../../scripts/d1_assemble_kge_data.py#L71-L91)); `main()` applies it to the treatment facts before any exam is processed ([lines 176-186](../../scripts/d1_assemble_kge_data.py#L176-L186)).
- The three withholding rules from section 3 are at [lines 106-119](../../scripts/d1_assemble_kge_data.py#L106-L119).
- The training data is packaged with mirrored triples switched on at [line 135](../../scripts/d1_assemble_kge_data.py#L135). The exam questions are packaged with the same node numbering, keeping only pairs whose drug and disease are both in the vocabulary ([lines 138-151](../../scripts/d1_assemble_kge_data.py#L138-L151)).
- The record file [d1_meta.json](../../artifacts/kge_data/disease_cold/d1_meta.json) is written per exam. It lists the spelling of the indication name, the counts, and the pairs that were set aside.

**The checks on that data.** The Phase D STATUS calls these "GD1" and lists four as passing. In the code they are of two kinds:

| Check | How it is enforced |
|---|---|
| No exam pair is in the training data | Hard stop in code ([lines 123-125](../../scripts/d1_assemble_kge_data.py#L123-L125)) |
| The indication name is in the training vocabulary | Hard stop in code ([line 153](../../scripts/d1_assemble_kge_data.py#L153)) |
| Training total equals 21,728,106 plus the treatment facts kept | Not checked by code. It holds in all three `d1_meta.json` files (verified by arithmetic for this walkthrough) |
| The duplicate-disease rewrite was applied first | Not checked by code. The script prints the number rewritten (22) |

**Training** ([d2_train_kge.py](../../scripts/d2_train_kge.py)).

- `load_factories()` loads the packaged data that the previous step saved and refuses to continue if mirrored triples are off ([lines 43-50](../../scripts/d2_train_kge.py#L43-L50)). It never rebuilds the data, because rebuilding could number the nodes differently from the packaged exam questions.
- The check set is carved at [lines 68-82](../../scripts/d2_train_kge.py#L68-L82). It is done by hand because the library's own splitting function switches mirrored triples off without saying so (failure D2-1 in the Phase D STATUS).
- The training call with the stopping rule is at [lines 87-99](../../scripts/d2_train_kge.py#L87-L99). A snapshot is saved every 10 epochs so an interrupted run can resume.
- The record file [d2_meta.json](../../artifacts/kge_rotate_disease_cold/d2_meta.json) is written at [lines 112-117](../../scripts/d2_train_kge.py#L112-L117).

**A wiring test** ([d2_verify_ranking.py](../../scripts/d2_verify_ranking.py)). For one exam disease it asks the model to rank drugs, keeps only the 1,565 candidate drugs, and prints where the correct drug landed. It proves that the saved model, the indication name, the "which drug for this disease" direction and the candidate list all connect. It is not an evaluation.

**A leftover diagnostic** ([check_a8_reachability.py](../../scripts/check_a8_reachability.py)). It was written to find out why the first version of the data-building script printed an unreachable count of zero. The cause was a wrong key name when reading [a8_reachability.json](../../data/holdout/a8_reachability.json): the correct key is `holdout_unreachable_by_split`, and its values are counts, not lists.

### Files to read, in order

1. [d1_assemble_kge_data.py](../../scripts/d1_assemble_kge_data.py): 205 lines, and the header lists the four safeguards.
2. The three `d1_meta.json` files under [artifacts/kge_data/](../../artifacts/kge_data/): compare the counts across exams.
3. [d2_train_kge.py](../../scripts/d2_train_kge.py): its header defines the training terms; then read `train_split()`.
4. [d2_meta.json](../../artifacts/kge_rotate_disease_cold/d2_meta.json) and [results.json](../../artifacts/kge_rotate_disease_cold/results.json) for one cold model. The `stopper` block in `results.json` shows every check-set test.
5. [d2_verify_ranking.py](../../scripts/d2_verify_ranking.py): the shortest example of asking the model a question.

### Discrepancies and traps

Two marks are used. ⚠ means the project's own STATUS documents already record the issue. 🔴 means this walkthrough found it and it is recorded nowhere else.

- 🔴 **Retraining with the script's default settings does not repeat what was recorded.** [d2_train_kge.py lines 129-130](../../scripts/d2_train_kge.py#L129-L130) default to a limit of 50 epochs and 4,096 triples per step, and the usage examples in the script header pass neither option. The record files show a limit of 300 epochs and 8,192 per step for both cold models, and 8,192 per step for the random model (its file has no epoch entry). With a limit of 50, training would end before the epochs at which the recorded runs found their best state (60, 80 and 100). The run would finish without any error. This is M12 register item A5; it matters more than it first appears because of the next item.
- 🔴 **The trained models and the packaged training data are not in the repository, so everyone must retrain.** [.gitignore](../../.gitignore) excludes `*.pkl` (the model files) and `*.tsv.gz` (the triples inside each packaged data folder). What is committed under `artifacts/kge_data/` and `artifacts/kge_rotate_*/` is the record files plus a small stub file per folder. This is intended: the README says trained artifacts are regenerated, and the project's author confirms (2026-11-14) that the trained models were too bulky to store on the remote Git host. But nothing warns that regenerating with default settings gives different models. A related effect: if the model file is missing, the ranking code prints a warning and continues without the model's score ([b4_rank.py lines 109-113](../../scripts/b4_rank.py#L109-L113)), so retrieval on a fresh clone silently ranks with two inputs instead of three. Listed in the [M12 register](#m12).
- 🔴 **The STATUS record mislabels which data the end-of-training scores were computed on.** The Phase D STATUS says the scores for the two cold models are readings on the 5,000-triple check set and so cannot be compared with the random model's, which were computed on its exam questions. The files say all three were computed on exam questions. In `results.json` the check-set readings are about 0.19, while the recorded scores are 0.028 and 0.030. And each recorded Hits@10 is an exact fraction of twice the number of askable exam pairs: 86 out of 1,566 for disease-cold (783 pairs), 97 out of 1,806 for drug-cold (903 pairs), 202 out of 1,454 for random (727 pairs). None of this changes any reported result, since these are health-check figures only. Listed in the [M12 register](#m12).
- 🔴 **The best epochs the STATUS calls unrecorded are in the repository.** The Phase D STATUS marks the best epoch of the two cold models as not captured and recoverable only from training snapshots. [results.json](../../artifacts/kge_rotate_disease_cold/results.json) records them: epoch 100 (disease-cold) and epoch 80 ([drug-cold](../../artifacts/kge_rotate_drug_cold/results.json)). The same STATUS line says the disease-cold node count was not written down; the stub file in its data folder gives 190,284, which matches the Phase B STATUS.
- 🔴 **Two of the four "GD1" checks are not enforced by code.** See the table above. A future change that silently lost rows when combining the data would not be stopped. Listed in the [M12 register](#m12).
- 🔴 **Comments in two scripts still carry numbers and names the project has corrected.** The header of [d1_assemble_kge_data.py](../../scripts/d1_assemble_kge_data.py#L18-L23) quotes the unreachable counts as "23/16/20" (the measured order for random, drug-cold, disease-cold is 20, 16, 23), [line 42](../../scripts/d1_assemble_kge_data.py#L42) names the wrong key `unreachable_positives`, and the header lists an output file `train.tsv` that the script deletes. [check_a8_reachability.py line 23](../../scripts/check_a8_reachability.py#L23) has the reversed order typed in as its expected values. The working code reads the correct key. The reversed order itself is recorded (erratum ED3); its survival in these comments is not.
- ⚠ **The random model was rebuilt from a training snapshot.** A coding error stopped the script after training finished but before the model was saved. The model was reconstructed from the snapshot of its best epoch. Its [d2_meta.json](../../artifacts/kge_rotate_random/d2_meta.json) says so in a `recovered_from` entry and has fewer fields than the other two; it has no `results.json`.
- ⚠ **One section of the Phase D STATUS says the drug-cold data "was not built".** That section was written when only two exams had been processed. The drug-cold folders and record files exist, and later sections of the same document report its results. The data-building and training scripts still default to the other two exams, so drug-cold must be requested with `--splits drug_cold`.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "[check_a8_reachability.py line 23](../../scripts/check_a8_reachability.py#L23) has the reversed order typed in as its expected values". This is not right. The reversed order is typed in at line 21 of `check_a8_reachability.py`, the leftover diagnostic script, not at line 23. Line 21 sets the expected counts of unreachable drugs to 23 for `random`, 16 for `drug_cold` and 20 for `disease_cold`; the measured counts are 20, 16 and 23. Line 23 of that file is blank.

<!-- register-addition:end -->

### Where this is recorded

| Statement | ID | Document |
|---|---|---|
| The baseline gets treatment facts outside the exam; the agent's graph gets none | D-D1 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| The indication name is derived from the file, hyphen spelling | D-D2, ED1 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| Duplicate-disease rewrite before the exam's share is removed (22 rewritten, 41 merged) | D-D3 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| Exact-pair withholding for random; whole-drug or whole-disease withholding for cold exams | D-D4, ED4 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| Mirrored triples switched on when training data is packaged | D-D5 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| Edges stored in one direction in the training file | D-A8-2 | [Phase A STATUS](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| "Missing from vocabulary" and "unreachable" are different groups | D-D6, section C-D3 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| Unreachable pairs are found from the saved list of unreachable drugs; drugs and pairs are different units | D-D13, ED8, section C-D6 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| Correct key and order for the unreachable counts | D-D7, ED2, ED3 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| One model per exam; training settings | D-D8 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| Check set carved from training data; stopping rule; best state restored | D-D9 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| The same model file is reused as the scoring tool in retrieval | D-D10 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| End-of-training scores are a health check, not a result | D-D11 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| The four data checks | section 4, "GD1 gate checks" | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| Library split function drops mirrored triples; random model recovered from snapshot | failures D2-1, D2-3 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| Model's node counts per exam | section 4, B4 ranking | [Phase B STATUS](../status/RETRACERX_PHASE_B_STATUS_COMPLETED.md) |

<!-- register-addition:start -->

### Corrections and additions from the reconciled register (added 4 December 2026)

This section was added after the module was written. Nothing above it has been removed or reworded. Where a statement above needed a correction, a note beginning "Correction added" stands directly below the paragraph, list or table that holds it. The source is the reconciled register in [docs/reconciliation/](../reconciliation/REGISTER.md): a list of 397 checked points, made by comparing the records of the chats in which the project was built with the code, the stored files and this walkthrough. Each point has an identifier such as R-A7-01, which links to the full entry and its evidence.

#### Statements in this module that are corrected

| Where | The module says | What is right | Register row |
|---|---|---|---|
| Section 2 | "The graph has 21 medical concepts that each appear as two disease nodes" | Of the 21 medical concepts in the disease merge table, 20 appear as two disease nodes and one appears as three. That is why the rewrite covers 22 identifiers although there are 21 concepts: each two-node concept has one identifier that is not the chosen one, and the three-node concept has two. | [R-D-15](../reconciliation/register/D.md#r-d-15) |
| "Discrepancies and traps" | "[check_a8_reachability.py line 23](../../scripts/check_a8_reachability.py#L23) has the reversed order typed in as its expected values" | The reversed order is typed in at line 21 of `check_a8_reachability.py`, the leftover diagnostic script, not at line 23. Line 21 sets the expected counts of unreachable drugs to 23 for `random`, 16 for `drug_cold` and 20 for `disease_cold`; the measured counts are 20, 16 and 23. Line 23 of that file is blank. | none |

#### Points this module did not have

Each line is the title of a register entry that is still open, which means the problem is still in the repository or could not be ruled out without running the project. Three marks say where the point was first written down: ⚠ in the project's own STATUS documents; 💬 in the chat records; 🔴 nowhere, it was found while the register was being built. "Stops or misleads a re-run" means that someone rebuilding the project from a fresh copy would be halted, or would get a different result without being told.

**Belongs with section 6, "How training ran and how it was stopped"**

- 💬 Early stopping watches a validation sample that is almost all mechanism edges, not drug-for-disease pairs. *Fixing it would change a reported figure.* ([R-D-10](../reconciliation/register/D.md#r-d-10))
- 💬 The stored training record gives the pass limit and the last pass's loss, not the saved model's. ([R-D-07](../reconciliation/register/D.md#r-d-07))

**Belongs with no single section**

- 💬 A training run resumes from any snapshot left on disk under the same name. *Stops or misleads a re-run.* ([R-D-03](../reconciliation/register/D.md#r-d-03))
- 💬 Status document's re-run section stops after the first step and covers two of the three splits. *Stops or misleads a re-run.* ([R-D-35](../reconciliation/register/D.md#r-d-35))
- 💬 The model check script prints 'PLUMBING OK' whatever it finds. ([R-D-19](../reconciliation/register/D.md#r-d-19))
- 💬 An erratum queued against the Phase A document has nothing to correct there. ([R-D-33](../reconciliation/register/D.md#r-d-33))

<!-- register-addition:end -->

---
*Re-checked on 2026-11-14 against commit `57edc92`, the files under `data/` and `artifacts/`, and the four STATUS documents in `docs/status/`.*

---

<a id="m07"></a>

## M7 · Retrieval and the contract (B1–B7) — from a typed disease name to evidence that can be cited

<!-- register-addition:start -->

> **Added 4 December 2026.** This module has been compared with the reconciled register in [docs/reconciliation/](../reconciliation/REGISTER.md). 6 statements below carry a correction note directly underneath, and 19 further points are listed in the last section, "Corrections and additions from the reconciled register". The text written on 14 November 2026 is unchanged.

<!-- register-addition:end -->


### The short version

Phase B answers one question: given a disease name that a person typed, which drugs does the graph connect to that disease, and what exactly is the connecting evidence? It does this in four steps: find the disease in the graph, walk two steps outward to reach drugs, rank the drugs, and write everything down in a fixed format with an ID on every piece of evidence. That fixed format is called the retrieval contract, and it is the only thing the language model in the next module is allowed to cite.

Phase B also measured itself before any language model was added. The result is the central limitation of the whole project. Across the three exams, the two-step search finds the correct drug for 20–25% of the pairs it could possibly find, and it places that drug in its top 20 for only 3–5% of them. For the small group of pairs that test genuinely new predictions, it finds none under the definition Phase B used.

### Words used in this module

- **Node / edge**: a node is one thing in the graph (a disease, a gene, a drug). An edge is one recorded relationship between two nodes.
- **Hop**: one step along one edge. A two-hop path touches three nodes.
- **Entity linking**: deciding which graph node a piece of typed text refers to.
- **Surface**: one string a disease can be called by (its name or a synonym).
- **Embedding**: a list of numbers that represents a piece of text, built so that texts with similar meaning get similar numbers.
- **Path pattern (metapath)**: a rule saying which kinds of edges a path may use and how long it may be.
- **Hub**: a node with an unusually large number of edges.
- **Whitelist**: the fixed list of 1,565 marketed drugs the system is allowed to propose (built in [M4](#m04)).
- **Composite type**: the project's edge-type naming, two node kinds plus a relation, such as `DRG_GEN__INHIBITOR` (a drug–gene edge saying the drug inhibits the gene's product).
- **KGE score**: a plausibility number from the statistical model trained in [M6](#m06). Higher means the model finds the drug–disease pair more plausible.
- **Contract**: a written agreement between two program stages about the exact shape of the data one hands to the other.
- **Hash**: a short fingerprint computed from some text. The same text always gives the same fingerprint; any change gives a different one.
- **Pool**: every candidate drug the search returns for one disease, before cutting to a top few.
- **Recall**: of the correct answers that exist, the share the system found.
- **Split**: one of the three exams from M4 (`random`, `disease_cold`, `drug_cold`).

### 1. Linking: turning typed text into one disease node

**What was done.** A person types "type 2 diabetes". The graph knows that disease as the node `MONDO_0005148`. The linker's job is to get from the first to the second, and to say how sure it is.

**The dictionary.** A lookup table of every string a disease can be called by is built once by [b1_build_link_dict.py](../../scripts/b1_build_link_dict.py). The counts below are from [b1_link_dict_stats.json](../../data/retrieval/b1_link_dict_stats.json).

| Step | Count |
|---|---|
| Nodes filed under "disease" in the graph | 36,345 |
| Removed because they are measurable traits, not diseases (ids starting `OBA`) | 10,997 |
| Disease nodes kept | 25,348 |
| Of those, nodes that contribute at least one string | 25,344 |
| Strings in the dictionary | 83,347 |

The 83,347 strings come from four places: the node's name (25,344 strings), exact synonyms (57,485), clinical concept names (481) and SNOMED full names (37; SNOMED is a clinical terminology). Three other kinds of synonym were deliberately left out: "broad", "narrow" and "related" synonyms, 24,934 strings in total. A broad synonym names something more general than the node, so matching on it would link "diabetes" to one specific subtype. Even after this, 2,494 strings still point to more than one node, mostly because the graph merges two disease catalogues (EFO and MONDO) that both contain the same disease.

**The three steps.** [b2_link.py](../../scripts/b2_link.py#L117-L175) tries the cheapest method first and only moves to the next if the previous one found nothing. Before any step, the text is tidied: lower-cased, extra spaces collapsed, unusual Unicode characters standardised.

| Step | What it does | Score it gives | When it runs |
|---|---|---|---|
| 1. Exact match | Looks the tidied text up in the dictionary | 1.00 if it matched a node's name, 0.98 for an exact synonym, 0.95 for a concept or SNOMED name | Always |
| 2. Near-match on spelling | Compares the text with every dictionary string, ignoring word order, and keeps strings at least 90% similar | Similarity × the step-1 score for that string, never above 0.95 | Only if step 1 found nothing |
| 3. Match on meaning | Converts the text to an embedding and finds the 5 nearest dictionary strings | The similarity between the two embeddings, from 0 to 1 | Only if step 2 found nothing |

Step 2 uses a library called rapidfuzz. Step 3 uses two tools. SapBERT is a language model trained on biomedical vocabularies so that different names for the same concept ("heart attack", "myocardial infarction") get nearby embeddings; here each embedding is 768 numbers. FAISS is a library that, given one embedding, quickly finds the closest ones in a stored collection. The collection is the 83,347 dictionary strings, embedded once in advance by [b2_build_index.py](../../scripts/b2_build_index.py).

**Why the scores differ by step.** The scores are designed so that a better kind of evidence always wins: a name match beats a synonym match, and no spelling near-match can outrank an exact match.

**What happens when the linker is unsure.** This is the most important behaviour in the linker ([b2_link.py:156-171](../../scripts/b2_link.py#L156-L171)):

- If step 3 was needed and its best similarity is below 0.85, the linker returns **no link at all**. Instead it returns up to five "alternatives": the closest candidates, each with its score. A wrong link would silently poison everything downstream, so the linker prefers to hand back a question.
- If the link is confident, any runner-up within 0.03 of the best score is still listed as an alternative. This is how the EFO/MONDO duplicates surface: both nodes come back, one as the link and one as an alternative, rather than being merged.

Note one consequence of the strict ordering: a spelling near-match of 90% or more is always treated as confident. The 0.85 threshold only applies to step 3.

Examples recorded in the Phase B STATUS (not re-run here; the stored index is not in the repo):

| Typed text | Result |
|---|---|
| "type 2 diabetes" | `MONDO_0005148`, score 0.98, via an exact synonym |
| "chronic kidney disease" | `MONDO_0005300`, score 1.0, with `EFO_0003884` as an alternative also at 1.0 |
| "sugar diabetes" | No link; best meaning-match 0.8403 (below 0.85); four alternatives returned |

**Why it matters later.** Every disease keeps two identifiers. `graph_id` is the exact id stored in the graph (for example `MONDO_0005148`) and is the only one used to search. `curie` is the same id in a display style with a colon (`MONDO:0005148`) and is for showing to people only. Using the display form to search would match nothing.

### 2. Retrieval: one path pattern, two steps long

**What was done.** Starting at the disease node, the retriever walks outward along allowed edges and collects every path that ends on a drug from the whitelist. Each path is a piece of evidence: "this disease is linked to this gene, and this drug acts on that gene."

**How.** [b3_retrieve.py](../../scripts/b3_retrieve.py#L96-L119) sends one query to Neo4j (the graph database, [M5](#m05)) using a ready-made path-walking procedure from an add-on library called APOC. The rules it passes are:

| Rule | Setting | Why |
|---|---|---|
| Allowed edge types | The 27 composite types listed in [b3_metapath.json](../../data/retrieval/b3_metapath.json) | Only edges that describe biological mechanism |
| Direction | Ignored | Many edge kinds are stored in one direction only (M5), so following arrows would miss half of them |
| Where a path must end | On a drug node | Drugs are the answers |
| Path length | Exactly 2 hops | See section 3 |
| Search order | Nearest first, no node repeated within a path | Standard |
| Excluded nodes | 560 hubs | See below |
| Maximum paths | 500 per disease | Keeps queries bounded (but see the traps section) |
| Time limit | 90 seconds per disease | A stuck query must not hang a run |
| Final filter | The drug must be in the 1,565-drug whitelist | Only allowed candidates are returned |

**What the pattern amounts to at two hops.** The 27 allowed types are 23 kinds of drug–gene edge (target, inhibitor, agonist, and so on), one disease–gene edge (`DIS_GEN__ASSOCIATED_WITH`), and three "bridge" types (pathway–gene, phenotype–gene, disease–phenotype). With exactly two hops and a drug at the end, only one shape can complete: **disease, then a gene associated with it, then a drug that acts on that gene.** The three bridge types can never finish a two-hop path to a drug, so today they do nothing. They would only matter in a three-hop search.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "They would only matter in a three-hop search.". This is true only in part. Only two of the three bridge types would matter at three hops: disease–phenotype and phenotype–gene, which together give the shape disease, phenotype, gene, drug. The pathway–gene type could not lie on a three-hop path either. Among the 27 allowed types a drug connects only to genes, and no type connects a disease to a pathway or a gene to a gene, so a path through a pathway needs at least four hops (disease, gene, pathway, gene, drug). Register row: [R-B-13](../reconciliation/register/B.md#r-b-13).

<!-- register-addition:end -->

There is no direct disease–drug edge to follow. All of those were removed in M4 because they are the answer key.

**Hubs.** A hub is a node connected to an enormous number of others. A gene associated with thousands of diseases and targeted by hundreds of drugs connects almost any disease to almost any drug, so a path through it is weak evidence, and it also makes the search slow. [b3_compute_hubs.py](../../scripts/b3_compute_hubs.py#L26-L27) lists every node with 3,000 or more edges, except drugs and diseases. Drugs and diseases are never excluded because one is the question and the other is the answer. The stored list, [hub_nodes.parquet](../../data/retrieval/hub_nodes.parquet), has 560 nodes: 280 anatomy terms, 194 genes, 78 phenotypes, 6 cell-component terms and 2 molecular-function terms. Their edge counts range from 3,001 to 55,841. Because the middle node of a two-hop path is always a gene, only the 194 gene hubs affect today's results.

**What was found.** The Phase B STATUS records that type 2 diabetes returns 233 candidate drugs over 296 paths.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "The Phase B STATUS records that type 2 diabetes returns 233 candidate drugs over 296 paths.". This is true only in part. The Phase B status document does give 233 candidate drugs and 296 paths for type 2 diabetes, but beside the note "2-hop dominant", and the chat record of Phase B says the figure was measured under earlier settings: 31 allowed edge types and paths of up to three hops. No stored file holds this disease's result under the final settings of 27 types and exactly two hops, so a re-run may not return 233 and 296. Checking it needs the database. Register row: [R-B-31](../reconciliation/register/B.md#r-b-31).

<!-- register-addition:end -->

### 3. Why the search stops at two hops

Three hops was tried first and abandoned for a measured reason. The numbers here are from the Phase B STATUS (they cannot be re-measured without the database).

- 3,027 diseases have more than 500 associated genes, and 1,901 have more than 1,000.
- At three hops, each of those genes fans out again to pathways, other genes or phenotypes before reaching a drug. The number of paths multiplies at every step.
- Queries ran past the 90-second limit, even when the third hop was restricted to pathways only.
- A fallback ("try three hops, drop to two if it is too slow") was rejected because the slow diseases are the majority, not the exception. The fallback would fire nearly every time.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "was rejected because the slow diseases are the majority, not the exception". This is not right. The counts in this list do not show a majority: 3,027 is 8.3% of the 36,345 nodes labelled as diseases and 1,901 is 5.2%, counted over all such nodes, not over the diseases in the exams. The Phase B status document still says "the majority" in three places, and that was the stated reason for rejecting the fallback. How often the fallback would fire was never measured, and the cause of the three-hop time-outs was never tested; both need the database. Register row: [R-B-10](../reconciliation/register/B.md#r-b-10).

<!-- register-addition:end -->

So two hops is a decision forced by the data. It also has a cost, which section 7 measures. The project's own next step is a three-hop search built differently, with strict limits at each step or with precomputed sub-networks ([M12](#m12)).

### 4. Ranking: a three-part score

**What was done.** The retriever returns up to a few hundred drugs for a disease. [b4_rank.py](../../scripts/b4_rank.py#L172-L219) gives each one a score between 0 and 1 and sorts them.

**The formula.**

`score = 0.2 × KGE part + 0.4 × support part + 0.4 × specificity part`

The three weights are read from [b4_config.json](../../data/retrieval/b4_config.json).

| Part | What it measures | How it is computed |
|---|---|---|
| KGE | Whether the statistical model from M6 finds this drug–disease pair plausible | The model's raw score for each drug, rescaled within this disease's pool so the best drug gets 1 and the worst gets 0 |
| Support | How many independent lines of evidence there are | The number of different genes that connect the disease to the drug, capped at 5, divided by 5 |
| Specificity | How informative the best path is | Based on how rare the path's rarest edge type is across the whole graph |

Details that matter:

- **KGE part.** The raw score has no fixed range, which is why it must be rescaled before it can be added to the other two. If the model has never seen the drug or the disease, there is no score. In that case the value is recorded as "none", not as 0, and the other two weights are scaled up to fill the gap (0.5 each). Recording 0 would wrongly push the drug to the bottom.
- **Support part.** Ten paths through the same three genes count as three, not ten. Without this, a drug that hits many genes would look well-supported for almost every disease.
- **Specificity part.** Each edge type gets a value from 0 to 1 by how rare it is, using edge counts stored in [b3_rel_types.json](../../data/retrieval/b3_rel_types.json). The most common type, the disease–gene association with 9,734,774 edges, gets 0. The rarest, `DRG_GEN__DEGRADER` with 2 edges, gets 1. The plain "target" type, 9,465 edges, gets 0.45. A path takes the value of its rarest edge, not the average, because every path contains the disease–gene edge (value 0) and averaging would drag all paths down equally.
- **A penalty for drug-handling edges.** Four drug–gene types describe how the body handles a drug (transporter, carrier, enzyme, substrate) and not how the drug acts on a disease. Pharmacologists group these under the abbreviation ADME: absorption, distribution, metabolism, excretion. Their specificity is halved.

A worked example: a drug whose KGE part is 0.5, connected through 2 genes, whose best path uses an "inhibitor" edge (specificity 0.61), scores 0.2 × 0.5 + 0.4 × (2 ÷ 5) + 0.4 × 0.61 = 0.50.

**Why the KGE weight is only 0.2.** The original design gave the KGE part 0.6. Phase D then measured that model as no better than chance on the headline exam ([M10](#m10)), so its weight was cut and the two graph-evidence parts were raised. The config file's own comment says these weights were chosen for the `disease_cold` exam; the same file is used for all three.

**Cutting down.** After scoring, each drug keeps only its 3 most specific paths, and only the top 20 drugs are kept. Both limits are in the config file. These limits decide how much evidence the language model sees in M8.

### 5. The contract: what Phase B promises Phase C

**What a contract is.** Phase C (the agent) was written against a fixed description of what Phase B hands over. That description is [retrieval_contract_v1.md](../../docs/retrieval_contract_v1.md), version 1.0. The rule is: the values inside may change freely (weights, how many drugs, wording), but if any field is added, removed, renamed or changes type, the version number must change. Phase C checks that the version is "1.0".

**What it carries.** [b5_serialize.py](../../scripts/b5_serialize.py#L126-L158) assembles one contract per disease query.

| Field | Meaning |
|---|---|
| `contract_version` | Always "1.0" |
| `query_disease.text` | What the person typed |
| `query_disease.graph_id`, `curie` | The linked node's search id and its display form |
| `query_disease.link_score` | The linker's confidence, 0 to 1 |
| `query_disease.alternatives` | Other nodes the text might mean, each with its own id and score |
| `candidates` | The ranked drugs, best first |
| per candidate: `rank` | Position in the list, starting at 1 |
| `drug_graph_id`, `drug_curie`, `drug_name` | The drug's search id, display id and name |
| `score` | The three-part score from section 4 |
| `kge_score` | The raw, un-rescaled model score, or empty if none exists |
| `support_count`, `specificity` | The two graph-evidence parts, shown so the score can be reproduced |
| `paths` | Up to 3 evidence paths for this drug |

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "| `query_disease.text` | What the person typed |". This is true only in part. This holds only when a contract is built from typed text. The `retrieve_candidates` tool, which the agent uses, builds the contract from a graph id. The disease block then carries that id as `text`, a `link_score` of 1.0 and an empty `alternatives` list, whatever the linker actually found, so the three rows of this table about the linker do not describe such a contract. The linker's real result is only in the separate output of `link_entity`, which the agent keeps in its own state. Register row: [R-B-25](../reconciliation/register/B.md#r-b-25).

<!-- register-addition:end -->

Each path has exactly four fields ([b5_serialize.py:111-122](../../scripts/b5_serialize.py#L111-L122)):

| Field | Meaning |
|---|---|
| `triples` | The path written as a list of steps, each step being `[from node, edge type, to node]`, starting at the disease |
| `nl_evidence` | The same path as a plain sentence built from a fixed phrase table, for example "*disease* is associated with *gene*; *gene* is inhibited by *drug*." |
| `sources` | The upstream databases that reported the path's edges |
| `path_id` | A fingerprint of `triples` |

**The path ID.** [compute_path_id](../../scripts/b5_serialize.py#L38-L42) writes the list of steps as compact text, computes a standard hash of that text (SHA-1), and keeps the first 10 characters with `p_` in front, for example `p_203232b477`. Two properties follow. The same path always gets the same ID, on any machine. And anyone holding the steps can recompute the ID and check it. Module 8 depends on both: the language model may cite only these IDs, and the checker recomputes them. For that to work there must be exactly one copy of this function, which is why Phase C imports it and never rewrites it.

**Where sources come from.** The graph database holds no record of which upstream source reported each edge (M5). So the serializer looks each edge up in the Phase A edge tables under `data/canon/canon_edges/`, matching on the two end nodes in either order plus the relation name ([b5_serialize.py:87-108](../../scripts/b5_serialize.py#L87-L108)). Those tables are not in the repository.

### 6. The three tools

[b6_tools.py](../../scripts/b6_tools.py#L44-L72) wraps the above as three functions that the agent calls:

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "wraps the above as three functions that the agent calls:". This is true only in part. The tools file, `b6_tools.py`, holds four functions, not three. The fourth, `link_and_retrieve`, links typed text and retrieves in one call, and unlike the other three it writes no line to the call log. The agent in M8 calls only two of them, `link_entity` and then `retrieve_candidates`. No script of the later phases calls `score_pair`; its name appears only in two start-up checks that test that the function exists. Register rows: [R-B-34](../reconciliation/register/B.md#r-b-34), [R-B-25](../reconciliation/register/B.md#r-b-25).

<!-- register-addition:end -->

| Tool | Input | Output |
|---|---|---|
| `link_entity` | Typed text | The `query_disease` block |
| `retrieve_candidates` | A disease `graph_id`, how many drugs (default 20), which exam's KGE model | A full contract |
| `score_pair` | One drug, one disease, which exam | The raw KGE score or none |

Each tool has three properties. It gives the same output for the same input. It remembers earlier answers for the life of the program, so asking twice costs nothing. And it appends a line to a log file, `logs/b6_calls.jsonl`, for every call. Because remembered answers are shared, any code that wants to modify one must copy it first; the agent does.

The "which exam" input exists because there is one KGE model per exam, each trained without that exam's answers. Scoring exam questions with a different exam's model would leak answers.

### 7. B7: measuring retrieval on its own

**What was done.** [b7_eval.py](../../scripts/b7_eval.py) takes every held-out positive pair in an exam, runs retrieval and ranking for the disease with no top-20 cut, and records where the correct drug landed, if anywhere.

**How to read the three measures.**

- **Coverage ceiling**: the share of pairs whose correct drug is in the 1,565-drug whitelist at all. A drug outside the list can never be returned, whatever the search does.
- **Pool recall**: of the pairs that could be found, the share whose correct drug appears anywhere in the returned pool. This measures the search alone.
- **Recall at 20**: the share whose correct drug is in the top 20 after ranking. This is what a user would see. The gap between pool recall and recall at 20 is what ranking loses.

**What was found.** From the three `b7_*_metrics.json` files in [data/retrieval/](../../data/retrieval/):

| Exam | Positive pairs | Correct drug in whitelist (coverage ceiling) | Pool recall, of those | Recall at 20, of those | Median position when found | Diseases returning no drugs |
|---|---|---|---|---|---|---|
| random | 732 | 481 (65.7%) | 23.1% | 4.8% | 83 | 11 of 295 |
| disease_cold | 784 | 507 (64.7%) | 25.4% | 3.4% | 77 | 3 of 134 |
| drug_cold | 916 | 549 (59.9%) | 19.5% | 3.8% | 85 | 13 of 353 |

Three readings:

1. Roughly a third of correct drugs are outside the whitelist and cannot be found by any method.
2. Of the rest, the two-hop search reaches about one in four or five.
3. When it does reach the correct drug, ranking places it around position 80, far outside the top 20. Better ranking could help, but only up to the pool recall figure.

**The cut that matters: pairs the graph never knew.** M4 explained that about 95% of positives were once direct drug–disease edges in the graph ("circular"), so finding them again is not a new prediction. The honest test is the remainder, called Stratum A. [b7_stratumA.py](../../scripts/b7_stratumA.py) computes it for retrieval. I re-ran its logic on the stored per-query files and reproduced the figures in the Phase B STATUS exactly:

| Exam | Stratum A pairs | Of those, correct drug in whitelist | Of those, found in the pool |
|---|---|---|---|
| random | 38 | 5 | 0 |
| disease_cold | 33 | 4 | 0 |
| drug_cold | 26 | 4 | 0 |

Two separate things produce the zeros, and they should not be blurred:

- **Most Stratum A drugs are not candidates at all.** Of 33 such pairs in the headline exam, only 4 have a correct drug in the whitelist. The other 29 are lost before any search runs.
- **The few that are candidates were not reached in two hops.** That is 0 of 4 or 5 pairs per exam. It is a real result, but a very small sample.

The project documents often explain this as "a new pair is one where the drug shares no gene with the disease, so a two-hop search cannot find it by definition." The code does not define Stratum A that way. It defines it as "the pair was not a removed drug–disease edge". Whether such a pair shares a gene is something the search discovers, not something the definition guarantees. The traps section below shows one pair where this difference changes a headline number.

**Why it matters later.** The agent in M8 can only reorder and justify what retrieval hands it. Everything in the evaluation modules ([M9](#m09), M10) sits under this ceiling.

### How the code does it

- **Run order.** `b1_build_link_dict.py` builds the dictionary; `b2_build_index.py` embeds it; `b3_discover_types.py` lists the edge types actually present in the database; `b3_compute_hubs.py` lists the hubs; then `b3_retrieve`, `b4_rank`, `b5_serialize` and `b6_tools` are imported as a chain, each calling the one before.
- **Settings live in two small files.** `b3_metapath.json` (allowed edge types, path length, limits) and `b4_config.json` (weights and cut-offs). Both scripts also carry built-in defaults that differ from these files; see the traps.
- **All file paths are relative.** Every script expects to be run from the repository's top folder. Run from anywhere else and the settings files are not found.
- **Edge types are checked against a stored list.** `b3_discover_types.py` saves the edge types found in the database to `b3_rel_types.json`. If the settings name a type that is not in that list, the retriever stops with an error ([b3_retrieve.py:78-82](../../scripts/b3_retrieve.py#L78-L82)).
- **Shape check.** `b5_serialize._assert_shape` checks that every expected field is present and that every `path_id` recomputes correctly ([b5_serialize.py:161-171](../../scripts/b5_serialize.py#L161-L171)). It runs only when `b5_serialize.py` is run directly from the command line, not when the agent's tools build a contract.
- **Not in the repository.** The embedded index, the Phase A edge tables under `data/canon/`, the trained KGE model files and the call log are absent, so none of Phase B can be run from a fresh copy without rebuilding earlier phases. If the KGE model file is missing, `b4_rank` prints a warning and ranks on the two graph parts only ([b4_rank.py:109-113](../../scripts/b4_rank.py#L109-L113)); the results would differ from the stored ones.

### Files to read, in order

1. [retrieval_contract_v1.md](../../docs/retrieval_contract_v1.md): read the "Frozen semantics" table and the versioning policy. Read the example only after the first trap below.
2. [b2_link.py](../../scripts/b2_link.py): the thresholds at lines 41–47, then `link_entity`.
3. [b3_metapath.json](../../data/retrieval/b3_metapath.json), then the query in [b3_retrieve.py](../../scripts/b3_retrieve.py#L96-L119).
4. [b4_config.json](../../data/retrieval/b4_config.json), then `rank_candidates` in [b4_rank.py](../../scripts/b4_rank.py#L172-L219).
5. [b5_serialize.py](../../scripts/b5_serialize.py): `compute_path_id` and `serialize_path`.
6. [b7_disease_cold_metrics.json](../../data/retrieval/b7_disease_cold_metrics.json): the measured ceiling for the headline exam.

### Discrepancies and traps

Two marks are used. ⚠ means the project's own STATUS documents already record the issue. 🔴 means this walkthrough found it and it is recorded nowhere else.

- 🔴 **The contract document describes a system that was not shipped, in its example and in its rules table.** The example ([lines 15–49](../../docs/retrieval_contract_v1.md#L15-L49)) writes paths drug-first, uses edge names that do not exist in this graph (`AFFECTS`, `GENE_ASSOCIATED_WITH_CONDITION`), and uses id styles the graph does not use (`CHEMBL_1431`, where real ids look like `CHEMBL1431`). The rules table gives the score as `0.6·kge + 0.3·support + 0.1·specificity` and calls the KGE score the "primary signal"; the live weights are 0.2 / 0.4 / 0.4. It also says alternatives appear only when the link score is low, but the linker also lists near-ties for confident links. Real contracts are disease-first with composite edge types. Trust the field list and the versioning rule; check everything else against the code. Checked by reading the document against `b4_config.json`, `b2_link.py` and `b5_serialize.py`. (M12 register item B2.)
- 🔴 **The ranker's built-in weights are the old ones.** [b4_rank.py:36](../../scripts/b4_rank.py#L36) sets 0.6 / 0.3 / 0.1 and only replaces them if `b4_config.json` is found ([lines 49–55](../../scripts/b4_rank.py#L49-L55)). If the file is missing or the script is run from another folder, ranking silently uses the abandoned weights. (Also item B2.)
- 🔴 **Nothing checks a contract against the machine-readable schema, and the schema would reject a real case.** A schema is a file that states which fields and types are allowed, so a program can check data automatically. [retrieval_contract_v1.schema.json](../../docs/retrieval_contract_v1.schema.json) exists, and the Phase B STATUS says stage B5 "schema-validates". No script in `scripts/` imports the checking library or reads the schema, other than two start-up checks that confirm the file exists and says version 1.0. Separately, the schema requires `graph_id` and `curie` to be text, but the linker returns them empty when it is unsure (section 1). A real "no confident link" contract would fail the schema. Checked by searching all scripts for `jsonschema` and the schema path.
- ⚠ **A missing settings file makes the retriever return nothing, without an error (E-B8, open item OB-3).** If `b3_metapath.json` is not found, [b3_retrieve.py:50-55](../../scripts/b3_retrieve.py#L50-L55) falls back to four placeholder relation names. One of them, `INTERACTS_WITH`, exists in the graph under 9 edge types, so the "refuse to run an empty pattern" safeguard at [lines 85–88](../../scripts/b3_retrieve.py#L85-L88) does not fire. None of those 9 types connects a disease to anything, so every disease returns zero drugs, which looks identical to "this disease has no candidates". The fallback also changes the path length to 2–3 hops and the time limit to 30 seconds. The STATUS records two incidents and queues the fallback's removal; it is still in the code. A healthy retriever reports 27 types at start-up, not 9. (M12 register item C1.)
- 🔴 **The 500-path limit is applied before the whitelist filter.** In [the query](../../scripts/b3_retrieve.py#L100-L109), the path-walking procedure stops after 500 paths ending on any drug, and only afterwards are non-whitelisted drugs discarded. For a disease with many genes, the pool is therefore whichever 500 paths the database happened to reach first, minus those ending on drugs outside the whitelist. Two stored facts are consistent with the limit being reached: type 2 diabetes, a disease with very many gene links, returns only 296 paths; and across all three exams the furthest-down position at which any correct drug was found is 258, so no pool is known to have been larger than that. If so, the 20–25% pool recall partly reflects this limit and not only the reach of a two-hop search. This could not be confirmed without the database.
- 🔴 **Re-running the edge-type discovery script would silently flatten the specificity score.** [b3_discover_types.py:25](../../scripts/b3_discover_types.py#L25) looks for the edge-count table at `data/a3_type_table.parquet`; the file is at `data/manifest/a3_type_table.parquet`. The STATUS marks this as resolved (E-B4), but the fix was to fill the counts into `b3_rel_types.json` by hand. The script was not corrected. Re-running it writes the file with no counts, after which every edge type gets the same specificity of 0.5 and `b4_rank` only prints a warning.
- 🔴 **The Stratum A script and the evaluation harness count different things under the same name.** [b7_stratumA.py](../../scripts/b7_stratumA.py#L7-L14) reads only the `disease_cold` file (the path is fixed in the code), and although its comment says "keep only DRG-DIS indication rows", it treats a pair as already-known if the graph held *any* direct drug–disease edge for it: indication, contraindication or off-label use. It gives 38 / 33 / 26 pairs. The harness used for all headline results ([d4_harness.py](../../scripts/d4_harness.py), M9) treats only *indication* edges as already-known, and it first sets aside drugs that cannot reach any disease in the graph. It gives 38 / 31 / 24. I reproduced both sets from the stored files. The two 38s for `random` are a coincidence: they are not the same 38 pairs. (M12 register item B5.)
- 🔴 **One pair explains the only above-zero "new prediction" result.** The pair that differs on `random` is valproic acid for epilepsy. The graph held it as a direct off-label-use edge (line 1874 of [removed_edge_ids.csv](../../data/holdout/removed_edge_ids.csv)). The Stratum A script therefore calls it already-known; the harness calls it new. The two-hop search does find it (position 5 in the B7 pool). In the harness results it is the agent's first-ranked drug and the plain retrieval ranker's third. That single pair is the whole of the agent's 1-in-38 top-10 score on `random`, and the difference between rank 1 and rank 3 is the whole of the "+0.0175" improvement over plain retrieval quoted in the Phase D STATUS (recomputed: this pair contributes +0.01754; the other 37 pairs together contribute −0.00002). Checked in the two `d4_perquery_*_plus_true.csv` files under `artifacts/d4_harness/`. Details belong to M9 and M10; it is listed in the [M12 register](#m12).
- ⚠ **One set of weights for three exams.** The weights were chosen for `disease_cold` and applied unchanged to `random` and `drug_cold`. The Phase C STATUS lists per-exam weights as open (OB-C3).
- 🔴 **Small inconsistencies.** The display-id helper [to_curie](../../scripts/b5_serialize.py#L76-L83) looks for DrugBank ids shaped like `DB01234`, but the 28 DrugBank drugs in the whitelist have ids shaped like `DRUGBANK:DB01234`, so that branch never runs and those ids are shown unchanged. The header comment of `b3_retrieve.py` describes the settings file as optional and shows an out-of-date example of it.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "type 2 diabetes, a disease with very many gene links, returns only 296 paths". This is true only in part. The 296 paths for type 2 diabetes were measured under earlier settings (31 allowed edge types, paths of up to three hops), according to the chat record of Phase B, and the status document writes "2-hop dominant" beside the figure. It is evidence about that earlier search, not about the final two-hop search with 27 types. The other fact in this item, the furthest-down position of 258, does come from the stored per-pair tables of the retrieval measurement. Register row: [R-B-31](../reconciliation/register/B.md#r-b-31).

<!-- register-addition:end -->

### Where this is recorded

| Statement | ID | Document |
|---|---|---|
| The contract's shape is fixed before the code that fills it | D-B1 | [Phase B STATUS](../status/RETRACERX_PHASE_B_STATUS_COMPLETED.md) |
| Ambiguous diseases are returned as alternatives, never merged | D-B2 | Phase B STATUS |
| Search id and display id are kept separate | D-B3 | Phase B STATUS |
| Broad, narrow and related synonyms are dropped; trait nodes excluded | D-B4, D-B5 | Phase B STATUS |
| Three linking steps and their scores; no link below 0.85 | D-B6, D-B7 | Phase B STATUS |
| Path pattern built from edge types found in the database | D-B9, D-B10, E-B3 | Phase B STATUS |
| Two hops only; three hops not feasible | D-B11, E-B9 | Phase B STATUS |
| Direction ignored; search ends on the 1,565-drug whitelist | D-B12 | Phase B STATUS |
| Hub threshold 3,000; never drugs or diseases | D-B13 | Phase B STATUS |
| KGE model reused per exam, score may be empty | D-B14 | Phase B STATUS |
| Three-part score, weights 0.2 / 0.4 / 0.4 | D-B15 | Phase B STATUS |
| Specificity from the rarest edge; drug-handling penalty | D-B16 | Phase B STATUS |
| Support counts distinct genes, capped at 5 | D-B17 | Phase B STATUS |
| One shared path-ID function | D-B18 | Phase B STATUS |
| Paths written disease-first with composite types | D-B19 | Phase B STATUS |
| Sources looked up from the Phase A edge tables | D-B20 | Phase B STATUS |
| Tools repeatable, remembered, logged | D-B21 | Phase B STATUS |
| Pool recall and recall at K; Stratum A as the headline cut | D-B22, §C-1, §C-2 | Phase B STATUS |
| Silent fallback when the settings file is missing | E-B8, OB-3 | Phase B STATUS |
| Edge-count table looked up in the wrong folder | E-B4 | Phase B STATUS |
| Ranking weights per exam still open | OB-2, OB-C3 | Phase B and [Phase C STATUS](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| Three-hop retrieval is the next step | OB-1 | Phase B STATUS |

<!-- register-addition:start -->

### Corrections and additions from the reconciled register (added 4 December 2026)

This section was added after the module was written. Nothing above it has been removed or reworded. Where a statement above needed a correction, a note beginning "Correction added" stands directly below the paragraph, list or table that holds it. The source is the reconciled register in [docs/reconciliation/](../reconciliation/REGISTER.md): a list of 397 checked points, made by comparing the records of the chats in which the project was built with the code, the stored files and this walkthrough. Each point has an identifier such as R-A7-01, which links to the full entry and its evidence.

#### Statements in this module that are corrected

| Where | The module says | What is right | Register row |
|---|---|---|---|
| Section 3 | "was rejected because the slow diseases are the majority, not the exception" | The counts in this list do not show a majority: 3,027 is 8.3% of the 36,345 nodes labelled as diseases and 1,901 is 5.2%, counted over all such nodes, not over the diseases in the exams. The Phase B status document still says "the majority" in three places, and that was the stated reason for rejecting the fallback. How often the fallback would fire was never measured, and the cause of the three-hop time-outs was never tested; both need the database. | [R-B-10](../reconciliation/register/B.md#r-b-10) |
| Section 2 | "They would only matter in a three-hop search." | Only two of the three bridge types would matter at three hops: disease–phenotype and phenotype–gene, which together give the shape disease, phenotype, gene, drug. The pathway–gene type could not lie on a three-hop path either. Among the 27 allowed types a drug connects only to genes, and no type connects a disease to a pathway or a gene to a gene, so a path through a pathway needs at least four hops (disease, gene, pathway, gene, drug). | [R-B-13](../reconciliation/register/B.md#r-b-13) |
| Section 2 | "The Phase B STATUS records that type 2 diabetes returns 233 candidate drugs over 296 paths." | The Phase B status document does give 233 candidate drugs and 296 paths for type 2 diabetes, but beside the note "2-hop dominant", and the chat record of Phase B says the figure was measured under earlier settings: 31 allowed edge types and paths of up to three hops. No stored file holds this disease's result under the final settings of 27 types and exactly two hops, so a re-run may not return 233 and 296. Checking it needs the database. | [R-B-31](../reconciliation/register/B.md#r-b-31) |
| "Discrepancies and traps" | "type 2 diabetes, a disease with very many gene links, returns only 296 paths" | The 296 paths for type 2 diabetes were measured under earlier settings (31 allowed edge types, paths of up to three hops), according to the chat record of Phase B, and the status document writes "2-hop dominant" beside the figure. It is evidence about that earlier search, not about the final two-hop search with 27 types. The other fact in this item, the furthest-down position of 258, does come from the stored per-pair tables of the retrieval measurement. | [R-B-31](../reconciliation/register/B.md#r-b-31) |
| Section 6 | "wraps the above as three functions that the agent calls:" | The tools file, `b6_tools.py`, holds four functions, not three. The fourth, `link_and_retrieve`, links typed text and retrieves in one call, and unlike the other three it writes no line to the call log. The agent in M8 calls only two of them, `link_entity` and then `retrieve_candidates`. No script of the later phases calls `score_pair`; its name appears only in two start-up checks that test that the function exists. | [R-B-34](../reconciliation/register/B.md#r-b-34), [R-B-25](../reconciliation/register/B.md#r-b-25) |
| Section 5 | "\| `query_disease.text` \| What the person typed \|" | This holds only when a contract is built from typed text. The `retrieve_candidates` tool, which the agent uses, builds the contract from a graph id. The disease block then carries that id as `text`, a `link_score` of 1.0 and an empty `alternatives` list, whatever the linker actually found, so the three rows of this table about the linker do not describe such a contract. The linker's real result is only in the separate output of `link_entity`, which the agent keeps in its own state. | [R-B-25](../reconciliation/register/B.md#r-b-25) |

#### Points this module did not have

Each line is the title of a register entry that is still open, which means the problem is still in the repository or could not be ruled out without running the project. Three marks say where the point was first written down: ⚠ in the project's own STATUS documents; 💬 in the chat records; 🔴 nowhere, it was found while the register was being built. "Stops or misleads a re-run" means that someone rebuilding the project from a fresh copy would be halted, or would get a different result without being told.

**Belongs with section 1, "Linking: turning typed text into one disease node"**

- 💬 The name matcher has no rule for equal scores, so which of two twin disease nodes it returns depends on row order. ([R-B-16](../reconciliation/register/B.md#r-b-16))
- 💬 The name dictionary's row order is not fixed, and the search index is built in that order. ([R-B-17](../reconciliation/register/B.md#r-b-17))
- 💬 The middle, spelling-tolerant layer of the name matcher was never seen to work, yet the status document calls all three layers verified. ([R-B-36](../reconciliation/register/B.md#r-b-36))

**Belongs with section 2, "Retrieval: one path pattern, two steps long"**

- 💬 Over-connected nodes are found by counting all connection types, including ones the search never walks. *Fixing it would change a reported figure.* ([R-B-20](../reconciliation/register/B.md#r-b-20))
- 💬 The 233 candidate drugs quoted for type 2 diabetes come from search settings that were later replaced. ([R-B-31](../reconciliation/register/B.md#r-b-31))

**Belongs with section 3, "Why the search stops at two hops"**

- 💬 The reason given for ruling out three-step search, that dense diseases are the majority, is not what the count shows. ([R-B-10](../reconciliation/register/B.md#r-b-10))
- 💬 The README calls 3-hop retrieval the scoped next lever; Phase B found a plain third hop intractable. ([R-E-61](../reconciliation/register/E.md#r-e-61))

**Belongs with section 4, "Ranking: a three-part score"**

- 💬 The rarity scale covers all 57 counted connection types, removed ones included, and rates drug-handling links above drug targets. ([R-B-21](../reconciliation/register/B.md#r-b-21))

**Belongs with section 5, "The contract: what Phase B promises Phase C"**

- 💬 Evidence triples are written in walking order, not in the direction of the connection, and the direction data is unused. ([R-B-23](../reconciliation/register/B.md#r-b-23))
- 💬 Four evidence phrases for drug-handling proteins read the wrong way round. ([R-B-24](../reconciliation/register/B.md#r-b-24))

**Belongs with section 6, "The three tools"**

- 💬 The retrieval tool discards what the name matcher found, and the combined tool writes no log line. ([R-B-25](../reconciliation/register/B.md#r-b-25))
- 💬 The pair-scoring tool is packaged and announced for the agent, but no later script calls it. ([R-B-34](../reconciliation/register/B.md#r-b-34))

**Belongs with section 7, "B7: measuring retrieval on its own"**

- 💬 The report's pool recall of 0.20 to 0.25 'overall' is over reachable pairs only. *Fixing it would change a reported figure.* ([R-E-45](../reconciliation/register/E.md#r-e-45))
- 💬 The retrieval evaluation bypasses the name matcher and the tools, and cannot tell why a true drug was missed. ([R-B-26](../reconciliation/register/B.md#r-b-26))
- 💬 The per-pair table of the retrieval evaluation is not in the column layout Phase D defines, and nothing reads it. ([R-B-33](../reconciliation/register/B.md#r-b-33))

**Belongs with no single section**

- 💬 The Phase B status document has no run-order section; the commands exist only in chat replies. *Stops or misleads a re-run.* ([R-B-29](../reconciliation/register/B.md#r-b-29))
- 💬 The install script still re-installs the deep-learning library on a line of its own, which the chat advised skipping. ([R-B-15](../reconciliation/register/B.md#r-b-15))
- 💬 Four small slips in the Phase B status document: a wrong decision number, a mislabelled package, and two doubtful errata. ([R-B-30](../reconciliation/register/B.md#r-b-30))
- 💬 The Phase B findings report written at the end of the chat is not in the repository. ([R-B-32](../reconciliation/register/B.md#r-b-32))

<!-- register-addition:end -->

---
*Re-checked on 2026-11-14 against commit `57edc92`, the files under `data/` and `artifacts/`, and the four STATUS documents in `docs/status/`.*

---

<a id="m08"></a>

## M8 · The agent and citations that cannot be faked (C1–C4) — the mechanism at the centre of the project

<!-- register-addition:start -->

> **Added 4 December 2026.** This module has been compared with the reconciled register in [docs/reconciliation/](../reconciliation/REGISTER.md). 3 statements below carry a correction note directly underneath, and 12 further points are listed in the last section, "Corrections and additions from the reconciled register". The text written on 14 November 2026 is unchanged.

<!-- register-addition:end -->


### The short version

This module answers: how does ReTraceRx stop a language model from inventing evidence? The answer is that the model is never free to write a citation. For each candidate drug it is handed a short list of evidence IDs, and the software that controls its output will only let it produce IDs from that list. A separate checker then re-tests every citation anyway. When the model finds no evidence it can stand behind, the system says so and returns nothing.

Measured over every disease in all three exams, the agent judged 7,304 candidate drugs and cited 15,772 pieces of evidence. None of those citations failed the check. For about a quarter of the drugs the model itself said the evidence was not good enough, and for 2–6% of diseases the agent declined to answer at all.

What this does not show is that the cited evidence is *good*. The checks prove that each citation points at a real retrieved path. Whether that path is a sound reason to use the drug is the model's own judgement.

### Words used in this module

- **Language model**: a program that produces text one small piece at a time, each time choosing among possible next pieces.
- **Token**: one of those small pieces, roughly a word fragment.
- **Agent**: a program that calls a language model as one step among others (looking things up, checking results).
- **Reasoner**: this project's name for its language model, Qwen3.5-9B.
- **JSON**: a plain-text format for structured data, made of named fields and lists.
- **Schema**: a description of what a piece of JSON must look like: which fields, what type each is, what values are allowed.
- **Enum**: a schema rule that a value must be one of a fixed list.
- **Guided decoding** (also called constrained decoding): controlling a language model's output token by token so that it can only produce text that fits a schema.
- **Contract**: the fixed-format bundle of candidate drugs and evidence paths produced by retrieval ([M7](#m07)).
- **Path / path ID**: a path is one chain of graph facts linking a disease to a drug. Its ID is a fingerprint computed from the chain.
- **Pick**: one candidate drug that the reasoner has judged.
- **Supported**: the reasoner's own yes/no answer to "does this evidence support using this drug for this disease?"
- **Faithful**: the project's label for a pick that is both supported and backed by at least one citation that passed the check.
- **Abstain**: to decline to answer for a whole disease.
- **Split**: one of the three exams from [M4](#m04) (`random`, `disease_cold`, `drug_cold`).

### 1. The agent is a fixed five-step sequence

**What was done.** The agent is built with LangGraph, a library for wiring program steps into a flow that passes shared data along. Many agents built this way are loops in which the language model decides what to do next, over and over. This one is not. It is a straight line of five steps with early exits, defined in [c2_agent.py](../../scripts/c2_agent.py#L256-L273).

| Step | What it does | Can it end the run early? |
|---|---|---|
| 1. Link | Finds the disease's node in the graph | Yes, if the disease cannot be identified |
| 2. Retrieve | Gets the contract for that disease: up to 20 candidate drugs, each with up to 3 evidence paths | Yes, if no drugs come back |
| 3. Reason | Asks the reasoner about the top 10 drugs, one drug per question | Yes, if the reasoner supports none of them |
| 4. Verify | Re-checks every citation the reasoner gave | No |
| 5. Assemble | Orders the drugs and builds the result | — |

After each of the first three steps the agent checks a flag. If the step set "abstain", the run skips straight to step 5.

**Why a fixed sequence.** The agent is scored thousands of times in an evaluation that must give the same result on every re-run. A model that chooses its own next action can take different routes on different runs. A fixed route cannot.

**What the agent is and is not for.** It cannot add a drug that retrieval did not return. Its job is narrower: decide which retrieved drugs have evidence it will stand behind, put those first, push the rest down, and decline when there are none.

### 2. One drug per question

**What was done.** In step 3 the reasoner is asked a separate small question for each of the top 10 drugs ([c2_agent.py:146-168](../../scripts/c2_agent.py#L146-L168)). The question is short. It names the disease by its graph ID, names the drug, lists that drug's evidence paths as sentences with their IDs, and asks for a decision ([c2_agent.py:114-129](../../scripts/c2_agent.py#L114-L129)):

```
Disease: <disease id>
Candidate drug: <drug id> (<drug name>)
Mechanistic evidence paths:
  path <path id>: <the path as a sentence>
  ...
Decide whether these paths support repurposing this drug for the disease. Rules:
1. Cite only path ids listed above; never invent one.
2. confidence in [0,1]; supported=true only if a path plausibly links drug to disease.
Reply as JSON.
```

**Why one at a time.** An earlier design asked for one long ranked list covering every drug. Three things were wrong with it, and the per-drug design fixes each:

| Problem with one long answer | How one-per-drug fixes it |
|---|---|
| The answer ran past the length limit and was cut off mid-way, leaving unusable output | Each answer is three short fields and cannot grow |
| The list of citable IDs had to cover every drug, so the model could cite one drug's evidence for another | Each question's list holds only that drug's own paths |
| One bad answer lost the whole ranking | One bad answer loses one drug |

Each answer is limited to 128 tokens. On the serving setup used for the reported runs, the ten questions for a disease are sent at the same time.

### 3. The reasoner and its two ways of being run

**The model.** The reasoner is `Qwen/Qwen3.5-9B`, a freely downloadable language model with about nine billion internal numbers ("parameters"). It is used as published, with no extra training. It is loaded with each number stored in 16 bits ("FP16"), half the usual size; the Phase C STATUS records about 18 GB of graphics-card memory in use.

**Two ways to run it, one way to call it.** [c1_reasoner.py](../../scripts/c1_reasoner.py) offers the same three functions whichever way the model is run, so the agent's code does not change.

| | Inside the Python program | As a separate server |
|---|---|---|
| Tool | The `transformers` library | vLLM, a program that hosts a model and answers requests over the local network |
| Speed | One question at a time | Many questions at once |
| How the schema is enforced | A library called xgrammar filters each token | The server is sent the schema with the request and enforces it itself |
| Selected by | Default | Setting `REASONER_BACKEND=vllm` before running |

The Phase C STATUS records that all reported results were produced with the server, started by [c1_serve_vllm_fp16.sh](../../scripts/c1_serve_vllm_fp16.sh). The in-program route was too slow for full exams.

**Making answers repeatable.** Language models normally pick the next token with some randomness. Here that is switched off: the model always takes its single most likely token ("greedy" decoding, `temperature 0`), and a fixed starting number (`seed 20260727`) is passed for anything that still depends on chance ([c1_reasoner.py:185-191](../../scripts/c1_reasoner.py#L185-L191)). The server's software version is pinned to an exact fingerprint so that it cannot change between runs. Every question's output is appended to a log file, `logs/c_reasoner_calls.jsonl`.

One more setting matters. Qwen3.5 by default writes out a "thinking" preamble before its answer, which is not valid JSON. Requests to the server switch that off (`enable_thinking: false`).

### 4. How the answer is forced into a fixed shape

This is the mechanism the whole project is built around.

**The shape.** Each answer must be a JSON object with exactly three fields ([c2_agent.py:130-142](../../scripts/c2_agent.py#L130-L142)):

| Field | Type | Rule |
|---|---|---|
| `cited_path_ids` | A list of text values | At most 3 items, and **each item must be one of this drug's own path IDs** |
| `confidence` | A number | The question asks for 0 to 1 |
| `supported` | true or false | — |

**How the list of allowed IDs is built.** For each drug, the agent reads the `path_id` of every evidence path that the contract lists under that drug, and writes those IDs into the schema as the only allowed values for a citation. A drug has at most 3 paths (M7), which is why the list allows at most 3 citations. The schema travels with the question to the reasoner.

**How the rule is enforced.** A language model builds its answer one token at a time. At each step it gives a score to every token it knows. Normally the highest-scoring token is taken. Under guided decoding, a filter sits between the scoring and the choice. The filter knows the schema and knows what has been written so far, and at each step it removes every token that would make the answer break the schema. Only then is the best remaining token taken.

So when the model is part-way through writing a citation, the only tokens left available are ones that continue the spelling of an ID on the list. An ID that is not on the list cannot be produced, in the same way that a form with a drop-down menu cannot return a value that is not in the menu. This is prevention at the moment of writing, not a clean-up afterwards.

**Three consequences of this design.**

- **No free-text field.** The answer contains no explanation in words, deliberately. The filter enforces structure, types and allowed-value lists, but it does not enforce a maximum length for free text. An earlier version had a `rationale` field; the model kept writing until it hit the length limit and the JSON was cut off. Removing the field removed that failure.
- **A drug with no paths is not sent to the model.** A list of allowed values cannot be empty, so such a drug is marked "not supported" directly ([c2_agent.py:154-157](../../scripts/c2_agent.py#L154-L157)).
- **Some things are not enforced.** The schema does not require at least one citation, does not forbid repeating one, and does not limit `confidence` to between 0 and 1. In the stored results every confidence value does fall between 0 and 1.

### 5. Declining to answer: two levels

The system can say "no" at two different levels, and the difference matters for reading the results.

**Level 1: the whole disease (abstain).** The agent returns an empty list of drugs and a reason. There are three triggers:

| Trigger | Where | Reason text returned |
|---|---|---|
| The disease cannot be identified: the linker gave no confident match and its best alternative scores below 0.5 | Step 1 | "link too weak for …" |
| Retrieval returned no candidate drugs | Step 2 | "no 2-hop candidates retrieved (zero-candidate disease)" |
| The reasoner answered `supported: false` for every drug it was asked about | Step 3 | "no candidate had faithful mechanistic support" |

In the evaluation, an abstention counts as a miss for that disease. The agent is not given credit for declining.

**Level 2: a single drug (not supported).** The agent does answer for the disease, but the reasoner said `supported: false` for this particular drug. The drug stays in the list and is moved down.

**How the final list is ordered** ([c2_agent.py:214-246](../../scripts/c2_agent.py#L214-L246)):

1. Faithful picks (supported, with at least one citation that passed the check), highest confidence first.
2. The other judged drugs, in their retrieval order.
3. The retrieved drugs the reasoner was never asked about (positions 11 to 20), in their retrieval order.

Nothing retrieved is dropped, so the agent's list always contains everything retrieval found.

### 6. The verifier: three checks

Section 4 makes an invented citation impossible to write. The verifier, [c3_verify.py](../../scripts/c3_verify.py), checks anyway, so that the claim does not rest on one mechanism working perfectly.

| Check | Question it asks | What it would catch | When it runs |
|---|---|---|---|
| 1. Was it retrieved? | Is the cited ID among the paths in this disease's contract? | A citation of something retrieval never returned | Every citation, every run |
| 2. Does the fingerprint match? | If the ID is recomputed from the path's own chain of facts, is it the same? | A path whose contents were altered or corrupted after its ID was made | Every citation, every run |
| 3. Is it in the graph? | Does each fact in the path exist as an edge in the live graph database? | A stored or copied path that looks right but does not correspond to real edges | A sample, at the start of each evaluation run |

Checks 1 and 2 are one function, [verify_citations](../../scripts/c3_verify.py#L41-L53). It uses the path-ID function from M7. That function turns the chain of facts into compact text, computes a standard fingerprint (a SHA-1 hash) of the text, and keeps the first 10 characters. The verifier imports that one function and never has its own copy, because two copies could drift apart and make every real path look fake.

Check 3 is [sampled_graph_assert](../../scripts/c3_verify.py#L141-L172). The evaluation script takes the first 5 diseases of the exam in alphabetical order of ID, gathers their retrieved paths, picks a quarter of them at random with a fixed seed, and asks the database whether each fact exists, in either direction. If any fact is missing, the run stops. The Phase C STATUS records 44, 43 and 47 paths checked this way for the three exams.

The same verifier scores the comparison system that has no graph ([M9](#m09)), so both are judged by identical code.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "so both are judged by identical code". This is true only in part. Only the citation check is shared. The agent's faithful counts come from flags set inside the agent (a passing citation and `supported: true`). The no-graph system's picks go through a separate roll-up, `score_system` in the verifier file c3_verify.py, with an empty list of paths, where a passing citation alone would count. Its reported unsupported share of 1.0 and the gap (1 minus the agent's share) are then numbers written into the evaluation script c3_faithfulness_eval.py, not totals of that check. Register row: [R-C-22](../reconciliation/register/C.md#r-c-22).

<!-- register-addition:end -->

**What a pick needs to count as faithful:** at least one citation that passes checks 1 and 2, **and** `supported: true` from the reasoner ([c2_agent.py:209](../../scripts/c2_agent.py#L209)).

**What none of the checks test.** They establish that a citation points at a real retrieved path. They do not test whether that path is a good scientific reason. That judgement is the reasoner's `supported` answer and nothing else.

### 7. What was measured

[c3_faithfulness_eval.py](../../scripts/c3_faithfulness_eval.py) runs the agent on every disease in an exam and counts outcomes. The figures below are from the three `c3_faithfulness_*_plus_true.json` files in [data/phaseC/](../../data/phaseC/).

| Exam | Diseases | Diseases where the agent abstained | Drugs judged (picks) | Faithful | Not supported | Supported but no citation passed |
|---|---|---|---|---|---|---|
| disease_cold | 134 | 3 | 1,290 | 976 | 314 | **0** |
| random | 295 | 17 | 2,733 | 2,099 | 634 | **0** |
| drug_cold | 353 | 21 | 3,281 | 2,438 | 843 | **0** |

The project's headline measure, "pick-hallucination", is the share of picks that are not faithful, averaged over diseases: 0.2465 for `disease_cold`, 0.2316 for `random` and 0.2564 for `drug_cold`. Each comes with a 95% confidence interval, a range that expresses how much the figure could move if a different set of diseases had been drawn (for `disease_cold`, 0.206 to 0.289).

**How to read this honestly.**

- **The name is misleading.** The roughly 25% is made up entirely of the "not supported" column: cases where the reasoner itself declined to vouch for a drug. None of it is invented evidence. The correct summary is "no fabricated citations; the model declined about a quarter of the drugs", not "25% hallucination".
- **Part of the zero is guaranteed and part is observed.** That no citation is of a non-retrieved path is guaranteed by section 4. What the data adds is two observations: across 15,772 citations in the stored per-pick records, the filter never let a bad ID through; and the reasoner never said "supported" while citing nothing.
- **The comparison figure is definitional.** The comparison system sees no graph, so it has no path to cite, and its pick-hallucination is 1.0 by definition. The gap of 0.74 to 0.77 shows that grounding makes claims checkable. It does not show the ungrounded model's suggestions are wrong.

The abstention counts match the retrieval figures in M7. For `disease_cold`, all 3 abstentions are diseases where retrieval returned nothing. For `random` and `drug_cold`, 11 and 13 are of that kind, and the remaining 6 and 8 are diseases where the reasoner supported no drug.

### How the code does it

- **Start-up check.** [c0_preflight.py](../../scripts/c0_preflight.py) confirms, before anything runs, that the contract document and schema say version 1.0, that the path-ID function gives the same answer twice, that the retrieval tools exist, that the whitelist has 1,565 rows, and that each exam's KGE files are present. The stored result, [c0_preflight.json](../../data/phaseC/c0_preflight.json), shows a pass with no failures.
- **Settings.** [c0_config.py](../../scripts/c0_config.py#L113-L127) holds them: 10 drugs judged per disease, 128 tokens per answer, 0.5 as the minimum score for accepting a linker alternative, and which way to run the reasoner. Each can be overridden with an environment variable.
- **Passing the disease in.** `run_agent` accepts either a graph ID or typed text ([c2_agent.py:285-289](../../scripts/c2_agent.py#L285-L289)). Every evaluation script passes an ID, so step 1 does no linking during evaluation.
- **Protecting shared data.** The retrieval tools hand back remembered objects that other callers share. The agent makes a full copy before touching them ([c2_agent.py:106](../../scripts/c2_agent.py#L106)).
- **One verifier.** `c2_agent.py` contains a small built-in checker but replaces it with the one from `c3_verify.py` at load time ([c2_agent.py:185-190](../../scripts/c2_agent.py#L185-L190)).
- **To reproduce the reported runs** you must start the model server and set `REASONER_BACKEND=vllm`; the default setting runs the model inside the program.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "and that each exam's KGE files are present". This is true only in part. The start-up check, c0_preflight.py, looks for the trained embedding model (KGE) and its settings file for all three exams, but only `random` and `disease_cold` are required. If the `drug_cold` files are missing or unreadable, the script records a warning and the overall result still says PASS. For each exam it also compares the name of the drug-treats-disease relation read from the settings file with a name typed into the script. Register row: [R-C-39](../reconciliation/register/C.md#r-c-39).

<!-- register-addition:end -->

### Files to read, in order

1. [c2_agent.py](../../scripts/c2_agent.py): the header comment, then `_build_candidate_prompt`, then the five step functions in order.
2. [c3_verify.py](../../scripts/c3_verify.py): `verify_citations`, then `sampled_graph_assert`.
3. [c1_reasoner.py](../../scripts/c1_reasoner.py): compare `generate_json` in the two classes.
4. [c3_faithfulness_eval.py](../../scripts/c3_faithfulness_eval.py): how picks are counted (lines 109–121).
5. [c3_faithfulness_disease_cold_plus_true.json](../../data/phaseC/c3_faithfulness_disease_cold_plus_true.json): the result for the headline exam.

### Discrepancies and traps

Two marks are used. ⚠ means the project's own STATUS documents already record the issue. 🔴 means this walkthrough found it and it is recorded nowhere else.

- 🔴 **Comments say the path-ID function ignores direction. It does not.** The header of [c2_agent.py](../../scripts/c2_agent.py#L27-L30), a second comment at [lines 171–174](../../scripts/c2_agent.py#L171-L174), and the header of [c3_verify.py](../../scripts/c3_verify.py#L8-L14) all say that writing a fact as A-to-B or B-to-A is handled inside the function. The function ([b5_serialize.py:38-42](../../scripts/b5_serialize.py#L38-L42)) fingerprints the text exactly as given, so the two orderings produce different IDs. Checking works today because the ID is recomputed from the very same stored path. Only check 3, against the database, ignores direction. If paths ever arrive from a second source that writes facts in the other order, real paths will fail check 2 and look fabricated. (M12 register item B3; still true.)
- 🔴 **The agent's `mode` setting never reaches retrieval.** `run_agent` accepts `mode` and passes it on only if the retrieval tool has a parameter of that name ([c2_agent.py:69-76](../../scripts/c2_agent.py#L69-L76)). It does not ([b6_tools.py:60](../../scripts/b6_tools.py#L60)), so the value is dropped without notice. The evaluation's agent wrapper in `c5_rankers.py` does not pass it at all. Retrieval is therefore identical in both evaluation modes; the modes differ only later, in how results are scored (M9). (M12 register item C3; still true.)
- 🔴 **The verifier checks a citation against the whole disease, not against the drug.** Step 2 pools every path for every candidate drug into one lookup ([c2_agent.py:110](../../scripts/c2_agent.py#L110)), and check 1 uses that pool. The only thing stopping a citation of another drug's path is the allowed-ID list in section 4. Not a fault today, but the verifier alone would not catch it.
- 🔴 **The database check can pass without checking anything.** It covers only the first 5 diseases by ID, not a spread across the exam. If the database library is missing it prints a message and reports 0 paths checked ([c3_verify.py:154-158](../../scripts/c3_verify.py#L154-L158)); if retrieval fails for all 5 diseases, the failures are printed and it again reports 0 ([c3_faithfulness_eval.py:63-80](../../scripts/c3_faithfulness_eval.py#L63-L80)). In neither case does the run stop. Read the printed count before trusting a run.
- 🔴 **Given typed text, the agent can choose a disease on the user's behalf and not say so.** When the linker returns no confident match, step 1 takes the best alternative if it scores 0.5 or more ([c2_agent.py:93-96](../../scripts/c2_agent.py#L93-L96)). The result records the chosen disease ID but not that it was a fallback or what the score was. This path is not used in evaluation, which always passes an ID.
- 🔴 **Two stored result sets from the same agent differ slightly.** The faithfulness run and the calibration run (M9) judged the same 7,304 picks, but the stored counts of faithful picks differ by one or two per exam: 976 against 975, 2,099 against 2,101, 2,438 against 2,440 (the `c3_faithfulness_*` summaries against the `c8_perpick_*` records in `data/phaseC/c8/`). The Phase C STATUS describes re-runs as identical byte for byte. These two files show that at least a few answers changed between runs.
- 🔴 **Left-overs that can mislead.**
  - `c2_agent.py` still contains its own `GroundedAgentRanker` ([lines 297–310](../../scripts/c2_agent.py#L297-L310)). It fills the end of its list in an order that can change between runs. The evaluation uses the corrected one in `c5_rankers.py`.
  - The result still has a `rationale` field per pick. It is always empty.
  - [c1_smoke_reasoner.py](../../scripts/c1_smoke_reasoner.py) tests the abandoned one-long-list shape, including a free-text field, and its usage note names a different model (`Qwen/Qwen3-8B`).
  - [c3_faithfulness.json](../../data/phaseC/c3_faithfulness.json) (no exam name in the file name) is from the early 10-disease trial and shows 0.38. Do not quote it.
  - The stored start-up check dates from before the switch to xgrammar and the model server; it records a different filtering library (`lmfe`).
- 🔴 **Scripts are not where the documents say.** The Phase C STATUS and the usage notes inside several scripts refer to `phaseC/scripts/` and `phaseC/stretch/`. No `phaseC` folder exists; every script is in `scripts/`. The project's author confirms (2026-11-14) that the folder was never created and the Phase C scripts have always lived directly in `scripts/`, so it is the documents and comments that need correcting, not the files. The server script's own usage line points at a path that does not exist. (Related to M12 register item A4.)
- 🔴 **The server script sets the software image twice.** [Line 19](../../scripts/c1_serve_vllm_fp16.sh#L19) sets "latest" and [line 24](../../scripts/c1_serve_vllm_fp16.sh#L24) replaces it with the pinned fingerprint, so the pinned one is used. The script also reads a "guided backend" setting that it only prints.
- 🔴 **The documents disagree about the graphics card.** The Phase C STATUS and `c0_config.py` describe a 24 GB card; the Phase A STATUS names a machine type (`g6e.xlarge`) and the Phase D STATUS a card (`L40S`) with 48 GB. The repository cannot settle which was used for Phase C.
- ⚠ **Do not add a free-text field back to the answer shape (E-C4, failure C1-1).** It is the recorded cause of the cut-off answers.
- ⚠ **The server options changed under the project (E-C5).** A newer server version dropped the original option for schema enforcement, which is why the image is pinned and why the request uses `response_format`.
- ⚠ **Check that "no candidates" abstentions are real (OB-C6).** A retriever running on its fallback settings also returns nothing (M7, E-B8). The STATUS asks for one spot-check per exam; no record of it is in the repository.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "The repository cannot settle which was used for Phase C.". This has since been settled. The Phase C chat names no card, but the records of the neighbouring phases settle it: the project ran on one machine of type `g6e.xlarge`, whose graphics card is an NVIDIA L40S with about 46 GB of memory, so the Phase A and Phase D documents describe the same machine. The repository agrees: the README says the project was developed on an L40S-class card, and the stored Phase E start-up result records 46,068 MiB. The 24 GB wording is a leftover; no stored file shows a 24 GB card. Register row: [R-C-43](../reconciliation/register/C.md#r-c-43).

<!-- register-addition:end -->

### Where this is recorded

| Statement | ID | Document |
|---|---|---|
| One reasoner model behind one calling interface, two ways to run it | D-C1 | [Phase C STATUS](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| Citations restricted to retrieved path IDs by the schema | D-C3 | Phase C STATUS |
| No free-text field in the answer | D-C4, E-C4, C1-1 | Phase C STATUS |
| One drug per question | D-C5 | Phase C STATUS |
| Verifier: shared path-ID function, three checks | D-C6 | Phase C STATUS |
| Faithfulness measured on every disease, not a sample | D-C13, E-C7 | Phase C STATUS |
| Greedy decoding and fixed seed; every call logged | D-C14 | Phase C STATUS |
| Library changes during the build (model too new; filter library swapped) | E-C2, E-C3 | Phase C STATUS |
| Server options and the "thinking" preamble | E-C5 | Phase C STATUS |
| The 25% is declined picks, not fabrication | §C-2 | Phase C STATUS |
| The comparison system's 1.0 is by definition | §C-3 | Phase C STATUS |
| Spot-check the "no candidates" abstentions | OB-C6 | Phase C STATUS |
| One path-ID function, imported everywhere | D-B18 | [Phase B STATUS](../status/RETRACERX_PHASE_B_STATUS_COMPLETED.md) |
| Paths written disease-first; graph checks ignore direction | D-B19 | Phase B STATUS |
| Retrieval tools return shared objects; copy before changing | D-B21 | Phase B STATUS |
| Hallucination measure and its two parts | D-D24 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |

<!-- register-addition:start -->

### Corrections and additions from the reconciled register (added 4 December 2026)

This section was added after the module was written. Nothing above it has been removed or reworded. Where a statement above needed a correction, a note beginning "Correction added" stands directly below the paragraph, list or table that holds it. The source is the reconciled register in [docs/reconciliation/](../reconciliation/REGISTER.md): a list of 397 checked points, made by comparing the records of the chats in which the project was built with the code, the stored files and this walkthrough. Each point has an identifier such as R-A7-01, which links to the full entry and its evidence.

#### Statements in this module that are corrected

| Where | The module says | What is right | Register row |
|---|---|---|---|
| "How the code does it" | "and that each exam's KGE files are present" | The start-up check, c0_preflight.py, looks for the trained embedding model (KGE) and its settings file for all three exams, but only `random` and `disease_cold` are required. If the `drug_cold` files are missing or unreadable, the script records a warning and the overall result still says PASS. For each exam it also compares the name of the drug-treats-disease relation read from the settings file with a name typed into the script. | [R-C-39](../reconciliation/register/C.md#r-c-39) |
| Section 6 | "so both are judged by identical code" | Only the citation check is shared. The agent's faithful counts come from flags set inside the agent (a passing citation and `supported: true`). The no-graph system's picks go through a separate roll-up, `score_system` in the verifier file c3_verify.py, with an empty list of paths, where a passing citation alone would count. Its reported unsupported share of 1.0 and the gap (1 minus the agent's share) are then numbers written into the evaluation script c3_faithfulness_eval.py, not totals of that check. | [R-C-22](../reconciliation/register/C.md#r-c-22) |
| "Discrepancies and traps" | "The repository cannot settle which was used for Phase C." | The Phase C chat names no card, but the records of the neighbouring phases settle it: the project ran on one machine of type `g6e.xlarge`, whose graphics card is an NVIDIA L40S with about 46 GB of memory, so the Phase A and Phase D documents describe the same machine. The repository agrees: the README says the project was developed on an L40S-class card, and the stored Phase E start-up result records 46,068 MiB. The 24 GB wording is a leftover; no stored file shows a 24 GB card. | [R-C-43](../reconciliation/register/C.md#r-c-43) |

#### Points this module did not have

Each line is the title of a register entry that is still open, which means the problem is still in the repository or could not be ruled out without running the project. Three marks say where the point was first written down: ⚠ in the project's own STATUS documents; 💬 in the chat records; 🔴 nowhere, it was found while the register was being built. "Stops or misleads a re-run" means that someone rebuilding the project from a fresh copy would be halted, or would get a different result without being told.

**Belongs with section 1, "The agent is a fixed five-step sequence"**

- 💬 The simple diagram lists the embedding scorer among the agent's tools; the agent never calls it. ([R-E-60](../reconciliation/register/E.md#r-e-60))

**Belongs with section 3, "The reasoner and its two ways of being run"**

- 💬 The served model and the in-process model give different answers, although documents and comments call them numerically consistent. *Stops or misleads a re-run.* ([R-C-04](../reconciliation/register/C.md#r-c-04))
- 💬 The language model and the SapBERT linker are downloaded by name only, with no revision fixed. ([R-C-06](../reconciliation/register/C.md#r-c-06))
- 💬 The log of model calls stores the length of each question, not the question, and is not in the repository. ([R-C-38](../reconciliation/register/C.md#r-c-38))

**Belongs with section 6, "The verifier: three checks"**

- 💬 Two functions were written and are called by nothing: the verifier's retry loop and the rank-based score. ([R-C-21](../reconciliation/register/C.md#r-c-21))

**Belongs with section 7, "What was measured"**

- 💬 The status document's 'about 7,300 grounded citations verified' gives the number of drugs judged; the stored citations number 15,772. ([R-C-54](../reconciliation/register/C.md#r-c-54))

**Belongs with no single section**

- 💬 The agent's settings sit below the run-as-script block of the config file, and one smoke-test check cannot fail. ([R-C-14](../reconciliation/register/C.md#r-c-14))
- 💬 The agent judges only the first 10 of the 20 retrieved drugs; documents say it ranks its top-20 pool. ([R-C-15](../reconciliation/register/C.md#r-c-15))
- 💬 The Phase C status document stops at the end of step C8 and still announces the write-up as the next step. ([R-C-41](../reconciliation/register/C.md#r-c-41))
- 💬 The Phase C how-to guide that scripts and the status document refer to is not in the repository. ([R-C-44](../reconciliation/register/C.md#r-c-44))
- 💬 The start-up check counts a text-constraint library as present if it can be imported, whichever one is selected. ([R-C-45](../reconciliation/register/C.md#r-c-45))
- 💬 The agent's smoke test cites 233 candidates and 296 paths in its header; the agent is handed 20 drugs. ([R-C-46](../reconciliation/register/C.md#r-c-46))

<!-- register-addition:end -->

---
*Re-checked on 2026-11-14 against commit `57edc92`, the files under `data/` and `artifacts/`, and the four STATUS documents in `docs/status/`.*

---

<a id="m09"></a>

## M9 · Baselines, harness, calibration (C5–C8) — one scorer for every system, and what the confidence check really measures

<!-- register-addition:start -->

> **Added 4 December 2026.** This module has been compared with the reconciled register in [docs/reconciliation/](../reconciliation/REGISTER.md). 3 statements below carry a correction note directly underneath, and 6 further points are listed in the last section, "Corrections and additions from the reconciled register". The text written on 14 November 2026 is unchanged.

<!-- register-addition:end -->


### The short version

This module answers one question: **when the project says "the agent is no better and no worse than the baselines at finding new drug uses", how do we know the comparison was fair?**

The answer is that every system is scored by the same piece of code, on the same exam questions, against the same list of candidate drugs. Each system only supplies an ordered list of drugs per disease; it never touches the scoring. Four things follow from that design, and each is covered below:

- A fair comparison system exists for each claim: a chance-level shuffle, an embedding model, the retrieval step without the language model, and the language model without the graph.
- One early comparison was misleading, because systems that rank only a handful of drugs have the rest of the list filled in by identifier order. The project caught this and stopped using that comparison.
- A paired comparison, which looks at the same exam questions for two systems, shows no real difference between the agent and any baseline on genuinely new drug–disease pairs.
- The agent declines to answer for 2–6% of diseases, and its stated confidence tracks whether it vouched for a pick almost perfectly. That second number measures the agent agreeing with itself. It does not measure medical correctness.

Two marks are used for problems: ⚠ means the project's own STATUS documents already record it; 🔴 means this walkthrough found it and nothing else records it.

### Words used in this module

- **Pair**: one drug plus one disease.
- **Holdout / exam**: the approved drug–disease pairs set aside as test questions ([M4](#m04)). There are three exams, called splits: `random`, `drug_cold` and `disease_cold`.
- **Candidate list (the "whitelist")**: the 1,565 marketed drugs a system is allowed to propose.
- **Ranker**: any system wrapped so that, given a disease, it returns candidate drugs ordered best first.
- **Harness**: the shared scoring program, [d4_harness.py](../../scripts/d4_harness.py).
- **Rank**: the position of the correct drug in a system's ordered list. Rank 1 is the top.
- **Stratum A / B / C**: three groups of exam questions. A = "genuinely new" pairs the graph never held as a treatment edge. B = "circular" pairs the graph did hold before the answer key was removed. C = pairs whose drug cannot be reached in the graph at all, or is not on the candidate list.
- **`plus_true` and `whitelist`**: the two ways the candidate list is set up for scoring (explained in section 3).
- **Grounded / ungrounded**: with / without access to the knowledge graph.
- **Abstention**: the agent returning "I cannot answer this" instead of a list.
- **Faithful pick**: a drug the agent both vouched for and backed with at least one citation that checks out against the graph ([M8](#m08)).
- **Calibration**: whether a system's stated confidence matches how often it is right.
- **Bootstrap confidence interval**: a range for a result obtained by re-drawing the exam questions at random many times (worked example in section 5).

### 1. One scoring program; each system only hands over an ordered list

**What was done.** All scoring lives in one function, `evaluate()` in [d4_harness.py](../../scripts/d4_harness.py#L108-L162). A system takes part by providing a single method, `rank(disease, universe)`, which returns drug identifiers ordered best first. "Universe" is the set of drugs the harness allows for that exam.

**How.** For each exam, the harness itself:

1. Loads the exam questions and the 1,565 candidate drugs.
2. Decides which group (A, B or C) each question belongs to.
3. Asks the ranker once per disease for its ordered list.
4. Removes other drugs already known to treat that disease, so a correct-but-different answer does not push the target down (this is called filtered ranking; [M10](#m10) walks through it).
5. Reads off the rank of the correct drug and writes one row per exam question.

The output is one long table with the columns `ranker, split, candidate_mode, disease, drug, stratum, rank`, saved under [artifacts/d4_harness/](../../artifacts/d4_harness/). Every later analysis reads that table. No system has its own scoring code.

**Why this way.** If each system were scored by its own script, a small difference (a different candidate list, a different way of handling ties) could create or hide a gap between systems. With one scorer the comparison cannot drift, because a ranker has no access to the scoring.

**How Phase C plugged in without editing the harness.** The harness was written in Phase D, before the agent existed. It shipped with two working rankers (the embedding model and a random shuffle) and two placeholders that raise an error. Phase C did not edit the file. Instead, [c5_run.py](../../scripts/c5_run.py#L14-L20) imports the harness, replaces the placeholders in its lookup table with the real classes from [c5_rankers.py](../../scripts/c5_rankers.py), and calls the harness's own `main()`. The reason is the dependency direction: Phase C uses Phase D's scorer, so changing the scorer to suit Phase C would undo the guarantee that earlier results still reproduce.

**What was found.** The STATUS documents state that the embedding ranker run through the harness reproduces the earlier standalone evaluation exactly. I compared the two sets of committed per-question files. They agree on every row for `random` and `disease_cold`. For `drug_cold`, 13 of 916 rows differ by exactly one rank position, and no reported number changes at four decimal places. The cause is explained in [M10](#m10) (a known issue in the older script, fixed in the harness).

### 2. The five systems being compared

Each row is one ranker. The "what it isolates" column is why it exists.

| Name in files | What it is | What it isolates |
|---|---|---|
| `mock` | A random shuffle of the candidate list | The score you get by chance |
| `kge_rotate` | The embedding model from [M6](#m06): it learned a list of numbers for every node in the graph and scores how well a drug and a disease fit together | A standard graph-only method with no language model |
| `graph_rag` | The drugs found by graph retrieval ([M7](#m07)), in the order the retrieval ranker gave them. No language model. | What retrieval alone achieves |
| `grounded_agent` | The agent from [M8](#m08): retrieval plus the language model reasoning over the retrieved evidence | What the language model adds on top of retrieval |
| `ungrounded_llm` | The same language model asked for drug names with no graph at all | What the graph adds to the language model |

Details that matter when reading results:

- **`graph_rag` is the fair partner for the agent.** Both start from exactly the same retrieved drugs. Any difference between them is the effect of the language model re-ordering that list.
- **The agent's order** is: picks it vouched for and could cite, highest confidence first; then picks it did not vouch for; then the rest of the retrieved drugs in retrieval order ([c2_agent.py](../../scripts/c2_agent.py#L223-L234)). If the agent abstains, it returns an empty list and the harness scores every question for that disease as a miss.
- **The ungrounded model** is asked for up to 10 generic drug names ([c6_ungrounded.py](../../scripts/c6_ungrounded.py#L89-L111)). Each name is matched to the candidate list, first exactly and then by a fuzzy text match with a similarity threshold of 90 out of 100 ([c6_ungrounded.py](../../scripts/c6_ungrounded.py#L71-L86)). On average about 7 names per disease match a candidate drug.
- **A second ungrounded variant**, `run_ungrounded_pool`, shows the model the names of the retrieved drugs but not the evidence paths. It is used by the demo's side-by-side view ([M11](#m11)), not by the harness.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "It is used by the demo's side-by-side view". This is not right. The demo page never runs this variant. The web service behind the demo, e2_api.py, imports the function and calls it only when a request sets the baseline option to 'pool'. The option's default is 'free', which runs the first ungrounded variant, and neither the demo page (e4_ui.py) nor the service's own test script sends the option. No evaluation script calls the function either. Its only stored output is in the leftover 10-disease sample file c3_faithfulness.json. Register row: [R-C-29](../reconciliation/register/C.md#r-c-29).

<!-- register-addition:end -->

### 3. Filling the rest of the list, and the misleading comparison it caused

**The problem to solve.** The harness needs a position for the correct drug among roughly 1,565 candidates. The embedding model scores every candidate, so it always has one. The agent orders at most about 20 retrieved drugs. The ungrounded model orders about 7.

**What was done.** Every Phase C ranker finishes with a helper called `_cover` ([c5_rankers.py](../../scripts/c5_rankers.py#L31-L39)). It keeps the system's own ordering, then appends every remaining candidate sorted by identifier text. The sort is there for repeatability: without it, the leftover drugs would come out in whatever order the computer happened to store them, and ranks would change from run to run.

**The side effect.** If the correct drug was not among the handful a system ranked, its position is decided purely by how its identifier sorts. For example, the drug with identifier `CHEMBL977` sits near rank 1,470 to 1,511 for the agent, for `graph_rag` and for the ungrounded model alike, because that identifier sorts near the end. That position says nothing about any system's judgment.

**Why it caused a wrong conclusion.** An early comparison averaged a score over all reachable exam questions for the agent and for the embedding model. The embedding model looked clearly better. Reading the committed harness summaries, the gap on the score called MRR (defined in section 4) is 0.0905 against 0.0186 on `random` and 0.0570 against 0.0122 on `disease_cold`. But most of that gap comes from questions where the agent never ranked the correct drug and the filler order placed it somewhere arbitrary, while the embedding model had a real score for it. The comparison was measuring "ranked everything versus ranked 20", not "better versus worse".

**What the project does instead.** Two comparisons are treated as valid:

- **Agent against `graph_rag`.** Same retrieved drugs, same filler for the rest, so the filler cancels out.
- **Any system against any other on Stratum A only, as a paired comparison** (next section). On these questions almost nothing is ranked by anyone, and the result is "no difference".

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "On these questions almost nothing is ranked by anyone". This is true only in part. This holds for the agent, `graph_rag` and the ungrounded model, but not for the embedding model, which gives a real score to every candidate on all 93 Stratum A questions (31, 38 and 24 per exam). The agent has only 1 of those 93 correct drugs within its first 20 places; 5 have no rank because the agent abstained, and the other 87 take their rank from the alphabetical filler. The Stratum A comparison of the agent with the embedding model therefore still sets a real ranking against filler order. Register row: [R-C-16](../reconciliation/register/C.md#r-c-16).

<!-- register-addition:end -->

**A related point about the two candidate set-ups.** In `plus_true` scoring the correct drug is added to the 1,565 candidates, so the question is "can the system pick the right drug out of a line-up that is guaranteed to contain it?". In `whitelist` scoring only the fixed 1,565 are allowed, so a correct drug that is not on the list is an automatic miss. These are different questions and their scores are never averaged. [M10](#m10) covers them in detail.

### 4. The paired comparison

**The scores, with a small example.** Suppose three exam questions, and a system places the correct drugs at ranks 1, 4 and 200.

- **Hits at 10** is the share of questions where the correct drug is in the top 10. Here two of three, so 0.67.
- **Reciprocal rank** is 1 divided by the rank: 1.0, 0.25 and 0.005. A miss counts as 0.
- **Mean reciprocal rank (MRR)** is the average of those: (1.0 + 0.25 + 0.005) / 3 = 0.42. It rewards putting the correct drug near the top and barely distinguishes rank 200 from rank 1,000.

**What "paired" means.** Stratum A has only 38, 31 and 24 questions in the three exams. With so few, one lucky question moves a system's average a lot. A paired comparison removes that noise by comparing two systems question by question: for each question, take system A's reciprocal rank minus system B's. If the systems are equally good, those differences average to zero.

**What "discordant" means.** A question is discordant when one system gets a hit (correct drug in the top 1, 3 or 10) and the other does not. Discordant questions are the only ones that carry information about which system is better at hitting. If there are none, the two systems hit and missed on exactly the same questions.

**How the range is computed.** [c5_paired_delta.py](../../scripts/c5_paired_delta.py#L51-L63) re-draws the list of per-question differences 10,000 times (drawing with replacement, so some questions appear twice and some not at all), averages each re-draw, and reports the middle 95% of those averages. If that range contains zero, the data do not show a difference.

**What was found.** These are the nine rows of [paired_summary.csv](../../data/phaseC/paired/paired_summary.csv): agent minus baseline, Stratum A, `plus_true`. I re-ran `c5_paired_delta.py` on the committed per-question tables for all nine combinations and every value matched.

| Exam | Baseline | Questions | Agent MRR | Baseline MRR | Difference | 95% range | Discordant |
|---|---|---|---|---|---|---|---|
| disease_cold | embedding model | 31 | 0.0018 | 0.0036 | −0.0018 | −0.0048 to +0.0005 | 0 |
| disease_cold | graph_rag | 31 | 0.0018 | 0.0019 | −0.0001 | −0.0002 to 0.0000 | 0 |
| disease_cold | ungrounded | 31 | 0.0018 | 0.0020 | −0.0002 | −0.0003 to −0.0001 | 0 |
| random | embedding model | 38 | 0.0285 | 0.0282 | +0.0003 | −0.0287 to +0.0354 | 3 |
| random | graph_rag | 38 | 0.0285 | 0.0110 | +0.0175 | −0.0001 to +0.0526 | 1 |
| random | ungrounded | 38 | 0.0285 | 0.0287 | −0.0001 | −0.0002 to −0.0001 | 0 |
| drug_cold | embedding model | 24 | 0.0051 | 0.0111 | −0.0060 | −0.0184 to +0.0039 | 1 |
| drug_cold | graph_rag | 24 | 0.0051 | 0.0052 | −0.0001 | −0.0004 to 0.0000 | 0 |
| drug_cold | ungrounded | 24 | 0.0051 | 0.0082 | −0.0032 | −0.0088 to −0.0003 | 1 |

The "Discordant" column adds up discordant questions across the top-1, top-3 and top-10 checks, so one question can be counted up to three times.

**How to read it.**

- **Against the embedding model and against `graph_rag`, every range contains zero.** The agent is not distinguishable from either.
- **The +0.0175 on `random` against `graph_rag` is one question.** The agent placed valproic acid for epilepsy at rank 1; `graph_rag` had it at rank 3. (1 − 1/3) / 38 = 0.0175. Section "Discrepancies and traps" in [M10](#m10) explains why that particular pair is a doubtful member of the "genuinely new" group.
- **Two ungrounded rows have a range that excludes zero and no discordant questions.** This is not a real effect. Both systems missed every one of those questions. The correct drug sat in the filler section for both, a few places deeper for the agent because the agent puts about 10 to 20 of its own drugs ahead of the filler and the ungrounded model only about 7. A typical question has the correct drug at rank 526 for the agent and 515 for the ungrounded model. Every difference is tiny and has the same sign, so the range excludes zero, but neither system found anything.
- **The third ungrounded row (`drug_cold`) is different in kind.** Its difference is larger (−0.0032) and it has one discordant question: the ungrounded model put uridine for orotic aciduria at rank 9 and the agent missed it. One question is not evidence of a real advantage, but this row is not the "both missed everything" case.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "Both systems missed every one of those questions.". This is true only in part. This is true of the `disease_cold` row only. On `random`, the agent and the ungrounded model both placed the same correct drug, valproic acid for epilepsy, at rank 1. Because both hit the same question it is not discordant, and that one question supplies 0.0263 (1 divided by 38 questions) of each system's score of 0.0285 and 0.0287. On the other 37 `random` questions and all 31 `disease_cold` questions neither system has the correct drug in its first 20 places; those differences come from the filler. Register row: [R-C-30](../reconciliation/register/C.md#r-c-30).

<!-- register-addition:end -->

**Why the result argues against a bigger exam.** When two systems disagree on no questions, adding more questions of the same kind cannot produce a difference. The limit is that graph retrieval does not bring the correct drugs into the agent's view ([M7](#m07)), not the number of questions.

### 5. Abstention and the confidence check

[c8_calibration_eval.py](../../scripts/c8_calibration_eval.py) runs the agent on every disease in an exam and records, for every pick, the agent's confidence (a number from 0 to 1), whether it vouched for the pick (`supported`), and whether the pick was faithful.

**Abstention.** The agent declines for one of two reasons seen in these runs: graph retrieval returned no candidate drugs at all, or it reasoned over the candidates and vouched for none.

| Exam | Diseases | Declined | No candidates retrieved | Vouched for none |
|---|---|---|---|---|
| disease_cold | 134 | 3 (2.2%) | 3 | 0 |
| random | 295 | 17 (5.8%) | 11 | 6 |
| drug_cold | 353 | 21 (6.0%) | 13 | 8 |

Numbers are from the three [c8_calibration files](../../data/phaseC/c8/). The "no candidates" counts equal the number of diseases for which retrieval found nothing in Phase B.

**"Confident invention".** This is the code's name for a pick the agent vouched for that did not turn out faithful, meaning it claimed support but no citation checked out. The count is 0 in all three exams, across 7,304 picks.

**The confidence check.** The script asks: if you take one faithful pick and one unfaithful pick at random, how often does the faithful one have the higher confidence? That probability is called AUROC (area under the receiver operating characteristic curve). A value of 0.5 means confidence is no better than a coin flip at telling the two apart; 1.0 means it separates them perfectly.

| Exam | Picks | AUROC | Average confidence, faithful picks | Average confidence, unfaithful picks |
|---|---|---|---|---|
| disease_cold | 1,290 | 0.9924 | 0.756 | 0.101 |
| random | 2,733 | 0.9879 | 0.733 | 0.119 |
| drug_cold | 3,281 | 0.9900 | 0.737 | 0.116 |

Grouping picks by confidence gives the same picture. In `disease_cold`, none of the 254 picks with confidence below 0.2 is faithful, 71% of those between 0.4 and 0.6 are, and all of those at 0.6 or above are.

**Why this is not a measure of correctness.** A pick is faithful when the agent vouched for it and a citation checks out. Citations always check out, because the agent can only cite paths it was given ([M8](#m08)). So "faithful" reduces to "the agent vouched for it". I checked the three per-pick files: `supported` and `faithful` are identical on all 7,304 picks. The model writes its confidence in the same short answer as its vouch/decline decision. The 0.99 therefore says that when the agent declines to vouch it also reports low confidence. That is a useful, consistent decline signal. It says nothing about whether the drugs it vouched for actually treat the disease. The code states this caveat in its own output, and so do the report and the STATUS documents.

"Self-consistency" here names what is measured. It is not a sampling technique: the model produces one answer per pick, always choosing its most likely next word, with a fixed seed.

**The ungrounded side.** The script reports the ungrounded model's abstention rate as 0 and its share of unsupported picks as 1.0. The 1.0 is true by definition, since it has no graph paths to cite. Both figures are fixed values in the code rather than measurements; see the traps below.

### How the code does it

- **The lookup table of rankers** is the dictionary `RANKERS` in [d4_harness.py](../../scripts/d4_harness.py#L103-L104). `c5_run.py` changes three entries (`grounded_agent`, `ungrounded_llm`, `graph_rag`) before calling `main()`.
- **Output files.** Each run writes one summary per exam, `d4_<ranker>_<split>_<mode>.json`, and one per-question table for the whole run, `d4_perquery_<ranker>_<mode>.csv` ([d4_harness.py](../../scripts/d4_harness.py#L181-L189)). The embedding ranker's table is named `..._kge_...` while its rows say `kge_rotate`.
- **Caching.** The Phase C rankers remember results per disease within one run ([c5_rankers.py](../../scripts/c5_rankers.py#L26-L28)). The docstring says one agent run can serve both candidate set-ups. That holds inside one Python process; the command line takes one set-up per run, so in practice each set-up is its own run.
- **Scores for systems that do not produce one.** If a later analysis needs a numeric score from the agent, `graph_rag` or the ungrounded model, the convention is 1 divided by rank for all three ([c5_rankers.py](../../scripts/c5_rankers.py#L85-L90)). The agent's own confidence is not used, because the ungrounded model has no equivalent.
- **The faithfulness run** ([c3_faithfulness_eval.py](../../scripts/c3_faithfulness_eval.py)) covers every disease in an exam and computes only the share of unfaithful picks; it takes no part in ranking scores. Its results are in [M8](#m08).
- **Re-doing the confidence report without re-running the model.** `c8_calibration_eval.py --reaggregate` rebuilds the report from the saved per-pick file ([c8_calibration_eval.py](../../scripts/c8_calibration_eval.py#L196-L198)).
- **The AUROC in C8** is computed by hand with a rank-sum formula that averages tied values ([c8_calibration_eval.py](../../scripts/c8_calibration_eval.py#L67-L83)).

### Files to read, in order

1. [d4_harness.py](../../scripts/d4_harness.py): `evaluate()` and the two working rankers; note the two placeholders.
2. [c5_run.py](../../scripts/c5_run.py): 23 lines that show how Phase C plugs in.
3. [c5_rankers.py](../../scripts/c5_rankers.py): `_cover()` and the three ranker classes.
4. [c6_ungrounded.py](../../scripts/c6_ungrounded.py): the prompt, and how names become candidate drugs.
5. [c5_paired_delta.py](../../scripts/c5_paired_delta.py), then [paired_summary.csv](../../data/phaseC/paired/paired_summary.csv).
6. [c8_calibration_eval.py](../../scripts/c8_calibration_eval.py), then one of the [c8_calibration files](../../data/phaseC/c8/).

### Discrepancies and traps

- 🔴 **Nothing in the repository writes `paired_summary.csv`.** The README and the report quote it, and the deployment check [e0_preflight.py](../../scripts/e0_preflight.py#L163-L172) fails hard if it is missing. `c5_paired_delta.py` only prints to the screen, for one exam and one baseline per run. The file's contents are sound: running the script nine times on the committed tables reproduces every number. What is missing is the small wrapper that loops and saves. Anyone regenerating the per-question tables must re-type this file by hand. (M12 register item A1.)
- 🔴 **The two stages count "genuinely new" pairs differently.** Phase B reports 38, 33 and 26 such pairs (random, disease_cold, drug_cold); the harness reports 38, 31 and 24. Two rule differences explain it exactly. First, [b7_stratumA.py](../../scripts/b7_stratumA.py#L14) does not set aside pairs whose drug is unreachable, and the harness does: 1, 2 and 3 pairs. Second, the Phase B script treats a pair as already known if any removed drug–disease edge linked it, including off-label use; the harness looks at approved-indication edges only, which adds 1, 0 and 1 pairs. The matching 38 for `random` is a coincidence: the two sets differ by one pair each way. Quote the harness numbers. (M12 register item B5.)
- 🔴 **The abstention reasons are classified by matching words in a sentence.** [c8_calibration_eval.py](../../scripts/c8_calibration_eval.py#L56-L64) looks for phrases such as "no 2-hop" and "faithful mechanistic support" inside the free-text reason written by [c2_agent.py](../../scripts/c2_agent.py#L108-L109) (and [here](../../scripts/c2_agent.py#L166-L167)). Rewording a message in the agent silently changes the breakdown. The last test also matches any reason containing the word "link". (M12 register item C2.)
- 🔴 **Two of the ungrounded figures are constants, not measurements.** The abstention rate 0.0 and the unsupported share 1.0 are written directly into [c8_calibration_eval.py](../../scripts/c8_calibration_eval.py#L148-L155) and [c3_faithfulness_eval.py](../../scripts/c3_faithfulness_eval.py#L144). The saved per-disease files show 1, 4 and 7 diseases (disease_cold, random, drug_cold) where none of the ungrounded model's names matched a candidate drug, so it contributed no pick at all. "It always answers" is true of the text it generates, not of usable picks.
- 🔴 **The faithfulness run and the calibration run disagree by one or two picks.** [c3_faithfulness files](../../data/phaseC/) count 976, 2,099 and 2,438 faithful picks; the [c8 per-pick files](../../data/phaseC/c8/) count 975, 2,101 and 2,440, out of the same totals. Either the agent's output is not perfectly repeatable between two full runs, or the code changed between them; the repository does not say which. The STATUS documents describe agent replays as byte-identical.
- 🔴 **One pick per exam is counted in two confidence groups.** The group boundaries are built by adding 0.2 repeatedly, which makes the upper edge of the 0.4–0.6 group slightly larger than 0.6. A pick with confidence exactly 0.6 falls in both that group and the next ([c8_calibration_eval.py](../../scripts/c8_calibration_eval.py#L134-L139)). The group sizes therefore add up to one more than the number of picks. The effect on the reported shares is negligible.
- 🔴 **"Recovery is matched on InChIKey" is not in the code.** The Phase C STATUS says correct answers are matched on a chemical-structure key (InChIKey) because 28 of the 1,565 candidates use a different identifier style from the exam. The harness and the rankers compare node identifiers directly; the word "inchi" does not appear in any of them. I checked the consequence: no exam drug shares a structure key with any of those 28 candidates, so the results are unaffected.
- 🔴 **Unused look-alike classes with an unrepeatable filler order.** [c2_agent.py](../../scripts/c2_agent.py#L297-L310) and [c6_ungrounded.py](../../scripts/c6_ungrounded.py#L167-L179) each contain an older ranker class that appends the leftover drugs in storage order instead of sorted order. The harness run uses the classes in `c5_rankers.py`, which are correct. Importing the wrong class would give ranks that change between runs.
- 🔴 **A leftover 10-disease result file sits next to the real ones.** [c3_faithfulness.json](../../data/phaseC/c3_faithfulness.json) is from an early sample on `random` (unfaithful share 0.38). The full-exam files are the three named `c3_faithfulness_<split>_plus_true.json`.
- ⚠ **The per-question table's file name has no exam in it.** Running one exam at a time overwrites the previous exam's table. Run all three in one command. The committed `mock` table contains only `random`, which is consistent with this. (Phase C failure log C5-1; M12 register item C7.)
- ⚠ **Never compare the agent with the embedding model over all questions.** That is the filler-order effect from section 3. (Phase C erratum E-C8.)
- ⚠ **Check that "no candidates retrieved" is a real empty result.** The retrieval step has a known silent failure that also returns nothing ([M7](#m07)). The project lists a spot check as still to do. (Phase C open item OB-C6.)

All new 🔴 items above are listed in the [M12 register](#m12).

### Where this is recorded

| Statement | ID | Document |
|---|---|---|
| One scorer, many rankers; rankers only order drugs | D-D16 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| The per-question table is the shared input for all later analysis | D-D17 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| The harness file is left unchanged; Phase C plugs in from outside | D-C9 | [Phase C STATUS](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| Rankers order the list they are handed; leftover drugs appended in sorted order; abstention returns an empty list | D-C7 | [Phase C STATUS](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| `plus_true` = correct drug plus the 1,565; never averaged with `whitelist` | D-C8, D-D14 | [Phase C](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md), [Phase D](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| `graph_rag` is the fair same-list baseline | D-C12, D-D25 | [Phase C](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md), [Phase D](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| 1 divided by rank as the stand-in score | D-C11, D-D26 | [Phase C](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md), [Phase D](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| Mixed identifier styles; match on structure key | D-C10, E-C6 | [Phase C STATUS](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| The filler-order effect in the all-questions comparison | E-C8, §C-4 | [Phase C STATUS](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| Paired comparison is the test of record; results | D-D22 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| "Significant" rows with no discordant questions are not effects | §C-5 | [Phase C STATUS](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| Do not enlarge the exam | OB-C8, §C-8 | [Phase C STATUS](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| Faithfulness run covers the full exam and computes no ranking scores | D-C13, E-C7 | [Phase C STATUS](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| Fixed seed and most-likely-word decoding | D-C14 | [Phase C STATUS](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| Confidence check measures self-consistency | OB-C7, §C-6 | [Phase C STATUS](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| Per-question file overwritten when exams are run separately | C5-1 | [Phase C STATUS](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |

<!-- register-addition:start -->

### Corrections and additions from the reconciled register (added 4 December 2026)

This section was added after the module was written. Nothing above it has been removed or reworded. Where a statement above needed a correction, a note beginning "Correction added" stands directly below the paragraph, list or table that holds it. The source is the reconciled register in [docs/reconciliation/](../reconciliation/REGISTER.md): a list of 397 checked points, made by comparing the records of the chats in which the project was built with the code, the stored files and this walkthrough. Each point has an identifier such as R-A7-01, which links to the full entry and its evidence.

#### Statements in this module that are corrected

| Where | The module says | What is right | Register row |
|---|---|---|---|
| Section 4 | "Both systems missed every one of those questions." | This is true of the `disease_cold` row only. On `random`, the agent and the ungrounded model both placed the same correct drug, valproic acid for epilepsy, at rank 1. Because both hit the same question it is not discordant, and that one question supplies 0.0263 (1 divided by 38 questions) of each system's score of 0.0285 and 0.0287. On the other 37 `random` questions and all 31 `disease_cold` questions neither system has the correct drug in its first 20 places; those differences come from the filler. | [R-C-30](../reconciliation/register/C.md#r-c-30) |
| Section 3 | "On these questions almost nothing is ranked by anyone" | This holds for the agent, `graph_rag` and the ungrounded model, but not for the embedding model, which gives a real score to every candidate on all 93 Stratum A questions (31, 38 and 24 per exam). The agent has only 1 of those 93 correct drugs within its first 20 places; 5 have no rank because the agent abstained, and the other 87 take their rank from the alphabetical filler. The Stratum A comparison of the agent with the embedding model therefore still sets a real ranking against filler order. | [R-C-16](../reconciliation/register/C.md#r-c-16) |
| Section 2 | "It is used by the demo's side-by-side view" | The demo page never runs this variant. The web service behind the demo, e2_api.py, imports the function and calls it only when a request sets the baseline option to 'pool'. The option's default is 'free', which runs the first ungrounded variant, and neither the demo page (e4_ui.py) nor the service's own test script sends the option. No evaluation script calls the function either. Its only stored output is in the leftover 10-disease sample file c3_faithfulness.json. | [R-C-29](../reconciliation/register/C.md#r-c-29) |

#### Points this module did not have

Each line is the title of a register entry that is still open, which means the problem is still in the repository or could not be ruled out without running the project. Three marks say where the point was first written down: ⚠ in the project's own STATUS documents; 💬 in the chat records; 🔴 nowhere, it was found while the register was being built. "Stops or misleads a re-run" means that someone rebuilding the project from a fresh copy would be halted, or would get a different result without being told.

**Belongs with section 2, "The five systems being compared"**

- 💬 The second baseline (retrieved drugs, no paths) is in no evaluation; the demo service offers it only as an unused option. ([R-C-29](../reconciliation/register/C.md#r-c-29))
- 💬 The second baseline, offered by the demo service, can list one drug twice and puts no limit on the list's length. ([R-C-48](../reconciliation/register/C.md#r-c-48))

**Belongs with section 4, "The paired comparison"**

- 💬 The interval of a paired comparison depends on the order of rows in the per-question tables, although the seed is fixed. *Fixing it would change a reported figure.* ([R-C-52](../reconciliation/register/C.md#r-c-52))
- 💬 The paired-comparison script ends with a ready-made conclusion about the size of the test set, chosen by one yes-or-no test. ([R-C-50](../reconciliation/register/C.md#r-c-50))

**Belongs with no single section**

- 💬 A one-off inspection script the records list as chat text only is in the repository under another name. ([R-C-37](../reconciliation/register/C.md#r-c-37))
- 💬 Status document's harness row cites the early-stopping decision where the paired-test decision is meant. ([R-D-34](../reconciliation/register/D.md#r-d-34))

<!-- register-addition:end -->

---
*Re-checked on 2026-11-14 against commit `57edc92`, the files under `data/` and `artifacts/`, and the four STATUS documents in `docs/status/`.*

---

<a id="m10"></a>

## M10 · The evaluation matrix (D3–D8) — what the scores are, and what they do and do not show

<!-- register-addition:start -->

> **Added 4 December 2026.** This module has been compared with the reconciled register in [docs/reconciliation/](../reconciliation/REGISTER.md). 7 statements below carry a correction note directly underneath, and 8 further points are listed in the last section, "Corrections and additions from the reconciled register". The text written on 14 November 2026 is unchanged.

<!-- register-addition:end -->


### The short version

This module answers: **how well does each system find correct drug–disease pairs, and how sure can we be?**

- On the pairs that count as genuinely new, every system scores about what a random shuffle of the candidate drugs would score. No system is measurably better than another. This is the project's stated finding, not a hidden weakness: graph retrieval at two steps does not reach these drugs ([M7](#m07)), so nothing downstream can rank them.
- The embedding model also cannot tell approved drug–disease pairs from pairs that failed in clinical trials any better than a coin flip.
- The numbers are reported with ranges, in two separate candidate set-ups, for three exams, with the unanswerable questions counted separately. Most of this module is about reading those safeguards correctly.
- What does separate the systems is covered in [M8](#m08) and [M9](#m09): the agent's citations always check out, and it declines when it has nothing to support.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "No system is measurably better than another.". This is true only in part. Two stored comparisons do not fit this sentence. On `drug_cold` the ungrounded language model is ahead of the agent by 0.0032 in mean reciprocal rank over 24 questions; the range, −0.0088 to −0.0003, excludes zero, and one question is discordant (the ungrounded model has a top-10 answer that the agent lacks). On `random` the embedding model is ahead of the random shuffle by 0.0242 over 38 questions, range 0.0008 to 0.0591. Each rests on one or two questions and is weak evidence, but neither is a tie. Register rows: [R-E-47](../reconciliation/register/E.md#r-e-47), [R-D-38](../reconciliation/register/D.md#r-d-38).

<!-- register-addition:end -->

Two marks are used for problems: ⚠ means the project's own STATUS documents already record it; 🔴 means this walkthrough found it and nothing else records it.

### Words used in this module

- **Pair**: one drug plus one disease. A **positive** is an approved pair; a **negative** is a pair whose clinical trial was terminated, withdrawn or suspended.
- **Exam / split**: the positives set aside as test questions ([M4](#m04)). Three exams: `random`, `drug_cold` (every pair of a held-out drug) and `disease_cold` (every pair of a held-out disease; the headline exam).
- **Candidate list (the "whitelist")**: the 1,565 marketed drugs a system may propose.
- **Rank**: the position of the correct drug in a system's best-first list.
- **Hits at 10**: the share of questions where the correct drug is in the top 10.
- **Mean reciprocal rank (MRR)**: the average of 1 divided by rank.
- **Recall**: the share of correct answers a system finds.
- **Stratum A, B, C**: A = pairs the graph never held as a treatment edge ("genuinely new"); B = pairs it did hold before the answer key was removed ("circular"); C = pairs that cannot be answered at all.
- **`plus_true` / `whitelist`**: the two candidate set-ups (section 3).
- **Bootstrap confidence interval**: a range obtained by re-drawing the exam questions at random many times (section 5).
- **Paired comparison**: comparing two systems question by question. A question is **discordant** when one system gets a hit and the other does not.
- **AUROC, AUPRC**: two scores for telling positives from negatives (section 6).
- **Embedding model**: the graph-only baseline from [M6](#m06), named RotatE. It learns a list of numbers for every node and scores how well a drug and a disease fit.

### 1. How one exam question is scored

**What is done.** For each disease in an exam, a system produces a best-first list of drugs. For each correct drug of that disease, the scorer reads off the drug's position in the list.

**The filtering step.** A disease often has several approved drugs. Suppose disease X has three: P (the question being scored), and Q and R. A system's list starts Q, S, R, P. Read naively, P is at rank 4. But Q and R are correct answers too; they are simply not the answer to this question. Counting them against P would punish the system for being right. So before reading P's rank, the scorer removes every other drug known to treat X. The list becomes S, P, and P's rank is 2. This is called filtered ranking.

"Known to treat X" means two sets joined together: the approved-indication edges that were removed from the graph in Phase A, and this exam's other correct answers for X ([d3_evaluate_kge.py](../../scripts/d3_evaluate_kge.py#L149-L152), same logic in [d4_harness.py](../../scripts/d4_harness.py#L137-L139)).

**The scores.** Take three questions with correct drugs at ranks 1, 4 and 200.

- Hits at 10 = 2 of 3 = 0.67.
- Reciprocal ranks are 1.0, 0.25 and 0.005. MRR is their average, 0.42. A correct drug that never appears counts as 0.
- Each question has exactly one correct answer, so recall within the top 10 is the same number as Hits at 10.

**How the embedding model makes its list.** Given a disease, it scores every node in the graph as a possible "drug that treats this disease", sorts by score, and the list is then cut down to the allowed candidates ([d4_harness.py](../../scripts/d4_harness.py#L61-L71)).

**Where it lives.** [d3_evaluate_kge.py](../../scripts/d3_evaluate_kge.py) was the first version, for the embedding model only. [d4_harness.py](../../scripts/d4_harness.py) generalised it to any system and reuses the older file's helper functions, so there is one definition of each score.

### 2. Three groups of questions, and the bookkeeping check

Each exam question is put in a group, in this order ([d4_harness.py](../../scripts/d4_harness.py#L127-L131)):

1. **C, unreachable**: the drug has no connection to any disease in the filtered graph ([M4](#m04)). No system can find it. Counted, not scored.
2. **C, not a candidate** (only in the `whitelist` set-up): the drug is reachable but not among the 1,565.
3. **B, circular**: the pair was an approved-indication edge in the original graph.
4. **A, genuinely new**: everything else. This is the group the project treats as the real test.

Counts from the committed [harness summaries](../../artifacts/d4_harness/):

| Exam | Set-up | Questions | A | B | C unreachable (pairs / drugs) | C not a candidate | Best possible recall |
|---|---|---|---|---|---|---|---|
| random | plus_true | 732 | 38 | 672 | 22 / 20 | 0 | 0.970 |
| disease_cold | plus_true | 784 | 31 | 725 | 28 / 23 | 0 | 0.964 |
| drug_cold | plus_true | 916 | 24 | 860 | 32 / 16 | 0 | 0.965 |
| random | whitelist | 732 | 6 | 475 | 22 / 20 | 229 | 0.657 |
| disease_cold | whitelist | 784 | 4 | 503 | 28 / 23 | 249 | 0.647 |
| drug_cold | whitelist | 916 | 4 | 545 | 32 / 16 | 335 | 0.599 |

**The check.** In every row the groups add up to the number of questions. The scorer also compares the number of distinct unreachable drugs with the count measured in Phase A (20, 23 and 16) and records whether they agree. They do in all six rows.

**Why pairs and drugs are both shown.** Phase A counted unreachable drugs. An exam question is a pair, and one drug can appear in several questions: in `drug_cold`, 16 unreachable drugs account for 32 questions. An early version compared 32 with 16 and reported a failure that was only a unit mismatch.

**"Best possible recall"** is the share of questions that are answerable at all. In the `whitelist` set-up between a third and two fifths of all questions are lost before any system runs.

### 3. Two candidate set-ups, and why they are never averaged

- **`plus_true`** asks about capability. For each question the line-up is the 1,565 candidates plus that question's correct drug ([d4_harness.py](../../scripts/d4_harness.py#L135)). The question is: with the right answer guaranteed to be in the line-up, how high does the system place it?
- **`whitelist`** asks about a fixed product. The line-up is only the 1,565. If the correct drug is not one of them, the question is an automatic miss.

**Why two.** The original plan assumed every correct drug would be on the candidate list. Most are not, for the questions that matter most: of the genuinely new pairs, only 6 of 38, 4 of 31 and 4 of 24 have their drug on the list. The other 84%, 87% and 83% would be lost. `plus_true` keeps them so there is something to measure.

**Why never averaged.** The two set-ups score different sets of questions against different line-ups. The `whitelist` A group is the handful of pairs that happen to involve a listed drug. On `random` the embedding model's MRR there is 0.147, against 0.028 in `plus_true`. That is not a better result. It is six questions, and its range runs from 0.010 to 0.312.

**The rule that follows.** `whitelist` Stratum A results (4 to 6 questions) are never quoted as single numbers.

### 4. The result on genuinely new pairs

MRR for Stratum A in the `plus_true` set-up, with 95% ranges, read from [d7_percell_ci.csv](../../artifacts/d7_stats/d7_percell_ci.csv):

| System | disease_cold (31 questions) | random (38) | drug_cold (24) |
|---|---|---|---|
| Embedding model | 0.0036 (0.0015–0.0066) | 0.0282 (0.0045–0.0612) | 0.0111 (0.0028–0.0226) |
| Graph retrieval only (`graph_rag`) | 0.0019 (0.0013–0.0027) | 0.0110 (0.0019–0.0287) | 0.0052 (0.0025–0.0091) |
| Grounded agent | 0.0018 (0.0012–0.0026) | 0.0285 (0.0018–0.0814) | 0.0051 (0.0024–0.0095) |
| Ungrounded language model | 0.0020 (0.0013–0.0029) | 0.0287 (0.0020–0.0816) | 0.0082 (0.0027–0.0181) |
| Random shuffle (`mock`) | not in the repository | 0.0040 (0.0020–0.0068) | not in the repository |

Correct drugs placed in the top 10, as counts:

| System | disease_cold | random | drug_cold |
|---|---|---|---|
| Embedding model | 0 of 31 | 2 of 38 | 1 of 24 |
| `graph_rag` | 0 | 1 | 0 |
| Grounded agent | 0 | 1 | 0 |
| Ungrounded language model | 0 | 1 | 1 |
| Random shuffle | – | 0 | – |

**What "at chance" means here.** A drug dropped at a random position among about 1,566 candidates has an expected reciprocal rank of roughly 0.005. The measured shuffle scored 0.0040. Every `disease_cold` and `drug_cold` cell is in that neighbourhood. On the headline `disease_cold` exam no system places a single genuinely new drug in the top 10.

**Why three of the rows look so alike.** The agent, `graph_rag` and the ungrounded model each rank only a handful of drugs; the rest of the list is filled in by identifier order ([M9](#m09), section 3). On almost every Stratum A question the correct drug is in that filled-in part, so its position is the same arbitrary one for all three. The agent and `graph_rag` have the identical rank on every `disease_cold` and `drug_cold` question the agent answered.

**Why the agent and `graph_rag` always tie on top-10 counts.** The agent re-orders only the first 10 retrieved drugs. Which drugs are in the top 10 is therefore the same for both; only the order inside the top 10 can differ. MRR can see that; Hits at 10 cannot.

**The larger `random` numbers are one or two questions.** The agent's 0.0285 is a single pair at rank 1 (1/38 = 0.026) plus near-zero contributions. The same pair, valproic acid for epilepsy, is the only top-10 result for `graph_rag` and for the ungrounded model, and is one of the embedding model's two. See the first item under "Discrepancies and traps": this pair's place in Stratum A is doubtful.

**For context, the circular pairs (Stratum B).** These are not evidence of discovery, because the graph held each pair before the answer key was removed, but they show what each system is doing:

| System | disease_cold | random | drug_cold |
|---|---|---|---|
| Embedding model | 0.059 | 0.094 | 0.014 |
| `graph_rag` | 0.009 | 0.015 | 0.011 |
| Grounded agent | 0.013 | 0.018 | 0.013 |
| Ungrounded language model | 0.143 | 0.134 | 0.128 |

The ungrounded model scores highest. These are approved, well-documented uses, the kind of fact a language model can repeat from its training text; the STATUS documents describe this as recall of known indications, not discovery. The agent and `graph_rag` numbers are held down by the filled-in list and are not comparable with the embedding model's.

### 5. How sure can we be: ranges from re-drawing

**The idea, with an example.** Stratum A on `disease_cold` has 31 questions, so 31 reciprocal ranks. A different draw of 31 questions would have given a different average. To estimate how different, [d7_bootstrap_ci.py](../../scripts/d7_bootstrap_ci.py#L51-L67) draws 31 values from those 31 at random, allowing repeats, and averages them. It does this 2,000 times and reports the range holding the middle 95% of the averages. That range is the bootstrap confidence interval. Wide range, little certainty: the agent's `random` range of 0.0018 to 0.0814 spans a factor of 45.

**Two rules the project applies.**

- Re-draw the per-question values, not the final average. An average on its own carries no information about spread.
- Do not quote a result on 4 to 6 questions.

**Paired ranges.** To compare two systems, the same re-drawing is applied to the per-question difference between them. If the range contains zero, the data do not show a difference. [M9](#m09), section 4, has the full table of the agent against each baseline: every comparison with the embedding model and with `graph_rag` contains zero.

**Embedding model against random shuffle.** The one committed file, [d7_paired_kge_rotate_vs_mock.json](../../artifacts/d7_stats/d7_paired_kge_rotate_vs_mock.json), covers `random`: difference 0.0242, range 0.0008 to 0.0591. So on `random` the embedding model is slightly but measurably better than a shuffle. The Phase D STATUS reports the same for `drug_cold` and no difference for `disease_cold`; those two results are not in the repository.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "So on `random` the embedding model is slightly but measurably better than a shuffle.". This is true only in part. This result rests on the one stored shuffle, which cannot be repeated: the shuffle gives a different order each time it is run. The lower end of the range, 0.0008, is also smaller than the ±0.002 that this module gives, under "Discrepancies and traps", as the accuracy of range end-points. On `random` the stored files suggest an advantage of the embedding model over a shuffle; they do not establish it. Register rows: [R-D-38](../reconciliation/register/D.md#r-d-38), [R-D-26](../reconciliation/register/D.md#r-d-26).

<!-- register-addition:end -->

**A range that excludes zero is not always an effect.** In two comparisons of the agent with the ungrounded model, the range excludes zero while there is not one discordant question. Both systems missed everything; the correct drug simply sits a few filled-in positions deeper for one of them on every question. A consistent tiny offset produces a tight range. The check to apply: if two systems never disagree on a hit, there is no effect to report, whatever the range says.

### 6. Can the embedding model tell approved pairs from failed ones?

**What is done.** [d5b_auroc_kge.py](../../scripts/d5b_auroc_kge.py) gives the embedding model two piles for each exam: the held-out positives, and that exam's negatives (319 for `random`, 208 for `disease_cold`, 323 for `drug_cold`). The model scores every pair on "does this drug treat this disease". Unreachable positives are left out; no pair was dropped for being unknown to the model.

**AUROC.** Pick one positive and one negative at random. AUROC is the probability that the model gives the positive the higher score. 1.0 is perfect, 0.5 is a coin flip, below 0.5 is worse than a coin flip.

**AUPRC.** Sort all pairs by score and ask, going down the list, what share of those seen so far are positives; average that over the positions of the positives. Its chance level is not 0.5. It is the share of positives in the pile. If 78% of the pile are positives, random scores already give about 0.78. So AUPRC must always be read next to that share.

Values from the three [d5b files](../../artifacts/d5_discrimination/):

| Exam | Positives used | Count (pos / neg) | Share of positives | AUROC (95% range) | AUPRC (95% range) |
|---|---|---|---|---|---|
| random | A and B | 710 / 319 | 0.690 | 0.437 (0.398–0.476) | 0.651 (0.612–0.691) |
| random | A only | 38 / 319 | 0.106 | 0.447 (0.360–0.538) | 0.094 (0.067–0.143) |
| disease_cold | A and B | 756 / 208 | 0.784 | 0.477 (0.436–0.519) | 0.787 (0.753–0.821) |
| disease_cold | A only | 31 / 208 | 0.130 | 0.444 (0.333–0.556) | 0.183 (0.088–0.305) |
| drug_cold | A and B | 884 / 323 | 0.732 | 0.508 (0.473–0.545) | 0.743 (0.708–0.776) |
| drug_cold | A only | 24 / 323 | 0.069 | 0.540 (0.406–0.665) | 0.186 (0.063–0.354) |

**Reading it.** Five of the six AUROC ranges contain 0.5: no evidence the model separates the piles. The sixth, `random` with A and B, lies wholly below 0.5 (upper end 0.476), so there the model scores failed pairs slightly higher than approved ones. Either way the model has no useful ability to separate them. Every AUPRC range contains its share of positives, so there is no gain in precision either. This result is why the retrieval ranker gives the embedding score a low weight ([M7](#m07)).

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "so there the model scores failed pairs slightly higher than approved ones. Either way the model has no useful ability to separate them.". This is true only in part. On `random` this is not a clean test. Of that exam's 319 failed-trial pairs, 208 are among the 56,867 treatment facts the `random` model was trained on, so the model had been taught that they are treatments. That is a likely cause of the range below 0.5; the link has not been tested. For the two cold exams no failed pair was in the training data (0 of 208 and 0 of 323), although 138 and 217 of them were approved-indication edges of the original graph. Register rows: [R-D-31](../reconciliation/register/D.md#r-d-31), [R-D-29](../reconciliation/register/D.md#r-d-29).

<!-- register-addition:end -->

### 7. Where the misses are

The Phase D STATUS describes an error breakdown. The script that produces it, [d8_error_analysis.py](../../scripts/d8_error_analysis.py), was supplied by the project's author and added to `scripts/` on 2026-11-14; it had not been in the repository before. Its output files have never been stored. The table below is the Stratum A part, computed from the committed per-question tables (`plus_true`); a trial run of the script on the same tables, with its output sent to a scratch folder, gives the same numbers:

| System | Exam | Questions | In top 10 | Rank 11–50 | Rank 51–100 | Rank above 100 | Not ranked | Median rank |
|---|---|---|---|---|---|---|---|---|
| Embedding model | random | 38 | 2 | 3 | 2 | 31 | 0 | 508 |
| Embedding model | disease_cold | 31 | 0 | 2 | 0 | 29 | 0 | 610 |
| Embedding model | drug_cold | 24 | 1 | 2 | 0 | 21 | 0 | 420 |
| Grounded agent | random | 38 | 1 | 0 | 0 | 36 | 1 | 708 |
| Grounded agent | disease_cold | 31 | 0 | 0 | 0 | 29 | 2 | 732 |
| Grounded agent | drug_cold | 24 | 0 | 1 | 1 | 20 | 2 | 582 |
| Random shuffle | random | 38 | 0 | 2 | 2 | 34 | 0 | 671 |

The embedding model rows match the STATUS table exactly. Median rank is taken over the questions that received a rank.

**What it shows.**

- **Misses are deep, not near.** Most correct drugs sit beyond rank 100. Re-ordering the top 50 would change almost nothing. The systems lack signal about these pairs; they are not narrowly misjudging them.
- **The embedding model's median rank is better than the shuffle's on `random`** (508 against 671), in line with the small measured advantage in section 5.
- **"Not ranked" for the agent is abstention.** When the agent declines for a disease, every question for that disease is a miss ([M9](#m09), section 5).
- **Outside this table sit the unanswerable questions**: 22, 28 and 32 pairs with unreachable drugs. They are a property of the data, not a failure of any system.

### How the code does it

- **Per-question tables** in [artifacts/d4_harness/](../../artifacts/d4_harness/) are the single input for sections 4, 5 and 7. One file per system and set-up, with the exam as a column.
- **Ranges for every cell.** `d7_bootstrap_ci.py` reads all per-question tables, computes reciprocal rank and hit flags per question, and re-draws 2,000 times with seed 20260727 ([d7_bootstrap_ci.py](../../scripts/d7_bootstrap_ci.py#L34-L48)). It writes 300 rows to `d7_percell_ci.csv`: A, B and A-plus-B, four scores each, for every system, exam and set-up present.
- **Paired ranges** come from two tools. `d7_bootstrap_ci.py --paired A B` writes a JSON file (2,000 re-draws). [c5_paired_delta.py](../../scripts/c5_paired_delta.py) prints a fuller report including the discordant counts (10,000 re-draws). Their ranges differ in the fourth decimal place.
- **AUROC and AUPRC** use a 2,000 re-draw range with seed 0, the one place the project seed is not used ([d5b_auroc_kge.py](../../scripts/d5b_auroc_kge.py#L60-L72)).
- **Negatives** are read from each exam's own file under [data/holdout/splits/](../../data/holdout/splits/), never mixed across exams ([d5b_auroc_kge.py](../../scripts/d5b_auroc_kge.py#L35-L43)).
- **There is no script for the overall system-by-exam table.** The table in the Phase D STATUS (called D6 there) was put together by hand from what the Phase D scripts printed to the screen, as the project's author confirms (2026-11-14). Every number in it can also be found in stored files (the harness summaries, `d7_percell_ci.csv`, `paired_summary.csv` and the Phase C result files), but nothing checks the table against them. A script that builds the table from those files is on the fix list for the next iteration ([M12](#m12), item A2).

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "use a 2,000 re-draw range with seed 0, the one place the project seed is not used". This is true only in part. Seed 0 in the AUROC script is not the only departure from the project seed 20260727. The random-shuffle baseline in the scoring harness (`MockRanker` in `d4_harness.py`) is also built with seed 0, and the three embedding models were trained with seed 42, as module M6 says. The two tools that re-draw questions to make ranges, `d7_bootstrap_ci.py` and `c5_paired_delta.py`, do use 20260727.

<!-- register-addition:end -->

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "Every number in it can also be found in stored files". This is true only in part. Four of the table's five rows are in stored files: the embedding model, `graph_rag`, the grounded agent and the ungrounded language model agree to four decimal places with the stored table of ranges, `d7_percell_ci.csv`. The random-shuffle row is not. The STATUS table gives the shuffle 0.0037, 0.0033 and 0.0014 for `random`, `disease_cold` and `drug_cold`; the only stored shuffle result is for `random`, and it is 0.0040. Register rows: [R-D-45](../reconciliation/register/D.md#r-d-45), [R-D-26](../reconciliation/register/D.md#r-d-26).

<!-- register-addition:end -->

### Files to read, in order

1. [d3_evaluate_kge.py](../../scripts/d3_evaluate_kge.py): filtering, groups and the bookkeeping check in their simplest form.
2. [d4_harness.py](../../scripts/d4_harness.py): the same logic for any system.
3. One summary, for example [d4_kge_rotate_disease_cold_plus_true.json](../../artifacts/d4_harness/d4_kge_rotate_disease_cold_plus_true.json).
4. [d7_bootstrap_ci.py](../../scripts/d7_bootstrap_ci.py), then [d7_percell_ci.csv](../../artifacts/d7_stats/d7_percell_ci.csv).
5. [d5b_auroc_kge.py](../../scripts/d5b_auroc_kge.py), then [d5b_discrimination_disease_cold.json](../../artifacts/d5_discrimination/d5b_discrimination_disease_cold.json).
6. [check_holdout_negatives.py](../../scripts/check_holdout_negatives.py): the integrity check for the negatives.

### Discrepancies and traps

- 🔴 **Two pairs in the "genuinely new" group had a drug–disease edge in the original graph.** The harness calls a pair circular only if it was an *approved-indication* edge ([d3_evaluate_kge.py](../../scripts/d3_evaluate_kge.py#L84-L86)). Valproic acid for epilepsy (`random`) and phenobarbital for epilepsy (`drug_cold`) were recorded as *off-label use* edges, which Phase A also removed, so they land in Stratum A. Valproic acid for epilepsy is the only Stratum A pair the agent, `graph_rag` and the ungrounded model place in the top 10 on any exam, and it produces the +0.0175 difference between the agent and `graph_rag`. It also explains an apparent contradiction: Phase B reports that retrieval finds none of the genuinely new pairs, yet the agent has one top-10 result. Phase B's script counts off-label edges as already known; the harness does not. Checked by joining the per-question tables to [removed_edge_ids.csv](../../data/holdout/removed_edge_ids.csv).
- 🔴 **The error-breakdown script is now present, but its output has never been stored.** The Phase D STATUS and the README list `d8_error_analysis.py` and an `artifacts/d8_error/` folder holding three files. Neither appears in any commit. The author supplied the script on 2026-11-14 and it is now in [scripts/](../../scripts/d8_error_analysis.py), not yet committed. The folder and its three files are still absent, and no other file in the repository contains the script's output. The only stored trace of an earlier run is the table typed into the Phase D STATUS, which covers the embedding model on all three exams and the random shuffle on two. A trial run on the committed tables (output sent to a scratch folder, using a newer version of the data library than the pinned one) reproduced the three embedding-model rows and the unanswerable-pair counts exactly. The two shuffle rows in the STATUS cannot be reproduced, because the stored shuffle table holds the `random` exam only. (M12 register item A2.)
- 🔴 **The shuffle baseline is committed for one cell only.** The Phase D STATUS quotes shuffle results and embedding-versus-shuffle comparisons for all three exams. The repository holds only `random` in `plus_true`, and its MRR is 0.0040 where the STATUS says 0.0037. The shuffle is also not repeatable between runs: [MockRanker](../../scripts/d4_harness.py#L74-L80) fixes its random seed but shuffles a set of text identifiers, whose starting order changes each time Python starts unless the `PYTHONHASHSEED` setting is fixed. The docstring calls it a deterministic shuffle.
- 🔴 **Range end-points are not repeatable to the last digit.** The re-drawing uses a fixed seed, but the rows are first de-duplicated and grouped in a way that does not fix their order ([d7_bootstrap_ci.py](../../scripts/d7_bootstrap_ci.py#L42)). I recomputed the table twice in memory: all 300 averages matched the committed file, and 90 to 105 range end-points differed in the fourth decimal place. I used a newer version of the data library than the project pins. This explains why the Phase D STATUS gives 0.0050–0.0632 for a cell where the committed file and the report give 0.0045–0.0612. Treat end-points as accurate to about ±0.002.
- 🔴 **"Every AUROC range includes 0.5" is true for five of six, not six.** The README, the report and the Phase D STATUS all say every range includes 0.5. For `random` with A and B positives the committed range is 0.398 to 0.476, entirely below 0.5 (the STATUS's own table gives 0.400 to 0.475). The practical conclusion is unchanged, since scoring failed pairs above approved ones is not a useful skill, but the sentence as written is incorrect. Checked in [d5b_discrimination_random.json](../../artifacts/d5_discrimination/d5b_discrimination_random.json).
- 🔴 **The statement that Stratum A AUPRC is "at or below" the share of positives is wrong for two of three exams.** It appears in the Phase D STATUS and the report. The values are 0.183 against 0.130 (`disease_cold`) and 0.186 against 0.069 (`drug_cold`), both above. The ranges include the share of positives, so the conclusion (no demonstrated ability) stands; the wording does not.
- 🔴 **One "not a real effect" label is applied to a row it does not fit.** The STATUS documents mark all three agent-versus-ungrounded comparisons as tiny differences with no discordant questions. For `drug_cold` the committed file shows a difference of −0.0032 and one discordant question. The report's table omits this row and the `drug_cold` row for `graph_rag`. One question is still not evidence of an advantage.
- 🔴 **The agent-versus-`graph_rag` paired file is missing from `artifacts/d7_stats/`.** The numbers exist in `paired_summary.csv`. Running `d7_bootstrap_ci.py --paired grounded_agent graph_rag` would create the file. (M12 register item A2.)
- 🔴 **Old-format result files sit beside the current ones.** [artifacts/d3_eval/](../../artifacts/d3_eval/) contains `d3_metrics_<split>.json` files with no set-up in the name. They appear to come from the first run, before the pairs-versus-drugs fix: they use older field names and say `checksum_ok: false`. The current files end in `_plus_true` or `_whitelist`.
- 🔴 **A machine-flagged "significant" result on four questions.** [d7_paired_grounded_agent_vs_kge_rotate.json](../../artifacts/d7_stats/d7_paired_grounded_agent_vs_kge_rotate.json) marks `disease_cold` in the `whitelist` set-up as significant. It rests on 4 questions and falls under the do-not-quote rule.
- ⚠ **The older scorer leaks information between exams when several are run in one command.** [d3_evaluate_kge.py](../../scripts/d3_evaluate_kge.py#L116-L117) adds each exam's answers to a shared "known treatments" list and never resets it. The harness makes a fresh copy per exam ([d4_harness.py](../../scripts/d4_harness.py#L110)). The STATUS lists a confirmation re-run as still to do. The committed files already show the size of the effect: for `drug_cold`, 13 of 916 questions have a rank one place better in the older output than in the harness output, and no score changes at four decimal places. If you re-run the older script, run one exam per command. (Phase D erratum ED9; M12 register item C8.)
- ⚠ **Where the 319 and 323 negatives come from was recorded as unconfirmed.** [check_holdout_negatives.py](../../scripts/check_holdout_negatives.py) was written to settle it. It prints its findings and saves nothing, and no output is in the repository. I repeated its checks separately: all three files have the stated counts with no duplicates and no empty identifiers; no negative is also a positive; no disease identifier is an un-merged duplicate; every negative traces to a failed-trial pair in the source data; and each file's checksum matches [MANIFEST.json](../../data/holdout/MANIFEST.json). The Phase A STATUS also lists 319 and 323. This was my own check, not a run of the project's script. (Phase D erratum ED10-cand; M12 register item C8.)

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "Valproic acid for epilepsy is the only Stratum A pair the agent, `graph_rag` and the ungrounded model place in the top 10 on any exam". This is true only in part. Valproic acid for epilepsy is the only Stratum A pair that all three of these systems place in the top 10. The ungrounded language model alone has a second one: on `drug_cold` it places drug CHEMBL100259 for disease MONDO_0009797 (uridine for orotic aciduria, as module M9 names it) at rank 9, and neither the agent nor `graph_rag` has that pair in its top 10. This is the `drug_cold` count of 1 for the ungrounded model in the top-10 table of section 4.

<!-- register-addition:end -->

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "no negative is also a positive; no disease identifier is an un-merged duplicate". This is true only in part. The check compares each exam's negatives only with that exam's held-out positives, and none coincides. Many negatives are nevertheless approved treatments according to the graph: 208 of the 319 `random` negatives, 138 of the 208 `disease_cold` negatives and 217 of the 323 `drug_cold` negatives were approved-indication edges of the original graph before Phase A removed them. That is about two thirds in each exam, and on `random` those 208 were in the embedding model's training data. Register row: [R-D-31](../reconciliation/register/D.md#r-d-31).

<!-- register-addition:end -->

All new 🔴 items above are listed in the [M12 register](#m12).

### Where this is recorded

| Statement | ID | Document |
|---|---|---|
| Scoring is filtered, limited to candidates and split by group; Stratum A is primary | D-D12, D-D15 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| Unreachable group checked on distinct drugs, not pairs | D-D13, ED8, §C-D6 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| Two candidate set-ups, both reported, never averaged | D-D14, ED6, §C-D5 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| One scorer for all systems; per-question table shared | D-D16, D-D17 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| Negatives taken from each exam's frozen file | D-D18 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| AUROC is the signal; AUPRC read against the share of positives | D-D19, D-D20 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| Re-draw per-question values; never quote the 4-to-6-question cells | D-D21, §C-D8 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| Paired comparison as the test between systems | D-D22 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| Error breakdown: unanswerable versus ranking misses; other categories apply to the agent only | D-D23 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| System-by-exam table uses `plus_true` Stratum A | D-D25 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| Shared "known treatments" list carried between exams | ED9 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| Negative counts 319 and 323 unconfirmed | ED10-cand | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| Tiny differences with no discordant questions are not effects | §C-5 | [Phase C STATUS](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| Ungrounded results on known pairs are recall, not discovery | §C-3 | [Phase C STATUS](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| Negative counts per exam (319, 208, 323) | §4, A7 table | [Phase A STATUS](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |

<!-- register-addition:start -->

### Corrections and additions from the reconciled register (added 4 December 2026)

This section was added after the module was written. Nothing above it has been removed or reworded. Where a statement above needed a correction, a note beginning "Correction added" stands directly below the paragraph, list or table that holds it. The source is the reconciled register in [docs/reconciliation/](../reconciliation/REGISTER.md): a list of 397 checked points, made by comparing the records of the chats in which the project was built with the code, the stored files and this walkthrough. Each point has an identifier such as R-A7-01, which links to the full entry and its evidence.

#### Statements in this module that are corrected

| Where | The module says | What is right | Register row |
|---|---|---|---|
| "The short version" | "No system is measurably better than another." | Two stored comparisons do not fit this sentence. On `drug_cold` the ungrounded language model is ahead of the agent by 0.0032 in mean reciprocal rank over 24 questions; the range, −0.0088 to −0.0003, excludes zero, and one question is discordant (the ungrounded model has a top-10 answer that the agent lacks). On `random` the embedding model is ahead of the random shuffle by 0.0242 over 38 questions, range 0.0008 to 0.0591. Each rests on one or two questions and is weak evidence, but neither is a tie. | [R-E-47](../reconciliation/register/E.md#r-e-47), [R-D-38](../reconciliation/register/D.md#r-d-38) |
| Section 5 | "So on `random` the embedding model is slightly but measurably better than a shuffle." | This result rests on the one stored shuffle, which cannot be repeated: the shuffle gives a different order each time it is run. The lower end of the range, 0.0008, is also smaller than the ±0.002 that this module gives, under "Discrepancies and traps", as the accuracy of range end-points. On `random` the stored files suggest an advantage of the embedding model over a shuffle; they do not establish it. | [R-D-38](../reconciliation/register/D.md#r-d-38), [R-D-26](../reconciliation/register/D.md#r-d-26) |
| Section 6 | "so there the model scores failed pairs slightly higher than approved ones. Either way the model has no useful ability to separate them." | On `random` this is not a clean test. Of that exam's 319 failed-trial pairs, 208 are among the 56,867 treatment facts the `random` model was trained on, so the model had been taught that they are treatments. That is a likely cause of the range below 0.5; the link has not been tested. For the two cold exams no failed pair was in the training data (0 of 208 and 0 of 323), although 138 and 217 of them were approved-indication edges of the original graph. | [R-D-31](../reconciliation/register/D.md#r-d-31), [R-D-29](../reconciliation/register/D.md#r-d-29) |
| "How the code does it" | "use a 2,000 re-draw range with seed 0, the one place the project seed is not used" | Seed 0 in the AUROC script is not the only departure from the project seed 20260727. The random-shuffle baseline in the scoring harness (`MockRanker` in `d4_harness.py`) is also built with seed 0, and the three embedding models were trained with seed 42, as module M6 says. The two tools that re-draw questions to make ranges, `d7_bootstrap_ci.py` and `c5_paired_delta.py`, do use 20260727. | none |
| "How the code does it" | "Every number in it can also be found in stored files" | Four of the table's five rows are in stored files: the embedding model, `graph_rag`, the grounded agent and the ungrounded language model agree to four decimal places with the stored table of ranges, `d7_percell_ci.csv`. The random-shuffle row is not. The STATUS table gives the shuffle 0.0037, 0.0033 and 0.0014 for `random`, `disease_cold` and `drug_cold`; the only stored shuffle result is for `random`, and it is 0.0040. | [R-D-45](../reconciliation/register/D.md#r-d-45), [R-D-26](../reconciliation/register/D.md#r-d-26) |
| "Discrepancies and traps" | "Valproic acid for epilepsy is the only Stratum A pair the agent, `graph_rag` and the ungrounded model place in the top 10 on any exam" | Valproic acid for epilepsy is the only Stratum A pair that all three of these systems place in the top 10. The ungrounded language model alone has a second one: on `drug_cold` it places drug CHEMBL100259 for disease MONDO_0009797 (uridine for orotic aciduria, as module M9 names it) at rank 9, and neither the agent nor `graph_rag` has that pair in its top 10. This is the `drug_cold` count of 1 for the ungrounded model in the top-10 table of section 4. | none |
| "Discrepancies and traps" | "no negative is also a positive; no disease identifier is an un-merged duplicate" | The check compares each exam's negatives only with that exam's held-out positives, and none coincides. Many negatives are nevertheless approved treatments according to the graph: 208 of the 319 `random` negatives, 138 of the 208 `disease_cold` negatives and 217 of the 323 `drug_cold` negatives were approved-indication edges of the original graph before Phase A removed them. That is about two thirds in each exam, and on `random` those 208 were in the embedding model's training data. | [R-D-31](../reconciliation/register/D.md#r-d-31) |

#### Points this module did not have

Each line is the title of a register entry that is still open, which means the problem is still in the repository or could not be ruled out without running the project. Three marks say where the point was first written down: ⚠ in the project's own STATUS documents; 💬 in the chat records; 🔴 nowhere, it was found while the register was being built. "Stops or misleads a re-run" means that someone rebuilding the project from a fresh copy would be halted, or would get a different result without being told.

**Belongs with section 2, "Three groups of questions, and the bookkeeping check"**

- 💬 Status document's rule for spotting unreachable pairs (true drug not on the candidate list) is wrong. ([R-D-16](../reconciliation/register/D.md#r-d-16))
- 💬 Status document gives about 217 as the size of the primary group; 38, 31 and 24 were scored. ([R-D-23](../reconciliation/register/D.md#r-d-23))

**Belongs with section 3, "Two candidate set-ups, and why they are never averaged"**

- 💬 Status document says the capability mode was 'adopted' as the metric; the chat never decided it. ([R-D-25](../reconciliation/register/D.md#r-d-25))

**Belongs with section 6, "Can the embedding model tell approved pairs from failed ones?"**

- 💬 On the random split 208 of the 319 failed pairs were shown to the model as true treatments. *Fixing it would change a reported figure.* ([R-D-31](../reconciliation/register/D.md#r-d-31))

**Belongs with no single section**

- 💬 The harness's own two language-model rankers only raise an error; the working ones are in a Phase C script. *Stops or misleads a re-run.* ([R-D-28](../reconciliation/register/D.md#r-d-28))
- 🔴 The embedding model is 'kge' on the command line and in file names but 'kge_rotate' inside the tables. ([R-D-27](../reconciliation/register/D.md#r-d-27))
- 💬 Status document's harness row cites the early-stopping decision where the paired-test decision is meant. ([R-D-34](../reconciliation/register/D.md#r-d-34))
- 💬 Interval script restarts its random generator for every cell; the paired difference's sign follows the order typed. ([R-D-37](../reconciliation/register/D.md#r-d-37))

<!-- register-addition:end -->

---
*Re-checked on 2026-11-14 against commit `57edc92`, the files under `data/` and `artifacts/`, and the four STATUS documents in `docs/status/`.*

---

<a id="m11"></a>

## M11 · Serving and demo (Phase E) — how the system is started, checked, and shown to a person

<!-- register-addition:start -->

> **Added 4 December 2026.** This module has been compared with the reconciled register in [docs/reconciliation/](../reconciliation/REGISTER.md). 11 statements below carry a correction note directly underneath, and 9 further points are listed in the last section, "Corrections and additions from the reconciled register". The text written on 14 November 2026 is unchanged.

<!-- register-addition:end -->


### The short version

Phase E answers one question: how do you turn the pipeline from the earlier modules into something a person can open in a browser, type a disease into, and get an answer from?

The answer has three running pieces. Two of them are packaged services: a graph database that holds the knowledge graph, and a server that runs the language model. The third is a small application on the same machine that contains the agent from [M8](#m08), exposes it over a web address, and draws the results. Around those pieces sit two sets of automatic checks: one that runs before anything is started and one that runs after.

The application code and both sets of checks are in the repo and read as correct. The single script that is supposed to start everything, [e1_up.sh](../../scripts/e1_up.sh), cannot finish as committed because it depends on a file that was never added to the repo. A working start-up sequence exists and is built from other scripts; section 8 gives it step by step. Nothing in this module could be run in the environment where it was re-checked (no graphics card, no database, no model server), so every statement about behaviour comes from reading the code and the two saved check reports in [data/phaseE/](../../data/phaseE/).

This phase has more unrecorded problems than any other. There is also no Phase E STATUS document, so the only descriptions of this phase are the code itself, the `README.md`, and section 10 of the report.

### Words used in this module

- **Container**: a packaged program that runs in its own sealed box on a machine, with its own copy of everything it needs. Docker is the tool that runs containers.
- **Image**: the frozen package a container is started from. A **digest** is the fingerprint of one exact image; asking for an image by digest guarantees you get the same bytes every time.
- **Neo4j**: the graph database that stores the knowledge graph (see [M5](#m05)). **Bolt** is the connection protocol programs use to query it. **APOC** is an add-on library of extra database procedures that the retrieval step needs.
- **vLLM**: an open-source server program that loads a language model onto a graphics card and answers requests sent to it over the network.
- **GPU**: graphics card. Language models run on its memory. **FP16** means the model's numbers are stored at 16-bit precision, which for this model takes about 18 GB of GPU memory.
- **Port**: a numbered door on a machine through which one program talks to another. **localhost** (also written 127.0.0.1) means "this same machine".
- **API**: a set of web addresses a program answers on, so that other programs can ask it to do things. Each address is an **endpoint**.
- **Virtual environment (venv)**: a private folder of Python packages for one purpose, so that different parts of a project cannot disturb each other's package versions. A **lockfile** lists the exact version of every package in one.
- **Preflight**: a set of checks run before starting anything, to confirm that every needed file and tool is present.
- **Hard check / soft check**: the project's two severities. A failed hard check blocks progress (the script exits with an error). A failed soft check only prints a warning.
- **Environment variable**: a named setting held by the terminal session, which programs started from that session can read.
- **Graph id**: the exact identifier of a node in the graph, for example `MONDO_0005148` for type 2 diabetes.
- **Retrieval contract**: the fixed-format bundle the retrieval step returns for a disease: the candidate drugs and, for each, the evidence paths through the graph (see [M7](#m07)). Each path has a **path id**, a short fingerprint of its content.
- **Abstain**: the agent declining to answer rather than guessing.
- **Whitelist**: the fixed list of 1,565 marketed drugs the system is allowed to propose (see [M4](#m04)).
- **Grounded / ungrounded**: with access to the graph, or without it.

Two marks are used for problems: ⚠ means the project's own STATUS documents already record it; 🔴 means this walkthrough found it and it is recorded nowhere else.

### 1. What is running: two containers and one application

**What was done.** The system is split by how hard each piece is to install.

| Piece | Runs as | What it does | Reached at |
|---|---|---|---|
| Graph database (Neo4j) | container named `retracerx-neo4j` | Holds the leakage-filtered graph: the version with every drug–disease edge removed. Answers path queries. | port 7687 (queries), 7474 (browser view) |
| Model server (vLLM) | container named `retracerx-vllm` | Loads the language model `Qwen/Qwen3.5-9B` onto the GPU and answers text requests under the short name `reasoner`. | port 8000 |
| API | ordinary Python program on the machine | Contains the agent. Takes a disease, runs link, retrieve, reason, verify, and returns the result. | port 8080 |
| User interface | ordinary Python program on the machine | The web page a person uses. Talks only to the API. | port 8501 |

**Why it is split this way.** The database and the model server are the two pieces with fragile installation requirements (specific add-on versions, GPU drivers). Putting each in a container freezes those requirements. The API and the page are light, so they run directly on the machine from their own virtual environment, `.venv-serve`, and reach the containers through localhost ports. The comment at the top of [e0_bootstrap.sh](../../scripts/e0_bootstrap.sh#L4-L8) states this rule.

**One design point worth noticing.** The API is not a relay that forwards requests to an agent somewhere else. It imports the agent's code directly ([e2_api.py:37-39](../../scripts/e2_api.py#L37-L39)), so the API process *is* the agent. The page, by contrast, never imports the agent; it only sends web requests to the API ([e4_ui.py:9](../../scripts/e4_ui.py#L9)).

**All settings come from one file.** [e0_config.py](../../scripts/e0_config.py) holds the port numbers, the model name, the minimum GPU memory, the fixed random seed (20260727), and the locations of every file Phase E reads. Where it can, it looks values up instead of repeating them: the image digest, the model server's password and the served model name are each found by searching the text of the script that starts the model server ([e0_config.py:83-141](../../scripts/e0_config.py#L83-L141)), so that script stays the only place those values are written.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "so that script stays the only place those values are written". This is true only in part. Only the image digest is written in one place. The default key of the model server is written in four tracked files: the script that starts the model server (c1_serve_vllm_fp16.sh, line 21), the session script serve_env.sh (line 29), the agent's settings file c0_config.py (line 125) and README.md (line 100). The served model name is not found by the search: the start script passes it as a shell variable, which the search skips, so the Phase E settings file e0_config.py returns its own written default, `reasoner`. Register row: [R-E-11](../reconciliation/register/E.md#r-e-11).

<!-- register-addition:end -->

### 2. The first set of checks, before anything starts

**What was done.** [e0_preflight.py](../../scripts/e0_preflight.py) confirms that everything Phase E depends on exists, without starting or loading anything. It uses only Python's built-in modules, so it can run before the virtual environment has been built. It writes its results to [e0_preflight.json](../../data/phaseE/e0_preflight.json) and exits with an error if any hard check fails.

**Why.** The earlier phases each end in a script that refuses to continue on bad inputs. This applies the same habit to deployment: find the missing file now, with a clear message, not ten minutes into a model load.

**What it tests.** There are 43 individual checks. The table groups them by subject.

| Group | What is tested | If it fails |
|---|---|---|
| Retrieval contract | The contract document and its schema file exist, and the document mentions version 1.0 | blocks |
| Shared code | `b5_serialize.py` and `b6_tools.py` exist; a text search finds `def compute_path_id` and the four tool function names | blocks |
| Candidate list | The reachable whitelist file has an `inchi_key` column and exactly 1,565 rows | blocks |
| Per exam split (three splits) | The trained scoring model, its metadata file, and the held-out positives file exist | blocks |
| Database ingredients | `neo4j_env.sh`, the `neo4j/plugins` folder and the `neo4j/data` folder exist | blocks |
| APOC add-on | If the database container is running, a live query must return a version. If it is not running, an APOC file in the plugins folder passes; neither gives a warning only | blocks only when the container is up and the query fails |
| Model server | The start script exists and contains an image named by digest | blocks |
| GPU | `nvidia-smi` (the GPU status tool) exists and reports at least 22,000 MiB of total memory | blocks |
| Result files for a dashboard | `paired_summary.csv` exists; the faithfulness and calibration result files exist for all three splits. The per-cell confidence-interval file is optional if `paired_summary.csv` is present | blocks (the optional file warns) |
| Machine tools | Docker is installed (blocks). The `uv` package tool is installed, and the five ports are free (warn only) | mixed |

**What was found.** The saved run reports 43 checks, 0 hard failures and 4 warnings. Three warnings say ports 8000, 7687 and 7474 were in use, which only means the two containers were already running. The fourth says the per-cell confidence-interval file was not found.

**Two limits to keep in mind.** First, the "shared code" check looks for the text `def compute_path_id` in a file. It does not import or run the function, so it would pass on code that is present but broken. Second, the check for `paired_summary.csv` passes because that file is in the repo, but no script in the repo writes it (see [M9](#m09)); if the file were lost, the preflight would block and there would be nothing to regenerate it with.

### 3. Starting the two containers

**The intended way.** [e1_up.sh](../../scripts/e1_up.sh) is meant to start both containers with one command, wait until each responds, confirm the database holds the filtered graph, and then run the second set of checks. It does this by handing a file called `docker-compose.phaseE.yml` to Docker ([e1_up.sh:12](../../scripts/e1_up.sh#L12), [e1_up.sh:35](../../scripts/e1_up.sh#L35)). A compose file is a recipe listing several containers to start together.

**Why it does not work.** That compose file is not in the repo and never appears anywhere in the git history. The script stops with an error at that line. Section 8 explains what to use instead.

**The way that works.** Each container has its own script.

- **Model server.** [c1_serve_vllm_fp16.sh](../../scripts/c1_serve_vllm_fp16.sh#L27-L38) starts the `retracerx-vllm` container from the digest-named image. The settings that matter: the model is served under the name `reasoner`; numbers are forced to 16-bit precision; the longest allowed input plus output is 8,192 tokens (a token is a word fragment); the server may take 90% of the GPU's memory; the random seed is 20260727; and a password, `retracerx-local` unless you set another, is required on every request. The model files are read from the Hugging Face download folder on the machine, so the first start downloads about 18 GB.
- **Database.** [neo4j_env.sh](../../scripts/neo4j_env.sh) does not create the database container. It assumes one named `retracerx-neo4j` already exists from Phase A, starts it if it is stopped, waits up to about two minutes for it to answer, and then prints three facts: the APOC version, the number of relationship types (50 means the filtered graph), and a marker record that names the graph version. It prints warnings if these look wrong but never stops.
- **Both together.** [serve_env.sh](../../scripts/serve_env.sh) is the session set-up file for Phase E. It runs `neo4j_env.sh`, sets the environment variables the application needs, and waits for the model server to answer. It is meant to be loaded into the terminal with `source`, not executed, so the variables stay in your session.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "It assumes one named `retracerx-neo4j` already exists from Phase A". This is true only in part. The container the demo needs is not the one Phase A first made. That one had two folders attached, neo4j/data and neo4j/import. It was created again during Phase A's reachability step (A8), and again in Phase B from the stock image `neo4j:5-community` with a third folder, neo4j/plugins, which holds the APOC add-on. A container made from the Phase A description alone has no APOC, and the retrieval calls an APOC procedure. None of the three creating commands is in a script or a project document. Register rows: [R-A0-02](../reconciliation/register/A0.md#r-a0-02), [R-B-06](../reconciliation/register/B.md#r-b-06).

<!-- register-addition:end -->

### 4. The second set of checks, after start-up

**What was done.** [e1_healthcheck.py](../../scripts/e1_healthcheck.py) tests the running services. The file's own first line gives the aim: verify the stack is correct, not just up. It writes [e1_healthcheck.json](../../data/phaseE/e1_healthcheck.json).

| Check | What it proves | If it fails |
|---|---|---|
| A password for the model server was found | Requests will be accepted | warns |
| The server reports the model `Qwen/Qwen3.5-9B` | The right model is loaded. The server answers to the name `reasoner`, so the script reads a second field (`root`) that holds the original model name | blocks |
| A request for output in a fixed format returns valid output | Format-constrained generation works. The request asks for a tiny JSON object (JSON is a standard text format for structured data) | blocks |
| The reply contains no "Thinking Process" text | The model's visible reasoning preamble is switched off; with it on, the reply is not valid JSON | blocks |
| Two identical requests return identical text, character for character | Replies are repeatable, which the evaluation and the page's caching both rely on | blocks |
| The database answers a trivial query | The connection works | blocks |
| APOC returns a version | The add-on is loaded | blocks |
| A count of `DRG_DIS__INDICATION` edges returns 0 | This is the filtered graph. A non-zero count would mean the unfiltered graph, with the answer key still in it, is being served | blocks |
| GPU total memory is at least 22,000 MiB | The card is large enough | blocks |
| At least 14 GB of GPU memory is in use | The model is loaded | warns |
| At least 3.0 GB of GPU memory is free | There is room to work | blocks |

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "| A count of `DRG_DIS__INDICATION` edges returns 0 | This is the filtered graph.". This is true only in part. The check counts one relation type, DRG_DIS__INDICATION, which held 57,601 of the 79,949 relations that Phase A removed. The removal covered seven types: three between drugs and diseases, three between drugs and phenotypes (observable traits), and one between drugs and biological processes. The Phase A load checker a3_verify.py tests that all seven are empty; this healthcheck does not. A zero here shows that the unfiltered graph is not being served. It does not show that the other six types are absent. Register row: [R-E-21](../reconciliation/register/E.md#r-e-21).

<!-- register-addition:end -->

**What was found.** The saved run passed all 11. It reports a GPU with 45.0 GB in total, 39.6 GB in use and 5.3 GB free. Those numbers do not match the 24 GB card the script comments describe; see the discrepancy list.

**Why the leakage count is the important one.** Everything the project claims about honest evaluation depends on the drug–disease edges being absent ([M4](#m04)). The database folder can hold either version of the graph, and nothing about a running container shows which. This check asks the database directly, every time the stack is verified.

**A caution on the repeatability check.** The test request allows only one small object with one true/false field, so the format rules leave the model almost no freedom. Identical replies here show the settings are wired through; they are weak evidence about long replies. The separate claim that full agent runs repeat exactly comes from the Phase C STATUS document.

### 5. The API: four addresses

[e2_api.py](../../scripts/e2_api.py) is the service. It is written with FastAPI, a Python library for building APIs, and started with `uvicorn`, the program that runs such a service.

| Address | You send | You get back |
|---|---|---|
| `GET /health` | nothing | Whether the service is ready, which model back end it is using, the model name, and a list of warnings |
| `POST /link` | a disease name as text | The linker's answer: the matched graph id (or none), a score for the match, and a list of alternative matches |
| `POST /contract` | a disease name or graph id, and a split | The raw retrieval contract: up to 20 candidate drugs, each with its evidence paths, the plain-sentence version of each path, and the data sources behind each edge |
| `POST /repurpose` | a disease name or graph id, plus options | The agent's answer, in one of the shapes below |

The options for `/repurpose` are defined at [e2_api.py:92-100](../../scripts/e2_api.py#L92-L100): which split's scoring model to use (default `disease_cold`), a `mode` label (default `whitelist`), whether to use the graph (`grounded`, default yes), and, for the without-graph case, which of two variants to run.

**The possible answers from `/repurpose`.**

- **"Which disease did you mean?"** If the linker is not confident about the disease name, the service returns `needs_disambiguation` with the alternatives and does nothing else ([e2_api.py:172-175](../../scripts/e2_api.py#L172-L175)). It does not guess.
- **An abstention.** If the agent declined (no candidates were retrieved, or none had support it would vouch for), the answer carries `abstain: true` and the reason, passed through unchanged.
- **A list.** Otherwise the answer has `ranking`: up to 10 candidate drugs, each with a confidence number, whether the agent judged it supported, the path ids it cited, any cited ids that failed verification, and a combined `faithful` flag. The service adds each drug's name from the whitelist file.
- **Without the graph.** With `grounded: false` the model is simply asked to name drugs. The answer lists the names it proposed and those that could be matched to the whitelist, each with an empty citation list.

**How the service protects itself.**

- Each request runs in a background worker with a 180-second limit. If `/repurpose` exceeds it, the caller gets error 504 (the web code for "timed out").
- Every result is copied before it is returned ([e2_api.py:48-55](../../scripts/e2_api.py#L48-L55)). The retrieval tools keep their results in memory and hand out the same object each time; copying stops one request from altering what the next one sees.
- At start-up the service runs the agent once on type 2 diabetes so that the database connection and model connection are already open before the first real request. If that warm-up fails, the service still starts and lists the failure under warnings.
- There is no login and no permission system. The documented start command binds the service to 127.0.0.1, so only programs on the same machine can reach it.

### 6. The user interface: what a person sees

[e4_ui.py](../../scripts/e4_ui.py) builds the page with Streamlit, a Python library that turns a script into a web page. The sequence, top to bottom:

1. **A text box and a button.** You type a disease. The page sends it to `/link`.
2. **A disambiguation panel, when needed.** If the linker returned no confident match, the page shows up to eight alternatives as buttons under the heading "Which disease did you mean?" and waits for a click ([e4_ui.py:158-165](../../scripts/e4_ui.py#L158-L165)).
3. **Two requests for the chosen disease.** The page asks `/repurpose` for the agent's answer and `/contract` for the full evidence. It then builds a lookup from path id to path ([e4_ui.py:177-181](../../scripts/e4_ui.py#L177-L181)). This lookup is the whole trick of the display: the agent's answer contains only path ids, and the lookup turns each id back into the actual chain of graph edges.
4. **An abstention notice, when that is the answer.** If the agent abstained for the whole disease, the page shows the reason and stops. It is presented as a normal outcome, not an error.
5. **The candidate list.** Each drug gets a line with its confidence and one of three badges ([e4_ui.py:195-200](../../scripts/e4_ui.py#L195-L200)):
   - "verified citations": the agent judged the drug supported and at least one cited path checked out;
   - "abstained at pick": the agent did not vouch for this drug;
   - "fabricated citation caught": a cited path id failed verification. By design this should never appear, because the model can only choose from real ids ([M8](#m08)); the badge exists so that a failure would be visible.
6. **Evidence for each drug.** Opening a drug shows two panels side by side. On the left, the cited paths drawn as a small graph, with disease, gene and drug nodes in different colours (drawn with pyvis, a graph-drawing library). On the right, for each path: the plain-sentence version, the edges one per line, and the names of the data sources.
7. **A switch for the comparison.** Turning on "Show ungrounded baseline" asks the same question with `grounded: false` and lists the drugs the model named, each marked "0 citations". The page's own caption says this is the failure that grounding removes, not a fault in that baseline.

The page stores every reply it receives and reuses it for identical requests. That is safe only because replies are repeatable.

### 7. Which question the demo answers

The headline numbers in [M10](#m10) come from a test set-up called `plus_true`, in which the evaluation code adds the known correct drug to the candidate list and asks whether a system can rank it highly. The other set-up, `whitelist`, uses only the fixed list of 1,565 drugs.

A live demo has no known correct drug to add, so it can only ever be the fixed-list question: of the 1,565 drugs, which can be connected to this disease by a two-step path, and which of those will the agent vouch for?

The API has a `mode` option that accepts both names, and the page never sets it, so it takes the default `whitelist`. Reading the code shows the option changes nothing in the live service either way. The agent passes `mode` to the retrieval tool only if that tool accepts an argument of that name ([c2_agent.py:69-76](../../scripts/c2_agent.py#L69-L76)), and it does not ([b6_tools.py:60](../../scripts/b6_tools.py#L60)). The value is copied into the reply as a label and nothing else. Retrieval always ends on the 1,565-drug list.

The practical reading: a drug shown in the demo is "connected by cited evidence and vouched for by the agent". It is not a prediction that scored well in the evaluation, and the evaluation found that for new drug–disease pairs no system did better than chance.

### 8. Bringing it up today, step by step

None of this was run for this module. The sequence follows from reading the scripts.

**What must already exist and is not in the repo.** The repo holds code and small result files. These larger inputs are excluded from git and must be rebuilt by running the earlier phases or copied from the original machine:

| Needed | Used by | Produced by |
|---|---|---|
| `neo4j/data` (the filtered graph) and `neo4j/plugins` (the APOC file) | database container | Phase A, [M5](#m05) |
| A container named `retracerx-neo4j` | `neo4j_env.sh` | No script in the repo creates it. Its settings are described only in section 2 of the Phase A and Phase B STATUS documents |
| `data/canon/` (the cleaned node and edge tables) | evidence sources, disease names | Phase A, [M3](#m03) |
| The disease-name search index under `data/retrieval/` | linker | Phase B, [M7](#m07) |
| `artifacts/kge_rotate_<split>/trained_model.pkl` | candidate scoring | Phase D, [M6](#m06) |
| Model files for `Qwen/Qwen3.5-9B` (about 18 GB) | model server | downloaded on first start; needs a Hugging Face access token in `HF_TOKEN` |
| A Linux machine with Docker, an NVIDIA GPU reporting at least 22,000 MiB, and `uv` | everything | — |

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "`neo4j/data` (the filtered graph) and `neo4j/plugins` (the APOC file) | database container | Phase A, [M5](M05-database-physically.md)". This is true only in part. Only `neo4j/data` is written by a Phase A script (the load script a3_import.sh). The folder `neo4j/plugins` and the APOC add-on file in it (apoc-core.jar, version 5.26.28) were put in place by hand during Phase B, when the database container was created again with that folder attached. No script in the repository creates the folder or fetches the file, so re-running the earlier phases does not produce it. The Phase B STATUS document records that APOC version 5.26.2 crashed, so the version matters. The preflight fails hard without the folder. Register rows: [R-A0-02](../reconciliation/register/A0.md#r-a0-02), [R-B-06](../reconciliation/register/B.md#r-b-06).

<!-- register-addition:end -->

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "| The disease-name search index under `data/retrieval/` | linker | Phase B, [M7](M07-retrieval-and-contract.md) |". This is true only in part. The linker needs one more thing that is not in the repo: the text-embedding model SapBERT (`cambridgeltl/SapBERT-from-PubMedBERT-fulltext`). When a typed disease name matches no stored name exactly or approximately, the linker loads this model to search the index by meaning. Loading downloads it from Hugging Face unless the machine already holds it, as a machine that built the Phase B index does. This happens inside the API process at the first such request, so on a machine given a copied index that request needs network access.

<!-- register-addition:end -->

**The steps.**

| # | Command (from the repo root) | Works from the repo as committed? |
|---|---|---|
| 1 | `bash scripts/e0_bootstrap.sh` | Yes. Builds `.venv-serve`. Note that it rewrites `requirements-serve.lock` |
| 2 | `source .venv-serve/bin/activate` and `export PYTHONPATH="$PWD/scripts"` | Yes |
| 3 | `export HF_TOKEN=...` then `bash scripts/c1_serve_vllm_fp16.sh`; wait for "Application startup complete" in `docker logs -f retracerx-vllm` | Yes |
| 4 | `source scripts/serve_env.sh` | Yes, if the database container exists. Do step 3 first, or this waits two minutes for a model server that is not there |
| 5 | `python scripts/e0_preflight.py` | Yes. Expect port-in-use warnings, since the containers are now running |
| 6 | `bash scripts/e1_up.sh` | **No. Skip it.** Steps 3 and 4 replace it |
| 7 | `python scripts/e1_healthcheck.py` | Yes |
| 8 | `uvicorn e2_api:app --host 127.0.0.1 --port 8080` | Yes. Must be started from the repo root with step 2's `PYTHONPATH`, because the retrieval code opens its data files by paths relative to the current folder |
| 9 | `streamlit run scripts/e4_ui.py --server.port 8501` (second terminal) | Yes |
| 10 | `python scripts/e2_smoke_api.py` | Yes. Sends one request to each main address and reports pass or fail |
| 11 | `python scripts/e6_pick_demos.py ...` | **No, and not needed.** It was a one-off helper for preparing demo examples and was removed on purpose; see below |

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "Must be started from the repo root with step 2's `PYTHONPATH`, because the retrieval code opens its data files by paths relative to the current folder". This is true only in part. Step 8 must also run in the terminal where step 4 was sourced. Only the session script serve_env.sh sets REASONER_BACKEND to vllm; the agent's settings file c0_config.py otherwise defaults to transformers, and the API then loads the 18 GB model inside its own process instead of calling the model server. The API does not stop in that case: it starts, and /health lists a warning and names the back end in its `backend` field. The same script exports the model server's key and the database password that the agent reads. Register row: [R-C-03](../reconciliation/register/C.md#r-c-03).

<!-- register-addition:end -->

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "Yes. Sends one request to each main address and reports pass or fail". This is true only in part. The smoke script sends four requests to three of the API's four addresses: one to /health, one to /link and two to /repurpose (one grounded, one ungrounded). It never calls /contract, the address the page takes its evidence paths from. It prints pass or fail for each test and exits with an error if any failed. Steps 8 and 9 each keep their terminal busy, so this step needs a third terminal with the virtual environment activated.

<!-- register-addition:end -->

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "| 9 | `streamlit run scripts/e4_ui.py --server.port 8501` (second terminal) | Yes |". This is true only in part. A second terminal starts without the virtual environment, so run `source .venv-serve/bin/activate` there first, from the repo root; otherwise the `streamlit` command is not found. The page needs neither step 2's `PYTHONPATH` nor step 4's settings: it imports no project code and reaches the API at http://localhost:8080 unless the environment variable RETRACERX_API_BASE names another address.

<!-- register-addition:end -->

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "| 5 | `python scripts/e0_preflight.py` | Yes. Expect port-in-use warnings, since the containers are now running |". This is true only in part. Running this step replaces the stored preflight report data/phaseE/e0_preflight.json, and step 7 replaces the stored healthcheck report e1_healthcheck.json in the same folder. Each script writes its file on every run, whether the checks pass or fail. Both files are tracked in git and are the repository's only record of the run on the original machine (43 preflight checks with 4 warnings on a GPU of 46,068 MiB; 11 healthcheck checks passed). Copy the two files elsewhere first, or restore them afterwards from git.

<!-- register-addition:end -->

If the machine is remote, forward the two application ports to your own computer: `ssh -N -L 8080:localhost:8080 -L 8501:localhost:8501 <host>`, then open `http://localhost:8501`.

If the model server container is ever stopped, it is deleted (it is started with Docker's remove-on-stop option). Run step 3 again; `docker start` will not bring it back.

### How the code does it

- **Finding settings by text search.** [e0_config.py:83-97](../../scripts/e0_config.py#L83-L97) searches for the pattern `vllm/vllm-openai@sha256:` followed by 64 hexadecimal characters, first in any `vllm.env` file (none exists in the repo) and then in the model server's start script. The password and served name are found the same way ([e0_config.py:104-141](../../scripts/e0_config.py#L104-L141)). A value that is itself a shell variable, such as `"${SERVED}"`, is skipped and the default `reasoner` is used.
- **Recording a check.** Both check scripts use the same small function ([e0_preflight.py:29-32](../../scripts/e0_preflight.py#L29-L32)): store the name, pass or fail, severity and detail; print one line. At the end they count hard failures and exit with an error if there is at least one ([e0_preflight.py:202-217](../../scripts/e0_preflight.py#L202-L217)).
- **The format-constrained test request.** [e1_healthcheck.py:39-74](../../scripts/e1_healthcheck.py#L39-L74) sends temperature 0 (always pick the most likely next token), the fixed seed, a schema with one true/false field, and the switch that turns off the model's reasoning preamble. These are the same four settings the agent uses.
- **Dispatch in `/repurpose`.** [e2_api.py:155-207](../../scripts/e2_api.py#L155-L207): validate the options; link the disease once unless a graph id was supplied; call `run_agent`, `run_ungrounded_pool` or `run_ungrounded`; add drug names; attach timing and the option values under `_meta`.
- **What the agent hands back.** [c2_agent.py:193-246](../../scripts/c2_agent.py#L193-L246) builds `ranking` (the reasoned candidates, at most 10, in the order retrieval ranked them) and a separate `ranked_drug_ids` (faithful candidates first by confidence, then the rest). The page displays `ranking`.
- **Drawing the graph.** [e4_ui.py:69-99](../../scripts/e4_ui.py#L69-L99) guesses each node's kind from the start of its id and adds one arrow per edge in the order the path lists them, which runs from the disease to the drug.

### Files to read, in order

1. [e0_config.py](../../scripts/e0_config.py): the map of everything Phase E touches. Read it whole.
2. [e0_preflight.py](../../scripts/e0_preflight.py) and [e1_healthcheck.py](../../scripts/e1_healthcheck.py): the two sets of checks. Note which are hard and which soft.
3. [data/phaseE/e0_preflight.json](../../data/phaseE/e0_preflight.json) and [e1_healthcheck.json](../../data/phaseE/e1_healthcheck.json): what a passing run looks like.
4. [c1_serve_vllm_fp16.sh](../../scripts/c1_serve_vllm_fp16.sh), [neo4j_env.sh](../../scripts/neo4j_env.sh), [serve_env.sh](../../scripts/serve_env.sh): the start-up that works.
5. [e2_api.py](../../scripts/e2_api.py): `_call`, the `Req` options, and the `/repurpose` function.
6. [e4_ui.py](../../scripts/e4_ui.py): the path-id lookup and the badge function.
7. [e1_up.sh](../../scripts/e1_up.sh): read last, as a description of the intended one-command start.

### Discrepancies and traps

**Things that stop the documented start-up**

- 🔴 **`e1_up.sh` cannot finish.** The `README.md` and the script both name `scripts/docker-compose.phaseE.yml`. The file is absent and `git log --all` shows it was never committed; nor was any `vllm.env`. The script exits at [line 35](../../scripts/e1_up.sh#L35). The report's "one-command deployment" therefore does not hold for the repo as it stands. M12 register item A3: still true.
- 🔴 **The README still describes a demo picker and a dashboard that were deliberately dropped.** `README.md` lists `e6_pick_demos.py` with a worked command and `e5_dashboard.py` as optional. The project's author confirms (2026-11-14) that both absences are intended: the dashboard was judged unnecessary, and the demo picker was a one-off helper used to prepare the demo examples and then removed because it was not needed afterwards. `e6_pick_demos.py` was added in commit `c192ba9` and deleted in `3ad9e38`, and its output file was deleted in `63cd6ae`; both can still be read from history (`git show 3ad9e38^:scripts/e6_pick_demos.py`). `e5_dashboard.py` appears in no commit. Two things are left over from the dropped dashboard: the README entries, and the preflight, which still hard-requires the dashboard's input files. M12 register item A3.
- 🔴 **`e1_up.sh` prints wrong next steps.** Its closing message says to run `uvicorn api.main:app` and `streamlit run ui/app.py` ([lines 78-82](../../scripts/e1_up.sh#L78-L82)). Neither path exists. The real ones are `e2_api:app` and `scripts/e4_ui.py`.
- 🔴 **`e1_up.sh` waits for the model server without the password.** It polls `/v1/models` with no password ([line 61](../../scripts/e1_up.sh#L61)), while the server is started requiring one. `serve_env.sh` sends the password for the same poll ([line 33](../../scripts/serve_env.sh#L33)). If the server rejects unauthenticated requests to that address, as the vLLM documentation describes, the wait would run its full ten minutes and report failure against a healthy server. Not tested here.
- 🔴 **The large inputs and the database container are outside the repo.** `.gitignore` excludes the trained models, `data/canon/`, the search index and the database folders. This is deliberate: the project's author confirms (2026-11-14) that the cleaned graph and the trained models were too bulky to store on the remote Git host. The consequence is that they must be rebuilt from Phases A and D before the demo can start, and no document says so in one place. Separately, no script creates the `retracerx-neo4j` container. On a fresh copy of the repo the preflight would fail at least five hard checks before any GPU question arises. Checked with `git ls-files` and a search for `docker run` in `scripts/`.

**Settings that only work by coincidence**

- 🔴 **Two names for the database password.** `e0_config.py` reads `NEO4J_PASS` ([line 46](../../scripts/e0_config.py#L46)); `neo4j_env.sh`, the retriever and the verifier use `NEO4J_PASSWORD`; `e1_up.sh` writes the password `retracerx` literally. All agree only while the default is in use. Change the password through `NEO4J_PASSWORD` and the agent would connect while both Phase E check scripts fail. M12 register item C9: still true.
- 🔴 **`serve_env.sh` exports two variables the agent does not read, one with a wrong value.** It exports `VLLM_BASE` and `VLLM_SERVED_MODEL_NAME`. The agent's settings file reads `REASONER_BASE_URL` and `REASONER_SERVED_NAME` instead ([c0_config.py:123-124](../../scripts/c0_config.py#L123-L124)). Separately, the text search at [serve_env.sh:25](../../scripts/serve_env.sh#L25) picks up the literal characters `"${SERVED}"` from the start script, so that is what `VLLM_SERVED_MODEL_NAME` is set to, and what `/health` reports as the model name. Nothing breaks, because the defaults match the server. Confirmed by running the search line on its own.
- 🔴 **`docker start` cannot revive the model server.** The start script uses `--rm` ([line 27](../../scripts/c1_serve_vllm_fp16.sh#L27)), which deletes the container when it stops. `serve_env.sh` tries `docker start retracerx-vllm` first ([line 37](../../scripts/serve_env.sh#L37)); that can only fail, after which it prints the correct advice to re-run the start script. M12 register item C9: still true.
- ⚠ **Passwords are written in the scripts.** The database login `neo4j` / `retracerx` is recorded in the Phase A STATUS document; the model server password `retracerx-local` is in `README.md`. Both are acceptable only for a service reachable from localhost alone.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "that can only fail, after which it prints the correct advice to re-run the start script". This is true only in part. `docker start` fails only when no container of that name exists. If the container is running but the model is still loading, the command succeeds and changes nothing, so the session script prints no advice and waits up to two minutes. What holds in every case is that `docker start` can never bring back a stopped model server, because a stopped one has been deleted. Register row: [R-E-07](../reconciliation/register/E.md#r-e-07).

<!-- register-addition:end -->

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "Both are acceptable only for a service reachable from localhost alone.". This is true only in part. The scripts do not confine the model server to localhost. The start script c1_serve_vllm_fp16.sh publishes port 8000 with `-p 8000:8000` and names no address, which by Docker's default opens the port on every network address of the machine. The server, with its default key written in the README, is then reachable from other machines unless a firewall outside the repository blocks the port. Only the API's start command names 127.0.0.1. How the database container's ports were published is recorded in no script. Register row: [R-E-11](../reconciliation/register/E.md#r-e-11).

<!-- register-addition:end -->

**Things that will mislead a reader**

- 🔴 **The `mode` option does nothing in the live service.** See section 7. The `README.md` suggests running the demo picker with `--mode plus_true` as if it changed what the agent retrieves. Refines M12 register items C3 and C10.
- 🔴 **The page lists drugs in retrieval order, not the agent's order.** The page numbers the entries of `ranking`, which are in the order the retrieval ranker produced. The order the evaluation scored is `ranked_drug_ids`, with vouched-for drugs first. A drug shown at position 1 may carry the "abstained at pick" badge. Read from [c2_agent.py:193-246](../../scripts/c2_agent.py#L193-L246) and [e4_ui.py:202](../../scripts/e4_ui.py#L202).
- 🔴 **Disambiguation buttons would show ids, not names.** The page reads each alternative's `name` ([e4_ui.py:163](../../scripts/e4_ui.py#L163)); the linker supplies the name under the key `text` ([b2_link.py:159-161](../../scripts/b2_link.py#L159-L161)). Each button would read as the id twice. Read from the code, not observed.
- 🔴 **Only `MONDO` ids are drawn as diseases.** [e4_ui.py:69-73](../../scripts/e4_ui.py#L69-L73) colours a node as a disease only if its id starts with `MONDO`. Roughly half of the linkable disease nodes have `EFO` or other prefixes (counts in the Phase A STATUS document, section 4); these would be drawn grey and labelled with the raw id.
- 🔴 **Hardware statements disagree, and two GPU checks do not measure what their names say.** Script comments and the Phase C STATUS document describe a 24 GB card. The saved health check reports 45.0 GB in total with 39.6 GB in use, and the saved preflight reports 46,068 MiB; `README.md` says development used a larger card. The 39.6 GB is consistent with the server being allowed 90% of the card, not with 18 GB of model files, so "weights resident" and "free headroom" are really measuring that 90% setting. An inference, not tested: on a card of about 23,000 MiB the same setting would leave about 2.3 GB free, under the 3.0 GB hard limit.
- 🔴 **`neo4j_env.sh` warns; it does not enforce.** `README.md` says it "asserts APOC + the filtered variant (a leakage edge type must return 0)". The script counts relationship types and prints a warning if the count is not 50; it runs no leakage count and never stops ([lines 39-64](../../scripts/neo4j_env.sh#L39-L64)). The enforcing check is in `e1_healthcheck.py`.
- 🔴 **Stage labels collide with erratum numbers.** Comments in Phase E scripts cite "E1", "E3", "E5", "E1..E9". These are Phase E stage numbers from a how-to document that is not in the repo. They are unrelated to the Phase A errata that are also numbered E1 to E30. There are no scripts for stages E3, E5 or E7 to E9, and no Phase E STATUS document.

**Smaller items**

- 🔴 **The preflight checks code by text search** ([e0_preflight.py:51-58](../../scripts/e0_preflight.py#L51-L58)). A renamed function fails it; a broken one passes. M12 register item C10: still true.
- 🔴 **The preflight depends on a file nothing writes.** `paired_summary.csv` is a hard check ([line 172](../../scripts/e0_preflight.py#L172)). The file is present (9 rows of results), but a search of `scripts/` finds no code that writes it. M12 register item A1: still true; the check passes today.
- 🔴 **`e0_bootstrap.sh` writes the serve lockfile; it does not install from it.** The script installs the Phase C lockfile, adds nine packages without fixed versions, and then overwrites `requirements-serve.lock` ([lines 44-57](../../scripts/e0_bootstrap.sh#L44-L57)). Re-running it later can yield different versions. The committed serve lockfile already differs from the Phase C one on a data-reading package (`pyarrow` 24.0.0 against 25.0.0).
- 🔴 **Leftovers in the start script and the API.** In [c1_serve_vllm_fp16.sh](../../scripts/c1_serve_vllm_fp16.sh), `IMAGE` is set twice (the second, digest-named value wins), `BACKEND` is printed but never passed to the server, and the usage comment names a folder (`phaseC/stretch/S1_serving/`) and a companion script that are not in the repo. In `e2_api.py`, `WARM_TIMEOUT_S` is defined at [line 43](../../scripts/e2_api.py#L43) and never used. M12 register item C9: still true, with the correction that `BACKEND` is printed.
- 🔴 **The saved preflight report predates the current tree.** It says the per-cell confidence-interval file was not found; that file is now at `artifacts/d7_stats/d7_percell_ci.csv`. Its paths also show the repo folder was then named `retracerx`.

### Where this is recorded

There is no Phase E STATUS document, so nothing in this module has its own decision or erratum number. The entries below are the earlier-phase records that Phase E code relies on.

| Statement | ID | Document |
|---|---|---|
| Results from the retrieval tools are shared in memory and must be treated as read-only | D-B21 | [Phase B STATUS](../status/RETRACERX_PHASE_B_STATUS_COMPLETED.md) |
| A low-confidence disease match returns no graph id plus alternatives | D-B7 | [Phase B STATUS](../status/RETRACERX_PHASE_B_STATUS_COMPLETED.md) |
| APOC is installed in a folder shared with the machine, version 5.26.28 | D-B23, E-B5, E-B6 | [Phase B STATUS](../status/RETRACERX_PHASE_B_STATUS_COMPLETED.md) |
| One model, 16-bit precision, behind one interface; the demo uses the vLLM back end | D-C1, E-C9 | [Phase C STATUS](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| Fixed-format output needs `response_format` and the reasoning preamble switched off; the image is named by digest | E-C5 | [Phase C STATUS](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| Repeatable replies: always the most likely token, seed 20260727 | D-C14 | [Phase C STATUS](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| A compose file and `vllm.env` once existed under `stretch/S1_serving/` (named `docker-compose.phaseC.yml`) | section 5 | [Phase C STATUS](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| Database login, container name, and the rule never to change ownership of `neo4j/data` | section 2 | [Phase A STATUS](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| `plus_true` and `whitelist` answer different questions and are never averaged | D-D14 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| The two-container design and the two views of the demo | section 10 | report: `git show cf4ef46:ReTraceRx_Report.md` |

<!-- register-addition:start -->

### Corrections and additions from the reconciled register (added 4 December 2026)

This section was added after the module was written. Nothing above it has been removed or reworded. Where a statement above needed a correction, a note beginning "Correction added" stands directly below the paragraph, list or table that holds it. The source is the reconciled register in [docs/reconciliation/](../reconciliation/REGISTER.md): a list of 397 checked points, made by comparing the records of the chats in which the project was built with the code, the stored files and this walkthrough. Each point has an identifier such as R-A7-01, which links to the full entry and its evidence.

#### Statements in this module that are corrected

| Where | The module says | What is right | Register row |
|---|---|---|---|
| Section 8 | "Must be started from the repo root with step 2's `PYTHONPATH`, because the retrieval code opens its data files by paths relative to the current folder" | Step 8 must also run in the terminal where step 4 was sourced. Only the session script serve_env.sh sets REASONER_BACKEND to vllm; the agent's settings file c0_config.py otherwise defaults to transformers, and the API then loads the 18 GB model inside its own process instead of calling the model server. The API does not stop in that case: it starts, and /health lists a warning and names the back end in its `backend` field. The same script exports the model server's key and the database password that the agent reads. | [R-C-03](../reconciliation/register/C.md#r-c-03) |
| Section 8 | "`neo4j/data` (the filtered graph) and `neo4j/plugins` (the APOC file) \| database container \| Phase A, [M5](M05-database-physically.md)" | Only `neo4j/data` is written by a Phase A script (the load script a3_import.sh). The folder `neo4j/plugins` and the APOC add-on file in it (apoc-core.jar, version 5.26.28) were put in place by hand during Phase B, when the database container was created again with that folder attached. No script in the repository creates the folder or fetches the file, so re-running the earlier phases does not produce it. The Phase B STATUS document records that APOC version 5.26.2 crashed, so the version matters. The preflight fails hard without the folder. | [R-A0-02](../reconciliation/register/A0.md#r-a0-02), [R-B-06](../reconciliation/register/B.md#r-b-06) |
| Section 8 | "\| The disease-name search index under `data/retrieval/` \| linker \| Phase B, [M7](M07-retrieval-and-contract.md) \|" | The linker needs one more thing that is not in the repo: the text-embedding model SapBERT (`cambridgeltl/SapBERT-from-PubMedBERT-fulltext`). When a typed disease name matches no stored name exactly or approximately, the linker loads this model to search the index by meaning. Loading downloads it from Hugging Face unless the machine already holds it, as a machine that built the Phase B index does. This happens inside the API process at the first such request, so on a machine given a copied index that request needs network access. | none |
| Section 1 | "so that script stays the only place those values are written" | Only the image digest is written in one place. The default key of the model server is written in four tracked files: the script that starts the model server (c1_serve_vllm_fp16.sh, line 21), the session script serve_env.sh (line 29), the agent's settings file c0_config.py (line 125) and README.md (line 100). The served model name is not found by the search: the start script passes it as a shell variable, which the search skips, so the Phase E settings file e0_config.py returns its own written default, `reasoner`. | [R-E-11](../reconciliation/register/E.md#r-e-11) |
| Section 4 | "\| A count of `DRG_DIS__INDICATION` edges returns 0 \| This is the filtered graph." | The check counts one relation type, DRG_DIS__INDICATION, which held 57,601 of the 79,949 relations that Phase A removed. The removal covered seven types: three between drugs and diseases, three between drugs and phenotypes (observable traits), and one between drugs and biological processes. The Phase A load checker a3_verify.py tests that all seven are empty; this healthcheck does not. A zero here shows that the unfiltered graph is not being served. It does not show that the other six types are absent. | [R-E-21](../reconciliation/register/E.md#r-e-21) |
| Section 8 | "Yes. Sends one request to each main address and reports pass or fail" | The smoke script sends four requests to three of the API's four addresses: one to /health, one to /link and two to /repurpose (one grounded, one ungrounded). It never calls /contract, the address the page takes its evidence paths from. It prints pass or fail for each test and exits with an error if any failed. Steps 8 and 9 each keep their terminal busy, so this step needs a third terminal with the virtual environment activated. | none |
| Section 8 | "\| 9 \| `streamlit run scripts/e4_ui.py --server.port 8501` (second terminal) \| Yes \|" | A second terminal starts without the virtual environment, so run `source .venv-serve/bin/activate` there first, from the repo root; otherwise the `streamlit` command is not found. The page needs neither step 2's `PYTHONPATH` nor step 4's settings: it imports no project code and reaches the API at http://localhost:8080 unless the environment variable RETRACERX_API_BASE names another address. | none |
| Section 8 | "\| 5 \| `python scripts/e0_preflight.py` \| Yes. Expect port-in-use warnings, since the containers are now running \|" | Running this step replaces the stored preflight report data/phaseE/e0_preflight.json, and step 7 replaces the stored healthcheck report e1_healthcheck.json in the same folder. Each script writes its file on every run, whether the checks pass or fail. Both files are tracked in git and are the repository's only record of the run on the original machine (43 preflight checks with 4 warnings on a GPU of 46,068 MiB; 11 healthcheck checks passed). Copy the two files elsewhere first, or restore them afterwards from git. | none |
| "Discrepancies and traps" | "that can only fail, after which it prints the correct advice to re-run the start script" | `docker start` fails only when no container of that name exists. If the container is running but the model is still loading, the command succeeds and changes nothing, so the session script prints no advice and waits up to two minutes. What holds in every case is that `docker start` can never bring back a stopped model server, because a stopped one has been deleted. | [R-E-07](../reconciliation/register/E.md#r-e-07) |
| "Discrepancies and traps" | "Both are acceptable only for a service reachable from localhost alone." | The scripts do not confine the model server to localhost. The start script c1_serve_vllm_fp16.sh publishes port 8000 with `-p 8000:8000` and names no address, which by Docker's default opens the port on every network address of the machine. The server, with its default key written in the README, is then reachable from other machines unless a firewall outside the repository blocks the port. Only the API's start command names 127.0.0.1. How the database container's ports were published is recorded in no script. | [R-E-11](../reconciliation/register/E.md#r-e-11) |
| Section 3 | "It assumes one named `retracerx-neo4j` already exists from Phase A" | The container the demo needs is not the one Phase A first made. That one had two folders attached, neo4j/data and neo4j/import. It was created again during Phase A's reachability step (A8), and again in Phase B from the stock image `neo4j:5-community` with a third folder, neo4j/plugins, which holds the APOC add-on. A container made from the Phase A description alone has no APOC, and the retrieval calls an APOC procedure. None of the three creating commands is in a script or a project document. | [R-A0-02](../reconciliation/register/A0.md#r-a0-02), [R-B-06](../reconciliation/register/B.md#r-b-06) |

#### Points this module did not have

Each line is the title of a register entry that is still open, which means the problem is still in the repository or could not be ruled out without running the project. Three marks say where the point was first written down: ⚠ in the project's own STATUS documents; 💬 in the chat records; 🔴 nowhere, it was found while the register was being built. "Stops or misleads a re-run" means that someone rebuilding the project from a fresh copy would be halted, or would get a different result without being told.

**Belongs with section 4, "The second set of checks, after start-up"**

- 💬 The healthcheck's leak test looks at one relation type; the Phase A gate tests seven. ([R-E-21](../reconciliation/register/E.md#r-e-21))

**Belongs with section 5, "The API: four addresses"**

- 💬 The API warms up in a different mode from its default, and its warm-up time limit is never used. ([R-E-25](../reconciliation/register/E.md#r-e-25))

**Belongs with section 6, "The user interface: what a person sees"**

- 💬 The explorer asks for the evidence in a second call, which returns the same paths as the agent's. ([R-E-26](../reconciliation/register/E.md#r-e-26))
- 💬 The explorer labels every unsupported pick 'abstained at pick'. ([R-E-29](../reconciliation/register/E.md#r-e-29))
- 💬 The evidence graphs need the viewer's browser to reach an outside server. ([R-E-34](../reconciliation/register/E.md#r-e-34))

**Belongs with section 7, "Which question the demo answers"**

- ⚠ The Phase B caveat that the candidate list holds metabolites and hormones is not in the README. ([R-E-63](../reconciliation/register/E.md#r-e-63))

**Belongs with section 8, "Bringing it up today, step by step"**

- 💬 Unless REASONER_BACKEND=vllm is set by hand, every Phase C script loads the model inside the Python process. *Stops or misleads a re-run.* ([R-C-03](../reconciliation/register/C.md#r-c-03))
- 💬 The session script prints 'ready' even when its wait for the model server has timed out. ([R-E-08](../reconciliation/register/E.md#r-e-08))

**Belongs with no single section**

- 💬 The query that gave the nine demo diseases their names is in no script and was not shown run. ([R-E-66](../reconciliation/register/E.md#r-e-66))

<!-- register-addition:end -->

---
*Re-checked on 2026-11-14 against commit `57edc92`, the files under `data/` and `artifacts/`, and the four STATUS documents in `docs/status/`.*

---

<a id="m12"></a>

## M12 · Discrepancy register & extension map — what to trust, what to fix, what to build next

<!-- register-addition:start -->

> **Added 4 December 2026.** This module has been compared with the reconciled register in [docs/reconciliation/](../reconciliation/REGISTER.md). No statement below needed a correction, and the outcome is recorded in the last section, "Corrections and additions from the reconciled register". The text written on 14 November 2026 is unchanged.

<!-- register-addition:end -->


### The short version

This module answers two questions: what in this repository can you rely on, and what would you change first?

You can rely on anything a check script measured and stored: the counts in the files under `data/manifest/` and `data/holdout/`, the three exams, the per-question result tables, and the central guarantee that the agent cannot cite evidence that was not retrieved. Every one of those held up when this walkthrough re-read it.

You should not rely, without looking, on three kinds of thing. The first is files that documents mention but the repository does not contain. The second is sentences that summarise a result more strongly than the stored numbers allow. The third is code that quietly does something different from its own comment. This module lists every case found, in one place, sorted by how much damage it can do.

The planned next step for the project is to let the search follow three connections instead of two. The re-check found a limit on that plan that the project's notes do not state: the search only ever returns drugs from a fixed list of 1,565 candidates, and for 79 of the 93 test questions about genuinely new uses, the correct drug is not on that list. A longer search cannot find those 79, however good it is.

### Words used in this module

- **Register**: a numbered list of known problems, kept so that each one can be referred to by a short identifier.
- **Artifact**: a file that a script wrote as its output, such as a table of results or a record of counts.
- **STATUS documents**: the four per-phase completion records in [docs/status/](../status/), written by the project's author. They rank above the report and the README when sources disagree ([M0](#m00)).
- **Split**: one of the three exams built in [M4](#m04): `random`, `drug_cold` and `disease_cold`.
- **Pair**: one drug together with one disease.
- **Stratum A**: the test pairs that were *not* stored in the original graph as an approved-treatment connection. These are the only questions that test finding something new.
- **Whitelist**: the fixed list of 1,565 marketed drugs that the system is allowed to propose.
- **Hop**: one step along a connection in the graph. A two-hop path is disease, then gene, then drug.
- **`plus_true` and `whitelist` modes**: two ways of setting up each test question ([M10](#m10)). In `plus_true` the correct drug is added to the 1,565 candidates; in `whitelist` only the 1,565 are allowed.
- **Lockfile**: a file listing the exact version of every software package, so an environment can be rebuilt identically.
- **Preflight**: a script that checks everything is in place before the system is started.
- **Confidence interval**: a range that the true value plausibly lies in, given how few questions were asked.

### 1. How the register is organised

Each item has an identifier, a mark, a status and a home module.

**Marks.** ⚠ means the project's own STATUS documents already record the problem. 🔴 means this walkthrough found it and it is recorded nowhere else.

**Groups.** Group A holds missing pieces: things that stop you rebuilding or starting the system, or a safeguard that was built but never connected. Group B holds statements that would mislead a careful reader. Group C holds traps: code that works today but will fail quietly if you change something nearby.

**Status.** The first version of this walkthrough listed 21 items (A1–A5, B1–B5, C1–C11). Every one was re-checked on 2026-11-14. Their identifiers are unchanged so that older notes still point to the right place. "Still true" means the re-check confirmed it. "Changed" means part of the earlier description was wrong and is corrected here. "New" means the re-check found it.

**What the author has clarified.** On 2026-11-14 the project's author explained four absences that the files alone could not explain. They are deliberate, not accidents, and items A3, A4 and A6 are worded accordingly:

- A `phaseC/` folder was never created. The Phase C scripts have always lived directly in `scripts/`.
- The Phase E dashboard was judged unnecessary and dropped. The demo-picking script was used once to prepare the demo examples and then removed, because it was not needed afterwards.
- The cleaned graph and the trained models were too bulky to store on the remote Git host, so they were left out of version control.
- The blinded-plausibility step (C7), in which people would score the agent's suggestions without knowing which system produced them, was dropped. The agent's results with a two-hop search did not justify it.

The author also explained how one result was produced: the summary comparison table (D6) was put together by hand from what the Phase D scripts printed to the screen. The author also supplied the error-breakdown script (`d8_error_analysis.py`), which had not been in the repository; it was added to `scripts/` the same day. Item A2 is worded accordingly.

In each case what remains to correct is a document, comment or check that still assumes the other state of affairs.

Nothing in this register has been fixed. The walkthrough only describes.

### 2. Group A: missing pieces

| ID | Mark | What is wrong | Status | Details in |
|---|---|---|---|---|
| A1 | 🔴 | **No script writes the paired-comparison table.** [paired_summary.csv](../../data/phaseC/paired/paired_summary.csv) exists (9 rows) and the start-up check requires it ([e0_preflight.py:172](../../scripts/e0_preflight.py#L172)), but [c5_paired_delta.py](../../scripts/c5_paired_delta.py) only prints to the screen. Running that script nine times on the stored tables reproduces every value, so only a small loop-and-save wrapper is missing. | Changed: the file is present; only its producer is absent | [M9](#m09), [M11](#m11) |
| A2 | 🔴 | **The summary comparison table (D6) has no script, and the error breakdown (D8) has no stored output.** The D6 table was put together by hand from what the Phase D scripts printed to the screen (see section 1), so the table itself exists only in the Phase D STATUS document and nothing checks it against the stored files it summarises. A script that assembles it from those files is parked for the next iteration (see the fix list near the end of this module). For D8, the author supplied [d8_error_analysis.py](../../scripts/d8_error_analysis.py) on 2026-11-14 and it is now in `scripts/`, not yet committed; it had been in no commit before. Its three output files (`artifacts/d8_error/`) have never been stored, in the repository or its history, so the only trace of an earlier run is the table typed into the STATUS. A trial run on the stored per-question tables reproduces the embedding model's rows of that table exactly. The stored chance-level ("mock") results cover the `random` split only; the other two splits' mock numbers are in the STATUS alone and cannot be reproduced from stored files. | Changed: the D8 script is now present; its outputs are still absent | [M10](#m10) |
| A3 | 🔴 | **Phase E cannot be started with the script and README as written.** [e1_up.sh](../../scripts/e1_up.sh#L35) starts the containers through `docker-compose.phaseE.yml`, which appears in no commit, and its closing instructions name two paths that do not exist. The other two absent Phase E files are deliberate (see section 1): the dashboard `e5_dashboard.py` was dropped as unnecessary, and `e6_pick_demos.py` was a one-off helper, removed after use and still readable with `git show 3ad9e38^:scripts/e6_pick_demos.py`. What is left over from them is the README, which still lists both, and the start-up check, which still requires the dashboard's input files. | Changed: two of the three absences are deliberate; the compose file and the stale references remain | [M11](#m11) |
| A4 | 🔴 | **The Phase C STATUS describes a `phaseC/` folder that was never created, and lists files that are not here.** The folder is not a loss: the Phase C scripts have always lived directly in `scripts/` (see section 1). So the STATUS document's `phaseC/scripts/` paths, the `phaseC/...` paths in several script comments, and the location [e0_config.py](../../scripts/e0_config.py#L80) still looks in, all point at a layout that was never used. The blinded-plausibility scripts (C7) are absent on purpose: the step was dropped (see section 1), although the Phase C and Phase D STATUS documents still call it "deferred" with scripts "built and parked". The "stretch" material listed the same way is not in `scripts/` either. None of these files appears in the repository's history, so none can be recovered from it. | Changed: the folder was never created and C7 was dropped on purpose; the stretch files remain unexplained | [M2](#m02), [M8](#m08) |
| A5 | 🔴 | **Training the embedding model with the script's default settings does not reproduce the stored models.** [d2_train_kge.py](../../scripts/d2_train_kge.py#L129-L130) defaults to at most 50 passes over the data and 4,096 facts per step. The stored records show 300 and 8,192. A limit of 50 stops before the pass at which each stored model was at its best (60, 80 and 100). | Still true | [M6](#m06) |
| A6 | 🔴 | **A fresh copy of the repository must rebuild the large files before it can run any stage after A2 or start the demo, and nothing says so in one place.** Version control deliberately excludes the cleaned graph (`data/canon/`), the trained models (`*.pkl`), the text-matching index and the database's own files, because they were too bulky for the remote Git host (see section 1). The exclusion is not the problem; three things around it are. No script creates the database container. On a fresh copy the start-up check fails at least five required checks, and [b4_rank.py](../../scripts/b4_rank.py#L109-L113) ranks without the embedding score after printing only a warning. And rebuilding the models with the training script's defaults gives different models (item A5). The report's "one-command deployment" holds only once all of that is in place. | New | [M2](#m02), [M3](#m03), [M6](#m06), [M11](#m11) |
| A7 | 🔴 | **The lists of "never present this as new" are written but never read.** Phase A produces three exclusion lists (56,809 known treatments, 10,997 non-disease entries, 982 off-graph drugs). No retrieval, agent, scoring or serving script opens them. Nothing stops the running system from presenting an already-approved use as a finding. | New | [M4](#m04) |

### 3. Group B: statements that would mislead a careful reader

| ID | Mark | What is wrong | Status | Details in |
|---|---|---|---|---|
| B1 | 🔴 | **The README links a report that is not in the repository**, and the STATUS documents are not yet committed. The report can be read with `git show cf4ef46:ReTraceRx_Report.md`. The four STATUS documents were saved to [docs/status/](../status/) during this rewrite but are still untracked. | Changed: STATUS documents now present, uncommitted | [M0](#m00) |
| B2 | 🔴 | **The contract document is out of date in its example and in its main table.** [retrieval_contract_v1.md](../retrieval_contract_v1.md) gives ranking weights of 0.6/0.3/0.1 where the live settings are 0.2/0.4/0.4, uses connection names and identifier forms that do not occur in this graph, and lists drug-first paths where the code writes disease-first. The built-in defaults in [b4_rank.py](../../scripts/b4_rank.py#L36) match the out-of-date values and are used silently if the settings file is missing. The schema file also forbids an empty disease identifier, which the linker returns whenever it is unsure, and no script ever checks output against the schema, although the Phase B STATUS says one does. | Still true, and wider than first described | [M7](#m07) |
| B3 | 🔴 | **Comments say the path fingerprint ignores direction; it does not.** `compute_path_id` in [b5_serialize.py](../../scripts/b5_serialize.py#L38-L42) is a plain fingerprint of the path as written, in order. Only the separate spot-check against the database ignores direction. This will matter the day a second program produces paths. | Still true | [M8](#m08) |
| B4 | 🔴 | **Two README details.** "Reachable whitelist (1,565)" gives no unit; it is 1,565 drugs. The README says `torch 2.13.0+cu130` is pinned in the lockfiles; they say `torch==2.13.0`. | Still true | [M2](#m02), [M4](#m04) |
| B5 | 🔴 | **Stratum A has two sets of counts**: 38/31/24 pairs in the scoring tables and 38/33/26 in the retrieval report (`random`/`disease_cold`/`drug_cold`). The cause is now known. The retrieval script does not set aside pairs whose drug is cut off from every disease, and it treats any removed drug–disease connection as "already known", where the scorer counts only approved-treatment connections. The two 38s are different sets of pairs. | Still true, now explained | [M4](#m04), [M7](#m07) |
| B6 | 🔴 | **"Two-hop search finds no Stratum A answers, by definition" is stronger than the evidence.** The report, the README and the Phase B STATUS say a Stratum A drug shares no gene with its disease, so a two-hop search cannot reach it. The code never tests for a shared gene; it sorts pairs only by whether an approved-treatment connection existed. The zero rests on 13 pairs (the only Stratum A pairs whose drug is on the whitelist, under the retrieval script's counting). Under the scorer's own definition one Stratum A pair *is* retrieved: valproic acid for epilepsy, which the original graph held as an off-label use. That single pair is the agent's entire top-10 rate on the `random` split (1 of 38) and the whole of the one "hint" of an advantage over plain retrieval order. | New | [M1](#m01), [M4](#m04), [M10](#m10) |
| B7 | 🔴 | **Two summary sentences about the embedding model are not what the stored numbers say.** "Every interval includes 0.5" is false for one of six: on the `random` split, all reachable pairs, the interval is 0.398 to 0.476, which is *below* coin-flip. "Precision on Stratum A is at or below the share of positives" is wrong for two of three splits (0.183 against 0.130, and 0.186 against 0.069), although those intervals are wide enough to include the share. The README, the report and the Phase D STATUS all carry both sentences. | New | [M10](#m10) |
| B8 | 🔴 | **"614 pairs had conflicting trial outcomes and all were counted as positive" is wrong.** In the stored table, 371 of the 614 include an approval and are positives; 243 mix only failure outcomes and are negatives. The totals of 8,390 positives and 2,212 negatives are unaffected. | New | [M3](#m03) |
| B9 | 🔴 | **The report names the wrong matching keys.** It says drugs are matched on a chemical-structure key and diseases on MONDO identifiers. The code matches the answer key's drugs on DrugBank identifiers and its diseases on UMLS concept identifiers. The same passage describes "49%" as the share of test diseases present in the graph; it is the share of all diseases in the answer-key source. | New | [M3](#m03) |
| B10 | 🔴 | **Several Phase D STATUS statements have been overtaken by the files.** It says the `drug_cold` model data "was not built"; the folders exist. It says two best-training-pass numbers were not recorded; they are in `results.json`. It says the two cold models' end-of-training scores were computed on a small check set; the files show all three were computed on test questions. Its interval bounds for the true-versus-failed test differ slightly from the stored file, which the report matches. | New | [M6](#m06), [M10](#m10) |
| B11 | 🔴 | **Two stored runs of the agent disagree by one or two judgements per split**, against the claim that repeated runs are identical byte for byte: 976/2,099/2,438 faithful picks in one set of files and 975/2,101/2,440 in the other. Separately, the comparison model's "always answers" and "always unfaithful" figures are typed into the scripts, not measured; its own output shows 1, 4 and 7 diseases where it produced nothing usable. | New | [M8](#m08), [M9](#m09) |
| B12 | 🔴 | **More README statements that do not match the repository.** It says the session helper "asserts" that the filtered graph is loaded; [neo4j_env.sh](../../scripts/neo4j_env.sh#L40-L64) only prints a warning and continues. It says `data/` and `artifacts/` are not stored; 91 and 77 files are. It lists scripts for stages that have none. | New | [M2](#m02), [M5](#m05) |
| B13 | 🔴 | **The demo shows drugs in retrieval order, not in the agent's order.** [e4_ui.py](../../scripts/e4_ui.py#L202) reads the list that keeps the search's ordering; the ordering that was evaluated is a different field. Read from the code, not observed on a running page. | New | [M11](#m11) |
| B14 | 🔴 | **Hardware descriptions disagree.** Script comments and the Phase C STATUS speak of a 24 GB graphics card. The stored health check recorded a 45 GB card with 39.6 GB in use. No stored file shows a run on the smaller card. | New | [M2](#m02), [M11](#m11) |
| B15 | 🔴 | **Third-party source files are stored in the repository against the project's own note.** [data/sources/](../../data/sources/) holds two Broad Institute files and the full repoDB table. The Phase A STATUS says to ship a download script and not the files, and the README asks for a notice file that does not exist. Worth settling before the repository is shared more widely. | New | [M2](#m02) |
| B16 | 🔴 | **Left-over files that look current but are not.** [c3_faithfulness.json](../../data/phaseC/c3_faithfulness.json) is an early 10-disease sample. The `d3_metrics_<split>.json` files with no mode in the name are from before a counting fix and say `checksum_ok: false`. The stored preflight reports predate later changes. [a8_reachability_check.sh](../../scripts/a8_reachability_check.sh) is the abandoned slow method. | New | [M4](#m04), [M8](#m08), [M10](#m10), [M11](#m11) |
| B17 | 🔴 | **Smaller wording slips in the records.** The file of test drugs with no connections has 15 rows covering 13 drugs, not "13 rows". The "21 disease identifiers that map to two nodes" include one that maps to three. A list the Phase A STATUS says is in `a8_decisions.json` is not there. One paired result described as "no real difference" (`drug_cold`, agent against the comparison model) does have one differing question. The Phase E scripts label their steps E1 to E9, which collide with Phase A's erratum numbers. | New | [M3](#m03), [M4](#m04), [M5](#m05), [M10](#m10), [M11](#m11) |

### 4. Group C: traps to know about before you edit

| ID | Mark | What is wrong | Status | Details in |
|---|---|---|---|---|
| C1 | ⚠ | **A missing search-settings file does not stop the search.** Without [b3_metapath.json](../../data/retrieval/b3_metapath.json), [b3_retrieve.py](../../scripts/b3_retrieve.py#L50-L55) falls back to built-in placeholder connection names, a three-hop limit and a shorter time limit. The result is zero candidates and no error. A healthy start-up reports 27 connection types, not 9. Recorded as open item OB-3. | Still true | [M7](#m07) |
| C2 | 🔴 | **The reason for each abstention is found by searching for words in a message.** [c8_calibration_eval.py](../../scripts/c8_calibration_eval.py#L56-L64) looks for fragments of the text that [c2_agent.py](../../scripts/c2_agent.py#L109) writes. Rewording a message would silently move abstentions into the wrong category. | Still true | [M9](#m09) |
| C3 | 🔴 | **The `mode` setting never reaches the search.** The agent accepts it, but the search tool has no such option ([b6_tools.py](../../scripts/b6_tools.py#L60)), so the live system always works from the fixed 1,565-drug list whatever is requested. | Still true, and it applies to the whole live service | [M8](#m08), [M11](#m11) |
| C4 | 🔴 | **One Phase A check can never fail.** [a8_verify.py](../../scripts/a8_verify.py#L19) looks for names spelled with an underscore in a file that spells them with a hyphen. Removal of the answer key is really enforced by two other checks. | Still true | [M4](#m04), [M5](#m05) |
| C5 | 🔴 | **A name the project says must never be typed in is typed in.** [b4_rank.py](../../scripts/b4_rank.py#L118) sets the treatment-connection name directly and replaces it only if a record file is present. Two more scripts do the same. The conversion between the hyphen and underscore spellings is also written out separately in five scripts. | Still true | [M5](#m05) |
| C6 | 🔴 | **Three scripts exist in two versions and the name does not say which is current.** For the two A1 scripts, the file ending `_2` produced the stored outputs. For the A2 source-policy script it is the file *without* the suffix. | Still true, now settled with evidence | [M3](#m03) |
| C7 | ⚠ | **The per-question result file has no split in its name** ([d4_harness.py](../../scripts/d4_harness.py#L189)). Running one split at a time overwrites the previous one; run all three in one command. | Still true | [M9](#m09) |
| C8 | ⚠ | **Two open Phase D errata can now be closed by measurement.** For ED9 (a filter shared across splits in the older scorer), the stored tables differ from the newer scorer's on 13 of 916 `drug_cold` rows, each by one position, with no reported score changed. For ED10 (are the 319 and 323 negatives the intended files), the file fingerprints match the frozen manifest and the Phase A STATUS lists both counts. | Changed: both now have an answer | [M10](#m10) |
| C9 | 🔴 | **Small mismatches in the Phase E start-up scripts.** One file reads the database password from `NEO4J_PASS` while every other file uses `NEO4J_PASSWORD`. The start-up script's "is the model server ready" request sends no access key although the server is started with one. [serve_env.sh](../../scripts/serve_env.sh#L25) sets names the agent does not read, and one of its lines stores the literal text `${SERVED}` instead of the model name. It works only because the defaults happen to agree. | Still true, with additions | [M11](#m11) |
| C10 | 🔴 | **The start-up check inspects code by searching its text**, not by loading it, and the database and model-server passwords are written into the scripts. Only the database login is recorded in the STATUS documents. | Still true | [M11](#m11) |
| C11 | 🔴 | **One package is at a different version in the serving environment.** `pyarrow`, which reads the project's data files, is 25.0.0 in three lockfiles and 24.0.0 in the serving one. Item C12 is the cause. | Still true | [M2](#m02) |
| C12 | 🔴 | **The serving lockfile is overwritten by the script that should install from it.** [e0_bootstrap.sh](../../scripts/e0_bootstrap.sh#L44-L57) installs nine web packages with no versions and then writes the result over `requirements-serve.lock`. | New | [M2](#m02), [M11](#m11) |
| C13 | 🔴 | **The 500-path limit is applied before the whitelist filter.** In [b3_retrieve.py](../../scripts/b3_retrieve.py#L100-L109) the search stops after 500 paths to *any* drug and only then discards drugs that are not on the whitelist. For a disease with many gene links, whitelisted drugs can be cut off by the limit. The stored results are consistent with this happening; confirming it needs the database. | New | [M7](#m07) |
| C14 | 🔴 | **The known-treatments exclusion list is valid for one split only.** It leaves out only the `disease_cold` test pairs ([a7_leakage_holdout.py](../../scripts/a7_leakage_holdout.py#L277)). 574 of the 732 `random` positives and 698 of the 916 `drug_cold` positives are still on it, so applying it to those splits would forbid most of their correct answers. This matters as soon as item A7 is fixed. | New | [M4](#m04) |
| C15 | 🔴 | **Re-running one Phase B script would quietly flatten part of the ranking score.** [b3_discover_types.py](../../scripts/b3_discover_types.py#L25) looks for a counts file in the wrong folder. The stored output was repaired by hand; a re-run would leave the counts empty and give every connection the same rarity score, with only a warning. | New | [M7](#m07) |
| C16 | 🔴 | **Three soft spots in the checking code.** The checker accepts a citation if it belongs to any drug of the same disease ([c2_agent.py](../../scripts/c2_agent.py#L110)); only the output filter ties a citation to its own drug. The spot-check against the database covers the first five diseases in alphabetical order and reports success even if it could check nothing ([c3_verify.py](../../scripts/c3_verify.py#L154-L158)). When the linker is unsure, the agent takes the linker's best alternative if it scores 0.5 or more, without recording that it did. | New | [M8](#m08) |
| C17 | 🔴 | **A few results are not exactly repeatable.** The interval bounds in [d7_bootstrap_ci.py](../../scripts/d7_bootstrap_ci.py#L42) depend on an ordering that is not fixed; two recomputations agreed on every central value and differed in the fourth decimal of about a third of the bounds (observed with a newer library version than the pinned one). The chance-level ranker shuffles in an order that changes between runs. Two unused ranker classes fill the end of their lists in an unrepeatable order. Two scripts use seed 0, not the project seed. | New | [M2](#m02), [M9](#m09), [M10](#m10) |
| C18 | 🔴 | **Expected numbers typed into Phase A and D scripts, and stale comments.** Several checks compare against a number written in the script instead of one read from a record file (for example [a7_leakage_holdout.py](../../scripts/a7_leakage_holdout.py#L83-L86)), which is the habit the project's own notes warn against. One script is called with an option it does not accept (`a6_ratify_drug_collapse.py` calling `a4_candidate_universe.py`). Two of the four checks named for the embedding model's data are printed, not enforced. | New | [M3](#m03), [M4](#m04), [M6](#m06) |
| C19 | 🔴 | **Small defects in the demo page and helpers, read from the code.** The "did you mean" buttons would show identifiers, not names. Only identifiers beginning `MONDO` are drawn as diseases. One comparison on four questions is flagged "significant" in a stored file. A confidence of exactly 0.6 is counted in two bins. The session helper's advice for a missing database plug-in differs from the set-up the STATUS records as working. | New | [M5](#m05), [M9](#m09), [M10](#m10), [M11](#m11) |

### 5. What the re-check corrected in the earlier walkthrough

The first version of this walkthrough contained errors of its own. They are listed here so that anyone holding the old files (now in [archive-v1/](archive-v1/)) knows what changed.

- **How Stratum A is defined.** The old text said a Stratum A pair is "defined" by the drug sharing no gene with the disease. The code defines it only by the absence of a stored approved-treatment connection (item B6).
- **Drugs and pairs.** The old M6 called 20/16/23 "pairs". They are drugs cut off from every disease, for `random`/`drug_cold`/`disease_cold`. The matching pair counts are 22/32/28.
- **Where the swapped ceiling order came from.** The old M4 blamed a how-to document. The Phase A STATUS itself writes "23/16/20" with no labels in four places, in the order `disease_cold`, `drug_cold`, `random`; the mislabelling came later.
- **What is missing by accident and what by choice.** The old A3 treated three absent Phase E files alike. Two were dropped on purpose (the dashboard, and the one-off demo picker, which is still readable from history); only the compose file is unexplained. The old A4 described a lost `phaseC/` folder and suggested recovering the C7 files from history; the folder was never created, and the C7 step was dropped, so its files were never committed.
- **A1.** The old wording implied the paired-comparison table was absent. It is present; its producer is not.
- **Matching on chemical keys.** The old M9 repeated the Phase C STATUS statement that results are matched on a chemical-structure key. No scoring script does this; matching is on graph identifiers. The stored results are unaffected.
- **Smaller ones.** `pyarrow` is 25.0.0 in three lockfiles, not two. `c5_run.py` is 23 lines, not 8. Only the Phase A, B and D STATUS documents state which source wins a disagreement; Phase C does not.

### 6. If you read only six things

1. `git show cf4ef46:ReTraceRx_Report.md`, for the purpose of the project. Read section 6 with item B6 in mind.
2. [retrieval_contract_v1.md](../retrieval_contract_v1.md), for the hand-over between search and agent. Read the field list; distrust the weights and the example (item B2).
3. [c2_agent.py](../../scripts/c2_agent.py), 323 lines, the whole agent. The function that builds the question for one drug is where the citation guarantee is made.
4. [b5_serialize.py](../../scripts/b5_serialize.py) and [c3_verify.py](../../scripts/c3_verify.py), the pair that makes and re-checks path fingerprints.
5. [a7_leakage_holdout.py](../../scripts/a7_leakage_holdout.py), which removes the answer key and builds the three exams.
6. [d4_harness.py](../../scripts/d4_harness.py) with [c5_run.py](../../scripts/c5_run.py), the single scorer every system passes through.

### 7. The extension map: a three-hop search

**Why it is the planned next step.** The agent can only reason about drugs the search hands it. Today the search follows exactly two connections: disease to gene, gene to drug. The project's notes argue that drugs for genuinely new uses sit one connection further out, for example disease to gene, gene to pathway or second gene, then drug. The notes call a three-hop search the only change that could lift Stratum A results above chance.

**What is already known, so you do not relearn it.** A plain three-hop search was tried and did not finish within 90 seconds. About 1,900 diseases have more than 1,000 gene links each, so the number of paths multiplies out of reach. Falling back to two hops only for the dense diseases was ruled out because the dense diseases are the majority. The two workable designs named in the Phase B STATUS are a search with a strict cap at each step, or mechanism sub-graphs computed once in advance. These figures are from the STATUS; the database was not available to re-measure them.

**Three limits the re-check adds.** These are this walkthrough's reading of the code and stored tables; the project's notes do not draw them out.

- **The whitelist caps the gain at 14 of 93.** The search discards every drug not on the 1,565-drug list ([b3_retrieve.py](../../scripts/b3_retrieve.py#L109)). Of the 93 Stratum A test rows across the three splits, the correct drug is on that list for 6 (`random`), 4 (`disease_cold`) and 4 (`drug_cold`). In `plus_true` mode the scorer adds the correct drug to the candidates, but the agent still ranks only what the search returned, so a correct drug outside the list lands in the unranked remainder. A three-hop search with the same end filter can therefore help at most 14 rows. Reaching the other 79 means changing which drugs the search may end on, at least for evaluation runs, and that is a design decision, not a tuning step.
- **The path cap comes before the whitelist filter** (item C13). A longer search produces many more paths, so a cap of 500 on paths to any drug will bite harder. Move the whitelist test inside the search, or cap per step, before judging three-hop results.
- **Decide which Stratum A definition is the yardstick** (items B5 and B6). The suggested success test, "Stratum A retrieval above zero", is already met under the scorer's definition because of one off-label pair. Fix one definition first, and decide whether former off-label pairs count as new.

**What changes, file by file.**

| File | Change |
|---|---|
| [b3_metapath.json](../../data/retrieval/b3_metapath.json) | Set `max_level` to 3. The three connection types listed there that a two-hop path can never use (pathway–gene, phenotype–gene, disease–phenotype) start to matter. |
| [b3_retrieve.py](../../scripts/b3_retrieve.py) | The real work: a capped step-by-step search or precomputed sub-graphs. While there, make a missing settings file an error (item C1), move the whitelist test before the cap (C13), and reconsider the hub threshold for the extra step. |
| [b4_rank.py](../../scripts/b4_rank.py) | Mostly ready. The length factor ([line 86](../../scripts/b4_rank.py#L86)) already gives a three-hop path two-thirds the weight of a two-hop one, and the count of independent supporting paths works on any length. Re-tune the three weights afterwards; that is second in importance to retrieval. |
| [b5_serialize.py](../../scripts/b5_serialize.py) | The fingerprint function handles any path length. Keep a single program writing paths, in one direction, or fingerprints will stop matching and real paths will look invented (item B3). |
| Contract v1.0 | No change to the format. Only the contents (longer paths) change. Correct the document while you are there (B2). |
| [c2_agent.py](../../scripts/c2_agent.py) | No structural change. Watch the size of each question as the evidence text grows. |
| Evaluation | Re-run the retrieval measurement, then the faithfulness, paired and calibration runs, then the Phase D tables. Add intervals for the Stratum A retrieval figures, which the Phase B STATUS lists as still to do. |

**Smaller levers, in order.** Hand the agent more than 20 drugs per disease in capability runs; this is pointless until the pool contains the right drugs. Tune the ranking weights separately for each split. Run the deferred experiment on whether "do not use" connections carry signal. Reconsider the blinded plausibility scoring once results rise above chance. It was dropped because two-hop results did not justify it, and its scripts are not in the repository, so they would have to be written again (item A4).

### Files to read, in order

1. This file's sections 2 to 4, before changing anything.
2. The STATUS documents' own errata tables in [docs/status/](../status/), which remain the fullest record of what went wrong during the build: Phase A E1–E30, Phase B E-B1–E-B10, Phase C E-C1–E-C9, Phase D ED1–ED10.
3. The six items in section 6.

### Discrepancies and traps

The whole module is the list. Nothing has been fixed yet.

**Fix list for the next iteration.** Six items are worth doing before anything else, because each is small and each removes a way to be misled:

- **A2 (the D6 table)**: add a script that assembles the summary comparison table from the stored files (`d7_percell_ci.csv`, `paired_summary.csv`, the harness summaries and the Phase C faithfulness and calibration files), so the table no longer depends on copying numbers from the screen. Parked here by the project's author on 2026-11-14.
- **A1**: add the wrapper that writes the paired-comparison table. The D6 script above reads that table, so do this one first.
- **A7 with C14**: connect the exclusion lists to the serving path, using a per-split version of the known-treatments list.
- **B1**: commit `docs/status/` and restore or unlink the report.
- **B6 and B7**: reword the three summary sentences in the README so they match the stored numbers.
- **C1**: make a missing search-settings file stop the program.

### Where this is recorded

| Statement | ID | Document |
|---|---|---|
| Three-hop search did not finish; dense diseases are the majority; two-hop chosen | D-B11, E-B9, OB-1 | [Phase B STATUS](../status/RETRACERX_PHASE_B_STATUS_COMPLETED.md) |
| Silent fallback when the search-settings file is missing | E-B8, OB-3 | [Phase B STATUS](../status/RETRACERX_PHASE_B_STATUS_COMPLETED.md) |
| About 84% of Stratum A drugs are not on the whitelist | ED6, D-D14 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| Order of the per-split ceiling counts | ED3, D-D7 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| Drugs versus pairs in the ceiling check | ED8, D-D13 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| Shared filter across splits; provenance of the negatives | ED9, ED10-cand | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| Per-question file overwritten when splits are run separately | C5-1 | [Phase C STATUS](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| Blinded plausibility recorded as "deferred", scripts "built and parked" (since dropped, per the author) | OB-C1 | [Phase C STATUS](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| Exclusion lists: known treatments minus the holdout, non-disease entries, off-graph drugs | D19, D33 | [Phase A STATUS](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| "A number written in a document, then used as a fact" as the recurring cause | section 8 | [Phase A STATUS](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |

<!-- register-addition:start -->

### Corrections and additions from the reconciled register (added 4 December 2026)

This section was added after the module was written. Nothing above it has been removed or reworded. Where a statement above needed a correction, a note beginning "Correction added" stands directly below the paragraph, list or table that holds it. The source is the reconciled register in [docs/reconciliation/](../reconciliation/REGISTER.md): a list of 397 checked points, made by comparing the records of the chats in which the project was built with the code, the stored files and this walkthrough. Each point has an identifier such as R-A7-01, which links to the full entry and its evidence.

#### How this module's register and the reconciled register fit together

The register in sections 2 to 4 of this module was made by reading the code and the stored files. The reconciled register was made three weeks later from a source this walkthrough did not have: the written records of the fifteen chat sessions in which the project was built. Those records say what each script was meant to do, what went wrong while it was being written, and what was typed by hand and never saved in a script. Every statement taken from them was then tested against the repository, because the person who wrote the records had never seen the repository.

The two registers overlap, and neither contains the other:

- The reconciled register has 397 entries. 288 of them are **open**: the problem is still in the repository, or it could not be ruled out without running the project. The other 109 are closed: the repository already holds the fix, or a stored file settles the question, or the absence is deliberate.
- Of the 288 open entries, 139 match an item of this module (A1 to C19) or a point in one module's own "Discrepancies and traps". The table "Coverage: the walkthrough's own register" at the end of [REGISTER.md](../reconciliation/REGISTER.md) lists, for every item above, the entries that match it.
- The other 149 open entries matched nothing in this walkthrough when the register was built. Each was then compared with the modules it bears on. 7 turned out to be said by a module already, in its own words. The other 142 are points this walkthrough did not have, and each is now listed at the end of the module or modules it belongs to (M0 to M11), under the same heading as this section.

The entries that match the items of sections 2 to 4 were read against the wording of those items. No item was found to be wrong. Seven gain a detail, listed next.

#### Details the reconciled register adds to items above

| Item above | What is added | Register entry |
|---|---|---|
| A1 (no script writes the paired-comparison table) | The project report prints seven of the table's nine rows. One of the two it leaves out is the comparison of the agent with the language model that is given no graph evidence, on the `drug_cold` split: 24 questions, a difference of -0.0032 with a range from -0.0088 to -0.0003. That range does not include zero, and the difference is against the agent. The two give a different result on only one of the 24 questions, so it is weak evidence, but the report's sentence that every such range includes zero does not hold for it. | [R-E-47](../reconciliation/register/E.md#r-e-47) |
| A2 (no script for the D6 table; chance-level results stored for one split) | The one stored comparison of the embedding model with the chance-level ranker (`random` split, 38 questions) reads 0.0242, range 0.0008 to 0.0591. The Phase D STATUS gives 0.0245, range 0.0009 to 0.060, for the same line. The chance-level ranker gives a different order on every run, so neither figure can be reproduced exactly. | [R-D-38](../reconciliation/register/D.md#r-d-38), [R-D-26](../reconciliation/register/D.md#r-d-26) |
| A6 (a fresh copy must rebuild the large files; no script creates the database container) | The database container was not made once. It was created by hand at the start of Phase A, replaced by hand before the reachability step so that it loads the graph-analysis add-on, and replaced again by hand in Phase B so that it loads the path-search add-on. None of the three commands is in a script or a project document. Separately, when the cleaned graph's edge tables are absent, the program that writes evidence paths gives every path an empty list of sources and prints nothing. | [R-A0-01](../reconciliation/register/A0.md#r-a0-01), [R-A0-02](../reconciliation/register/A0.md#r-a0-02), [R-A8-07](../reconciliation/register/A8.md#r-a8-07), [R-B-06](../reconciliation/register/B.md#r-b-06), [R-B-38](../reconciliation/register/B.md#r-b-38) |
| C6 (three scripts exist in two versions) | The consequence of choosing the wrong one is now known for two of them. The download script under its plain name is the first, unpatched version, and the documented download command fails with it. The script that exports the graph for loading reads a block of the count file that only the `_2` version of the counting script writes. | [R-A1-01](../reconciliation/register/A1.md#r-a1-01), [R-A3-10](../reconciliation/register/A3.md#r-a3-10) |
| C9 (small mismatches in the Phase E start-up scripts) | The session script tries to restart the model-server container with `docker start`. That container is created with an option that deletes it when it stops, so a stopped model server can never be brought back this way; it has to be started again with the serve script. | [R-E-07](../reconciliation/register/E.md#r-e-07) |
| C10 (passwords written into the scripts) | The default database login is written into eleven tracked scripts, two STATUS documents and the README; one of the scripts sets it with no way to override it. The model server's access key is also the default in the Phase C settings file, which is the value the agent sends. The register names every place and repeats neither value. | [R-A0-11](../reconciliation/register/A0.md#r-a0-11), [R-E-11](../reconciliation/register/E.md#r-e-11) |
| C17 (a few results are not exactly repeatable) | The largest case is missing from the item: the `random` exam itself. See the first point of the next list. | [R-A7-01](../reconciliation/register/A7.md#r-a7-01) |

#### Six points to know first that this walkthrough did not have

1. **The `random` exam cannot be made again.** The script that builds the three exams gives the same counts on every run (732 approved pairs and 319 failed pairs) but different pairs, even when it is run twice in a row with the same seed. A seed is the starting number that is supposed to make a random draw repeatable; here the draw also depends on the order of rows in a table, and that order is not fixed. Rebuilt several times, between 132 and 154 of the 732 approved pairs matched the stored exam, which is what chance gives. The two cold exams do come out identical every time. The stored exam files, which are under version control, are therefore the only copy, and any re-run that is to be compared with the stored results must read them and not rebuild them. [M4](M04-leakage-circularity-holdouts.md) section 4 carries the correction. ([R-A7-01](../reconciliation/register/A7.md#r-a7-01))
2. **Most "failed" pairs are stored in the graph as treatments.** The failed-trial pairs are the wrong answers of each exam. About two thirds of them, in every exam, are pairs that the graph records as an approved treatment: 208 of 319 (`random`), 138 of 208 (`disease_cold`) and 217 of 323 (`drug_cold`). On the `random` exam those 208 were in the embedding model's training data as true treatments, so the model was asked to score as wrong what it had been taught was right. This is a likely cause of that exam's score below coin-flip (item B7), though the link was not tested. It bears on [M6](M06-kge-baseline.md) and [M10](M10-evaluation-matrix.md). ([R-D-31](../reconciliation/register/D.md#r-d-31))
3. **422 drugs of the answer key are never matched to the graph, although the graph holds them.** The script that builds the answer key finds a drug's graph node by one of two possible routes. For 1,227 graph nodes the identifier it looks for is in the node's name and not in the column the script reads. Of the 2,381 drugs in the answer-key source, 1,905 are matched; using both routes would match 2,327. The 422 missed drugs appear in 903 approved pairs and 289 failed pairs of the source. Fixing this changes the size of every exam. It bears on [M3](M03-sources-and-identity.md). ([R-A5-14](../reconciliation/register/A5.md#r-a5-14))
4. **One setting, made by hand, decides how the language model is run.** Unless `REASONER_BACKEND=vllm` is set in the session, every Phase C script loads the language model inside its own Python process instead of calling the model server. No Phase C script sets it; only the Phase E session script does. It bears on [M8](M08-agent-and-citations.md). ([R-C-03](../reconciliation/register/C.md#r-c-03))
5. **The download command that works is in no usage text or guide.** The download script needs two options that its own usage text does not list; the one place that prints the full command, a line of advice in the gene-file diagnosis script, names the copy of the download script that lacks the second option. And the script always asks the data host for the latest release: if the host has moved past release 2.0, the script stops, and no script can ask for 2.0 by name. The stored record of the download holds the host's file number and fingerprint for each of the 41 files, so a download of the named release can be written from it. It bears on [M3](M03-sources-and-identity.md). ([R-A1-03](../reconciliation/register/A1.md#r-a1-03), [R-A1-17](../reconciliation/register/A1.md#r-a1-17))
6. **The database container is hand-made three times over.** See item A6 in the table above.

#### The fix list

The fix list under "Discrepancies and traps" in this module was written before the reconciled register existed, and each of its six items still stands. For a fuller starting point, [REGISTER.md](../reconciliation/REGISTER.md) has two short lists near its top: the 41 open entries that would stop or mislead a re-run, and the 24 open entries whose fix would change a reported figure. The two lists should be kept apart when planning: a fix from the second list changes the numbers that any later run is compared with.

#### What the reconciled register does not do

Like this walkthrough, it ran nothing: no database, no graphics card, no model server. Eighteen of its entries are marked as impossible to check without a machine on which the project runs. About three quarters of its entries (304 of 397) had their quoted evidence found again by a script and were not examined a second time by a person or a separate session; of the 93 that were, 26 needed a correction to a figure, a label or a sentence, and none was overturned. Two of those 26 corrections came from the comparison with this walkthrough: the sessions that read the modules against the register found a wrong sentence in entries [R-B-37](../reconciliation/register/B.md#r-b-37) and [R-E-26](../reconciliation/register/E.md#r-e-26).

<!-- register-addition:end -->

---
*Re-checked on 2026-11-14 against commit `57edc92`, the files under `data/` and `artifacts/`, and the four STATUS documents in `docs/status/`.*

*Tour complete. Index: [M0](#m00) · [M1](#m01) · [M2](#m02) · [M3](#m03) · [M4](#m04) · [M5](#m05) · [M6](#m06) · [M7](#m07) · [M8](#m08) · [M9](#m09) · [M10](#m10) · [M11](#m11) · M12 (this file).*

---

<a id="glossary"></a>

## Glossary (all modules)

Collected from the "Words used in this module" lists. Where a term is defined in more than one module, the first definition is shown, with the module it comes from.

- **Abstain** (M8): to decline to answer for a whole disease.
- **Abstention** (M1): the system declining to answer.
- **Agent** (M8): a program that calls a language model as one step among others (looking things up, checking results).
- **API** (M11): a set of web addresses a program answers on, so that other programs can ask it to do things. Each address is an **endpoint**.
- **Artifact** (M0): any file a script produces. In this guide it usually means a small results or bookkeeping file under [data/](../../data/) or [artifacts/](../../artifacts/).
- **AUROC, AUPRC** (M10): two scores for telling positives from negatives (section 6 of M10).
- **Baseline** (M1): a simpler system run on the same exam for comparison.
- **Bind mount** (M5): a folder on the host machine that a container uses as if it were its own.
- **Bootstrap confidence interval** (M9): a range for a result obtained by re-drawing the exam questions at random many times (worked example in section 5 of M9).
- **Calibration** (M9): whether a system's stated confidence matches how often it is right.
- **Candidate list** (M1): the 1,565 marketed drugs the system is allowed to suggest. The code calls it the whitelist.
- **Checksum (sha256)** (M0): a short fingerprint calculated from a file's contents. If one character of the file changes, the fingerprint changes, so a stored fingerprint proves whether a file is still the one that was measured.
- **Circular** (M4): a positive pair that was already written in the graph as a treatment edge before the removal.
- **Cold** (M4): a drug or disease about which the system has been given no treatment information at all.
- **Collapse rule** (M3): a fixed rule for choosing one node when several nodes are the same real-world thing.
- **Commit** (M0): one saved snapshot in the repository's version history. Each has a short identifier such as `57edc92`.
- **Composite type** (M5): the edge label and the relation glued into one name, such as `DRG_GEN__TARGET`.
- **Confidence interval** (M12): a range that the true value plausibly lies in, given how few questions were asked.
- **Connected component** (M4): a group of nodes in which you can get from any one to any other by following edges. This module calls it an island.
- **Container** (M2): a packaged, self-contained program run by a tool called Docker. This project runs two programs that way.
- **Contract** (M7): a written agreement between two program stages about the exact shape of the data one hands to the other.
- **Crosswalk** (M3): a lookup table listing, for each graph node, its IDs in other naming systems.
- **Decision** (M0): a judgment call that was written down with its reason and then not changed again ("frozen").
- **Drug repurposing** (M1): finding a new disease that an already-approved drug could treat.
- **Early stopping** (M6): ending training when the check on the validation set stops improving.
- **Edge label** (M5): which two kinds of node an edge joins, written as two codes with a hyphen, such as `DRG-GEN`.
- **Edge, label, relation** (M4): an edge is one stated relationship between two things in the graph. Its label names the two kinds of thing it joins (`DRG-DIS` is drug to disease); its relation names the relationship (`INDICATION` means "treats").
- **Embedding** (M6): a list of numbers a model learns to stand for one node or one kind of connection.
- **Embedding model** (M10): the graph-only baseline from [M6](#m06), named RotatE. It learns a list of numbers for every node and scores how well a drug and a disease fit.
- **Entity linking** (M7): deciding which graph node a piece of typed text refers to.
- **Enum** (M8): a schema rule that a value must be one of a fixed list.
- **Environment variable** (M11): a named setting held by the terminal session, which programs started from that session can read.
- **Epoch** (M6): one full pass over all the training triples.
- **Fabricated citation** (M1): a reference to evidence that does not exist. The project's documents also call this hallucination.
- **Factory** (M6): the name the PyKEEN library (the toolkit used for training) gives to a packaged set of triples plus the numbering of every node and connection name.
- **Faithful** (M8): the project's label for a pick that is both supported and backed by at least one citation that passed the check.
- **Gate** (M0): a check at the end of a stage that stops the pipeline with an error message if a count or condition is not what it should be.
- **GPU** (M2): a graphics card, needed here to run the language model and to train the statistical baseline. Its memory is called VRAM.
- **Graph** (M5): data stored as things and the connections between them, rather than as rows in a table.
- **Graph database** (M5): software built to store a graph and answer "follow the connections" questions quickly. The one used here is **Neo4j**; its query language is called **Cypher**.
- **Graph id** (M11): the exact identifier of a node in the graph, for example `MONDO_0005148` for type 2 diabetes.
- **Grounded / ungrounded** (M9): with / without access to the knowledge graph.
- **Hard check / soft check** (M11): the project's two severities. A failed hard check blocks progress (the script exits with an error). A failed soft check only prints a warning.
- **Harness** (M2): the single piece of scoring code that every system is tested with (M9).
- **Hash** (M7): a short fingerprint computed from some text. The same text always gives the same fingerprint; any change gives a different one.
- **Held-out pair** (M6): a drug–disease pair set aside as an exam question ([M4](#m04)).
- **Hits at 10** (M10): the share of questions where the correct drug is in the top 10.
- **Holdout** (M1): a set of known-correct drug–disease pairs hidden from the system and used as exam questions. The project made three, called **splits**: random, drug-cold and disease-cold (M4).
- **Hop** (M1): one edge along a path. "Disease to gene to drug" is a two-hop path.
- **How-to** (M0): the original step-by-step build instructions for a phase, written before the work was done. Several parts of them turned out to be wrong.
- **Hub** (M7): a node with an unusually large number of edges.
- **Image** (M11): the frozen package a container is started from. A **digest** is the fingerprint of one exact image; asking for an image by digest guarantees you get the same bytes every time.
- **Import** (M2): one code file loading and using code from another. If file X imports file Y, changing Y can break X.
- **InChIKey** (M3): a 27-character code derived from a molecule's chemical structure.
- **Indication** (M1): a disease a drug is approved to treat. "Metformin is indicated for type 2 diabetes."
- **Join, anti-join** (M3): a join matches rows of two tables on a shared ID. An anti-join keeps only the rows with no match.
- **JSON** (M8): a plain-text format for structured data, made of named fields and lists.
- **KGE score** (M7): a plausibility number from the statistical model trained in [M6](#m06). Higher means the model finds the drug–disease pair more plausible.
- **Knowledge graph** (M0): a database of things (drugs, genes, diseases) and the known relationships between them. M1 explains it properly.
- **Knowledge-graph embedding model (KGE)** (M6): a model that learns embeddings so that true triples score higher than made-up ones.
- **Language model** (M8): a program that produces text one small piece at a time, each time choosing among possible next pieces.
- **Large language model (LLM)** (M1): a text-generating program such as the one used here, Qwen 3.5-9B. It produces fluent text and can state false things confidently.
- **Largest connected component** (M3): the biggest group of nodes in which every node can be reached from every other by following edges. Called "the main component" below.
- **Leakage** (M4): the system being able to look up a test answer instead of working it out.
- **Lockfile** (M2): a text file listing the exact version of every installed software package, so the same set can be installed again later. An exact version in such a file is called a **pin**.
- **Loss** (M6): the number the training process tries to make smaller; it measures how badly the model currently separates true triples from made-up ones.
- **Manifest** (M0): a bookkeeping file that lists what a stage produced, how many rows each file has, and a fingerprint of each file.
- **Mean reciprocal rank (MRR)** (M10): the average of 1 divided by rank.
- **Mechanism triples** (M6): every triple in the filtered graph. They describe biology (drug acts on gene, gene is linked to disease) and contain no treatment facts.
- **Neo4j** (M2): the graph database program that stores the knowledge graph and answers path searches (M5).
- **Node** (M5): one thing in the graph (one drug, one gene, one disease).
- **Node label** (M5): the kind of thing a node is. This graph has ten, each a three-letter code such as `DRG` (drug), `DIS` (disease), `GEN` (gene).
- **Pair** (M4): one drug plus one disease.
- **Paired comparison** (M10): comparing two systems question by question. A question is **discordant** when one system gets a hit and the other does not.
- **Parquet** (M5): a compact file format for large tables.
- **Path** (M1): a chain of edges that leads from one node to another. A path from a disease to a drug is a piece of evidence that the two are biologically connected.
- **Path / path ID** (M8): a path is one chain of graph facts linking a disease to a drug. Its ID is a fingerprint computed from the chain.
- **Path pattern (metapath)** (M7): a rule saying which kinds of edges a path may use and how long it may be.
- **Phase and stage** (M0): the project is divided into five phases, lettered A to E. Each phase is divided into numbered stages, so "A7" is the seventh stage of Phase A.
- **Pick** (M8): one candidate drug that the reasoner has judged.
- **Pin** (M3): to record exactly which copy of a dataset was used, so a later run can prove it has the same bytes.
- **Pipeline** (M0): a series of processing steps run in a fixed order, each one reading files the previous one wrote.
- **`plus_true` and `whitelist` modes** (M12): two ways of setting up each test question ([M10](#m10)). In `plus_true` the correct drug is added to the 1,565 candidates; in `whitelist` only the 1,565 are allowed.
- **Pool** (M7): every candidate drug the search returns for one disease, before cutting to a top few.
- **Port** (M11): a numbered door on a machine through which one program talks to another. **localhost** (also written 127.0.0.1) means "this same machine".
- **Positive / negative** (M4): a positive is a pair where the drug is an approved treatment for the disease. A negative is a pair whose clinical trials were terminated, withdrawn or suspended.
- **Preflight** (M11): a set of checks run before starting anything, to confirm that every needed file and tool is present.
- **Rank** (M9): the position of the correct drug in a system's ordered list. Rank 1 is the top.
- **Ranker** (M9): any system wrapped so that, given a disease, it returns candidate drugs ordered best first.
- **Reasoner** (M8): this project's name for its language model, Qwen3.5-9B.
- **Recall** (M4): the share of correct answers a system finds. A **ceiling** is the highest recall that is possible at all.
- **Register** (M12): a numbered list of known problems, kept so that each one can be referred to by a short identifier.
- **Relation** (M5): what the edge means, such as `TARGET` or `INDICATION` (an approved use of a drug for a disease).
- **Repository root** (M2): the top folder of the repository, the one that contains `README.md`.
- **Retrieval** (M1): the search step that collects candidate drugs and their paths from the graph before the language model sees anything.
- **Retrieval contract** (M11): the fixed-format bundle the retrieval step returns for a disease: the candidate drugs and, for each, the evidence paths through the graph (see [M7](#m07)). Each path has a **path id**, a short fingerprint of its content.
- **Schema** (M8): a description of what a piece of JSON must look like: which fields, what type each is, what values are allowed.
- **Script** (M2): one file of code that is run as a single step.
- **Seed** (M2): a fixed starting number given to anything that uses randomness, so it makes the same "random" choices every time.
- **Split** (M4): one way of choosing the holdout. The project builds three.
- **STATUS document** (M0): one of four long records, one per phase A to D, in which the author logged what was decided, what was measured and what went wrong.
- **Stratum A** (M1): the exam questions whose answer was *not* already written in the original graph as an indication. These are the only fair test of finding something new. Stratum B is the rest.
- **Stratum A, B, C** (M10): A = pairs the graph never held as a treatment edge ("genuinely new"); B = pairs it did hold before the answer key was removed ("circular"); C = pairs that cannot be answered at all.
- **Supported** (M8): the reasoner's own yes/no answer to "does this evidence support using this drug for this disease?"
- **Surface** (M7): one string a disease can be called by (its name or a synonym).
- **Token** (M8): one of those small pieces, roughly a word fragment.
- **Tracked file** (M2): a file that Git, the version-history tool, saves in the repository. A file listed in `.gitignore` is deliberately not saved.
- **Triple** (M5): one edge written as three values: start node, connection name, end node.
- **UMLS CUI** (M3): a "concept unique identifier" from the Unified Medical Language System, a large medical vocabulary. repoDB names diseases this way.
- **Validation set** (M6): a small sample of data kept aside during training and used only to check progress.
- **Virtual environment** (M2): a private folder of installed Python software, so that one project's software versions do not interfere with another's. This project uses two, called `.venv-data` and `.venv-serve`.
- **vLLM** (M2): the program that loads the language model onto the graphics card and answers requests to it (M8, M11).
- **Vocabulary** (M6): the set of nodes and connection names that appear in a model's training data.
- **Whitelist** (M3): the fixed list of drugs the system is allowed to propose.
