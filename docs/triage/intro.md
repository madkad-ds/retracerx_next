This is the work list for rebuilding the first iteration of ReTraceRx from scratch: what has to
be fixed, written new or decided, in the order the rebuild meets it. It is made from the
reconciled register in [docs/reconciliation/](../reconciliation/REGISTER.md), which lists every
discrepancy and trap found by comparing the fifteen chat records with the repository and the
walkthrough. The register says what is wrong. This document says what to do about it, when, and
how much it matters.

This page (everything except the tables under "Counts" and after) is `intro.md` and `outro.md`
in this folder; the tables and all the other documents are generated from the item files by
`tools/build_triage.py`.

## What it is tailored to

The owner's direction of 4 December 2026 (in full in [CONVENTIONS.md](CONVENTIONS.md)):

- The project is rebuilt in a repository that starts empty. The first-iteration repository is
  kept beside it and is only read.
- Scripts are brought over one at a time, at the step that needs them, and changed as they are
  brought over.
- The old documents (the four status documents, the README, the report, the how-to guides) are
  not carried over. New ones are written as the rebuild goes.
- The steps are built in their original order: Phase A (steps A0 to A8, the data foundations),
  then B (retrieval), C (the grounded agent), D (the embedding baseline and the scoring) and E
  (serving and the demo).
- Phase A is rebuilt in the sandbox (12 ARM processor cores, 15 GB of memory, no graphics card).
  Later phases need a machine with a graphics card.

Tailoring changes three things compared with a general list of fixes:

1. **The order is the build order**, not a ranking by importance. Each step has its own sheet.
2. **Many rows need no action**, because the thing they describe is not carried over (an error in
   an old document) or is done anyway (files that must be made again). They are kept, with the
   reason, so that nothing disappears; errors in old documents become a checklist for the new
   documents.
3. **Each step is done in two passes.** The only reference numbers are the ones stored in the old
   repository. A fix that changes a number while the step is being rebuilt cannot be told from a
   new mistake. So: first the fixes that change no figure; then the stored figures are
   reproduced (the *baseline*); then the fixes that do change a figure, one at a time, each with
   the change it is expected to make.

Three things are deliberately **not** tailored. The register itself is unchanged. Whether a fix
changes a figure is taken from the register rows and is not adjusted to make the plan easier.
And a row that needs no action is still listed, with its reason.

## What it leaves out

- **The capability checks.** The checks that are to show which new capability is worth building
  are kept by the owner in a separate document. No item here describes or proposes one. Where an
  item matters only while the present design of its part is kept (the path search, the ranking,
  the agent's prompt and verifier), the item says so and nothing more.
- **The rollback and the rebuild themselves.** Nothing was run, no script or data file was
  changed, and nothing was committed to make this triage.

## How to read a step sheet

Each sheet in [steps/](steps/) has the same sections, in the order the work is done:

| section | what is in it |
|---|---|
| 1. Before the step can run | things without which the step cannot be run from the new repository, or stops part-way: a missing script, a command that was typed by hand and never written down |
| 2. First pass | fixes that change no figure, made as each script is brought over |
| 3. Baseline | the stored figures the rebuilt step has to reproduce, and the file of the old repository each is stored in |
| 4. Second pass | fixes that change a figure, or may; applied one at a time after the baseline is reproduced |
| 5. Decisions for the owner | choices that are not the rebuilder's to make; given in full in [DECISIONS.md](DECISIONS.md) |
| 6. To note when the step first runs | questions the register could not answer without a running machine; nothing to change beforehand |
| 7. Deferred | real, but not worth doing during the rebuild |
| 8. No action in a rebuild | rows that a rebuild makes pointless, with the reason |

A sheet ends with the fixes the old repository already holds for that step: nothing to change,
but the version brought over must be the one with the fix.

The words used on every item:

- **Fix item**: one piece of work, named `F-<record>-<number>` after its first register row
  (`F-W-…` for an item that comes from the walkthrough alone, `F-N-…` for one that comes from
  the rebuild plan alone). Several register rows about the same piece of work make one item.
- **Figure**: any number the project stores as a result or reports: a count in a stored summary
  file, a score, the size of an exam. An **exam** is one of the three sets of held-out test
  questions (`random`, `disease_cold`, `drug_cold`).
- **Priority**. *Must*: without it the step stops, or a figure that later steps or reported
  results rest on is wrong, cannot be repeated or fails without a message, or a login is exposed.
  *Should*: the same kinds of harm on something nothing later rests on, or text that would
  probably make the person running the step do the wrong thing. *Could*: worth doing only if
  cheap while the file is open.
- **Effort**, judged from reading the script. *Small*: one script, a few lines; the test needs no
  long run. *Medium*: a small new script, or changes that must agree across several scripts, or a
  test that needs the step run again. *Large*: needs design, or a long run (a database reload, a
  training run), or makes later steps be done again. *Unknown until run*: cannot be judged
  without running the step.
- **Changes a figure**: *yes*, *no*, or *unknown* (the register could not tell without running
  the step). Unknown is treated as yes for the order of work: second pass.
- **Done when**: a test a person can carry out, normally a stored count reproduced or a command
  that now stops with a message.

## The documents

| file | what it is |
|---|---|
| this page | overview, counts, the decisions in short, the items that change a figure, the must items |
| [steps/](steps/) | one sheet per build step: `repo` (the whole new repository), `A0` to `A8`, `B`, `C`, `D`, `E` |
| [DECISIONS.md](DECISIONS.md) | every choice that is the owner's, with options, consequences and a recommendation |
| [CARRY_OVER.md](CARRY_OVER.md) | fixes the old repository already holds, by file, and how to tell the fixed version |
| [DOCS_CHECKLIST.md](DOCS_CHECKLIST.md) | what the new documents have to get right, from the errors in the old ones |
| [ROWS.md](ROWS.md) | every one of the 397 register rows and where it went |
| [CONVENTIONS.md](CONVENTIONS.md) | the fields, the allowed values and the rubrics the items were written to |
| [HANDOVER.md](HANDOVER.md) | how the triage was made and checked, and how to change an item |
