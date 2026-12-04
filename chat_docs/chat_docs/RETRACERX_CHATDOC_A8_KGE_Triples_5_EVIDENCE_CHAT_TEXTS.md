# ReTraceRx — Conversation record: A8 (KGE triples and DIS-reachability) — Part 5 of 5: evidence — texts that exist only as chat messages

Word-for-word material for the A8 conversation record (Parts 1 to 3). Nothing here is new analysis,
and everything is reproduced as the chat left it.

## Appendix E — Texts that exist only as chat messages

Reproduced with their own markup. Each is the assistant's reply at the turn named, or the part of
it outside the tool calls. Five of the eleven replies are here: the ones that hold something no
file of the chat holds. The other six (turns 1, 3, 5, 9, 11, 13) are summarised and quoted in the
turn log (Part 1, §4), and their commands are in Appendix D (Part 4).

Inside these texts, [V], [I] and [U] have the project's meaning.

### E1 — The container-name conflict and the corrected commands (turn 7)

The only place in the chat where the corrected way to recreate the container is written down; the
how-to was not changed.

````text
`docker stop` only halts the container; the name stays registered until you remove it, and `docker run` creates a *new* container — hence the collision. That's a gap in my 4a snippet (it went straight from `stop` to `run`); it should have removed the stopped container in between. Fix:

```bash
docker rm retracerx-neo4j     # remove the stopped container; the DB is untouched

docker run -d --name retracerx-neo4j \
  -p 7474:7474 -p 7687:7687 \
  -e NEO4J_AUTH=neo4j/retracerx \
  -e NEO4J_PLUGINS='["graph-data-science"]' \
  -e NEO4J_server_memory_heap_max__size=4G \
  -e NEO4J_server_memory_pagecache_size=4G \
  -v $PWD/neo4j/data:/data -v $PWD/neo4j/import:/var/lib/neo4j/import \
  neo4j:5-community
```

**Removing the container is safe** — the database lives in the bind-mounted `neo4j/data` on the host, not in the container's writable layer. Recreating with the same `-v` mounts re-attaches the exact same store (the filtered variant from A3 Step 5). This is the "recreating the container against the existing `neo4j/data`" case the status doc already anticipates: `NEO4J_AUTH` is a no-op on a populated volume, so the password stays `neo4j/retracerx`.

Two things to watch:

Run it from the **repo root**, the same directory you created the container in originally. `$PWD/neo4j/data` is resolved at launch, so from a different working dir you'd bind a different (empty) host path and appear to lose the database. Confirm with `ls neo4j/data` first — you should see `databases/`, `transactions/`, etc.

The `NEO4J_PLUGINS='["graph-data-science"]'` line makes Neo4j **download** the GDS jar on startup, and this box's security group restricts egress. If startup hangs or the log shows a failed fetch, that's the blocker — either mount a pre-downloaded GDS jar into `/plugins` (add `-v $PWD/neo4j/plugins:/var/lib/neo4j/plugins` and drop the jar there) or fall back to the K=2 proxy in §4b, which needs no plugin. Check with:

```bash
docker logs retracerx-neo4j 2>&1 | grep -i "gds\|graph-data-science\|plugin"
```

Once it's up, confirm GDS loaded before running the WCC query:

```cypher
RETURN gds.version();
```

If that returns a version, `a8_reachability.py` will run as written. If it errors with "unknown function," the plugin didn't load and you're on the proxy path.

Separately, unrelated to GDS: the entrypoint reclaimed `neo4j/import` as uid 7474 on this fresh start. That doesn't affect the reachability query (it reads the live store), but you'll need `sudo chown -R "$(id -u):$(id -g)" neo4j/import` before any future CSV re-emit.
````

The last paragraph speaks of the new start before it had happened (Part 2, §8.5 #24).

### E2 — The answer on the excerpt, and what the complete script adds (turn 15)

Before the script was written:

````text
Straight answer: no, it's an excerpt, not complete — the top comment says `(excerpt)`, and it deliberately elided the imports, the actual WCC Cypher (I referenced "the WCC query above" instead of inlining it), the per-split re-run, and the parquet freeze. The A7 script has no GDS lines because A7 never touched Neo4j at all — it's pure Polars over the holdout/edge files. GDS enters only at A8's D35 reachability step, which is the one piece of Phase A that has to query the live filtered graph. So there was no prior script to inherit those lines from.

Here's the complete, runnable version:
````

After it was delivered:

````text
What the excerpt was missing and this now includes:

The **actual WCC Cypher** inlined (`Q_UNREACHABLE`) — the two-stream form that collects the small set of component ids containing a DIS, then returns DRG nodes whose component isn't in that set. Component *ids* (ints) are collected, never nodes, so it stays cheap.

The **filtered-store guard** you were sanity-checking manually — it asserts the live relationship count is 21,733,867 before doing anything, so a wrong bind mount fails loud instead of silently producing a meaningless "everything reachable" result.

**Both guards** we discussed, wired as code rather than prose: Guard 1 (hard) asserts unreachable ⊇ edgeless and dies listing offenders if not; Guard 2 (warn) flags the `unreachable == edgeless` case, which is the tell that WCC only recovered the floor and missed the `DRG-DRG`-only population — the whole reason you're running WCC.

The **per-split re-run** (drug_cold / random differ from disease-cold's 13) and the **pre-flight cross-check** against `holdout_positives_unscoreable_drugs.csv`.

The **freeze + hygiene**: `a8_unreachable_drugs.parquet` with membership flags, the reachable-only `candidate_whitelist_reachable.csv` (the declare-and-drop side of D35), and `a8_reachability.json` with all counts.

Two things to check before you run it. It uses the `neo4j` Python driver (6.2.0, already in `.venv-data` per STATUS §2), so no new install. And it does `gds.graph.drop(GRAPH, false)` at both top and bottom, so it's safe to re-run and won't leave a projection holding heap — meaning you don't need to run the raw `CALL gds.graph.project(...)` yourself first; the script owns the full project→WCC→drop cycle. If you already projected `okg_filtered` manually to eyeball the counts, the leading drop will just clear it and re-project.

Save it as `scripts/a8_reachability.py` (the how-to and run-order reference that path), then:

```bash
python scripts/a8_reachability.py
```

One expectation to hold it to: `whitelist_unreachable` should come back **≥ 86** — larger than the edgeless floor, because it catches whitelist drugs that have edges but no path to any DIS. If it prints exactly 86, that's Guard 2's warn case and worth investigating before you trust the clean whitelist.
````

On two statements of the first paragraph, see Part 2, §8.5 #11 and #13.

### E3 — The reading of the reachability result (turn 17)

````text
That's a clean, meaningful result — and it validates exactly why D35 wants WCC over the edgeless floor.

The core finding is the gap. Edgeless (degree-0 in the filtered graph) came back at **4,333**, which reconciles to the E27 count precisely — that's your confirmation the filtered store is the right one and the degree query agrees with A3 Step 5. But WCC found **6,801** unreachable, so **2,468 drugs have edges yet no path to any DIS node** (DRG-DRG-only, or wired only to genes that touch no disease). Those are the population the edgeless count silently missed, and Guard 2's strict-larger condition is satisfied, so WCC did its job rather than just re-deriving the floor.

Where it bites, quantified:

Whitelist went **86 edgeless → 135 unreachable** — 49 candidate drugs that can never produce an answer but aren't degree-0. Left in, they'd have depressed recall by inflating the denominator with guaranteed non-answers. The clean whitelist (1,565) removes exactly those. Disease-cold holdout went **13 → 23** unavoidable misses; drug-cold 16, random 20 — each split differs, as expected, because the held-out drug sets differ.

A couple of things to note, both benign:

The projection reported **190,532** nodes, one more than the graph's 190,531. That's the `(:_Meta {singleton:true})` variant marker from A3 — it sits in its own singleton component with no DIS, but it carries no `DRG` label so it's excluded from the unreachable result and doesn't perturb anything. The `43,467,734` rels is exactly 2× stored, confirming the undirected projection.

The `gds.graph.drop` deprecation warnings are cosmetic — GDS 2.13 flags a deprecated `schema` field in the procedure's return shape; the drop still executes (you can see the re-project succeeded and heap was released). Nothing to fix.

For closing out, one asymmetry to make explicit in how you consume these outputs, because the script treats the two sides differently on purpose: **drop** the 135 unreachable from the candidate whitelist for the eval (use `candidate_whitelist_reachable.csv`), since they're guaranteed non-answers that only distort the denominator — that's the D35 hygiene decision, already recorded as `"DROP"` in the json. But **do not drop** the unreachable holdout positives (the 23/16/20); keep them in the test set and report them as a coverage ceiling. Removing them would inflate recall in the opposite direction — they're unavoidable misses, a property of the data, not model failures.

That was the last measurement A8 owed. Phase A's Definition of Done is now fully green: the KGE triples are emitted and verified (21,728,106), and the reachability/whitelist-hygiene deliverable is frozen. The remaining work is bookkeeping — update the status doc to mark A8 ✅, add these reachability facts (6,801 / 4,333 / 135 / 23-16-20) and the D35 resolution to §3–§5, log `a8_reachability.py` and its three artifacts, close the `[V→eval]` and `[decide] whitelist hygiene` items in §7, and add the changelog row. After that, everything Phase D and the agent eval read from is frozen.
````

This is where the two halves of D35's resolution are stated (Part 2, §8.5 #8).

### E4 — The hand-over of the status update (turn 19)

Before the file was written:

````text
I'll produce the A8-completion update as a drop-in extension to the living document — section-keyed blocks (§1, §3, §4, §5, §6, §7, §8, §10) that follow the doc's own update convention (never delete superseded rows; mark them and point forward), plus a dedicated block for the errors/inconsistencies you asked me to surface as separate points.
````

After it was delivered:

````text
This is the A8-completion update, written as drop-in section edits (§1, §3, §4, §5, §6, §7, §8, §10) that advance the living document to Phase A complete, following its own convention (mark-and-point-forward, never delete). Rather than regenerate all 782 lines and risk transcription errors in the existing content, I kept it to the exact edits — that's what a careful handover would hand over, and it keeps every prior number intact.

**What it records as done:** A8 flips to ✅ and the Definition of Done goes all-green. The measured facts are woven into §4 (KGE: 21,728,106 emitted, 50 composite relations, 5,761 self-loops dropped; reachability: 6,801 unreachable, 135 whitelist, 23/16/20 per split), with the new decisions D-A8-1/2/3 and the D35 resolution in §3, new scripts/artifacts in §5, all A8 open items closed in §7, and the changelog row in §10.

**The errors and inconsistencies you asked for, as separate points** — collected in §C with backing errata E28–E30:

- **C-1** the status board mislabelled the A8 deliverable as ~21,733,867; that's the join-proof count, the emitted file is 21,728,106 (self-loop drop). Same shape as the A7-1 failure — a count measured before a transform labelling the quantity after it.
- **C-2 / E28** the how-to v2 A8 code block emits bare `relation`, which would have trained Phase D on ~33 conflated relations instead of 50, silently merging PWY-GEN and GEN-GEN interactions. It's the one place the otherwise-authoritative "how" doc is wrong.
- **C-3** the inference-exclusion chain (982 → 4,333 → 135) — Phase D must exclude the 135 unreachable, not the 86 edgeless and not the 982 LCC-outsiders. Four integers, four scopes.
- **C-4 / A8-3** the reachability script shipped as an excerpt; now complete.
- **C-5** the GDS `gds.graph.drop` deprecation is cosmetic, not a failure.
- **C-6 / E29 / E30** the "edgeless" word has meant three different things (LCC-outsider / filtered-degree-0 / no-DIS-path) — always attach the scope; and the Neo4j store is 190,532 nodes (the `:_Meta` marker), not 190,531 — both correct at their scope, flagged so it's not read as drift.

The one substantive thing worth your judgment before merging: **C-2/E28** is a correction to the how-to v2, not just the status doc. If you want v2 to stay the single source of truth for "how," its A8 code block should be patched to composite relation — I can produce that one-block diff if you'd like, so v2 and the status doc don't disagree.
````

The closing offer was not taken up. Later status (not from this chat): the user took this file and
the status document to another chat (A8x record).

### E5 — Is 217 enough? (turns 20–21)

The user's question (turn 20):

```text
For this question: "is 217 enough to detect a real agent‑vs‑baseline difference, or should the holdout be enlarged before C's final run?"  Is there a statistical test to determine if 217 is enough?  Or how many more than 217 is required for the paired agent‑vs‑baseline delta on identical pairs to have any power?
```

The reply (turn 21), whole:

````text
Short answer: there's no test that tells you "217 is enough" from the number 217 alone — sufficiency is a power calculation, and it needs an assumed (or piloted) effect size. But the more important point is that **217 is not your effective sample size for a paired test.** The effective n is the number of *discordant pairs* — the positives where the agent and baseline disagree — and everything hinges on that.

**Why the paired design changes the denominator.** If the outcome per pair is binary (hit / miss at some k), the right test is **McNemar's test** — the paired-binary analog of a proportion test. Lay the 217 pairs in a 2×2 of (agent hit?) × (baseline hit?): the *concordant* cells (both hit, both miss) carry zero information about which system is better, so McNemar throws them away and tests only the *discordant* pairs — the b = "agent hit, baseline missed" against the c = "agent missed, baseline hit." Conditional on the discordant count n_disc = b+c, the test is just a binomial test of b against 0.5. So your power is driven by n_disc, which is 217 × (discordance rate), not by 217.

**How many discordant pairs you need** (two-sided α=0.05, 80% power), as a function of how lopsided the disagreements are — p_A being the share of discordant pairs that favor the agent:

| agent wins this share of disagreements (p_A) | discordant pairs needed |
|---|---|
| 0.60 | ~194 |
| 0.65 | ~85 |
| 0.70 | ~47 |
| 0.75 | ~29 |
| 0.80 | ~19 |

**Translating to total pairs** requires the discordance rate π (how often the two systems disagree at all), which you can't know until you run them — total = discordant ÷ π:

| | π = 0.15 (mostly agree) | π = 0.25 | π = 0.40 (disagree often) |
|---|---|---|---|
| p_A = 0.65 | 567 | 340 | 213 |
| p_A = 0.70 | 313 | 188 | 118 |
| p_A = 0.75 | 193 | 116 | 73 |

So 217 is comfortably enough if the systems disagree reasonably often (π ≥ ~0.25) **and** the agent clearly wins those disagreements (p_A ≥ 0.70). It's underpowered if they mostly agree (π ≈ 0.15) unless the effect is large. You can see why the raw count can't answer the question: the two quantities that decide it are properties of the *result*, not the *sample size*.

**The move that dominates enlarging blind.** It's a paired design, so you have to run both systems on the 217 anyway. Do that first, read off b and c, and run **McNemar's exact test** (exact, not the chi-square approximation, because your discordant count will be small). Then:

- If it's significant, you're done — 217 was enough, regardless of how small it felt.
- If it's not significant but trending, use the *observed* b, c to compute exactly how many more pairs you'd need (plug the observed p_A and π into the tables above). This is a two-stage / internal-pilot design and it's strictly better than picking a bigger holdout in the dark, because you're extending against a measured discordance rather than a guessed one.

**If your metric is continuous** (per-pair MRR, recall@k, rank) rather than binary, the paired test is a **Wilcoxon signed-rank** (or paired t) on the per-pair differences, and power runs off the standardized paired effect d_z = mean(difference)/SD(difference): roughly n ≈ (1.96+0.84)²/d_z². That gives ~199 pairs for d_z=0.20, ~90 for 0.30, ~34 for 0.50 — so 217 powers you down to about d_z ≈ 0.19 (small-to-moderate). Wilcoxon costs ~5–15% more n than the t-test but protects you against the heavy-tailed rank differences you'll actually have.

Three caveats specific to your setup, each of which *shrinks* the honest 217:

**Clustering.** If the 217 graph-independent positives span far fewer than 217 distinct drugs (one drug appearing across several diseases), outcomes within a drug are correlated and your effective n is 217 ÷ design effect, where design effect = 1+(m̄−1)ρ (m̄ = average pairs per drug, ρ = intra-drug correlation). 217 positives across ~100 drugs at ρ=0.3 drops you to an effective ~160. Worth counting the distinct drugs before trusting 217.

**Reachability.** Some of those 217 may involve drugs in your 135 unreachable / 23-16-20 per-split unreachable sets — guaranteed misses for *both* systems, so they land in the concordant "both miss" cell and contribute nothing. Intersect the 217 against `a8_unreachable_drugs.parquet` first; the real powered set is 217 minus those.

**Multiplicity.** If you test multiple k and multiple metrics, correct α (Holm is fine), which raises every number in the tables. Decide one primary endpoint in advance to keep 217 viable.

Given that 217 is only 5.5% of evaluable positives, materially enlarging the *graph-independent* subset likely means enlarging the whole evaluable set — expensive and maybe not available. So the realistic recommendation is: run C on the 217, read the discordance, and let McNemar's exact result plus the observed p_A/π tell you whether you're done or exactly how far short you are — rather than committing to a larger holdout before you have that measurement. If you'd rather frame it as estimation than as a yes/no test, report the McNemar confidence interval on the paired hit-rate delta and ask whether that interval is tight enough to act on; with few discordant pairs it will be wide, which is itself the honest answer.

This is general methodology, not specific medical or regulatory advice — if C's result feeds anything with a formal statistical-analysis-plan requirement, the endpoint and α-spending should be pre-registered before you look at the 217.
````

The chat ends here. Later status (not from this chat): the Phase C status document records a
"Holdout-size decision" against enlarging the disease-cold holdout; the Phase D status document
gives the graph-independent positives inside the three splits as 38, 31 and 24 (Part 3, §12.3 R14).
