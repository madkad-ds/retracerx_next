# M10 · The evaluation matrix (D3–D8) — what the scores are, and what they do and do not show

> **ReTraceRx walkthrough, module 10 of 12.** Prev: [M9 · Baselines, harness, calibration](M09-baselines-harness-calibration.md) · Next: [M11 · Serving & demo](M11-serving-and-demo.md)

<!-- register-addition:start -->

> **Added 4 December 2026.** This module has been compared with the reconciled register in [docs/reconciliation/](../reconciliation/REGISTER.md). 7 statements below carry a correction note directly underneath, and 8 further points are listed in the last section, "Corrections and additions from the reconciled register". The text written on 14 November 2026 is unchanged.

<!-- register-addition:end -->

## The short version

This module answers: **how well does each system find correct drug–disease pairs, and how sure can we be?**

- On the pairs that count as genuinely new, every system scores about what a random shuffle of the candidate drugs would score. No system is measurably better than another. This is the project's stated finding, not a hidden weakness: graph retrieval at two steps does not reach these drugs ([M7](M07-retrieval-and-contract.md)), so nothing downstream can rank them.
- The embedding model also cannot tell approved drug–disease pairs from pairs that failed in clinical trials any better than a coin flip.
- The numbers are reported with ranges, in two separate candidate set-ups, for three exams, with the unanswerable questions counted separately. Most of this module is about reading those safeguards correctly.
- What does separate the systems is covered in [M8](M08-agent-and-citations.md) and [M9](M09-baselines-harness-calibration.md): the agent's citations always check out, and it declines when it has nothing to support.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "No system is measurably better than another.". This is true only in part. Two stored comparisons do not fit this sentence. On `drug_cold` the ungrounded language model is ahead of the agent by 0.0032 in mean reciprocal rank over 24 questions; the range, −0.0088 to −0.0003, excludes zero, and one question is discordant (the ungrounded model has a top-10 answer that the agent lacks). On `random` the embedding model is ahead of the random shuffle by 0.0242 over 38 questions, range 0.0008 to 0.0591. Each rests on one or two questions and is weak evidence, but neither is a tie. Register rows: [R-E-47](../reconciliation/register/E.md#r-e-47), [R-D-38](../reconciliation/register/D.md#r-d-38).

<!-- register-addition:end -->

Two marks are used for problems: ⚠ means the project's own STATUS documents already record it; 🔴 means this walkthrough found it and nothing else records it.

## Words used in this module

- **Pair**: one drug plus one disease. A **positive** is an approved pair; a **negative** is a pair whose clinical trial was terminated, withdrawn or suspended.
- **Exam / split**: the positives set aside as test questions ([M4](M04-leakage-circularity-holdouts.md)). Three exams: `random`, `drug_cold` (every pair of a held-out drug) and `disease_cold` (every pair of a held-out disease; the headline exam).
- **Candidate list (the "whitelist")**: the 1,565 marketed drugs a system may propose.
- **Rank**: the position of the correct drug in a system's best-first list.
- **Hits at 10**: the share of questions where the correct drug is in the top 10.
- **Mean reciprocal rank (MRR)**: the average of 1 divided by rank.
- **Recall**: the share of correct answers a system finds.
- **Stratum A, B, C**: A = pairs the graph never held as a treatment edge ("genuinely new"); B = pairs it did hold before the answer key was removed ("circular"); C = pairs that cannot be answered at all.
- **`plus_true` / `whitelist`**: the two candidate set-ups (section 3).
- **Bootstrap confidence interval**: a range obtained by re-drawing the exam questions at random many times (section 5).
- **Paired comparison**: comparing two systems question by question. A question is **discordant** when one system gets a hit and the other does not.
- **AUROC, AUPRC**: two scores for telling positives from negatives (section 6).
- **Embedding model**: the graph-only baseline from [M6](M06-kge-baseline.md), named RotatE. It learns a list of numbers for every node and scores how well a drug and a disease fit.

## 1. How one exam question is scored

**What is done.** For each disease in an exam, a system produces a best-first list of drugs. For each correct drug of that disease, the scorer reads off the drug's position in the list.

**The filtering step.** A disease often has several approved drugs. Suppose disease X has three: P (the question being scored), and Q and R. A system's list starts Q, S, R, P. Read naively, P is at rank 4. But Q and R are correct answers too; they are simply not the answer to this question. Counting them against P would punish the system for being right. So before reading P's rank, the scorer removes every other drug known to treat X. The list becomes S, P, and P's rank is 2. This is called filtered ranking.

"Known to treat X" means two sets joined together: the approved-indication edges that were removed from the graph in Phase A, and this exam's other correct answers for X ([d3_evaluate_kge.py](../../scripts/d3_evaluate_kge.py#L149-L152), same logic in [d4_harness.py](../../scripts/d4_harness.py#L137-L139)).

**The scores.** Take three questions with correct drugs at ranks 1, 4 and 200.

- Hits at 10 = 2 of 3 = 0.67.
- Reciprocal ranks are 1.0, 0.25 and 0.005. MRR is their average, 0.42. A correct drug that never appears counts as 0.
- Each question has exactly one correct answer, so recall within the top 10 is the same number as Hits at 10.

**How the embedding model makes its list.** Given a disease, it scores every node in the graph as a possible "drug that treats this disease", sorts by score, and the list is then cut down to the allowed candidates ([d4_harness.py](../../scripts/d4_harness.py#L61-L71)).

**Where it lives.** [d3_evaluate_kge.py](../../scripts/d3_evaluate_kge.py) was the first version, for the embedding model only. [d4_harness.py](../../scripts/d4_harness.py) generalised it to any system and reuses the older file's helper functions, so there is one definition of each score.

## 2. Three groups of questions, and the bookkeeping check

Each exam question is put in a group, in this order ([d4_harness.py](../../scripts/d4_harness.py#L127-L131)):

1. **C, unreachable**: the drug has no connection to any disease in the filtered graph ([M4](M04-leakage-circularity-holdouts.md)). No system can find it. Counted, not scored.
2. **C, not a candidate** (only in the `whitelist` set-up): the drug is reachable but not among the 1,565.
3. **B, circular**: the pair was an approved-indication edge in the original graph.
4. **A, genuinely new**: everything else. This is the group the project treats as the real test.

Counts from the committed [harness summaries](../../artifacts/d4_harness/):

| Exam | Set-up | Questions | A | B | C unreachable (pairs / drugs) | C not a candidate | Best possible recall |
|---|---|---|---|---|---|---|---|
| random | plus_true | 732 | 38 | 672 | 22 / 20 | 0 | 0.970 |
| disease_cold | plus_true | 784 | 31 | 725 | 28 / 23 | 0 | 0.964 |
| drug_cold | plus_true | 916 | 24 | 860 | 32 / 16 | 0 | 0.965 |
| random | whitelist | 732 | 6 | 475 | 22 / 20 | 229 | 0.657 |
| disease_cold | whitelist | 784 | 4 | 503 | 28 / 23 | 249 | 0.647 |
| drug_cold | whitelist | 916 | 4 | 545 | 32 / 16 | 335 | 0.599 |

**The check.** In every row the groups add up to the number of questions. The scorer also compares the number of distinct unreachable drugs with the count measured in Phase A (20, 23 and 16) and records whether they agree. They do in all six rows.

**Why pairs and drugs are both shown.** Phase A counted unreachable drugs. An exam question is a pair, and one drug can appear in several questions: in `drug_cold`, 16 unreachable drugs account for 32 questions. An early version compared 32 with 16 and reported a failure that was only a unit mismatch.

**"Best possible recall"** is the share of questions that are answerable at all. In the `whitelist` set-up between a third and two fifths of all questions are lost before any system runs.

## 3. Two candidate set-ups, and why they are never averaged

- **`plus_true`** asks about capability. For each question the line-up is the 1,565 candidates plus that question's correct drug ([d4_harness.py](../../scripts/d4_harness.py#L135)). The question is: with the right answer guaranteed to be in the line-up, how high does the system place it?
- **`whitelist`** asks about a fixed product. The line-up is only the 1,565. If the correct drug is not one of them, the question is an automatic miss.

**Why two.** The original plan assumed every correct drug would be on the candidate list. Most are not, for the questions that matter most: of the genuinely new pairs, only 6 of 38, 4 of 31 and 4 of 24 have their drug on the list. The other 84%, 87% and 83% would be lost. `plus_true` keeps them so there is something to measure.

**Why never averaged.** The two set-ups score different sets of questions against different line-ups. The `whitelist` A group is the handful of pairs that happen to involve a listed drug. On `random` the embedding model's MRR there is 0.147, against 0.028 in `plus_true`. That is not a better result. It is six questions, and its range runs from 0.010 to 0.312.

**The rule that follows.** `whitelist` Stratum A results (4 to 6 questions) are never quoted as single numbers.

## 4. The result on genuinely new pairs

MRR for Stratum A in the `plus_true` set-up, with 95% ranges, read from [d7_percell_ci.csv](../../artifacts/d7_stats/d7_percell_ci.csv):

| System | disease_cold (31 questions) | random (38) | drug_cold (24) |
|---|---|---|---|
| Embedding model | 0.0036 (0.0015–0.0066) | 0.0282 (0.0045–0.0612) | 0.0111 (0.0028–0.0226) |
| Graph retrieval only (`graph_rag`) | 0.0019 (0.0013–0.0027) | 0.0110 (0.0019–0.0287) | 0.0052 (0.0025–0.0091) |
| Grounded agent | 0.0018 (0.0012–0.0026) | 0.0285 (0.0018–0.0814) | 0.0051 (0.0024–0.0095) |
| Ungrounded language model | 0.0020 (0.0013–0.0029) | 0.0287 (0.0020–0.0816) | 0.0082 (0.0027–0.0181) |
| Random shuffle (`mock`) | not in the repository | 0.0040 (0.0020–0.0068) | not in the repository |

Correct drugs placed in the top 10, as counts:

| System | disease_cold | random | drug_cold |
|---|---|---|---|
| Embedding model | 0 of 31 | 2 of 38 | 1 of 24 |
| `graph_rag` | 0 | 1 | 0 |
| Grounded agent | 0 | 1 | 0 |
| Ungrounded language model | 0 | 1 | 1 |
| Random shuffle | – | 0 | – |

**What "at chance" means here.** A drug dropped at a random position among about 1,566 candidates has an expected reciprocal rank of roughly 0.005. The measured shuffle scored 0.0040. Every `disease_cold` and `drug_cold` cell is in that neighbourhood. On the headline `disease_cold` exam no system places a single genuinely new drug in the top 10.

**Why three of the rows look so alike.** The agent, `graph_rag` and the ungrounded model each rank only a handful of drugs; the rest of the list is filled in by identifier order ([M9](M09-baselines-harness-calibration.md), section 3). On almost every Stratum A question the correct drug is in that filled-in part, so its position is the same arbitrary one for all three. The agent and `graph_rag` have the identical rank on every `disease_cold` and `drug_cold` question the agent answered.

**Why the agent and `graph_rag` always tie on top-10 counts.** The agent re-orders only the first 10 retrieved drugs. Which drugs are in the top 10 is therefore the same for both; only the order inside the top 10 can differ. MRR can see that; Hits at 10 cannot.

**The larger `random` numbers are one or two questions.** The agent's 0.0285 is a single pair at rank 1 (1/38 = 0.026) plus near-zero contributions. The same pair, valproic acid for epilepsy, is the only top-10 result for `graph_rag` and for the ungrounded model, and is one of the embedding model's two. See the first item under "Discrepancies and traps": this pair's place in Stratum A is doubtful.

**For context, the circular pairs (Stratum B).** These are not evidence of discovery, because the graph held each pair before the answer key was removed, but they show what each system is doing:

| System | disease_cold | random | drug_cold |
|---|---|---|---|
| Embedding model | 0.059 | 0.094 | 0.014 |
| `graph_rag` | 0.009 | 0.015 | 0.011 |
| Grounded agent | 0.013 | 0.018 | 0.013 |
| Ungrounded language model | 0.143 | 0.134 | 0.128 |

The ungrounded model scores highest. These are approved, well-documented uses, the kind of fact a language model can repeat from its training text; the STATUS documents describe this as recall of known indications, not discovery. The agent and `graph_rag` numbers are held down by the filled-in list and are not comparable with the embedding model's.

## 5. How sure can we be: ranges from re-drawing

**The idea, with an example.** Stratum A on `disease_cold` has 31 questions, so 31 reciprocal ranks. A different draw of 31 questions would have given a different average. To estimate how different, [d7_bootstrap_ci.py](../../scripts/d7_bootstrap_ci.py#L51-L67) draws 31 values from those 31 at random, allowing repeats, and averages them. It does this 2,000 times and reports the range holding the middle 95% of the averages. That range is the bootstrap confidence interval. Wide range, little certainty: the agent's `random` range of 0.0018 to 0.0814 spans a factor of 45.

**Two rules the project applies.**

- Re-draw the per-question values, not the final average. An average on its own carries no information about spread.
- Do not quote a result on 4 to 6 questions.

**Paired ranges.** To compare two systems, the same re-drawing is applied to the per-question difference between them. If the range contains zero, the data do not show a difference. [M9](M09-baselines-harness-calibration.md), section 4, has the full table of the agent against each baseline: every comparison with the embedding model and with `graph_rag` contains zero.

**Embedding model against random shuffle.** The one committed file, [d7_paired_kge_rotate_vs_mock.json](../../artifacts/d7_stats/d7_paired_kge_rotate_vs_mock.json), covers `random`: difference 0.0242, range 0.0008 to 0.0591. So on `random` the embedding model is slightly but measurably better than a shuffle. The Phase D STATUS reports the same for `drug_cold` and no difference for `disease_cold`; those two results are not in the repository.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "So on `random` the embedding model is slightly but measurably better than a shuffle.". This is true only in part. This result rests on the one stored shuffle, which cannot be repeated: the shuffle gives a different order each time it is run. The lower end of the range, 0.0008, is also smaller than the ±0.002 that this module gives, under "Discrepancies and traps", as the accuracy of range end-points. On `random` the stored files suggest an advantage of the embedding model over a shuffle; they do not establish it. Register rows: [R-D-38](../reconciliation/register/D.md#r-d-38), [R-D-26](../reconciliation/register/D.md#r-d-26).

<!-- register-addition:end -->

**A range that excludes zero is not always an effect.** In two comparisons of the agent with the ungrounded model, the range excludes zero while there is not one discordant question. Both systems missed everything; the correct drug simply sits a few filled-in positions deeper for one of them on every question. A consistent tiny offset produces a tight range. The check to apply: if two systems never disagree on a hit, there is no effect to report, whatever the range says.

## 6. Can the embedding model tell approved pairs from failed ones?

**What is done.** [d5b_auroc_kge.py](../../scripts/d5b_auroc_kge.py) gives the embedding model two piles for each exam: the held-out positives, and that exam's negatives (319 for `random`, 208 for `disease_cold`, 323 for `drug_cold`). The model scores every pair on "does this drug treat this disease". Unreachable positives are left out; no pair was dropped for being unknown to the model.

**AUROC.** Pick one positive and one negative at random. AUROC is the probability that the model gives the positive the higher score. 1.0 is perfect, 0.5 is a coin flip, below 0.5 is worse than a coin flip.

**AUPRC.** Sort all pairs by score and ask, going down the list, what share of those seen so far are positives; average that over the positions of the positives. Its chance level is not 0.5. It is the share of positives in the pile. If 78% of the pile are positives, random scores already give about 0.78. So AUPRC must always be read next to that share.

Values from the three [d5b files](../../artifacts/d5_discrimination/):

| Exam | Positives used | Count (pos / neg) | Share of positives | AUROC (95% range) | AUPRC (95% range) |
|---|---|---|---|---|---|
| random | A and B | 710 / 319 | 0.690 | 0.437 (0.398–0.476) | 0.651 (0.612–0.691) |
| random | A only | 38 / 319 | 0.106 | 0.447 (0.360–0.538) | 0.094 (0.067–0.143) |
| disease_cold | A and B | 756 / 208 | 0.784 | 0.477 (0.436–0.519) | 0.787 (0.753–0.821) |
| disease_cold | A only | 31 / 208 | 0.130 | 0.444 (0.333–0.556) | 0.183 (0.088–0.305) |
| drug_cold | A and B | 884 / 323 | 0.732 | 0.508 (0.473–0.545) | 0.743 (0.708–0.776) |
| drug_cold | A only | 24 / 323 | 0.069 | 0.540 (0.406–0.665) | 0.186 (0.063–0.354) |

**Reading it.** Five of the six AUROC ranges contain 0.5: no evidence the model separates the piles. The sixth, `random` with A and B, lies wholly below 0.5 (upper end 0.476), so there the model scores failed pairs slightly higher than approved ones. Either way the model has no useful ability to separate them. Every AUPRC range contains its share of positives, so there is no gain in precision either. This result is why the retrieval ranker gives the embedding score a low weight ([M7](M07-retrieval-and-contract.md)).

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "so there the model scores failed pairs slightly higher than approved ones. Either way the model has no useful ability to separate them.". This is true only in part. On `random` this is not a clean test. Of that exam's 319 failed-trial pairs, 208 are among the 56,867 treatment facts the `random` model was trained on, so the model had been taught that they are treatments. That is a likely cause of the range below 0.5; the link has not been tested. For the two cold exams no failed pair was in the training data (0 of 208 and 0 of 323), although 138 and 217 of them were approved-indication edges of the original graph. Register rows: [R-D-31](../reconciliation/register/D.md#r-d-31), [R-D-29](../reconciliation/register/D.md#r-d-29).

<!-- register-addition:end -->

## 7. Where the misses are

The Phase D STATUS describes an error breakdown. The script that produces it, [d8_error_analysis.py](../../scripts/d8_error_analysis.py), was supplied by the project's author and added to `scripts/` on 2026-11-14; it had not been in the repository before. Its output files have never been stored. The table below is the Stratum A part, computed from the committed per-question tables (`plus_true`); a trial run of the script on the same tables, with its output sent to a scratch folder, gives the same numbers:

| System | Exam | Questions | In top 10 | Rank 11–50 | Rank 51–100 | Rank above 100 | Not ranked | Median rank |
|---|---|---|---|---|---|---|---|---|
| Embedding model | random | 38 | 2 | 3 | 2 | 31 | 0 | 508 |
| Embedding model | disease_cold | 31 | 0 | 2 | 0 | 29 | 0 | 610 |
| Embedding model | drug_cold | 24 | 1 | 2 | 0 | 21 | 0 | 420 |
| Grounded agent | random | 38 | 1 | 0 | 0 | 36 | 1 | 708 |
| Grounded agent | disease_cold | 31 | 0 | 0 | 0 | 29 | 2 | 732 |
| Grounded agent | drug_cold | 24 | 0 | 1 | 1 | 20 | 2 | 582 |
| Random shuffle | random | 38 | 0 | 2 | 2 | 34 | 0 | 671 |

The embedding model rows match the STATUS table exactly. Median rank is taken over the questions that received a rank.

**What it shows.**

- **Misses are deep, not near.** Most correct drugs sit beyond rank 100. Re-ordering the top 50 would change almost nothing. The systems lack signal about these pairs; they are not narrowly misjudging them.
- **The embedding model's median rank is better than the shuffle's on `random`** (508 against 671), in line with the small measured advantage in section 5.
- **"Not ranked" for the agent is abstention.** When the agent declines for a disease, every question for that disease is a miss ([M9](M09-baselines-harness-calibration.md), section 5).
- **Outside this table sit the unanswerable questions**: 22, 28 and 32 pairs with unreachable drugs. They are a property of the data, not a failure of any system.

## How the code does it

- **Per-question tables** in [artifacts/d4_harness/](../../artifacts/d4_harness/) are the single input for sections 4, 5 and 7. One file per system and set-up, with the exam as a column.
- **Ranges for every cell.** `d7_bootstrap_ci.py` reads all per-question tables, computes reciprocal rank and hit flags per question, and re-draws 2,000 times with seed 20260727 ([d7_bootstrap_ci.py](../../scripts/d7_bootstrap_ci.py#L34-L48)). It writes 300 rows to `d7_percell_ci.csv`: A, B and A-plus-B, four scores each, for every system, exam and set-up present.
- **Paired ranges** come from two tools. `d7_bootstrap_ci.py --paired A B` writes a JSON file (2,000 re-draws). [c5_paired_delta.py](../../scripts/c5_paired_delta.py) prints a fuller report including the discordant counts (10,000 re-draws). Their ranges differ in the fourth decimal place.
- **AUROC and AUPRC** use a 2,000 re-draw range with seed 0, the one place the project seed is not used ([d5b_auroc_kge.py](../../scripts/d5b_auroc_kge.py#L60-L72)).
- **Negatives** are read from each exam's own file under [data/holdout/splits/](../../data/holdout/splits/), never mixed across exams ([d5b_auroc_kge.py](../../scripts/d5b_auroc_kge.py#L35-L43)).
- **There is no script for the overall system-by-exam table.** The table in the Phase D STATUS (called D6 there) was put together by hand from what the Phase D scripts printed to the screen, as the project's author confirms (2026-11-14). Every number in it can also be found in stored files (the harness summaries, `d7_percell_ci.csv`, `paired_summary.csv` and the Phase C result files), but nothing checks the table against them. A script that builds the table from those files is on the fix list for the next iteration ([M12](M12-register-and-extensions.md), item A2).

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "use a 2,000 re-draw range with seed 0, the one place the project seed is not used". This is true only in part. Seed 0 in the AUROC script is not the only departure from the project seed 20260727. The random-shuffle baseline in the scoring harness (`MockRanker` in `d4_harness.py`) is also built with seed 0, and the three embedding models were trained with seed 42, as module M6 says. The two tools that re-draw questions to make ranges, `d7_bootstrap_ci.py` and `c5_paired_delta.py`, do use 20260727.

<!-- register-addition:end -->

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "Every number in it can also be found in stored files". This is true only in part. Four of the table's five rows are in stored files: the embedding model, `graph_rag`, the grounded agent and the ungrounded language model agree to four decimal places with the stored table of ranges, `d7_percell_ci.csv`. The random-shuffle row is not. The STATUS table gives the shuffle 0.0037, 0.0033 and 0.0014 for `random`, `disease_cold` and `drug_cold`; the only stored shuffle result is for `random`, and it is 0.0040. Register rows: [R-D-45](../reconciliation/register/D.md#r-d-45), [R-D-26](../reconciliation/register/D.md#r-d-26).

<!-- register-addition:end -->

## Files to read, in order

1. [d3_evaluate_kge.py](../../scripts/d3_evaluate_kge.py): filtering, groups and the bookkeeping check in their simplest form.
2. [d4_harness.py](../../scripts/d4_harness.py): the same logic for any system.
3. One summary, for example [d4_kge_rotate_disease_cold_plus_true.json](../../artifacts/d4_harness/d4_kge_rotate_disease_cold_plus_true.json).
4. [d7_bootstrap_ci.py](../../scripts/d7_bootstrap_ci.py), then [d7_percell_ci.csv](../../artifacts/d7_stats/d7_percell_ci.csv).
5. [d5b_auroc_kge.py](../../scripts/d5b_auroc_kge.py), then [d5b_discrimination_disease_cold.json](../../artifacts/d5_discrimination/d5b_discrimination_disease_cold.json).
6. [check_holdout_negatives.py](../../scripts/check_holdout_negatives.py): the integrity check for the negatives.

## Discrepancies and traps

- 🔴 **Two pairs in the "genuinely new" group had a drug–disease edge in the original graph.** The harness calls a pair circular only if it was an *approved-indication* edge ([d3_evaluate_kge.py](../../scripts/d3_evaluate_kge.py#L84-L86)). Valproic acid for epilepsy (`random`) and phenobarbital for epilepsy (`drug_cold`) were recorded as *off-label use* edges, which Phase A also removed, so they land in Stratum A. Valproic acid for epilepsy is the only Stratum A pair the agent, `graph_rag` and the ungrounded model place in the top 10 on any exam, and it produces the +0.0175 difference between the agent and `graph_rag`. It also explains an apparent contradiction: Phase B reports that retrieval finds none of the genuinely new pairs, yet the agent has one top-10 result. Phase B's script counts off-label edges as already known; the harness does not. Checked by joining the per-question tables to [removed_edge_ids.csv](../../data/holdout/removed_edge_ids.csv).
- 🔴 **The error-breakdown script is now present, but its output has never been stored.** The Phase D STATUS and the README list `d8_error_analysis.py` and an `artifacts/d8_error/` folder holding three files. Neither appears in any commit. The author supplied the script on 2026-11-14 and it is now in [scripts/](../../scripts/d8_error_analysis.py), not yet committed. The folder and its three files are still absent, and no other file in the repository contains the script's output. The only stored trace of an earlier run is the table typed into the Phase D STATUS, which covers the embedding model on all three exams and the random shuffle on two. A trial run on the committed tables (output sent to a scratch folder, using a newer version of the data library than the pinned one) reproduced the three embedding-model rows and the unanswerable-pair counts exactly. The two shuffle rows in the STATUS cannot be reproduced, because the stored shuffle table holds the `random` exam only. (M12 register item A2.)
- 🔴 **The shuffle baseline is committed for one cell only.** The Phase D STATUS quotes shuffle results and embedding-versus-shuffle comparisons for all three exams. The repository holds only `random` in `plus_true`, and its MRR is 0.0040 where the STATUS says 0.0037. The shuffle is also not repeatable between runs: [MockRanker](../../scripts/d4_harness.py#L74-L80) fixes its random seed but shuffles a set of text identifiers, whose starting order changes each time Python starts unless the `PYTHONHASHSEED` setting is fixed. The docstring calls it a deterministic shuffle.
- 🔴 **Range end-points are not repeatable to the last digit.** The re-drawing uses a fixed seed, but the rows are first de-duplicated and grouped in a way that does not fix their order ([d7_bootstrap_ci.py](../../scripts/d7_bootstrap_ci.py#L42)). I recomputed the table twice in memory: all 300 averages matched the committed file, and 90 to 105 range end-points differed in the fourth decimal place. I used a newer version of the data library than the project pins. This explains why the Phase D STATUS gives 0.0050–0.0632 for a cell where the committed file and the report give 0.0045–0.0612. Treat end-points as accurate to about ±0.002.
- 🔴 **"Every AUROC range includes 0.5" is true for five of six, not six.** The README, the report and the Phase D STATUS all say every range includes 0.5. For `random` with A and B positives the committed range is 0.398 to 0.476, entirely below 0.5 (the STATUS's own table gives 0.400 to 0.475). The practical conclusion is unchanged, since scoring failed pairs above approved ones is not a useful skill, but the sentence as written is incorrect. Checked in [d5b_discrimination_random.json](../../artifacts/d5_discrimination/d5b_discrimination_random.json).
- 🔴 **The statement that Stratum A AUPRC is "at or below" the share of positives is wrong for two of three exams.** It appears in the Phase D STATUS and the report. The values are 0.183 against 0.130 (`disease_cold`) and 0.186 against 0.069 (`drug_cold`), both above. The ranges include the share of positives, so the conclusion (no demonstrated ability) stands; the wording does not.
- 🔴 **One "not a real effect" label is applied to a row it does not fit.** The STATUS documents mark all three agent-versus-ungrounded comparisons as tiny differences with no discordant questions. For `drug_cold` the committed file shows a difference of −0.0032 and one discordant question. The report's table omits this row and the `drug_cold` row for `graph_rag`. One question is still not evidence of an advantage.
- 🔴 **The agent-versus-`graph_rag` paired file is missing from `artifacts/d7_stats/`.** The numbers exist in `paired_summary.csv`. Running `d7_bootstrap_ci.py --paired grounded_agent graph_rag` would create the file. (M12 register item A2.)
- 🔴 **Old-format result files sit beside the current ones.** [artifacts/d3_eval/](../../artifacts/d3_eval/) contains `d3_metrics_<split>.json` files with no set-up in the name. They appear to come from the first run, before the pairs-versus-drugs fix: they use older field names and say `checksum_ok: false`. The current files end in `_plus_true` or `_whitelist`.
- 🔴 **A machine-flagged "significant" result on four questions.** [d7_paired_grounded_agent_vs_kge_rotate.json](../../artifacts/d7_stats/d7_paired_grounded_agent_vs_kge_rotate.json) marks `disease_cold` in the `whitelist` set-up as significant. It rests on 4 questions and falls under the do-not-quote rule.
- ⚠ **The older scorer leaks information between exams when several are run in one command.** [d3_evaluate_kge.py](../../scripts/d3_evaluate_kge.py#L116-L117) adds each exam's answers to a shared "known treatments" list and never resets it. The harness makes a fresh copy per exam ([d4_harness.py](../../scripts/d4_harness.py#L110)). The STATUS lists a confirmation re-run as still to do. The committed files already show the size of the effect: for `drug_cold`, 13 of 916 questions have a rank one place better in the older output than in the harness output, and no score changes at four decimal places. If you re-run the older script, run one exam per command. (Phase D erratum ED9; M12 register item C8.)
- ⚠ **Where the 319 and 323 negatives come from was recorded as unconfirmed.** [check_holdout_negatives.py](../../scripts/check_holdout_negatives.py) was written to settle it. It prints its findings and saves nothing, and no output is in the repository. I repeated its checks separately: all three files have the stated counts with no duplicates and no empty identifiers; no negative is also a positive; no disease identifier is an un-merged duplicate; every negative traces to a failed-trial pair in the source data; and each file's checksum matches [MANIFEST.json](../../data/holdout/MANIFEST.json). The Phase A STATUS also lists 319 and 323. This was my own check, not a run of the project's script. (Phase D erratum ED10-cand; M12 register item C8.)

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "Valproic acid for epilepsy is the only Stratum A pair the agent, `graph_rag` and the ungrounded model place in the top 10 on any exam". This is true only in part. Valproic acid for epilepsy is the only Stratum A pair that all three of these systems place in the top 10. The ungrounded language model alone has a second one: on `drug_cold` it places drug CHEMBL100259 for disease MONDO_0009797 (uridine for orotic aciduria, as module M9 names it) at rank 9, and neither the agent nor `graph_rag` has that pair in its top 10. This is the `drug_cold` count of 1 for the ungrounded model in the top-10 table of section 4.

<!-- register-addition:end -->

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "no negative is also a positive; no disease identifier is an un-merged duplicate". This is true only in part. The check compares each exam's negatives only with that exam's held-out positives, and none coincides. Many negatives are nevertheless approved treatments according to the graph: 208 of the 319 `random` negatives, 138 of the 208 `disease_cold` negatives and 217 of the 323 `drug_cold` negatives were approved-indication edges of the original graph before Phase A removed them. That is about two thirds in each exam, and on `random` those 208 were in the embedding model's training data. Register row: [R-D-31](../reconciliation/register/D.md#r-d-31).

<!-- register-addition:end -->

All new 🔴 items above are listed in the [M12 register](M12-register-and-extensions.md).

## Where this is recorded

| Statement | ID | Document |
|---|---|---|
| Scoring is filtered, limited to candidates and split by group; Stratum A is primary | D-D12, D-D15 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| Unreachable group checked on distinct drugs, not pairs | D-D13, ED8, §C-D6 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| Two candidate set-ups, both reported, never averaged | D-D14, ED6, §C-D5 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| One scorer for all systems; per-question table shared | D-D16, D-D17 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| Negatives taken from each exam's frozen file | D-D18 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| AUROC is the signal; AUPRC read against the share of positives | D-D19, D-D20 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| Re-draw per-question values; never quote the 4-to-6-question cells | D-D21, §C-D8 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| Paired comparison as the test between systems | D-D22 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| Error breakdown: unanswerable versus ranking misses; other categories apply to the agent only | D-D23 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| System-by-exam table uses `plus_true` Stratum A | D-D25 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| Shared "known treatments" list carried between exams | ED9 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| Negative counts 319 and 323 unconfirmed | ED10-cand | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| Tiny differences with no discordant questions are not effects | §C-5 | [Phase C STATUS](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| Ungrounded results on known pairs are recall, not discovery | §C-3 | [Phase C STATUS](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| Negative counts per exam (319, 208, 323) | §4, A7 table | [Phase A STATUS](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |

<!-- register-addition:start -->

## Corrections and additions from the reconciled register (added 4 December 2026)

This section was added after the module was written. Nothing above it has been removed or reworded. Where a statement above needed a correction, a note beginning "Correction added" stands directly below the paragraph, list or table that holds it. The source is the reconciled register in [docs/reconciliation/](../reconciliation/REGISTER.md): a list of 397 checked points, made by comparing the records of the chats in which the project was built with the code, the stored files and this walkthrough. Each point has an identifier such as R-A7-01, which links to the full entry and its evidence.

### Statements in this module that are corrected

| Where | The module says | What is right | Register row |
|---|---|---|---|
| "The short version" | "No system is measurably better than another." | Two stored comparisons do not fit this sentence. On `drug_cold` the ungrounded language model is ahead of the agent by 0.0032 in mean reciprocal rank over 24 questions; the range, −0.0088 to −0.0003, excludes zero, and one question is discordant (the ungrounded model has a top-10 answer that the agent lacks). On `random` the embedding model is ahead of the random shuffle by 0.0242 over 38 questions, range 0.0008 to 0.0591. Each rests on one or two questions and is weak evidence, but neither is a tie. | [R-E-47](../reconciliation/register/E.md#r-e-47), [R-D-38](../reconciliation/register/D.md#r-d-38) |
| Section 5 | "So on `random` the embedding model is slightly but measurably better than a shuffle." | This result rests on the one stored shuffle, which cannot be repeated: the shuffle gives a different order each time it is run. The lower end of the range, 0.0008, is also smaller than the ±0.002 that this module gives, under "Discrepancies and traps", as the accuracy of range end-points. On `random` the stored files suggest an advantage of the embedding model over a shuffle; they do not establish it. | [R-D-38](../reconciliation/register/D.md#r-d-38), [R-D-26](../reconciliation/register/D.md#r-d-26) |
| Section 6 | "so there the model scores failed pairs slightly higher than approved ones. Either way the model has no useful ability to separate them." | On `random` this is not a clean test. Of that exam's 319 failed-trial pairs, 208 are among the 56,867 treatment facts the `random` model was trained on, so the model had been taught that they are treatments. That is a likely cause of the range below 0.5; the link has not been tested. For the two cold exams no failed pair was in the training data (0 of 208 and 0 of 323), although 138 and 217 of them were approved-indication edges of the original graph. | [R-D-31](../reconciliation/register/D.md#r-d-31), [R-D-29](../reconciliation/register/D.md#r-d-29) |
| "How the code does it" | "use a 2,000 re-draw range with seed 0, the one place the project seed is not used" | Seed 0 in the AUROC script is not the only departure from the project seed 20260727. The random-shuffle baseline in the scoring harness (`MockRanker` in `d4_harness.py`) is also built with seed 0, and the three embedding models were trained with seed 42, as module M6 says. The two tools that re-draw questions to make ranges, `d7_bootstrap_ci.py` and `c5_paired_delta.py`, do use 20260727. | none |
| "How the code does it" | "Every number in it can also be found in stored files" | Four of the table's five rows are in stored files: the embedding model, `graph_rag`, the grounded agent and the ungrounded language model agree to four decimal places with the stored table of ranges, `d7_percell_ci.csv`. The random-shuffle row is not. The STATUS table gives the shuffle 0.0037, 0.0033 and 0.0014 for `random`, `disease_cold` and `drug_cold`; the only stored shuffle result is for `random`, and it is 0.0040. | [R-D-45](../reconciliation/register/D.md#r-d-45), [R-D-26](../reconciliation/register/D.md#r-d-26) |
| "Discrepancies and traps" | "Valproic acid for epilepsy is the only Stratum A pair the agent, `graph_rag` and the ungrounded model place in the top 10 on any exam" | Valproic acid for epilepsy is the only Stratum A pair that all three of these systems place in the top 10. The ungrounded language model alone has a second one: on `drug_cold` it places drug CHEMBL100259 for disease MONDO_0009797 (uridine for orotic aciduria, as module M9 names it) at rank 9, and neither the agent nor `graph_rag` has that pair in its top 10. This is the `drug_cold` count of 1 for the ungrounded model in the top-10 table of section 4. | none |
| "Discrepancies and traps" | "no negative is also a positive; no disease identifier is an un-merged duplicate" | The check compares each exam's negatives only with that exam's held-out positives, and none coincides. Many negatives are nevertheless approved treatments according to the graph: 208 of the 319 `random` negatives, 138 of the 208 `disease_cold` negatives and 217 of the 323 `drug_cold` negatives were approved-indication edges of the original graph before Phase A removed them. That is about two thirds in each exam, and on `random` those 208 were in the embedding model's training data. | [R-D-31](../reconciliation/register/D.md#r-d-31) |

### Points this module did not have

Each line is the title of a register entry that is still open, which means the problem is still in the repository or could not be ruled out without running the project. Three marks say where the point was first written down: ⚠ in the project's own STATUS documents; 💬 in the chat records; 🔴 nowhere, it was found while the register was being built. "Stops or misleads a re-run" means that someone rebuilding the project from a fresh copy would be halted, or would get a different result without being told.

**Belongs with section 2, "Three groups of questions, and the bookkeeping check"**

- 💬 Status document's rule for spotting unreachable pairs (true drug not on the candidate list) is wrong. ([R-D-16](../reconciliation/register/D.md#r-d-16))
- 💬 Status document gives about 217 as the size of the primary group; 38, 31 and 24 were scored. ([R-D-23](../reconciliation/register/D.md#r-d-23))

**Belongs with section 3, "Two candidate set-ups, and why they are never averaged"**

- 💬 Status document says the capability mode was 'adopted' as the metric; the chat never decided it. ([R-D-25](../reconciliation/register/D.md#r-d-25))

**Belongs with section 6, "Can the embedding model tell approved pairs from failed ones?"**

- 💬 On the random split 208 of the 319 failed pairs were shown to the model as true treatments. *Fixing it would change a reported figure.* ([R-D-31](../reconciliation/register/D.md#r-d-31))

**Belongs with no single section**

- 💬 The harness's own two language-model rankers only raise an error; the working ones are in a Phase C script. *Stops or misleads a re-run.* ([R-D-28](../reconciliation/register/D.md#r-d-28))
- 🔴 The embedding model is 'kge' on the command line and in file names but 'kge_rotate' inside the tables. ([R-D-27](../reconciliation/register/D.md#r-d-27))
- 💬 Status document's harness row cites the early-stopping decision where the paired-test decision is meant. ([R-D-34](../reconciliation/register/D.md#r-d-34))
- 💬 Interval script restarts its random generator for every cell; the paired difference's sign follows the order typed. ([R-D-37](../reconciliation/register/D.md#r-d-37))

<!-- register-addition:end -->

---
*Re-checked on 2026-11-14 against commit `57edc92`, the files under `data/` and `artifacts/`, and the four STATUS documents in `docs/status/`.*

*Next: [M11 · Serving & demo](M11-serving-and-demo.md) — how the system is started, checked and shown to a user.*
