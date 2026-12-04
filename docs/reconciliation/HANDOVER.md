# Reconciled register: state of the work and how to resume

Read this first in any new session. It is rewritten at each milestone.

**Last updated:** 4 December 2026 (third milestone of that day). **The register is built**: 397
rows in `batches/`, all passing the checker; the second look is merged into the rows; `REGISTER.md`
and `register/` are generated. **The walkthrough has been corrected from the register, by adding
only** (section "Walkthrough corrections" below). **The fix triage (task 2) is built** in
[docs/triage/](../triage/TRIAGE.md) and awaits the owner's review; its own hand-over note is
[docs/triage/HANDOVER.md](../triage/HANDOVER.md). Five rows were corrected after the triage
sessions doubted them (section "Second look" below). Task 3 is not started and is not to be
started without the owner's word, and neither are the rollback and the rebuild. The owner's
direction for the next step is in "The owner's direction" below.

## The task

The project owner asked for three things, in this order. The first is done and awaits review.

1. **One reconciled register of discrepancies and traps**: the chat records against the code and
   against the walkthrough. This folder.
2. A fix backlog ranked by priority, effort and impact. Built on 4 December 2026 as a triage
   tailored to a rebuild from scratch (see "The owner's direction"): `docs/triage/`. It keeps the
   earlier rule: ask first whether a fix changes results, and keep those fixes apart.
3. A plan for a capability iteration. Not started.

## The owner's direction (4 December 2026)

Stated by the owner; nothing in it is authorised to start yet.

- Rebuild the project from scratch with the fixes, starting with the data foundations (Phase A),
  in this repository rolled back to empty. The first-iteration repository and all the documents
  made here (walkthrough, this folder, `docs/status/`, `chat_docs/`, and
  `scripts/d8_error_analysis.py`) are to sit in a separate reference directory.
- The fix triage is to be tailored to that rebuild, and to carry on into the checks on which
  capability directions show promise, and then the capability iteration.
- Phase A, up to those checks, is to be done locally in the sandbox.
- Later the same day the owner narrowed this: the capability checks are kept out of the triage and
  go into a separate document that the owner builds later. The owner commits and pushes by hand;
  nothing is to be committed from here. Network permissions for the rebuild are given closer to
  it.

Facts that bear on it, found on 4 December 2026:

- Every document named above is untracked in git and exists only in this sandbox's copy of the
  repository. The sandbox is a standalone clone; the owner's own machine holds only the committed
  repository. A rollback, or the loss of the sandbox, would destroy the documents unless they are
  first committed and pushed, or copied out.
- From the sandbox, `dataverse.harvard.edu` (where the graph is downloaded from) and
  `huggingface.co` do not resolve; `pypi.org`, `github.com` and Docker Hub do. The owner has to
  allow the data host on their machine before Phase A can download anything.
- The sandbox has 12 processor cores, 15 GB of memory, 16 GB of free disk, Docker with no images
  yet, and no graphics card.

## How the work is organised

- `CONVENTIONS.md`: what a row is, the fields, the verdicts.
- `BATCH_BRIEF.md`: the instructions each batch session follows.
- `BATCH_TASKS.md`: what each of the ten batches reads and checks, so a batch can be run again.
- `batches/<record>.jsonl`: the rows, one file per chat record. This is the source.
- `tools/check_rows.py`: checks that every row's evidence can be found again in the repository
  and in the record files.
- `tools/build_register.py`: writes `REGISTER.md` (overview, short lists, one table per record,
  coverage of M12 and of the index's threads) and `register/<record>.md` (every row in full) from
  the batch files.
  The checker was tried on six deliberately wrong rows and reported all six.
- `VERIFY_BRIEF.md`, `recheck/`: the instructions for the second look, and its lists and results.
- `tools/apply_recheck.py`: writes the results of the second look and the cross-references into
  the rows.
- `REGISTER.md`, `register/`: the readable register. Generated; do not edit by hand.
- `WALKTHROUGH_BRIEF.md`, `walkthrough/`, `tools/walkthrough_digest.py`,
  `tools/apply_walkthrough.py`: the correction of the walkthrough (section below).

Each chat record is worked through by a separate session with a fresh context, so that no session
has to hold more than one record and its scripts. The sessions hand over through the batch files
only. The main session never reads the records through; it reads the batch files' short fields,
runs the checker, re-verifies a sample, and assembles.

## Batches

All done; every file passes the checker. To run one again, use its entry in `BATCH_TASKS.md`.

| batch | records | rows |
|---|---|---|
| pilot | ten rows in B and D (R-B-01 to 05, R-D-01 to 05) | 10 |
| 1 | A0, A1, A1x | 11, 18, 4 |
| 2 | A2 | 34 |
| 3 | A3, A4 | 21, 17 |
| 4 | A5, A6 | 14, 18 |
| 5 | A7 | 23 |
| 6 | A8, A8x | 25, 4 |
| 7 | B (rest) | 34 |
| 8 | C | 43, then 11 from the audit of left-out observations (R-C-44 to 54) and 1 split out of R-C-39 (R-C-55) |
| 9 | D (rest) | 43 |
| 10 | E | 66 |

Totals: confirmed 263, fixed in the repository 50, resolved 49, cannot be checked here 17,
deliberate 10, contradicted 8 (one row, R-A5-06, went from "cannot be checked here" to confirmed
when the triage settled it from a stored file). Still open and stopping or misleading a re-run: 41. Still open and
changing a reported figure if fixed: 24.

## Second look (done)

98 rows were examined a second time: every row whose verdict was `contradicted` or whose mark was
`new`, every row whose fix would change a reported figure, a random sample of the rest (86 rows,
four sessions following `VERIFY_BRIEF.md`), four result-bearing rows recounted by the main session
with its own code, the row split out of R-C-39, two rows doubted by the sessions that compared
the walkthrough with the register (R-B-37, R-E-26), and five rows doubted by the sessions of the
fix triage (R-A1-03, R-A3-01, R-A5-06, R-A6-13, R-B-24; each tested again by the main session,
two of them by counting from stored tables). Outcome: 67 held, 31 held with a correction, none
failed. All corrections were read by the main session and taken.

| what | where |
|---|---|
| lists of row ids given to the four sessions | `recheck/todo_V1.txt` to `todo_V4.txt` |
| their results | `recheck/V1.jsonl` to `V4.jsonl` |
| the main session's recount of R-A7-01, R-A5-14, R-D-31, R-E-47, and its five corrections after the fix triage | `recheck/main.jsonl` |
| audit of the Phase C observations the batch had left out (119 looked at, 11 rows added) | `recheck/C_left_out.md` |
| rows about the same item under two records (30 groups, 90 rows) | `recheck/see_also_groups.json` |
| index labels left out on purpose, with the reason (T23, AM1, AM2) | `recheck/left_out.json` |
| sentences added to a re-check note | `recheck/addenda.json` |
| the two rows corrected after the walkthrough comparison | `recheck/walkthrough.jsonl` |

## Walkthrough corrections (done, 4 December 2026)

The owner's instruction: correct the walkthrough, but only add to it; remove none of the old
text. What was done:

- The walkthrough as it stood on 14 November 2026 is kept unchanged in
  `docs/walkthrough/archive-v2/`. Every live file in `docs/walkthrough/` is that copy plus blocks
  placed between the marker lines `<!-- register-addition:start -->` and
  `<!-- register-addition:end -->`. Taking the blocks out gives the archived file back exactly;
  `apply_walkthrough.py --check` tests this, and `diff archive-v2/<file> <file>` shows no removed
  or changed line in any of the fifteen files.
- Three kinds of block in a module: a notice under the navigation line; a note headed "Correction
  added 4 December 2026" after the paragraph, list or table that holds a statement found wrong or
  partly true; and an end section "Corrections and additions from the reconciled register" with a
  table of the corrected statements and a list of the open rows the module did not have.
- Result: 54 corrections placed; 142 open rows the walkthrough did not have are now listed (151
  listings, because a row bearing on two modules is listed in both); 7 open rows were found to be
  said by a module already in its own words; no row was left unplaced. M12 has no correction of
  its own; it gains the text in `walkthrough/extra_M12.md`. The index `README.md` gains the note
  in `walkthrough/extra_README.md`. The single-file walkthrough carries the same blocks.

| what | where |
|---|---|
| instructions the seven comparison sessions followed | `WALKTHROUGH_BRIEF.md` |
| which modules and rows each session got | `walkthrough/groups.json`, `walkthrough/rows_W1.md` to `rows_W7.md` (written by `tools/walkthrough_digest.py`) |
| their reports: one line per correction or per row | `walkthrough/W1.jsonl` to `W7.jsonl` |
| the main session's decisions on those reports: rewordings, and the module for each row no session claimed | `walkthrough/review.json` |
| text added to M12 and to the index | `walkthrough/extra_M12.md`, `walkthrough/extra_README.md` |

To change an addition, change the report line, `review.json` or the extra text, then run
`python3 -I docs/reconciliation/tools/apply_walkthrough.py`. It rebuilds every live file from
`archive-v2/`. Do not edit the blocks in the live files by hand: the next run overwrites them.
Do not edit `archive-v2/`.

One thing the additions could not mend, because nothing was to be removed: the 14 November text
of M11 (the table of settings near its end) prints the default database login and the model
server's key. The additions repeat neither. If the walkthrough is ever published, that line has
to be dealt with by the owner's decision.

## To change the register

1. Edit or add rows in `batches/<record>.jsonl` (never in `REGISTER.md` or `register/`).
2. `python3 -I docs/reconciliation/tools/apply_recheck.py` (re-applies the second-look results and
   the cross-references; safe to repeat. A correction not to be taken goes in
   `recheck/declined.json` with the reason).
3. `python3 -I docs/reconciliation/tools/check_rows.py docs/reconciliation/batches/*.jsonl`
4. `python3 -I docs/reconciliation/tools/build_register.py`

## What the second look did not cover

- 299 rows have had their quotations re-found by script and nothing more by this folder's own
  second look. (The fix triage's sessions later read every open row against the repository to
  write their items, and doubted five; that is a reading for another purpose, not a re-check.) Among the rows
  that were examined, about one in four needed a correction of a figure, a label or a sentence;
  the unexamined rows can be expected to hold a similar share of such slips.
- Nothing was run: no database, no graphics card, no model server. The 18 rows marked "cannot be
  checked here" stay so until someone has a machine with the project running.
- Part 3A §3 of the index (statements in project documents found wrong) and Part 4 (in no script;
  will not reproduce) were given to the batch sessions as sources, and rows cite them, but no
  item-by-item coverage table was made for them as it was for the threads and amendments.
- Sixteen Phase C observations are covered by a row that does not cite their label
  (`recheck/C_left_out.md` lists them).

## Decisions made with the owner

- Location `docs/reconciliation/`; row format as in the pilot (3 December 2026).
- The records hold no code; script names in the records are near-identical to the repository's.
- Nothing is committed to git unless the owner asks. Scripts and data are not changed by this
  work. The walkthrough is changed by additions only (owner's decision, 4 December 2026).

## Open points for the owner

- The untracked documents exist nowhere but in this sandbox. The owner has said they will commit
  and push them by hand; it has to happen before any rollback (triage item F-W-13).
- Whether the rebuild reuses the stored `random` exam or cuts a new, repeatable one (R-A7-01), and
  whether the answer-key fix (R-A5-14) is applied before or after the stored counts are
  reproduced. Both change every later figure. The triage puts both to the owner as decisions
  (F-A7-01, F-A5-06) with a recommendation, among 16 decisions in `docs/triage/DECISIONS.md`.
- The record files sit in `chat_docs/chat_docs/`, one level deeper than the index assumes, and
  six file names carry a `(1)` suffix. Left as they are.
- The default database password in the scripts is a guessable word; the register names where it
  is written (R-A0-11, R-E-11) and does not repeat it.

## Findings so far worth knowing

- The committed scripts are mostly the hand-corrected versions from the machine, but not
  uniformly: one file can have one of the chat's fixes and lack another (R-B-02, R-B-03).
- The two counts of hard test pairs are fully explained from stored files (R-B-05); the index's
  open thread T20 can be closed.
- One stored result table was written by a run no record shows (R-D-04).
- **The random split cannot be regenerated** (R-A7-01, recounted by the main session). The A7
  script gives the same counts on every run but different pairs, even twice in one process; the
  stored split files are the only copy. The two cold splits regenerate exactly. A replication
  must reuse the stored split files. Walkthrough module M04 said the opposite; it now carries
  the correction.
- On the random split the embedding model was trained on 208 of the 319 failed pairs as true
  treatments (R-D-31, recounted); about two thirds of the failed pairs in every split are
  treatment edges of the graph.
- 422 repoDB drugs are missed by the answer-list script because it matches on one of two possible
  identifier routes (R-A5-14, recounted).
- The graph-database container is created and re-created by hand in at least four phases; no
  script holds the command (see the first group in `recheck/see_also_groups.json`).
