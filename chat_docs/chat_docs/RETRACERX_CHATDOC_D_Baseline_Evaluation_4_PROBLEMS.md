# ReTraceRx — Conversation record: Phase D (KGE baseline and evaluation) — Part 4 of 12: problems and corrections

Continues Parts 1–3. The rules this record follows, the evidence tags and the jargon are set out
at the top and in §0 of Part 1. In brief: **[V]** = visible in the chat transcript ·
**[I]** = the documenter's own inference or observation · **[U]** = not recoverable from the
transcript. *App.* references point into Parts 6–12.

---

## 8. Problems and corrections

### 8.1 Failures (in order)

F1–F10 are this record's labels, in turn order. The second column gives the entry of the status
document's own failure log or errata where it has one; it logs seven of the ten.

| # | status doc | turn | what | surfaced as | fix | cost |
|---|---|---|---|---|---|---|
| F1 | D1-2, ED5 (the first half only) | 8 | Two paths of D1 did not fit the box: the collapse table is under `data/manifest/`, and the crosswalk's id column is `okg_dis_id`, not `okg_id`. | The user changed the script before pasting the first run and reported the first change only; the second is inferred at turn 71. No failure output was pasted. | Two edits by the user. | Not shown |
| F2 | D1-1, ED2 | 8–13 | D1 read the A8 figure under a key that does not exist; with defaults at both levels the read gave 0. | `(a8 unreachable for split=0)` on both splits; no stop. | A diagnostic script (turn 11); a patch in the reply (turn 13). | One re-run of D1 |
| F3 | D2-1 | 26–29 | The validation carve used `TriplesFactory.split()`, whose parts did not carry the inverse-triple flag. | An assertion in the user's patched script (App. C5), after the sanity pass. | Carve by permutation and `clone_and_exchange_triples` (turn 29). | One failed start |
| F4 | D2-2 | 29–31 | The same reply added `evaluator_kwargs=dict(automatic_memory_optimization=True)`. | "TypeError: Evaluator.__init__() got an unexpected keyword argument" (App. C6). | The line removed (turn 31). | One failed start |
| F5 | D2-3 | 27–44 | The carve snippets replaced the stretch of code that defined `out`; the save step still used it. | "NameError: name 'out' is not defined" after 2 h 52 min of training and the final evaluation (App. C9). The script stopped before disease_cold. | The model recovered from the checkpoint by a heredoc (App. D1); the line put back; the meta file regenerated (App. D2). | The random run's save, its smoke metrics as first measured, and its training log beyond what was pasted |
| F6 | D2-4 | 66–67 | `d2_verify_ranking.py` asserted on `tr.relations_to_ids`, a method. | "TypeError: argument of type 'method' is not iterable" (App. C17). | `assert IND in tr.relation_to_id` (turn 67). | One failed run |
| F7 | D3-1 | 70–71 | `d3_evaluate_kge.py` read the crosswalk column `okg_id` — the same line as in D1 (F1). | `ColumnNotFoundError`, listing the real columns (App. C19). | The column aliased from `okg_dis_id` (turn 71). | One failed run |
| F8 | ED8 | 74–79 | The checksum compared unreachable *pairs* with A8's count of *drugs*. | Three warnings, 22 ≠ 20, 28 ≠ 23, 32 ≠ 16 (App. C21); the run completed. | Checksum on distinct drugs in the rewritten script (turn 79). | None; the same run exposed the starved Stratum A (§8.2) |
| F9 | ED9; "D4/D3-known" | 63–85 | In D3 the map of known-true drugs is one object for all splits of a run and grows with each split's held-out pairs. | Not by any output: stated by the assistant when it wrote the harness (turn 85). | The harness copies the map per split. D3 itself was not changed. | None shown (§8.2) |
| F10 | — | 108 | The harness writes one per-query table per ranker and mode, anew at every run. The second mock run (two splits) replaced the first (random). | Not noticed: the second D7 run has no mock cell and no paired line for random (App. C31); D8 has no mock row for random (App. C32). | None. | The random paired result exists only in the first printout; the status table joins two runs |

The status document's log has two further rows that are not failures of a run: **D5-1** (the first
plan for the negatives, §8.2) and the paragraph on out-of-memory lines (§8.4).

### 8.2 Five investigations, step by step

**(a) The reachability figure: key, kind, order, unit**

| step | turn | what happened |
|---|---|---|
| 1 | 3 | D1 is written to print, per split, the number of unreachable positives from `a8_reachability.json` under `unreachable_positives`; its docstring says "(the 23/16/20 unreachable positives)". |
| 2 | 8–9 | Both splits print 0. The reply: "the record expects 23/20. Your `a8_reachability.json` key path or split naming likely differs". |
| 3 | 11–12 | `check_a8_reachability.py` prints the file: counts under `holdout_unreachable_by_split`, random 20, drug_cold 16, disease_cold 23. Its own table of expected values has 23 for random and 20 for disease_cold. |
| 4 | 13 | Three findings: wrong key; "The values are counts, not pair-ID lists"; "The order I gave you earlier was transposed — the artifact wins." The how-to's wording is named as the source. Since the file gives counts only, the ceiling pairs are to be found another way: by whitelist membership. |
| 5 | 14 | The user points to two more A8 files, one of them the per-drug table `a8_unreachable_drugs.parquet`. |
| 6 | 63 | D3 takes the unreachable drugs from that table and keeps "not in the whitelist" as a second, separate class. |
| 7 | 74–75 | The counts do not match: 22, 28, 32 against 20, 23, 16. "a8's `holdout_unreachable_by_split` counts **distinct unreachable drugs**; my `C_unreachable` counts **positive pairs**." |
| 8 | 80 | With distinct drugs counted, all three splits match. |

**(b) The lost save and the recovery of the random model**

| step | turn | what happened |
|---|---|---|
| 1 | 27, 29 | Two carve snippets are to replace the code from the load line through the pipeline call. The line `out = OUT / …` lay inside that stretch. |
| 2 | 34–35 | Training stops early at epoch 90. The reply: "Yes — `random` is done." |
| 3 | 36–37 | The script fails at `out.mkdir`. "The weights survive; only the copy into `artifacts/` didn't happen." A recovery from the best-weights file named in the log is given. |
| 4 | 38–39 | The folder holds only `rotate_random.pt`. "because the stopper stopped at epoch 90 it **already reloaded the epoch-60 best weights before this checkpoint was written at 14:31**". Recovery from the checkpoint. |
| 5 | 40–44 | One snippet, then a heredoc; it runs: `model_state_dict` loads with nothing missing, the model object is saved. |
| 6 | 46–49 | The whole training function is given again, with `out` defined before the pipeline call. |
| 7 | 52–61 | disease_cold has run meanwhile; its meta file is read. The random model loads; its smoke metrics are measured again on the test triples: MRR 0.067, not the 0.198 of the stopper. |

**(c) The starved Stratum A and the second candidate mode**

| step | turn | what happened |
|---|---|---|
| 1 | 63 | D3 as written sends a pair whose drug is reachable but not among the 1,565 into a ceiling class. The reply expects that count may be "near zero". |
| 2 | 74 | It is 229 / 249 / 335; Stratum A has 6 / 4 / 4 pairs. |
| 3 | 75 | "So your current code sends most graph-independent positives into `C_not_candidate` instead of Stratum A — it's *starving the primary metric* by construction." Two options are set out, a fixed shortlist and "Include the true drug"; the second is recommended "as the metric of record". |
| 4 | 76–80 | The user asks for both through one option. Rewritten script; Stratum A is 38 / 31 / 24 in `plus_true` mode. |
| 5 | 81–82 | The reply writes "(your metric of record)". The user: both modes into the record; the metric of record later. |

**(d) The negatives for AUROC**

| step | turn | what happened |
|---|---|---|
| 1 | 85–89 | D5(b) "needs the repoDB 1,425-negatives file (verify its path in your bundle)". |
| 2 | 90–91 | The user pastes two rows of an artifact table. "Neither of those is the negatives file"; the negatives "would be derived" from `repodb_resolved.parquet`. |
| 3 | 92–95 | The user names `gold_negatives.parquet` (2,212). The reply: 1,425 is "likely a stale or differently-filtered number"; then a plan to join the 2,212 to graph ids. |
| 4 | 96–97 | The user pastes the bundle rows: `holdout_negatives.csv`, 784 / 208 for the headline split. "This is the cleaner path". Per-split negatives "must" exist; to be confirmed. |
| 5 | 99–101 | The script finds per-split files: 319 / 208 / 323. The reply notes that only 208 matches the listing. |
| 6 | 102–103 | The user: log the "minor mismatch" for a later check. The note becomes ED10-cand at turn 115. |
| 7 | 132–135 | After Phases B and C: a check script; all three files pass keys, collapse, overlap and provenance. "The random/drug_cold counts (319/323) were never wrong — just previously unconfirmed". |

**(e) ED9: the shared filter**

| step | turn | what happened |
|---|---|---|
| 1 | 85 | "I fixed a latent D3 bug in the harness (flag it as ED9)." The effect "is almost certainly negligible and non-adverse"; "worth a quick re-run of D3 split-by-split". |
| 2 | 86 | The harness, with a copy per split, prints the same Stratum-A figures as D3 for all three splits. |
| 3 | 115 | ED9 is written into the status document: "RESOLVED in harness; D3 re-run DEFERRED". |
| 4 | 119 | "close **ED9** (re-run D3 split-by-split — or just confirm the harness's per-split `known` numbers match, since the harness already isolated it)". |
| 5 | 124–125 | The user re-runs D3 with the three splits in one command, in both modes. The figures are the old ones. "**ED9 is closed clean.**" |

What these sequences did and did not establish is in §8.5 (O11, O14, O27, O58, O63, O75).

### 8.3 Statements the chat itself corrected

| said at | statement | corrected at | correction |
|---|---|---|---|
| 3, 9 | Unreachable positives are 23 / 16 / 20 for random / drug_cold / disease_cold; "the record expects 23/20" | 13 | Random 20, drug_cold 16, disease_cold 23. |
| 3 | The collapse table is at `data/a6_disease_collapse.parquet`; the crosswalk has a column `okg_id` | 8 (user), 71 | `data/manifest/…`; `okg_dis_id`. |
| 13 | The A8 values are per-split counts of positives; a ceiling pair is one whose drug is not in the whitelist | 63, 75 | They count drugs; unreachable and not-a-candidate are two classes. D-D6 was not reworded. |
| 21 | 50 epochs | 23 | "Probably not for a final number"; early stopping. |
| 27 | "inverse-triple flag is inherited" by `split()` | 29 | It is not; the carve is done by hand. |
| 29 | `evaluator_kwargs=dict(automatic_memory_optimization=True)` "keeps the OOM auto-recovery on" | 31 | Not an argument of this version; "It was never needed anyway". |
| 31 | Each stopper evaluation "takes ~45 s like the sanity eval" | 32 (paste) | About 77 s; not remarked on. |
| 35 | "`random` is done"; the model is in `artifacts/kge_rotate_random/`; disease_cold "is still queued — the script now moves to it automatically" | 37 | Nothing was saved; disease_cold "never started". |
| 37 | The checkpoint folder holds two files; "The first is all you need." | 39 | One file; the checkpoint is used. |
| 57 | disease_cold's 0.028 against random's "~0.198" | 61 | "So don't record 0.198 anywhere as "random's result"": validation carve against test triples. |
| 59 | The recomputed figure "should land near the ~0.198 MRR" | 61 | 0.067. |
| 63 | A checksum mismatch "means the drug-id space … and the holdout don't line up" — "stop" | 75 | "The checksum failure is benign — it's a granularity mismatch". |
| 63 | The not-candidate count may be "near zero" | 75 | About a third of every holdout. |
| 91 | The negatives are "not a separately emitted file" | 93, 97 | `gold_negatives.parquet` exists; the holdout has its own negatives per split. |
| 93, 95 | The 2,212 are to be resolved to graph ids for AUROC | 97 | "you don't need to touch `gold_negatives.parquet`". |
| 107 | "essentially no signal on the zero-shot split" | 113 | "KGE has *some* pull even on disease_cold — but it's weak"; "*directional but not statistically distinguishable from random*". |
| 119 | The two rankers must still be implemented in the harness | 120 (user) | "The above columns are done." |
| 125–129 | The recovery null read as news | 130 (user) | "the recovery result was already discovered as part of Phase C." |

### 8.4 Small operational confusions

| turn | what happened | resolution |
|---|---|---|
| 0–2 | The upload did not arrive; the reply searched the project and broke off. | The user sent the message again with the file. |
| 8 | The user's question — is the disease_cold split the one to use for set-level exclusion — is answered as if it had asked whether set-level exclusion ran. | Not taken up again (§8.5 O9). |
| 28 | The patched script loaded the sets twice. | Once from the next run on. |
| 28–36 | Out-of-memory lines appeared during every evaluation; the replies call them "benign" (turn 29) and "**not** errors" (turn 31). | Evaluation completed each time. |
| 28, 30 | `--epochs 300` was passed while the turn-25 snippet fixed the ceiling in the code. | The option is used again from the turn-29 snippet on. |
| 46–48 | "a bit of confusion re out/OUT"; a leftover line in the user's file; a fragment pasted with flattened indentation. | The whole function given again (turn 47); the line deleted (turn 49). |
| 54–56 | "json is present … but does not open using cat": the reply takes it to be the random model's meta file, which did not exist; the paste that follows is disease_cold's. | — |
| 79 | The rewritten D3 script is in the transcript twice: a create call, then the same text written over the file by a shell command. The two texts differ in small things (the warning's mark is `[!]` in the second). | The second is the delivered file **[I]**. |
| 82 | "both plus_true and candidate_mode": the second word stands for the whitelist mode. | Understood so. |
| 108–113 | The mock row for random is missing from two outputs; the reply of turn 113 puts it down to "the print filter". | See §8.1 F10. |
| 118–121 | After Phases B and C the user asks how to get the full table; the reply explains how to build rankers that already exist elsewhere. The user means `d7_bootstrap_ci.py` by "d7_percell_ci.py". | "Yes — just run it". |
| 124–128 | Three user messages carried material that is not in the transcript. | Known through the replies (§12.2). |

### 8.5 The documenter's observations **[I]**

Things noticed while documenting; none is stated in the chat. Numbered O1–O82 in turn order.

| # | turn | observation | basis |
|---|---|---|---|
| O1 | 3 | The reply says it "cross-checked" the how-to "against the Phase A status record". No read of that document is visible before turn 15; two project searches at turn 1 are all there is. | Turns 1, 3 |
| O2 | 3 | Small things in D1's text: a constant `MANIFEST` defined and unused (until the user's change gave it a use); the docstring lists `train.tsv` as an output, the code writes only a temporary file; a function annotated to return two values returns three; the `random` branch computes its exclusion twice. | Script text |
| O3 | 3 | D1 takes the `from` end of every removed `DRG-DIS` edge as the drug and the `to` end as the disease. Nothing checks it. | Script text |
| O4 | 3–13 | "23/16/20" was read in the order random / drug_cold / disease_cold three times: D1's docstring, the reply of turn 9, and the expected-values table of the check script — which therefore flagged "!= expected" on values it could not have matched anyway. | App. C2 |
| O5 | 7–9 | The check offered at turn 7 (how many indication edges touch a held-out disease without being a listed pair) was never run. The answer came from D1's counts: 5,707 excluded against at most 784 listed. | App. E3, C1 |
| O6 | 8 | From D1's output: 693 of the 732 random positives are graph indications; 39 are not. The union of mechanism triples and indications lost no row. | §6.9 |
| O7 | 8 | 22 alternate ids are rewritten; A6's collapse covers 21 disease codes. The chat does not remark on it. | App. C1 |
| O8 | 8, 71 | The user changed two things in D1 and reported one. The status document logs one (ED5, D1-2) and words it as "would `FileNotFound`": no failure of either kind was pasted. | App. C1, E34 |
| O9 | 8–9 | "for set_level exclusion, disease_cold split to be used?" may ask which split to use. The reply shows that set-level exclusion ran. | Turns 8, 9 |
| O10 | 11–15 | "`.get(...)` returned `None`": D1's read had an empty dictionary and an empty list as defaults; it returned those. The wording went into ED2. | Script text |
| O11 | 13 | "a held-out positive is graph-unreachable exactly when its true drug isn't in `candidate_whitelist_reachable.csv`" does not hold: 229 / 249 / 335 held-out pairs have a reachable drug that is not a candidate (turn 74). The chat changed its method at turn 63 without saying that this sentence, and D-D6 built on it, were wrong. | App. E6, C21 |
| O12 | 15 | D0 is marked complete, with a changelog row "Frozen-input inventory verified present against how-to D0". No D0 step is in the chat; the D1 run is the only evidence that the inputs exist. | Turn 15 |
| O13 | 15 | "GD1 checks 4/4": two of the four are assertions of the script; the other two are arithmetic on printed numbers. No gate script exists, and the name GD1 appears first in this document. | Script text |
| O14 | 15 | The first status document says three times that the missing-entity pairs (5 / 1) are "a strict subset of" the A8 ceiling (20 / 23). Nothing had measured it, and turn 13 had said "They're different pairs and shouldn't be merged." Support by count comes only at turn 100 (O58). | App. E6 |
| O15 | 15 | ED2 speaks of "The how-to accessor". The key was in the assistant's own script of turn 3; that the how-to's D3 snippet uses it is said at turn 63. | Turns 3, 15, 63 |
| O16 | 15 | The changelog dates D0 and D1 2026-07-27, and the header gives library versions. Neither comes from a paste. The date fits the stamps of the first dated pastes (27 July, 11:22). | App. C5 |
| O17 | 15 | The reply's closing prose holds a stray CJK character ("真 20/16/23"). | App. E7 |
| O18 | 19, 97 | Two different sets of 13 are treated as one: the 13 drug_cold test *pairs* with an end missing from the vocabulary (D1), and the 13-row bundle file of holdout positives with an edgeless *drug* (A8's pre-flight on the headline holdout). No turn compares them. | App. C4, C28 |
| O19 | 21 | The estimates of the D2 reply — 30 to 90 minutes per split, about 190 thousand nodes, 48 GB — precede any run. Training took 2 h 52 min to 4 h 36 min. | App. E10 |
| O20 | 21 | `d2_verify_ranking.py` prints "PLUMBING OK" in every case, also when the true drug is not found. | Script text |
| O21 | 25 | The snippet writes `num_epochs=300` as a number; in that version `--epochs` did nothing. | App. E12 |
| O22 | 27 | The snippet begins with the load line and is to be placed "right after" the same line. | App. E13, C5 |
| O23 | 28 | PyKEEN's log gives the sizes of the split as [21598478, 5000]. They add up to 21,603,478, which is 181,495 fewer than the set's 21,784,973 triples. The reply's remark — "it splits base triples and drops the inverse handling" — does not account for it. Not examined. | App. C5, E14 |
| O24 | 29 | The validation part is 5,000 training triples picked at random, so almost all are mechanism edges (indications are about a quarter of a percent of the set). The stopper's score, and the epoch it picks, are about mechanism-edge prediction. | Script text |
| O25 | 30 | "loaded random seed 42 from checkpoint": a checkpoint with this model's name existed at 11:33, although neither pasted attempt had reached the training call before. A run not shown in the chat wrote it. No reply remarks on the line, and no paste shows whether the training that followed started at epoch 0. | App. C6 |
| O26 | 31 | The reply explains the `TypeError` by saying the resolver rejects the argument "because it's already the default". The message says the constructor has no such argument. | App. C6, E15 |
| O27 | 39 | That the checkpoint holds the best-epoch weights rests on the order of two log lines ("Re-loading weights from best epoch", then "Saved checkpoint after having finished epoch 90"). It was not tested — no validation score of the recovered model was computed — and the checkpoint has a second place for weights, `best_epoch_model_checkpoint`. | App. C8, C11 |
| O28 | 44 | The random model's folder holds one file written by `torch.save`, and later a meta file of another layout. It has no `results.json` and no `training_triples/`, which the status document's inventory lists for every split. | App. D1, D2 |
| O29 | 47 | The new meta field `stopped_epoch` is filled with the stopper's best epoch (60 for random), not the epoch at which training stopped (90). `final_loss` is the last epoch's loss while the saved weights are the best epoch's. | App. E22 |
| O30 | 51 | None of the statements on how PyKEEN handles Ctrl-C, checkpoints and resuming is tried in the chat. One consequence is not drawn: since a run resumes any checkpoint of the same name, a re-training on a box where `rotate_<split>.pt` still lies would continue from it. | App. E24 |
| O31 | 54–56 | Which json file would not open is never settled. | Turns 54–56 |
| O32 | 56, 64 | disease_cold and drug_cold were trained with a script that still had the turn-21 meta and print layout (`epochs`, no `stopped_epoch`). Their best epoch, stopping epoch and validation score are in no paste. | App. C13, C16 |
| O33 | 57 | "the status doc already carries the "smoke ≠ D3" caveat": the document of turn 15 does not mention smoke metrics. | Turn 15 text |
| O34 | 63 | D-D6 names whitelist membership as the way to find ceiling pairs. Turn 63 uses the per-drug table instead and cites "Per D-D6/D-D7". The same document's contract to D3 names `a5_circularity.json` for the strata; D3 takes them from the removed-edges file, and no script of this chat reads the A5 file. | App. E30; script text |
| O35 | 63 | Because the ceiling classes come first, Stratum A means graph-independent and reachable (and, in whitelist mode, also a candidate). Its size is not the number of graph-independent held-out pairs. | Script text |
| O36 | 65 | "the `drug_cold`/`disease_cold` smoke MRRs were measured on their validation carves during training": by the script they are the pipeline's final evaluation on the test triples, as turn 61 had said of disease_cold. The three smoke figures are therefore all test-set figures. | Script text; App. E29 |
| O37 | 65 | "clean run, best-epoch early-stopped" for disease_cold is not shown by anything. Random's "final loss" 0.0443 is the progress bar at epoch 89. | App. C9, C13 |
| O38 | 67 | "this same assert exists (correctly written) inside `d3_evaluate_kge.py`": the version of turn 63 has no assert on the relation; the rewritten one gets it. | Script text |
| O39 | 68 | The first node ids in this chat: a disease `EFO_0005531`, a drug `CHEMBL1004`. All 1,565 candidates are in the disease_cold model's vocabulary. | App. C18 |
| O40 | 74 | No run failed on a disease missing from the vocabulary, though D1 had left out 5 / 1 / 13 pairs for a missing end. | App. C21 |
| O41 | 75 | "The proof is in `drug_cold`: 16 drugs → 32 pairs, almost exactly 2×" is an argument from a ratio. The count of distinct drugs was first measured at turn 80. | App. E36, C22 |
| O42 | 75 | "217 graph-independent positives project to only ~4–6 scorable ones per split": 217 is A5's count over all evaluable positives before the collapse, not a per-split figure. | App. E36 |
| O43 | 79 | In `plus_true` mode a true drug that is neither a candidate nor in the model's vocabulary is given stratum A or B and no rank: a miss inside the scored strata. | Script text |
| O44 | 80 | Random has 39 graph-independent held-out pairs (O6) and 38 in Stratum A: one has an unreachable drug. The 21 other unreachable pairs of that split were graph indications. | §6.9 |
| O45 | 81 | "the mode flips MRR in opposite directions for A and B": no Stratum-B metric is in any paste. | App. C22 |
| O46 | 81–82 | The reply calls `plus_true` "(your metric of record)". It was the assistant's recommendation; the user's next message declines to choose. | App. E38 |
| O47 | 83 | The extension's D2 table labels the disease_cold and drug_cold smoke figures "(on 5k **val** carve)" and warns that the row is not comparable. That carries O36 into the status document, where it still stands. | §5.2 |
| O48 | 83 | Other points of the D2–D3 extension: the drug counts are written "20/23/16" here and "20/16/23" in the base document; D-D12 speaks of "the how-to's D-D2 intent"; D-D10 does not say which of the three models is the scoring tool; D3 is dated 2026-07-27 although it ran after two further trainings of 4.6 and 3.9 hours that began after 14:31 that day. | §5.2; App. C13, C16 |
| O49 | 85 | The mock ranker is called "deterministic". Its generator is seeded, but it shuffles a list made from a Python set of strings, whose order changes from one process to the next. Its results are repeatable only inside one process. | Script text |
| O50 | 85 | The reply says later rankers "append rows" to the per-query table. The code writes one file per ranker and mode and rewrites it at each run. Summary files are named with `kge_rotate`, the table with `kge`. | Script text |
| O51 | 85 | "non-adverse": extra known-true drugs in the filter can only move a target up. If the shared map had mattered, it would have flattered D3 on the later splits. | App. E40 |
| O52 | 86 | The harness copies the map per split and prints the same Stratum-A figures as D3 for disease_cold and drug_cold (random is the first split and unaffected). So at four decimals the shared map changed nothing in Stratum A — shown here, in the first period of the chat. | App. C22, C23 |
| O53 | 87 | "≈1/41 candidates ≈ 0.024 expected reciprocal rank" for a random ranker follows from nothing shown. Over about 1,566 candidates the expectation is near 0.005, in line with the mock's 0.0037. | App. E41 |
| O54 | 89 | "the four `d4_perquery` files": three existed (KGE in two modes, the mock in one). | App. C23, C24 |
| O55 | 91–95 | Until shown, the replies knew neither A5's negatives file nor the per-split negatives of the holdout, and took 1,425 for a how-to figure that might be stale. | App. E43–E45 |
| O56 | 97 | The holdout negatives are called "already collapse-remapped, split-scoped, and train/test-clean" on the strength of one table row. The check came at turn 134. | App. E46 |
| O57 | 99 | "Stratum C drugs aren't in vocab and can't be scored": D-D6 had described unreachable drugs as possibly "in-vocab yet unrankable". The script leaves them out by their class, whatever the vocabulary. | App. E47 |
| O58 | 100 | The positives scored (710, 756, 884) are the totals minus the unreachable pairs exactly. So no pair of Stratum A or B lacked a vocabulary entry: D1's 5 / 1 / 13 missing-entity pairs all lie among the 22 / 28 / 32 unreachable ones. This is the only support the chat holds for the "strict subset" of O14, and it is by count. | §6.9 |
| O59 | 101 | "Not one interval excludes 0.5": the reply's own list has random, A and B, at 0.437 [0.40, 0.48]; the paste has [0.3998, 0.475]. On that cell the KGE scores held-out positives below the failed pairs. The reply's test for it — "If a *tight* CI ever sat well below 0.5, that would signal a flipped sign" — is not applied. | App. C29, E48 |
| O60 | 101 | "Two of three sit *at or below* their prevalence baseline": one of the three Stratum-A AUPRC values does (0.094 against 0.106). | App. C29 |
| O61 | 101 | The gap between holdout totals and positives scored is put down to "D1's missing-entity counts". It is 22 / 28 / 32, the unreachable pairs. | App. C29 |
| O62 | 101 | The negatives were never compared with the graph's indication edges: a failed pair that is also a graph indication would have been trained on as a positive. The later check tests overlap with the split's held-out positives only. | Script text |
| O63 | 103 | The "mismatch" is not two numbers that disagree. The rows the user had pasted gave a count for the headline split only. | App. C28, E49 |
| O64 | 105 | The bootstrap generator is created anew with the same seed for every cell. The docstring pairs `kge_rotate grounded_agent`, the reply `grounded_agent kge_rotate`: the sign of the reported difference depends on the order typed. | Script text; App. E50 |
| O65 | 108 | The D7 table that went into the status document joins two runs: KGE rows from the second, the mock's random row and the random paired line from the first, whose input file no longer existed. | App. C30, C31 |
| O66 | 108 | Between two runs on unchanged KGE tables, four interval ends moved (random MRR [0.0049, 0.0639] to [0.005, 0.0632], and three others). The seed is fixed; the script de-duplicates and groups without keeping row order, so the same re-sample indices meet other rows. "so the intervals are reproducible" holds to about the third decimal. | App. C30, C31 |
| O67 | 109 | "Chance" in the paired test is one shuffle per split. The explanation of why two splits pass and one does not — what each split still shows the model — is offered, not tested. | App. E52 |
| O68 | 112–113 | One shuffle put the median rank at 655 and at 942 of 1,565: the spread of chance at n = 31 and 24 is of the size of the KGE's lead on disease_cold (610 against 655). "never enough to land in the top-10" stands beside 2 and 1 top-10 hits in the same output. Random's mock median, "~782 expected", is not a measurement. | App. C32, E54 |
| O69 | 115 | The reply says the record "says "directional but not statistically distinguishable from random" and notes the label is a script heuristic". The extension holds neither sentence, nor does the project document. | §5.2 |
| O70 | 115 | The extension states, two lines under its own table, "Every AUROC 95% CI includes 0.5", and repeats it in the changelog, a forward contract and C-D7 (O59). It says the Stratum-A AUPRC "sits **at or below**" baseline for three pairs of numbers of which one does (O60). It names a "large gap" to the mock on random, for which no mock median was measured. It dates D4, D5(b), D7 and D8 2026-07-27. | App. E55; §5.2 |
| O71 | 117 | The briefing asks "whether the current 217 graph-independent positives are enough or whether the holdout should be enlarged before C's final run". The Phase C chat was later given a document with such an item. This reply is the only place in this chat where the question is raised. | App. E56 |
| O72 | 117, 127 | At turn 117 the project's success criterion is "does the agent clear chance on disease_cold Stratum A". After the null, turn 127 calls "grounding buys *faithfulness*, not raw hit-rate" the "project's actual thesis". | App. E56, E60 |
| O73 | 119 | The adapter code names modules that are the reply's inventions (`phase_b.linker`, `phase_c.agent`). Its caution that the agent "must run on each split's own stripped graph" assumes one graph per split; Phase A built one filtered graph without any drug–disease edge. | App. E57 |
| O74 | 121 | The reply expects the per-query tables of the other rankers where D7 looks for them, and names two rankers; the table read at turn 125 has three. | App. E58, E59 |
| O75 | 124–125 | The re-run that "closed" ED9 ran the three splits in one process, as before. It repeats the conditions under which the shared map acts, so it could only return the old numbers. It shows that D3 is repeatable. What bears on ED9 is the harness run of turn 86 (O52). | App. C33 |
| O76 | 125 | The D7 table the reply reads has no counterpart in the transcript; the figures of §6.8 cannot be checked against a paste. | §12.2 |
| O77 | 127 | The same holds for the paired figures. Their wording ("SIGNIFICANT") is that of `d7_bootstrap_ci.py`. | App. E60 |
| O78 | 129 | Of six paired cells one is quoted with its numbers. "the agent is falling back on LLM priors" and "the stripped graph may hold no path to them" are guesses of a chat that never saw how the agent ranks. | App. E61 |
| O79 | 133 | The check script knows one expected count. It compares each split's negatives with that split's positives only, and with A5's table, not with A7's own record of the counts. | Script text |
| O80 | 134 | 1,763 is the number of distinct pairs of id values among the negative-class rows of A5's resolved table as the script reads it, pairs with a missing id included. The negatives' counts equal those D5(b) scored, so D5(b) dropped none. | App. C34, C29 |
| O81 | 135 | "all 883 negatives (319+208+323)": the sum is 850. That 2,212, 1,425 and 1,763 are "different filtering stages of the same underlying set" is asserted; the one-line reconciliation is proposed, not written. No status file follows: the closures of ED9 and ED10-cand were read in this chat and never entered into the document. | App. E64 |
| O82 | whole chat | What the chat never touches: Neo4j and the GDS plugin; `a8_decisions.json`; `known_indications_minus_holdout.csv`; the 13-row unscoreable-drugs file (named, not read); the count of undirected relation labels. The holdout bundle is read, never rebuilt. | — |

### 8.6 Errata and log numbering

Raised in this chat, with the numbers the status document keeps:

| kind | numbers | written at |
|---|---|---|
| Decisions | D-D1 to D-D7 · D-D8 to D-D15 · D-D16 to D-D23 | turns 15, 83, 115 |
| Errata | ED1 to ED5 · ED6 to ED8 · ED9 and ED10-cand | turns 15, 83, 115 |
| Failure log | D1-1, D1-2 · D2-1 to D2-4, D3-1 · D5-1, D4/D3-known | turns 15, 83, 115 |
| Call-outs | C-D1 to C-D3 · C-D4 to C-D6 · C-D7 to C-D9 | turns 15, 83, 115 |
| Checks named in the document | GD1-1 to GD1-4 | turn 15 |

This record adds F1–F10 (§8.1), O1–O82 (§8.5), C1–C9 for hand-offs (§7.3) and R1–R20 for
reconciliation (§12.3). D-D24 to D-D26 in the project document are not from this chat.
