# Fix triage for the rebuild of ReTraceRx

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

## Counts

224 fix items cover 288 of the 288 open rows of the reconciled register. 15 items come from the walkthrough alone and 4 from the rebuild plan alone. 50 rows are fixes the old repository already holds ([CARRY_OVER.md](CARRY_OVER.md)); 59 rows need nothing (settled by a stored file, or a deliberate absence). [ROWS.md](ROWS.md) shows where every row went.

| step | items | before the step can run | first pass | second pass | decisions | to note at first run | deferred | no action | of which must |
|---|---|---|---|---|---|---|---|---|---|
| [whole repository](steps/repo.md): the whole new repository: logins, pinned packages, run instructions, naming | 21 | 2 | 6 | 0 | 1 | 0 | 0 | 12 | 5 |
| [A0](steps/A0.md): machine and environment set-up | 4 | 2 | 1 | 0 | 0 | 0 | 0 | 1 | 3 |
| [A1](steps/A1.md): download and pin the graph, count it, choose the variant | 14 | 2 | 7 | 0 | 0 | 1 | 1 | 3 | 5 |
| [A2](steps/A2.md): one fixed table layout; pin the two outside sources; freeze the join keys | 15 | 0 | 11 | 1 | 1 | 1 | 0 | 1 | 5 |
| [A3](steps/A3.md): load the graph into the graph database | 13 | 2 | 9 | 0 | 0 | 1 | 0 | 1 | 4 |
| [A4](steps/A4.md): the list of candidate drugs | 9 | 0 | 5 | 0 | 2 | 1 | 1 | 0 | 1 |
| [A5](steps/A5.md): the answer list from repoDB, and how much of it the graph already holds | 5 | 0 | 3 | 0 | 1 | 0 | 0 | 1 | 2 |
| [A6](steps/A6.md): identifier translation tables and the rules for merging duplicate nodes | 9 | 0 | 9 | 0 | 0 | 0 | 0 | 0 | 1 |
| [A7](steps/A7.md): answer-revealing edges, the held-out test pairs, the reload without them | 15 | 0 | 11 | 1 | 1 | 0 | 0 | 2 | 3 |
| [A8](steps/A8.md): training facts for the embedding model; which drugs can reach a disease | 13 | 1 | 5 | 1 | 0 | 3 | 0 | 3 | 3 |
| [B](steps/B.md): retrieval: name linking, path search, ranking, the tool interface, its evaluation | 31 | 1 | 16 | 4 | 2 | 1 | 2 | 5 | 10 |
| [C](steps/C.md): the grounded agent, its verifier, faithfulness, baselines, calibration | 31 | 0 | 20 | 4 | 2 | 1 | 0 | 4 | 5 |
| [D](steps/D.md): the embedding baseline, the scoring harness, the final statistics | 26 | 0 | 15 | 4 | 4 | 0 | 0 | 3 | 4 |
| [E](steps/E.md): deployment, the demo, the report | 18 | 2 | 13 | 0 | 2 | 0 | 1 | 0 | 3 |
| **all** | **224** | 12 | 131 | 15 | 16 | 9 | 5 | 36 | 54 |

Of the 188 items that ask for something to be done, decided or noted: effort small 131, medium 51, large 6, unknown until run 0. 41 matter only while the present design of their part is kept. 30 need a graphics card or the model server to do or to test.

## Decisions for the owner

In build order. The options and the reasons are in [DECISIONS.md](DECISIONS.md).

| decision | step | question | recommended |
|---|---|---|---|
| [F-N-80](steps/repo.md#f-n-80) | repo | The rebuild plan builds the phases in the order A, B, C, D, E, but Phase B's ranking and Phase C's start-up check read the embedding models trained in Phase D, and Phase C's scoring runs inside Phase D's scoring script. In which order are these parts built? | Build Phase D's data preparation, training and scoring script before Phase B's ranking step. |
| [F-A2-09](steps/A2.md#f-a2-09) | A2 | Where do the two Broad files and the repoDB table come from in the rebuild, and does the new repository keep them under version control? | Copy the stored files and summary files from the old repository, check the fingerprints, keep the source files out of version control and add the note. |
| [F-A4-04](steps/A4.md#f-a4-04) | A4 | Should the A4 script go on applying its own rule for choosing one node among drug nodes that share a chemical key, with step A6 only confirming it, or should it read the choices that step A6 freezes? | A4 keeps its own rule and A6 confirms it; the re-run is removed. |
| [F-A4-05](steps/A4.md#f-a4-05) | A4 | Is the candidate list meant to hold one row per graph node, as the script makes it, or one node per Broad compound, as the old documents say? | Keep one row per graph node and correct the description. |
| [F-A5-06](steps/A5.md#f-a5-06) | A5 | The answer-list script finds a repoDB drug in the graph by one route only: the DrugBank number held in a drug node's properties. 1,227 drug nodes are instead named by their DrugBank number ('DRUGBANK:' plus the number) and carry none in their properties. No number is on both routes. 422 of the 476 unmatched repoDB drugs have such a node, all inside the main connected part of the graph. Should the rebuild match by one route or by both, and from which point? | The third option. Build the second route as a switch that is off for the first pass. The first pass reproduces the stored counts of A5 to A8, and the stored results of the later phases, on the first iteration's answer list. The switch is turned on afterwards as one labelled change, in the same second pass as the newly cut random exam (the decision of step A7), so that training and scoring are repeated once and not twice. If the owner will not pay for a first pass of the later phases, the earliest sound point for the switch is after the stored counts of A8 are reproduced. |
| [F-A7-01](steps/A7.md#f-a7-01) | A7 | The random exam (732 approved and 319 failed drug-disease pairs) cannot be made again: the script keeps rows by their position in a table whose row order changes from run to run, so the same seed, 20260727, gives the same counts and different pairs on every run. The files under data/holdout/splits/ of the old repository are the only copy. The two cold exams sort their drugs or diseases before drawing and come out with identical pairs every time. Which random exam does the rebuild use? | Do both, in order. At the first pass of A7 the stored random exam files are fixed inputs, and the script is tested on what it can reproduce: the six sizes and the two cold exams, compared as sorted pairs. The sort that makes the draw repeatable is put in at the same time, since it changes neither cold exam. The new random exam is cut afterwards as a labelled change, under a name of its own, and the stored exam is kept until every later phase has reproduced its stored random-exam results on it. |
| [F-B-10](steps/B.md#f-b-10) | B | The cap of 500 paths is applied before drugs outside the candidate list are dropped, and mending it changes the candidates that the Phase C agent is built on. When should it be mended? | After the stored Phase C figures are reproduced |
| [F-B-16](steps/B.md#f-b-16) | B | Evidence triples are written in the order the path is walked (disease, gene, drug), so a drug-gene connection appears with the gene first. Keep that order, or write each triple in the direction of its connection? | Keep the walking order and state it in the format document |
| [F-C-22](steps/C.md#f-c-22) | C | Each Phase C system lists at most 20 drugs, and the scoring appends all other drugs in alphabetical order of identifier, which sets the rank of most correct drugs. What is done with drugs a system did not list? | Reproduce the stored figures first, then score a correct drug that a system did not list as not found. |
| [F-C-24](steps/C.md#f-c-24) | C | The second baseline, which gives the model the retrieved drugs but no paths, is in no evaluation; only the web service can call it, on a request the demo page never sends. Is it brought over? | Leave it out, with the web service's import and its 'pool' variant. |
| [F-D-09](steps/D.md#f-d-09) | D | The trained embedding models were never in version control, and the folder of the exam random holds no training log. When the models are trained again in the rebuild, what counts as 'the stored embedding figures are reproduced'? | The first option. If the old model files still exist, use them once beforehand to confirm that the scoring scripts reproduce the stored tables exactly. |
| [F-D-17](steps/D.md#f-d-17) | D | About two thirds of the failed pairs of every exam are pairs the graph stores as approved treatments (208 of 319 on random, 138 of 208 on disease_cold, 217 of 323 on drug_cold), and on the exam random the embedding model was trained on those 208 as true. How should Phase D's discrimination scores treat them? | The fifth option for Phase D, after the stored figures are reproduced, whatever is chosen for the exam files in Phase A. |
| [F-D-10](steps/D.md#f-d-10) | D | The training script stops early by watching 5,000 validation facts drawn at random from all training facts; about 13 of them are treatment pairs (0.26 percent). Should the stopping rule watch treatment pairs instead? | Keep the rule as it is in the rebuild and state it; take the question up again only if the embedding baseline is kept as it is in the later work. |
| [F-D-13](steps/D.md#f-d-13) | D | Phase D scores each system in two candidate modes: 'capability' (the true drug is added to the candidate list) and 'deployment' (only the listed candidates). The old status document says the capability mode was adopted and also lists the choice as open. Which is the metric of record? | The first option. |
| [F-E-05](steps/E.md#f-e-05) | E | How are the database and the model server started for Phase E: by a Compose file, as the old start script assumed, or by the shell scripts that in fact started them? | Shell scripts only. |
| [F-W-01](steps/E.md#f-w-01) | E | Where should the three exclusion lists that step A7 writes be applied? | Serving only. |

## Items that change a figure, or may

Fixes in the second pass of their step are applied after the stored figures are reproduced, one at a time. A decision says in its recommendation when its change is made. The few fixes marked 'before' or 'first pass' fix which input or which version the step uses (a named release, a pinned version), so they have to be in place before the baseline is run; the item says why.

| item | step | when | what | changes a figure | figures affected | priority | effort |
|---|---|---|---|---|---|---|---|
| [F-C-03](steps/repo.md#f-c-03) | repo | first pass | Fix the revision of the language model and of the name-matching model, and record what was downloaded | unknown | All Phase C figures, and the name matcher's matches, if the model hub now serves other weights under the same name. The revision used for the stored figures was never recorded, so the size cannot be given. | must | small |
| [F-A1-04](steps/A1.md#f-a1-04) | A1 | before | Make the download script fetch release 2.0 by name and each file by its number | unknown | None if the host still gives the 41 files of release 2.0, since each is checked against its stored fingerprint. If it does not, no stored figure can be reproduced from a fresh download. | must | medium |
| [F-A1-11](steps/A1.md#f-a1-11) | A1 | deferred | Deferred: the claim that release 2.0 adds no treatment edges has no stored result | unknown | None from the comparison itself. Its result bears only on the stated reason for having no exam split by date in step A7; the three stored exams and their sizes do not depend on it. | could | medium |
| [F-A2-14](steps/A2.md#f-a2-14) | A2 | second pass | Store the disease match counts under honest names and replace the typed zero for cross-references | unknown | In the frozen keys file a6_keys.json the 0 typed for repoDB diseases added by cross-references becomes a measured number, expected 2 (719 found with cross-references, 717 on the native code alone). The native count 717 is added. Neither 719 nor 717 changes. | must | medium |
| [F-A2-06](steps/A2.md#f-a2-06) | A2 | note at first run | Count the non-empty descriptions in the rebuilt node table before repeating that the field is empty | unknown | No stored count moves. The statement that the description field is empty on all 190,531 nodes, which the A3 decisions file a3_decisions.json repeats, may prove false for disease, phenotype and drug nodes; how many nodes have a description is not known. | should | small |
| [F-A3-03](steps/A3.md#f-a3-03) | A3 | first pass | Pin the database image to one exact version in the import script and the container script | unknown | No count stored by step A3 depends on the version. Unknown for results of later steps that query the database, if the pinned version differs from the one they ran on; the chat record names version 5.26.28 for the first load only. | must | small |
| [F-A4-08](steps/A4.md#f-a4-08) | A4 | deferred | Retry the 66 unmatched drug-target names against the genes' alternative names | unknown | The count of target names that match no gene (66) would fall and the count of matched rows in the drug-target table would rise, by amounts not known. No later result uses that table. | could | medium |
| [F-A5-06](steps/A5.md#f-a5-06) | A5 | decision | Decide when repoDB drugs are also matched through graph nodes named by their DrugBank number | yes | With both routes: repoDB drugs matched go from 1,905 to 2,327 of 2,381; approved graph pairs from 3,969 to 4,500 before the disease merge and from 3,943 to 4,460 after it; failed graph pairs from 1,425 to 1,652. Every exam's membership and every later score change. | must | large |
| [F-A7-01](steps/A7.md#f-a7-01) | A7 | decision | Decide whether the random exam is reused from the stored files, cut anew, or both in turn | yes | A newly cut random exam keeps its sizes, 732 approved and 319 failed pairs, but holds mostly different pairs (130 to 150 of the 732 shared), so every result scored on the random exam changes, as do the 20 unreachable positives counted at step A8. | must | large |
| [F-A5-02](steps/A7.md#f-a5-02) | A7 | second pass | Count the overlap with the graph's indication edges after the disease merge, by script, and label both counts | yes | After duplicate disease nodes are merged, 3,727 of 3,943 approved graph pairs are already an indication edge of the graph and 216 are not (still 94.5%). The stored records give 3,752 of 3,969 and 217, counted before the merge. | should | small |
| [F-A8-04](steps/A8.md#f-a8-04) | A8 | note at first run | At the first run of the writing script, look at the self-loops, the identifiers and the two-way labels | unknown | If the self-loops were kept after all, the 21,728,106 training facts would rise by up to 5,761. If an identifier held a tab, rows of the training file would be misread and its row count and its 50 relation names could change. | should | small |
| [F-A8-08](steps/A8.md#f-a8-08) | A8 | second pass | Record unreachable test pairs as well as unreachable drugs per exam, under names that say which | yes | Stored counts of unreachable drugs stay 23 (disease_cold), 16 (drug_cold), 20 (random). New counts of held-out pairs on those drugs are added: 28 of 784, 32 of 916, 22 of 732. Where unreachable pairs are meant, the reported figure becomes 28, 32, 22. | should | small |
| [F-B-01](steps/B.md#f-b-01) | B | before | Install the Phase B packages from the stored version list and fix the model revision | unknown | No stored Phase B figure, because the evaluation never calls the name matcher. Another model revision or package version could change the matcher's similarity scores and so which names pass its cut-off of 0.85; the register has no count. | must | medium |
| [F-B-02](steps/B.md#f-b-02) | B | second pass | Give the name dictionary a fixed row order before it is written | unknown | The stored counts stay as they are (83,347 rows, 25,344 disease nodes). Which of two equally scored disease nodes the matcher returns may change; the register has no count of such names. | must | small |
| [F-B-03](steps/B.md#f-b-03) | B | second pass | Add a rule for equal scores to the name matcher | unknown | No stored figure. For a name with two nodes at the same score (the old status document's example is chronic kidney disease, both at 1.0) the node returned may change; the register has no count of such names. | must | small |
| [F-B-10](steps/B.md#f-b-10) | B | decision | Decide when to move the 500-path cap behind the candidate-list filter | yes | The share of reachable true drugs found by the search (0.2308, 0.2544 and 0.1949 for the three exams), the ranks that follow, and the Phase C results built on these candidates. How many diseases reach the cap is stored nowhere. | must | large |
| [F-B-04](steps/B.md#f-b-04) | B | second pass | Extend the matcher's self-test so that each of its three layers is seen to answer | unknown | No stored figure. If the spelling-tolerant layer turns out never to answer and is then mended, the node returned for misspelt names changes; the register has no count. | should | small |
| [F-B-09](steps/B.md#f-b-09) | B | note at first run | Note the candidate count for type 2 diabetes when the path search first runs | unknown | The 233 candidate drugs and 296 paths quoted for type 2 diabetes in the old Phase B status document and in the header of the Phase C smoke test; no stored file holds them. | should | small |
| [F-B-11](steps/B.md#f-b-11) | B | deferred | Count over-connected nodes over the connection types the search walks, not over all types | yes | The list of 560 over-connected nodes, of which only the 194 genes can affect a two-step path, and through it the candidates and every search and ranking figure; the register has no count of the size of the change. | should | large |
| [F-B-12](steps/B.md#f-b-12) | B | deferred | Choose the ranking weights by a stated rule instead of by looking at one disease | yes | Every figure that depends on rank in the three evaluation files (for example the share of reachable pairs ranked in the first 20: 0.0478, 0.0335 and 0.0383) and the 20 drugs handed to the agent; the share found by the search does not change. | should | large |
| [F-B-16](steps/B.md#f-b-16) | B | decision | Decide the direction in which evidence triples are written, and make the shape check able to fail | unknown | No Phase B figure. Path identifiers are computed from the triples, so turning triples round changes every identifier, and the Phase C verifier and its stored outputs are keyed on them; the register has no count. | should | small |
| [F-B-17](steps/B.md#f-b-17) | B | second pass | Turn round the four evidence phrases for drug-handling proteins | unknown | No Phase B figure. The Phase C figures made from the agent's answers could change, because the sentences are part of the agent's prompt; the register has no count. | should | small |
| [F-C-22](steps/C.md#f-c-22) | C | decision | Decide how drugs outside a system's own list are ranked when the Phase C systems are scored | yes | Mean reciprocal rank of all three Phase C systems on every exam, and the nine paired comparisons. On the hard pairs the agent's 0.0018, 0.0051 and 0.0285 would become 0, 0 and 0.0263: ranks of 20 or better are 0 of 31, 0 of 24 and 1 of 38. | must | medium |
| [F-C-12](steps/C.md#f-c-12) | C | second pass | Measure the no-paths baseline's rate and its unanswered share instead of writing them in as constants | yes | The baseline's unanswered share in the calibration files changes from 0.0 to 0.0075 (disease_cold), 0.0136 (random) and 0.0198 (drug_cold). Its rate of 1.0 and the gaps 0.7535, 0.7684 and 0.7436 are expected to stay. | should | small |
| [F-C-16](steps/C.md#f-c-16) | C | second pass | Make the chance ranker repeatable, run it on all three exams, and state 'at chance' only where figures show it | yes | The chance ranker's mean reciprocal rank on the 38 hard pairs of the random exam, stored as 0.0040 (the Phase D status document says 0.0037), takes a new fixed value; figures for the other two exams appear for the first time. | should | small |
| [F-C-20](steps/C.md#f-c-20) | C | second pass | Sort the rows before resampling so that the interval of a paired comparison does not depend on row order | yes | The interval ends of the nine paired comparisons move in the third or fourth decimal; for the agent against the embedding model on the 38 hard pairs of the random exam, from -0.0287 and +0.0354 to -0.0290 and +0.0360. The mean differences stay. | should | small |
| [F-C-25](steps/C.md#f-c-25) | C | second pass | Count a pick with confidence exactly 0.6 in one confidence group, not two | yes | The group of confidences from 0.4 to below 0.6 loses one pick on each exam: 164, 416 and 478 picks become 163, 415 and 477, and its faithful share 0.713, 0.712 and 0.684 becomes 0.712, 0.711 and 0.683. | should | small |
| [F-C-27](steps/C.md#f-c-27) | C | note at first run | When the calibration run first has the database, list the diseases with no candidates beside Phase B's empty searches | unknown | The diseases left unanswered for lack of candidates (3 on disease_cold, 11 on random, 13 on drug_cold) and the unanswered shares 0.0224, 0.0576 and 0.0595 that include them, if any turns out not to be a true empty search. | should | small |
| [F-D-17](steps/D.md#f-d-17) | D | decision | Decide how Phase D scores failed pairs that the graph itself stores as approved treatments | yes | The six discrimination scores of Phase D with their intervals and chance levels, among them the area under the ROC curve 0.437, 0.477 and 0.508 (random, disease_cold, drug_cold). Without the overlapping pairs, failed pairs fall from 319, 208 and 323 to 111, 70 and 106. | must | medium |
| [F-D-10](steps/D.md#f-d-10) | D | decision | Decide whether early stopping should watch treatment pairs and not mostly mechanism facts | yes | Only if the rule is changed: another training pass is kept for each exam, so every embedding figure of Phase D changes (0.0282, 0.0036 and 0.0111 on the primary groups), and with them Phase B's ranking score and each comparison against the embedding model. | should | medium |
| [F-D-12](steps/D.md#f-d-12) | D | second pass | Give each exam its own copy of the known treatments in the older scorer | yes | In the older scorer's per-question table for the exam drug_cold, 13 of 916 rows move by one rank position. No reported summary score changes, and the harness's tables, which already copy the set for each exam, stay as they are. | should | small |
| [F-D-15](steps/D.md#f-d-15) | D | second pass | Store chance-ranker tables for all three exams and remake the embedding-against-chance comparison from them | yes | Chance ranker's mean reciprocal rank on the primary group: 0.0040 stored for the exam random only; the old document's 0.0037, 0.0033 and 0.0014 are replaced. Embedding minus chance: stored 0.0242 (random); the old document's 0.0245, 0.0097 and 0.0003 are replaced. | should | small |
| [F-D-19](steps/D.md#f-d-19) | D | second pass | Keep a fixed order of pairs in the discrimination script so that interval ends repeat | yes | The interval ends of the six discrimination scores, not the point values: for example 0.3977 to 0.4759 stored for the exam random. The stored ends already differ from run to run by up to 0.01, so they cannot be reproduced before the fix either. | should | small |
| [F-D-21](steps/D.md#f-d-21) | D | second pass | Make the interval script give the same interval ends in every run and say which system is subtracted | unknown | Interval ends, not point values: the embedding model's 0.0282 on the exam random is stored with 0.0045 to 0.0612 and was printed as 0.0050 to 0.0632. Whether a separate random stream for each cell moves the ends further is not known. | should | small |
| [F-E-04](steps/E.md#f-e-04) | E | first pass | Install the serving environment from a file of fixed versions and never write over that file | unknown | No stored figure is made in the serving environment. If the agent is run in it for scoring, results could move with package versions; the one known difference is the data-file reader pyarrow, 24.0.0 there against 25.0.0 in the Phase C environment. | should | medium |

## The must items, in build order

The shortest list that gets the rebuild through each step with results that can be trusted. The step sheets hold these and everything else, with what to do and how to tell it is done.

| item | step | what | kind | if skipped | effort | changes a figure |
|---|---|---|---|---|---|---|
| [F-A1x-01](steps/repo.md#f-a1x-01) | repo | Write a run guide for each step as it is rebuilt, and keep it in the repository | write new | the step stops | medium | no |
| [F-W-13](steps/repo.md#f-w-13) | repo | Before the rollback, the owner commits the untracked documents of the old repository by hand | write new | a result that cannot be repeated | small | no |
| [F-A0-02](steps/repo.md#f-a0-02) | repo | Keep the database login and the model server's key in one unversioned settings file | write new | an exposed login | medium | no |
| [F-C-03](steps/repo.md#f-c-03) | repo | Fix the revision of the language model and of the name-matching model, and record what was downloaded | fix as the script is brought over | a result that cannot be repeated | small | unknown |
| [F-N-80](steps/repo.md#f-n-80) | repo | Decide where Phase D's embedding models and scoring script are built, since Phases B and C need them | owner's decision | the step stops | large | no |
| [F-A0-01](steps/A0.md#f-a0-01) | A0 | Write one script that creates the database container with both add-ons, for every later step | write new | the step stops | medium | no |
| [F-N-102](steps/A0.md#f-n-102) | A0 | List the network hosts that steps A0 and A1 must reach, and have them allowed once | write new | the step stops | small | no |
| [F-N-101](steps/A0.md#f-n-101) | A0 | Write a set-up script that builds the Phase A Python environment from pinned versions | write new | a result that cannot be repeated | medium | no |
| [F-A1-01](steps/A1.md#f-a1-01) | A1 | Carry over only the current copy of each A1 script, under its plain name | fix as the script is brought over | the step stops | small | no |
| [F-A1-04](steps/A1.md#f-a1-04) | A1 | Make the download script fetch release 2.0 by name and each file by its number | fix as the script is brought over | the step stops | medium | unknown |
| [F-A1-03](steps/A1.md#f-a1-03) | A1 | Make the download script compare every file's fingerprint with the stored download record | fix as the script is brought over | a failure nobody sees | small | no |
| [F-A1-05](steps/A1.md#f-a1-05) | A1 | Stop the download script from replacing its record with the files of one run only | fix as the script is brought over | a failure nobody sees | small | no |
| [F-A1-10](steps/A1.md#f-a1-10) | A1 | Write a script that produces the graph-variant decision file from the counts | write new | a result that cannot be repeated | medium | no |
| [F-A2-10](steps/A2.md#f-a2-10) | A2 | Write a script that records and checks fingerprints, row counts and file dates of Broad and repoDB files | write new | a result that cannot be repeated | medium | no |
| [F-A2-11](steps/A2.md#f-a2-11) | A2 | Make the Broad join check the fingerprints of its two files and stop when they differ | fix as the script is brought over | a failure nobody sees | small | no |
| [F-A2-12](steps/A2.md#f-a2-12) | A2 | Give the key probe the real Broad file names and make it stop when a file is missing | fix as the script is brought over | a failure nobody sees | small | no |
| [F-A2-14](steps/A2.md#f-a2-14) | A2 | Store the disease match counts under honest names and replace the typed zero for cross-references | fix as the script is brought over | a wrong figure | medium | unknown |
| [F-A2-09](steps/A2.md#f-a2-09) | A2 | Decide where the Broad and repoDB source files come from and whether the new repository stores them | owner's decision | a result that cannot be repeated | small | no |
| [F-A3-01](steps/A3.md#f-a3-01) | A3 | Make the script that lists nodes outside the graph's main body find its input file unaided | fix as the script is brought over | the step stops | small | no |
| [F-A3-02](steps/A3.md#f-a3-02) | A3 | Export the import files to a folder the user owns, so no ownership change is typed by hand | fix as the script is brought over | the step stops | medium | no |
| [F-A3-03](steps/A3.md#f-a3-03) | A3 | Pin the database image to one exact version in the import script and the container script | fix as the script is brought over | a result that cannot be repeated | small | unknown |
| [F-A3-13](steps/A3.md#f-a3-13) | A3 | At the first import, note whether the final import script runs through every stage unaided | note at first run | the step stops | small | no |
| [F-A4-01](steps/A4.md#f-a4-01) | A4 | At the first run of the candidate-list script, compare its counts and two stored tables with the old ones | note at first run | a wrong figure | small | no |
| [F-A5-01](steps/A5.md#f-a5-01) | A5 | Make the answer-list script's disease check exact and remove its fixed, wrongly attributed warning | fix as the script is brought over | a failure nobody sees | small | no |
| [F-A5-06](steps/A5.md#f-a5-06) | A5 | Decide when repoDB drugs are also matched through graph nodes named by their DrugBank number | owner's decision | a wrong figure | large | yes |
| [F-A6-06](steps/A6.md#f-a6-06) | A6 | Make the A6 checks exact, unskippable and aware of ratification before they say 'A6 complete' | fix as the script is brought over | a failure nobody sees | medium | no |
| [F-A7-04](steps/A7.md#f-a7-04) | A7 | Replace the merge check that cannot fail and extend it to the failed pairs | fix as the script is brought over | a failure nobody sees | small | no |
| [F-A7-05](steps/A7.md#f-a7-05) | A7 | Make the A7 gate check all six exam files, not only the headline exam | fix as the script is brought over | a failure nobody sees | medium | no |
| [F-A7-01](steps/A7.md#f-a7-01) | A7 | Decide whether the random exam is reused from the stored files, cut anew, or both in turn | owner's decision | a result that cannot be repeated | large | yes |
| [F-A8-07](steps/A8.md#f-a8-07) | A8 | Write the run order for step A8, with each input and the step that makes it | write new | the step stops | small | no |
| [F-A8-01](steps/A8.md#f-a8-01) | A8 | Make the verification's third check look for the seven removed relation names as the training file spells them | fix as the script is brought over | a failure nobody sees | small | no |
| [F-A8-12](steps/A8.md#f-a8-12) | A8 | At the first reachability run, note the add-on's version, its notices and the memory used | note at first run | the step stops | small | no |
| [F-B-01](steps/B.md#f-b-01) | B B0 | Install the Phase B packages from the stored version list and fix the model revision | fix as the script is brought over | a result that cannot be repeated | medium | unknown |
| [F-B-23](steps/B.md#f-b-23) | B | Write the run instructions for Phase B, with every hand step and its order | write new | a result that cannot be repeated | medium | no |
| [F-B-05](steps/B.md#f-b-05) | B B3 | Make the session helper and the discovery script stop on a missing add-on or the wrong graph | fix as the script is brought over | a failure nobody sees | small | no |
| [F-B-06](steps/B.md#f-b-06) | B B3 | Point the discovery script at the real count table and stop when the counts are missing | fix as the script is brought over | a failure nobody sees | small | no |
| [F-B-07](steps/B.md#f-b-07) | B B3 | Make the search and ranking settings files required and remove the scripts' stale built-in defaults | fix as the script is brought over | a failure nobody sees | small | no |
| [F-B-14](steps/B.md#f-b-14) | B B4 | Stop the ranking when the trained embedding model is missing, unless graph-only ranking is asked for | fix as the script is brought over | a failure nobody sees | small | no |
| [F-W-02](steps/B.md#f-w-02) | B B4 | Make the ranking script stop when its settings file or the embedding step's summary file is missing | fix as the script is brought over | a failure nobody sees | small | no |
| [F-B-02](steps/B.md#f-b-02) | B B1 | Give the name dictionary a fixed row order before it is written | fix as the script is brought over | a result that cannot be repeated | small | unknown |
| [F-B-03](steps/B.md#f-b-03) | B B2 | Add a rule for equal scores to the name matcher | fix as the script is brought over | a result that cannot be repeated | small | unknown |
| [F-B-10](steps/B.md#f-b-10) | B B3 | Decide when to move the 500-path cap behind the candidate-list filter | owner's decision | a wrong figure | large | yes |
| [F-C-02](steps/C.md#f-c-02) | C C1 | Make the served model the stated backend of every Phase C run and record it in each result file | fix as the script is brought over | a wrong figure | small | no |
| [F-C-21](steps/C.md#f-c-21) | C C3 | Store one agent run per exam and score faithfulness, calibration and ranking from that one run | write new | a result that cannot be repeated | medium | no |
| [F-C-14](steps/C.md#f-c-14) | C C5 | Put the exam into the name of the scoring script's per-question table so that runs stop replacing each other | fix as the script is brought over | a failure nobody sees | small | no |
| [F-C-19](steps/C.md#f-c-19) | C C5 | Make the paired-comparison script write its table, add a driver for the nine comparisons, and drop its ready-made conclusion | fix as the script is brought over | a result that cannot be repeated | medium | no |
| [F-C-22](steps/C.md#f-c-22) | C C5 | Decide how drugs outside a system's own list are ranked when the Phase C systems are scored | owner's decision | a wrong figure | medium | yes |
| [F-D-05](steps/D.md#f-d-05) | D D2 | Give the training script the settings that made the stored models: 300 passes and a batch of 8,192 | fix as the script is brought over | a wrong figure | small | no |
| [F-D-06](steps/D.md#f-d-06) | D D2 | Stop a training run from silently resuming an old snapshot of the same name | fix as the script is brought over | a failure nobody sees | small | no |
| [F-D-09](steps/D.md#f-d-09) | D D2 | Decide what counts as reproducing the embedding figures when the trained models must be made again | owner's decision | a result that cannot be repeated | medium | no |
| [F-D-17](steps/D.md#f-d-17) | D D5 | Decide how Phase D scores failed pairs that the graph itself stores as approved treatments | owner's decision | a wrong figure | medium | yes |
| [F-E-01](steps/E.md#f-e-01) | E E0 | Read the database password in Phase E under the same variable name as every other script | fix as the script is brought over | the step stops | small | no |
| [F-E-06](steps/E.md#f-e-06) | E E1 | Send the key when waiting for the model server, and print the real file names | fix as the script is brought over | the step stops | small | no |
| [F-E-05](steps/E.md#f-e-05) | E E1 | Choose one way to start the Phase E services and make it run from a fresh machine | owner's decision | the step stops | medium | no |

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
