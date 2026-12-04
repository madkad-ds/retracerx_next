## Changes that reach across steps

The two-pass rule is written step by step, but a few changes made at one step alter what later
steps read. For these, "after the baseline" does not mean "after the baseline of the step the
change is made in". It means after the baseline of **the last step whose stored figures depend on
the thing being changed**. Each such item says this in its own text; this section puts them side
by side, because a step sheet read on its own could suggest otherwise.

| change | made at | what it alters later | when to make it |
|---|---|---|---|
| A second route for finding repoDB drugs in the graph ([F-A5-06](steps/A5.md#f-a5-06), a decision) | A5 | The answer list grows (approved graph pairs from 3,969 to 4,500), so every exam, the training facts of step A8 and every score of Phases B, C and D change | Built as a switch that stays off. Turned on only after Phases B to D have reproduced their stored results on the first iteration's answer list. If the owner will not pay for that first pass of the later phases, not before the stored counts of A8 are reproduced |
| A newly cut `random` exam ([F-A7-01](steps/A7.md#f-a7-01), a decision) | A7 | Every result scored on the `random` exam, and the 20 unreachable drugs counted at A8 | The stored exam files are a fixed input for the first pass. The new exam is cut under a name of its own, at the same time as the switch above, so that training and scoring are repeated once and not twice |
| The cap of 500 paths moved behind the candidate filter ([F-B-10](steps/B.md#f-b-10), a decision), with the two items that wait on it ([F-B-11](steps/B.md#f-b-11), [F-B-12](steps/B.md#f-b-12)) | B | The 20 drugs handed to the agent, so every Phase C figure | After the stored Phase C figures are reproduced |
| The four evidence phrases turned round ([F-B-17](steps/B.md#f-b-17)) | B | The sentences are part of the agent's prompt, so the agent's answers may change | After the stored Phase B and Phase C figures are reproduced |
| Drugs a system did not list are scored as not found ([F-C-22](steps/C.md#f-c-22), a decision) | C | The Phase C ranking scores, and the Phase D tables that compare systems | After the stored Phase C figures are reproduced; Phase D then reports the new scores as a labelled change |
| The chance ranker made repeatable ([F-C-16](steps/C.md#f-c-16)) | C | Phase D's comparison of the embedding model with chance ([F-D-15](steps/D.md#f-d-15)) | F-C-16 in the second pass of Phase C; F-D-15 after it |

The other second-pass items stay inside their own step: they add a count, rename a stored key or
fix an order, and the items say which old key is kept so that later scripts still read it
([F-A2-14](steps/A2.md#f-a2-14), [F-A5-02](steps/A7.md#f-a5-02), [F-A8-08](steps/A8.md#f-a8-08)
in Phase A).

Two more things follow from the way the phases depend on each other:

- **The build order is not simply A, B, C, D, E.** Phase B's ranking and Phase C's start-up check
  read the embedding models that Phase D trains, and Phase C's scoring runs inside Phase D's
  scoring script. Decision [F-N-80](steps/repo.md#f-n-80) recommends building Phase D's data
  preparation, training and scoring script before Phase B's ranking step. The machine with a
  graphics card is then needed from that point of Phase B, not from Phase D.
- **Figures that depend on a retrained embedding model will not match to the last decimal.** The
  trained model files were never in version control. Decision [F-D-09](steps/D.md#f-d-09) proposes
  what counts as "reproduced" in that case: an exact match for every count that does not depend
  on the model, and for the scores a stored value inside the new 95% interval. The same holds for
  the Phase B and Phase C figures that use the model's score. If the owner still has the old model
  files, they give one exact check of the scoring scripts beforehand.

## How this triage was made and checked

1. **Rules first.** [CONVENTIONS.md](CONVENTIONS.md) fixes the fields, the allowed values and the
   rubrics for priority and effort; `tools/triage_digest.py` cut the register into one packet per
   session.
2. **Eleven sessions**, each with its packet, the register rows in full and the old repository to
   read: ten for the fifteen chat records (T01 to T10) and one (T11) that looked for walkthrough
   items no register row covers. Each wrote a file of items in `items/`. Every item has to name
   the place in the old repository it is about, with a quoted line.
3. **A checker** (`tools/check_items.py`) tests every item file: every open row placed exactly
   once, allowed values only, every quoted line found within five lines of the place named, a
   reason wherever an item's "changes a figure" differs from its rows. The last run shows
   288 of 288 open rows placed and no problem.
4. **A second look.** The main session read all 82 items that are a must, change a figure or are
   a decision, and compared the decisions with each other across steps. A separate session read
   71 of the other 141 items against their rows and the scripts: all 36
   no-action items and every third of the rest. Its findings are in
   `second_look/sample_findings.jsonl`.
5. **Changes from the second look** are in `review.json`, laid over the sessions' files, which are
   left as written. Every changed item carries a line "Changed at the second look" with the
   reason. The sampling session found 62 of its 71 items in order and questioned nine: three where the item's
   text said more than its row or the script supports, and six on a label. The main session tested
   each against the row or the script and all nine held; none overturned what an item asks for.
   One finding was mechanical: ten items rated a hidden failure or an unrepeatable result as a
   could, which the rubric does not allow. All ten are now a should, the checker now tests the
   pairing, and a like test of the other pairings changed one more impact word (F-D-14). One of the
   ten, F-D-19, was also relabelled as changing a figure, in line with the two like items on
   resampling order. In all, `review.json` holds 29 changes to 28 items.

## Register rows corrected along the way

Five sessions found that a register row said less, or something else, than the repository
shows. Each was tested again by the main session (two by counting from stored tables) and the
row was corrected through the register's own re-check record
(`docs/reconciliation/recheck/main.jsonl`); the walkthrough additions were regenerated from it.
No row changed between open and closed, so the register still has 288 open rows.

| row | what was corrected | effect on the triage |
|---|---|---|
| [R-A1-03](../reconciliation/register/A1.md#r-a1-03) | The working download command is not "written nowhere": the gene-file diagnosis script prints it, under the name of the copy of the download script that lacks the option | [F-A1-02](steps/A1.md#f-a1-02) keeps that printed hint in step with the carried file name |
| [R-A3-01](../reconciliation/register/A3.md#r-a3-01) | The assumption about the file's name is in three places of the script, not one | [F-A3-01](steps/A3.md#f-a3-01) mends all three |
| [R-A5-06](../reconciliation/register/A5.md#r-a5-06) | Whether 3,713 counts pairs or edge rows can be settled from the stored removal list: 3,752 joined rows for 3,752 pairs, so it counts pairs. "Changes a figure" went from unknown to no | [F-A5-03](steps/A5.md#f-a5-03) is a small safety test, not a figure-changing fix |
| [R-A6-13](../reconciliation/register/A6.md#r-a6-13) | The shared structure keys can be counted from the raw Broad files: 56 keys, 31 of the 3,395 named drug nodes. Only names can change, not the count. "Changes a figure" went from unknown to no | [F-A6-08](steps/A6.md#f-a6-08) is in the first pass |
| [R-B-24](../reconciliation/register/B.md#r-b-24) | The evidence sentences are part of the agent's prompt, so rewording them may change Phase C figures. "Changes a figure" went from no to unknown | [F-B-17](steps/B.md#f-b-17) is in the second pass and waits for the Phase C baseline |

## Limits

- **Nothing was run.** Effort is judged from reading the scripts, and "done when" tests are
  written, not tried. The first run of each step may show work that no item foresees; the
  "to note when the step first runs" items mark where that is most likely.
- **The triage is as good as the register.** A discrepancy the register missed is missing here
  too, apart from the items the walkthrough session and the main session added. The register's
  own limits are in its [hand-over note](../reconciliation/HANDOVER.md).
- **Some expected figures were counted for this triage from stored tables**, not produced by the
  changed script, for example the sizes after the second matching route in F-A5-06 or the number
  of pairs a newly cut exam shares with the stored one in F-A7-01. The main session counted again
  the ones behind F-A5-06 (1,227 nodes named by DrugBank number, 422 of the 476 unmatched repoDB
  drugs, 2,327 of 2,381 with both routes) and the two corrected rows above. The others are a
  session's own count and are to be treated as expectations, to be confirmed when the fix is made.
- **Phases B to E are coarser than Phase A.** Their items come from the rows and a reading of the
  scripts, without the line-by-line pass Phase A had, and many of them matter only while the
  present design of the path search, the ranking and the agent is kept. Those are labelled; which
  parts are kept is for the capability work, which is in a separate document and not here.
- **Priorities follow the rubric, not a view of what the owner cares about most.** A must is a
  must because of what breaks without it. The decisions are where the owner's own weighing comes
  in.
