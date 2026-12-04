# ReTraceRx — Conversation record: Phase D (KGE baseline and evaluation) — Part 3 of 12: measured results and decisions

Continues Parts 1 and 2. The rules this record follows, the evidence tags and the jargon are set
out at the top and in §0 of Part 1. In brief: **[V]** = visible in the chat transcript ·
**[I]** = the documenter's own inference or observation · **[U]** = not recoverable from the
transcript. *App.* references point into Parts 6–12.

This part is the chat as it stood. Information from later project documents appears only where it
is headed "later status".

---

## 6. Measured results

**[V]** from the user's pasted output (*box*) unless marked. Splits are always given in the order
random / disease_cold / drug_cold unless a table says otherwise.

### 6.1 D1 — the KGE data (turns 8, 14, 18; App. C1, C3, C4)

| item | value |
|---|---|
| Derived relation string | `DRG-DIS__INDICATION` (joiner `-` learned from `DRG-DRG`) |
| Removed indication edges found | 57,601 |
| Alternate disease ids rewritten by the collapse | 22 |
| Indication pairs after collapse and de-duplication | 57,560 (41 fewer **[I]**) |

| per split | random | disease_cold | drug_cold |
|---|---|---|---|
| Held-out positives | 732 | 784 | 916 |
| In the test set (both ends in the vocabulary) | 727 | 783 | 903 |
| Left out, an end missing from the vocabulary | 5 | 1 | 13 |
| Indications kept for training | 56,867 | 51,853 | 52,067 |
| Indications excluded **[I]** | 693 | 5,707 | 5,493 |
| Training triples | 21,784,973 | 21,779,959 | 21,780,173 |
| A8 figure printed beside it | 20 | 23 | 16 |

In the first run (turn 8) the A8 figure printed as 0 for both splits (§8.1 F2). The three runs
print the same figures for the splits they share. Training triples minus kept indications is
21,728,106 in every split **[I]**.

### 6.2 D2 — training (turns 28–68; App. C5–C18)

| item | random | disease_cold | drug_cold |
|---|---|---|---|
| Nodes / relations in the training set | 190,490 / 102 | not shown | 190,486 / 102 |
| Trained on, after the 5,000-triple carve | 21,779,973 | not shown | 21,775,173 |
| Best validation MRR | 0.19771075248718262 at epoch 60 | not shown | not shown |
| Stopped | early, at epoch 90 | not shown | not shown |
| Time | 2:52:15 on the progress bar at epoch 89 | 16,547.4 s | 234.5 min |
| Loss | 0.0443 at epoch 89 | 0.04360745497677074 | 0.043874649451833614 |
| Smoke MRR on the test triples, all nodes | 0.06725259870290756 | 0.028190940618515015 | 0.03003465197980404 |
| Smoke Hits@10 | 0.13892709766162312 | 0.05491698595146871 | 0.05370985603543743 |
| How the smoke figures were made | a one-off evaluation after recovery (App. D2) | the pipeline's own final evaluation | the same |

Other figures of the training runs:

| item | value | turn |
|---|---|---|
| Command | `python scripts/d2_train_kge.py --splits random disease_cold --sanity --batch-size 8192 --epochs 300` | 28, 30 |
| Device | `cuda  (NVIDIA L40S)`; total memory 47,667,740,672 bytes | 28 |
| Sanity pass (TransE, 3 epochs) | loss 0.124 → 0.068; about 43 s per epoch; evaluation of the 727 test triples about 45 s | 28, 30 |
| Batches per epoch | 5.32 thousand at batch size 8,192 | 32 |
| Epoch time | 144.05 s per epoch shown at epoch 60; 129.19 s at epoch 89 | 32, 36 |
| Stopper's evaluation | about 77 s each | 32, 36 |
| Final evaluation of the random run | 727 triples, 49.65 s, then the crash | 36 |
| Checkpoint | `rotate_random.pt`, 1,174,810,213 bytes, "Jul 27 14:31" | 38 |
| Recovered random model | entity embedding shape (190490, 256), all values finite, mean absolute value 0.6497 | 44 |
| Check with `d2_verify_ranking.py`, disease_cold | disease `EFO_0005531`, true drug `CHEMBL1004`; 1,565 candidates ranked; rank 919 (unfiltered) | 68 |

Out-of-memory lines appear during every evaluation ("memory allocation failed with OOM on device
0"); each evaluation then completes (§8.4).

### 6.3 D3 — evaluation by stratum (turns 74, 80; App. C21, C22)

**`plus_true` mode** (the true drug added to the 1,565 candidates):

| split | positives | A n | A Hits@10 | A MRR | B n | unreachable pairs / drugs (A8 count) | max recall |
|---|---|---|---|---|---|---|---|
| random | 732 | 38 | 0.0526 | 0.0282 | 672 | 22 / 20 (20) | 0.9699 |
| disease_cold | 784 | 31 | 0.0 | 0.0036 | 725 | 28 / 23 (23) | 0.9643 |
| drug_cold | 916 | 24 | 0.0417 | 0.0111 | 860 | 32 / 16 (16) | 0.9651 |

**`whitelist` mode** (the 1,565 only):

| split | positives | A n | A Hits@10 | A MRR | B n | unreachable pairs / drugs | not a candidate | max recall |
|---|---|---|---|---|---|---|---|---|
| random | 732 | 6 | 0.3333 | 0.1472 | 475 | 22 / 20 | 229 | 0.6571 |
| disease_cold | 784 | 4 | 0.0 | 0.0103 | 503 | 28 / 23 | 249 | 0.6467 |
| drug_cold | 916 | 4 | 0.0 | 0.0076 | 545 | 32 / 16 | 335 | 0.5993 |

The first complete run (turn 74, the script's first version) gave the `whitelist` figures, with
three warnings that the unreachable count (22, 28, 32) differed from the A8 count (20, 23, 16);
the rewritten script counts distinct drugs and the check passes. Only Stratum A's Hits@10 and MRR
and the sizes are printed; Hits@1, Hits@3 and all Stratum-B metrics are in the JSON files and were
never pasted **[U]**.

### 6.4 D4 — the harness (turns 86, 88, 108; App. C23, C24, C31)

| ranker | mode | random | disease_cold | drug_cold |
|---|---|---|---|---|
| `kge_rotate` | plus_true | A n=38, Hits@10 0.0526, MRR 0.0282 | A n=31, 0.0, 0.0036 | A n=24, 0.0417, 0.0111 |
| `kge_rotate` | whitelist | A n=6, 0.3333, 0.1472 | A n=4, 0.0, 0.0103 | A n=4, 0.0, 0.0076 |
| `mock` | plus_true | A n=38, 0.0, MRR 0.0037 (turn 86) | A n=31, 0.0, 0.0033 (turn 108) | A n=24, 0.0, 0.0014 (turn 108) |

The KGE rows equal D3's in every printed digit; sizes of B, ceilings and maximum recall equal too.

### 6.5 D5(b) — discrimination (turn 100; App. C29)

| split | positives used | pos | neg | prevalence | AUROC [95% interval] | AUPRC [95% interval] |
|---|---|---|---|---|---|---|
| random | all reachable (A and B) | 710 | 319 | 0.69 | 0.437 [0.3998, 0.475] | 0.6509 [0.6132, 0.6922] |
| random | Stratum A only | 38 | 319 | 0.1064 | 0.4465 [0.3611, 0.5311] | 0.0941 [0.0676, 0.142] |
| disease_cold | A and B | 756 | 208 | 0.7842 | 0.4767 [0.4327, 0.5209] | 0.7873 [0.7513, 0.8217] |
| disease_cold | A only | 31 | 208 | 0.1297 | 0.4435 [0.3327, 0.5518] | 0.1831 [0.094, 0.3022] |
| drug_cold | A and B | 884 | 323 | 0.7324 | 0.5076 [0.4715, 0.5439] | 0.7429 [0.7079, 0.7775] |
| drug_cold | A only | 24 | 323 | 0.0692 | 0.5396 [0.4125, 0.6748] | 0.1856 [0.0648, 0.3428] |

Five of the six AUROC intervals contain 0.5; the interval for random, A and B, lies below it
**[I]** (§8.5 O59).

### 6.6 D7 — intervals and the paired test (turns 106, 108; App. C30, C31)

Stratum A. Figures of the second run where the two runs differ in an interval end (§8.5 O66).

| ranker | mode | split | n | MRR [95% interval] | Hits@10 [95% interval] |
|---|---|---|---|---|---|
| kge_rotate | plus_true | random | 38 | 0.0282 [0.005, 0.0632] | 0.0526 [0.0, 0.1316] |
| kge_rotate | plus_true | disease_cold | 31 | 0.0036 [0.0016, 0.0067] | 0.0 [0.0, 0.0] |
| kge_rotate | plus_true | drug_cold | 24 | 0.0111 [0.0027, 0.0228] | 0.0417 [0.0, 0.125] |
| kge_rotate | whitelist | random | 6 | 0.1472 [0.0104, 0.3125] | 0.3333 [0.0, 0.6667] |
| kge_rotate | whitelist | disease_cold | 4 | 0.0103 [0.001, 0.0281] | 0.0 [0.0, 0.0] |
| kge_rotate | whitelist | drug_cold | 4 | 0.0076 [0.0007, 0.0199] | 0.0 [0.0, 0.0] |
| mock | plus_true | random (first run only) | 38 | 0.0037 [0.0023, 0.0055] | 0.0 [0.0, 0.0] |
| mock | plus_true | disease_cold | 31 | 0.0033 [0.0017, 0.0056] | 0.0 [0.0, 0.0] |
| mock | plus_true | drug_cold | 24 | 0.0014 [0.0011, 0.0017] | 0.0 [0.0, 0.0] |

Paired difference in reciprocal rank, KGE minus mock, Stratum A, `plus_true`:

| split | n | difference [95% interval] | printed verdict | run |
|---|---|---|---|---|
| random | 38 | 0.0245 [0.0009, 0.06] | SIGNIFICANT (CI excludes 0) | first (turn 106) |
| drug_cold | 24 | 0.0097 [0.0013, 0.0214] | SIGNIFICANT (CI excludes 0) | second (turn 108) |
| disease_cold | 31 | 0.0003 [-0.0029, 0.0039] | not significant (CI includes 0) | second (turn 108) |

No single run holds all three paired lines (§8.1 F10).

### 6.7 D8 — where the misses land (turn 112; App. C32)

Stratum A, `plus_true`; the pool is 1,565.

| ranker | split | n | in top 10 | missed | median rank (share of pool) | ranks 11–50 / 51–100 / 101+ | printed label |
|---|---|---|---|---|---|---|---|
| kge_rotate | random | 38 | 2 | 36 | 508 (0.32) | 3 / 2 / 31 | some signal |
| kge_rotate | disease_cold | 31 | 0 | 31 | 610 (0.39) | 2 / 0 / 29 | some signal |
| kge_rotate | drug_cold | 24 | 1 | 23 | 420 (0.27) | 2 / 0 / 21 | some signal |
| mock | disease_cold | 31 | 0 | 31 | 655 (0.42) | 1 / 1 / 29 | BURIED ~ random |
| mock | drug_cold | 24 | 0 | 24 | 942 (0.60) | 0 / 0 / 24 | BURIED ~ random |

There is no mock row for random (§8.1 F10). Ceiling counts as in §6.3.

### 6.8 After Phases B and C (turns 124–135)

**The D3 re-run** (turn 124; App. C33): both modes, the three splits in one process each; every
printed figure equals §6.3.

**The full D7 table** — not in the transcript **[U]**; as the reply of turn 125 gives it
(Stratum A, `plus_true`, MRR; App. E59):

| split | grounded_agent | kge_rotate | ungrounded_llm | graph_rag |
|---|---|---|---|---|
| random | 0.0285 [0.002, 0.081] | 0.0282 [0.005, 0.063] | 0.0287 [0.002, 0.082] | 0.011 |
| drug_cold | 0.0051 [0.002, 0.009] | 0.0111 [0.003, 0.022] | 0.0082 | 0.0052 |
| disease_cold | 0.0018 [0.001, 0.003] | 0.0036 [0.002, 0.006] | 0.0020 | 0.0019 |

The same reply gives, for `whitelist` on random (n = 6): agent 0.1688, KGE 0.1472, the ungrounded
model 0.169, and an interval [0.001, 0.502] for the agent.

**Two paired tests** — outputs not in the transcript **[U]**; as the replies give them:

| comparison (Stratum A) | cell | difference [95% interval] | source |
|---|---|---|---|
| agent minus KGE | random, plus_true | +0.0003 [−0.029, 0.036] | turn 127 (App. E60) |
| agent minus KGE | drug_cold, plus_true | −0.006 [−0.019, 0.004] | turn 127 |
| agent minus KGE | disease_cold, plus_true | −0.0018 [−0.005, 0.0004] | turn 127 |
| agent minus KGE | disease_cold, whitelist (n = 4) | −0.0094 [−0.0264, −0.0002], printed as significant | turn 127 |
| agent minus ungrounded model | drug_cold, plus_true (n = 24) | −0.0032 [−0.0088, −0.0003] | turn 129 (App. E61) |
| agent minus ungrounded model | the other five cells | "Four of the six deltas are −0.0001 to −0.0006"; all six negative | turn 129 |

**The check of the holdout negatives** (turn 134; App. C34):

| split | negatives | positives | ratio | missing ids | disease ids changed by the collapse | negatives that are also positives | traced to repoDB's negative class |
|---|---|---|---|---|---|---|---|
| random | 319 | 732 | 2.29 : 1 | 0 | 0 | 0 | 319 of 319 |
| disease_cold | 208 (equals the one known count) | 784 | 3.77 : 1 | 0 | 0 | 0 | 208 of 208 |
| drug_cold | 323 | 916 | 2.84 : 1 | 0 | 0 | 0 | 323 of 323 |

The reference set of the last column: "repodb_resolved failed classes=['negative'] -> 1763 pairs".

### 6.9 Cross-checks by the documenter **[I]**

| check | result |
|---|---|
| D1: training triples minus kept indications | 21,728,106 in all three splits — the mechanism triples; joining the two sets removed no row. |
| D1: random | 57,560 − 56,867 = 693 of the 732 held-out pairs are graph indications; 39 are not. |
| D1: cold splits | 5,707 indication pairs touch a held-out disease; 5,493 a held-out drug. |
| D3: classes add up | 38 + 672 + 22 = 732; 31 + 725 + 28 = 784; 24 + 860 + 32 = 916; in whitelist mode 6 + 475 + 22 + 229, 4 + 503 + 28 + 249, 4 + 545 + 32 + 335. |
| D3: between the modes | The not-candidate pairs are the pairs that leave A and B: 32 + 197 = 229; 27 + 222 = 249; 20 + 315 = 335. |
| D3: share of Stratum A outside the whitelist | 32 of 38, 27 of 31, 20 of 24 — 84%, 87%, 83%. |
| D3: maximum recall | 710 / 732, 756 / 784, 884 / 916; whitelist 481 / 732, 507 / 784, 549 / 916. |
| D3: Hits@10 as counts | 2 of 38, 0 of 31, 1 of 24; whitelist 2 of 6. |
| D3 and D1 together, random | 39 graph-independent pairs, 38 in Stratum A: one sits among the unreachable pairs. |
| D5(b): positives scored | 710, 756, 884 = positives minus unreachable pairs; no pair of A or B was dropped for a missing vocabulary entry. |
| D5(b): prevalence | 710 / 1,029, 38 / 357, 756 / 964, 31 / 239, 884 / 1,207, 24 / 347 — as printed. |
| D5(b): Stratum-A AUPRC against prevalence | 0.0941 below 0.1064; 0.1831 above 0.1297; 0.1856 above 0.0692. |
| D7: paired differences | 0.0282 − 0.0037 = 0.0245; 0.0111 − 0.0014 = 0.0097; 0.0036 − 0.0033 = 0.0003. |
| D8: bands | 2 + 3 + 2 + 31 = 38; 0 + 2 + 0 + 29 = 31; 1 + 2 + 0 + 21 = 24. |
| Smoke Hits@10 as counts | 0.138927 = 202 / 1,454; 0.054917 = 86 / 1,566; 0.053710 = 97 / 1,806 — two predictions per test triple. |
| Training time | 16,547.4 s = 275.8 min; 234.5 min = 3 h 54.5 min. |
| Negatives | 319 + 208 + 323 = 850. |

### 6.10 Files seen on the box for the first time in this chat

| file | what the chat shows |
|---|---|
| `data/holdout/a8_reachability.json` | Its eleven top-level keys with values (App. C2): `stage` 'A8/D35', `method` 'gds.wcc component-contains-DIS', `gds_version` '2.13.11', `unreachable_drugs_graphwide` 6801, `edgeless_drugs_degree0` 4333, `whitelist_unreachable` 135, `whitelist_clean_rows` 1565, `holdout_unreachable_by_split`, two guards, `whitelist_policy`. |
| `data/holdout/disease_xwalk.parquet` | Its five columns (App. C19). |
| `data/gold/gold_negatives.parquet` | Ten columns, 2,212 rows (App. C27). |
| `rotate_random.pt` | The fifteen keys of a PyKEEN training checkpoint (App. C11). |

---

## 7. Decisions

"Later status" is taken from the project document `RETRACERX_PHASE_D_STATUS_COMPLETED.md` and from
the Phase B and Phase C conversation records, not from this chat. The D-D numbers are the chat's
own, given when it wrote each decision into the status document (turns 15, 83, 115). Their full
text stands in the project document at the lines given.

### 7.1 Frozen decisions

| ID | decision | rationale (the chat's) | alternatives rejected | decided by | later status |
|---|---|---|---|---|---|
| D-D1 (line 95) | The KGE baseline is trained with the training-split indication edges, rebuilt from the removed-edges file; the agent's graph stays stripped. | Without them the model "has no `treats` relation to score". "The asymmetry … is fair: neither sees *test* pairs." | Training on the triples file as it is. | How-to; assistant, turn 3. | Stands. |
| D-D2 (96) | The relation string is derived from the file, never typed in. Result `DRG-DIS__INDICATION`. | The how-to has it in two spellings; triples keep the hyphen, Neo4j uses the underscore. | A constant; a helper `composite()` was shown and not used. | Assistant, turn 3; user's question, turn 4. | Stands. Phase B reads `ind_relation` from `d1_meta.json`. |
| D-D3 (97) | The disease collapse is applied to the rebuilt indications before the split. | The removed-edges file has raw node ids; the holdout has chosen ids; a held-out pair could return under an alternate id. | The how-to's sketch without the collapse. | Assistant, turn 3. | Stands. |
| D-D4 (98) | Exclusion by split: listed pairs for `random`; every edge of a held-out drug or disease for the cold splits. | "it's the difference between a true zero-shot test and a leaky one". | Pair-level exclusion on all splits. | Assistant, turn 3 ("One judgment call I made"); explained at turn 7; not contested. | Stands. |
| D-D5 (99) | Inverse triples are created on the training set. | A8 left direction to training time (D-A8-2). | — | How-to; assistant, turn 3. | Stands. |
| D-D6 (100) | The two "unscoreable" populations are kept apart; D3 applies the reachability ceiling by whitelist membership. | Missing from the vocabulary is one thing, no path to a disease another. | Using the smaller count as the ceiling. | Assistant, turns 13, 15. | Row unchanged. The method named in it was replaced at turn 63 by the per-drug table (§8.5 O34). |
| D-D7 (101) | The A8 ceiling is read from `holdout_unreachable_by_split` (counts). Random 20, drug_cold 16, disease_cold 23. | The other key does not exist; the how-to's order was reversed. | — | Assistant, turn 13, after the check of turn 12. | Stands. |
| D-D8 (102) | One RotatE model per split, from the saved D1 sets; dimension 256, Adam 0.001, one negative per positive, seed 42. | Each split excludes other indications. | Rebuilding the sets inline, as the how-to's snippet does. | Assistant, turn 21. | Stands. |
| D-D9 (103) | Early stopping on 5,000 triples carved from training; ceiling 300 epochs, patience 3, every 10 epochs, relative delta 0.002. | "so the data picks the number, not you". | A fixed 50 epochs; stopping on the test set; `TriplesFactory.split()`. | User's question (turn 22); assistant, turns 23–29. | Stands. A wrong reference to "D-D9" came into the document later with the Phase C addendum (§12.3). |
| D-D10 (104) | The trained model is the one artifact reused as Phase B's `score_pair` tool. | "One provenance for KGE scores". | Training a second copy. | How-to (by turn 15); written at turn 83. | Phase B's ranking loads it; the Phase C agent does not call `score_pair` (Phase C record). |
| D-D11 (105) | PyKEEN's own metrics are smoke metrics, not the project metric. | They rank against all nodes, unfiltered and unstratified. | — | Assistant, turn 21. | Stands. |
| D-D12 (106) | Evaluation is filtered, whitelist-scoped and stratified; Stratum A is primary. | "only Stratum A tests novel prediction". | — | How-to; assistant, turn 63. | Stands. |
| D-D13 (107) | Stratum C comes from `a8_unreachable_drugs.parquet`; the checksum compares distinct drugs. | A8 counts drugs; a held-out positive is a pair. | The count as a list of pairs; the first checksum on pairs. | Assistant, turns 63, 75. | Stands. |
| D-D14 (108) | Two candidate modes are kept and both emitted; "Metric of record chosen at report time". | They answer different questions (capability, deployment). | The assistant's proposal to make `plus_true` the metric of record at once. | **The user**, turn 82: "I will decide and include the metric of record in the report later." | The project document's header: `plus_true` Stratum A "adopted as the capability metric for the agent comparison", the final choice "still confirmed at report time". No turn of this chat ratifies a metric. |
| D-D15 (109) | The filter removes other known-true drugs of the disease: the stripped indications and the split's held-out positives. | The usual filtered protocol. | — | Assistant, turn 63. | Stands. |
| D-D16 (110) | One metric engine, many rankers through `rank(disease, universe)`. | A ranker cannot change the metric. | Separate evaluation code per system. | How-to; assistant, turn 85. | Phase C plugged its rankers in from outside and left the harness file unchanged (Phase C record). |
| D-D17 (111) | The per-query table is the shared substrate for D6, D7, D8. | One table, one schema. | — | Assistant, turn 85. | Stands; see §8.1 F10 on how the table is written. |
| D-D18 (112) | Negatives of record: the per-split holdout negatives, not A5's 2,212. | Already keyed on graph ids, per split, held out. | A join of A5's negatives to graph ids (turn 95). | Assistant, turn 97, after the user's paste of turn 96. | Stands. |
| D-D19 (113) | AUROC with its interval is the signal; AUPRC only against prevalence; Stratum A beside the full set. | The holdouts are positive-heavy. | — | Assistant, turn 99. | Stands. |
| D-D20 (114) | Scores by `score_hrt` on the forward relation; held-out positives only. | Inverse triples were trained. | — | Assistant, turn 99. | Stands. |
| D-D21 (115) | Bootstrap of per-query values, 2,000 re-samples, seed 20260727; whitelist Stratum-A cells are not to be reported as point estimates. | n = 4 to 6. | Bootstrapping an aggregate. | Assistant, turns 105, 107. | Stands. |
| D-D22 (App. A3) | Paired significance: bootstrap of the per-query difference between two rankers on the same queries. | "isolates the system effect". | — | Assistant, turn 105. | Rewritten in the project document: "**DONE** — computed in Phase C". |
| D-D23 (117) | Miss taxonomy for KGE: ceiling and ranking miss; retrieval, reasoning, hallucination not applicable. | KGE ranks the whole pool. | — | Assistant, turn 111. | Stands; the agent's columns were filled in Phase C. |

### 7.2 Design choices recorded in the scripts or the replies

| choice | rationale | turn |
|---|---|---|
| The set-level branch for the cold splits also covers `drug_cold` | "The same logic applies symmetrically to `drug_cold`". | 7 |
| All three splits built in one D1 run | The triples file is read once; the first two "just overwrite identically". | 17 |
| Training sets are loaded from disk, not rebuilt, in D2 and after | A rebuild "risks a *different* entity/relation map". | 21 |
| A three-epoch TransE pass before the real run | Shows the loop and the GPU work. | 21 |
| Batch size 8,192 instead of the default 4,096 | "the L40S (48 GB) comfortably takes 8192+". | 21 |
| The validation part is cut by a seeded permutation and rebuilt with the inverse-triple flag forced on | `split()` lost the flag. | 29 |
| The random model is recovered from the checkpoint, not retrained | "you didn't lose the training". | 37–43 |
| The smoke figures of the recovered model are measured on the test triples | To complete the record; "D3 loads `trained_model.pkl`, not the meta". | 59 |
| Classification is ceiling-first | "Each held-out positive is classified in ceiling-first order". | 63 |
| One scoring call per disease | Positives are grouped by disease. | 63 |
| Output names carry the candidate mode | "so the two eval regimes don't overwrite each other". | 79 |
| The harness imports D3's reference builders | "there's one metric engine, not two". | 85 |
| The two language-model rankers are stubs that raise on construction | "the interface is frozen now so the metric code never changes when they land". | 85 |
| A mock ranker as the chance floor | The engine can be tested with no model. | 85 |
| No D3 numbers into the status document before Stratum A is large enough | "don't write *any* D3 numbers into the status doc until Stratum A has enough pairs to mean something". | 75 |
| The status document is extended by separate files, merged by the user | The user's instruction: "do not contain the historical content". | 82, 114 |
| A "significant" paired line on four pairs is not reported | "Log it explicitly as suppressed-by-n, not as a finding." | 127 |
| Paired differences of a ten-thousandth are not read as an effect | "statistical-significance-without-practical-significance". | 129 |
| The negatives check fails only on keys, collapse and overlap; counts are printed | "a count that differs from an undocumented expectation isn't wrong, just unconfirmed". | 133 |

### 7.3 Hand-offs and contracts created for later steps

C1–C8 are in the status files (their "forward contract" sections); C9 is the reply of turn 117.

| ID | for | content | status at end of chat | later status |
|---|---|---|---|---|
| C1 | D2 (turn 15) | Load the saved sets; the trained model is also Phase B's scoring tool; inverse relations are already in the set. | Met within the chat. | — |
| C2 | D3 (turn 15) | Rank over the 1,565 only; report the A8 ceiling as a cap; stratify by circularity. | Met, with a second candidate mode added. | — |
| C3 | Phase A's record (turn 15) | File ED3 as an erratum against the "23/16/20" wording; add a note on the hyphenated KGE form of the relation. | Queued; not done in this chat. | ED3 still open in the project document (§12.3). |
| C4 | D4 and the report (turn 83) | One candidate mode is to be the metric of record, the other a ceiling. | Open. | See D-D14. |
| C5 | D7 (turn 83) | "No Stratum-A delta may be called significant without D7 bootstrap CIs." | Met for KGE against the mock ranker. | The agent's paired figures were computed in Phase C. |
| C6 | Phase B (turn 115) | The ungrounded ranker needs a name-to-identifier linker; rank-derived pseudo-scores with a caveat; the retrieval-miss bucket. | Stated. | Built in Phases B and C. |
| C7 | Phase C (turn 115) | The agent's ranker into the same schema; then hallucination, plausibility, the matrix, the paired test. "The KGE baseline is the FLOOR." | Stated. | Done in Phase C, except plausibility (deferred there). |
| C8 | before the final matrix (turn 115) | ED9: re-run D3 split by split. ED10-cand: a script on the provenance of 319 and 323. | Both run and read at turns 124–135; not written into any status file. | The project document still lists both as deferred (§12.3). |
| C9 | Phases B and C (turn 117) | The briefing: invariants (one holdout, no held-out pair in retrieval, fixed candidates), disease_cold as the split that matters, the small Stratum A, the linker, per-query retrieval instrumentation, rubric before generation, one pseudo-score convention, the two debts, the undecided metric of record. | A reply only (App. E56). | A document with an item on the 217 positives was attached to the Phase C chat (§8.5 O71). |
