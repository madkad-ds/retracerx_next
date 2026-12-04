# ReTraceRx — Phase C Status & Completion Record

**Living document.** Updated at the end of every sub-stage. Read alongside the
Phase A, Phase B, and Phase D records. Stage ordering for the project is
**A → D (first KGE run) → B → C → D (final matrix)**; Phase C consumes Phase B
retrieval + Phase D per-split RotatE models, and feeds the final Phase D
`D5(c)/D5(d)/D6`.

| | |
|---|---|
| **Last updated** | end of C8 |
| **Consumes** | Phase B **COMPLETE** (`B0…B7`, retrieval contract v1.0, tools) + Phase D **KGE baseline** (`D1–D4` per-split RotatE + `evaluate` harness) |
| **Pinned inputs** | retrieval contract **v1.0**, reachable whitelist **1,565**, per-split RotatE models, reasoner **Qwen 3.5-9B (instruct, FP16)** |
| **Reasoner** | `Qwen/Qwen3.5-9B` — pluggable backend (`transformers` in-proc **or** `vllm` HTTP), guided-JSON decoding, greedy+seed |
| **Stages complete** | `C0 · C1 · C2 · C3 · C4 · C5 · C6 · C8` |
| **Deferred** | `C7` blinded plausibility → next iteration (revisit once 3-hop lifts recovery off chance) |
| **Next** | **Phase C core COMPLETE — proceed to C9/C10 writeup + write `D5(c)/D5(d)/D6` back to Phase D.** Stretch `S1` (serving/quant benchmark), `S3` (TxGemma-Chat ablation) carried. |

### Confidence tags (used throughout)

| tag | meaning |
|---|---|
| **[V]** | Verified — measured by a script in this repo against real data |
| **[I]** | Inferred from verified data, not executed |
| **[U]** | Unverified — depends on work not yet done |

### Update convention

At each sub-stage, update **§1** (status), **§3** (frozen decisions), **§4**
(facts), **§5** (artifacts), **§6** (errata), **§7** (open items), **§8** (failure
log), **§10** (changelog), **§C** (interpretation).

---

## 1. Status board

| stage | state | deliverable | gate |
|---|---|---|---|
| **C0** Inputs / env / DoD gate | ✅ complete | `c0_preflight.py` → `data/phaseC/c0_preflight.json`, `c0_config.py` | 0 hard failures: contract v1.0, shared `compute_path_id`, B6 tools, whitelist=1,565, per-split KGE + hyphen casing, Neo4j filtered/50 |
| **C1** Reasoner + guided decoding | ✅ complete | `c1_reasoner.py` (`generate_json`/`generate_text`/`generate_json_batch`), `c1_smoke_reasoner.py` | citation-enum enforced; deterministic (greedy+seed); backend `transformers`↔`vllm` identical interface |
| **C2** LangGraph agent | ✅ complete | `c2_agent.py` (link→retrieve→reason→verify→assemble), `c2_smoke_agent.py` | per-candidate reasoning; 0 hallucinated on T2D probe; deterministic; abstains cleanly |
| **C3** Faithfulness verifier + gap | ✅ complete | `c3_verify.py` (shared `compute_path_id`, undirected, sampled graph assert), `c3_faithfulness_eval.py` | full holdout ×3 splits; **citation_failure = 0** across ~7,300 picks; gap 0.74–0.77 |
| **C4** Faithfulness constraint | ✅ complete | guided-JSON `cited_path_ids` enum-constrained to retrieved `path_id`s (in C1/C2) | un-fakeable citations by construction; verified by C3 |
| **C5** Harness integration | ✅ complete | `c5_rankers.py` (grounded / ungrounded / graph_rag), `c5_run.py`, `c5_paired_delta.py` | `d4_harness.py` untouched; deterministic full-coverage; paired deltas computed |
| **C6** Ungrounded baseline | ✅ complete | `c6_ungrounded.py` (`run_ungrounded`, `run_ungrounded_pool`, `UngroundedLLMRanker`) | names→whitelist (InChIKey-safe); no graph → hallucination 1.0 by construction |
| **C7** Blinded plausibility (D5d) | ⏸ **deferred** | `c7_generate.py`, `c7_aggregate.py`, `c7_rubric.md` (built, parked) | revisit when recovery > chance; scripts ready |
| **C8** Abstention / calibration | ✅ complete | `c8_calibration_eval.py` → per-pick dump + `c8_calibration_<split>.json` | abstention 2–6%; confident-invention 0; AUROC(conf→faithful) ≈ 0.99 |

**Phase C Definition of Done — current state** *(core, from plan steps 8–9)*

| item | state |
|---|---|
| LangGraph agent; reasoner Qwen 3.5-9B; tools `entity_linker / kg_pathfinder / kge_scorer`; structured JSON (candidates + cited path IDs + confidence) | ✅ **C2** — per-candidate guided JSON; base+prompting; shallow fixed plan |
| Faithfulness constraint (cite only retrieved path IDs) + verifier (each citation exists in subgraph → hallucination rate) | ✅ **C3/C4** — guided-enum + shared `compute_path_id` (undirected) + sampled Neo4j re-check |
| Same verifier on an ungrounded-LLM baseline; the gap is the headline | ✅ **C3/C6** — grounded vs ungrounded pick-hallucination gap 0.74–0.77 |
| `txgemma_property_tool` | ⏸ **stretch** (per scope decision; parked in `stretch/property_tool/`) |

**Phase C core DoD: all ✅** (property tool is stretch). Result: recovery is
retrieval-bound and at chance for **all** systems on novel pairs; the demonstrated
contribution is **faithfulness + calibrated abstention** (§4, §C-1).

---

## 2. Environment state

### Python additions (C0/C1)
`langgraph` (agent orchestration), `xgrammar` (guided-JSON backend), `accelerate`
(for `device_map`), **`transformers` upgraded** (for the `qwen3_5` architecture),
`lm-format-enforcer` (installed, then superseded by xgrammar — E-C3). **torch
`2.13.0+cu130` pin preserved throughout** (verified pre/post each add, via
`--constraint <(uv pip freeze | grep '^torch==')`). Lockfile `requirements-phaseC.lock`.

### Reasoner serving (C1) — S1 pulled forward for throughput
- Backend is pluggable via `REASONER_BACKEND` (`transformers` | `vllm`); the agent
  and verifier call the **same** `generate_json(prompt, schema, max_new_tokens)`
  interface regardless (D-C1).
- Report runs use **vLLM FP16** (`vllm/vllm-openai`, OpenAI-compatible on `:8000`),
  **not AWQ** — FP16 keeps outputs numerically consistent with the in-proc
  transformers runs (AWQ is the S1 benchmark, OB-C4). Image **digest-pinned**
  (`sha256:ffb2d59b…54abf52`, E-C5). Structured output via **`response_format:
  json_schema`** + **`chat_template_kwargs.enable_thinking=false`** (E-C5).
- Determinism: greedy (`temperature 0`), fixed `seed 20260727`; vLLM FP16
  confirmed byte-identical cross-process (D-C14, §4).

### Containers
Neo4j (Phase B `retracerx-neo4j`, filtered variant, APOC 5.26.28) **and** the
vLLM container are both up during agent/eval runs. `stretch/S1_serving/` carries a
Docker Compose (Neo4j + vLLM + app) for the demo spine.

### Repo
`phaseC/scripts/`, `phaseC/stretch/{S1_serving,property_tool}/`, outputs under
`data/phaseC/`, reasoner audit log `logs/c_reasoner_calls.jsonl`.

---

## 3. Frozen decisions register

| # | stage | decision | warrant | file |
|---|---|---|---|---|
| **D-C1** | C1 | **Reasoner = `Qwen/Qwen3.5-9B` (instruct/chat), FP16, behind ONE pluggable interface** (`transformers` in-proc or `vllm` HTTP). Agent/verifier call `generate_json`/`generate_text`/`generate_json_batch` — backend-agnostic | Instruct model follows the fixed-plan/JSON prompts; the interface lets S1 vLLM drop in with zero downstream change. Base model deferred as a fallback experiment | `c1_reasoner.py`, `c0_config.py` |
| **D-C2** | C0 | **Indication-relation casing is DERIVED per-consumer, never hardcoded** (inherits D-D2/C-D2): KGE hyphen `DRG-DIS__INDICATION` read from `d1_meta.json`; Neo4j underscore via `to_neo4j_type` | Same `(label, relation)` pair, two conventions; cross-use silently mis-scores/mis-matches | `c0_config.py` |
| **D-C3** | C4 | **Faithfulness mechanism = guided-JSON `cited_path_ids` enum-constrained to the retrieved `path_id`s** (chosen over reject-and-regenerate) | A fabricated citation is structurally impossible at generation; the verifier is defense-in-depth, not the only gate | `c2_agent.py`, `c1_reasoner.py` |
| **D-C4** | C2 | **No free-text field in any guided-JSON object.** xgrammar/vLLM guided decoding enforces structure/enum/`required` but **NOT** string `minLength/maxLength` | An unbounded `rationale` ran to the token budget and truncated the JSON (E-C4, C1-1). Rationale generation moved OUT of the hot path to C7 (`generate_text`) | `c2_agent.py` |
| **D-C5** | C2 | **Reasoning is PER-CANDIDATE** (one small bounded object `{cited_path_ids, confidence, supported}` per drug), not one big ranking array | Bounded output can't truncate; each drug's citation enum is restricted to its OWN paths; one bad generation can't lose the whole ranking | `c2_agent.py` |
| **D-C6** | C3 | **Verifier = shared `compute_path_id` (imported, never reimplemented; D-B18), UNDIRECTED (D-B19).** Three checks: (1) `path_id` in contract, (2) hash re-derives from triples, (3) **sampled** Neo4j `-[r]-` edge re-check every eval | Two hash implementations would drift; undirected because 13 labels are single-orientation; the sampled graph check catches a denormalized/cached path that verifies by hash but isn't a real edge | `c3_verify.py` |
| **D-C7** | C5 | **The ranker scores the HARNESS-provided `universe` (D-D16), never re-retrieves it.** Deterministic FULL-COVERAGE permutation: ranker order restricted to universe, then `sorted(universe − ranked)` tail. Abstention → `[]` → harness scores a miss | The agent reasons over its own retrieved pool; unreached universe drugs go in a deterministic tail. Raw set iteration would randomize ranks (str-hash) and break harness replay | `c5_rankers.py` |
| **D-C8** | C5 | **`plus_true` universe = {true drug} ∪ {1,565 whitelist}** (NOT the retrieved pool); `plus_true`/`whitelist` are different questions, never averaged (inherits D-D14/C-D5) | The true drug is injected against the whitelist distractors precisely because ~84% of Stratum-A drugs aren't whitelist candidates; the retriever's k does NOT bound `plus_true` recovery | Phase D `d4_harness.py` |
| **D-C9** | C5 | **`d4_harness.py` is left byte-identical** (frozen Phase D artifact). C5 injects the real rankers into `H.RANKERS` from an external runner (`c5_run.py`) and calls the harness's own `main()` | Phase C consumes Phase D, not the reverse; editing the frozen file would void the "KGE reproduces D3 exactly" guarantee and invert the dependency | `c5_run.py` |
| **D-C10** | C3/C5 | **Node ids are MIXED-FORM** (CHEMBL underscore-style `CHEMBL1431` · DrugBank colon-form `DRUGBANK:DB06655`, 28/1,565). The **verbatim node id is the key** — never normalize colons. Recovery is matched on **InChIKey** (Phase A drug join key) | The graph key IS the colon form for DrugBank ([V] `MATCH {id:'DRUGBANK:DB06655'}` returns, underscore form is null); holdout is 100% CHEMBL, so raw-id matching under-counts recovery for those 28 drugs | `c3_faithfulness_eval.py`, `c6_ungrounded.py` |
| **D-C11** | C5 | **Rank-derived pseudo-score = `1/rank`, ONE convention applied identically to ALL non-KGE systems** (agent, ungrounded, graph_rag) for AUROC/D5b | None emits a calibrated triple score; using the agent's `confidence` (which ungrounded lacks) would be asymmetric. Computable straight from the harness `rank` column | `c5_rankers.py` |
| **D-C12** | C5 | **Graph-RAG (B4-only) ranker is the FAIR within-pool baseline** (retrieved pool in B4 order, no reasoner) | Isolates "does LLM re-ranking beat B4's order on the SAME pool" from the agent-vs-KGE universe-size artifact (E-C8) | `c5_rankers.py` |
| **D-C13** | C3 | **Faithfulness eval is FULL-HOLDOUT and harness-disciplined — no parallel eval path.** Recovery comes from the harness per-query CSVs; this computes only hallucination. Unfaithful picks split into `unsupported` (calibration) vs `citation_failure` (verifier-catch) | Sampling breaks the D-D22 pairing and re-deriving a holdout violates D-D16; the split separates the C8 signal from the C3 signal | `c3_faithfulness_eval.py` |
| **D-C14** | C1–C8 | **Determinism = greedy (`temperature 0`) + fixed `seed 20260727`**, matching B6's determinism ethos; every reasoner call logged | The D4 harness replays the agent; ranking must be stable per (disease, split, mode). vLLM FP16 verified byte-identical cross-process | `logs/c_reasoner_calls.jsonl` |

---

## 4. Measured facts register

### C1 reasoner
| fact | value |
|---|---|
| model | `Qwen/Qwen3.5-9B` (instruct), FP16 ≈ **18.1 GB** resident on the 24 GB L4-class GPU |
| backends | `transformers` (in-proc, xgrammar guided) · `vllm` (FP16 HTTP, `response_format: json_schema`, `enable_thinking=false`) — identical `generate_json` interface |
| guided decoding | enforces structure/enum/`required`; **does NOT** enforce string length (D-C4) |
| determinism | greedy + seed 20260727; two identical calls byte-identical; vLLM cross-process reproducible |

### C2 agent
| fact | value |
|---|---|
| graph | `link → retrieve → reason → verify → assemble`; per-candidate reasoning (`REASON_TOP_K` 10, bounded decision object) |
| T2D probe (`MONDO_0005148`) | 10 reasoned drugs, all faithful, **0 hallucinated citations**, deterministic across two invocations |
| tools | `b6_tools.{link_entity, retrieve_candidates}`; `kge_score` inherited from the B4-ranked contract (no live re-score) |

### C3 faithfulness — **full holdout, plus_true** (the headline)
| split | diseases | abstained | grounded mean pick-hallucination (CI95) | gap vs ungrounded | picks | faithful | `unsupported` (calib.) | `citation_failure` (verifier-catch) |
|---|---|---|---|---|---|---|---|---|
| **disease_cold** | 134 | 3 | **0.2465** [0.2062, 0.2887] | **0.7535** | 1,290 | 976 | 314 | **0** |
| **random** | 295 | 17 | **0.2316** [0.2041, 0.2598] | **0.7684** | 2,733 | 2,099 | 634 | **0** |
| **drug_cold** | 353 | 21 | **0.2564** [0.2293, 0.2835] | **0.7436** | 3,281 | 2,438 | 843 | **0** |

- **Every one of the ~7,300 grounded citations verified** (`citation_failure = 0`
  on all three splits). The ~0.25 "unfaithful" rate is entirely `supported=false`
  — calibrated abstention at the pick level, **not** fabrication (§C-2).
- Ungrounded pick-hallucination = **1.0 by construction** (no graph → no citable
  path).
- Sampled graph-integrity assertion **passed every run** (44/43/47 sampled path
  edges verified in-graph under undirected `-[r]-`, across 5 diseases each).

### C5 recovery — **plus_true, Stratum-A** (paired vs baselines)
Grounded agent headline cells (`d4_grounded_agent_*`): disease_cold **A n=31,
Hits@10 0.0, MRR 0.0018** (C=28p/23d, checksum ok, max_recall 0.9643); random
**A n=38, Hits@10 0.0263, MRR 0.0285**; drug_cold **A n=24, MRR 0.0051**.

Paired delta (agent − baseline), Stratum-A, `plus_true` — from `paired_summary.csv`:

| split | baseline | n | agent MRR | base MRR | ΔMRR | CI95 | excl. 0 | discordant |
|---|---|---|---|---|---|---|---|---|
| disease_cold | kge | 31 | 0.0018 | 0.0036 | −0.0018 | [−0.0048, +0.0005] | no | 0 |
| disease_cold | graph_rag | 31 | 0.0018 | 0.0019 | −0.0001 | [−0.0002, +0.0000] | no | 0 |
| disease_cold | ungrounded_llm | 31 | 0.0018 | 0.0020 | −0.0002 | [−0.0003, −0.0001] | *yes°* | 0 |
| random | kge | 38 | 0.0285 | 0.0282 | +0.0003 | [−0.0287, +0.0354] | no | 3 |
| random | graph_rag | 38 | 0.0285 | 0.0110 | **+0.0175** | [−0.0001, +0.0526] | no | 1 |
| random | ungrounded_llm | 38 | 0.0285 | 0.0287 | −0.0001 | [−0.0002, −0.0001] | *yes°* | 0 |
| drug_cold | kge | 24 | 0.0051 | 0.0111 | −0.0060 | [−0.0184, +0.0039] | no | 1 |
| drug_cold | graph_rag | 24 | 0.0051 | 0.0052 | −0.0001 | [−0.0004, +0.0000] | no | 0 |
| drug_cold | ungrounded_llm | 24 | 0.0051 | 0.0082 | −0.0032 | [−0.0088, −0.0003] | *yes°* | 1 |

° **Degenerate "significant" — ignore.** ΔMRR ≈ 2e-4 with **zero discordant
pairs**: both systems miss everything; the "difference" is only *where in the
deep tail* each buries the unrecovered true drug. Not a real effect (§C-5).

### C8 abstention / calibration — **full holdout, plus_true**
| split | abstain rate | causes | confident-invention | AUROC(conf→faithful) | mean conf faithful / unfaithful |
|---|---|---|---|---|---|
| **disease_cold** | 0.0224 | zero_candidate 3 | **0** | **0.9924** | 0.756 / 0.101 |
| **random** | 0.0576 | zero_candidate 11 · no_faithful_support 6 | **0** | **0.9879** | 0.733 / 0.119 |
| **drug_cold** | 0.0595 | zero_candidate 13 · no_faithful_support 8 | **0** | **0.9900** | 0.737 / 0.116 |

Reliability (disease_cold): conf `[0,0.2)`→0.0 faithful (n=254) · `[0.4,0.6)`→0.71
· `[0.6,0.8)`→1.0 · `[0.8,1.0)`→1.0 — monotonic on all splits. Ungrounded
abstain rate = **0.0** (always answers). Re-aggregate byte-identical (determinism).

**[V→writeup] The Phase C result, stated honestly.** Grounding buys
**faithfulness** (100% of citations verify — zero verifier-catches across ~7,300
picks, three splits) and **calibrated abstention** (declines on ~2–6% of diseases,
never confidently invents, confidence separates faithful from unfaithful picks at
AUROC ≈ 0.99). On **novel (Stratum-A) recovery it is statistically
indistinguishable from KGE and from graph-RAG on all splits — all at chance** —
because 2-hop retrieval doesn't contain the true drugs (Phase B C-1). Recovery is
retrieval-bound; faithfulness/abstention is the contribution.

---

## 5. Artifact inventory

### Scripts (`phaseC/scripts/`)
`c0_config.py` · `c0_preflight.py` · `c1_reasoner.py` · `c1_smoke_reasoner.py` ·
`c2_agent.py` · `c2_smoke_agent.py` · `c3_verify.py` · `c3_faithfulness_eval.py` ·
`c5_rankers.py` · `c5_run.py` · `c5_paired_delta.py` · `c6_ungrounded.py` ·
`c7_generate.py` · `c7_aggregate.py` · `c8_calibration_eval.py`

### Stretch (parked, `phaseC/stretch/`)
`S1_serving/{docker-compose.phaseC.yml, vllm.env, c1_serve_reasoner.sh (AWQ),
c1_serve_vllm_fp16.sh}` · `property_tool/{c1_precompute_txgemma.py,
c1_verify_txgemma.py}` · `README_STRETCH.md`

### Data / artifacts
| path | contents |
|---|---|
| `data/phaseC/c0_preflight.json` | C0 gate results (all hard checks) |
| `data/phaseC/c3_faithfulness_<split>_plus_true.json` | full-holdout hallucination gap + unfaithful breakdown + CI |
| `data/phaseC/c8/c8_perpick_<split>.jsonl` | per-pick `{confidence, supported, faithful, n_real, n_hall}` (audit) |
| `data/phaseC/c8/c8_perdisease_<split>.json` | per-disease abstain/cause/picks |
| `data/phaseC/c8/c8_calibration_<split>.json` | abstention + under-pressure + calibration report |
| `data/phaseC/paired/paired_summary.csv` | paired ΔMRR + McNemar per (split, baseline) |
| `data/phaseC/c7/` | `c7_worksheet.csv` (blinded) + `c7_key.json` (sealed) — **when C7 is run** |
| `artifacts/d4_harness/d4_{ranker}_{split}_{mode}.json` | per-cell summaries (grounded_agent / ungrounded_llm / graph_rag) |
| `artifacts/d4_harness/d4_perquery_{ranker}_{mode}.csv` | D-D17 long table (one file per ranker×mode, split as a column) |
| `logs/c_reasoner_calls.jsonl` | every reasoner generation (backend, schema keys, output) |

### Docs
`phaseC/README_C0_C1.md` · `phaseC/c7_rubric.md` (fixed plausibility rubric) ·
`requirements-phaseC.lock` · this document.

### Consumed from Phase B / D (read-only)
`docs/retrieval_contract_v1.md` (+ `.schema.json`) · `scripts/b5_serialize.py`
(`compute_path_id`) · `scripts/b6_tools.py` · `scripts/b4_rank.py` ·
`scripts/d4_harness.py` (`evaluate`, `RANKERS`, `main`) · `scripts/neo4j_env.sh` ·
`data/holdout/candidate_whitelist_reachable.csv` (1,565, cols incl. `inchi_key`) ·
`data/holdout/splits/<split>_holdout_positives.csv` ·
`artifacts/kge_rotate_<split>/trained_model.pkl` ·
`artifacts/kge_data/<split>/d1_meta.json` · `data/canon/canon_nodes.parquet`.

---

## 6. Errata register

Status: **OPEN** · **RESOLVED** · **SUPERSEDED**.

| # | stage | status | finding |
|---|---|---|---|
| **E-C1** | C0/C1 | RESOLVED | The Phase C how-to scoped **vLLM serving + AWQ INT4** into C0/C1 as core. Corrected per plan scope: serving/quant is **stretch S1**; core reasoner = in-proc `transformers` FP16. vLLM was later pulled forward **only for report throughput**, still FP16 (E-C5). |
| **E-C2** | C1 | RESOLVED | Pinned `transformers 4.57.6` raised `KeyError: 'qwen3_5'` — the architecture postdates it. Upgraded `transformers` (torch pin held via constraint); added `accelerate` for `device_map`; replaced deprecated `torch_dtype=` with `dtype=`. |
| **E-C3** | C1 | RESOLVED | `lm-format-enforcer` imports `PreTrainedTokenizerBase` from `transformers.tokenization_utils`, which the newer transformers moved → `ImportError`. Switched guided backend to **xgrammar** (transformers path) — forward-compatible and what vLLM uses natively. |
| **E-C4** | C2 | RESOLVED | **xgrammar (and vLLM) enforce structure/enum/`required` but NOT string `maxLength`.** An unbounded `rationale` field ran to the token budget and truncated the guided JSON (C1-1). Removed free text from the guided object; rationale deferred to C7 via `generate_text` (D-C4/C5). |
| **E-C5** | C1 | RESOLVED | vLLM `:latest` **removed `--guided-decoding-backend`** and **ignores top-level `guided_json`**; Qwen3.5 also emits a "Thinking Process:" preamble → non-JSON output. Fixed with **`response_format: json_schema`** + **`enable_thinking=false`**; image **digest-pinned** to stop the CLI moving under us. |
| **E-C6** | C3/C5 | RESOLVED | Node ids are **mixed-form** (28/1,565 DrugBank colon-form). Graph key IS the colon form; holdout is 100% CHEMBL → raw-id recovery under-counts those drugs. Match recovery on **InChIKey**; **never normalize colons** (D-C10). Erratum-adjacent to the contract's "underscore form" phrasing. |
| **E-C7** | C3 | RESOLVED | `c3_faithfulness_eval.py` initially computed its **own recovery on a 10-disease sample** — a parallel eval path violating D-D16 and breaking D-D22 pairing. Rewritten to full-holdout, hallucination-only; recovery reads from the harness CSVs. |
| **E-C8** | C5 | RESOLVED | Pooled agent-vs-KGE full-universe MRR looked like "KGE beats grounding" (Δ −0.04/−0.07, CI excludes 0). **Artifact**: KGE ranks all 1,565; the agent ranks its top-20 pool and **sorts the ~1,545-drug tail alphabetically**. On Stratum-A the effect vanishes; the `graph_rag` baseline (same pool) isolates it (D-C12). |
| **E-C9** | C1 | RESOLVED→S1 | HF fast-path kernel (`flash-linear-attention`/`causal-conv1d`) absent → un-accelerated attention → sequential greedy generation was minutes-per-disease. Resolved for report runs by serving on **vLLM** (batched); kernel install is optional. |

---

## 7. Open items

| # | priority | item | note |
|---|---|---|---|
| **OB-C1** | — | **C7 blinded plausibility (D5d)** | **Deferred to the 3-hop iteration.** Scoring top-pick plausibility is weak while recovery is at chance; revisit when the graph-RAG agent surfaces candidates > chance. Scripts + rubric are built and parked. |
| **OB-C2** | 2 | **Raise retrieved `k` for the capability run** | B4 `TOP_K=20` prunes reachable-but-low-ranked true drugs into the alphabetical tail (median hit rank ~80, C-3). Only matters if 3-hop lifts recovery — **irrelevant while Stratum-A = 0** (paired discordance is 0 on disease_cold). Eval-side `k` only; no retrain. |
| **OB-C3** | 2 | **Per-split B4 weights** | `b4_config.json` holds the disease_cold set (0.2/0.4/0.4); its own `_comment` defers per-split tuning (inherits D-B15/OB-2). `random` may warrant restoring KGE weight (not at chance there). |
| **OB-C4** | 3 | **S1 proper** | Serving benchmark: AWQ INT4 quantize (`llm-compressor`) + FP16-vs-quant throughput/latency/cost. Served FP16 now for throughput; the benchmark deliverable is outstanding. AWQ serve script parked. |
| **OB-C5** | 3 | **S3 TxGemma-Chat reasoner ablation** | Drop-in behind `generate_json` (swap `REASONER_MODEL_REPO`). Property-tool (TxGemma-Predict) precompute also parked in `stretch/property_tool/`. |
| **OB-C6** | 2 | **Confirm `zero_candidate` abstentions are genuinely empty retrieval** | 3/11/13 diseases abstain on `zero_candidate`. Confirm none is a silent-empty retrieval (Phase B **OB-3 / E-B8** `mech_relations` fallback) — a false abstention for the wrong reason. Spot-check one per split. |
| **OB-C7** | — | **Calibration caveat (writeup)** | AUROC(conf→faithful) ≈ 0.99 measures **calibration to the agent's OWN support decision** (faithful ≈ supported under guided decoding), NOT to ground-truth correctness. State as self-consistency + trustworthy decline signal. |
| **OB-C8** | 3 | **Holdout-size decision** | Dry-run answer: **do NOT enlarge for disease_cold** — zero paired discordance means no signal to power; retrieval is the ceiling (OB-1/3-hop is the lever). Random shows a lone underpowered hint (agent vs graph_rag +0.018 MRR). |
| **OB-C9** | — | **Writeup caveats** | (a) ungrounded 1.0 hallucination is *by construction*; (b) ungrounded_free recovery (~0.5–0.7) is memorized/circular, not discovery; (c) lead with Stratum-A `plus_true`, never `whitelist` Stratum-A (n=4–6, D-D21); (d) the degenerate "significant" ungrounded cells (§C-5). |

---

## 8. Failure log

| # | stage | failure | resolution |
|---|---|---|---|
| **C1-1** | C1/C2 | Guided JSON truncated repeatedly (`char 6102 → 6794 → 3413 → 260` as candidate count/budget shrank) | Traced to the **unbounded `rationale`** field — xgrammar doesn't cap string length (E-C4). Removed free text; per-candidate bounded object (D-C4/C5). Class eliminated. |
| **C1-2** | C1 | `AutoModel` raised `KeyError: 'qwen3_5'` / `ValueError` unknown architecture | Upgraded `transformers` past the `qwen3_5` cutoff (E-C2), torch pin held. |
| **C1-3** | C1 | `uv pip install torch==2.13.0+cu130` → "no solution found" | `+cu130` is a **local version tag** on the PyTorch CUDA index; use `--constraint <(uv pip freeze | grep '^torch==')` to pin without reinstalling, or `--extra-index-url` for the index. |
| **C1-4** | C1 | `accelerate` missing for `device_map="auto"` | Installed `accelerate` (light CPU-side dep; no torch conflict). |
| **C2-1** | C1 | vLLM container `Exited (1)` immediately; `--rm` deleted the logs before they could be read | Re-ran foreground without `--rm`; found `--guided-decoding-backend` removed in `:latest` (E-C5) → dropped the flag → `response_format: json_schema` + `enable_thinking=false`. |
| **C5-1** | C5 | Per-query CSV named `d4_perquery_{ranker}_{mode}.csv` (no split) → re-running a different split **overwrote** the file | Run **all splits in one invocation** (`--splits a b c`); split is a column, `c5_paired_delta.py` filters on it via `--split`. |

---

## 10. Changelog

| date | stage | change |
|---|---|---|
| **2026-08-04 → 08-05** | **C0–C8** | **Phase C core built and evaluated.** C0 preflight gate + `c0_config` (D-C2). C1 reasoner `Qwen3.5-9B` FP16, pluggable `transformers`/`vllm` backend, guided-JSON (xgrammar → `response_format`), deterministic (D-C1/C14; E-C2/C3/C5, C1-2/3/4). C2 LangGraph agent, per-candidate reasoning after the truncation saga (D-C4/C5, E-C4, C1-1); T2D probe 0 hallucinated. C3 verifier (shared `compute_path_id`, undirected, sampled Neo4j re-check; D-C6) + full-holdout hallucination gap **0.74–0.77, citation_failure 0 across ~7,300 picks** (D-C13, E-C7). C4 guided-enum faithfulness constraint (D-C3). C5 harness integration — external ranker injection, `d4_harness` untouched (D-C9); grounded/ungrounded/**graph_rag** rankers (D-C7/C12), pseudo-score (D-C11), InChIKey recovery (D-C10, E-C6); paired deltas (E-C8). C6 ungrounded baseline (hallucination 1.0 by construction). C8 abstention 2–6% / confident-invention 0 / **AUROC(conf→faithful) ≈ 0.99** (OB-C7 caveat). **vLLM pulled forward (FP16) for throughput** (E-C1/C9). **C7 deferred** (OB-C1). New scripts c0–c8 + stretch; `requirements-phaseC.lock`. Errata E-C1…E-C9, failures C1-1…C5-1. **Phase C core DoD all ✅.** |

---

## §C — Corrections & interpretation call-outs

**C-1 — The central Phase C result, stated honestly.** On **novel (Stratum-A)
repurposing, the grounded agent, the KGE baseline, and the graph-RAG (B4-only)
baseline are statistically indistinguishable and all at chance** — on all three
splits, paired, CIs include 0, discordance 0–1. Neither embeddings nor LLM
re-ranking recovers novel drugs, because **2-hop retrieval does not contain them**
(Phase B C-1). Grounding's demonstrated payoff is elsewhere: **faithfulness**
(100% of citations verify) and **calibrated abstention** (declines the hard cases,
never confidently invents). Recovery is retrieval-bound; the lever is 3-hop
(Phase B OB-1), not the reasoner. This is a *publishable diagnosis*, not a hidden
failure.

**C-2 — Lead with `citation_failure = 0`; the 0.25 is calibration, not
hallucination.** Across ~7,300 grounded picks over three splits, **zero** cited
paths failed verification. The ~0.25 "unfaithful" pick rate is entirely
`supported=false` — the agent declining to vouch for a candidate — i.e. calibrated
abstention at the pick level. The writeup must say "hallucination ≈ 0 (fabricated
citations); the agent abstains at the pick level on ~25%," not "25% unfaithful."

**C-3 — Ungrounded 1.0 is by construction; its recovery is memorized, not
discovery.** The ungrounded LLM has no retrieved path to cite, so its
pick-hallucination is 1.0 *definitionally* — frame it as "grounding makes
faithfulness enforceable and auditable," not "the base model is bad." Separately,
its Stratum-A recovery (~0.5–0.7 in the earlier standalone check) is the LLM
recalling **known/circular** indications from pretraining, not novel discovery —
**capability without verifiability**. Verify the strata before quoting.

**C-4 — Compare within-pool (graph_rag / Stratum-A), never full-universe.** The
agent structurally ranks only its top-20 retrieved pool and sorts the rest of the
universe alphabetically; full-universe MRR punishes it for a tail it can't rank
(E-C8). The valid recovery comparisons are agent-vs-graph_rag (same pool) and
Stratum-A cuts — where all systems are indistinguishable.

**C-5 — The ungrounded "significant" paired cells are degenerate — do not report
them.** ΔMRR ≈ 2e-4 with a CI excluding 0 **and zero discordant pairs** is not an
effect: both systems miss every Stratum-A pair, and the bootstrap is collapsing
onto where in the deep alphabetical tail each buries the unrecovered drug. Report
"indistinguishable," not "agent significantly differs from ungrounded."

**C-6 — Calibration is self-consistency, not correctness.** AUROC(conf→faithful)
≈ 0.99 and the monotonic reliability curve are real, but under guided decoding
`faithful ≈ supported`, and the model emits `confidence` alongside `supported`.
So this measures "the agent's confidence tracks its own support/decline decision"
(a trustworthy decline signal) — **not** "confidence predicts ground-truth
validity." State the caveat as a headline qualifier (OB-C7).

**C-7 — `d4_harness.py` is untouched; Phase C consumes Phase D.** The rankers are
injected externally (`c5_run.py` mutates `H.RANKERS`, calls `H.main()`), leaving
the frozen harness byte-identical (D-C9). The refactor-faithfulness guarantee
(`--ranker kge` reproduces D3; `--ranker mock` = chance floor) still holds and was
used as the C5 sanity gate. The contract and `compute_path_id` are consumed, never
reimplemented (D-C6).

**C-8 — Do not enlarge the holdout for disease_cold.** The paired dry-run is
decisive: zero discordance at every k means there is no signal to power — more
Stratum-A pairs cannot create a difference that doesn't exist because the true
drugs aren't in the pool. The honest, cost-saving conclusion is that the ceiling
is retrieval, and 3-hop (OB-C2-adjacent, Phase B OB-1) is the lever — enlargement
would tighten a CI around zero.
