# ReTraceRx — Conversation record: Phase E (deployment, demo and report) — Part 9 of 12: evidence — chat texts 1 of 4

Word-for-word material for the Phase E conversation record (Parts 1–5, prefix
`RETRACERX_CHATDOC_E_Deploy_Demo_Report_`). Nothing here is new analysis, and everything is
reproduced as the chat left it.

## Appendix E — Texts that exist only as chat messages

All 47 assistant turns, in turn order, each reproduced with its own markup (App. E1–E47, over
Parts 9–12: E1–E14, E15–E25, E26–E35, E36–E47).

A line in square brackets inside a reproduced reply marks what was left out at that place: a
tool call of the assistant, a file it wrote or changed, a question widget. Scripts and documents
are not reproduced; §5.1 and §5.2 of Part 2 describe them. Commands to paste into the terminal
are part of the reply and stay in it; Appendix D (Part 6) lists where they stand.

The replies are reproduced as they were written. Where a later turn corrected one, or where
the documenter found a statement that the chat's own pastes do not bear out, that is recorded
in §8.3 and §8.5 of Part 4, not here.

### E1 — Steps for E0 and E1 (turn 1)

Reply to turn 0. The closing text of the reply, after its tool calls and the six files it wrote. Before it the reply holds only one-line remarks between tool calls (reading the how-to and the status documents, writing and checking the files); they are summarised in §4. The paths are those of the `phaseE/` tree that the user ruled out at turn 2.

````text
Here's the step-by-step for E0 and E1, mapped to the six files above. Jargon is defined at first use.

## E0 — Inputs, environment, DoD gate

E0 proves the frozen upstream artifacts (Phase A/B/C/D) are all present and correctly pinned *before* anything is deployed. It's the analogue of Phase C's `c0_preflight` — **zero hard failures opens the gate**.

**Step 1 — Drop the tree into the repo.** Place `phaseE/` at the repo root so its relative paths resolve (`scripts/e0_config.py` sits at `<repo>/phaseE/scripts/`). Everything reads pins from `e0_config.py` — nothing else hardcodes a path, port, seed, or the model repo. Override the root with `RETRACERX_REPO=/path` if needed.

**Step 2 — Run the preflight gate.**
```bash
cd <repo>
python3 phaseE/scripts/e0_preflight.py     # stdlib-only; runs before the venv exists
```
It checks, and writes `data/phaseE/e0_preflight.json`:
- **Contract v1.0** — `docs/retrieval_contract_v1.md` + `.schema.json`, `contract_version` present (Phase B D-B1).
- **Shared code** — `b5_serialize.py` defines `compute_path_id` (the verifier re-derives it; D-B18) and `b6_tools.py` defines all four tools.
- **Whitelist** — `candidate_whitelist_reachable.csv` has exactly 1,565 rows and an `inchi_key` column (recovery matches on **InChIKey** — a hashed molecular identifier — never on the raw node id; D-C10).
- **Per-split RotatE** (the KGE — *knowledge-graph embedding* — model), meta, and frozen positives for all three splits.
- **Neo4j ingredients** — `neo4j_env.sh`, the `neo4j/plugins` bind with an **APOC** jar (*Awesome Procedures on Cypher* — the graph plugin providing `apoc.path.expandConfig`), and the `neo4j/data` bind. It does **not** touch Bolt here (the container starts in E1).
- **vLLM pins** — `stretch/S1_serving/vllm.env` is **digest-pinned** (a `sha256:` image reference that can't move under you, unlike `:latest`; Phase C E-C5) and `c1_serve_vllm_fp16.sh` exists.
- **GPU** — `nvidia-smi` reports a 24 GB-class card.
- **Dashboard inputs** — D7 CIs, paired summary, and the C3/C8 per-split JSON that E5 renders.
- **Host tooling** — `docker` (hard), `uv` and free ports (soft).

The Neo4j *liveness* checks (Bolt reachable, filtered-variant assert) are intentionally deferred to E1, since E1 is what starts the container — E0 only requires the ingredients on disk.

**Step 3 — Build the host serve venv.**
```bash
bash phaseE/e0_bootstrap.sh
```
This honors the env-isolation rule (containerize the finicky GPU/DB services; run the light app on the host from a **`uv`** venv — *uv* is a fast Python package/venv manager). It installs the frozen `requirements-phaseC.lock` so the agent/verifier/tools import cleanly, then installs the serving extras — **FastAPI/uvicorn** (the API), **Streamlit/pyvis** (the UI), the `neo4j` Bolt driver, and the `openai` client for vLLM — **under a torch constraint** so the `torch 2.13.0+cu130` pin can't move (Phase C carried it through every install; C1-3). It fails loudly if the pin shifts and freezes `requirements-serve.lock`.

**E0 DoD:** `e0_preflight.json` shows `gate_open: true` and the serve venv exists.

## E1 — The deployed stack (single box, single GPU)

Two containers (Neo4j + vLLM) plus a host-run app. The app is **not** in Compose — it reaches the containers over **published ports on `localhost`** (`bolt://localhost:7687`, `http://localhost:8000/v1`), *not* Compose service names.

**Step 4 — The Compose file** (`serving/docker-compose.phaseE.yml`) defines only the two containers:
- **neo4j** — stock `neo4j:5-community` (server 5.26.28), named `retracerx-neo4j` on the *same* host binds Phase A/B use (filtered variant in `./neo4j/data`, APOC jar in `./neo4j/plugins`). One Neo4j only.
- **vllm** — the **digest-pinned** `${VLLM_IMAGE}` from `vllm.env`, command mirroring `c1_serve_vllm_fp16.sh`: `--dtype float16` (FP16 forced — Qwen3.5 is bf16-native, so forcing FP16 keeps vLLM byte-identical to the in-proc backend), `--max-model-len 8192` (bounded so ~18.1 GB of weights plus the **KV-cache** — the attention key/value memory that grows with context — fit the 24 GB L4), and `--seed 20260727`. The **GPU reservation is on `vllm` only**. No `--guided-decoding-backend` (removed) and no top-level `guided_json` (ignored) — guided JSON is requested per-call in E2.

**Step 5 — Bring the stack up.**
```bash
bash phaseE/e1_up.sh
```
In order it: reclaims `neo4j/plugins` and `neo4j/import` for your uid — since the Neo4j entrypoint chowns them to uid 7474 on boot — while **never** touching `neo4j/data` (the DB must own it; Phase A/B footgun); runs `docker compose up -d neo4j vllm` with `--env-file vllm.env` so the pinned digest resolves; waits for Bolt; pings APOC and asserts the **filtered variant** (a `DRG_DIS__INDICATION` leakage edge must return 0 — otherwise you've mounted the full graph); waits for vLLM's `/v1/models`; then runs the deep healthcheck.

**Step 6 — Deep healthcheck** (`scripts/e1_healthcheck.py`, run by the up-script; also runnable standalone with the serve-venv python). It writes `data/phaseE/e1_healthcheck.json` and verifies:
- vLLM serves `Qwen/Qwen3.5-9B`.
- A guided-JSON probe — greedy (`temperature 0`) + `seed 20260727` + `response_format: json_schema` + `chat_template_kwargs.enable_thinking=false` — parses cleanly with **no "Thinking Process:" preamble** (E-C5).
- **Determinism** — two identical calls are byte-identical (D-C14).
- Neo4j Bolt + APOC + the filtered-variant assert.
- **GPU budget** — 24 GB-class card, weights resident in the ~18 GB ballpark, and at least ~3 GB free for the KV-cache (if that's tight, lower `--max-model-len`).

**E1 DoD:** `e1_healthcheck.json` shows `healthy: true` — both containers up, the GPU reservation on vLLM only, JSON round-trips deterministically, and Neo4j is the filtered/APOC variant. The script then prints the exact E3 command to launch the host app (`uvicorn` + `streamlit run`), which is the next stage.

Two honest caveats about the files. First, `docker-compose.phaseE.yml` and `e1_up.sh` reference the pinned digest via `${VLLM_IMAGE}` from `stretch/S1_serving/vllm.env` rather than embedding a `sha256:` string — the how-to is explicit that you copy the exact digest from `vllm.env` and reuse the FP16 serve script rather than re-authoring it, and I won't invent a 64-hex digest. Second, I made the Compose `neo4j` service the same-named `retracerx-neo4j` container the Phase B tooling expects, so Compose owns its lifecycle instead of `neo4j_env.sh`'s standalone `docker start`; `neo4j_env.sh` is still useful in E3 for exporting the `NEO4J_*` vars into the app. If your project instead keeps Neo4j fully standalone (Compose managing only vLLM), that's a one-line change — drop the `neo4j` service and let `neo4j_env.sh` start it.
````

### E2 — The folder convention acknowledged (turn 3)

Reply to turn 2. The whole reply; no file was changed.

```text
Noted — I'll mirror the existing per-phase layout (scripts under `scripts/`, outputs under `data/phaseE/`, serving artifacts alongside the Phase C `stretch/S1_serving/` pattern) rather than nesting a `phaseE/` subfolder. Logged for when we do E2+.
```

### E3 — The root fixed; the serve script takes the place of `vllm.env` (turn 5)

Reply to turn 4 (App. C1).

````text
The output makes the root cause obvious: every path resolved under `/home/ec2-user/` instead of your repo root (`/home/ec2-user/<repo>/`). The `GPU` and `port` checks passed because they don't depend on the repo path — everything file-based failed.

That's a single bug from flattening out the `phaseE/` subfolder. `e0_config.py` computed the repo root as `Path(__file__).resolve().parents[2]`, which was correct when the file lived at `<repo>/phaseE/scripts/` (three levels up). Now that it sits directly in `<repo>/scripts/`, it needs `parents[1]` — otherwise it walks one level too high, off the top of the repo. Fix that and ~30 of the 33 hard fails clear immediately (the contract, `b5`/`b6`, whitelist, KGE, splits all exist — they just weren't being looked for in the repo).

Two other path corrections while I'm in there, both forced by the flat layout: `c1_serve_vllm_fp16.sh` is in `scripts/` (not `phaseC/stretch/S1_serving/`), and there's no `vllm.env` in your listing — so the digest check now looks for `vllm.env` next to the serve script and, if absent, falls back to grepping the `sha256:` pin straight out of `c1_serve_vllm_fp16.sh`.

Let me patch the two files.

[three edits to e0_config.py]

Now the preflight's digest check, to use the resolver:

[one edit to e0_preflight.py]

Now align the E1 files to the flat layout so you don't hit the same thing at E1. The compose file's relative bind paths and the driver scripts' hardcoded `phaseE/`/`stretch/` paths need the same flattening.

[two edits to docker-compose.phaseE.yml, four to e1_up.sh, one to e0_bootstrap.sh]

Now re-check everything and simulate the flat layout to confirm the REPO fix resolves correctly.

[sandbox command: compile, bash -n, YAML parse, and a run of e0_config.py from a simulated flat repo]

`REPO` now resolves to the repo root, and the digest resolver pulls the pin from the serve script when no `vllm.env` exists. Let me refresh the outputs.

[files copied to the outputs folder and presented]

Drop the two updated `e0_config.py` and `e0_preflight.py` into `scripts/` and re-run:

```bash
python scripts/e0_preflight.py
```

What changed and what to expect:

The `parents[2]→parents[1]` fix means `REPO` now points at your actual repo root, so the contract, `b5_serialize`/`b6_tools` (plus their `def` checks), `candidate_whitelist_reachable.csv`, the per-split KGE models, splits, and the `data/phaseC` dashboard artifacts will all be looked for in the right place. The `c1_serve_vllm_fp16.sh` check now points at `scripts/`, and the digest check succeeds if the `sha256:` pin is found either in a `vllm.env` or inside the serve script itself.

A couple of things worth calling out before you re-run:

The three port warnings (8000/7687/7474 in use) are expected, not errors — your Phase C Neo4j and vLLM are still up. They're soft, so they won't block the gate, and it actually means the stack is partly live already.

A few paths I inferred from the Phase C/D status docs rather than seeing on disk, so they could still flag as genuinely missing (or just live somewhere else on this box): the per-split `data/holdout/splits/<split>_holdout_positives.csv`, the KGE artifacts under `artifacts/kge_rotate_<split>/` and `artifacts/kge_data/<split>/`, the dashboard outputs under `data/phaseC/` and `artifacts/d7_stats/`, and the `neo4j/plugins` + `neo4j/data` host binds (if your Neo4j uses a Docker named volume instead of a host bind, those two will fail even though the DB is fine). If any of those come back FAIL after the re-run, paste `ls artifacts/`, `ls data/`, `ls data/holdout/splits/`, and `cat scripts/c1_serve_vllm_fp16.sh` — I'll align the config paths (and lock the E1 compose digest) to whatever the real layout is in one pass.

Also note this box's GPU is ~46 GB (46068 MiB), not a 24 GB L4 — comfortably above the threshold, so the FP16 weights + KV-cache fit with lots of headroom. If it's a single bigger card you could raise `--max-model-len` past 8192 later, but there's no need to for the demo.
````

### E4 — The two remaining failures (turn 7)

Reply to turn 6 (App. C2).

```text
Down to 2 hard fails, and both are path/probe assumptions rather than genuinely broken state — everything substantive (contract, tools, whitelist=1,565, KGE, splits, C3/C8, the digest pin, GPU) passes. Let me fix the two checks so they reflect reality.

**APOC jar `[]`** — Neo4j is clearly up (ports in use) and Phase B confirmed APOC 5.26.28 loaded, so this is a false negative: my glob only looked one level deep in `neo4j/plugins` for a lowercase `*apoc*.jar`. The authoritative test is live (`RETURN apoc.version()`), not a filename guess. I'll make the check probe the running container first, fall back to a recursive case-insensitive jar search, and only hard-fail if the container is up but APOC genuinely errors.

**`d7_percell_ci.csv`** — you're right that this and `paired_summary.csv` are the two D7 CI artifacts. `paired_summary.csv` is present (paired ΔMRR + CIs); the per-cell file just isn't at `artifacts/d7_stats/`. They're related but not identical — per-cell CIs vs paired-delta CIs — so I'll search alternate locations, and if it's genuinely absent, downgrade to a WARN since `paired_summary.csv` can back the dashboard's CIs (E5), while still flagging that the per-cell file isn't where expected.

[one edit to e0_preflight.py: the APOC check]

Now the dashboard check — add alternate-location search for the per-cell CI file with a graceful fallback to `paired_summary.csv`:

[one edit to e0_preflight.py: the dashboard-inputs check]

Also let me make the port warning message accurate — those ports being in use means the Phase C stack is already up, which is fine.

[one edit to e0_preflight.py: the port message; then compiled, copied and presented]

Replace `scripts/e0_preflight.py` and re-run. Expected outcome:

The **APOC** check now runs `docker exec retracerx-neo4j cypher-shell "RETURN apoc.version()"` against your live container — since it's up, that returns a version and the check passes authoritatively (no more guessing at jar filenames). If the container were down, it falls back to a recursive jar search, and only soft-warns rather than hard-blocking.

The **`d7_percell_ci.csv`** check now searches `data/phaseD/`, `data/phaseC/`, `artifacts/`, and the paired dir in addition to `artifacts/d7_stats/`. If the per-cell file genuinely isn't anywhere, it downgrades to a soft WARN (since `paired_summary.csv` is present and can supply the dashboard's CIs) instead of a hard fail. If you do know where that file lives, tell me and I'll point the config straight at it — otherwise the E5 dashboard will read paired CIs from `paired_summary.csv`, which is the honest paired-delta view anyway.

That should clear both hard fails and open the E0 gate. The three port warnings will remain and are expected — they just mean your Phase C Neo4j and vLLM are still running, which is actually convenient for E1 (the stack is already warm).

One thing worth confirming for E1: the digest resolver pulled the pin from `scripts/c1_serve_vllm_fp16.sh` (`sha256:ffb2d59b1c05…`), which matches the Phase C record. When you get to `e1_up.sh`, it resolves `VLLM_IMAGE` the same way, so you won't need a separate `vllm.env`. If your running vLLM container was started by that exact serve script, E1 will line up cleanly with what's already up.
```

### E5 — Switch to `.venv-serve` (turn 9)

Reply to turn 8 (App. C3).

````text
Yes — switch to `.venv-serve` for everything from here on. `.venv-data` is the Phase A data-pipeline venv; nothing in E1+ imports from it. `.venv-serve` is the one carrying the app/runtime deps (neo4j driver, openai client, fastapi/uvicorn/streamlit/pyvis) plus the Phase C lock, so it's what the healthcheck and the host app (E2/E3) run against.

Deactivate first so they don't stack:

```bash
deactivate                 # leaves .venv-data
source .venv-serve/bin/activate
```

One convenience note: `e1_up.sh` doesn't strictly require you to be activated — it auto-picks `.venv-serve/bin/python` for the healthcheck step if that venv exists (falling back to `python3` otherwise). So `bash scripts/e1_up.sh` works either way. But for running `e1_healthcheck.py` by hand, or launching `uvicorn`/`streamlit` in E3, you want `.venv-serve` active.
````

### E6 — `deactivate` not found (turn 11)

Reply to turn 10 (App. C4). Its first sentence is corrected at turn 13 (§8.3).

````text
That error just means no venv is active in this shell — `deactivate` only exists as a function after an `activate` script has been sourced here. So `.venv-data` isn't actually active in this shell (it may be active in another terminal, or your prompt is just showing a directory name). Nothing to deactivate.

Go straight to:

```bash
source .venv-serve/bin/activate
```

Confirm it took:

```bash
which python        # → /home/ec2-user/retracerx/.venv-serve/bin/python
```

If that path shows `.venv-serve`, you're set for the healthcheck and the E2/E3 app.
````

### E7 — Two prefixes in the prompt (turn 13)

Reply to turn 12 (App. C5).

````text
Stacked prefixes — `.venv-serve` got activated on top of `.venv-data`. Functionally the last one sourced wins on `PATH`, so you're probably already using serve, but nested venvs are messy and worth cleaning up. Check first:

```bash
which python        # is it .venv-serve/bin/python?
```

If it already shows `.venv-serve`, you can just proceed — it works. But to get a clean single-venv shell, the simplest is a fresh login shell:

```bash
exec bash -l                        # drops all activation, fresh PATH
cd /home/ec2-user/retracerx
source .venv-serve/bin/activate     # now only (.venv-serve) shows
which python                        # → .../.venv-serve/bin/python
```

`exec bash -l` replaces the current shell, so both stacked activations fall away and you re-enter with nothing active. Then activate serve alone. (Alternatively `deactivate` twice would pop them one at a time, but the fresh shell is more reliable when the prefixes have gotten tangled.)
````

### E8 — Acknowledgement (turn 15)

Reply to turn 14. The whole reply.

```text
Got it — makes sense, the preamble activated `.venv-data` in the tmux session before you layered serve on top. Glad it's sorted. Onward to E1.
```

### E9 — `e1_up.sh` failed: do not stop the containers (turn 17)

Reply to turn 16. The trace it asks for was never pasted (§8.1 F4).

````text
Two separate things here, so let me take them in order.

**Should you stop them?** No — not to make progress. If the neo4j and vllm containers already up are the correct stack (neo4j filtered+APOC on 7687, vLLM Qwen3.5-9B FP16 on 8000), you don't need `e1_up.sh` to bring anything up at all. The healthcheck talks to the containers directly over the published ports; it doesn't go through Compose. So the fastest path is just:

```bash
python scripts/e1_healthcheck.py
```

If that comes back healthy, E1's Definition of Done is already met against the warm stack — no bounce needed.

**About the error** — it's likely a byproduct of those pre-existing containers. My `docker-compose.phaseE.yml` pins fixed names (`container_name: retracerx-neo4j` / `retracerx-vllm`). If your running containers already hold those names but were started by something other than this exact Compose project (e.g. Phase C's `docker run` or `docker-compose.phaseC.yml`), `docker compose up` won't adopt them — it collides. Critically, `docker stop` alone won't fix that: a stopped container still reserves its name. You'd need to remove them, which is safe because Neo4j's data lives in the `./neo4j/data` host bind and vLLM is stateless (weights reload from the HF cache):

```bash
docker compose -f scripts/docker-compose.phaseE.yml down   # stop + remove, if they belong to this project
# or, if they were started outside compose:
docker rm -f retracerx-neo4j retracerx-vllm
bash scripts/e1_up.sh
```

But that's only worth doing if you actually want Compose to own the lifecycle. Given they're already up and E0 verified the ingredients, I'd just run the healthcheck against what's running and move on.

That said, `"Run 'docker COMMAND --help'..."` is a generic CLI-usage error, which can also mean `docker compose` (v2 plugin) isn't installed and only `docker-compose` (v1, hyphenated) is. So I don't want to guess — paste the exact failing line, or run:

```bash
bash -x scripts/e1_up.sh 2>&1 | tail -30
```

and I'll pinpoint it. If it turns out to be the v1/v2 thing, the fix is a one-line change in `e1_up.sh` (`docker compose` → `docker-compose`).
````

### E10 — The model server wants a key (turn 19)

Reply to turn 18 (App. C6). First round of §8.1 F5.

````text
Real progress — Neo4j is fully green (Bolt, APOC 5.26.28, filtered variant all pass), and the GPU budget is fine. Both remaining failures are the *same* root cause: your running vLLM was started **with an API key**, so it's returning `401 Unauthorized`. The healthcheck authenticates as `EMPTY`, so `/v1/models` comes back empty (`[]`) and `/v1/chat/completions` 401s. Nothing is actually broken with the server — the client just isn't sending the bearer token.

Two quick asides on the passing checks so you can ignore them:
- The Neo4j `DRG_DIS__INDICATION does not exist` notification is the *good* outcome — the leakage relationship type was filtered out of the graph, so the count is 0 and the check passes. That warning is Neo4j noting an unknown type, which is exactly what "filtered variant" means.
- GPU `used 39.6 GB` isn't all weights — vLLM pre-reserves the KV-cache pool to ~90% of VRAM at startup, so "used" reflects weights + the reserved cache, not just the ~18 GB of weights. Free 5.3 GB ≥ 3 GB, so it's fine; the check's label is a little loose but it's not a problem.

Let me add API-key support. First, find the key vLLM was launched with:

```bash
grep -iE 'api.?key' scripts/c1_serve_vllm_fp16.sh
docker inspect retracerx-vllm --format '{{json .Args}}'   # shows the actual --api-key it's running with
```

I'll make the healthcheck resolve the key from `$VLLM_API_KEY`, then from the serve script, and send it on every call.

[one edit to e0_config.py: an API-key resolver]

Now wire the key into the healthcheck's three vLLM call sites:

[one edit to e1_healthcheck.py; then compiled, copied and presented]

Replace `scripts/e0_config.py` and `scripts/e1_healthcheck.py`, then re-run.

The healthcheck now resolves the vLLM API key from `$VLLM_API_KEY` first, then by grepping `--api-key` (or `VLLM_API_KEY=`) out of `c1_serve_vllm_fp16.sh`, and sends `Authorization: Bearer <key>` on `/v1/models` and `/v1/chat/completions`. It also reports which source the key came from (soft line).

If the key is hardcoded in the serve script, this just works:

```bash
python scripts/e1_healthcheck.py
```

If the key was passed at launch via an environment variable rather than written in the script (so the grep can't see it), export the same value first:

```bash
export VLLM_API_KEY='<the-key-vLLM-was-started-with>'
python scripts/e1_healthcheck.py
```

You can read the exact key the container is running with from:

```bash
docker inspect retracerx-vllm --format '{{json .Args}}'
```

Look for `--api-key` in that arg list — that's the value to export (or confirm it matches what's in the serve script).

One thing to flag now so it's not a surprise in E2/E3: the FastAPI service and the Streamlit UI will hit vLLM the same way, so whatever key you settle on needs to be available to the host app too. Cleanest is to put it in the serve venv's environment (or a `.env` the app reads) rather than passing it ad hoc — I'll wire that into the E2 config when we get there so there's one place the key lives.
````

### E11 — The form of the key line, and the served name (turn 21)

Reply to turn 20 (App. C7). Second round of §8.1 F5.

````text
That output is gold — it reveals two things the how-to didn't capture, both of which explain the failures:

1. **API key** — the serve script defaults to `VLLM_API_KEY:-retracerx-local`, and the container was started with `-e VLLM_API_KEY=…` (no `--api-key` flag). So unless you exported something else at launch, the live key is **`retracerx-local`**. My resolver's regex didn't catch the `${VAR:-default}` shell form, so it found nothing.
2. **Served name** — the container runs `--served-model-name reasoner`. So `/v1/models` returns the id **`reasoner`**, not `Qwen/Qwen3.5-9B`, and chat calls must send `model="reasoner"`. My check compared against the repo string and my request sent the repo as the model id — both wrong against a renamed model. (This also tells us your `c1_reasoner`/`c2_agent` already call vLLM as `reasoner`; the healthcheck needs to match.)

Let me fix both. The most robust approach for the served name is to not hardcode it at all — read whatever id `/v1/models` reports and verify the *underlying* repo via vLLM's `root` field — then use that id for the chat call.

[one edit to e0_config.py: the API-key resolver and a served-name resolver]

Now refactor the healthcheck to read the served id live and use it for the chat call:

[one edit to e1_healthcheck.py; then compiled, and the resolvers tried in the sandbox against a stand-in serve script]

Resolvers work against your actual serve-script pattern: API key `retracerx-local`, served name `reasoner`, digest intact. Refreshing outputs.

[files copied and presented]

Replace both files and re-run — no env exports needed, the resolvers pick everything up from the serve script:

```bash
python scripts/e1_healthcheck.py
```

What's fixed: the healthcheck now authenticates with `retracerx-local`, reads the served id (`reasoner`) live from `/v1/models`, confirms the underlying repo is `Qwen/Qwen3.5-9B` via vLLM's `root` field, and sends `model="reasoner"` on the chat calls. So the two vLLM failures should flip to PASS — you'll see something like `Qwen/Qwen3.5-9B served as 'reasoner'`, then the guided-JSON parse, no-Thinking-Process, and determinism checks. Everything else (Neo4j, APOC, filtered variant, GPU) already passed, so that should give you a clean `E1 HEALTH: OK`.

Two things worth carrying forward into E2/E3, both now confirmed real rather than assumed:

The app must call vLLM as **`reasoner`**, not `Qwen/Qwen3.5-9B`, and must send the `retracerx-local` bearer key. Your `c1_reasoner`/`c2_agent` already do this (they're talking to the same server), so when I wire the FastAPI service in E2 I'll have it read the served name and key from `e0_config` (`resolve_served_model_name()` / `resolve_vllm_api_key()`) rather than hardcoding — one source of truth, and it'll track whatever the serve script says.

If the healthcheck still shows `underlying repo confirmed == pinned` as a soft warning (only that one, as a WARN not a FAIL), it just means your vLLM build doesn't expose the `root` field in `/v1/models` — harmless, since the container args already proved it's loading `Qwen/Qwen3.5-9B`. Let me know how the run looks and I'll take you into E2.
````

### E12 — Healthy; a preamble of three lines (turn 23)

Reply to turn 22 (App. C8).

````text
All green — **E1 HEALTH: OK ✅**, zero hard, zero soft. The stack is verified: Neo4j filtered+APOC, vLLM serving Qwen3.5-9B FP16 as `reasoner` with deterministic guided JSON, GPU headroom fine. (The `root` field even resolved, so the repo-confirm passed cleanly rather than warning.)

On the preamble question — a couple of caveats first: the E0/E1 work didn't add a preamble; it just *consumes* the existing Phase A/B session-setup. So the authoritative source is whatever your Phase A/B records define, not me. From those records, the per-session preamble for a fresh shell is:

```bash
cd /home/ec2-user/retracerx
source .venv-serve/bin/activate          # was .venv-data in Phase A; use serve for E-stage work
source scripts/neo4j_env.sh              # starts retracerx-neo4j, waits for Bolt, exports NEO4J_*, pings APOC + variant
```

Phase B's stated preamble was "Phase A preamble + `source scripts/neo4j_env.sh`". The one adjustment for Phase E is the venv: Phase A used `.venv-data`, but E-stage work (healthcheck, and the E2/E3 app) runs from `.venv-serve`. If you're doing data-pipeline work you'd still want `.venv-data`; for serving/demo, `.venv-serve`.

Two things specific to where you are now:

Since your Neo4j and vLLM containers are **already up** from Phase C and survived, `neo4j_env.sh` will just no-op the start and confirm readiness — it won't disturb anything. But after any EC2 stop/start, the containers won't auto-restart (Phase A noted no restart policy), so a fresh boot needs `docker start retracerx-neo4j retracerx-vllm` (or `bash scripts/c1_serve_vllm_fp16.sh` for vLLM) before the app can reach them. `neo4j_env.sh` handles the Neo4j start; vLLM is separate.

The vLLM key and served name (`retracerx-local` / `reasoner`) aren't exported by the preamble today — the healthcheck resolves them from the serve script itself, so it doesn't need them in the environment. But the E2/E3 host app will want them available. When we build E2 I'll either read them via `e0_config` (no env needed) or add one line to the preamble like `export VLLM_API_KEY=retracerx-local` — I'll fold that into the E2 config so there's a single source of truth rather than you having to remember it.

One correctness note to log for later: that `docker inspect` shows the running vLLM has **no `--api-key` flag** on the command line — the key is injected via the `VLLM_API_KEY` env var instead. So if you ever recreate the container with a plain `docker run` that forgets the `-e VLLM_API_KEY=…`, the server will come up with **no auth** and clients sending `Bearer retracerx-local` will still work (vLLM ignores the header when unset), so it fails open, not closed. Worth keeping the `-e` in the serve script as the canonical launch path so the demo's auth behavior stays consistent.

Want me to start on E2 (wrapping the agent in FastAPI) next?
````

### E13 — The preamble with the model server (turn 25)

Reply to turn 24.

````text
Correct that the *Phase A/B* preamble doesn't start vLLM — but that's because vLLM didn't exist yet in those phases. For Phase E it's a real gap: the demo stack needs **both** containers, and `neo4j_env.sh` only manages Neo4j. So a fresh-shell preamble that's honest for E-stage work has to bring vLLM up too, or at least assert it's up.

Why it's been invisible so far: your `retracerx-vllm` has been running continuously since Phase C, so every "fresh shell" you've opened still had it up underneath. The preamble never needed to touch it. The moment that breaks is an **EC2 stop/start** — Phase A explicitly set *no restart policy*, so after a reboot neither container comes back on its own, and vLLM in particular won't restart from `neo4j_env.sh`.

There's also an asymmetry worth noting: Neo4j starting is quick, but vLLM has to load ~18 GB of FP16 weights before `/v1/models` answers — tens of seconds to a couple of minutes. So the preamble shouldn't just fire-and-forget; it should wait for readiness, the same way `neo4j_env.sh` waits for Bolt.

So the accurate Phase E per-session preamble is:

```bash
cd /home/ec2-user/retracerx
source .venv-serve/bin/activate
source scripts/neo4j_env.sh          # starts/waits Neo4j, exports NEO4J_*, pings APOC + variant

# vLLM: start if not already running, then wait for the OpenAI endpoint
docker start retracerx-vllm 2>/dev/null || bash scripts/c1_serve_vllm_fp16.sh
until curl -sf -H "Authorization: Bearer ${VLLM_API_KEY:-retracerx-local}" \
      http://localhost:8000/v1/models >/dev/null; do sleep 3; done
```

`docker start` reuses the existing container if it's just stopped; the `|| bash …c1_serve_vllm_fp16.sh` path recreates it if it was removed. The `until` loop is the vLLM analogue of `neo4j_env.sh`'s Bolt wait.

Rather than have you paste that each time, the clean move is a small `scripts/serve_env.sh` that sources `neo4j_env.sh` and then does the vLLM start-and-wait — so the E-stage preamble becomes a single `source scripts/serve_env.sh`, mirroring the Phase B pattern. That's genuinely a Phase E deliverable (it's the session spine E1 assumes), so I'd fold it in rather than leave it as loose shell.

Want me to write `serve_env.sh` now (it slots naturally between E1 and E2), or roll it into the E2 step when I wrap the agent?
````

### E14 — `serve_env.sh` and the full preamble (turn 27)

Reply to turn 26. The preamble is also App. A2.

````text
[three look-ups in the Phase B and Phase A status documents]

All green, and now I've got the exact Phase A/B preamble to build on. Phase A's is:

```bash
export PATH="$HOME/.local/bin:$PATH"
source .venv-data/bin/activate && source scripts/okg_env.sh
export PYTHONPATH="$PWD/scripts"
```

and Phase B = "Phase A preamble + `source scripts/neo4j_env.sh`". For Phase E the deltas are: use `.venv-serve`, and add the vLLM start-and-wait that `neo4j_env.sh` doesn't cover. I've packaged that delta into a `serve_env.sh` spine so the preamble stays a short, faithful extension of the Phase B one.

[serve_env.sh written; syntax-checked; its two greps tried on a stand-in serve script; copied and presented]

Drop `serve_env.sh` into `scripts/`. It sources `neo4j_env.sh` (so you get Neo4j start/wait + `NEO4J_*` + APOC/variant ping for free), then starts vLLM if it's down and waits for `/v1/models`, and exports `REASONER_BACKEND=vllm`, `VLLM_BASE`, `VLLM_SERVED_MODEL_NAME` (`reasoner`), and `VLLM_API_KEY` (`retracerx-local`) — the last two grepped from the serve script with fallback, verified above. It's idempotent and source-safe (no `set -e`, so it won't kill your shell), and when the stack is already warm it just prints `vLLM already up`.

## Full Phase E per-session preamble

For a brand-new shell doing E-stage work (healthcheck, and the E2/E3 app):

```bash
cd /home/ec2-user/retracerx
export PATH="$HOME/.local/bin:$PATH"
source .venv-serve/bin/activate
source scripts/okg_env.sh          # Phase A env (harmless for serving; keep for parity)
source scripts/serve_env.sh        # Neo4j + vLLM up & verified; exports NEO4J_* + VLLM_* + backend
export PYTHONPATH="$PWD/scripts"
```

This is deliberately the Phase B preamble with three edits: `.venv-serve` instead of `.venv-data`, and `serve_env.sh` in place of a bare `source scripts/neo4j_env.sh` (since `serve_env.sh` sources `neo4j_env.sh` itself and adds the vLLM half). Line-by-line: `PATH` puts `uv` on the path; the venv is the serving env; `okg_env.sh` is the Phase A OptimusKG-cache export — inert for the demo but kept so the preamble stays a faithful superset (drop it if you prefer a leaner serving shell); `serve_env.sh` is the stack spine; `PYTHONPATH="$PWD/scripts"` is required because all imports are flat in `scripts/` (`import b6_tools`, `import c2_agent`, `import e0_config`, etc.).

Three notes worth logging:

Since your containers are currently warm, sourcing this now is a no-op that just confirms readiness. The place it earns its keep is after an **EC2 stop/start** — `neo4j_env.sh` restarts Neo4j and the new vLLM block restarts `retracerx-vllm` (Phase A set no restart policy, so nothing comes back on its own). On a cold vLLM start expect the `waiting for vLLM....` dots for ~30–90s while it reloads ~18 GB of weights.

The `VLLM_API_KEY`/`VLLM_SERVED_MODEL_NAME` exports now mean the E2/E3 app inherits the key and served name from the environment — so when I wrap the agent in FastAPI, `e0_config` will read `os.environ` for these (it already does) and there's no hardcoding anywhere. One source of truth: the serve script's defaults flow through `serve_env.sh` into both your shell and the app.

When you next update the Phase E status doc, this preamble and `serve_env.sh` belong in the environment section — it's the session contract E2 onward assumes.

Want me to start on E2 (the FastAPI wrapper) now?
````
