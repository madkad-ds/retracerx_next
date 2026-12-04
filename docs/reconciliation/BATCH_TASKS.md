# The ten batch tasks

One batch is one fresh session. To run or re-run a batch, start a session with this text, filled
in from the batch's entry below:

> Repository: /Users/madkad/retracerx_next. Read `docs/reconciliation/BATCH_BRIEF.md` and
> `docs/reconciliation/CONVENTIONS.md` and follow them exactly. Finished rows to copy the style
> of: the first two lines of `docs/reconciliation/batches/B.jsonl`. Your records, the record
> files to read, the repository files and the points to check are: *(the entry)*. Write
> `docs/reconciliation/batches/<record>.jsonl`, run the checker, fix every problem, and end with
> the closing summary of the brief.

All record files are in `chat_docs/chat_docs/` and begin `RETRACERX_CHATDOC_`. "App. D only"
means: find the heading of Appendix D with grep and read that appendix, nothing else. Parts not
listed hold pasted chat text or terminal output and are searched with grep only. For Parquet
files a Python with `polars` is needed; the system Python has none (a scratch one was made with
`uv venv` and `uv pip install polars pyarrow`; make it again if it is gone).

Every batch also searches `docs/walkthrough/M12-register-and-extensions.md` and the
"Discrepancies and traps" section of the module for its step.

## 1. A0, A1, A1x

- Read: `A0_Environment_Setup(1)` (one file; author's observations in §8.4);
  `A1_Acquire_Pin_OKG_1_RECORD`, `_2_DECISIONS_RERUN`, `_3_EVIDENCE` (App. D only);
  `A1x_HowTo_Errata_Merge` (one file; observations in §8.4).
- Repository: `scripts/a1_*.py`, `scripts/okg_env.sh`, `scripts/neo4j_env.sh`,
  `requirements-data.lock`, `data/manifest/`, the Phase A status document, `README.md`.
- Check: `a1_pin_okg_2.py` and `a1_census_okg_2.py` against their unsuffixed twins (what differs,
  which one the records describe); whether the graph-database container set-up of A0 (image,
  memory settings, how started) is recorded anywhere; the how-to guides A1x edited are not in the
  repository.

## 2. A2

- Read: `A2_Canonicalize_1_RECORD` (§2 only), `_2_DELIVERABLES_DECISIONS` (§5 in full),
  `_3_PROBLEMS_RERUN` (§8, §9, §10, §12), `_4_EVIDENCE_FILES_COMMANDS` (App. D).
- Repository: `scripts/a2_*.py`, and four scripts this chat wrote under later steps' names:
  `a4_broad_join.py`, `a5_key_probe.py`, `a6_dis_headroom.py`, `a6_freeze_keys.py`;
  `data/manifest/`; the pinned Broad and repoDB files.
- Check: `a2_source_policy_2.py` against its twin; `a6_keys.json` holding 719 repoDB diseases
  found in the graph where later steps measure 717 (index thread T4).

## 3. A3, A4

- Read: `A3_Neo4j_Load_1_RECORD`, `_2_DECISIONS_RERUN(1)` (§8.5 lists stale text left in the
  deliverables), `_3_EVIDENCE` (App. D only); `A4_Broad_Universe_1_RECORD`, `_2_DECISIONS_RERUN`,
  `_3_EVIDENCE` (App. D only).
- Repository: `scripts/a3_*`, `scripts/neo4j_env.sh`, `scripts/a4_candidate_universe.py`,
  `scripts/a4_broad_join.py`, `data/manifest/`, `data/holdout/candidate_whitelist.csv`.
- Check: each stale passage of A3 §8.5 against the committed script; A4's statement that
  `broad_compounds.parquet` was missing on disk and was rebuilt. Step 5 of A3 belongs to batch 5.

## 4. A5, A6

- Read: `A5_repoDB_Gold_Set_1_RECORD`, `_2_DECISIONS_RERUN`, `_3_EVIDENCE` (App. D only);
  `A6_Crosswalks_Collapse_1_RECORD`, `_2_DECISIONS_PROBLEMS`, `_3_RERUN_GAPS`,
  `_4_EVIDENCE_DECISIONS_OUTPUT` (App. D only).
- Repository: `scripts/a5_*.py`, `scripts/a6_*.py`, `data/manifest/`, `data/holdout/` (the
  translation tables), the answer-list files.
- Check: the order in which the A6 scripts must run; 719 against 717; the figure 94.5% with 217
  independent positives, counted before the disease merge and before any split.

## 5. A7

- Read: `A7_Leakage_Holdout_1_RECORD`, `_2_DECISIONS_PROBLEMS`, `_3_RERUN_GAPS`,
  `_4_EVIDENCE_DECISIONS_OUTPUT` (App. D in full).
- Repository: `scripts/a7_leakage_holdout.py`, `a7_verify.py`, `a8_edgeless_check.py`,
  `check_holdout_negatives.py`, `a3_emit_csvs.py`, `a3_import.sh`, `a3_verify.py`;
  `data/holdout/`.
- Check: the random split depending on the row order of its input; constants typed in by hand;
  the known-treatments exclusion list built for one split only (record §8.5 #6); test-set sizes
  positives/negatives 732/319, 784/208, 916/323.

## 6. A8, A8x

- Read: `A8_KGE_Triples_1_RECORD`, `_2_DECISIONS_PROBLEMS`, `_3_RERUN_GAPS(1)`,
  `_4_EVIDENCE_DECISIONS_OUTPUT` (App. D); `A8x_Status_Extension_1_RECORD`,
  `_2_DECISIONS_RERUN(1)`.
- Repository: `scripts/a8_emit_kge.py`, `a8_reachability.py`, `a8_reachability_check.sh`,
  `a8_verify.py`, `check_a8_reachability.py`; `data/holdout/a8_*`, the two whitelist files; the
  Phase A status document.
- Check: the check in `a8_verify.py` that cannot fail; `a8_reachability_check.sh` never having
  run to the end; reachability computed with an add-on in a differently configured container;
  the status phrase "Stratum A (~217 graph-independent)" (index amendment AM4); 21,728,106
  training facts and 1,565 reachable drugs; what A8x says it appended against the document.

## 7. B (after the pilot rows R-B-01 to R-B-05)

- Read: `B_GraphRAG_Retrieval_1_RECORD` (§2, start of §5), `_2_DELIVERABLES`,
  `_3_RESULTS_DECISIONS` (§7.3 only), `_4_PROBLEMS_OPEN(1)`, `_5_RERUN_GAPS(1)` (§10, §12),
  `_9_EVIDENCE_COMMANDS` (App. D).
- Repository: `scripts/b0_env_phaseB.sh` and every `scripts/b*.py`;
  `docs/retrieval_contract_v1.md` and `.schema.json`; `data/retrieval/`;
  `requirements-phaseB.lock`; the Phase B status document.
- Check: the container re-created with the APOC add-on; the three-step search timing out; the
  schema cut out of the contract document by hand; record §8.5 point 32; figures 0.2308 / 0.2544
  / 0.1949, 560 over-connected nodes, 27 connection types.

## 8. C

- Read: `C_Grounded_Agent_1_RECORD` (§2, start of §5), `_2_DELIVERABLES`,
  `_3_RESULTS_DECISIONS` (§7.3 only), `_4_PROBLEMS`, `_5_OPEN_RERUN_GAPS` (§9, §10, §12),
  `_6_EVIDENCE_DECISIONS` (App. D).
- Repository: every `scripts/c*`, `scripts/serve_env.sh`, `scripts/dump_c5_evaluate_head.sh`,
  `scripts/d4_harness.py`; `requirements-phaseC.lock`, `requirements-serve.lock`; `artifacts/`;
  the Phase C status document.
- Check: whether the committed `c1_serve_vllm_fp16.sh` and `c1_reasoner.py` are the delivered or
  the hand-edited forms (the `--guided-decoding-backend` flag, `response_format` with a schema,
  `enable_thinking`, `REASONER_BACKEND`); the container image digest and the model revisions;
  the agent ordering drugs outside its top twenty alphabetically (status erratum E-C8);
  `paired_summary.csv` with no producing script; "all systems at chance"; 0.2316 / 0.2465 /
  0.2564.

## 9. D (after the pilot rows R-D-01 to R-D-05)

- Read: `D_Baseline_Evaluation_1_RECORD` (§2, start of §5), `_2_DELIVERABLES`,
  `_3_RESULTS_DECISIONS` (§7.3 only), `_4_PROBLEMS`, `_5_OPEN_RERUN_GAPS` (§9, §10, §12),
  `_6_EVIDENCE_DECISIONS` (App. D).
- Repository: every `scripts/d*.py`; `artifacts/kge_data/`, `artifacts/kge_rotate_*/`,
  `artifacts/d3_eval/`, `artifacts/d4_harness/`; the Phase D status document.
- Check: the training defaults against the stored models' settings; record §8.5 O29; "every
  confidence interval includes 0.5"; "adopted as the capability metric"; the random split's
  paired result existing only in a printout; 38 / 31 / 24 pairs.

## 10. E

- Read: `E_Deploy_Demo_Report_1_RECORD` (§2, start of §5), `_2_DELIVERABLES`,
  `_3_RESULTS_DECISIONS` (§7.3 only), `_4_PROBLEMS`, `_5_OPEN_RERUN_GAPS` (§9, §10, §12),
  `_6_EVIDENCE_DECISIONS` (App. D).
- Repository: every `scripts/e*`, `scripts/serve_env.sh`, `requirements-serve.lock`, `README.md`;
  the report through `git show cf4ef46:ReTraceRx_Report.md`.
- Check: what a person running `e1_up.sh` would meet (there is no Compose file in the
  repository); `e0_preflight.py` still requiring dashboard inputs; the report and README giving
  94.5%, about 217, about 49% and 70,380 meanings they do not have in the Phase A records;
  whether the `mode` setting reaches the search; whether a Phase E status document exists.
