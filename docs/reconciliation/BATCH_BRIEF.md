# Brief for one batch of the reconciled register

You are checking the chat records of one or more records of the ReTraceRx project against the
repository, and writing the result as rows of a register. You work alone, in a fresh session; the
only things that reach the next session are the files you write and a short closing summary.

Read `docs/reconciliation/CONVENTIONS.md` first. It defines what a row is, every field, the
verdicts, and the checker. Do not restate it; follow it.

## The work, per record

1. **Orient.** Read §2 (outcome in brief) of the record. It is ten to fifteen lines.
2. **Collect claims** from the sections named in your task: §5 deliverables, §8 problems and
   corrections (all subsections), §9 open items, §10 re-run recipe (especially §10.2 commands,
   §10.5 traps already solved, §10.6 what may differ on a fresh machine), §12.3 the row-by-row
   comparison with the project's documents, and Appendix D (one-off commands in no script).
   Read these in full. Do not read the Appendix C and Appendix E parts; search them with grep
   only when you need the wording of a quotation.
3. **Collect what the index says about this record.** Search index parts 3A, 3B, 4, 5A and 7
   (`RETRACERX_CHATDOC_INDEX_*`) for the record's name followed by a section sign, for example
   `A7 §`, and for the scripts of the step. Index-level claims (a statement in a project document
   found wrong, a step in no script, a result that will not reproduce, an open thread `T…`, an
   amendment `AM…`) become rows too, filed under the record they concern.
4. **Test each claim against the repository.** Scripts are flat in `scripts/` and carry their
   step as a prefix (`a7_…`, `b3_…`). Data is under `data/`, results under `artifacts/`, the
   project's own status documents under `docs/status/`. Open the script and find the line. For a
   fix described in the chat, decide from the line itself whether the repository copy has the
   fix. For a hand step or one-off command, look for a script or stored file that makes it
   unnecessary. For a deliverable, check that it exists under that name or a near name. For a
   figure, read it from the stored file where one exists.
5. **Match the walkthrough.** Search `docs/walkthrough/M12-register-and-extensions.md` and the
   "Discrepancies and traps" section of the module for the step (`docs/walkthrough/M0*.md`,
   `M1*.md`) for the same item, and fill `m12`. Search; do not read the modules through.
6. **Write rows** to `docs/reconciliation/batches/<record>.jsonl`, one file per record, one JSON
   object per line, ids `R-<record>-01` upward. If the file already has rows, read them, do not
   repeat them, and continue the numbering.
7. **Run the checker** on each file you wrote and correct every problem it reports. A row whose
   evidence cannot be made to pass is rewritten with evidence that does, or removed.

## Rules of judgement

- **One row per thing.** The same problem often appears as a failed run, an erratum in a status
  document and an observation of the records' author. That is one row with all the labels in
  `source_ids`.
- **Say only what you saw.** `repo_shows` states what is at the cited line or in the cited file.
  If you did not open it, you do not know it. If the claim needs the database, the GPU or the
  original machine, the verdict is `cannot_check`, with what would settle it.
- **Fixed is worth a row.** A fix that reached the repository is recorded briefly
  (`fixed_in_repo`), because a reader of the chat records would otherwise expect the problem.
- **Mark by first written source.** If a status document in `docs/status/` records it, `status`.
  If only the chat records do, `chat`. If you found it yourself in the code, `new`; such a row
  needs repository evidence and no record evidence.
- **Plain words.** `title`, `chat_says` and `repo_shows` are read by people new to the project.
  Write whole sentences, name a file by what it is as well as its name, and give a figure its
  scope. No bare labels (see CONVENTIONS, "Labels collide").
- **Do not pad.** A long chat may give forty rows and a two-turn chat three.

## Limits

- Read anything in the repository. Write only your batch files under
  `docs/reconciliation/batches/`. Change no script, data file, document or record.
- Run no pipeline script, start no service, use no network, and make no git commit.
- Python for checks: `python3 -I` with the standard library reads CSV and JSON. For Parquet use
  the scratch interpreter named in your task (it has polars). If it is missing, mark the row
  `cannot_check` and say that the Parquet file was not read.
- Copy no password, token or key into a row.

## Things known before you start

- The scripts `a4_broad_join.py`, `a5_key_probe.py`, `a6_dis_headroom.py` and `a6_freeze_keys.py`
  were written and run in chat A2. `a8_edgeless_check.py` belongs to chat A7. Step 5 of A3 (the
  reload of the graph without the answer-revealing edges) ran inside chat A7.
- The repository has three scripts with a `_2` suffix (`a1_pin_okg_2.py`, `a1_census_okg_2.py`,
  `a2_source_policy_2.py`) whose origin is not yet explained.
- The deliberate absences are listed in CONVENTIONS.

## Closing summary

End with at most 250 words: rows written per file and by verdict; the five rows that matter most
to someone re-running the project, by id and title; any section you could not read or claim you
left out and why; anything you are unsure of. The rows themselves stay in the files.
