# ReTraceRx — Conversation record: Phase C (grounded agent and faithfulness) — Part 2 of 15: deliverables

Continues `RETRACERX_CHATDOC_C_Grounded_Agent_1_RECORD.md` (§0–§4). The rules this record
follows, the evidence tags and the jargon are set out at the top and in §0 of Part 1. In brief:
**[V]** = visible in the chat transcript · **[I]** = the documenter's own inference or observation ·
**[U]** = not recoverable from the transcript. *App.* references point into Parts 6–15.

This part holds §5, whose heading stands at the foot of Part 1.

---

### 5.1 Scripts and generated files

The scripts are **not reprinted** in this record; the repository is their source. All were written
in the assistant's sandbox, where the usual check was that they parse. Four pieces were also run
there, on invented data: the verifier against a stand-in hash (turn 59), the covering step of the
rankers (turn 107), the paired comparison on ten made-up rows (turns 171, 177) and the AUROC helper
(turn 199). The files were delivered under `phaseC/scripts/`; on the box they sit in the
repository's `scripts/` folder, and every command in the chat is `python scripts/<name>` (§8.5).

| file | role | written | changed at turns | ran on the box in its final form? |
|---|---|---|---|---|
| `c0_config.py` | Paths, splits, modes, model and decoding settings for all Phase C scripts. | 1 | 3 (rewritten), 27, 35, 41, 47, 51, 53, 147; by hand 5, 31 | Yes **[V]** — every run from turn 166 on imports it. |
| `c0_preflight.py` | The C0 gate: checks the inputs from Phases A, B and D. | 1 | 3 (rewritten) | Yes **[V]** (App. C3). |
| `c1_reasoner.py` | The reasoner: one interface, in-process or served. | 3 | 27, 35, 41, 147 (rewritten); by hand 19, 161, 165 | Yes **[V]**, in the form the user edited by hand (App. C36–C43). The delivered file lacks those edits. |
| `c1_smoke_reasoner.py` | Smoke test of guided JSON on a toy prompt. | 1 | 3 (rewritten) | Yes **[V]** (App. C9; on the served model reported at turn 166). |
| `c2_agent.py` | The agent: link, retrieve, reason per candidate, verify, assemble. | 35 | 41, 47, 51 (rewritten), 53, 59, 147 | Yes **[V]** (App. C36–C43). |
| `c2_smoke_agent.py` | Smoke test of the agent on type 2 diabetes. | 35 | — | Yes **[V]** (App. C13). |
| `c3_verify.py` | The verifier; scoring of a system's picks; a sampled graph check. | 59 | 185 | Yes **[V]** — self-test (App. C14) and, inside the evaluation, the graph check (App. C41, C42). |
| `c6_ungrounded.py` | The ungrounded baselines: names without a graph; ranking the pool without paths. | 59 | 69 | Yes **[V]** (App. C14, C18); the pool variant last ran at turn 94. |
| `c3_faithfulness_eval.py` | The faithfulness evaluation (the grounded-against-ungrounded gap). | 59 | 69 (rewritten), 185 (rewritten); by hand 73, 89 | Yes **[V]** (App. C41, C42). |
| `c5_rankers.py` | Rankers for the harness: agent, ungrounded, graph-RAG. | 107 | 115 (as chat text), 121 (as a file), 185 | Yes **[V]** (App. C36–C42). |
| `c5_run.py` | Runner: puts the rankers into the harness's registry and calls its `main()`. | 121 | 185 | Yes **[V]** (App. C30, C36, C38). |
| `c5_paired_delta.py` | Paired comparison of two rankers on the same held-out pairs. | 171 | 177 | Yes **[V]** (App. C39–C42). |
| `c8_calibration_eval.py` | Abstention, picks supported yet unverifiable, confidence against faithfulness. | 199 | — | Yes **[V]** (App. C43). |
| `c7_generate.py` | Builds the blinded plausibility worksheet. | 195 | — | **Never run.** |
| `c7_aggregate.py` | Unblinds and scores the worksheet. | 195 | — | **Never run.** |
| `c1_serve_vllm_fp16.sh` | Starts the vLLM container with the FP16 model. | 147 | by hand 160 | Yes **[V]**, in the hand-edited form (App. C34). |
| `c5_inspect_harness.py` | Prints the harness's call shapes. | 107 | removed 121 | Ran once; its output is the empty message of turn 108 **[U]**. |
| `c5_run_harness.py` | A first driver for the harness. | 107 | removed 121 | Never ran. |
| `dump_evaluate_head.sh` | Prints the head of the harness's `evaluate`. Chat text only. | 111 | — | Not shown **[U]**. |
| `docker-compose.phaseC.yml`, `vllm.env`, `c1_serve_reasoner.sh` | Serving of a quantised model (the turn-1 design). | 1 | moved to `stretch/S1_serving/` at 3 | Never run. |
| `c1_precompute_txgemma.py`, `c1_verify_txgemma.py` | The TxGemma property pre-computation and its gate. | 1 | moved to `stretch/property_tool/` at 3 | Never run. |

**History of each file** **[V]** (tool calls and replies). "By hand" marks a change the user typed
into the file on the box; the assistant's own copy did not receive it.

**`c0_config.py`**

| turn | what |
|---|---|
| 1 | v1. "single source of truth for Phase C paths, splits, modes, model handles, and the two derived-not-hardcoded facts that keep biting this project." Paths (contract, whitelist with `WHITELIST_REACHABLE_N = 1565`, canon nodes, per-split KGE model and `d1_meta.json`, Phase B/D scripts, logs, `data/phaseC/`); `SPLITS`, `REQUIRED_SPLITS` (random, disease_cold), `HEADLINE_SPLIT = "disease_cold"`, `MODES`; reasoner as a vLLM endpoint (base URL `http://localhost:8000/v1`, served name "reasoner", temperature 0.0, top_p 1.0, `REASONER_SEED = 20260727`, max model length 8192, guided backend "xgrammar"); model default "Qwen/Qwen3-8B-AWQ" with the comment "<-- CONFIRM / replace with the 9B AWQ id"; TxGemma constants; `read_kge_ind_relation(split)` (reads `ind_relation` from `d1_meta.json`), `to_neo4j_type()` (hyphen to underscore). |
| 3 | v2, rewritten whole. Reasoner block replaced: model default "Qwen/Qwen3-8B" ("<-- CONFIRM 9B id"), `REASONER_DTYPE` "float16", `REASONER_DEVICE_MAP` "auto", `REASONER_MAX_NEW_TOKENS` 512, `GUIDED_BACKEND` "lmfe". The vLLM constants are removed; the TxGemma constants move into a block marked stretch. Paths, splits, modes and the two derivation functions unchanged. |
| 5 | Hand edit by the user on the box: model default set to `Qwen/Qwen3.5-9B` (turn 30: "The placeholder default was replaced in the previous version of c0_config, post discussion of optimal repo."). |
| 27 | Guided default "lmfe" becomes "xgrammar". The file is delivered from the sandbox copy, whose model default is still the placeholder "Qwen/Qwen3-8B" — the wrong model then runs at turn 28. |
| 31 | The same one-line hand edit again, by the user, on the assistant's instruction. |
| 35 | Appended in the sandbox copy, after the file's `__main__` block: `REASON_TOP_K` 20 ("candidates the reasoner ranks"), `REASON_MAX_NEW_TOKENS` 2048, `LINK_ALT_MIN` 0.5 ("min score to accept a link alternative"). Model default in the delivered file: still the placeholder. |
| 41 | `REASON_MAX_NEW_TOKENS` 2048 → 4096; new `RATIONALE_MAX_LEN` 200. Model default: still the placeholder. |
| 47 | `REASON_TOP_K` 20 → 10 ("dense JSON: keep modest"); `RATIONALE_MAX_LEN` 200 → 160. Model default: still the placeholder. |
| 51 | Model default "Qwen/Qwen3-8B" → "Qwen/Qwen3.5-9B" (patch comment: "FIX the model default (finally, in the file — not the shell)"); `REASON_MAX_NEW_TOKENS` 4096 → 256. |
| 53 | `REASON_MAX_NEW_TOKENS` 256 → 128 ("per-candidate DECISION object (all bounded fields)"); comment on `RATIONALE_MAX_LEN`: "C7 rationale cap (rationale is NOT in the guided schema; xgrammar ignores maxLength)". Edited in the sandbox, not re-presented at this turn. |
| 147 | Appended: `REASONER_BACKEND` (default "transformers"; "vllm"), `REASONER_BASE_URL` (`http://localhost:8000/v1`), `REASONER_SERVED_NAME` "reasoner", `VLLM_API_KEY` (default "retracerx-local"), `REASONER_HTTP_TIMEOUT` 120, `REASONER_BATCH_CONCURRENCY` 16, `REASONER_CALL_LOG` = `logs/c_reasoner_calls.jsonl`. Last change of this file in the chat. |

**`c0_preflight.py`**

| turn | what |
|---|---|
| 1 | v1, "Phase C, stage C0 gate": reads only, writes `data/phaseC/c0_preflight.json`, exit 1 on a hard failure. Eight checks: contract v1.0 files and schema constant; `b5_serialize.compute_path_id` importable and repeatable on a toy path; four `b6_tools` functions callable; `d4_harness.evaluate` callable (soft: prints the `Ranker.rank` signature); whitelist has 1,565 rows; per split the KGE model, `d1_meta.json` and the indication relation (hard for random and disease_cold, soft for drug_cold); Neo4j variant "filtered" with 50 relationship types (soft); `logs/` and `data/phaseC/` writable. |
| 3 | v2, rewritten whole, "(CORE scope)": nine checks — a new soft check "core reasoner deps" (transformers importable, one guided-decoding library importable, CUDA available). JSON gains `"scope": "core"`. vLLM, AWQ and TxGemma "intentionally NOT preflight-checked in core." |
| 14 | Ran on the box: every line PASS, "HARD failures: 0   SOFT warnings: 0" (App. C3). Final form ran: yes (v2 is the last version). |

**`c1_reasoner.py`**

| turn | what |
|---|---|
| 3 | v1, new: class `Reasoner` loads tokenizer and model (`torch_dtype`, `device_map`), seeds, applies the chat template to the prompt as a single user message (no system message), `generate_json(prompt, json_schema)` with backends "lmfe" (lm-format-enforcer) and "outlines"; greedy (`do_sample=False`, `num_beams=1`); `get_reasoner()` singleton; a self-run in `__main__` (App. A2). |
| 19 | Hand edit by the user, on the assistant's instruction: `torch_dtype=torch_dtype` becomes `dtype=torch_dtype` in `Reasoner.__init__`. The edit exists only on the box. |
| 27 | xgrammar branch added in the sandbox copy: `_gen_xgrammar` (tokenizer information and grammar compiler built once; per call a compiled schema and a fresh logits processor, "STATEFUL … one fresh instance per generation, never reused"; greedy). The error text now lists 'xgrammar', 'lmfe', 'outlines'. The delivered file still has `torch_dtype=`. |
| 35 | `generate_json(prompt, json_schema, max_new_tokens=None)`: a per-call token budget, passed to all three backends ("raise it for multi-drug rankings so guided JSON isn't truncated mid-object"). |
| 41 | `json.loads` wrapped: on a decode error a ValueError "guided JSON truncated/invalid (…)" with advice and the first 200 characters. The delivered copy still has `torch_dtype=` (the deprecation warning is back in the paste of turn 44). |
| 147 | v2, rewritten whole, "Qwen 3.5-9B reasoner behind ONE interface, two backends". Interface: `generate_json(prompt, schema, max_new_tokens=None)`, `generate_text(prompt, max_new_tokens=128)` ("C7 rationales"), `generate_json_batch([(prompt, schema, mnt), ...])`. `TransformersReasoner` (as before, now with `dtype=`; batch = a sequential loop). `VLLMReasoner`: HTTP to `{base}/chat/completions`, waits for `/health`, body with temperature 0.0, top_p 1.0, the seed, `max_tokens`, `guided_json` and `guided_decoding_backend` (App. A10); batch through a thread pool of `REASONER_BATCH_CONCURRENCY`, order kept. `_log_call` appends one line per generation to the call log (time, backend, kind, prompt length, schema keys, token limit, output) and swallows any error ("logging must never break a run"). `get_reasoner()` picks by `REASONER_BACKEND`. |
| 161, 165 | Hand edits by the user in `VLLMReasoner.generate_json`: the key `guided_decoding_backend` removed; `guided_json` replaced by `"response_format": {"type": "json_schema", "json_schema": {"name": "decision", "schema": json_schema}}`; `"chat_template_kwargs": {"enable_thinking": False}` added. No tool call makes these edits: the file the assistant delivered keeps the old body, and it is never delivered again. |

**`c1_smoke_reasoner.py`**

| turn | what |
|---|---|
| 1 | v1: HTTP call to the vLLM server with `guided_json`; three checks (JSON parses; every cited id inside the allowed list; two identical calls give identical text, else a warning). Prompt and schema: App. A1. |
| 3 | v2, rewritten whole: in-process through `get_reasoner()`; same prompt, schema and checks. Final line "C1 core reasoner smoke test: PASS (guided decoding enforces the citation enum)." |
| 28, 32 | Ran: turn 28 on the wrong model (pass); turn 32 twice on `Qwen/Qwen3.5-9B` (pass, same output). Its in-process form is the last version of this file until the vLLM work. |
| 164, 166 | On vLLM: fails at turn 164 (prose instead of JSON); reported passing at turn 166. |

**`c2_agent.py`**

| turn | what |
|---|---|
| 35 | v1, "Phase C core agent (LangGraph)". Nodes link → retrieve → reason → verify → assemble. Link: a given graph id is used as is; else `b6_tools.link_entity`, taking the best alternative with score ≥ `LINK_ALT_MIN`, else abstain. Retrieve: `b6_tools.retrieve_candidates`, deep-copied; none → abstain "no 2-hop candidates retrieved (zero-candidate disease)". Reason: ONE prompt for the top `REASON_TOP_K` candidates (App. A3), one `generate_json` call. Verify: a cited path counts iff it was retrieved and `compute_path_id(p["triples"])` gives the cited id ("MINIMAL faithfulness check (C3 replaces with the full verifier)"). Assemble: faithful picks in model order, then unfaithful, then the rest of the pool in Phase B order. `run_agent(disease_graph_id, disease_text, split, mode)`. Class `GroundedAgentRanker` with `rank(disease, universe)`: abstention → `[]`. The Phase B scoring tool `score_pair` is not called: the candidates already carry `kge_score`. |
| 41 | Schema: `ranking` gets `maxItems` (the top K), `rationale` gets `maxLength`. |
| 47 | Schema: `cited_path_ids` gets `maxItems` 3. |
| 51 | v2, rewritten whole: per-candidate reasoning. `_build_candidate_prompt(disease_id, candidate)` (App. A4): one prompt per drug, fields `cited_path_ids` (at most 3, only this drug's path ids), `rationale`, `confidence`, `supported`. A candidate without paths gets no model call (supported false, confidence 0.0). No candidate supported → abstain "no candidate had faithful mechanistic support". `faithful = len(real) > 0 and supported`. Order: faithful by confidence, descending; then unfaithful; then the rest of the pool. Written twice in the turn (a create call, then a heredoc); the copies differ in three comment strings only. |
| 53 | The rationale is removed from the prompt and the schema (App. A5); required fields `cited_path_ids`, `confidence`, `supported`. Edited in the sandbox, not re-presented at this turn. |
| 54 | Ran on type 2 diabetes (App. C12). |
| 59 | `_verify_entry` is rebound to `c3_verify.verify_citations` when that module imports; the local function stays as a fallback. |
| 147 | The reason node collects one item per candidate and makes one `generate_json_batch` call. Last change of this file in the chat; prompt and schema unchanged since turn 53. |

**`c2_smoke_agent.py`**

| turn | what |
|---|---|
| 35 | v1: runs the agent on `MONDO_0005148` (type 2 diabetes), disease_cold, plus_true; passes on an abstention, or on a ranking after three checks (reasoned drugs inside the ranked pool; counts printed; pool covered). |
| 56 | Ran: "C2 smoke: PASS (grounded ranking, faithful citations)" (App. C13). Final form ran: yes — never edited. |
| 166 | On vLLM: reported passing (no output pasted). |

**`c3_verify.py`**

| turn | what |
|---|---|
| 59 | v1, "Phase C faithfulness verifier (the headline deliverable)": "ONE verifier, imported by BOTH the grounded agent (C2) and the ungrounded baseline (C6)". `verify_citations(cited_ids, retrieved_paths)` → (real, hallucinated): real iff the id is among the retrieved paths and `compute_path_id(p["triples"])` re-derives it. `FaithfulnessReport` with pick-level and claim-level hallucination; `score_system(picks, retrieved_paths)`; `self_correct(…)` (one repair round; prompt App. A7) and `edge_exists_undirected(session, head, tail, neo4j_type)` — neither called at this turn; a self-test in `__main__`. |
| 62 | Self-test ran on the box with the real shared hash (App. C14). |
| 185 | New `sampled_graph_assert(all_paths, sample_rate=0.25, seed=20260727)`: a seeded quarter of the given paths (at least one); every triple of each is looked up in Neo4j through `edge_exists_undirected`; raises on a missing edge; returns the number of paths checked; returns 0 with the word "skipped" if the Neo4j driver cannot be imported. Last change of this file. |

**`c6_ungrounded.py`**

| turn | what |
|---|---|
| 59 | v1, "the ungrounded-LLM baseline (plan step 9 / how-to C6)": the same reasoner with no graph; a guided list of drug NAMES (App. A6), mapped to the whitelist by exact name, then by fuzzy match (rapidfuzz `WRatio`, cutoff 90) over the columns `name` and `pert_iname`; `run_ungrounded(disease_graph_id, n=10)`; class `UngroundedRanker`. Every pick has an empty citation list. |
| 62 | Ran on type 2 diabetes: 10 names, 7 mapped (App. C14). Again at turns 76 and 90, same output. |
| 69 | `run_ungrounded` also returns `ranked_drug_ids`. New `run_ungrounded_pool(disease_graph_id, split="disease_cold", mode="plus_true", top_k=None)`, "FAIR MIDDLE BASELINE": the model is given the retrieved candidate drugs (name and id, no paths) and ranks them (App. A8); ids outside the pool are dropped, the unranked rest of the pool is appended ("keep pool coverage for recall parity"); every pick has an empty citation list. |

**`c3_faithfulness_eval.py`**

| turn | what |
|---|---|
| 59 | v1, "the C3 headline: grounded-vs-ungrounded hallucination gap": the alphabetically first n holdout diseases of a split (default 10); per disease the agent and the baseline; means over diseases; writes `data/phaseC/c3_faithfulness.json`. |
| 64 | v1 ran: 0.280 / 1.000 / gap 0.720 (App. C15). Ran again at turn 70 with the same figures (App. C16). |
| 69 | v2, rewritten whole, "faithfulness AND recovery across THREE systems": grounded, ungrounded_free (no graph), ungrounded_pool (retrieved drugs, no paths). `recovery(ranked_ids, true_drugs, ks=(1, 10))` gives pool recall, best rank, hit@1, hit@10 against the holdout's true drugs per disease. Summary per system; same output file name as v1. |
| 73 | Hand edit by the user: two keys in the per-disease `grounded` record, `n_unsupported` and `n_citation_failure`. Stored per disease only; not printed. |
| 74 | v2 ran: the three-system table (App. C17). |
| 89 | Hand edit by the user: `_drug_to_inchikey()`, `_I2K`, `_keys(ids)` and a `recovery(...)` that compares in InChIKey space (falls back to the raw id). |
| 185 | v3, rewritten whole, "FULL-HOLDOUT grounded-vs-ungrounded hallucination gap": "NOT a recovery eval and NOT a parallel holdout: recovery comes from the D4 harness per-query CSVs (D-D16)." All holdout diseases of the split; a graph spot check at the start (the first five diseases); per disease the agent (abstentions counted apart; `n_unsupported`, `n_citation_failure`) and the baseline; mean over the non-abstaining diseases with a bootstrap interval (10,000 resamples, seed 20260727); the ungrounded mean written as the literal 1.0; output `data/phaseC/c3_faithfulness_{split}_{mode}.json`; options `--split`, `--mode`, `--n-ungrounded`, `--limit`. Recovery, InChIKey matching, the middle baseline and `--n-diseases` are gone. Last version. |
| 186 | v3 ran with `--limit 8` (App. C41); on the full holdout of three splits at turn 192 (App. C42). |

**`c5_inspect_harness.py`**

| turn | what |
|---|---|
| 107 | v1, read-only: prints the signature and source head of `d4_harness.evaluate`, the `Ranker` class, every class with a `rank` method, and a list of three things to confirm. Ran once on the box; its output is the empty message of turn 108. Called "obviated" at turn 115; removed from the deliverables at turn 121. |

**`c5_run_harness.py`**

| turn | what |
|---|---|
| 107 | v1, a driver that built one ranker per (split, mode) and called `evaluate` itself, with a `--sanity` mode. Never ran: its assumed call shape was wrong (turn 109). Dropped at turn 113; removed at turn 121. |

**`c5_rankers.py`**

| turn | what |
|---|---|
| 107 | v1, "the two new pluggable rankers for the D4 harness (KGE + mock already exist)". `_cover(order, universe)`: the ranker's order restricted to the universe, then `sorted(universe − ranked)` ("never raw set iteration — Python randomizes str hashing across processes"). `GroundedAgentRanker` (name "grounded_agent"; constructor `(split, mode)`; one agent run cached per (disease, split); abstention → `[]`, or full cover if `ABSTAIN_FULL_COVER=1`); `UngroundedLLMRanker` (name "ungrounded_llm"); `UngroundedPoolRanker`. |
| 115 | v2, given as chat text (a whole file in a code block, no tool call): constructors `(split, device=None)` as the harness calls them; no mode, no `ABSTAIN_FULL_COVER`, no pool ranker. |
| 121 | v2 written as a file (the chat text of turn 115 with a fuller docstring): `GroundedAgentRanker(split, device=None)`, `UngroundedLLMRanker(split, device=None, n=10)`, `_cover` unchanged, caches per (disease, split) and per disease. |
| 185 | New class `GraphRAGRanker` (name "graph_rag"): the Phase B order from `b4_rank.rank_candidates(disease, split=…)`, no reasoner, then `_cover` — "B4-only baseline: retrieved pool in B4 composite-score order, NO reasoner." New function `pseudo_scores(ranked_ids)` giving 1/(i+1) per drug, "the SINGLE convention for AUROC/D5b on ALL non-KGE systems"; nothing in the chat calls it. Last change of this file. |

**`c5_run.py`**

| turn | what |
|---|---|
| 121 | v1: `import d4_harness as H`; `H.RANKERS["grounded_agent"] = GroundedAgentRanker`; `H.RANKERS["ungrounded_llm"] = UngroundedLLMRanker`; `H.main()`. Same command line as the harness. "Leaves d4_harness.py untouched (Phase C consumes Phase D, not the reverse)." |
| 122 | Ran: mock on the random split (App. C30); the first agent cell (disease_cold, plus_true) started and is never reported finished or stopped. |
| 166 | First completed agent cell (disease_cold, plus_true), on vLLM (App. C36); a second run gave the same summary (turn 168). |
| 172 | Ran KGE and the agent on the random split (App. C38); later with several splits per invocation. |
| 185 | Also registers `H.RANKERS["graph_rag"] = GraphRAGRanker`. Last change of this file. |
| 192 | The full matrix of turn 189 (four rankers, three splits, both modes) was run; its harness lines are not pasted. |

**`c5_paired_delta.py`**

| turn | what |
|---|---|
| 171 | v1, "paired significance between two rankers on the SAME held-out pairs": two per-query CSVs joined on (split, candidate_mode, disease, drug), a stratum filter (default `A_independent`); mean difference of reciprocal ranks (0 where there is no rank) with a paired bootstrap interval (10,000 resamples, seed 20260727); per k (default 1, 3, 10) the 2×2 counts and an exact McNemar p-value; a closing hint in fixed text. Prints only. |
| 177 | `--split` option: `load(path, stratum, split=None)` filters on the `split` column; the header prints the split or ALL. |
| 178 | Ran: agent against KGE over all strata (App. C39); on Stratum A at turn 180 (App. C40); agent against graph-RAG at turn 186 (App. C41); all nine comparisons at turn 192. |

**The paired summary file**

| turn | what |
|---|---|
| 191 | The second block of turn 191 (App. E95) runs the nine comparisons and scrapes their printed lines with sed and awk into `data/phaseC/paired/paired_summary.csv`, header `split,baseline,n_pairs,agent_mrr,base_mrr,mrr_delta,ci_lo,ci_hi,ci_excludes_0,discordant_total`. Ran at turn 192 ("wrote data/phaseC/paired/paired_summary.csv"). A `--json` flag for the script was offered and not built. |

**`c8_calibration_eval.py`**

| turn | what |
|---|---|
| 199 | v1, "abstention / calibration (the reframed contribution)": a full pass of the agent over a split's holdout; one record per pick (disease, drug, confidence, supported, faithful, citation counts) in `data/phaseC/c8/c8_perpick_<split>.jsonl`, one per disease in `c8_perdisease_<split>.json`; the report `c8_calibration_<split>.json` with abstention rates and causes (`zero_candidate`, `no_faithful_support`, `link_fail`, `other`, read from the wording of the agent's reason), picks that are supported yet not faithful, the AUROC of confidence against faithful, mean confidences, five reliability bins; the ungrounded figures written as the constants 0.0 and 1.0; `--limit`, `--reaggregate`. The `auroc` helper was tested in the sandbox with stand-in modules. |
| 200 | Ran on the full holdout of three splits and once with `--reaggregate` (App. C43). Final form ran: yes. |

**`c7_generate.py`**

| turn | what |
|---|---|
| 195 | v1, "build the BLINDED plausibility worksheet (D5d)": per split, a seeded sample of diseases with a Stratum-A pair and of diseases with Stratum-B pairs only (10 each by default); for each, the agent's first faithful pick and the baseline's first mapped pick; one free-text explanation per pick through `generate_text` (80 tokens; prompts App. A11); items shuffled; `data/phaseC/c7/c7_worksheet.csv` (blank score column) and a sealed key `c7_key.json`. Never run. |

**`c7_aggregate.py`**

| turn | what |
|---|---|
| 195 | v1, "unblind + score the plausibility worksheet (D5d)": joins the scored worksheet with the key; means per system and stratum with bootstrap intervals; paired difference by disease; `data/phaseC/c7/c7_plausibility.json`. Never run. |

**`c1_serve_vllm_fp16.sh`**

| turn | what |
|---|---|
| 147 | New, delivered under `stretch/S1_serving/`: `docker run -d --rm --name retracerx-vllm` with one GPU, port 8000, the Hugging Face cache mounted; image `vllm/vllm-openai:latest` unless `VLLM_IMAGE` is set; `--dtype float16`, `--max-model-len 8192`, `--gpu-memory-utilization 0.90`, `--guided-decoding-backend`, `--seed 20260727`, `--enable-prefix-caching`, `--enforce-eager` when `STRICT=1`. |
| 160 | Hand edit by the user: the flag `--guided-decoding-backend` removed ("Changed the argument in the bash script."). Advised and not shown done: remove `--rm` (turn 153); default the image to the digest (turn 161). On the box the script sits in `scripts/`. |

**`dump_evaluate_head.sh`**

| turn | what |
|---|---|
| 111 | Chat text only: writes `phaseC/evaluate_head.txt` (first 45 lines of `evaluate` and the heads of loader-like functions) and previews it. Whether it ran is not shown; the user pasted the driver loop instead (turn 112). |

**`d4_harness.py` — a Phase D script**

| turn | what |
|---|---|
| 115 | A three-line edit proposed for the user: replace the harness's two placeholder rankers by imports from `c5_rankers`. Withdrawn at turn 121 in favour of an external runner. |
| 116 | The user had made the three-line edit of turn 115 before the mock run of turn 116 ("your harness edit is clean", turn 117). Whether it was taken out again after turn 121 is not shown. |

**`docker-compose.phaseC.yml`**

| turn | what |
|---|---|
| 1 | Written under `phaseC/docker/`: service `vllm` (image `vllm/vllm-openai:latest` unless `VLLM_IMAGE` is set, AWQ flags, `--guided-decoding-backend`, seed 20260727, health check) and, under profile "full", a `neo4j` service. Warns not to start a second Neo4j on the same data folder. |
| 3 | Moved unchanged to `phaseC/stretch/S1_serving/`. Never run in the chat. |

**`vllm.env`**

| turn | what |
|---|---|
| 1 | Template of environment values for the vLLM container (token placeholder, API key `retracerx-local`, model, served name, image). Moved to `stretch/S1_serving/` at turn 3. Never used in the chat. |

**`c1_serve_reasoner.sh`**

| turn | what |
|---|---|
| 1 | `docker run` of vLLM with the AWQ model ("served quantized (AWQ ~4-bit, ~6 GB) so it fits the ~24 GB GPU with KV-cache headroom"). Moved to `stretch/S1_serving/` at turn 3. Never run in the chat. |

**`c1_precompute_txgemma.py`**

| turn | what |
|---|---|
| 1 | Offline annotation of the 1,565 whitelist drugs with RDKit descriptors and TxGemma toxicity tasks into `data/phaseC/txgemma_props.parquet`. Moved to `stretch/property_tool/` at turn 3. Never run. |

**`c1_verify_txgemma.py`**

| turn | what |
|---|---|
| 1 | Gate on that parquet (1,565 rows, unique key, columns). Moved to `stretch/property_tool/` at turn 3. Never run. |

**Generated files the chat names** **[V]**:

| path | written by | note |
|---|---|---|
| `data/phaseC/c0_preflight.json` | `c0_preflight.py` | Gate results. |
| `data/phaseC/c3_faithfulness.json` | `c3_faithfulness_eval.py`, versions 1 and 2 | One name for every split: each run replaced the last (§8.5). |
| `data/phaseC/c3_faithfulness_<split>_plus_true.json` | version 3 | The reported faithfulness figures. |
| `logs/c_reasoner_calls.jsonl` | `c1_reasoner.py` from turn 147 | One line per generation (App. C37). |
| `artifacts/d4_harness/d4_<name>_<split>_<mode>.json` | the harness, through `c5_run.py` | One summary per cell; for KGE the name is `kge_rotate`. |
| `artifacts/d4_harness/d4_perquery_<ranker>_<mode>.csv` | the harness | Columns `ranker, split, candidate_mode, disease, drug, stratum, rank`; holds the splits of the last invocation only. |
| `data/phaseC/paired/paired_summary.csv` (and, optionally, one text file per comparison) | the shell block of turn 191 | Not written by a script. |
| `data/phaseC/c8/c8_perpick_<split>.jsonl`, `c8_perdisease_<split>.json`, `c8_calibration_<split>.json` | `c8_calibration_eval.py` | — |
| `data/phaseC/c7/c7_worksheet.csv`, `c7_key.json`, `c7_plausibility.json` | the C7 scripts | Never produced. |
| `requirements-phaseC.lock` | `uv pip freeze`, as advised | Never shown written **[U]**. |

### 5.2 Documents produced

| document | turn | what it is |
|---|---|---|
| `phaseC/README_C0_C1.md` | 1; rewritten 3 | A runbook for C0 and C1. Version 1 describes the served, quantised design; version 2, "ReTraceRx Phase C — C0 & C1 Runbook (Core)", the in-process one: a scope table core against stretch, C0 (inputs, the two derived facts, the gate), C1 (the reasoner module, the smoke test), five pitfalls, a path forward. Not revised after turn 3, so it predates xgrammar, the agent and the model server. Its session preamble and run lines: App. D1–D4. |
| `phaseC/stretch/README_STRETCH.md` | 3 | What is parked under `S1_serving/` and `property_tool/`; that moving from core to S1 changes "only the transport". |
| `phaseC/c7_rubric.md` | 195 | The plausibility rubric. **Reprinted**, App. A12. |
| `RETRACERX_PHASE_C_STATUS_COMPLETED.md` | 203 | The Phase C status document. A project document; mapped below. |
| `RETRACERX_PHASE_D_STATUS_C_ADDENDUM.md` | 208 | The write-back for the Phase D record. Its decision content is **reprinted**, App. A14; its fact blocks are mapped below. |
| `RETRACERX_PHASE_C_REPORT.md` | 210 | The write-up (C9/C10). Not a project document; mapped below. |

**`RETRACERX_PHASE_C_STATUS_COMPLETED.md` (turn 203) — contents.** Written in one piece after a
look at the Phase B document's skeleton. The copy in the project (350 lines, 31,528 bytes) has the
chat's line count, the same headings, and twenty passages checked word for word **[I]** (§12.4);
nothing from after turn 203 is in it. § numbers in the first column are that document's own.

| part | content |
|---|---|
| Header | "**Living document.**" Stage order "**A → D (first KGE run) → B → C → D (final matrix)**". Last updated "end of C8"; stages complete `C0 · C1 · C2 · C3 · C4 · C5 · C6 · C8`; deferred C7; next: "**Phase C core COMPLETE — proceed to C9/C10 writeup + write `D5(c)/D5(d)/D6` back to Phase D.**" |
| §1 Status board | Nine rows C0–C8 with deliverable and gate; C7 "⏸ **deferred**". The plan's definition of done, three items ✅ and `txgemma_property_tool` "⏸ **stretch**". |
| §2 Environment state | Python additions; "Reasoner serving (C1) — S1 pulled forward for throughput"; the image digest; `response_format` and thinking switched off; determinism; containers; repository layout. |
| §3 Frozen decisions register | **D-C1 … D-C14** — set against the chat in §7.1 of this record. |
| §4 Measured facts register | C1 reasoner; C2 agent; "C3 faithfulness — **full holdout, plus_true** (the headline)"; "C5 recovery — **plus_true, Stratum-A** (paired vs baselines)" with the nine-row table and a mark for three "degenerate" rows; "C8 abstention / calibration"; a closing paragraph "The Phase C result, stated honestly." The figures are those of §6.15 and §6.16 of this record. |
| §5 Artifact inventory | Fifteen scripts under `phaseC/scripts/`; the parked files; data and log paths; documents; what is consumed from Phases B and D. |
| §6 Errata register | **E-C1 … E-C9**, all "RESOLVED" (E-C9 "RESOLVED→S1") — §8.6 of this record. |
| §7 Open items | **OB-C1 … OB-C9** — §9 of this record. |
| §8 Failure log | **C1-1, C1-2, C1-3, C1-4, C2-1, C5-1** — §8.6 of this record. |
| (no §9) | As in the Phase B document, the numbering goes from 8 to 10. |
| §10 Changelog | One row, dated "**2026-08-04 → 08-05**", for C0–C8. |
| §C Corrections and interpretation call-outs | **C-1 … C-8**: the central result (all systems at chance on Stratum A; "Recovery is retrieval-bound"); lead with `citation_failure = 0`; the ungrounded 1.0 is by construction; compare within the pool; the "degenerate" cells; calibration is self-consistency; the harness is untouched; do not enlarge the holdout for disease_cold. |

**`RETRACERX_PHASE_D_STATUS_C_ADDENDUM.md` (turn 208) — contents.** Written against the Phase D
status document the user uploaded at turn 206, because the assistant could not write to the
project. Four parts and a one-line summary.

| part | content | in this record |
|---|---|---|
| Purpose | Fills the Phase D cells that waited for Phases B and C; "**D5(d) plausibility is deferred**". | App. A14 |
| Part 1 — new fact blocks | "D5(c) — hallucination (grounded vs ungrounded, full holdout, `plus_true`)": the table of §6.15 with three bullet points. "D5(d) — blinded plausibility — **DEFERRED to the recovery > chance iteration**". "D6 — ablation matrix (systems × split × stratum)": Stratum-A MRR for five systems on three splits, Hits@10, a faithfulness and abstention table, a paired table, and a reading. | Mapped only: the block stands word for word in the project's Phase D status document, lines 243–325 **[I]**. |
| Part 2 — new decisions | **D-D24** (the hallucination metric), **D-D25** (how the D6 matrix is built), **D-D26** (the pseudo-score). | App. A14 |
| Part 3 — refinements register | Replacement texts, in italics, for the header (stages complete, scope, metric of record, next), the status-board rows D4–D8, the definition-of-done table, and the warrant of D-D22. | App. A14 |
| Part 4 — errata and changelog | Notes for ED9, ED10-cand and ED3; a changelog row dated "*2026-08-05*". | App. A14 |
| One-line summary | For the Phase D header. | App. A14 |

Two sentences given later in the chat replace lines of this file and were never put into it: the
new status lines for ED9 (turn 218, App. E106) and ED10-cand (turn 220, App. E107).

**`RETRACERX_PHASE_C_REPORT.md` (turn 210) — contents.** Title: "ReTraceRx Phase C — A Grounded
Drug‑Repurposing Agent: Faithfulness, Calibrated Abstention, and the Retrieval Ceiling". Written
without re-reading any file; its figures are those of §6.15 and §6.16, rounded.

| part | content |
|---|---|
| Summary | "**Grounding buys faithfulness and calibrated abstention, not recovery.**" 100 % of citations verify; a gap of 0.74–0.77; abstention on 2–6 % of diseases; AUROC ≈ 0.99; on Stratum A "statistically indistinguishable from the KGE baseline and from a graph‑only re‑ranking baseline — all at chance"; plausibility scoring "**deliberately deferred**". |
| 1 Background and what Phase C tests | The ceiling inherited from Phase B; the question asked instead: "given a limited retriever, does grounding a language model in retrieved evidence make its outputs trustworthy". "Circularity and the strata": A, B, C with n = 38 / 31 / 24 for Stratum A. |
| 2 Methods (brief) | Agent; verifier with three checks; four baselines "all scored by the same harness"; harness and metrics. |
| 3 Results | 3.1 Faithfulness (the table of §6.15, three decimals) · 3.2 Recovery (the systems matrix and the paired table without the ungrounded column; one footnote on the ungrounded values) · 3.3 Abstention and calibration (the table of §6.16) · 3.4 "Plausibility (D5(d)) — deferred, explicitly". |
| 4 Discussion | "**Grounding delivers verifiability and calibration, not recovery.**" "**Capability without verifiability — the ungrounded contrast.**" "**The binding constraint is retrieval, and the fix is scoped.**" |
| 5 Limitations and threats to validity | Six points: recovery is retrieval-bound; calibration is self-consistency; the ungrounded 1.0 is by construction; Stratum A is small; the full-universe comparison is not fair; plausibility is deferred. |
| 6 Conclusion and next iteration | Three-hop retrieval; blinded plausibility; a larger pool, per-split weights, the serving benchmark. Last line: "*this iteration shows grounding makes a repurposing agent trustworthy, not yet more accurate — and names exactly what would make it accurate next.*" |

The documenter's remarks on statements of the three documents are in §8.5 (O109–O115).

### 5.3 Superseded within the chat — not reproduced

| what | written | replaced by |
|---|---|---|
| The served, quantised design of C1 (compose file, serve script, TxGemma pre-computation as core) | turn 1 | The in-process reasoner (turn 3); the files were parked, not deleted. |
| `c0_config.py` and `c0_preflight.py` version 1; `c1_smoke_reasoner.py` version 1 (HTTP); README version 1 | turn 1 | Version 2 of each (turn 3). The smoke prompt is the same in both versions (App. A1). |
| The lm-format-enforcer path as the default; a shim proposed for it | turns 3, 23 | xgrammar (turn 27). The shim was never written into a file. |
| `c2_agent.py` version 1 — one prompt per disease | turn 35 | Version 2 — one prompt per candidate (turn 51). The old prompt is kept in App. A3 because it is a prompt. |
| The rationale field of the agent's guided object | turns 35–51 | Removed (turn 53); explanations moved to the unrun C7. |
| `c3_faithfulness_eval.py` versions 1 and 2, with the two hand edits | turns 59, 69, 73, 89 | Version 3 (turn 185), which measures hallucination only. |
| A normalisation of colon-form ids; a `RETRIEVE_K` knob | proposed at turns 77 and 101 | Neither was built (turns 81, 103). |
| `c5_inspect_harness.py`, `c5_run_harness.py`; `c5_rankers.py` version 1; the three-line edit of `d4_harness.py` | turns 107, 115 | `c5_run.py` and `c5_rankers.py` version 2 (turn 121). |
| The request body with `guided_json` | turn 147 | `response_format` and thinking switched off, by hand (turn 165). Kept in App. A10 as written. |
