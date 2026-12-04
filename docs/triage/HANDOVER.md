# Fix triage: state of the work and how to change it

Read this first in any new session that is to change the triage. Start reading the triage itself
at [TRIAGE.md](TRIAGE.md).

**Last updated:** 4 December 2026. **The triage is built and has had its second look.** It awaits
the owner's review and the owner's answers to the decisions in [DECISIONS.md](DECISIONS.md).
Nothing here is committed to git; the owner commits and pushes by hand.

## What was asked for

The owner's words of 4 December 2026, in short: a fix triage tailored to rebuilding the first
iteration from scratch in this repository rolled back to empty, with the old repository and the
documents as a reference beside it, Phase A done in the sandbox. The capability checks are kept in
a separate document that the owner builds later; **no item here may describe or propose one**.
The triage changes no script and no data file, and runs nothing.

Not started, and not to be started without the owner's word: the rollback and the rebuild, the
document of capability checks, the plan for the capability iteration.

## What is where

| what | where |
|---|---|
| the rules: fields, allowed values, rubrics for priority and effort | `CONVENTIONS.md` |
| the instructions each session followed | `SESSION_BRIEF.md` |
| what each session was given (written by `tools/triage_digest.py`) | `packets/T01.md` to `T11.md`, `packets/sessions.json` |
| **the source**: the items as the sessions wrote them, one JSON object per line | `items/T01.jsonl` to `T11.jsonl` |
| the main session's own item | `items/main.jsonl` |
| the walkthrough session's table of which walkthrough items a row covers | `items/T11_coverage.md` |
| **the second look's changes**, laid over the item files | `review.json` |
| the list given to the sampling session, and its findings | `second_look/sample_list.md`, `second_look/sample_findings.jsonl` |
| the hand-written parts of `TRIAGE.md` | `intro.md` (top), `outro.md` (bottom) |
| the checker and the builder | `tools/check_items.py`, `tools/build_triage.py` |
| generated, never edited by hand | `TRIAGE.md`, `steps/*.md`, `DECISIONS.md`, `CARRY_OVER.md`, `DOCS_CHECKLIST.md`, `ROWS.md` |

Sessions and their records: T01 = A0, A1, A1x; T02 = A2; T03 = A3, A4; T04 = A5, A6; T05 = A7;
T06 = A8, A8x; T07 = B; T08 = C; T09 = D; T10 = E; T11 = walkthrough items no row covers.

## To change an item

Do not edit the generated documents, and leave the sessions' files in `items/` as written.

1. Add an entry to the list `changes` in `review.json`:

   ```json
   {"item": "F-A3-03",
    "set": {"priority": "should", "place": "first", "place_why": "…"},
    "why": "the reason, shown on the item under 'Changed at the second look'"}
   ```

   `set` may hold any field of an item. Two fields exist only here: `place` (`before`, `first` or
   `second`) puts a fix in a section other than the one its labels would give, and `place_why`,
   which is then required, says why. `review.json` can also move an attached row to another item
   (`attach_to`), and drop or add a baseline figure (`drop_baseline`, `add_baseline`); the
   builder's heading comment gives the forms.
2. A new item of the main session's own goes into `items/main.jsonl` with an id `F-N-<number>`
   (01, 80, 101 and 102 are taken).
3. `python3 -I docs/triage/tools/check_items.py --all` must end with "288 of 288 open rows placed"
   and "0 problems". Lines marked NOTE do not fail the run (see below).
4. `python3 -I docs/triage/tools/build_triage.py` writes every readable document again.

One trap: in `depends_on`, an item id must be an item of the same file. For a dependency on
another session's item, give a register row of that item; the builder turns it into the item.

To run a session again (for example after register rows of its records change), run
`tools/triage_digest.py` and give a fresh session `SESSION_BRIEF.md` with its packet; it continues
from the rows not yet placed. Launch a few sessions at a time: eleven at once ran into the usage
limit.

## State of the checks

- Checker: 288 of 288 open rows placed, 0 problems. Its notes are the five row doubts, all dealt
  with (next section), and three texts changed at the second look that are longer than the word
  limit the sessions were held to. The checker also fails an item that pairs the impact
  `wrong_figure`, `unrepeatable` or `hidden_failure` with the priority `could`.
- The main session read every must item, every figure-changing item and every decision (82
  items). A separate session read 71 of the other items (all 36 no-action items and every third of
  the rest): 62 in order, nine questioned (three problems, six doubts). All nine were tested by the
  main session, held, and are mended in `review.json`. It also counted ten items whose impact and
  priority did not fit the rubric; all ten are mended and the checker now tests that pairing.
- `review.json` holds 29 changes to 28 items. The larger ones: two decisions that
  asked the same question became one (F-A2-09, with F-A4-09 now only the fetch script); five fixes
  that pin a version or an input were moved out of the second pass, each with its reason; F-W-13
  became a task, since the owner has answered it; F-D-15 now waits on the right item.
- Searched the item files, `review.json` and the generated documents for text shaped like a
  database login setting, a key option on a command line, a bearer token or a quoted password
  assignment. The only matches are folder paths of the database (`neo4j/import`, `neo4j/data`,
  `neo4j/plugins`). The search goes by shape, not by the values themselves: a search for the
  values written in the old scripts was not made. Secrets are named by the place they are
  written, never repeated. The sampling session, reading its 71 items, found none copied either.

## Register rows corrected

Five rows of the register were corrected through its re-check record
(`docs/reconciliation/recheck/main.jsonl`) after sessions here doubted them: R-A1-03, R-A3-01,
R-A5-06, R-A6-13, R-B-24. The table is at the end of [TRIAGE.md](TRIAGE.md). The register and
the walkthrough additions were regenerated; one sentence of the walkthrough addition for M12 was
reworded in its source (`docs/reconciliation/walkthrough/extra_M12.md`) to agree with R-A1-03.
The packets in `packets/` were written before these corrections and still show the rows as they
were; run `tools/triage_digest.py` again before giving a packet to a new session.

## Open points for the owner

- The 16 decisions in [DECISIONS.md](DECISIONS.md). The ones that shape the whole rebuild:
  the build order ([F-N-80](steps/repo.md#f-n-80)), when the answer-list fix and the new random
  exam are applied ([F-A5-06](steps/A5.md#f-a5-06), [F-A7-01](steps/A7.md#f-a7-01)), and what
  counts as reproducing figures that depend on a retrained model
  ([F-D-09](steps/D.md#f-d-09)).
- Before any rollback: commit the untracked documents ([F-W-13](steps/repo.md#f-w-13)). In this
  sandbox they exist nowhere else.
- Network: the sandbox cannot yet reach the graph's download host or the model hub. Items that
  need the network are labelled.
