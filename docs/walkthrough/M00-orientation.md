# M0 · Orientation — which document to believe, and why the documents disagree

> **ReTraceRx walkthrough, module 0 of 12.** Next: [M1 · The thirty-second system](M01-thirty-second-system.md)

<!-- register-addition:start -->

> **Added 4 December 2026.** This module has been compared with the reconciled register in [docs/reconciliation/](../reconciliation/REGISTER.md). 2 statements below carry a correction note directly underneath, and 10 further points are listed in the last section, "Corrections and additions from the reconciled register". The text written on 14 November 2026 is unchanged.

<!-- register-addition:end -->

## The short version

ReTraceRx is a research project that suggests existing drugs for new diseases and backs every suggestion with evidence it can prove is real. Before you read any of its code you need one rule: **when two sources in this repository disagree, believe the one that was measured most directly.** In order of trust, that is the data files a script wrote, then the four "STATUS" documents the author kept while building, then the report and the README, and last the original build instructions.

The rule is needed because the sources really do disagree in places. The project itself worked out why: a number gets written into a sentence, and later someone treats that sentence as if it were a measurement. This module explains the trust order, shows that mistake with real examples, and lists every document you will meet and where it lives.

## Words used in this module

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

## 1. When two sources disagree, which one do you believe?

There are four kinds of source in this project. Trust them in this order.

| rank | source | what it is | why it sits at this rank |
|---|---|---|---|
| 1 | Measured files and the code as written | The files under [data/manifest/](../../data/manifest/), [data/holdout/](../../data/holdout/) and [artifacts/](../../artifacts/), and the scripts in [scripts/](../../scripts/) | A script counted something and wrote the count down. Nobody retyped it. |
| 2 | The four STATUS documents | [Phase A](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md), [Phase B](../status/RETRACERX_PHASE_B_STATUS_COMPLETED.md), [Phase C](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md), [Phase D](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) | Written by the author at the end of each stage, with numbers copied from the measured files. Very detailed, but a person typed them. |
| 3 | The report and the README | `ReTraceRx_Report.md` (not in the current tree, see below) and [README.md](../../README.md) | Written for outside readers. They summarise and sometimes simplify. |
| 4 | The how-to documents | The original build instructions | Written before the work. The STATUS documents list many places where they were wrong. None of them is in this repository. |

This order was not invented for this guide. Three of the four STATUS documents state it in their opening lines. The Phase A document says that where it and its how-to disagree, "this document wins and the how-to is out of date". The Phase B and Phase D documents say the same, and add that if they disagree with the Phase A document about a Phase A fact, the Phase A document wins. The Phase C document does not carry such a sentence, but it follows the same practice.

### A worked example

After the project removed some relationships from its graph, a number of drugs were left with no remaining connection to any disease (M4 explains this). The project tested its system on three separate sets of held-back questions, called splits. A script counted how many stranded drugs were among the correct answers in each split and wrote the result to [a8_reachability.json](../../data/holdout/a8_reachability.json):

- disease-cold split: 23 drugs
- drug-cold split: 16 drugs
- random split: 20 drugs

The Phase A STATUS document then wrote this in prose as "23/16/20 per split", without saying which number belongs to which split. A later how-to for Phase D attached the labels in the wrong order, giving the random split 23 and the disease-cold split 20. The Phase D STATUS document caught this and recorded it as a correction.

The difference matters. The disease-cold split is the one the project treats as its main result, and under the wrong labels it would appear to have the fewest unanswerable questions when it actually has the most. The data file settles it, because the data file names each split next to its number.

That is the trust order in action: the file beats the STATUS sentence, and the STATUS document beats the how-to.

## 2. The mistake this project keeps making, and the habit that fixes it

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

## 3. How to read the labels: tags, identifiers and this guide's two marks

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

All of them are collected in the [M12 register](M12-register-and-extensions.md).

## How the code does it

There is no special framework behind the habits in section 2. They are ordinary lines of code that you will see in almost every script.

- **A check that proves both sides of a change.** In [a7_leakage_holdout.py](../../scripts/a7_leakage_holdout.py#L199-L205), the script first confirms it has reproduced the 3,969 pairs an earlier stage measured, and stops with a message beginning `[A7 FATAL]` if not. Only then does it merge duplicates and report the new count, on [lines 215 to 222](../../scripts/a7_leakage_holdout.py#L215-L222).
- **A guard that compares two independent counts.** In [a8_reachability.py](../../scripts/a8_reachability.py#L114-L124), the list of drugs that cannot reach any disease must contain every drug that has no connections at all. If one is missing, the method must be wrong and the script stops.
- **A decision file written next to the data.** Each stage that made a judgment call writes a small file recording it with the reason. Examples: [a1_decisions.json](../../data/manifest/a1_decisions.json), [a6_decisions.json](../../data/manifest/a6_decisions.json), [a7_decisions.json](../../data/holdout/a7_decisions.json).
- **A manifest with fingerprints.** [MANIFEST.json](../../data/holdout/MANIFEST.json) lists every file in the test bundle with its sha256 checksum, so a later change to any of them can be detected.

### Where each document lives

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

## Files to read, in order

1. [README.md](../../README.md): a ten-minute overview. Read it for the shape of the project, and hold its numbers loosely until you have seen the files they come from.
2. The report, sections 1 to 3: run `git show cf4ef46:ReTraceRx_Report.md`. These set up M1.
3. [Phase A STATUS](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md), sections 6 and 8: the errata list and the failure log. Skim them to see the recording style and the recurring mistake described above.
4. [a7_decisions.json](../../data/holdout/a7_decisions.json) and [a8_reachability.json](../../data/holdout/a8_reachability.json): two small examples of what "a measured file" looks like.

## Discrepancies and traps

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

## Where this is recorded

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

## Corrections and additions from the reconciled register (added 4 December 2026)

This section was added after the module was written. Nothing above it has been removed or reworded. Where a statement above needed a correction, a note beginning "Correction added" stands directly below the paragraph, list or table that holds it. The source is the reconciled register in [docs/reconciliation/](../reconciliation/REGISTER.md): a list of 397 checked points, made by comparing the records of the chats in which the project was built with the code, the stored files and this walkthrough. Each point has an identifier such as R-A7-01, which links to the full entry and its evidence.

### Statements in this module that are corrected

| Where | The module says | What is right | Register row |
|---|---|---|---|
| "Discrepancies and traps" | "with no split names attached. The order there is disease-cold, drug-cold, random, which is the order the measuring script uses" | This holds for the comment on line 3 of check_a8_reachability.py, but line 21 of the same script does attach split names, in the wrong order: it expects 23 stranded drugs for the random split and 20 for disease-cold, the reverse of the stored summary a8_reachability.json (20 and 23). Its last section also looks up a key, unreachable_positives, that the summary does not contain, so it prints every split as differing from the expected value. Do not treat this script's output as a check. | [R-A8-17](../reconciliation/register/A8.md#r-a8-17) |
| "Discrepancies and traps" | "Because the STATUS documents supersede them this loses nothing, but you cannot look the original up." | Something is lost: the order of commands for the early stages. The Phase A STATUS document gives commands only for stages A4 to A7 and for the second load of the graph (A3 step 5). For re-running earlier stages it refers to two handover notes and to section 11 of how-to v2, none of which is in the repository or its history; the README gives only the order of the phases. For stages A1 to A3 the commands must be rebuilt from each script's usage text and the chat records. | [R-A1x-01](../reconciliation/register/A1x.md#r-a1x-01) |

### Points this module did not have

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

*Next: [M1 · The thirty-second system](M01-thirty-second-system.md) — what the system does from start to finish, the one mechanism it is built around, and why it cannot yet find genuinely new drug uses.*
