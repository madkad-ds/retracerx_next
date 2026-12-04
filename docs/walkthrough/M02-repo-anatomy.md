# M2 · Repo anatomy & run order — how one flat folder holds a five-phase pipeline

> **ReTraceRx walkthrough, module 2 of 12.** Prev: [M1 · The thirty-second system](M01-thirty-second-system.md) · Next: [M3 · Data sources & identity](M03-sources-and-identity.md)

<!-- register-addition:start -->

> **Added 4 December 2026.** This module has been compared with the reconciled register in [docs/reconciliation/](../reconciliation/REGISTER.md). 5 statements below carry a correction note directly underneath, and 7 further points are listed in the last section, "Corrections and additions from the reconciled register". The text written on 14 November 2026 is unchanged.

<!-- register-addition:end -->

## The short version

All the code is in one folder, [scripts/](../../scripts/), with no sub-folders. Each file's name starts with a letter and a number that say which phase and stage of the project it belongs to, so `a7_leakage_holdout.py` is Phase A, stage 7. The phases are not run in alphabetical order. The real order is **A, then the first two stages of D, then B, then C, then the rest of D, then E**.

The repository stores the code, the settings and the small result files. It does not store the large things: the knowledge graph, the graph database, the trained models or the search index. So after downloading the repository you can read every result the project reported, but you cannot re-run any stage until you rebuild those large files from Phase A onward on a machine with a suitable graphics card.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "you cannot re-run any stage until you rebuild those large files from Phase A onward". This is true only in part. Some late analysis steps can be re-run straight after a download, because they read only the stored per-question tables in the folder artifacts/d4_harness (one row per exam question and system, giving the rank of the true drug). They are d7_bootstrap_ci.py, which works out the uncertainty ranges, and c5_paired_delta.py, which compares two systems question by question and only prints its result. The error-analysis script d8_error_analysis.py is the same, once it has been committed. These need the Python environment, but no graph, graph database or trained model.

<!-- register-addition:end -->

## Words used in this module

- **Script**: one file of code that is run as a single step.
- **Virtual environment**: a private folder of installed Python software, so that one project's software versions do not interfere with another's. This project uses two, called `.venv-data` and `.venv-serve`.
- **Lockfile**: a text file listing the exact version of every installed software package, so the same set can be installed again later. An exact version in such a file is called a **pin**.
- **Import**: one code file loading and using code from another. If file X imports file Y, changing Y can break X.
- **Seed**: a fixed starting number given to anything that uses randomness, so it makes the same "random" choices every time.
- **Container**: a packaged, self-contained program run by a tool called Docker. This project runs two programs that way.
- **Neo4j**: the graph database program that stores the knowledge graph and answers path searches (M5).
- **vLLM**: the program that loads the language model onto the graphics card and answers requests to it (M8, M11).
- **GPU**: a graphics card, needed here to run the language model and to train the statistical baseline. Its memory is called VRAM.
- **Tracked file**: a file that Git, the version-history tool, saves in the repository. A file listed in `.gitignore` is deliberately not saved.
- **Repository root**: the top folder of the repository, the one that contains `README.md`.
- **Embedding model (KGE)**: the statistical baseline from M1 that learns a list of numbers for every node in the graph and predicts missing edges from them. The project's documents call it the KGE, for knowledge-graph embedding (M6).
- **Harness**: the single piece of scoring code that every system is tested with (M9).

## 1. Everything is in one folder, and the file name tells you where it belongs

The top level of the repository:

| folder or file | what it holds |
|---|---|
| [scripts/](../../scripts/) | All 86 code files, in one flat list |
| [data/](../../data/) | Small input files, bookkeeping files, the exam questions, and results from Phases B, C and E |
| [artifacts/](../../artifacts/) | Results and small metadata files from Phase D |
| [docs/](../) | The format agreement between search and reasoning (M7), the four STATUS documents, and this walkthrough |
| `requirements-*.lock` | Four lockfiles (section 3) |
| [README.md](../../README.md), two `.svg` pictures | The public summary and two architecture diagrams |

Inside [scripts/](../../scripts/), read the first letter and number of a file name as "phase and stage":

| phase | files | what the phase produces | modules |
|---|---|---|---|
| A. Data | `a1_` to `a8_` (39 files) | The cleaned graph, loaded into Neo4j with the answer edges removed; the exam questions; the list of 1,565 candidate drugs; lookup tables between naming systems | M3, M4, M5 |
| D, early. Baseline model | `d1_assemble_kge_data.py`, `d2_train_kge.py`, `d2_verify_ranking.py` | One trained embedding model per exam | M6 |
| B. Retrieval | `b0_` to `b7_` (12 files) | Disease-name matcher, two-hop graph search, scoring, the evidence format, three helper functions for the agent | M7 |
| C. Agent | `c0_` to `c8_` (14 files) | The agent, the citation checker, the comparison systems, and the measurements of fabrication and abstention | M8, M9 |
| D, late. Results | `d3_evaluate_kge.py`, `d4_harness.py`, `d5b_auroc_kge.py`, `d7_bootstrap_ci.py` | Scores for every system, with their uncertainty ranges | M10 |
| E. Serving | `e0_` to `e4_` (8 files) | Start-up checks, the two containers, a programming interface and a web page | M11 |

Four things about the naming will otherwise confuse you.

**Some stage numbers have no file.** There is no `c4`, `c7`, `d6`, `e3`, `e5` or `e6` file. (The `d8` file, `d8_error_analysis.py`, was missing until the project's author supplied it on 2026-11-14.) Stage C4 (the citation restriction) is a few lines inside `c1_reasoner.py` and `c2_agent.py`, not a file of its own. Stage D6 (the table comparing all systems) was put together by hand from what the other Phase D scripts printed to the screen. Stage C7 (people scoring the agent's suggestions without knowing which system made them), the Phase E dashboard (`e5`) and the one-off demo picker (`e6`) were dropped on purpose. The others are described in project documents but are not in the repository. See the discrepancies section for each.

**A prefix names what the file is for, not always when it ran.** `a5_key_probe.py`, `a6_dis_headroom.py` and `a6_freeze_keys.py` were run during stage A2, because they measure things that stages A5 and A6 would later depend on. The Phase A STATUS document lists their output files under stage A2.

**A few files exist in two versions.** `a1_pin_okg.py` and `a1_pin_okg_2.py`, `a1_census_okg.py` and `a1_census_okg_2.py`, `a2_source_policy.py` and `a2_source_policy_2.py`. M3 explains which of each pair is the one to use.

**Some files are not pipeline stages at all:**

| kind | files |
|---|---|
| Settings loaded into your command-line session | `okg_env.sh`, `neo4j_env.sh`, `serve_env.sh` |
| Environment builders | `b0_env_phaseB.sh`, `e0_bootstrap.sh` |
| Shared code that other scripts import | `a2_common.py`, `a3_common.py`, `c0_config.py`, `e0_config.py` |
| One-off investigations kept for the record | `a1_diag_gene.py`, `a2_diag_undirected.py`, `a2_diag_dis_keys.py`, `a8_edgeless_check.py`, `a8_reachability_check.sh`, `check_a8_reachability.py`, `check_holdout_negatives.py`, `dump_c5_evaluate_head.sh` |
| Quick "does it start" tests | `c1_smoke_reasoner.py`, `c2_smoke_agent.py`, `e2_smoke_api.py`, `d2_verify_ranking.py` |
| A builder of a miniature fake dataset for testing stage A2 | `a2_fixture.py` |

## 2. The run order, and the two places it is not what you would guess

The order is: **A, then D1 and D2, then B, then C, then D3 to D7, then E.**

Phase D is split in two, and there are two reasons.

**The embedding model has to exist before Phase B.** The scoring step in Phase B ([b4_rank.py](../../scripts/b4_rank.py)) combines three numbers for each candidate drug, and one of them is the embedding model's score for that drug and disease. So the model must be trained first. That is why stages D1 (prepare its training data) and D2 (train it) run straight after Phase A. The project trains each model once and reuses the same saved file everywhere a score is needed, so there is never a second copy that could differ.

**The results table cannot be finished until Phase C.** Two of the systems being compared, the grounded agent and the ungrounded language model, are built in Phase C. So the scoring stages of Phase D run last.

The way those Phase C systems are scored is worth knowing now. The scoring code, [d4_harness.py](../../scripts/d4_harness.py), was written in Phase D and then treated as finished. Phase C does not edit it. A small separate file, [c5_run.py](../../scripts/c5_run.py), loads the scoring code, adds the Phase C systems to its list of things it can score, and then runs it unchanged. The benefit is that the embedding model's scores from before Phase C can be reproduced exactly afterwards, which shows the scoring did not quietly change. M9 covers this.

## 3. Two Python environments, four lockfiles, two containers

**Two environments.** `.venv-data` is used for Phases A to D. `.venv-serve` is used for Phase E. Both use Python 3.12. Neither folder is stored in the repository; you create them.

**Four lockfiles.** Each phase added software, and a new lockfile was saved each time, so each file contains everything in the one before it plus more.

| lockfile | packages | what it added | notable versions |
|---|---|---|---|
| [requirements-data.lock](../../requirements-data.lock) | 78 | Phase A and D: data handling, the Neo4j connector, the embedding-model library | `polars 1.42.1`, `pykeen 1.11.1`, `torch 2.13.0`, `neo4j 6.2.0`, `pyarrow 25.0.0` |
| [requirements-phaseB.lock](../../requirements-phaseB.lock) | 92 | Disease-name matching | `faiss-cpu 1.14.3`, `rapidfuzz 3.14.5`, `transformers 4.57.6` |
| [requirements-phaseC.lock](../../requirements-phaseC.lock) | 132 | The agent and the citation restriction | `langgraph 1.2.10`, `xgrammar 0.2.3`, `transformers 5.14.1` |
| [requirements-serve.lock](../../requirements-serve.lock) | 166 | The web page and programming interface | `fastapi 0.141.1`, `streamlit 1.61.1`, `openai 2.53.0`, `pyarrow 24.0.0` |

Two points about how these files come to exist. First, they are snapshots, not recipes: each was produced by installing software and then asking the installer to list what ended up installed. Second, one package matters more than the rest. `torch` is the library that runs models on the GPU, and installing other packages can silently replace it with a different build. Every environment-building script therefore checks the `torch` version before and after it installs anything, and stops if it moved ([b0_env_phaseB.sh](../../scripts/b0_env_phaseB.sh#L14-L26), [e0_bootstrap.sh](../../scripts/e0_bootstrap.sh#L35-L53)).

Notice also that `transformers`, the library that loads language models, jumps from version 4.57.6 to 5.14.1 between Phase B and Phase C. The language model used in Phase C was too new for the older version.

**Two containers.** Neo4j runs in a container named `retracerx-neo4j`, and vLLM runs in one named `retracerx-vllm`. Everything else runs directly on the machine from the Python environments and talks to the containers over local network ports. The vLLM container is started from an exact, fingerprinted copy of its software, so that a later update to vLLM cannot change the system's behaviour ([c1_serve_vllm_fp16.sh line 24](../../scripts/c1_serve_vllm_fp16.sh#L24)).

**Hardware.** The README asks for one GPU with at least 24 GB of memory, and the start-up check refuses anything under about 22 GB ([e0_config.py line 29](../../scripts/e0_config.py#L29)). The language model's weights take about 18 GB. The machine the project was actually built on had a larger card: the recorded start-up check shows 45.0 GB ([e1_healthcheck.json](../../data/phaseE/e1_healthcheck.json)).

## 4. What is stored in the repository, and what you must rebuild

The file [.gitignore](../../.gitignore) lists what is deliberately left out. The table shows both sides.

| stored in the repository | not stored; must be rebuilt or downloaded |
|---|---|
| [data/manifest/](../../data/manifest/): 31 bookkeeping and decision files | `data/okg_cache/`: the downloaded knowledge graph (877 MB per the Phase A record) |
| [data/holdout/](../../data/holdout/): the exam questions, the list of removed edges, the candidate lists, the lookup tables | `data/canon/`: the cleaned copy of the graph |
| [data/gold/](../../data/gold/): the known drug–disease pairs | `data/kge_triples.tsv`: the graph written out as 21.7 million lines for training |
| [data/sources/](../../data/sources/): three downloaded source files | `neo4j/`: the graph database's own storage |
| [data/retrieval/](../../data/retrieval/): search settings and search results | `data/retrieval/faiss_disease.index` and its companion table: the index used for meaning-based name matching |
| [data/phaseC/](../../data/phaseC/), [data/phaseE/](../../data/phaseE/): fabrication, abstention and start-up check results | any file ending `.pkl`: the trained embedding models |
| [artifacts/](../../artifacts/): per-system scores, per-question ranks, uncertainty ranges, training metadata | any file ending `.tsv.gz`: the compressed tables the model library writes inside each model's data folder |
| | `logs/`, `.venv-data/` |

What this means in practice:

- **You can check every reported number without running anything.** The result files are all there. M1 and M10 point to them.
- **You cannot re-run retrieval, the agent or any scoring from a fresh download.** Each of those needs the graph database and a trained model, and neither is stored. The model data folders under [artifacts/kge_data/](../../artifacts/kge_data/) look complete but each contains only a 1.4 KB header file named `base.pth`. Nothing else in those folders was ever committed.
- **Rebuilding starts at Phase A.** The graph is downloaded again from its public archive and checked against the fingerprints stored in [okg_manifest.json](../../data/manifest/okg_manifest.json) (M3).

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "The graph is downloaded again from its public archive and checked against the fingerprints stored in [okg_manifest.json]". This is not right. No script compares a fresh download with the SHA-256 fingerprints stored in the download manifest okg_manifest.json. The download script that works, a1_pin_okg_2.py, compares only the release number with the stored manifest, checks each file against the checksum the public archive publishes (which disagrees for 27 of the 41 files), and then writes the manifest afresh. It needs the options --all (the default set is 9 files, the stored manifest lists 41) and --allow-checksum-dispute. To confirm the bytes are unchanged, compare the rewritten manifest's sha256 values with the committed ones. Register rows: [R-A1-01](../reconciliation/register/A1.md#r-a1-01), [R-A1-03](../reconciliation/register/A1.md#r-a1-03), [R-A1-04](../reconciliation/register/A1.md#r-a1-04).

<!-- register-addition:end -->

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "each contains only a 1.4 KB header file named `base.pth`. Nothing else in those folders was ever committed.". This is true only in part. Each of the three folders (one per exam) holds three committed files: a header file base.pth of about 1.4 KB in a train_factory sub-folder, a second one in a test_factory sub-folder, and a small summary file d1_meta.json written by the data-assembly script, which records the number of training rows and of exam pairs that can and cannot be scored. The large tables the headers belong to end in .tsv.gz and are not stored. The conclusion stands: the folders cannot be used for training or ranking as they are.

<!-- register-addition:end -->

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "You cannot re-run retrieval, the agent or any scoring from a fresh download.". This is true only in part. This is true of the steps that produce a system's ranks: d3_evaluate_kge.py, d5b_auroc_kge.py and the scoring code d4_harness.py load a trained embedding model, and the agent needs the graph database and the language model. It is not true of the steps that work on ranks already stored. The uncertainty-range script d7_bootstrap_ci.py and the system-comparison script c5_paired_delta.py read only the stored per-question tables in artifacts/d4_harness, so they run from a fresh download once the Python environment is installed. So will the error-analysis script d8_error_analysis.py, once committed.

<!-- register-addition:end -->

## 5. The files that other files depend on

Most scripts stand alone: they read files and write files. A few are loaded by other scripts, so a change to one of them reaches further than it looks. Know these before you edit anything.

| shared file | who loads it | why it matters |
|---|---|---|
| [a2_common.py](../../scripts/a2_common.py), [a3_common.py](../../scripts/a3_common.py) | The stage A2 and A3 scripts and their checkers | The scripts that write files and the scripts that check them take names and helper functions from the same place, so the two cannot drift apart |
| [b5_serialize.py](../../scripts/b5_serialize.py) | [c2_agent.py](../../scripts/c2_agent.py#L44), [c3_verify.py](../../scripts/c3_verify.py#L31), [b6_tools.py](../../scripts/b6_tools.py#L24) | Holds `compute_path_id`, the function that fingerprints an evidence path (M1, section 3). The agent and the checker must use this one copy. If there were two copies and they differed slightly, every real citation would look invented |
| [b6_tools.py](../../scripts/b6_tools.py) | The agent, the fabrication measurement, the ungrounded comparison, the programming interface | The only doorway from Phases C and E into the search code |
| [d3_evaluate_kge.py](../../scripts/d3_evaluate_kge.py) | [d4_harness.py](../../scripts/d4_harness.py#L39), [d5b_auroc_kge.py](../../scripts/d5b_auroc_kge.py#L30), [check_holdout_negatives.py](../../scripts/check_holdout_negatives.py#L23) | It is a stage, but the later scoring scripts reuse its loading and scoring functions. Loading it also loads the heavy model libraries |
| [d4_harness.py](../../scripts/d4_harness.py) | [c5_run.py](../../scripts/c5_run.py#L14) | The scoring code described in section 2 |
| [c0_config.py](../../scripts/c0_config.py) | The Phase C scripts | Phase C's file locations, model name, seed and limits |
| [e0_config.py](../../scripts/e0_config.py) | The Phase E checks and the programming interface | Phase E's file locations, ports and limits |

The last two do the same job for different phases and **do not share anything**. `e0_config.py` repeats Phase C's values by typing them out again, and it finds the vLLM software fingerprint, the access key and the model's served name by searching the text of the start-up script ([e0_config.py lines 83 to 141](../../scripts/e0_config.py#L83-L141)). If you change one of those values in one place, check the other.

## 6. The fixed starting numbers (seeds)

| seed | where it is used |
|---|---|
| 20260727 | Choosing the exam questions ([a7_leakage_holdout.py line 68](../../scripts/a7_leakage_holdout.py#L68)); every request to the language model ([c0_config.py line 75](../../scripts/c0_config.py#L75), [c1_serve_vllm_fp16.sh line 37](../../scripts/c1_serve_vllm_fp16.sh#L37)); the uncertainty ranges on recovery scores, fabrication rates and system-versus-system differences ([d7_bootstrap_ci.py line 35](../../scripts/d7_bootstrap_ci.py#L35), [c3_faithfulness_eval.py line 54](../../scripts/c3_faithfulness_eval.py#L54), [c5_paired_delta.py line 51](../../scripts/c5_paired_delta.py#L51)); choosing which paths to spot-check in the graph ([c3_verify.py line 141](../../scripts/c3_verify.py#L141)) |
| 42 | Training the embedding models ([d2_train_kge.py line 131](../../scripts/d2_train_kge.py#L131)) |
| 0 | The uncertainty ranges on the embedding model's ability to tell true pairs from failed ones ([d5b_auroc_kge.py line 60](../../scripts/d5b_auroc_kge.py#L60)); the shuffled-order comparison system ([d4_harness.py line 77](../../scripts/d4_harness.py#L77)) |

## How the code does it

**Start every session the same way.** The scripts assume a specific set-up, given in the [README](../../README.md#L108-L122):

```bash
# Phases A to D
export PATH="$HOME/.local/bin:$PATH"
source .venv-data/bin/activate && source scripts/okg_env.sh
export PYTHONPATH="$PWD/scripts"
docker start retracerx-neo4j && source scripts/neo4j_env.sh   # when the graph is needed
```

For Phase E, activate `.venv-serve` instead and also run `source scripts/serve_env.sh`, which starts both containers and waits for them.

What each line is for:

- `source .venv-data/bin/activate` switches to the project's private Python software.
- `source scripts/okg_env.sh` sets three values that say where to download the graph from and where to keep it ([okg_env.sh](../../scripts/okg_env.sh)).
- `export PYTHONPATH="$PWD/scripts"` is what lets one script import another by its bare file name. Without it, the imports in section 5 fail.
- `source scripts/neo4j_env.sh` starts the database container if it is stopped, waits until it answers, and then prints two checks: that the path-search add-on (called APOC) is installed, and that the database holds exactly 50 kinds of relationship. Fifty means it is the version with the answer edges removed. Any other number triggers a printed warning that you may be on the unfiltered graph ([neo4j_env.sh lines 39 to 64](../../scripts/neo4j_env.sh#L39-L64)).

**Always run from the repository root.** Scripts in Phases A, B and D refer to files by paths such as `data/holdout/...`, which only resolve from the top folder. `c0_config.py` takes "the folder you are standing in" as the project location ([line 28](../../scripts/c0_config.py#L28)). `e0_config.py` instead works out the location from where the file itself sits ([line 18](../../scripts/e0_config.py#L18)), so only Phase E is safe to run from elsewhere.

**How the serving environment is built.** [e0_bootstrap.sh](../../scripts/e0_bootstrap.sh) creates `.venv-serve`, installs everything in the Phase C lockfile, records the `torch` version, installs the web packages while forbidding any change to `torch`, confirms `torch` did not move, and finally writes `requirements-serve.lock`.

## Files to read, in order

1. [README.md, "Reproduce the pipeline"](../../README.md#L104-L133): the run order in the author's words.
2. [.gitignore](../../.gitignore): fourteen lines that define what is missing from a fresh download.
3. [c0_config.py](../../scripts/c0_config.py) and [e0_config.py](../../scripts/e0_config.py): read both from the top. Notice they repeat each other.
4. [c5_run.py](../../scripts/c5_run.py): 23 lines showing how Phase C systems are added to the Phase D scoring code without editing it.
5. [e0_bootstrap.sh](../../scripts/e0_bootstrap.sh): how an environment is built so that `torch` cannot change.

## Discrepancies and traps

Marks: ⚠ = already recorded in the project's STATUS documents; 🔴 = found by this walkthrough and recorded nowhere else.

- 🔴 **The README lists files that are not in the repository.** Its layout section and run table name `e6_pick_demos.py`, `e5_dashboard.py`, `docker-compose.phaseE.yml`, scripts for stages D6 and D8 (written as `d3..d8_*.py`) and `ReTraceRx_Report.md` ([README lines 43 to 58](../../README.md#L43-L58), [line 152](../../README.md#L152)). None was present when this walkthrough was checked; the D8 script was supplied by the author afterwards and is now in `scripts/`. Two of these absences are deliberate, according to the project's author (2026-11-14): the dashboard (`e5_dashboard.py`) was judged unnecessary and dropped, and `e6_pick_demos.py` was a one-off helper used to prepare the demo examples and then removed because it was not needed afterwards. It was committed and deleted in commit `3ad9e38`, so it can still be read with `git show 3ad9e38^:scripts/e6_pick_demos.py`. The compose file and a D6 script appear in no commit, so they cannot be recovered from this repository. What needs correcting is therefore the README, which still lists all of them. The compose file matters more, because [e1_up.sh](../../scripts/e1_up.sh#L12) starts the containers through the missing compose file, so the README's Phase E instructions fail at that step. Checked with `git log --all --name-only`. See M12 register items A2 and A3.
- 🔴 **The README says `data/` and `artifacts/` are not stored; most of them are.** [README line 55](../../README.md#L55) labels both "generated / mounted (gitignored)". In fact 91 files under `data/` and 77 under `artifacts/` are tracked, and [.gitignore](../../.gitignore) excludes only the specific large items in section 4. The practical trap runs the other way: because the folders are there, the embedding-model data folders look usable when they hold only a header file. Checked with `git ls-files`.
- 🔴 **The Phase C STATUS document describes a folder layout that does not exist.** It places the Phase C code under `phaseC/scripts/` and extra material under `phaseC/stretch/`. The repository has only the flat [scripts/](../../scripts/) folder. The project's author confirms (2026-11-14) that a `phaseC/` folder was never created and the Phase C scripts have always lived directly in `scripts/`, so the paths in the STATUS document and in the comments below describe a layout that was planned and not used; nothing was moved or lost. Separately, the same document lists files as "built and parked" that are absent: `c7_generate.py`, `c7_aggregate.py`, `c7_rubric.md`, the files under `S1_serving/` other than the one start-up script, and the `property_tool/` files. None of them appears anywhere in the repository's history, so they were never committed here. For the three `c7_` files this is deliberate: the author confirms (2026-11-14) that the blinded-plausibility step (C7) was dropped, because the agent's results with a two-hop search did not justify it. The STATUS document still describes it as "deferred" with scripts ready. References to the unused layout remain in comments and usage notes: [c0_config.py lines 10, 97 and 99](../../scripts/c0_config.py#L97-L99), [c0_preflight.py line 28](../../scripts/c0_preflight.py#L28), [c1_smoke_reasoner.py line 15](../../scripts/c1_smoke_reasoner.py#L15), [c2_smoke_agent.py line 22](../../scripts/c2_smoke_agent.py#L22), [c1_serve_vllm_fp16.sh line 12](../../scripts/c1_serve_vllm_fp16.sh#L12). [e0_config.py line 80](../../scripts/e0_config.py#L80) still looks for a settings file at that location. Following any of those usage lines literally gives "file not found". This is M12 register item A4.
- 🔴 **The README says `torch 2.13.0+cu130` is pinned in the lockfiles; the lockfiles say `torch==2.13.0`.** See [README line 69](../../README.md#L69) and [line 181](../../README.md#L181). The suffix `+cu130` (meaning "built for version 13.0 of the GPU software") appears in none of the four lockfiles. What they do pin, next to `torch`, is the matching set of GPU libraries: fifteen `nvidia-…` packages in each file. The Phase C failure log explains that the suffix is a local label that an install command cannot request directly. The risk is small, but someone who copies `torch==2.13.0+cu130` from the README into an install command will get an error. This is the lockfile half of M12 register item B4.
- 🔴 **`pyarrow` is at a different version in the serving environment.** The data, Phase B and Phase C lockfiles pin `pyarrow 25.0.0`; the serving lockfile has `24.0.0` ([requirements-serve.lock line 106](../../requirements-serve.lock#L106)). `pyarrow` is the library that reads the project's `.parquet` data files. Nothing is known to break, but the two environments do not read those files with the same code. This is M12 register item C11.
- 🔴 **The serving lockfile is a record of one build, and re-running the builder overwrites it.** [e0_bootstrap.sh](../../scripts/e0_bootstrap.sh#L44-L46) installs the web packages (`fastapi`, `uvicorn`, `streamlit`, `pyvis`, `openai` and others) by name with no versions, then writes whatever was installed over `requirements-serve.lock` on [line 57](../../scripts/e0_bootstrap.sh#L57). So running the script on a later date can install newer web packages and replace the stored file. Only `torch` is protected. That is also how the `pyarrow` version came to differ: the script starts from the Phase C lockfile, which has 25.0.0, and the file it wrote afterwards has 24.0.0. To reproduce the serving environment exactly, install from the stored `requirements-serve.lock` directly. Listed in the [M12 register](M12-register-and-extensions.md).
- 🔴 **Third-party source files are stored in the repository, against the project's own notes.** [data/sources/](../../data/sources/) contains two annotation files from the Broad Institute and the full repoDB table. The Phase A STATUS document's licensing note says of the Broad files, "Ship the download script, not the file", because the file's own header restricts it to non-commercial use. The [README](../../README.md#L194-L200) says to bundle a `NOTICE` file with attributions and not to redistribute data without a licence to do so. There is no `NOTICE` or `LICENSE` file in the repository. Worth resolving before the repository is shared more widely. Listed in the [M12 register](M12-register-and-extensions.md).
- 🔴 **Code comments describe a smaller graphics card than the one the recorded run used.** Comments in [c0_config.py](../../scripts/c0_config.py#L73), [e0_config.py](../../scripts/e0_config.py#L24) and [c1_serve_vllm_fp16.sh](../../scripts/c1_serve_vllm_fp16.sh#L7), and the Phase C STATUS document, speak of a 24 GB card. The Phase A and D STATUS documents and the README name a larger one, and [e1_healthcheck.json](../../data/phaseE/e1_healthcheck.json) recorded 45.0 GB in total with 39.6 GB in use. The start-up script tells vLLM to reserve 90% of whatever card it finds ([line 36](../../scripts/c1_serve_vllm_fp16.sh#L36)), which accounts for the 39.6. So "runs in 24 GB" is the stated requirement, and no stored file shows a run on a card that size.
- 🔴 **"Seed 20260727 for all bootstraps" is not quite true.** The report (sections 8 and 9) says the uncertainty ranges use seed 20260727. The ranges for the embedding model's true-versus-failed-pair score use seed 0 ([d5b_auroc_kge.py lines 60 and 111](../../scripts/d5b_auroc_kge.py#L60)). The number of repetitions also differs between scripts: 2,000 in two of them, 10,000 in the other two. The results are still repeatable, since every seed is fixed; only the description is loose.
- ⚠ **The Phase A STATUS document's list of scripts is older than the folder.** It includes `a1_keycoverage.py`, which that same document records as retired and which is not present. Trust the folder listing.
- 🔴 **Small README slips.** The layout block names two of the four lockfiles. [Line 180](../../README.md#L180) has a stray file name pasted onto the end of a sentence. Neither affects use.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "The results are still repeatable, since every seed is fixed; only the description is loose.". This is true only in part. A fixed seed does not make every result repeat here. The uncertainty-range script d7_bootstrap_ci.py removes duplicate rows without keeping their order before it resamples, so the ends of its ranges move in about the third decimal place from one run to the next; the scores themselves do not move. The script that chooses the exam questions, a7_leakage_holdout.py, has the same weakness: a re-run with seed 20260727 gives a random exam of the same size (732 true pairs) but different pairs, so the stored files under data/holdout/splits are the only copy. Register rows: [R-D-39](../reconciliation/register/D.md#r-d-39), [R-A7-01](../reconciliation/register/A7.md#r-a7-01).

<!-- register-addition:end -->

## Where this is recorded

| statement | ID | document |
|---|---|---|
| Overall order: A, first part of D, B, C, rest of D | opening paragraph | [Phase C](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| One trained model, reused wherever a score is needed | D-D10, D-B14 | [Phase D](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md), [Phase B](../status/RETRACERX_PHASE_B_STATUS_COMPLETED.md) |
| Scoring code left unedited; Phase C systems added from outside | D-C9, C-7 | [Phase C](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| One scoring engine for all systems | D-D16, D-D17 | [Phase D](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| One shared path-fingerprint function | D-B18, D-C6 | [Phase B](../status/RETRACERX_PHASE_B_STATUS_COMPLETED.md), [Phase C](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| Exam-question seed 20260727 | D32 | [Phase A](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| Model-training seed 42 | D-D8 | [Phase D](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| Language-model seed and no randomness | D-C14 | [Phase C](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| `torch` protected during installs; `+cu130` is a local label | section 2; C1-3 | [Phase B](../status/RETRACERX_PHASE_B_STATUS_COMPLETED.md); [Phase C](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| `transformers` upgraded for the Phase C model | E-C2 | [Phase C](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| vLLM software fingerprinted | E-C5 | [Phase C](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| What `.gitignore` excludes | section 2 "Repo" | [Phase A](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| The three probe scripts ran at stage A2 | section 5 "Manifests" | [Phase A](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| `a1_keycoverage.py` retired | D28 | [Phase A](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| Phase C folder layout and "built and parked" files | sections 2 and 5 | [Phase C](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| Broad licensing note | section 7 "Non-blocking" | [Phase A](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| Development machine | section 2 "Box" | [Phase A](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |

<!-- register-addition:start -->

## Corrections and additions from the reconciled register (added 4 December 2026)

This section was added after the module was written. Nothing above it has been removed or reworded. Where a statement above needed a correction, a note beginning "Correction added" stands directly below the paragraph, list or table that holds it. The source is the reconciled register in [docs/reconciliation/](../reconciliation/REGISTER.md): a list of 397 checked points, made by comparing the records of the chats in which the project was built with the code, the stored files and this walkthrough. Each point has an identifier such as R-A7-01, which links to the full entry and its evidence.

### Statements in this module that are corrected

| Where | The module says | What is right | Register row |
|---|---|---|---|
| Section 4 | "The graph is downloaded again from its public archive and checked against the fingerprints stored in [okg_manifest.json]" | No script compares a fresh download with the SHA-256 fingerprints stored in the download manifest okg_manifest.json. The download script that works, a1_pin_okg_2.py, compares only the release number with the stored manifest, checks each file against the checksum the public archive publishes (which disagrees for 27 of the 41 files), and then writes the manifest afresh. It needs the options --all (the default set is 9 files, the stored manifest lists 41) and --allow-checksum-dispute. To confirm the bytes are unchanged, compare the rewritten manifest's sha256 values with the committed ones. | [R-A1-01](../reconciliation/register/A1.md#r-a1-01), [R-A1-03](../reconciliation/register/A1.md#r-a1-03), [R-A1-04](../reconciliation/register/A1.md#r-a1-04) |
| Section 4 | "each contains only a 1.4 KB header file named `base.pth`. Nothing else in those folders was ever committed." | Each of the three folders (one per exam) holds three committed files: a header file base.pth of about 1.4 KB in a train_factory sub-folder, a second one in a test_factory sub-folder, and a small summary file d1_meta.json written by the data-assembly script, which records the number of training rows and of exam pairs that can and cannot be scored. The large tables the headers belong to end in .tsv.gz and are not stored. The conclusion stands: the folders cannot be used for training or ranking as they are. | none |
| "The short version" | "you cannot re-run any stage until you rebuild those large files from Phase A onward" | Some late analysis steps can be re-run straight after a download, because they read only the stored per-question tables in the folder artifacts/d4_harness (one row per exam question and system, giving the rank of the true drug). They are d7_bootstrap_ci.py, which works out the uncertainty ranges, and c5_paired_delta.py, which compares two systems question by question and only prints its result. The error-analysis script d8_error_analysis.py is the same, once it has been committed. These need the Python environment, but no graph, graph database or trained model. | none |
| Section 4 | "You cannot re-run retrieval, the agent or any scoring from a fresh download." | This is true of the steps that produce a system's ranks: d3_evaluate_kge.py, d5b_auroc_kge.py and the scoring code d4_harness.py load a trained embedding model, and the agent needs the graph database and the language model. It is not true of the steps that work on ranks already stored. The uncertainty-range script d7_bootstrap_ci.py and the system-comparison script c5_paired_delta.py read only the stored per-question tables in artifacts/d4_harness, so they run from a fresh download once the Python environment is installed. So will the error-analysis script d8_error_analysis.py, once committed. | none |
| "Discrepancies and traps" | "The results are still repeatable, since every seed is fixed; only the description is loose." | A fixed seed does not make every result repeat here. The uncertainty-range script d7_bootstrap_ci.py removes duplicate rows without keeping their order before it resamples, so the ends of its ranges move in about the third decimal place from one run to the next; the scores themselves do not move. The script that chooses the exam questions, a7_leakage_holdout.py, has the same weakness: a re-run with seed 20260727 gives a random exam of the same size (732 true pairs) but different pairs, so the stored files under data/holdout/splits are the only copy. | [R-D-39](../reconciliation/register/D.md#r-d-39), [R-A7-01](../reconciliation/register/A7.md#r-a7-01) |

### Points this module did not have

Each line is the title of a register entry that is still open, which means the problem is still in the repository or could not be ruled out without running the project. Three marks say where the point was first written down: ⚠ in the project's own STATUS documents; 💬 in the chat records; 🔴 nowhere, it was found while the register was being built. "Stops or misleads a re-run" means that someone rebuilding the project from a fresh copy would be halted, or would get a different result without being told.

**Belongs with section 1, "Everything is in one folder, and the file name tells you where it belongs"**

- 💬 The miniature test dataset builder is in scripts/, not in the tests/ folder the re-run recipe names. ([R-A2-11](../reconciliation/register/A2.md#r-a2-11))

**Belongs with section 2, "The run order, and the two places it is not what you would guess"**

- 💬 The status document gives no order of commands for this step, and its next-steps section still treats it as not done. *Stops or misleads a re-run.* ([R-A8-18](../reconciliation/register/A8.md#r-a8-18))
- 💬 The Phase B status document has no run-order section; the commands exist only in chat replies. *Stops or misleads a re-run.* ([R-B-29](../reconciliation/register/B.md#r-b-29))
- 💬 Status document's re-run section stops after the first step and covers two of the three splits. *Stops or misleads a re-run.* ([R-D-35](../reconciliation/register/D.md#r-d-35))

**Belongs with section 4, "What is stored in the repository, and what you must rebuild"**

- 💬 The working download command is in no usage text or guide; one script prints it under the wrong file name. *Stops or misleads a re-run.* ([R-A1-03](../reconciliation/register/A1.md#r-a1-03))
- 💬 A re-run with the same seed gives a different random split, with the same row counts. *Stops or misleads a re-run.* *Fixing it would change a reported figure.* ([R-A7-01](../reconciliation/register/A7.md#r-a7-01))

**Belongs with no single section**

- 💬 Unless REASONER_BACKEND=vllm is set by hand, every Phase C script loads the model inside the Python process. *Stops or misleads a re-run.* ([R-C-03](../reconciliation/register/C.md#r-c-03))

<!-- register-addition:end -->

---
*Re-checked on 2026-11-14 against commit `57edc92`, the files under `data/` and `artifacts/`, and the four STATUS documents in `docs/status/`.*

*Next: [M3 · Data sources & identity](M03-sources-and-identity.md) — the three outside datasets the project is built from, and the work of making their different naming systems line up.*
