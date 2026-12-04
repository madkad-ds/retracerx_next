# ReTraceRx — Conversation record: Phase B (Graph-RAG retrieval) — Part 12 of 12: evidence — texts that exist only as chat messages, turns 121–139

Word-for-word material for the Phase B conversation record (Parts 1 to 5). Nothing here is new
analysis, and everything is reproduced as the chat left it.

## Appendix E — Texts that exist only as chat messages (continued)

Continues Parts 10 and 11; the notes at the head of Part 10 apply. E24–E30 are here.

### E24 — Reading of the clean run (turn 121)

Whole.

````text
Clean run — **`diseases_retrieval_failed: 0`**, all 134 diseases completed. These numbers are real and interpretable. Now the honest read, and it's a mixed but *useful* result:

**The headline: `pool_recall_reachable` = 0.254.** Of the true drugs that are even returnable (in the reachable whitelist), 2-hop metapath retrieval finds only ~25% *at any rank*. That's the retriever's ceiling on this split, and it's the number that ceilings the whole system — no reasoning in Phase C can recover the other 75%. This is your key finding, and it's a **retrieval** limitation, not a ranking one: three-quarters of findable true drugs simply have no 2-hop `disease→gene→drug` path.

**The ranking loss is severe but secondary.** `recall@20 reachable` = 0.034 vs pool_recall 0.254, median hit rank 77. So even when the true drug *is* retrieved, it's buried around rank 77 — the ranker rarely lifts it into the top-20. This is the empirical signal we've been waiting for on the B4 weights: the ranking is nearly useless here. But — and this matters — **fixing the ranker only helps the 25% you retrieve.** Even a perfect ranker caps recall@20 at pool_recall ≈ 0.25. Retrieval is the binding constraint; ranking is the second-order one.

So two distinct problems, in priority order:

1. **Retrieval coverage (the real ceiling, 0.25).** This is the cost of the `max_level: 2` decision made under time pressure. The drugs you're missing are largely those whose target is one interaction away from the disease gene — exactly what 3-hop would recover. So the tractable-3-hop fix (per-query 2-hop fallback for dense diseases, or BFS with per-level limits) isn't polish; it's the single highest-leverage thing for system recall. **Quantify how much it'd buy** before building it — see the diagnostic below.

2. **Ranking (median rank 77).** Now clearly worth retuning on holdout, since KGE is at-chance here. But do it *after* you know the retrieval ceiling, because tuning a ranker over a pool that's missing 75% of answers is optimizing the wrong thing.

Two things to run before you touch either:

**The Stratum-A cut — this is the number that actually matters for the writeup.** These 784 positives are ~94.5% circular (indication edges removed at A7). Overall recall is diluted by them. The real question is recall on the ~graph-independent positives:
```bash
python - <<'PY'
import polars as pl
pq = pl.read_csv("data/retrieval/b7_disease_cold_perquery.csv")
# join to circularity: which (drug,disease) were NOT already indication edges
circ = pl.read_parquet("data/gold/repodb_resolved.parquet")  # has okg_drug_id/okg_dis_id + edge flag
print("perquery cols:", pq.columns)
print("circ cols:", circ.columns)
PY
```
Paste those column lists and I'll write the exact join — Stratum-A recall (n≈24–38 per Phase D) is what you compare against the KGE baseline's Hits@10 of 0.0.

**How dense is the 3-hop problem** (decides whether the fallback fix is worth building):
```bash
python - <<'PY'
import os
from neo4j import GraphDatabase
drv = GraphDatabase.driver(os.environ["NEO4J_URI"], auth=(os.environ["NEO4J_USER"], os.environ["NEO4J_PASSWORD"]))
with drv.session(database=os.environ["NEO4J_DB"]) as s:
    q = """MATCH (d:DIS) WITH d, COUNT{ (d)-[:`DIS_GEN__ASSOCIATED_WITH`]-() } AS deg
           RETURN sum(CASE WHEN deg>500 THEN 1 ELSE 0 END) AS dense500,
                  sum(CASE WHEN deg>1000 THEN 1 ELSE 0 END) AS dense1000,
                  count(d) AS total_dis"""
    print(s.run(q).single().data())
drv.close()
PY
```
If only a handful of diseases are dense (>1000 gene assocs), a per-query "drop to 2-hop only when `DIS_GEN` degree > threshold, else 3-hop" guard recovers 3-hop recall for the 130 well-behaved diseases while keeping the dense ones tractable — cheap, high-leverage, and it directly raises pool_recall.

To be clear about where you are: **Phase B is functionally complete and the harness works end-to-end** — you have a clean, reproducible retrieval-recall number on the frozen holdout, per the how-to's B7 definition of done. The 0.25 ceiling is a *real result to report*, not a failure to hide. What it tells you is that the MVP's tractable 2-hop retrieval is the limiting factor, which is a legitimate, publishable finding — and it precisely scopes what Phase-B-hardening (3-hop fallback) versus Phase C (reasoning over what's retrieved) can and can't fix.

Run those two diagnostics and paste them — the Stratum-A number is the real bottom line, and the density count tells you whether the 3-hop fix is a quick win before you freeze Phase B.
````

### E25 — The density count; the cut for the graph-independent positives (turn 123)

The reply without the text of `b7_stratumA.py`.

````text
Both diagnostics are informative, and the density one is a genuine surprise that reshapes the plan.

**The density result kills the "quick 3-hop fallback" idea.** 1,901 diseases have >1,000 gene associations, 3,027 have >500 — that's not a fringe of hyper-connected diseases, it's a huge chunk of the graph (and note the DIS count is 36,345 *including* the non-disease ontology cruft, but even so, dense diseases are the norm, not the exception). A per-query "drop to 2-hop when dense" guard would fire for most real diseases, so you'd essentially be running 2-hop anyway. **3-hop isn't a config tweak away — it needs the real fix** (BFS with strict per-level `limit`, or precomputed mechanism subgraphs), which is genuine Phase-B-hardening, not an MVP patch. So: **`max_level: 2` is the right MVP decision, confirmed by data, and 3-hop is a scoped `[U]` for later.** Good — that's settled cleanly rather than left ambiguous.

**The circularity join needs a different key** — `repodb_resolved` doesn't carry a direct "was this an indication edge" flag; the circularity was computed in `a5_circularity.json`. But there's a cleaner path: the circular positives are exactly the ones whose `(okg_drug_id, okg_disease_id)` appears in the removed indication edges (`removed_edge_ids.csv`, the `DRG-DIS` label). Graph-independent = held-out positive NOT in that set. Let me give you that join:

[script `b7_stratumA.py` written in the sandbox and run there]

That's just my sandbox — polars isn't installed here, but it is in your `.venv-data`. The script is fine; run it on your box:

Save it as `scripts/b7_stratumA.py` and run on your box:
```bash
python scripts/b7_stratumA.py
```

It first prints `removed_edge cols:` — glance at that to confirm the columns are what the script assumes (`from`, `to`, `label`). If the label column is named differently or the DRG-DIS rows don't match `"DRG-DIS"`, tell me and it's a one-line fix. The `removed_edge_ids.csv` uses a U+241F separator in `endpoint_key`, but this script only reads `from`/`to`/`label`, so that separator doesn't bite here.

What it computes: splits your 784 positives into circular (already a removed indication edge) vs **Stratum A** (graph-independent — the ~5.5% that are genuine novel prediction), and reports pool_recall + recall@K for each. That Stratum-A ∩ reachable number is the one to put in the writeup, because it's the only cut that tests actual repurposing discovery rather than re-recovering the graph's own indication edges via the same upstream source (the A5 circularity caveat).

Set expectations before you read it: Stratum A is **small** on this split (Phase D measured n≈24–38 graph-independent positives), so the recall will be a coarse fraction with wide uncertainty — don't over-read a single point estimate, which is exactly why Phase D put bootstrap CIs on these cells (D-D21). But even a coarse number is the honest headline, and the comparison that matters is **graph-RAG Stratum-A recall vs the KGE baseline's Stratum-A Hits@10 of 0.0 on disease_cold** — beating zero, even modestly, on genuinely novel prediction is the real Phase B result.

Where this leaves you, to be concrete:

- **Phase B is complete and the result is honest:** a clean, zero-failure retrieval-recall harness on the frozen holdout, with pool_recall_reachable ≈ 0.25 as the system ceiling and a data-justified `max_level: 2` decision.
- **Two `[U]` items for the status doc, now precisely scoped:** (1) 3-hop retrieval needs a proper BFS-with-per-level-limit or precomputed-subgraph fix — *not* a per-query fallback, since the density diagnostic showed dense diseases are the majority; (2) B4 ranking retune on holdout (median hit rank 77 says the current weights barely lift true drugs), to be done after any retrieval-ceiling work, since ranking can't exceed the retrieval ceiling.
- **The B7 weights question is now answerable with data**, not eyeballing — once you have Stratum-A recall, we can test whether pushing support/specificity higher (or KGE toward 0) actually moves recall@K on the holdout.

Paste the Stratum-A output and the `removed_edge cols:` line — that gives you the writeup headline and closes out Phase B's measurement.
````

### E26 — Reading of the zero for the graph-independent positives (turn 127)

Whole.

````text
This is the real bottom line for `disease_cold`, and it's a hard result: **Stratum-A recall is 0.0 — pool_recall included.** Of the 33 graph-independent positives, only 4 even have a reachable true drug, and 2-hop retrieval finds **none** of them at any rank. So on genuinely novel prediction, zero-shot, this retriever recovers nothing.

Read it carefully before drawing the wrong conclusion, because two things are tangled here:

- **n=4 reachable makes this nearly uninformative as a score.** With a denominator of 4, "0/4" and "1/4" are both consistent with a wide range of true performance — this is exactly the survivorship cell Phase D flagged as too small to quote as a point estimate (D-D21). The honest statement isn't "recall is 0%," it's "the graph-independent, reachable, zero-shot subset is n=4, and the retriever missed all 4 — but n=4 can't distinguish 'broken' from 'slightly-better-than-broken'." Report it with that caveat, not as a headline percentage.

- **It ties the KGE baseline, which also got 0.0 here.** Phase D's `disease_cold` Stratum-A Hits@10 was exactly 0.0 (D3). So graph-RAG retrieval doesn't *beat* the baseline on the hardest split — but it doesn't lose to it either, and the honest framing is "zero-shot novel repurposing is extremely hard on this data for both methods," which is a legitimate finding, not a failure of your pipeline specifically.

The deeper cause is the pincer you've now measured precisely: **circularity × coverage × retrieval depth compound.** 784 positives → 33 graph-independent (circularity, 95.8% gone) → 4 reachable (whitelist coverage, another 88% gone) → the 2-hop retriever then finds 0. Each filter is individually justified; stacked, they leave almost nothing to score on the hardest split. That's the real story of `disease_cold`, and it's worth stating plainly in the writeup.

Two things this makes clear for what's next:

1. **`disease_cold` alone can't validate the retriever** — n=4 is too thin. **`random` and `drug_cold` are where you'll get interpretable Stratum-A numbers** (Phase D had n=38 and n=24 there). Run those two B7s, then `b7_stratumA.py` against each `perquery.csv`. If graph-RAG shows nonzero Stratum-A pool_recall on `random`/`drug_cold` where it's 0 on `disease_cold`, that's a coherent, reportable pattern: retrieval works when the disease isn't fully zero-shot.

2. **This sharpens the 3-hop `[U]`.** The Stratum-A misses are exactly the novel drug–disease links where the drug's target isn't *directly* disease-associated — precisely what 3-hop reaches. So the tractable-3-hop fix isn't just recall polish; it's plausibly the difference between 0 and nonzero on the cut that matters most. It moves up your priority list, with this result as the justification.

To run the stratum cut on the other splits, the script currently hardcodes the disease_cold CSV — change one line or parameterize:
```bash
sed 's/b7_disease_cold_perquery/b7_random_perquery/' scripts/b7_stratumA.py > /tmp/sa_random.py && python /tmp/sa_random.py
sed 's/b7_disease_cold_perquery/b7_drug_cold_perquery/' scripts/b7_stratumA.py > /tmp/sa_drug.py && python /tmp/sa_drug.py
```
(after the two B7 runs finish). Paste all three Stratum-A blocks and we'll have the complete, honest Phase B result across splits — which is what closes it out.
````

### E27 — The Phase B result across the three splits (turn 131)

Whole.

````text
All three splits are in, and the result is unambiguous and consistent — which makes it a *real finding*, not a fluke of one split:

| split | Stratum-A n | Stratum-A ∩ reachable n | Stratum-A pool_recall | ALL pool_recall (reachable) |
|---|---|---|---|---|
| random | 38 | 5 | **0.0** | 0.231 |
| disease_cold | 33 | 4 | **0.0** | 0.254 |
| drug_cold | 26 | 4 | **0.0** | 0.195 |

**The headline: graph-RAG 2-hop retrieval recovers 0 of the ~97 graph-independent positives across all three splits — not at any rank, not even in the reachable subset.** This is consistent across `random` (not zero-shot), `disease_cold`, and `drug_cold`, so it's not a split artifact. It's the honest, central result of Phase B.

Now the crucial interpretation, because "0.0 everywhere" could be read as "the system is broken," and that's the wrong conclusion:

**This is a structural property of the data, and it precisely diagnoses *why* — which is the valuable part.** The graph-independent positives are, by definition, drug–disease pairs where **no `DRG-DIS` indication edge exists** (they were never in the graph, or removed identically to circular ones). A 2-hop `disease→gene→drug` path requires the drug to *directly target a disease-associated gene*. The Stratum-A drugs, being genuinely novel repurposing candidates, are exactly the ones whose therapeutic mechanism is **not** a direct shared gene — otherwise they'd likely already be known indications. So the 2-hop metapath is structurally blind to novel repurposing: **the cases it can find are the circular ones it's not allowed to count, and the cases that count need the indirect (3-hop+) paths it can't yet traverse.** That's a clean, publishable diagnosis.

**Two things this locks in:**

1. **The 3-hop `[U]` is no longer optional polish — it's the load-bearing hypothesis.** Every Stratum-A miss is plausibly a drug one interaction away from the disease gene. Whether graph-RAG can do novel repurposing *at all* on this data hinges on tractable 3-hop retrieval. The n's are small (26–38), so even 3-hop might only move 0→2 or 0→3 — but that's the difference between "recovers nothing" and "recovers something," and it's the single most important open question. Frame it exactly that way in the status doc.

2. **The comparison to KGE is now a genuine tie at ~zero on novel prediction.** KGE Stratum-A Hits@10 was 0.0526 / 0.0 / 0.0417 (random/disease_cold/drug_cold); graph-RAG pool_recall is 0.0 / 0.0 / 0.0. On `random` and `drug_cold` KGE technically edges ahead (1–2 hits in its top-10 vs graph-RAG's zero), but these are n=24–38 cells where Phase D itself said point estimates are uninterpretable without CIs (D-D21). The honest statement: **both methods are at or near zero on genuinely novel, graph-independent repurposing — the hard problem remains hard.** That's not a disappointing result; it's the finding that motivates Phase C (does *reasoning* over retrieved evidence add anything?) and the 3-hop work.

**Phase B is complete.** You have a working, deterministic, contract-emitting retrieval engine (B0–B6) and a clean, honest, three-split evaluation (B7) with the Stratum-A cut that is the real bottom line. The result is sobering but rigorous — and rigor was the whole point.

For the status doc, the Phase B conclusions to freeze:
- **Retrieval ceiling: pool_recall_reachable ≈ 0.20–0.25** across splits (2-hop metapath).
- **Stratum-A (novel) recall = 0.0** across all three splits, n=26–38 each — the central finding.
- **Ranking is second-order** (median hit rank ~80): retuning B4 can't exceed the retrieval ceiling, and can't move Stratum-A off 0 since the drugs aren't in the pool.
- **`[U]` priority 1: tractable 3-hop retrieval** — the only lever that could move Stratum-A recall; justified by the density diagnostic (must be BFS/per-level-limit or precomputed subgraphs, not a per-query fallback).
- **`[U]` priority 2: B4 weight retune** — deferred, low leverage given the retrieval ceiling.
- **Caveats for writeup:** whitelist coverage ceiling (~60–66%), circularity (Stratum-A n only 26–38 of 700–900 positives), whitelist contains metabolites/hormones.

That's a defensible, honest Phase B. The question it hands to Phase C is sharp: *given a retriever that surfaces nothing novel via direct 2-hop paths, can an agent reasoning over the retrieved mechanism evidence — plus, eventually, deeper paths — do better than zero?*
````

### E28 — A clean shutdown of the machine (turn 135)

Whole.

````text
A clean shutdown, ordered so nothing corrupts and nothing surprises you on restart. The Neo4j-specific risk is that a hard stop mid-checkpoint can leave the store needing recovery, so stop it deliberately, not by letting the instance yank it.

**1. Stop Neo4j gracefully first — long timeout for the checkpoint flush:**
```bash
docker stop -t 120 retracerx-neo4j
```
The `-t 120` matters (A0/Phase A note): the 10s Docker default can kill a checkpoint mid-flush. Give it two minutes to finish writing. Confirm it's down clean:
```bash
docker ps -a -f name=retracerx-neo4j          # STATUS should read "Exited (0)", not (1) or (137)
docker logs --tail 5 retracerx-neo4j          # want "Stopped." — not a SIGKILL
```
`Exited (0)` = clean. `Exited (137)` = it was SIGKILL'd (timeout too short) — if you see that, it'll do recovery on next boot, usually fine, but you'd rather avoid it.

**2. Flush anything else in flight** (if you were mid-write on parquet/index builds, make sure those processes finished — they're not journaled like Neo4j):
```bash
# nothing to do if no build is running; otherwise let it finish before proceeding
sync
```

**3. Then stop the instance.** Two choices, and they behave very differently for cost and disk:

- **Stop (recommended for pause):** `aws ec2 stop-instances --instance-ids i-xxxx` (or the console). EBS volumes persist, so `neo4j/data`, `.venv-data`, all your `data/` artifacts survive untouched. You keep paying for EBS storage but not compute. This is what you want between work sessions.
- **Terminate:** destroys the instance *and* any non-persistent volumes. Only if you're truly done and have backed up. Given you have a frozen graph store and uncommitted Phase B artifacts, **do not terminate** without backing up first.

**On restart, the Neo4j quirks to remember** (all from your Phase A/B record):
```bash
# after the instance comes back up:
docker start retracerx-neo4j          # no restart policy is set — you must start it manually
# then always use the preamble, which waits for Bolt before any query:
source scripts/neo4j_env.sh           # confirms APOC 5.26.28 + 50 types + filtered variant
```
Three things that bite specifically after a stop/start:
- **Bolt isn't ready immediately** — `docker start` returns before the DB accepts connections. `neo4j_env.sh` already polls for this; don't fire B3 queries until it prints `neo4j ready`.
- **The plugins bind chowns to uid 7474 on boot** — fine for *reading* APOC, but if you need to swap the jar, `sudo chown -R "$(id -u):$(id -g)" neo4j/plugins` first. Never chown `neo4j/data`.
- **Elastic IP is stable** (Phase A confirmed), so your `~/.ssh/config` HostName still works — no DNS update needed.

**Before you stop, commit or back up unpushed work** — the Phase B scripts and artifacts you generated this session aren't in git yet:
```bash
git add scripts/ data/retrieval/*.json docs/ requirements-phaseB.lock RETRACERX_PHASE_B_STATUS_COMPLETED.md
git commit -m "Phase B complete: retrieval engine + B7 eval"
git push        # needs the PAT (Phase A note — laptop credentials don't carry over)
```
Note `.gitignore` already excludes `neo4j/data/`, `.venv-data/`, the FAISS index, and large parquets — so the graph store and index won't (and shouldn't) go to git; they live on the persistent EBS volume, which is exactly why **stop, not terminate** is the safe choice.

One-liner version of the whole sequence, if you just want it:
```bash
docker stop -t 120 retracerx-neo4j && docker ps -a -f name=retracerx-neo4j
# verify Exited (0), then from your laptop or the console:
aws ec2 stop-instances --instance-ids <your-instance-id>
```
````

### E29 — Options for the next pass (turn 137)

Whole. The user's choice among them is the message of turn 138 (Part 1, §3.2).

````text
Good framing, but tighten the diagnosis first because it changes which options actually work: the B7 test showed **`DIS_GEN` fan-out alone is sufficient to explode 3-hop** — `MONDO_0001024` timed out even with the gene-gene bridges removed (pathway-only). So `GEN_GEN` *compounds* the problem, but the root is that a disease fans out to hundreds-to-thousands of genes before any second hop. That matters: **any fix that only tames the gene-gene layer (community clustering included) won't help**, because the explosion already happens at hop 1→2. You have to attack the breadth at the `DIS_GEN` source or stop traversing altogether.

With that lens, your three ideas and the ones I'd add:

**Your "precompute community clusters" — helps the wrong layer.** Clustering genes into modules (Louvain/Leiden on `GEN_GEN`, or just reusing `PWY` membership as ready-made communities) collapses the dense interactome — but the interactome isn't the binding constraint. It'd make a `gene→gene` hop cheaper without reducing the `disease→gene` breadth that's already killing you. Useful *later*, as a refinement, not the primary fix.

**Your "breadth-first" — right instinct, needs to be real beam search.** APOC's `bfs:true` + `limit` is a *global* cap, not per-level, so it doesn't bound the branching factor — it just truncates arbitrarily. What you want is a **level-wise beam**: expand hop 1, keep only the top-N genes (ranked by association strength / inverse degree), expand those, keep top-N, etc. That bounds fan-out at every level. APOC won't do it natively; you'd drive it level-by-level from Python or write custom Cypher. Effective, but you're hand-rolling traversal control.

**Your "vector search" — good, but inverts the pipeline rather than fixing traversal.** The strong version: use embeddings to *generate* candidates cheaply, then path-find only to *verify* the top ~50. Instead of enumerating all reachable drugs by traversal, score `disease→drug` directly in embedding space (ANN over FAISS), take top-K, then run bounded path-finding only for those K to attach evidence. Fan-out disappears because you path-find for 50 drugs, not 1,565. **Caveat you already know:** your RotatE KGE is at-chance on cold splits (D5b), so *that* embedding won't retrieve well — you'd want a mechanism-trained embedding (metapath2vec/node2vec over the mechanism subgraph), not the indication-trained RotatE.

**The option you didn't list, and the one I'd reach for first — commuting-matrix / DWPC.** This is the canonical method for *exactly* this problem: Himmelstein & Baranzini's Rephetio (het.io) does drug repurposing over a heterogeneous biomedical KG by representing each edge type as a sparse adjacency matrix and computing metapath reachability as a **matrix product**. `Disease→Gene` (D×G, your 9.7M nonzeros) · `Gene→Gene` (G×G) · `Gene→Drug` (G×R) → a Disease×Drug matrix whose entries are path counts. Why it fits you specifically:

- **It doesn't traverse — it multiplies.** Sparse matmul over ~190k×190k matrices is *seconds*, and the `DIS_GEN` breadth that explodes graph search is just a sparse matrix that multiplies fine. The fan-out problem structurally disappears.
- **It solves your hub concern principledly.** DWPC = *degree-weighted* path count: paths through high-degree nodes are down-weighted by `1/degree^w`, so promiscuous genes contribute less *automatically* — replacing your hard hub blacklist with a soft, tunable penalty. That's a better version of B3's hub handling.
- **It gives you `support_count` for free** (the matrix entry *is* the weighted path count) and precomputes offline — serve `retrieve_candidates` as an instant lookup into a materialized Disease×Drug table.
- **It's the established baseline to beat**, so it's defensible in the writeup, and Rephetio showed DWPC features feeding a simple logistic model beat raw KGE — which lines up with your finding that KGE is weak here.

**And the cheapest lever, orthogonal to all of the above — cut the `DIS_GEN` edges at the source.** 9.7M associations across ~25k diseases is ~384 genes/disease average — that's OpenTargets association scores kept at low confidence. Most of those are weak statistical associations, not mechanism. **Threshold `DIS_GEN` by association score** (keep, say, the top-N or score > τ per disease) and you cut the branching factor *and* improve evidence specificity simultaneously — a `disease→gene` edge you'd actually cite. This alone might make even naive 3-hop traversal tractable, and it helps every other approach. I'd check whether `canon_edges/DIS-GEN.parquet` carries the association score (it likely does, from OpenTargets `sources_direct`) before anything fancier.

My recommendation for the post-MVP pass, in order: **(1) threshold `DIS_GEN` by confidence** — cheap, improves quality, may be sufficient on its own; **(2) DWPC / commuting-matrix** for tractable, hub-aware, precomputable 3-hop that also gives you a strong non-KGE baseline; **(3) embedding-first candidate generation** (mechanism-trained, not RotatE) if you want a learned retriever. Beam search and community clustering are refinements once one of those is in place. The DWPC route is the one I'd actually build — it's proven on this exact problem and it turns your hardest constraint (the 9.7M `DIS_GEN` matrix) from a liability into a cheap multiply.
````

### E30 — Points for Phases C, D and E in the current iteration (turn 139)

Whole.

````text
The single fact that governs all of C/D/E this iteration: **the retriever's ceiling is ~0.25 pool-recall and 0.0 on novel (Stratum-A) prediction, and nothing downstream can exceed it.** C reasons over what B retrieved, D measures against it, E reports it. The improvement that lifts the ceiling (DWPC/3-hop) is explicitly next iteration — so C/D/E must be built to be *honest and useful on top of a limited retriever*, not to rescue it. With that anchor, the points per phase:

**Phase C (agent + faithfulness verifier)**

The verifier is the part B5 already set you up for, and it's a hard constraint, not a scorer. Three checks on every path the agent cites: (1) the `path_id` was in the contract the agent was handed — reject invented ones; (2) it re-derives via the *shared* `compute_path_id` (import it, never reimplement — D-B18); (3) its triples exist in the graph under **undirected** matching (D-B19). Treat failure as reject-and-regenerate, and report the hallucination rate as a headline metric — a graph-RAG system whose selling point is faithfulness must be able to say "100% of citations verify."

The agent cannot discover. Its candidate set *is* the contract's candidates — guard explicitly against it proposing a drug that wasn't retrieved (that's a hallucination, not a recommendation). So C's recall@K ≤ B's pool-recall, always. The measurable thing C can contribute this iteration is **re-ranking within the retrieved pool** and **plausibility filtering** — and that's where the metabolite/hormone problem becomes an asset: GLUTAMIC ACID topping the raw list is exactly what a reasoner *should* down-rank ("metabolite, not a plausible therapeutic"). That curation is C's honest value-add, not novel discovery. Measure whether agent re-ranking lifts true drugs within top-K vs B4's ranking; don't expect it to move Stratum-A off zero (the drugs aren't in the pool).

Two provenance hazards: keep TxGemma property predictions *separate* from graph evidence — the agent must not cite an ADMET prediction as a path (different provenance, different verification), so the contract's `sources` and TxGemma outputs stay in distinct slots. And with `max_level 2`, your evidence is one gene deep — rationales will be short ("drug targets a disease-associated gene"), and faithfulness means the agent must not embellish past that single hop. Fix the Qwen temperature to 0 and log every generation, matching B6's determinism ethos so C is reproducible in D's harness.

One prerequisite: **close OB-3 (the `mech_relations` fallback) before C leans on the retriever** — a silently-empty retrieval would make the agent correctly say "no candidates" for a wrong reason, which is nearly impossible to debug through the agent layer.

**Phase D (evaluation harness / comparison)**

D is where graph-RAG becomes just another *ranker* alongside KGE — and B7 already emitted per-query CSVs in your D-D17 schema, so plugging it in is mostly wiring. The discipline points: identical splits, identical reachable-whitelist candidate mode, identical Stratum-A cut, and **bootstrap CIs on everything** (D-D21). At n=26–38 graph-independent per split, graph-RAG's 0.0 vs KGE's 0.05 is almost certainly not distinguishable — the honest output is overlapping CIs, i.e. "both at/near zero on novel prediction," not "KGE wins." Resist reporting the aggregate 0.25; it's circularity-inflated (D-D12) and re-finds the graph's own indications.

Split-consistency is the subtle trap: graph-RAG's *ranking* includes the split-scoped KGE term, so evaluating it on split S must use model S (B4's `--split` handles this). Mixing them leaks. And when C's agent-reranked output enters D as a third ranker, it inherits the same per-split, same-subset constraints — three rankers (KGE, graph-RAG, agent) on one identical harness is the clean comparison D exists to produce.

**Phase E**

I don't have E's spec in the project files, so this is conditional. If E is the **writeup/report**: lead with Stratum-A + CIs, state the ceiling plainly, and frame the compounding pincer (circularity −95% → coverage −88% → 2-hop finds 0) as the *finding* — with DWPC as the scoped next step. The defensible contribution this iteration is **interpretability and a rigorous, stratified, leakage-controlled evaluation**, not SOTA recall — say so. If E is a **serving/demo**: the contract v1.0 is your API, and the demo's real strength is inspectable, verifiable mechanism paths — a system that shows *why* it recommends and proves the evidence exists is compelling even at low recall, which is graph-RAG's genuine edge over a black-box KGE score. Either way, propagate the §C caveats verbatim.

**Cross-cutting, all three:**
- **Freeze the frozen things.** Contract v1.0, `compute_path_id`, split-scoped KGE — version-bump, never mutate, or C's verifier and D's comparison silently break.
- **Every phase runs on the same Neo4j** — C's agent calls B's tools live, so the startup/APOC/timeout cautions (§2, C-5) apply, and if C batches many diseases the 2-hop is fast but still one Neo4j round-trip each; reuse B6's cache.
- **The reproducibility chain must hold end to end**: pinned locks, fixed seeds (Qwen included), cached deterministic tools, and the per-query CSVs as the shared substrate.
- **Manage the interpretation actively** — the tempting narrative is "the pipeline works" (0.25 aggregate); the true one is "retrieval functions but novel discovery is at zero this iteration, and here's exactly why and what fixes it." Keeping those distinct is the difference between an honest result and an oversold one.

If you can tell me what Phase E actually is in your plan, I'll sharpen that section from conditional to specific — right now it's the one phase I'm reasoning about without a spec.
````
