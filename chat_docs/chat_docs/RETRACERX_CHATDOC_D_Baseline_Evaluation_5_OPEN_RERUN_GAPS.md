# ReTraceRx — Conversation record: Phase D (KGE baseline and evaluation) — Part 5 of 12: open items, re-run recipe, enhancement hooks, gaps and reconciliation

Continues Parts 1–4 (§0–§8). The rules this record follows, the evidence tags and the jargon are
set out at the top and in §0 of Part 1. In brief: **[V]** = visible in the chat transcript ·
**[I]** = the documenter's own inference or observation · **[U]** = not recoverable from the
transcript. *App.* references point into Parts 6–12.

This part is the chat as it stood. Information from later project documents appears only where it
is headed "later status", and in §12.3.

---

## 9. Open and deferred items at the end of the chat

Rows with an ED number or a contract come from the three status files (turns 15, 83, 115). The
other rows are items the chat raised and no status file lists, or the documenter's **[I]**.

| item | raised at | state at the end of the chat |
|---|---|---|
| The metric of record: `plus_true` or `whitelist` (D-D14, contract C4) | turns 75–83 | Open. The user: "I will decide and include the metric of record in the report later." The briefing of turn 117: "Keep the metric of record undecided (`plus_true` vs `whitelist`) until the agent numbers exist". |
| ED3 — an erratum against the "23/16/20" wording, to be filed with Phase A; a note there on the hyphenated KGE form of the relation (contract C3) | turn 15 | Open: "**ED3 is left OPEN on purpose.**" Not done in the chat. |
| ED9 — re-run D3 split by split | turns 85, 115 | D3 re-run at turn 124 with the three splits in one process; declared closed at turn 125 ("**ED9 is closed clean.**"). Written into no status file. What the re-run can show: §8.5 O75. |
| ED10-cand — provenance of the 319 and 323 negatives | turns 101–103, 115 | Check script written and run (turns 133–134); declared closed at turn 135: "For the status record: mark **ED10-cand RESOLVED** (was OPEN — deferred verify), citing this run". Written into no status file. |
| A line reconciling 2,212, 1,425 and 1,763 negatives | turn 135 | Proposed ("worth a one-line note in the record reconciling them"); not written. |
| The "significant" paired line on four pairs: "Log it explicitly as suppressed-by-n, not as a finding." | turn 127 | Not logged in this chat. |
| The status document after turn 115 | — | Not updated. Its last word on ED9 is "RESOLVED in harness; D3 re-run DEFERRED", on ED10-cand "OPEN — deferred verify". Nothing of turns 118–135 is in any status file. |
| A reproduction section for D2 to D8 | — | None of the three files has one **[I]**. §10.2 supplies the run order. |
| D5(d), blinded plausibility | turns 85, 115 | "D5(d) plausibility is deferred." (the user, turn 120). |
| D5(c), D6 and the agent's columns in D4, D7, D8 ("pending-B", "pending-B+C" in the extension of turn 115) | turns 85, 115 | Done outside this chat, by the user's word: "The above columns are done." (turn 120). Their output never reached this chat, apart from a D7 table and two paired outputs that the transcript does not hold. The chat's last line is an offer: "Paste D5(c)/D6 when you want that read." |
| Best epoch of disease_cold and drug_cold; the entity count of disease_cold | turn 83 | Open, non-blocking: "recoverable from `~/.data/pykeen/checkpoints/rotate_<split>.pt` if needed for the writeup". |
| A proximity-only KGE baseline, trained without indications | turn 15 | Listed as non-blocking; never built. |
| The drug_cold data set ("not built" in the first status file) | turn 15 | Built at turn 18, trained by turn 64. |
| Training on a smaller subgraph if the full graph is too heavy | turn 15 | Not needed: all three models trained on the full set. |
| Stratum-B metrics; Hits@1 and Hits@3 | turn 80 | In the JSON files on the box; never pasted, never discussed. |
| The leak check offered at turn 7 | turn 7 | Never run (§8.5 O5). |
| Two checkpoint settings (`checkpoint_frequency=5`, `checkpoint_on_failure=True`) | turn 51 | Suggested; not shown applied. |
| Checklists or decision stubs for Phases B and C in the status record | turn 117 | Offered; not taken up. |
| Is the holdout large enough: "worth deciding now whether the current 217 graph-independent positives are enough or whether the holdout should be enlarged before C's final run" | turn 117 | Raised in the briefing; not discussed again here. |
| D3 still shares one known-true map across the splits of a run | turn 85 | The harness was written with a copy; D3 itself was not changed (§8.1 F9) **[I]**. |
| The per-query table of a ranker is replaced by every harness run | turn 108 | Not noticed in the chat (§8.1 F10) **[I]**. |
| The random model's folder holds one file and a meta file of another layout; the two cold-split runs recorded neither best nor stopping epoch | turns 44, 56, 64 | As left (§8.5 O28, O29, O32) **[I]**. |
| Statements of the status files that the chat's own output does not bear out: the "strict subset" (O14), the label "val carve" on two smoke figures (O47), "Every AUROC 95% CI includes 0.5" (O59, O70), AUPRC "at or below" baseline (O60) | turns 15, 83, 115 | Stand in the files as written **[I]**. |
| Are any holdout negatives also graph indications | — | Never checked (§8.5 O62) **[I]**. |
| The mock ranker gives another order in every process | turn 85 | Not noticed in the chat (§8.5 O49) **[I]**. |

**Later status** (the project document `RETRACERX_PHASE_D_STATUS_COMPLETED.md` and the Phase C
conversation record; not from this chat): the project document has D5(c), D5(d) and D6 from the
Phase C chat's addendum and D-D22 as "**DONE** — computed in Phase C"; its header calls
`plus_true` Stratum A the capability metric for the agent comparison, the final metric of record
still to be confirmed. ED3, ED9 and ED10-cand read there as they did at turn 115, each with a note
added. Details in §12.3.

---

## 10. Re-run recipe — Phase D on a fresh machine

Commands are the chat's. Expected output is what the user's pastes showed. The recipe follows the
scripts as they ended, not the order of the chat. **No project document holds the run order after
D1** (§12.3 R3); this section is the only place where it is written down.

### 10.1 What must exist before Phase D

| item | from | note |
|---|---|---|
| The repo clone (`/home/ec2-user/retracerx` on the box), `.venv-data` with PyKEEN, torch, polars, numpy and scikit-learn, `scripts/okg_env.sh` | Phase A | The chat installs nothing. Versions by the status file: `pykeen==1.11.1`, `polars==1.42.1`, `torch==2.13.0`; no paste prints them. D5(b) imports `sklearn.metrics` **[I]**. |
| `data/kge_triples.tsv` — 21,728,106 rows, three columns, no header, no drug–disease relation | A8 | D1 stops if the indication relation is already in it. |
| `data/holdout/removed_edge_ids.csv` with `from`, `to`, `label`, `relation` | A7 | 57,601 rows of `DRG-DIS` / `INDICATION`. |
| `data/manifest/a6_disease_collapse.parquet` with `umls_cui`, `chosen_okg_dis_id` | A6 | Under `data/manifest/`, not `data/`. |
| `data/holdout/disease_xwalk.parquet` | A7 | Its id column is `okg_dis_id`. |
| `data/holdout/splits/<split>_holdout_positives.csv` and `…_holdout_negatives.csv` for `random`, `disease_cold`, `drug_cold` | A7 | Read, never rebuilt. 732 / 784 / 916 positives; 319 / 208 / 323 negatives. |
| `data/holdout/a8_reachability.json`, `a8_unreachable_drugs.parquet` (6,801 rows), `candidate_whitelist_reachable.csv` (1,565 rows) | A8 | — |
| `data/gold/repodb_resolved.parquet` | A5 | Only for the negatives check (step 11). |
| The ten scripts of §5.1 in `scripts/`, with the edits listed there | the repository | Whether the repository's copies hold the hand edits is not known from the chat (§10.6). |
| A GPU | — | The chat's: "NVIDIA L40S", 47,667,740,672 bytes. D1 and the checks need none. |
| For step 12 only: the per-query tables of the Phase B and Phase C rankers in `artifacts/d4_harness/` | Phases B, C | — |

No database is needed: this chat never touches Neo4j.

### 10.2 Steps

| # | step | command, as in the chat | expected |
|---|---|---|---|
| 1 | Session lines (from the first status file's §9) | `export PATH="$HOME/.local/bin:$PATH"` · `source .venv-data/bin/activate && source scripts/okg_env.sh` · `export PYTHONPATH="$PWD/scripts"` | — |
| 2 | A look at the A8 file (once) | `python scripts/check_a8_reachability.py` | Counts under `holdout_unreachable_by_split`: random 20, drug_cold 16, disease_cold 23 (App. C2). The script's own "expected" marks are wrong (§10.4). |
| 3 | D1 | `python scripts/d1_assemble_kge_data.py --splits random disease_cold drug_cold` | The lines of App. C4: relation `DRG-DIS__INDICATION`; 57,601 → 57,560; 22 ids rewritten; per split the figures of §6.1; `D1 complete. …` |
| 4 | D2 | `python scripts/d2_train_kge.py --splits random disease_cold --sanity --batch-size 8192 --epochs 300` — the chat's first command. After the failed save it ran `--splits disease_cold --batch-size 8192 --epochs 300`, and drug_cold in a tmux session with a command that was not pasted **[U]**. | Per split `[random] train_triples=21,784,973  entities=190,490  relations=102  inverse_triples=True  test_triples=727`; the sanity line `[random] sanity loss 0.124 -> 0.068  OK`; early stopping; `[split] saved -> artifacts/kge_rotate_<split> …` (App. C5–C9, C13, C16). Hours per split (§10.7). |
| 5 | Check of model, relation and candidates | `python scripts/d2_verify_ranking.py --split disease_cold` | 1,565 candidates ranked; `PLUMBING OK …` (App. C18). The rank it prints is unfiltered and means nothing. |
| 6 | D3, both modes | `python scripts/d3_evaluate_kge.py --splits random disease_cold drug_cold`; the same with `--candidate-mode whitelist` | The six lines of App. C22 (§6.3), each with `ok=True`. |
| 7 | D4 | `python scripts/d4_harness.py --ranker kge --splits random disease_cold drug_cold`; the same with `--candidate-mode whitelist`; `python scripts/d4_harness.py --ranker mock --splits random disease_cold drug_cold` | KGE lines equal to D3's (App. C23, C24). Mock MRR near 0.004, different in every run. **The chat ran the mock in two invocations and lost the first table (F10); one invocation with all splits avoids that [I].** |
| 8 | D5(b) | `python scripts/d5b_auroc_kge.py --splits random disease_cold drug_cold` | The six lines of App. C29 (§6.5). |
| 9 | D7 | `python scripts/d7_bootstrap_ci.py` | The Stratum-A cells of §6.6 and three paired lines, KGE minus mock (App. C30, C31). |
| 10 | D8 | `python scripts/d8_error_analysis.py` | The rows of §6.7 (App. C32). |
| 11 | Check of the negatives | `python scripts/check_holdout_negatives.py --splits random disease_cold drug_cold` | App. C34: all three splits pass; `RESULT: negatives are integrity-clean …` |
| 12 | After Phases B and C: the full table and the paired tests | `python scripts/d7_bootstrap_ci.py`; then with `--paired grounded_agent kge_rotate` and with `--paired grounded_agent ungrounded_llm` (turns 119–125) | Output not in the transcript **[U]**; the figures the replies read are in §6.8. |

The chat's own sequence, with its detours, is in §4. Step-by-step texts of the replies: App. E1
(D1), E10 (D2), E30 and E37 (D3), E40 (D4), E47 (D5(b)), E50 (D7), E53 (D8), E63 (the negatives
check).

### 10.3 Checkpoints at a glance

| after | figure to compare | value in the chat |
|---|---|---|
| step 3 | indication pairs; training triples per split (random / disease_cold / drug_cold) | 57,560; 21,784,973 / 21,779,959 / 21,780,173 |
| step 3 | test pairs kept / left out for a missing vocabulary entry | 727 / 5 · 783 / 1 · 903 / 13 |
| step 3 | A8 figure printed per split | 20 / 23 / 16 — never 0 |
| step 4 | nodes and relations of the training set | 190,490 and 102 (random); 190,486 and 102 (drug_cold) |
| step 4 | smoke MRR on the test triples | 0.067 / 0.028 / 0.030 |
| step 6 | Stratum A, `plus_true`: n, Hits@10, MRR | 38, 0.0526, 0.0282 · 31, 0.0, 0.0036 · 24, 0.0417, 0.0111 |
| step 6 | unreachable pairs and drugs; maximum recall | 22p/20d, 0.9699 · 28p/23d, 0.9643 · 32p/16d, 0.9651 |
| step 6 | Stratum A, `whitelist`: n; not a candidate | 6 / 4 / 4; 229 / 249 / 335 |
| step 7 | harness against D3 | equal in every printed digit |
| step 8 | AUROC, A and B · A only | 0.437, 0.4767, 0.5076 · 0.4465, 0.4435, 0.5396 |
| step 9 | paired difference, KGE minus mock | 0.0245 / 0.0003 / 0.0097 |
| step 10 | median rank of the true drug, KGE | 508 / 610 / 420 of 1,565 |
| step 11 | negatives; overlap with positives; ids changed by the collapse | 319 / 208 / 323; 0; 0 |

What a re-run can expect to match **[I]**: steps 2, 3 and 11 read frozen files and should match
exactly. Steps 6 and 7 gave the same figures twice on the same models (turns 80 and 124). The chat
never trained a model twice, so how closely a new training reproduces steps 4–10 is not known.
The intervals of step 9 moved in the third decimal between two runs on the same tables (§8.5 O66);
the mock ranker's figures change with every run (O49).

### 10.4 If a step stops — or does not stop

| symptom | cause | what the chat did |
|---|---|---|
| D1 prints an A8 figure of 0 | The count is read under a key the file does not have; the read falls back to a default without a word | Read `holdout_unreachable_by_split` (F2). |
| The check script marks counts "!= expected" | Its own table has random and disease_cold the wrong way round | Ignored; the file's values were taken (§8.2). |
| D1 or D3 cannot find the collapse table, or the column `okg_id` | The table is under `data/manifest/`; the crosswalk's column is `okg_dis_id` | Path changed by the user; column aliased (F1, F7). |
| D1 stops with "`DRG-DIS` was NOT fully removed; stop and re-check A7" | The indication relation is still in the triples file | Not met in the chat. |
| An assertion on the validation part fails at the start of D2 | A carve made with `split()` loses the inverse-triple flag | Carve by permutation and `clone_and_exchange_triples` (F3). |
| "TypeError: Evaluator.__init__() got an unexpected keyword argument" | `evaluator_kwargs=dict(automatic_memory_optimization=True)` | Line removed (F4). |
| Out-of-memory lines during an evaluation | The evaluator searches for a batch size that fits | Nothing: each evaluation completed (§8.4). |
| Training goes on after a new best score | The stopper waits for three evaluations without improvement | Nothing (turn 33). |
| "NameError: name 'out' is not defined" after training | The line defining `out` is missing from the script | Model recovered from the checkpoint with the heredoc of App. D1; line restored (F5). |
| "loaded random seed 42 from checkpoint" at the start of a training | A checkpoint `rotate_<split>.pt` of an earlier run lies in `~/.data/pykeen/checkpoints/` and is being resumed | Not remarked on in the chat (§8.5 O25). For a fresh training the old file has to go first **[I]** (O30). |
| "TypeError: argument of type 'method' is not iterable" in the verify script | `relations_to_ids` is a method | `relation_to_id` (F6). |
| D3 warns that the unreachable count differs from the A8 count | The first version compares pairs with drugs | The rewritten script counts distinct drugs (F8). |
| Stratum A has 6 / 4 / 4 pairs | `whitelist` mode, or the first version of D3 | `plus_true` is the default of the rewritten script (§8.2). |
| D7 or D8 has no mock row, or no paired line, for a split | The per-query table was replaced by a later harness run on other splits | Not noticed (F10). Run each ranker and mode once, with all splits **[I]**. |
| D5(b) stops for want of a negatives file | Only disease_cold has a fallback | Not met: the three split files exist. |
| The harness cannot import `d3_evaluate_kge` | `scripts/` is not on the Python path | Not met; the session lines set it **[I]**. |

### 10.5 Traps already handled — do not re-solve

- The relation string is derived from the triples file: hyphen for the KGE
  (`DRG-DIS__INDICATION`), underscore only in Neo4j. Later steps read it from `d1_meta.json`.
- The disease collapse is applied to the rebuilt indications before the split. The cold splits
  exclude every indication of a held-out drug or disease, not only the listed pairs.
- The A8 figures count **drugs**: random 20, drug_cold 16, disease_cold 23. In pairs they are
  22 / 32 / 28.
- Two populations cannot be ranked: pairs with an end missing from the vocabulary (5 / 1 / 13)
  and pairs whose drug is unreachable. By the counts the first lie inside the second (§8.5 O58).
- D2 and everything after it load the saved D1 sets; nothing is rebuilt.
- PyKEEN's own metrics are a smoke test. The stopper's score (0.198 for random) is measured on
  5,000 training triples and compares with nothing else.
- **Checkpoints** (turn 51; none of it tried in the chat, §8.5 O30): they lie outside the
  repository, in `~/.data/pykeen/checkpoints/`; a run with the same checkpoint name resumes by
  itself, so "resume" is the same command with the same options; to interrupt, "press `Ctrl-C`
  **once** and wait. PyKEEN traps the interrupt, writes a final checkpoint, and exits cleanly";
  "a *mid-run interrupted* checkpoint holds the latest epoch's weights, not necessarily the best".
  The recovery of the random model read the checkpoint's `model_state_dict` (App. D1).
- Two candidate modes, both kept; file names carry the mode; the two are never averaged.
  `whitelist` Stratum-A cells (4 to 6 pairs) are not reported as point estimates.
- The harness copies the known-true map per split; D3 does not (F9).
- AUPRC is read against prevalence only. The negatives are the holdout's own per-split files, not
  A5's 2,212.

### 10.6 Later-status notes and what could differ on a fresh machine

- **Edits made by hand on the box [I]**: the two changes to D1 at turn 8, and every change to
  `d2_train_kge.py` (turns 25–49). The copy that trained disease_cold and drug_cold still had the
  first print and meta layout (§8.5 O32). Whether the repository holds the scripts as delivered,
  as edited, or with the whole function of turn 47 is not known from the chat.
- **The random model**: in the chat its folder holds a model file written by hand and a meta file
  of another layout. A training that saves normally will write the usual folder, and its smoke
  figures will come from the pipeline, not from the one-off evaluation of App. D2.
- **Library behaviour**: F3 and F4 are properties of the PyKEEN version on the box; another
  version may behave otherwise.
- **The how-to** is an upload, not a project document. The chat departs from it in the places
  listed in §5.2.
- **Later status — the project documents today** (§12.3): the Phase D status document has the D1
  run order only, and still lists ED9 and ED10-cand as deferred. Phase B loads the three trained
  models as its scoring term. Phase C runs the harness through its own runner and leaves
  `d4_harness.py` unchanged; by the Phase C record its KGE cells equal this chat's to the digit.

### 10.7 Time and resources

- D1 runs on the CPU; its run time is not shown **[U]**.
- D2: the TransE sanity pass about 43 s per epoch. RotatE at batch size 8,192: 129 to 144 s per
  epoch and about 77 s per stopper evaluation. Random: 2 h 52 min to epoch 89. disease_cold:
  16,547.4 s (4 h 36 min). drug_cold: 234.5 min. Together about 11.4 hours **[I]**.
- The checkpoint of one split is 1,174,810,213 bytes, outside the repository.
- No run time is shown for D3, D4, D5(b), D7, D8 or the checks **[U]**.
- Dates: the pastes of turns 28–38 are of 27 July 2026. Nothing later carries a time; the chat
  was last updated on 2026-08-08.

---

## 11. Enhancement hooks

Ideas, limits and unanswered questions this chat leaves for a capability iteration. "(chat)" marks
ones the chat itself raised; the rest are the documenter's **[I]**.

| # | hook | why it matters |
|---|---|---|
| 1 | **Stop the training on indication triples.** The validation part is 5,000 triples drawn from all training triples, almost all of them mechanism edges. | The epoch that is kept is the best one for predicting mechanism edges; the baseline is judged on indications (§8.5 O24). |
| 2 | **Try more than one configuration.** One model type, one dimension, one learning rate, one negative per positive were trained; the script already takes `ComplEx` and `TransE`. | The "floor" every other system is compared with is a single untuned run. |
| 3 | **A proximity-only KGE**, trained without indications (chat; the how-to's D6). | The comparator that shares the agent's information; listed since turn 15, never built. |
| 4 | **A larger Stratum A** (chat, turn 117). | 38 / 31 / 24 pairs: one hit moves Hits@10 by three to four points, and no interval of the chat separates two systems. |
| 5 | **Candidate coverage.** 32 of 38, 27 of 31 and 20 of 24 Stratum-A drugs are not among the 1,565 candidates (chat). | In `whitelist` mode about a third of every holdout cannot be found by any system. |
| 6 | **Evidence from outside the graph** (chat): "That argues for retrieval/reasoning that brings in evidence *outside* the embedding's reach (literature, mechanism paths), not just a better scorer over the same graph neighborhood." | The chat's reading of misses that are deep, not near. |
| 7 | **A chance floor that is a distribution**: many seeded shuffles of a sorted list, or the expectation by formula. | Today "chance" is one shuffle per split that cannot be repeated; on disease_cold it differs from the KGE by less than two shuffles differ from each other (§8.5 O49, O53, O68). |
| 8 | **Per-query tables that keep what was run**: one file per split, or append; a fixed row order before re-sampling. | F10 lost a table; the intervals move between runs on the same data (O66). |
| 9 | **Settle ED9 by the test it names**: one D3 run per split, or give D3 the per-split copy and retire the question. | The re-run of turn 124 repeated the original conditions (O75). |
| 10 | **Check the negatives against the graph's indication edges**, and against the other splits' positives. | A failed pair that is also a graph indication was trained as a positive (O62). |
| 11 | **Why is AUROC below 0.5 on the random split?** The interval for A and B together lies under 0.5. | The KGE scores failed pairs above held-out true pairs there; the status text says the opposite (O59, O70). |
| 12 | **Record what was trained**: best and stopping epoch, validation score, library versions, the command, per split; a meta field that means what its name says. | Two of three trainings left none of this (O29, O32). |
| 13 | **A score for systems that only rank** (chat: rank-derived pseudo-scores, one convention for both). | D5(b) has a KGE column only. |
| 14 | **Retrieval instrumentation** (chat): "Emit, per query, whether the true drug was in the retrieved evidence set. If you don't capture it at retrieval time, you can't reconstruct it later." | It separates a retrieval miss from a ranking miss in D8. |
| 15 | **Bring the status document up to the chat's end**: the two closures, a run order for D2 to D8, the statements of O14, O47, O59 and O60, the missing row for `check_holdout_negatives.py`. | A reader of the document today finds two debts open that were paid, and no way to re-run six sub-stages. |
| 16 | **Decide the metric of record** (chat). | Deferred three times (turns 82, 83, 117). |
| 17 | **A gate script for D0 and D1.** | "D0 complete" and "GD1 4/4" rest on no script (O12, O13). |
| 18 | **One classification of held-out pairs for all phases.** | Phase B counts Stratum A differently (§12.3 R7). |

---

## 12. Gaps and reconciliation

### 12.1 Coverage ledger

| what | count | where in this record |
|---|---|---|
| Turns read | 136 of 136 (0–135) | §4, one row per exchange |
| User messages | 68 | §3.2 — instruction messages word for word; pastes in App. C; two are empty in the transcript, one is a repeat |
| Pasted outputs | 34 | App. C1–C34 |
| Prompt texts | none | The chat wrote none |
| Decision content | 3 entries: the passages of the three status files that the project's copy no longer holds | App. A1–A3 |
| One-off commands | 2 reproduced, the others listed by reply | App. D1–D3 |
| Scripts written | 10 (all ran on the box) | §5.1 — listed, not reprinted |
| Documents | 3 status files, mapped against the project's copy | §5.2 |
| Chat-only texts | 64 entries, covering every reply except those of turns 1, 45, 77 and 123 | App. E1–E64 |
| Replies not reproduced | Turn 1 (broken off), 45, 77 and 123 (one line each) | §4 |

### 12.2 Not recoverable from the transcript **[U]**

- The text of the uploaded how-to `ReTraceRx_PhaseD_Baseline_Evaluation_HowTo_v2`.
- The results of the assistant's own tool calls: the project searches (turns 1, 5), the five views
  of the Phase A status document (turn 15), the searches in the how-to, the syntax checks, the
  line counts of the two extension files.
- Whether D1 ever failed on the two paths before the user changed them (turn 8).
- The run that left a checkpoint before the second training attempt (turn 30), and whether the
  training that followed began at epoch 0.
- The first smoke metrics of the random model, lost with the failed save.
- For disease_cold and drug_cold: the training logs, the best and the stopping epoch, the
  validation score; the command that trained drug_cold; the node count of disease_cold.
- Stratum-B metrics, Hits@1 and Hits@3; the content of every JSON and CSV file the scripts wrote.
- The D7 table read at turn 125 and the two paired outputs read at turns 127 and 129; how the
  tables of the Phase B and Phase C rankers came to lie where D7 looks.
- Which json file would not open at turn 54.
- Run times of D1 and of everything after D2; every date after 27 July.
- Library versions: no paste prints one.
- Whether the repository's scripts hold the edits made by hand.
- When and by whom the three status files were merged.

### 12.3 Reconciliation against the project documents and the earlier records

Looked up on 2026-11-18 in the project as it stands. None of this is part of the chat.

| # | finding |
|---|---|
| R1 | **The project's Phase D status document is the chat's three files, merged, plus the Phase C addendum.** `RETRACERX_PHASE_D_STATUS_COMPLETED.md`, 592 lines, created 2026-08-05; in the chat the file was `RETRACERX_PHASE_D_STATUS.md` with two extension files. Of the base file's 218 non-blank lines, 196 stand there word for word; of the passages typed from the two extensions, 27 of 29 and 53 of 57. What the merge dropped or rewrote is reprinted in App. A1–A3: the three heads, the status rows with "pending-B", the definition-of-done table, D-D22 as first written, a paragraph on the out-of-memory lines and a sentence that no run of D4 to D8 crashed. Decisions D-D24 to D-D26, the blocks D5(c), D5(d) and D6 (lines 243–325) and one changelog row of 2026-08-05 came from the Phase C chat. Who merged, and when, is in neither chat. |
| R2 | **Nothing of turns 118–135 is in that document.** ED9 still reads "RESOLVED in harness; D3 re-run DEFERRED" and ED10-cand "OPEN — deferred verify", each followed by a note from the Phase C addendum ("Still OPEN. Unaffected by Phase C" for the second); both are still listed under deferred verification; the inventory has no row for `check_holdout_negatives.py`. The Phase C record found the same and asked where the two checks were run: **here**, at turns 124 and 134, after the document's upload of 2026-08-05 or without a new upload. The same two outputs were pasted into the Phase C chat (its turns 217 and 219). |
| R3 | **The document's reproduction section stops at D1**, with two splits. D2 to D8 have a run order only in §10.2 of this record. |
| R4 | **ED3 and the Phase A status document.** That document, which the chat read at turn 15, gives the figures by split and by unit: disease_cold 23 / 466, drug_cold 16 / 318, random 20 / 480 — drugs out of the distinct drugs of each split's positives. Its prose "23/16/20 holdout per split" follows the order of those rows. The reversed reading (random first) is the how-to's, by the chat's account. So the erratum that ED3 queues "against the Phase A record" has nothing to correct there; and that the figures count drugs, which this chat found at turn 75 through a failed checksum, was written there. In the project document ED3 is still open, with the note "*unchanged:* still OPEN, queued against the Phase A record; Phase C does not touch it." |
| R5 | **ED10-cand and the earlier records.** The Phase A status document lists all three splits with their negatives: 732 / 319, 916 / 323, 784 / 208. The A7 run printed 319 and 323 (A7 record, App. C2). "unconfirmed provenance" came from the user's paste of five table rows, which name the headline split only (§8.5 O63). What the check of turn 134 adds is not the counts but the keys, the collapse, the overlap with positives and the repoDB class. |
| R6 | **Two different thirteens.** The Phase A document's 13-row file of unscoreable drugs belongs to the headline holdout ("⊇ the 13 pre-flight edgeless floor" stands on the disease_cold row). D1's 13 pairs with a missing vocabulary entry are drug_cold's; disease_cold has one. The two fit together **[I]**: an edgeless drug of a disease_cold pair comes into the vocabulary through its other indications, which stay in training; a held-out drug of drug_cold loses all of them. No script of this chat reads the 13-row file. |
| R7 | **Stratum A in two cuts.** Phase B's own script counts 38 / 33 / 26 graph-independent positives (random / disease_cold / drug_cold); this chat's Stratum A is 38 / 31 / 24. D3 takes pairs with an unreachable drug out first (§5.1). Counting them back in gives, for disease_cold, 33: A7's 56,809 indications left after the headline holdout, against the 57,560 of D1, make 751 of the 784 positives graph indications, and D3 shows 725 in Stratum B, so 26 indications and 2 graph-independent pairs are among the 28 unreachable **[I]**. The earlier guess of 753 graph indications overlooked that step. On drug_cold the same would hold if 2 of the 32 unreachable pairs are graph-independent; D1's figures cannot show it. On random D1 gives 39 graph-independent pairs, one of them unreachable, against Phase B's 38: one pair apart, not resolved. The reachable counts (6 / 4 / 4 here, 5 / 4 / 4 in Phase B) differ on random by one as well. |
| R8 | **The 217.** It is A5's count over all evaluable positives, before the collapse and before any split. A split's holdout contains 39, 33 and, by Phase B, 26 such pairs **[I]**; D3 ranks 38 / 31 / 24 of them. |
| R9 | **The A8 verifier's third gate, and what D1 checks instead.** The A8 record found that the gate looks for relations beginning `DRG_DIS__`, while the file writes the label with a hyphen, so it could not fail. D1 has a check that can: it builds `DRG-DIS__INDICATION` from the file's own joiner and stops if that relation is already present. It passed in every run. It covers the indication relation only, not other drug–disease relations. The chat never reads `a8_decisions.json` and never counts undirected labels. Its training sets have 102 relations with inverses, 51 without: the 50 of the triples file and the indication **[I]** — the 50 that the Phase C record reports for the graph store. |
| R10 | **A8's figures are drugs** (D-D13, ED8): 20 / 23 / 16 drugs, 22 / 28 / 32 pairs. The listing of `a8_reachability.json` at turn 12 has the same eleven keys as the A8 record's. |
| R11 | **What this chat does not use**, against questions of the earlier records: no Neo4j, no GDS plugin, no container; the holdout is read, never rebuilt; `known_indications_minus_holdout.csv` appears nowhere; `a5_circularity.json` is named and not read (§8.5 O34). |
| R12 | **Which status text existed when Phase B read it.** The three files carry changelog dates of 2026-07-27 only, and the pastes of the first period are of 27 July. The base file has 276 lines. The words "pending-B" and "pending-B+C" are in the head and the status rows of the extension of turn 115 (App. A3). Which file or merge the Phase B chat read as lines 1–230 cannot be told from here. |
| R13 | **A wrong reference that is not this chat's.** The project document's D4 row cites "(harness byte-identical, D-D9/D-C9)". D-D9 was written at turn 83 and is the early-stopping decision; the paired test is D-D22 (turn 115). The slip came with the Phase C addendum. |
| R14 | **"Every AUROC 95% CI includes 0.5"** was first said at turn 101 and written into the status file at turn 115, under a table whose row for random, A and B, reads 0.437 with an interval of 0.3998 to 0.475 in the paste. The Phase C report repeats the sentence (Phase C record, R7). |
| R15 | **The mock ranker.** Phase C saw 0.0025 and 0.0046 on random where this chat saw 0.0037. The ranker seeds its generator with 0 and shuffles a list built from a set of strings, whose order differs between processes (§8.5 O49). |
| R16 | **The metric of record was never ratified in this chat** (D-D14; turns 82, 117). The project document's header line on it came later. |
| R17 | **The GPU.** The paste of turn 28 names an "NVIDIA L40S" with 47.7 GB. The "L4-class" card of the Phase C replies is not this machine's. |
| R18 | **The source of the question about the 217 positives** that reached the Phase C chat in an attached document: the briefing of turn 117 is the only place in this chat that asks it (§8.5 O71). The attachment itself is in neither transcript. |
| R19 | **Later use of this chat's outputs.** Phase B's ranking loads `trained_model.pkl` of each split, the D1 training set and `ind_relation` from `d1_meta.json`. Phase C's runner imports the harness; its per-query tables are replaced by each run in the same way as here (its F11). The KGE figures of the project document's D6 table are this chat's. |
| R20 | **A6's question of 21 codes and 22 alternate ids** meets D1's line "22 alternate disease ids will be rewritten" (§8.5 O7). The chat does not take it up. |

### 12.4 How this record was checked

- All 136 turns were read through the conversation tool, page by page, and noted on disk as they
  were read. User messages, pastes and the replies reproduced in Parts 8–12 were transcribed
  during that reading; markup escapes introduced by the tool were converted back. The
  documenter's own context was compressed during the work; the notes on disk carried it over.
- Parts 6–12 were assembled from those transcriptions by script and then read in full. Every text
  in double quotation marks in Parts 1–5 was checked by script against the transcriptions or the
  project documents. Tables, code fences and cross-references were checked by script.
- The first status file (turn 15) was transcribed in full and compared with the project's copy
  line by line. The two extension files were read side by side with it for the status rows, the
  decisions and the facts, and checked by typed passages for the rest.
- Re-computed: every figure of §6.9; the times of §10.7; the counts of R7 and R9.
- Looked up again in the transcript while writing: that `a5_circularity.json` appears only in the
  first status file and in one pasted table row.
- Not checked, because the documenter has no repository access: any script as it stands today;
  any file on the box. The how-to, the D7 table of turn 124 and the two empty messages could not
  be read. Script texts were read in the tool calls that wrote them; where the user edited a file
  on the box, the record says what the reply told them to change, not what the file then held.
