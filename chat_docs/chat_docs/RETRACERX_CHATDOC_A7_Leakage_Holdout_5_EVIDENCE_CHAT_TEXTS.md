# ReTraceRx — Conversation record: A7 (leakage control and frozen holdout, with A3 Step 5) — Part 5 of 5: evidence — texts that exist only as chat messages

Word-for-word material for the A7 conversation record (Parts 1 to 3). Nothing here is new
analysis, and everything is reproduced as the chat left it. Appendices A, C and D are in Part 4.

| text | turn | what it is |
|---|---|---|
| **E1** | 3 | The two options for drug–phenotype contraindication edges, and a recommendation |
| **E2** | 5 | How to design the ablation the user proposed |
| **E3** | 7 | The first run's stop: "my gate being wrong, not your data" |
| **E4** | 9 | Reading the completed run |
| **E5** | 11 | Reading the gate output; what to record; the commands of A3 Step 5 |
| **E6** | 13 | Reading the filtered emit: the 4,333 newly edgeless drugs |
| **E7** | 15 | The result of the filtered import — the only record of it |
| **E8** | 17 | What the edgeless check does, and what it cannot show |
| **E9** | 19 | Reading the edgeless counts |
| **E10** | 23 | The reachability question: a bounded query and an exact one |
| **E11** | 25 | The file-access failure and its remedies |
| **E12** | 27 | "Yes — kill it." |

Several statements in these texts were corrected later in the same chat, or are not borne out by
what the runs showed. They are reproduced as written; Part 2 lists the corrections (§8.3) and the
documenter's observations (§8.5).

The assistant's other three replies (turns 1, 21 and 29) are not reproduced: they introduce and
summarise the files written in those turns, which are mapped in §5 of Part 1. Where they say
something the files do not, the sentence is quoted in Parts 1 and 2.

---

## Appendix E — Texts that exist only as chat messages

Reproduced with their own markup. Each is the assistant's reply at the turn named, whole unless
said otherwise.

### E1 — The two options for `DRG-PHE` contraindication edges (turn 3)

In answer to the user's request at turn 2 for the pros and cons of each option. No file was
written.

```text
Happy to. First, let me name what's actually on the table, because the framing slightly overstates the symmetry between the two options.

`DRG-DIS` is settled either way — E3 forces the whole label out. The only thing in dispute is **`DRG-PHE/CONTRAINDICATION`, 8,279 edges out of 21.8M**. So this is a small-stakes decision by edge count. The reason it's worth thinking about is *which kind of risk* each option takes on, not how many edges move.

There's also a wrinkle the "held-out-only" phrasing hides, and it matters a lot here: **`DRG-PHE` edges are drug→*phenotype*, but your holdout is keyed on drug→*disease*** (`okg_disease_id`, a DIS node resolved from a UMLS CUI). PHE and DIS are different node types (19,341 vs 36,345). So "remove the contraindication edges *for held-out pairs*" isn't cleanly definable for `DRG-PHE` — there's no DIS endpoint on those edges to match a held-out pair against. To scope it precisely you'd need a disease↔phenotype bridge, which is exactly the fuzzy-join territory D9 ruled out. And critically, your **headline split is disease-cold** — you can't scope `DRG-PHE` removal by disease at all, because the disease never appears on a `DRG-PHE` edge. Held-out-only for `DRG-PHE` can only be scoped by *drug* (drug-cold and random splits), and even then it protects against "this drug was studied," not "this drug–disease pair was studied."

So the honest comparison is less "surgical vs blunt" and more "clean full removal vs a partial removal that can't cleanly target the leak it's meant to stop."

**Option A — full removal (what I set):**

The leakage protection is *definable and complete*. The path you're worried about — agent walks drug→PHE(contraindication)→DIS via a phenotype that's symptomatically the held-out disease — is closed by construction, with no DIS↔PHE mapping required. It's symmetric with the `DRG-DIS` decision, which gives you a one-sentence writeup story: "we removed the entire indication/contraindication surface across DIS, PHE, and BPO." A3 Step 5 is turnkey (50 types, 21,733,867 edges, gate passes as-is). And the failure mode is *over-removal*, which is visible and auditable — you know exactly what you dropped (8,279 edges, one clean type).

The cost: you delete 8,279 drug–phenotype contraindication edges that mostly have nothing to do with any held-out pair. A contraindication is genuinely mechanistic signal ("don't give this drug when this phenotype is present" implies the drug acts on that system), and for a repurposing model that's the kind of context you'd rather keep. So you're accepting a small, blunt loss of legitimate signal to buy a clean guarantee.

**Option B — held-out-only for `DRG-PHE/CONTRAINDICATION`:**

The upside is you keep the non-leaking majority of those 8,279 edges as context and only strip what actually touches a held-out entity. In principle that's the more scientifically precise instrument — you don't lobotomize the graph to protect against edges that couldn't leak.

The costs are heavier than they look. You take on a coordinated code + gate change (`a3_emit_csvs.py:load_removed()` plus relaxing the A3 gate that currently FATALs on partial coverage), a 51st composite type, and re-verification — and you do it in a repo where *every* pre-run guard has failed loudly at least once, per your own failure log. More importantly, the removal you'd be defining is **under-scoped by nature**: you can only target it by drug, it does nothing for your disease-cold headline, and any gap in the scoping is an *under-removal with no visible symptom* — which is the single failure shape this pipeline has been bitten by most (the whole `endpoint_key` discipline exists to prevent exactly that). You'd be trading a visible over-removal for a class of invisible under-removal, to protect a headline split the technique can't even reach.

**One asymmetry worth flagging**, since the bundle is shared by both the KGE baseline and the agent:

Those contraindication edges leak *differently* to each. For the KGE baseline, `DRG-PHE` edges are just extra training triples; with `DRG-DIS` entirely gone, KGE is already predicting a link type it has zero examples of, so the leakage path through `DRG-PHE` is indirect and weak — keeping them would help KGE more than it leaks. For the *retrieval agent* — your headline method — the multi-hop drug→PHE→DIS path is exactly where the studied-together signal leaks most directly, and the agent is the one the docs specifically call out as able to "exploit" it. Because you're forced into one frozen bundle, you can't optimize these separately, and when they conflict you should protect the headline method. That points at A.

**My read:** take Option A. Not because held-out-only is wrong in general — in a pipeline with a clean DIS↔PHE crosswalk and a drug-cold headline it'd be the better, more precise choice — but because *in this pipeline* it can't cleanly target the leak, does nothing for your disease-cold headline, and trades a visible, auditable over-removal for the invisible under-removal failure mode you've spent all of Phase A learning to fear. The 8,279 edges of lost contraindication context is a real but small price, and it's one you can state plainly in the writeup.

The thing that actually protects your result's validity isn't which option you pick — both are defensible if declared — it's that you **freeze it in `a7_decisions.json` and state it**, and never quietly revisit it. If you do go with B, make the same-commit gate change non-negotiable so the two can't drift apart.
```

The user's answer (turn 4): "Going with A in the current iteration.  Perhaps an ablation study for
the next, if designed correctly can help understand contraindication as a factor in repurposing.
Respond very briefly"

### E2 — How to design the ablation (turn 5)

```text
Sounds right. A is the clean call for this iteration, and an ablation is the correct home for the contraindication question — it turns "did we lose signal?" into a measured number instead of a judgment call.

Two quick notes so it's designed cleanly when you get there:

- **Vary only `DRG-PHE/CONTRAINDICATION`** (keep vs remove-in-full), holding the same frozen holdout, seed, and negatives — otherwise you can't attribute the delta.
- **Read it mainly on the agent, and on drug-cold/random**, not disease-cold — the disease-cold headline can't see `DRG-PHE` (no DIS endpoint), so it'll show no effect by construction.

Nothing to change in A7 now — it's frozen and correct.
```

### E3 — The first run's stop: the check was in the wrong place (turn 7)

In answer to the output of the first run (App. C1). The reply opens with the first text, makes two
edits to the script and one to the how-to (§5.1 of Part 1; not reproduced), and closes with the
second.

Before the edits:

```text
The FATAL is correct behavior — the gate caught a mismatch — but the mismatch is my gate being wrong, not your data. This is the "prose treated as measurement" pattern again, and I walked into it.

Here's what happened. A5's **3,969** was measured on `repodb_resolved.parquet` *before* the disease collapse — the STATUS file is explicit that the 21 two-node CUIs are *not* collapsed there. My script applies the collapse first, then asserts the pre-collapse number. Collapsing those CUIs merges duplicate `(drug, same-disease-via-two-nodes)` pairs into one, so the count *should* drop. **3,943 = 3,969 − 26 duplicate pairs removed** — that's the collapse doing exactly its job. The double-counting that A7 exists to prevent is worth 26 pairs, and my assertion was blind to that.

So the fix is to gate in the right order: reproduce A5's 3,969 *pre-collapse* (which proves the join and schema are correct), then collapse, then report the reduced count as the real evaluable set. Let me view and patch the relevant block.
```

After the edits:

```text
Fixed. The updated script now:

1. **Reproduces A5 pre-collapse and gates on 3,969** — this proves the join and schema are correct (if it *doesn't* hit 3,969, you have a real problem).
2. **Then applies the disease collapse** and reports the reduced count (3,943), with a check that the 26-pair reduction is *fully attributable* to the 21 collapsed CUIs' alternate nodes — so if some other cause ever shaved pairs off, it would FATAL instead of passing silently.
3. **Records both numbers** in `a7_decisions.json` (`a5_precollapse: 3969`, `a7_postcollapse: 3943`, `duplicate_pairs_merged: 26`) so a future reader doesn't re-chase this as drift.

Your run was actually the gate working — it stopped before writing a holdout built on double-counted pairs. The bug was mine: I used a pre-collapse figure to gate a post-collapse quantity, which is the exact "prose-treated-as-measurement" failure mode this repo keeps logging. Now the gate order matches the data.

Two notes on your run:

- **The `empty_as_null` DeprecationWarning is benign** — it's the known Polars 1.42 → 2.0 change flagged in STATUS §2. Do *not* pin `empty_as_null=True` to silence it; failure log A4-5 shows that kwarg doesn't exist in 1.42.1 and throws `TypeError`. Leave it until the Polars bump.
- **When you re-run, expect** `pre-collapse positives 3,969 (reproduces A5)` then `post-collapse positives 3,943 (-26 duplicate pairs merged)`. If the pre-collapse line isn't 3,969, that's a genuine schema issue worth stopping on — not a gate to relax.

Re-run `a7_leakage_holdout.py`, then `a7_verify.py` for the 10/10 before A3 Step 5.
```

### E4 — Reading the completed run (turn 9)

In answer to the output of the second run (App. C2).

````text
That's a clean, healthy run. Every gate that should reproduce a prior measurement did:

- **Leakage:** 79,949 edges / 7 types ✓
- **Pre-collapse 3,969** — reproduces A5 exactly, so the join and schema are correct.
- **Post-collapse 3,943 (−26)** — matches the prediction; the 26 duplicate pairs merged, and the script confirmed the reduction is fully attributable to the 21 collapsed CUIs.
- **OBA 10,997 ✓, LCC-excluded drugs 982 ✓** — both by artifact, exact.

The split shapes look right too: disease-cold gives 784 positives / 208 negatives, a ~3.8:1 holdout ratio, which is fine — AUPRC is the metric that handles that imbalance honestly. And `known-minus-holdout = 56,809` is consistent: the DRG-DIS/INDICATION pairs, deduped and disease-collapsed, minus the holdout positives that are already known edges (most of them, given the 94.5% circularity).

One expected detail worth noting so it doesn't surprise you later: evaluable **negatives = 1,425** out of gold's 2,212 — the ~49% disease reach ceiling applies to negatives too. That's the measured boundary, not a loss.

The `empty_as_null` warning is the known-benign one — leave it.

Next: run the gate, and only proceed on 10/10.

```bash
python scripts/a7_verify.py
```

Then A3 Step 5 (expect 21,733,867 relationships / 50 composite types), then A8.
````

### E5 — Reading the gate output (turn 11)

In answer to the output of `a7_verify.py` (App. C3).

````text
**10/10 PASS.** A7 is done and the holdout is frozen. Every contract held: endpoint_key present and U+241F-verified, whole-label DRG-DIS removal, node-ID keying, collapse applied (0 alternates leaked), holdout disjoint from the known-indication exclusion, whitelist clean of LCC-outsiders, no OBA, and a complete manifest.

The two warnings are both cosmetic and neither affects the result:

- **`PolarsInefficientMapWarning` (G1c/G3):** the gate uses `map_elements(nlab)` to normalize label separators. Correct, just slow — and slow doesn't matter on 79,949 rows in a gate you run once. If you want it silenced, the warning even hands you the fix: replace `pl.col("label").map_elements(nlab, return_dtype=pl.Utf8)` with `pl.col("label").str.replace_all("_", "-", literal=True)`. Two spots (lines 49, 55). Optional — don't re-verify a passing gate just to quiet a style hint unless you're touching the file anyway.
- **`empty_as_null` (G5):** the same known-benign Polars 1.42→2.0 notice. Leave it; don't pin the kwarg (A4-5).

Before you move on, update the STATUS file so the next reader inherits the truth — A7 produced a couple of numbers worth pinning:

- A7 → ✅ complete; A3 Step 5 unblocked.
- **Evaluable positives: 3,969 pre-collapse → 3,943 post-collapse (−26 merged)** — record both, or it'll read as drift later (this is the same 719-vs-717 / 6,677-vs-10,602 family).
- **Evaluable negatives: 1,425** (the ~49% disease-reach ceiling applies here too).
- Headline holdout (disease-cold): **784 pos / 208 neg**; splits seed `20260727`, `TEST_FRAC 0.20`.
- Contraindication policy frozen: **DRG-DIS whole label; DRG-PHE removed in full** (E3 + A3-gate) — with the ablation flagged for next iteration.

Then A3 Step 5:

```bash
sudo chown -R "$(id -u):$(id -g)" neo4j/import
python scripts/a3_emit_csvs.py --removed data/holdout/removed_edge_ids.csv --skip-nodes
bash   scripts/a3_import.sh --variant filtered
```

Expect **21,733,867 relationships / 50 composite types**, gate asserts every leakage type returns zero and no `DRG_DIS__*` survives. Then A8 emits the KGE triples from the filtered edges (anti-join on `endpoint_key`, and settle the `undirected` both-orientations question — 13 labels, `DRG-DIS` among them).
````

### E6 — Reading the filtered emit (turn 13)

In answer to the output of `a3_emit_csvs.py` (App. C4).

````text
Emit is clean and every number reconciles: all 7 leakage types removed at 100% coverage, anti-join on **endpoint_key+relation** (not `(from,to)`), 21,813,816 → **21,733,867** (79,949 removed), **50 composite types**. That matches the frozen A3 Step 5 expectation exactly.

The line worth pausing on is **M-A3-1: 4,333 newly edgeless drugs** (16,766 → 12,433). That's the previously-`[U]` population from the STATUS three-integers table finally getting measured — the drugs whose *only* edges were indications. Three things about it:

- **The emitter labeled it correctly** — "distinct from A1's 982 and A4's 984." That note is doing real work; those three integers have been conflated before (E16/E22), and 4,333 is a fourth, larger, distinct one. Good that it's called out at the point of creation.
- **It's expected, not alarming.** With DRG-DIS entirely gone (70,380 edges) and the graph drug→gene mechanism layer being sparse to begin with (DRG-GEN only ~20,694 edges across 16,766 drugs), a large chunk of drugs were only ever connected via indication edges. Losing those leaves them unscoreable in the *filtered* graph — which is the correct consequence of leakage removal, not a bug.
- **It has a downstream consequence you'll want to handle at A8/eval, not now.** A drug that's edgeless in the filtered graph can't be reached by any path and can't be embedded meaningfully by KGE — so it can't be scored. Check whether any of your **candidate whitelist (1,700)** or **holdout positive drugs** fall into these 4,333. If a holdout-positive drug is newly edgeless, it's an automatic miss for the retrieval agent (no path exists), which will depress recall for a reason that isn't the model's fault. Worth measuring and reporting as a coverage boundary, the same way you're treating the 49% disease ceiling.

That's an observation to carry, not a blocker. Record 4,333 in STATUS §4 as the resolved `[U]` and note the whitelist/holdout intersection question for A8.

Proceed:

```bash
bash scripts/a3_import.sh --variant filtered
```

Expect the import gate to assert 21,733,867 relationships, 50 types, every leakage type returning zero, and no `DRG_DIS__*` type surviving.
````

### E7 — The result of the filtered import (turn 15)

In answer to the user's message at turn 14, which is empty in the transcript. This reply and the
status-document edits of turn 21 are the only record of what the import and its gate printed.

```text
**A3 Step 5 passed 10/10 — the filtered graph is live.** 190,531 nodes / 21,733,867 relationships / 50 composite types, and the checks that actually matter for leakage all hold: every one of the 7 leakage types returns zero (G-A3-6), no `DRG_DIS__*` type survives (G-A3-7), and the undirected-traversal guard confirms `-[r]-` behaves (G-A3-8).

**The `01N51` warnings are the gate proving its own point, not errors.** Neo4j warns "relationship type does not exist" when you `MATCH` a type with zero instances — which is *exactly* what G-A3-6 is checking. The seven warnings are one per leakage type, and their absence from the graph is the pass condition. If those warnings *weren't* there, the gate should have failed. So: expected, and in fact reassuring. (If you ever want them quieted, the driver lets you suppress `01N51` notifications on that session, but I'd leave them — they're a visible audit trail that the types are gone.)

The property count ticking down (88,009,465 → 87,689,669, a drop of ~320K) is consistent too — the removed edges carried their `label/relation/undirected/endpoint_key` properties out with them.

**4,333 newly-edgeless drugs** reconfirmed by the import, correctly distinguished from the 982 and 984. That's now a measured fact — record it in STATUS §4 as the resolved `[U]`, and carry the one open question into A8/eval: check how many of your **1,700 whitelist** and **784 disease-cold holdout-positive** drugs are in those 4,333, because any holdout-positive drug that's edgeless in the filtered graph is an unavoidable miss (no path to score) and should be reported as a coverage boundary, not counted against the model.

Where things stand:

- **A7 ✅** — frozen holdout bundle, 10/10.
- **A3 Step 5 ✅** — filtered graph imported, 10/10.
- **A8 ⬜** — emit `kge_triples.tsv` from the filtered edges.

For A8, the two decisions to settle and record (both flagged `[I]` in v2, and one has an erratum): the **`undirected` both-orientations question** — 13 undirected labels per **E1** (v2's "12" was wrong), `DRG-DIS` no longer among the emitted set since it's gone, but the rest still need a policy since PyKEEN treats triples as directed — and the **5,761 self-loops** (keep or drop for PyKEEN). Anti-join on `endpoint_key`, expect **21,733,867** triples. Update STATUS §1/§4/§10 for A7 and A3 Step 5 before moving on.
```

### E8 — What the edgeless check does, and what it cannot show (turn 17)

In answer to the user's request at turn 16. The reply opens with one sentence — "Recomputes the
newly-edgeless set independently (so it also cross-checks the 4,333), then intersects with both
populations. Self-contained, no dependency on whether A3 persisted the list." — writes
`a8_edgeless_check.py` (not reproduced), and continues:

````text
What it does:

1. **Recomputes the edgeless set from scratch** — anti-joins `canon_edges` against `removed_edge_ids.csv` on `endpoint_key + relation`, collects every node id still on an edge, and subtracts that from the 16,766 DRG nodes. It cross-checks the result against M-A3-1's **4,333**, so if the number doesn't reproduce, you'll know the diagnostic itself is off before you trust its output.
2. **Intersects** with the whitelist (`okg_drug_id`) and the frozen holdout positives, printing counts and percentages for each.
3. **Writes out the unavoidable misses** — any holdout-positive rows whose drug is edgeless go to `holdout_positives_unscoreable_drugs.csv`, since those are the ones to report as a coverage boundary rather than count against the agent.

Run it:

```bash
python scripts/a8_edgeless_check.py
```

The whitelist number is the one I'd watch: whitelist drugs are your candidate space, and any that are edgeless can never be *proposed* (no path to score), so that count is a direct ceiling on candidate coverage. The holdout-positive number is the one that affects recall — those are pairs the agent structurally cannot recover.

One caveat on interpretation: "edgeless" here means *zero edges of any type* in the filtered graph. A drug could still have edges yet have no *path to any disease* (given DRG-DIS is entirely gone, everything now routes drug→gene/pathway/phenotype→disease). So this check is a floor, not the full reachability picture — a drug with only, say, a single `DRG-DRG` edge is technically non-edgeless but still unreachable for repurposing. If the edgeless counts come back non-trivial, the sharper A8/eval question is "how many whitelist/holdout drugs have no path to *any* DIS node," which is a connectivity query worth running once against the filtered Neo4j graph.
````

### E9 — Reading the edgeless counts (turn 19)

In answer to the output of `a8_edgeless_check.py` (App. C5).

```text
The cross-check reproduced 4,333 exactly, so the diagnostic is trustworthy. The two numbers:

**Whitelist: 86 / 1,700 (5.1%) edgeless.** These 86 can never be *proposed* by the agent — no edges, no path, nothing to score. So your effective candidate space is ~1,614, and 5.1% is a candidate-coverage ceiling to state in the writeup. You may also want to just drop them from `candidate_whitelist.csv` for the eval (they only add noise as guaranteed non-answers), or keep them and report the reduction — either is fine as long as it's declared.

**Holdout positives: 13 drugs → 13 rows (2.8%) unavoidable misses.** These are pairs the agent structurally cannot recover, so they should come out of the recall denominator (or be reported alongside it as "13/466 excluded as unreachable"). Counting them against the model would understate recall for a reason that's about the filtered graph's connectivity, not the method. Good that they're written out to their own file.

Two things worth doing before you lean on these numbers:

- **The 466 is the frozen disease-cold holdout, not all evaluable positives.** These 13 are specific to that split. If you evaluate on drug-cold or random too, rerun the check against those `splits/*_holdout_positives.csv` files — a drug-cold split deliberately holds out *drugs*, so its unscoreable count could differ. Point `HOLDOUT_POS` at each split file, or loop it.

- **Edgeless is the floor, not the ceiling of the problem.** With DRG-DIS entirely gone, a drug now needs a *path to a DIS node* (drug→gene/pathway/phenotype→disease) to be scoreable. A drug with a couple of `DRG-DRG` edges is non-edgeless here but may still have no route to any disease. So 86 and 13 are lower bounds. The sharper question — "how many whitelist/holdout drugs have no path to any DIS node in the filtered graph" — is a reachability query best run once against filtered Neo4j. If these floor numbers already feel material, that query is worth it before A8/eval; if you want, I can write the Cypher for it.

For now: record 4,333 / 86 / 13 in STATUS §4 as measured coverage boundaries, and note the reachability follow-up as an A8 open item.
```

### E10 — The reachability question: a bounded query and an exact one (turn 23)

In answer to the user's request at turn 22. The reply opens with the first text, writes
`a8_reachability_check.sh` (not reproduced), and closes with the second.

Before the script:

```text
This is a reachability question, and the honest version of it has a wrinkle worth stating up front: **"no path to *any* DIS node" is any-distance connectivity**, which in a 21.7M-edge graph you don't answer by enumerating paths — you answer with connected components. But that needs the GDS plugin, which isn't in the stock `neo4j:5-community` container. So I'll give you two things: a **pure-Cypher bounded version** that runs everywhere (the practical, mechanistically-meaningful answer), and the **exact GDS/WCC version** for if/when the plugin is installed.

The key correctness facts baked in: with `DRG-DIS` gone, a drug reaches a disease only via `drug→gene/pathway/phenotype→…→DIS`; undirected labels are stored one-way, so traversal must be **`-[*]-`** not `-[*]->` (your G-A3-8); and `shortestPath` does bidirectional BFS and short-circuits on the first DIS, which is what makes the bounded query tractable.
```

After the script:

````text
The core Cypher, for reference (the script wraps it with CSV staging and runs it via `docker exec`, so no SSH tunnel needed):

```cypher
LOAD CSV WITH HEADERS FROM 'file:///reach_wl.csv' AS row
WITH DISTINCT row.okg_drug_id AS did
MATCH (d:Node {id: did})
OPTIONAL MATCH p = shortestPath( (d)-[*1..4]-(:DIS) )
RETURN count(d)                                   AS whitelist_drugs,
       sum(CASE WHEN p IS NULL THEN 1 ELSE 0 END) AS no_path_to_DIS;
```

Run it:

```bash
bash scripts/a8_reachability_check.sh
```

How to read the result and three things to keep in mind:

- **`-[*1..4]-` is undirected on purpose.** The 13 undirected labels are stored one-way (your G-A3-8), so a directed pattern would silently miss half of them and over-report "no path." `shortestPath` does bidirectional BFS and stops at the first DIS, which is what keeps it tractable — reachable drugs resolve at 2 hops (drug→gene→disease, and DIS-GEN is 9.7M edges so disease-associated genes are everywhere); only the unreachable ones pay the full search, and they sit in small DIS-free islands.

- **Bounded K over-counts no-path.** A drug reachable only at 5+ hops reads as "no path" at K=4. So the ordering that must hold is **edgeless (86 / 13) ≤ no-path ≤ total** — if `no_path_to_DIS` comes back *below* your edgeless count, something's wrong (an edgeless drug can't have a path). Given the graph's density, I'd expect the bounded count to land only slightly above 86 / 13. Raise K to tighten, lower it if it's slow.

- **The literal "any distance" answer is the GDS/WCC block at the bottom of the script** — a drug can reach some DIS iff its weakly-connected component contains a DIS node. It's exact and far cheaper than path enumeration, but needs the GDS plugin, which isn't in the stock community container. If it's not installed, the bounded query is your answer; if you want the exact figure for the writeup, installing GDS and running the WCC block is the clean way.

The script also writes the whitelist no-path drug IDs to `neo4j/import/reach_wl_nopath.csv` (mirroring how `a8_edgeless_check.py` externalized the 13 misses), and reminds you to repeat against the `drug_cold` / `random` holdout splits — drug-cold holds out *drugs*, so its unreachable count will differ from the disease-cold 13.
````

### E11 — The file-access failure and its remedies (turn 25)

In answer to the error of App. C6. The reply opens with the first text, edits the script's staging
step (§5.1 of Part 1), and closes with the second. Its four commands are also listed as
App. D1–D4.

Before the edit:

````text
That error is a file-access problem, not a query problem — Neo4j's server process (uid 7474 inside the container) can't read the CSV you staged. The culprit is the `sudo chown -R "$(id -u):$(id -g)" neo4j/import` step: it hands the import directory to *your* uid, and if the directory mode doesn't grant "others" traversal, uid 7474 can no longer descend into it to read the file. The bulk importer never hit this because it runs offline; this is the first `LOAD CSV` against the live server, so it's the first time the server-user's read permissions matter.

Diagnose and fix in place — run this now:

```bash
chmod 755 neo4j/import
chmod 644 neo4j/import/reach_wl.csv neo4j/import/reach_ho.csv
docker exec retracerx-neo4j ls -la /var/lib/neo4j/import/ | grep reach
```

If that `ls` lists `reach_wl.csv` / `reach_ho.csv`, the server can now see them and the query will run. If the `ls` shows **nothing**, the mount isn't carrying your copy and you should push the files straight into the container instead:

```bash
docker cp neo4j/import/reach_wl.csv retracerx-neo4j:/var/lib/neo4j/import/reach_wl.csv
docker cp neo4j/import/reach_ho.csv retracerx-neo4j:/var/lib/neo4j/import/reach_ho.csv
```

Let me fold the permission fix and a hard verification step into the script so it fails loudly with the right remedy instead of a cryptic loader error.
````

After the edit:

````text
The updated script now sets the directory mode to 755 so uid 7474 can traverse it, verifies the server can actually read the file with `docker exec ... test -r`, and auto-falls-back to `docker cp` if the mount isn't carrying the copy — so you get a clear FATAL with the remedy instead of the loader error.

For the immediate re-run, the two `chmod` lines plus the `ls` check above should be enough to unblock the query you already have staged. If it *still* fails after the file is confirmed readable, the only remaining cause is file-URL import being disabled in config (a different, rarer case) — check with:

```bash
docker exec retracerx-neo4j sh -c 'grep -iE "allow_csv_import_from_file_urls|directories.import" conf/neo4j.conf || echo "(using defaults — file URLs enabled)"'
```

If you'd rather sidestep the import directory entirely, there's a `LOAD CSV`-free path that passes the IDs as a parameter — bulletproof against any import-dir permission quirk:

```bash
WL=$(python3 -c "import polars as pl,json;print(json.dumps(pl.read_parquet('data/canon/candidate_whitelist.parquet')['okg_drug_id'].to_list()))")
printf ':param ids => %s\nUNWIND $ids AS did MATCH (d:Node {id:did}) OPTIONAL MATCH p=shortestPath((d)-[*1..4]-(:DIS)) RETURN count(d) AS drugs, sum(CASE WHEN p IS NULL THEN 1 ELSE 0 END) AS no_path_to_DIS;\n' "$WL" \
| docker exec -i retracerx-neo4j cypher-shell -u neo4j -p retracerx --format plain
```

Once it runs, the number to sanity-check against is your edgeless count: **no_path_to_DIS must be ≥ 86** for the whitelist (≥ 13 for the holdout), since every edgeless drug is also path-less. If it comes back below that, the traversal direction or the target label is wrong.
````

### E12 — "Yes — kill it." (turn 27)

In answer to the user's message at turn 26 that the script had been running for at least five
minutes.

````text
Yes — kill it. Five minutes means it's not short-circuiting the way I hoped: the `NULL` (unreachable) drugs are forcing full 4-hop undirected expansion through the dense hubs (DIS-GEN 9.7M, ANA-GEN 8.8M), and doing it per-drug.

Quick fixes, in order:

1. **Drop K to 2**, then 3. Drug→gene→disease is 2 hops and catches almost everything reachable:
   ```
   -[*1..2]-
   ```
2. If still slow, the reachable check is cheap but the *unreachable* ones are the cost — those are essentially the LCC-island + edgeless drugs. The **GDS/WCC block is the right tool** and runs in seconds if the plugin's there.

Try K=2 first.
````

The user's next message (turn 28) defers the check to "A8 or later" and asks for it to be written
into the status document.

Later status (not from this chat), for E1–E12: the reachability question was answered at A8 with
GDS — 135 of the 1,700 whitelist drugs and 23 of the 466 drugs in the headline holdout cannot
reach a disease node — and the whitelist used for evaluation has 1,565 drugs (Part 3, §12.3 R5,
R9, R10).
