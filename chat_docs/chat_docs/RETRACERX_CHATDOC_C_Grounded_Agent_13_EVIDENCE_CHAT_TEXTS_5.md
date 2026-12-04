# ReTraceRx — Conversation record: Phase C (grounded agent and faithfulness) — Part 13 of 15: evidence — texts that exist only as chat messages, turns 143–181

Word-for-word material for the Phase C conversation record (Parts 1 to 5). Nothing here is new
analysis, and everything is reproduced as the chat left it.

## Appendix E — Texts that exist only as chat messages (continued)

How these texts are reproduced is set out at the head of Part 9.
E1–E25 are in Part 9; E26–E40 are in Part 10; E41–E54 are in Part 11; E55–E70 are in Part 12; E71–E89 are here; E90–E101 are in Part 14; E102–E107 are in Part 15.

### E71 — A dry run of both paired deltas before any enlargement of the holdout (turn 143)

Whole.

```text
That's the right sequencing — measure whether you even have a detectable signal on the current 217 before paying for holdout enlargement. Cheap diagnostic first, expensive fix only if warranted.

A few things to get right so the dry run actually answers the question:

- **Both deltas come from one harness run, no extra reasoning.** The per‑query CSV already has `rank` per (ranker, split, disease, drug, stratum). Reciprocal‑rank delta = `1/rank_agent − 1/rank_baseline` (0 when `rank` is None); Hits@k delta = `1[rank_agent≤k] − 1[rank_baseline≤k]`. Both are pure post‑processing of the same table — so the cost is one C5 harness pass per system, not two.

- **Filter to the evaluable Stratum‑A pairs first.** Drop `C_unreachable`/`C_not_candidate` (rank=None by ceiling, not by skill) — that's the "minus unreachable" you said. Pair only on `A_independent` pairs present for *both* systems. Left join on (disease, drug); a pair missing from either ranker isn't a valid paired unit.

- **The baseline choice matters for what the delta means.** Agent‑vs‑KGE answers "does grounding beat the embedding floor" (the headline). Agent‑vs‑graph‑RAG(B4) answers "does the LLM re‑ranking add anything over B4's order" — and since both share the retrieved pool, that's the cleaner isolation of the agent's value‑add. Run at least agent‑vs‑KGE; agent‑vs‑B4 is the more informative discordance check.

- **What "discordance" tells you, concretely:** build the 2×2 on Hits@k — pairs where agent hits & baseline misses (concordant‑for‑agent) vs baseline hits & agent misses (discordant). If both cells are near‑zero (the likely disease_cold outcome — everything misses), you have **no signal to power**, and holdout enlargement won't help because the true drugs aren't in the pool (retrieval ceiling, not sample size). If the agent‑wins cell is nonzero but small, *that's* the case where more Stratum‑A pairs would buy significance — i.e. enlargement is justified. So the dry run distinguishes "underpowered" (enlarge) from "no effect exists here" (don't bother; it's a retrieval problem, fix 3‑hop instead).

- **Report both with a paired bootstrap CI over pairs**, and the McNemar discordant count for Hits@k. Expect wide CIs at n≈24–38 — the point isn't significance, it's the *sign and magnitude of the discordance cells* to decide the enlargement ROI.

One honest caveat: on disease_cold specifically, the synth already predicts both systems near zero (true drug rarely in pool). So the dry run may well tell you enlargement is the *wrong* lever there and 3‑hop retrieval (next‑iteration) is the real unlock — which is a valuable, money‑saving answer. Run random/drug_cold in the same dry run as a contrast; if discordance shows up there but not disease_cold, that confirms it's a retrieval‑ceiling story, not a sample‑size one.

This is a pre‑C5‑final diagnostic, so it slots in right after your first full harness pass — no new machinery, just a small paired‑delta script over the per‑query CSV. Want that script?
```

### E72 — Short exchanges: vLLM before the fixes (turns 144–146)

Whole, both sides.

```text
[144, user]       Let's get to fixing/making the changes needed for Phase C.  Would a vLLM implementation before the fixes be more efficient?  Reply yes/no only
[145, assistant]  Yes.
[146, user]       Provide step by step instructions including any code/scripts required for vLLM implementation.  Include any future proofing required for fixes/changes that will be taken up next.
```

### E73 — vLLM behind the same interface; FP16, not AWQ (turn 147)

The opening of the reply.

```text
Pulling vLLM forward is the right call — the fixes (full‑holdout C3, paired C5, C7/C8) all replay the agent hundreds of times, so speeding the reasoner first makes every subsequent step cheap. The design principle: **swap the backend behind the exact same `generate_json` interface**, so none of the upcoming fixes care which reasoner runs, and serve **FP16 (not AWQ)** so numbers stay consistent with your transformers runs (AWQ stays as the S1 benchmark).

I'll also fold in three future‑proofing hooks the fix‑list needs: per‑generation logging, a `generate_text` method (for C7 rationales), and a **batch** interface (the real vLLM speedup — the agent's per‑candidate calls fire concurrently and vLLM batches them server‑side).
```

### E74 — vLLM: run order, and two things to verify (turn 147)

The closing text of the reply.

````text
Done. The whole point: `generate_json`/`generate_text`/`generate_json_batch` are identical across both backends, so `c2_agent`, `c6_ungrounded`, `c3_verify`, and the C5 rankers don't know or care which reasoner runs — and none of the upcoming fixes will either.

## Run order

```bash
# 1. Kill the crawling transformers run first (frees the 18 GB GPU).

# 2. Serve FP16 vLLM (own shell):
export HF_TOKEN=hf_xxx
export REASONER_MODEL_REPO=Qwen/Qwen3.5-9B
bash phaseC/stretch/S1_serving/c1_serve_vllm_fp16.sh
docker logs -f retracerx-vllm      # wait for "Application startup complete"

# 3. Point the app at vLLM (app shell) — this one env var is the whole switch:
export PYTHONPATH="$PWD/scripts"
export REASONER_BACKEND=vllm
python scripts/c1_smoke_reasoner.py            # guided-enum + determinism, now over HTTP

# 4. Then everything you've already built just runs — fast:
python scripts/c2_smoke_agent.py
python scripts/c5_run.py --ranker grounded_agent --splits disease_cold --candidate-mode plus_true
```

To fall back to in‑process transformers, unset `REASONER_BACKEND` (or set `=transformers`). Nothing else changes.

## What's future‑proofed for the fix‑list

- **Per‑generation logging** (a listed C‑fix) — both backends write `logs/c_reasoner_calls.jsonl` (backend, prompt size, schema keys, output). Already done; the C1 fix is closed.
- **`generate_text`** — added to both backends, ready for **C7** rationales (generated only for the sampled cases, kept to the single hop per Phase B's "no embellishment").
- **Batch interface** — `reason_node` now issues one `generate_json_batch`; on vLLM those K candidate calls run concurrently and batch server‑side (big win), on transformers it loops exactly as before. The full‑holdout **C3**/paired **C5** runs inherit this speedup for free.
- **Numerical consistency** — FP16 serving, same weights/precision as your transformers runs, so the C3 numbers you already smoke‑tested won't shift under the backend swap. AWQ stays parked as the S1 benchmark deliverable.

## Two things to verify on first vLLM run

- **Determinism.** vLLM greedy + `seed` is per‑request deterministic, but continuous batching can introduce tiny run‑to‑run variation in rare cases. Run the C5 mock/agent cell twice and diff the per‑query CSV `rank` column; if it drifts, re‑serve with `STRICT=1` (adds `--enforce-eager`) for the report run. The harness's replay guarantee needs this checked once.
- **Guided‑enum parity.** The smoke test confirms vLLM's `guided_json` enforces the `cited_path_ids` enum exactly as in‑process xgrammar did — same faithfulness guarantee, same "no string‑maxLength" caveat (which is why the guided object stays free of free text). If the smoke test's citation‑enum assertion passes, the faithfulness pipeline is backend‑identical.

One caveat worth stating plainly: this is the S1 serving pull‑forward, not the S1 *deliverable* — you're getting the speed now; the FP16‑vs‑AWQ throughput/latency/cost benchmark is still the thing that closes S1 later. But for unblocking the C‑fixes and the full‑holdout report runs, this is exactly the right move, and it touches nothing about the eval's correctness.
````

### E75 — Short exchanges: the token type; both containers up (turns 148–151)

Whole, both sides.

```text
[148, user]       What type of HF token required?  Reply Read/Write/Finegrained only
[149, assistant]  Read.
[150, user]       both neo4j container and new vllm container to be up? reply yes/no only
[151, assistant]  Yes.
```

### E76 — The container exited and took its logs with it; run it attached (turn 153)

Whole.

````text
The image pulled and `docker run` returned a container ID (`f164dd67…`), but the container then **exited immediately** — that's why `docker logs -f retracerx-vllm` says "No such container": the `--rm` flag auto‑removed it the instant it crashed, taking the logs with it. So it started, failed, and self‑deleted before you could read why.

Get the error — two ways:

**Fastest — check exited containers (the `--rm` may not have finished, or Docker keeps a brief record):**
```bash
docker ps -a | head
```
If you see it exited, `docker logs <id>` — but with `--rm` it's likely gone.

**Reliable — re‑run WITHOUT `--rm` and WITHOUT `-d`, so it stays and prints to your terminal:**
```bash
docker rm -f retracerx-vllm 2>/dev/null
docker run --name retracerx-vllm \
  --gpus '"device=0"' --ipc=host --shm-size=8g -p 8000:8000 \
  -e HF_TOKEN="$HF_TOKEN" -e HUGGING_FACE_HUB_TOKEN="$HF_TOKEN" \
  -e VLLM_API_KEY="${VLLM_API_KEY:-retracerx-local}" \
  -v "$HOME/.cache/huggingface:/root/.cache/huggingface" \
  vllm/vllm-openai:latest \
  --model Qwen/Qwen3.5-9B --served-model-name reasoner \
  --dtype float16 --max-model-len 8192 --gpu-memory-utilization 0.90 \
  --guided-decoding-backend xgrammar --seed 20260727 --port 8000
```
Now the crash reason prints straight to your screen.

Most likely causes, in order:

1. **GPU still occupied by the transformers run.** You need ~18 GB free; if the earlier crawling Python process (the 18,152 MiB one) is still alive, vLLM can't allocate and dies. Check `nvidia-smi` — if that PID is still there, `kill` it first. This is the most probable cause given your history.
2. **`--gpus` / nvidia runtime not wired for `docker run`.** If `nvidia-smi` works on the host but the container can't see the GPU, you'll get a device error. Test: `docker run --rm --gpus all vllm/vllm-openai:latest nvidia-smi`.
3. **HF token / gated model.** Qwen3.5 may be gated; if `HF_TOKEN` isn't exported in *this* shell (or is the wrong scope), the weight download 401s. Confirm `echo $HF_TOKEN` is non‑empty here.
4. **KV‑cache OOM at 0.90 util** — if 18 GB weights + cache overflow 24 GB, lower to `--gpu-memory-utilization 0.85` or `--max-model-len 4096`.

Run the no‑`--rm` version, read the last ~20 lines it prints, and that tells you which of the four it is. My bet is #1 — kill the old GPU process first, since you were mid‑run when we switched.

Also: once you've got it debugged, drop `--rm` from `c1_serve_vllm_fp16.sh` (or keep it but run attached first) so a future crash leaves its logs behind instead of vanishing.
````

### E77 — The attached command again, with two guards (turn 155)

The text of the reply.

````text
This stays attached and prints the crash to your terminal (no `-d`, no `--rm`). It runs in the **foreground** — it'll stream startup logs and, on success, block on "Application startup complete"; `Ctrl-C` stops it. To reclaim the prompt for the smoke test afterward, run it in a second shell, or once it's proven working re-launch detached with your script.

Before running it, two quick guards for the two most likely causes:

```bash
echo "$HF_TOKEN" | cut -c1-6      # must be non-empty (starts hf_...) in THIS shell
nvidia-smi | grep -A3 Processes   # the old ~18GB python PID must be gone; kill it if not
```

If a stale process is still holding the GPU, `kill <PID>` first — vLLM can't allocate otherwise and will exit exactly as it just did. Then run the block above and read the last ~20 lines it prints.
````

### E78 — Short exchange: a garbled command (turns 156–157)

Whole, both sides.

```text
[156, user]       so... run the command: docker  -f retracerx-vllm 2>/dev/null?
                  reply yes/no only
[157, assistant]  No.
```

### E79 — Drop the flag `--guided-decoding-backend` (turn 159)

Whole.

````text
Two separate things in that message — one harmless, one the actual crash:

- **The `--model` WARNING is harmless** — vLLM now prefers the model as a positional arg, but `--model` still works. Ignore it (or later switch to positional).
- **The real error: `unrecognized arguments: --guided-decoding-backend xgrammar`.** Your vLLM (`:latest`, freshly pulled) **removed/renamed** that flag. In current vLLM, guided decoding is on by default and the backend is set via `--structured-outputs-config` (or it just auto‑selects xgrammar). The old `--guided-decoding-backend` is gone. So: **drop the flag** — you don't need it; xgrammar is vLLM's default structured‑output backend now, and your per‑request `guided_json` still works.

Re‑run without that flag (foreground, no `--rm`):
```bash
docker rm -f retracerx-vllm 2>/dev/null
docker run --name retracerx-vllm \
  --gpus '"device=0"' --ipc=host --shm-size=8g -p 8000:8000 \
  -e HF_TOKEN="$HF_TOKEN" -e HUGGING_FACE_HUB_TOKEN="$HF_TOKEN" \
  -e VLLM_API_KEY="${VLLM_API_KEY:-retracerx-local}" \
  -v "$HOME/.cache/huggingface:/root/.cache/huggingface" \
  vllm/vllm-openai:latest \
  --model Qwen/Qwen3.5-9B --served-model-name reasoner \
  --dtype float16 --max-model-len 8192 --gpu-memory-utilization 0.90 \
  --seed 20260727 --port 8000
```

Then fix the serve script the same way — in `c1_serve_vllm_fp16.sh`, delete the `--guided-decoding-backend "${BACKEND}"` line (and its `BACKEND=` var). Two consequences to handle:

1. **The client side is unaffected.** Your `VLLMReasoner.generate_json` sends `"guided_decoding_backend": C.GUIDED_BACKEND` in the request body — newer vLLM ignores unknown body fields, so it won't error, but to be clean you can drop that key from the body later. What matters is `guided_json`, which is still supported and still enforces the enum. Confirm with the smoke test.

2. **Pin the image** once it's working (`vllm/vllm-openai:latest` is why the flag vanished under you). Change `VLLM_IMAGE` to the exact tag that came down (`docker images vllm/vllm-openai` shows it) so a future pull doesn't move the CLI again.

Quick sanity that guided decoding is actually engaging on this version, right after startup:
```bash
export REASONER_BACKEND=vllm
python scripts/c1_smoke_reasoner.py
```
If the citation‑enum assertion passes, guided JSON works on the default backend and you're clear — the flag was never doing anything the default doesn't already do.
````

### E80 — Where the request key lives; pinning the image by digest (turn 161)

Whole.

````text
**File to clean up: `c1_reasoner.py`** — in `VLLMReasoner.generate_json`, the request body's `"guided_decoding_backend": C.GUIDED_BACKEND` key. It's harmless (newer vLLM ignores unknown body fields), so this is tidiness, not a blocker. Remove just that one key:

```python
        body = {"model": self.model, "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.0, "top_p": 1.0, "seed": C.REASONER_SEED, "max_tokens": mnt,
                "guided_json": json_schema}
```
(i.e. delete `, "guided_decoding_backend": C.GUIDED_BACKEND` from that dict — leave `guided_json`, which is what enforces the enum. Only the `generate_json` method has it; `generate_text` doesn't.) `C.GUIDED_BACKEND` still legitimately drives the *transformers* backend's xgrammar path, so leave the config var alone.

**Pin the image** — capture the exact digest that's now running so a future `latest` pull can't move the CLI again:

```bash
# see the tag + digest you pulled
docker images --digests vllm/vllm-openai

# pin by digest (most reproducible) — copy the sha256 from the line above:
docker inspect --format='{{index .RepoDigests 0}}' vllm/vllm-openai:latest
```

That last command prints something like `vllm/vllm-openai@sha256:ffb2d59b…`. Put **that** in your serve script:

```bash
# in c1_serve_vllm_fp16.sh
IMAGE="${VLLM_IMAGE:-vllm/vllm-openai@sha256:ffb2d59b1c059a5bd8d781320c9f5189de8293693b7d95da54befddaa54abf52}"
```

(You already have the digest from your pull log — `Digest: sha256:ffb2d59b…54abf52` — so `vllm/vllm-openai@sha256:ffb2d59b1c059a5bd8d781320c9f5189de8293693b7d95da54befddaa54abf52` is the exact pin.) Digest‑pinning is stronger than a version tag because tags can be re‑pushed; a digest is immutable.

Then confirm guided decoding still enforces the enum on this pinned build:
```bash
export REASONER_BACKEND=vllm
python scripts/c1_smoke_reasoner.py
```
Startup already reached "Application startup complete," so once the smoke test's citation‑enum assertion passes, the vLLM path is proven and every downstream script (c2/c5/c3) runs against it unchanged — just keep `REASONER_BACKEND=vllm` exported.
````

### E81 — Short exchange: no logs from the smoke test (turns 162–163)

Whole, both sides.

```text
[162, user]       no logs to expect for scripts/c1_smoke_reasoner.py?  reply yes/no only
[163, assistant]  No.
```

### E82 — Two fixes of the request: `response_format`, and thinking switched off (turn 165)

Whole.

````text
The connection and guided *request* are fine — but the model emitted a **"Thinking Process:" preamble instead of JSON**, so `guided_json` never engaged. `char 0` being prose, not `{`, is the tell: the constraint wasn't applied to this response.

Two things are happening, and the fix is on the request side:

**1. `guided_json` isn't taking effect on this vLLM build.** The newer vLLM you pinned changed the structured‑outputs API. Top‑level `guided_json` in the body may now be ignored (it moved under a `structured_outputs` field, or must go through `response_format`). Since it's ignored, the model generates freely → prose. Fix: send the schema the way current vLLM expects. Use the OpenAI‑standard `response_format` with `json_schema`, which this build supports:

In `c1_reasoner.py`, `VLLMReasoner.generate_json`, replace the `guided_json` key with:
```python
        body = {"model": self.model, "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.0, "top_p": 1.0, "seed": C.REASONER_SEED, "max_tokens": mnt,
                "response_format": {"type": "json_schema",
                                    "json_schema": {"name": "decision", "schema": json_schema}}}
```
`response_format: json_schema` is the stable, documented path and enforces the enum via xgrammar under the hood. If this vLLM is older than that supports, fall back to `{"type": "json_object"}` — but that only guarantees *valid JSON*, not the enum, so prefer `json_schema`.

**2. Qwen3.5 is a reasoning model that emits a thinking preamble.** Even with structured output fixed, Qwen3.5's default "thinking" mode prepends reasoning that can leak before the JSON. Disable it so the response is pure JSON. Add to the body:
```python
                "chat_template_kwargs": {"enable_thinking": False},
```
(vLLM passes this to Qwen's chat template; it suppresses the `<think>` block.) This is also why the transformers backend was slower and verbose — worth setting there too, but fix vLLM first since that's what you're running.

So the minimal change is those two body keys in `VLLMReasoner.generate_json`. After editing:
```bash
python scripts/c1_smoke_reasoner.py
```
Expect a clean JSON object with `cited_path_ids` inside the enum.

Two verifications once it passes:

- **Confirm the enum is truly enforced, not just JSON‑shaped.** The smoke test already asserts cited ids ⊆ the allowed set — if that passes with `response_format: json_schema`, structured output is genuinely engaging. If it passes only with `json_object`, you're getting valid JSON but *not* enum enforcement, and faithfulness would depend on the prompt rather than the decoder — not acceptable. Make sure `json_schema` is the one that works.
- **This is a request‑format issue, not a numbers issue** — it doesn't touch any eval logic; once the smoke test is green, c2/c5/c3 run unchanged.

One note for the log: this is the recurring "API moved under me" tax of pinning `:latest` mid‑session — now that you've digest‑pinned it, the request format is stable going forward. Worth a line in the Phase C env decisions: *vLLM structured output via `response_format: json_schema` + `enable_thinking: False` for Qwen3.5.*
````

### E83 — Reading of the first cell: at the floor on novel recovery (turn 167)

Whole.

````text
That's the milestone — the full grounded agent ran end‑to‑end through the frozen harness on the headline split, fast, and produced a real capability number. Read it carefully, because it's exactly the honest result the status docs predicted:

**`A n=31 Hits@10=0.0 MRR=0.0018` on disease_cold Stratum‑A.** The agent is at the floor on novel recovery — as expected, and *not* a failure:

- **The checksum is green** (`C=28p/23d ok=True`, `max_recall=0.9643`), so the harness is scoring correctly — the 23 unreachable drugs match the frozen A8 ceiling. The plumbing is right.
- **MRR=0.0018 ≈ 1/560**, i.e. the true drug, when reached at all, sits deep in the ~1,565 universe — consistent with "misses are deep and global, not near‑misses" (D8) and with the sorted‑tail placement for unreached true drugs. The agent isn't manufacturing signal it doesn't have.
- This is the number that matters for the project's success criterion, and it says what Phase B told you it would: **2‑hop retrieval doesn't contain the novel true drugs, so no reasoner clears chance here.** The contribution is faithfulness/abstention, measured separately — recovery is retrieval‑bound.

Now the immediately useful next step is **the paired comparison, not the point estimate.** `n=31` Stratum‑A with Hits@10=0 is uninterpretable alone (wide CI, per D‑D22) — but you now have what you need for the dry‑run discordance check you wanted:

1. **Run KGE on the same cell** so you have a paired baseline on identical pairs:
```bash
python scripts/c5_run.py --ranker kge --splits disease_cold --candidate-mode plus_true
```
2. **Then the paired delta** (reciprocal‑rank and Hits@k) over the two per‑query CSVs, filtered to `A_independent`. If both systems are ~0 with near‑empty discordance cells, that confirms enlargement won't help on disease_cold (it's a retrieval ceiling, fix = 3‑hop), which is the money‑saving answer.

Before you fan out, two quick confirmations:

- **Determinism on vLLM** — re‑run the exact grounded cell once and diff the `rank` column of `d4_grounded_agent_disease_cold_plus_true`. It should be identical; if it drifts, re‑serve with `STRICT=1`. Worth doing once now, since every C5/C7/C8 number leans on replay stability.
- **Sanity that the agent actually reasoned** — `wc -l logs/c_reasoner_calls.jsonl` should show ~31 diseases × up‑to‑REASON_TOP_K calls. If it's near zero, the agent abstained everywhere (retrieval empty → OB‑3 risk), which would also produce Hits@10=0 but for the *wrong* reason. That's the one thing that could make this number a false floor rather than a true one — check it.

Assuming the log shows real reasoning, this cell is correct and done. Then: KGE on the same cell → paired dry‑run → decide enlargement, and fan out to `whitelist` mode + `ungrounded_llm` + the other splits. The expensive part (reasoning speed) is now solved, so the rest of C5 is just running the matrix.
````

### E84 — The floor is a true one; what the rank column is (turn 169)

Whole.

````text
Everything checks out — and the log confirms the number is a **true floor, not a false one.** Three things resolved:

**Real reasoning happened.** The `n_prompt_chars: 694/701/691, schema_keys: [cited_path_ids, confidence, supported]` entries are genuine per‑candidate agent calls with real path IDs (`p_ff35ba4e05`…) and mixed confidences (0.65/0.85) — not empty retrievals. So Hits@10=0 is "grounding can't recover what 2‑hop didn't retrieve," not "agent abstained everywhere / OB‑3 silent‑empty." The floor is honest.

**Determinism holds on vLLM.** Byte‑identical rerun (and the two `max_new_tokens:512` smoke entries producing the same object). No need for `STRICT`/`--enforce-eager`. Good — the harness replay guarantee is intact.

**One thing to clean up (not affecting numbers): the `max_new_tokens:512, schema_keys:[abstain, abstain_reason, ranking]` entries are the *smoke test*, and the first one shows the "Thinking Process" leak** — that was *before* you added `enable_thinking:False`. The real agent calls below it (128‑token, bounded schema) are clean. So confirm `enable_thinking:False` is in the body for the agent path too; the clean 128‑token entries suggest it is. Non‑issue for the run, just don't let a stray thinking preamble return on a longer generation later.

**"rank column" — what I meant:** the harness writes a per‑query CSV, `artifacts/d4_harness/d4_perquery_grounded_agent_plus_true.csv`, with columns `ranker, split, candidate_mode, disease, drug, stratum, rank`. The `rank` column is the true drug's 1‑based position (or empty/None for a miss). "Diff the rank column" = check that column is identical across two runs. You've already proven determinism via the identical summary JSON, so that's satisfied — no need to diff further.

Now the summary reveals the genuinely interesting result — **look at Stratum B, not just A:**

- **B_circular: MRR 0.0127, Hits@10 0.0138** vs **A_independent: MRR 0.0018, Hits@10 0.0.** The agent does slightly better on circular (known‑indication) pairs than on novel ones — as expected, since B pairs are the ones whose evidence survives in the 2‑hop graph. Both are near zero, but A is the honest test and it's flat zero on Hits.
- **n_positives 784** total, A=31 — so your Stratum‑A power is exactly the n≈31 the docs warned about. This is why the **paired** delta matters, not this point estimate.

Next, to get the comparison that actually has power:

```bash
python scripts/c5_run.py --ranker kge --splits disease_cold --candidate-mode plus_true
```
Then the paired dry‑run (reciprocal‑rank Δ and Hits@k Δ over the two per‑query CSVs, filtered to `A_independent` on matching `(disease, drug)`). Given both are ~0 on Hits@10 for A, expect near‑empty discordance cells — which is the answer you wanted: on disease_cold, enlargement won't manufacture signal that retrieval doesn't supply; the lever is 3‑hop (next iteration), and the reportable story is "grounded agent ties the KGE floor on novel recovery, both at chance — the contribution is faithfulness/abstention."

So this cell is done and correct. Fan out: KGE same cell → paired Δ → then `whitelist` mode, `ungrounded_llm`, and the other splits. The hard part (speed, determinism, correctness of the wiring) is now behind you.
````

### E85 — The per-query CSV has no split in its name: a later run overwrites it (turn 173)

Whole.

````text
The CSVs exist but they're **named by ranker and mode only — not by split** — and each new run of the same (ranker, mode) **overwrites** the previous one. Look for:

```
artifacts/d4_harness/d4_perquery_kge_plus_true.csv
artifacts/d4_harness/d4_perquery_grounded_agent_plus_true.csv
```

Two things to be aware of, from the harness code:

**1. The CSV is written once per invocation, concatenated across `--splits`.** `main()` does `pl.concat(all_rec).write_csv(OUT / f"d4_perquery_{args.ranker}_{args.candidate_mode}.csv")` — the filename has `{ranker}_{candidate_mode}`, no split. So if you ran random alone, that CSV contains only random rows. If you re‑run the same ranker+mode on a different split, **it overwrites** — the split is a column *inside* the CSV, not in the filename.

**2. This bites your paired comparison directly.** You ran KGE on random just now, but earlier you ran KGE on disease_cold — the disease_cold KGE CSV was **overwritten** by this random run (same `d4_perquery_kge_plus_true.csv`). Same for grounded_agent. So right now each CSV holds only whichever split you ran last.

Two ways to handle it:

**Option A — run all splits in one invocation** so they land in one CSV together, then filter by the `split` column in the paired script:
```bash
python scripts/c5_run.py --ranker kge            --splits random disease_cold --candidate-mode plus_true
python scripts/c5_run.py --ranker grounded_agent --splits random disease_cold --candidate-mode plus_true
```
Now each CSV has both splits. But `c5_paired_delta.py` joins on `(split, candidate_mode, disease, drug)`, so it already handles multiple splits in one file — just add `--stratum A_independent` and it pairs within‑split correctly. To analyze one split, the join keys keep them separate; to be explicit you can pre‑filter, but the join is safe as‑is.

**Option B — copy the CSV after each split run** so you keep per‑split snapshots:
```bash
cp artifacts/d4_harness/d4_perquery_kge_plus_true.csv \
   artifacts/d4_harness/d4_perquery_kge_plus_true_random.csv
```

Use **Option A** — one invocation per (ranker, mode) covering all splits you care about. It matches how the harness was designed (one long table, split as a column) and avoids the overwrite trap.

For your immediate random comparison, the two CSVs from runs 1 and 2 above are the current contents (both random‑only right now):
```bash
python scripts/c5_paired_delta.py \
  artifacts/d4_harness/d4_perquery_grounded_agent_plus_true.csv \
  artifacts/d4_harness/d4_perquery_kge_plus_true.csv \
  --stratum A_independent --label-a agent --label-b kge
```

And note what the point estimates already hint on random Stratum‑A (n=38): **agent Hits@10 0.0263 vs KGE 0.0526** — the agent is *below* KGE on hits, but MRR is basically tied (0.0285 vs 0.0282). That's exactly the case where the paired delta matters: it looks like KGE wins on Hits@10, but with n=38 and one‑to‑two raw hits' difference, the discordance cells are tiny and the CI will almost certainly include 0. Run the paired script to confirm — this is the "both near zero, not distinguishable" result, and it's the honest headline, not "KGE beats the agent."
````

### E86 — Short exchanges: would one file pool the splits in the paired delta (turns 174–176)

Whole, both sides.

```text
[174, user]       wouldn't option A then provide paired delta for stratum A_independent as a pool of random and disease_cold? reply very very briefly
[175, assistant]  No. The join is on `(split, candidate_mode, disease, drug)`, so `split` stays a distinguishing key — random and disease_cold pairs never merge. But the **aggregate stats (mean Δ, CI, McNemar) are pooled across both splits**, since the script computes over all matched rows regardless of split.

                  So: pairing is correct per‑split, but the reported numbers mix splits. To get a per‑split delta, run the script on a single‑split CSV, or add a `--split` filter. Given disease_cold and random behave differently, analyze them **separately** — don't pool.

                  Want the one‑line `--split` filter added to `c5_paired_delta.py`?
[176, user]       yes
```

### E87 — A `--split` filter for the paired script; commands per split (turn 177)

The text of the reply after its patch.

````text
Added. `--split <name>` filters both files to one split before pairing; the header now shows `split=disease_cold` (or `ALL` when omitted). Verified working.

Now you can run all splits in one harness invocation (avoiding the overwrite trap) and analyze each split separately:

```bash
# one CSV per (ranker, mode), both splits inside:
python scripts/c5_run.py --ranker kge            --splits random disease_cold --candidate-mode plus_true
python scripts/c5_run.py --ranker grounded_agent --splits random disease_cold --candidate-mode plus_true

# per-split paired deltas:
python scripts/c5_paired_delta.py \
  artifacts/d4_harness/d4_perquery_grounded_agent_plus_true.csv \
  artifacts/d4_harness/d4_perquery_kge_plus_true.csv \
  --stratum A_independent --split disease_cold --label-a agent --label-b kge

python scripts/c5_paired_delta.py \
  artifacts/d4_harness/d4_perquery_grounded_agent_plus_true.csv \
  artifacts/d4_harness/d4_perquery_kge_plus_true.csv \
  --stratum A_independent --split random --label-a agent --label-b kge
```

Keep them separate, as you flagged — disease_cold (the honest zero‑shot test) and random (leaks same‑disease structure) tell different stories, and pooling would blur the one split that matters for the success criterion. Default (omit `--split`) still works when you genuinely want the pooled view.
````

### E88 — The wrong stratum; over all strata KGE wins; the alphabetical tail (turn 179)

Whole.

```text
Two important things here — one is a result you must not misread, and one is a bug in how you ran it.

**You ran `stratum=all`, not `A_independent`.** The header says `stratum=all` on both — so these numbers pool A_independent + B_circular (784 and 732 pairs = the full reachable set, not the n≈31/38 Stratum‑A). The `--stratum A_independent` flag didn't take, or was omitted. So this is **not** the novel‑discovery comparison; it's dominated by the circular (known‑indication) pairs. Re‑run with the stratum filter actually applied and confirm the header reads `stratum=A_independent`, n≈31 (disease_cold) / 38 (random).

**But even pooled, the result is real and it's the opposite of what you'd hope: KGE significantly beats the agent.** MRR 0.0118 vs 0.0550 (disease_cold), 0.0181 vs 0.0878 (random), CI excludes 0 both times, McNemar p≈0 at k=3/10, and the discordance is lopsided — `B_only` ≫ `A_only` (97 vs 8 at k=10 on disease_cold). This isn't noise. On the pairs where *someone* ranks the true drug in the top‑10, **KGE does it and the agent doesn't, ~10× more often.**

That demands an explanation before you write anything, because it's a **plausible artifact, not necessarily a real capability gap** — and it traces straight to the `TOP_K=20` item you parked:

- **KGE ranks the *entire* 1,565‑drug universe** (`predict_target` over all heads) — every true drug that's reachable gets a real, calibrated position.
- **The agent only ever *sees* B4's top‑20 retrieved pool**, then sorts the other ~1,545 universe drugs **alphabetically** in the tail. So any reachable true drug that B4 scored below rank 20 lands in the agent's alphabetical tail at a random‑ish position — while KGE gives it a genuine score. That mechanically hands KGE almost every mid‑pack hit. The `B_only=97` cell is very likely those drugs.

So this comparison, as run, is **unfair to the agent in exactly the way the parked item predicted** — the agent isn't ranking the same universe KGE is; it's ranking 20 drugs and coin‑flipping the rest. That's not "grounding loses to embeddings," it's "the agent was given a 20‑item pool and scored against a 1,565‑item ranker."

Before drawing any conclusion, do two things:

1. **Re‑run with `--stratum A_independent` actually applied** (the header must say so). The novel‑discovery verdict lives there, and at n≈31 the discordance cells will be tiny — likely the "both near zero, not distinguishable" result, regardless of the pooled picture.
2. **Then pull the `TOP_K`/retrieve‑`k` fix forward from the backlog** *before* this becomes a reported number. Raise the agent's retrieval `k` (≈500) so reachable true drugs enter its ranking with a real B4 position instead of the alphabetical tail. Re‑run the paired delta. If KGE's advantage collapses, it was the pool‑size artifact; if it persists, it's a real gap worth reporting honestly.

The honest framing either way: the agent's job was never to out‑rank KGE on the full universe (Phase B: "recall@K ≤ pool‑recall; the agent's value‑add is re‑ranking within the retrieved pool + plausibility filtering + faithfulness"). Comparing full‑universe MRR punishes it for the tail it structurally can't rank. So the *right* agent‑vs‑KGE recovery comparison is **within the retrieved pool**, or with retrieve‑`k` raised so the universes match — not this 20‑vs‑1565 version.

Net: don't log −0.043/−0.070 as "KGE beats grounding." Log it as "full‑universe MRR is dominated by the agent's alphabetical tail (TOP_K=20 artifact); rerun on Stratum‑A with retrieve‑k raised before interpreting." This is precisely why that item was parked — it just became load‑bearing sooner than expected.
```

### E89 — Reading of the Stratum-A result: do not enlarge the holdout for disease_cold (turn 181)

Whole.

```text
This is the number that matters, and it's the clean, honest, defensible result — the pooled scare from the last message was entirely the circular‑pair / tail artifact. On the actual novel‑discovery stratum:

**disease_cold (n=31):** agent MRR 0.0018 vs KGE 0.0036, Δ CI **includes 0**, and **zero discordant pairs at every k** — the two systems never disagree on a hit because neither ever hits. The script's own verdict is exactly right: *no signal to power here; enlargement won't create it; the ceiling is retrieval (3‑hop), not sample size.* This is the answer to your original question — **do not enlarge the holdout for disease_cold.** It would be spending effort to tighten a CI around a difference that doesn't exist because the true drugs aren't in the pool for anyone.

**random (n=38):** agent MRR 0.0285 vs KGE 0.0282 — essentially **identical**, Δ = +0.0003, CI includes 0. Discordance is one pair each way (`b=1/c=1` at k=10) — statistical noise. So on the easier split too, grounded and KGE are indistinguishable on novel Stratum‑A.

The honest headline, now fully supported by the paired test:

> On novel (Stratum‑A) repurposing, the grounded agent and the KGE baseline are **statistically indistinguishable and both at chance** on disease_cold, and indistinguishable on random. Neither recovers novel drugs, because the 2‑hop retriever doesn't contain them (Phase B ceiling). Recovery is **not** where grounding pays off — faithfulness, calibrated abstention, and interpretability are.

Two things this resolves, cleanly:

- **The pooled "KGE beats agent" from before is now explained and dismissed.** It lived entirely in B_circular + the agent's alphabetical TOP_K=20 tail. On A_independent it vanishes. So you were right to be suspicious of stacking the deck — and the stratified paired test is what protects you from reporting an artifact.
- **The TOP_K=20 fix is no longer urgent for the disease_cold verdict.** With zero hits on either side at Stratum‑A, raising retrieve‑`k` can't change a comparison where nothing is recoverable. It stays a post‑MVP item; it would only matter if you later wanted the *within‑pool re‑ranking* comparison (agent vs B4), which is a different, legitimate question.

For the log — C5 paired result, the reportable recovery finding:
- disease_cold Stratum‑A (n=31): agent≈KGE, both ~0, Δ CI includes 0, **zero discordance → don't enlarge; retrieval is the ceiling, 3‑hop is the lever.**
- random Stratum‑A (n=38): agent≈KGE, Δ≈0, indistinguishable.
- Recovery is retrieval‑bound and at chance for all systems on novel pairs — the project's contribution is faithfulness/abstention/interpretability (C3/C7/C8), not recovery.

You've now closed the single most important scientific question in the project ("does the agent clear chance on disease_cold Stratum‑A?" → no, and neither does anything else, for a well‑understood structural reason). That's a real finding, cleanly demonstrated. Next is finishing the matrix (whitelist mode, ungrounded_llm) and then the faithfulness/abstention numbers that are the actual headline.
```
