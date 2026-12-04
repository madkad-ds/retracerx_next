# Brief for a triage session

You turn the open rows of one part of the reconciled register into fix items for a rebuild of
the project from scratch. Read `docs/triage/CONVENTIONS.md` first, in full: it gives the plan
the triage is tailored to, the fields, the allowed values and the rubrics. This brief says how
to work.

## What you are given

- Your packet: `docs/triage/packets/<your session>.md`. It lists your records, the groups your
  rows belong to, every open row in short form, the rows already fixed in the repository, and
  the rows left out.
- The full rows, with what the chat records say and the quoted evidence:
  `docs/reconciliation/register/<record>.md`.
- The old repository itself: `scripts/`, `data/`, `artifacts/`, `docs/status/`.
- The walkthrough, `docs/walkthrough/`, if you need to understand what a step is for. Module M00
  is the orientation; your task names the modules that cover your steps.

## How to work

1. Read the packet through once before writing anything. Rows that describe the same piece of
   work become one item; note which ones.
2. Work record by record, in build order. For each piece of work:
   - **Phase A sessions**: open the script at the lines the rows cite and read the function, so
     that `what_to_do`, `effort` and `evidence` rest on the code and not on the row's wording.
   - **Sessions for B, C, D, E**: the rows' own fields are enough for most items. Open a script
     when the effort or the place of the change cannot be judged without it.
3. Choose the disposition by asking, in this order:
   - Is it only an error in an old document that is not carried over? Then `moot`, kind
     `old_document`, with a `docs_note` saying what the new document must get right. Merge
     several such rows about one document passage or one subject into one item.
   - Does a rebuild do it anyway (files kept out of version control that must be made again)?
     Then `moot`, kind `rebuilt_anyway`, unless something must be written so that the rebuild
     can do it, in which case `write_new`.
   - Is there a real choice with consequences for later figures or for the design? Then
     `decide`.
   - Can it only be settled by running the step? Then `observe`.
   - Otherwise `fix_on_carry` or `write_new`; or `defer` if it is real but not worth doing
     during the rebuild.
4. For each step of your records, write `baseline` lines for the stored figures the step has to
   reproduce: the counts in that step's stored summary file under `data/manifest/` (or, for B to
   E, the headline figures in the stored result files under `data/` and `artifacts/`). Give the
   few figures that would show the step came out the same; not every number in the file.
5. Write one `carry` line for every row listed in your packet as already fixed in the
   repository.
6. For a row in a group owned by another session, write an `attach` line, or an item of your own
   if the row needs work of its own at your step.

**Append each line to your output file as soon as you have it.** Do not hold results until the
end. If your output file already has lines when you start, an earlier run was cut off: read it,
keep what is there, and go on with the rows that are not yet placed.

## Judgement

- **Priority, effort and impact follow the rubrics in the conventions.** When in doubt between
  two priorities, ask what the next step would be built on.
- **`changes_figure` comes from the rows.** If you disagree with the rows after reading the
  code, say why in `differs_from_rows`.
- **`done_when` is a test a person can carry out**: a stored count reproduced, a command that
  now stops with a message, a file that is now written. Not "the fix is applied".
- **`depends_on`**: give it when an item cannot be done, or cannot be tested, before another.
  Use a register row id for work that belongs to another session.
- **The row can be wrong.** About one row in four that was looked at a second time needed a
  correction. If the code does not show what the row says, write the item from the code and say
  so in a final line `{"type": "row_doubt", "row": "R-…", "note": "…"}`.
- **No capability checks.** Do not propose a check, experiment or measurement meant to find out
  which new capability is worth building, and do not rank capability ideas. If an item matters
  only while the present design of a part is kept, set `waits_for_capability` to `yes` and say
  no more.

## Before you finish

Run the checker on your file and mend what it reports:

```bash
cd /Users/madkad/retracerx_next && python3 -I docs/triage/tools/check_items.py docs/triage/items/<your session>.jsonl
```

## Limits

Write only your output file. Do not edit any script, data file, document, register row or
walkthrough file. Run no pipeline script, start no service, use no network, make no git commit;
reading git history is allowed. For Parquet files use the scratch Python named in your task.
Copy no password, token or key.

End with at most 120 words: how many items by disposition, how many decisions, any row doubts,
and anything you could not judge.
