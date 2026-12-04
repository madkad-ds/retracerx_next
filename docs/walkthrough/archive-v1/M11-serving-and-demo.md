# M11 · Serving & demo (Phase E) — the stack, the gates, and the demo's two faces

> **ReTraceRx walkthrough, module 11 of 12.** Prev: [M10 · The evaluation matrix](M10-evaluation-matrix.md) · Next: [M12 · Discrepancy register & extension map](M12-register-and-extensions.md).

---

## Big picture

Phase E turns the pipeline into a runnable thing: **two containers** (Neo4j with the filtered graph + APOC; vLLM serving Qwen3.5-9B FP16 under a digest pin) plus a **host application** — a FastAPI service that imports the agent *in-process*, and a Streamlit explorer that talks to it over HTTP. The demo has two faces: an **evidence-subgraph explorer** (disease → ranked candidates → cited paths rendered as an interactive subgraph beside the triples and sources, with disambiguation and abstention as first-class outcomes) and a **grounded-vs-ungrounded contrast** (the same disease with and without the graph — verifiable citations vs confident zero-citation answers).

Fair warning: this phase carries the repo's **largest cluster of unrecorded discrepancies**, because the cleanup commits that removed the report also removed working files the scripts still reference.

## Concept 1: the gate chain — Phase A's discipline, applied to deployment

Deployment is gated the same way data was:

1. **`e0_preflight.py`** — the *input* gate: 43 checks, file-and-shape only, no model loads (it's stdlib-importable on purpose, so it runs before the venv is even complete). HARD checks include: contract docs present and versioned; `compute_path_id` and the four b6 tools exist (by regex — see callouts); whitelist CSV has exactly 1,565 rows; per-split KGE model + meta + holdout positives exist; Neo4j binds + APOC present; the serve script carries a `vllm/vllm-openai@sha256:` digest; `nvidia-smi` reports ≥ 22,000 MiB; the C3/C8 dashboard inputs exist for every split. The committed run (`data/phaseE/e0_preflight.json`) passed: 0 hard, 4 soft.
2. **`e1_up.sh`** — bring-up (but see the first callout).
3. **`e1_healthcheck.py`** — the *live* gate (committed run: 11/11): the served model identifies as Qwen3.5-9B (read from `/v1/models`' `root` field, since the id is renamed to `reasoner`); a guided-JSON request parses and contains no "Thinking Process"; **two identical calls return byte-identical text** — determinism verified live, not assumed; Neo4j answers over Bolt, `apoc.version()` works, and the leakage probe `MATCH ()-[r:DRG_DIS__INDICATION]-() RETURN count(r)` returns **0** (the filtered-variant assertion, now enforced at serve time too); GPU ≥ 22,000 MiB total with ≥ 3.0 GB free for KV-cache.

`e0_config.py` is the Phase-E single source of truth (ports 8000/7687/7474/8080/8501; GPU budget facts: 18.1 GB FP16 weights resident, ≥3 GB KV headroom; the leakage probe label; `HEADLINE_SPLIT = disease_cold`). Characteristically, it *derives* rather than hardcodes where it can: `resolve_vllm_image()/api_key()/served_model_name()` regex-parse the serve script, so the script stays the one place the digest lives.

## Concept 2: the stack as it actually runs

- **vLLM**: `c1_serve_vllm_fp16.sh` does a raw `docker run -d --rm --name retracerx-vllm` — digest-pinned image, `--served-model-name reasoner --dtype float16 --max-model-len 8192 --seed 20260727 --gpu-memory-utilization 0.90 --enable-prefix-caching`, API key from `VLLM_API_KEY` (default `retracerx-local`), HF cache mounted. Clients reach `http://localhost:8000/v1` as model **`reasoner`** with a Bearer key.
- **Neo4j**: the container from M5, *assumed to already exist* — `neo4j_env.sh` only `docker start`s it, waits for Bolt, exports `NEO4J_*`, and prints (never fails on) APOC version, the 50-type count, and the `_Meta` marker.
- **Host app**: `uvicorn e2_api:app --port 8080` (run from `scripts/` or with it on `PYTHONPATH`) and `streamlit run scripts/e4_ui.py --server.port 8501`. Over SSH: forward 8080 and 8501. The API is deliberately local-only — no auth, no CORS, bind 127.0.0.1.

## Concept 3: the API and the UI carry the semantics through

**`e2_api.py`** imports `run_agent`, `run_ungrounded`, `run_ungrounded_pool`, and `b6_tools` directly — the service is the agent, not a proxy. Endpoints: `GET /health` (backend/model/warnings), `POST /link`, `POST /contract` (link-if-needed + raw contract; 422 on an unconfident link), `POST /repurpose` (grounded or ungrounded `free`/`pool` variants, `split`, `mode` = `whitelist` default or `plus_true`, `top_k`). Design notes that reflect the whole project's values: a **low-confidence link returns `needs_disambiguation` + alternatives** rather than guessing; **abstention passes through untouched** (`{abstain, abstain_reason}`); blocking work runs in a thread pool with a 180 s timeout → 504; results are **deep-copied so the b6 in-process caches stay read-only** (D-B21 enforced at the API layer); startup warms the agent once on type 2 diabetes. Drug names are joined on from the whitelist CSV for display.

**`e4_ui.py`** never imports the agent — pure HTTP client, `st.cache_data` everywhere (safe *because* responses are deterministic). Flow: `/link` → disambiguation buttons if no `graph_id` → grounded `/repurpose` + `/contract` → build a `path_id → path` lookup (this is how the agent's `cited_path_ids` become displayable evidence) → per candidate, a badge: **"verified citations"** (faithful), **"fabricated citation caught"** (`hallucinated_path_ids` non-empty — structurally shouldn't occur; the UI would surface a verifier catch), or **"abstained at pick"** — plus a pyvis subgraph of the cited paths (node types guessed from id prefixes: MONDO→disease, ENSG→gene, CHEMBL/DRUGBANK→drug) beside the `nl_evidence`, triples, and source chips. A toggle fetches the ungrounded `free` ranking, each pick marked "0 citations".

## Files to read

1. `scripts/e0_config.py` — read top to bottom; it's the map of everything Phase E touches.
2. `scripts/e0_preflight.py` and `scripts/e1_healthcheck.py` — the two gates; note which checks are HARD vs SOFT.
3. `scripts/e2_api.py` — `_call`, the `Req` model, the dispatch in `/repurpose`.
4. `scripts/e4_ui.py` — the contract-join that turns citations into evidence panels.
5. `scripts/c1_serve_vllm_fp16.sh`, `scripts/serve_env.sh`, `scripts/neo4j_env.sh` — the operational truth (vs `e1_up.sh`'s aspiration).

## Discrepancy callouts

- 🔴 **`e1_up.sh` cannot run as committed.** It invokes `docker compose -f scripts/docker-compose.phaseE.yml up`, and **the compose file is not in the tree** (README references it too). `e5_dashboard.py` and `e6_pick_demos.py` are likewise README-documented (the demo-disease picker even has a worked command line) but **absent**. The stack that actually works is plain `docker run` via `c1_serve_vllm_fp16.sh` + `neo4j_env.sh`. Same cleanup-commit family as the missing report, D8, and `paired_summary.csv` producer.
- 🔴 **`e1_up.sh`'s "next steps" are wrong even where it would run**: it prints `uvicorn api.main:app` and `streamlit run ui/app.py` — neither exists; the real entry points are `e2_api:app` and `scripts/e4_ui.py`.
- 🔴 **Env-var name mismatch**: `e0_config.py` reads `NEO4J_PASS`; `neo4j_env.sh` exports `NEO4J_PASSWORD`. It works only because both default to `retracerx` — set a non-default password via the env script and `e0_config` silently keeps the default.
- 🔴 **The readiness probe ignores the API key**: `e1_up.sh` polls `/v1/models` with no Authorization header, so against the key-protected server it 401s until the 120×5 s timeout — the stack can be healthy and the probe still "fail".
- 🔴 **`--rm` vs `docker start`**: the vLLM container is run with `--rm`, so once stopped it's deleted — `serve_env.sh`'s recovery path (`docker start retracerx-vllm`) can never work; you must re-run the serve script (which needs `HF_TOKEN` and a populated HF cache).
- 🔴 **Dead code in the serve script**: `IMAGE` is assigned twice (the digest line wins), `BACKEND=xgrammar` is computed and never passed, and the usage comment cites the pre-flattening `phaseC/stretch/S1_serving/` path.
- ⚠ **Credentials are hardcoded by design but worth knowing**: vLLM key `retracerx-local` and Neo4j `neo4j/retracerx` appear in multiple scripts; fine for a localhost demo, not for anything exposed.
- ⚠ **The UI always runs in `whitelist` mode** (it never sends `mode`, and the API defaults to `whitelist`): the demo answers the *deployment* question, while the report's headline capability numbers are `plus_true`. Not a bug — but know which question the demo is answering. Also minor: `e0_preflight` checks code by regex (e.g. "does `b5_serialize.py` contain `def compute_path_id`"), not by import — renames pass, behavioral breaks don't fail it.

---

*Next (final): [M12 · Discrepancy register & extension map](M12-register-and-extensions.md) — every ⚠/🔴 in one table with severity, the recommended reading order, and what 3-hop retrieval would actually touch.*
