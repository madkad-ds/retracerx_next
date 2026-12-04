# ReTraceRx — Conversation record: Phase C (grounded agent and faithfulness) — Part 12 of 15: evidence — texts that exist only as chat messages, turns 109–141

Word-for-word material for the Phase C conversation record (Parts 1 to 5). Nothing here is new
analysis, and everything is reproduced as the chat left it.

## Appendix E — Texts that exist only as chat messages (continued)

How these texts are reproduced is set out at the head of Part 9.
E1–E25 are in Part 9; E26–E40 are in Part 10; E41–E54 are in Part 11; E55–E70 are here; E71–E89 are in Part 13; E90–E101 are in Part 14; E102–E107 are in Part 15.

### E55 — Reading of the harness: a different call shape; an empty list is a miss (turn 109)

Whole.

````text
The inspect output resolves all three open questions — and two of them require changes to what I gave you. Read the harness carefully:

**A — naming: fine.** `records.append((ranker.name, ...))` reads `ranker.name`, and your `GroundedAgentRanker`/`UngroundedLLMRanker` already set it. No change. (Note it also confirms the class names must match — the harness already imports `GroundedAgentRanker` and `UngroundedLLMRanker` by those exact names, so keep them.)

**B — the signature is different from what my driver assumes.** It's `evaluate(ranker, split, candidate_mode, ref)` — **four** positional args, the mode param is named `candidate_mode`, and there's a `ref` argument my driver knows nothing about. So the driver's `ev(ranker, split, mode, **kwargs)` call is wrong. You must find what `ref` is (run `c5_inspect_harness.py` again and read the full `evaluate` head, or grep how KGE is invoked) — it's likely a reference/filter object the harness needs (known-positives for filtering, or the D3 reference). Fix the driver call to:
```python
res = ev(ranker, split, mode, ref)   # supply the ref the KGE run uses
```
Look at how the existing KGE evaluation is driven (there's almost certainly a `main`/`run_all` in `d4_harness.py` or a sibling script that builds `ref` and loops rankers) — mirror that exactly rather than reconstruct it. Also note it returns `(summary, rec)` and does **not** write the CSV itself — the caller persists `rec`. So your driver must capture `summary, rec = ev(...)` and write `rec` to `d4_perquery_<ranker>_<mode>.csv` yourself (or call whatever wrapper the KGE run used).

**C — abstention: your `[]` is handled correctly, and gracefully.** This is the important one, and it's good news. The harness does:
```python
ranked = [d for d in ordering if d in pool]
...
rank = (filtered.index(true_drug) + 1) if true_drug in filtered else None
```
If your ranker returns `[]`, then `ranked` is empty, `true_drug` isn't in it, and `rank = None` — scored as a **miss**, exactly the honest-abstention semantics. So **do not set `ABSTAIN_FULL_COVER=1`** — leave abstention returning `[]`; the harness treats it as unranked, which is what you want. You can drop that env-flag branch entirely.

But **C also exposes a real bug in your `_cover`** that you must fix:

The harness builds **one universe** = `reachable | split_true` and caches `ranker.rank(dis, universe)` **once per disease**, then *re-filters* that single ordering per mode (`pool = reachable | {true_drug}` for plus_true, else `reachable`). So:

1. **The ranker is called once per disease with the union universe — not once per mode.** Your per-(split,mode) construction still works (you build a ranker per cell and the harness loops modes internally... actually no) — look again: `evaluate` is called per `candidate_mode`, but *inside* it caches `order_cache[dis]`. Since you call `evaluate` separately per mode, the agent runs twice per disease anyway — so your `_AGENT` cache across modes (keyed on `(disease, split)`) is what actually saves the second reasoning pass. Keep it; it's doing real work here.

2. **The true drug in `plus_true` may not be in the universe your ranker sees.** The universe is `reachable | split_true` where `split_true` is presumably the set of all held-out true drugs for the split — so the injected true drugs *are* in the universe. Good. But your `_cover` sorts `universe - ranked` into the tail, which means an unreached true drug gets a **deterministic mid-pack rank** (alphabetical position in ~1,565). That's fine for MRR/Hits (it's a ceiling miss either way), and it's deterministic — no change needed. Confirmed correct.

So the net changes before you run:

- **Fix the driver's `evaluate` call** to `evaluate(ranker, split, candidate_mode, ref)` and supply `ref` (copy from the KGE invocation), and **capture+persist `(summary, rec)`** yourself since evaluate returns rather than writes.
- **Delete the `ABSTAIN_FULL_COVER` branch** — plain `[]` is correct.
- Keep `.name`, keep the `_AGENT` cross-mode cache, keep the sorted tail.

Before I hand you a corrected driver: **paste the full `evaluate` head** (the ~15 lines above what you already showed — where `reachable`, `split_true`, `unreachable`, `circular`, `known`, and especially `ref` are defined), and how the KGE run calls `evaluate`. That tells me exactly what `ref` is and how `rec` gets persisted, so the driver matches your harness instead of guessing a second time.
````

### E56 — A helper script that prints the head of `evaluate`, given as chat text (turn 111)

Whole.

````text
```bash
#!/usr/bin/env bash
# dump_evaluate_head.sh — print the top of d4_harness.evaluate + how KGE calls it,
# to a file so a tmux scrollback limit can't truncate it.
set -euo pipefail
export PYTHONPATH="${PWD}/scripts"
OUT="phaseC/evaluate_head.txt"

python3 - > "$OUT" 2>&1 <<'PY'
import importlib, inspect
h = importlib.import_module("d4_harness")

def head(fn, n=45):
    try:
        src = inspect.getsource(fn).splitlines()
    except OSError:
        return "(source unavailable)"
    return "\n".join(src[:n])

print("========== evaluate() — first 45 lines ==========")
print(f"signature: {inspect.signature(h.evaluate)}\n")
print(head(h.evaluate, 45))

# What is `ref`? Show any builder/dataclass that likely constructs it.
print("\n========== candidates for the `ref` object ==========")
for name in dir(h):
    obj = getattr(h, name)
    if inspect.isclass(obj) and any(k in name.lower() for k in ("ref", "context", "bundle", "data", "eval")):
        print(f"\n--- class {name} ---")
        print(head(obj, 30))
    if inspect.isfunction(obj) and any(k in name.lower() for k in ("ref", "load", "build", "prepare", "main", "run")):
        print(f"\n--- def {name}{inspect.signature(obj)} ---")
        print(head(obj, 30))
PY

echo "wrote $OUT"
echo "----- preview (first 60 lines) -----"
sed -n '1,60p' "$OUT"
```

Run it, then either read the preview it prints or open the file:

```bash
bash dump_evaluate_head.sh
less phaseC/evaluate_head.txt      # or: sed -n '1,120p' phaseC/evaluate_head.txt
```

What I need from `phaseC/evaluate_head.txt` to correct the driver: the lines that define **`reachable`, `split_true`, `unreachable`, `circular`, `known`**, and above all **what `ref` is** (its type / where it comes from). If those are built *inside* `evaluate` from `ref`, then `ref` is one bundle object — and I need to see its class. Also useful, if it's in this module: any `main`/`run`/`prepare` function that shows **how the KGE run constructs `ref` and calls `evaluate`**, since mirroring that is the safest way to wire your two rankers in.

If the `ref` builder lives in a *different* file (e.g. a `d4_run.py` or wherever KGE was evaluated), tell me the filename and I'll give you a one‑liner to dump that instead.
````

### E57 — No driver of its own: register the rankers in the harness (turn 113)

The reply without its code sketch of the ranker classes and without its closing notes.

````text
This is the whole contract — and the honest move is **not to write my own driver at all.** Your `d4_harness.py` already has a `main()` that builds `ref`, loops splits, writes both the summary JSON and the `d4_perquery_<ranker>_<candidate_mode>.csv`. My `c5_run_harness.py` would just reimplement it (and reintroduce risk). The harness was built so Phase B/C rankers "append rows in this same schema" — so the correct C5 is to **register your two rankers in the harness's `RANKERS` dict and invoke its own `main()`.**

[…]

**So C5 becomes three concrete edits, no new driver:**

1. **Fix the two ranker classes** in `c5_rankers.py` to `__init__(self, split, device=None)`; keep `.name`, `_cover`, and the cache. Delete `c5_run_harness.py` and the `ABSTAIN_FULL_COVER` branch — both obviated.

2. **Register them in the harness.** In `d4_harness.py`, import and add to `RANKERS`:
```python
from c5_rankers import GroundedAgentRanker, UngroundedLLMRanker
RANKERS = {**RANKERS, "grounded_agent": GroundedAgentRanker,
                       "ungrounded_llm": UngroundedLLMRanker}
```
(Confirm `RANKERS` currently holds `kge`/`mock`; you're adding, not replacing.)

3. **Run the harness's own `main()`** — it already does everything:
```bash
python scripts/d4_harness.py --ranker grounded_agent --splits disease_cold --candidate-mode plus_true
# then whitelist, then random, then ungrounded_llm ...
```
````

### E58 — The edit that wires the two rankers into `d4_harness.py` (turn 115)

As given in the reply.

```python
# --- Phase C: replace the deferred placeholders with the real rankers ---
from c5_rankers import GroundedAgentRanker as _GA, UngroundedLLMRanker as _UL
RANKERS["grounded_agent"] = _GA
RANKERS["ungrounded_llm"] = _UL
```

### E59 — Run lines and two checks for the wired harness (turn 115)

The text of the reply outside its tool calls.

````text
Delete `c5_run_harness.py` and `c5_inspect_harness.py` — obviated. Then C5 runs entirely through the harness's own `main()`:

```bash
python scripts/d4_harness.py --ranker grounded_agent --splits disease_cold --candidate-mode plus_true
python scripts/d4_harness.py --ranker grounded_agent --splits disease_cold --candidate-mode whitelist
python scripts/d4_harness.py --ranker ungrounded_llm --splits random disease_cold --candidate-mode plus_true
```

Two correctness checks to run first, both cheap:

1. **Refactor‑faithfulness is already your safety net** — the module docstring says running `kge` through `evaluate` reproduces D3 exactly. So before trusting your rankers' numbers, `python scripts/d4_harness.py --ranker mock --splits random` should still give the random‑chance floor, confirming your import edit didn't break the harness.
2. **`run_agent` needs no `mode`** — I dropped it from the constructor, and `run_agent(disease_graph_id=disease, split=split)` uses its default mode internally (which the agent ignores for retrieval anyway). Confirm your `run_agent` signature still defaults `mode` so this call is valid — it does in the c2 version I gave you.

Net: C5 is a two‑line import edit in `d4_harness.py` plus the signature‑fixed `c5_rankers.py`. No custom driver, no new metric code — exactly the "rankers only score" design the harness was built for.
````

### E60 — `b4_rank.py` is fine; the top 20 prunes reachable true drugs (turn 117)

The text of the reply outside its one tool call.

````text
First — the mock run confirms your harness edit is clean: `A n=38, Hits@10=0.0, MRR=0.0025, C=22p/20d (ok=True)` is exactly the Phase D random‑chance floor (D3/D8). The import didn't disturb the engine.

Let me check b4_rank against the frozen Phase B decisions rather than eyeball it.

[one search of the project's Phase B status document]

Checked against the frozen Phase B record. Verdict: **b4_rank.py is fine to run, and Phase B does not need re‑ranking** — but there's one thing to verify (config), and the mock run already proved the harness is intact.

**The weights are correct — via the config, not the hardcoded defaults.** This is the one place b4_rank.py *looks* wrong but isn't. The module hardcodes `W_KGE, W_SUP, W_SPEC = 0.6, 0.3, 0.1` (the how‑to MVP values), but `_cfg()` overrides from `data/retrieval/b4_config.json`, and the status record confirms that config holds the frozen decision: **`b4_config.json` | weights 0.2/0.4/0.4, SUP_CAP 5, TIER2_PENALTY 0.5, TOP_K 20, TOP_M 3, DEFAULT_SPLIT disease_cold** (line 208), matching D‑B15 (KGE demoted because AUROC≈0.44, at chance on cold splits). So as long as that config file exists, the agent ranks with the frozen weights. One‑line check:
```bash
cat data/retrieval/b4_config.json
# expect W_KGE/W_SUP/W_SPEC = 0.2/0.4/0.4, TOP_K 20, TOP_M 3
```
If that file is present (it's listed as a frozen Phase B artifact, so it should be), b4 is running exactly as B4 was frozen — the hardcoded 0.6/0.3/0.1 never take effect. If it's somehow missing, that's the only correctness bug, and restoring it is the fix.

**Split threading is already proven correct — from your own logs.** D‑B14/D‑D8 require each split score with its own RotatE model or it leaks. Your earlier eval output showed `KGE split=disease_cold: 190284 entities` on the disease_cold run and `KGE split=random: 190490 entities` on the random run — the agent loaded the *right* per‑split model each time. So `retrieve_candidates(split)` → `build_contract(split)` → `rank_candidates(split)` → `score_pairs(split)` threads end‑to‑end. No `DEFAULT_SPLIT` fallback leak. ✓

**No Phase B artifact needs regenerating.** b4_rank produces nothing frozen — it's called live by the agent through B6, deterministic and split‑parameterised, and the B6 cache key includes split (so no cross‑split contamination, D‑B21). The frozen Phase B artifacts (b7 recall, the b3 census, the contract) are independent of b4's runtime output. So "re‑rank Phase B with the current script" isn't needed — b4_rank *is* the frozen script (dated 2026‑07‑31, D‑B15/D‑B16 baked in).

**The one thing that genuinely affects your C5 numbers is `TOP_K=20` — and it's a design choice, not a bug.** B4 prunes to the top‑20 by composite score (line 208 / C‑3: "median hit rank ~80, recall@20 ≪ pool_recall — the ranker is second‑order"). So a reachable true drug that B4 scores at rank ~80 is pruned before the agent ever sees it, lands in the harness's sorted tail, and scores as a near‑miss. That's *why* C‑1 says Stratum‑A recall is 0.0 everywhere — but it means your agent's recovery in C5 is inheriting B4's top‑20 cut, not just reachability. Two honest options:

- **Report as‑is** — the agent faithfully reflects the deployed B4 top‑20 pipeline; recovery is retrieval‑ranking‑bound (C‑3), which is the true story.
- **Raise the retrieved pool for the capability run** — call the agent's retrieval with a larger `k` (the `RETRIEVE_K` knob) so reachable‑but‑low‑ranked true drugs reach the agent's ranking (still reasoned over only top‑REASON_TOP_K; the rest ride the B4 tail order). This separates "retrieval couldn't rank it top‑20" from "retrieval couldn't find it at all." Given C‑3 says median hit rank is ~80, k=20 is materially suppressing recall — so for the capability number, k≈100–200 is worth a run.

Net: nothing to re‑run in Phase B; confirm `b4_config.json` exists with 0.2/0.4/0.4; and decide the `TOP_K`/retrieve‑`k` denominator before the C5 capability run, since that (not the weights) is what bounds the agent's recovery. Faithfulness is untouched by all of it.
````

### E61 — Logged for the improvement iterations: a larger pool, per-split weights (turn 119)

Whole.

````text
Confirmed — `b4_config.json` holds the frozen D‑B15 decision (0.2/0.4/0.4, KGE demoted; TOP_K 20, TOP_M 3). So b4_rank is running exactly as Phase B froze it: the hardcoded 0.6/0.3/0.1 defaults are dead code, overridden by this file. No correctness issue, no Phase B re‑run. b4 is clean.

Note the config's own `_comment` — "Revisit per‑split after B7 recall" — is Phase B itself flagging the same thing: these weights are the disease_cold set, and per‑split tuning was explicitly deferred. So your instinct about the global‑vs‑per‑split weights was already anticipated and parked by Phase B.

**Logged — post‑MVP improvement backlog:**

- **Raise the retrieved pool for the capability run.** B4's `TOP_K=20` prunes reachable‑but‑low‑ranked true drugs (C‑3: median hit rank ~80, so k=20 materially suppresses recall) before the agent sees them → they fall to the harness sorted tail as near‑misses. For the capability (`plus_true`) number, raise the agent's retrieval `k` (≈100–200) so recovery is bounded by *reachability + ranking*, not by an arbitrary top‑20 cut. Reason over top‑`REASON_TOP_K` as now; the rest ride the B4 tail order. Separates "couldn't rank it top‑20" from "couldn't find it." Scope: eval‑side `k` only, no retrain, no Phase B change.
- **Companion item (same backlog):** per‑split B4 weights (D‑B15 provisional / config `_comment`) — 0.2/0.4/0.4 is the cold‑split set; `random` may warrant restoring KGE weight since it's not at chance there.

Both are improvement‑iter items, not MVP blockers — the MVP reports recovery honestly as retrieval‑ranking‑bound (C‑1/C‑3), which is the true and defensible story.

Where that leaves C5: the wiring is correct and the harness is intact (mock = chance floor). You're clear to run the real rankers at the frozen k=20 for the MVP:
```bash
python scripts/d4_harness.py --ranker grounded_agent --splits disease_cold --candidate-mode plus_true
```
Start with that one cell as the end‑to‑end smoke (it exercises retrieval + agent + verifier + harness scoring together for the first time), confirm it writes `d4_grounded_agent_disease_cold_plus_true.json`, then fan out to the other splits/modes and `ungrounded_llm`. The k‑raise waits for the improvement iteration.
````

### E62 — The harness stays untouched: a runner injects the rankers (turn 121)

The text of the reply outside its tool calls.

````text
Good catch to press on this — my "two‑line edit in `d4_harness.py`" was imprecise, and there's a cleaner answer that touches the harness **zero** times. Let me correct it.

The situation: `d4_harness.py` already defines `RANKERS` with `"grounded_agent"`/`"ungrounded_llm"` keys pointing at the placeholder classes that raise `NotImplementedError`. So you *do* have to change what those keys map to — it's not "no changes." But editing `d4_harness.py` is the wrong place to do it: it's a **frozen Phase D artifact**, and making it `import` Phase C code (retrieval, agent) inverts the dependency direction (Phase C consumes Phase D, not the reverse).

The clean fix: a tiny **Phase C runner** that injects the real rankers into the harness's `RANKERS` dict at import time, then calls the harness's own `main()`. Zero edits to the frozen file.

[one shell call: the two obviated scripts removed, c5_rankers.py rewritten, c5_run.py created, py_compile; present_files]

So the precise answer: **no edit to `d4_harness.py` at all.** C5 is exactly two new Phase C files:

1. **`c5_rankers.py`** — the two real ranker bodies, constructor `(split, device)` to match `RANKERS[args.ranker](split, device)`, `rank(disease, universe)` returning a deterministic full‑coverage ordering (abstention → `[]` → harness scores a miss).
2. **`c5_run.py`** — a 4‑line runner that reassigns `H.RANKERS["grounded_agent"]`/`["ungrounded_llm"]` on the harness's own dict object, then calls `H.main()`. Because it mutates the same dict `main()` reads, both `choices=list(RANKERS)` and `RANKERS[args.ranker](...)` pick up the real classes.

Why the runner beats editing the harness:
- `d4_harness.py` stays byte‑identical to the frozen Phase D artifact — no risk of voiding the "KGE reproduces D3 exactly" guarantee, and no backward Phase D→Phase C import.
- The placeholder classes stay as documentation of the frozen interface; you're overriding the *registry*, not the file.

Delete the two scripts I over‑built earlier (`c5_inspect_harness.py`, `c5_run_harness.py`) — already removed on my side; obviated now that you've shown me the harness.

Run order, unchanged in spirit:
```bash
export PYTHONPATH="$PWD/scripts"
export REASONER_MODEL_REPO=Qwen/Qwen3.5-9B
# harness still intact through the runner (chance floor):
python scripts/c5_run.py --ranker mock --splits random
# first true end-to-end cell (retrieval + agent + verifier + harness scoring):
python scripts/c5_run.py --ranker grounded_agent --splits disease_cold --candidate-mode plus_true
```
Confirm it writes `artifacts/d4_harness/d4_grounded_agent_disease_cold_plus_true.json` and the per‑query CSV, then fan out to the other splits/modes and `ungrounded_llm`.

One thing to know so it's not a surprise: `c5_run.py` imports `c5_rankers` → `c2_agent`/`c6_ungrounded` → `c1_reasoner`, but the reasoner model loads lazily (first `rank()` call), so `--ranker mock` and `--ranker kge` won't spin up Qwen — only the agent/ungrounded runs do.
````

### E63 — Short exchanges while the first agent cell runs silently (turns 123–126)

Whole, both sides.

```text
[123, assistant]  Yes.
[124, user]       still no progress.  wait? yes/no only.
[125, assistant]  Yes.
[126, user]       why are there no logs? (still waiting) reply very very briefly
```

### E64 — Why there are no logs (turn 127)

Whole.

```text
Because the harness reasons **silently in a per‑disease loop with no progress print.** After the model loads, `evaluate` calls `ranker.rank(dis, universe)` for each disease_cold holdout disease; each call runs the full agent (retrieve + up to `REASON_TOP_K` greedy generations) on the un‑accelerated kernel, and neither the harness loop nor the agent emits anything mid‑run. So silence = working, not hung.

Confirm it's alive: in another shell, `nvidia-smi` — pegged GPU = generating.

Rough time: (#diseases × ~REASON_TOP_K generations) on the slow fallback = many minutes to hours. Kill it and smoke smaller first: `REASON_TOP_K=3` on one disease via `c2_agent.py` to time a single rank, then estimate.
```

### E65 — An accelerated kernel, and the bigger lever (turn 129)

Whole.

````text
Yes — the "fast path not available" warning names exactly what's missing. Qwen3.5's linear‑attention layers have an optimized kernel from `flash-linear-attention` (fla), and without it transformers falls back to a slow pure‑PyTorch path. Installing it is the accelerated kernel.

```bash
source .venv-data/bin/activate
uv pip install flash-linear-attention --constraint <(uv pip freeze | grep -i '^torch==')
# the warning also mentions causal-conv1d (used by some hybrid layers):
uv pip install causal-conv1d --constraint <(uv pip freeze | grep -i '^torch==')
python -c "import fla; print('fla', fla.__version__)"
```
Then re‑run the agent — the "fast path is not available" line should disappear, and per‑token generation speeds up materially. Hold the torch pin (the `--constraint`) so fla doesn't drag a different CUDA build in; these packages compile against torch/CUDA, so that's the one thing to watch.

Two caveats, honestly:

- **`fla` often needs to build CUDA kernels** (Triton/nvcc), so the install may be slow and requires the CUDA toolchain present. If it fails to build against torch 2.13+cu130, that's the risk — fall back to the options below.
- **It speeds up generation, not the loop structure.** You're still doing (#diseases × `REASON_TOP_K`) sequential greedy generations. fla makes each faster; it doesn't parallelize them.

If fla won't build or isn't enough, the bigger lever is the one you already have parked:

- **vLLM (S1).** vLLM ships fused attention + continuous batching and would batch the per‑candidate generations, which is a far larger speedup than fla alone. This is precisely the "full‑matrix harness run is slow → S1 pays for itself" moment I flagged. For a one‑time report run you can serve Qwen on vLLM and point `c1_reasoner`'s `generate_json` at the HTTP endpoint (the interface is unchanged — that's why S1 was scoped as a drop‑in).
- **Cheap non‑kernel wins meanwhile:** `REASON_TOP_K=3–5` (fewer generations/disease), and confirm `device_map="auto"` actually put the whole model on GPU (if it spilled layers to CPU, that alone would explain the crawl — check `nvidia-smi` shows ~18 GB resident).

Practical path: try `fla` first (one install, no code change); if it builds and the warning clears, re‑time a single disease with `c2_agent.py` before launching the full split. If it doesn't build, that's your signal to pull S1's vLLM forward for the report run rather than fight the kernel.
````

### E66 — The backlog as it stood (turn 131)

Whole.

```text
Here's the consolidated backlog from this session — parked items, in rough priority.

**Stretch ladder (explicitly post‑MVP, from the plan):**
- **S1 — vLLM serving + AWQ INT4 quantization + throughput/latency/cost benchmark.** Assets already built and parked in `phaseC/stretch/S1_serving/`. Now also the pragmatic fix for the slow harness runs.
- **S3 — TxGemma‑Chat reasoner ablation.** Drop‑in behind `generate_json` (swap `REASONER_MODEL_REPO`). Assets for the property‑tool version parked in `phaseC/stretch/property_tool/`.
- **S3 temporal holdout — killed.** Ruled out in Phase A; not a stretch item. (Logged as no‑go.)

**Eval correctness / rigor (before quoting report numbers):**
- **Raise retrieved `k` for the capability run.** B4's `TOP_K=20` prunes reachable‑but‑low‑ranked true drugs (median hit rank ~80, C‑3) → they fall to the harness tail as near‑misses. For `plus_true` capability, retrieve k≈100–200 so recovery is reachability+ranking‑bound, not top‑20‑bound. Eval‑side only, no retrain. *(You explicitly asked to circle back to this post‑MVP.)*
- **Per‑split B4 weights.** `b4_config.json` holds the disease_cold set (0.2/0.4/0.4, KGE demoted); the config's own `_comment` defers per‑split tuning. `random` may warrant restoring KGE weight since it's not at chance there.
- **Full‑holdout faithfulness numbers with D7 bootstrap CIs.** n=10 was smoke; report needs the full frozen holdout per split, point estimates paired with CIs. Never quote `whitelist` Stratum‑A points (n=4–6, uninterpretable).
- **Split the grounded unfaithful rate** into `n_unsupported` (C8 calibration signal) vs `n_citation_failure` (C3 verifier‑catch) — the two‑liner you added to `c3_faithfulness_eval.py`; confirm it's in the file you run.

**Writeup caveats to resolve (not code):**
- **ungrounded_free recovery is memorization/circular, not novel discovery** — check the strata of its recovered pairs before quoting the 0.7/0.5; likely Stratum‑B.
- **ungrounded 1.0 hallucination is by construction** — state it plainly, don't oversell.

**Phase C remaining core (not parked — the actual next work):**
- **C5** — finish the harness runs (blocked right now only by reasoner speed → fla/vLLM).
- **C7** — blinded plausibility (D5(d)); where the deferred rationale comes back, generated only for the ~30–50 sampled cases.
- **C8** — abstention/calibration numbers.
- **C9/C10** — writeup framing + write D5(c)/D5(d)/D6 back to the status records.

**Environment decisions to log (Phase C errata‑equivalents):**
- transformers bumped for `qwen3_5` (torch pin held); `accelerate` added; guided backend lmfe→xgrammar; **xgrammar doesn't enforce string maxLength** (keep free text out of guided objects → per‑candidate reasoning); `dtype=` replaces `torch_dtype=`; node ids are **mixed‑form** (CHEMBL underscore / DrugBank colon) — never normalize colons, match recovery on InChIKey; fla/causal‑conv1d for the accelerated kernel (in progress).

Two genuine open questions still unresolved (not just parked):
1. **Is the slow run actually on‑GPU?** Confirm `device_map="auto"` didn't spill layers to CPU (`nvidia-smi` ~18 GB resident) — that would masquerade as "slow kernel."
2. **fla vs vLLM decision** — if `flash-linear-attention` builds cleanly it's the cheap fix; if not, pull S1's vLLM forward for the report run.

The single most load‑bearing item is the reasoner‑speed unblock (fla or vLLM) — everything in C5/C7/C8 is gated on it, since they all replay the agent across the full holdout.
```

### E67 — What needs changing, what does not, and what changes in the later sub-phases (turn 135)

Whole.

```text
I cross‑referenced the synthesized invariants against what C0–C5 actually built. Here's the reconciliation.

## 1. What needs changing

- **`c3_faithfulness_eval.py` is a parallel eval path — the one clear invariant violation.** It samples `--n-diseases 10` and recomputes recovery independently of the harness. The synth is explicit: "don't add a parallel eval path… enforced structurally by D‑D16/D‑D17." Change it to (a) drop its own recovery entirely (read recovery from the harness per‑query CSVs), and (b) compute hallucination over the **full frozen holdout**, on the **same pairs** the harness scores — not a subsample. Sampling also breaks the paired agent‑vs‑baseline delta that D‑D22 says is the only thing with statistical power at Stratum‑A n=24–38.
- **Add a rank‑derived pseudo‑score convention for AUROC (D5b), applied identically to agent *and* ungrounded.** Neither has a calibrated triple score. The synth says decide this once and apply to both non‑KGE systems the same way. Do **not** use the agent's `confidence` for AUROC (the LLM has none → asymmetric); use `1/rank` (or similar) for both, with the calibration caveat stated.
- **Wire the third verifier check (or formally waive it).** Phase B lists three checks: (1) path_id in the contract, (2) re‑derives via shared `compute_path_id`, (3) triples exist in the graph under **undirected** matching. Our `c3_verify` does 1+2; check 3 (`edge_exists_undirected`) is written but optional. Decide: enable it, or document that contract‑membership + hash re‑derivation subsumes it because paths are graph‑derived by construction. The synth's recurring‑root‑cause warning argues for reading the artifact (enable it) rather than trusting the assumption.
- **Add a graph‑RAG (B4‑only) ranker.** The synth wants the clean matrix KGE / graph‑RAG / agent / ungrounded on the *identical* rank‑of‑true‑drug metric, and Phase B specifically asks to "measure whether agent re‑ranking lifts true drugs within top‑K vs B4's ranking." We have agent + ungrounded + KGE; the B4‑order‑no‑LLM ranker is missing. It's cheap (no reasoner) and isolates the agent's re‑ranking value‑add.
- **Add per‑generation logging.** Phase B: "log every generation, matching B6's determinism ethos." We fixed temp 0 + seed but don't log each reasoner call. Add `logs/c_reasoner_calls.jsonl` for reproducibility/audit.
- **Lead evaluation with disease_cold, not random.** We've been foregrounding random. The success criterion is explicitly "does the agent clear chance on disease_cold Stratum‑A (paired)." Random/drug_cold leak same‑disease structure — wins there are less meaningful. Reporting/emphasis change, plus make disease_cold the default first run.
- **Verify the metabolite/hormone down‑ranking actually happens in core reasoning.** Phase B names this ("GLUTAMIC ACID down‑ranked") as C's *honest value‑add* — but we parked TxGemma to stretch. Confirm the agent's `supported:false`/confidence already demotes metabolites via reasoning; if it doesn't, that's a core gap, not a stretch one.

## 2. What doesn't need to change

- **Ranker → `rank(disease, universe)` → one per‑query schema.** The C5 adapters rank the harness‑provided universe (`reachable | split_true`), append to the frozen D‑D17 table, and never re‑derive a holdout/universe. Structurally compliant.
- **No edit to `d4_harness.py`** — the `c5_run.py` injection keeps the frozen Phase D artifact byte‑identical (respects "freeze the frozen things"). Correct dependency direction.
- **`compute_path_id` imported/shared, never reimplemented; undirected orientation preserved** (D‑B18/B19).
- **Split‑consistency holds** — proven from your logs (`KGE split=random` vs `disease_cold` loaded the right per‑split model); eval on split S uses model S, no leak.
- **Determinism** — greedy (temp 0) + fixed seed, matching B6.
- **Agent cannot discover / can't propose an un‑retrieved drug** — guided decoding constrains `drug_graph_id` to the retrieved candidate enum; the rest of the universe is a sorted tail, not a "recommendation." Recall@K ≤ B's pool‑recall by construction.
- **Abstention → `[]` → harness scores a miss** — confirmed against `evaluate()`.
- **TxGemma kept separate from graph evidence** — the C2 hook attaches a *flag lookup*, never a citable path; provenance separation respected for when it's added (stretch).
- **B6 cache reuse, read‑only, deterministic tools; contract v1.0 consumed not mutated.**

## 3. Future Phase C sub‑phases that change from current plans

- **C3 (verifier + faithfulness):** convert the eval from sampler to a **full‑holdout, harness‑paired** faithfulness instrument (no independent recovery); decide the 3rd verifier check; keep guided‑decoding as the "reject" mechanism but document it as the chosen alternative to reject‑and‑regenerate (self‑correct stays for the unconstrained ablation). Report hallucination as the headline over the full holdout with CIs.
- **C5 (harness):** add the **graph‑RAG (B4) ranker**; define + apply the **rank‑derived pseudo‑score** to agent + ungrounded; run all systems on the **same pairs** for D‑D22 pairing; make disease_cold the lead.
- **C7 (plausibility, D5d):** decide **rubric + blinding protocol before generating**; when the deferred rationale returns, constrain it to the **single hop** (max_level 2 — no embellishment past "drug targets a disease‑associated gene"); score plus_true Stratum‑A/B with bootstrap CIs (never `whitelist` Stratum‑A points, n=4–6).
- **C8 (abstention/calibration):** add the **agent‑vs‑B4 re‑ranking lift** measurement (needs the new graph‑RAG baseline); split the unfaithful rate into `n_unsupported` (calibration) vs `n_citation_failure` (verifier‑catch); quantify metabolite/hormone demotion as the plausibility‑filter contribution.
- **C9/C10 (writeup + writeback):** lead with the **paired disease_cold Stratum‑A delta**; report **overlapping CIs honestly** ("both near zero on novel"), resist the circularity‑inflated aggregate 0.25; log the pseudo‑score caveat and the 3‑check verifier definition into D5c/D5d/D6.
- **Pre‑C‑final gate (Phase A/holdout decision):** decide **now** whether 217 graph‑independent positives / Stratum‑A n=24–38 is enough or the holdout should be enlarged for statistical power — the synth flags this as a "decide before C's final run" item, and it's upstream of C, so it can't be deferred to C's end.
- **Not Phase C, but blocks the final D6 you write into:** the logged Phase D debts **ED9** (re‑run D3 split‑by‑split post known‑filter fix) and **ED10‑cand** (negative‑count provenance), plus Phase B **OB‑3** (mech_relations fallback — a silently‑empty retrieval would make the agent abstain for the wrong reason). Confirm these before the final matrix.

The through‑line: nothing in the *core mechanism* (agent, verifier, harness wiring, determinism, universe discipline) needs to change — that's compliant. What changes is **eval hygiene** (kill the parallel path, full holdout, pairing, pseudo‑scores, CIs, disease_cold lead) and **one missing baseline** (graph‑RAG), all of which are about making the numbers honest and comparable rather than about the pipeline being wrong.
```

### E68 — The files to fix (turn 137)

Whole.

```text
Files to fix, mapped to each item in "What needs changing":

- **`c3_faithfulness_eval.py`** — biggest change: stop being a parallel eval path. Drop its independent recovery; read recovery from the harness per‑query CSVs; compute hallucination over the **full frozen holdout** on the **same pairs** the harness scores (remove `--n-diseases` sampling). Also where the disease_cold‑lead default belongs.

- **`c3_verify.py`** — wire in (or formally waive with a documented reason) the **third verifier check**: `edge_exists_undirected` against the graph. Currently written but optional.

- **`c5_rankers.py`** — add the **graph‑RAG (B4‑only) ranker** class, and add the **rank‑derived pseudo‑score** output (e.g. `1/rank`) applied identically to the agent and ungrounded rankers for AUROC/D5b.

- **`c5_run.py`** — register the new graph‑RAG ranker into `H.RANKERS` alongside the two already injected.

- **`c1_reasoner.py`** — add **per‑generation logging** (`logs/c_reasoner_calls.jsonl`) to `generate_json`/`generate_text`, matching B6's determinism/audit ethos.

- **`c2_agent.py`** — verify/confirm the **metabolite‑hormone down‑ranking** actually occurs in core reasoning (the `supported:false`/confidence demotion of GLUTAMIC‑ACID‑type hits). Change only if the check shows it isn't happening; otherwise this is a verification task, not an edit.

Two clarifications on scope:

- **New file likely needed, not just edits:** the **graph‑RAG ranker** could live in `c5_rankers.py` (cleanest — it's a ranker) or a small `c5_graphrag_ranker.py`. It wraps `b4_rank.rank_candidates` order directly (no reasoner), so it's light.
- **Not a file change:** the "lead with disease_cold" item is mostly reporting/run‑order discipline; the only code touch is defaulting the eval to disease_cold (in `c3_faithfulness_eval.py`, already listed).

Items from the response that are **not** file fixes (so excluded here): the Phase A/holdout‑size decision, and the ED9/ED10‑cand/OB‑3 debts — those are upstream Phase A/B/D verification tasks, not Phase C script edits.
```

### E69 — The holdout-size decision and the debts ED9, ED10-cand and OB-3, explained (turn 139)

Whole.

```text
Brief explanation of each — these are all upstream (Phase A/B/D) items that gate Phase C's *final* run, not its mechanism.

**Phase A / holdout‑size decision.** Your statistical power comes from Stratum‑A (graph‑independent) positives — currently ~217 total, splitting to n≈24–38 per split. At that size, no single system's Stratum‑A point estimate is stable (wide CIs), and only the *paired* agent‑vs‑baseline delta on identical pairs has any power (D‑D22). The decision: is 217 enough to detect a real agent‑vs‑baseline difference, or should the holdout be enlarged before C's final run? It's a Phase A question because more evaluable Stratum‑A pairs means reconstructing the holdout (more graph‑independent positives), which touches leakage control and splits. It must be decided *now*, not at C's end — if you enlarge later, every C/D number computed before it is invalidated and must be re‑run.

**ED9 — the D3 cross‑split known‑filter mutation.** D3's evaluation mutated a shared `known`‑indications dict across splits (the `known0`→`known` per‑split copy in `evaluate` is the *fix* for this). The bug: filtering for one split leaked known‑drug removals into another, so D3's *published* KGE numbers were produced *before* the fix. The debt: re‑run D3 split‑by‑split with the corrected harness and confirm the KGE baseline numbers don't move. If they do, your KGE floor — the thing the agent is compared against — shifts, and the whole D6 matrix rebaselines.

**ED10‑cand — negative‑count provenance.** The evaluation uses fixed negative sets (random = 319, drug_cold = 323 negatives). The debt is simply confirming these counts are the *intended* frozen artifacts and not an artifact of a wrong slice/filename/column (the recurring "filename treated as content" failure mode). Cheap to verify, but if the negative sets are wrong, AUROC/ranking metrics that use them are wrong for every system.

**OB‑3 — the `mech_relations` fallback (Phase B retrieval).** There's an open behavior where retrieval can fall back / return empty on certain relation lookups. The hazard for Phase C specifically: a *silently‑empty* retrieval makes the agent correctly emit "no candidates → abstain" — but for the *wrong reason* (retrieval broke, not "genuinely no candidates"). That's nearly impossible to diagnose through the agent layer, because the agent's behavior looks correct. Close it (confirm retrieval fails loudly, not silently) *before* C leans on the retriever at full‑holdout scale, or you risk a batch of false abstentions polluting the abstention/calibration numbers (C8).

Common thread: none of these change how the agent/verifier/harness *work* — they're correctness gates on the *inputs and baselines* the final matrix is built from. ED9 and the holdout‑size decision are the two that can move real numbers (KGE floor; statistical power); ED10‑cand and OB‑3 are guard‑rails against silent wrongness. All four are "confirm before the final Phase D run," and the holdout‑size one is the only one that's genuinely time‑pressured, since it's the most expensive to undo.
```

### E70 — The paired delta is continuous per pair (turn 141)

Whole.

```text
Continuous per pair — not binary.

The paired unit is the reciprocal rank of the true drug: **Δ = (1/rank_agent − 1/rank_baseline)** per held‑out pair, each term in [0,1] (0 when unranked/missed). That's the MRR‑style delta, and it's continuous.

If instead you pair on **Hits@k** (is the true drug in top‑k), the per‑pair outcome is binary (0/1), and the delta per pair is in {−1, 0, +1} — a discordant/concordant sign, which is the McNemar/sign‑test framing.

So it depends which metric you pair on: reciprocal‑rank delta = continuous; Hits@k delta = binary‑derived. For n≈24–38 Stratum‑A, the continuous reciprocal‑rank delta (paired bootstrap) generally has more power than the binary Hits@k sign test, which is why D‑D22's paired‑delta framing leans on rank, not hit/miss.
```
