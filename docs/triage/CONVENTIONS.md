# Fix triage for the rebuild: how the items are made

This folder holds the fix triage: a work list, in build order, of what has to be fixed, written
or decided when the first iteration of ReTraceRx is rebuilt from scratch. It is made from the
reconciled register in `docs/reconciliation/` and does not change it.

## The plan the triage is tailored to

The project owner's direction of 4 December 2026:

- The project is rebuilt in a repository that starts empty. The first-iteration repository (this
  one) is kept beside it as a reference that is only read.
- Scripts are brought over from the old repository one at a time, at the step that needs them,
  and are changed as they are brought over. Nothing is copied wholesale.
- The old documents (the four status documents in `docs/status/`, the README, the report, the
  how-to guides) are not carried over. New documents are written as the rebuild goes.
- The steps are built in their original order: Phase A (A0 to A8, the data foundations), then
  B (retrieval), C (the grounded agent), D (the embedding baseline and the scoring) and E
  (serving and the demo).
- Phase A is rebuilt in a sandbox with 12 processor cores of the ARM type, 15 GB of memory, no
  graphics card, and Docker. The graph is downloaded afresh. Later phases need a machine with a
  graphics card.
- The checks that are to show which new capability is worth building are **not part of this
  triage**. The owner keeps them in a separate document. No item here describes, proposes or
  designs such a check.

Two rules follow, and every item is written to fit them.

1. **Baseline first.** The only reference numbers are the counts and results stored in the old
   repository. If a fix changes a number while the step is being rebuilt, a fix cannot be told
   from a new mistake. So each step is done in two passes: first the fixes that change no stored
   or reported figure, then the stored figures are reproduced, then the fixes that do change a
   figure, one at a time, each with the change it is expected to make.
2. **Whether a fix changes a figure is a fact about the fix**, not about the plan. It is taken
   from the register rows and is not adjusted to make the plan easier.

## Words

- **Row**: one entry of the reconciled register, for example `R-A7-01`. A row is *open* when its
  verdict is `confirmed`, `contradicted` or `cannot_check`.
- **Fix item**: one piece of work. Several rows that describe the same piece of work make one
  item. Every open row belongs to exactly one item.
- **Figure**: any number the project stores as a result or reports: a count in a stored summary
  file, a score, the size of an exam.
- **Step**: `A0` to `A8`, `B`, `C`, `D`, `E`, or `repo` for work that concerns the whole new
  repository and no single step (logins written into files, pinned packages, run instructions,
  the naming of script versions).
- **Exam**: one of the three sets of held-out test questions (`random`, `disease_cold`,
  `drug_cold`).

## Files

- `packets/T01.md` … : what each triage session was given (written by `tools/triage_digest.py`).
- `items/T01.jsonl` … : what each session wrote. This is the source. `items/main.jsonl` holds the
  items the main session added.
- `tools/check_items.py`: tests the item files.
- `tools/build_triage.py`: writes the readable documents from the item files.
- `TRIAGE.md`, `steps/`, `DECISIONS.md`, `CARRY_OVER.md`, `DOCS_CHECKLIST.md`, `ROWS.md`:
  generated; not edited by hand.

## Lines in an item file

One JSON object per line. Four kinds, told apart by `type`.

### `item`

| field | content |
|---|---|
| `id` | `F-<record>-<nn>`, for example `F-A1-03`; the record is that of the item's first row. `F-W-<nn>` for an item that comes from the walkthrough alone, `F-N-<nn>` for one that comes from the rebuild plan alone |
| `step` | the build step where the work is done: `A0` … `A8`, `B`, `C`, `D`, `E`, `repo` |
| `substep` | for B to E, the sub-step, for example `B3`; otherwise `""` |
| `title` | what is to be done, as an instruction in plain words, at most 18 words |
| `rows` | the register rows this item covers (the session's own rows) |
| `group` | the group label from the packet (`G01` …) if the rows belong to a group of rows about the same thing under several records; otherwise `""` |
| `disposition` | one of the six values below |
| `changes_figure` | `yes`, `no` or `unknown`: would doing this change a stored or reported figure? |
| `differs_from_rows` | required when `changes_figure` is not what the rows say (see the checker rule below): one sentence saying why |
| `figures` | when `changes_figure` is `yes` or `unknown`: which figures, and the expected size of the change where the register has a count. At most 45 words. Otherwise `""` |
| `priority` | `must`, `should` or `could` (rubric below); `-` allowed only for `moot` |
| `effort` | `S`, `M`, `L` or `unknown` (rubric below); `-` allowed only for `moot` |
| `effort_basis` | what the effort class rests on: the lines to change, a new script, a long run. At most 30 words |
| `impact` | the main thing that goes wrong if the item is skipped: one of the seven values below |
| `if_skipped` | one sentence, at most 35 words, saying what happens in the rebuild if this is not done |
| `what_to_do` | the change, in at most 90 words: which script, where in it, what it should do afterwards. For `observe`: what to look at when the step first runs and what each outcome would mean. For `moot` and `defer`: `""` |
| `done_when` | the test that shows the item is done, at most 45 words. For a fix that changes no figure this is normally a stored count reproduced. `""` for `moot` |
| `depends_on` | list of item ids from the same file, or register row ids (`R-…`) when the other piece of work belongs to another session; the builder turns a row id into the item that covers it |
| `needs` | list drawn from `database`, `gpu`, `model_server`, `network`: what doing or testing the item needs beyond Python and the files. May be empty |
| `waits_for_capability` | `yes` if the item matters only if the present design of that part is kept (the path search, the ranking, the agent's prompt and verifier); `no` if it is needed whatever is built next. Phase A items are normally `no`. Say nothing more about it |
| `evidence` | list of `{"path", "line", "snippet"}`: where in the old repository the change goes. The snippet must be copied from that file within five lines of that line. Required for every `fix_on_carry` item of Phase A; optional elsewhere |
| `decision` | for `decide` only: `{"question", "options": [{"option", "consequence"}], "recommend", "why"}` |
| `moot_kind`, `moot_reason` | for `moot` only: one of the kinds below, and one sentence |
| `docs_note` | when a row is an error in an old document: what the new document has to get right, at most 45 words. Otherwise `""` |
| `walkthrough` | for `F-W` items only: where the walkthrough has the point, for example `["M12 A7"]` or `["M07 traps, line 251"]` |

**Dispositions**

| value | meaning |
|---|---|
| `fix_on_carry` | change the old script as it is brought over |
| `write_new` | something that does not exist has to be written: a script for a step that was typed by hand, a missing script, run instructions |
| `decide` | the owner has to choose before the work can be done. The item gives the options and a recommendation; `what_to_do` and `effort` describe the recommended option |
| `observe` | nothing to change now. A question the register could not answer without a running machine; the item says what to note when the step first runs. It is about whether the rebuilt step behaves as the old one did or as its script says, never about which new capability to build |
| `moot` | no action in a rebuild, with the reason |
| `defer` | real, but not worth doing during the rebuild; `if_skipped` says what is lived with and `done_when` says when to come back to it |

**Kinds of `moot`**: `old_document` (the error is only in a document that is not carried over;
give `docs_note`), `rebuilt_anyway` (a rebuild does this by its nature, for example making again
the files that were kept out of version control), `superseded` (another item removes the cause;
name it in `depends_on`), `not_carried` (it concerns a script or part that is not brought over),
`other`.

A wrong statement **inside a script** (a comment, usage text, a printed message) is not
`old_document`: the script is carried over, so it is `fix_on_carry`.

**Impact**

| value | meaning |
|---|---|
| `stops` | the step cannot be run, or stops part-way |
| `wrong_figure` | the step finishes and a stored or reported number is wrong, or means something other than its label says |
| `unrepeatable` | a second run gives a different result, or the result cannot be made again at all |
| `hidden_failure` | a failure passes without a message, or a check cannot fail |
| `misleads` | text (a comment, a message, a document) tells the person running the step something untrue |
| `security` | a login or key is exposed |
| `upkeep` | clutter that costs time later: dead scripts, two versions of a file, unused settings |

**Priority**

- `must`: the impact is `stops`; or it is `wrong_figure`, `unrepeatable` or `hidden_failure` on
  something that later steps or reported results rest on; or it is `security`.
- `should`: the same kinds of impact on something nothing later rests on; or text that would
  probably make the person running the step do the wrong thing.
- `could`: everything else. Worth doing only if cheap while the file is open.

**Effort**, judged from reading the script (nothing is run to make this triage)

- `S`: one script, a few lines, or one sentence of a new document; the test needs no long run.
- `M`: a small new script, or changes that have to agree across several scripts, or a fix whose
  test needs the step run again.
- `L`: needs design, or a long run (a database reload, a training run), or makes later steps be
  done again.
- `unknown`: cannot be judged without running the step.

### `attach`

For an open row that belongs to a group whose item is written by another session, when the row
needs no work of its own at this step beyond what that item does:

```json
{"type": "attach", "row": "R-B-06", "group": "G01", "adds": "what this row adds for its step, at most 40 words"}
```

If the row needs work of its own, write an `item` for it instead and give the group label in
`group`.

### `carry`

One for every row of the session whose verdict is `fixed_in_repo`. The old repository already
holds the fix; the line says how to tell that the version carried over is the fixed one.

```json
{"type": "carry", "row": "R-A3-07", "script": "scripts/a3_import.sh", "check": "at most 40 words: what to look for in the file", "evidence": {"path": "scripts/a3_import.sh", "line": 41, "snippet": "copied text"}}
```

`script` may be `""` and `evidence` may be left out when the fix is not in a script.

### `baseline`

A stored figure that a step has to reproduce before any fix that changes a figure is applied.

```json
{"type": "baseline", "step": "A2", "what": "nodes in the cleaned graph", "value": "190,531", "path": "data/manifest/a2_canon_manifest.json", "find": "190531"}
```

`path` is a text file of the old repository (JSON, CSV, Markdown) and `find` is text that occurs
in it exactly; the checker looks for it.

## What the checker tests

- every line is valid and has its required fields with allowed values;
- every open row of the session's records is in exactly one `item` or `attach` line, and every
  `fixed_in_repo` row has a `carry` line;
- `changes_figure` agrees with the rows (`yes` if any row says yes; otherwise `unknown` if any
  says unknown; otherwise `no`), or `differs_from_rows` says why not;
- every `depends_on` entry is an item of the same file or an existing register row;
- every `evidence` snippet is found at its line, and every `baseline` text in its file;
- the word limits, with a quarter's tolerance.

## Rules for the text

Whole sentences, written for a person who is new to the project and will do the work. Every
figure with what it counts. A file is named by what it is as well as by its name the first time
it appears in an item. No label is used bare: say "the Phase A status document's item C-3", not
"C-3". No password, token or key is copied anywhere; name the place it is written.
