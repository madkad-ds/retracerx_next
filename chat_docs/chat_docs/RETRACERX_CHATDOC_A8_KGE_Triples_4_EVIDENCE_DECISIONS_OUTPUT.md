# ReTraceRx — Conversation record: A8 (KGE triples and DIS-reachability) — Part 4 of 5: evidence — decision content, pasted output, commands

Word-for-word material for the A8 conversation record (Parts 1 to 3). Nothing here is new analysis,
and everything is reproduced as the chat left it.

| appendix | contents |
|---|---|
| **A** | Decision content: the how-to's section on the three decisions and two shorter passages; the query that defines "unreachable"; what the three JSON files hold; five blocks of the status update written at turn 19 |
| **C** | Terminal output and results the user pasted (re-run checkpoints) |
| **D** | One-off commands and queries |
| **E** | Texts that exist only as chat messages — in Part 5 |

(There is no Appendix B.) The three scripts — `a8_emit_kge.py`, `a8_verify.py`,
`a8_reachability.py` — are **not** reprinted: the repository is their source. They are described in
§5.1 of Part 1. The two documents the chat wrote are mapped in §5.2 of Part 1.

---

## Appendix A — Decision content

Inside the reproduced texts, [V], [I] and [U] have the project's meaning.

### A1 — The how-to's section on the three decisions, as first written (turn 1)

Section 1 of `ReTraceRx_PhaseA_A8_HowTo.md`, whole. The how-to was not revised later in the chat.

````text
## 1. The three decisions A8 must freeze *before* writing the file

Every one of these **changes a count**. The recurring Phase A failure (A2-5, A4-3, A5-3, A6-1,
A7-1) is *prose treated as measurement* — a number moves under a transform and the gate asserts the
old number. So the rule for A8 is the one A7 learned the hard way: **record the count on both sides
of every choice** and gate each side separately.

### Decision 1 — relation granularity: composite `label__relation`, not bare `relation` **[I, recommended]**

The v2 how-to's A8 snippet selects bare `["from","relation","to"]`. **That silently conflates
semantically distinct edge types**, for exactly the reason A3 adopted a composite Neo4j TYPE (D13):

- `relation` alone merges `INTERACTS_WITH` across **`PWY-GEN`** (46,977 edges) and **`GEN-GEN`**
  (327,924 edges) into one KGE relation — a pathway→gene link and a gene→gene link are not the same
  fact.
- `label` alone would merge `INDICATION` with `CONTRAINDICATION` (moot here — both removed).

The unit of meaning is the **pair**. Emit the relation as `label__relation` (double underscore,
matching A3's Neo4j type spelling, e.g. `PWY_GEN__INTERACTS_WITH`). This does **not** change the
row count — it changes the relation vocabulary the model learns.

**Sanity tie-in:** the distinct composite relations in the emitted file must equal **50** — the same
50 composite types A3 Step 5 gated after removing the 7 leakage pairs. Bare `relation` would give
~33 and is wrong. Freeze the choice (`composite`) in `a8_decisions.json`.

> If Phase D's model or a downstream tool genuinely needs bare relations, emit a **second** file
> rather than degrading the primary one — never make the primary triples ambiguous.

### Decision 2 — `undirected` orientation **[decide + record; recommend single-orientation]**

**[V] 13 of the 27 edge labels are `undirected: true`** (E1 — the how-to v1 said 12; the missed one
is `DIS-PHE`). `DRG-DIS` (also undirected) is gone, but the other undirected labels remain and
**PyKEEN treats every triple as directed**. Each undirected edge is stored **exactly once** in
canon_edges, in whichever orientation the source had (that is why `endpoint_key` is unordered).

Two admissible rulings, and they produce different triple counts:

| ruling | file effect | triple count |
|---|---|---|
| **single-orientation (recommended)** | emit each edge once, as stored | **21,733,867** |
| both-orientations | duplicate every undirected, non-self-loop edge | 21,733,867 + (undirected non-self-loop edges) |

**[I] Recommendation: single-orientation in the file, and handle symmetry at *training* time** via
PyKEEN's `create_inverse_triples=True` on the `TriplesFactory`. That flag learns an inverse relation
for *every* relation without duplicating rows on disk, keeps the emitted count clean and gate-able
at 21,733,867, and avoids the trap where file-level duplication of only the undirected labels
double-counts them in loss and metrics. Record the 13 undirected labels **with their post-filter
edge counts** in `a8_decisions.json` so the Phase D training config is a deliberate reference to a
frozen fact, not a re-measurement.

### Decision 3 — self-loops **[decide + record; recommend drop for the baseline]**

**[V] 5,761 self-loops, 0 duplicate tuples** (A2 kept them deliberately). None fall in the removed
set (leakage edges are cross-type drug→disease/phenotype/BPO, so `from == to` never happens there),
so **all 5,761 survive filtering**.

A self-loop `(h, r, h)` carries no relational information for link prediction and a model that
scores it highly gets a **free, uninformative hit** that inflates MRR/Hits\@k
*(Mean Reciprocal Rank / fraction of test edges ranked in the top k — the standard KGE ranking
metrics)*. **[I] Recommendation: drop self-loops from the KGE triples** (they remain in the Neo4j
graph and canon_edges — this is a KGE-baseline choice, not a graph edit), and record **both**
counts:

- pre-drop (join proof): **21,733,867**
- post-drop (emitted): **21,733,867 − 5,761 = 21,728,106** *(verify by measurement, don't hardcode
  — some self-loops may be labels you'd want to keep; inspect `label__relation` of the 5,761 first)*.

If you keep them instead, say so and gate on 21,733,867. Either way the number is on the record on
both sides of the choice.
````

Later status (not from this chat): the three choices stand in the status document as D-A8-1 to
D-A8-3. The relation in the file is spelled with the label's hyphen, not as in the example above
(Part 2, §8.5 #2).

### A2 — Two shorter passages of the how-to (turn 1)

The note that follows the how-to's tag table:

````text
> **What A8 is really doing.** Because A7 deleted the entire `DRG-DIS` label (all 70,380 edges,
> E3), **A8 emits a graph that contains zero drug→disease edges.** Phase D then has to predict
> drug–disease links purely from mechanism paths (drug→gene / pathway / phenotype → … → disease).
> That is the whole point of the leakage control — but it means the triples file you emit here is
> the exact substrate that makes or breaks the honesty of every Phase D number.
````

Its §4c, on the reachability deliverable and the whitelist policy:

````text
### 4c. Deliverable & whitelist hygiene **[decide]**

- Freeze `data/holdout/a8_unreachable_drugs.parquet` (⊇ the 86 edgeless) in the eval bundle.
- Re-run per split: the 13 unavoidable misses are the **disease-cold** holdout only — repeat for
  `splits/{drug_cold,random}_holdout_positives.csv` (drug-cold's held-out drugs differ).
- **Declare the whitelist policy:** either **drop** the unreachable drugs from
  `candidate_whitelist` for the eval (they are guaranteed non-answers, so keeping them only depresses
  recall — recommended) **or keep + report** the reduction. State whichever, with the count.
````

Later in this chat: the policy was set to drop in the script of turn 15, and the run of turn 16
gave 23, 16 and 20 unreachable drugs for the three splits (Part 1, §6.4).

### A3 — The query that defines "unreachable", as the complete script holds it (turn 15)

Text of the constant `Q_UNREACHABLE` in `a8_reachability.py`. `$graph` is the name of the
projection, `okg_filtered`. The how-to's earlier form of the query is in D4.

```cypher
CALL gds.wcc.stream($graph) YIELD nodeId, componentId
WITH componentId, gds.util.asNode(nodeId) AS n
WHERE 'DIS' IN labels(n)
WITH collect(DISTINCT componentId) AS dis_components
CALL gds.wcc.stream($graph) YIELD nodeId, componentId
WITH gds.util.asNode(nodeId) AS n, componentId, dis_components
WHERE 'DRG' IN labels(n) AND NOT componentId IN dis_components
RETURN n.id AS okg_drug_id
```

The query for drug nodes of degree 0 (`Q_EDGELESS`), against which the first guard is checked:

```cypher
MATCH (d:DRG) WHERE NOT (d)--() RETURN d.id AS okg_drug_id
```

### A4 — What the three JSON files hold (turns 1 and 15)

Listings made from the script text, not the files themselves: no file was pasted. Fixed texts are
reproduced exactly; stamped fields are named, with the values the chat's runs printed.

`data/manifest/a8_decisions.json`, written by `a8_emit_kge.py`:

```text
stage:                   "A8"
relation_granularity:    "composite"
undirected_orientation:  "single"
self_loops:              "drop"
counts:
  filtered_join_proof       <stamped>   (chat: 21733867)
  self_loops_on_filtered    <stamped>   (chat: 5761)
  after_self_loop_decision  <stamped>   (chat: 21728106)
  emitted_triples           <stamped>   (chat: 21728106)
phaseD_note:  "undirected symmetry handled via PyKEEN create_inverse_triples=True (single-orientation on disk)."
```

`data/manifest/a8_manifest.json`, written by the same script:

```text
output:  "data/kge_triples.tsv"
sha256:  <stamped>   (not shown in the chat)
rows:    <stamped>   (chat: 21728106)
inputs:
  canon_edges_glob  "data/canon/canon_edges/*.parquet"
  removed           "data/holdout/removed_edge_ids.csv"
  removed_sha256    <stamped>   (not shown in the chat)
```

`data/holdout/a8_reachability.json`, written by `a8_reachability.py`:

```text
stage:                         "A8/D35"
method:                        "gds.wcc component-contains-DIS"
gds_version:                   <stamped>   (chat: 2.13.11)
unreachable_drugs_graphwide:   <stamped>   (chat: 6801)
edgeless_drugs_degree0:        <stamped>   (chat: 4333)
whitelist_unreachable:         <stamped>   (chat: 135)
whitelist_clean_rows:          <stamped>   (chat: 1565)
holdout_unreachable_by_split:  <stamped>   (chat: disease_cold 23, drug_cold 16, random 20)
guard1_superset_of_edgeless:   true        (fixed: the script stops before writing if the guard fails)
guard2_strictly_larger:        <stamped>   (chat: true — 6,801 against 4,333)
whitelist_policy:              "DROP unreachable from candidate_whitelist for eval (D35)"
```

The decisions file holds no list of undirected labels, and the manifest no fingerprint of the edge
tables (Part 2, §8.5 #5 and #6) **[I]**.

### A5 — The status update: its opening and its status-board block (turn 19)

From `RETRACERX_PHASE_A_STATUS_updated_to_A8.md`, lines 1–24 and 28–52. The file has 218 lines;
128 of them are reproduced in A5 to A7, and the rest is mapped in §5.2 of Part 1.

````text
# ReTraceRx — Phase A Status: **A8 completion update**

**How to use this file.** These are the section-keyed edits that advance the living document
`RETRACERX_PHASE_A_STATUS(3)_updated_to_A7.md` to **A8 complete**. Apply them in place following the
doc's own convention (edit §1, §3, §4, §5, §6, §7, §8, §10; never delete a superseded row — mark it
`SUPERSEDED` with a pointer). Section **§C** at the end collects the *errors and inconsistencies in
earlier points* surfaced by A8, as separate points, per request.

Measured this stage (all **[V]** unless tagged):

| quantity | value |
|---|---|
| KGE triples emitted (`kge_triples.tsv`) | **21,728,106** = 21,733,867 filtered − 5,761 self-loops |
| filtered-edge / join-proof count | 21,733,867 (GATE A) |
| distinct composite relations in the file | **50** (GATE B; == A3 Step 5 surviving types) |
| self-loops dropped | **5,761** (A2 kept them in the graph; dropped from KGE only) |
| `a8_verify.py` gates | **G1–G5 PASS** |
| DIS-unreachable drugs, graph-wide (GDS WCC) | **6,801** |
| edgeless (degree-0) drugs, filtered graph | **4,333** (reconciles E27) |
| has-edges-but-no-DIS-path | **2,468** = 6,801 − 4,333 |
| whitelist drugs unreachable | **135 / 1,700** → clean whitelist **1,565** |
| holdout-positive drugs unreachable — disease_cold | **23 / 466** |
| holdout-positive drugs unreachable — drug_cold | **16 / 318** |
| holdout-positive drugs unreachable — random | **20 / 480** |
````

````text
## §1 — Status board (edits)

Replace the A8 row and flip the DoD:

| stage | state | deliverable | gate |
|---|---|---|---|
| **A8** KGE triples | ✅ **complete** | `kge_triples.tsv` (**21,728,106**), `a8_decisions.json`, `a8_manifest.json`; `a8_unreachable_drugs.parquet` (**6,801**), `candidate_whitelist_reachable.csv` (**1,565**), `a8_reachability.json` | `a8_verify.py` **5/5** + `a8_reachability.py` guards (unreachable ⊇ edgeless; strictly larger) |

Header block:
- **Stages complete** → `A0 · A1 · A2 · A3 · A4 · A5 · A6 · A7 · A3 Step 5 · **A8**`
- **Next** → **Phase A COMPLETE — proceed to Phase D (KGE baseline) / agent eval.**

DoD table — last two rows:

| item | state |
|---|---|
| KGE triples emitted | ✅ **A8** — `kge_triples.tsv` = **21,728,106** (single-orientation, self-loops dropped); verified 5/5 |
| *(new)* Candidate whitelist scoreability | ✅ **A8/D35** — unreachable drugs measured (135/1,700) and dropped → `candidate_whitelist_reachable.csv` (1,565) |

**Phase A Definition of Done: all ✅.**

> ⚠️ **Reconcile the A8 deliverable count.** The pre-A8 board listed A8 as `kge_triples.tsv
> (~21,733,867)`. **21,733,867 is the filtered-edge / join-proof count, not the emitted triple
> count.** The delivered file is **21,728,106**, because D-A8-3 drops the 5,761 self-loops. Both are
> correct at their scope; see §C-1.
````

Later status (not from this chat): the opening is not in the project's status document; the A8
row, the two DoD rows and the warning are, word for word.

### A6 — The status update: decisions, closed items and the contract for Phase D (turn 19)

Lines 56–63:

````text
## §3 — Frozen decisions register (append)

| # | stage | decision | warrant | file |
|---|---|---|---|---|
| **D-A8-1** | A8 | **KGE relation = composite `label__relation`** (e.g. `PWY_GEN__INTERACTS_WITH`), not bare `relation` | Same unit-of-meaning logic as the composite Neo4j TYPE (D13). Bare `relation` merges `INTERACTS_WITH` across `PWY-GEN` (46,977) and `GEN-GEN` (327,924) into one KGE relation. Ratified by GATE B = **50** == A3 Step 5 surviving composite types (bare would be ~33). | `a8_decisions.json` |
| **D-A8-2** | A8 | **Undirected orientation = single** on disk; symmetry handled at training via PyKEEN `create_inverse_triples=True` | 13 undirected labels (E1); `DRG-DIS` already gone. Emitting both orientations at file level double-counts only the undirected labels in loss/metrics. Single-orientation keeps the count clean and gate-able at 21,733,867; the 13 labels + post-filter counts are recorded so the Phase-D config references a frozen fact. | `a8_decisions.json` |
| **D-A8-3** | A8 | **Self-loops = drop from the KGE triples** (kept in the graph & `canon_edges`) | 5,761 self-loops, none in the removed set. A `(h,r,h)` triple is an uninformative free hit that inflates MRR/Hits\@k. Emitted count recorded on **both** sides (21,733,867 → 21,728,106). **Does not reverse A2's keep-in-graph choice** — different artifact. | `a8_decisions.json` |
| **D35** | A8 (**RESOLVED** — was "pending measure") | **Drop DIS-unreachable drugs from the candidate whitelist for eval; KEEP unreachable holdout positives and report as a coverage ceiling** | Measured via GDS WCC: 135/1,700 whitelist unreachable (guaranteed non-answers — leaving them in depresses recall by inflating the denominator); 23/16/20 holdout positives unreachable per split are *unavoidable misses*, a data property, not model failures (removing them would inflate recall the other way). | `a8_reachability.json`, `candidate_whitelist_reachable.csv`, `a8_unreachable_drugs.parquet` |
````

Lines 124–147:

````text
## §7 — Open items & contracts (close all A8 items)

**A8 open items — ✅ ALL RESOLVED (A8):**
1. ✅ **undirected orientation** → D-A8-2 (single on disk; inverses in PyKEEN, Phase D).
2. ✅ **self-loops** → D-A8-3 (dropped from KGE; kept in graph).
3. ✅ **DIS-reachability + whitelist exclusion (D35)** → GDS WCC: 6,801 graph-wide, **135** whitelist,
   **23/16/20** holdout per split. `a8_reachability.py` guards passed. **A8-1 (bounded-path blow-up)
   avoided** — WCC ran in seconds.
4. ✅ **split-specific unscoreable** → measured per split (23 / 16 / 20).
5. ✅ **whitelist hygiene** → **DROP** declared; `candidate_whitelist_reachable.csv` (1,565) is the
   eval whitelist. **Holdout positives NOT dropped** — kept and reported as ceiling.

**New forward contract → Phase D:**
- **Use `candidate_whitelist_reachable.csv` (1,565), not the 1,700 whitelist,** for the eval
  denominator. The 135 dropped are guaranteed non-answers (D35).
- **Emit inverse triples in the `TriplesFactory` (`create_inverse_triples=True`)**, not by
  duplicating rows on disk (D-A8-2). The 13 undirected labels + counts are in `a8_decisions.json`.
- **KGE triples carry no provenance by design.** `sources_direct/indirect` live in `canon_edges`;
  join back there, never reconstruct from the TSV. And `sources_indirect` is **0% on `ANA-GEN`
  (8.8M) and `DRG-DRG` (1.3M)** — any indirect-provenance weighting silently treats the two largest
  mechanism families as unsourced.
- **Circularity caveat stands (A5):** only **~217 / 3,969 (5.5%)** evaluable positives are
  graph-independent; 94.5% are `DRG-DIS/INDICATION` edges the graph knew via the same DrugCentral
  source. Do not report raw recovery as independent validation.
````

Later status (not from this chat): both blocks stand word for word in the project's status
document. On who decided D35's two halves, see Part 2, §7.1 and §8.5 #8.

### A7 — The status update: errata E28–E30 and corrections C-1 to C-6 (turn 19)

Lines 172–218:

````text
## §6 / §C — Errata, and errors & inconsistencies in earlier points (raised as separate points)

### New errata (append to §6)

| # | stage | status | finding |
|---|---|---|---|
| **E28** | A8 | **OPEN** | **The how-to v2 §A8 snippet emits BARE `relation`, which conflates distinct edge types.** `relation` alone merges `INTERACTS_WITH` across `PWY-GEN` (46,977) and `GEN-GEN` (327,924) into one KGE relation — the same collapse D13 rejected for the Neo4j TYPE. Correct emission is composite `label__relation` (D-A8-1), ratified by GATE B = **50** (== A3 Step 5 surviving types); bare would give ~33. Same *prose/convenience-code treated as measurement* family. |
| **E29** | A8 | **OPEN** | **"Edgeless" understates unscoreable by ~57%.** The pre-flight floor was 86 whitelist / 13 disease-cold holdout (degree-0). WCC measures **135** whitelist / **23** disease-cold holdout **unreachable**, because **2,468** drugs graph-wide have edges but no path to any DIS. STATUS §4's "[V→A8/writeup] Edgeless is a floor" correctly anticipated this; A8 measures the exact figures. **The eval whitelist is 1,565, not 1,700**, and the operative unscoreable-in-whitelist count is **135**, not 86. |
| **E30** | A8 | **OPEN** | **The Neo4j / GDS store has 190,532 nodes, not 190,531.** The extra node is the `(:_Meta {singleton:true})` A3 variant marker (D15). Census/`canon_nodes` = 190,531 (canonical); the GDS `'*'` projection includes the marker → 190,532. Both correct at their scope. The marker carries no `DRG` label, so it never enters the unreachable-drug result. Flag so a future reader doesn't read 190,532 as drift. |

### §C — Corrections to earlier points (the separate call-outs)

**C-1 — A8 deliverable count was mislabelled on the status board.** The pre-A8 board listed
`kge_triples.tsv (~21,733,867)`. That figure is the **filtered-edge / anti-join count**, reproduced
exactly by GATE A. The **emitted triple count is 21,728,106** — the self-loop drop (D-A8-3) removes
5,761. Every prior "expect 21,733,867" reference for A8 (STATUS §7/§9, how-to v2 §A8) should read:
*21,733,867 is the join proof; 21,728,106 is the deliverable.* Not a data error — a scope conflation,
now reconciled (§1, §4). *(Same family as A7-1: a count measured before a transform must not label the
quantity after it.)*

**C-2 — the how-to v2 A8 code would have shipped bare relations (E28).** Left unamended, Phase D
would have trained on ~33 conflated relations instead of 50, silently merging pathway→gene and
gene→gene interactions. Corrected to composite at A8 and verified by GATE B/G5. Flagging because the
how-to v2 is otherwise the authoritative "how"; its A8 code block is the one place it is wrong.

**C-3 — the inference-exclusion chain does not yet reach the 135.** A7's D33 excludes the **982**
LCC-outsiders; E27 flagged that it does **not** cover the **4,333** newly-edgeless; A8 now sharpens
this a third step: the operative "guaranteed non-answer" set in the *whitelist* is the **135
unreachable**, of which 86 are edgeless and 49 have edges but no DIS path. **Phase D must exclude the
135 (use `candidate_whitelist_reachable.csv`), not the 86 and not the 982.** Four related integers
— 982 / 984 / 4,333 / 135 — four distinct scopes; do not substitute one for another (cf. E16/E22/E27).

**C-4 — `a8_reachability.py` was published as an excerpt (A8-3).** The A8 how-to's inline script was
labelled `(excerpt)` and elided the WCC Cypher, imports, per-split loop and parquet freeze; it was at
risk of being run as-is. The complete script is now authored and its guards executed (unreachable ⊇
edgeless; strictly larger). No measurement depended on the excerpt.

**C-5 — GDS `gds.graph.drop` emits a benign deprecation, not an error.** GDS 2.13.11 warns that the
`schema` return field of `gds.graph.drop()` is deprecated (`01N03`). The drop still executes and heap
is released. Recorded so it is not mistaken for a failure; no code change required. If silenced later,
switch to the newer projection-management call, but it is cosmetic.

**C-6 — "982 edgeless drugs" lineage, for the record.** The original how-to's "982 edgeless drugs"
was corrected to "982 LCC-outsiders with degree 1–63" at E16. A8 closes the loop: the *actual*
degree-0 population in the **filtered** graph is **4,333** (E27), and the *unscoreable* population
(no DIS path) is **6,801**. The word "edgeless" has now meant three different things across the
project — always attach the scope (LCC / filtered-degree-0 / no-DIS-path).
````

Later status (not from this chat): E28–E30 are still OPEN in the project's status document, and the
six corrections stand there word for word. The Phase D status document cites C-3 and C-6 by number.

---

## Appendix C — Terminal output and results as the user pasted them

No paste in this chat includes the command line that produced it.

### C1 — `a8_emit_kge.py`, first run (turn 2)

```
[A8] GATE A ok — filtered edges = 21,733,867
[A8] GATE B ok — composite relations = 50
[A8] self-loops drop — rows 21,733,867 -> 21,728,106 (delta 5,761)
[A8] wrote data/kge_triples.tsv — 21,728,106 triples
[A8] a8_decisions.json + a8_manifest.json written
```

### C2 — `a8_verify.py` (turn 4)

```
[PASS] G1 row count 21,728,106 == 21,728,106
[PASS] G2 composite relations 50 == 50
[PASS] G3 no DRG-DIS leakage DRG_DIS__* rows = 0
[PASS] G4 self-loops dropped self-loops = 0
[PASS] G5 all relations composite bare-relation rows = 0
```

### C3 — The container name is in use (turn 6)

The last line is the user's own sentence.

```
docker: Error response from daemon: Conflict. The container name "/retracerx-neo4j" is already in use by container "8c4b19ddb1fa706dcc7eb654f6450e67a29513a0c0e698fad0b6a543d98e8cfa". You have to remove (or rename) that container to be able to reuse that name.
See 'docker run --help'.

Stop command was made previous to the command to run with the plugin
```

### C4 — Container log after the restart with the GDS plugin (turn 8)

```
Fetching versions.json for Plugin 'graph-data-science' from https://graphdatascience.ninja/versions.json
Installing Plugin 'graph-data-science' from https://graphdatascience.ninja/neo4j-graph-data-science-2.13.11.jar to /var/lib/neo4j/plugins/graph-data-science.jar 
Applying default values for plugin graph-data-science to neo4j.conf
2026-07-26 12:38:09.056+0000 INFO  GDS license file: null
2026-07-26 12:38:09.057+0000 INFO  GDS license state: unlicensed
2026-07-26 12:38:09.058+0000 WARN  GDS metrics disabled
2026-07-26 12:38:09.065+0000 INFO  Register GDS Memory Facade...
2026-07-26 12:38:09.066+0000 INFO  GDS Memory Facade registered.
```

### C5 — A result envelope for the memory estimate, without the values (turn 10)

The message itself is wrapped in a three-backtick fence, kept here.

````text
```
{
  "query": {
    "text": "CALL gds.graph.project.estimate('*', { ALL: { type: '*', orientation: 'UNDIRECTED' } })\nYIELD requiredMemory, bytesMax\nRETURN requiredMemory, bytesMax;",
    "parameters": {}
  },
  "queryType": "r",
  "counters": {
    "_stats": {
      "nodesCreated": 0,
      "nodesDeleted": 0,
      "relationshipsCreated": 0,
      "relationshipsDeleted": 0,
      "propertiesSet": 0,
      "labelsAdded": 0,
      "labelsRemoved": 0,
      "indexesAdded": 0,
      "indexesRemoved": 0,
      "constraintsAdded": 0,
      "constraintsRemoved": 0
    },
    "_systemUpdates": 0
  },
  "plan": false,
  "profile": false,
  "notifications": [],
  "gqlStatusObjects": [
    {
      "gqlStatus": "00000",
      "statusDescription": "note: successful completion",
      "diagnosticRecord": {
        "OPERATION": "",
        "OPERATION_CODE": "0",
        "CURRENT_SCHEMA": "/"
      },
      "severity": "UNKNOWN",
      "classification": "UNKNOWN",
      "isNotification": false
    }
  ],
  "server": {
    "address": "localhost:7687",
    "agent": "Neo4j/5.26.28",
    "protocolVersion": {
      "major": 5,
      "minor": 8
    }
  },
  "resultConsumedAfter": {
    "low": 28,
    "high": 0
  },
  "resultAvailableAfter": {
    "low": 69,
    "high": 0
  },
  "database": {
    "name": "neo4j"
  }
}
```
````

### C6 — The two values of the estimate (turn 12)

```
"[56 MiB ... 88 MiB]"
92657208
```

### C7 — `a8_reachability.py`, first run of the complete script (turn 16)

```
[A8-reach] GDS 2.13.11
[A8-reach] filtered store confirmed — 21,733,867 relationships
Received notification from DBMS server: <GqlStatusObject gql_status='01N03', status_description='warn: procedure field deprecated. The field `schema` of procedure gds.graph.drop() is deprecated.', position=<SummaryInputPosition line=1, column=1, offset=0>, raw_classification='DEPRECATION', classification=<NotificationClassification.DEPRECATION: 'DEPRECATION'>, raw_severity='WARNING', severity=<NotificationSeverity.WARNING: 'WARNING'>, diagnostic_record={'_classification': 'DEPRECATION', '_severity': 'WARNING', '_position': {'offset': 0, 'line': 1, 'column': 1}, 'OPERATION': '', 'OPERATION_CODE': '0', 'CURRENT_SCHEMA': '/'}> for query: "CALL gds.graph.drop('okg_filtered', false)"
[A8-reach] projected 190,532 nodes / 43,467,734 rels (undirected ~2x stored)
Received notification from DBMS server: <GqlStatusObject gql_status='01N03', status_description='warn: procedure field deprecated. The field `schema` of procedure gds.graph.drop() is deprecated.', position=<SummaryInputPosition line=1, column=1, offset=0>, raw_classification='DEPRECATION', classification=<NotificationClassification.DEPRECATION: 'DEPRECATION'>, raw_severity='WARNING', severity=<NotificationSeverity.WARNING: 'WARNING'>, diagnostic_record={'_classification': 'DEPRECATION', '_severity': 'WARNING', '_position': {'offset': 0, 'line': 1, 'column': 1}, 'OPERATION': '', 'OPERATION_CODE': '0', 'CURRENT_SCHEMA': '/'}> for query: "CALL gds.graph.drop('okg_filtered', false)"
[A8-reach] unreachable DRG (graph-wide) = 6,801
[A8-reach] edgeless   DRG (degree 0)    = 4,333
[A8-reach] GUARD 1 ok — unreachable superset of edgeless
[A8-reach] pre-flight floor (13) ⊆ unreachable ✓
[A8-reach] disease_cold: 23 / 466 holdout-positive drugs unreachable
[A8-reach] drug_cold: 16 / 318 holdout-positive drugs unreachable
[A8-reach] random: 20 / 480 holdout-positive drugs unreachable
[A8-reach] whitelist: 135 / 1700 unreachable
[A8-reach] clean whitelist: 1565 / 1700 (dropped 135 unreachable)
[A8-reach] wrote data/holdout/a8_unreachable_drugs.parquet, data/holdout/candidate_whitelist_reachable.csv, data/holdout/a8_reachability.json
```

---

## Appendix D — One-off commands and queries

D1–D5 are from the how-to of turn 1; D6–D8 from the replies of turns 9 to 13. The corrected
commands for the container, the log check and the version check are inside the reply of turn 7,
reproduced as E1 in Part 5 and used in §10.2 of Part 3. The same reply gives, in running text, the
command to take back the import folder: `sudo chown -R "$(id -u):$(id -g)" neo4j/import`.

### D1 — Session lines (how-to §0)

```bash
export PATH="$HOME/.local/bin:$PATH"
source .venv-data/bin/activate && source scripts/okg_env.sh
export PYTHONPATH="$PWD/scripts"
```

### D2 — Run order (how-to §5)

```bash
# emit + gate the triples
python scripts/a8_emit_kge.py          # -> data/kge_triples.tsv, a8_decisions.json, a8_manifest.json
python scripts/a8_verify.py            # G1-G5; exit 1 => do not proceed

# reachability / whitelist hygiene (eval-bundle, D35)
#   add GDS plugin first (see 4a), or use the 4b proxy
python scripts/a8_reachability.py      # -> a8_unreachable_drugs.parquet; asserts no_path >= edgeless
```

### D3 — The container with the GDS plugin, as first written (how-to §4a)

It fails at the second command (C3): the stopped container must be removed first (E1).

```bash
docker stop -t 120 retracerx-neo4j
docker run -d --name retracerx-neo4j \
  -p 7474:7474 -p 7687:7687 \
  -e NEO4J_AUTH=neo4j/retracerx \
  -e NEO4J_PLUGINS='["graph-data-science"]' \
  -e NEO4J_server_memory_heap_max__size=4G \
  -e NEO4J_server_memory_pagecache_size=4G \
  -v $PWD/neo4j/data:/data -v $PWD/neo4j/import:/var/lib/neo4j/import \
  neo4j:5-community
```

### D4 — The WCC query of the how-to (§4a)

Not the form the script runs (A3).

```cypher
// Project the whole filtered graph, undirected. (Uses the filtered variant now live in neo4j/data.)
CALL gds.graph.project('okg_filtered', '*',
  { ALL: { type: '*', orientation: 'UNDIRECTED' } });

// Component id -> does it contain a DIS node?
CALL gds.wcc.stream('okg_filtered') YIELD nodeId, componentId
WITH componentId, gds.util.asNode(nodeId) AS n
WITH componentId, collect(labels(n)) AS lbls
WITH componentId, any(l IN lbls WHERE 'DIS' IN l) AS has_dis
WITH collect(CASE WHEN has_dis THEN componentId END) AS dis_components

// Any DRG whose component has NO DIS node is UNREACHABLE (a guaranteed non-answer).
CALL gds.wcc.stream('okg_filtered') YIELD nodeId, componentId
WITH gds.util.asNode(nodeId) AS n, componentId, dis_components
WHERE 'DRG' IN labels(n) AND NOT componentId IN dis_components
RETURN n.id AS unreachable_drug_id;
```

### D5 — The two-hop proxy, for use without the plugin (how-to §4b)

Not used in the chat.

```cypher
// reachable-at-K=2 whitelist drugs
MATCH (d:DRG)-[]-(:GEN)-[]-(:DIS)
WHERE d.id IN $whitelist
RETURN collect(DISTINCT d.id) AS reachable_k2;
// unreachable_proxy = whitelist - reachable_k2   (compute in Python)
```

### D6 — Checks of the store after the restart (turn 9)

No output for these is in the chat.

```cypher
RETURN gds.version();
MATCH (n) RETURN count(n);          // expect 190,531
MATCH ()-[r]->() RETURN count(r);   // expect 21,733,867  (filtered variant)
```

### D7 — The memory estimate, in two forms (turns 9 and 11)

The first form was run (C5, C6).

```cypher
CALL gds.graph.project.estimate('*', { ALL: { type: '*', orientation: 'UNDIRECTED' } })
YIELD requiredMemory, bytesMax
RETURN requiredMemory, bytesMax;
```

```cypher
CALL gds.graph.project.estimate('*', { ALL: { type: '*', orientation: 'UNDIRECTED' } })
YIELD requiredMemory, nodeCount, relationshipCount
RETURN requiredMemory, nodeCount, relationshipCount;
```

### D8 — Projection by hand and clean-up (turn 13)

Not reported as run; the script projects and drops by itself.

```cypher
CALL gds.graph.project('okg_filtered', '*',
  { ALL: { type: '*', orientation: 'UNDIRECTED' } })
YIELD nodeCount, relationshipCount;
```

```cypher
CALL gds.graph.drop('okg_filtered');
```
