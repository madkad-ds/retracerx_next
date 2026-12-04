# ReTraceRx — Conversation record: Phase E (deployment, demo and report) — Part 2 of 12: deliverables

Continues `RETRACERX_CHATDOC_E_Deploy_Demo_Report_1_RECORD.md` (§0–§4). The rules this record
follows, the evidence tags and the jargon are set out at the top and in §0 of Part 1. In brief:
**[V]** = visible in the chat transcript · **[I]** = the documenter's own inference or observation ·
**[U]** = not recoverable from the transcript. *App.* references point into Parts 6–12.

---

## 5. Deliverables

### 5.1 Scripts and generated files

The scripts are **not reprinted** in this record; the repository is their source. On the box all
live under `scripts/` (the user's decision of turn 2); in the assistant's sandbox they stayed in a
tree `phaseE/scripts/`, `phaseE/serving/` to the end, and were copied from there for the user.

**How they were tested before hand-over.** In the sandbox each file was compiled (`py_compile`),
or parsed (`bash -n`, a YAML parse). None was run against a database, a model server or the
project's data. Where the reply reports a test of logic, it was run on **copies** of functions
typed into a test script, on made-up data (turns 43, 47, 59), or on a stand-in for a file of the
box typed by the assistant (turns 5, 21, 27). Outputs of these sandbox runs are not in the
transcript; the replies' one-line summaries are (§12.2).

**How edits reached the box.** Unlike in Phase D, the assistant edited its own copy and handed
the whole file over again; the user replaced the file.

| file | role | written | edited | ran on the box? |
|---|---|---|---|---|
| `e0_config.py` | One place for the pins, paths, ports and seeds of Phase E; from turn 5 also finds the model server's image, key and served name in the Phase C serve script. | 1 | 5 (3 edits), 19, 21, 33 | Yes **[V]**, as an import of the gate and the healthcheck (App. C2, C8). Its own print-out (`python scripts/e0_config.py`) is not shown run. |
| `e0_preflight.py` | The input gate of E0: are the files of Phases A to D in place, is the GPU large enough, are the tools on the path. | 1 | 5 (1 edit), 7 (3 edits) | Yes **[V]**: first run (App. C1), second run (App. C2). The run after the edits of turn 7 is not pasted (§8.5 O9). |
| `e0_bootstrap.sh` | Builds the second Python environment `.venv-serve` from the Phase C lock file plus the serving packages, with the PyTorch version held. | 1 | 5 (a comment line) | Yes **[V]**: its last two lines (App. C3). |
| `docker-compose.phaseE.yml` | Describes the two containers, database and model server. | 1 | 5 (2 edits) | **No.** Never brought up (§8.1 F4). |
| `e1_up.sh` | Starts the two containers through Compose, waits for both, checks APOC and the filtered variant, runs the healthcheck. | 1 | 5 (4 edits) | Ran once and failed with a docker usage message (turn 16); nothing of its output is pasted (§8.1 F4). |
| `e1_healthcheck.py` | Checks the running stack: model served, guided JSON, repeatability, database, APOC, filtered variant, GPU memory. | 1 | 19, 21 | Yes **[V]**: first form, 2 hard failures (App. C6); final form, healthy (App. C8). No run of the turn-19 form is pasted. |
| `serve_env.sh` | The session script of Phase E, to be sourced: database up, model-server settings exported, model server started and waited for. | 27 | — | Presumably **[I]**: it is a line of the preamble the user was given again at turn 35, and the API answered at turn 36; none of its output is pasted. |
| `e2_api.py` | The web API in front of the agent and the baseline. | 29 | 33 (rewritten), 41 (3 edits) | Yes **[V]**: the turn-33 form (smoke test, turn 36; a response, App. C12); the turn-41 form (App. C13), which the explorer and the picker then used. |
| `e2_smoke_api.py` | Four calls against a running API. | 29 | 33 (rewritten) | Yes **[V]**: its last line only (turn 36). |
| `e4_ui.py` | The browser explorer: one disease, ranked candidates, evidence as a graph and as text, the baseline for contrast. | 43 | 45 (3 edits), 49 (3 edits), 51 (1 edit) | Yes, by the user's account: the turn-43 form (App. C14); the turn-45 form (turn 48). The forms of turns 49 and 51 are not reported on (§8.5 O39). |
| `e6_pick_demos.py` | Ranks holdout diseases by how well they would serve in a demo. | 47 | 53 (3 edits) | Yes **[V]**: the turn-47 form, its closing table (App. C15). The turn-53 form is not shown run. |
| `e5_dashboard.py` | A second browser page with charts of the stored evaluation results. | 59 | — | **Not shown run.** Set aside at turn 62, dropped at turn 72 (§7.1 DE16). |

#### `e0_config.py` (final form, turn 33)

| item | value |
|---|---|
| Repository root | The variable `RETRACERX_REPO`, else one folder above the file's own (turn 5; as first written, two above) |
| Model | `REASONER_MODEL_REPO` = `Qwen/Qwen3.5-9B`; `REASONER_BACKEND` = `vllm`; `DTYPE` = `float16`; `MAX_MODEL_LEN` = 8192; `SPLIT_SEED` = 20260727; `TEMPERATURE` = 0.0 |
| GPU thresholds | `GPU_TOTAL_MIN_MIB` = 22000; `WEIGHTS_RESIDENT_GB` = 18.1; `KV_HEADROOM_MIN_GB` = 3.0 |
| Ports | model server 8000 · Bolt 7687 · database browser 7474 · API 8080 · explorer 8501 |
| Database | container `retracerx-neo4j`; address, user, password and database from `NEO4J_URI`, `NEO4J_USER`, `NEO4J_PASS`, `NEO4J_DB`, else `bolt://localhost:7687`, `neo4j`, `retracerx`, `neo4j`; `NEO4J_LEAKAGE_PROBE_LABEL` = `DRG_DIS__INDICATION` |
| Splits | `SPLITS` = random, disease_cold, drug_cold; `HEADLINE_SPLIT` = `disease_cold` (added at turn 33); `WHITELIST_REACHABLE_N` = 1565 |
| Paths of earlier phases | the contract and its schema under `docs/`; `scripts/b5_serialize.py`, `scripts/b6_tools.py`, `scripts/neo4j_env.sh`; `data/holdout/candidate_whitelist_reachable.csv`; per split `artifacts/kge_rotate_<split>/trained_model.pkl`, `artifacts/kge_data/<split>/d1_meta.json`, `data/holdout/splits/<split>_holdout_positives.csv` |
| Serve script | `FP16_SERVE_SH` = `scripts/c1_serve_vllm_fp16.sh`; three places where a `vllm.env` may lie (`scripts/`, the root, `phaseC/stretch/S1_serving/`) |
| `resolve_vllm_image()` | The first text of the form `vllm/vllm-openai@sha256:` plus 64 hex characters, looked for in each `vllm.env` that exists, then in the serve script (turn 5) |
| `resolve_vllm_api_key()` | `VLLM_API_KEY` of the environment first; else three patterns tried on the serve script and then on each `vllm.env`: an `--api-key` argument; the default inside `${VLLM_API_KEY:-…}`; a literal `VLLM_API_KEY=…`. A value that begins with `$` is passed over (turns 19, 21) |
| `resolve_served_model_name()` | `VLLM_SERVED_MODEL_NAME` of the environment; else the word after `--served-model-name` in the serve script; else `reasoner` (turn 21) |
| Results files read later | `artifacts/d7_stats/d7_percell_ci.csv`; `data/phaseC/paired/paired_summary.csv`; `data/phaseC/c3_faithfulness_<split>_plus_true.json`; `data/phaseC/c8/c8_calibration_<split>.json` |
| Outputs | `data/phaseE/`; `e0_preflight.json` and `e1_healthcheck.json` in it; the environment `.venv-serve` |
| Run as a script | Prints the root, model, limits, ports, database address, and the image with the file it was found in |

#### `e0_preflight.py` (final form, turn 7)

Uses the standard library only, so it runs before `.venv-serve` exists. It loads no model and
opens no pickle file: existence and shape only. Prints one line per check, `[PASS]`, `[FAIL]` or
`[WARN]`, then `E0 GATE: OPEN ✅` or `E0 GATE: BLOCKED ❌` with the counts and the path of its
report. Exit status 0 only without a HARD failure.

| group | checks | level |
|---|---|---|
| 1 Contract | both files exist; the text holds `1.0` and one of `contract_version`, `contract version` | HARD |
| 2 Shared code | `b5_serialize.py` defines `compute_path_id`; `b6_tools.py` defines `link_entity`, `retrieve_candidates`, `score_pair`, `link_and_retrieve` | HARD |
| 3 Whitelist | has a column `inchi_key`; has 1,565 rows | HARD |
| 4 Per split | model file, meta file, holdout positives exist | HARD |
| 5 Database | `neo4j_env.sh`, `neo4j/plugins`, `neo4j/data` exist | HARD |
| 5 APOC (turn 7) | If the container runs: `RETURN apoc.version()` through `cypher-shell` in the container must answer (HARD). If it does not run: a jar with `apoc` in its name anywhere under the plugins folder (HARD if found; if none, a SOFT failure) | see left |
| 6 Model server | the serve script exists; a digest-pinned image is found by the resolver | HARD |
| 7 GPU | `nvidia-smi` present; largest card at least 22,000 MiB | HARD |
| 8 Results files (turn 7) | `d7_percell_ci.csv` looked for in five places (`artifacts/d7_stats/`, `data/phaseD/`, `data/phaseC/`, `artifacts/`, `data/phaseC/paired/`): found → pass; not found but `paired_summary.csv` there → SOFT failure; neither → HARD. `paired_summary.csv`; the C3 and C8 files of each split | HARD except as said |
| 9 Tools | `docker` on the path (HARD); `uv` on the path (SOFT); each of the five ports free (SOFT) | see left |

Report: `data/phaseE/e0_preflight.json` with `gate_open`, `n_checks`, `hard_failures`,
`soft_warnings`, `checks`.

#### `e0_bootstrap.sh` (turn 1)

Stops if `uv` or `requirements-phaseC.lock` is missing. Makes `.venv-serve`; installs the lock
file; writes the lock file's `torch==` line to a temporary constraint file; installs `fastapi`,
`uvicorn[standard]`, `streamlit`, `pyvis`, `neo4j`, `openai>=1.0`, `pydantic>=2`, `jsonschema`,
`httpx` under that constraint; stops with `ERROR: torch pin moved!` if the installed PyTorch
line differs afterwards; writes `requirements-serve.lock`. The serving packages themselves carry
no version (only two have a lower bound).

#### `docker-compose.phaseE.yml` and `e1_up.sh` (final forms, turn 5) — never used successfully

| item | value |
|---|---|
| Service `neo4j` | image `neo4j:5-community`; container name `retracerx-neo4j`; ports 7687 and 7474; `NEO4J_AUTH=neo4j/retracerx`; the host folders `neo4j/data`, `neo4j/plugins`, `neo4j/import` bound in; a health test `RETURN 1` every 10 s, 30 tries |
| Service `vllm` | image `${VLLM_IMAGE}`; container name `retracerx-vllm`; port 8000; command `--model Qwen/Qwen3.5-9B --dtype float16 --max-model-len 8192 --seed 20260727`; one GPU reserved, for this service only; a health test on `/v1/models` every 15 s, 40 tries. **No served name, no key, no GPU-memory share** — the running container of Phase C has all three (§8.5 O4) |
| `e1_up.sh`, step 1 | Makes the user the owner of `neo4j/plugins` and `neo4j/import` (with `sudo`); never of `neo4j/data` |
| step 2 | Finds the image (a `vllm.env` in two places, then the serve script), exports `VLLM_IMAGE`, runs `docker compose -f scripts/docker-compose.phaseE.yml up -d neo4j vllm` |
| step 3 | Waits for Bolt (60 tries, 2 s apart); asks `apoc.version()`; counts edges of type `DRG_DIS__INDICATION` and stops unless the count is 0 |
| step 4 | Waits for the model server's `/v1/models` (120 tries, 5 s apart) with `curl` — without a key |
| step 5 | Runs `e1_healthcheck.py`; prints a hint for starting the host application that names `api.main:app` and `ui/app.py` — files this chat never wrote |

#### `e1_healthcheck.py` (final form, turn 21)

Prints one line per check, then `E1 HEALTH: OK ✅` or `E1 HEALTH: UNHEALTHY ❌` with the counts and
the path of `data/phaseE/e1_healthcheck.json` (`healthy`, `n_checks`, `hard_failures`,
`soft_warnings`, `checks`). The key goes out as a bearer header on every call.

| check | what passes | level |
|---|---|---|
| vLLM auth key resolved | a key was found (the line names the file) | SOFT |
| vLLM /v1/models reachable; serves a model | the call answers and lists at least one model | HARD |
| vLLM serves pinned model | `Qwen/Qwen3.5-9B` is in an entry's id or `root`; if not, the first id is taken as served and a second line `underlying repo confirmed == pinned` fails at SOFT | HARD / SOFT |
| guided JSON parses | the probe (App. A1), sent under the served name, returns text that parses as JSON | HARD |
| no 'Thinking Process:' preamble | that phrase is not in the text | HARD |
| determinism (byte-identical replay) | two calls return the same text | HARD |
| Neo4j Bolt reachable; APOC loaded | `RETURN 1`; `apoc.version()` | HARD |
| filtered variant (leakage == 0) | no edge of type `DRG_DIS__INDICATION` | HARD |
| GPU total is 24 GB-class | at least 22,000 MiB | HARD |
| weights resident ~ 18 GB (FP16, no quant) | at least 14.0 GB of GPU memory in use | SOFT |
| KV-cache headroom | at least 3.0 GB free | HARD |

#### `serve_env.sh` (turn 27)

To be sourced, not run. It sets no stop-on-error option: "a failing check must not kill the
user's shell."

| step | what it does |
|---|---|
| 1 | Sources `neo4j_env.sh` of Phase B (database up, Bolt waited for, `NEO4J_*` exported, APOC and variant pinged) |
| 2 | Exports `REASONER_BACKEND=vllm`, `VLLM_BASE=http://localhost:8000/v1`, `VLLM_SERVED_MODEL_NAME` (environment, else read from the serve script, else `reasoner`), `VLLM_API_KEY` (environment, else the default read from the serve script, else `retracerx-local`) |
| 3 | If the model server answers `/models` with the key: says so. Else `docker start retracerx-vllm` — or, if no such container exists, a message to run the serve script in another shell — and up to 60 tries 2 s apart |
| 4 | Prints `[serve_env] ready — …` with the four settings — also after a time-out (§8.5 O19) |

#### `e2_api.py` (final form, turn 41)

Started with `uvicorn e2_api:app --host 127.0.0.1 --port 8080` from a shell whose `PYTHONPATH`
holds `scripts/`. It imports `b6_tools`, `run_agent` and the two baseline functions at start.

| item | value |
|---|---|
| `GET /health` | `ok`, `backend`, `model`, `warnings` |
| `POST /link` | body: `disease_text` → the linker's block for it (`link_entity`) |
| `POST /contract` (turn 41) | body as for `/repurpose` → the retrieval result for the disease, `retrieve_candidates(id, split=…)`; the explorer uses it to turn cited path ids into paths. 400 without text or id; 422 if the text does not link |
| `POST /repurpose` | body fields and defaults: `disease_text`, `disease_graph_id` (one of the two), `split` = `disease_cold`, `mode` = `whitelist`, `grounded` = true, `ungrounded_variant` = `free` (or `pool`), `n` = 10, `top_k` = none |
| — without an id | Links the text once. If the linker returns no node: answers `needs_disambiguation` with the linker's block, and stops there |
| — dispatch | grounded → `run_agent(disease_graph_id, split, mode)`; baseline `pool` → `run_ungrounded_pool(id, split, mode, top_k)`; baseline `free` → `run_ungrounded(id, n)` |
| — added to the answer | `_meta` (grounded, mode, split, the id, seconds taken; the linker's block if the API linked); for a grounded ranking, a `drug_name` per pick from the whitelist file, else the id (turn 41) |
| Errors | 400 for an unknown mode or split or a missing disease; 504 after the time limit; 500 otherwise |
| Settings from the environment | `RETRACERX_REQUEST_TIMEOUT_S` (180); `RETRACERX_WARM` (on); `RETRACERX_WARM_GRAPH_ID` (`MONDO_0005148`); `RETRACERX_WARM_TIMEOUT_S` (120; read, no longer used) |
| At start | Notes the backend and the served name; warns if the backend is not `vllm` or no key is set; one warm-up call of the agent for the warm-up disease on `disease_cold` in mode `plus_true` |
| Copies | Every result is deep-copied before it is changed or returned |

#### `e2_smoke_api.py` (final form, turn 33)

Options `--base` (`http://localhost:8080`), `--disease` (`type 2 diabetes`), `--mode`. Four
checks: `/health` says ok; `/link` returns a block with `graph_id` or `alternatives`; the grounded
call returns a disambiguation request, an abstention, or a non-empty ranking whose first entry
has at least two of six expected fields; the baseline call returns picks. Last line `SMOKE OK ✅`
or `SMOKE FAILED ❌` with the count.

#### `e4_ui.py` (final form, turn 51)

Started with `streamlit run e4_ui.py --server.port 8501`. It talks to the API only — "never
imports the agent". The texts a viewer reads are in App. A3.

| item | value |
|---|---|
| API address | `RETRACERX_API_BASE`, else `http://localhost:8080` |
| Calls, each cached for the session | `/link` with the typed text; `/contract` with id and split; `/repurpose` with id, split, grounded and the baseline variant. **No `mode` is sent**, so every result is of mode `whitelist` (§8.5 O38) |
| Top row | A text field (default `type 2 diabetes`), a selector of the split (disease_cold first), a button |
| No confident link | Up to eight alternatives as buttons |
| Per candidate | Rank, name, confidence; one of three badges (App. A3); number of cited paths; `support_count` and `score` from the contract; an expander `Evidence`, open for the first candidate |
| Inside the expander | Left: a pyvis graph of the cited paths, nodes coloured by kind (disease, gene, drug, other), edges labelled with the part of the relation's name after `__`, in lower case. Right: per path the evidence sentence, the triples, the sources. Cited ids that the contract does not hold are listed as unresolved |
| Graph page | Built once per set of cited path ids (cached); the drawing library comes from a CDN (turn 49); shown with `st.iframe`, or with the older call if the installed Streamlit has none (turn 45) |
| Below | A switch for the baseline: the names the model proposed, and up to 15 picks, each with `0 citations` |

#### `e6_pick_demos.py` (final form, turn 53)

| item | value |
|---|---|
| Options | `--split` (default `disease_cold`); `--mode` (default `plus_true`; or `whitelist`); `--base`; `--top-k` (10); `--max` (a cap on diseases); `--positives` (another file); `--no-ungrounded` |
| Input | The split's holdout positives; the disease and drug columns are found by name |
| Per disease | One grounded call to the API with the id, split and mode; unless switched off or abstained, one call of the free baseline |
| Measures | `grounded_rank` (place of the first pick that is a held-out true drug); `verified`; `confidence`; `ungrounded_hit`; `recognizable`; `demo_score` (App. A4) |
| Disease names (turn 53) | One database query for all ids; the first non-empty of six property names, else the id |
| Output | `data/phaseE/e6_demo_candidates_<split>_<mode>.csv` (columns `disease_graph_id`, `disease_name`, `drug_name`, `grounded_rank`, `verified`, `confidence`, `ungrounded_hit`, `recognizable`, `demo_score`, `n_ranked`, `abstain`, `note`, `error`); the ten best printed |

#### `e5_dashboard.py` (turn 59) — written, then dropped

Would be started with `streamlit run e5_dashboard.py --server.port 8502`. Reads only files:
the five per-query tables `artifacts/d4_harness/d4_perquery_<ranker>_plus_true.csv`, the D3
metrics, the C3 and C8 files, `paired_summary.csv`. Three sections: recovery on Stratum A with
intervals **it computes itself** (2,000 re-samples, seed 20260727) and the paired differences
from the file; the faithfulness gap; calibration and abstention. Its fixed texts are in
App. A5; several state results as fact whatever the files hold (§8.5 O45).

#### Files the scripts generate

| file | from | contents |
|---|---|---|
| `data/phaseE/e0_preflight.json` | gate | the report of the last run |
| `/home/ec2-user/data/phaseE/e0_preflight.json` | gate, first run | **outside the repository**, written while the root was resolved one level too high (§8.5 O5) |
| `.venv-serve/`, `requirements-serve.lock` | set-up script | the serving environment and its frozen package list. The lock file is not shown |
| `data/phaseE/e1_healthcheck.json` | healthcheck | the report of the last run |
| `data/phaseE/e6_demo_candidates_<split>_<mode>.csv` | picker | one row per disease probed. Not shown; its printed table is App. C15 |

#### What each edit changed

| turn | file | change | why |
|---|---|---|---|
| 5 | config | The root is one folder up, not two | §8.1 F1 |
| 5 | config | The Phase C serving folder is given up: the serve script is expected in `scripts/`; `vllm.env` is looked for in three places; new `resolve_vllm_image()` | The flat layout; no `vllm.env` known |
| 5 | config | The print-out shows the image and where it was found | follows from the above |
| 5 | gate | The model-server group: the serve script exists; one line for the pinned image through the resolver. The check for a `vllm.env` file is gone | same |
| 5 | compose | Host folders one level up instead of two; the header says to start through `e1_up.sh` and gives a manual form | The file now lives in `scripts/` |
| 5 | `e1_up.sh` | Paths under `scripts/`; the image found by a loop and exported; `docker compose` without `--env-file`; header and healthcheck path | same |
| 5 | set-up script | The run line in the header | same |
| 7 | gate | APOC: a live call when the container runs, a search for a jar at any depth and in any letter case when it does not | §8.1 F2 |
| 7 | gate | The per-cell file is looked for in five places and its absence only warns when `paired_summary.csv` exists | §8.1 F3; the user's remark of turn 6 |
| 7 | gate | Message for a port in use: likely the Phase C containers, "fine for E1" | The three warnings of both runs |
| 19 | config | `VLLM_API_KEY` and `resolve_vllm_api_key()` with two patterns | §8.1 F5, first round |
| 19 | healthcheck | The key is sent on every call; a first line says where it was found | same |
| 21 | config | A third pattern for the `${VAR:-default}` form; `resolve_served_model_name()` | §8.1 F5, second round |
| 21 | healthcheck | The served name is read from `/v1/models` and used in every call; the pinned-model test looks at id and `root` | same |
| 33 | config | `HEADLINE_SPLIT` | The API's default split |
| 33 | API | Rewritten: `/link`; link once, then dispatch on the real call shapes; request fields `disease_graph_id`, `split`, `ungrounded_variant`, `n`, `top_k`; warm-up by id | The definitions pasted at turns 30 and 32 (§8.3) |
| 33 | smoke test | Rewritten: a `/link` check; the disambiguation answer accepted; field names of the real results | same |
| 41 | API | `drug_name` added to grounded picks from the whitelist file; `/contract` | The real response holds ids only (App. C12) |
| 45 | explorer | The graph is shown through `st.iframe` when it exists; the old import is made only when needed | §8.1 F6 |
| 49 | explorer | The drawing library from a CDN; the graph page cached; one selector for the evidence in place of an expander per candidate | §8.1 F7 |
| 51 | explorer | An expander per candidate again, keeping CDN and cache | The user, turn 50 |
| 53 | picker | Disease names looked up in the database; added to the file and to the printed lines | The user, turn 52 |

### 5.2 Documents produced

Not reprinted (owner's decision of 2026-11-18, header of Part 1). All were written into the
sandbox's output folder and handed over as files. **No Phase E status document was written**,
though the chat twice speaks of one (§8.5 O20). Nothing shows a commit.

| document | turn | edited | what it is |
|---|---|---|---|
| `ReTraceRx_Report.md` | 65 | 67 (4 edits), 73 (2), 75 (1) | The written report, twelve sections and, from turn 73, a reference list. About 22 KB as first written. From turn 80 the user changes it alone: "do not make any changes in the md document provided". |
| `ReTraceRx_architecture.svg` | 75 | — | A diagram in five lanes, A to E. Its wording: App. A8. |
| `ReTraceRx_architecture_simple.svg` | 77 | — | A smaller diagram: query, agent, tools, graph, faithfulness, output. App. A8. |
| `ReTraceRx_architecture_simple_clean.svg` | 87 | — | The simple diagram without the word `(simplified)` and without its footnote, made by a script from the file of turn 77 — under a new name (§8.5 O63). |
| `README.md` | 79 | — | The repository's front page. About 12 KB. |

The three pictures were turned into images in the sandbox and looked at by the assistant
(turns 75, 77, 87); what it saw is given as "It renders cleanly."

#### The report, section by section

The title is "ReTraceRx: A Faithfulness-Constrained, Self-Hosted Graph-RAG Co-Pilot for Drug
Repurposing". The edits are numbered RE1 to RE7 in this record. Decision content reprinted:
abstract, limitations, closing note and the note under the references (App. A6).

| § | title | what it says | figures it states | changed |
|---|---|---|---|---|
| 1 | Abstract | The contribution is not recovery of new indications but four things: a data foundation that measures its own circularity; no fabricated citations; abstention; a diagnosis of the 2-hop ceiling | 94.5%; 0 across ~7,300 picks; AUROC ≈ 0.99 | — (App. A6) |
| 2 | Problem statement & relevance | Why fabricated mechanisms rule a system out; three questions the project answers | none | — |
| 3 | Approach & architecture | A "five-stage pipeline" (six names follow); five numbered parts; the faithfulness mechanism | ~190,531 nodes, ~21.7M edges, 50 relations; seed 20260727 | RE7: the picture is embedded |
| 4 | Related work & novelty | Four systems named (CLADD, K-Paths, ESCARGOT, TxGNN); five differences | none | — |
| 5 | Data foundations (Phase A) | The graph; the gold set; the removal of the drug–disease relation; three holdouts; circularity; coverage | 8,390 / 2,212; 3,943 / 1,425; 1,565; 70,380 edges; 94.5%; ~217; ~49% | — |
| 6 | Retrieval (Phase B) | Linker in three layers; 2-hop retriever; why Stratum A cannot be pooled | 83,347 surfaces; 560 hubs; pool recall ≈ 0.20–0.25; Stratum-A pool recall 0.0 | — |
| 7 | Agent & faithfulness (Phase C) | The agent's five steps; the verifier; a faithfulness table; a calibration table; a caveat on calibration | disease_cold 0.2465 [0.2062, 0.2887], gap 0.7535; the other splits as a band; ~7,300; abstention 2–6%; three rows of calibration figures | — |
| 8 | Baseline & evaluation (Phase D) | One metric engine; recovery on Stratum A; paired differences (seven rows); discrimination against negatives; kinds of error | see §6.7 of this record | RE1 (recovery table of 13 cells with intervals), RE2 (exact AUROC figures), RE3 (one sentence) |
| 9 | Implementation & reproducibility | Five points: pins, gates, harness, determinism, deployment | seeds 20260727 and 42; "4/4" | — |
| 10 | Deployment & demo (Phase E) | Two containers and a host application with "two faces"; the walkthrough | none | RE5: the dashboard bullet removed, the walkthrough reworded |
| 11 | Limitations & future work | Five limitations | ~49%; 94.5% | — (App. A6) |
| 12 | Conclusion | One paragraph | none | — |
| — | closing note | Where the numbers come from | — | RE4 (App. A6) |
| — | References | 19 entries in alphabetical order; a note on five more that were "not fully verified" | — | RE6: added (note in App. A6) |

**What the edits did.**

| edit | turn | place | change |
|---|---|---|---|
| RE1 | 67 | section 8 | The table of point values (one row per split; two cells of drug_cold point to `paired_summary.csv` in place of a value) becomes a table of systems by splits, each cell with an interval; a mock row with one cell; exact Hits@10 for the KGE and the agent |
| RE2 | 67 | section 8 | The discrimination paragraph gets the six AUROC values with intervals and the sentence that every one of the six includes 0.5 (§8.5 O49) |
| RE3 | 67 | section 8 | A sentence in brackets: the per-cell intervals are in `d7_percell_ci.csv` |
| RE4 | 67 | closing note | Names the intervals' sources; one provisional element (the negatives' provenance). The first call for this edit carried no file path and was sent again |
| RE5 | 73 | section 10 | The third bullet (a results dashboard) removed; the walkthrough now ends by pointing to the report's section 8 |
| RE6 | 73 | end | The reference list |
| RE7 | 75 | section 3 | The sentence on an "accompanying figure" replaced by an image link to `ReTraceRx_architecture.svg` |

**Left in the report by these edits [I].** Its section 3 still names "a results dashboard" as
part of the host application; its section 9 still says "One-command deployment" (§8.5 O54). Its
section 11 keeps "3-hop retrieval is the scoped lever"; the wording found at turn 91 was offered
and not applied (§9 of this record).

#### The README, section by section

| section | what it holds |
|---|---|
| Title and framing | One paragraph and a framing line: recovery near zero at 2-hop, the gain is faithfulness, calibration and the diagnosis |
| Key results | Six rows with the file each comes from — among them "AUROC CIs all include 0.5" (§8.5 O49) |
| Architecture | Embeds `ReTraceRx_architecture_simple.svg`; links the detailed picture |
| Repository layout | "The repo is **flat**"; a tree of `scripts/` by phase prefix, with the Phase E files by name; `e5_dashboard.py` as "(optional) local eval viz — not a deliverable" |
| Requirements | Docker with Compose v2; a GPU of at least 24 GB ("developed on an L40S-class card"); Neo4j 5.26.x with APOC 5.26.28; the pinned vLLM image; Python 3.12, `uv`, the PyTorch pin; two environments |
| Setup | Three steps: the environments; the database; the model server |
| Reproduce the pipeline (run-order) | The order of phases, two session preambles, a table of six phases (App. A7) |
| Deploy & demo (Phase E) | A block of seven commands and a port-forward line (App. A7) |
| Where the results live | Six files with their content |
| Determinism & reproducibility | Three points |
| Limitations & roadmap | Three points |
| Data sources, licensing & attribution | A `NOTICE` file to be added; repoDB; the graph, "derived from PrimeKG"; the models and tools |
| Citation | One line |

#### Texts that are not files

| text | turn | where in this record |
|---|---|---|
| The session preamble of Phase E (six lines) | 27, again at 35 | App. A2 |
| The classification of the ten criteria | 63 | §7.4; App. E32 |
| Corrections to the user's related-work table; the missing threads; the verified references | 69, 71 | App. E35, E36 |
| How to group the report's sections into three parts, with the markdown for it | 81, 83, 85 | App. E41–E43 |
| A wording for the report's point on 3-hop retrieval | 91 | App. E46; §9 |
| The summary asked for at 50 words | 93 | App. E47 |
| How to leave a session, in four levels | 61 | App. E31 |

#### Documents the user supplied that the transcript does not show

| document | what the replies show of it |
|---|---|
| The how-to for Phase E (turn 0) | At least 118 lines; a section on E3 near lines 90–116. Steps named in the replies: E0 inputs and gate, E1 the stack, E2 the API, E3 launching the application, E4 the explorer, E5 the dashboard, "any E6+ wrap-up (packaging/README/demo script)". It holds a sketch of the API whose call shapes were not those of the code (turn 31), and a rule the reply quotes: "where a status record disagrees with this how-to, the record wins". By the reply of turn 1 it tells the reader to copy the image digest from `vllm.env` and to reuse the Phase C serve script. It does not hold the model server's key or served name (turn 21). The replies' talk of a 24 GB L4 card follows it **[I]**. |
| The table of criteria (turn 62) | Ten criteria, two marked with an asterisk; names and four targets as in §7.4 |
| The report skeleton (turn 64) | A thesis numbered §0 and sections 2 to 12; a run-order part; it names the four related systems; it holds Phase A counts and the Hits@10 figures "0.05/0.00/0.04" (turns 65, 67) |
| `d7_percell_ci.csv` (turn 66, presumably) | The 13 recovery cells of edit RE1 (§8.5 O56) |

### 5.3 Superseded within the chat — not reproduced as files

| superseded | replaced by |
|---|---|
| The folder layout `phaseE/scripts/`, `phaseE/serving/` (turn 1) | Everything under `scripts/` (user, turn 2; files adapted at turn 5) |
| The image taken from `phaseC/stretch/S1_serving/vllm.env` (turn 1) | Read out of the serve script (turn 5) |
| The gate's APOC check by file name; the per-cell file as a hard requirement (turn 1) | Turn 7 |
| The healthcheck without a key, comparing ids with the repository name (turn 1); the key resolver with two patterns (turn 19) | Turn 21 |
| Bringing the stack up with `e1_up.sh` and Compose (turn 1) | In practice: the containers of Phase C, kept up by `serve_env.sh` (turns 17, 27). The two files stay in the repository and in the README |
| The three-line preamble (turn 23); the five lines of turn 25 | The six lines of turn 27 (App. A2) |
| `e2_api.py` and its smoke test as first written, on guessed call shapes (turn 29) | The rewrite of turn 33 |
| The explorer with the drawing library inside every graph page (turns 43, 45) | CDN and cache (turn 49) |
| The explorer with one selector for the evidence (turn 49) | An expander per candidate (turn 51) |
| `e5_dashboard.py` (turn 59) | The written report (turns 62, 72). The file stays, named optional in the README |
| The report's section 8 with two cells left open and AUROC figures by reference (turn 65) | Edits RE1, RE2 (turn 67) |
| The report's section 10 with a dashboard (turn 65) | Edit RE5 (turn 73) |
| The answer that no document gives a reason for stopping at two hops (turn 89) | Turn 91 |
