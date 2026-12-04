# ReTraceRx — Conversation record: Phase D (KGE baseline and evaluation) — Part 2 of 12: deliverables

Continues `RETRACERX_CHATDOC_D_Baseline_Evaluation_1_RECORD.md` (§0–§4). The rules this record
follows, the evidence tags and the jargon are set out at the top and in §0 of Part 1. In brief:
**[V]** = visible in the chat transcript · **[I]** = the documenter's own inference or observation ·
**[U]** = not recoverable from the transcript. *App.* references point into Parts 6–12.

---

## 5. Deliverables

### 5.1 Scripts and generated files

The scripts are **not reprinted** in this record; the repository is their source. All live under
`scripts/` on the box. None was run by the assistant against data: "I couldn't execute this here
since the `data/` tree isn't in this environment" (turn 3). From turn 79 on, each new script was
parsed once in the sandbox (`ast.parse`) before it was handed over.

Most edits were made **by the user on the box**, from short code blocks in the replies. Those
blocks are in the replies of App. E; the table "what each edit changed" below lists them.

| file | role | written | edited | ran on the box? |
|---|---|---|---|---|
| `d1_assemble_kge_data.py` | Builds, per split, the KGE training and test sets: mechanism triples plus the indication edges that stay in training; held-out indications as the test set. | 3 | 8 (user, two places), 13 (patch in the reply) | Yes **[V]**: two splits (App. C1, C3), three splits (App. C4). |
| `check_a8_reachability.py` | Read-only look into `a8_reachability.json`: prints its layout and where per-split counts sit. | 11 | — | Yes **[V]** (App. C2). |
| `d2_train_kge.py` | Trains one RotatE model per split from the saved D1 sets; optional three-epoch TransE sanity pass. | 21 | 25, 27, 29, 31, 37, 47, 49 (all in replies) | Yes **[V]**: random (App. C5–C9; the save failed), disease_cold (App. C13), drug_cold (App. C16). The copy that ran is not the turn-47 text in every line (§8.5 O32). |
| `d2_verify_ranking.py` | Ranks the candidate drugs for one held-out disease with a trained model — a check that model, relation string and whitelist filter work together. | 21 | 67 | Yes **[V]** (App. C18). |
| `d3_evaluate_kge.py` | Evaluation by stratum: filtered rank of each held-out drug among the candidates, Hits@k and MRR per stratum, ceilings. | 63 | 71 (one line), 79 (whole file rewritten) | Yes **[V]**: first version (App. C21), rewritten version in both modes (App. C22), again after Phases B and C (App. C33). |
| `d4_harness.py` | The shared harness: one metric engine, rankers plugged in through `rank(disease, universe)`. Holds the KGE ranker, a mock ranker and two stubs. | 85 | — | Yes **[V]** (App. C23, C24, C31). |
| `d5b_auroc_kge.py` | AUROC and AUPRC of the KGE score, held-out positives against the holdout's negatives, with bootstrap intervals. | 99 | — | Yes **[V]** (App. C29). |
| `d7_bootstrap_ci.py` | Bootstrap intervals for every cell of the per-query tables; paired test between two rankers. | 105 | — | Yes **[V]** (App. C30, C31); later runs with further rankers are known only through the replies (App. E59–E61). |
| `d8_error_analysis.py` | Where the misses land: rank bands, median rank, ceiling counts. | 111 | — | Yes **[V]** (App. C32). |
| `check_holdout_negatives.py` | Integrity check of the per-split holdout negatives: keys, collapse, overlap with positives, counts, provenance. | 133 | — | Yes **[V]** (App. C34). |

#### `d1_assemble_kge_data.py` (turn 3)

| item | value |
|---|---|
| Inputs | `data/kge_triples.tsv`; `data/holdout/removed_edge_ids.csv`; the collapse table (as written: `data/a6_disease_collapse.parquet`; on the box `data/manifest/…`, turn 8); `data/holdout/disease_xwalk.parquet`; `data/holdout/a8_reachability.json`; `data/holdout/splits/{split}_holdout_positives.csv` |
| Option | `--splits` (default `random disease_cold`; also `drug_cold`) |
| Relation string | Not typed in: taken from a surviving `DRG…` relation of the triples file — the character between the two codes of its label, then `DIS__INDICATION`. Stops if no relation has `__`, if the joiner is neither `-` nor `_`, or if the built string is already in the file ("`DRG-DIS` was NOT fully removed; stop and re-check A7"). |
| Indication pool | Rows of the removed-edges file with label `DRG-DIS` and relation `INDICATION`; `from` taken as the drug, `to` as the disease; disease ids mapped to their chosen node; de-duplicated. |
| Exclusion from training | `random`: the listed test pairs. `drug_cold`: every edge of a held-out drug. `disease_cold`: every edge of a held-out disease. |
| Checks that stop | No held-out pair may remain in training; the relation string must be in the training vocabulary; the collapse table must have `umls_cui` and `chosen_okg_dis_id`; the removed-edges file must have `from`, `to`, `label`, `relation`. |
| Training set | Mechanism triples and remaining indications, written to a temporary file and read with inverse triples switched on. |
| Test set | Held-out pairs whose drug and disease are both in the training vocabulary; the others are counted and listed in `d1_meta.json`. |
| Printed | `[IND] derived indication relation = …`; `[ind] N raw …`; `[collapse] N alternate disease ids …`; `[ind] N indication edges after collapse + dedupe`; per split `[split] test positives=… scoreable=… unscoreable(missing entity)=…  (a8 graph-unreachable=…)` and `[split] saved -> …  train_triples=… train_ind=… test=…`; `D1 complete. …` |

#### `d2_train_kge.py` (turn 21; training function as given at turn 47)

| item | value |
|---|---|
| Options | `--splits` (default `random disease_cold`); `--model` (`RotatE` default, `ComplEx`, `TransE`); `--embedding-dim` 256; `--epochs` 50 (the user ran with 300); `--batch-size` 4096 (the user ran with 8192); `--seed` 42; `--sanity` |
| Loads | The saved D1 sets with `from_path_binary`; stops if inverse triples are off. |
| Sanity pass | TransE, dimension 64, 3 epochs, batch 4096, on the first split only; prints the first and last loss and `OK` or `NOT FALLING`. |
| Validation carve | 5,000 training triples picked by a seeded random permutation; both parts rebuilt with `clone_and_exchange_triples(…, create_inverse_triples=True)`. |
| Training | PyKEEN `pipeline`: basic negative sampler, one negative per positive; Adam, learning rate 0.001; early stopping every 10 epochs, patience 3, relative delta 0.002, on MRR over the validation part; checkpoint `{model}_{split}.pt` every 10 minutes; the test set passed as `testing`. |
| Saves | `result.save_to_directory(artifacts/kge_{model}_{split})` and `d2_meta.json`. |
| Final lines | `D2 complete. Verify plumbing with:  python scripts/d2_verify_ranking.py --split disease_cold` |

#### `d3_evaluate_kge.py` (turn 79, the rewritten file)

| item | value |
|---|---|
| Options | `--splits` (default `random disease_cold`); `--candidate-mode` `plus_true` (default) or `whitelist` |
| Reference sets | The 1,565 candidates; the unreachable drugs (the id column of `a8_unreachable_drugs.parquet`); the set of stripped indication pairs after the collapse ("circular"); per disease, the drugs known to be true; the per-split counts of the A8 file. |
| Classification, in this order | `C_unreachable` if the true drug is in the unreachable table; in `whitelist` mode `C_not_candidate` if it is not among the 1,565; otherwise `B_circular` if the pair was a stripped indication, else `A_independent`. |
| Ranking | One scoring call per disease (`predict_target` with the disease as tail and the indication relation); the pool is the 1,565, plus the true drug in `plus_true` mode; other known-true drugs of the disease are removed; rank of the target, or none. |
| Checksum | Distinct drugs in `C_unreachable` against the A8 count for the split; a warning line if they differ. |
| Printed | `=== D3 eval: split  (candidate_mode=…) ===`; `[split] positives=…  A(primary) n=… Hits@10=… MRR=…  \|  B n=…  C_unreach=…p/…d (a8 …d, ok=…)  C_notcand=…  max_recall=…` |
| A property of both versions | The map of known-true drugs is built once and extended with each split's held-out pairs in turn (§8.1 F9). |

#### `d4_harness.py` (turn 85)

| item | value |
|---|---|
| Imports | `load_reference`, `metrics`, `apply_remap`, `KGE_DATA`, `SPLIT_POS` from `d3_evaluate_kge` — the scripts folder must be on the Python path. |
| Options | `--ranker` (required: `kge`, `mock`, `ungrounded_llm`, `grounded_agent`); `--splits`; `--candidate-mode` |
| Interface | `rank(disease, universe)` returns drug ids, best first; `universe` is the 1,565 plus every held-out drug of the split. |
| Rankers | `KGERanker` (name `kge_rotate`); `MockRanker` (name `mock`: a generator seeded with 0 shuffles the list made from `universe`); two stubs whose constructors raise `NotImplementedError`. |
| Difference from D3 | A copy of the known-true map per split. |
| Printed | `=== D4 harness: ranker=…  split=…  mode=… ===`; `[split] A n=… Hits@10=… MRR=…  B n=…  C=…p/…d (ok=…)  max_recall=…` |

#### `d5b_auroc_kge.py`, `d7_bootstrap_ci.py`, `d8_error_analysis.py`, the two check scripts

| script | what a re-run needs to know |
|---|---|
| `d5b_auroc_kge.py` | Option `--splits`. Negatives from `data/holdout/splits/{split}_holdout_negatives.csv` (for disease_cold the headline file `data/holdout/holdout_negatives.csv` is a fallback; no other fallback: it stops). Positives tagged C / B / A as in D3 without the whitelist condition. Score = `model.score_hrt` on (drug, indication relation, disease). Two positive sets against the same negatives: `full_AB` and `A_only`. Intervals: 2,000 re-samples of the pairs, seed 0. Prints `[split] full_AB  pos=… neg=… prev=…  AUROC=… [lo, hi]  AUPRC=… [lo, hi]`. |
| `d7_bootstrap_ci.py` | Reads every `artifacts/d4_harness/d4_perquery_*.csv`. `N_BOOT = 2000`, `SEED = 20260727`. Per cell (ranker, split, mode, stratum A / B / A∪B): MRR and Hits@1/3/10 with interval. Options `--paired RANKER_A RANKER_B` (default `kge_rotate` against `mock` when both are present) and `--stratum` (default `A_independent`); the delta is A minus B. Prints the Stratum-A cells and, per paired cell, `SIGNIFICANT (CI excludes 0)` or `not significant (CI includes 0)`. |
| `d8_error_analysis.py` | No option. Reads the same per-query tables and the candidate list (its row count is the pool size). Per cell: top-10 count, misses, rank bands 11–50 / 51–100 / 101+, median rank and its share of the pool; a printed label `BURIED ~ random` (share 0.40 or more), `some signal` (0.20 or more) or `signal`. |
| `check_a8_reachability.py` | No option. Looks for the file under `data/manifest/`, then `data/holdout/`. Its table of expected counts has random 23 and disease_cold 20 — transposed (§8.2). |
| `check_holdout_negatives.py` | Option `--splits` (default all three). Exits with code 1 if a key column is missing, a disease id changes under the collapse, or a negative pair is also a positive of the same split. Counts and provenance are printed only. Knows one expected count: disease_cold 208. |

#### Files the scripts generate

| file | from | contents |
|---|---|---|
| `artifacts/kge_data/<split>/train_factory/`, `test_factory/` | D1 | PyKEEN sets in binary form |
| `artifacts/kge_data/<split>/d1_meta.json` | D1 | `split`, `ind_relation`, `n_train_triples`, `n_train_indications`, `n_test_positives`, `n_test_scoreable`, `n_test_unscoreable`, `a8_unreachable`, `unscoreable_pairs` |
| `artifacts/kge_rotate_<split>/` | D2 | For disease_cold and drug_cold: what `save_to_directory` writes (`trained_model.pkl`, `training_triples/`, `results.json`) and `d2_meta.json` with `split`, `model`, `embedding_dim`, `epochs`, `batch_size`, `seed`, `device`, `wall_seconds`, `final_loss`, `smoke_metrics_all_entity_ranking`, `note` (App. C13). For random: only `trained_model.pkl` written by the recovery (App. D1) and a `d2_meta.json` of another layout written by a heredoc (App. D2, C15). |
| `~/.data/pykeen/checkpoints/rotate_<split>.pt` | D2 | PyKEEN's training checkpoint, outside the repository; 1,174,810,213 bytes for random (App. C10) |
| `artifacts/d3_eval/d3_metrics_<split>_<mode>.json`, `d3_perquery_<split>_<mode>.csv` | D3 | Per-stratum metrics with the ceiling block; one row per held-out pair (`split`, `disease`, `drug`, `stratum`, `rank`). The first version's run left files without the mode in the name. |
| `artifacts/d4_harness/d4_<name>_<split>_<mode>.json` | D4 | One summary per run cell; `<name>` is the ranker's own name (`kge_rotate`, `mock`) |
| `artifacts/d4_harness/d4_perquery_<ranker>_<mode>.csv` | D4 | The per-query table (`ranker`, `split`, `candidate_mode`, `disease`, `drug`, `stratum`, `rank`); `<ranker>` is the command-line word (`kge`, `mock`). Written anew by every run, with that run's splits only (§8.1 F10). |
| `artifacts/d5_discrimination/d5b_discrimination_<split>.json` | D5(b) | Counts, dropped pairs, prevalence, AUROC and AUPRC with intervals for both positive sets |
| `artifacts/d7_stats/d7_percell_ci.csv`, `d7_paired_<a>_vs_<b>.json` | D7 | Per-cell intervals; paired deltas. Both are overwritten by each run. |
| `artifacts/d8_error/d8_ranking_miss_by_stratum.csv`, `d8_ceiling_buckets.csv`, `d8_error_summary.json` | D8 | Rank distributions and ceiling counts |

#### What each edit changed

| turn | script | change | why |
|---|---|---|---|
| 8 | D1 (user) | `COLLAPSE_PQ = MANIFEST / "a6_disease_collapse.parquet"` | The file is under `data/manifest/` (§8.1 F1). |
| 8 | D1 (user, not reported) | The crosswalk is read through its column `okg_dis_id` | Inferred at turn 71: "you must have adjusted it there at runtime" (§8.1 F1). |
| 13 | D1 (reply) | The A8 figure is read from `holdout_unreachable_by_split` as an integer; the printed label becomes `(a8 graph-unreachable=N)` | §8.1 F2. |
| 25 | D2 (reply) | `stopper="early"` with its settings; the epoch ceiling written as the number 300 | Turn 23: let the data pick the number of epochs. |
| 27 | D2 (reply) | A validation part cut with `tr.split(…)`; the pipeline gets `validation=` | So that the stopper does not look at the test set. Failed (§8.1 F3). |
| 29 | D2 (reply) | The cut redone with a seeded permutation and `clone_and_exchange_triples`; `evaluator_kwargs=dict(automatic_memory_optimization=True)` added; the epoch ceiling is again the option | §8.1 F3. The new argument failed (F4). |
| 31 | D2 (reply) | The `evaluator_kwargs` line removed | §8.1 F4. |
| 37 | D2 (reply) | The line `out = OUT / f"kge_{model.lower()}_{split}"` put back | The carve edit had removed it (§8.1 F5). |
| 47 | D2 (reply) | The whole training function given again: `out` defined before the pipeline call; meta fields `epochs_ceiling` and `stopped_epoch`; the last print shows `best_epoch` | The user's question about `out` and `OUT`. |
| 49 | D2 (reply) | An unused line `m = result.metric_results.to_dict() …` to be deleted | The user found it in their file. |
| 67 | verify (reply) | `assert IND in tr.relation_to_id, …` | §8.1 F6. |
| 71 | D3 (reply) | `.select(okg_id="okg_dis_id", umls_cui="umls_cui")` | §8.1 F7. |
| 79 | D3 (assistant, whole file) | The candidate mode; ceiling counts in pairs and in distinct drugs; checksum on drugs; an assert on the relation; file names with the mode | Turns 75 and 78 (§8.1 F8, §7.1 D-D13, D-D14). |

### 5.2 Documents produced

Not reprinted. The chat wrote the Phase D status document as **three files**; the user merged them
outside the chat ("It will be coalesced later offline", turn 114). The project holds the merged
and later extended file, `RETRACERX_PHASE_D_STATUS_COMPLETED.md` (592 lines), called "the project
document" below. Line numbers are that file's.

| document | turn | what it is |
|---|---|---|
| `RETRACERX_PHASE_D_STATUS.md` | 15 | The base document, "organised and formatted the same as" the Phase A status document, to the end of D1. 276 lines. |
| `RETRACERX_PHASE_D_STATUS_D2_D3_EXTENSION.md` | 83 | Additions for D2 and D3 only, section by section, numbering continued. |
| `RETRACERX_PHASE_D_STATUS_D4_D8_EXTENSION.md` | 115 | Additions for D4, D5(b), D7, D8 — "the pre-B/C block". |

**The base document (turn 15) — contents and where they stand in the project document**

Checked by script: the file was transcribed in full and compared line by line; 196 of its 218
non-blank lines are in the project document word for word.

| part (the document's own numbering) | content | in the project document |
|---|---|---|
| Head | Title; "Living document."; precedence (this document over the how-to; the Phase A record over this document); header table | Text as written (lines 1–7); the header rows "Last updated", "Stages complete" and "Next" rewritten → App. A1 |
| Tags and update convention | The project's [V] / [I] / [U]; which sections to edit after each sub-stage | As written (25–39) |
| 1 Status board | Rows D0–D9; a definition-of-done table; a warning block on the two "unscoreable" populations | Rows D0 and D1 as written; rows D2–D9 and all eight definition-of-done rows rewritten → App. A1; the warning block as written (71–76) |
| 2 Environment | Inherits Phase A's; D1 on CPU; where two files really are | As written (78–88) |
| 3 Decisions | D-D1 to D-D7 | As written (95–101) |
| 4 Facts | D1 inputs; indication reconstruction; per-split table; "GD1 gate checks" 1–4; drug_cold not built | As written (128–169) |
| 5 Artifacts | D1 outputs; two scripts; inputs consumed | As written; the sub-heading "Scripts" dropped |
| 6 Errata | ED1 to ED5; three superseded beliefs | As written; ED3 with a note added behind it |
| 7 Open items | Forward contracts to D2 and to D3; a queued Phase A write-back; two non-blocking items | As written (428–445) |
| 8 Failure log | D1-1, D1-2 | As written |
| 9 Reproduction | The session lines and two D1 commands with expected values | As written (496–512) — and still the only run order the project document has |
| 10 Changelog | Two rows dated 2026-07-27 (D0, D1) | As written |
| §C | Call-outs C-D1, C-D2, C-D3 | As written (530 on) |

**The D2–D3 extension (turn 83)**

Read side by side for the status rows, the decisions and the facts; 27 further passages checked by
script.

| part | content | in the project document |
|---|---|---|
| Head | Title, "Coalescing note", header table (the metric of record is "**deferred to the report**") | Not there → App. A2 |
| 1 Status rows | D2 and D3 complete; D4 next; a paragraph on definition-of-done items | D2 and D3 rows as written (46–47); the D4 row and the paragraph not there → App. A2 |
| 3 Decisions | D-D8 to D-D15 | As written (102–109) |
| 4 Facts | D2 training table with a warning on the smoke metrics; D3 in both modes; a cross-mode reading | As written (170–219) |
| 5 Artifacts | Six rows | As written |
| 6 Errata | ED6, ED7, ED8; two superseded beliefs | As written (410–412, 421–422) |
| 7 Open items | Contracts to D4, to D7 ("hard gate on interpretation"), to D5 and the write-up; two non-blocking items | As written (447–461) |
| 8 Failure log | D2-1 to D2-4, D3-1; a paragraph "Benign, not failures" on the out-of-memory lines | Rows as written (486–490); the paragraph not there → App. A2 |
| 10 Changelog | Two rows dated 2026-07-27 (D2, D3) | As written (522–523) |
| §C | C-D4, C-D5, C-D6 | As written (554–573) |

**The D4–D8 extension (turn 115)**

57 passages checked by script; 53 found word for word.

| part | content | in the project document |
|---|---|---|
| Head | Title, coalescing note, header table with a "Scope" line | Not there → App. A3 |
| 1 Status rows | D4, D5, D6, D7, D8 with "pending-B" and "pending-B+C" | Rewritten after Phase C → App. A3 |
| 3 Decisions | D-D16 to D-D23 | As written (110–115, 117), except D-D22, rewritten ("**DONE** — computed in Phase C") → App. A3 |
| 4 Facts | D4 validation; the D5(b) table and its reading; D7 per-cell and paired tables; D8 table, ceilings, readings | As written (222–241, 326–360) |
| 5 Artifacts | Five rows | As written |
| 6 Errata | ED9, ED10-cand; one superseded belief | Row text as written (408–409), each with a note in quotation marks added behind it |
| 7 Open items | Contracts to Phase B and to Phase C; deferred verification of ED9 and ED10-cand | As written (463–473) |
| 8 Failure log | D5-1, D4/D3-known; an opening sentence "No hard crashes …" | Rows as written (491–492); the sentence not there → App. A3 |
| 10 Changelog | Four rows dated 2026-07-27 (D4, D5(b), D7, D8) | As written (524–527) |
| §C | C-D7, C-D8, C-D9 | As written (575–588) |

None of the three files has a reproduction section for D2 to D8, and none says anything about
turns 118–135: the last word of the status document on ED9 and ED10-cand, as this chat wrote it, is
"RESOLVED in harness; D3 re-run DEFERRED" and "OPEN — deferred verify" (§9).

**The Phase D how-to — what the chat shows of it**

`ReTraceRx_PhaseD_Baseline_Evaluation_HowTo_v2` is an upload, not a project document, and no turn
shows its text. This chat did not write it; which chat did is not known from here. What the replies
say of it **[V]**:

| where in the how-to | what it holds, by the replies | turn |
|---|---|---|
| Line 42, line 51, its D9 | The relation string twice: `DRG-DIS__INDICATION` in code and `DRG_DIS__INDICATION` in prose | 3, 15 |
| Line 78 | The model "must predict indications zero-shot from mechanism structure." | 7 |
| D1 | A code sketch without the disease collapse; a per-row `map_elements`; only the listed test pairs excluded, for every split; the path `data/holdout/splits/{split}_holdout_positives.csv` | 3 |
| D0 / D3 | "23/16/20 per random/drug_cold/disease_cold" for the unreachable holdout positives | 13 |
| D2 | A snippet that builds the training set inline; the trained model doubles as Phase B's `score_pair`; training on a smaller subgraph allowed if the full one is too heavy | 15, 21 |
| D3, lines 105–133 | The accessor `["unreachable_positives"]["random"]`; a rank look-up without a guard; "filtered" named and not built; every held-out drug assumed to be a candidate | 63 |
| D4 and D5, within lines 135–195 | The agent's column labelled "(after Phase C)"; hallucination "from the Phase C verifier"; a figure of "1,425 true negatives"; AUPRC "better under class imbalance" | 85, 93, 99 |
| D6 | A KGE baseline without training indications as a comparator | 15 |
| D8, lines 196–206 | Five kinds of miss: unreachable, retrieval, ranking, reasoning, hallucination | 111 |

**A text that is not a file.** The briefing for Phases B and C at turn 117 (App. E56) was written
as a reply only (§7.3).

### 5.3 Superseded within the chat — not reproduced as files

| superseded | replaced by |
|---|---|
| D1's read of the A8 file under the key `unreachable_positives` (turn 3) | the patch of turn 13 |
| `d2_train_kge.py` as written (turn 21): 50 epochs, no stopper, no validation part | the snippets of turns 25–31 and the function of turn 47 |
| The validation carve with `tr.split()` (turn 27) | the carve by permutation (turn 29) |
| The pipeline call with `evaluator_kwargs` (turn 29) | turn 31 |
| Recovery of the random model from the best-weights file (turn 37), then in two steps from the checkpoint (turn 39) | the heredoc of turn 43 (App. D1) |
| `d3_evaluate_kge.py`, first version (turn 63): one candidate pool, checksum on pairs, output names without the mode | the rewritten file (turn 79) |
| The plan to take AUROC negatives from `gold_negatives.parquet` through a join (turn 95) | the holdout's own negatives (turn 97) |
| The bootstrap snippet for one cell (turn 85) | `d7_bootstrap_ci.py` (turn 105) |
| The adapter code for two rankers (turn 119) | Nothing in this chat: by the user, the columns were already done (turn 120) |
