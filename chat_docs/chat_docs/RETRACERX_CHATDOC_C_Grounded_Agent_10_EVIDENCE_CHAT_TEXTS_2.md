# ReTraceRx — Conversation record: Phase C (grounded agent and faithfulness) — Part 10 of 15: evidence — texts that exist only as chat messages, turns 53–81

Word-for-word material for the Phase C conversation record (Parts 1 to 5). Nothing here is new
analysis, and everything is reproduced as the chat left it.

## Appendix E — Texts that exist only as chat messages (continued)

How these texts are reproduced is set out at the head of Part 9.
E1–E25 are in Part 9; E26–E40 are here; E41–E54 are in Part 11; E55–E70 are in Part 12; E71–E89 are in Part 13; E90–E101 are in Part 14; E102–E107 are in Part 15.

### E26 — Root cause: the string-length bound is not enforced; the rationale leaves the guided object (turn 53)

The text of the reply outside its tool call.

````text
Now the tell is decisive: it truncated at char 260 inside the **rationale** of a *single* tiny object (`"...diabetes mellitus, s`). That means `maxLength: 160` isn't being enforced — **xgrammar constrains structure, types, enums, and `required`, but not string `minLength`/`maxLength`.** So the free-text `rationale` is the one unbounded field, the model writes a run-on sentence, and the token budget cuts it mid-string. Every truncation this whole time traces to that one field.

Fix: **drop the rationale from the constrained decision object.** The ranking decision needs only `cited_path_ids` (enum), `confidence` (number), `supported` (bool) — all bounded, so the object completes in ~40 tokens and cannot truncate. That also matches the plan's step‑8 output ("candidates + cited path IDs + confidence"); the rationale is interpretability, which C7 generates only for its ~30–50 sampled explanations, not for every candidate on every run.

[one patch call editing c0_config.py and c2_agent.py; py_compile; grep]

That removes the only unbounded field. The guided object is now `{cited_path_ids, confidence, supported}` — all bounded (enum array ≤3, number, bool), so it completes in ~40 tokens and can't run past the 128-token budget. The assembled output keeps a `rationale` field (empty in core, filled by C7 for the sampled plausibility set), so downstream schema is stable.

Re-run:
```bash
python phaseC/scripts/c2_agent.py
python phaseC/scripts/c2_smoke_agent.py
```

Why this is the actual root cause and not another band‑aid: the failure marched inward (char 6102 → 6794 → 3413 → 260) as we cut candidate count and token budget, but never disappeared, because every version still contained one free‑text string the model could extend indefinitely and xgrammar wouldn't cap. Bounded‑only fields is the structural fix — there's nothing left that can grow without limit.

Log for Phase C status: **xgrammar enforces structure/enums/`required` but not string `minLength`/`maxLength`** — so guided schemas in this project must not rely on string length bounds; keep free text out of the constrained object and generate it separately when needed. That's a real, reusable constraint on how C3's verifier prompts and C6's ungrounded baseline are built.

If this run goes green, C2 is done: link → retrieve → per‑candidate reason → verify → assemble, faithful by construction, deterministic, abstaining when nothing is supported.
````

### E27 — Reading of the first agent run; a watch item on the support flags (turn 55)

Whole.

````text
That's a clean, correct C2 run — the truncation class is gone and every invariant the agent is supposed to guarantee held:

- **No truncation, no crash** — all 10 candidates reasoned, each a bounded object.
- **Faithful by construction** — `n_hallucinated_citations: 0`, and every reasoned drug carries real cited paths (`faithful: true` on all 10). Guided decoding confined citations to each drug's own path enum, and verify re-derived them.
- **Sensible re-ranking** — `ranked_drug_ids` is led by the faithful drugs sorted by confidence (`CHEMBL2103830`, then `CHEMBL108` at 0.85, `CHEMBL1068` at 0.8…), with the rest of the pool appended in B4 order so recall coverage is preserved (20 pool → 20 ranked).

One thing worth eyeing, not a bug: the model marked all 10 `supported: true`. That's plausible on T2D (a well-connected disease with real mechanistic paths), but keep an eye on whether it *ever* says `supported: false` — if it rubber-stamps every candidate across many diseases, the calibration/abstention signal (C8) weakens. That's exactly what the ungrounded baseline (C6) and abstention eval (C8) will quantify; the grounded agent should abstain on the zero-candidate diseases and demote weakly-supported ones. Nothing to change now — just a behavior to watch as you scale past this one disease.

Now run the gated version to lock it in:
```bash
python phaseC/scripts/c2_smoke_agent.py
```
It re-checks the same invariants as assertions (no invented drugs, citations all real, pool covered) and exits non-zero if any fail — so it's the thing to cite as "C2 green" in your status log.

Assuming that passes, **C2 is done**. For the log: agent = LangGraph link→retrieve→reason(per‑candidate)→verify→assemble; deterministic; faithful (0 hallucinated on the probe); rationale deferred to C7; `GroundedAgentRanker` adapter present but not yet wired to `evaluate()` (C5). Next is **C3** — promoting the inline `_verify_entry` into the standalone faithfulness verifier and building the ungrounded‑LLM baseline that makes the hallucination gap the headline number.
````

### E28 — C2 locked; lines for the status log; the plan for C3 (turn 57)

Whole.

```text
That's C2 locked — the gated smoke test passed on every invariant: no invented drugs, 23 verified citations with zero hallucinated, full pool coverage. The pipeline is faithful by construction and deterministic.

For the Phase C status log, C2 done:
- Agent = LangGraph `link → retrieve → reason(per-candidate) → verify → assemble`; deterministic (greedy + seed).
- Faithful: 0 hallucinated citations on the T2D probe; guided decoding confines citations to each drug's own path enum, verify re-derives via shared `compute_path_id`.
- Rationale deferred to C7 (xgrammar doesn't enforce string maxLength, so free text stays out of the guided object).
- `GroundedAgentRanker` adapter present, **not** yet wired to `evaluate()` — that's C5.

Env/design decisions worth recording as Phase C errata-equivalents (the ones that cost real time): transformers bumped for `qwen3_5` (torch pin held); `accelerate` added for `device_map`; guided backend lmfe→xgrammar; **xgrammar enforces structure/enum/required but not string length** → keep free text out of constrained objects; per-candidate reasoning replaces single-array to bound output; `dtype=` replaces deprecated `torch_dtype=`.

Next is **C3**, and the per-candidate structure you landed on sets it up well:

- Promote `_verify_entry` into a standalone `c3_verify.verify_citations(cited_ids, retrieved_paths)` (shared `compute_path_id`, undirected), reused verbatim by the agent and the baseline — the headline deliverable.
- Build the **ungrounded-LLM baseline** (C6): same Qwen, no graph, prompted for a repurposing list; map names → `drug_graph_id`; run its citations through the *same* verifier. With no retrieved paths, its mechanistic claims can't verify → high hallucination. That grounded-vs-ungrounded gap (0 vs high) is the project's core positive result.
- Add the pre/post self-correction hallucination-rate accounting.

One watch-item carried from the C2 run: the model marked all 10 candidates `supported: true`. Track whether it ever abstains/says false as you scale — that's the calibration signal C8 measures, and it's what separates "faithful" from "faithful *and* well-calibrated."
```

### E29 — C3: verifier, ungrounded baseline and gap evaluation — steps and run lines (turn 59)

The text of the reply outside its tool calls.

````text
C3 is the faithfulness verifier (the headline deliverable) plus the ungrounded‑LLM baseline that makes the hallucination gap legible — plan step 9. Three new scripts and one small edit to `c2_agent.py` so there's exactly **one** verifier shared by the agent and the baseline.

Let me build them.

[c3_verify.py, c6_ungrounded.py and c3_faithfulness_eval.py created]

Now wire the agent to the canonical verifier (one verifier, not two) and syntax-check everything:

[patch of c2_agent.py; py_compile]

Let me verify the C3 verifier logic runs correctly (with a local stub for the shared hash, since `b5_serialize` isn't in this sandbox):

[a test of c3_verify.py in the assistant's sandbox against a stand-in compute_path_id; present_files]

C3 in four pieces (the verifier logic is unit-tested above — grounded pick‑hallucination 0.0, ungrounded 1.0, so the gap is real).

## Step 1 — `c3_verify.py`, the canonical verifier (the headline deliverable)
`verify_citations(cited_ids, retrieved_paths)` re‑derives each cited `path_id` from its triples via the **shared** `compute_path_id` (imported, never reimplemented; undirected handled inside it). `score_system(picks, retrieved_paths)` rolls that into a `FaithfulnessReport` with two granularities: **claim‑level** (fabricated citations / all citations) and **pick‑level** (drug picks with no verified path / all picks). Pick‑level is the cross‑system headline. Also included: optional `self_correct` (drop hallucinated ids, re‑emit, re‑verify — mostly a no‑op under guided decoding, matters when it's off) and `edge_exists_undirected` for an optional Neo4j `-[r]-` re‑check.

## Step 2 — `c2_agent.py` now imports that verifier
One `try: from c3_verify import verify_citations as _verify_entry` after the local fallback, so the agent and the baseline are scored by **identical code**. Nothing else in the agent changed; it still runs if C3 isn't present (local fallback).

## Step 3 — `c6_ungrounded.py`, the baseline
Same Qwen, **no graph**: guided‑JSON list of drug **names only** (short, bounded — no free‑text field, per the xgrammar lesson), mapped to whitelist ids via exact+`rapidfuzz` name match, intersected with the reachable 1,565. Every pick carries `cited_path_ids: []` by construction, so the same verifier scores it ungrounded. Disease id→name comes from `canon_nodes`.

## Step 4 — `c3_faithfulness_eval.py`, the gap
Samples N holdout diseases, runs grounded + ungrounded, scores both with `score_system`, writes `data/phaseC/c3_faithfulness.json`, and prints the headline:
```bash
python phaseC/scripts/c6_ungrounded.py --disease-id MONDO_0005148   # eyeball one baseline run
python phaseC/scripts/c3_faithfulness_eval.py --split disease_cold --n-diseases 10
```
For fast iteration: `export REASON_TOP_K=5` (grounded) and `--n-diseases 5`.

## What to expect, honestly
The grounded rate should sit near 0 and the ungrounded near 1.0 — and that ungrounded 1.0 is **by construction**: a model with no retrieved evidence cannot ground its claims. Present it that way, not as if the baseline "failed" — the point is that grounding *eliminates* an entire failure mode. The verifier is what makes the claim auditable rather than asserted.

Two things to confirm on first real run (one‑liners if off): the disease‑id column in `<split>_holdout_positives.csv` (the eval auto‑detects among common names), and the whitelist `name`/`pert_iname` mapping coverage for the ungrounded baseline — `n_mapped/n_proposed` in the output tells you how many of the LLM's picks landed in the whitelist; if it's low, the baseline's recall looks artificially weak (its faithfulness rate is unaffected).

That completes C3. Remaining core: **C5** (route both rankers through `evaluate()` — where you reconcile the `rank(disease, universe)` signature and pick the metric of record), then **C7/C8** (blinded plausibility on a rationale sample, and the abstention/calibration numbers). The watch‑item from C2 — does the agent ever say `supported:false` — becomes measurable the moment you run the eval across 10 diseases here.
````

### E30 — Run order C0 to C3, commands only (turn 61)

Whole.

````text
```bash
# --- session preamble (every session) ---
export PATH="$HOME/.local/bin:$PATH"
source .venv-data/bin/activate && source scripts/okg_env.sh
source scripts/neo4j_env.sh
export PYTHONPATH="$PWD/scripts"

# --- C0: gate inputs ---
python phaseC/scripts/c0_preflight.py

# --- C1: reasoner + guided decoding ---
python scripts/c1_reasoner.py
python scripts/c1_smoke_reasoner.py

# --- C2: agent ---
python scripts/c2_agent.py
python scripts/c2_smoke_agent.py

# --- C3: verifier + ungrounded baseline + gap ---
python scripts/c3_verify.py
python scripts/c6_ungrounded.py --disease-id MONDO_0005148
python scripts/c3_faithfulness_eval.py --split disease_cold --n-diseases 10
```

Notes:
- Preamble first, once per session — the rest depend on it.
- Each block gates the next: don't move on until the smoke/eval for the current stage passes.
- The three `scripts/c1…`, `c2…`, `c3…` paths assume you've copied `phaseC/scripts/*` into your repo's `scripts/` (that's where your working copies live, per your tracebacks). If you kept them under `phaseC/scripts/`, prefix accordingly.
- `c3_verify.py` run on its own is just its self-test — fast, no model load; fine to skip once you've seen it pass.
````

### E31 — Reading of both outputs; the colon-form id flagged (turn 63)

Whole.

````text
Both working, and the outputs are exactly what C3 should produce.

**Verifier** — the self-test shows the two granularities behaving independently: one real citation + one fabricated (`p_deadbeef00`) → claim‑level 0.5 (half the citations are fake) but pick‑level 0.0 (the drug still has ≥1 real path, so the *pick* is grounded). That's the correct, intended distinction — claim‑level measures citation hygiene, pick‑level measures whether a recommendation is grounded at all.

**Ungrounded baseline** — clean run. Qwen named 10 real T2D drugs, 7 mapped into the reachable whitelist, all with `cited_path_ids: []` (ungrounded by construction). Two things worth noting:

- **7/10 mapped** is healthy coverage. The 3 misses (Pioglitazone, Saxagliptin, Semaglutide) are either not in the reachable 1,565 or didn't clear the fuzzy threshold — that only affects the baseline's *recall*, not its faithfulness (which is 1.0 regardless).
- **One id is `DRUGBANK:DB06655`, not a `CHEMBL_...` graph_id.** That's a display‑CURIE (colon form), not the verbatim underscore graph key. Liraglutide mapped via a whitelist row whose id column carries a DrugBank id — fine as a whitelist member, but flag it: when C5 intersects picks with the harness `universe` (which is keyed on verbatim graph_ids), a colon‑form id could miss the intersection. Confirm the whitelist's `okg_drug_id` column is the verbatim key everywhere; if some rows are colon‑form, normalize on load. Doesn't affect C3's faithfulness number — just something to catch before C5 so recall isn't silently undercounted.

Now the headline:
```bash
python scripts/c3_faithfulness_eval.py --split disease_cold --n-diseases 10
```
That runs both systems across 10 diseases and prints grounded vs ungrounded mean pick‑hallucination + the gap. Expect grounded ≈ 0, ungrounded = 1.0. Watch the per‑disease grounded line — if any disease shows grounded > 0, the verifier caught the agent citing something unretrieved (worth inspecting); and watch whether the agent ever abstains or marks `supported:false`, since that's the calibration signal C8 formalizes.
````

### E32 — Reading of the first gap: 0.28 against 1.00 (turn 65)

Whole.

```text
That's a real, defensible headline: **grounded 0.28 vs ungrounded 1.00, gap 0.72**, across 10 diseases. Two things stand out and both are worth understanding before you write it up.

**The grounded rate is 0.28, not ~0 — and that's meaningful, not a bug.** On the single T2D probe you saw 0/10 hallucinated; across 10 diseases the agent marks 28% of its picks unfaithful. Recall a pick is "faithful" iff it has ≥1 verified path **and** `supported:true`. So this 0.28 is the agent *declining to vouch* for candidates it can't ground — either it set `supported:false` or its cited paths didn't survive verification. That's exactly the calibrated behavior you were watching for after C2's all‑`true` T2D run: it does discriminate. Worth splitting that 0.28 into its two causes, because they mean different things:

- **`supported:false`** (agent saw paths, judged them insufficient) → good calibration, the C8 signal.
- **hallucinated citations dropped by verify** (agent cited a path that failed the re‑derivation) → the verifier catching the reasoner, the C3 signal.

Your JSON already has both fields per disease (`n_hallucinated_citations` vs faithful count), so add one line to the eval summary separating "unfaithful because unsupported" from "unfaithful because citation failed verification." On guided decoding the latter should be ~0 (citations are enum‑constrained), so if any disease shows dropped citations, that's a genuine catch worth inspecting — e.g. DOID_1947 and EFO_0000650 at 0.60 are the ones to look at first.

**The ungrounded 1.00 is by construction — say so plainly in the writeup.** It has no retrieved paths, so it *cannot* ground any pick; the number isn't the baseline "failing," it's the definitional consequence of no evidence. The honest framing is: grounding collapses pick‑level hallucination from unavoidable‑1.0 to 0.28, and the verifier makes that auditable rather than asserted. Don't oversell it as the model being dumb.

For the log: C3 done — verifier operational (shared `compute_path_id`, undirected), same verifier on both systems, grounded‑vs‑ungrounded gap **0.72** on disease_cold (n=10). Caveats to carry: (a) n=10, widen before quoting a final number; (b) split the grounded 0.28 into unsupported vs citation‑failure; (c) ungrounded=1.0 is by construction.

One thing to confirm cheaply: re‑run the exact command once — the grounded numbers should be identical (greedy + fixed seed). If they drift, determinism isn't holding across the per‑disease loop and that's worth catching now, before C5 leans on it.
```

### E33 — Is a baseline without the graph fair? Two baselines, two claims (turn 67)

Whole.

```text
It's a fair question, and you're right to poke at it — but the framing depends on *which claim* the baseline is testing. There are two different comparisons, and they're fair or unfair depending on what you're measuring.

**For the faithfulness/hallucination claim specifically, no‑graph is the correct control — not a stacked deck.** The whole thesis of the project is "grounding in retrieved paths eliminates hallucination." To test that, the baseline has to be *the same model without the grounding* — otherwise you're not isolating the variable you're claiming credit for. That's a standard ablation: hold the reasoner fixed, remove the one component under test. The ungrounded model getting hallucination 1.0 isn't the deck being stacked; it's the definition of the thing you removed. If you gave it the paths, it wouldn't be the ungrounded condition anymore.

**Where "stacking the deck" would be a real problem is if you used this same comparison to claim the agent is a better *predictor*** — i.e., recovers more true drugs. There, no‑graph vs full‑graph is genuinely unfair, and you should not run that comparison. But you're not: the recovery baseline is the KGE model (Phase D), which *does* see the graph. So the labor is split correctly — KGE is the fair recovery baseline, ungrounded‑LLM is the fair faithfulness baseline. Two baselines, two claims.

That said, three things make the ungrounded comparison **more** defensible and blunt the "of course it lost" critique — worth doing before the writeup:

1. **Report the ungrounded model's *recovery*, not just its hallucination.** It named Metformin, Empagliflozin, etc. for T2D — several are probably correct repurposing/indication hits. If the ungrounded model recovers *comparable or better* true drugs while hallucinating at 1.0, that's a far stronger story than "it lost on both": it says the LLM has real pharmacological knowledge but *can't ground it*, so you can't trust any individual claim. That's the honest, interesting result — capability without verifiability.

2. **Add a fairer middle baseline if you want to defuse the critique entirely: give the ungrounded model the retrieved *drugs* but not the *paths*.** Same candidate pool, no mechanistic evidence to cite. Now the recovery pool is equalized and the only difference is grounding — so any hallucination gap is purely about citation, not about who saw more candidates. This is the tightest possible ablation and kills the "you starved it" objection. It's a small variant of `c6_ungrounded` (feed it the candidate names from `retrieve_candidates`).

3. **State the construction explicitly in the writeup.** "Ungrounded hallucination is 1.0 by construction — the model has no path to cite; the comparison shows grounding *makes* faithfulness measurable and enforceable, not that the base model is bad." Reviewers respect that framing; they punish a hidden 1.0.

So: fair for the faithfulness claim as‑is, and you can make it unimpeachable by adding the "drugs‑but‑no‑paths" middle baseline and reporting the ungrounded model's recovery alongside its hallucination. Want the middle‑baseline variant wired into `c6_ungrounded`?
```

### E34 — The middle baseline, and recovery for three systems (turn 69)

The text of the reply outside its tool calls.

````text
Modifying the two existing scripts is more efficient than new ones. Two changes:

1. **`c6_ungrounded.py`** gains `run_ungrounded_pool(...)` — the fair middle baseline: it retrieves the same candidate pool the agent sees, gives the LLM the drug **names only** (enum‑constrained, no paths), and asks it to rank among them. Same pool as grounded, no evidence to cite → hallucination still 1.0 by construction, but recovery is now on an equal footing.
2. **`c3_faithfulness_eval.py`** is rewritten to run **three** systems (grounded / ungrounded‑free / ungrounded‑pool), and to report **recovery** (pool‑recall, hit@k, rank vs the held‑out true drugs) alongside hallucination.

[patch of c6_ungrounded.py; c3_faithfulness_eval.py rewritten; py_compile; present_files]

Both updated. What changed and how to run it:

**`c6_ungrounded.py`** — added `run_ungrounded_pool(disease, split, mode)`: it calls the same `retrieve_candidates` the agent uses, hands the LLM the pool's drug **names + ids** (enum‑constrained, no paths), and asks it to rank among them. Picks carry `cited_path_ids: []`, so faithfulness stays 1.0 by construction while recovery runs on the identical pool. Also made `run_ungrounded` return `ranked_drug_ids` so recovery can be scored.

**`c3_faithfulness_eval.py`** — now runs all three systems per disease and reports **recovery** (pool‑recall, hit@1/@10, median best‑rank vs the held‑out true drugs) next to hallucination.

Run:
```bash
python phaseC/scripts/c3_faithfulness_eval.py --split disease_cold --n-diseases 10
# fast iteration: export REASON_TOP_K=5 ; --n-diseases 5
```

How to read the table it prints:

- **grounded vs ungrounded_pool** share the same candidate pool, so `pool_recall_rate` should be ~equal between them — that's your sanity check that the middle baseline is fair. The meaningful difference is **hit@10 / median_best_rank**: if grounded ranks the true drug higher on the same pool, that's ranking value *from grounding*, cleanly separated from "who saw more candidates." Meanwhile hallucination is 0.x vs 1.0 — pure citability.
- **ungrounded_free** recovery is the LLM's own pharmacological knowledge. The result you're hoping to see (and can report honestly either way): decent recovery *with* 1.0 hallucination = **capability without verifiability**. That reframes the whole comparison from "the baseline lost" to "the base model knows real drugs but can't ground a single claim, so you can't trust any individual output — grounding is what makes it auditable."

Two expectation‑setters, both honest to state in the writeup:

- On `disease_cold` Stratum‑A, recovery is near‑zero for *everything* (the structural ceiling from Phase B). So don't be alarmed if grounded and ungrounded_pool both show low hit@10 — the point there is the *hallucination* contrast, and the ranking contrast shows up more on the aggregate/circular positives. If you want the recovery contrast to be visible, also run `--split random`, which has a lower ceiling.
- **ungrounded 1.0 remains by construction** — the middle baseline doesn't change that; it changes the *recovery* fairness, which was the actual objection. So you can now say: "even given the exact same candidate pool, the ungrounded ranker cannot ground a single pick, while the grounded agent grounds 72% of them — and on the same pool, grounding also moves the true drug up by [median‑rank delta]."

One caveat to verify on first run: recovery matches ids exactly, and you saw earlier that the whitelist carried at least one colon‑form id (`DRUGBANK:DB06655`) while holdout true drugs are verbatim graph keys — so `ungrounded_free` recovery could undercount if its name→id map returns a colon‑form id that can't match. `grounded`/`ungrounded_pool` pull ids straight from `retrieve_candidates`, so they're on the graph‑key form and unaffected. If `ungrounded_free` pool‑recall looks suspiciously low, that id‑form mismatch is the first thing to check.
````

### E35 — Determinism holds; the old script ran (turn 71)

Whole.

````text
Two useful facts from this run, one of them important:

**Determinism holds.** This is the *previous* eval version (the header says "headline" with two systems, no recovery table), and every grounded number is byte‑identical to your earlier run — same per‑disease hallucination (0.20, 0.60, 0.10, …), same 0.280 mean. Greedy + fixed seed is reproducing across the full per‑disease loop, which is exactly what C5's harness needs. Good to have confirmed.

**But you ran the old script — the three‑system + recovery version didn't execute.** The tell: the output shows the two‑system "headline" format and the `ungrounded halluc=1.00 (mapped …)` line, not the new `halluc G=/Ufree=/Upool=` line or the final `system | halluc | pool_rec | hit@10 | med_rank` table. So `scripts/c3_faithfulness_eval.py` in your repo is still the prior version — the rewrite with `run_ungrounded_pool` and recovery wasn't copied in.

Copy the updated files over, then re‑run:
```bash
# copy the two updated scripts into your repo's scripts/ dir, then:
grep -c "ungrounded_pool" scripts/c3_faithfulness_eval.py   # expect >0 (else old file still there)
grep -c "run_ungrounded_pool" scripts/c6_ungrounded.py      # expect >0
python scripts/c3_faithfulness_eval.py --split disease_cold --n-diseases 10
```
You'll know it's the new one when the per‑disease line shows `pool_recall G=/Ufree=/Upool=` and it ends with the aligned three‑row table.

One thing to note for the record: the grounded 0.28 is stable and real, but it's the *pick‑level* rate (picks the agent won't vouch for). Whether that 0.28 is "agent said `supported:false`" vs "verifier dropped a citation" still isn't split out — the new eval doesn't split it either. If you want that breakdown (worth having, since it separates the C8 calibration signal from the C3 verifier‑catch signal), it's a two‑line addition to the per‑disease `grounded` dict: record `n_hallucinated_citations` (already there) vs `n_picks − n_faithful − (picks with dropped citations)`. Say the word and I'll add it — but first get the recovery numbers by running the actual updated script.
````

### E36 — Two keys that split the unfaithful picks, for the user to add (turn 73)

Whole.

````text
**File: `c3_faithfulness_eval.py`** (the new three‑system version) — add these two keys inside the `grounded = { ... }` dict literal:

```python
    "n_unsupported": sum(1 for e in g_picks if not e["supported"]),
    "n_citation_failure": sum(1 for e in g_picks if e["supported"] and not e["faithful"]),
```

Placement: anywhere among the existing keys in that dict (e.g. right after `"n_faithful": g_faith,`). They rely on `g_picks` and the `supported`/`faithful` fields the agent already emits per pick.

What they mean, and the check that they're right:

- **`n_unsupported`** — the agent judged the evidence insufficient and set `supported:false`. This is the **C8 calibration** signal (the agent declining to vouch).
- **`n_citation_failure`** — the agent said `supported:true` but no real citation survived verification. This is the **C3 verifier‑catch** signal, and under guided decoding it should be ~0 (citations are enum‑constrained), so any nonzero here is a genuine catch worth inspecting.

They partition the unfaithful picks exactly: `n_unsupported + n_citation_failure == n_picks − n_faithful` for every disease. If that identity ever fails, something's off in the agent's `faithful` flag.
````

### E37 — Reading of the three-system table: grounding buys faithfulness, not recovery (turn 75)

Whole.

```text
This is a genuinely important result — and it's the honest, publishable version of the story. Read the table carefully:

**grounded and ungrounded_pool both have pool_recall = 0.0.** They share the same retrieved pool, and the true drug is in that pool for *zero* of the 10 diseases. That's not the ranker failing — it's the **Phase B retrieval ceiling made concrete**: on `disease_cold`, 2‑hop retrieval doesn't contain the held‑out drug (Stratum‑A recall = 0.0). No reasoner, grounded or not, can recover what isn't in the pool. So the grounded‑vs‑pool hit@10 comparison is uninformative *here* — both are 0 because the pool is empty of the answer, exactly as Phase B predicted. Report it as confirmation of the diagnosis, not as a null result.

**ungrounded_free has pool_recall = 0.7, hit@10 = 0.7, median rank = 1.** This is the striking number. The graph‑free LLM recovers the true held‑out drug for 7/10 diseases, usually at rank 1 — while the graph‑based retriever recovers 0/10. That is the "capability without verifiability" result in its sharpest form:

- The base model *knows* the right drug from pretraining, but **cannot ground a single pick** (hallucination 1.0 — no retrieved path exists to cite).
- The grounded system **grounds 72% of its picks** but is capped at the retriever's pool, which on this split doesn't contain the answers.

Don't paper over this — it's the most interesting finding in the project, and it reframes the whole contribution honestly: **grounding buys faithfulness, not recovery; the recovery ceiling is retrieval, and 2‑hop retrieval is the bottleneck (Phase B OB‑1, the 3‑hop fix).** That's a stronger, more credible thesis than "our agent recovers drugs," because it's defensible and it names the real problem.

Two caveats before you quote any of this, both material:

- **The 0.7 is almost certainly circular/memorized, not novel repurposing.** The LLM recovering a true `(disease, drug)` at rank 1 means the indication is famous enough to be in pretraining — i.e. these are Stratum‑B (known) positives, not the Stratum‑A novel cases the project cares about. You cannot claim the ungrounded model "discovers" repurposing; it recalls known indications. Check the strata of the recovered pairs (the C5/Phase D stratification) before writing this up — "LLM recovers 70%" without the memorization caveat would be the one claim a reviewer destroys.
- **This is `disease_cold`, the hardest split.** Run `--split random` too: there the retrieval ceiling is lower, so grounded/pool pool_recall should be nonzero, and the grounded‑vs‑pool hit@10 comparison becomes informative (does grounding rank the in‑pool true drug higher). That's where your "ranking from grounding" claim actually gets tested.

So the middle baseline did its job: it proved the recovery gap is **not** an unfair‑pool artifact (grounded and pool are identical at 0.0), and it isolated that ungrounded_free's recovery comes entirely from the model's own knowledge, not from anything the pipeline retrieved.

For the log — C3 complete, and record these three numbers as the core faithfulness result with the recovery context:
- faithfulness gap: grounded 0.28 vs ungrounded 1.00 (both baselines), stable/deterministic.
- recovery, disease_cold n=10: grounded 0.0, ungrounded_pool 0.0 (retrieval ceiling — same pool), ungrounded_free 0.7 (memorized/circular — verify strata).
- headline framing: grounding delivers faithfulness + calibrated abstention; recovery is retrieval‑bound; 2‑hop is the bottleneck, 3‑hop is the scoped fix.

Next: run `--split random` to get an informative ranking comparison, then split that grounded 0.28 into unsupported vs citation‑failure (the two‑liner you're adding) so the C8 calibration signal is separated from the C3 verifier‑catch signal.
```

### E38 — The colon-form id called a display form; a normalisation proposed (turn 77)

Whole.

````text
Good — that confirms `run_ungrounded` now returns `ranked_drug_ids`, so the eval's recovery scoring for the free baseline is wired correctly. Deterministic too: identical names/mappings to your earlier c6 run.

But it also surfaces the id‑form bug I flagged, and now you can see it will bite recovery: **`DRUGBANK:DB06655` (Liraglutide) is a colon‑form display CURIE, not a verbatim graph key.** Per the retrieval contract, `drug_graph_id` must be the underscore graph id (e.g. `DRUGBANK_DB06655`); the colon form is display‑only and "never used as a graph key." So any true‑drug match against a colon‑form pick silently fails, and `ungrounded_free` recovery gets undercounted whenever the answer is that drug.

It's coming from the whitelist: your name→id map is reading an id column that carries colon‑form for some rows (the Broad/DrugBank‑sourced ones). Two ways to handle it, pick one:

Cleanest — **normalize at the map‑build step** so every whitelist id is the graph‑key form. In `c6_ungrounded.py`, inside `_whitelist_name_map()`, normalize the id when you store it:

```python
def _to_graph_id(x: str) -> str:
    return x.replace(":", "_", 1) if x and ":" in x else x
```
then wrap the two `r[idc]` stores: `_NAME2ID.setdefault(_norm(r[namec]), _to_graph_id(r[idc]))` (and the `pert_iname` loop). This assumes the underscore form is the actual node key — which the contract says it is, but **confirm one exists in the graph** before trusting it:

```bash
# does the underscore-form node exist?
cypher-shell -a bolt://localhost:7687 -u neo4j -p retracerx \
  "MATCH (n {id:'DRUGBANK_DB06655'}) RETURN n.id LIMIT 1"
```

If that returns a row, the `:`→`_` normalization is correct and safe. If it returns nothing, the whitelist id is genuinely a different key and you'd instead map through `drug_xwalk` — but given the contract's stated convention, the underscore form is almost certainly the key.

Scope note: this only affects `ungrounded_free` recovery (its picks come from the whitelist name map). `grounded` and `ungrounded_pool` pull ids straight from `retrieve_candidates`, so they're already on the graph‑key form — unaffected. And it doesn't touch any hallucination number (those don't depend on id matching). So it's a recovery‑accuracy fix for one baseline, worth doing before you quote the 0.7, since a colon‑form miss there would make the ungrounded model look *less* capable than it is — the opposite of the caveat you need to make.
````

### E39 — An inline look-up of both id forms (turn 79)

Whole.

````text
Inline Python using the `neo4j` driver already in `.venv-data` (env vars come from `neo4j_env.sh`, which you've sourced):

```python
python -c "
import os
from neo4j import GraphDatabase
d = GraphDatabase.driver(os.environ.get('NEO4J_URI','bolt://localhost:7687'),
                         auth=(os.environ.get('NEO4J_USER','neo4j'),
                               os.environ.get('NEO4J_PASSWORD','retracerx')))
with d.session() as s:
    for k in ['DRUGBANK_DB06655','DRUGBANK:DB06655']:
        r = s.run('MATCH (n {id:\$id}) RETURN n.id AS id LIMIT 1', id=k).single()
        print(f'{k!r:24} -> {r[\"id\"] if r else None}')
d.close()
"
```

It checks both forms so you can see which one is the real node key:

- **Underscore returns a value, colon returns `None`** → the graph key is `DRUGBANK_DB06655`; the `:`→`_` normalization in `_whitelist_name_map()` is correct and safe. Apply it.
- **Colon returns a value** (or both) → the key is actually the colon form; don't normalize — instead the mismatch is on the *holdout* side, and you'd normalize both sides consistently before matching.
- **Both `None`** → Liraglutide isn't a graph node under either form (so it's not really in the reachable pool), and the whitelist row's id came from elsewhere — then map through `drug_xwalk` rather than guessing.

If `neo4j_env.sh` set different var names, `env | grep -i neo4j` will show you what to substitute. Whichever branch you land in tells you exactly which fix to make before quoting the `ungrounded_free` recovery number.
````

### E40 — The graph key is the colon form; do not normalise (turn 81)

Whole.

````text
That's the decisive answer, and it's the opposite of what the retrieval contract's convention implied: **the graph key is the colon form** (`DRUGBANK:DB06655` exists; the underscore form returns `None`). So do **not** apply the `:`→`_` normalization — that would have broken a working id.

What this actually means: your OptimusKG node ids are not uniformly underscore‑form. CHEMBL nodes use `CHEMBL1431`, but DrugBank‑sourced nodes kept the colon (`DRUGBANK:DB06655`). The contract's "verbatim underscore form" rule describes the CHEMBL‑style majority, not a universal invariant — the real rule is "whatever verbatim id the node carries," and for DrugBank that includes a colon. The `c6_ungrounded` name map is therefore already emitting the correct key; there's nothing to fix there.

So the recovery bug I worried about **doesn't exist** for the ungrounded_free baseline — its ids match the graph as‑is. But the finding flips the risk to the other side: any code that *assumes* underscore‑form and normalizes colons would corrupt these ids. Two concrete checks worth doing now, because this bites matching everywhere:

1. **Confirm the holdout true‑drug ids are stored in the same verbatim form.** If the holdout positives were built from the same OptimusKG ids (Phase A), DrugBank drugs there are also colon‑form, and recovery matching is exact — good. Quick check:
```python
python -c "
import polars as pl
df = pl.read_csv('data/holdout/splits/disease_cold_holdout_positives.csv')
col = next(c for c in ['okg_drug_id','drug_graph_id','drug'] if c in df.columns)
ids = df.get_column(col).cast(pl.Utf8)
print('has colon-form drug ids:', ids.str.contains(':').any())
print('sample:', ids.unique().head(5).to_list())
"
```
If holdout drug ids also contain colons, you're consistent and the 0.7 stands as‑is.

2. **Make sure nothing in your stack silently normalizes ids.** You never added the `:`→`_` swap to `c6_ungrounded` (good — don't). Just confirm `retrieve_candidates`/the contract aren't underscore‑coercing DrugBank ids somewhere upstream; if the agent's pool shows `DRUGBANK_...` while the graph has `DRUGBANK:...`, grounded recovery would miss those. A grep for `replace(":", "_")` across `scripts/` will tell you fast.

For the log: node ids are **mixed‑form** — CHEMBL underscore‑style, DrugBank colon‑form; treat the verbatim node id as the key and never normalize colons. The `to_neo4j_type` hyphen→underscore rule (for relationship TYPEs) is unrelated and still stands; this is about node ids. And the `ungrounded_free` 0.7 recovery is not undercounted — so the only remaining caveat on that number is the memorization/stratum one, which is the real thing to check before quoting it.
````
