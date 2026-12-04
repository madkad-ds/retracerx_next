# M6 · The KGE baseline (D1/D2) — the non-LLM model the agent is measured against

> **ReTraceRx walkthrough, module 6 of 12.** Prev: [M5 · The database, physically](M05-database-physically.md) · Next: [M7 · Retrieval & the contract](M07-retrieval-and-contract.md)

<!-- register-addition:start -->

> **Added 4 December 2026.** This module has been compared with the reconciled register in [docs/reconciliation/](../reconciliation/REGISTER.md). 2 statements below carry a correction note directly underneath, and 6 further points are listed in the last section, "Corrections and additions from the reconciled register". The text written on 14 November 2026 is unchanged.

<!-- register-addition:end -->

## The short version

Before claiming that a language-model agent adds anything, the project needs to know how well a standard method without a language model does on the same exam. That method is a knowledge-graph embedding model: it learns a list of numbers for every node in the graph and uses them to score how plausible a missing connection is. One such model, of a type called RotatE, was trained for each of the three exams from [M4](M04-leakage-circularity-holdouts.md).

Four things in this module decide whether the comparison is fair:

- The baseline is given known treatment facts to learn from, but only those outside the exam. The graph the agent reads keeps none.
- For the two "cold" exams, everything known about each held-out drug or disease is withheld, not just the exam pairs.
- The model can only score drugs and diseases it met during training, which creates a small group of questions it cannot attempt.
- Training ran until the model stopped improving on a small check set, not for a fixed length.

How the baseline scored is the subject of [M10](M10-evaluation-matrix.md). In brief, it is weak on the questions that matter. The trained model files are not in this repository; only their record files are.

## Words used in this module

- **Triple**: one fact written as start node, connection name, end node. Example: (a drug, `DRG-GEN__TARGET`, a gene).
- **Indication**: an approved use of a drug for a disease. An indication triple is a "this drug treats this disease" fact.
- **Mechanism triples**: every triple in the filtered graph. They describe biology (drug acts on gene, gene is linked to disease) and contain no treatment facts.
- **Embedding**: a list of numbers a model learns to stand for one node or one kind of connection.
- **Knowledge-graph embedding model (KGE)**: a model that learns embeddings so that true triples score higher than made-up ones.
- **Held-out pair**: a drug–disease pair set aside as an exam question ([M4](M04-leakage-circularity-holdouts.md)).
- **Split**: one of the three exams: `random`, `drug_cold`, `disease_cold`.
- **Cold**: the model has seen no treatment facts at all about the held-out drug (drug-cold) or disease (disease-cold).
- **Vocabulary**: the set of nodes and connection names that appear in a model's training data.
- **Factory**: the name the PyKEEN library (the toolkit used for training) gives to a packaged set of triples plus the numbering of every node and connection name.
- **Epoch**: one full pass over all the training triples.
- **Loss**: the number the training process tries to make smaller; it measures how badly the model currently separates true triples from made-up ones.
- **Validation set**: a small sample of data kept aside during training and used only to check progress.
- **Early stopping**: ending training when the check on the validation set stops improving.
- **MRR and Hits@10**: two ways to score a ranked list. Both are defined in section 6.

## 1. What is a knowledge-graph embedding model, and why does the project need one?

**The idea.** Give every node a position in a mathematical space, and give every kind of connection a rule for moving between positions. Adjust all of these until, for every true triple, applying the connection's rule to the start node's position lands near the end node's position. Once trained, the model can be asked about a triple it never saw: apply the rule, see how close you land, and report that closeness as a score. A high score means "this would fit the pattern of the graph".

**RotatE** is one such model. Each node's position is a list of 256 complex numbers, and each connection's rule is a rotation of that list. A triple scores well when rotating the start node's position lands near the end node's position.

**How it learns.** For each true triple the model is also shown a corrupted copy, with one end replaced by a randomly chosen node. It is adjusted so that the true triple scores higher than the corrupted one. Here, one corrupted copy is made per true triple.

**Why the project needs it.** Two reasons:

- **As the comparison.** A result such as "the agent recovers few new treatments" means little without knowing what a standard, well-understood method recovers on the same questions. This model is that reference point.
- **As an ingredient.** The retrieval stage ([M7](M07-retrieval-and-contract.md)) uses this model's score as one of three inputs when it orders candidate drugs. This is why the baseline is trained before retrieval is built, even though it is labelled "Phase D" and retrieval is "Phase B". The same saved model file serves both purposes; a second copy is never trained.

## 2. What the baseline is allowed to see

The filtered graph contains no drug–disease edges at all ([M4](M04-leakage-circularity-holdouts.md)). An embedding model trained on that graph alone would never see an example of "treats", so it would have no rule for that connection and could not score a single exam question.

The project resolves this with a deliberate difference between the two systems:

| | Baseline model | Agent's retrieval graph |
|---|---|---|
| Mechanism triples (21,728,106) | yes | yes |
| Treatment facts outside the exam | **yes, added back** | no |
| Treatment facts in the exam | no | no |

**Why the baseline gets treatment facts back.** It learns from examples. Without examples of the "treats" connection there is nothing to learn.

**Why the retrieval graph does not.** The agent does not learn from the graph; it reads it at question time. Any drug–disease edge left in the graph would be a one-step path from a disease straight to a drug, which is reading an answer rather than reasoning through biology.

**Why this is still a fair comparison.** Neither system ever sees an exam pair. That is the one condition both must meet, and both do.

**Where the treatment facts come from.** They are rebuilt from the list of edges that M4 removed, [removed_edge_ids.csv](../../data/holdout/removed_edge_ids.csv):

1. Take the 57,601 rows that are drug-to-disease indications.
2. Rewrite disease identifiers that are duplicates of another disease node to the one chosen identifier. The graph has 21 medical concepts that each appear as two disease nodes ([M3](M03-sources-and-identity.md)), and the exam uses only the chosen one. This step rewrites 22 identifiers and merges 41 rows that become identical, leaving **57,560** treatment facts.
3. Remove the exam's share (next section).
4. Add what remains to the mechanism triples.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "The graph has 21 medical concepts that each appear as two disease nodes". This is true only in part. Of the 21 medical concepts in the disease merge table, 20 appear as two disease nodes and one appears as three. That is why the rewrite covers 22 identifiers although there are 21 concepts: each two-node concept has one identifier that is not the chosen one, and the three-node concept has two. Register row: [R-D-15](../reconciliation/register/D.md#r-d-15).

<!-- register-addition:end -->

Step 2 must come before step 3. If the exam's share were removed first, an exam pair written with the other identifier of the same disease would not match, would stay in the training data, and the model would be trained on an exam answer under a different name. The numbers in steps 1 and 2 were recomputed for this walkthrough from the committed files and match.

## 3. What "cold" requires: withholding everything about the held-out drug or disease

How much is removed in step 3 depends on the exam, and the rule is different for the cold exams.

| | random | drug_cold | disease_cold |
|---|---|---|---|
| Exam pairs | 732 | 916 | 784 |
| What is withheld from training | those exact pairs | every treatment fact about any of the 318 held-out drugs | every treatment fact about any of the 134 held-out diseases |
| Treatment facts removed | 693 | 5,493 | 5,707 |
| Treatment facts kept for training | 56,867 | 52,067 | 51,853 |
| Total training triples | 21,784,973 | 21,780,173 | 21,779,959 |

The kept and total figures are from each exam's `d1_meta.json`; the removed figures are 57,560 minus the kept figure.

**Why the cold rule is wider.** The disease-cold exam asks: "here is a disease with no known treatments; what might treat it?" Suppose only the 784 exam pairs were withheld. The 134 exam diseases have many other known treatments that are not exam questions. Those would stay in training, and the model would learn where each exam disease sits relative to drugs. It would then be answering a much easier question than the one posed. The exam would look cold and not be.

The numbers show the size of the difference. For disease-cold, 5,707 treatment facts are removed. Only 751 of them are exam pairs. The other 4,956 are other known treatments of the same 134 diseases. For drug-cold, 5,493 are removed, of which 889 are exam pairs.

**Why "removed" is smaller than "exam pairs" for the random exam.** 693 were removed although there are 732 exam pairs. The other 39 exam pairs were never in the graph's own list of treatments, so there was nothing to remove. These are pairs of the kind M4 calls graph-independent.

Because each exam withholds a different set, each exam needs its own trained model. Using the random exam's model on the disease-cold exam would hand it thousands of withheld facts.

## 4. Why the model cannot score what it never saw

An embedding model has a position only for nodes that appeared in at least one training triple. A drug or disease that appeared in none has no position, and no score can be computed for it. Models with this limit are called **transductive**: they can reason about new connections between known nodes, but not about new nodes.

When the exam questions are packaged, any pair whose drug or disease is missing from the training vocabulary is set aside. The count per exam, from `d1_meta.json`:

| | random | drug_cold | disease_cold |
|---|---|---|---|
| Exam pairs | 732 | 916 | 784 |
| Pairs the model can be asked | 727 | 903 | 783 |
| Pairs set aside (missing from vocabulary) | 5 | 13 | 1 |

**This is not the same group as the "unreachable" drugs from M4, and the two must not be swapped.**

| Group | What defines it | random | drug_cold | disease_cold |
|---|---|---|---|---|
| Missing from vocabulary | Drug or disease appears in no training triple | 5 pairs | 13 pairs | 1 pair |
| Unreachable (M4) | Drug has no route of any length to any disease in the filtered graph | 22 pairs, 20 drugs | 32 pairs, 16 drugs | 28 pairs, 23 drugs |

The unreachable figures are from the evaluation outputs in `artifacts/d3_eval/`. Note the units: 20, 16 and 23 are counts of drugs; one unreachable drug can appear in several exam pairs, which is why the pair counts are larger.

Why the first group is so much smaller: a drug left with no edges in the filtered graph is unreachable, but if some of its treatment facts are in the training share, it still appears in training triples and so has a position. It is "known" to the model while being a drug the graph offers no evidence about. Checked for this walkthrough: every pair in the first group has a drug that is also in the second group, so the first group sits entirely inside the second.

**Which one caps the score.** The larger one. The evaluation ([M10](M10-evaluation-matrix.md)) treats every exam pair with an unreachable drug as a question nobody could answer from the graph, counts it as a ceiling, and does not score it. It finds those pairs by looking the drug up in the list of unreachable drugs that M4 saved, `a8_unreachable_drugs.parquet`. Using the smaller group instead would make the achievable score look higher than it is.

## 5. One stored direction, two questions: mirrored triples

The training file stores each edge once, in one direction ([M5](M05-database-physically.md)). Two things need the other direction as well:

- Some kinds of edge have no real direction ("gene is associated with disease" reads the same from either end), so the model should treat them the same both ways.
- The exam asks "which drug for this disease?", which runs from the end of an indication triple back to its start.

The PyKEEN library handles both with an option called inverse triples. For every connection name it creates a mirrored twin, and for every training triple (start, connection, end) it also trains on (end, mirrored connection, start). Nothing is duplicated on disk; the mirroring happens in memory when the training data is packaged.

The consequence you will see in the logs: the training data has 51 connection names (50 from the filtered graph plus the indication name), and the model works with 102.

## 6. How training ran and how it was stopped

**Settings.** The same for all three models: RotatE, 256 numbers per node, the Adam optimiser with a step size of 0.001, one corrupted triple per true triple, 8,192 triples per update step, and a fixed random starting number (seed) of 42. This seed is separate from the seed 20260727 that fixed the exams.

**The check set.** 5,000 triples are picked at random from the training data and kept out of training. They are never taken from the exam questions, so the exam plays no part in deciding when to stop.

**The stopping rule.** Every 10 epochs the model is tested on the check set. If the result has not improved by at least 0.2% for three tests in a row, training ends and the model is restored to the state at its best test (the restoring is as described in the Phase D STATUS record; the model files are not here to inspect). An upper limit of 300 epochs was set and never reached.

**What happened**, from `results.json` for the two cold models and from the Phase D STATUS record for the random model:

| | random | drug_cold | disease_cold |
|---|---|---|---|
| Best test at epoch | 60 | 80 | 100 |
| Training ended at epoch | 90 | 110 | 130 |
| Check-set score at best (MRR) | about 0.198 | 0.197 | 0.190 |
| Final loss | 0.0443 | 0.0439 | 0.0436 |
| Training time | not recorded | 234 minutes | 276 minutes |

**The scores printed at the end of training are a health check only.** The training tool reports two standard scores:

- **MRR (mean reciprocal rank)**: for each test question, find the position of the correct answer in the model's ranked list, take one divided by that position, and average. An answer ranked first contributes 1, tenth contributes 0.1.
- **Hits@10**: the share of test questions whose correct answer is in the top 10.

As computed by the training tool, the correct answer competes against all of roughly 190,000 nodes in the graph, including genes and anatomy terms that could never be a drug. The project's real evaluation ranks only candidate drugs and separates questions by type. So these figures show that training worked. They are not results.

| Recorded in `d2_meta.json` | random | drug_cold | disease_cold |
|---|---|---|---|
| MRR against all nodes | 0.0673 | 0.0300 | 0.0282 |
| Hits@10 against all nodes | 0.1389 | 0.0537 | 0.0549 |

## How the code does it

**Building the training data** ([d1_assemble_kge_data.py](../../scripts/d1_assemble_kge_data.py)).

- `derive_indication_relation()` works out how the indication connection must be spelled by copying the spelling pattern from a surviving drug connection in the training file, giving `DRG-DIS__INDICATION` with a hyphen ([lines 50-67](../../scripts/d1_assemble_kge_data.py#L50-L67)). [M5](M05-database-physically.md) explains why the spelling matters. The function also asserts that this name is absent from the mechanism triples, which confirms that the treatment edges really were removed.
- `build_disease_remap()` and `apply_remap()` do the duplicate-disease rewrite ([lines 71-91](../../scripts/d1_assemble_kge_data.py#L71-L91)); `main()` applies it to the treatment facts before any exam is processed ([lines 176-186](../../scripts/d1_assemble_kge_data.py#L176-L186)).
- The three withholding rules from section 3 are at [lines 106-119](../../scripts/d1_assemble_kge_data.py#L106-L119).
- The training data is packaged with mirrored triples switched on at [line 135](../../scripts/d1_assemble_kge_data.py#L135). The exam questions are packaged with the same node numbering, keeping only pairs whose drug and disease are both in the vocabulary ([lines 138-151](../../scripts/d1_assemble_kge_data.py#L138-L151)).
- The record file [d1_meta.json](../../artifacts/kge_data/disease_cold/d1_meta.json) is written per exam. It lists the spelling of the indication name, the counts, and the pairs that were set aside.

**The checks on that data.** The Phase D STATUS calls these "GD1" and lists four as passing. In the code they are of two kinds:

| Check | How it is enforced |
|---|---|
| No exam pair is in the training data | Hard stop in code ([lines 123-125](../../scripts/d1_assemble_kge_data.py#L123-L125)) |
| The indication name is in the training vocabulary | Hard stop in code ([line 153](../../scripts/d1_assemble_kge_data.py#L153)) |
| Training total equals 21,728,106 plus the treatment facts kept | Not checked by code. It holds in all three `d1_meta.json` files (verified by arithmetic for this walkthrough) |
| The duplicate-disease rewrite was applied first | Not checked by code. The script prints the number rewritten (22) |

**Training** ([d2_train_kge.py](../../scripts/d2_train_kge.py)).

- `load_factories()` loads the packaged data that the previous step saved and refuses to continue if mirrored triples are off ([lines 43-50](../../scripts/d2_train_kge.py#L43-L50)). It never rebuilds the data, because rebuilding could number the nodes differently from the packaged exam questions.
- The check set is carved at [lines 68-82](../../scripts/d2_train_kge.py#L68-L82). It is done by hand because the library's own splitting function switches mirrored triples off without saying so (failure D2-1 in the Phase D STATUS).
- The training call with the stopping rule is at [lines 87-99](../../scripts/d2_train_kge.py#L87-L99). A snapshot is saved every 10 epochs so an interrupted run can resume.
- The record file [d2_meta.json](../../artifacts/kge_rotate_disease_cold/d2_meta.json) is written at [lines 112-117](../../scripts/d2_train_kge.py#L112-L117).

**A wiring test** ([d2_verify_ranking.py](../../scripts/d2_verify_ranking.py)). For one exam disease it asks the model to rank drugs, keeps only the 1,565 candidate drugs, and prints where the correct drug landed. It proves that the saved model, the indication name, the "which drug for this disease" direction and the candidate list all connect. It is not an evaluation.

**A leftover diagnostic** ([check_a8_reachability.py](../../scripts/check_a8_reachability.py)). It was written to find out why the first version of the data-building script printed an unreachable count of zero. The cause was a wrong key name when reading [a8_reachability.json](../../data/holdout/a8_reachability.json): the correct key is `holdout_unreachable_by_split`, and its values are counts, not lists.

## Files to read, in order

1. [d1_assemble_kge_data.py](../../scripts/d1_assemble_kge_data.py): 205 lines, and the header lists the four safeguards.
2. The three `d1_meta.json` files under [artifacts/kge_data/](../../artifacts/kge_data/): compare the counts across exams.
3. [d2_train_kge.py](../../scripts/d2_train_kge.py): its header defines the training terms; then read `train_split()`.
4. [d2_meta.json](../../artifacts/kge_rotate_disease_cold/d2_meta.json) and [results.json](../../artifacts/kge_rotate_disease_cold/results.json) for one cold model. The `stopper` block in `results.json` shows every check-set test.
5. [d2_verify_ranking.py](../../scripts/d2_verify_ranking.py): the shortest example of asking the model a question.

## Discrepancies and traps

Two marks are used. ⚠ means the project's own STATUS documents already record the issue. 🔴 means this walkthrough found it and it is recorded nowhere else.

- 🔴 **Retraining with the script's default settings does not repeat what was recorded.** [d2_train_kge.py lines 129-130](../../scripts/d2_train_kge.py#L129-L130) default to a limit of 50 epochs and 4,096 triples per step, and the usage examples in the script header pass neither option. The record files show a limit of 300 epochs and 8,192 per step for both cold models, and 8,192 per step for the random model (its file has no epoch entry). With a limit of 50, training would end before the epochs at which the recorded runs found their best state (60, 80 and 100). The run would finish without any error. This is M12 register item A5; it matters more than it first appears because of the next item.
- 🔴 **The trained models and the packaged training data are not in the repository, so everyone must retrain.** [.gitignore](../../.gitignore) excludes `*.pkl` (the model files) and `*.tsv.gz` (the triples inside each packaged data folder). What is committed under `artifacts/kge_data/` and `artifacts/kge_rotate_*/` is the record files plus a small stub file per folder. This is intended: the README says trained artifacts are regenerated, and the project's author confirms (2026-11-14) that the trained models were too bulky to store on the remote Git host. But nothing warns that regenerating with default settings gives different models. A related effect: if the model file is missing, the ranking code prints a warning and continues without the model's score ([b4_rank.py lines 109-113](../../scripts/b4_rank.py#L109-L113)), so retrieval on a fresh clone silently ranks with two inputs instead of three. Listed in the [M12 register](M12-register-and-extensions.md).
- 🔴 **The STATUS record mislabels which data the end-of-training scores were computed on.** The Phase D STATUS says the scores for the two cold models are readings on the 5,000-triple check set and so cannot be compared with the random model's, which were computed on its exam questions. The files say all three were computed on exam questions. In `results.json` the check-set readings are about 0.19, while the recorded scores are 0.028 and 0.030. And each recorded Hits@10 is an exact fraction of twice the number of askable exam pairs: 86 out of 1,566 for disease-cold (783 pairs), 97 out of 1,806 for drug-cold (903 pairs), 202 out of 1,454 for random (727 pairs). None of this changes any reported result, since these are health-check figures only. Listed in the [M12 register](M12-register-and-extensions.md).
- 🔴 **The best epochs the STATUS calls unrecorded are in the repository.** The Phase D STATUS marks the best epoch of the two cold models as not captured and recoverable only from training snapshots. [results.json](../../artifacts/kge_rotate_disease_cold/results.json) records them: epoch 100 (disease-cold) and epoch 80 ([drug-cold](../../artifacts/kge_rotate_drug_cold/results.json)). The same STATUS line says the disease-cold node count was not written down; the stub file in its data folder gives 190,284, which matches the Phase B STATUS.
- 🔴 **Two of the four "GD1" checks are not enforced by code.** See the table above. A future change that silently lost rows when combining the data would not be stopped. Listed in the [M12 register](M12-register-and-extensions.md).
- 🔴 **Comments in two scripts still carry numbers and names the project has corrected.** The header of [d1_assemble_kge_data.py](../../scripts/d1_assemble_kge_data.py#L18-L23) quotes the unreachable counts as "23/16/20" (the measured order for random, drug-cold, disease-cold is 20, 16, 23), [line 42](../../scripts/d1_assemble_kge_data.py#L42) names the wrong key `unreachable_positives`, and the header lists an output file `train.tsv` that the script deletes. [check_a8_reachability.py line 23](../../scripts/check_a8_reachability.py#L23) has the reversed order typed in as its expected values. The working code reads the correct key. The reversed order itself is recorded (erratum ED3); its survival in these comments is not.
- ⚠ **The random model was rebuilt from a training snapshot.** A coding error stopped the script after training finished but before the model was saved. The model was reconstructed from the snapshot of its best epoch. Its [d2_meta.json](../../artifacts/kge_rotate_random/d2_meta.json) says so in a `recovered_from` entry and has fewer fields than the other two; it has no `results.json`.
- ⚠ **One section of the Phase D STATUS says the drug-cold data "was not built".** That section was written when only two exams had been processed. The drug-cold folders and record files exist, and later sections of the same document report its results. The data-building and training scripts still default to the other two exams, so drug-cold must be requested with `--splits drug_cold`.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "[check_a8_reachability.py line 23](../../scripts/check_a8_reachability.py#L23) has the reversed order typed in as its expected values". This is not right. The reversed order is typed in at line 21 of `check_a8_reachability.py`, the leftover diagnostic script, not at line 23. Line 21 sets the expected counts of unreachable drugs to 23 for `random`, 16 for `drug_cold` and 20 for `disease_cold`; the measured counts are 20, 16 and 23. Line 23 of that file is blank.

<!-- register-addition:end -->

## Where this is recorded

| Statement | ID | Document |
|---|---|---|
| The baseline gets treatment facts outside the exam; the agent's graph gets none | D-D1 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| The indication name is derived from the file, hyphen spelling | D-D2, ED1 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| Duplicate-disease rewrite before the exam's share is removed (22 rewritten, 41 merged) | D-D3 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| Exact-pair withholding for random; whole-drug or whole-disease withholding for cold exams | D-D4, ED4 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| Mirrored triples switched on when training data is packaged | D-D5 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| Edges stored in one direction in the training file | D-A8-2 | [Phase A STATUS](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| "Missing from vocabulary" and "unreachable" are different groups | D-D6, section C-D3 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| Unreachable pairs are found from the saved list of unreachable drugs; drugs and pairs are different units | D-D13, ED8, section C-D6 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| Correct key and order for the unreachable counts | D-D7, ED2, ED3 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| One model per exam; training settings | D-D8 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| Check set carved from training data; stopping rule; best state restored | D-D9 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| The same model file is reused as the scoring tool in retrieval | D-D10 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| End-of-training scores are a health check, not a result | D-D11 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| The four data checks | section 4, "GD1 gate checks" | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| Library split function drops mirrored triples; random model recovered from snapshot | failures D2-1, D2-3 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| Model's node counts per exam | section 4, B4 ranking | [Phase B STATUS](../status/RETRACERX_PHASE_B_STATUS_COMPLETED.md) |

<!-- register-addition:start -->

## Corrections and additions from the reconciled register (added 4 December 2026)

This section was added after the module was written. Nothing above it has been removed or reworded. Where a statement above needed a correction, a note beginning "Correction added" stands directly below the paragraph, list or table that holds it. The source is the reconciled register in [docs/reconciliation/](../reconciliation/REGISTER.md): a list of 397 checked points, made by comparing the records of the chats in which the project was built with the code, the stored files and this walkthrough. Each point has an identifier such as R-A7-01, which links to the full entry and its evidence.

### Statements in this module that are corrected

| Where | The module says | What is right | Register row |
|---|---|---|---|
| Section 2 | "The graph has 21 medical concepts that each appear as two disease nodes" | Of the 21 medical concepts in the disease merge table, 20 appear as two disease nodes and one appears as three. That is why the rewrite covers 22 identifiers although there are 21 concepts: each two-node concept has one identifier that is not the chosen one, and the three-node concept has two. | [R-D-15](../reconciliation/register/D.md#r-d-15) |
| "Discrepancies and traps" | "[check_a8_reachability.py line 23](../../scripts/check_a8_reachability.py#L23) has the reversed order typed in as its expected values" | The reversed order is typed in at line 21 of `check_a8_reachability.py`, the leftover diagnostic script, not at line 23. Line 21 sets the expected counts of unreachable drugs to 23 for `random`, 16 for `drug_cold` and 20 for `disease_cold`; the measured counts are 20, 16 and 23. Line 23 of that file is blank. | none |

### Points this module did not have

Each line is the title of a register entry that is still open, which means the problem is still in the repository or could not be ruled out without running the project. Three marks say where the point was first written down: ⚠ in the project's own STATUS documents; 💬 in the chat records; 🔴 nowhere, it was found while the register was being built. "Stops or misleads a re-run" means that someone rebuilding the project from a fresh copy would be halted, or would get a different result without being told.

**Belongs with section 6, "How training ran and how it was stopped"**

- 💬 Early stopping watches a validation sample that is almost all mechanism edges, not drug-for-disease pairs. *Fixing it would change a reported figure.* ([R-D-10](../reconciliation/register/D.md#r-d-10))
- 💬 The stored training record gives the pass limit and the last pass's loss, not the saved model's. ([R-D-07](../reconciliation/register/D.md#r-d-07))

**Belongs with no single section**

- 💬 A training run resumes from any snapshot left on disk under the same name. *Stops or misleads a re-run.* ([R-D-03](../reconciliation/register/D.md#r-d-03))
- 💬 Status document's re-run section stops after the first step and covers two of the three splits. *Stops or misleads a re-run.* ([R-D-35](../reconciliation/register/D.md#r-d-35))
- 💬 The model check script prints 'PLUMBING OK' whatever it finds. ([R-D-19](../reconciliation/register/D.md#r-d-19))
- 💬 An erratum queued against the Phase A document has nothing to correct there. ([R-D-33](../reconciliation/register/D.md#r-d-33))

<!-- register-addition:end -->

---
*Re-checked on 2026-11-14 against commit `57edc92`, the files under `data/` and `artifacts/`, and the four STATUS documents in `docs/status/`.*

*Next: [M7 · Retrieval & the contract (B1–B7)](M07-retrieval-and-contract.md) — how a typed disease name becomes a ranked list of candidate drugs with evidence paths, and why the search stops at two steps.*
