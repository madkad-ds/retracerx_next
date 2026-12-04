# ReTraceRx — Conversation record: Phase C (grounded agent and faithfulness) — Part 11 of 15: evidence — texts that exist only as chat messages, turns 83–107

Word-for-word material for the Phase C conversation record (Parts 1 to 5). Nothing here is new
analysis, and everything is reproduced as the chat left it.

## Appendix E — Texts that exist only as chat messages (continued)

How these texts are reproduced is set out at the head of Part 9.
E1–E25 are in Part 9; E26–E40 are in Part 10; E41–E54 are here; E55–E70 are in Part 12; E71–E89 are in Part 13; E90–E101 are in Part 14; E102–E107 are in Part 15.

### E41 — Matching recovery on raw ids is unreliable; match on InChIKey (turn 83)

Whole.

````text
That's a real inconsistency, and it means the `ungrounded_free` 0.7 is very likely **over**‑stated, not accurate — the opposite of my earlier worry.

Here's the bind: the graph stores DrugBank drugs colon‑form (`DRUGBANK:DB06655`), but the **holdout true‑drug ids are all CHEMBL‑form, no colons at all** (`has colon-form: False`). So the two id namespaces don't fully line up, and how the mismatch cuts depends on which side a drug lives on:

- If a true drug is only ever CHEMBL‑form in holdout, but `ungrounded_free`'s name→id map returned the **DrugBank** id for it (like Liraglutide → `DRUGBANK:DB06655`), the recovery match **fails** even though the model named the right drug → recovery **under**‑counted.
- But more consequentially: recovery is only meaningful if both sides use the *same* id for the same molecule. Your whitelist maps names to a mix of CHEMBL and DrugBank ids; holdout uses CHEMBL only. Any drug the whitelist resolved to a DrugBank id can never match a CHEMBL holdout id — so those are silent misses, and any that *do* match are only the CHEMBL‑resolved ones.

So before trusting 0.7 either way, you need the id spaces reconciled to a **single canonical key per molecule**. The right key is the one Phase A standardized on for joins: **InChIKey** (the plan's stated drug join key), or a resolved crosswalk. Two options:

1. **Match on InChIKey, not graph id (cleanest).** Your reachable whitelist already carries `inchi_key` (it was in the preflight columns). Resolve every system's picks and the holdout true drugs to InChIKey, then compute recovery on InChIKey sets. This is namespace‑proof — CHEMBL vs DrugBank id form stops mattering entirely. It's the correct fix and matches Phase A's join discipline.

2. **Map everything through `drug_xwalk` to one id form** before matching. More work, same effect.

Quick diagnostic first — see how many whitelist picks are even at risk (non‑CHEMBL ids), and whether holdout is 100% CHEMBL:
```python
python -c "
import polars as pl
w = pl.read_csv('data/holdout/candidate_whitelist_reachable.csv')
print('whitelist id forms:', w.get_column('okg_drug_id').str.contains(':').sum(), 'colon of', w.height)
print('whitelist has inchi_key col:', 'inchi_key' in w.columns)
h = pl.read_csv('data/holdout/splits/disease_cold_holdout_positives.csv')
hc = next(c for c in ['okg_drug_id','drug_graph_id','drug'] if c in h.columns)
print('holdout non-CHEMBL ids:', (~h.get_column(hc).cast(pl.Utf8).str.starts_with('CHEMBL')).sum(), 'of', h.height)
"
```

If that shows the whitelist has a chunk of colon/DrugBank ids while holdout is pure CHEMBL, then recovery matching on raw ids is unreliable for all three systems (not just `ungrounded_free`) whenever a true drug's canonical id form differs — and InChIKey matching is the fix worth making before you quote any recovery number.

The faithfulness numbers (grounded 0.28 vs 1.0) are **untouched** by all of this — they don't depend on id matching at all. It's purely the recovery column that needs the id‑space reconciliation.
````

### E42 — 28 colon-form ids; a snippet for InChIKey matching (turn 85)

Whole.

````text
That quantifies it precisely and tells you exactly how much is at stake:

- **28 of 1,565 whitelist drugs are colon‑form** (~1.8%) — the DrugBank‑sourced ones.
- **Holdout is 100% CHEMBL** (0 of 784 non‑CHEMBL).

So the id‑space mismatch is real but small: only those ~28 drugs can silently mis‑match, and only when one of them is a true held‑out drug that the ungrounded model named. That's why Liraglutide (`DRUGBANK:DB06655`) surfaced it — it's one of the 28. The blast radius is narrow, but it's exactly the kind of thing that's invisible until it flips a headline number, so worth closing.

**Fix: match recovery on InChIKey, which both sides can resolve to** (the whitelist has `inchi_key`; Phase A standardized drugs on InChIKey — the plan's stated join key). This makes recovery namespace‑proof and is the correct, Phase‑A‑consistent fix rather than a patch.

The change is in **`c3_faithfulness_eval.py`**, in the recovery path. Build one id→InChIKey map from the whitelist, map both the ranked ids and the true drugs through it, and compare InChIKey sets:

```python
# near the top, after imports
def _drug_to_inchikey():
    w = pl.read_csv(C.WHITELIST_REACHABLE)
    idc = "okg_drug_id" if "okg_drug_id" in w.columns else w.columns[0]
    return {str(r[idc]): r["inchi_key"]
            for r in w.select([idc, "inchi_key"]).iter_rows(named=True) if r["inchi_key"]}

_I2K = _drug_to_inchikey()

def _keys(ids):
    # map to InChIKey where known; fall back to the raw id so unmapped drugs still compare
    return [_I2K.get(d, d) for d in ids]
```

Then in `recovery(...)`, compare in InChIKey space:
```python
def recovery(ranked_ids, true_drugs, ks=(1, 10)):
    tset = set(_keys(true_drugs))
    ranks = [i + 1 for i, k in enumerate(_keys(ranked_ids)) if k in tset]
    ...
```

Caveats to know before you run it:

- **Holdout true drugs are CHEMBL ids** — they must also resolve through the *same* whitelist map. If a true drug isn't in the reachable whitelist (the unreachable ones), it won't have an InChIKey there and falls back to raw id — which is fine, because an unreachable true drug is a recovery‑ceiling miss for everyone anyway.
- **On `disease_cold` this changes almost nothing** — grounded/pool are already 0.0 (pool ceiling), and `ungrounded_free`'s 0.7 will only move if one of its 7 recovered diseases hinged on a colon‑form drug. It might nudge to 0.8 (Liraglutide‑type match now counting) or stay 0.7. Either way it's now *correct*.
- This still doesn't touch the **memorization/stratum** caveat — that remains the real thing to resolve before quoting `ungrounded_free` recovery as meaningful.

Want it as a drop‑in rewrite of the `recovery` function plus the two helpers, or is the snippet above enough to slot in?
````

### E43 — Has this affected training? (turn 87)

Whole.

```text
Zero. Training is untouched — this is purely an evaluation‑side matching bug.

Here's the separation of concerns:

- **Training** (Phase D KGE) consumed the leakage‑filtered triples with whatever verbatim node ids OptimusKG assigned — CHEMBL‑form and colon‑form DrugBank alike. The RotatE model learned embeddings keyed on those exact ids. The mixed id forms were *present and consistent* during training; the model doesn't care whether a key contains `:` or `_`, only that the same node always uses the same string. Nothing about the 28 colon‑form drugs corrupted the embeddings.

- **What the bug affects** is only the `recovery()` function in `c3_faithfulness_eval.py` — a post‑hoc string comparison between a system's ranked ids and the holdout's true‑drug ids. It's a scorekeeping mismatch, not a data mismatch. It changes at most `ungrounded_free`'s recovery number by whether a ~1.8% slice of drugs match, and it changes it *only in the eval report* — no artifact, no model, no graph is altered.

Two things that confirm training is clean:

1. **The leakage control (Phase A/D) operated on the same verbatim ids throughout.** Removed edge ids were logged in that same id space. As long as holdout construction and graph filtering used consistent ids (which they did — they came from the same OptimusKG load), the leakage removal was correct regardless of id form. The mismatch only appears now because you're joining *two independently‑built tables* (whitelist name‑map vs holdout) at eval time.

2. **The KGE baseline's own recovery numbers (Phase D Hits@k/MRR) were computed inside PyKEEN**, which ranks entities by their internal integer indices mapped from the verbatim ids — never by string‑matching CHEMBL‑vs‑DrugBank forms. So D4's KGE numbers aren't affected by this either.

The one thing worth a quick confirdmation, for peace of mind rather than because it's likely: that holdout construction and the graph used the *identical* id string per molecule (no one normalized colons on one side but not the other during Phase A). Your check already implies they're consistent — holdout is pure CHEMBL and those CHEMBL ids match the graph — so a CHEMBL true drug was correctly removed from training and is correctly matched at eval. The colon‑form drugs are a small island that only matters when a DrugBank‑keyed drug is *both* a true positive *and* named by the ungrounded model, which is the narrow case InChIKey matching cleans up.

So: log it as an **eval‑scoring correction**, scope = `c3_faithfulness_eval.recovery()` only, no retraining, no re‑run of Phase A/B/D artifacts required. The faithfulness numbers and the KGE baseline both stand.
```

### E44 — Drop-in: recovery in InChIKey space, for the user to paste in (turn 89)

Whole.

````text
**File: `c3_faithfulness_eval.py`.** Add the two helpers at module level (just after the imports / near `DRUG_ID_COLS`), and replace the existing `recovery` function with the version below.

```python
# --- id-space reconciliation: match recovery on InChIKey, not raw graph id ----
# Node ids are mixed-form (CHEMBL underscore-style vs 28 DrugBank colon-form),
# while holdout true drugs are all CHEMBL. Matching raw ids silently misses the
# colon-form drugs. InChIKey is the Phase A drug join key, so both sides resolve
# to it namespace-proof. Unmapped ids fall back to the raw id (harmless: an
# unmapped true drug is unreachable → a recovery-ceiling miss for everyone).
def _drug_to_inchikey() -> dict:
    w = pl.read_csv(C.WHITELIST_REACHABLE)
    idc = "okg_drug_id" if "okg_drug_id" in w.columns else w.columns[0]
    return {str(r[idc]): r["inchi_key"]
            for r in w.select([idc, "inchi_key"]).iter_rows(named=True) if r["inchi_key"]}

_I2K = _drug_to_inchikey()

def _keys(ids):
    return [_I2K.get(str(d), str(d)) for d in ids]


def recovery(ranked_ids, true_drugs, ks=(1, 10)):
    tset = set(_keys(true_drugs))                       # true drugs in InChIKey space
    ranks = [i + 1 for i, k in enumerate(_keys(ranked_ids)) if k in tset]
    best = min(ranks) if ranks else None
    r = {"n_true": len(tset), "pool_recall": bool(ranks), "best_rank": best}
    for k in ks:
        r[f"hit@{k}"] = bool(best is not None and best <= k)
    return r
```

Requirements/behavior notes:

- Relies on `pl` and `C`, both already imported at the top of the file — no new imports.
- `_I2K` is built once at import (single whitelist read). If `WHITELIST_REACHABLE` isn't present when the module imports, wrap the `_drug_to_inchikey()` call in a try/except returning `{}` — but in your eval flow the file always exists, so it's fine as‑is.
- The fallback (`_I2K.get(str(d), str(d))`) means unreachable true drugs (no InChIKey in the whitelist) still compare on raw id, so they don't spuriously match — they just stay ceiling misses, which is correct.

Expected effect when you re‑run `--split disease_cold --n-diseases 10`: `grounded` and `ungrounded_pool` stay 0.0 (pool ceiling, unchanged), `ungrounded_free` moves from 0.7 to 0.7‑or‑0.8 depending on whether any of its recovered diseases hinged on a colon‑form drug like Liraglutide. Whatever it lands on is now the correct number — and the memorization/stratum caveat is still the thing to resolve before quoting it as meaningful.
````

### E45 — Nothing new in the paste; a look-up of one InChIKey (turn 91)

Whole.

````text
This is the standalone `c6_ungrounded.py` output again (unchanged — the InChIKey fix was to `c3_faithfulness_eval.py`'s `recovery()`, not to c6, so c6's raw output is expected to look identical). Nothing to react to here on its own.

The place the fix shows up is the **eval's recovery numbers**, not c6's dump. So the run that matters is:

```bash
python scripts/c3_faithfulness_eval.py --split disease_cold --n-diseases 10
```

and the thing to check in *that* output is whether `ungrounded_free` moved (0.7 → 0.7 or 0.8) now that `DRUGBANK:DB06655`‑style picks resolve to the same InChIKey as their CHEMBL holdout counterparts.

If you want to confirm the fix is actually engaging before a full eval run, this one‑liner shows whether Liraglutide's two id forms collapse to one InChIKey (which is the whole point):

```python
python -c "
import polars as pl
w = pl.read_csv('data/holdout/candidate_whitelist_reachable.csv')
idc = 'okg_drug_id' if 'okg_drug_id' in w.columns else w.columns[0]
m = {str(r[idc]): r['inchi_key'] for r in w.select([idc,'inchi_key']).iter_rows(named=True) if r['inchi_key']}
print('DRUGBANK:DB06655 ->', m.get('DRUGBANK:DB06655'))
"
```

- If it prints an InChIKey (not `None`), the reconciliation works: that DrugBank‑keyed pick now matches a CHEMBL holdout true drug on InChIKey. Good — run the eval.
- If it prints `None`, then `DRUGBANK:DB06655` has no `inchi_key` in the whitelist row, so it falls back to raw id and still won't match — meaning that particular drug can't be reconciled from the whitelist alone, and you'd resolve its InChIKey via `drug_xwalk` instead.

Either way, this is still the recovery‑column accuracy pass — faithfulness (grounded 0.28 vs 1.0) is untouched — and the memorization/stratum caveat on `ungrounded_free` remains the real gate before that recovery number means anything.
````

### E46 — Is 10 diseases enough: report on the full holdout, with intervals (turn 93)

Whole.

```text
Good — the reconciliation works: `DRUGBANK:DB06655` now carries an InChIKey, so that pick will match its CHEMBL holdout counterpart. Run the eval and the `ungrounded_free` number is now correct.

On sample size: **n=10 is fine for smoke‑testing the pipeline, not for a reported number.** Here's the best practice.

**Report on the full holdout, not a percentage.** You already *have* a frozen holdout (that's the whole point of Phase A step 4 — one holdout reused by KGE and the agent). The eval set isn't something you subsample; it's the entire frozen set. Subsampling to a percentage would just add variance for no benefit and break comparability with the KGE baseline, which is scored on all of it. So: `--n-diseases <all unique diseases in the split>`. The `disease_cold` holdout has a fixed count of unique diseases — use them all.

The reason you're sampling at all right now is **compute, not statistics** — the un‑accelerated reasoner is slow, and grounded reasoning is K calls/disease. That's a practical cap, not a methodological choice. Two ways to handle it honestly:

- **Faithfulness** (the grounded 0.28 vs 1.0 headline): run the full holdout. It's the cheaper axis and it's your core claim, so it should be complete. If the full set is, say, 100–200 diseases, that's very runnable overnight even on the slow path.
- **Plausibility** (C7, the human‑scored rationales): that one *is* legitimately a sample — you can't blind‑score hundreds by hand. The how‑to sets ~30–50 explanations, scored with bootstrap CIs. That's the place a sample is correct, and it's why C7 exists as a separate protocol.

**Whatever you report, attach a confidence interval, not just a point estimate.** With n=10 your grounded 0.28 has a 95% CI roughly ±0.09 (bootstrap over diseases) — wide enough that "0.28" alone is misleading. The Phase D harness already has the bootstrap‑CI machinery (D7); the how‑to explicitly says to reuse it rather than reinvent. So the reported form is "grounded 0.28 [CI], ungrounded 1.00, gap 0.72 [CI], n=<full holdout>."

Three sizing rules of thumb for the writeup:

1. **Point estimates need n and a CI** — always paired. A number without n is unquotable.
2. **Stratum‑A is the binding constraint on n.** Your headline splits report Stratum‑A separately, and those subsamples are tiny (the how‑to flags whitelist Stratum‑A at n=4–6 — never quote point estimates there, use `plus_true` Stratum‑A with CIs). So "is n enough" is really "is n enough *within the stratum you're quoting*" — and for Stratum‑A the answer is usually "report the CI and don't quote a point estimate," per the C9 rule you already have.
3. **Recovery vs faithfulness have different n needs.** Recovery on `disease_cold` is ~0 for all systems (ceiling), so n barely matters there — it's a confirmed diagnosis, not an estimate. Faithfulness varies disease‑to‑disease (your 0.00–0.60 spread), so it *needs* the full set to pin the mean.

So: for the report, run faithfulness on the **entire** frozen holdout per split (all three splits, both modes where relevant), report with D7 bootstrap CIs, and keep n=10 only as the fast dev loop. The one place a deliberate sample is correct is C7 plausibility (~30–50, hand‑scored). If the full‑holdout faithfulness run is too slow on the fallback kernel to be practical, that's the concrete thing that finally justifies the S1 vLLM path — but for a one‑time reported number, just let it run to completion rather than subsampling.
```

### E47 — Reading of the two smoke runs; the zero pool recall on the random split questioned (turn 95)

Whole.

````text
These two smoke runs are consistent with each other and with the Phase B/D diagnosis — but one number is a red flag you should chase before the full run, because it's not what you'd expect.

**The faithfulness story holds and is stable.** Grounded 0.28 (disease_cold) / 0.38 (random) vs ungrounded 1.0 on both. The grounded rate being *higher* on random than disease_cold is mildly counterintuitive but fine at n=10 — and note DOID_7551 and EFO_0000278 at 0.90 are dragging the random mean up; worth an eyeball at what those diseases retrieved (thin or off‑target pools inflate "unsupported").

**But `ungrounded_pool` pool_recall = 0.0 on *random* is the thing to investigate.** On disease_cold, 0.0 is expected — that's the Stratum‑A retrieval ceiling, the whole Phase B diagnosis. On **random**, it should *not* be 0.0. Random split has a much lower retrieval ceiling; the true drug is in the 2‑hop pool for a meaningful fraction of diseases. Yet `ungrounded_pool` (and grounded) show pool_recall 0.0 across all 10 — meaning the true drug never appeared in the retrieved pool on random either. That contradicts what random is supposed to look like.

Two candidate explanations, and they have very different implications:

1. **`mode` is defaulting to `plus_true` but the true drug isn't actually being injected into the agent's pool.** Remember: `plus_true` is a *harness* construct — the harness adds the true drug to the universe. But `run_agent`/`run_ungrounded_pool` call `retrieve_candidates` directly, which returns only the graph‑derived 2‑hop pool. Nothing in this standalone eval injects the true drug. So on *any* split, pool_recall here only measures "is the true drug reachable by 2‑hop retrieval," never the plus_true capability. On random that should still be nonzero — but if it's uniformly 0, it suggests the retrieved pool for these random diseases genuinely doesn't contain the held‑out drug, which brings us to:

2. **These 10 random diseases might themselves be low/zero‑recall cases**, or the true‑drug id isn't matching the pool id even after the InChIKey fix (e.g. the *pool* ids from `retrieve_candidates` aren't being InChIKey‑mapped — only the whitelist‑sourced ids are). That second one is plausible and worth checking: `_keys()` maps via the whitelist `okg_drug_id → inchi_key` table, but do the ids coming out of `retrieve_candidates` all appear in that whitelist map? If a pool drug's id isn't a whitelist key, it falls back to raw id and won't match a true drug that *was* InChIKey‑mapped. Mixed matching (one side InChIKey, other side raw) would zero out recovery silently.

Quick diagnostic before the full run — pick one random disease with a known true drug and check whether the true drug is in the pool at all, and whether the id forms meet:

```python
python -c "
import sys; sys.path.insert(0,'scripts')
import polars as pl, c0_config as C
from c6_ungrounded import _retrieve_pool
h = pl.read_csv('data/holdout/splits/random_holdout_positives.csv')
dcol='okg_disease_id' if 'okg_disease_id' in h.columns else h.columns[0]
drg=next(c for c in ['okg_drug_id','drug_graph_id','drug'] if c in h.columns)
did='EFO_0000095'
true=set(h.filter(pl.col(dcol).cast(str)==did).get_column(drg).cast(str))
pool=[c['drug_graph_id'] for c in _retrieve_pool(did,'random','plus_true')]
print('true drugs:', true)
print('pool size:', len(pool))
print('true in pool (raw id):', true & set(pool))
"
```

- If `true in pool` is nonempty but recovery still scored 0 → it's the id‑mapping asymmetry (fix `_keys` to also map pool ids, or map both sides through InChIKey consistently — which the current `_keys` *should* do, so check that pool ids are whitelist keys).
- If `true in pool` is empty → the true drug genuinely isn't 2‑hop reachable for that disease, and 0.0 is honest (these happen to be low‑recall diseases, or `plus_true` injection is what's missing — which is exactly what C5's harness adds and this standalone eval does not).

That last point is the key conceptual one: **this standalone eval measures `whitelist`‑mode recovery (pool as‑is), never `plus_true`** — so its recovery column is *expected* to look like the retrieval ceiling on every split, and the informative `plus_true` capability numbers only come from routing these rankers through the D4 harness at C5. So don't read the random 0.0 as a bug in grounding; read it as "this eval can't see plus_true." Confirm with the diagnostic which of the two it is, but either way the recovery column here is a lower bound, and C5 is where recovery gets its fair test.

Faithfulness — the actual C3 deliverable — is solid on both splits and unaffected by any of this.
````

### E48 — The true drug was never retrieved; the pool size is exactly 20 (turn 97)

Whole.

````text
That settles it: the true drug (`CHEMBL1873475`) is **not in the retrieved pool at all** — the pool has 20 candidates and none is the answer. So the 0.0 recovery is honest, not an id‑matching artifact. The InChIKey fix is fine; there was simply nothing to match.

But note *why* it's empty, because it's the important structural point, not a bug:

The pool size is exactly **20**. That's your `REASON_TOP_K` cap leaking into the diagnostic — `_retrieve_pool` returns the full contract candidates, but if the pool is genuinely ~20 here, then either this disease has a small 2‑hop neighborhood, or `retrieve_candidates` is already returning a truncated top‑K. Either way, recovery in this standalone eval is measuring "is the true drug in the retrieved candidate list" — and for this random disease it isn't.

Two things this tells you:

1. **The standalone eval's recovery column is a lower bound, confirmed.** It only sees whatever `retrieve_candidates` surfaces (here 20), never the `plus_true` injection where the harness *adds* the true drug to the universe so ranking skill can be measured even when retrieval misses. So `ungrounded_pool`/`grounded` recovery being ~0 across splits is expected here — this eval structurally cannot show plus_true capability. That's C5's job.

2. **Check whether the pool is capped or genuinely small**, because it changes interpretation. One line:

```python
python -c "
import sys; sys.path.insert(0,'scripts')
from c6_ungrounded import _retrieve_pool
for did in ['EFO_0000095','EFO_0000182','DOID_1947']:
    print(did, 'pool size:', len(_retrieve_pool(did,'random','plus_true')))
"
```

- If they're all exactly 20 → `retrieve_candidates` is returning a fixed top‑K=20, and your recovery is bounded by that K, not by true 2‑hop reachability. You'd want to confirm what K Phase B set and whether recovery should be measured against the *full* reachable pool, not the top‑20. That matters: pool_recall against a truncated top‑20 understates retrieval, and the "grounded vs ungrounded_pool" ranking comparison is then only over 20 items.
- If sizes vary (17, 40, 9…) → pools are genuinely disease‑sized, 20 was a coincidence, and recovery is honestly ceiling‑bound.

For the writeup, the clean statement is now well‑supported: **recovery is retrieval‑bound; on the frozen holdout the 2‑hop pool frequently does not contain the held‑out drug, so grounded and pool‑baseline recovery are ~0 by ceiling — the faithfulness result (grounded 0.28–0.38 vs 1.0) is the contribution, and plus‑true capability is measured separately at C5.** Just resolve the top‑20 question first, since it decides whether your recovery denominator is "the reachable pool" or "the top‑20 slice of it."
````

### E49 — A fixed top 20 in retrieval: pool recall here measures the top 20 (turn 99)

Whole.

````text
That's a cap, not a coincidence — three different diseases all returning exactly 20 means `retrieve_candidates` is applying a fixed top‑K=20. So your recovery column has been measured against the **top‑20 slice**, not the full reachable pool, and that materially understates retrieval.

Why this matters for the numbers you'd report:

- **pool_recall here means "is the true drug in the top‑20 by B4 score,"** not "is it 2‑hop reachable." Those are very different denominators. A drug can be reachable but sit at rank 45 → counted as a miss. So the ~0.0 recovery is partly the K=20 truncation, not purely the Stratum‑A ceiling.
- **The "grounded vs ungrounded_pool" ranking comparison is only over 20 items** — a narrow window that further suppresses any visible ranking difference.

Before the report run, resolve what the recovery denominator *should* be. Check what Phase B actually froze:

```python
python -c "
import sys, inspect; sys.path.insert(0,'scripts')
import b6_tools as b6
print(inspect.signature(b6.retrieve_candidates))
print([l for l in inspect.getsource(b6.retrieve_candidates).splitlines() if 'top' in l.lower() or '20' in l or 'k' in l.lower()][:8])
"
```

Look for a `top_k`/`k`/`limit` parameter or a hardcoded 20. Then decide, and this is a genuine design choice worth a status‑log entry:

1. **If retrieval recall is what you're reporting**, score against the *full reachable pool*, not top‑20. Call `retrieve_candidates(..., top_k=None)` or whatever raises the cap, so pool_recall reflects "did 2‑hop retrieval contain the drug anywhere." This is the honest denominator for the "retrieval is the bottleneck" claim — you want to say "reachable in X% of cases," and top‑20 truncation biases that down.

2. **If ranking quality is what you're reporting** (grounded vs pool), then a K‑cap is legitimate — but state K explicitly and make it large enough to be meaningful (the whole retrieved pool, or K=100), because hit@10 within a 20‑item window is a much easier bar than hit@10 within 200.

The cleanest split: **measure pool_recall against the full reachable pool (uncapped), and measure hit@k / ranking against whatever K the deployment actually uses.** Mixing them — recall computed on a truncated pool — is the trap, because it conflates "retrieval couldn't find it" with "B4 ranked it below 20."

Also flag for C5: the harness's `plus_true` mode injects the true drug into the universe, so *there* the K‑cap on `retrieve_candidates` interacts with how the agent's `rank()` sees the universe — confirm the agent ranks over the harness‑provided universe, not its own top‑20 retrieval, or plus_true capability will be capped the same way.

None of this touches faithfulness (grounded 0.28–0.38 vs 1.0) — that's independent of K. It's specifically the recovery denominator that needs pinning down before those numbers go in the report. Pull the `retrieve_candidates` signature first; that tells you whether raising K is a one‑arg change or a Phase B config edit.
````

### E50 — `k` is a retrieval parameter; a knob proposed (turn 101)

Whole.

````text
That confirms it: `k: int = 20` is a **retrieval parameter**, not a fixed ceiling — `build_contract(..., k=k)` passes it straight through. So the top‑20 was just the default, and raising it is a one‑arg change. Two consequences.

**1. Your recovery numbers were computed at k=20 — a truncated denominator.** For the "retrieval is the bottleneck" claim you need pool_recall against the *full reachable* pool, so pass a large k. But notice the signature also exposes the bug I flagged earlier: `retrieve_candidates(disease_id, k, split)` takes **no `mode` argument**. Your agent's introspecting adapter (`_call_with_supported`) only passes `split`/`mode` if present — `mode` isn't, so it's silently dropped, and `k` is never raised. That's fine functionally, but it means the eval has always run at k=20, split‑aware, mode‑ignored.

**2. To measure recall honestly, raise k in the retrieval calls.** Two spots, both in code you control (not Phase B — you're just passing a bigger k):

- `c6_ungrounded.py::_retrieve_pool` → add `k` to the introspected kwargs.
- `c2_agent.py::retrieve_node` (via `_call_with_supported`) → same.

Since the adapter already introspects, just teach it to pass `k`:

```python
# in the introspecting caller (both files), when the param exists:
if "k" in params:
    kw["k"] = C.RETRIEVE_K
```
and add to `c0_config.py`:
```python
RETRIEVE_K = int(os.environ.get("RETRIEVE_K", "20"))   # recall runs: set high (e.g. 500)
```

Then a recall run is `RETRIEVE_K=500 python scripts/c3_faithfulness_eval.py ...` and the pool_recall denominator becomes "the full reachable neighborhood," which is the number that supports "2‑hop doesn't contain the drug."

But before you spend the compute, one caution that decides whether this is even worth it: **on `disease_cold` Stratum‑A, Phase B measured recall = 0.0 regardless of k** — raising k won't surface drugs that 2‑hop can't reach at all. So:

- **disease_cold recovery stays ~0 even at k=500** — the ceiling is structural (no path exists), not a truncation. Confirm with one disease at k=500; if still 0, that's the definitive "structurally blind" evidence, stronger than the k=20 version.
- **random recovery is where raising k should actually move the number** — there the true drug is more often reachable but may rank below 20. That's the run worth doing.

So the honest reporting setup: run recall at a high k (e.g. 500) so pool_recall means "reachable at all," and report hit@k for ranking at whatever k reflects deployment. Log the distinction: *recall denominator = full reachable pool (k=500); ranking window = k=20 (or deployment K)*. And note the `mode` gap — this standalone eval is `whitelist`‑style (pool as retrieved); `plus_true` capability still only comes from the C5 harness, which injects the true drug independent of k.

Want the exact edits to `_retrieve_pool`, `_call_with_supported`, and `c0_config.py` as drop‑ins?
````

### E51 — After checking the status documents: `plus_true` belongs to the harness; `k` stays at 20 (turn 103)

The text of the reply outside its two tool calls.

```text
You're right to make me check rather than assert it. Let me pull the actual definitions from the status records.

[two searches of the project's Phase D and Phase B status documents]

You're right, and I was being loose with "the universe." Confirmed against the records:

**Phase D D‑D14** defines it precisely: `plus_true` = "rank the true drug among the **1,565** as distractors." So the harness‑built universe in `plus_true` is `{true drug} ∪ {1,565 reachable whitelist}` — **not** `{true drug} ∪ {2‑hop retrieved pool}`. And **D‑D16**: the harness *owns* holdout/whitelist/strata/ceilings; rankers only score the universe handed to them. So the injection is a deliberate, documented harness decision, not something the retriever or my standalone eval does.

**Phase B keeps retrieval mode‑agnostic on purpose.** `retrieve_candidates(disease_id, k, split)` has no `mode` arg (you saw that) because retrieval just returns the 2‑hop pool; the `plus_true`/`whitelist` universe construction lives entirely in Phase D. B7 even logs `candidate_mode` in its per‑query schema (line 210) — the mode is an eval‑layer column, not a retrieval parameter. That clean separation is the intentional design.

Why this matters, and where it corrects my earlier framing:

**D‑D14 exists to resolve ED6** — ~84% of Stratum‑A (novel) true drugs aren't in the 1,565 whitelist at all. If you only ranked the whitelist (`whitelist` mode), those true drugs are non‑candidates and Stratum‑A starves to n=4–6 (uninterpretable, per D‑D21). `plus_true` adds the true drug to the whitelist distractor set so capability is measurable at n=24–38. So the true drug is injected against the **whitelist**, precisely because it usually isn't retrievable — that's the whole point.

**Consequence for the k=20 rabbit hole I sent you down:** raising `retrieve_candidates`'s `k` does **not** change `plus_true` recovery, because in the harness the agent ranks the ~1,566‑drug whitelist universe, not its own retrieved top‑k. The agent reasons over its retrieved pool (with paths) and everything else in the universe lands in the tail. So the k knob affects **B7‑style retrieval recall** and this standalone eval's `whitelist`‑ish recovery — but the reportable `plus_true` capability number is independent of it and comes only from C5's harness run. My "raise k for honest recall" advice is right for B7 retrieval recall, but I over‑implied it would move the capability number — it won't.

So the corrected picture for the report:
- **`plus_true` capability** (the number that matters): harness ranks true drug vs the 1,565 whitelist; independent of `retrieve_candidates` k; comes from C5. Compare against the KGE `plus_true` cells already in D7 (Stratum‑A n=24–38, CIs).
- **Retrieval recall** (B7's job, already done): `pool_recall`/`recall@K` over the reachable subset — that's where k matters, and Phase B already measured it.
- **This standalone C3 eval's recovery column**: neither of those cleanly — it's "true drug in the retrieved top‑k pool," a lower bound. Keep it as a sanity signal, not a reported recovery metric.

Net: leave `retrieve_candidates` k at its Phase B default for the capability/faithfulness report, wire the agent's `rank(disease, universe)` to rank the **harness‑provided universe** (not re‑retrieve) at C5, and read recovery off the harness's `plus_true` cells. Thanks for the catch — it kept me from bolting a k‑sweep onto a number that k doesn't govern.
```

### E52 — What is left of Phase C (turn 105)

Whole.

```text
Based on the plan and how‑to, with C0–C3 now green, here's what's left for core Phase C — in dependency order.

**C5 — plug both rankers into the D4 harness (the next real step).** This is where recovery gets measured correctly, against the harness‑built `plus_true` universe (not the standalone eval's top‑k). The work:
- Wire `GroundedAgentRanker` and `UngroundedRanker` to `evaluate(ranker, split, mode)`, reconciling the signature your preflight printed: `rank(self, disease: str, universe: set[str]) -> list[str]`. Critically — the agent must **rank the harness‑provided universe**, not re‑retrieve its own top‑k. It reasons over its retrieved pool (drugs it has paths for), then places the rest of the universe in the tail. That's the fix that makes `plus_true` capability meaningful.
- Run both rankers × both modes × three splits, appending to the frozen per‑query long table (D‑D17). Don't reimplement metrics — the harness owns them.
- This produces **D5(c) hallucination** and feeds the D6 ablation matrix + D7 CIs. Compare the agent's `plus_true` Stratum‑A cells against the KGE cells already in D7 (n=24–38).
- Decide the split/mode conveyance (does the harness set `ranker.split`/`ranker.mode` attributes, or re‑instantiate per cell) — that's the one open question from C2's adapter.

**C7 — blinded plausibility (D5(d)).** Sample ~30–50 explanations across systems/strata, score blind on a 1–5 mechanistic‑coherence rubric, feed means to D5(d) with D7 bootstrap CIs. This is where the **rationale** you deferred from C2 comes back — generate it (best‑effort, separate call) only for the sampled cases, not every candidate. Score `plus_true` Stratum‑A/B, not `whitelist` Stratum‑A (n=4–6, uninterpretable per D‑D21).

**C8 — abstention / calibration (the reframed contribution).** Measure abstention rate on zero‑candidate / no‑faithful‑path diseases, hallucination‑under‑pressure (does it invent when nothing's supported?), and calibration (does confidence track faithful support?), all vs the ungrounded baseline that always answers. Your grounded 0.28–0.38 already hints the agent discriminates — C8 formalizes it. This is also where you split that unfaithful rate into `n_unsupported` (calibration signal) vs `n_citation_failure` (verifier‑catch signal) — the two‑liner you added.

**C9/C10 — writeup framing + write decisions back to the status records.** Lead with faithfulness + abstention + interpretability; report recovery honestly (retrieval‑bound, 2‑hop blind, 3‑hop scoped fix); update Phase D's D5(c)/D5(d)/D6 and record the Phase C env/design decisions.

Two things worth doing *before* C5, both cheap:

1. **Run the full‑holdout faithfulness numbers** (the report versions of C3), since you flagged you'd circle back. n=10 was smoke; the reportable grounded‑vs‑ungrounded gap needs the full frozen holdout per split with D7 CIs.
2. **Confirm cross‑process determinism once more at scale** — you've seen it hold on repeats; C5 leans on it hard when the harness replays the agent.

The single most important next action is **C5**, because it's the only place the recovery/capability numbers become real and the D6 matrix completes. Everything else (C7/C8) enriches the story; C5 is the load‑bearing wall.

Want the C5 harness‑integration scripts — the two ranker adapters reconciled to `rank(disease, universe)`, plus the `evaluate()` driver over both modes and three splits?
```

### E53 — C5, first version: inspect the harness before wiring (turn 107)

The opening of the reply.

```text
C5 is where the recovery/capability numbers become real — the agent and ungrounded baseline rank the **harness‑built universe** (`plus_true` = true drug + 1,565 whitelist), scored by the same engine as KGE. The load‑bearing reconciliation: the ranker must score the universe it's *handed*, not re‑retrieve its own top‑k, and it must return a deterministic full‑coverage permutation.

Because the exact `evaluate()`/`Ranker` contract lives in your `d4_harness.py` (which I can't see), C5 starts with an inspect step so the driver matches your harness rather than my guess.
```

### E54 — C5, first version: what to confirm, and what comes out (turn 107)

The closing text of the reply.

```text
## Three things to confirm on first contact with your harness
1. **Abstention.** The agent returns `[]` on abstain (honest miss, tracked at C8). If your harness requires a full permutation, set `ABSTAIN_FULL_COVER=1` — the true drug then sits in the sorted tail (still no credit) and abstention is tracked separately. The inspect script's point C tells you which your harness needs.
2. **Ranker naming.** Confirm the harness writes `d4_perquery_grounded_agent_<mode>.csv` / `..._ungrounded_llm_...` — adjust `.name` if your D‑D17 convention differs.
3. **Compute.** The full matrix is grounded reasoning × every holdout disease × splits — hours on the fallback kernel. Run split‑by‑split, and let the cache do its work across modes. This is the concrete point where the S1 vLLM path pays for itself; for a one‑time report run, just let it complete.

## What you get out
Per‑query rows in the D‑D17 schema for `grounded_agent` and `ungrounded_llm`, which populate **D5(c)** and the agent/ungrounded columns of the **D6** ablation matrix. Then compare the agent's `plus_true` Stratum‑A cells directly against the KGE cells already in D7 (n=24–38, with CIs) — and run D7's paired grounded‑vs‑baseline significance. Expect the agent to sit near the KGE ceiling on recovery (structural) while carrying the faithfulness/abstention advantages C3/C8 measure — that's the honest, complete portfolio result.

`ungrounded_pool` is wired and ready as an optional third column if you want the fair‑pool comparison in D6 — just add it to `--rankers`.
```
