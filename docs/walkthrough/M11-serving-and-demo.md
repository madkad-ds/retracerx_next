# M11 · Serving and demo (Phase E) — how the system is started, checked, and shown to a person

> **ReTraceRx walkthrough, module 11 of 12.** Prev: [M10 · The evaluation matrix](M10-evaluation-matrix.md) · Next: [M12 · Discrepancy register & extension map](M12-register-and-extensions.md)

<!-- register-addition:start -->

> **Added 4 December 2026.** This module has been compared with the reconciled register in [docs/reconciliation/](../reconciliation/REGISTER.md). 11 statements below carry a correction note directly underneath, and 9 further points are listed in the last section, "Corrections and additions from the reconciled register". The text written on 14 November 2026 is unchanged.

<!-- register-addition:end -->

## The short version

Phase E answers one question: how do you turn the pipeline from the earlier modules into something a person can open in a browser, type a disease into, and get an answer from?

The answer has three running pieces. Two of them are packaged services: a graph database that holds the knowledge graph, and a server that runs the language model. The third is a small application on the same machine that contains the agent from [M8](M08-agent-and-citations.md), exposes it over a web address, and draws the results. Around those pieces sit two sets of automatic checks: one that runs before anything is started and one that runs after.

The application code and both sets of checks are in the repo and read as correct. The single script that is supposed to start everything, [e1_up.sh](../../scripts/e1_up.sh), cannot finish as committed because it depends on a file that was never added to the repo. A working start-up sequence exists and is built from other scripts; section 8 gives it step by step. Nothing in this module could be run in the environment where it was re-checked (no graphics card, no database, no model server), so every statement about behaviour comes from reading the code and the two saved check reports in [data/phaseE/](../../data/phaseE/).

This phase has more unrecorded problems than any other. There is also no Phase E STATUS document, so the only descriptions of this phase are the code itself, the `README.md`, and section 10 of the report.

## Words used in this module

- **Container**: a packaged program that runs in its own sealed box on a machine, with its own copy of everything it needs. Docker is the tool that runs containers.
- **Image**: the frozen package a container is started from. A **digest** is the fingerprint of one exact image; asking for an image by digest guarantees you get the same bytes every time.
- **Neo4j**: the graph database that stores the knowledge graph (see [M5](M05-database-physically.md)). **Bolt** is the connection protocol programs use to query it. **APOC** is an add-on library of extra database procedures that the retrieval step needs.
- **vLLM**: an open-source server program that loads a language model onto a graphics card and answers requests sent to it over the network.
- **GPU**: graphics card. Language models run on its memory. **FP16** means the model's numbers are stored at 16-bit precision, which for this model takes about 18 GB of GPU memory.
- **Port**: a numbered door on a machine through which one program talks to another. **localhost** (also written 127.0.0.1) means "this same machine".
- **API**: a set of web addresses a program answers on, so that other programs can ask it to do things. Each address is an **endpoint**.
- **Virtual environment (venv)**: a private folder of Python packages for one purpose, so that different parts of a project cannot disturb each other's package versions. A **lockfile** lists the exact version of every package in one.
- **Preflight**: a set of checks run before starting anything, to confirm that every needed file and tool is present.
- **Hard check / soft check**: the project's two severities. A failed hard check blocks progress (the script exits with an error). A failed soft check only prints a warning.
- **Environment variable**: a named setting held by the terminal session, which programs started from that session can read.
- **Graph id**: the exact identifier of a node in the graph, for example `MONDO_0005148` for type 2 diabetes.
- **Retrieval contract**: the fixed-format bundle the retrieval step returns for a disease: the candidate drugs and, for each, the evidence paths through the graph (see [M7](M07-retrieval-and-contract.md)). Each path has a **path id**, a short fingerprint of its content.
- **Abstain**: the agent declining to answer rather than guessing.
- **Whitelist**: the fixed list of 1,565 marketed drugs the system is allowed to propose (see [M4](M04-leakage-circularity-holdouts.md)).
- **Grounded / ungrounded**: with access to the graph, or without it.

Two marks are used for problems: ⚠ means the project's own STATUS documents already record it; 🔴 means this walkthrough found it and it is recorded nowhere else.

## 1. What is running: two containers and one application

**What was done.** The system is split by how hard each piece is to install.

| Piece | Runs as | What it does | Reached at |
|---|---|---|---|
| Graph database (Neo4j) | container named `retracerx-neo4j` | Holds the leakage-filtered graph: the version with every drug–disease edge removed. Answers path queries. | port 7687 (queries), 7474 (browser view) |
| Model server (vLLM) | container named `retracerx-vllm` | Loads the language model `Qwen/Qwen3.5-9B` onto the GPU and answers text requests under the short name `reasoner`. | port 8000 |
| API | ordinary Python program on the machine | Contains the agent. Takes a disease, runs link, retrieve, reason, verify, and returns the result. | port 8080 |
| User interface | ordinary Python program on the machine | The web page a person uses. Talks only to the API. | port 8501 |

**Why it is split this way.** The database and the model server are the two pieces with fragile installation requirements (specific add-on versions, GPU drivers). Putting each in a container freezes those requirements. The API and the page are light, so they run directly on the machine from their own virtual environment, `.venv-serve`, and reach the containers through localhost ports. The comment at the top of [e0_bootstrap.sh](../../scripts/e0_bootstrap.sh#L4-L8) states this rule.

**One design point worth noticing.** The API is not a relay that forwards requests to an agent somewhere else. It imports the agent's code directly ([e2_api.py:37-39](../../scripts/e2_api.py#L37-L39)), so the API process *is* the agent. The page, by contrast, never imports the agent; it only sends web requests to the API ([e4_ui.py:9](../../scripts/e4_ui.py#L9)).

**All settings come from one file.** [e0_config.py](../../scripts/e0_config.py) holds the port numbers, the model name, the minimum GPU memory, the fixed random seed (20260727), and the locations of every file Phase E reads. Where it can, it looks values up instead of repeating them: the image digest, the model server's password and the served model name are each found by searching the text of the script that starts the model server ([e0_config.py:83-141](../../scripts/e0_config.py#L83-L141)), so that script stays the only place those values are written.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "so that script stays the only place those values are written". This is true only in part. Only the image digest is written in one place. The default key of the model server is written in four tracked files: the script that starts the model server (c1_serve_vllm_fp16.sh, line 21), the session script serve_env.sh (line 29), the agent's settings file c0_config.py (line 125) and README.md (line 100). The served model name is not found by the search: the start script passes it as a shell variable, which the search skips, so the Phase E settings file e0_config.py returns its own written default, `reasoner`. Register row: [R-E-11](../reconciliation/register/E.md#r-e-11).

<!-- register-addition:end -->

## 2. The first set of checks, before anything starts

**What was done.** [e0_preflight.py](../../scripts/e0_preflight.py) confirms that everything Phase E depends on exists, without starting or loading anything. It uses only Python's built-in modules, so it can run before the virtual environment has been built. It writes its results to [e0_preflight.json](../../data/phaseE/e0_preflight.json) and exits with an error if any hard check fails.

**Why.** The earlier phases each end in a script that refuses to continue on bad inputs. This applies the same habit to deployment: find the missing file now, with a clear message, not ten minutes into a model load.

**What it tests.** There are 43 individual checks. The table groups them by subject.

| Group | What is tested | If it fails |
|---|---|---|
| Retrieval contract | The contract document and its schema file exist, and the document mentions version 1.0 | blocks |
| Shared code | `b5_serialize.py` and `b6_tools.py` exist; a text search finds `def compute_path_id` and the four tool function names | blocks |
| Candidate list | The reachable whitelist file has an `inchi_key` column and exactly 1,565 rows | blocks |
| Per exam split (three splits) | The trained scoring model, its metadata file, and the held-out positives file exist | blocks |
| Database ingredients | `neo4j_env.sh`, the `neo4j/plugins` folder and the `neo4j/data` folder exist | blocks |
| APOC add-on | If the database container is running, a live query must return a version. If it is not running, an APOC file in the plugins folder passes; neither gives a warning only | blocks only when the container is up and the query fails |
| Model server | The start script exists and contains an image named by digest | blocks |
| GPU | `nvidia-smi` (the GPU status tool) exists and reports at least 22,000 MiB of total memory | blocks |
| Result files for a dashboard | `paired_summary.csv` exists; the faithfulness and calibration result files exist for all three splits. The per-cell confidence-interval file is optional if `paired_summary.csv` is present | blocks (the optional file warns) |
| Machine tools | Docker is installed (blocks). The `uv` package tool is installed, and the five ports are free (warn only) | mixed |

**What was found.** The saved run reports 43 checks, 0 hard failures and 4 warnings. Three warnings say ports 8000, 7687 and 7474 were in use, which only means the two containers were already running. The fourth says the per-cell confidence-interval file was not found.

**Two limits to keep in mind.** First, the "shared code" check looks for the text `def compute_path_id` in a file. It does not import or run the function, so it would pass on code that is present but broken. Second, the check for `paired_summary.csv` passes because that file is in the repo, but no script in the repo writes it (see [M9](M09-baselines-harness-calibration.md)); if the file were lost, the preflight would block and there would be nothing to regenerate it with.

## 3. Starting the two containers

**The intended way.** [e1_up.sh](../../scripts/e1_up.sh) is meant to start both containers with one command, wait until each responds, confirm the database holds the filtered graph, and then run the second set of checks. It does this by handing a file called `docker-compose.phaseE.yml` to Docker ([e1_up.sh:12](../../scripts/e1_up.sh#L12), [e1_up.sh:35](../../scripts/e1_up.sh#L35)). A compose file is a recipe listing several containers to start together.

**Why it does not work.** That compose file is not in the repo and never appears anywhere in the git history. The script stops with an error at that line. Section 8 explains what to use instead.

**The way that works.** Each container has its own script.

- **Model server.** [c1_serve_vllm_fp16.sh](../../scripts/c1_serve_vllm_fp16.sh#L27-L38) starts the `retracerx-vllm` container from the digest-named image. The settings that matter: the model is served under the name `reasoner`; numbers are forced to 16-bit precision; the longest allowed input plus output is 8,192 tokens (a token is a word fragment); the server may take 90% of the GPU's memory; the random seed is 20260727; and a password, `retracerx-local` unless you set another, is required on every request. The model files are read from the Hugging Face download folder on the machine, so the first start downloads about 18 GB.
- **Database.** [neo4j_env.sh](../../scripts/neo4j_env.sh) does not create the database container. It assumes one named `retracerx-neo4j` already exists from Phase A, starts it if it is stopped, waits up to about two minutes for it to answer, and then prints three facts: the APOC version, the number of relationship types (50 means the filtered graph), and a marker record that names the graph version. It prints warnings if these look wrong but never stops.
- **Both together.** [serve_env.sh](../../scripts/serve_env.sh) is the session set-up file for Phase E. It runs `neo4j_env.sh`, sets the environment variables the application needs, and waits for the model server to answer. It is meant to be loaded into the terminal with `source`, not executed, so the variables stay in your session.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "It assumes one named `retracerx-neo4j` already exists from Phase A". This is true only in part. The container the demo needs is not the one Phase A first made. That one had two folders attached, neo4j/data and neo4j/import. It was created again during Phase A's reachability step (A8), and again in Phase B from the stock image `neo4j:5-community` with a third folder, neo4j/plugins, which holds the APOC add-on. A container made from the Phase A description alone has no APOC, and the retrieval calls an APOC procedure. None of the three creating commands is in a script or a project document. Register rows: [R-A0-02](../reconciliation/register/A0.md#r-a0-02), [R-B-06](../reconciliation/register/B.md#r-b-06).

<!-- register-addition:end -->

## 4. The second set of checks, after start-up

**What was done.** [e1_healthcheck.py](../../scripts/e1_healthcheck.py) tests the running services. The file's own first line gives the aim: verify the stack is correct, not just up. It writes [e1_healthcheck.json](../../data/phaseE/e1_healthcheck.json).

| Check | What it proves | If it fails |
|---|---|---|
| A password for the model server was found | Requests will be accepted | warns |
| The server reports the model `Qwen/Qwen3.5-9B` | The right model is loaded. The server answers to the name `reasoner`, so the script reads a second field (`root`) that holds the original model name | blocks |
| A request for output in a fixed format returns valid output | Format-constrained generation works. The request asks for a tiny JSON object (JSON is a standard text format for structured data) | blocks |
| The reply contains no "Thinking Process" text | The model's visible reasoning preamble is switched off; with it on, the reply is not valid JSON | blocks |
| Two identical requests return identical text, character for character | Replies are repeatable, which the evaluation and the page's caching both rely on | blocks |
| The database answers a trivial query | The connection works | blocks |
| APOC returns a version | The add-on is loaded | blocks |
| A count of `DRG_DIS__INDICATION` edges returns 0 | This is the filtered graph. A non-zero count would mean the unfiltered graph, with the answer key still in it, is being served | blocks |
| GPU total memory is at least 22,000 MiB | The card is large enough | blocks |
| At least 14 GB of GPU memory is in use | The model is loaded | warns |
| At least 3.0 GB of GPU memory is free | There is room to work | blocks |

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "| A count of `DRG_DIS__INDICATION` edges returns 0 | This is the filtered graph.". This is true only in part. The check counts one relation type, DRG_DIS__INDICATION, which held 57,601 of the 79,949 relations that Phase A removed. The removal covered seven types: three between drugs and diseases, three between drugs and phenotypes (observable traits), and one between drugs and biological processes. The Phase A load checker a3_verify.py tests that all seven are empty; this healthcheck does not. A zero here shows that the unfiltered graph is not being served. It does not show that the other six types are absent. Register row: [R-E-21](../reconciliation/register/E.md#r-e-21).

<!-- register-addition:end -->

**What was found.** The saved run passed all 11. It reports a GPU with 45.0 GB in total, 39.6 GB in use and 5.3 GB free. Those numbers do not match the 24 GB card the script comments describe; see the discrepancy list.

**Why the leakage count is the important one.** Everything the project claims about honest evaluation depends on the drug–disease edges being absent ([M4](M04-leakage-circularity-holdouts.md)). The database folder can hold either version of the graph, and nothing about a running container shows which. This check asks the database directly, every time the stack is verified.

**A caution on the repeatability check.** The test request allows only one small object with one true/false field, so the format rules leave the model almost no freedom. Identical replies here show the settings are wired through; they are weak evidence about long replies. The separate claim that full agent runs repeat exactly comes from the Phase C STATUS document.

## 5. The API: four addresses

[e2_api.py](../../scripts/e2_api.py) is the service. It is written with FastAPI, a Python library for building APIs, and started with `uvicorn`, the program that runs such a service.

| Address | You send | You get back |
|---|---|---|
| `GET /health` | nothing | Whether the service is ready, which model back end it is using, the model name, and a list of warnings |
| `POST /link` | a disease name as text | The linker's answer: the matched graph id (or none), a score for the match, and a list of alternative matches |
| `POST /contract` | a disease name or graph id, and a split | The raw retrieval contract: up to 20 candidate drugs, each with its evidence paths, the plain-sentence version of each path, and the data sources behind each edge |
| `POST /repurpose` | a disease name or graph id, plus options | The agent's answer, in one of the shapes below |

The options for `/repurpose` are defined at [e2_api.py:92-100](../../scripts/e2_api.py#L92-L100): which split's scoring model to use (default `disease_cold`), a `mode` label (default `whitelist`), whether to use the graph (`grounded`, default yes), and, for the without-graph case, which of two variants to run.

**The possible answers from `/repurpose`.**

- **"Which disease did you mean?"** If the linker is not confident about the disease name, the service returns `needs_disambiguation` with the alternatives and does nothing else ([e2_api.py:172-175](../../scripts/e2_api.py#L172-L175)). It does not guess.
- **An abstention.** If the agent declined (no candidates were retrieved, or none had support it would vouch for), the answer carries `abstain: true` and the reason, passed through unchanged.
- **A list.** Otherwise the answer has `ranking`: up to 10 candidate drugs, each with a confidence number, whether the agent judged it supported, the path ids it cited, any cited ids that failed verification, and a combined `faithful` flag. The service adds each drug's name from the whitelist file.
- **Without the graph.** With `grounded: false` the model is simply asked to name drugs. The answer lists the names it proposed and those that could be matched to the whitelist, each with an empty citation list.

**How the service protects itself.**

- Each request runs in a background worker with a 180-second limit. If `/repurpose` exceeds it, the caller gets error 504 (the web code for "timed out").
- Every result is copied before it is returned ([e2_api.py:48-55](../../scripts/e2_api.py#L48-L55)). The retrieval tools keep their results in memory and hand out the same object each time; copying stops one request from altering what the next one sees.
- At start-up the service runs the agent once on type 2 diabetes so that the database connection and model connection are already open before the first real request. If that warm-up fails, the service still starts and lists the failure under warnings.
- There is no login and no permission system. The documented start command binds the service to 127.0.0.1, so only programs on the same machine can reach it.

## 6. The user interface: what a person sees

[e4_ui.py](../../scripts/e4_ui.py) builds the page with Streamlit, a Python library that turns a script into a web page. The sequence, top to bottom:

1. **A text box and a button.** You type a disease. The page sends it to `/link`.
2. **A disambiguation panel, when needed.** If the linker returned no confident match, the page shows up to eight alternatives as buttons under the heading "Which disease did you mean?" and waits for a click ([e4_ui.py:158-165](../../scripts/e4_ui.py#L158-L165)).
3. **Two requests for the chosen disease.** The page asks `/repurpose` for the agent's answer and `/contract` for the full evidence. It then builds a lookup from path id to path ([e4_ui.py:177-181](../../scripts/e4_ui.py#L177-L181)). This lookup is the whole trick of the display: the agent's answer contains only path ids, and the lookup turns each id back into the actual chain of graph edges.
4. **An abstention notice, when that is the answer.** If the agent abstained for the whole disease, the page shows the reason and stops. It is presented as a normal outcome, not an error.
5. **The candidate list.** Each drug gets a line with its confidence and one of three badges ([e4_ui.py:195-200](../../scripts/e4_ui.py#L195-L200)):
   - "verified citations": the agent judged the drug supported and at least one cited path checked out;
   - "abstained at pick": the agent did not vouch for this drug;
   - "fabricated citation caught": a cited path id failed verification. By design this should never appear, because the model can only choose from real ids ([M8](M08-agent-and-citations.md)); the badge exists so that a failure would be visible.
6. **Evidence for each drug.** Opening a drug shows two panels side by side. On the left, the cited paths drawn as a small graph, with disease, gene and drug nodes in different colours (drawn with pyvis, a graph-drawing library). On the right, for each path: the plain-sentence version, the edges one per line, and the names of the data sources.
7. **A switch for the comparison.** Turning on "Show ungrounded baseline" asks the same question with `grounded: false` and lists the drugs the model named, each marked "0 citations". The page's own caption says this is the failure that grounding removes, not a fault in that baseline.

The page stores every reply it receives and reuses it for identical requests. That is safe only because replies are repeatable.

## 7. Which question the demo answers

The headline numbers in [M10](M10-evaluation-matrix.md) come from a test set-up called `plus_true`, in which the evaluation code adds the known correct drug to the candidate list and asks whether a system can rank it highly. The other set-up, `whitelist`, uses only the fixed list of 1,565 drugs.

A live demo has no known correct drug to add, so it can only ever be the fixed-list question: of the 1,565 drugs, which can be connected to this disease by a two-step path, and which of those will the agent vouch for?

The API has a `mode` option that accepts both names, and the page never sets it, so it takes the default `whitelist`. Reading the code shows the option changes nothing in the live service either way. The agent passes `mode` to the retrieval tool only if that tool accepts an argument of that name ([c2_agent.py:69-76](../../scripts/c2_agent.py#L69-L76)), and it does not ([b6_tools.py:60](../../scripts/b6_tools.py#L60)). The value is copied into the reply as a label and nothing else. Retrieval always ends on the 1,565-drug list.

The practical reading: a drug shown in the demo is "connected by cited evidence and vouched for by the agent". It is not a prediction that scored well in the evaluation, and the evaluation found that for new drug–disease pairs no system did better than chance.

## 8. Bringing it up today, step by step

None of this was run for this module. The sequence follows from reading the scripts.

**What must already exist and is not in the repo.** The repo holds code and small result files. These larger inputs are excluded from git and must be rebuilt by running the earlier phases or copied from the original machine:

| Needed | Used by | Produced by |
|---|---|---|
| `neo4j/data` (the filtered graph) and `neo4j/plugins` (the APOC file) | database container | Phase A, [M5](M05-database-physically.md) |
| A container named `retracerx-neo4j` | `neo4j_env.sh` | No script in the repo creates it. Its settings are described only in section 2 of the Phase A and Phase B STATUS documents |
| `data/canon/` (the cleaned node and edge tables) | evidence sources, disease names | Phase A, [M3](M03-sources-and-identity.md) |
| The disease-name search index under `data/retrieval/` | linker | Phase B, [M7](M07-retrieval-and-contract.md) |
| `artifacts/kge_rotate_<split>/trained_model.pkl` | candidate scoring | Phase D, [M6](M06-kge-baseline.md) |
| Model files for `Qwen/Qwen3.5-9B` (about 18 GB) | model server | downloaded on first start; needs a Hugging Face access token in `HF_TOKEN` |
| A Linux machine with Docker, an NVIDIA GPU reporting at least 22,000 MiB, and `uv` | everything | — |

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "`neo4j/data` (the filtered graph) and `neo4j/plugins` (the APOC file) | database container | Phase A, [M5](M05-database-physically.md)". This is true only in part. Only `neo4j/data` is written by a Phase A script (the load script a3_import.sh). The folder `neo4j/plugins` and the APOC add-on file in it (apoc-core.jar, version 5.26.28) were put in place by hand during Phase B, when the database container was created again with that folder attached. No script in the repository creates the folder or fetches the file, so re-running the earlier phases does not produce it. The Phase B STATUS document records that APOC version 5.26.2 crashed, so the version matters. The preflight fails hard without the folder. Register rows: [R-A0-02](../reconciliation/register/A0.md#r-a0-02), [R-B-06](../reconciliation/register/B.md#r-b-06).

<!-- register-addition:end -->

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "| The disease-name search index under `data/retrieval/` | linker | Phase B, [M7](M07-retrieval-and-contract.md) |". This is true only in part. The linker needs one more thing that is not in the repo: the text-embedding model SapBERT (`cambridgeltl/SapBERT-from-PubMedBERT-fulltext`). When a typed disease name matches no stored name exactly or approximately, the linker loads this model to search the index by meaning. Loading downloads it from Hugging Face unless the machine already holds it, as a machine that built the Phase B index does. This happens inside the API process at the first such request, so on a machine given a copied index that request needs network access.

<!-- register-addition:end -->

**The steps.**

| # | Command (from the repo root) | Works from the repo as committed? |
|---|---|---|
| 1 | `bash scripts/e0_bootstrap.sh` | Yes. Builds `.venv-serve`. Note that it rewrites `requirements-serve.lock` |
| 2 | `source .venv-serve/bin/activate` and `export PYTHONPATH="$PWD/scripts"` | Yes |
| 3 | `export HF_TOKEN=...` then `bash scripts/c1_serve_vllm_fp16.sh`; wait for "Application startup complete" in `docker logs -f retracerx-vllm` | Yes |
| 4 | `source scripts/serve_env.sh` | Yes, if the database container exists. Do step 3 first, or this waits two minutes for a model server that is not there |
| 5 | `python scripts/e0_preflight.py` | Yes. Expect port-in-use warnings, since the containers are now running |
| 6 | `bash scripts/e1_up.sh` | **No. Skip it.** Steps 3 and 4 replace it |
| 7 | `python scripts/e1_healthcheck.py` | Yes |
| 8 | `uvicorn e2_api:app --host 127.0.0.1 --port 8080` | Yes. Must be started from the repo root with step 2's `PYTHONPATH`, because the retrieval code opens its data files by paths relative to the current folder |
| 9 | `streamlit run scripts/e4_ui.py --server.port 8501` (second terminal) | Yes |
| 10 | `python scripts/e2_smoke_api.py` | Yes. Sends one request to each main address and reports pass or fail |
| 11 | `python scripts/e6_pick_demos.py ...` | **No, and not needed.** It was a one-off helper for preparing demo examples and was removed on purpose; see below |

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "Must be started from the repo root with step 2's `PYTHONPATH`, because the retrieval code opens its data files by paths relative to the current folder". This is true only in part. Step 8 must also run in the terminal where step 4 was sourced. Only the session script serve_env.sh sets REASONER_BACKEND to vllm; the agent's settings file c0_config.py otherwise defaults to transformers, and the API then loads the 18 GB model inside its own process instead of calling the model server. The API does not stop in that case: it starts, and /health lists a warning and names the back end in its `backend` field. The same script exports the model server's key and the database password that the agent reads. Register row: [R-C-03](../reconciliation/register/C.md#r-c-03).

<!-- register-addition:end -->

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "Yes. Sends one request to each main address and reports pass or fail". This is true only in part. The smoke script sends four requests to three of the API's four addresses: one to /health, one to /link and two to /repurpose (one grounded, one ungrounded). It never calls /contract, the address the page takes its evidence paths from. It prints pass or fail for each test and exits with an error if any failed. Steps 8 and 9 each keep their terminal busy, so this step needs a third terminal with the virtual environment activated.

<!-- register-addition:end -->

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "| 9 | `streamlit run scripts/e4_ui.py --server.port 8501` (second terminal) | Yes |". This is true only in part. A second terminal starts without the virtual environment, so run `source .venv-serve/bin/activate` there first, from the repo root; otherwise the `streamlit` command is not found. The page needs neither step 2's `PYTHONPATH` nor step 4's settings: it imports no project code and reaches the API at http://localhost:8080 unless the environment variable RETRACERX_API_BASE names another address.

<!-- register-addition:end -->

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "| 5 | `python scripts/e0_preflight.py` | Yes. Expect port-in-use warnings, since the containers are now running |". This is true only in part. Running this step replaces the stored preflight report data/phaseE/e0_preflight.json, and step 7 replaces the stored healthcheck report e1_healthcheck.json in the same folder. Each script writes its file on every run, whether the checks pass or fail. Both files are tracked in git and are the repository's only record of the run on the original machine (43 preflight checks with 4 warnings on a GPU of 46,068 MiB; 11 healthcheck checks passed). Copy the two files elsewhere first, or restore them afterwards from git.

<!-- register-addition:end -->

If the machine is remote, forward the two application ports to your own computer: `ssh -N -L 8080:localhost:8080 -L 8501:localhost:8501 <host>`, then open `http://localhost:8501`.

If the model server container is ever stopped, it is deleted (it is started with Docker's remove-on-stop option). Run step 3 again; `docker start` will not bring it back.

## How the code does it

- **Finding settings by text search.** [e0_config.py:83-97](../../scripts/e0_config.py#L83-L97) searches for the pattern `vllm/vllm-openai@sha256:` followed by 64 hexadecimal characters, first in any `vllm.env` file (none exists in the repo) and then in the model server's start script. The password and served name are found the same way ([e0_config.py:104-141](../../scripts/e0_config.py#L104-L141)). A value that is itself a shell variable, such as `"${SERVED}"`, is skipped and the default `reasoner` is used.
- **Recording a check.** Both check scripts use the same small function ([e0_preflight.py:29-32](../../scripts/e0_preflight.py#L29-L32)): store the name, pass or fail, severity and detail; print one line. At the end they count hard failures and exit with an error if there is at least one ([e0_preflight.py:202-217](../../scripts/e0_preflight.py#L202-L217)).
- **The format-constrained test request.** [e1_healthcheck.py:39-74](../../scripts/e1_healthcheck.py#L39-L74) sends temperature 0 (always pick the most likely next token), the fixed seed, a schema with one true/false field, and the switch that turns off the model's reasoning preamble. These are the same four settings the agent uses.
- **Dispatch in `/repurpose`.** [e2_api.py:155-207](../../scripts/e2_api.py#L155-L207): validate the options; link the disease once unless a graph id was supplied; call `run_agent`, `run_ungrounded_pool` or `run_ungrounded`; add drug names; attach timing and the option values under `_meta`.
- **What the agent hands back.** [c2_agent.py:193-246](../../scripts/c2_agent.py#L193-L246) builds `ranking` (the reasoned candidates, at most 10, in the order retrieval ranked them) and a separate `ranked_drug_ids` (faithful candidates first by confidence, then the rest). The page displays `ranking`.
- **Drawing the graph.** [e4_ui.py:69-99](../../scripts/e4_ui.py#L69-L99) guesses each node's kind from the start of its id and adds one arrow per edge in the order the path lists them, which runs from the disease to the drug.

## Files to read, in order

1. [e0_config.py](../../scripts/e0_config.py): the map of everything Phase E touches. Read it whole.
2. [e0_preflight.py](../../scripts/e0_preflight.py) and [e1_healthcheck.py](../../scripts/e1_healthcheck.py): the two sets of checks. Note which are hard and which soft.
3. [data/phaseE/e0_preflight.json](../../data/phaseE/e0_preflight.json) and [e1_healthcheck.json](../../data/phaseE/e1_healthcheck.json): what a passing run looks like.
4. [c1_serve_vllm_fp16.sh](../../scripts/c1_serve_vllm_fp16.sh), [neo4j_env.sh](../../scripts/neo4j_env.sh), [serve_env.sh](../../scripts/serve_env.sh): the start-up that works.
5. [e2_api.py](../../scripts/e2_api.py): `_call`, the `Req` options, and the `/repurpose` function.
6. [e4_ui.py](../../scripts/e4_ui.py): the path-id lookup and the badge function.
7. [e1_up.sh](../../scripts/e1_up.sh): read last, as a description of the intended one-command start.

## Discrepancies and traps

**Things that stop the documented start-up**

- 🔴 **`e1_up.sh` cannot finish.** The `README.md` and the script both name `scripts/docker-compose.phaseE.yml`. The file is absent and `git log --all` shows it was never committed; nor was any `vllm.env`. The script exits at [line 35](../../scripts/e1_up.sh#L35). The report's "one-command deployment" therefore does not hold for the repo as it stands. M12 register item A3: still true.
- 🔴 **The README still describes a demo picker and a dashboard that were deliberately dropped.** `README.md` lists `e6_pick_demos.py` with a worked command and `e5_dashboard.py` as optional. The project's author confirms (2026-11-14) that both absences are intended: the dashboard was judged unnecessary, and the demo picker was a one-off helper used to prepare the demo examples and then removed because it was not needed afterwards. `e6_pick_demos.py` was added in commit `c192ba9` and deleted in `3ad9e38`, and its output file was deleted in `63cd6ae`; both can still be read from history (`git show 3ad9e38^:scripts/e6_pick_demos.py`). `e5_dashboard.py` appears in no commit. Two things are left over from the dropped dashboard: the README entries, and the preflight, which still hard-requires the dashboard's input files. M12 register item A3.
- 🔴 **`e1_up.sh` prints wrong next steps.** Its closing message says to run `uvicorn api.main:app` and `streamlit run ui/app.py` ([lines 78-82](../../scripts/e1_up.sh#L78-L82)). Neither path exists. The real ones are `e2_api:app` and `scripts/e4_ui.py`.
- 🔴 **`e1_up.sh` waits for the model server without the password.** It polls `/v1/models` with no password ([line 61](../../scripts/e1_up.sh#L61)), while the server is started requiring one. `serve_env.sh` sends the password for the same poll ([line 33](../../scripts/serve_env.sh#L33)). If the server rejects unauthenticated requests to that address, as the vLLM documentation describes, the wait would run its full ten minutes and report failure against a healthy server. Not tested here.
- 🔴 **The large inputs and the database container are outside the repo.** `.gitignore` excludes the trained models, `data/canon/`, the search index and the database folders. This is deliberate: the project's author confirms (2026-11-14) that the cleaned graph and the trained models were too bulky to store on the remote Git host. The consequence is that they must be rebuilt from Phases A and D before the demo can start, and no document says so in one place. Separately, no script creates the `retracerx-neo4j` container. On a fresh copy of the repo the preflight would fail at least five hard checks before any GPU question arises. Checked with `git ls-files` and a search for `docker run` in `scripts/`.

**Settings that only work by coincidence**

- 🔴 **Two names for the database password.** `e0_config.py` reads `NEO4J_PASS` ([line 46](../../scripts/e0_config.py#L46)); `neo4j_env.sh`, the retriever and the verifier use `NEO4J_PASSWORD`; `e1_up.sh` writes the password `retracerx` literally. All agree only while the default is in use. Change the password through `NEO4J_PASSWORD` and the agent would connect while both Phase E check scripts fail. M12 register item C9: still true.
- 🔴 **`serve_env.sh` exports two variables the agent does not read, one with a wrong value.** It exports `VLLM_BASE` and `VLLM_SERVED_MODEL_NAME`. The agent's settings file reads `REASONER_BASE_URL` and `REASONER_SERVED_NAME` instead ([c0_config.py:123-124](../../scripts/c0_config.py#L123-L124)). Separately, the text search at [serve_env.sh:25](../../scripts/serve_env.sh#L25) picks up the literal characters `"${SERVED}"` from the start script, so that is what `VLLM_SERVED_MODEL_NAME` is set to, and what `/health` reports as the model name. Nothing breaks, because the defaults match the server. Confirmed by running the search line on its own.
- 🔴 **`docker start` cannot revive the model server.** The start script uses `--rm` ([line 27](../../scripts/c1_serve_vllm_fp16.sh#L27)), which deletes the container when it stops. `serve_env.sh` tries `docker start retracerx-vllm` first ([line 37](../../scripts/serve_env.sh#L37)); that can only fail, after which it prints the correct advice to re-run the start script. M12 register item C9: still true.
- ⚠ **Passwords are written in the scripts.** The database login `neo4j` / `retracerx` is recorded in the Phase A STATUS document; the model server password `retracerx-local` is in `README.md`. Both are acceptable only for a service reachable from localhost alone.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "that can only fail, after which it prints the correct advice to re-run the start script". This is true only in part. `docker start` fails only when no container of that name exists. If the container is running but the model is still loading, the command succeeds and changes nothing, so the session script prints no advice and waits up to two minutes. What holds in every case is that `docker start` can never bring back a stopped model server, because a stopped one has been deleted. Register row: [R-E-07](../reconciliation/register/E.md#r-e-07).

<!-- register-addition:end -->

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "Both are acceptable only for a service reachable from localhost alone.". This is true only in part. The scripts do not confine the model server to localhost. The start script c1_serve_vllm_fp16.sh publishes port 8000 with `-p 8000:8000` and names no address, which by Docker's default opens the port on every network address of the machine. The server, with its default key written in the README, is then reachable from other machines unless a firewall outside the repository blocks the port. Only the API's start command names 127.0.0.1. How the database container's ports were published is recorded in no script. Register row: [R-E-11](../reconciliation/register/E.md#r-e-11).

<!-- register-addition:end -->

**Things that will mislead a reader**

- 🔴 **The `mode` option does nothing in the live service.** See section 7. The `README.md` suggests running the demo picker with `--mode plus_true` as if it changed what the agent retrieves. Refines M12 register items C3 and C10.
- 🔴 **The page lists drugs in retrieval order, not the agent's order.** The page numbers the entries of `ranking`, which are in the order the retrieval ranker produced. The order the evaluation scored is `ranked_drug_ids`, with vouched-for drugs first. A drug shown at position 1 may carry the "abstained at pick" badge. Read from [c2_agent.py:193-246](../../scripts/c2_agent.py#L193-L246) and [e4_ui.py:202](../../scripts/e4_ui.py#L202).
- 🔴 **Disambiguation buttons would show ids, not names.** The page reads each alternative's `name` ([e4_ui.py:163](../../scripts/e4_ui.py#L163)); the linker supplies the name under the key `text` ([b2_link.py:159-161](../../scripts/b2_link.py#L159-L161)). Each button would read as the id twice. Read from the code, not observed.
- 🔴 **Only `MONDO` ids are drawn as diseases.** [e4_ui.py:69-73](../../scripts/e4_ui.py#L69-L73) colours a node as a disease only if its id starts with `MONDO`. Roughly half of the linkable disease nodes have `EFO` or other prefixes (counts in the Phase A STATUS document, section 4); these would be drawn grey and labelled with the raw id.
- 🔴 **Hardware statements disagree, and two GPU checks do not measure what their names say.** Script comments and the Phase C STATUS document describe a 24 GB card. The saved health check reports 45.0 GB in total with 39.6 GB in use, and the saved preflight reports 46,068 MiB; `README.md` says development used a larger card. The 39.6 GB is consistent with the server being allowed 90% of the card, not with 18 GB of model files, so "weights resident" and "free headroom" are really measuring that 90% setting. An inference, not tested: on a card of about 23,000 MiB the same setting would leave about 2.3 GB free, under the 3.0 GB hard limit.
- 🔴 **`neo4j_env.sh` warns; it does not enforce.** `README.md` says it "asserts APOC + the filtered variant (a leakage edge type must return 0)". The script counts relationship types and prints a warning if the count is not 50; it runs no leakage count and never stops ([lines 39-64](../../scripts/neo4j_env.sh#L39-L64)). The enforcing check is in `e1_healthcheck.py`.
- 🔴 **Stage labels collide with erratum numbers.** Comments in Phase E scripts cite "E1", "E3", "E5", "E1..E9". These are Phase E stage numbers from a how-to document that is not in the repo. They are unrelated to the Phase A errata that are also numbered E1 to E30. There are no scripts for stages E3, E5 or E7 to E9, and no Phase E STATUS document.

**Smaller items**

- 🔴 **The preflight checks code by text search** ([e0_preflight.py:51-58](../../scripts/e0_preflight.py#L51-L58)). A renamed function fails it; a broken one passes. M12 register item C10: still true.
- 🔴 **The preflight depends on a file nothing writes.** `paired_summary.csv` is a hard check ([line 172](../../scripts/e0_preflight.py#L172)). The file is present (9 rows of results), but a search of `scripts/` finds no code that writes it. M12 register item A1: still true; the check passes today.
- 🔴 **`e0_bootstrap.sh` writes the serve lockfile; it does not install from it.** The script installs the Phase C lockfile, adds nine packages without fixed versions, and then overwrites `requirements-serve.lock` ([lines 44-57](../../scripts/e0_bootstrap.sh#L44-L57)). Re-running it later can yield different versions. The committed serve lockfile already differs from the Phase C one on a data-reading package (`pyarrow` 24.0.0 against 25.0.0).
- 🔴 **Leftovers in the start script and the API.** In [c1_serve_vllm_fp16.sh](../../scripts/c1_serve_vllm_fp16.sh), `IMAGE` is set twice (the second, digest-named value wins), `BACKEND` is printed but never passed to the server, and the usage comment names a folder (`phaseC/stretch/S1_serving/`) and a companion script that are not in the repo. In `e2_api.py`, `WARM_TIMEOUT_S` is defined at [line 43](../../scripts/e2_api.py#L43) and never used. M12 register item C9: still true, with the correction that `BACKEND` is printed.
- 🔴 **The saved preflight report predates the current tree.** It says the per-cell confidence-interval file was not found; that file is now at `artifacts/d7_stats/d7_percell_ci.csv`. Its paths also show the repo folder was then named `retracerx`.

## Where this is recorded

There is no Phase E STATUS document, so nothing in this module has its own decision or erratum number. The entries below are the earlier-phase records that Phase E code relies on.

| Statement | ID | Document |
|---|---|---|
| Results from the retrieval tools are shared in memory and must be treated as read-only | D-B21 | [Phase B STATUS](../status/RETRACERX_PHASE_B_STATUS_COMPLETED.md) |
| A low-confidence disease match returns no graph id plus alternatives | D-B7 | [Phase B STATUS](../status/RETRACERX_PHASE_B_STATUS_COMPLETED.md) |
| APOC is installed in a folder shared with the machine, version 5.26.28 | D-B23, E-B5, E-B6 | [Phase B STATUS](../status/RETRACERX_PHASE_B_STATUS_COMPLETED.md) |
| One model, 16-bit precision, behind one interface; the demo uses the vLLM back end | D-C1, E-C9 | [Phase C STATUS](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| Fixed-format output needs `response_format` and the reasoning preamble switched off; the image is named by digest | E-C5 | [Phase C STATUS](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| Repeatable replies: always the most likely token, seed 20260727 | D-C14 | [Phase C STATUS](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| A compose file and `vllm.env` once existed under `stretch/S1_serving/` (named `docker-compose.phaseC.yml`) | section 5 | [Phase C STATUS](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| Database login, container name, and the rule never to change ownership of `neo4j/data` | section 2 | [Phase A STATUS](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| `plus_true` and `whitelist` answer different questions and are never averaged | D-D14 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| The two-container design and the two views of the demo | section 10 | report: `git show cf4ef46:ReTraceRx_Report.md` |

<!-- register-addition:start -->

## Corrections and additions from the reconciled register (added 4 December 2026)

This section was added after the module was written. Nothing above it has been removed or reworded. Where a statement above needed a correction, a note beginning "Correction added" stands directly below the paragraph, list or table that holds it. The source is the reconciled register in [docs/reconciliation/](../reconciliation/REGISTER.md): a list of 397 checked points, made by comparing the records of the chats in which the project was built with the code, the stored files and this walkthrough. Each point has an identifier such as R-A7-01, which links to the full entry and its evidence.

### Statements in this module that are corrected

| Where | The module says | What is right | Register row |
|---|---|---|---|
| Section 8 | "Must be started from the repo root with step 2's `PYTHONPATH`, because the retrieval code opens its data files by paths relative to the current folder" | Step 8 must also run in the terminal where step 4 was sourced. Only the session script serve_env.sh sets REASONER_BACKEND to vllm; the agent's settings file c0_config.py otherwise defaults to transformers, and the API then loads the 18 GB model inside its own process instead of calling the model server. The API does not stop in that case: it starts, and /health lists a warning and names the back end in its `backend` field. The same script exports the model server's key and the database password that the agent reads. | [R-C-03](../reconciliation/register/C.md#r-c-03) |
| Section 8 | "`neo4j/data` (the filtered graph) and `neo4j/plugins` (the APOC file) \| database container \| Phase A, [M5](M05-database-physically.md)" | Only `neo4j/data` is written by a Phase A script (the load script a3_import.sh). The folder `neo4j/plugins` and the APOC add-on file in it (apoc-core.jar, version 5.26.28) were put in place by hand during Phase B, when the database container was created again with that folder attached. No script in the repository creates the folder or fetches the file, so re-running the earlier phases does not produce it. The Phase B STATUS document records that APOC version 5.26.2 crashed, so the version matters. The preflight fails hard without the folder. | [R-A0-02](../reconciliation/register/A0.md#r-a0-02), [R-B-06](../reconciliation/register/B.md#r-b-06) |
| Section 8 | "\| The disease-name search index under `data/retrieval/` \| linker \| Phase B, [M7](M07-retrieval-and-contract.md) \|" | The linker needs one more thing that is not in the repo: the text-embedding model SapBERT (`cambridgeltl/SapBERT-from-PubMedBERT-fulltext`). When a typed disease name matches no stored name exactly or approximately, the linker loads this model to search the index by meaning. Loading downloads it from Hugging Face unless the machine already holds it, as a machine that built the Phase B index does. This happens inside the API process at the first such request, so on a machine given a copied index that request needs network access. | none |
| Section 1 | "so that script stays the only place those values are written" | Only the image digest is written in one place. The default key of the model server is written in four tracked files: the script that starts the model server (c1_serve_vllm_fp16.sh, line 21), the session script serve_env.sh (line 29), the agent's settings file c0_config.py (line 125) and README.md (line 100). The served model name is not found by the search: the start script passes it as a shell variable, which the search skips, so the Phase E settings file e0_config.py returns its own written default, `reasoner`. | [R-E-11](../reconciliation/register/E.md#r-e-11) |
| Section 4 | "\| A count of `DRG_DIS__INDICATION` edges returns 0 \| This is the filtered graph." | The check counts one relation type, DRG_DIS__INDICATION, which held 57,601 of the 79,949 relations that Phase A removed. The removal covered seven types: three between drugs and diseases, three between drugs and phenotypes (observable traits), and one between drugs and biological processes. The Phase A load checker a3_verify.py tests that all seven are empty; this healthcheck does not. A zero here shows that the unfiltered graph is not being served. It does not show that the other six types are absent. | [R-E-21](../reconciliation/register/E.md#r-e-21) |
| Section 8 | "Yes. Sends one request to each main address and reports pass or fail" | The smoke script sends four requests to three of the API's four addresses: one to /health, one to /link and two to /repurpose (one grounded, one ungrounded). It never calls /contract, the address the page takes its evidence paths from. It prints pass or fail for each test and exits with an error if any failed. Steps 8 and 9 each keep their terminal busy, so this step needs a third terminal with the virtual environment activated. | none |
| Section 8 | "\| 9 \| `streamlit run scripts/e4_ui.py --server.port 8501` (second terminal) \| Yes \|" | A second terminal starts without the virtual environment, so run `source .venv-serve/bin/activate` there first, from the repo root; otherwise the `streamlit` command is not found. The page needs neither step 2's `PYTHONPATH` nor step 4's settings: it imports no project code and reaches the API at http://localhost:8080 unless the environment variable RETRACERX_API_BASE names another address. | none |
| Section 8 | "\| 5 \| `python scripts/e0_preflight.py` \| Yes. Expect port-in-use warnings, since the containers are now running \|" | Running this step replaces the stored preflight report data/phaseE/e0_preflight.json, and step 7 replaces the stored healthcheck report e1_healthcheck.json in the same folder. Each script writes its file on every run, whether the checks pass or fail. Both files are tracked in git and are the repository's only record of the run on the original machine (43 preflight checks with 4 warnings on a GPU of 46,068 MiB; 11 healthcheck checks passed). Copy the two files elsewhere first, or restore them afterwards from git. | none |
| "Discrepancies and traps" | "that can only fail, after which it prints the correct advice to re-run the start script" | `docker start` fails only when no container of that name exists. If the container is running but the model is still loading, the command succeeds and changes nothing, so the session script prints no advice and waits up to two minutes. What holds in every case is that `docker start` can never bring back a stopped model server, because a stopped one has been deleted. | [R-E-07](../reconciliation/register/E.md#r-e-07) |
| "Discrepancies and traps" | "Both are acceptable only for a service reachable from localhost alone." | The scripts do not confine the model server to localhost. The start script c1_serve_vllm_fp16.sh publishes port 8000 with `-p 8000:8000` and names no address, which by Docker's default opens the port on every network address of the machine. The server, with its default key written in the README, is then reachable from other machines unless a firewall outside the repository blocks the port. Only the API's start command names 127.0.0.1. How the database container's ports were published is recorded in no script. | [R-E-11](../reconciliation/register/E.md#r-e-11) |
| Section 3 | "It assumes one named `retracerx-neo4j` already exists from Phase A" | The container the demo needs is not the one Phase A first made. That one had two folders attached, neo4j/data and neo4j/import. It was created again during Phase A's reachability step (A8), and again in Phase B from the stock image `neo4j:5-community` with a third folder, neo4j/plugins, which holds the APOC add-on. A container made from the Phase A description alone has no APOC, and the retrieval calls an APOC procedure. None of the three creating commands is in a script or a project document. | [R-A0-02](../reconciliation/register/A0.md#r-a0-02), [R-B-06](../reconciliation/register/B.md#r-b-06) |

### Points this module did not have

Each line is the title of a register entry that is still open, which means the problem is still in the repository or could not be ruled out without running the project. Three marks say where the point was first written down: ⚠ in the project's own STATUS documents; 💬 in the chat records; 🔴 nowhere, it was found while the register was being built. "Stops or misleads a re-run" means that someone rebuilding the project from a fresh copy would be halted, or would get a different result without being told.

**Belongs with section 4, "The second set of checks, after start-up"**

- 💬 The healthcheck's leak test looks at one relation type; the Phase A gate tests seven. ([R-E-21](../reconciliation/register/E.md#r-e-21))

**Belongs with section 5, "The API: four addresses"**

- 💬 The API warms up in a different mode from its default, and its warm-up time limit is never used. ([R-E-25](../reconciliation/register/E.md#r-e-25))

**Belongs with section 6, "The user interface: what a person sees"**

- 💬 The explorer asks for the evidence in a second call, which returns the same paths as the agent's. ([R-E-26](../reconciliation/register/E.md#r-e-26))
- 💬 The explorer labels every unsupported pick 'abstained at pick'. ([R-E-29](../reconciliation/register/E.md#r-e-29))
- 💬 The evidence graphs need the viewer's browser to reach an outside server. ([R-E-34](../reconciliation/register/E.md#r-e-34))

**Belongs with section 7, "Which question the demo answers"**

- ⚠ The Phase B caveat that the candidate list holds metabolites and hormones is not in the README. ([R-E-63](../reconciliation/register/E.md#r-e-63))

**Belongs with section 8, "Bringing it up today, step by step"**

- 💬 Unless REASONER_BACKEND=vllm is set by hand, every Phase C script loads the model inside the Python process. *Stops or misleads a re-run.* ([R-C-03](../reconciliation/register/C.md#r-c-03))
- 💬 The session script prints 'ready' even when its wait for the model server has timed out. ([R-E-08](../reconciliation/register/E.md#r-e-08))

**Belongs with no single section**

- 💬 The query that gave the nine demo diseases their names is in no script and was not shown run. ([R-E-66](../reconciliation/register/E.md#r-e-66))

<!-- register-addition:end -->

---
*Re-checked on 2026-11-14 against commit `57edc92`, the files under `data/` and `artifacts/`, and the four STATUS documents in `docs/status/`.*

*Next: [M12 · Discrepancy register & extension map](M12-register-and-extensions.md) — every recorded and unrecorded problem in one table, a reading order, and what retrieval over three steps would change.*
