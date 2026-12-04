# Brief for comparing walkthrough modules with the reconciled register

The walkthrough in `docs/walkthrough/` (modules M00 to M12) was written on 14 November 2026 from
the code and the stored files. The reconciled register in `docs/reconciliation/` was built
afterwards from the records of the chats that built the project, and it found things the
walkthrough does not have, and at least one walkthrough sentence that is wrong. The project owner
has asked for the walkthrough to be corrected **by adding to it only**: nothing already written is
removed or reworded.

You do not edit the walkthrough. You report what needs a correction; the main session checks
your report and writes the additions.

## What you are given

- Your modules: named in your task. Read each one in full, from `docs/walkthrough/`.
- Your rows: `docs/reconciliation/walkthrough/rows_<your session>.md`, a digest of the register
  rows that bear on your modules. Each block gives the row's labels, what the repository shows,
  the note of the second look if there was one, and the files the row cites. The full row,
  with what the chat records say and the quoted evidence, is in
  `docs/reconciliation/register/<record>.md` (the record is the middle part of the row id).

Words in the labels: a row is OPEN when its verdict is `confirmed`, `contradicted` or
`cannot_check` (the problem is still there, or cannot be ruled out here); it is closed when the
verdict is `fixed_in_repo`, `resolved` or `deliberate`. `walkthrough: none` means the session
that wrote the row found the point neither in module M12 nor in the module's "Discrepancies and
traps" section. `walkthrough: C15` names the M12 item that already has it;
`walkthrough: module M07` means only that module's own trap list has it.

Deliberate absences, which are not errors: there is no `phaseC/` folder; the Phase E dashboard
script was dropped; the demo-picking script was used once and removed; `data/canon/` and the
trained models are kept out of git; the blinded-plausibility step was dropped; the D6 summary
table was put together by hand; `scripts/d8_error_analysis.py` was added later and is not
committed.

## Task A: statements in the module that need a correction

Go through each module section by section, including "The short version", the tables, "How the
code does it", "Files to read" and "Discrepancies and traps". For every statement of fact (a
count, what a script does, what is stored and where, the order to run things in, what a document
says, whether something can be rebuilt), ask whether a row in your digest shows it to be

- `wrong`: the repository or the stored data say otherwise;
- `partly_true`: true for some cases and stated for all (for example true of two splits out of
  three), or missing a condition without which a reader would be misled;
- `out_of_date`: overtaken by something the register established (for example a question the
  module leaves open that a row has since settled).

Before you report a statement, **confirm it against the repository yourself**: open the script
and read the function, or recount from the stored file. The row can be the one that is wrong. If
you find that, report it as a `row_doubt` line and do not report a correction.

Report a correction also when you notice, without any row, that a module statement contradicts
the code or a stored file; give `"rows": []` and say in `checked` what you opened.

Do not report: wording or style; a statement the module already qualifies correctly in the same
section; a statement that agrees with the row; a difference that is only a matter of emphasis.
Expect few corrections per module. An empty list is an acceptable result if you looked.

## Task B: rows the module does not have

For every row in your digest that is OPEN with `walkthrough: none`, write one `row` line saying
which of these is true:

- `add`: a reader of one of your modules needs to know this and the module does not say it
  anywhere. Give the module and the number of the section it belongs under (the number at the
  start of a `## ` heading; use `"traps"` if no numbered section fits).
- `already_said`: the module does tell the reader this, in its own words. Give the module and
  the line.
- `not_this_module`: the row is about something none of your modules covers.

Search the module text for the row's script names and figures before choosing `add`.

## What to write

One JSON object per line, to `docs/reconciliation/walkthrough/<your session>.jsonl`. **Append
each line as soon as you have it**; do not hold results until the end. Three kinds of line:

```json
{"type": "correction", "module": "M04", "line": 114, "quote": "re-running gives identical exams", "what": "partly_true", "rows": ["R-A7-01"], "correction": "…", "checked": "…"}
{"type": "row", "row": "R-A7-05", "disposition": "add", "module": "M04", "section": "4"}
{"type": "row", "row": "R-A7-06", "disposition": "already_said", "module": "M04", "line": 187}
{"type": "row", "row": "R-A0-03", "disposition": "not_this_module"}
{"type": "row_doubt", "row": "R-A7-09", "note": "…"}
```

- `line`: the line number in the module file under `docs/walkthrough/`.
- `quote`: 20 to 200 characters copied exactly from that line (copy, do not retype), enough to
  identify the statement. Markdown marks inside it stay as they are.
- `correction`: what is right, in at most 90 words, written for a reader new to the project:
  whole sentences, every figure with what it counts, a file named by what it is as well as its
  name, no term the module has not defined unless you define it. Say what is right; do not
  describe how you found it. Copy no password, token or key.
- `checked`: at most 40 words on what you opened or recounted to confirm it.
- One correction per statement. If the same wrong statement appears in two places in a module,
  write two lines.

## Limits

Write only your output file. Do not edit the walkthrough, any batch file, script, data file or
document. Run no pipeline script, start no service, use no network, make no git commit; reading
git history is allowed. For Parquet files use the scratch Python named in your task; write
nothing else to disk except in a scratch folder outside the repository.

End with at most 120 words: how many corrections, how many rows by disposition, any row doubts,
and anything you could not check.
