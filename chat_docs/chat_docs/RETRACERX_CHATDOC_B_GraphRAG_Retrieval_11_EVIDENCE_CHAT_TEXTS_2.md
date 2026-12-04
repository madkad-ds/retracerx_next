# ReTraceRx — Conversation record: Phase B (Graph-RAG retrieval) — Part 11 of 12: evidence — texts that exist only as chat messages, turns 77–115

Word-for-word material for the Phase B conversation record (Parts 1 to 5). Nothing here is new
analysis, and everything is reproduced as the chat left it.

## Appendix E — Texts that exist only as chat messages (continued)

Continues Part 10; the notes at its head apply. E14–E23 are here. A line in square brackets inside
a text is the documenter's: it marks what was left out at that place (a tool call, a file,
commands).

### E14 — B4: what it takes from Phase D; what to read in the output; two caveats (turn 77)

The reply without its tool calls and the script. Its opening:

````text
That read settles the KGE mechanics precisely — and several of them contradict what a naive B4 would assume. Key facts I'm building against (Phase D wins):

- **`score_pair` isn't something B4 builds — it's the frozen Phase D model** (D-D10): `artifacts/kge_rotate_<split>/trained_model.pkl`, RotatE dim 256. B4 loads and calls it, never retrains.
- **The indication relation is `DRG-DIS__INDICATION` with a *hyphen*** (D-D2), read from `d1_meta.json`, *not* hardcoded — the Neo4j underscore form (`DRG_DIS__INDICATION`) is a different artifact and cross-using them is an explicit erratum.
- **It's split-scoped** (D-D8): each split's model held out different indications, so for B7 eval on `disease_cold` you must score with the `disease_cold` model, or you leak. B4's `score_pair` takes a `split`.
- **Transductive** (D-D6): a drug/disease absent from the model's entity vocab can't be scored → returns `None`. This is exactly why the contract made `kge_score` nullable.
- **Raw RotatE scores are unbounded** (negative distances), so they can't go straight into the `0.6·kge + …` linear combo — B4 min-max-normalizes them *within the candidate pool* first.

And B4 carries the tiering you logged: Tier-2 ADME edges (`TRANSPORTER`/`CARRIER`/`SUBSTRATE`/`ENZYME`) get specificity-penalized rather than excluded, and every path gets an `edge_tier` label for B5.
````

The commands are App. D15. Its closing part:

````text
## What to read in the output, and the decisions baked in

- **`support` is now distinct *targets*, not raw path count.** This directly fixes the FOSTAMATINIB inflation I flagged: its 10 paths through 10 kinases now count as up to 5 (capped), but 10 paths through 3 genes would count as 3. That's the "independent evidence" the how-to means, made concrete.
- **The SLCO2B1/ADME paths get pushed down two ways.** Their Tier-2 predicates (`TRANSPORTER`/`ENZYME`/etc.) are penalized 0.5× in specificity, *and* those transporter genes are common (low inverse-frequency specificity). A drug whose only evidence is an ADME path will now score below one with a real `TARGET`/`INHIBITOR` path — exactly the reordering you wanted.
- **`kge_score` in the output is the RAW RotatE score** (unbounded, higher = more plausible) — that's what goes in the contract, nullable. The *normalized* version (min-max within this pool) is what actually drives the composite `score`; it's kept internally as `_kge_norm`. Don't be alarmed that raw `kge` values look like small/negative numbers — that's RotatE, and only their relative order matters.
- **Split-consistency is on you.** `--split disease_cold` scores with the disease_cold model, which held out disease_cold test indications. If you later run B7 recall on a *different* split, pass that split — mismatching them leaks test signal into ranking. The default is `disease_cold` (your headline); make it explicit in eval.

## Two caveats worth internalizing before B7

- **KGE discrimination is weak on this data** (Phase D D5(b): every AUROC CI includes 0.5). So don't expect the `0.6·kge` term to be a strong signal here — on `disease_cold` especially, the graph signals (support, specificity) may carry more real information than the KGE. If B7 shows KGE hurting, the weights in `b4_config.json` are the knob; you might even drop `W_KGE` toward 0 for the cold splits. That's a B7-driven decision, not a now decision.
- **This ranks the ~233 *path-having* candidates, not all 1,565.** B4 orders what B3 retrieved. A reachable whitelist drug with a valid indication but *no mechanism path* won't appear here — which is correct for a Graph-RAG evidence-first system, but means B4's recall ceiling is B3's recall ceiling (the B7 point from the how-to). Measure retrieval recall first (B7), before blaming the ranker.

B4 is done: 233 → top-20, scored reproducibly, ADME demoted, support de-inflated. Next is **B5** — serialize each kept path into the frozen contract (`path_id`, `triples`, `nl_evidence`, and `sources` joined back from `canon_edges`, since Neo4j doesn't carry provenance). Paste the `b4_rank.py` output and I'll sanity-check the reordering before we serialize.
````

### E15 — Reading of the first ranking; edge counts through APOC (turn 81)

Whole. The command it gives was not the one that ran (App. D16).

````text
The pipeline works end-to-end — 20/20 KGE-scored, indication relation resolved, tiers labeled, support de-inflated. But there's **one real bug that's silently distorting the whole ranking**, and it's flagged right at the top of the output.

**`WARN: no census_counts in b3_rel_types.json` — specificity is neutral (0.5) for every Tier-1 edge.** Look at the `spec` column: it's *only ever* 0.500 (tier1) or 0.375 (tier2 = 0.5 × 0.75… actually 0.5×0.75 length? no — 0.375 = 0.5 × 0.75 from the tier penalty on a 1-hop-dominant path). The inverse-frequency signal never loaded, so specificity collapsed to a two-value flag: "has an ADME edge or not." That means the whole `W_SPEC` term is doing almost nothing, and the ranking is currently **~86% normalized-KGE + a bit of support** — the specificity discrimination you designed is absent.

Why: my B3 discovery script only populated `census_counts` if `data/a3_type_table.parquet` existed at that exact path. It didn't, so counts are empty. The fix is to backfill counts — and you don't need the parquet; the graph itself has them via `apoc.meta.stats()`:

```bash
python - <<'PY'
import json, os
from neo4j import GraphDatabase
p = "data/retrieval/b3_rel_types.json"
rt = json.load(open(p))
drv = GraphDatabase.driver(os.environ["NEO4J_URI"],
        auth=(os.environ["NEO4J_USER"], os.environ["NEO4J_PASSWORD"]))
with drv.session(database=os.environ["NEO4J_DB"]) as s:
    stats = s.run("CALL apoc.meta.stats() YIELD relTypesCount RETURN relTypesCount").single()["relTypesCount"]
drv.close()
# apoc keys look like "()-[:TYPE]->()"; normalize to bare TYPE
import re
counts = {}
for k, v in stats.items():
    m = re.search(r"\[:`?([^\]`]+)`?\]", k)
    if m: counts[m.group(1)] = v
rt["census_counts"] = counts
json.dump(rt, open(p, "w"), indent=2, default=str)
print("backfilled", len(counts), "type counts; sample:",
      dict(list(sorted(counts.items(), key=lambda x:-x[1]))[:3]))
PY
```

Then clear the cached specificity and re-rank:
```bash
python scripts/b4_rank.py MONDO_0005148 --split disease_cold
```
The `WARN` should be gone, and `spec` should spread across a real range instead of {0.375, 0.5}.

Now, reading the ranking *as-is* (KGE-dominated), two things stand out and both are consistent with Phase D's warnings, not new problems:

- **The KGE scores are nearly flat** — every candidate sits in `-18.5 to -19.7`, a ~1.2 spread that min-max stretches to [0,1]. So the "0.6·kge" term is amplifying noise: Phase D's D5(b) already told us `disease_cold` AUROC ≈ 0.44 with CI spanning 0.5 — the model can't discriminate here. The ranking is essentially KGE-noise-ordered right now, which is exactly why fixing specificity matters: it's the signal that *should* be carrying the cold split.
- **The top of the list is dominated by amino acids and hormones** (glutamic acid, proline, glutamine, estradiol esters) — these are promiscuous "drugs" that target many disease-associated genes weakly. `GLUTAMIC ACID` at #1 with sup=6 is the giveaway: it's not a repurposing candidate, it's a metabolite hitting six diabetes-associated enzymes. Once real specificity loads, these should sink somewhat (their targets are common, low-specificity genes), but they won't vanish — which points to a **B7/writeup** issue, not a B4 bug: the whitelist contains metabolites and hormones that are technically "Launched" but aren't meaningful repurposing candidates.

After you re-run with specificity fixed, the question worth asking is whether to **reconsider W_KGE for the cold splits specifically**. Given the flat, non-discriminative KGE here, a config like `{"W_KGE": 0.3, "W_SUP": 0.4, "W_SPEC": 0.3}` in `data/retrieval/b4_config.json` would let the graph evidence lead — which is defensible precisely because Phase D proved KGE is at chance on `disease_cold`. But that's a **B7-driven** decision: set the weights, then measure recall@K on the holdout and keep what wins. Don't hand-tune it off this one disease.

Re-run with the census backfill and paste it — I want to see whether real specificity pulls the mechanism-bearing drugs (FOSTAMATINIB, the kinase inhibitors) up past the metabolites, which is the whole point of the term.
````

### E16 — Mean or maximum for a path's specificity (turn 89)

The reply without the two calls that changed `b4_rank.py`.

````text
This is a beautiful specificity gradient — and it exposes something important about how the term will now behave, which you should decide on *before* re-ranking rather than discover after.

The spread is ~6 orders of magnitude, `2` (DEGRADER) to `9.7M` (DIS_GEN__ASSOCIATED_WITH). Because specificity is `1 − log(count)` normalized across these, it maps to roughly:
- **`DIS_GEN__ASSOCIATED_WITH` → specificity ≈ 0.0** (it's the most common type, so it gets the *lowest* score)
- **The rare pharmacology verbs (`DEGRADER`, `ACTIVATOR`, `BINDING_AGENT`) → specificity ≈ 1.0**

Here's the catch: **every 2-hop path is `disease =[DIS_GEN__ASSOCIATED_WITH]= gene =[DRG_GEN__something]= drug`.** So the disease→gene edge — which is *mandatory* on every single path — contributes ~0.0 specificity to all of them equally. Since I average edge specificity per path, that near-zero mandatory edge drags every path's mean down and compresses the differences between drugs. The signal you actually care about — *which pharmacology verb the drug uses* — is being diluted by the constant terminus edge.

That's not wrong, exactly, but it's suboptimal: the terminus edge carries no discriminating information (it's on every path), yet it's half the average in a 2-hop path. The discriminating edge is the `DRG_GEN__*` one.

Two ways to handle it, and I'd do the second:

1. **Leave it** — averaging is defensible, and the pharmacology edge still shifts the mean. Simple, but the compression means specificity barely separates a `DEGRADER` drug from a `TARGET` drug.
2. **Weight the discriminating (drug-side) edge more, or take the max instead of the mean.** The cleanest fix: define path specificity as the **specificity of its rarest edge** (`max` over edges, not `mean`). The mandatory common terminus then never hurts a path, and a drug that binds via a rare, specific mechanism (`DEGRADER`, `INHIBITOR`) gets full credit. This matches the intuition "a path is as specific as its most specific link."

Here's that one-line change to `b4_rank.py`:

[replacement in `_path_specificity`: the mean over a path's edges becomes the maximum]

Re-drop `b4_rank.py` at `scripts/` and re-rank:
```bash
python scripts/b4_rank.py MONDO_0005148 --split disease_cold
```

Now the ranking mechanics are actually complete: census counts loaded (31/31), specificity spread across a real 6-order-of-magnitude range, and the `max`-edge rule so a drug's specificity reflects *its* mechanism verb, not the constant disease→gene terminus that sits on every path.

What the specificity gradient means concretely, so you can read the re-rank:
- A drug binding via **`DRG_GEN__DEGRADER`/`ACTIVATOR`/`BINDING_AGENT`** (counts 2–7) gets specificity ≈ 1.0 — these are rare, precise pharmacology.
- **`DRG_GEN__TARGET`** (9,465) is the *most common* drug-side verb, so it gets a low-ish specificity — which is right: "is a target of" is the vaguest pharmacological claim.
- **Tier-2 ADME** (`ENZYME` 4,857, `TRANSPORTER` 2,764, `CARRIER` 711) gets its raw specificity *then* the 0.5× penalty — double-demoted, exactly as intended for SLCO2B1-style paths.

The interesting tension this creates, worth watching: `DRG_GEN__INHIBITOR` (845) is now *more* specific than `DRG_GEN__TARGET` (9,465). That's defensible — "inhibits" is a stronger mechanistic claim than "targets" — but it means a drug annotated with the precise verb will outrank one annotated only with the generic `TARGET` edge, even for the same gene. That's a feature (precise pharmacology wins), but if B7 shows it over-rewarding obscure annotations, the `TIER2`/specificity design is where you'd revisit.

Paste the re-rank. The specific question: do the kinase inhibitors and precise-mechanism drugs now climb over `GLUTAMIC ACID`/`PROLINE`/`GLUTAMINE`? If the metabolites *still* top the list, that's the KGE term (0.6 weight) overriding specificity — and the answer is the `b4_config.json` reweighting I mentioned, justified by Phase D's proof that KGE is at chance on `disease_cold`. That would be the last B4 decision before B5.
````

### E17 — The reasoning for re-weighting (turn 91)

The reply without its tool call. The file it wrote is App. A8.

````text
The `max` change did what it should — specificity now spreads `0.247–0.689` instead of `0.123–0.344`, and precise-mechanism drugs moved: PROPOXYCAINE 9→6, TETRACAINE 13→11, TOPIRAMATE onto the board at 20, all at spec=0.689 (they bind via a rare, specific verb). ESTRADIOL CYPIONATE dropped off. So the term is now discriminating correctly.

**But the headline hasn't changed, and that's the real finding: GLUTAMIC ACID is still #1, the metabolites and hormones still dominate.** Specificity moved things by tenths of a rank because it's weighted 0.1 and the KGE term (0.6) is pinning the order. Look at the arithmetic: every `kge` is `-18.5` to `-19.7`, min-max-stretched to [0,1], so a 1.2-unit spread of *pure noise* (Phase D: `disease_cold` AUROC 0.44, CI spanning 0.5) is contributing 0.6 of the score. GLUTAMIC ACID wins on `sup=6` + a middling KGE, not on any mechanistic merit. **The 0.6·KGE weight is laundering noise into the top of your ranking.**

This is the decision point I flagged, and the data now forces it. Reweight so graph evidence leads on the cold split — justified not by taste but by Phase D having *proven* KGE is at chance here:

[file `b4_config.json` written]

Place at `data/retrieval/b4_config.json` and re-rank:
```bash
python scripts/b4_rank.py MONDO_0005148 --split disease_cold
```

Now support (0.4) + specificity (0.4) lead, KGE (0.2) is a tiebreak. Prediction: FOSTAMATINIB (sup=10, capped to 5, real kinase mechanism) should climb toward the top, the spec=0.689 precise-binders (PROPOXYCAINE/TETRACAINE/TOPIRAMATE/LAMOTRIGINE) should rise, and single-path metabolites like PROLINE should sink. GLUTAMIC ACID (sup=6) will stay respectable on support alone — which is honest, since 6 independent diabetes-gene targets *is* evidence, even if it's a metabolite.

Three things to be clear-eyed about, though — this reweight is a genuine improvement but also exposes the project's real constraints:

- **This must be validated by B7, not by eyeballing MONDO_0005148.** I picked 0.2/0.4/0.4 because Phase D proved KGE is at chance on `disease_cold` — that's principled. But the exact split is a hyperparameter, and tuning it on one disease you happen to be staring at is how you overfit. Set it, then measure recall@K on the holdout; if 0.3/0.4/0.3 or 0.1/0.45/0.45 does better, take that. The config exists precisely so this is a one-line change.
- **The weights are per-split by rights.** `random` and `drug_cold` had KGE AUROC 0.44 and 0.54 — also near chance, but `random` at least isn't zero-shot. You may end up wanting different weights per split (the config's `DEFAULT_SPLIT` is a reminder these travel together). For B7, run each split with its own justified weights.
- **The metabolite/hormone problem is upstream of B4 and no weighting fixes it.** GLUTAMIC ACID, PROLINE, GLUTAMINE, the estradiol esters — these are "Launched" whitelist entries that aren't meaningful repurposing candidates. They have genuine mechanism paths (they *do* bind diabetes-associated enzymes), so B4 can't reject them on evidence. This is a **whitelist-curation / writeup** point: your candidate universe includes amino acids and hormone formulations, and the honest framing is that raw top-K will surface them. Note it for B7 interpretation and the report — it's the candidate-set analog of the circularity caveat.

Paste the reweighted run. If the mechanism drugs now lead and the ordering looks defensible, **B4 is done** — freeze these weights as the provisional default (pending B7), record the specificity `max`-rule and the census-backfill path fix in your status doc, and we move to B5: serializing each kept path into the frozen contract with `path_id`/`triples`/`nl_evidence` and `sources` joined from `canon_edges`.
````

### E18 — Reading of the re-weighted ranking; B4 closed (turn 93)

Whole.

````text
That's a materially better ranking — the reweight worked. The evidence:

- **Tier-2 ADME collapsed out of the top.** Only METHOTREXATE (#13) remains, down from *nine* Tier-2 entries in the top-20 before. The estradiol esters, cefotaxime, alprostadil, silybin — all the transporter/enzyme-path drugs — are gone. That's exactly the SLCO2B1 noise you set out to suppress.
- **FOSTAMATINIB climbed 4→2** on genuine target diversity (10 paths, capped support + real kinase mechanism), and a coherent cluster of **specific-binder anticonvulsants** surfaced: lamotrigine, topiramate, carbamazepine, oxcarbazepine, phenytoin, all spec=0.689. These share mechanism (ion-channel/neuronal targets that overlap diabetic-neuropathy genes) — that's a *real* mechanistic signal the metabolite-heavy ranking was burying.
- **PAZOPANIB (#15)** appearing is a good sign — a kinase inhibitor with a legitimate repurposing literature in metabolic disease. The old ranking never surfaced it.

GLUTAMIC ACID holding #1 is honest and I'd leave it: sup=6 means six independent diabetes-associated targets, which genuinely *is* the strongest graph evidence in the pool. It's a metabolite, not a serious candidate — but that's the whitelist-curation problem, not a ranking bug. B4 can't reject a drug that truly has the most evidence; flagging metabolites is a job for the whitelist or the agent's judgment (Phase C), and for the writeup caveat.

**B4 is done.** Freeze it. Two things to record before B5:

1. **Log the frozen B4 decisions** in your Phase B status doc: `max`-edge specificity (rarest edge, so the mandatory common terminus doesn't dilute); census-count backfill from `data/manifest/a3_type_table.parquet` (the path fix — note it as an erratum against my B3 discovery script, which looked under `data/`); provisional weights `0.2/0.4/0.4` for `disease_cold`, **explicitly pending B7**; Tier-2 ADME penalty 0.5×; support = distinct-intermediate independence, capped at 5.
2. **The two standing caveats for the writeup:** KGE is at-chance on the cold splits (so it's a 0.2 tiebreak, not a driver), and the whitelist contains metabolites/hormones that raw top-K will surface. Both are honest limitations, not defects.

One structural reminder as you move on: these weights are validated on *one disease by eye*. B7 is what actually decides them — recall@K on the frozen holdout, per split, possibly with different weights per split. Don't let the nice-looking MONDO_0005148 list convince you they're final.

Ready for **B5** — serialize each of the (now ≤3) kept paths per candidate into the frozen contract: deterministic `path_id`, oriented `triples` (using B3's `rel_starts` to orient along the path), `nl_evidence`, and `sources` joined back from `canon_edges` (Neo4j carries no provenance, D15). That's the last builder before B6 packages the three tools and B7 measures recall. Want to start it?
````

### E19 — B5: three things that shape it; what to check (turn 95)

The reply without its tool calls and the script. Its opening:

````text
B5 is the last builder: turn each of B4's kept paths into the frozen contract's per-path object — deterministic `path_id`, ordered `triples`, readable `nl_evidence`, and `sources` — then assemble the full v1.0 contract from B2 (link) + B4 (rank) + serialization. Three things from the earlier work shape it:

- **`sources` can't come from Neo4j** (D15 — the store carries no provenance). B5 joins back to `canon_edges/<LABEL>.parquet`, where `sources_direct` lives. That's the one non-obvious data dependency.
- **`path_id` must be byte-for-byte reproducible by Phase C's verifier.** So the hash recipe lives in one shared function both B5 and the verifier import — not two copies that could drift.
- **RELATION in `triples` is the composite type** (`DRG_GEN__TARGET`), per the frozen contract semantics — verifier-grade and unambiguous. `nl_evidence` uses the readable bare relation separately.
````

The commands are App. D17; the wording table is App. A10. Its closing part:

````text
## What to check in the first run

- **`sources` is populated, not empty.** This is the real test of the `canon_edges` join. If every path shows `sources=[]`, the join isn't matching — most likely the `sources_direct` column name or the label→filename mapping. Spot-check one:
  [the two commands of the spot-check]
  You want `from, to, relation, sources_direct` among the columns. If the sources column is named differently in your build, tell me and it's a one-line change.
- **`nl_evidence` reads correctly in disease-first order**, e.g. *"type 2 diabetes mellitus is associated with MAP2K5; MAP2K5 is a target of FOSTAMATINIB."* The passive voice on the drug edge ("is a target of") is deliberate — the triple is stored gene→drug but the semantic is drug-targets-gene.
- **The built-in `_assert_shape` passed** (no traceback) — it validates every field against the frozen contract *and* re-derives each `path_id` from its triples to confirm reproducibility. That last check is your guarantee the Phase C verifier will agree.

## The two things that make this contract-correct

- **`compute_path_id` is the single source of truth.** Phase C's faithfulness verifier must do `from b5_serialize import compute_path_id` (or copy the exact recipe: sha1 of compact canonical JSON, first 10 hex) — never reimplement it. I demonstrated it's stable above (`p_70a5e04253` every run). If the two derivations ever diverge, every path looks fabricated to the verifier.
- **Verifier matches undirected.** The triples are path-oriented (disease→drug), but existence checks against the graph must be undirected, because your 13 undirected labels are stored single-orientation (D16). A directed verifier would false-reject legitimately-stored-reversed edges. That's documented at the top of the file so whoever builds the Phase C verifier gets it right.

## One performance note for B7

`build_sources_map` scans the referenced `canon_edges` files (`DIS-GEN` is 9.7M rows) once per `build_contract` call. For a single disease that's fine; for B7 looping over the whole holdout it'll re-scan per disease. If B7 gets slow, the fix is to hoist the sources join to operate on all diseases' triples in one pass — but don't pre-optimize; measure B7 first.

Paste the run. If `sources` populates and `_assert_shape` is silent, **B5 is done** and you have a complete, contract-valid retrieval output — which means B6 is now trivial (package `link_entity`, `retrieve_candidates`=`build_contract`, `score_pair` as the three importable tools) and B7 can finally measure recall@K, the number that ceilings the whole system.
````

### E20 — B6 and B7: what they are; how to read what comes back (turn 103)

The reply without its tool calls and the scripts. Its opening:

````text
Both, then — B6 packages what you've built into three importable tools; B7 measures the number that ceilings the whole system. They pair because B7 *calls* the packaged tool.

## B6 — Package the three tools

**Definition:** wrap `link_entity`, `retrieve_candidates` (= the full contract from B5), and `score_pair` as deterministic, cached, logged functions Phase C imports. The how-to's watch-out is the whole point here: keep them pure (same input → same output) and log every call, because the agent's reliability and your eval harness both depend on it.

## B7 — Retrieval-only recall@K (the ceiling)

**Definition:** measure the retriever *alone*, before any LLM, so retrieval quality and reasoning quality stay separate. For each held-out positive `(drug, disease)`, check whether the true drug surfaces. This number ceilings the whole system — if the retriever can't surface the true drug, no reasoning recovers it.

Two Phase A/D facts force the metric structure: the retriever only returns **whitelist** drugs (1,565 reachable), so a held-out true drug outside the whitelist is an automatic miss by design (D-D14: ~84% of graph-independent positives are outside it) — that's a **coverage ceiling**, not a model failure. And I report **pool recall** (found at any rank) separately from **recall@K** (found in top-K), because the gap tells you whether misses are retrieval failures or ranking failures — the Phase D D8 taxonomy.
````

The commands are App. D18; the metric definitions are App. A11. Its closing part:

````text
## How to read what comes back

The output is a small table, and the *shape* of it tells you where you stand:

- **`coverage_ceiling` first — it caps everything.** If it's ~0.15 (per D-D14's ~84%-outside-whitelist finding), then raw `recall@K all` can't exceed ~0.15 no matter how good retrieval is, because most true drugs aren't Launched-whitelist candidates. This isn't failure — it's the deployment reality of a fixed shortlist, and it's why the **`reachable` column is the honest retrieval-quality number.** Report both, lead with reachable.
- **`pool_recall_reachable` is the retriever's real ceiling.** Of the true drugs that *could* be surfaced, how many did B3's metapath actually find (at any rank)? If this is high (say >0.7) but `recall@K reachable` is much lower, your misses are **ranking** failures — B4's weights are the lever, and this is the empirical signal that finally validates or overturns the `0.2/0.4/0.4` I set by eye. If `pool_recall_reachable` itself is low, misses are **retrieval** failures — the fix is metapath/hub/`limit` (B3), *not* the LLM and not the ranker.
- **`diseases_with_zero_candidates`** — if this fires, some held-out diseases returned nothing (not in graph, over-pruned, or `limit` truncation). Each one zeros all its positives; worth chasing before trusting the aggregate.

## Two things to do with the results

1. **Run all three splits**, not just disease_cold: `--split random`, `--split drug_cold`. Each with its own model (B4 loads the matching split), and compare — `random` should be easiest, `disease_cold` (zero-shot) hardest. Phase D's KGE baseline got Stratum-A Hits@10 of ~0.05/0.0/0.04 across them, so even modest graph-retrieval recall would be a real result.
2. **The Stratum-A cut is the headline** (D-D12): join `b7_<split>_perquery.csv` to `a5_circularity` and recompute recall over only the ~217 graph-independent positives. The overall number is inflated by circular positives whose indication edges were removed anyway. I left this as a documented join rather than baking it in, because the circularity artifact keying is fiddly — but it's the number the writeup should lead with.

Run B7 and paste the table. That result is the moment of truth for Phase B: it tells you whether the metapath retrieval you built actually surfaces true repurposing candidates, and whether the B4 weights need revisiting before Phase C's agent is layered on top. Everything upstream has been building toward this number.
````

### E21 — The half-failed run read as a path explosion in the third hop (turn 111)

Whole. On the sequence of explanations for the time-outs see Part 4, §8.2 (b).

````text
Stop — **don't read those recall numbers as your result. They're an artifact of a broken run.** 30 of 134 diseases (22%) timed out, and the ones that succeeded are dominated by ranking-loss noise (median hit rank 86.5). This isn't "retrieval is poor" — it's "retrieval didn't run for a fifth of the queries, and the timeout is systematic, not a one-off hub."

The tell that this is systematic, not a few genuine hubs: **the failures cluster hard in `EFO_0007xxx`/`EFO_1000xxx`** — that's not random high-degree diseases, that's a *contiguous ID band*, which means a whole ontology region behaves the same way. Combined with 30 failures, this isn't "lower the hub threshold for one explosive disease." Something structural is making 3-hop expansion blow up across a class of diseases.

The most likely structural cause, and it's fixable: **your metapath allows `GEN_GEN__INTERACTS_WITH` as a middle hop, and with `max_level: 3` that means `disease → gene → gene → drug`.** The gene-gene interactome is dense (327,924 edges) and *most* genes below your 3,000 hub cutoff still have hundreds of interactions. A 3-hop walk through the gene-gene layer is the combinatorial explosion the how-to warns about — and it'll hit hardest for diseases with many associated genes, which is exactly a whole EFO region.

Before touching timeouts or hub thresholds, **diagnose which hop is exploding.** Probe one failed disease at 2-hop only:

```bash
# temporarily cap at 2 hops and see if the failures vanish
python -c "import json,pathlib; p=pathlib.Path('data/retrieval/b3_metapath.json'); d=json.load(open(p)); d['max_level']=2; d['timeout_s']=90; json.dump(d,open(p,'w'),indent=2); print('max_level->2, timeout->90')"
python scripts/b3_retrieve.py EFO_0007204 --show 3
```

- **If it returns fast at 2 hops:** confirmed — the 3-hop gene-gene expansion is the culprit. The fix isn't to abandon 3-hop, it's to **not allow `GEN_GEN__INTERACTS_WITH` as an unrestricted middle hop.** Options, cheapest first: (a) keep `max_level: 2` for the MVP — your T2D results showed 2-hop paths dominate anyway, and 2-hop `disease→gene→drug` is the cleanest mechanistic evidence; (b) keep 3-hop but drop the `*_GEN__INTERACTS_WITH` bridges from the metapath, so 3-hop only fires through pathway/process nodes (`PWY_GEN`, far smaller at 46,977) not the dense interactome.

- **If it still times out at 2 hops:** then it's genuinely a hub-degree disease (its `DIS_GEN` degree is enormous), and the fix is B3-side — lower `DEGREE_THRESHOLD`, or add a per-query guard that skips diseases above some association count.

My strong bet is (a)/(b) — the gene-gene layer. And there's a principled reason to prefer 2-hop or pathway-bridged 3-hop beyond just speed: **a `disease→geneA→geneB→drug` path where the drug targets geneB (not the disease-associated geneA) is weak evidence anyway** — it's "the drug hits something that interacts with something associated with the disease," which is exactly the kind of diffuse, low-specificity link you were already penalizing in B4. Cutting it improves *both* tractability and evidence quality.

Once you've diagnosed and fixed the explosion, **re-run B7 clean** — because the current recall numbers are uninterpretable with 22% of queries failed. What I *can* say about the two numbers that aren't corrupted:

- **`coverage_ceiling` 0.647** is real and useful — 507/784 held-out true drugs are in the reachable whitelist. Better than D-D14's ~16% for the graph-independent subset because this is *all* positives (mostly circular ones whose drugs are Launched). That 0.647 is the honest cap on raw recall for this split.
- **The `EFO_0007xxx` cluster is worth a glance for a data reason too:** that band may be a specific disease subtype family (the EFO 0007xxx range is often experimental-factor/measurement-adjacent terms). If several are barely-diseases with pathological gene-association counts, that's also a candidate-quality note for the writeup — but tractability first.

Re-run the 2-hop probe on `EFO_0007204` and paste it. That single result tells us whether this is a metapath-depth fix (likely, easy) or a hub fix (less likely, also easy), and then B7 gives you a *real* number instead of a half-failed one.
````

### E22 — Three options for the depth of the metapath (turn 113)

The reply without its tool call and the heredoc. The heredoc's content is App. A9.

````text
Diagnosed — it's the 3-hop gene-gene explosion, exactly as suspected. `EFO_0007204` (chickenpox) returns 83 candidates in a snap at 2 hops; at 3 hops it was hanging in the dense `GEN_GEN__INTERACTS_WITH` interactome. Confirmed structural, not a one-off hub.

Now decide the metapath depth deliberately — this is a real design choice, not just a speed patch. Three options:

1. **`max_level: 2`, keep all 31 types** (what you just tested). Clean, fast, and your T2D + chickenpox results show 2-hop `disease→gene→drug` is the dominant, highest-quality evidence anyway. Loses drugs whose target isn't *directly* disease-associated but is one interaction away.
2. **`max_level: 3`, but drop the `*_GEN__INTERACTS_WITH` bridges** — so 3-hop only fires through the sparse pathway/process layer (`PWY_GEN` 46,977, not `GEN_GEN` 327,924). Recovers pathway-mediated evidence without the interactome blowup.
3. **`max_level: 3` with everything** — what exploded. Off the table.

I'd go **option 2** — it's the best evidence/tractability trade, and it aligns with the B4 logic: a `disease→geneA→pathway→drug` path is interpretable mechanism, whereas `disease→geneA→geneB→drug` through the dense interactome is the diffuse "hits something that interacts with something associated" link you're already penalizing. But option 1 is the defensible MVP if you want to ship the number today and add pathway-bridging later.

Here's option 2 — remove the four `*_GEN__INTERACTS_WITH` bridges that feed the explosion, keep `PWY_GEN` and the pathway route, restore `max_level: 3`:

[sandbox draft of the option-2 file]

But there's a subtlety you need to check before committing to option 2 — **removing the gene-gene bridges only helps if the explosion was actually the interactome and not `DIS_GEN` fan-out itself.** Chickenpox worked at 2-hop, but that doesn't prove 3-hop-via-pathway is safe: a disease with thousands of `DIS_GEN` associations could still explode at 3 hops even through the sparser `PWY_GEN` layer. So test option 2 on a *failed* disease at 3 hops before trusting it globally:

[heredoc writing the option-2 file to data/retrieval/b3_metapath.json]

```bash
# time a formerly-failing disease at 3 hops with pathway-only bridging:
time python scripts/b3_retrieve.py MONDO_0001024 --show 2
```

Two outcomes:

- **Finishes in a few seconds:** option 2 holds — 3-hop via pathway is tractable. Re-run the full B7. You now get 3-hop recovery *and* no timeouts.
- **Still slow/times out on some disease:** the `DIS_GEN` fan-out itself is the problem for that disease, independent of the bridge. Then fall back to **option 1** (`max_level: 2`) for the MVP — set it, and you're guaranteed tractable since chickenpox's 2-hop was instant. You lose pathway-mediated 3-hop evidence, but you get a clean, complete B7 number *today*, which is what matters for validating the pipeline.

I'd test option 2 on one or two failed diseases; if any still hangs, don't fight it — drop to `max_level: 2` for this B7 pass and note "3-hop pathway bridging deferred pending per-hop restriction" as an open item. The point of B7 right now is a **clean, zero-failure recall number** to validate that the metapath surfaces true drugs at all; you can always add depth later once the harness is proven.

Once you get a run with **`diseases_retrieval_failed: 0`**, *that's* the interpretable result — paste it and we'll finally read the real recall@K and whether the B4 weights need revisiting. The current 0.15/0.24 numbers are void; ignore them.

One more thing to note regardless of option: even the *successful* diseases showed **median hit rank 86.5** — true drugs are being found but ranked deep. That's a ranking-loss signal (pool_recall 0.24 vs recall@20 0.026), and once B7 runs clean it's the strongest evidence yet that the B4 weights need retuning on holdout — likely pushing support/specificity even higher relative to the at-chance KGE. But get the clean run first; everything downstream depends on that number being real.
````

### E23 — Back to two hops (turn 115)

Whole.

````text
That settles it — **option 2 doesn't fix it.** `MONDO_0001024` still times out at 90s even with the gene-gene bridges removed (27 types, pathway-only 3-hop). So the explosion isn't the interactome — it's the **`DIS_GEN` fan-out itself**: this disease has so many associated genes that even a pathway-bridged 3-hop combinatorially explodes. Removing bridges was the right hypothesis to test, but the data rejected it.

**Fall back to option 1 — `max_level: 2` — for this B7 pass.** Chickenpox's 2-hop was instant; 2-hop can't explode the way 3-hop does because it's just `disease → gene → drug` with no intermediate fan-out layer. Set it and move on:

```bash
python -c "import json,pathlib; p=pathlib.Path('data/retrieval/b3_metapath.json'); d=json.load(open(p)); d['max_level']=2; json.dump(d,open(p,'w'),indent=2); print('max_level -> 2')"

# confirm the worst offender now completes fast:
time python scripts/b3_retrieve.py MONDO_0001024 --show 2
```

If that returns in seconds (it should), run the clean B7:
```bash
python scripts/b7_eval.py --split disease_cold
```

You want **`diseases_retrieval_failed: 0`** this time. That's the run that produces a real number.

Two things to be clear about:

**This is a principled MVP choice, not a retreat.** Your own results keep showing 2-hop `disease→gene→drug` is the dominant, highest-quality, most interpretable evidence — it's the direct "drug targets a disease-associated gene" story. 3-hop was always the marginal recall booster, and it turns out it's not tractable on this graph without more machinery than an MVP warrants. Ship 2-hop, get the number, note 3-hop as deferred.

**But log the real open item honestly:** 3-hop retrieval on high-`DIS_GEN`-degree diseases requires a proper fix — the clean ones are (a) `apoc.path.expandConfig` with `bfs:true` + a much lower `limit` per level, (b) a per-query guard that measures the disease's `DIS_GEN` degree and drops to 2-hop only for the dense ones, or (c) pre-computing/caching mechanism subgraphs. That's real Phase-B-hardening work, out of scope for getting the MVP recall number today. Record it as `[U]` in the status doc.

One diagnostic worth capturing for that future work — *how many* diseases are pathologically dense, since that's the size of the problem:
```bash
# after B7 runs clean, or standalone — count high-association diseases in the holdout
python - <<'PY'
import os
from neo4j import GraphDatabase
drv = GraphDatabase.driver(os.environ["NEO4J_URI"], auth=(os.environ["NEO4J_USER"], os.environ["NEO4J_PASSWORD"]))
with drv.session(database=os.environ["NEO4J_DB"]) as s:
    q = """MATCH (d:DIS) WITH d, COUNT{ (d)-[:`DIS_GEN__ASSOCIATED_WITH`]-() } AS deg
           WHERE deg > 500 RETURN count(d) AS n_dense, max(deg) AS max_deg"""
    print(s.run(q).single().data())
drv.close()
PY
```
That tells you whether the 30 failures are a fringe (a handful of hyper-connected diseases) or a broad class — which determines whether option (b), the per-query 2-hop fallback, is even worth building later.

Get the clean 2-hop B7 first, though. Everything hinges on that `diseases_retrieval_failed: 0` run — paste it and we finally read a real recall number.
````
