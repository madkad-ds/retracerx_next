# ReTraceRx — Conversation record: Phase B (Graph-RAG retrieval) — Part 4 of 12: problems and corrections, open items

Continues Parts 1–3 (§0–§7). The rules this record follows, the evidence tags and the jargon are
set out at the top and in §0 of Part 1. In brief: **[V]** = visible in the chat transcript ·
**[I]** = the documenter's own inference or observation · **[U]** = not recoverable from the
transcript. *App.* references point into Parts 6–12.

This part is the chat as it stood. Information from later project documents appears only where it
is headed "later status".

**Amended at the index (2026-11-19).** One statement of the documenter's, the second sentence of
§8.6, was corrected; the earlier wording stands beside it in parentheses. See entry AM2 of the
register of amendments in the project index (`RETRACERX_CHATDOC_INDEX_…`). Nothing else in this
part was changed.

---

## 8. Problems and corrections

### 8.1 Failures (in order)

F1 … F10 are this record's labels. The third column gives the entries of the status document
written at turn 133 that cover the failure; its failure log has five entries (B3-1 … B3-4, B4-1).

| # | turn | status doc | what | surfaced as | fix | cost |
|---|---|---|---|---|---|---|
| F1 | 38 | B3-2 | The container has no APOC plugin. | "APOC: MISSING" from the new preamble (App. C7) | F2. | — |
| F2 | 40, 50 | B3-2, E-B5 | With the APOC Core jar 5.26.2 in the plugins folder the server (5.26.28) stops at start: `NoSuchMethodError … ObjectUtils.getIfNull` in `apoc.ApocConfig` (App. C9, C15). | The preamble waits 120 s, then a connection error (App. C8, C13); container "Exited (1)". | After two re-creations of the container: jar 5.26.28 (turn 55). Bolt up at 09:06 (App. C16). | About 50 minutes by the log times (08:15 to 09:06) **[I]** |
| F3 | 48 | (in its §2) | `neo4j/plugins` on the host belongs to the container's user, so the download cannot be written. | "Permission denied", curl error 23 (App. C12) | `sudo chown` on the folder (turn 49). | One failed download |
| F4 | 58 | B3-4, E-B7 | `b3_discover_types.py` writes the `_Meta` properties to JSON; one is a date-time value. | `TypeError: Object of type DateTime is not JSON serializable` (App. C17) | `default=str` (turn 59). | One failed run |
| F5 | 66 | B3-3, E-B8 | `b3_metapath.json` was not on the box. `b3_retrieve.py` fell back to the how-to's four relation names, of which one exists: nine `INTERACTS_WITH` types. | **No error**: "metapath: 9 composite types" and "0 candidate drugs" (App. C21) | The file created by heredoc (turn 71). The fallback stays in the script. | One misleading run; three turns |
| F6 | 80 | B4-1, E-B4 | `b3_discover_types.py` looks for the type table under `data/`; it is under `data/manifest/`. No edge counts, so every edge got specificity 0.5. | A warning line; the specificity column shows two values only (App. C26) | Counts written into `b3_rel_types.json` by a one-off (turn 87). The script is not changed. | One ranking read on flat specificity; four turns to find the file |
| F7 | 100 | — | `jsonschema` is not installed; the schema file named in the snippet does not exist. | `ModuleNotFoundError` (App. C34) | `uv pip install jsonschema`; the schema cut out of the contract document (turn 101). | One failed run |
| F8 | 106 | B3-1 | One time-out in the path search ends `b7_eval.py`; nothing is written. | `TransactionTimedOutClientConfiguration` (App. C37) | try/except per disease (turn 107). | One failed run |
| F9 | 110 | B3-1, E-B9 | At three hops and 30 s, 30 of 134 diseases time out. | 30 warning lines; the run completes (App. C39) | Two hops (turn 115). | One evaluation discarded |
| F10 | 114 | E-B9 | "Option 2" — 27 types, three hops, 90 s — still times out for pneumonic plague. | Time-out after 1 min 34 s (App. C41) | Two hops. | One probe |

The status document's own summary of F9 and F10 (its E-B9): "3-hop metapath explodes on dense
`DIS_GEN` diseases (1,901 with >1,000 gene assocs); times out even at 90s and pathway-only
bridging." On that reading see §8.5 #17 and #18.

### 8.2 Two investigations, step by step

**(a) The APOC plugin (turns 38–57).**

| step | turn | what happened |
|---|---|---|
| 1 | 38 | First use of the preamble: 50 types, the filtered store — and no APOC. The preamble's own hint is to re-create the container with `NEO4J_PLUGINS='["apoc"]'`. |
| 2 | 39 | The reply prefers copying a jar into the container, "the lowest-risk fix", so as not to rebuild the `docker run` line. It writes `APOC_VER=5.26.2` with the comment "set to the newest 5.26.x". |
| 3 | 40 | The user runs it as written, with 5.26.2. After the restart the server never answers. |
| 4 | 41 | **First explanation:** "an APOC Core jar whose version doesn't satisfy the server's `5.26.28` requirement". Advice: look at the logs; remove the jar; "the newest APOC on the `5.26.x` line … is safer than `5.26.2`". |
| 5 | 42–43 | The log shows `NoSuchMethodError` inside `apoc.ApocConfig`, two lines after "Building Graph Data Science Extras extension...". **Second explanation:** "it's **not** a version mismatch — it's a **classpath dependency clash**"; GDS "ships the old commons-lang3"; "the jar is fine". Advice: move GDS out of the plugins folder (App. E8). |
| 6 | 44–46 | The commands need a running container, and it will not start. The reply lists options A, B and — correcting B in mid-reply — C. The mounts show that the plugins folder is not mounted. |
| 7 | 47 | The reply notes that option C would not change the stopped container either, and recommends re-creating it: `docker commit` to an image `retracerx-neo4j:prefix`, rename the old container to `retracerx-neo4j-broken`, `docker run` from the committed image with a third bind, `neo4j/plugins` (App. D9). The empty folder "masks whatever was baked in the layer". |
| 8 | 48–49 | The new container runs, without APOC. The download into the folder is refused (F3); `chown`, download 5.26.2 again, restart. |
| 9 | 50–53 | Down again. "the empty-plugins bind apparently did **not** fully mask GDS". Advice: re-create once more, from the stock image `neo4j:5-community` (App. D12). |
| 10 | 54–55 | The user pastes log lines stamped 08:59:44 in which GDS loads and APOC fails. **Third explanation:** "GDS is loading even on stock `neo4j:5-community`" — "it's **baked into the official image**"; "the version-mismatch theory was wrong"; "**Your APOC jar is too old for its own commons-lang3 dependency.**" Advice: remove the container, put the newest 5.26.x jar into the folder, run from the stock image (App. E9, D13). |
| 11 | 56–57 | "Bolt enabled on 0.0.0.0:7687." at 09:06:43. "the whole Neo4j detour is closed". The version installed shows three turns later: "APOC 5.26.28". |

What this sequence did and did not establish is in §8.5 #9 and #10.

**(b) The time-outs at three hops (turns 106–123).**

| step | turn | what happened |
|---|---|---|
| 1 | 106–107 | The evaluation stops on a time-out. Explanation: "one of your 134 held-out diseases is a **high-degree disease**"; "My guess, given only ~1 of 134 diseases hit it". The script is made to go on after a failure. |
| 2 | 110–111 | 30 diseases fail. Explanation: "the failures cluster hard in `EFO_0007xxx`/`EFO_1000xxx`"; the cause "most likely" the gene–gene hop. A probe: chickenpox with `max_level` 2 **and** the time-out raised to 90 s. |
| 3 | 112–113 | The probe returns 83 drugs. "Diagnosed — it's the 3-hop gene-gene explosion, exactly as suspected." Option 2 removes four of the five gene-side bridge types and returns to three hops. |
| 4 | 114–115 | Option 2 times out. "So the explosion isn't the interactome — it's the **`DIS_GEN` fan-out itself**: this disease has so many associated genes". Two hops. |
| 5 | 116 | The same disease at two hops: 20 drugs, 20 paths, 0.66 s. |
| 6 | 121–123 | A count over all disease nodes: 3,027 with more than 500 gene associations, 1,901 with more than 1,000. "dense diseases are the norm, not the exception"; "`max_level: 2` is the right MVP decision, confirmed by data". |

### 8.3 Statements the chat itself corrected

| said at | statement | corrected at | correction |
|---|---|---|---|
| 1 | B0 installs "torch==2.13.0" in every step "so uv can't move it" | 17 | "re-running the bare `uv pip install \"torch==2.13.0\"` risks pulling a CPU wheel over it. Skip it". The script keeps the lines. |
| 1 | The source tag will read "`name` or `synonym:<key>`" | 21 | The first script wrote plain `synonym`; the rewrite writes `synonym:exact`. |
| 19, 21 | Broad and narrow synonyms are "a big part of your **2,879 ambiguous surfaces**"; the count "should fall well below 2,879" | 23 | 2,494; "The residual 2,494 is expected and largely structural". |
| 29 | `T2DM` and `diabetis` will go through the fuzzy layer | 31 | `T2DM` is an exact synonym; `diabetis` falls through to the embedding layer. |
| 39 | Copying the jar is "the lowest-risk fix" | 41–55 | §8.2 (a). |
| 41 | A version mismatch | 43 | "it's **not** a version mismatch" |
| 43 | A clash with a GDS jar in the plugins folder; "the jar is fine" | 55 | "That changes the diagnosis completely." |
| 45 | Option B (`--volumes-from`) | 45 | "Wait — `--volumes-from` only shares *volumes*" |
| 45 | Option C removes the jar | 47 | "doesn't persist back — `--rm` throws the change away" |
| 47 | The bind "should shadow" GDS | 51 | "apparently did **not** fully mask GDS" |
| 61 | The gene–disease type is "very likely" `GEN_DIS__ASSOCIATED_WITH`; 18 relation names as a start | 63 | `DIS_GEN__ASSOCIATED_WITH`; 31 explicit types. |
| 63 | The "31 types" check | 71 | "was in my sandbox, not your repo" |
| 65 | The threshold of 3,000 is "arguably *too loose*" for genes | 73 | "**3,000 looks fine after all.**" |
| 77 | Specificity will push ADME paths down "two ways" | 81 | No counts were loaded: "specificity collapsed to a two-value flag". |
| 81 | Backfill the counts through APOC; "clear the cached specificity" | 83, 87 | From the type table; "the cached specificity resets on a fresh process". |
| 83 | The type table's columns have to be guessed | 87 | They are `type` and `census_count`. |
| 85 | `okg_census.json` "is actually the better source" | 87 | "`a3_type_table.parquet` **is** under `data/manifest/`, with exactly the columns needed". |
| 77 | Path specificity = mean over edges | 89 | The maximum. |
| 77 | Weights 0.6 / 0.3 / 0.1 | 91 | 0.2 / 0.4 / 0.4. |
| 99 | Validate against `docs/retrieval_contract_v1.schema.json` | 101 | That file "**doesn't exist yet**"; it is cut out of the contract document first. |
| 107 | "~1 of 134 diseases" | 110 | 30. |
| 111, 113 | "it's the 3-hop gene-gene explosion" | 115 | "the explosion isn't the interactome" |
| 113 | "I'd go **option 2**" | 115 | "**option 2 doesn't fix it.**" |
| 115, 121 | A per-disease fallback to two hops as a later fix | 123 | "The density result kills the \"quick 3-hop fallback\" idea." |
| 121 | `repodb_resolved.parquet` "has okg_drug_id/okg_dis_id + edge flag" | 123 | It "doesn't carry a direct \"was this an indication edge\" flag". |
| 103 | The graph-independent cut: "join … to `a5_circularity`" | 123 | The removed-edge list is used. |

### 8.4 Small operational confusions

| turn | what happened | resolution |
|---|---|---|
| 0 | The upload is named with a doubled R ("RReTraceRx_…"). | — |
| 7 | "it's a version bump on the contract you just froze" — nothing had been frozen yet. | The contract is frozen at turns 12–13. |
| 10 | The user writes "a drug input only" and means disease in, drugs out. | The reply states its reading; confirmed at turn 12. |
| 16, 24 | The user first runs B0's steps by hand, later the script. | The script then finds everything installed. |
| 36 | No preamble for the database existed. | `neo4j_env.sh`. |
| 40 | The placeholder version 5.26.2 is used as given. | §8.2 (a). |
| 44 | `docker exec` on a stopped container. | "`exec` needs a running container." |
| 68 | The updated `b3_retrieve.py` was copied to the box, the config file was not. | Heredoc at turn 71. |
| 82 | "um" with a folder listing and no question. | Read as pointing at the missing counts file. |
| 84 | The user offers `okg_census.json`; the reply turns to it; the user then shows the type table. | Turn 87. |
| 90 | The paste gives "After" before "Before". | — |
| 118 | The user asks how to set `max_level` after having set it. | "you've very likely **already set it**". |
| 136 | "dig-gen" for `DIS-GEN`. | — |
| 31, 33, 69, 73 | Offers and intentions of the assistant that were not taken up: the tie-break patch (31, 33); dropping the fallback (69, 73); `validate_contract.py` (15); a Word version of the report (141). | §9. |
| 57 | The clean-up line names a container `retracerx-neo4j-broken2`, which the route actually taken never created. | — |

### 8.5 The documenter's observations **[I]**

Things noticed while documenting; none is stated in the chat.

| # | observation | basis |
|---|---|---|
| 1 | **Which row survives de-duplication in B1 is not fixed.** One row is kept per (surface, node) without an order; a string that is both a node's name and its exact synonym may be tagged either way, and the row order of the dictionary — which becomes the order of the index — is not fixed either. The counts by source can differ between runs in principle (they did not, App. C3, C4). | Script text |
| 2 | **That the remainder is "largely structural" was not measured.** The drop from 2,879 to 2,494 is 385. That the remaining 2,494 are mostly EFO/MONDO twins rests on the size of the two ontologies, not on a count. | Turns 19–23; App. C3 |
| 3 | **The fuzzy layer was never seen to work.** All eight strings went through the exact or the embedding layer. "the three layers are demonstrably covering their intended cases" (turn 33) and the report's "behaved correctly across all three layers" have no fuzzy case behind them. "the linker never confidently links to the wrong node" rests on eight strings. | §6.2 |
| 4 | **"rejected by 0.001"** (turn 31): 0.85 − 0.8403 is 0.0097. | App. C5 |
| 5 | **The tie-break fix was described twice and never applied.** With equal scores the linked node is the one that comes first in the dictionary (#1). For "chronic kidney disease" the two twins score 1.0; which one is returned as the link, and which as the alternative, is an accident of row order. Not in the status document's open items. | Turns 31, 33; App. C6 |
| 6 | **The contract's examples do not look like real ids and sources.** They show `CHEMBL_1431` and "DGIdb", "OpenTargets"; the store has `CHEMBL2103830`, `ENSG00000137764`, `DRUG_BANK`, `OPEN_TARGETS`. The relation names of the examples (`AFFECTS`, `GENE_ASSOCIATED_WITH_CONDITION`) do not exist. Every example writes a path drug first; B5 writes it disease first. The rule in the contract does not say which. | App. A4; App. C33 |
| 7 | **The schema is permissive.** No ban on extra keys, no bounds on `score` or `specificity`, no pattern for the identifier. It cannot tell a score of 0 put in for a missing one from a real 0 (turn 101 says it can). | App. A4 |
| 8 | **The preamble warns, it does not stop.** A wrong number of types or a missing APOC prints a line; the session goes on, and when the wait for the server fails the next block runs anyway and throws (App. C8). Turn 37 calls the check "asserted". | Script text |
| 9 | **The evidence fits the first explanation of the APOC failure, not the one that was written down.** The jar that failed was 5.26.2; the jar that worked is 5.26.28 — the server's own version. The status document (E-B5) calls this "NOT a version-match-to-server issue" and blames "the GDS baked into `neo4j:5-community`". By the A8 conversation record, GDS came into this container at step A8 through `-e NEO4J_PLUGINS='["graph-data-science"]'` on the `docker run` line; nothing shows it to be part of the image. The log lines that prompted the third explanation are stamped 08:59:44, the minute the *second* container (from the committed image) died (App. C14, C15) — they are not from a stock-image container. A committed image keeps the old container's environment, so that container would have fetched GDS again, into the new host folder **[I, not shown]**. Whether GDS loads in the final container is not shown: the last log paste (App. C16) is a selection of four lines. | A8 record, §10 and its command appendix; App. C9, C14–C16 |
| 10 | **The final `docker run` line is not the A8 line.** It adds the plugins bind and drops `NEO4J_PLUGINS`. A fresh machine set up with it has APOC only if the jar is put into `neo4j/plugins`, and has GDS only if a GDS jar is there as well — which step A8's reachability script needs. The anonymous `/logs` volume of the old container is not carried over. The status document's C-5 says "A0's container is superseded" and does not mention A8. | Turns 47–55; A8 record |
| 11 | **Leftovers.** Images `retracerx-neo4j:prefix` and possibly `:scratch`, and the container `retracerx-neo4j-broken`, are to be removed "once you've run a B3 query or two"; no paste shows it. | Turn 57 |
| 12 | **B0 as run did nothing but check.** Its three `uv` calls report "Checked" only, sentence-transformers included; the packages were there from the hand-run. The lock file is the freeze of that moment; whether it was written again after `jsonschema` was added is not shown. | App. C4; turn 101 |
| 13 | **The guard against an empty metapath did not catch the one case that occurred.** One of the four placeholder names exists (`INTERACTS_WITH`, nine types), so the list was not empty and the search ran — to zero drugs, with no error. Turn 61 says the guard "would have tripped"; turn 66 shows it did not. The reply at turn 73 counts "two silent-wrong-path incidents"; one is visible. | Turns 35, 61, 66 |
| 14 | **Four of the 31 types can never appear in a result.** A drug is adjacent only to genes. From a disease, the possible shapes within three hops are disease–gene–drug, disease–gene–gene–drug and disease–phenotype–gene–drug. A step from a gene to a pathway, process, component or function needs two more hops to reach a drug. So `PWY_GEN`, `BPO_GEN`, `CCO_GEN` and `MFN_GEN__INTERACTS_WITH` add work and no path; "3-hop only … through the sparse pathway layer" (option 2) describes paths that do not exist. At two hops the phenotype types are idle as well: only `DIS_GEN__ASSOCIATED_WITH` and the 23 drug–gene types matter. The status document says as much in one cell ("+ inert bridges"). | App. C19; turns 63, 113 |
| 15 | **Hub degrees are counted on edges the walk does not use.** The degree is over all 50 types. A gene's count includes its expression edges to anatomy, which are not in the metapath. Turn 65 says component and function nodes are "node types your metapath **doesn't traverse**"; both are in the 31 types. It also says 3,000 "blacklists everything above p99.9" for genes; the 99.9th percentile is 3,672. | App. C20 |
| 16 | **`limit` cuts before the whitelist.** The procedure returns at most 500 paths ending on any drug, nearest first; paths to drugs outside the whitelist are then thrown away. For type 2 diabetes 296 of at most 500 survive. A disease with more than 500 two-hop drug paths gets a truncated candidate list in traversal order, and its "pool" in §6.9 is that truncated list. | Script text; App. C24 |
| 17 | **A likelier cause of the time-outs.** The search is breadth-first and stops when 500 drug-ended paths are found. Where the second hop supplies 500, it returns at once (type 2 diabetes). Where it supplies fewer — chickenpox 86 on the whitelist, pneumonic plague 20 — it must go through the whole third hop, and there the walk can return from a gene to *other diseases* over `DIS_GEN__ASSOCIATED_WITH`, the largest type in the store (9.7 million edges), since disease nodes are never blacklisted. On this reading the diseases that time out are the sparse ones, not the "high-degree" ones, and removing gene–gene edges (option 2) could not help. Nothing in the chat tests it. | Script text; §6.3, §6.5 |
| 18 | **The density count does not say what it is quoted for.** 3,027 of 36,345 disease nodes have more than 500 gene associations — 8.3%. "the norm", "the majority" (turn 123, the status document, the report) is not in the number. It was counted over all `DIS` nodes, not over the 134, 295 and 353 diseases of the holdouts, and not for the 30 that failed. | App. C44 |
| 19 | **The probe at turn 112 changed two settings at once** (hops and time-out) and shows only that two hops finish. No timing was pasted before turn 116. Turn 73 calls the first retrieval "fast" without one. | Turns 111–116 |
| 20 | **The KGE term is normalised over the whole pool, not over the 20 shown.** The replies reason with "a ~1.2 spread" (−18.5 to −19.7); the scores imply a pool minimum near −20.97, a spread of about 2.45, so the 20 shown sit in the upper half. "~86% normalized-KGE" (turn 81) has no visible basis: for the first row the KGE term is 54% of the score. | §6.6 |
| 21 | **Specificity measures how rare a relation name is — nothing about the gene.** Turns 77 and 81 expect transporter *genes* to score low for being common; the term never looks at a gene. And the ADME relations are rarer than `TARGET`: before halving, `ENZYME` (0.494), `TRANSPORTER` (0.530) and `CARRIER` score above `TARGET` (0.450), so "double-demoted" (turn 89) is one demotion against a head start; a `SUBSTRATE` edge (3 in the graph) would still come out near 0.49 after halving. The scale runs over all 57 rows of the type table, removed types included. | App. C29, C30 |
| 22 | **The "coherent cluster" of anticonvulsants is one gene and one verb.** The drugs at 0.689 share the relation `BLOCKER` (241 edges in the graph) on a sodium-channel gene associated with the disease (App. C32). "ion-channel/neuronal targets that overlap diabetic-neuropathy genes" and "a legitimate repurposing literature" for pazopanib (turn 93) are the assistant's reading; no path or source is shown. | App. C31, C32 |
| 23 | **The weights were changed on one disease.** The reason given is Phase D's result; the occasion and the check are the top 20 for type 2 diabetes, in the reply that says not to tune on one disease. Candidates without a KGE score are scored on a different scale (up to 1.0 from two terms). The printed tier is the lowest tier among a drug's kept paths. | Turns 91, 93; script text |
| 24 | **The edge counts are in `b3_rel_types.json` by hand.** `b3_discover_types.py` still reads `data/a3_type_table.parquet`. Running it again rewrites the file with empty counts, and the ranking falls back to flat specificity with a warning. The status document marks this erratum (E-B4) "RESOLVED". | Turns 87, 93; §5.1 |
| 25 | **B5 does not orient triples.** `rel_starts`, returned by B3 "so B5 can orient each triple *along the path*", is not used: a triple is [node nearer the disease, type, next node], so the drug edge reads [gene, `DRG_GEN__TARGET`, drug] although the type is drug-to-gene. The `edge_tier` label promised at turns 75 and 77 is dropped: a path object has exactly four keys. `_assert_shape`'s identifier check recomputes the identifier with the function that has just made it and cannot fail. | Script text; App. C33 |
| 26 | **Four evidence phrases read backwards.** In path order the sentence is "<gene> is transported by <drug>", "<gene> is enzymatically processed by <drug>", "<gene> is carried by <drug>", "<gene> is a substrate of <drug>". If the relations mean what they mean in drug databases, the protein transports, metabolises or carries the drug, and the drug is the protein's substrate. These are the four ADME relations. The phrases for the action relations read correctly. No such sentence is among the pasted outputs. | App. A10 |
| 27 | **The tools drop the link result.** `retrieve_candidates` calls the serializer with the id, so the contract it returns has the id as `text` and as `curie`, a link score of 1.0 and no alternatives — whatever `link_entity` found. `link_and_retrieve` keeps it but is not logged. "deterministic top: True" (App. C38) compares an object with itself. | Script text |
| 28 | **The evaluation cannot say why a drug was missed.** No two-hop path, a path beyond the first 500, or a path through a blacklisted gene look the same. "three-quarters of findable true drugs simply have no 2-hop … path" (turn 121) is one of three possibilities. | Script text |
| 29 | **The zero for the graph-independent positives says little about the retriever.** Of the 97, 84 have a drug outside the whitelist and are lost before any path is walked. The argument that two-hop retrieval is "structurally blind to novel repurposing" can rest on 13 pairs; none was looked at. "the cases it can find are the circular ones it's not allowed to count" — the circular ones are counted in every "ALL" figure. | §6.10; turn 131 |
| 30 | **The rule for "graph-independent" is looser than the name.** A positive counts as circular if any removed edge with label `DRG-DIS` joins its two ids — an indication or any other relation. And the removed-edge list holds raw node ids, while the holdout is keyed on the chosen node of a merged disease (Phase D's D-D3, §12.3 R8): a positive whose edge sat on the other twin is counted as independent. | Script text |
| 31 | **What three hops would add was never measured.** The half-failed three-hop run found 120 true drugs over 104 answered diseases; the two-hop run 129 over 134. "exactly what 3-hop would recover" (turn 121) and "the load-bearing hypothesis" (turn 131) are a hypothesis; the reply says "plausibly". B7 imports the ranker directly — not the tools, the serializer or the linker — so linking is not evaluated, and its except clause counts any error as a failed retrieval. | §6.9; script text |
| 32 | **The status document against the chat.** (a) No run-order section: the commands of Phase B exist only in replies. (b) D-B1 and D-B2 are filed under B0; the contract was frozen while B1 was being written and the alternatives decision came after B1. (c) Its changelog cites D-B10 for the ADME tier, which is in D-B16. (d) E-B8: "Two incidents"; one is visible. (e) E-B6: "Recreating the container lost APOC" — the jar had kept the server from starting; the container was re-created to be rid of it. (f) §2: the torch pin "is restored in the same resolve" describes the script; turn 17 advised against it. (g) `jsonschema` is listed under B0 and "B7 schema validation"; it was used once, after B5. (h) The 233 candidates for type 2 diabetes, given as a B3 fact and gate, were measured with 31 types and three hops. (i) Not carried: #5, #14 (beyond two words), #24, #25, #26, #27, the fixed split in `b7_stratumA.py`, and that the 27-type list is option 2 left in place. | Turn 133; project doc |
| 33 | **The findings report against the chat.** Its sample sentence, "type 2 diabetes is associated with MAP2K5; MAP2K5 is a target of fostamatinib", was not produced by the system (§6.7 has the real one). "The engine is a linear pipeline of six components" introduces five. The 233 candidates appear under numbers said to be "for the two-hop system". "dense diseases are the majority". | Turn 141 |
| 34 | **The chat's last turns are later than its work.** The status document was in the project on 2026-08-01 05:20 UTC; the chat was last updated on 2026-08-05 05:29 UTC, while Phase C was being finished. Which of turns 134–141 fall on the later day is not shown. | Project doc stamps |
| 35 | **The how-to is quoted throughout and never visibly read.** Its B1 code, its B3 query, its weights, its watch-outs and its definition of done are cited; no tool call opens the upload. | Turns 1–103 |
| 36 | **Counts in passing.** "all 22 `DRG_GEN__*` pharmacology edges" (turn 63): 23 exist and 23 are listed. "0.375 = 0.5 × 0.75" (turn 81): it is the mean of 0.5 and 0.25. "~384 genes/disease" (turn 137) divides the gene associations by the 25,348 non-OBA nodes. | App. C19, C26 |

### 8.6 Errata and log numbering

Set by the status document at turn 133: decisions **D-B1 … D-B23** (§7.1); errata **E-B1 … E-B10**;
open items **OB-1 … OB-8** (§9); failures **B3-1 … B3-4, B4-1** (§8.1); call-outs **C-1 … C-6**.
The Phase A status document also has call-outs C-1 … C-6 of its own, and the Phase C status
document call-outs C-1 … C-8 (amended at the index, 2026-11-19, after the Phase C record, §8.6
there, and the §C sections of the status documents; earlier wording: "The Phase A and Phase C
status documents also have call-outs C-1 … C-6 of their own.").

| erratum | status there | content | in this record |
|---|---|---|---|
| E-B1 | RESOLVED | The how-to's B1 is wrong on path, label column, id column and synonyms. | App. A5 |
| E-B2 | RESOLVED | The how-to's B3 query: id property, relation names, label filter, degree syntax. | App. A5 |
| E-B3 | RESOLVED | The how-to's relation names "**do not exist**". | §8.5 #13 |
| E-B4 | RESOLVED | The type table is under `data/manifest/`. | F6; §8.5 #24 |
| E-B5 | RESOLVED | APOC 5.26.2, "a `commons-lang3` clash with the GDS baked into `neo4j:5-community`". | F2; §8.5 #9 |
| E-B6 | RESOLVED | Plugins "in the **container layer, not a volume**"; "**Erratum against A0 container setup.**" | §8.2 (a); §8.5 #10 |
| E-B7 | RESOLVED | The date-time value in `json.dumps`. | F4 |
| E-B8 | **OPEN** | The silent fallback to `mech_relations`. | F5; §9 #3 |
| E-B9 | RESOLVED→`[U]` | Three hops time out; "**Per-query 2-hop fallback ruled out**". | F9, F10; §8.5 #17, #18 |
| E-B10 | RESOLVED | The KGE relation has a hyphen; the store's type an underscore. | §7.1 D-B14 |

---

## 9. Open and deferred items at the end of the chat

OB-numbers are the status document's.

| # | item | state at end of chat | later status |
|---|---|---|---|
| 1 | **Three-hop retrieval** (OB-1, "priority 1") | Deferred; to be done by another method. The user: "improvement using DWPC is next iter". | Phase C and D docs: next iteration. |
| 2 | **Re-tuning the ranking weights on the holdout** (OB-2) | Deferred; "low leverage". | Phase C doc OB-C3: per-split weights still open. |
| 3 | **Removing the `mech_relations` fallback** from `b3_retrieve.py` (OB-3, E-B8) | Proposed at turns 69, 73, 133, 139; not done. | Phase C doc OB-C6: still there; its zero-candidate abstentions (3 / 11 / 13) are to be checked against it. |
| 4 | **Intervals for the small strata** (OB-4) | Not computed. | Phase D doc: bootstrap intervals on every cell (D-D21). |
| 5 | **Diseases without any candidate** (OB-5): 3 / 11 / 13 | Not looked at. | The same counts reappear as abstentions in the Phase C doc. |
| 6 | **Direction per relation** (OB-6) | A "refinement". | — |
| 7 | **The sources join re-reads the edge files per disease** (OB-7) | "measure B7 first". B7 never calls it (§8.5 #31). | — |
| 8 | **Write-up caveats** (OB-8) | Listed. | — |
| 9 | The linker's thresholds (90; 0.85) and a middle tier | "a B7 decision on holdout data"; B7 does not use the linker. | — |
| 10 | The tie-break in `b2_link.py` | Offered twice; not applied; not in the status document. | — |
| 11 | `b3_discover_types.py` still looks under `data/` for the type table | Not changed (§8.5 #24). | — |
| 12 | `validate_contract.py` as a smoke test (turn 15) | Not written; a one-off validation ran once. | — |
| 13 | A drug dictionary; the typed two-direction contract ("v2.0") | Deferred by decision. | — |
| 14 | The count of dense diseases among the holdout diseases; a look at the 30 that failed | Not done (§8.5 #18). | — |
| 15 | The freeze date in the contract's change log | "(freeze date)" left open. | — |
| 16 | Cleaning up the old container and images | Advised; not shown **[U]**. | — |
| 17 | What Phase E is | Asked at turn 139; not answered. | No Phase E status document in the project. |
| 18 | Commit and push | Commands given at turn 135; not shown **[U]**. | — |
| 19 | A Word version of the report | Offered at turn 141; the chat ends. | — |
| 20 | Whether GDS is still usable in the new container | Not looked at (§8.5 #9, #10). | — |
