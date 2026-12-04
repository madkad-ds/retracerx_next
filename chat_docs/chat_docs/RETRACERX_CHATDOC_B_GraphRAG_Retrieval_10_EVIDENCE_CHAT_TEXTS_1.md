# ReTraceRx — Conversation record: Phase B (Graph-RAG retrieval) — Part 10 of 12: evidence — texts that exist only as chat messages, turns 19–73

Word-for-word material for the Phase B conversation record (Parts 1 to 5). Nothing here is new
analysis, and everything is reproduced as the chat left it.

## Appendix E — Texts that exist only as chat messages

Reproduced with their own markup. Each is the assistant's reply at the turn named, or the part of
it outside the tool calls and outside what stands elsewhere in this record. Thirty of the 71
replies are here (E1–E13 in this part, E14–E23 in Part 11, E24–E30 in Part 12): the ones that
carry the reasoning behind a decision, the reading of a result, or advice for later work. The
other 41 are summarised and quoted in the turn log (Part 1, §4), and their commands are in
Appendix D (Part 9).

The replies stand as written. Some of their statements were corrected later in the chat (Part 4,
§8.3); on others the documenter has remarks (Part 4, §8.5). Inside these texts, [V], [I] and [U]
have the project's meaning. The user's messages they answer are in Part 1, §3.2. A line in square
brackets inside a text is the documenter's: it marks what was left out at that place (a tool call,
a file, commands).

### E1 — Reading of the first B1 run; the four synonym scopes (turn 19)

Whole.

````text
This looks right, and one number is a strong correctness signal: **25,348 after OBA drop reconciles exactly to A6's non-OBA `disease_xwalk`** — so the label filter and OBA exclusion are behaving. The 4-node gap between `name=25344` and 25,348 is the 4 NULL-name DIS nodes Phase A §4 records; expected.

One real issue to fix before B2, though — **synonym scope**. Your blob exposes OBO synonym scopes separately (`exact_/broad_/narrow_/related_synonyms`), and my regex harvested all four. For entity linking that hurts precision:

- **`exact_synonyms`** — equivalent to the concept, safe.
- **`broad_synonyms`** — *broader* than the node (node "type 2 diabetes" may list "diabetes"). Linking query "diabetes" → the T2D node is wrong.
- **`narrow_/related_synonyms`** — narrower/loosely-related, similarly imprecise.

That over-inclusion is a big part of your **2,879 ambiguous surfaces**. Standard biomedical-linking practice is name + exact only.

Also, two *recall*-bearing fields the regex missed because they don't match `syn|alias`: **`concept_names`** and **`snomed_full_names`** — high-quality clinical surface strings worth adding.

So I'd rescope to: `name` + `exact_synonyms` (+ optionally `concept_names`, `snomed_full_names` for recall), drop broad/narrow/related, and record the scope in `src` (e.g. `synonym:exact`) so B2 can weight matches into `link_score` rather than treating all surfaces as equal.

Want me to patch `b1_build_link_dict.py` to do exactly that (explicit scope allow-list + scope-tagged `src`)? It's a ~15-line change.
````

### E2 — Reading of the second run; two options for EFO/MONDO twins (turn 23)

Whole.

````text
This is a clean, correct B1. Everything reconciles:

- **Nodes unchanged (25,344 distinct), surfaces down** — you dropped surface *forms*, not diseases, exactly as intended. The 24,934 broad/narrow/related surfaces skipped are the imprecise ones removed on purpose.
- **Ambiguity 2,879 → 2,494.** The ~385 drop is the broad/narrow collisions clearing out. The residual 2,494 is expected and largely structural: EFO and MONDO both cover the same conditions (11,960 + 11,724 nodes), so a shared exact name legitimately points at two nodes. That's not noise to eliminate — it's precisely what the contract's `alternatives` field carries so the agent disambiguates.
- **The recall extras earned their keep modestly** — `concept_name` 481, `snomed_full_name` 37. Small but free precision-safe surfaces; fine to leave on.

One judgment call worth surfacing now, since it belongs to B2/B3 not B1: that EFO↔MONDO duplication means a single query can legitimately link to two graph nodes that are the *same disease*. You have `a6_disease_collapse.parquet` (the 21 multi-node CUIs A6 already resolved) — but that only covers CUI-keyed collapses, not the general EFO/MONDO overlap. Two clean options for B2, no need to touch B1:

1. **Return both as `alternatives`** and let the agent/verifier pick — simplest, matches the contract as frozen.
2. **Prefer one ontology deterministically** at link time (e.g. MONDO > EFO, mirroring A6's `prefix EFO>MONDO` tiebreak in D25 — note A6 went the other way, so pick one and log it) when the two nodes are genuinely the same concept.

I'd go with option 1 for the MVP — it's already in the contract, and forcing a merge risks linking to a node with worse graph connectivity than its twin. B1 is done; this is a B2 disambiguation-policy decision to record when you build the linker.

Nothing left to fix here. Ready for B2.
````

### E3 — B0 and B1 closed; what option 1 means for the linker (turn 25)

Whole.

````text
B0 and B1 are both done and gated. Quick confirmation everything landed right: `norm_column_used: id_norm` means the colon-form CURIE came from the real derived column (not a fallback derivation), parse errors are 0, and the spot-check resolves "type 2 diabetes" → `MONDO_0005148` / `MONDO:0005148` with the graph_id/curie split intact. `requirements-phaseB.lock` written without touching Phase A's lock, SapBERT cached. Clean.

**Recorded: EFO/MONDO disambiguation = option 1** (return competing nodes as `alternatives`, agent picks). Log this in your B2/Phase-B decisions register when you get there — it's the counterpart to A6's D25, but where A6 *collapsed* CUI-keyed duplicates deterministically, B2 deliberately *does not* collapse the general EFO/MONDO overlap; it surfaces both and defers to the reasoner.

Two concrete implications for B2 so the decision is actionable, not just noted:
- `link_entity` returns not just the top hit but **all nodes whose surface matches within a margin of the best** (exact-tie, or embedding score within ~ε of top). The best becomes `query_disease.{graph_id,curie}`; the rest populate `alternatives` with their own `link_score`. An empty `alternatives` is the common case; a populated one is the EFO/MONDO (or genuinely ambiguous) case.
- Because a query can resolve to two nodes with *different graph connectivity*, don't let the linker's tiebreak silently pick the worse-connected twin — carry both and let B3 retrieval + B4 ranking reveal which one actually has mechanistic paths. That's the whole reason option 1 beats a forced merge for the MVP.

Nothing outstanding on B0/B1. Ready for B2 (the three-layer linker: exact → fuzzy → SapBERT/FAISS) whenever you want to start it.
````

### E4 — B2: design choices, and the closing question (turn 29)

The part of the reply after the steps and the two scripts. The run order is App. D3.

````text
## Design choices worth flagging

- **Signature changed on purpose.** The how-to's `link_entity → (curie, score)` is superseded by returning the full contract block (`text/graph_id/curie/link_score/alternatives`). That's strictly more useful — it feeds `query_disease` directly and carries the disambiguation set — and it's what B6 packages.
- **Scope folds into score.** Exact-name = 1.00, exact-synonym = 0.98, concept/snomed name = 0.95; fuzzy is capped at 0.95 so it can never outrank a real exact hit; embedding uses raw cosine. This is the concrete payoff of B1's scope-tagging — a name match wins ties over a synonym match.
- **Two escalation thresholds are the tuning knobs**, both surfaced as args: `FUZZY_MIN=90` (how forgiving the fuzzy layer is) and `EMB_THRESHOLD=0.85` (below which an embedding hit refuses to auto-link). If B7 recall later shows the linker is the bottleneck, these are what you move — not the model.
- **Encoder is lazy.** SapBERT loads on the *first* embedding fallback, so importing `link_entity` into Phase C is cheap, and exact/fuzzy queries never touch the GPU.

One thing to decide when you wire B3: the linker can hand you a primary `graph_id` **plus** non-empty `alternatives`. For the MVP I'd retrieve candidates for the **primary only** and let the agent consult `alternatives` if the paths look thin — running B3 across every alternative multiplies graph traversal for little MVP gain. But that's a B3/B4 policy call; the linker deliberately gives you both so the choice stays yours.
````

### E5 — Reading of the linker's self-test (turn 31)

Whole. The one-line change it offers was not applied (Part 4, §9 #10).

````text
The linker is behaving correctly across all three layers — and it's actually outperforming my predictions in one spot: **`T2DM` resolved via *exact*, not fuzzy**, which means the abbreviation is sitting in the dictionary as an `exact_synonym`. That's the payoff of keeping exact-synonyms in B1. `type 2 diabetes` at 0.98 is also right, not a bug: it matched a synonym (the node's canonical `name` is "type 2 diabetes mellitus"), so the synonym-scope score of 0.98 is exactly what should fire. `asthma` at 1.00 is a clean canonical-name hit.

Two real findings and one reproducibility nit:

**1. `sugar diabetes` — right answer, rejected by 0.001.** The top embedding hit is "diabetes mellitus" at 0.8403, which is *correct*, but it's a hair under `EMB_THRESHOLD=0.85` so it refuses to auto-link. The gate did its job (it's the same gate that correctly kills `nonsense zzzq disease` at 0.6966), but this shows 0.85 is slightly tight. **Don't hand-tune it from this one anecdote** — it's a B7 parameter, set on holdout recall@K, per the how-to. And note the graceful degradation: `graph_id` is null but the correct node is rank-1 in `alternatives`, so Phase C's agent isn't stuck — it has the candidate and can proceed. A null primary means "you decide," not "no answer."

**2. `diabetis` typo — missed by both fuzzy and embedding.** This is a genuine hard case, and the cause is structural: there's no bare "diabetes" surface in the dict (canonical is "diabetes mellitus"), so a single-word typo scores `token_sort_ratio("diabetis", "diabetes mellitus")` ≈ 65–70 — well under `FUZZY_MIN=90` — and SapBERT embeds the non-word weakly (0.671). Fixable with a `partial_ratio` scorer or a lower fuzzy floor, but both raise false-match risk. I'd leave it for the MVP and note it in B7 error analysis.

**3. Nit — the EFO/MONDO tie primary is index-order-dependent.** In `sugar diabetes`, "diabetes mellitus" appears twice (MONDO_0005015 and EFO_0000400), both at 0.8403. On an exact tie, whichever the loop hits first becomes primary — which is the same "row order must not decide the representative" hazard A2/A4/A6 fought (D18). One-line fix for a deterministic, reproducible primary:

```python
ranked = sorted(cand.values(), key=lambda c: (-c["score"], c["graph_id"]))
```

That breaks score-ties by `graph_id` ascending, so `EFO_…` wins over `MONDO_…` over `Orphanet_…` — which happens to align with A6's EFO-first tiebreak in D25. Want me to patch `b2_link.py` with it?

The reframe that matters for calibration: your selftest probes are deliberately adversarial (lay terms, a typo, garbage). **Real B7 queries are OptimusKG disease *names*** — the holdout diseases are graph nodes with canonical labels — so exact/fuzzy will carry the vast majority and the embedding threshold will bite far less often than these six probes suggest. Tune `FUZZY_MIN` and `EMB_THRESHOLD` once, on B7 recall, rather than against anecdotes now.
````

### E6 — Reading of the two queries; B2 closed (turn 33)

Whole.

````text
Both of these are the linker working exactly as designed — and together they make the case for the option-1 contract better than any explanation could.

**`chronic kidney disease`** is the canonical EFO/MONDO twin scenario: perfect 1.0 on both `MONDO_0005300` (primary) and `EFO_0003884` (alternative). This is precisely why we chose option 1 over a forced merge — both nodes are legitimately "chronic kidney disease," they may have *different graph connectivity*, and rather than the linker gambling on which twin has the better mechanistic neighbourhood, it hands both to B3/B4 and lets *retrieval* reveal which one actually has paths. Note this is also the tie where primary-vs-alternative is currently index-order-dependent (the fix I flagged last turn: `key=lambda c: (-c["score"], c["graph_id"])` would make EFO win deterministically here).

**`hydradendritis supparativa`** — a double misspelling of "hidradenitis suppurativa" — is a genuinely impressive save. Both fuzzy and exact miss it (two typos across two words), but **SapBERT's embedding pulls the correct node to rank-1 at 0.7992**, because it was trained so that surface variants of a concept sit close in vector space. That's the whole reason Layer 3 exists. It landed under `EMB_THRESHOLD=0.85` so `graph_id` is null — but the right answer is sitting at the top of `alternatives`, so Phase C is not blocked. Graceful degradation, again.

The pattern across all your probes is consistent and healthy: **the linker never confidently links to the wrong node.** It either nails it (exact/fuzzy) or, when uncertain, refuses the primary and parks correct candidates in `alternatives` for the agent. That asymmetry — high precision on auto-links, recall preserved via alternatives — is exactly what you want feeding a downstream reasoner, because a confident wrong link poisons everything after it, whereas a null-with-candidates just defers one decision.

One calibration note this second case reinforces: 0.7992 for a correct-but-misspelled match, versus 0.6966 for genuine garbage (`nonsense zzzq`), shows there's real signal in that 0.70–0.85 band. When you tune on B7, consider whether a **middle tier** earns its place — e.g. auto-link above 0.85, return-as-alternatives-only below 0.70, and *flag for agent confirmation* in between — rather than the current single hard cutoff. But that's a B7 decision on holdout data, not something to hand-set now.

B2 is done and the three layers are demonstrably covering their intended cases. Ready for B3 (metapath-constrained retrieval) whenever you want to start — and that's where the primary/alternatives distinction stops being academic and starts driving actual Cypher.
````

### E7 — B3: what to watch, and why it is built this way (turn 35)

The closing part of the reply. Its opening is App. A5; the run order is App. D4.

````text
## What to watch, and why it's structured this way

- **The metapath config fails loud on purpose.** If your `mech_relations` match zero real types, `_load()` raises rather than returning an empty result set — because a silent empty retrieval looks identical to "this disease has no candidates" and would quietly zero your B7 recall. That's the single most likely B3 failure mode, so it's guarded explicitly.
- **The reachable whitelist (1,565), not the raw 1,700.** This is D35/C-3 hygiene: the 135 unreachable drugs can't have a path anyway, so including them only inflates the candidate denominator B7 divides by. If `candidate_whitelist_reachable.csv` isn't at `data/holdout/`, point `WHITELIST` at wherever your A8 bundle put it.
- **Undirected traversal is deliberate, not lazy.** Your 13 undirected labels are stored single-orientation (D16), so a directed `>` filter would silently miss half the graph. The how-to's watch-out about `-[]-` inflating paths is real, but here the composite-type whitelist + hub blacklist + hop cap + `NODE_PATH` uniqueness do the constraining instead. Per-predicate direction is the documented refinement if B7 shows path noise.
- **B3 returns raw paths, not the contract.** Each path carries `node_ids`/`node_names`/`node_labels`/`rel_types`/`rel_relations`/`rel_starts` — `rel_starts` is there so B5 can orient each triple *along the path* (stored orientation may run either way for undirected edges), and `rel_types` (composite) + `rel_relations` (bare) give B5 both the verifier-grade type and the readable relation. B4 ranks these; B5 serializes into `path_id`/`triples`/`nl_evidence` and joins `sources` from `canon_edges` (which Neo4j doesn't carry — D15).

One tuning note for when you hit B7: if a common disease returns *zero* candidates, the cause is almost always the metapath type set (Step 1) or too-aggressive hub pruning (Step 2) — not the hop count. Resist raising `max_level` to 4 first; that's where path explosion lives.
````

### E8 — The log read as a clash between APOC and GDS (turn 43)

Whole. The second of three explanations (Part 4, §8.2).

````text
Now the log is unambiguous, and it's **not** a version mismatch — it's a **classpath dependency clash**. APOC's config loader calls `commons-lang3`'s `ObjectUtils.getIfNull(...)` (added in commons-lang3 3.14), but an **older commons-lang3 is shadowing it** on the plugin classpath. Look two lines up in your log: `Building Graph Data Science Extras extension...` — **GDS is the other plugin in `/plugins`, and it ships the old commons-lang3.** APOC + that GDS build can't coexist as-is. (This is why matching the APOC version didn't help — the jar is fine; the shared library is the problem.)

Good news: GDS's job here is done. Its only role was A8 WCC reachability, which is **frozen** (`a8_reachability.json`, `candidate_whitelist_reachable.csv`). B3 needs APOC, not GDS. So the clean unblock is to take GDS out of the classpath.

**Confirm what's in plugins:**
```bash
docker exec retracerx-neo4j ls -la /var/lib/neo4j/plugins
docker exec retracerx-neo4j bash -lc 'find / -name "commons-lang3*.jar" 2>/dev/null'
```
You'll see the APOC jar, a GDS jar (`*graph-data-science*` / `*gds*`), and likely two commons-lang3 versions.

**Move GDS aside and restart** (adjust the glob to the real filename from the `ls`):
```bash
docker exec retracerx-neo4j bash -lc '
  mkdir -p /var/lib/neo4j/plugins_disabled
  mv /var/lib/neo4j/plugins/*graph-data-science*.jar /var/lib/neo4j/plugins_disabled/ 2>/dev/null
  mv /var/lib/neo4j/plugins/*gds*.jar               /var/lib/neo4j/plugins_disabled/ 2>/dev/null
  ls /var/lib/neo4j/plugins'
docker restart -t 120 retracerx-neo4j
sleep 20 && docker logs --tail 25 retracerx-neo4j
```
You want the log to reach `Bolt enabled on 0.0.0.0:7687` with no `ApocConfig … failed to initialize`. Then:
```bash
source scripts/neo4j_env.sh          # should print APOC: 5.26.x  |  types: 50
```

Three notes:

- **Nothing is lost.** GDS output is frozen artifacts on disk; the jar just moves within the container's writable layer (survives restart/stop/start, not `docker rm`). To re-enable GDS later: `mv` it back and take APOC out — the two don't get along in this pairing.
- **If you genuinely need APOC *and* GDS together** (you don't for B3), the proper fix is a GDS build that shades commons-lang3, or dropping a commons-lang3 ≥3.14 jar into `/plugins` so the newer method resolves — fiddlier, and not worth it for the MVP. Park it.
- **Don't fall back to pure-Cypher variable-length paths** to avoid APOC. `MATCH (d)-[*2..3]-(:DRG)` loses the bounded `limit`, `blacklistNodes`, and `NODE_PATH` controls that keep the 21M-edge traversal from exploding — APOC `expandConfig` is doing real work there.

Once the preamble pings green, `python scripts/b3_discover_types.py` runs and hands you the real relation names to validate `mech_relations`.
````

### E9 — GDS in the log again: a newer APOC jar (turn 55)

Whole. The third explanation, and the commands that led to a running server.

````text
That changes the diagnosis completely. **GDS is loading even on stock `neo4j:5-community`** (`Graph Data Science extension built`) — so GDS is not a plugin jar you added; it's **baked into the official image**. That means removing GDS the way we were trying can't work, and the version-mismatch theory was wrong. The real problem is simpler and fixable without touching GDS:

**Your APOC jar is too old for its own commons-lang3 dependency.** `apoc.ApocConfig` calls `ObjectUtils.getIfNull`, but the commons-lang3 on the classpath (shipped by the image/GDS) doesn't have it. APOC **5.26.2 is an early patch**; later 5.26.x patches were rebuilt against the newer commons-lang3 and don't call the missing method. So: don't remove GDS — **upgrade the APOC jar to the newest 5.26.x**.

First stop the flapping container so it isn't restart-looping while you swap the jar:
```bash
docker stop -t 120 retracerx-neo4j 2>/dev/null; docker rm retracerx-neo4j 2>/dev/null
```

Find the newest APOC on the 5.26 line and install *that* into the host plugins bind:
```bash
# reclaim the bind (entrypoint chowned it to uid 7474)
sudo chown -R "$(id -u):$(id -g)" /home/ec2-user/retracerx/neo4j/plugins
rm -f /home/ec2-user/retracerx/neo4j/plugins/apoc-core.jar

# list available 5.26.x APOC releases, newest first
curl -s https://api.github.com/repos/neo4j/apoc/releases \
  | grep -o '"tag_name": "5\.26\.[0-9]*"' | sort -t. -k3 -n | tail -5
```
Take the highest tag it prints (e.g. `5.26.12` — use whatever is actually newest), then:
```bash
APOC_VER=<newest_5.26.x>
curl -fL -o /home/ec2-user/retracerx/neo4j/plugins/apoc-core.jar \
  "https://github.com/neo4j/apoc/releases/download/${APOC_VER}/apoc-${APOC_VER}-core.jar"
ls -la /home/ec2-user/retracerx/neo4j/plugins
```

Recreate from the stock image (GDS baked in is fine now — APOC will coexist once it's the newer build):
```bash
docker run -d --name retracerx-neo4j \
  -p 7474:7474 -p 7687:7687 \
  -v /home/ec2-user/retracerx/neo4j/data:/data \
  -v /home/ec2-user/retracerx/neo4j/import:/var/lib/neo4j/import \
  -v /home/ec2-user/retracerx/neo4j/plugins:/var/lib/neo4j/plugins \
  -e NEO4J_AUTH=neo4j/retracerx \
  -e NEO4J_server_memory_heap_max__size=4G \
  -e NEO4J_server_memory_pagecache_size=4G \
  neo4j:5-community
sleep 20 && docker logs --tail 30 retracerx-neo4j | grep -iE "bolt enabled|apoc|getIfNull|error"
```

Want: `Bolt enabled`, **no** `getIfNull`. Then `source scripts/neo4j_env.sh` → `APOC: 5.26.x | types: 50`.

If the newest 5.26.x APOC *still* throws `getIfNull` (possible if this image ships an unusually old commons-lang3), the definitive fix is to force a modern commons-lang3 onto the classpath by dropping it in the same plugins dir:
```bash
curl -fL -o /home/ec2-user/retracerx/neo4j/plugins/commons-lang3-3.14.0.jar \
  "https://repo1.maven.org/maven2/org/apache/commons/commons-lang3/3.14.0/commons-lang3-3.14.0.jar"
docker restart -t 120 retracerx-neo4j
```
That supplies the `getIfNull` method APOC needs, regardless of what GDS bundled. Try the APOC upgrade alone first; add the commons-lang3 jar only if it persists. Paste the next log grep and we'll know in one step.
````

### E10 — The detour closed; housekeeping (turn 57)

Whole.

````text
That's it — `Bolt enabled on 0.0.0.0:7687` with **no** `getIfNull`/`ApocConfig` error. The newer 5.26.x APOC was rebuilt against the commons-lang3 the image ships, so APOC and the baked-in GDS now coexist. Confirm the two things B3 actually depends on:

```bash
source scripts/neo4j_env.sh
```
You want `APOC: 5.26.x` and `relationship types: 50` with the `filtered` marker. If both are green, the whole Neo4j detour is closed and you're finally at the B3 starting line.

Then run B3.1, which is the real payoff — it hands you the actual relation names to validate the metapath against:
```bash
python scripts/b3_discover_types.py
```

Three quick housekeeping items now that it works:

- **Record the fix in your status doc.** Root cause: APOC `5.26.2` called `commons-lang3 ObjectUtils.getIfNull`, absent from the commons-lang3 bundled by the stock `neo4j:5-community` image (which bakes in GDS); fixed by upgrading to APOC `5.26.<newer>`. And the latent bug it exposed: **plugins was in the container layer, not a volume** — now a host bind at `neo4j/plugins`, so APOC survives recreate. That's a real erratum against A0's container setup.
- **The plugins bind chowns to uid 7474 on boot** — same footgun as `neo4j/import`. If you ever swap the jar again: `sudo chown -R "$(id -u):$(id -g)" neo4j/plugins` first (never `neo4j/data`).
- **Clean up the wreckage** once you've run a B3 query or two: `docker rm retracerx-neo4j-broken retracerx-neo4j-broken2 2>/dev/null; docker rmi retracerx-neo4j:prefix retracerx-neo4j:scratch 2>/dev/null`.

Once `b3_discover_types.py` prints its `BARE RELATIONS present` list, that's the input to the one real B3 decision left: setting `mech_relations` in `data/retrieval/b3_metapath.json` to your graph's actual drug→gene and gene→disease relation names. Paste that list if you want a hand mapping it to a sensible MVP metapath.
````

### E11 — The 31-type metapath: the reasoning before the file and the notes after it (turn 63)

The reply without its tool calls. Before the file:

````text
This is exactly what I needed, and it resolves the one make-or-break question: **`DIS_GEN__ASSOCIATED_WITH` exists** — that's your gene↔disease bridge (the how-to's mythical `GENE_ASSOCIATED_WITH_CONDITION`). Without it, no path could reach the disease from a gene; with it, the DRG→GEN→DIS backbone closes. You're clear to build the metapath.

Let me map your real graph to a concrete metapath. The mechanistic backbone is:

**DRG → GEN** (drug acts on target): all 22 `DRG_GEN__*` pharmacology edges — TARGET, INHIBITOR, AGONIST, ANTAGONIST, ACTIVATOR, the allosteric/modulator/agonist family, BINDING_AGENT, BLOCKER, CARRIER, DEGRADER, ENZYME, OPENER, RELEASING_AGENT, STABILISER, SUBSTRATE, TRANSPORTER.

**GEN ↔ {GEN, PWY, BPO, CCO, MFN} → …** (target embedded in biology): the `INTERACTS_WITH` family. This is the connective tissue that lets a 3-hop path go drug→gene→(pathway/process/complex/gene)→… when the target isn't *directly* disease-associated.

**GEN → DIS / GEN → PHE → …** (biology reaches the disease): `DIS_GEN__ASSOCIATED_WITH` (the terminus into disease) and `PHE_GEN__ASSOCIATED_WITH` (phenotype route).

**Deliberately excluded, and why it matters:**
- **`*__PARENT` and `*__IS_A`** (`DIS_DIS__PARENT`, `DRG_DRG__PARENT`, `BPO/CCO/MFN/EXP/PHE/PWY/ANA` hierarchies) — pure **ontology structure**. Including `DIS_DIS__PARENT` is the most dangerous: a path could hop disease→parent-disease→gene→drug and "explain" a candidate via taxonomy, not biology. Hard exclude.
- **`DRG_DRG__PARENT` / `DRG_DRG__SYNERGISTIC_INTERACTION`** — drug–drug. A DRG→DRG→GEN→DIS path lets one drug ride another's mechanism; for an MVP that's noise. Exclude.
- **`DRG_PHE__ADVERSE_DRUG_REACTION`** — the isolated RxNorm/MedDRA ADR subgraph (A3 erratum E17), unreachable from the LCC anyway.
- **`EXP_*`** (`EXP_DIS__LINKED_TO`, `EXP_GEN__INTERACTS_WITH`, etc.) — EXP is only 881 nodes; low-value, and `LINKED_TO` is vague. Leave out for MVP; revisit if recall is thin.

Because your config keys off **bare** relation names but `INTERACTS_WITH` (9 composites) and `ASSOCIATED_WITH` (3 composites) span endpoints you *don't* all want, `mech_relations` alone is too blunt — e.g. you want `DIS_GEN__ASSOCIATED_WITH` and `PHE_GEN__ASSOCIATED_WITH` but there's also `DRG_PHE__ASSOCIATED_WITH` (a drug→phenotype edge that shouldn't be a mechanism hop). So I'd switch B3 to filter on **explicit composite types**, not bare relations. That's a tiny, worthwhile change — it makes the metapath exactly what you intend instead of approximately.
````

The file is App. A6. After it:

````text
Place `b3_metapath.json` at `data/retrieval/b3_metapath.json` and the updated `b3_retrieve.py` at `scripts/`. Then:

```bash
python scripts/b3_compute_hubs.py          # if not already done — freeze the hub blacklist
python scripts/b3_retrieve.py MONDO_0005148   # type 2 diabetes, end to end
```

The config gives you **31 explicit composite types** — the exact DRG→GEN→…→DIS mechanism backbone, with ontology hierarchy, drug-drug, ADR, and EXP edges left out. The retriever change means it now validates each named type against the real graph and fails loud if any is absent, so you can't silently mistype one.

Three things worth knowing before you read the first results:

- **`DIS_PHE__PHENOTYPE_PRESENT` + `PHE_GEN__ASSOCIATED_WITH` is a real second route to the disease.** Besides the direct `DIS_GEN__ASSOCIATED_WITH` terminus, a path can go drug→gene→phenotype→disease. I included it because phenotype-mediated links are legitimate mechanism, but keep an eye on it — if early paths look dominated by generic phenotypes, that pair is the first thing to drop.
- **Undirected traversal means the DRG→GEN edges also traverse GEN→DRG.** That's correct here (single-orientation storage, D16) and it's what lets the walk *enter* a gene from the disease side and *exit* to a drug. It also means the same composite type list works regardless of which way the walk runs.
- **First-run sanity, not correctness:** watch for the path count. If `MONDO_0005148` returns a sensible handful-to-dozens of candidate drugs with 1–5 paths each, the metapath and hub pruning are balanced. If it returns *hundreds* of drugs or hits the 30s timeout, a hub slipped through (lower `DEGREE_THRESHOLD` in B3.2); if it returns *zero*, the disease's target genes may be getting pruned as hubs (raise the threshold) — not a metapath problem, since we've now confirmed the terminus edge exists.

Once you see real candidates with mechanism chains printed, B3 is functionally done and the remaining work is B4 (rank the drugs, prune paths) and B5 (serialize to the frozen contract with `sources` joined from `canon_edges`). Paste the first `b3_retrieve.py` output and I'll help you read whether the hub threshold and hop budget are set right before you move on.
````

### E12 — Reading of the hub distribution (turn 65)

Whole.

````text
The distribution is informative, and it exposes one thing worth fixing before you retrieve: **the hub threshold is doing almost nothing for the labels that are actually in your metapath.**

Look at what the 560 blacklisted hubs are: 280 ANA + 6 CCO + 2 MFN = 288 of them are node types your metapath **doesn't traverse** (there's no `ANA_GEN` mechanism edge in your 31 types — ANA only connects via `EXPRESSION_ABSENT/PRESENT`, which you excluded). So blacklisting ANA hubs is harmless but irrelevant. The 78 PHE hubs partly matter (you kept the phenotype route). The ones that genuinely matter are the **194 GEN hubs** — and there the threshold is arguably *too loose*.

Here's the tension in the GEN row: `max=7875, p99.9=3672, p99=2243`. A 3,000 cutoff blacklists everything above p99.9 — only the top ~0.1% of genes. But **p99 is 2,243**, meaning a gene wired to ~2,200 nodes sails through as a legal path intermediate. In a 3-hop drug→gene→gene→disease walk, a couple of 2,000-degree genes in the middle is exactly the combinatorial explosion the hub guard exists to prevent. The promiscuous-gene problem lives in the 2,000–3,000 band you're currently letting through.

Two ways to read this, and I'd do the empirical one:

**Don't retune blind — retrieve first and let path counts tell you.** The whole point of the 30s timeout + `limit: 500` is that an over-loose threshold fails *safe* (slow or truncated), not silently wrong. So:

```bash
python scripts/b3_retrieve.py MONDO_0005148 --show 5
```

Then judge by the output:
- **Sensible (say ≤50 drugs, 1–5 paths each, completes fast):** threshold is fine, ship it, move to B4.
- **Hundreds of drugs, or you hit the timeout, or paths obviously route through the same one or two genes:** lower `DEGREE_THRESHOLD` toward the GEN p99 (~2,200) and rerun the hub build. That's the signal the mid-degree genes are exploding paths.
- **Zero or near-zero:** unlikely now that the terminus edge is confirmed, but if so a target gene got over-pruned — raise the threshold.

One structural note regardless of tuning: consider making the hub threshold **per-label**, since the labels differ by two orders of magnitude (ANA maxes at 56k, PWY at 479). A flat 3,000 is meaningless for PWY (nothing is a hub) and arguably loose for GEN. But that's a refinement — a flat threshold that you've *validated against actual path counts* is a perfectly good MVP. Don't add per-label complexity until a retrieval run shows you need it.

Run the retrieval and paste it — the path-count shape is the real verdict on whether 3,000 is right, and it also tells us if the hop budget and the phenotype route are behaving.
````

### E13 — Reading of the first retrieval (turn 73)

Whole.

````text
B3 is working end to end — 233 candidate drugs, 296 paths, real mechanism chains, fast. The metapath, whitelist termination, and hub blacklist are all doing their jobs. Read the output and there are three signals worth acting on before B4.

**1. Almost everything is a 2-hop `disease → gene → drug` path.** That's the shortest, highest-quality metapath (direct target of a disease-associated gene), and it's good that it dominates. But it means your 3-hop budget (`GEN_GEN`/`PWY_GEN` bridges) is barely contributing here — which is fine for a well-studied disease like T2D with many direct gene associations, but worth remembering: for diseases with few direct `DIS_GEN` edges, the 3-hop paths are what will save recall. Don't judge `max_level: 3` on this one disease.

**2. The candidate list is showing a classic Graph-RAG failure mode: promiscuous-transporter/enzyme paths.** Look at what keeps recurring — `solute carrier organic anion transporter family member 2B1` (SLCO2B1) appears for VALPROIC ACID, PRASTERONE, *and* QUERCETIN. That's a **transport/metabolism gene**, not a disease-mechanism gene. The path "T2D → SLCO2B1 → quercetin" says "quercetin is *transported by* a protein that is *statistically associated with* diabetes" — which is a pharmacokinetic coincidence, not a therapeutic rationale. Same story with `TRANSPORTER`/`ENZYME`/`CARRIER`/`SUBSTRATE` edges generally: they encode "the drug is handled by this protein," not "the drug modulates disease biology." This is exactly the **specificity** signal B4 is meant to penalize — and it suggests a config question now: do you want ADME edges (`TRANSPORTER`, `CARRIER`, `SUBSTRATE`, `ENZYME`) in the metapath at all? For a mechanism-of-action story, I'd consider dropping them to a **second tier** — keep the direct pharmacology (`TARGET`, `INHIBITOR`, `AGONIST`, `ANTAGONIST`, `MODULATOR`, `BLOCKER`, `ACTIVATOR`, the agonist/modulator family) as primary, and either exclude ADME or down-weight it heavily in B4. That's a judgment call, not a bug — flag it for the B4 specificity design.

**3. FOSTAMATINIB at 10 paths, top of the list — but by path count, which isn't yet quality-weighted.** It's a multi-kinase inhibitor, so it hits many disease-associated kinases (MAP2K5, NEK1, …) — genuine target diversity, or just a promiscuous drug racking up paths? That's precisely the primary-vs-support tension B4 exists to resolve: 10 paths through 10 *different specific* kinases is strong; 10 paths through 3 hub-ish genes is inflated. Right now `--show` sorts by raw path count, which is the pre-B4 view.

On the hub threshold from last turn: **3,000 looks fine after all.** No single gene is dominating every path (SLCO2B1 recurs but across only ~3 drugs, not 200), and you didn't time out or return hundreds-of-paths-per-drug. The mid-degree genes aren't exploding the walk. Leave `DEGREE_THRESHOLD=3000`; the ADME-edge noise above is a *predicate-specificity* problem for B4, not a hub problem.

Two cleanups before moving on:
- **Drop the `mech_relations` fallback in `b3_retrieve.py`.** It caused two silent-wrong-path incidents (empty→9 types). With the explicit `composite_types` config working, a missing config should *raise*, not quietly retrieve the wrong metapath.
- **Record the frozen B3 state** in your Phase B status doc: 31-type metapath (list the ADME-vs-pharmacology tiering decision as open), `DEGREE_THRESHOLD=3000` → 560 hubs, reachable whitelist 1,565, `min/max level 2/3`, `limit 500`, `timeout 30s`. And the APOC/plugins erratum from the container saga.

B3 is functionally done. The interesting design work now moves to **B4**, where "233 candidates ranked by raw path count" becomes "top-K ranked by KGE + support + specificity," and the SLCO2B1/ADME paths get penalized out of the top of the list. Want to start B4?
````
