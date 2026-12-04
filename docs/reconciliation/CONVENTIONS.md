# Reconciled register: how the rows are made

This folder holds one register of discrepancies and traps for the first iteration of ReTraceRx.
It reconciles three sources that were written without sight of each other:

1. **The chat records** in `chat_docs/chat_docs/`: 88 files documenting the fifteen chat sessions
   in which the first iteration was built, plus a 12-part index. Their author never had the
   repository, the data or the machine. Every statement they make about a script is a statement
   about the chat, and is treated here as a claim to test.
2. **The repository**: `scripts/`, `data/`, `artifacts/`, and the project's own status documents
   in `docs/status/`.
3. **The walkthrough** in `docs/walkthrough/`, whose module M12 already holds a register
   (items A1–A7, B1–B17, C1–C19).

Order of trust when sources disagree: stored data and code, then the status documents, then the
report and README, then the how-to guides. The chat records are evidence of what happened and
why; they do not outrank the code.

## What goes in the register

One row per claim that a person re-running or changing the project needs to know. In scope:

- a failed run whose fix may or may not have reached the repository (record §8.1);
- an observation by the records' author about a script, a data file or a document (§8.5; §8.4 in
  the one-file records);
- a step done by hand, or a one-off command, that no script performs (§10, Appendix D);
- an open item about code or reproducibility (§9);
- a row where the chat and the project's documents disagree (§12.3);
- a deliverable the record names that the repository does not hold, or holds under another name (§5);
- anything a checker notices in the code while verifying the above.

Out of scope: ideas for improvement (§11), and events of the chat that left no trace in the
repository or in any document and do not affect a re-run.

**The records hold no code.** They say what each edit changed. So the test for "did this fix
reach the repository?" is a fingerprint: find the line the fix changed and see which form the
repository copy has. One script can carry one fix and lack another.

**Absences that are deliberate** (author's statement, 14 November 2026) are not reported as lost:
no `phaseC/` folder ever existed; `e5_dashboard.py` was dropped; `e6_pick_demos.py` was a one-off;
`data/canon/` and the trained models (`*.pkl`) are kept out of version control for size; the
blinded plausibility check (C7, D5(d)) was dropped, not deferred; the D6 table was assembled by
hand; `scripts/d8_error_analysis.py` was added later and is uncommitted. Where a document still
says otherwise, that is a row with verdict `deliberate`.

**Secrets.** No password, token or key is copied into a row. Name the place it appears instead.

## The row format

Rows are stored one JSON object per line in `batches/<record>.jsonl`. The readable register
`REGISTER.md` is generated from them. Fields, all required:

| field | content |
|---|---|
| `id` | `R-<record>-<nn>`, for example `R-A7-03`. The record is one of A0, A1, A1x, A2, A3, A4, A5, A6, A7, A8, A8x, B, C, D, E |
| `record` | the record the claim comes from |
| `step` | the pipeline step it concerns, for example `B3`, or `-` |
| `title` | the item in plain words, at most 22 words, no label jargon |
| `kind` | `trap` (something that goes wrong quietly or surprises), `doc_error` (a document states something the evidence does not support), `missing_piece` (a file, script or record that should exist and does not), `hand_step` (done by hand or by a one-off command; no script does it), `not_reproducible` (a re-run will not give the same result), `open_question` (unsettled, and the evidence here cannot settle it) |
| `verdict` | `confirmed` (the repository still has the problem), `fixed_in_repo` (the repository copy has the fix), `contradicted` (the repository or stored data disagrees with the records), `resolved` (an open question the stored files answer), `cannot_check` (needs the database, the GPU or the original machine), `deliberate` (see above) |
| `mark` | where the item was first written down: `status` (the project's own status documents; shown as ⚠), `chat` (first noted by the chat records; shown as 💬), `new` (found during this reconciliation; shown as 🔴) |
| `chat_says` | one to three plain sentences: what the records state |
| `repo_shows` | one to three plain sentences: what the code, data and status documents show. Give figures with their scope |
| `source_ids` | list of the labels as written in the sources, each with its document: `"B §8.1 F5"`, `"Phase B status E-B8"`, `"Index Part 5 T20"` |
| `scripts` | list of repository paths the item concerns (may be empty) |
| `m12` | the matching item of walkthrough module M12, for example `"C15"`; `"module M07"` if it is only in a module's own "Discrepancies and traps"; `"none"` if the walkthrough does not have it |
| `changes_results_if_fixed` | `yes`, `no` or `unknown`: would fixing it change any reported figure? |
| `blocks_rerun` | `yes`, `no` or `unknown`: would a person re-running from a fresh copy be stopped or silently misled by it? |
| `repo_evidence` | list of `{"path", "line", "snippet"}`: the snippet must be copied from that file within five lines of that line. For a file that does not exist: `{"path", "absent": true}`. For a figure worked out from a data file: `{"path", "computed": "<how>"}` |
| `record_evidence` | list of `{"file", "quote"}`: the quote must occur word for word in that file of `chat_docs/chat_docs/` (emphasis marks and line breaks are ignored). At least 12 characters. May be empty only when `mark` is `new` |
| `recheck` (optional) | a note written by `tools/apply_recheck.py` when the row was examined a second time: who looked, the outcome, what was found. Not written by hand |
| `see_also` (optional) | list of ids of rows about the same item under another record or step; written by `tools/apply_recheck.py` from `recheck/see_also_groups.json` |

Check a batch before handing it over:

```bash
python3 -I docs/reconciliation/tools/check_rows.py docs/reconciliation/batches/<record>.jsonl
```

## Labels collide; always name the document

`D1`–`D35` are decisions and `D3` is also a step. `E1`–`E30` are errata, `E1` is a step, and
"App. E24" is an appendix entry. `C-1`…`C-6` mean different things in the Phase A and Phase B
status documents, and M12 has its own `A1`, `B5`, `C7`. A bare label is never written in a row:
`source_ids` and the text always say which document a label belongs to.

## Where each section of a record is

Index Part 1, §4.2 (`RETRACERX_CHATDOC_INDEX_1_START_HERE(1).md`) gives the part file for each
section of each record. The parts holding the pasted chat texts (Appendix E) and terminal output
(Appendix C) are opened only to find a quotation.

## What cannot be run here

There is no graph database, no GPU and no model server in this workspace, so no pipeline script
is run. Text files, CSV and JSON are read directly. Parquet files are read with the scratch
Python named in the task brief. A claim that needs the database is `cannot_check`.
