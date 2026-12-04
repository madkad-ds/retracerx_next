# ReTraceRx — Index to the conversation records — Part 6 of 7: enhancements — file 6B: every idea, record by record

**What this file is.** The complete list behind Part 6 of the index: every idea for improvement,
every limit and every unanswered question that the fifteen records of the `retracerx` project
note for a next round of work — 237 in all. File 6A groups them by theme. Part 1
(`RETRACERX_CHATDOC_INDEX_1_START_HERE.md`) explains the project, the records and the words used here.

**Part 6 is in two files.** Section numbers run through both.

| file | sections |
|---|---|
| `RETRACERX_CHATDOC_INDEX_6A_ENHANCEMENTS_BY_THEME.md` | §1 how to read this part · §2 the ideas by theme |
| `RETRACERX_CHATDOC_INDEX_6B_ENHANCEMENTS_BY_RECORD.md` (this file) | §3 every idea, record by record |

---

## 3. Every idea, record by record

Each sub-section is §11 of one record ("Enhancement hooks"), cut by script and not reworded.
Three things to know when reading the tables:

- **Whose idea.** Each record says how it marks the ideas the chat itself raised (for instance
  "(chat)") and the ones the documenter adds, which carry the tag **[I]** or are the unmarked rest.
- **Numbers.** Every record numbers its own list from 1 (A0, A1, A1x and A3 write H1, H2, …). In
  file 6A an idea is cited as record and number: "B 9" is idea 9 of the Phase B record.
- **References inside a cell** — "§8.5 #3", "App. C2", "turn 12", "D11" — point into the record
  the table comes from, not into this index.

### 3.1 A0 — environment set-up (record A0, §11)

| # | hook | origin | notes |
|---|---|---|---|
| H1 | **One-shot bootstrap script** (`a0_setup.sh`) for Docker, `uv`, venv and the container | Turn 1 (offered) | Would make a fresh-machine re-run one command; never written. |
| H2 | **Pin the Python version in the repo** (`.python-version`) | Turn 19 | Stops the P3 failure recurring on another machine. |
| H3 | **Pin package versions** | **[I]** | The A0 install is unpinned; later status says a lock file exists. |
| H4 | **Keep import CSVs in a user-owned `import-src/` folder** and copy into `neo4j/import/` only for the load | Turn 37 | Same idea as the staging directory offered in the A3 chat; ends the ownership contest. |
| H5 | **Container restart policy** (`--restart unless-stopped`) | Turn 29 | Removes a manual `docker start` after each instance start. |
| H6 | **Elastic IP** | Turns 1, 29, 39 | Later done. Costs about $3.65 a month by the chat's figures. |
| H7 | **Credentials for pushing from the box**: scoped, short-lived PAT with the `cache` helper; revoke on teardown | Turns 13, 17 | Not set up in this chat. |
| H8 | **The GPU is idle** through Phase A; it is first used for embeddings in Phase D | Turn 1 | Cost consideration: a cheaper instance would do for A0–A8 **[I]**. |
| H9 | **Pin the Neo4j image tag** | **[I]** | `neo4j:5-community` resolved to 5.26.28 on 2026-07-14. |

### 3.2 A1 — acquire and pin OptimusKG (record A1, §11)

| # | hook | origin | notes |
|---|---|---|---|
| H1 | **Fetch a named release** (`--version 2.0`) through `…/versions/{v}` and datafile IDs, so a re-run survives upstream moving on | Turns 7, 13–15, 25 | The endpoint works; `a1_diag_gene.py` already contains a verified fetch by datafile ID. Also the route to a real temporal split if a later release adds edges. |
| H2 | **Compare per-file SHA-256 against the committed manifest** on every run | **[I]** §8.5 | The drift check is on the version only. |
| H3 | **Protect the manifest from partial runs** (merge, or refuse to overwrite a larger manifest) | **[I]** §8.5 | — |
| H4 | **File the upstream issue**, including the `set_version()` request and the two client notes | Turns 23, 25 | Still unfiled at the end of Phase A. |
| H5 | **Confirm the temporal split is empty** with the anti-join of App. D7, and record the count | Turn 27 | The chat inferred it from equal counts; no output of the check is in this chat. |
| H6 | **Property-level verification of the 27 disputed files** | Turn 25 | The audit compares keys only. |
| H7 | **Replace `id_examples` in the census with the prefix histogram** | Turn 27: "the histogram my `id_examples` should have been" | The census script was not updated; the histogram exists only as App. D8 and C9. |
| H8 | **Record the `properties` field inventory** at pin time | Turn 29 (`a1_keycoverage.py` "introspects the struct rather than trusting the docs") | Never run here; later status: A2's `a2_source_policy.json` holds a `property_fields` inventory. |
| H9 | **Non-disease `DIS` nodes** — OBA (10,997) and the PATO / MP / OBI tail | Turns 29, 37 | Later excluded at inference; a candidate for an explicit node-type split. |
| H10 | **The 982 drugs outside the LCC** — what they are and whether they can be connected | Turn 35 | Later status: the 226-node component is an RxNorm/MedDRA adverse-reaction island (E17). |
| H11 | **Contraindication edges** as leakage or as signal | Turn 39 | Later status: removed in full; "contraindication-as-a-factor deferred to an ablation" (D29). |
| H12 | **Gold-set independence**: positives that are not already graph edges | Turns 37, 39 | Later status: only about 217 evaluable positives are graph-independent. |
| H13 | **Sparse `DRG-GEN`**: 20,694 mechanism edges for 16,766 drugs | Turn 39 | Broad's drug→target list "matters more than the doc lets on". |
| H14 | **Client-side fixes**: integrity check in `get_file()`, correct `__version__` | Turns 1, 25 | Upstream. |
| H15 | **Install from the lock file** in A0 | **[I]** | A0 installs unpinned. |
| H16 | **Decide whether run logs are versioned** | **[I]** §8.5 | `logs/` is ignored but appears in the commit commands. |
| H17 | **Blob columns on drug nodes** (`mol_file_base64`, `mol_image_base64`) | Turn 7 | Always select columns; possible candidates for display in a demo. |

### 3.3 A1x — the corrections applied to the guide (record A1x, §11)

| # | hook | origin | notes |
|---|---|---|---|
| H1 | **Name the how-to's versions.** Three exist — the original, this merged one, and v2 — and only the last carries a version in its name. | **[I]** X-3 | The project copy of this one is `…HowTo(1).md`. |
| H2 | **Keep the original alongside the merged document**, or keep a change list with it. | A1 chat, turn 39; **[I]** | App. E1 is now the only record of what the original said. |
| H3 | **Check descriptions of script behaviour against the scripts.** | **[I]** §8.4 | The manifest shape and the "any sha256 differs" claim entered the how-to here, unverified. |
| H4 | **One list of leakage edge types**, referred to from every section. | **[I]** §8.4 | A2 and A7 list different sets in the same document. Later status: `removed_edge_ids.csv` and the A7 decisions file fix the seven pairs. |
| H5 | **Confidence tags in living documents.** | X-2 | Adopted; a candidate convention for Phases B–E documents. |
| H6 | **drugrepurposing.info case studies** — a hand-picked, literature-validated supplement for the demo and report. | Kept in this how-to (A5) | Later dropped (D11), which "costs only qualitative case-study material". |
| H7 | **Measure the Broad-vs-graph approval disagreement** and the **gene-symbol bridge** before relying on either. | Changes 39, 40 | Later status: both measured at A4. |

### 3.4 A2 — canonical tables, outside sources, join keys (record A2, §11)

Ideas, limits and unanswered questions this chat leaves for a capability iteration. "(chat)" marks
ones the chat itself raised; the rest are the documenter's **[I]**.

| # | hook | why it matters |
|---|---|---|
| 1 | **Check `description`** by counting nodes whose `properties_json` has a non-empty description and comparing with the promoted column (§8.5 #2). | If the text exists, the graph database and the demo lost a display and retrieval field through a promotion fault, not a data gap. |
| 2 | **The ~106 name-alike CUIs** are diseases present under a different CUI — "a UMLS synonymy problem"; the tool would be UMLS concept-to-concept links (MRREL / MRCONSO), not an ontology bridge (chat). | The only measured route to lift the 49% disease ceiling — by about 7 points at most. |
| 3 | **637 repoDB conditions are absent from the graph** (symptoms, organism-specific infections, clinical states) (chat). | A different or supplementary gold set, or added condition nodes, would be needed to evaluate them. |
| 4 | **6,320 drugs have no InChIKey**; biologics cannot have one, so the Broad route excludes them by construction (chat). The structure-recovery test (App. D8) was never run. | Candidate coverage; a stated limitation for the write-up. |
| 5 | **The numeric item in `source_ids`** is unattributed (chat). Identifying it could open a second drug key. | 20% of repoDB drugs and 36% of Launched compounds do not reach the graph. |
| 6 | **Cross-reference vocabularies on disease nodes** (MedGen, MeSH, OMIM, Orphanet, SNOMED …) are promoted as `xref_vocabs` but unused. | Ready bridges to gold sets keyed on those vocabularies. |
| 7 | **Only `sources` is promoted from edge properties.** Everything else on an edge stays inside `properties_json`. | Evidence scores or other edge attributes may be useful as path context or weights. |
| 8 | **`sources_indirect` is empty on the two largest labels** (`ANA-GEN`, `DRG-DRG`) (chat). | Any provenance weighting would treat them as unsourced. |
| 9 | **drugrepurposing.info** was dropped for licence and effort reasons, not for lack of value (chat): 888 compound–indication links with literature references. | Qualitative case studies; an independent evaluation set. |
| 10 | **Negatives are four-level and per trial** (chat). `phase` and `DetailedStatus` are untouched. | Graded negatives (for example by phase or reason for termination). |
| 11 | **OBA and other attribute nodes** sit under the `DIS` label (chat). | Any "all diseases" loop or statistic is inflated about 14-fold relative to drug-touched diseases. |
| 12 | **The census cross-check** should read the pinned variant's totals (§8.5 #1). | It would not catch a real difference on a release whose counts moved. |
| 13 | **Source pins are pasted one-off commands**, not repository scripts; `fetched_utc` is the run time (§8.5 #12). | A re-run depends on this record's appendix. |
| 14 | **Generated decision files are re-stamped on every run** (§8.5 #9). | A byte-level pin of the decision files is impossible as written. |
| 15 | **The probe's identifier inventory is a 4,000-node sample.** | Rare identifier fields could be missed. |
| 16 | **The fixture** reproduces every failure in §8.1 but there is no record of it running on the box or in an automated check. | A regression suite for the next change to these scripts. |
| 17 | **Broad's licence line** ("non-commercial use only") conflicts with the page's CC-BY 4.0 (chat). | Matters if the project's outputs are redistributed. |
| 18 | **Trust and version of CUIs**: cross-reference CUIs versus curated ones; repoDB's UMLS 2022AA versus whatever OKG used (chat, unverified). | A source of silent mismatches on the disease join. |

### 3.5 A3 — the graph database (record A3, §11)

Ideas, limitations and deferred options raised in this chat, for the capability iteration. Ordered
by how directly they bear on retrieval quality.

| # | hook | origin | notes |
|---|---|---|---|
| H1 | **Bring `properties_json` content into Neo4j.** Two methods given: (1) *selective promotion* — parse the JSON in Polars at emit time and load only the fields multi-hop paths use (mechanism direction, affinity, evidence level, `sources_direct`) as typed properties; recommended default. (2) *Whole blob, sanitised* — replace CR/LF/TAB (or base64-encode) so `--multiline-fields` stays off; parse at query time with `apoc.convert.fromJsonMap()`; costs store size. | User, turn 88 ("will likely revisit post a full run"); answer turn 89 | Method 2's parsing function needs the APOC plugin **[I]**. Either way `endpoint_key` keeps A7 working unchanged. Would change D15 and `a3_decisions.json`. |
| H2 | **The ADR layer is unreachable.** 574 adverse-drug-reaction edges hang off 62 RxNorm duplicates of drugs that also exist under CHEMBL IDs. A name-based bridge could reconnect them. | Turns 59–61 | Deliberately not done: name matching is the fuzzy join the project ruled out on evidence. A deliberate, audited exception would be a design decision. |
| H3 | **Drug→gene edges are sparse** — `DRG-GEN` is 20,694 edges across 16,766 drugs, so mechanism paths are missing for most drugs; Broad's drug→target reference matters more than it looks. | How-to v2, turn 83 | A4 later built `drug_targets.parquet` (16,015 edges) as a table; whether to load it into the graph is open **[I]**. |
| H4 | **Query templates for retrieval**: undirected by default, `coalesce(name, id)`, OBA filter by `id STARTS WITH`, self-loop exclusion, type disjunction. | Turns 13, 39, 71 | Conventions exist; no template file was written. |
| H5 | **Per-type `endpoint_key` index**, if any Cypher-side per-edge lookup is ever needed. | Turn 39 | "Add one for a specific type if that ever changes." |
| H6 | **Staging directory for emitted CSVs**, copied into `neo4j/import` just before import — ends the repeated `chown`. | Turn 41 (offered) | Small script change. |
| H7 | **Container restart policy** (`--restart unless-stopped`). | Turns 19, 25 | Removes one manual step per session, except after an explicit stop. |
| H8 | **Clean up stale text** in `a3_decisions.json`, the "edgeless" messages, the unreachable `RC` block, and the low-value `node_id_prefix` index (§8.5). | **[I]** | Changing `a3_decisions.json` touches a frozen file — record it as an amendment. |
| H9 | **Delete-in-place could be reconsidered** if the leakage definition is ever iterated frequently. | Turn 9 | The assistant's stated condition for the D12 answer flipping. |
| H10 | **Pin the Neo4j image tag** and record it in `a3_manifest.json`. | **[I]** | Reproducibility. |
| H11 | **Null-name drugs (2,699) and keyless duplicate-name groups (539)** are present in the graph and can appear on paths; they are filtered only at display. | Turns 65–69 | Whether to exclude them from retrieval candidates upstream is undecided **[I]**. |

### 3.6 A4 — candidate drugs (record A4, §11)

Ideas, limits and unanswered questions this chat leaves for a capability iteration. "(chat)" marks
ones the chat itself raised; the rest are the documenter's **[I]**.

| # | hook | why it matters |
|---|---|---|
| 1 | **The drug→target table is not yet a graph-side reference** (§8.5 #6): it is keyed on Broad names, covers every phase, and keeps unmatched rows. A version keyed on `okg_drug_id`, with matched links counted, was not built. | The chat itself says it "matters more than it looks": the graph has only 20,694 drug–gene edges for 16,766 drugs, so Broad's targets are the densest mechanism evidence available. |
| 2 | **66 target symbols found no gene**; retrying against `symbol_synonyms` and `obsolete_symbols` was described and not done (chat). | Lost drug–target links for no data reason. |
| 3 | **About 1,000 of 2,718 Launched compounds are not candidates** — no InChIKey, or no node with that key (chat: "a coverage fact"). | The candidate set is 63% of marketed drugs in Broad; other keys (names, other identifiers) were not tried here. |
| 4 | **Only Launched compounds are candidates.** 4,822 Broad compounds in other phases are in the annotation and target tables but not in the whitelist. | A wider candidate set (late-phase drugs) is a setting, not a rebuild. |
| 5 | **Broad's indication, disease-area and mechanism text is stored and unused** (chat: annotation only). | Material for case studies, for prompts, or as weak labels. |
| 6 | **Broad "Launched" and the graph's `is_approved` disagree on 345 of 1,700** (chat). The direction and causes were not examined; drugs with no value are not counted (§8.5 #7). | A choice of candidate definition, and a data-quality signal for the write-up. |
| 7 | **The collision report mixes two things** (§8.5 #2). A report per key with the number of distinct nodes would separate true node collisions from Broad-side duplicates. | It would settle the 34 / 49 / 19 question the status doc leaves open. |
| 8 | **One Broad name per node is kept by row order** (§8.5 #8); a multi-key compound can add several nodes (§8.5 #4). | Traceability from a proposed node back to Broad's record. |
| 9 | **984 should be measured**, with its two parts (no key; key but no node). | The manifest currently repeats a typed constant. |
| 10 | **The warnings can be silenced now** by one argument on each `explode` (§8.5 #1), and the status document's Polars note corrected. | Removes a known trap before any Polars upgrade. |
| 11 | **No test data exists for this script**; it was first run on the real data (§8.5 #9). | Two of the three failures were code faults a small test would have caught. |

### 3.7 A5 — the answer list (record A5, §11)

Ideas, limits and unanswered questions this chat leaves for a capability iteration. "(chat)" marks
ones the chat itself raised; the rest are the documenter's **[I]**.

| # | hook | why it matters |
|---|---|---|
| 1 | **Only about 217 evaluable positives are independent of the graph** (chat). Scores were not planned separately for the 217 and the 3,752, and no second, independent gold source was added (drugrepurposing.info had been dropped earlier, D11). | The chat's own words: "Your genuinely-independent evaluation signal is small." Any headline metric is dominated by pairs the graph already held. |
| 2 | **The 217 were not listed or looked at.** They are the positives the graph did not carry as an indication edge. | The natural material for case studies and for a stricter test. |
| 3 | **39 matched pairs do not list DrugCentral; 1,519 list Open Targets** (§8.5 #7 on what the tally counts). | Splitting the overlap by source would say how much of the circularity is the DrugCentral lineage specifically. |
| 4 | **Half of repoDB's diseases have no node**: 745 of 1,462 CUIs. The chat treats this as a property of the two data sets (the A2 record holds the analysis and the `if_revisited_later` note on CUI-to-CUI synonymy). | It caps what can be evaluated; under half of the positive pairs end up evaluable. |
| 5 | **476 of 2,381 repoDB drugs have no node by DrugBank ID.** No other drug key was tried here. | Same cap on the drug side. |
| 6 | **Negatives are every failed trial, whatever the reason.** `DetailedStatus` is not carried into the pair table; `phases` is carried and unused. | A trial stopped for funding is not evidence that a drug does not work. A stricter negative class is a setting away. |
| 7 | **The conflict rule was adopted without looking at the 614** — which statuses co-occur, in which order in time (§8.5 #3). Alternatives such as setting conflicting pairs aside were not weighed. | 614 pairs are 7% of the positives if all include an approval. |
| 8 | **Negatives were never compared with the graph** (§8.5 #12). | A gold negative that the graph lists as an indication, or as a contraindication, is a different kind of test case. |
| 9 | **The two CUIs behind 717 versus 719 were not identified here** (chat: offered at turn 13). | Closed later at A6 by decision; the route was never demonstrated in this chat (§8.5 #1). |
| 10 | **The disease gate's tolerance and fixed message** (§8.5 #2). With 717 frozen at A6, the gate could be exact again and read the newer file. | A tolerance of 5 with a message saying "not drift" can hide a real change. |
| 11 | **Gates offered and not built**: per-status row counts and distinct drug and CUI counts against the repoDB manifest (chat, turn 3). | The manifest already holds these numbers. |
| 12 | **The drug map is checked in one direction** (§8.5 #9); pairs that merge on the graph side are not reported. | A graph pair with both a positive and a negative repoDB pair would need a rule. |
| 13 | **Trial-level detail is dropped.** The trial identifier (`NCT`) is not carried; `n_trials` and `phases` are carried and unused; the names kept are the first by row order. | Weighting by evidence, or a time-based split built from trial dates, would need them. |
| 14 | **Printed percentages are fixed text** (§8.5 #6), and the frozen value and difference are not written to `a5_decisions.json`. | A run on other data would print the old percentages. |
| 15 | **The warning can be silenced now** by one argument on the `explode` call (§8.5 #5). | Removes a known trap before any Polars upgrade. |
| 16 | **No test data exists for these scripts**; three of the four runs of the first one stopped on a path or a gate (chat: "the scripts themselves are untested"). | A small fixture with the manifests' real layout would have caught two of the three. |
| 17 | **The A5 how-to should be regenerated or retired** (§8.5 #10). | It contradicts the script on the file name, a manifest key and the gate value. |

### 3.8 A6 — identifier tables and merge rules (record A6, §11)

Ideas, limits and unanswered questions this chat leaves for a capability iteration. "(chat)" marks
ones the chat itself raised; the rest are the documenter's **[I]**.

| # | hook | why it matters |
|---|---|---|
| 1 | **The two CUIs behind 719 were never identified**, and nothing measured what counting `concept_ids` would give (§8.5 #1). | E23 is closed on an assumption. One query would turn it into a fact, or show another cause. |
| 2 | **Re-audit A4's collision file** (chat: E25) — and make A4's report count groups of nodes rather than keys on several rows (§8.5 #2). | Three figures for one thing are still in the status document; the explanation is one query away. |
| 3 | **List the six groups between 69 and 75** (§8.5 #4). | E24 is open on an explanation by elimination. |
| 4 | **One rule, in one place.** The rule the documents state (LCC membership first) is not the rule the map-building script applies; A4 applies its own copy of the older rule; the fourth script holds a third (§8.5 #5). (chat: "Wire A4 to consume data/manifest/a6_drug_collapse.parquet".) | On data where a group crosses the LCC boundary the three would disagree. A4 reading the map would also make the re-run branch real (§8.5 #9). |
| 5 | **The first script's comparison with A4's flags** should be made complete or removed (chat: turns 5, 9); as it stands it prints "OK" for 19 of 49 on every run and writes a status of `RATIFIED_from_A4` (§8.5 #7). | A green line that the project itself has logged as misleading (A6-2). |
| 6 | **A gate for ratification** (chat: "a G10"), or the ratification check folded into the gate script. | "all gates pass" and "A6 complete" do not cover the one thing the chat argued about. |
| 7 | **The ratification script should count what it skips**: keys with no whitelist row; and print the agree count in its closing line (§8.5 #8). | Otherwise RATIFIED can be reported on a subset. |
| 8 | **The drug collapse map has no reader.** 56 of its 75 groups are not Launched-touching (chat: "computed for completeness and never read"), and no later step is recorded as reading the map at all (§12.3). The whitelist was built by A4's own rule. | Either the map should be what A4 consumes, or it is documentation only. |
| 9 | **The tie-breaks were chosen, not examined.** Nobody looked at the 21 disease pairs or the 19 drug pairs: how far apart the degrees are, how often the prefix or approval tie-break decides, whether "most edges" favours the less specific twin. | The representative decides which node the gold pairs and candidates sit on. |
| 10 | **The disease rule merges only nodes that share a CUI.** Two nodes for one disease where one has no CUI stay separate. | Later status: Phase B returns such twins as alternatives instead of merging (D-B2). |
| 11 | **About 11 (or 9) nodes in `disease_xwalk` are not diseases** (chat: "a one-line filter extension"; §8.5 #15). | Small, but the table is called a disease crosswalk and feeds later steps. |
| 12 | **The salt rule is a sentence.** Nothing in A6 tests A4's fallback against it, and the crosswalk's Broad column uses the key list only for compounds without a single key (§8.5 #12). | D26 is recorded as frozen with no check behind it. |
| 13 | **The crosswalks are thin.** One DrugBank ID and one Broad name per drug node (which name, where compounds share a key, is not fixed by the script); no ChEMBL or other drug identifiers; on the disease side only the CUI and a MONDO flag. | By decision (D9) no further vocabularies were joined; half of repoDB's diseases stay unreachable. |
| 14 | **Typed reach values and a gate that re-reads A5** (§8.5 #11): read 717 and 1,905 from A5's files, and re-derive the drug reach from `drug_xwalk`. | The gates would then test A6's own tables against measured values. |
| 15 | **`a6_coverage.json` holds numbers nobody looked at**: the Launched Broad key reach, the drug-reach denominator, the counts of the disease space (§6.7). | A free cross-check of the frozen 1,734 and of 2,381. |
| 16 | **Degrees from Neo4j** instead of scanning the edge tables (chat, turn 1). | Speed only; no run was timed. |
| 17 | **The warning can be silenced now** by one argument on each `explode` call (§8.5 #14). | Removes a known trap before any Polars upgrade. |
| 18 | **No test data exists for these scripts** (chat: "I can't execute them here"). All four ran correctly the first time; the branches that did not run (map defect, whitelist drift, the re-run) have never been exercised. | The untested branches are the ones a changed dataset would reach. |
| 19 | **Regenerate or retire the A6 how-to; bring how-to v2's A6 section into line** (chat: offered at turn 17). | Both still describe 69, 34 and — in v2 — 719. |

### 3.9 A7 — leakage filter and holdout (record A7, §11)

Ideas, limits and unanswered questions this chat leaves for a capability iteration. "(chat)" marks
ones the chat itself raised; the rest are the documenter's **[I]**.

| # | hook | why it matters |
|---|---|---|
| 1 | **The contraindication ablation** (chat; the user, turn 4): keep or remove `DRG-PHE` contraindication edges, everything else fixed; read on the agent and on the drug-cold and random splits. | 8,279 edges of "genuinely mechanistic signal" were removed to be safe; the cost is unmeasured. |
| 2 | **Make the random split reproducible** — sort the pairs before drawing (§8.5 #5). | A frozen seed does not freeze a split drawn by row position. |
| 3 | **One exclusion list per split** (§8.5 #6): subtract each split's own holdout. | Used with the drug-cold or random split, the present list hides the pairs to be found. |
| 4 | **Replace the typed constants by values read from files** (§8.5 #4): the census for 79,949 and 70,380, A5's manifest for 3,969, A4's for 1,700; and write measured values into `a7_decisions.json`. | The chat's one failed run came from a typed number; four remain. |
| 5 | **A real attribution check** (§8.5 #2): print the pairs on alternate nodes; require that every merged pair maps to a chosen node of the map; do the same for negatives. | D31 says "Verified"; the present check proves nothing. |
| 6 | **Gate what is not gated** (§8.5 #8): the evaluable counts, the split sizes, the negatives' disease IDs, the other two splits, the presence of every inherited manifest. | The gate passed 10 of 10 without looking at the numbers the status document then recorded. |
| 7 | **Reachability, not edgelessness** (chat): which whitelist and holdout drugs have a path to a disease. | Later status: done at A8; 135 and 23 against this chat's 86 and 13. |
| 8 | **Report misses in pairs** (§8.5 #11): how many holdout *pairs* sit on unscoreable drugs, per split. | Recall is counted in pairs; the chat's "13 of 466" is in drugs. |
| 9 | **Negatives are an afterthought of the split** (§8.5 #7): the number of held-out negatives falls out of which entities were drawn (208, 319, 323). Neither a ratio nor a minimum is set, and only positives define the entities. | AUROC and AUPRC depend on the mix; the headline holdout is 3.8 to 1. |
| 10 | **Negatives resolve more often than positives** (chat, status document: 64% against 47%). Why was not looked at. | "base rate in the evaluable set ≠ raw gold ratio". |
| 11 | **Only about 5% of the holdout is independent of the graph** (chat: the circularity caveat). No split or report separates the roughly 217 graph-independent positives. | The same limit as at A5; A7 froze a holdout without a stratum for it. |
| 12 | **4,333 drugs have nothing but indication edges** (chat: E27), and the drug-to-gene layer is "sparse to begin with (DRG-GEN only ~20,694 edges across 16,766 drugs)". | It bounds what any path-based method can score; adding mechanism edges would move it. |
| 13 | **The manifest does not cover the whole chain** (§8.5 #10): A4's and A5's manifests and `a6_decisions.json` are not inherited, and files added to the bundle later are not recorded. | The bundle is meant to be the one frozen reference. |
| 14 | **The reachability script should be retired or finished** (§8.5 #15), and the 2-hop bound was never tried. | It is in the repository's history as delivered, with a misleading header. |
| 15 | **Silence the two warnings** (chat for `map_elements`; §8.5 #9 for `explode`). | One argument and one expression. |
| 16 | **Bring the A7 how-to to the end of the chat, and how-to v2's A7 section up to date** (§8.5 #19). | Both stop before the measurements. |
| 17 | **Keep the import's output** (§8.5 #12). | The filtered graph's gate result exists in this record only as a reply's summary. |

### 3.10 A8 — training triples and reachability (record A8, §11)

Ideas, limits and unanswered questions this chat leaves for a capability iteration. "(chat)" marks
ones the chat itself raised; the rest are the documenter's **[I]**.

| # | hook | why it matters |
|---|---|---|
| 1 | **Make the leakage gate able to fail** (§8.5 #1): test the label part with its hyphen, or compare the set of relations with a list. | The check the chat valued most tests nothing. |
| 2 | **Read expected values from the earlier manifests** (§8.5 #3) instead of typing them. | A re-run on other data would fail on the typed numbers, or pass on stale ones. |
| 3 | **Record the undirected labels and their counts after filtering** (§8.5 #5). | Promised three times, for Phase D's inverse-triples setting; not in the file. |
| 4 | **Fingerprint the 27 edge tables and the three reachability files** (§8.5 #6, #22). | Their identity is not on record. |
| 5 | **Look at the 5,761 self-loops** before dropping them (chat, how-to §1). | "some self-loops may be labels you'd want to keep". |
| 6 | **Find out what the 2,468 are** (§8.5 #18): drugs with edges and no path to a disease. | Over a third of the unreachable drugs; 49 sit in the whitelist. |
| 7 | **State the ceiling in pairs**, per split (§8.5 #19), and print the edgeless share per split and for the whitelist from the flags already written (§8.5 #17). | Recall is counted over pairs. |
| 8 | **Reachable is not the same as findable.** A component test says a path of some length exists. The two-hop query of the how-to (chat) would show how many drugs reach a disease only through long paths. | Later path-based steps work with short paths. |
| 9 | **A second triples file with bare relations**, if a tool needs one (chat). | Kept as an option; not built. |
| 10 | **Both directions on disk** as the alternative to inverse triples (chat). | The choice affects how undirected relations weigh in training. |
| 11 | **The evaluation of the agent against the baseline** (chat, turn 21): test on discordant pairs; allow for several pairs per drug; one primary endpoint; an interval instead of a yes/no. | The independent positives are few (§12.3 R14). |
| 12 | **Bring the how-tos into line**: the A8 how-to (§8.5 #10) and how-to v2's A8 block (chat, E28). | Both describe something other than what ran. |
| 13 | **Give the status document a run order for A8** (§8.5 #25). | It is the place earlier steps put theirs. |
| 14 | **Script the container change** — stop, remove, run, check — and keep the plugin file locally. | It failed once by hand, and it depends on a download at start. |
| 15 | **Keep the marker node out of projections**, or count it knowingly (chat, E30). | 190,532 against 190,531 needed an erratum. |
| 16 | **Replace the deprecated field of `gds.graph.drop`** (chat, C-5). | Cosmetic now. |
| 17 | **Check IDs for tabs and line breaks** before writing a tab-separated file (chat, turn 3). | Suggested; not done. |
| 18 | **Indirect provenance is empty on the two largest edge families** (chat, how-to §6). | Any weighting by it would treat them as unsourced. |
| 19 | **By the A7 chat's count, 86 of the 135 dropped whitelist drugs are edgeless**: by erratum E27 their only edges were indications. | The filtered graph cannot say anything about drugs known only through what they treat. |

### 3.11 A8x — the status document extended (record A8x, §11)

"(carried)" marks points that Part II takes from the A8 document; the rest are the documenter's
**[I]**.

| # | hook | why it matters |
|---|---|---|
| 1 | **Two ways of superseding now exist** — rewriting rows in place, and appending a part that "wins". A log that is only ever appended to, with the current view generated from it, would remove the choice. | The same update exists in two shapes (§12.3 R1), and an appended part leaves the body contradicting it (§8.5 #5). |
| 2 | **Check a merge against its source mechanically.** Here the base was proved unchanged; the appended content was not compared with the document it came from. | A dropped or altered row would not have been noticed (§8.5 #3). |
| 3 | **The status document has no run order for A8** (§8.5 #6). | It is the one step from A4 on without a reproduction block. |
| 4 | **One numbering across phases.** D-A8-n beside D1–D35; C-n restarting in each phase's document. | "C-3" is ambiguous without its phase (§12.3 R10). |
| 5 | **Date changelog rows from the run's own files**, not by judgment. | A7 is dated a day after A8 (§8.5 #12). |
| 6 | **Name the versions of the status document.** `(3)_updated_to_A7`, `_updated_to_A8`, `_updated_to_A8_full` and `_COMPLETED` are four names for stages of one document. | Which file is current cannot be read from the names. |
| 7 | **The coverage ceiling in pairs** (§8.5 #16). | Recall is counted over pairs; the ceiling is given in drugs. |
| 8 | **2,468 drugs have edges but no path to a disease** (carried). What they are connected to is not described. | They are over a third of the 6,801 unreachable drugs, and 49 of them sit in the whitelist. |
| 9 | **How-to v2's A8 snippet** still writes the bare relation (carried, E28). | Anyone following the how-to gets about 33 merged relations instead of 50. |
| 10 | **Always attach the scope to "edgeless"** (carried, C-6), and keep 982, 984, 4,333 and 135 apart (carried, C-3). | Four close integers with four meanings. |
| 11 | **Indirect provenance is empty on the two largest edge families** (carried, contract C3). | Any weighting by indirect sources would treat them as unsourced. |
| 12 | **How many undirected labels are in the triples** (§8.5 #10). | The Phase D configuration is meant to refer to that count. |
| 13 | **The deprecated return field of `gds.graph.drop`** (carried, C-5). | Cosmetic now; a break at a later GDS version. |

### 3.12 Phase B — retrieval (record B, §11)

Ideas, limits and unanswered questions this chat leaves for a capability iteration. "(chat)" marks
ones the chat itself raised; the rest are the documenter's **[I]**.

| # | hook | why it matters |
|---|---|---|
| 1 | **Retrieval beyond two hops by another method** (chat; the user's choice for the next iteration: degree-weighted path counts by matrix products). | The chat's central open item; App. E29 sets out the options. |
| 2 | **Thresholding disease–gene edges by association confidence** (chat: "the cheapest lever"). Whether the edge table carries a score was not looked up. | 9.7 million edges of one type dominate every walk and every count. |
| 3 | **Find out what actually times out** (§8.5 #17): time the third hop for a sparse and for a dense disease; count two-hop drug paths per holdout disease; try the search with disease nodes barred from the middle of a path. | The chat changed its explanation three times and tested none of the three directly. If walks back through other diseases are the cost, a small change to the search restores three hops. |
| 4 | **Remove the four idle types** (§8.5 #14) or raise the depth where they could matter. | They cost traversal and produce no path. |
| 5 | **`limit` before the whitelist** (§8.5 #16): filter on the whitelist inside the search, or page. | The pool for a well-connected disease is the first 500 paths in traversal order. |
| 6 | **Tell the three kinds of miss apart** (§8.5 #28): no path; path beyond the limit; path through a hub. | "Retrieval is the binding constraint" needs to know which. |
| 7 | **The 84 of 97** (§8.5 #29): graph-independent positives whose drug is not on the whitelist. Phase D's "plus_true" mode exists for this. | Under the whitelist the novel cut has 13 scoreable pairs in three splits. |
| 8 | **Look at the 13**, and at a sample of the 378 / 370 / 442 reachable-but-missed pairs. | The "structural" explanation of the zero was never held against a single pair. |
| 9 | **Weights per split, tuned on held-out data** (chat). Every split ran with the disease-cold weights. | Median rank 77–85; the reply calls the ranking "nearly useless here". |
| 10 | **Specificity that knows the gene** (§8.5 #21): a gene's degree or the association's strength, not only the rarity of the relation name. | The term rewards an unusual annotation verb; it cannot tell a promiscuous transporter from a specific target. |
| 11 | **Hub degrees over the metapath's own types; a threshold per label** (chat, turn 65; §8.5 #15). | The blacklist is drawn on edges the walk never uses. |
| 12 | **The fuzzy layer and the thresholds** were never exercised or tuned (§8.5 #3); a middle tier between 0.70 and 0.85 (chat). | Linking is outside every measured number: B7 starts from node ids. |
| 13 | **The tie-break in the linker** (chat, twice). | One line; makes the linked twin reproducible. |
| 14 | **Retrieve for the alternatives too**, or choose the twin with more paths (chat, turns 25, 29). | The reason given for option 1 was that the twins may be connected differently; nothing uses that yet. |
| 15 | **Evidence sentences for the ADME relations** (§8.5 #26); gene symbols instead of long names; which source belongs to which edge. | These sentences are what a language model reads in Phase C. |
| 16 | **Orient the triples, or drop `rel_starts`**; carry the tier in the contract or drop it (§8.5 #25). | Two promised properties are not in the output. |
| 17 | **Metabolites and hormones among the candidates** (chat). | GLUTAMIC ACID leads the list for type 2 diabetes in every version of the ranking. |
| 18 | **Make `b3_discover_types.py` read the type table where it is** (§8.5 #24); drop the fallback (chat). | Two silent failure modes remain armed. |
| 19 | **A run-order section in the status document** (§8.5 #32). | Phase B's commands exist only in the chat. |
| 20 | **A drug dictionary and the two-direction contract** (chat: "a **known future v2.0**"). | Deferred by decision. |
| 21 | **A stricter schema** (§8.5 #7) and a validation step in the tools. | The one validation was a one-off on one contract. |
| 22 | **A cache on disk** for B7 (chat, turn 109); the sources join in one pass (chat, OB-7). | Each split re-ranks every disease. |
| 23 | **Pin and record**: the SapBERT revision; exact package versions; the APOC jar's checksum; the `docker run` line as a script. | The container was rebuilt by hand three times from a remembered line. |
| 24 | **One stratum definition for Phases B and D** (§8.5 #30). | The two phases count 33 and 31, 26 and 24 for the same splits. |

### 3.13 Phase C — the agent (record C, §11)

Ideas, limits and unanswered questions this chat leaves for a capability iteration. "(chat)" marks
ones the chat itself raised; the rest are the documenter's **[I]**.

| # | hook | why it matters |
|---|---|---|
| 1 | **Retrieval beyond two hops** (chat; Phase B's OB-1). | The chat's conclusion: no ranker can recover a drug that retrieval never returns; on Stratum A none does. |
| 2 | **A larger retrieved pool for the capability run** (chat; OB-C2), and reasoning over more than the first 10 of 20. | Reachable true drugs sit at a median rank near 80 in Phase B's order; today they fall into the tail. |
| 3 | **Order the tail by a score, not by the alphabet.** Drugs the agent did not reason about could follow in KGE or Phase B order. | Today the agent's rank for an unseen true drug is the position of its id string; every recovery figure of the agent, and the "degenerate" paired rows, come from that. |
| 4 | **Measure the ungrounded baseline instead of writing constants**; bring back the middle baseline (drugs without paths) that was built at turn 69. | The gap is currently 1.0 minus the agent's own rate; the fairer baseline the user asked for is in no evaluation. |
| 5 | **Calibration against an outside truth**: confidence against whether a pick is a held-out true drug, or against scored plausibility (chat names the limit). | The reported AUROC compares two outputs of one generation. |
| 6 | **Name the 0.25 for what it is** — the share of picks the model declines — and report failed citations separately (chat, turns 65, 193). | A rate of 0.25 and a rate of 0 are both called hallucination, of the same data. |
| 7 | **C7, when run** (chat; OB-C1): take the highest-confidence faithful pick, not the first in retrieval order; switch thinking off in `generate_text`; use one source for drug names; a rater other than the builder. | The scripts are untested and the worksheet may leak which system wrote an item. |
| 8 | **A system-level score for non-KGE rankers** (chat; D-C11): the pseudo-score function exists and is unused. | Phase D's discrimination test has no agent column. |
| 9 | **Per-split ranking weights** (chat; OB-C3). | One weight set, tuned for disease_cold, serves all splits. |
| 10 | **Quantisation and the serving benchmark** (chat; OB-C4); **TxGemma-Chat as reasoner; the property tool to demote metabolites** (chat; OB-C5). | Stretch items S1 and S3; the top retrieved candidate for type 2 diabetes is a metabolite. |
| 11 | **Explanations in the agent's normal output** (chat defers them to C7). | Since turn 53 a pick carries path ids and a confidence, no text. |
| 12 | **A call log that names the disease, the drug and the prompt.** | A logged decision cannot be traced to its question today. |
| 13 | **A repeatability check that compares picks**, not summaries: diff the per-pick records of two full passes; fix the bin edges of C8. | Two passes differ by one or two decisions per split; one pick is counted in two bins. |
| 14 | **Settle the zero-candidate check with ids** (OB-C6): compare the abstaining diseases with Phase B's list of diseases without candidates. | The counts match; the identity was never checked. |
| 15 | **Bring the files into line with what ran**: the hand edits, the folder, the lock file; a script instead of the shell block for the paired summary; intervals for the C8 figures. | A re-run from the delivered files fails at the first served generation. |
| 16 | **Does InChIKey matching matter at all?** Check whether any of the 28 colon-form drugs has a CHEMBL twin. | A decision of the status document rests on it; no delivered code implements it. |
| 17 | **What the graph spot check covers**: sample cited paths across all diseases, and fail when nothing was checked. | Today it looks at the same five diseases every run and passes silently with zero paths. |

### 3.14 Phase D — baseline and evaluation (record D, §11)

Ideas, limits and unanswered questions this chat leaves for a capability iteration. "(chat)" marks
ones the chat itself raised; the rest are the documenter's **[I]**.

| # | hook | why it matters |
|---|---|---|
| 1 | **Stop the training on indication triples.** The validation part is 5,000 triples drawn from all training triples, almost all of them mechanism edges. | The epoch that is kept is the best one for predicting mechanism edges; the baseline is judged on indications (§8.5 O24). |
| 2 | **Try more than one configuration.** One model type, one dimension, one learning rate, one negative per positive were trained; the script already takes `ComplEx` and `TransE`. | The "floor" every other system is compared with is a single untuned run. |
| 3 | **A proximity-only KGE**, trained without indications (chat; the how-to's D6). | The comparator that shares the agent's information; listed since turn 15, never built. |
| 4 | **A larger Stratum A** (chat, turn 117). | 38 / 31 / 24 pairs: one hit moves Hits@10 by three to four points, and no interval of the chat separates two systems. |
| 5 | **Candidate coverage.** 32 of 38, 27 of 31 and 20 of 24 Stratum-A drugs are not among the 1,565 candidates (chat). | In `whitelist` mode about a third of every holdout cannot be found by any system. |
| 6 | **Evidence from outside the graph** (chat): "That argues for retrieval/reasoning that brings in evidence *outside* the embedding's reach (literature, mechanism paths), not just a better scorer over the same graph neighborhood." | The chat's reading of misses that are deep, not near. |
| 7 | **A chance floor that is a distribution**: many seeded shuffles of a sorted list, or the expectation by formula. | Today "chance" is one shuffle per split that cannot be repeated; on disease_cold it differs from the KGE by less than two shuffles differ from each other (§8.5 O49, O53, O68). |
| 8 | **Per-query tables that keep what was run**: one file per split, or append; a fixed row order before re-sampling. | F10 lost a table; the intervals move between runs on the same data (O66). |
| 9 | **Settle ED9 by the test it names**: one D3 run per split, or give D3 the per-split copy and retire the question. | The re-run of turn 124 repeated the original conditions (O75). |
| 10 | **Check the negatives against the graph's indication edges**, and against the other splits' positives. | A failed pair that is also a graph indication was trained as a positive (O62). |
| 11 | **Why is AUROC below 0.5 on the random split?** The interval for A and B together lies under 0.5. | The KGE scores failed pairs above held-out true pairs there; the status text says the opposite (O59, O70). |
| 12 | **Record what was trained**: best and stopping epoch, validation score, library versions, the command, per split; a meta field that means what its name says. | Two of three trainings left none of this (O29, O32). |
| 13 | **A score for systems that only rank** (chat: rank-derived pseudo-scores, one convention for both). | D5(b) has a KGE column only. |
| 14 | **Retrieval instrumentation** (chat): "Emit, per query, whether the true drug was in the retrieved evidence set. If you don't capture it at retrieval time, you can't reconstruct it later." | It separates a retrieval miss from a ranking miss in D8. |
| 15 | **Bring the status document up to the chat's end**: the two closures, a run order for D2 to D8, the statements of O14, O47, O59 and O60, the missing row for `check_holdout_negatives.py`. | A reader of the document today finds two debts open that were paid, and no way to re-run six sub-stages. |
| 16 | **Decide the metric of record** (chat). | Deferred three times (turns 82, 83, 117). |
| 17 | **A gate script for D0 and D1.** | "D0 complete" and "GD1 4/4" rest on no script (O12, O13). |
| 18 | **One classification of held-out pairs for all phases.** | Phase B counts Stratum A differently (§12.3 R7). |

### 3.15 Phase E — deployment and report (record E, §11)

Ideas, limits and unanswered questions this chat leaves for a capability iteration. "(chat)" marks
ones the chat itself raised; the rest are the documenter's **[I]**.

| # | hook | why |
|---|---|---|
| 1 | **Tractable 3-hop retrieval** (chat, turn 91): a search bounded at each level, or mechanism subgraphs computed in advance | By the Phase B status document the only lever for Stratum A; a plain third hop timed out |
| 2 | **A negative-control run** (chat, turn 63): made-up diseases, expecting abstention | Would give the "specificity" criterion a measured figure |
| 3 | **The four parked measurements** (chat, turn 63): accuracy of the linker on a labelled list of names; cited paths over retrieved paths per candidate; a test of direction and sign of cited edges; throughput of the served model against the in-process one | §7.4 |
| 4 | **Latency**: the API already times every call | One of the two criteria the user set aside |
| 5 | **Gene names on the nodes** (chat, turn 43) | The graph shows gene ids |
| 6 | **An explanation on demand** from the C7 generator (chat, turn 41) | `rationale` is empty by design |
| 7 | **Drawing a graph only when asked for; a fixed layout; a cap on paths** (chat, turns 49, 51) | Speed of the explorer |
| 8 | **A longer context** on the 48 GB card (chat, turn 5): `--max-model-len` above 8192 | The limit was set for 24 GB |
| 9 | **One start path.** Bring the Compose file in line with the serve script (served name, key, memory share, the database image), send the key in `e1_up.sh`'s wait — or drop both and document `serve_env.sh` | Two descriptions of the stack exist; one is untested (§8.5 O4, O13) |
| 10 | **A mode switch in the explorer**, or the picker run in `whitelist` | So that a picked disease shows in the demo what the picker saw (§8.5 O38) |
| 11 | **Return the paths with the answer** instead of retrieving them a second time | What the viewer sees would be what the agent read (§8.5 O28) |
| 12 | **Wording of the grey badge**: "not supported" instead of "abstained at pick" | Abstention is a disease-level outcome in the project's figures (§8.5 O29) |
| 13 | **The whitelist holds metabolites and hormones** | Glutamic acid first for diabetes; the Phase B status document already lists this as a caveat (§12.3 R20) |
| 14 | **The healthcheck**: test all seven removed relation types; name the two GPU checks for what they measure | §8.5 O14, O15 |
| 15 | **The report's discrimination paragraph**: on the random split the KGE separates positives from negatives *below* chance; say so, and give AUPRC as lying within its interval of the prevalence | §8.5 O49, O50 |
| 16 | **The report's data and retrieval sections**: the meaning of 94.5%, 217, 49%, 70,380 and of the pool recall | §8.5 O52, O53 |
| 17 | **Intervals that can be regenerated**: the D5(b) and D7 intervals differ from run to run | The report's interval ends cannot be reproduced from the scripts (§12.3 R6, R8) |
| 18 | **A step-level run order** in the README | It has the order of phases only; the step orders are in the §10.2 sections of the conversation records (§12.3 R14) |
| 19 | **A status document for Phase E**, with the key, the served name, the preamble and what ran | None exists; the facts are spread over replies |
| 20 | **A summary figure for the walkthrough** (chat, turn 73); the per-cell file read directly if a dashboard is ever wanted (chat, turn 63) | — |
