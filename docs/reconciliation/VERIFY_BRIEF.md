# Brief for re-checking rows of the reconciled register

The rows in `docs/reconciliation/batches/*.jsonl` were each written by one session working alone.
Their quotations have been re-found by a script, so a row cannot be wrong about *what a line
says*. It can still be wrong about what the line *means*, about a count, or about what follows
from it. Your job is to try to show each row on your list wrong, and to report honestly whether
you could.

Read `docs/reconciliation/CONVENTIONS.md` first (the fields, the verdicts, the deliberate
absences).

## For each row id on your list

1. Read the row from its batch file (`batches/<record>.jsonl`; the record is the middle part of
   the id).
2. Open the repository files it cites yourself and read around the cited lines: the whole
   function, the callers, the place the value is used. Do not rely on the row's snippet.
3. Where the row gives a figure worked out from a data file, work it out again with your own
   code, written from the description of what is being counted, not copied from the row.
4. Where the row says something is absent, or in no script, or never read, search for it under
   other names and in other folders (`scripts/`, `data/`, `artifacts/`, `docs/`, `tests/`, the
   repository root, and `git log --all --name-only` for files that were once committed).
5. Look for the innocent explanation: a later line that undoes the problem, a caller that passes
   the right value, a stored file that makes a hand step unnecessary, a default nobody uses.
6. Judge the labels too: is `verdict` right, is `kind` right, and are
   `changes_results_if_fixed` and `blocks_rerun` justified by what you saw?
7. Search the chat record only if the row's account of what the records say looks doubtful. The
   record files are in `chat_docs/chat_docs/`; the parts of each record are mapped in
   CONVENTIONS, "Where each section of a record is".

## What to write

One JSON object per line, one per row on your list, to the output file named in your task:

```json
{"id": "R-A7-03", "outcome": "holds", "note": "…", "corrected": {}}
```

- `outcome`: `holds` (you tried and could not fault it), `holds_with_correction` (the substance
  stands but a figure, a label or a sentence is wrong), `does_not_hold` (the row's main claim is
  wrong), `could_not_test` (needs the database, the graphics card, the network or a file that is
  not stored).
- `note`: plain sentences, at most 70 words: what you opened or recounted, and what you found.
  For anything but `holds`, say exactly what is wrong and what is right.
- `corrected`: for `holds_with_correction` and `does_not_hold`, the fields of the row that should
  change, with their new values (for example `{"verdict": "resolved", "repo_shows": "…"}`).
  Empty otherwise. New text follows the plain-words rule of the batch brief.

## Limits

Write only your output file. Do not edit any batch file, script, data file or document. Run no
pipeline script, start no service, use no network, make no git commit; reading git history is
allowed. Work in memory and write nothing else to disk except in a scratch folder outside the
repository. Copy no password, token or key anywhere.

End with at most 150 words: counts by outcome, and the rows that did not simply hold.
