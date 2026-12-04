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
