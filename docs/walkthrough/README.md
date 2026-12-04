# ReTraceRx codebase walkthrough

A 13-part tour of this repository for someone opening it for the first time. It assumes a life-sciences background and some experience using language models. It does not assume machine learning, graph databases or statistics: every technical term is defined where it first appears in each part, and each part begins with a short list of the words it uses.

Every part has the same layout:

1. **The short version**: the question the part answers, and the answer.
2. **Words used in this module**: plain definitions.
3. **Numbered sections**: what was done, how, why, what was found, and why it matters later.
4. **How the code does it** and **Files to read, in order**.
5. **Discrepancies and traps**: places where a document, a comment and the data disagree.
6. **Where this is recorded**: the decision and erratum identifiers in the project's own records.

Two marks are used throughout. ⚠ means the project's own STATUS documents already record the problem. 🔴 means this walkthrough found it and it is recorded nowhere else.

## The parts

| Part | Subject |
|---|---|
| [M0 · Orientation](M00-orientation.md) | Which document to believe when two disagree, and why they disagree |
| [M1 · The thirty-second system](M01-thirty-second-system.md) | What ReTraceRx does, the one guarantee it makes, and why no system finds new uses |
| [M2 · Repo anatomy & run order](M02-repo-anatomy.md) | How one flat folder holds a five-phase pipeline; environments; what is and is not stored |
| [M3 · Data sources and identity (A1–A6)](M03-sources-and-identity.md) | Three sources that name the same drugs and diseases differently, and how they are joined |
| [M4 · Leakage, circularity, holdouts (A7–A8)](M04-leakage-circularity-holdouts.md) | Removing the answer key from the graph, building the three exams, and measuring what can no longer be answered |
| [M5 · The database, physically](M05-database-physically.md) | Four stored copies of one graph, how connections are named, and the two spellings |
| [M6 · The KGE baseline (D1/D2)](M06-kge-baseline.md) | The non-language-model comparison system and what it is allowed to see |
| [M7 · Retrieval and the contract (B1–B7)](M07-retrieval-and-contract.md) | From a typed disease name to ranked drugs with evidence paths |
| [M8 · The agent and citations that cannot be faked (C1–C4)](M08-agent-and-citations.md) | How the model is prevented from inventing a citation, and how that is re-checked |
| [M9 · Baselines, harness, calibration (C5–C8)](M09-baselines-harness-calibration.md) | One scorer for every system, and what the confidence check really measures |
| [M10 · The evaluation matrix (D3–D8)](M10-evaluation-matrix.md) | What each score means, and what the results do and do not show |
| [M11 · Serving and demo (Phase E)](M11-serving-and-demo.md) | How the system is started, checked and shown to a person |
| [M12 · Discrepancy register & extension map](M12-register-and-extensions.md) | Every problem found, in one list; and what a three-hop search would involve |

Single-file version, with one combined glossary at the end: [ReTraceRx_Walkthrough.md](ReTraceRx_Walkthrough.md).

## How this version was produced

This is the second version, written on 2026-11-14 against commit `57edc92`. The first version is kept unchanged in [archive-v1/](archive-v1/).

For this version every number, file reference and identifier was re-checked in this order of trust: the stored files under `data/` and `artifacts/` and the code itself; then the four STATUS documents in [docs/status/](../status/); then the project report (`git show cf4ef46:ReTraceRx_Report.md`) and the README. Where a number could only be taken from a STATUS document because the underlying file is not in the repository, the text says so.

Two limits apply to the whole walkthrough. Nothing in the pipeline was run: there was no graph database, no graphics card and no model server available, so every statement about behaviour comes from reading code and stored outputs. And nothing was fixed: the walkthrough describes problems and leaves the code, data and other documents as they were.

The re-check corrected several statements in the first version and added findings; [M12, section 5](M12-register-and-extensions.md) lists the corrections.

<!-- register-addition:start -->

## Corrections and additions made on 4 December 2026

After this version was written, the records of the chat sessions in which the project was built became available. They were compared with the code, the stored files and this walkthrough, and the result is the reconciled register in [docs/reconciliation/](../reconciliation/REGISTER.md): 397 checked points, each with its evidence.

The walkthrough was then corrected from that register **by adding to it only**. Nothing written on 14 November 2026 was removed or reworded. The unchanged files of that date are kept in [archive-v2/](archive-v2/). What was added:

- **54 correction notes.** Where a statement was found wrong, true only in part, or since settled, a note beginning "Correction added 4 December 2026" stands directly below the paragraph, list or table that holds the statement. The original sentence is still there, so read the note with it.
- **142 further points**, which this walkthrough did not have. They are listed at the end of the part each belongs to, in a section headed "Corrections and additions from the reconciled register". A point that bears on two parts is listed in both, so the lists hold 151 lines in all. A further 7 points of the register were found to be said already by a part in its own words, and are not repeated.
- **A notice at the top of each part** saying how many of each it contains.
- **A third mark.** ⚠ and 🔴 keep the meanings given above. In the added sections, 💬 means the point was first written down in the chat records, and 🔴 means it was found while the register was being built.

Every added block sits between two marker lines that are invisible on the rendered page (`<!-- register-addition:start -->` and `<!-- register-addition:end -->`), so the additions can be told from the original text in the file itself. They are written by `docs/reconciliation/tools/apply_walkthrough.py` and should be changed through that tool, not by hand.

The limits stated above still apply to the additions: nothing in the pipeline was run, and nothing was fixed.

<!-- register-addition:end -->

