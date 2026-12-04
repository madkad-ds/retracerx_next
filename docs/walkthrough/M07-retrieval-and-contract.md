# M7 · Retrieval and the contract (B1–B7) — from a typed disease name to evidence that can be cited

> **ReTraceRx walkthrough, module 7 of 12.** Prev: [M6 · The KGE baseline](M06-kge-baseline.md) · Next: [M8 · The agent and citations that cannot be faked](M08-agent-and-citations.md)

<!-- register-addition:start -->

> **Added 4 December 2026.** This module has been compared with the reconciled register in [docs/reconciliation/](../reconciliation/REGISTER.md). 6 statements below carry a correction note directly underneath, and 19 further points are listed in the last section, "Corrections and additions from the reconciled register". The text written on 14 November 2026 is unchanged.

<!-- register-addition:end -->

## The short version

Phase B answers one question: given a disease name that a person typed, which drugs does the graph connect to that disease, and what exactly is the connecting evidence? It does this in four steps: find the disease in the graph, walk two steps outward to reach drugs, rank the drugs, and write everything down in a fixed format with an ID on every piece of evidence. That fixed format is called the retrieval contract, and it is the only thing the language model in the next module is allowed to cite.

Phase B also measured itself before any language model was added. The result is the central limitation of the whole project. Across the three exams, the two-step search finds the correct drug for 20–25% of the pairs it could possibly find, and it places that drug in its top 20 for only 3–5% of them. For the small group of pairs that test genuinely new predictions, it finds none under the definition Phase B used.

## Words used in this module

- **Node / edge**: a node is one thing in the graph (a disease, a gene, a drug). An edge is one recorded relationship between two nodes.
- **Hop**: one step along one edge. A two-hop path touches three nodes.
- **Entity linking**: deciding which graph node a piece of typed text refers to.
- **Surface**: one string a disease can be called by (its name or a synonym).
- **Embedding**: a list of numbers that represents a piece of text, built so that texts with similar meaning get similar numbers.
- **Path pattern (metapath)**: a rule saying which kinds of edges a path may use and how long it may be.
- **Hub**: a node with an unusually large number of edges.
- **Whitelist**: the fixed list of 1,565 marketed drugs the system is allowed to propose (built in [M4](M04-leakage-circularity-holdouts.md)).
- **Composite type**: the project's edge-type naming, two node kinds plus a relation, such as `DRG_GEN__INHIBITOR` (a drug–gene edge saying the drug inhibits the gene's product).
- **KGE score**: a plausibility number from the statistical model trained in [M6](M06-kge-baseline.md). Higher means the model finds the drug–disease pair more plausible.
- **Contract**: a written agreement between two program stages about the exact shape of the data one hands to the other.
- **Hash**: a short fingerprint computed from some text. The same text always gives the same fingerprint; any change gives a different one.
- **Pool**: every candidate drug the search returns for one disease, before cutting to a top few.
- **Recall**: of the correct answers that exist, the share the system found.
- **Split**: one of the three exams from M4 (`random`, `disease_cold`, `drug_cold`).

## 1. Linking: turning typed text into one disease node

**What was done.** A person types "type 2 diabetes". The graph knows that disease as the node `MONDO_0005148`. The linker's job is to get from the first to the second, and to say how sure it is.

**The dictionary.** A lookup table of every string a disease can be called by is built once by [b1_build_link_dict.py](../../scripts/b1_build_link_dict.py). The counts below are from [b1_link_dict_stats.json](../../data/retrieval/b1_link_dict_stats.json).

| Step | Count |
|---|---|
| Nodes filed under "disease" in the graph | 36,345 |
| Removed because they are measurable traits, not diseases (ids starting `OBA`) | 10,997 |
| Disease nodes kept | 25,348 |
| Of those, nodes that contribute at least one string | 25,344 |
| Strings in the dictionary | 83,347 |

The 83,347 strings come from four places: the node's name (25,344 strings), exact synonyms (57,485), clinical concept names (481) and SNOMED full names (37; SNOMED is a clinical terminology). Three other kinds of synonym were deliberately left out: "broad", "narrow" and "related" synonyms, 24,934 strings in total. A broad synonym names something more general than the node, so matching on it would link "diabetes" to one specific subtype. Even after this, 2,494 strings still point to more than one node, mostly because the graph merges two disease catalogues (EFO and MONDO) that both contain the same disease.

**The three steps.** [b2_link.py](../../scripts/b2_link.py#L117-L175) tries the cheapest method first and only moves to the next if the previous one found nothing. Before any step, the text is tidied: lower-cased, extra spaces collapsed, unusual Unicode characters standardised.

| Step | What it does | Score it gives | When it runs |
|---|---|---|---|
| 1. Exact match | Looks the tidied text up in the dictionary | 1.00 if it matched a node's name, 0.98 for an exact synonym, 0.95 for a concept or SNOMED name | Always |
| 2. Near-match on spelling | Compares the text with every dictionary string, ignoring word order, and keeps strings at least 90% similar | Similarity × the step-1 score for that string, never above 0.95 | Only if step 1 found nothing |
| 3. Match on meaning | Converts the text to an embedding and finds the 5 nearest dictionary strings | The similarity between the two embeddings, from 0 to 1 | Only if step 2 found nothing |

Step 2 uses a library called rapidfuzz. Step 3 uses two tools. SapBERT is a language model trained on biomedical vocabularies so that different names for the same concept ("heart attack", "myocardial infarction") get nearby embeddings; here each embedding is 768 numbers. FAISS is a library that, given one embedding, quickly finds the closest ones in a stored collection. The collection is the 83,347 dictionary strings, embedded once in advance by [b2_build_index.py](../../scripts/b2_build_index.py).

**Why the scores differ by step.** The scores are designed so that a better kind of evidence always wins: a name match beats a synonym match, and no spelling near-match can outrank an exact match.

**What happens when the linker is unsure.** This is the most important behaviour in the linker ([b2_link.py:156-171](../../scripts/b2_link.py#L156-L171)):

- If step 3 was needed and its best similarity is below 0.85, the linker returns **no link at all**. Instead it returns up to five "alternatives": the closest candidates, each with its score. A wrong link would silently poison everything downstream, so the linker prefers to hand back a question.
- If the link is confident, any runner-up within 0.03 of the best score is still listed as an alternative. This is how the EFO/MONDO duplicates surface: both nodes come back, one as the link and one as an alternative, rather than being merged.

Note one consequence of the strict ordering: a spelling near-match of 90% or more is always treated as confident. The 0.85 threshold only applies to step 3.

Examples recorded in the Phase B STATUS (not re-run here; the stored index is not in the repo):

| Typed text | Result |
|---|---|
| "type 2 diabetes" | `MONDO_0005148`, score 0.98, via an exact synonym |
| "chronic kidney disease" | `MONDO_0005300`, score 1.0, with `EFO_0003884` as an alternative also at 1.0 |
| "sugar diabetes" | No link; best meaning-match 0.8403 (below 0.85); four alternatives returned |

**Why it matters later.** Every disease keeps two identifiers. `graph_id` is the exact id stored in the graph (for example `MONDO_0005148`) and is the only one used to search. `curie` is the same id in a display style with a colon (`MONDO:0005148`) and is for showing to people only. Using the display form to search would match nothing.

## 2. Retrieval: one path pattern, two steps long

**What was done.** Starting at the disease node, the retriever walks outward along allowed edges and collects every path that ends on a drug from the whitelist. Each path is a piece of evidence: "this disease is linked to this gene, and this drug acts on that gene."

**How.** [b3_retrieve.py](../../scripts/b3_retrieve.py#L96-L119) sends one query to Neo4j (the graph database, [M5](M05-database-physically.md)) using a ready-made path-walking procedure from an add-on library called APOC. The rules it passes are:

| Rule | Setting | Why |
|---|---|---|
| Allowed edge types | The 27 composite types listed in [b3_metapath.json](../../data/retrieval/b3_metapath.json) | Only edges that describe biological mechanism |
| Direction | Ignored | Many edge kinds are stored in one direction only (M5), so following arrows would miss half of them |
| Where a path must end | On a drug node | Drugs are the answers |
| Path length | Exactly 2 hops | See section 3 |
| Search order | Nearest first, no node repeated within a path | Standard |
| Excluded nodes | 560 hubs | See below |
| Maximum paths | 500 per disease | Keeps queries bounded (but see the traps section) |
| Time limit | 90 seconds per disease | A stuck query must not hang a run |
| Final filter | The drug must be in the 1,565-drug whitelist | Only allowed candidates are returned |

**What the pattern amounts to at two hops.** The 27 allowed types are 23 kinds of drug–gene edge (target, inhibitor, agonist, and so on), one disease–gene edge (`DIS_GEN__ASSOCIATED_WITH`), and three "bridge" types (pathway–gene, phenotype–gene, disease–phenotype). With exactly two hops and a drug at the end, only one shape can complete: **disease, then a gene associated with it, then a drug that acts on that gene.** The three bridge types can never finish a two-hop path to a drug, so today they do nothing. They would only matter in a three-hop search.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "They would only matter in a three-hop search.". This is true only in part. Only two of the three bridge types would matter at three hops: disease–phenotype and phenotype–gene, which together give the shape disease, phenotype, gene, drug. The pathway–gene type could not lie on a three-hop path either. Among the 27 allowed types a drug connects only to genes, and no type connects a disease to a pathway or a gene to a gene, so a path through a pathway needs at least four hops (disease, gene, pathway, gene, drug). Register row: [R-B-13](../reconciliation/register/B.md#r-b-13).

<!-- register-addition:end -->

There is no direct disease–drug edge to follow. All of those were removed in M4 because they are the answer key.

**Hubs.** A hub is a node connected to an enormous number of others. A gene associated with thousands of diseases and targeted by hundreds of drugs connects almost any disease to almost any drug, so a path through it is weak evidence, and it also makes the search slow. [b3_compute_hubs.py](../../scripts/b3_compute_hubs.py#L26-L27) lists every node with 3,000 or more edges, except drugs and diseases. Drugs and diseases are never excluded because one is the question and the other is the answer. The stored list, [hub_nodes.parquet](../../data/retrieval/hub_nodes.parquet), has 560 nodes: 280 anatomy terms, 194 genes, 78 phenotypes, 6 cell-component terms and 2 molecular-function terms. Their edge counts range from 3,001 to 55,841. Because the middle node of a two-hop path is always a gene, only the 194 gene hubs affect today's results.

**What was found.** The Phase B STATUS records that type 2 diabetes returns 233 candidate drugs over 296 paths.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "The Phase B STATUS records that type 2 diabetes returns 233 candidate drugs over 296 paths.". This is true only in part. The Phase B status document does give 233 candidate drugs and 296 paths for type 2 diabetes, but beside the note "2-hop dominant", and the chat record of Phase B says the figure was measured under earlier settings: 31 allowed edge types and paths of up to three hops. No stored file holds this disease's result under the final settings of 27 types and exactly two hops, so a re-run may not return 233 and 296. Checking it needs the database. Register row: [R-B-31](../reconciliation/register/B.md#r-b-31).

<!-- register-addition:end -->

## 3. Why the search stops at two hops

Three hops was tried first and abandoned for a measured reason. The numbers here are from the Phase B STATUS (they cannot be re-measured without the database).

- 3,027 diseases have more than 500 associated genes, and 1,901 have more than 1,000.
- At three hops, each of those genes fans out again to pathways, other genes or phenotypes before reaching a drug. The number of paths multiplies at every step.
- Queries ran past the 90-second limit, even when the third hop was restricted to pathways only.
- A fallback ("try three hops, drop to two if it is too slow") was rejected because the slow diseases are the majority, not the exception. The fallback would fire nearly every time.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "was rejected because the slow diseases are the majority, not the exception". This is not right. The counts in this list do not show a majority: 3,027 is 8.3% of the 36,345 nodes labelled as diseases and 1,901 is 5.2%, counted over all such nodes, not over the diseases in the exams. The Phase B status document still says "the majority" in three places, and that was the stated reason for rejecting the fallback. How often the fallback would fire was never measured, and the cause of the three-hop time-outs was never tested; both need the database. Register row: [R-B-10](../reconciliation/register/B.md#r-b-10).

<!-- register-addition:end -->

So two hops is a decision forced by the data. It also has a cost, which section 7 measures. The project's own next step is a three-hop search built differently, with strict limits at each step or with precomputed sub-networks ([M12](M12-register-and-extensions.md)).

## 4. Ranking: a three-part score

**What was done.** The retriever returns up to a few hundred drugs for a disease. [b4_rank.py](../../scripts/b4_rank.py#L172-L219) gives each one a score between 0 and 1 and sorts them.

**The formula.**

`score = 0.2 × KGE part + 0.4 × support part + 0.4 × specificity part`

The three weights are read from [b4_config.json](../../data/retrieval/b4_config.json).

| Part | What it measures | How it is computed |
|---|---|---|
| KGE | Whether the statistical model from M6 finds this drug–disease pair plausible | The model's raw score for each drug, rescaled within this disease's pool so the best drug gets 1 and the worst gets 0 |
| Support | How many independent lines of evidence there are | The number of different genes that connect the disease to the drug, capped at 5, divided by 5 |
| Specificity | How informative the best path is | Based on how rare the path's rarest edge type is across the whole graph |

Details that matter:

- **KGE part.** The raw score has no fixed range, which is why it must be rescaled before it can be added to the other two. If the model has never seen the drug or the disease, there is no score. In that case the value is recorded as "none", not as 0, and the other two weights are scaled up to fill the gap (0.5 each). Recording 0 would wrongly push the drug to the bottom.
- **Support part.** Ten paths through the same three genes count as three, not ten. Without this, a drug that hits many genes would look well-supported for almost every disease.
- **Specificity part.** Each edge type gets a value from 0 to 1 by how rare it is, using edge counts stored in [b3_rel_types.json](../../data/retrieval/b3_rel_types.json). The most common type, the disease–gene association with 9,734,774 edges, gets 0. The rarest, `DRG_GEN__DEGRADER` with 2 edges, gets 1. The plain "target" type, 9,465 edges, gets 0.45. A path takes the value of its rarest edge, not the average, because every path contains the disease–gene edge (value 0) and averaging would drag all paths down equally.
- **A penalty for drug-handling edges.** Four drug–gene types describe how the body handles a drug (transporter, carrier, enzyme, substrate) and not how the drug acts on a disease. Pharmacologists group these under the abbreviation ADME: absorption, distribution, metabolism, excretion. Their specificity is halved.

A worked example: a drug whose KGE part is 0.5, connected through 2 genes, whose best path uses an "inhibitor" edge (specificity 0.61), scores 0.2 × 0.5 + 0.4 × (2 ÷ 5) + 0.4 × 0.61 = 0.50.

**Why the KGE weight is only 0.2.** The original design gave the KGE part 0.6. Phase D then measured that model as no better than chance on the headline exam ([M10](M10-evaluation-matrix.md)), so its weight was cut and the two graph-evidence parts were raised. The config file's own comment says these weights were chosen for the `disease_cold` exam; the same file is used for all three.

**Cutting down.** After scoring, each drug keeps only its 3 most specific paths, and only the top 20 drugs are kept. Both limits are in the config file. These limits decide how much evidence the language model sees in M8.

## 5. The contract: what Phase B promises Phase C

**What a contract is.** Phase C (the agent) was written against a fixed description of what Phase B hands over. That description is [retrieval_contract_v1.md](../../docs/retrieval_contract_v1.md), version 1.0. The rule is: the values inside may change freely (weights, how many drugs, wording), but if any field is added, removed, renamed or changes type, the version number must change. Phase C checks that the version is "1.0".

**What it carries.** [b5_serialize.py](../../scripts/b5_serialize.py#L126-L158) assembles one contract per disease query.

| Field | Meaning |
|---|---|
| `contract_version` | Always "1.0" |
| `query_disease.text` | What the person typed |
| `query_disease.graph_id`, `curie` | The linked node's search id and its display form |
| `query_disease.link_score` | The linker's confidence, 0 to 1 |
| `query_disease.alternatives` | Other nodes the text might mean, each with its own id and score |
| `candidates` | The ranked drugs, best first |
| per candidate: `rank` | Position in the list, starting at 1 |
| `drug_graph_id`, `drug_curie`, `drug_name` | The drug's search id, display id and name |
| `score` | The three-part score from section 4 |
| `kge_score` | The raw, un-rescaled model score, or empty if none exists |
| `support_count`, `specificity` | The two graph-evidence parts, shown so the score can be reproduced |
| `paths` | Up to 3 evidence paths for this drug |

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "| `query_disease.text` | What the person typed |". This is true only in part. This holds only when a contract is built from typed text. The `retrieve_candidates` tool, which the agent uses, builds the contract from a graph id. The disease block then carries that id as `text`, a `link_score` of 1.0 and an empty `alternatives` list, whatever the linker actually found, so the three rows of this table about the linker do not describe such a contract. The linker's real result is only in the separate output of `link_entity`, which the agent keeps in its own state. Register row: [R-B-25](../reconciliation/register/B.md#r-b-25).

<!-- register-addition:end -->

Each path has exactly four fields ([b5_serialize.py:111-122](../../scripts/b5_serialize.py#L111-L122)):

| Field | Meaning |
|---|---|
| `triples` | The path written as a list of steps, each step being `[from node, edge type, to node]`, starting at the disease |
| `nl_evidence` | The same path as a plain sentence built from a fixed phrase table, for example "*disease* is associated with *gene*; *gene* is inhibited by *drug*." |
| `sources` | The upstream databases that reported the path's edges |
| `path_id` | A fingerprint of `triples` |

**The path ID.** [compute_path_id](../../scripts/b5_serialize.py#L38-L42) writes the list of steps as compact text, computes a standard hash of that text (SHA-1), and keeps the first 10 characters with `p_` in front, for example `p_203232b477`. Two properties follow. The same path always gets the same ID, on any machine. And anyone holding the steps can recompute the ID and check it. Module 8 depends on both: the language model may cite only these IDs, and the checker recomputes them. For that to work there must be exactly one copy of this function, which is why Phase C imports it and never rewrites it.

**Where sources come from.** The graph database holds no record of which upstream source reported each edge (M5). So the serializer looks each edge up in the Phase A edge tables under `data/canon/canon_edges/`, matching on the two end nodes in either order plus the relation name ([b5_serialize.py:87-108](../../scripts/b5_serialize.py#L87-L108)). Those tables are not in the repository.

## 6. The three tools

[b6_tools.py](../../scripts/b6_tools.py#L44-L72) wraps the above as three functions that the agent calls:

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "wraps the above as three functions that the agent calls:". This is true only in part. The tools file, `b6_tools.py`, holds four functions, not three. The fourth, `link_and_retrieve`, links typed text and retrieves in one call, and unlike the other three it writes no line to the call log. The agent in M8 calls only two of them, `link_entity` and then `retrieve_candidates`. No script of the later phases calls `score_pair`; its name appears only in two start-up checks that test that the function exists. Register rows: [R-B-34](../reconciliation/register/B.md#r-b-34), [R-B-25](../reconciliation/register/B.md#r-b-25).

<!-- register-addition:end -->

| Tool | Input | Output |
|---|---|---|
| `link_entity` | Typed text | The `query_disease` block |
| `retrieve_candidates` | A disease `graph_id`, how many drugs (default 20), which exam's KGE model | A full contract |
| `score_pair` | One drug, one disease, which exam | The raw KGE score or none |

Each tool has three properties. It gives the same output for the same input. It remembers earlier answers for the life of the program, so asking twice costs nothing. And it appends a line to a log file, `logs/b6_calls.jsonl`, for every call. Because remembered answers are shared, any code that wants to modify one must copy it first; the agent does.

The "which exam" input exists because there is one KGE model per exam, each trained without that exam's answers. Scoring exam questions with a different exam's model would leak answers.

## 7. B7: measuring retrieval on its own

**What was done.** [b7_eval.py](../../scripts/b7_eval.py) takes every held-out positive pair in an exam, runs retrieval and ranking for the disease with no top-20 cut, and records where the correct drug landed, if anywhere.

**How to read the three measures.**

- **Coverage ceiling**: the share of pairs whose correct drug is in the 1,565-drug whitelist at all. A drug outside the list can never be returned, whatever the search does.
- **Pool recall**: of the pairs that could be found, the share whose correct drug appears anywhere in the returned pool. This measures the search alone.
- **Recall at 20**: the share whose correct drug is in the top 20 after ranking. This is what a user would see. The gap between pool recall and recall at 20 is what ranking loses.

**What was found.** From the three `b7_*_metrics.json` files in [data/retrieval/](../../data/retrieval/):

| Exam | Positive pairs | Correct drug in whitelist (coverage ceiling) | Pool recall, of those | Recall at 20, of those | Median position when found | Diseases returning no drugs |
|---|---|---|---|---|---|---|
| random | 732 | 481 (65.7%) | 23.1% | 4.8% | 83 | 11 of 295 |
| disease_cold | 784 | 507 (64.7%) | 25.4% | 3.4% | 77 | 3 of 134 |
| drug_cold | 916 | 549 (59.9%) | 19.5% | 3.8% | 85 | 13 of 353 |

Three readings:

1. Roughly a third of correct drugs are outside the whitelist and cannot be found by any method.
2. Of the rest, the two-hop search reaches about one in four or five.
3. When it does reach the correct drug, ranking places it around position 80, far outside the top 20. Better ranking could help, but only up to the pool recall figure.

**The cut that matters: pairs the graph never knew.** M4 explained that about 95% of positives were once direct drug–disease edges in the graph ("circular"), so finding them again is not a new prediction. The honest test is the remainder, called Stratum A. [b7_stratumA.py](../../scripts/b7_stratumA.py) computes it for retrieval. I re-ran its logic on the stored per-query files and reproduced the figures in the Phase B STATUS exactly:

| Exam | Stratum A pairs | Of those, correct drug in whitelist | Of those, found in the pool |
|---|---|---|---|
| random | 38 | 5 | 0 |
| disease_cold | 33 | 4 | 0 |
| drug_cold | 26 | 4 | 0 |

Two separate things produce the zeros, and they should not be blurred:

- **Most Stratum A drugs are not candidates at all.** Of 33 such pairs in the headline exam, only 4 have a correct drug in the whitelist. The other 29 are lost before any search runs.
- **The few that are candidates were not reached in two hops.** That is 0 of 4 or 5 pairs per exam. It is a real result, but a very small sample.

The project documents often explain this as "a new pair is one where the drug shares no gene with the disease, so a two-hop search cannot find it by definition." The code does not define Stratum A that way. It defines it as "the pair was not a removed drug–disease edge". Whether such a pair shares a gene is something the search discovers, not something the definition guarantees. The traps section below shows one pair where this difference changes a headline number.

**Why it matters later.** The agent in M8 can only reorder and justify what retrieval hands it. Everything in the evaluation modules ([M9](M09-baselines-harness-calibration.md), M10) sits under this ceiling.

## How the code does it

- **Run order.** `b1_build_link_dict.py` builds the dictionary; `b2_build_index.py` embeds it; `b3_discover_types.py` lists the edge types actually present in the database; `b3_compute_hubs.py` lists the hubs; then `b3_retrieve`, `b4_rank`, `b5_serialize` and `b6_tools` are imported as a chain, each calling the one before.
- **Settings live in two small files.** `b3_metapath.json` (allowed edge types, path length, limits) and `b4_config.json` (weights and cut-offs). Both scripts also carry built-in defaults that differ from these files; see the traps.
- **All file paths are relative.** Every script expects to be run from the repository's top folder. Run from anywhere else and the settings files are not found.
- **Edge types are checked against a stored list.** `b3_discover_types.py` saves the edge types found in the database to `b3_rel_types.json`. If the settings name a type that is not in that list, the retriever stops with an error ([b3_retrieve.py:78-82](../../scripts/b3_retrieve.py#L78-L82)).
- **Shape check.** `b5_serialize._assert_shape` checks that every expected field is present and that every `path_id` recomputes correctly ([b5_serialize.py:161-171](../../scripts/b5_serialize.py#L161-L171)). It runs only when `b5_serialize.py` is run directly from the command line, not when the agent's tools build a contract.
- **Not in the repository.** The embedded index, the Phase A edge tables under `data/canon/`, the trained KGE model files and the call log are absent, so none of Phase B can be run from a fresh copy without rebuilding earlier phases. If the KGE model file is missing, `b4_rank` prints a warning and ranks on the two graph parts only ([b4_rank.py:109-113](../../scripts/b4_rank.py#L109-L113)); the results would differ from the stored ones.

## Files to read, in order

1. [retrieval_contract_v1.md](../../docs/retrieval_contract_v1.md): read the "Frozen semantics" table and the versioning policy. Read the example only after the first trap below.
2. [b2_link.py](../../scripts/b2_link.py): the thresholds at lines 41–47, then `link_entity`.
3. [b3_metapath.json](../../data/retrieval/b3_metapath.json), then the query in [b3_retrieve.py](../../scripts/b3_retrieve.py#L96-L119).
4. [b4_config.json](../../data/retrieval/b4_config.json), then `rank_candidates` in [b4_rank.py](../../scripts/b4_rank.py#L172-L219).
5. [b5_serialize.py](../../scripts/b5_serialize.py): `compute_path_id` and `serialize_path`.
6. [b7_disease_cold_metrics.json](../../data/retrieval/b7_disease_cold_metrics.json): the measured ceiling for the headline exam.

## Discrepancies and traps

Two marks are used. ⚠ means the project's own STATUS documents already record the issue. 🔴 means this walkthrough found it and it is recorded nowhere else.

- 🔴 **The contract document describes a system that was not shipped, in its example and in its rules table.** The example ([lines 15–49](../../docs/retrieval_contract_v1.md#L15-L49)) writes paths drug-first, uses edge names that do not exist in this graph (`AFFECTS`, `GENE_ASSOCIATED_WITH_CONDITION`), and uses id styles the graph does not use (`CHEMBL_1431`, where real ids look like `CHEMBL1431`). The rules table gives the score as `0.6·kge + 0.3·support + 0.1·specificity` and calls the KGE score the "primary signal"; the live weights are 0.2 / 0.4 / 0.4. It also says alternatives appear only when the link score is low, but the linker also lists near-ties for confident links. Real contracts are disease-first with composite edge types. Trust the field list and the versioning rule; check everything else against the code. Checked by reading the document against `b4_config.json`, `b2_link.py` and `b5_serialize.py`. (M12 register item B2.)
- 🔴 **The ranker's built-in weights are the old ones.** [b4_rank.py:36](../../scripts/b4_rank.py#L36) sets 0.6 / 0.3 / 0.1 and only replaces them if `b4_config.json` is found ([lines 49–55](../../scripts/b4_rank.py#L49-L55)). If the file is missing or the script is run from another folder, ranking silently uses the abandoned weights. (Also item B2.)
- 🔴 **Nothing checks a contract against the machine-readable schema, and the schema would reject a real case.** A schema is a file that states which fields and types are allowed, so a program can check data automatically. [retrieval_contract_v1.schema.json](../../docs/retrieval_contract_v1.schema.json) exists, and the Phase B STATUS says stage B5 "schema-validates". No script in `scripts/` imports the checking library or reads the schema, other than two start-up checks that confirm the file exists and says version 1.0. Separately, the schema requires `graph_id` and `curie` to be text, but the linker returns them empty when it is unsure (section 1). A real "no confident link" contract would fail the schema. Checked by searching all scripts for `jsonschema` and the schema path.
- ⚠ **A missing settings file makes the retriever return nothing, without an error (E-B8, open item OB-3).** If `b3_metapath.json` is not found, [b3_retrieve.py:50-55](../../scripts/b3_retrieve.py#L50-L55) falls back to four placeholder relation names. One of them, `INTERACTS_WITH`, exists in the graph under 9 edge types, so the "refuse to run an empty pattern" safeguard at [lines 85–88](../../scripts/b3_retrieve.py#L85-L88) does not fire. None of those 9 types connects a disease to anything, so every disease returns zero drugs, which looks identical to "this disease has no candidates". The fallback also changes the path length to 2–3 hops and the time limit to 30 seconds. The STATUS records two incidents and queues the fallback's removal; it is still in the code. A healthy retriever reports 27 types at start-up, not 9. (M12 register item C1.)
- 🔴 **The 500-path limit is applied before the whitelist filter.** In [the query](../../scripts/b3_retrieve.py#L100-L109), the path-walking procedure stops after 500 paths ending on any drug, and only afterwards are non-whitelisted drugs discarded. For a disease with many genes, the pool is therefore whichever 500 paths the database happened to reach first, minus those ending on drugs outside the whitelist. Two stored facts are consistent with the limit being reached: type 2 diabetes, a disease with very many gene links, returns only 296 paths; and across all three exams the furthest-down position at which any correct drug was found is 258, so no pool is known to have been larger than that. If so, the 20–25% pool recall partly reflects this limit and not only the reach of a two-hop search. This could not be confirmed without the database.
- 🔴 **Re-running the edge-type discovery script would silently flatten the specificity score.** [b3_discover_types.py:25](../../scripts/b3_discover_types.py#L25) looks for the edge-count table at `data/a3_type_table.parquet`; the file is at `data/manifest/a3_type_table.parquet`. The STATUS marks this as resolved (E-B4), but the fix was to fill the counts into `b3_rel_types.json` by hand. The script was not corrected. Re-running it writes the file with no counts, after which every edge type gets the same specificity of 0.5 and `b4_rank` only prints a warning.
- 🔴 **The Stratum A script and the evaluation harness count different things under the same name.** [b7_stratumA.py](../../scripts/b7_stratumA.py#L7-L14) reads only the `disease_cold` file (the path is fixed in the code), and although its comment says "keep only DRG-DIS indication rows", it treats a pair as already-known if the graph held *any* direct drug–disease edge for it: indication, contraindication or off-label use. It gives 38 / 33 / 26 pairs. The harness used for all headline results ([d4_harness.py](../../scripts/d4_harness.py), M9) treats only *indication* edges as already-known, and it first sets aside drugs that cannot reach any disease in the graph. It gives 38 / 31 / 24. I reproduced both sets from the stored files. The two 38s for `random` are a coincidence: they are not the same 38 pairs. (M12 register item B5.)
- 🔴 **One pair explains the only above-zero "new prediction" result.** The pair that differs on `random` is valproic acid for epilepsy. The graph held it as a direct off-label-use edge (line 1874 of [removed_edge_ids.csv](../../data/holdout/removed_edge_ids.csv)). The Stratum A script therefore calls it already-known; the harness calls it new. The two-hop search does find it (position 5 in the B7 pool). In the harness results it is the agent's first-ranked drug and the plain retrieval ranker's third. That single pair is the whole of the agent's 1-in-38 top-10 score on `random`, and the difference between rank 1 and rank 3 is the whole of the "+0.0175" improvement over plain retrieval quoted in the Phase D STATUS (recomputed: this pair contributes +0.01754; the other 37 pairs together contribute −0.00002). Checked in the two `d4_perquery_*_plus_true.csv` files under `artifacts/d4_harness/`. Details belong to M9 and M10; it is listed in the [M12 register](M12-register-and-extensions.md).
- ⚠ **One set of weights for three exams.** The weights were chosen for `disease_cold` and applied unchanged to `random` and `drug_cold`. The Phase C STATUS lists per-exam weights as open (OB-C3).
- 🔴 **Small inconsistencies.** The display-id helper [to_curie](../../scripts/b5_serialize.py#L76-L83) looks for DrugBank ids shaped like `DB01234`, but the 28 DrugBank drugs in the whitelist have ids shaped like `DRUGBANK:DB01234`, so that branch never runs and those ids are shown unchanged. The header comment of `b3_retrieve.py` describes the settings file as optional and shows an out-of-date example of it.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "type 2 diabetes, a disease with very many gene links, returns only 296 paths". This is true only in part. The 296 paths for type 2 diabetes were measured under earlier settings (31 allowed edge types, paths of up to three hops), according to the chat record of Phase B, and the status document writes "2-hop dominant" beside the figure. It is evidence about that earlier search, not about the final two-hop search with 27 types. The other fact in this item, the furthest-down position of 258, does come from the stored per-pair tables of the retrieval measurement. Register row: [R-B-31](../reconciliation/register/B.md#r-b-31).

<!-- register-addition:end -->

## Where this is recorded

| Statement | ID | Document |
|---|---|---|
| The contract's shape is fixed before the code that fills it | D-B1 | [Phase B STATUS](../status/RETRACERX_PHASE_B_STATUS_COMPLETED.md) |
| Ambiguous diseases are returned as alternatives, never merged | D-B2 | Phase B STATUS |
| Search id and display id are kept separate | D-B3 | Phase B STATUS |
| Broad, narrow and related synonyms are dropped; trait nodes excluded | D-B4, D-B5 | Phase B STATUS |
| Three linking steps and their scores; no link below 0.85 | D-B6, D-B7 | Phase B STATUS |
| Path pattern built from edge types found in the database | D-B9, D-B10, E-B3 | Phase B STATUS |
| Two hops only; three hops not feasible | D-B11, E-B9 | Phase B STATUS |
| Direction ignored; search ends on the 1,565-drug whitelist | D-B12 | Phase B STATUS |
| Hub threshold 3,000; never drugs or diseases | D-B13 | Phase B STATUS |
| KGE model reused per exam, score may be empty | D-B14 | Phase B STATUS |
| Three-part score, weights 0.2 / 0.4 / 0.4 | D-B15 | Phase B STATUS |
| Specificity from the rarest edge; drug-handling penalty | D-B16 | Phase B STATUS |
| Support counts distinct genes, capped at 5 | D-B17 | Phase B STATUS |
| One shared path-ID function | D-B18 | Phase B STATUS |
| Paths written disease-first with composite types | D-B19 | Phase B STATUS |
| Sources looked up from the Phase A edge tables | D-B20 | Phase B STATUS |
| Tools repeatable, remembered, logged | D-B21 | Phase B STATUS |
| Pool recall and recall at K; Stratum A as the headline cut | D-B22, §C-1, §C-2 | Phase B STATUS |
| Silent fallback when the settings file is missing | E-B8, OB-3 | Phase B STATUS |
| Edge-count table looked up in the wrong folder | E-B4 | Phase B STATUS |
| Ranking weights per exam still open | OB-2, OB-C3 | Phase B and [Phase C STATUS](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| Three-hop retrieval is the next step | OB-1 | Phase B STATUS |

<!-- register-addition:start -->

## Corrections and additions from the reconciled register (added 4 December 2026)

This section was added after the module was written. Nothing above it has been removed or reworded. Where a statement above needed a correction, a note beginning "Correction added" stands directly below the paragraph, list or table that holds it. The source is the reconciled register in [docs/reconciliation/](../reconciliation/REGISTER.md): a list of 397 checked points, made by comparing the records of the chats in which the project was built with the code, the stored files and this walkthrough. Each point has an identifier such as R-A7-01, which links to the full entry and its evidence.

### Statements in this module that are corrected

| Where | The module says | What is right | Register row |
|---|---|---|---|
| Section 3 | "was rejected because the slow diseases are the majority, not the exception" | The counts in this list do not show a majority: 3,027 is 8.3% of the 36,345 nodes labelled as diseases and 1,901 is 5.2%, counted over all such nodes, not over the diseases in the exams. The Phase B status document still says "the majority" in three places, and that was the stated reason for rejecting the fallback. How often the fallback would fire was never measured, and the cause of the three-hop time-outs was never tested; both need the database. | [R-B-10](../reconciliation/register/B.md#r-b-10) |
| Section 2 | "They would only matter in a three-hop search." | Only two of the three bridge types would matter at three hops: disease–phenotype and phenotype–gene, which together give the shape disease, phenotype, gene, drug. The pathway–gene type could not lie on a three-hop path either. Among the 27 allowed types a drug connects only to genes, and no type connects a disease to a pathway or a gene to a gene, so a path through a pathway needs at least four hops (disease, gene, pathway, gene, drug). | [R-B-13](../reconciliation/register/B.md#r-b-13) |
| Section 2 | "The Phase B STATUS records that type 2 diabetes returns 233 candidate drugs over 296 paths." | The Phase B status document does give 233 candidate drugs and 296 paths for type 2 diabetes, but beside the note "2-hop dominant", and the chat record of Phase B says the figure was measured under earlier settings: 31 allowed edge types and paths of up to three hops. No stored file holds this disease's result under the final settings of 27 types and exactly two hops, so a re-run may not return 233 and 296. Checking it needs the database. | [R-B-31](../reconciliation/register/B.md#r-b-31) |
| "Discrepancies and traps" | "type 2 diabetes, a disease with very many gene links, returns only 296 paths" | The 296 paths for type 2 diabetes were measured under earlier settings (31 allowed edge types, paths of up to three hops), according to the chat record of Phase B, and the status document writes "2-hop dominant" beside the figure. It is evidence about that earlier search, not about the final two-hop search with 27 types. The other fact in this item, the furthest-down position of 258, does come from the stored per-pair tables of the retrieval measurement. | [R-B-31](../reconciliation/register/B.md#r-b-31) |
| Section 6 | "wraps the above as three functions that the agent calls:" | The tools file, `b6_tools.py`, holds four functions, not three. The fourth, `link_and_retrieve`, links typed text and retrieves in one call, and unlike the other three it writes no line to the call log. The agent in M8 calls only two of them, `link_entity` and then `retrieve_candidates`. No script of the later phases calls `score_pair`; its name appears only in two start-up checks that test that the function exists. | [R-B-34](../reconciliation/register/B.md#r-b-34), [R-B-25](../reconciliation/register/B.md#r-b-25) |
| Section 5 | "\| `query_disease.text` \| What the person typed \|" | This holds only when a contract is built from typed text. The `retrieve_candidates` tool, which the agent uses, builds the contract from a graph id. The disease block then carries that id as `text`, a `link_score` of 1.0 and an empty `alternatives` list, whatever the linker actually found, so the three rows of this table about the linker do not describe such a contract. The linker's real result is only in the separate output of `link_entity`, which the agent keeps in its own state. | [R-B-25](../reconciliation/register/B.md#r-b-25) |

### Points this module did not have

Each line is the title of a register entry that is still open, which means the problem is still in the repository or could not be ruled out without running the project. Three marks say where the point was first written down: ⚠ in the project's own STATUS documents; 💬 in the chat records; 🔴 nowhere, it was found while the register was being built. "Stops or misleads a re-run" means that someone rebuilding the project from a fresh copy would be halted, or would get a different result without being told.

**Belongs with section 1, "Linking: turning typed text into one disease node"**

- 💬 The name matcher has no rule for equal scores, so which of two twin disease nodes it returns depends on row order. ([R-B-16](../reconciliation/register/B.md#r-b-16))
- 💬 The name dictionary's row order is not fixed, and the search index is built in that order. ([R-B-17](../reconciliation/register/B.md#r-b-17))
- 💬 The middle, spelling-tolerant layer of the name matcher was never seen to work, yet the status document calls all three layers verified. ([R-B-36](../reconciliation/register/B.md#r-b-36))

**Belongs with section 2, "Retrieval: one path pattern, two steps long"**

- 💬 Over-connected nodes are found by counting all connection types, including ones the search never walks. *Fixing it would change a reported figure.* ([R-B-20](../reconciliation/register/B.md#r-b-20))
- 💬 The 233 candidate drugs quoted for type 2 diabetes come from search settings that were later replaced. ([R-B-31](../reconciliation/register/B.md#r-b-31))

**Belongs with section 3, "Why the search stops at two hops"**

- 💬 The reason given for ruling out three-step search, that dense diseases are the majority, is not what the count shows. ([R-B-10](../reconciliation/register/B.md#r-b-10))
- 💬 The README calls 3-hop retrieval the scoped next lever; Phase B found a plain third hop intractable. ([R-E-61](../reconciliation/register/E.md#r-e-61))

**Belongs with section 4, "Ranking: a three-part score"**

- 💬 The rarity scale covers all 57 counted connection types, removed ones included, and rates drug-handling links above drug targets. ([R-B-21](../reconciliation/register/B.md#r-b-21))

**Belongs with section 5, "The contract: what Phase B promises Phase C"**

- 💬 Evidence triples are written in walking order, not in the direction of the connection, and the direction data is unused. ([R-B-23](../reconciliation/register/B.md#r-b-23))
- 💬 Four evidence phrases for drug-handling proteins read the wrong way round. ([R-B-24](../reconciliation/register/B.md#r-b-24))

**Belongs with section 6, "The three tools"**

- 💬 The retrieval tool discards what the name matcher found, and the combined tool writes no log line. ([R-B-25](../reconciliation/register/B.md#r-b-25))
- 💬 The pair-scoring tool is packaged and announced for the agent, but no later script calls it. ([R-B-34](../reconciliation/register/B.md#r-b-34))

**Belongs with section 7, "B7: measuring retrieval on its own"**

- 💬 The report's pool recall of 0.20 to 0.25 'overall' is over reachable pairs only. *Fixing it would change a reported figure.* ([R-E-45](../reconciliation/register/E.md#r-e-45))
- 💬 The retrieval evaluation bypasses the name matcher and the tools, and cannot tell why a true drug was missed. ([R-B-26](../reconciliation/register/B.md#r-b-26))
- 💬 The per-pair table of the retrieval evaluation is not in the column layout Phase D defines, and nothing reads it. ([R-B-33](../reconciliation/register/B.md#r-b-33))

**Belongs with no single section**

- 💬 The Phase B status document has no run-order section; the commands exist only in chat replies. *Stops or misleads a re-run.* ([R-B-29](../reconciliation/register/B.md#r-b-29))
- 💬 The install script still re-installs the deep-learning library on a line of its own, which the chat advised skipping. ([R-B-15](../reconciliation/register/B.md#r-b-15))
- 💬 Four small slips in the Phase B status document: a wrong decision number, a mislabelled package, and two doubtful errata. ([R-B-30](../reconciliation/register/B.md#r-b-30))
- 💬 The Phase B findings report written at the end of the chat is not in the repository. ([R-B-32](../reconciliation/register/B.md#r-b-32))

<!-- register-addition:end -->

---
*Re-checked on 2026-11-14 against commit `57edc92`, the files under `data/` and `artifacts/`, and the four STATUS documents in `docs/status/`.*

*Next: [M8 · The agent and citations that cannot be faked](M08-agent-and-citations.md) — the fixed five-step agent, how the language model is restricted to citing retrieved paths, when it declines to answer, and how citations are re-checked.*
