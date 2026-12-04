# M2 · Repo anatomy & run order — how a flat folder encodes a five-phase pipeline

> **ReTraceRx walkthrough, module 2 of 12.** Prev: [M1 · The thirty-second system](M01-thirty-second-system.md) · Next: [M3 · Data sources & identity](M03-sources-and-identity.md).

---

## Big picture

There is no package structure. Every executable stage is one file in `scripts/`, named `<phase><stage>_<what>.py` — `a7_leakage_holdout.py`, `b4_rank.py`, `c2_agent.py`. The repo ships **code, configuration, manifests, and small frozen artifacts**; bulk data (the graph, the Neo4j store, trained models, FAISS indexes) is gitignored and regenerates from pinned inputs. Reading the `scripts/` listing *is* reading the pipeline — once you know the run order, which is not alphabetical.

## Concept 1: the run order and its two inversions

**`A → D1/D2 → B → C → D3–D8 → E`**

| phase | what it produces |
|---|---|
| **A** (a1–a8) | filtered graph in Neo4j, `kge_triples.tsv`, frozen `data/holdout/`, 1,565-drug whitelist, crosswalks |
| **D1/D2** | per-split RotatE models (`artifacts/kge_rotate_*`) |
| **B** (b0–b7) | linker, 2-hop retriever, ranker, contract v1.0, `b6_tools` |
| **C** (c0–c8) | agent + verifier, baselines, faithfulness + calibration results |
| **D3–D8** | stratified metrics, discrimination, the ablation matrix, bootstrap/paired CIs, error analysis |
| **E** (e0–e4) | preflight, container stack, FastAPI, Streamlit UI |

Two orderings are non-obvious and load-bearing:

1. **The KGE is trained before Phase B exists**, because B4's ranker calls it as a feature (`score_pair`). So Phase D is split: D1/D2 run early, D3–D8 run late.
2. **The evaluation matrix is completed after Phase C**, because its grounded/ungrounded columns come from the agent. `c5_run.py` injects Phase-C rankers into the frozen Phase-D harness (M9) rather than the harness importing Phase C — the dependency arrow never reverses.

## Concept 2: two environments, four lockfiles, two seeds

- **`.venv-data`** (Python 3.12) runs Phases A–D; **`.venv-serve`** runs Phase E (built by `e0_bootstrap.sh`, which installs the Phase-C lock and then adds serving deps *under a torch constraint* so the pin cannot move).
- Lockfiles accrete by phase: `requirements-data.lock` (A: polars, duckdb, pykeen, torch 2.13.0, neo4j driver) → `-phaseB.lock` (+ faiss-cpu, rapidfuzz, sentence-transformers, transformers 4.57.6) → `-phaseC.lock` (transformers **5.14.1**, xgrammar, accelerate, httpx) → `-serve.lock` (+ fastapi, uvicorn, streamlit, pyvis, openai).
- **Seed 20260727** governs splits, bootstraps, sampling, and vLLM; **seed 42** is the KGE training seed. Greedy decoding + 20260727 is what makes agent replays byte-identical.

## Concept 3: shared modules — the import spine

A few files are *libraries* other stages import; these are the coupling points to know before editing anything:

- `a2_common.py`, `a3_common.py` — paths, expected counts, `composite_type()`; shared between emitters and verifiers so naming can't drift.
- `b5_serialize.py` — exports `compute_path_id`, imported (never reimplemented) by `c2_agent` and `c3_verify`. The single most protected function in the repo.
- `b6_tools.py` — the three agent tools; imported by C and by `e2_api`.
- `d3_evaluate_kge.py` — effectively a library: `d4_harness`, `d5b_auroc_kge`, and `check_holdout_negatives` import its loaders and metrics (importing it pulls in torch + pykeen).
- `c0_config.py` / `e0_config.py` — per-phase "single sources of truth" for pins and paths. **They do not import each other**; `e0_config` restates C's constants as literals and regex-parses the vLLM serve script for the image digest, API key, and served model name.

## Technical detail

**Session preamble** (everything assumes it; scripts use bare relative paths, so always run from the repo root):

```bash
export PATH="$HOME/.local/bin:$PATH"
source .venv-data/bin/activate && source scripts/okg_env.sh   # (.venv-serve + serve_env.sh for Phase E)
export PYTHONPATH="$PWD/scripts"
docker start retracerx-neo4j && source scripts/neo4j_env.sh   # when the graph is needed
```

Note the asymmetry: `c0_config.REPO_ROOT` defaults to `os.getcwd()` while `e0_config.REPO` is derived from the file's own location — one more reason "run from repo root" is a hard rule for A–D.

**Committed vs regenerated:**

| committed | gitignored (regenerated) |
|---|---|
| `data/manifest/` (decisions, manifests, censuses), `data/holdout/` (splits, crosswalks, removal ledger), `data/gold/`, `data/retrieval/` configs + metrics, `data/phaseC|phaseE/` results, `artifacts/` metadata + stats, `docs/` | `data/okg_cache/`, `data/canon/`, `data/kge_triples.tsv`, `neo4j/data|import/`, `*.pkl` (trained models), FAISS index, `logs/`, `.venv-data/` |

**Non-stage files** you'll see in `scripts/`: env shells (`okg_env.sh`, `neo4j_env.sh`, `serve_env.sh`, `b0_env_phaseB.sh`), standalone diagnostics (`check_a8_reachability.py`, `check_holdout_negatives.py`), a debug helper (`dump_c5_evaluate_head.sh`), and superseded script generations (`a1_pin_okg.py` vs `a1_pin_okg_2.py` — covered in M3).

## Files to read

1. `README.md` §"Reproduce the pipeline (run-order)" — the dependency spine in the authors' words.
2. `scripts/e0_config.py` and `scripts/c0_config.py` — read both headers; notice they restate rather than share.
3. `.gitignore` and `ls data/manifest/` — internalize the committed/regenerated boundary.
4. `scripts/e0_bootstrap.sh` — how the serve venv is built so the torch pin can't drift.

## Discrepancy callouts

- 🔴 **The Phase C STATUS describes a layout that no longer exists.** It places scripts under `phaseC/scripts/` with a `phaseC/stretch/{S1_serving, property_tool}/` tree; the repo was later flattened into `scripts/`. More importantly, the STATUS lists C7's deliverables (`c7_generate.py`, `c7_aggregate.py`, `c7_rubric.md`) and the stretch serving/property-tool files as "built and parked" — **none of them are in the tree**. Only `c1_serve_vllm_fp16.sh` survived the flattening (and `e0_config.py` still probes the legacy `phaseC/stretch/S1_serving/vllm.env` path).
- 🔴 **README overstates the torch pin.** It says `torch 2.13.0+cu130 (pinned in the lockfiles)`; all four locks pin `torch==2.13.0` **without** the `+cu130` local tag (the CUDA build comes from the install index, not the lock — Phase C's failure log C1-3 explains why the tag can't live in a lock).
- 🔴 **pyarrow disagrees across locks**: 25.0.0 in the data/phaseB locks vs 24.0.0 in the serve lock. Harmless today, but the two venvs do not read parquet with the same code.
- ⚠ The Phase A STATUS's script inventory predates later renames/additions (it lists `a1_keycoverage.py`, which was retired by decision D28 and is absent) — the tree, not the inventory, is current.

---

*Next: [M3 · Data sources & identity](M03-sources-and-identity.md) — OptimusKG, repoDB, Broad, and the identifier problem that consumes stages A1–A6.*
