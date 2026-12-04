# ReTraceRx — Conversation record: Phase E (deployment, demo and report) — Part 10 of 12: evidence — chat texts 2 of 4

Word-for-word material for the Phase E conversation record (Parts 1–5, prefix
`RETRACERX_CHATDOC_E_Deploy_Demo_Report_`). Nothing here is new analysis, and everything is
reproduced as the chat left it.

## Appendix E — Texts that exist only as chat messages (continued)

E15–E25. The notes at the head of Appendix E are in Part 9.

### E15 — The API and its smoke test, first form (turn 29)

Reply to turn 28. The call shapes it builds on were replaced at turn 33 (§8.3).

````text
[a look-up in the Phase C status document for the entry-point names]

E1 is green, so now E2: wrap the grounded agent and the ungrounded baseline in a FastAPI service that loads once and serves the contract-shaped response the UI needs. I've bound it to the documented Phase C entrypoints — `run_agent` (from `c2_agent`) and `run_ungrounded` (from `c6_ungrounded`, confirmed to expose it) — and folded in the E2 watch-outs (load once, read-only tool objects, a Neo4j-safe request timeout).

One thing I can't see from here is the exact public signature of `run_agent` inside `c2_agent.py` (only the status docs, which name it `run_agent`). So there's a single clearly-marked import block to adjust if it differs. Quick confirm before you run:

```bash
grep -nE "^def run_agent|^def run_ungrounded|^class .*Ranker" scripts/c2_agent.py scripts/c6_ungrounded.py
```

Let me write the service.

[e2_api.py and e2_smoke_api.py written; compiled; copied and presented]

Two files for E2: `e2_api.py` (the service) and `e2_smoke_api.py` (a smoke test on the c\*_smoke pattern). Drop both in `scripts/`.

**Before running**, confirm the entrypoint names match — this is the one thing I inferred from the status docs rather than the actual source:

```bash
grep -nE "^def run_agent|^def run_ungrounded|^class .*Ranker" scripts/c2_agent.py scripts/c6_ungrounded.py
```

If `run_agent`/`run_ungrounded` show up with a `(disease_text, ..., mode=...)`-compatible signature, you're set. If either name differs, change the single marked import block at the top of `e2_api.py` and tell me — I'll adjust.

**Run it** in a shell where the preamble has been sourced (so `REASONER_BACKEND=vllm` and `VLLM_*` are exported and `PYTHONPATH` includes `scripts/`):

```bash
# terminal 1 — the service
uvicorn e2_api:app --host 127.0.0.1 --port 8080
```

On startup it does a **warm call** (one `run_agent` on "type 2 diabetes") so the agent's Neo4j driver, vLLM client, graph, and verifier all initialize before serving — the "load once, not per request" rule. Expect the first boot to take a few seconds for that. If warm fails it downgrades to a `/health` warning rather than refusing to start.

```bash
# terminal 2 — smoke test
python scripts/e2_smoke_api.py                      # T2D, whitelist
python scripts/e2_smoke_api.py --disease "alzheimer disease" --mode plus_true
```

Or by hand:

```bash
curl -s localhost:8080/health | jq
curl -s localhost:8080/repurpose -H 'content-type: application/json' \
  -d '{"disease_text":"type 2 diabetes","mode":"whitelist","grounded":true}' | jq '.ranking[0], ._meta'
# the contrast — same disease, ungrounded:
curl -s localhost:8080/repurpose -H 'content-type: application/json' \
  -d '{"disease_text":"type 2 diabetes","mode":"whitelist","grounded":false}' | jq '._meta'
```

How the E2 watch-outs are handled: the agent and baseline are imported **once** at module load and warmed at startup; every request is offloaded to a worker thread and wrapped in a **timeout** (`RETRACERX_REQUEST_TIMEOUT_S`, default 180s → returns 504 instead of hanging on a slow path lookup); the result is **deep-copied** before returning so nothing mutates the read-only B6 tool caches; and `/health` surfaces a warning if `REASONER_BACKEND` isn't `vllm` or `VLLM_API_KEY` is missing, which catches "forgot to source `serve_env.sh`" immediately.

A couple of things to expect and flag rather than be surprised by:

The response is passed through exactly as the agent emits it — `{ranking:[...]}` with per-candidate `cited_path_ids`/`paths`/`sources`/`confidence`/`supported`, or `{abstain:true, reason}` — plus a small `_meta` block (latency, mode, grounded) the UI can show. Note that per D-C4 the agent moved free-text `rationale` out of the hot path, so don't expect a `rationale` field on every candidate; the smoke test checks for the citation fields that are actually there.

If `run_agent` turns out to need a `split` argument (its `score_pair` is split-scoped, D-B14), the call will error and we'll add a `split` field to `Req` defaulting to the headline `disease_cold` — a one-line change. I kept the request to the documented `(disease_text, mode=...)` shape for now rather than guess.

Once the smoke test is green, E3 is mostly done already — Compose is up and the launch command is the `uvicorn` line above; the remaining E3 piece is just adding the Streamlit launch alongside it, which rolls into E4 (the UI). Want to go to E4 next, or pause here and verify E2 against the live stack first?
````

### E16 — The real call shapes; four look-ups asked for (turn 31)

Reply to turn 30 (App. C9).

````text
That grep is exactly why I flagged it — the real signatures diverge from the how-to's sketch, and per the how-to's own precedence rule ("where a status record disagrees with this how-to, the record wins"), the actual code wins. Two concrete mismatches to fix before `e2_api.py` will work:

- `run_ungrounded(disease_graph_id: str, n=10)` takes a **resolved graph id, not free text, and has no `mode`**. So the API can't pass `disease_text`/`mode` to it — it must link the disease to a `graph_id` first.
- `run_agent(disease_graph_id=None, disease_text=None, …)` is **keyword-based** and accepts either a graph id or text — not the positional `(disease_text, mode=...)` I assumed.

So the API needs a **link → dispatch** flow: link the free-text disease once (→ `graph_id` + `alternatives`), then feed the grounded and ungrounded paths their respective arguments. To bind that precisely instead of guessing again, I need the full heads. Can you paste:

```bash
sed -n '285,297p' scripts/c2_agent.py                 # full run_agent signature
sed -n '89,166p' scripts/c6_ungrounded.py             # run_ungrounded + run_ungrounded_pool heads
grep -nE "run_agent\(|link_entity\(|link_and_retrieve\(" scripts/c2_smoke_agent.py   # canonical call pattern
grep -nE "^def (link_entity|retrieve_candidates|link_and_retrieve|score_pair)" scripts/b6_tools.py
```

The first two give me the exact kwargs and defaults; the third shows how the existing smoke test already calls `run_agent` (the authoritative usage in-repo); the fourth gives me the linker signature so the API can turn `"type 2 diabetes"` into the `graph_id` that `run_ungrounded` requires.

A design question your answer will settle: since `run_ungrounded` and `run_ungrounded_pool` both take a `split` (the ungrounded pool defaults to `disease_cold`) and `run_agent` likely does too (its `score_pair` is split-scoped, D-B14), the demo has to pick a split for its KGE scoring. I'll default the API to the headline `disease_cold` and expose `split` on the request so the UI can change it — but I'll confirm against the real signatures rather than assume. Once I see those four outputs I'll rewrite `e2_api.py` to link-then-dispatch with the correct arguments and re-verify.
````

### E17 — The API rewritten (turn 33)

Reply to turn 32 (App. C10).

````text
That confirms the how-to's sketch was wrong and the code wins. Three concrete facts to build against:

- `run_agent(disease_graph_id=None, disease_text=None, split=C.HEADLINE_SPLIT, mode="plus_true")` — links internally, and the canonical call (from `c2_smoke_agent.py`) passes a **graph_id + split + mode**.
- `run_ungrounded(disease_graph_id, n=10)` — needs a resolved **graph_id**, no text/mode; returns `{picks, ranked_drug_ids, proposed_names, …}` (this is the free "invents/recalls, no citations" baseline — the demo contrast).
- `run_ungrounded_pool(disease_graph_id, split, mode)` — the fair within-pool baseline (D-C12), less useful as the demo's money-shot.
- `link_entity(text)` returns the `query_disease` block with `graph_id` + `alternatives`, so the API can turn free text into the id both paths need — and surface `alternatives` for E4's disambiguation panel.

So the API becomes **link-once → dispatch**: link the text, and if the link is low-confidence (`graph_id` null, D-B7) return the alternatives for the UI to disambiguate instead of guessing. Let me first add the headline split to config, then rewrite.

[one edit to e0_config.py: HEADLINE_SPLIT; e2_api.py rewritten whole]

Now update the smoke test to match the real response shapes (grounded `ranking`/`abstain`/`needs_disambiguation`; ungrounded `picks`/`ranked_drug_ids`):

[e2_smoke_api.py rewritten whole; both compiled; three files copied and presented]

Rewritten against the real signatures. Replace all three (`e0_config.py` gained `HEADLINE_SPLIT`, plus the two E2 files) and run.

What changed from the first draft, and why it now matches your code:

The API links **once** up front via `b6.link_entity`, then dispatches with the correct arguments — `run_agent(disease_graph_id=…, split=…, mode=…)` for grounded, `run_ungrounded(gid, n=…)` for the ungrounded contrast (the free baseline, which is the money-shot: invents/recalls drugs with empty `cited_path_ids`), and `run_ungrounded_pool(gid, split, mode)` behind `ungrounded_variant="pool"` if you ever want the fair within-pool comparison. If the link is low-confidence (`graph_id` null, D-B7), it returns `needs_disambiguation` with the `alternatives[]` instead of guessing — which is exactly what E4's disambiguation panel will consume.

Two deliberate defaults worth confirming against your intent:
- **`mode="whitelist"`** is the API default (not the agent's `plus_true`), because a live ad-hoc disease has no held-out true drug to inject — `whitelist` is the honest deployment framing (E0/E5). You can still pass `plus_true` explicitly.
- **`split="disease_cold"`** (`HEADLINE_SPLIT`) is the default KGE-scoring split, matching `c2_agent`'s own default and the D6 headline. Exposed on the request so the UI can switch it.

Run it:

```bash
# terminal 1
uvicorn e2_api:app --host 127.0.0.1 --port 8080
# terminal 2
python scripts/e2_smoke_api.py
```

The warm call now uses the proven `c2_smoke` probe exactly — `run_agent(disease_graph_id="MONDO_0005148", split="disease_cold", mode="plus_true")` — so it won't depend on the linker resolving free text at startup. The smoke test checks `/health`, `/link` (graph_id or alternatives), grounded (`ranking`/`abstain`/`needs_disambiguation`), and ungrounded (`picks`/`ranked_drug_ids`).

One thing to watch on the first real run: the ungrounded free baseline returns `{picks, proposed_names, ranked_drug_ids, …}` — a genuinely different shape from the grounded `{ranking:[…]}`. That's correct and intentional (they're different systems), and I've left both shapes intact rather than forcing a common schema, since E4's grounded⇄ungrounded panel needs to show that difference. When we build E4 I'll normalize *for display* only. Let me know how the smoke run looks and I'll take you into E3's remaining piece + E4.
````

### E18 — `uvicorn` not found: the preamble again (turn 35)

Reply to turn 34 (App. C11).

````text
`uvicorn: command not found` means the serve venv isn't active in that shell — notice your prompt is `[ec2-user@ip ~]$` with no `(.venv-serve)` prefix, and you're in `~`, not the repo. `uvicorn` was installed into `.venv-serve` by the bootstrap, so it's only on `PATH` when that venv is active.

Run the preamble in this shell first:

```bash
cd /home/ec2-user/retracerx
export PATH="$HOME/.local/bin:$PATH"
source .venv-serve/bin/activate
source scripts/okg_env.sh
source scripts/serve_env.sh
export PYTHONPATH="$PWD/scripts"
```

Then launch from the repo root:

```bash
uvicorn e2_api:app --host 127.0.0.1 --port 8080
```

Two reasons the full preamble matters here, not just activating the venv: `uvicorn e2_api:app` only resolves if `PYTHONPATH` includes `scripts/` (so it can import `e2_api`), and the app needs `REASONER_BACKEND=vllm` + `VLLM_*` exported by `serve_env.sh` or its startup warm call will fail/warn. So activate **and** source `serve_env.sh` before launching.

If you'd rather not rely on `PATH`, this also works without activating (explicit interpreter + module form):

```bash
cd /home/ec2-user/retracerx
source scripts/serve_env.sh
.venv-serve/bin/python -m uvicorn e2_api:app --host 127.0.0.1 --port 8080
```

Quick sanity check that you're set before launching:

```bash
which uvicorn        # → /home/ec2-user/retracerx/.venv-serve/bin/uvicorn
echo "$REASONER_BACKEND $VLLM_SERVED_MODEL_NAME"   # → vllm reasoner
```

If `which uvicorn` still comes up empty after activating, the bootstrap install didn't land — tell me and we'll check `requirements-serve.lock` / re-run `e0_bootstrap.sh`. But the prompt strongly suggests it's just an unactivated shell.
````

### E19 — E2 passes; two questions on the explorer (turn 37)

Reply to turn 36. The two questions were put through a question widget; the user's answers are in §3.2 (turn 38).

````text
E2 is live and passing. The full chain works end to end now: link → grounded agent (retrieve → reason → verify → assemble) and the ungrounded contrast, all served over the warm vLLM + Neo4j stack with the timeout/read-only/deterministic guarantees in place.

That also effectively closes the substantive part of **E3** — the container stack is up, the API launches, and the only remaining E3 piece is running Streamlit alongside `uvicorn`, which is really the E4 deliverable. So the natural next step is **E4: the Streamlit UI**.

Before I build it, a few things worth capturing now so the UI is faithful rather than guessed:

The grounded and ungrounded responses are genuinely different shapes (`{ranking:[…]}` with per-candidate `paths`/`cited_path_ids`/`sources`/`confidence`/`supported` vs `{picks, ranked_drug_ids, proposed_names}`). The UI's contrast panel normalizes those *for display only* — I won't touch the API shapes. To render the evidence panel faithfully I'll need to see one real grounded candidate's structure, so when you have a second: 

```bash
curl -s localhost:8080/repurpose -H 'content-type: application/json' \
  -d '{"disease_text":"type 2 diabetes","grounded":true}' \
  | python -m json.tool | sed -n '1,60p'
```

That tells me the exact keys inside a candidate and inside each cited path (so the pyvis graph and the triples/sources list bind to real fields, not assumed ones).

Two UI questions I'll otherwise decide for you:

[question widget]
Question 1: What should the E4 UI lead with — its default landing view?
  - Single-disease explorer (enter a disease → ranked candidates + evidence graph)
  - Grounded vs ungrounded contrast front-and-center
  - Eval dashboard (D6/D7 CIs, faithfulness gap) first
Question 2: For the per-candidate evidence, which matters most to render well first?
  - Interactive path graph (pyvis) of the cited paths
  - Triples + sources list (text, citable)
  - Both side-by-side
````

### E20 — The plan for the explorer (turn 39)

Reply to turn 38.

````text
Good — single-disease explorer as the landing view, with per-candidate evidence showing the path graph and the triples/sources list side by side. That's the faithful demo: enter a disease, get a ranked shortlist, and for each pick see *why* — the cited paths as an interactive graph next to the citable triples/sources.

To bind the UI to real fields instead of assumed ones, I do need one real grounded response to read the candidate/path structure. When you have a moment:

```bash
curl -s localhost:8080/repurpose -H 'content-type: application/json' \
  -d '{"disease_text":"type 2 diabetes","grounded":true}' \
  | python -m json.tool | sed -n '1,80p'
```

Specifically I'm looking for: the key names inside a `ranking[]` candidate (drug id/name, `confidence`, `supported`, and whatever holds the paths — `paths` vs `cited_path_ids` + a separate lookup), and inside one path, the fields the B5 serializer emits — `path_id`, the `triples` (and whether each triple is `[subj, pred, obj]` or an object with names), `nl_evidence`, and `sources`. Those determine how the pyvis nodes/edges and the sources list get populated.

While you grab that, here's how I'll build E4 so you can redirect if any of it doesn't match your intent:

The app is `scripts/e4_ui.py`, launched with `streamlit run e4_ui.py --server.port 8501` (flat layout, same as the API). It calls the E2 API server-side over `localhost:8080` — so no CORS, and the UI never imports the agent directly (clean separation: UI → API → agent). The landing view is a disease text box with a split selector (defaulting to `disease_cold`); on submit it hits `/link` first. If the link is low-confidence (`needs_disambiguation`), it shows the `alternatives[]` as pick-buttons before proceeding — honoring the D-B7 abstain-don't-guess rule visibly. Once resolved, it calls `/repurpose` grounded and renders the ranked candidates; each candidate expands to the side-by-side evidence — pyvis graph of that candidate's cited paths on the left, triples + sources (with the source provenance from `canon_edges`) on the right. A toggle runs the same disease ungrounded and shows the contrast: the ungrounded picks with empty citations, so the "confident but unverifiable" failure is visible next to the grounded "verified-or-abstains" behavior.

Two faithfulness details I'll bake in so the demo doesn't oversell: the ungrounded panel labels its picks as **uncited by construction** (not a bug — the baseline saw no graph), and abstentions render as a first-class outcome ("abstained at the pick level — grounding couldn't verify a candidate"), matching the Phase C framing that ~25% pick-level abstention is honest behavior, not 25% unfaithfulness.

Send the JSON and I'll write `e4_ui.py` bound to the real fields.
````

### E21 — Names for the picks, and the address `/contract` (turn 41)

Reply to turn 40 (App. C12).

````text
That's the real grounded shape, and it changes the E4 plan in one important way. Each candidate gives `drug_graph_id` (a CHEMBL id, **no human name**), `confidence`, `supported`, `faithful`, `hallucinated_path_ids`, and `cited_path_ids` — but **not the path bodies**. The triples/nl_evidence/sources that make the evidence panel aren't in this response; only the path *ids* are. And `rationale` is empty by design (D-C4 moved it out of the hot path), so the "why" for the demo is the cited paths, not prose — which is the more faithful story anyway (citations over generated text).

So the UI needs two things this response doesn't carry: **drug names** and **path bodies keyed by `path_id`**. Both come from the retrieval contract (`b6.retrieve_candidates`), and because `path_id` is deterministic (D-B18), re-retrieving yields the exact ids the agent cited. I'll enrich `/repurpose` to attach those — but I won't guess the contract's internal key names. Let me add a `/contract` inspection endpoint and a name map now, then bind the enrichment + UI to the real shape.

[three edits to e2_api.py; compiled, copied and presented]

Replace `e2_api.py`, restart uvicorn (Ctrl-C and relaunch so it picks up the new endpoints), then dump one candidate and one path from the contract so I can bind the evidence panel to real field names:

```bash
curl -s localhost:8080/contract -H 'content-type: application/json' \
  -d '{"disease_text":"type 2 diabetes","split":"disease_cold"}' \
  | python -m json.tool | sed -n '1,70p'
```

I'm looking for the shape of one candidate and, inside it, one **path** — specifically the key that holds the paths, and within a path: `path_id`, how `triples` are structured (`[subj, pred, obj]` lists vs objects with names/ids), and what `sources` and `nl_evidence` look like. Those four determine exactly how the pyvis graph nodes/edges and the sources list get populated.

What the API now gives the UI, and why it's enough for the side-by-side evidence:

The grounded `/repurpose` now attaches `drug_name` to each ranked candidate (resolved from the reachable whitelist, since the agent only emits `drug_graph_id`). The `/contract` endpoint returns the retrieval contract, so the UI can build a `path_id → {triples, nl_evidence, sources}` index once per disease and resolve each candidate's `cited_path_ids` into the graph + triples/sources panels. Because `path_id` is deterministic (D-B18), the ids the agent cited will match the ids in the contract exactly — no drift.

Two faithfulness cues I'll wire into the UI straight from these real fields, no invention needed: `faithful` + empty `hallucinated_path_ids` → a green "verified citations" badge; if `hallucinated_path_ids` is ever non-empty → a red "verifier caught a fabricated citation" flag (defense-in-depth, D-C3). And since `rationale` is empty by design, the candidate's "why" panel leads with the cited paths rather than prose — with an optional on-demand "explain" that could call C7's `generate_text` later if you want it, but that's stretch, not core.

Send that contract dump and I'll write `e4_ui.py` (the side-by-side explorer) plus the small path-index enrichment, bound to the actual keys.
````

### E22 — The explorer (turn 43)

Reply to turn 42 (App. C13). The texts a viewer reads are in App. A3.

````text
That's the complete contract shape — I have everything now. Candidates carry `{rank, drug_graph_id, drug_curie, drug_name, score, kge_score, support_count, specificity, paths[]}`, and each path is `{path_id, triples:[[subj,pred,obj]…], nl_evidence, sources[]}`. Triples are `[id, PREDICATE, id]` with type-prefixed predicates (`DIS_GEN__ASSOCIATED_WITH`, `DRG_GEN__TARGET`) and typed node ids (MONDO=disease, ENSG=gene, CHEMBL=drug), and the serializer already gives a human `nl_evidence` sentence per path. That's exactly enough to render the graph honestly (nodes by id+type, edges by relation, `nl_evidence` as the readable caption) without inventing anything.

Let me write the E4 UI.

[a look at the first 20 lines of a front-end design guidance file in the assistant's environment]

Streamlit constrains layout, but I'll apply restrained, subject-grounded styling — node colors tied to entity type (disease/gene/drug), clean relation labels, and verification badges — rather than templated defaults. Writing the explorer now.

[e4_ui.py written whole; compiled]

Now let me unit-test the pure helpers (predicate humanizing, node typing, and graph-building over real triples) against the sample you pasted, with `pyvis` if available:

[two sandbox attempts to import e4_ui.py with Streamlit replaced by stand-ins]

The module runs top-to-bottom on import (Streamlit apps do), so a full import needs the whole app stubbed. `py_compile` already confirmed syntax; let me validate the substantive part — pyvis generating a graph from the real triples — standalone:

[a sandbox script that repeats the three helper functions and builds a graph from two sample paths]

The graph logic works against your real triples: node typing (disease/gene/drug), predicate cleanup (`DIS_GEN__ASSOCIATED_WITH` → "associated with"), and pyvis emits a self-contained HTML with vis.js inlined (no CDN dependency). Copying the UI to outputs.

[file copied and presented]

Drop `e4_ui.py` in `scripts/`. With the API already running on :8080 and the preamble sourced, launch it:

```bash
streamlit run e4_ui.py --server.port 8501
```

If you're on the EC2 box over SSH, forward the port from your laptop so the browser can reach it:

```bash
ssh -N -L 8501:localhost:8501 ec2-user@<your-ec2-host>
```

then open `http://localhost:8501`.

What it does, bound to the real fields you dumped:

You type a disease → it calls `/link`. On a confident link it proceeds; on a low-confidence link it shows the `alternatives[]` as buttons and waits for you to pick (the D-B7 "disambiguate, don't guess" behavior, made visible). Then it fetches the grounded ranking and the contract in parallel, builds a `path_id → path` index, and lists the candidates. Each candidate shows its name (resolved from the whitelist), confidence, a **verification badge** driven by the real fields (`faithful` + empty `hallucinated_path_ids` → green "verified citations"; non-empty → red "fabricated citation caught"; unsupported → grey "abstained at pick"), plus `support_count`/`score` from the contract. Expanding a candidate gives the **side-by-side evidence**: the pyvis graph of that candidate's cited paths (disease red, genes green, drug blue, edges labeled by relation) next to the citable panel — each path's `nl_evidence` sentence, its triples rendered as `subj —relation→ obj`, and the `sources` as chips.

The ungrounded toggle runs the same disease with `grounded=false` and shows the baseline's picks labeled **uncited by construction** — with a caption making clear that's the honest failure grounding removes, not a bug. That's the contrast that sells the whole thesis.

Two things to expect on first run, both intentional rather than wrong:

Since `rationale` is empty by design, the candidate's "why" is the paths, not a sentence — which is the stronger claim (verifiable citations over generated prose). If you later want a natural-language explanation, that's a stretch add: an "Explain" button calling C7's `generate_text`, off the hot path. And the gene nodes show as ENSG ids because the graph triples carry ids, not gene symbols; the human names live in each path's `nl_evidence` caption right beside the graph, so nothing is lost — but if you'd rather see gene symbols on the nodes, that needs a gene-id→symbol map (a Phase A crosswalk, if one exists) and I can wire it in.

That's E4. What's left in the how-to is E5 (the eval dashboard — D6/D7 CIs, faithfulness gap, calibration) and any E6+ wrap-up (packaging/README/demo script). Want me to take you into E5 next, or pause and drive the UI against a few diseases first to shake out real responses?
````

### E23 — The two results; the warning (turn 45)

Reply to turn 44 (App. C14).

```text
On the results: nothing to fix there — that's the 2-hop ceiling doing exactly what the project already documented, and it's arguably the *point* of the demo rather than a weakness. The ungrounded model confidently returns the textbook answers (statins for hypercholesterolemia, metformin for diabetes) precisely because it's pattern-matching from memory; the grounded agent can only stand behind what's reachable and verifiable in two hops, so it surfaces odd-but-cited candidates or abstains. That contrast *is* the faithfulness-vs-fluency thesis. If it bugs you for demo optics, the honest lever is curation — pick a couple of demo diseases whose 2-hop neighborhood actually contains a compelling true positive — not loosening the ceiling. Logging it isn't silly; it's the kind of thing E6's demo-script notes should call out so a viewer reads the "weak" grounded pick as integrity, not failure. I'll leave it at that unless you want to dig in.

The deprecation warning is a real fix, though. Let me check the actual current Streamlit API rather than guess at `st.iframe`'s signature.

[sandbox: Streamlit installed and the signatures of st.iframe, st.html and components.html printed]

Confirmed against the installed Streamlit (1.61.1): `st.iframe(src, *, height, …)` explicitly "embeds external URLs, **HTML content**, or local files" — so it takes the raw pyvis HTML string and is the intended replacement. (`st.html` is the wrong tool here — it sanitizes with DOMPurify and renders inline, which would strip vis.js; `st.iframe` sandboxes in an iframe like `components.html` did, so scripts run.) I'll switch to it with a fallback for older Streamlit.

[three edits to e4_ui.py; compiled; copied]

The only remaining `components` references are inside the fallback branch (for older Streamlit), which is correct. The top-level import is gone, so the deprecation warning won't fire on 1.61.1.

[file presented]

Replace `e4_ui.py` and restart Streamlit (Ctrl-C, rerun) — the warning should be gone. `render_html` now uses `st.iframe` on 1.61.1 (no deprecation) and falls back to `components.html` only if someone runs an older Streamlit.

On the results being "silly" — worth one concrete thing for when you get to E6, since you'll want demo diseases that don't undersell the system. Rather than eyeballing, you can pick them from data you already have: the D3/D4 per-query results show, per disease, whether the held-out true drug was actually recovered within the 2-hop pool. Diseases where the grounded agent recovers a *recognizable* true positive (and ideally where the ungrounded model misses or can't cite it) are your strong demo cases; the glutamic-acid/phenytoin ones are the honest-but-awkward cases you'd mention as "here's the ceiling, and here's why abstention is the right call." That turns the weakness into a deliberate part of the narrative instead of a surprise. I can wire a tiny `e6` helper later that ranks candidate demo diseases by "recovers a true positive within pool" so you're not hand-picking.

E4 is functionally done: explorer, disambiguation, side-by-side verified evidence, and the grounded/ungrounded contrast, all bound to real fields. Next in the how-to is **E5 — the eval dashboard** (the D6 recovery matrix with bootstrap CIs, the D7 paired deltas, the faithfulness gap from C3, and C8 calibration), which is the "prove it generalizes" companion to the explorer. Want me to start E5?
```

### E24 — The demo picker (turn 47)

Reply to turn 46. The scoring rule is in App. A4.

````text
Here's the E6 demo-disease picker. It's a self-contained API client (no agent imports) that, for each disease in a split's holdout, asks the *live* agent what a viewer would actually see, then ranks diseases by how good a demo they'd make — grounded recovers the held-out true drug, at a low rank, with verified citations, ideally where the ungrounded baseline misses it. That turns "which diseases show well" into a measured question instead of eyeballing.

[e6_pick_demos.py written whole; compiled]

Now unit-test the column auto-detection and scoring so the CSV parsing and ranking logic are verified before you run it against the live API:

[a sandbox test of the column detection and of the score, with a stand-in for e0_config]

Column detection and scoring both check out (best case 182 > contrast-lost 142 > weak 86 > abstain 0). Copying to outputs.

[file copied and presented]

Drop `e6_pick_demos.py` in `scripts/`. With the API up and serve_env sourced:

```bash
python scripts/e6_pick_demos.py                      # disease_cold, plus_true (capability)
python scripts/e6_pick_demos.py --split random --mode whitelist   # what the UI default shows
python scripts/e6_pick_demos.py --max 8 --no-ungrounded           # quick pass
```

It reads the split's holdout positives (auto-detecting the disease/drug-id columns and printing what it found — confirm those look right on first run), then for each disease probes the live grounded agent for whether the held-out true drug is recovered and at what rank/verification, and the ungrounded baseline for whether it misses. It writes `data/phaseE/e6_demo_candidates_<split>_<mode>.csv` and prints the top candidates.

How to read the output, given what you already saw:

The **plus_true** run finds diseases where grounding demonstrably works — the true drug is in the universe, so a low `grounded_rank` with `verified=✓` means the agent found *and* cited the correct answer. Those, especially the ones flagged `← ungrounded MISSES`, are your money-shot demo diseases (grounded gets it with receipts, the fluent baseline doesn't). The **whitelist** run tells you what a cold viewer typing that disease into the UI actually sees by default — likely sparser recovery, which is the honest deployment picture. Diseases that recover in `plus_true` but not `whitelist` are exactly the "reachable-in-principle but not in the deployed shortlist" cases.

Two honest notes so the tool doesn't mislead: recovery here is a plain id match against the live ranking (the holdout is 100% CHEMBL, matching graph ids, so no InChIKey mapping needed — D-C10's colon-form caveat doesn't bite here), and it's a curation aid, not an eval number — the authoritative recovery figures with CIs are the D6/D7 artifacts E5 will surface. If the picker comes back with almost nothing recovered even in `plus_true`, that's real signal about the 2-hop ceiling on that split, and the right demo framing leans into abstention-as-integrity rather than hunting for a hero drug.

When you're ready, E5 is the eval dashboard — I'll bind it to the D6 recovery matrix, D7 paired CIs (from `paired_summary.csv`, since `d7_percell_ci.csv` wasn't on the box), the C3 faithfulness gap, and C8 calibration.
````

### E25 — Why the explorer is slow (turn 49)

Reply to turn 48.

```text
"Very slow" is the rendering, and it's an architecture problem the deprecation edit exposed rather than caused: the app builds a pyvis graph for **every** candidate on **every** rerun. Streamlit reruns the whole script on any interaction (expander toggle, the ungrounded switch), and expander content renders even when collapsed — so ~10 graphs, each a ~700 KB HTML blob with vis.js inlined, get rebuilt and re-embedded each time. `st.iframe` handling that payload is likely a bit heavier than `components.html`, which is why the edit made it noticeable.

Three fixes: render evidence for **one selected candidate** at a time (not all ten), **cache** the graph HTML so reruns reuse it, and load vis.js from CDN instead of inlining 700 KB per graph. Let me view the relevant block and patch it.

[two edits to e4_ui.py: the graph library is loaded from a CDN; a cached wrapper for the graph HTML]

Now replace the all-candidates expander loop with a compact overview list plus a single-selected-candidate evidence panel:

[one edit to e4_ui.py: the candidate loop replaced; compiled; the size of the graph HTML measured in the sandbox for the two settings; copied]

That quantifies it: the graph HTML drops from **698 KB to 11 KB** per graph with the remote CDN. Combined with rendering one candidate instead of ten and caching the result, the per-interaction cost falls by roughly two-to-three orders of magnitude.

[file presented]

Replace `e4_ui.py` and restart Streamlit. Three changes, in order of impact:

The evidence panel now renders **one candidate at a time** via a selectbox, instead of building all ten graphs into always-present (just-hidden) expanders. That's the big win — a rerun builds a single graph, not ten. The ranked list is still shown in full as cheap text rows, so you keep the at-a-glance overview; picking a candidate from the selector swaps the evidence panel.

vis.js now loads from **CDN** rather than being inlined, cutting each graph's HTML from ~700 KB to ~11 KB (measured above). Your laptop browser reaches the CDN over the port-forward and caches the library after the first load, so subsequent graphs are tiny. The one tradeoff: the graph needs internet in the browser — which you have. If you ever demo fully offline, flip `cdn_resources="remote"` back to `"in_line"` in `build_graph_html`.

The built HTML is **cached** on the cited `path_id`s, so re-selecting a candidate you've already viewed, or any unrelated rerun (like toggling the ungrounded panel), reuses the cached graph instead of rebuilding.

If it's still sluggish after this, the remaining cost is the pyvis physics animation settling in the browser for larger path sets — tell me and I'll add a quick `net.toggle_physics(False)` with a precomputed layout, or cap the rendered paths per candidate. But with single-graph rendering + the 60× smaller payload, it should feel immediate now. The initial disease submit still pays the real agent latency (retrieve→reason→verify over the graph) — that's inherent and cached per (disease, split), not something the UI can shortcut.
```
