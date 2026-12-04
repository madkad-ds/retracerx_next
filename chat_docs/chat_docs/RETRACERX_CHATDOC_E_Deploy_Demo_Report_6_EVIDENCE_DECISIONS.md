# ReTraceRx — Conversation record: Phase E (deployment, demo and report) — Part 6 of 12: evidence — decision content and one-off commands

Word-for-word material for the Phase E conversation record (Parts 1–5, prefix
`RETRACERX_CHATDOC_E_Deploy_Demo_Report_`). Nothing here is new analysis, and everything is
reproduced as the chat left it.

| appendix | part | contents |
|---|---|---|
| **A** | 6 (this file) | Decision content: the one prompt text; the session preamble; the texts a viewer of the explorer and of the dashboard reads; the scoring rule of the demo picker; decision passages of the report and the README; the wording of the two diagrams |
| **C** | 7, 8 | Terminal output and other material the user pasted (21 entries) |
| **D** | 6 (this file) | One-off commands |
| **E** | 9–12 | Texts that exist only as chat messages (47 replies) |

(There is no Appendix B.) The twelve scripts and files the chat wrote are **not** reprinted: the
repository is their source. They are described in §5.1 of Part 2. The report, the README and the
three pictures are mapped in §5.2 of Part 2 and not reprinted either; only their decision content
is here (A6–A8).

---

## Appendix A — Decision content

Two kinds of entry. **A2, A6 and A7** are cut by script from transcriptions of texts the chat
wrote. **A1, A3, A4, A5 and A8** are listings made by the documenter from the text of a script or
a picture: every string in them is the file's, word for word; the labels at the left margin, the
arrangement and the remarks in round or angle brackets are the documenter's.

### A1 — The prompt text of the healthcheck (turn 1)

The only prompt text this chat wrote: the probe `e1_healthcheck.py` sends to the model server.
A listing from the script as written at turn 1. In the final form (turn 21) the request names the
served model — `reasoner` on the box — in place of the repository name; the message and the schema
did not change. Two prompt texts of Phase C stand inside a paste (App. C10); they are that
phase's.

```text
user message:  Reply with a JSON object {"ok": true}.

schema:        {"type": "object", "properties": {"ok": {"type": "boolean"}}, "required": ["ok"], "additionalProperties": False}
request:       model = Qwen/Qwen3.5-9B · temperature = 0.0 · seed = 20260727 · max_tokens = 32
               response_format = {"type": "json_schema", "json_schema": {"name": "probe", "schema": <schema>}}
               extra_body = {"chat_template_kwargs": {"enable_thinking": False}}
```

### A2 — The session preamble of Phase E (turn 27)

From the reply of turn 27 (App. E14), where it is given as the full per-session preamble of
Phase E; given again at turn 35. The README shortens it to four lines (A7).

```text
cd /home/ec2-user/retracerx
export PATH="$HOME/.local/bin:$PATH"
source .venv-serve/bin/activate
source scripts/okg_env.sh          # Phase A env (harmless for serving; keep for parity)
source scripts/serve_env.sh        # Neo4j + vLLM up & verified; exports NEO4J_* + VLLM_* + backend
export PYTHONPATH="$PWD/scripts"
```

### A3 — The texts of the explorer, `e4_ui.py` (turn 43)

A listing from the script as written at turn 43: what a viewer of the demo reads. The edits of
turns 45 to 51 changed how a graph is shown and cached, not these texts; a heading and a selector
that came in at turn 49 went out again at turn 51.

```text
page title:        ReTraceRx
title:             ReTraceRx — drug-repurposing explorer
caption:           Every grounded pick cites verifiable paths in the knowledge graph, or the agent abstains. The ungrounded baseline answers confidently with nothing to cite.
input:             Disease (default "type 2 diabetes"; placeholder "e.g. type 2 diabetes")
selector:          Split (KGE scoring) — disease_cold, random, drug_cold
button:            Explore
API not ready:     API not ready yet.
API unreachable:   Cannot reach the API at <base>. Start it: `uvicorn e2_api:app --port 8080`
disambiguation:    Which disease did you mean?   (up to 8 alternatives as buttons: "<name>  ·  <id>")
spinner:           Retrieving, reasoning, and verifying over the graph…
heading:           <disease text>  ·  `<graph id>`  ·  link score <score>
abstention:        The agent abstained for this disease. Reason: <abstain_reason or "no verifiable candidate">
count line:        <n> grounded candidates · split `<split>` · <latency>s
badges:            ⚠ fabricated citation caught   (hallucinated_path_ids not empty)
                   ✓ verified citations            (faithful and supported)
                   abstained at pick               (otherwise)
                   <n> paths · support <support_count> · score <score, 3 places>
candidate line:    <rank>. <drug name>  ·  conf <confidence>
expander:          Evidence   (open for the first candidate)
no paths:          No resolvable cited paths.
unresolved:        Unresolved path ids: <ids>
toggle:            Show ungrounded baseline (same disease, no graph)
spinner:           Asking the model with no graph access…
baseline heading:  Ungrounded baseline — confident picks, uncited by construction
baseline caption:  This system never saw the graph, so it has no paths to cite. That is the failure grounding removes — not a bug in the baseline.
baseline list:     Model proposed: <names>   ·   per pick: <name> (`<id>`) · 0 citations   (first 15 picks)
```

### A4 — The scoring rule of the demo picker, `e6_pick_demos.py` (turn 47)

A listing from the script as written at turn 47; the edits of turn 53 did not touch it. Checked
against the pasted table in §6.9.

```text
demo_score(record, top_k):
  start at 0
  if the true drug is in the grounded ranking (grounded_rank set) and the agent did not abstain:
        + max(0, 100 − 3 × grounded_rank)        recovery, a low rank rewarded
        + 10 if grounded_rank ≤ top_k            (top_k: option --top-k, default 10)
  + 20 if verified          (the recovered pick is faithful, supported, and has no hallucinated_path_ids)
  + 15 if recognizable      (its drug_name is set, differs from the disease id, and contains a letter)
  + 40 if grounded_rank is set and the ungrounded baseline did NOT return a true drug ("the money-shot contrast")

recovery:      the first ranked pick whose drug_graph_id is among the split's held-out true drugs for that disease
ungrounded:    true if any held-out true drug is among the free baseline's ranked_drug_ids (or its picks)
sorted by:     demo_score, highest first; the ten best with a grounded_rank are printed
```

### A5 — The texts of the dashboard, `e5_dashboard.py` (turn 59)

A listing from the script as written at turn 59. None of these texts is computed from the files
the page reads (§8.5 O45). The page is not shown run, and was dropped at turns 62 and 72.

```text
page title:   ReTraceRx — evaluation
title:        ReTraceRx — evaluation
lead:         On novel (Stratum-A) recovery, every system sits at the retrieval ceiling — they are statistically indistinguishable. The grounded agent's contribution is not better recovery but faithful, verifiable citations and calibrated abstention.

section 1:    1 · Recovery is retrieval-bound (Stratum-A, plus_true)
  system labels:  grounded agent · ungrounded LLM · graph-RAG (B4) · KGE (RotatE) · mock (chance)
  caption:    Bars = Stratum-A MRR; whiskers = 95% bootstrap CI (2,000 resamples, seed 20260727). Overlapping CIs across systems = no separation on novel recovery.
  caption:    Reachability ceiling (max achievable recall): <split> <value> · …
  expander:   Recovery matrix (per-cell)
  subheader:  Agent − baseline ΔMRR (paired, Stratum-A)
  caption:    CIs that cross 0 ⇒ indistinguishable. The few that exclude 0 are degenerate near-zero deltas (|ΔMRR| ≈ 0.0002), not a meaningful recovery advantage.

section 2:    2 · Faithfulness gap — the headline
  caption:    Grounded whiskers = 95% CI. Ungrounded = 1.0 by construction (no graph → no citable path). Every grounded citation that IS made verifies: citation_failure = 0 across all splits (the ~0.25 is declined/`unsupported` picks — calibration, not fabrication).
  expander:   Unfaithful breakdown (counts)

section 3:    3 · Calibration & abstention
  caption:    Monotone: higher stated confidence ⇒ higher faithfulness. AUROC(confidence→faithful) ≈ 0.99 on every split.
  text:       Abstention — the agent declines rather than invent:
  text:       Confident invention: 0 on all splits.

if no table:  No d4 per-query tables found under <repo>/artifacts/d4_harness.
```

### A6 — The report: abstract, limitations, closing note, and the note under the references (turns 65, 67, 73)

Four passages of `ReTraceRx_Report.md`, cut by script from a transcription of the file and of its
edits. The rest of the report is mapped in §5.2.

**(a) Section 1, the abstract** — as written at turn 65; no later edit of the chat touches it.

````text
## 1. Abstract

ReTraceRx is a self-hosted, faithfulness-constrained Graph-RAG drug-repurposing co-pilot built on a rigorously leakage-controlled biomedical knowledge graph. Its defensible contribution is **not** beating baselines on recovery of novel drug–disease indications — that signal is structurally near-zero for *every* system at 2-hop retrieval, and we report it as such. The contribution is four-fold: (1) a provenance-tracked data foundation that **measures its own 94.5% circularity** and removes the entire drug–disease relation to prevent leakage; (2) a grounded agent that **eliminates fabricated citations — 0 across ~7,300 picks** — against an ungrounded LLM baseline whose pick-level hallucination is 1.0 by construction; (3) **calibrated abstention**, in which the agent declines rather than invents (confident-invention = 0; confidence separates faithful from unfaithful picks at AUROC ≈ 0.99); and (4) a precise, reproducible diagnosis of *why* 2-hop retrieval is blind to novel repurposing, which scopes 3-hop retrieval as the concrete next lever. Throughout, every low number is presented with its cause and its ceiling named. Rigour and self-awareness are the result.
````

**(b) Section 11, limitations and future work** — as written at turn 65; no later edit of the
chat touches it. The wording on 3-hop retrieval offered at turn 91 (App. E46) was not applied.

````text
## 11. Limitations & future work

- **The 2-hop Stratum-A ceiling is the binding limitation.** Novel (graph-independent) candidates lack a shared disease-gene by definition and are therefore unreachable by the "disease → gene → drug" metapath. This is why Stratum-A recovery is ~0 for every system, and it is a property of the retrieval depth, not of any ranker.
- **3-hop retrieval is the scoped lever.** Extending the metapath by one hop (e.g. disease → gene → pathway/gene → drug) is the concrete next step expected to move novel recovery off zero; it is the primary open item and the reason the recovery result is framed as a diagnosis rather than a verdict.
- **Deferred stretches.** Blinded mechanistic-plausibility scoring, task-specific fine-tuning, a quantization/serving throughput benchmark, and property-tool integrations (e.g. a molecular-property model) are scoped but out of this iteration.
- **Coverage and circularity boundaries.** The ~49% disease-coverage ceiling and the 94.5% circularity of the evaluable set bound what any 2-hop system on this graph can be asked to do; both are measured and reported rather than hidden.
- **Discrimination caveat.** The repoDB negative-count provenance for two splits is a documented open verification item; those AUROC denominators are provisional pending reconciliation.

These are not apologies but a research roadmap: the faithfulness and calibration machinery is complete and reusable, and 3-hop retrieval is the single change most likely to convert the honest negative recovery result into a positive one.
````

**(c) The closing note** — its final form in this chat, edit RE4 of turn 67.

````text
*Numbers in this report are drawn from the frozen Phase A–D artifacts (`c3_faithfulness_*`, `c8_calibration_*`, `paired_summary.csv`, `d3_metrics_*`, `d5b_discrimination_*`, `d7_percell_ci.csv`, `d7_paired_*`) and the phase status records. Recovery cells carry 95% bootstrap CIs (2,000 resamples, seed 20260727); the discrimination AUROC/AUPRC carry 95% CIs from `d5b_discrimination_<split>.json`. The only provisional element is the random/drug_cold negative-count provenance (a documented open verification item), which does not affect the qualitative "at chance" conclusion.*
````

**(d) The note under the reference list** — part of edit RE6 of turn 73.

````text
*The following references are cited in the report and should be finalised against their sources before submission — author lists and version identifiers were not fully verified: the survey of abstention in large language models (arXiv:2407.18418, 2024); the benchmark on data leakage in biomedical KGE link prediction (bioRxiv 2025, https://doi.org/10.1101/2025.01.23.634511); the KGE toolkit PyKEEN (Ali et al., 2021); the base reasoner Qwen3.5-9B (cite the exact model card/technical report for the deployed version — a distinct "Qwen3.5" report was not confirmed); and the founding KGE method TransE (Bordes et al., 2013).*
````

### A7 — The README: run order and deployment (turn 79)

Two sections of `README.md` as written at turn 79, cut by script from a transcription of the
file: the order of the phases with the two session preambles, and the commands of Phase E.

`````text
## Reproduce the pipeline (run-order)

**Dependency spine (two non-obvious orderings): `A → D1/D2 → B → C → D3–D8 → E`.** The KGE model is trained *before* B because the B4 ranker calls it as `score_pair`; the D6 ablation matrix is *completed after* C because the grounded/ungrounded columns come from the agent.

Session preamble depends on the phase:

```bash
# Phases A–D (data/eval)
export PATH="$HOME/.local/bin:$PATH"
source .venv-data/bin/activate && source scripts/okg_env.sh
export PYTHONPATH="$PWD/scripts"
docker start retracerx-neo4j && source scripts/neo4j_env.sh

# Phase E (serving/demo) — serve_env.sh brings up Neo4j + vLLM and exports NEO4J_*, VLLM_*
export PATH="$HOME/.local/bin:$PATH"
source .venv-serve/bin/activate && source scripts/okg_env.sh
source scripts/serve_env.sh
export PYTHONPATH="$PWD/scripts"
```

| Phase | Entry points | Produces | Status |
|---|---|---|---|
| **A** Data foundations | `a1…a8_*.py`, `a3_import.sh` | filtered OptimusKG-2.0 in Neo4j; `kge_triples.tsv`; frozen `data/holdout/`; reachable whitelist (1,565); crosswalks | ✅ |
| **D1/D2** KGE data + train | `d1_assemble_kge_data.py`, `d2_train_kge.py` | per-split RotatE (`artifacts/kge_rotate_*`), `d1_meta.json` | ✅ |
| **B** Graph-RAG retrieval | `b1…b7_*.py`, `neo4j_env.sh` | SapBERT/FAISS linker, 2-hop retriever, ranker, **contract v1.0**, `b6_tools` | ✅ |
| **C** Agent + faithfulness | `c0…c8_*.py`; vLLM | grounded agent + verifier, ungrounded/graph_rag rankers, `d4_perquery_*`, hallucination + calibration | ✅ *(C7 blinded plausibility deferred)* |
| **D** Complete the matrix | `d3…d8_*.py`, `d5b_*`, `d7_*` | `d3_metrics_*`, D5(b) discrimination, **D6 matrix**, D7 per-cell + paired CIs, D8 errors | ✅ |
| **E** Deploy + demo | `e0…e6_*`, `docker-compose.phaseE.yml` | preflight, 2-container stack, FastAPI, evidence-subgraph UI, demo picker | ✅ |

Everything upstream of E is frozen and reproducible from pinned inputs (seed **`20260727`**; gates such as the Phase-D KGE-data assembly check pass 4/4).

---

## Deploy & demo (Phase E)

From a shell with the **Phase-E preamble** sourced:

```bash
python scripts/e0_preflight.py          # input gate — verifies every consumed artifact + pin
bash   scripts/e1_up.sh                  # bring up Neo4j + vLLM; waits for readiness
python scripts/e1_healthcheck.py         # verify model id, deterministic guided JSON, APOC/filtered variant, GPU budget

# API + UI (host app; reaches the containers over localhost)
uvicorn e2_api:app --host 127.0.0.1 --port 8080          # FastAPI  → :8080
streamlit run e4_ui.py --server.port 8501                # explorer → :8501
python scripts/e2_smoke_api.py                           # optional smoke test

# pick strong demo diseases (grounded recovers a recognizable true drug, ungrounded misses)
python scripts/e6_pick_demos.py --split disease_cold --mode plus_true
```

Over SSH, forward the ports: `ssh -N -L 8080:localhost:8080 -L 8501:localhost:8501 <host>`.

The app has two faces: the **evidence-subgraph explorer** (disease → ranked candidates → cited paths as a subgraph beside the triples/sources, with disambiguation and abstention as first-class outcomes) and the **grounded-vs-ungrounded contrast**. `e5_dashboard.py` is an optional local eval viz; the evaluation deliverable is the written report, not a dashboard.

---
`````

### A8 — The wording of the two diagrams (turns 75, 77)

Listings from the two picture files: every label, with the arrows between the boxes written out.

**(a) `ReTraceRx_architecture.svg`** (turn 75), lane by lane.

```text
title:     ReTraceRx — system architecture
subtitle:  Faithfulness-constrained Graph-RAG drug-repurposing co-pilot · frozen artifacts flow left → right

lane A — Data foundations
  OptimusKG-2.0            190,531 nodes · 21.7M edges / 50 composite relations
  Leakage control          remove DRG–DIS label / 70,380 edges · provenance
  Neo4j graph              filtered · APOC / 2-hop metapath store
  Frozen holdouts          random · disease_cold · drug_cold / seed 20260727 · repoDB pos/neg
  RotatE (KGE)             per split · train-split / indications only
  arrows: OptimusKG-2.0 → Leakage control → Neo4j graph → Frozen holdouts ⇢ (dashed) RotatE

lane B — Graph-RAG retrieval
  SapBERT / FAISS linker   disease text → graph node / 3-layer · abstains if low-conf
  2-hop retriever          disease→gene→drug / 560 hubs blacklisted
  Ranker (B4)              uses score_pair
  Retrieval Contract v1.0  per candidate: path_id · triples / nl_evidence · sources (deterministic)
  arrows: linker → retriever → ranker → contract; Neo4j graph → retriever; RotatE ⇢ (dashed, labelled "score_pair tool") ranker

lane C — Agent & faithfulness   (core contribution)
  Grounded agent (LangGraph)   link → retrieve → reason / → verify → assemble / Qwen3.5-9B · FP16 · vLLM / greedy · seed 20260727 (deterministic)
  Faithfulness mechanism       Citations enum-constrained by / guided JSON decoding: / cited_path_ids ⊆ retrieved path_ids / fabrication impossible at decode time     [the highlighted amber block]
  Verifier                     defence-in-depth / re-derive path_id (shared) / sampled Neo4j undirected / edge re-check
  arrows: contract → agent (labelled "contract") → faithfulness mechanism → verifier

lane D — Evaluation
  Shared harness — one metric engine   pluggable rankers, identical holdout/strata: / agent · ungrounded · graph-RAG · KGE · mock
  Circularity-stratified matrix        Stratum A/B · plus_true / whitelist / bootstrap + paired 95% CIs
  Findings                             0 fabricated citations · abstain 2–6% / recovery ≈ chance (2-hop ceiling)
  arrows: agent → harness; verifier ⇢ (dashed) harness; harness → matrix → findings

lane E — Deployment & demo
  Two-container stack      Neo4j + vLLM (pinned digest) / single GPU · self-hosted
  Host application         evidence-subgraph explorer  ·  grounded-vs-ungrounded contrast / disambiguation panel · abstention as first-class outcome
  arrows: harness → two-container stack → host application

caption:   The amber block is the architectural centre of gravity: because the model may cite only path_ids present in the retrieved contract, and those paths are deterministically serialized from real graph edges, a citation cannot reference anything absent from the graph. Recovery is reported honestly (near-zero at 2-hop); the contribution is faithfulness + calibrated abstention.
```

**(b) `ReTraceRx_architecture_simple.svg`** (turn 77). The file of turn 87,
`ReTraceRx_architecture_simple_clean.svg`, is the same picture without the word `(simplified)` in
the title and without the footnote.

```text
title:     ReTraceRx — agent & tools (simplified)
subtitle:  Agent orchestrates retrieval tools over the graph, then every citation is enum-constrained and verified.

Disease query  →  Agent (LangGraph)
                    reasoner: Qwen3.5-9B · vLLM
                    link → retrieve → reason → verify → assemble

Agent  → ("calls")  Tools
                    • Entity linker — SapBERT/FAISS (disease → node)
                    • KG path-finder — 2-hop metapath (Neo4j Cypher)
                    • KGE scorer — per-split RotatE / PyKEEN
                      score_pair · 560 hubs blacklisted

Tools  → ("graph queries")  OptimusKG (Neo4j)
                    leakage-filtered graph · APOC
                    candidate whitelist: 1,565 reachable

OptimusKG  → ("evidence paths · scores · citations")  Agent

Agent  →  Faithfulness                                                  [the highlighted amber block]
                    citations enum-constrained:  cited_path_ids ⊆ retrieved
                    verifier re-checks each cited path exists in the graph
                    fabrication impossible at decode time; verifier = defence-in-depth

Faithfulness  →  Ranked candidates + mechanistic evidence paths
                    + faithfulness / calibrated abstention

      →  Evaluated vs repoDB gold set
                    Brown & Patel 2017 · 8,390 pos / 2,212 neg

footnote:  Deferred (not shown): TxGemma property tool (tox/ADMET) and 3-hop retrieval — see Limitations & future work.
```

---

## Appendix D — One-off commands

The chat gave its commands inside the replies, and they stay there (Appendix E). This table lists
them by reply and says which were seen to run. Rows are labelled d1 to d12. Commands that became
part of a script (the wait for the model server, for example) are described with the script in
§5.1 of Part 2.

| row | turn | commands | text in | ran? |
|---|---|---|---|---|
| d1 | 1–7 | The run lines of the gate, the set-up script and the start script. As first given they carry `phaseE/` paths (`python3 phaseE/scripts/e0_preflight.py`, `bash phaseE/e0_bootstrap.sh`, `bash phaseE/e1_up.sh`); from turn 5 the gate is `python scripts/e0_preflight.py`. Turn 5 also names four look-ups to paste if failures remain (`ls artifacts/`, `ls data/`, `ls data/holdout/splits/`, `cat scripts/c1_serve_vllm_fp16.sh`) | App. E1, E3, E4 | The gate: App. C1, C2. The set-up script: App. C3. `e1_up.sh`: once, failed (turn 16). The four look-ups are not shown run |
| d2 | 9–13 | Changing the environment: `deactivate`; `source .venv-serve/bin/activate`; `which python`; `exec bash -l` | App. E5–E7 | App. C4, C5 |
| d3 | 17 | The healthcheck on its own: `python scripts/e1_healthcheck.py`. To hand the containers to Compose: `docker compose -f scripts/docker-compose.phaseE.yml down`, or `docker rm -f retracerx-neo4j retracerx-vllm`, then `bash scripts/e1_up.sh`. A trace: `bash -x scripts/e1_up.sh 2>&1 \| tail -30` | App. E9 | The healthcheck: App. C6. The others are not shown run |
| d4 | 19 | `grep -iE 'api.?key' scripts/c1_serve_vllm_fp16.sh`; `docker inspect retracerx-vllm --format '{{json .Args}}'`; an `export` of `VLLM_API_KEY` by hand | App. E10 | The two look-ups: App. C7. The export was not needed after turn 21 |
| d5 | 23–25 | Bringing the stack up in a fresh shell: `docker start retracerx-vllm 2>/dev/null \|\| bash scripts/c1_serve_vllm_fp16.sh`, and a loop that waits for `/v1/models` with the key | App. E12, E13 | Not shown run. Taken into `serve_env.sh` at turn 27 |
| d6 | 29–31 | Finding the real definitions: one `grep` over `c2_agent.py` and `c6_ungrounded.py`; two `sed -n` ranges; two more `grep` calls | App. E15, E16 | App. C9, C10 |
| d7 | 29–43 | Starting the API (`uvicorn e2_api:app --host 127.0.0.1 --port 8080`); the smoke test; `curl` calls against `/health`, `/repurpose` and `/contract`; two checks of the shell; starting the explorer; the SSH port-forward | App. E15, E17–E22 | The smoke test: turn 36. The `curl` calls of turns 37 and 41: App. C12, C13. Those of turn 29 are not shown run |
| d8 | 47 | Three run lines of the picker | App. E24 | One ran (App. C15); which one is not shown |
| d9 | 53 | A `cypher-shell` query, through `docker exec`, for the names of nine disease ids | App. E27 | Not shown run |
| d10 | 55–57 | Six look-ups of results files (`python -m json.tool … \| head`, `head -8`, `find`) | App. E28, E29 | App. C16, C17 |
| d11 | 59–61 | Starting the dashboard; leaving a session (`Ctrl-b d`, `jobs`, `kill`, `pkill -f`, `docker stop retracerx-vllm retracerx-neo4j`) | App. E30, E31 | Not shown run |
| d12 | 62–66 | The user's own commands: `ls -la artifacts/d7_stats`; `cat` of the three files `d5b_discrimination_<split>.json`. The D7 script itself was run outside this chat | — | App. C18, C19 |
