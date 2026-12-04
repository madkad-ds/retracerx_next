# ReTraceRx — Conversation record: Phase C (grounded agent and faithfulness) — Part 3 of 15: measured results, decisions

Continues Parts 1–2 (§0–§5). The rules this record follows, the evidence tags and the jargon are
set out at the top and in §0 of Part 1. In brief: **[V]** = visible in the chat transcript ·
**[I]** = the documenter's own inference or observation · **[U]** = not recoverable from the
transcript. *App.* references point into Parts 6–15.

---

## 6. Measured results

Everything here was measured on the box and pasted by the user; the pastes are in Appendix C
(Parts 7 and 8). **The chat holds two series of figures that must not be mixed** **[I]** (§8.5,
O70, O81): the *in-process series* (§6.2–§6.8, turns 28–94), with the model run through
`transformers` and xgrammar, on at most ten diseases; and the *vLLM series* (§6.11–§6.16, turns
164–200), with the model served by vLLM, thinking switched off — the series every reported figure
comes from. §6.1, §6.9 and §6.10 do not depend on the model.

### 6.1 C0 preflight (turn 14; App. C3) [V]

Repository root `/home/ec2-user/retracerx`. Eleven lines, all PASS; "HARD failures: 0   SOFT warnings: 0".

| check | printed |
|---|---|
| shared path identifier | `compute_path_id` gives `p_203232b477` for the toy two-triple path, "deterministic=True" |
| harness | `Ranker.rank(self, disease: 'str', universe: 'set[str]') -> 'list[str]'` — the harness exports a `Ranker` base with the Phase D signature |
| whitelist | 1565 rows; columns `okg_drug_id`, `name`, `inchi_key`, `is_approved`, `clinical_phase`, `pert_iname`, `map_via` |
| KGE assets | all three splits present, drug_cold included; `ind_relation='DRG-DIS__INDICATION'`, derived Neo4j type `DRG_DIS__INDICATION` |
| reasoner dependencies | transformers ok; guided backends present `['lmfe']`; CUDA True |
| Neo4j | `graph_variant='filtered'`, 50 relationship types |

The paste has no "C0 GATE: PASS" line, which the script prints last [U].

### 6.2 C1 smoke test of the reasoner (turns 28, 32; App. C8, C9) [V]

| turn | model line | weight tensors | completion | checks |
|---|---|---|---|---|
| 28 | "Qwen/Qwen3-8B (float16, device_map=auto)" — the wrong model | 399 | one entry: `CHEMBL_1431`, cited `["p_9f2a1b3c4d"]`, confidence 0.7, abstain false, `"abstain_reason": ""` | "[ok] all cited ids within retrieved enum"; "[ok] deterministic: identical output across two identical calls"; PASS |
| 32, run 1 | "Qwen/Qwen3.5-9B (float16, device_map=auto)" | 427, loaded in 01:55 | `CHEMBL_1431`, cited `["p_9f2a1b3c4d"]`, confidence 0.7, abstain false, abstain_reason null | both ok; PASS |
| 32, run 2 | the same | 427, loaded in 00:05 | the same completion, character for character | both ok; PASS |

Turn 20 had shown the model's size on first download: "Reconstruction complete … 19.3GB / 19.3GB". The line "The fast path is not available because one of the required library is not installed. Falling back to torch implementation." appears at every load from turn 20 on.

### 6.3 The agent's first runs on one disease (turns 40–56; App. C10, C12, C13) [V]

Disease `MONDO_0005148` (type 2 diabetes), split disease_cold, mode plus_true.

| turn | what ran | result |
|---|---|---|
| 40 | `c2_smoke_agent.py`, one prompt for 20 candidates, 2048 new tokens | `JSONDecodeError: Unterminated string starting at: line 113 column 64 (char 6102)`, "During task with name 'reason'" |
| 46 | 4096 new tokens | cut off "at char 6794" — known through turn 47 only [U] |
| 50 | top 10 candidates | "with K=10 it now stops at char 3413" — known through turn 51 only [U] |
| 52 | one candidate per call, 256 new tokens | cut off "at char 260 inside the **rationale**" — known through turn 53 only [U] |
| 54 | `c2_agent.py` after the rationale was removed | `n_reasoned` 10, `n_faithful` 10, `n_hallucinated_citations` 0, `n_pool` 20; five entries visible (confidence 0.6, 0.6, 0.85, 0.8, 0.6), each supported, two cited paths |
| 56 | `c2_smoke_agent.py` | "[ok] 10 reasoned drugs, all in the ranked pool of 20"; "verified citations=23  hallucinated(dropped)=0  faithful_drugs=10/10"; "C2 smoke: PASS (grounded ranking, faithful citations)" |

First line of every agent run: "KGE split=disease_cold: 190284 entities, relation=DRG-DIS__INDICATION" (printed by the Phase B tools).

### 6.4 Verifier self-test; the baseline on one disease (turn 62; App. C14) [V]

- `python scripts/c3_verify.py`, with the box's real `compute_path_id`: "real: ['p_5f4159d074'] hallucinated: ['p_deadbeef00']"; picks 1, faithful 1, real citations 1, hallucinated 1; pick-level hallucination 0.0, claim-level 0.5.
- `python scripts/c6_ungrounded.py --disease-id MONDO_0005148`: disease name "type 2 diabetes mellitus"; ten names proposed (Metformin, Pioglitazone, Saxagliptin, Empagliflozin, Dapagliflozin, Liraglutide, Semaglutide, Canagliflozin, Linagliptin, Sitagliptin); seven mapped — `CHEMBL1431` Metformin, `CHEMBL2107830` Empagliflozin, `CHEMBL429910` Dapagliflozin, `DRUGBANK:DB06655` Liraglutide, `CHEMBL2048484` Canagliflozin, `CHEMBL237500` Linagliptin, `CHEMBL1422` Sitagliptin. The same at turns 76 and 90 (App. C18).

### 6.5 Faithfulness, first evaluation — in-process series, 10 diseases, disease_cold (turns 64, 70; App. C15, C16) [V]

`python scripts/c3_faithfulness_eval.py --split disease_cold --n-diseases 10`. The ten diseases are the first ten of the split in sorted order.

| disease | grounded pick-level hallucination (faithful of 10) | names the baseline mapped (of 10) |
|---|---|---|
| DOID_10718 | 0.20 (8) | 6 |
| DOID_1947 | 0.60 (4) | 5 |
| EFO_0000209 | 0.10 (9) | 8 |
| EFO_0000384 | 0.00 (10) | 6 |
| EFO_0000398 | 0.20 (8) | 7 |
| EFO_0000621 | 0.50 (5) | 8 |
| EFO_0000649 | 0.30 (7) | 6 |
| EFO_0000650 | 0.60 (4) | 6 |
| EFO_0000676 | 0.00 (10) | 7 |
| EFO_0000699 | 0.30 (7) | 7 |

Headline: grounded mean 0.280, ungrounded 1.000, gap 0.720. No disease abstained. Totals **[I]**: 72 faithful of 100 picks; 66 mapped of 100 names. The second run (turn 70) gave every line again, unchanged.

### 6.6 Three systems — in-process series, the same 10 diseases (turn 74; App. C17) [V]

| system | mean pick-level hallucination | pool recall | hit@10 | median best rank |
|---|---|---|---|---|
| grounded | 0.28 | 0.0 | 0.0 | None |
| ungrounded_free | 1.0 | 0.7 | 0.7 | 1 |
| ungrounded_pool | 1.0 | 0.0 | 0.0 | None |

The free baseline finds a held-out true drug for seven diseases (DOID_10718, DOID_1947, EFO_0000384, EFO_0000398, EFO_0000621, EFO_0000649, EFO_0000676) and for none of the other three; the agent and the middle baseline for none of the ten. Matching here is on raw ids.

### 6.7 Forms of the drug node ids (turns 80–92; App. C19–C22) [V]

| check | result |
|---|---|
| node look-up of both forms (turn 80) | `'DRUGBANK_DB06655'` → None; `'DRUGBANK:DB06655'` → `DRUGBANK:DB06655` |
| holdout positives, disease_cold (turn 82) | "has colon-form drug ids: False"; sample `CHEMBL1082`, `CHEMBL575`, `CHEMBL770`, `CHEMBL1287853`, `CHEMBL998` |
| whitelist and holdout (turn 84) | "whitelist id forms: 28 colon of 1565"; "whitelist has inchi_key col: True"; "holdout non-CHEMBL ids: 0 of 784" |
| one whitelist row (turn 92) | "DRUGBANK:DB06655 -> YSDQQAXHVYUZIW-QCIJIYAXSA-N" |

### 6.8 Smoke runs on two splits; the pool is a fixed top 20 (turns 94–100; App. C23–C26) [V]

- **disease_cold, 10 diseases (turn 94):** every line as at turn 74 — grounded 0.28 / 0.0 / 0.0 / None; ungrounded_free 1.0 / 0.7 / 0.7 / 1; ungrounded_pool 1.0 / 0.0 / 0.0 / None. The InChIKey matching, if it was in the file, changed nothing.
- **random, 10 diseases (turn 94):** first line "KGE split=random: 190490 entities, relation=DRG-DIS__INDICATION". Diseases DOID_1947, DOID_7551, EFO_0000095, EFO_0000174, EFO_0000182, EFO_0000220, EFO_0000222, EFO_0000274, EFO_0000275, EFO_0000278; grounded rates 0.50, 0.90, 0.30, 0.10, 0.40, 0.20, 0.10, 0.20, 0.20, 0.90.

| system (random) | mean pick-level hallucination | pool recall | hit@10 | median best rank |
|---|---|---|---|---|
| grounded | 0.38 | 0.0 | 0.0 | None |
| ungrounded_free | 1.0 | 0.5 | 0.5 | 3 |
| ungrounded_pool | 1.0 | 0.0 | 0.0 | None |

- **One disease (turn 96):** EFO_0000095 on the random split — "true drugs: {'CHEMBL1873475'}"; "pool size: 20"; "true in pool (raw id): set()".
- **Pool sizes (turn 98):** 20 for EFO_0000095, EFO_0000182 and DOID_1947.
- **The Phase B tool (turn 100):** `(disease_id: 'str', k: 'int' = 20, split: 'str' = 'disease_cold') -> 'dict'` — a `k` with default 20, a `split`, no mode; results are memoised on (disease, k, split) and every call is logged.

### 6.9 The Phase D harness as the chat saw it (turns 108–115; App. C27) [V for the pasted loop; the rest is quoted by the replies from material not in the transcript]

- `evaluate(ranker, split, candidate_mode, ref)` returns `(summary, rec)` and writes no file itself.
- Rankers are built as `RANKERS[args.ranker](split, device)`; the registry already holds `grounded_agent` and `ungrounded_llm` as placeholders that raise `NotImplementedError`.
- Per disease the ranker is asked once: `order_cache[dis] = ranker.rank(dis, universe)`; then `ranked = [d for d in ordering if d in pool]`, with `pool = reachable | {true_drug}` for plus_true and `reachable` otherwise; `others = known[dis] - {true_drug}` are removed before the rank is taken. A true drug absent from the list has no rank.
- Per cell a JSON `d4_{ranker.name}_{split}_{candidate_mode}.json`; one line "[split] A n=… Hits@10=… MRR=…  B n=…  C=…p/…d (ok=…)  max_recall=…"; one per-query CSV `d4_perquery_{ranker}_{candidate_mode}.csv` across the splits of one invocation.

### 6.10 The harness with the mock ranker; the weights file; GPU memory (turns 116–132; App. C28–C31) [V]

| turn | command | line printed |
|---|---|---|
| 116 | `python scripts/d4_harness.py --ranker mock --splits random` | "[random] A n=38 Hits@10=0.0 MRR=0.0025  B n=672  C=22p/20d (ok=True)  max_recall=0.9699" |
| 122 | `python scripts/c5_run.py --ranker mock --splits random` | "[random] A n=38 Hits@10=0.0 MRR=0.0046  B n=672  C=22p/20d (ok=True)  max_recall=0.9699" |

- Default candidate mode: plus_true. 38 + 672 + 22 = 732, the positives of the random split **[I]**.
- `data/retrieval/b4_config.json` (turn 118): `W_KGE` 0.2, `W_SUP` 0.4, `W_SPEC` 0.4, `SUP_CAP` 5, `TIER2_PENALTY` 0.5, `TOP_K` 20, `TOP_M` 3, `DEFAULT_SPLIT` "disease_cold"; its `_comment`: "disease_cold weights: KGE demoted because Phase D D5(b) proved it is at chance on this split (AUROC 0.44, CI spans 0.5). Graph evidence (support + specificity) leads. Revisit per-split after B7 recall."
- `nvidia-smi` (turn 132): GPU 0, PID 13397, python, 18152MiB.
- The first harness cell with the agent (turn 122, in-process reasoner) printed its header and the two load lines and nothing more; it is never reported finished.

### 6.11 vLLM: bring-up and the first harness cell (turns 152–168; App. C32–C37) [V]

- **Image (turn 152):** `vllm/vllm-openai:latest`, "Digest: sha256:ffb2d59b1c059a5bd8d781320c9f5189de8293693b7d95da54befddaa54abf52".
- **First dated line of the chat (turn 158):** "WARNING 08-04 03:27:23 [argparse_utils.py:257]"; then "vllm: error: unrecognized arguments: --guided-decoding-backend xgrammar".
- **Start (turn 160):** "(APIServer pid=1) INFO:     Application startup complete."
- **Smoke test, first try (turn 164):** "[reasoner] vLLM healthy at http://localhost:8000/v1 (model=reasoner)", then a ValueError whose first characters are "Thinking Process:".
- **Call log (turn 168):** six lines. One at 2026-08-04 04:24:07 UTC with the thinking text; two smoke calls at 04:33:19 and 04:33:22 with the same JSON (cited `["p_9f2a1b3c4d"]`, confidence 0.7); three per-candidate decisions at 04:34:25 with confidences 0.65, 0.85, 0.65, all supported. (Times converted from the `ts` values **[I]**.)
- **First agent cell (turn 166):** `python scripts/c5_run.py --ranker grounded_agent --splits disease_cold --candidate-mode plus_true` → "[disease_cold] A n=31 Hits@10=0.0 MRR=0.0018  B n=725  C=28p/23d (ok=True)  max_recall=0.9643".
- **Its summary JSON, after a second run "for determinism" (turn 168):**

| population | n | MRR | Hits@1 | Hits@3 | Hits@10 |
|---|---|---|---|---|---|
| `stratum_A_independent` | 31 | 0.0018 | 0.0 | 0.0 | 0.0 |
| `stratum_B_circular` | 725 | 0.0127 | 0.0069 | 0.011 | 0.0138 |
| `reachable_scored_AB` | 756 | 0.0122 | 0.0066 | 0.0106 | 0.0132 |
| `full_with_ceiling_as_miss` | 784 | 0.0118 | 0.0064 | 0.0102 | 0.0128 |

  Ceiling: `C_unreachable_pairs` 28, `C_unreachable_drugs` 23, `C_not_candidate_pairs` 0, `a8_unreachable_drug_count` 23, `checksum_ok` true, `max_achievable_recall` 0.9643. `n_positives` 784. (31 + 725 = 756; 756 / 784 = 0.9643 **[I]**.)

### 6.12 Harness cells on the random split — vLLM series (turn 172; App. C38) [V]

| ranker | line printed |
|---|---|
| kge (`kge_rotate`) | "[random] A n=38 Hits@10=0.0526 MRR=0.0282  B n=672  C=22p/20d (ok=True)  max_recall=0.9699" |
| grounded_agent | "[random] A n=38 Hits@10=0.0263 MRR=0.0285  B n=672  C=22p/20d (ok=True)  max_recall=0.9699" |

### 6.13 Paired comparison, agent against KGE (turns 178, 180; App. C39, C40) [V]

Mode plus_true. Δ = agent − KGE, mean difference of reciprocal ranks, 95% bootstrap interval; Hits@k cells as both / agent only / KGE only / neither.

| split | stratum | pairs | agent MRR | KGE MRR | Δ [interval] | k=1 | k=3 | k=10 |
|---|---|---|---|---|---|---|---|---|
| disease_cold | all | 784 | 0.0118 | 0.0550 | −0.0432 [−0.0551, −0.0316] | 1 / 4 / 13 / 766, p 0.0490 | 1 / 7 / 36 / 740, p 0.0000 | 2 / 8 / 97 / 677, p 0.0000 |
| random | all | 732 | 0.0181 | 0.0878 | −0.0698 [−0.0865, −0.0535] | 2 / 6 / 30 / 694, p 0.0001 | 3 / 10 / 58 / 661, p 0.0000 | 7 / 10 / 122 / 593, p 0.0000 |
| disease_cold | A_independent | 31 | 0.0018 | 0.0036 | −0.0018 [−0.0048, +0.0005] | 0 / 0 / 0 / 31, p 1.0000 | 0 / 0 / 0 / 31 | 0 / 0 / 0 / 31 |
| random | A_independent | 38 | 0.0285 | 0.0282 | +0.0003 [−0.0293, +0.0360] | 0 / 1 / 0 / 37, p 1.0000 | 1 / 0 / 1 / 36, p 1.0000 | 1 / 0 / 1 / 36, p 1.0000 |

On disease_cold Stratum A the script's closing line is: "No discordant pairs at any k … enlarging the holdout will NOT create it; the ceiling is retrieval (3-hop is the lever), not sample size."

### 6.14 Smoke of the rewritten faithfulness evaluation; agent against graph-RAG (turn 186; App. C41) [V]

- `python scripts/c3_faithfulness_eval.py --split disease_cold --limit 8`: "[spotcheck] graph-integrity: 44 sampled path(s) verified in-graph (undirected) across 5 diseases"; 8 diseases, 0 abstained; grounded mean 0.1625, CI95 [0.0375, 0.3375]; ungrounded 1.0000 "(by construction)"; gap 0.8375; "unsupported(calibration)=13  citation_failure(verifier-catch)=0  of 80 picks (67 faithful)".
- Agent against graph-RAG, Stratum A, disease_cold: 31 pairs; MRR 0.0018 against 0.0019; Δ −0.0001 [−0.0002, +0.0000]; no hit by either at k = 1, 3, 10.

### 6.15 The full-holdout results — vLLM series (turn 192; App. C42) [V]

**Faithfulness** (`c3_faithfulness_eval.py`, version 3, mode plus_true):

| split | diseases | abstained | grounded mean pick-level hallucination | CI95 | gap | picks | faithful | unsupported | citation_failure | paths in the spot check |
|---|---|---|---|---|---|---|---|---|---|---|
| disease_cold | 134 | 3 | 0.2465 | [0.2062, 0.2887] | 0.7535 | 1290 | 976 | 314 | 0 | 44 |
| random | 295 | 17 | 0.2316 | [0.2041, 0.2598] | 0.7684 | 2733 | 2099 | 634 | 0 | 43 |
| drug_cold | 353 | 21 | 0.2564 | [0.2293, 0.2835] | 0.7436 | 3281 | 2438 | 843 | 0 | 47 |

The ungrounded mean is printed as 1.0000 "(by construction)" on each split. Totals **[I]**: 7,304 picks, 5,513 faithful, 1,791 unsupported; the means are per-disease means over the non-abstaining diseases.

**Paired summary** (Stratum A, plus_true; agent − baseline; the table written to `data/phaseC/paired/paired_summary.csv`):

| split | baseline | pairs | agent MRR | baseline MRR | Δ | interval | excludes 0 | discordant total |
|---|---|---|---|---|---|---|---|---|
| disease_cold | kge | 31 | 0.0018 | 0.0036 | −0.0018 | [−0.0048, +0.0005] | no | 0 |
| disease_cold | graph_rag | 31 | 0.0018 | 0.0019 | −0.0001 | [−0.0002, +0.0000] | no | 0 |
| disease_cold | ungrounded_llm | 31 | 0.0018 | 0.0020 | −0.0002 | [−0.0003, −0.0001] | yes | 0 |
| random | kge | 38 | 0.0285 | 0.0282 | +0.0003 | [−0.0287, +0.0354] | no | 3 |
| random | graph_rag | 38 | 0.0285 | 0.0110 | +0.0175 | [−0.0001, +0.0526] | no | 1 |
| random | ungrounded_llm | 38 | 0.0285 | 0.0287 | −0.0001 | [−0.0002, −0.0001] | yes | 0 |
| drug_cold | kge | 24 | 0.0051 | 0.0111 | −0.0060 | [−0.0184, +0.0039] | no | 1 |
| drug_cold | graph_rag | 24 | 0.0051 | 0.0052 | −0.0001 | [−0.0004, +0.0000] | no | 0 |
| drug_cold | ungrounded_llm | 24 | 0.0051 | 0.0082 | −0.0032 | [−0.0088, −0.0003] | yes | 1 |

Not pasted: the harness lines of the full matrix (per ranker and split), and anything in whitelist mode.

### 6.16 C8: abstention and calibration — vLLM series (turn 200; App. C43) [V]

| split | diseases | picks | abstain rate | causes | supported yet not faithful | AUROC confidence → faithful | mean confidence faithful / unfaithful |
|---|---|---|---|---|---|---|---|
| disease_cold | 134 | 1290 | 0.0224 | zero_candidate 3 | 0 | 0.9924 | 0.756 / 0.101 |
| random | 295 | 2733 | 0.0576 | zero_candidate 11, no_faithful_support 6 | 0 | 0.9879 | 0.733 / 0.119 |
| drug_cold | 353 | 3281 | 0.0595 | zero_candidate 13, no_faithful_support 8 | 0 | 0.99 | 0.737 / 0.116 |

`no_support` is 0.0 on every split; the ungrounded figures are printed as 0.0 (abstention) and 1.0 (pick hallucination).

Reliability bins, picks and share faithful:

| confidence | disease_cold | random | drug_cold |
|---|---|---|---|
| [0.0,0.2) | 254 · 0.0 | 493 · 0.0 | 655 · 0.0 |
| [0.2,0.4) | 16 · 0.125 | 21 · 0.095 | 37 · 0.054 |
| [0.4,0.6) | 164 · 0.713 | 416 · 0.712 | 478 · 0.684 |
| [0.6,0.8) | 322 · 1.0 | 809 · 1.0 | 934 · 1.0 |
| [0.8,1.0) | 535 · 1.0 | 995 · 1.0 | 1178 · 1.0 |

The re-aggregation of disease_cold from the dump prints the same figures as the live run.

### 6.17 Two Phase D errata reported closed (turns 217, 219; App. C44)

- **ED9 (turn 217)** — the user's report, no output shown **[U]**: "The D3 re-run matches the prior D3 numbers to the digit across all splits and both modes (A n=38/31/24, Hits@10 0.0526/0.0/0.0417, all ceilings and checksums identical)."
- **ED10-cand (turn 219)** — pasted check output **[V]**: "[provenance ref] repodb_resolved failed classes=['negative'] -> 1763 pairs";

| split | negatives | positives | ratio | nulls | disease ids rewritten | positive/negative overlap | negatives traced to a repoDB failed class |
|---|---|---|---|---|---|---|---|
| random | 319 | 732 | 2.29:1 | 0 | 0 | none | 319/319 |
| disease_cold | 208 "== frozen ✓" | 784 | 3.77:1 | 0 | 0 | none | 208/208 |
| drug_cold | 323 | 916 | 2.84:1 | 0 | 0 | none | 323/323 |

  "RESULT: negatives are integrity-clean (leakage/collapse/keying all pass)." The script and its command are not shown.

### 6.18 Cross-checks by the documenter **[I]**

| check | result |
|---|---|
| KGE through `c5_run.py` against the Phase D status document's table for the same cells | Equal to the digit: random A n=38, Hits@10 0.0526, MRR 0.0282; disease_cold MRR 0.0036; drug_cold MRR 0.0111; strata sizes, unreachable counts and maximum recall as in §6.10–§6.12. |
| The same eight diseases in both series (§6.5 against §6.14) | In-process 0.3125 (55 of 80 picks faithful); served 0.1625 (67 of 80). |
| Abstentions: the faithfulness run (§6.15) against C8 (§6.16) | 3 / 17 / 21 diseases in both. |
| Faithful picks: §6.15 against the bins of §6.16 | 976 / 2,099 / 2,438 against 975 / 2,101 / 2,440 once the doubly counted pick is removed — one or two decisions per split differ (§8.5, O104, O105). |
| Zero-candidate abstentions against Phase B's count of diseases with no candidate | 11 / 3 / 13 in both (random / disease_cold / drug_cold) (§8.5, O108). |
| Sums | 38 + 672 + 22 = 732; 31 + 725 + 28 = 784; 1,290 + 2,733 + 3,281 = 7,304; 976 + 2,099 + 2,438 = 5,513; 314 + 634 + 843 = 1,791; 0.0224 × 134 = 3; 0.0576 × 295 = 17; 0.0595 × 353 = 21. |
| The ten in-process rates of §6.5 | Mean 0.28; standard deviation 0.225; a 95% interval of about ±0.14 around the mean. |

---

## 7. Decisions

The Phase C status document numbers fourteen frozen decisions, D-C1 to D-C14. §7.1 gives the
decisions as the chat made them, in chat order, with that numbering in the first column where it
applies; "user" marks a decision the user made that the register does not carry under a number of
its own. §7.2 holds design choices that sit in the scripts or replies; §7.3 what the chat hands to
other steps.

### 7.1 Frozen decisions

| status-document id | turns | decision, who made it, what was set aside |
|---|---|---|
| D-C1 scope | 2–3 | Serving optimisation (vLLM) and quantisation = stretch S1; TxGemma property tool = stretch ablation; core reasoner = Qwen 3.5-9B through plain `transformers`, FP16, in the data environment. Decided by the USER at turn 2 against the turn-1 deliverable ("Let's stick to the core work for phase C and after completion of MVP look to add S1."). Alternative (built at turn 1, parked): AWQ INT4 model on a vLLM server + TxGemma pre-computation. |
| D-C1 model | 4–5 | Model = the chat ("instruct") release `Qwen/Qwen3.5-9B`, not `Qwen/Qwen3.5-9B-Base`, Ollama or ModelScope. Recommended by the assistant; reasons: the prompts are instruction-style; Base has no chat template; guided JSON "constrains shape but doesn't teach instruction‑following"; Ollama "bypasses the core design". The plan's "base + prompting first" is kept "as a fallback experiment". Adopted by the user (turn 14's log loads `Qwen/Qwen3.5-9B`). |
| user | 12–13 | Temporal holdout is ruled out ("temporal holdout is a no go, this was found in phase 1."); S3 reduces to the TxGemma-Chat reasoner ablation. Not in the status document's register. |
| D-C2 | 1 | The indication relation's spelling is derived per consumer: KGE hyphen form read from `d1_meta.json`, Neo4j form by `to_neo4j_type()`. In `c0_config.py` from its first version. |
| D-C14 seed | 1 | Greedy decoding and one seed, 20260727 ("project split seed, reused for reproducibility"). Turn 3: "Greedy transformers decoding is a STRONGER determinism guarantee than a batched server". |
| E-C3 | 26 | Guided-decoding library = xgrammar. Decided by the USER ("I'd rather do option B.") against the assistant's recommendation ("Recommendation: **use Option A now**", a shim that re-exposes the moved symbol for lm-format-enforcer). Other alternative: outlines. Implemented turn 27; first worked turn 28. |
| D-C3 | 35 | The faithfulness constraint is built into generation: the citation field of the guided JSON can only take path identifiers that were retrieved (from turn 51: only the paths of the drug in question). Alternative named in the status document, reject-and-regenerate: its function `self_correct` was written at turn 59 and is called by nothing. |
| D-C5 | 51 | Reasoning is per candidate: one small object per drug, not one array for the whole ranking. Decided by the assistant after three truncations ("Three truncations in a row on the same node is the signal to stop tuning the budget and change the design."). Reasons given: it "tightens each drug's citation enum to its OWN paths, and keeps one bad generation from losing the whole ranking". Alternatives tried and dropped: a larger token budget (turn 41); fewer candidates with bounded fields (turn 47). |
| D-C4 | 53 | No free-text field in any guided object: "**drop the rationale from the constrained decision object.**" The rationale is deferred to C7 ("the rationale is interpretability, which C7 generates only for its ~30–50 sampled explanations"). |
| D-C6 part | 59 | One verifier for both systems; a citation is real iff the path was retrieved and its identifier re-derives through the shared `compute_path_id`, imported from Phase B, never reimplemented. |
| D-C10 | 81–89 | Drug node ids come in two forms (CHEMBL ids; 28 of the 1,565 whitelist drugs with a colon-form DrugBank id). "treat the verbatim node id as the key and never normalize colons." Recovery is matched on InChIKey. Alternative proposed at turn 77 and dropped at turn 81: rewrite the colon as an underscore. |
| D-C8 | 102–103 | `plus_true` is the harness's construct: universe = the true drug plus the 1,565 whitelist drugs; the retriever's `k` does not bound it. Raised by the USER ("this was an intentional decision, check status document for B and D."). Consequence: `k` stays at its Phase B default 20; the `RETRIEVE_K` knob proposed at turn 101 is not built; the recovery column of the standalone evaluation is "a sanity signal, not a reported recovery metric." |
| D-C7 | 107 | A ranker orders the universe the harness hands it and never retrieves a universe of its own; full coverage by `sorted(universe − ranked)`; an abstention returns `[]`, which the harness scores as a miss (confirmed turn 109: "do not set `ABSTAIN_FULL_COVER=1`"). |
| D-C9 | 120–121 | The Phase D harness file is not edited. A runner, `c5_run.py`, replaces the two placeholder entries of the harness's registry at run time and calls the harness's own `main()`. Prompted by the USER's question (turn 120). Reason: "it's a **frozen Phase D artifact**, and making it `import` Phase C code … inverts the dependency direction (Phase C consumes Phase D, not the reverse)." Alternative dropped: the three-line edit of turn 115. |
| user → OB-C2 | 118 | Raising the retrieved pool for the capability run is deferred: "Log Raise the retrieved pool for the capability run as a point to circle back to post MVP, in the improvement iters". The MVP runs at 20. |
| user → OB-C8 | 142 | The holdout is not enlarged now: "in phase C I'd rather do a dry run for both reciprocal-rank delta and for hits@k delta for the 217 (minus unreachable) to gauge discordance, before carrying out the more expensive holdout enlargement." |
| user + assistant | 144–146 | The serving half of stretch S1 is pulled forward, before the evaluation fixes, for throughput: "Would a vLLM implementation before the fixes be more efficient?" — "Yes." |
| D-C1 backend | 147 | One interface, two backends (`transformers` in-process, `vllm` over HTTP); the served model is FP16, not AWQ: "so numbers stay consistent with your transformers runs (AWQ stays as the S1 benchmark)". "this is the S1 serving pull‑forward, not the S1 *deliverable*". |
| E-C5 | 161 | The vLLM image is to be pinned by digest: `vllm/vllm-openai@sha256:ffb2d59b1c059a5bd8d781320c9f5189de8293693b7d95da54befddaa54abf52`. An instruction; the edit of the serve script is not shown. |
| E-C5 | 165 | Structured output on vLLM through `response_format` of type `json_schema`, with the model's thinking switched off (`enable_thinking` False): "Worth a line in the Phase C env decisions". |
| D-C14 log | 147 | Every generation is logged to `logs/c_reasoner_calls.jsonl`. |
| D-C12 | 183–185 | A graph-RAG ranker — the retrieved pool in Phase B's order, no reasoner — is the fair within-pool baseline: "agent vs graph_rag share the exact same retrieved pool and tail behavior, so the delta is purely \"does LLM reasoning re‑order better than B4's score\"". |
| D-C11 | 185 | One rank-derived pseudo-score, 1/rank, for every non-KGE system where a score is needed. Defined; not used in the chat. |
| D-C6 third check | 184 | Decided by the USER: "1. sampled assertion, but sample often". Alternative offered at turn 183: a hard gate on every citation. Built as a seeded quarter of the retrieved paths of the first five diseases, checked at the start of every evaluation run. |
| D-C13 | 184 | Decided by the USER: "2. keep the grounded‑vs‑ungrounded hallucination gap over the full holdout instead of a sample". With it: no second evaluation path (recovery only from the harness); unfaithful picks split into `unsupported` and `citation_failure`. |
| OB-C8 | 180–181 | The holdout is not enlarged: on disease_cold Stratum A the paired dry run shows no discordant pair at any k — "This is the answer to your original question — **do not enlarge the holdout for disease_cold.**" |
| user → OB-C1 | 198 | C7 is deferred: "Made the decision to defer the domain expert blinded scoring to the next iteration.  Would make more sense to do this when the graphrag-agent is surfacing candidates better than chance." The scripts stay, unrun. |
| user | 209 | The deferral of the plausibility scoring will be stated in the report: "Yup, will be sure to state the deferral explicitly in the report." |
| user → Phase D record | 217 | "mark ED9 RESOLVED, no restatement of any D3/D4 number needed." |
| → Phase D record | 219–220 | ED10-cand RESOLVED — the assistant's reading of the check output the user pasted; new status line given at turn 220. |

How the fourteen register entries map onto the rows above: D-C1 — three rows (scope, model,
backend); D-C6 — two rows (the shared identifier function; the sampled graph check); D-C14 — two
rows (seed and greedy decoding; the call log); the others one row each. E-C3 and E-C5 are errata in
the status document whose content is a decision.

### 7.2 Design choices recorded in the scripts or the replies

- **Turn 3.** Guided-decoding library default = lm-format-enforcer ("has the most stable transformers logits-processor API"); alternatives named: outlines, xgrammar. Superseded at turn 27.
- **Turn 3.** One interface for the reasoner, `generate_json(prompt, schema)`, so that a served model can replace the in-process one later ("only the transport changes").
- **Turn 3.** No system message: each prompt is sent as a single user message through the model's chat template.
- **Turn 1.** Phase C scripts are delivered under `phaseC/scripts/` and import Phase B and D modules from `scripts/` through `PYTHONPATH`.
- **Turn 1 (README).** The harness interface is `rank(disease, universe)` (Phase D), not the how-to's `rank(self, disease_graph_id, split, mode)`: "reconcile the two in C5 — not now."
- **Turns 17, 22, 25.** When adding a package, hold torch with `--constraint <(uv pip freeze | grep -i '^torch==')`. The file form (`/tmp/torch.pin`) errored on the box and was withdrawn at turn 25.
- **Turn 35.** Agent as a fixed plan, not an open loop: "a fixed plan beats an open ReAct loop for a scored eval, plan step 8". Its stated job: "it CANNOT recover novel candidates absent from the 2-hop pool — that ceiling is structural. Its job is to *justify*, *re-order by faithful mechanistic support*, *demote unfaithful*, and *abstain* when nothing is supported."
- **Turn 35.** Tool output is deep-copied before use ("DEEP-COPIED; caches are read-only"). The embedding score is taken from the retrieved candidates; no live call of the scoring tool.
- **Turn 35.** An abstaining agent returns an empty ranking to the harness: "honest miss; abstention tracked separately (C8)".
- **Turns 47, 51, 53.** Reasoned candidates per disease: 10 (`REASON_TOP_K`, was 20); at most 3 citations per drug; 128 new tokens per call (2048 → 4096 → 256 → 128).
- **Turn 51.** Faithful drugs are ordered by the model's confidence, descending (version 1 kept the model's own order); ties keep the retrieval order.
- **Turn 51.** Abstention on the whole disease when no candidate is marked supported: "exactly the calibrated-abstention behavior C8 measures."
- **Turn 59.** Two rates: pick-level hallucination = share of picks without a verified path; claim-level = hallucinated citations over all citations.
- **Turn 59.** The ungrounded baseline names drugs freely and is mapped to the whitelist (exact, then fuzzy at 90); the evaluation takes the alphabetically first n diseases of the holdout ("deterministic").
- **Turns 66–68.** Two baselines for two claims: "KGE is the fair recovery baseline, ungrounded‑LLM is the fair faithfulness baseline." After the user's challenge ("this feels a bit like stacking the deck") the assistant offered, and the user asked for (turn 68), recovery figures for the graph-free baseline and a middle baseline that sees the retrieved drugs without their paths.
- **Turn 65.** The unfaithful picks should be split into declined support ("the C8 signal") and failed citations ("the C3 signal"). Done by hand at turn 73; built into the script at turn 185 (D-C13).
- **Turn 75.** The reading that shapes the rest of the phase: "**grounding buys faithfulness, not recovery; the recovery ceiling is retrieval, and 2‑hop retrieval is the bottleneck (Phase B OB‑1, the 3‑hop fix).**"
- **Turn 87.** The id question is "an **eval‑scoring correction**, scope = `c3_faithfulness_eval.recovery()` only, no retraining, no re‑run of Phase A/B/D artifacts required."
- **Turns 93–94.** Reported figures come from the full frozen holdout of each split, with bootstrap intervals; ten diseases are the development loop ("The reason you're sampling at all right now is **compute, not statistics**"). The user: "I will circle back to running scripts for the report metrics". Built at turn 185 (D-C13).
- **Turns 107 → 113 → 115.** How the rankers reach the harness, three stages: a Phase C driver with one ranker per (split, mode); then "register your two rankers in the harness's `RANKERS` dict and invoke its own `main()`"; then replace the harness's two placeholders by an import. A fourth stage follows at turn 121.
- **Turn 135.** From the cross-check against the synthesized document, seven changes: the standalone evaluation must stop being "a parallel eval path — the one clear invariant violation" (full frozen holdout, recovery from the harness only); a rank-derived pseudo-score, the same for every non-KGE system; a third verifier check against the graph, "enable or waive"; a graph-RAG ranker (Phase B order, no reasoner); a log of every generation; lead with disease_cold; check that metabolites and hormones are down-ranked.
- **Turn 141.** The paired statistic: per held-out pair the difference of reciprocal ranks (continuous), with a paired bootstrap; Hits@k pairing is binary and goes to a McNemar test.
- **Turn 147.** Batch concurrency 16; a failed request ends the batch (no retry).
- **Turn 169.** No strict mode on the server: "Determinism holds on vLLM. Byte‑identical rerun … No need for `STRICT`/`--enforce-eager`."
- **Turns 173–177.** All splits of a ranker go through the harness in one invocation; the paired script filters by split.
- **Turn 181.** Raising the retrieval `k`, pulled forward at turn 179, goes back to the post-MVP list: "The TOP_K=20 fix is no longer urgent for the disease_cold verdict."
- **Turns 189, 191.** Order of the report runs: recovery matrix, then faithfulness, then the paired comparisons, the determinism check last ("don't run Block 4 … before Block 3"); the paired figures go to a CSV by the second shell block ("Use **B** for the report table").
- **Turn 195.** The C7 protocol is fixed before anything is generated: a seeded sample of 10 diseases per stratum; the scored unit "is the systems' *top pick*, not the held‑out true drug."; explanations held to the single cited hop; a blind 1–5 score on mechanistic coherence by one rubric; labels sealed in a key file.
- **Turns 199, 201.** C8 reports three things — abstention with causes, picks supported yet unverifiable, confidence against faithfulness — and carries its own caveat in the output. Wording fixed at turn 201: "*the agent's confidence is well‑calibrated to its own support decision*, not to ground‑truth repurposing validity."

### 7.3 Hand-offs and contracts created for later steps

- **Turn 33 → C5.** "the first real decision is reconciling the agent's `rank()` with the harness signature your preflight printed".
- **Turn 35 → C5.** "**how `split`/`mode` reach it is a C5 decision** … Don't wire it into `evaluate()` yet."
- **Turn 99 → C5.** "confirm the agent ranks over the harness‑provided universe, not its own top‑20 retrieval, or plus_true capability will be capped the same way."
- **Turn 119 (→ OB-C3).** Per-split ranking weights, added by the assistant as a "Companion item": "`random` may warrant restoring KGE weight since it's not at chance there."
- **Turn 139.** Debts of other phases named as conditions: ED9 and ED10-cand (Phase D), OB-3 (Phase B: "Close it … *before* C leans on the retriever at full‑holdout scale").
- **Turn 208 (→ Phase D record).** The addendum proposes three decisions for the Phase D register — D-D24 (the hallucination metric), D-D25 (how the D6 matrix is built; graph-RAG as the fair baseline), D-D26 (the pseudo-score) — and replacement texts for existing lines, among them the metric of record: "`plus_true` Stratum-A adopted as the capability metric for the agent comparison (D6/paired)". The user's adoption of that sentence is not in the chat; turn 220 still lists "Metric‑of‑record ratification" as open.
- **Turn 220.** Left for Phase D at the end of the chat: D5(d) plausibility, deferred by choice; ED3; the stale definition-of-done table; ratification of the metric of record. Left for Phase C: the check of a zero-candidate disease (OB-C6).
