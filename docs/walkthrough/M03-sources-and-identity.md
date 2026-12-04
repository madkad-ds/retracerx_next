# M3 · Data sources and identity (A1–A6) — three sources that name the same things differently

> **ReTraceRx walkthrough, module 3 of 12.** Prev: [M2 · Repo anatomy](M02-repo-anatomy.md) · Next: [M4 · Leakage, circularity, holdouts](M04-leakage-circularity-holdouts.md)

<!-- register-addition:start -->

> **Added 4 December 2026.** This module has been compared with the reconciled register in [docs/reconciliation/](../reconciliation/REGISTER.md). 6 statements below carry a correction note directly underneath, and 41 further points are listed in the last section, "Corrections and additions from the reconciled register". The text written on 14 November 2026 is unchanged.

<!-- register-addition:end -->

## The short version

This module answers: where does the data come from, and how are three unrelated datasets lined up so that "this drug" and "this disease" mean the same thing in all of them?

A knowledge graph (OptimusKG) supplies the biology. A clinical-trial table (repoDB) supplies the known right and wrong answers. A drug catalogue (the Broad Repurposing Hub) supplies the list of drugs the system may suggest. Each identifies drugs and diseases with a different kind of ID. The first six data stages (A1 to A6) lock each source to an exact copy, choose which ID to use for each match and measure how much is lost, and write every judgement call into a decision file. The main losses: only 64% of marketed Broad drugs and 49% of repoDB's diseases can be found in the graph. Everything later inherits those limits.

## Words used in this module

- **Knowledge graph**: a database of things (nodes) and typed relationships between them (edges), for example "drug X targets gene Y".
- **Label, relation**: every edge has a label naming the two kinds of node it joins (`DRG-GEN` is drug to gene) and a relation naming the relationship (`TARGET`). The two together are the unit of meaning.
- **Phase A, stages A1–A8**: the project's name for its data preparation and its eight numbered steps. This module covers A1 to A6.
- **Pin**: to record exactly which copy of a dataset was used, so a later run can prove it has the same bytes.
- **Checksum (MD5, sha256)**: a short fingerprint computed from a file's contents. If one byte changes, the fingerprint changes.
- **Manifest**: a small file listing a stage's inputs and outputs with their checksums and row counts.
- **Gate**: a check in a script that stops the pipeline with an error if a count or property is wrong.
- **Join, anti-join**: a join matches rows of two tables on a shared ID. An anti-join keeps only the rows with no match.
- **InChIKey**: a 27-character code derived from a molecule's chemical structure.
- **UMLS CUI**: a "concept unique identifier" from the Unified Medical Language System, a large medical vocabulary. repoDB names diseases this way.
- **Largest connected component**: the biggest group of nodes in which every node can be reached from every other by following edges. Called "the main component" below.
- **Collapse rule**: a fixed rule for choosing one node when several nodes are the same real-world thing.
- **Crosswalk**: a lookup table listing, for each graph node, its IDs in other naming systems.
- **Whitelist**: the fixed list of drugs the system is allowed to propose.

Two marks are used in the last section: ⚠ means the project's own STATUS documents already record the problem; 🔴 means this walkthrough found it and it is recorded nowhere else.

## 1. Three sources, one job each

| Source | Its job | Size (checked against the files) | How it names things |
|---|---|---|---|
| **OptimusKG 2.0** | The biology: which drugs act on which genes, which genes are linked to which diseases | 190,531 nodes and 21,813,816 edges | Its own node IDs, mostly ChEMBL codes for drugs and ontology codes for diseases |
| **repoDB** | The answer key: which drug–disease pairs were approved and which trials failed | 13,558 trial rows covering 10,602 distinct drug–disease pairs, 2,381 drugs and 1,462 diseases | DrugBank IDs for drugs, UMLS CUIs for diseases |
| **Broad Repurposing Hub** | The list of candidate drugs | 7,540 compounds, of which 2,718 are marked "Launched" (on the market) | InChIKeys, stored in a second file that lists 22,612 physical samples |

The graph has ten kinds of node. The largest are 61,306 genes, 36,345 "disease" nodes (section 5 explains the quotation marks), 19,341 phenotypes (observable traits and symptoms) and 16,766 drugs; the rest are biological processes, anatomy terms, molecular functions, cellular components, pathways and exposures. Its edges come in 27 labels and 36 relations, which combine into 57 label-and-relation pairs. The pair matters because one relation word means different things under different labels: `INDICATION` appears under three labels, and one label can carry both `INDICATION` and `CONTRAINDICATION`.

repoDB lists one row per clinical trial, not per pair, so its 13,558 rows have to be grouped before anything is counted. Each row has one of four statuses: Approved (8,931 rows), Terminated (3,392), Withdrawn (1,108) or Suspended (127).

Sources for these figures: [okg_census.json](../../data/manifest/okg_census.json), [repodb_manifest.json](../../data/manifest/repodb_manifest.json), [broad_manifest.json](../../data/manifest/broad_manifest.json) and the raw files in [data/sources/](../../data/sources/).

## 2. Pinning: making sure the data cannot change underneath you (A1)

**What was done.** Each source was locked to an exact copy by recording a sha256 checksum for every file.

**Why it was needed.** OptimusKG is published under a DOI, a permanent web identifier. The DOI names the dataset, not a particular release, and the download client always fetches the newest release. The dataset moved from release 1.0 to 2.0 before the project ran anything, so a DOI alone would not give a later reader the same data. The pin is the release number ("2.0", published 2026-05-06) plus a sha256 for each of the 41 files, stored in [okg_manifest.json](../../data/manifest/okg_manifest.json). If the pin script is re-run and the server offers a different release, it stops with an error.

**A complication.** For 27 of the 41 files, the MD5 checksum the server publishes does not match the bytes it sends. A second download gives identical bytes, so the download is not corrupt; the published checksum is wrong. Two independent tests are recorded in [okg_dispute_audit.json](../../data/manifest/okg_dispute_audit.json):

- All 27 disputed files have exactly the checksum that release 1.0 published for the same file, so they are unchanged since 1.0.
- All 27 are per-type slices of the two big "flat" tables (`nodes.parquet` and `edges.parquet`), which did pass their checksums, and each slice matches the corresponding rows of the flat tables.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "each slice matches the corresponding rows of the flat tables". This is true only in part. The second test compares identifiers only. For a node slice it checks that its set of node IDs equals the IDs of that node type in the verified flat node table; for an edge slice it checks the set of (first node, second node, relation) triples. The other columns (names, properties, source lists) are not compared. The test shows that each slice holds the same nodes or edges as the flat table, not that every value is identical. The audit file okg_dispute_audit.json stores the result under the name `keys_match`. Register row: [R-A1-07](../reconciliation/register/A1.md#r-a1-07).

<!-- register-addition:end -->

Having shown the 27 files are harmless, the project still does not read them: every node and edge is taken from the two verified flat tables. The decision file gives the reason: "adjudicated benign" is a judgement, "checksum-verified" is a fact, and where both exist the fact wins.

**The other two sources.** The Broad file names carry dates (2020 and 2024), but Broad replaces the content behind the same web address. The real version marker is a `!File_date` line inside each file (both say 8/18/2025); that plus a sha256 is the pin. repoDB can only be downloaded by hand from a web page, so its pin is the sha256 of the file fetched on 2026-07-17.

**One early decision: keep the whole graph.** OptimusKG ships the full graph and a version containing only the largest connected component. The smaller version leaves out 1,167 nodes, of which 982 are drugs. The project froze the choice "full" so that those drugs are excluded later by an explicit, counted step instead of silently never appearing. The 1,167 nodes are not isolated: they sit in 430 small groups with 1,086 edges among themselves, and each has between 1 and 63 edges. Section 4 returns to this.

## 3. One clean copy of the graph, and the column that makes edge removal safe (A2)

**What was done.** Stage A2 rewrites the graph into a tidy "canonical" form: one table of nodes and one table of edges per label. These tables live in `data/canon/`, which is excluded from version control; the repository holds only the record of the checks they passed ([a2_integrity.json](../../data/manifest/a2_integrity.json)).

**The rules, and why each exists.**

- **The node ID is never altered.** The database and the later edge-removal step both look nodes up by this exact string. Tidied versions of the ID are added as extra columns and never used as the key.
- **The IDs needed for joining are copied into their own columns.** Upstream, most information sits in one bundle of properties per node. A2 copies the InChIKey (drugs), the UMLS CUI (diseases) and the gene symbol (genes) into ordinary columns and keeps the full bundle alongside. Nothing is thrown away.
- **Every edge records where it came from**: the list of upstream databases that asserted it.
- **Every edge gets an `endpoint_key`.** This is the one to remember.

**Why `endpoint_key` exists.** Thirteen of the 27 edge labels are undirected, meaning the relationship has no direction ("this drug is indicated for this disease" is the same fact from either end). The graph stores each such edge once, in whichever order the upstream build wrote it. Module 4 removes about 80,000 edges by matching them against a list. A match on (first node, second node) would miss any edge stored the other way round, and a missed removal lets the system read an answer it was meant to be denied, with no error. The `endpoint_key` joins the two node IDs with a rare separator character (Unicode U+241F), in alphabetical order when the edge is undirected. Removals always match on `endpoint_key` plus relation, and the key is always copied from the canonical table, never rebuilt: a rebuilt key with the wrong separator matches nothing and removes nothing.

**What the checks found.** The verification script confirmed the node and edge totals, that every node ID is unique, that 13 labels are undirected, that no edge points at a missing node and that no edge is duplicated. It also counted the edges Module 4 will remove (79,949 edges across seven label-and-relation pairs) before they are removed, so the removal can be checked against a number measured in advance.

## 4. The same drug has several names

There is no single ID that all three sources use for a drug.

**In the graph.** Of the 16,766 drug nodes, 15,477 (92%) are named by a ChEMBL code, 1,227 (7%) by a DrugBank code and 62 by an RxNorm code. An InChIKey is present on 10,446 of them (62%).

**Broad to graph: match on InChIKey.** This is the only shared ID, and it has two wrinkles.

- *Salt forms.* A drug is often sold as a salt (for example a hydrochloride), which has a different structure code from the bare molecule. 148 Broad compounds list more than one InChIKey. The frozen rule accepts a match on any of a compound's keys and does not strip salts down to a common parent structure, because stripping would merge nodes the graph keeps separate and then duplicate answer-key pairs.
- *Shared keys.* The 10,446 keyed drug nodes carry only 10,371 different keys: 75 keys each sit on two nodes, so a match would return two nodes for one drug. A collapse rule picks one: the node with the most edges, then the one flagged as approved, then the lower ID. The choices are stored in `a6_drug_collapse.parquet` (75 rows).

**repoDB to graph: match on DrugBank ID.** repoDB names drugs only by DrugBank ID. Matching on node IDs alone would reach just 422 of repoDB's 2,381 drugs (18%). But many ChEMBL-named nodes carry a DrugBank ID inside an unlabelled list of "source IDs" in their properties. Picking out the entries shaped like `DB` plus five digits reaches 1,905 drugs (80.0%). No DrugBank ID maps to two nodes, so this side needs no collapse rule.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "`DB` plus five digits reaches 1,905 drugs (80.0%)". This is true only in part. The 422 and the 1,905 are different drugs; neither group contains the other. The script that builds the answer key (a5_gold_set.py) looks for a DrugBank ID only in the source-ID list, so the 422 repoDB drugs whose graph node is itself named `DRUGBANK:<id>` stay unmatched. Using both routes would reach 2,327 of repoDB's 2,381 drugs (97.7%). The 422 drugs appear in 903 positive and 289 negative repoDB pairs; in 517 and 227 of those the disease is also found in the graph. Register row: [R-A5-14](../reconciliation/register/A5.md#r-a5-14).

<!-- register-addition:end -->

**Why two different keys.** Each source is joined on the ID it natively publishes. One universal key would have meant converting through a third database and losing drugs on the way. The DrugBank route also reaches biological drugs such as antibodies, which have no InChIKey.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "The DrugBank route also reaches biological drugs such as antibodies, which have no InChIKey.". This is not right. The route the code uses does not reach them. All 1,905 graph nodes matched to a repoDB drug are ChEMBL-named nodes that carry an InChIKey. Biological drugs such as cetuximab, etanercept, adalimumab and trastuzumab sit on nodes named `DRUGBANK:<id>`, which have no InChIKey and which the answer-key script does not match, so every repoDB pair for those four drugs has no graph drug. The frozen keys file a6_keys.json makes the same claim as this sentence; the stored tables do not support it. Register row: [R-A5-14](../reconciliation/register/A5.md#r-a5-14).

<!-- register-addition:end -->

**Where the 982 off-component drugs come back in.** The original build instructions said those drugs had "no edges" and should be dropped by filtering on edge count. Measured, each has 1 to 63 edges, so that filter would have dropped nobody. They are instead excluded by ID, using the saved list [a3_lcc_excluded.parquet](../../data/manifest/a3_lcc_excluded.parquet). The same concern touches the collapse rule: "most edges" alone could choose a node from a small disconnected group, so the script that confirms the rule ranks "is in the main component" first. All 75 shared-key groups lie wholly inside the main component, so the extra step changes nothing today.

## 5. "Disease" nodes are a mixture, and half of repoDB's diseases are not in the graph

**The disease label is several vocabularies merged.** The 36,345 nodes labelled as diseases come from different naming systems: 11,960 from EFO, 11,724 from MONDO, 1,637 from Orphanet, and 10,997 from OBA. OBA is an ontology of measurable biological attributes (things like a blood measurement), not diseases. Those 10,997 nodes are excluded wherever diseases are listed, leaving 25,348.

**The exclusion has to be written one particular way.** The safe test is "the node ID does not start with `OBA`". The tempting alternative is "the tidied prefix column is not `OBA`". That column is empty for about 40% of the graph (all ChEMBL drug IDs and all gene IDs), and in a database query an empty value compared with anything gives "unknown", which counts as "no". Applied to the whole graph, the tempting version silently drops every ChEMBL drug and every gene. (The 40% is from the Phase A STATUS; the node table is not in the repository.)

**repoDB to graph: match on UMLS CUI.** This is repoDB's only disease ID. Just 1,073 disease nodes carry one. The result is that 717 of repoDB's 1,462 diseases (49.0%) have a node in the graph.

**Why that was accepted and not fixed.** The obvious repair is a conversion table from other disease vocabularies into CUIs. Before building one, the project measured the possible gain ([a6_dis_headroom.json](../../data/manifest/a6_dis_headroom.json)). Of the 743 repoDB diseases unmatched at the time, 637 (86%) have no similarly named node anywhere in the graph: they are trial conditions such as symptoms and specific infections that the graph does not model. A conversion table cannot reach a node that does not exist, and the best possible outcome was 56% coverage. The 49% is therefore reported as a property of the two datasets.

**Duplicates on the disease side.** 21 CUIs match more than one disease node, because the same disease was imported from two vocabularies. Twenty match two nodes and one matches three, so there are 22 surplus nodes. A second collapse rule (most edges, then EFO before MONDO before others, then lower ID) picks one node per CUI and is stored in `a6_disease_collapse.parquet`. Module 4 applies it before building the test sets, and it merges 26 duplicated pairs there.

**A sense of scale.** Only 2,466 of the 36,345 disease nodes (6.8%) have any direct edge to a drug, so "36,345 diseases" greatly overstates the disease space the project works in.

## 6. The three frozen outputs: candidate list, answer key, lookup tables (A4–A6)

**The candidate whitelist (A4).** Start from Broad's 2,718 Launched compounds. 1,734 of them (63.8%) match a graph node by InChIKey; the other 984 have no node and can never be proposed. Dropping the 21 matched nodes that are off-component drugs leaves 1,713 compounds, and after the shared-key collapse the list is **1,700 graph drug nodes**: 1,654 matched on the compound's main key and 46 through the salt rule. The graph's own approval flag says "approved" for 1,285 of them, "not approved" for 345, and is missing for 70; the disagreement is recorded, not resolved. The same stage maps Broad's listed target genes onto graph gene nodes by gene symbol (16,015 drug–target rows, with 66 symbols unmatched).

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "Dropping the 21 matched nodes that are off-component drugs leaves 1,713 compounds". This is true only in part. This sentence mixes two counts. Counted as Broad compounds: 1,734 Launched compounds match, and 1,713 still have a node after the off-component drugs are excluded. Counted as graph nodes: the 1,734 compounds reach 1,740 nodes, removing 21 off-component nodes leaves 1,719, and the shared-key collapse removes 19 more (one from each of the 19 two-node groups) to give 1,700. The collapse therefore removes 19 nodes, not the 13 that subtracting 1,700 from 1,713 suggests. Register row: [R-A4-12](../reconciliation/register/A4.md#r-a4-12).

<!-- register-addition:end -->

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "(16,015 drug–target rows, with 66 symbols unmatched)". This is true only in part. The 16,015 is the row count of a table built for every Broad compound that lists a target (5,508 of the 7,540 compounds), not only for the 1,700 drugs on the whitelist. The script keeps the rows whose target name found no gene node, so the figure includes unmatched rows; 66 different names are unmatched. The Broad file itself lists 15,964 compound–target entries, 51 fewer than the table has rows. How many rows carry a gene node cannot be recounted, because the table is kept out of the repository. Register row: [R-A4-13](../reconciliation/register/A4.md#r-a4-13).

<!-- register-addition:end -->

**The answer key (A5).** repoDB's trial rows group into 10,602 pairs. A pair is a **positive** if any of its trials is Approved (8,390 pairs) and a **negative** if all its trials were Terminated, Withdrawn or Suspended (2,212 pairs). All three failure statuses are used because Withdrawn and Suspended make up 27% of the non-approved rows. When a pair has both an approved and a failed trial, approval wins; 371 pairs were decided that way. A pair is **evaluable** only if both its drug and its disease are found in the graph: 3,969 positives and 1,425 negatives. Module 4 reduces the 3,969 to 3,943 by merging duplicated disease nodes.

**The crosswalks (A6).** [drug_xwalk](../../data/holdout/drug_xwalk.csv) has one row for each of the 16,766 drug nodes, with its InChIKey (10,446 rows), DrugBank ID (6,590 rows) and Broad name (3,395 rows) where known. [disease_xwalk](../../data/holdout/disease_xwalk.csv) has one row for each of the 25,348 non-OBA disease nodes, with its CUI where known (1,073 rows). Both are keyed on the graph node ID; the other IDs are annotations.

**Why this matters later.** Three limits set here cap everything downstream: 1,700 candidate drugs (Module 4 cuts this to 1,565), 49% of repoDB's diseases, and 3,969 evaluable positives.

## How the code does it

- **Pinning.** [a1_pin_okg_2.py](../../scripts/a1_pin_okg_2.py#L168-L181) compares the server's current release with the manifest and exits on a mismatch; the retry-and-record logic for disputed checksums is at [lines 219–272](../../scripts/a1_pin_okg_2.py#L219-L272). [a1_audit_disputes.py](../../scripts/a1_audit_disputes.py#L5-L15) runs the two tests.
- **Canonical edges.** The `endpoint_key` is built at [a2_canon_edges.py:131-137](../../scripts/a2_canon_edges.py#L131-L137). The checks are in [a2_verify_canon.py](../../scripts/a2_verify_canon.py#L110-L200); the expected totals in [a2_common.py](../../scripts/a2_common.py#L48-L60) are compared with the census file at run time.
- **Whitelist.** [a4_candidate_universe.py](../../scripts/a4_candidate_universe.py#L129-L163) asserts exactly 2,718 Launched compounds, applies the salt rule, anti-joins the off-component list and collapses shared keys. Its two final checks (one row per node; no off-component drug) run at [lines 249–252](../../scripts/a4_candidate_universe.py#L249-L252), after the output files are written.
- **Answer key.** [a5_gold_set.py](../../scripts/a5_gold_set.py#L134-L141) classifies pairs, after checking repoDB's sha256, row count and pair count against the manifest.
- **Collapse rules and crosswalks.** The chooser is [a6_collapse_rules.py:71-77](../../scripts/a6_collapse_rules.py#L71-L77); the OBA exclusion is [a6_emit_crosswalks.py:124](../../scripts/a6_emit_crosswalks.py#L124). [a6_verify.py](../../scripts/a6_verify.py) holds nine checks. [a6_ratify_drug_collapse.py](../../scripts/a6_ratify_drug_collapse.py) confirms the shipped whitelist agrees with the collapse map on the 19 shared-key groups that involve a Launched drug (I re-checked this against the stored files: 19 of 19 agree).
- **Stage numbers are not run order.** `a6_keys.json` is dated 2026-07-22, before the database load and before A4 and A5, and `a5_gold_set.py` reads it. The run order is in section 9 of the [Phase A STATUS](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md).
- **What is not in the repository.** `data/canon/` and the downloaded graph are excluded from version control, and stages A4 to A8 read from `data/canon/`. Reproducing them means re-running A1 and A2 first. Counts in this module that depend on the node or edge tables are taken from the manifests.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "The run order is in section 9 of the". This is true only in part. Section 9 of the Phase A STATUS gives commands only for stages A4, A5, A6 (four scripts) and A7, and for the last step of A3 (re-importing the filtered graph into the database). For A1, A2 and the first import of A3 it refers the reader to two handover documents and a how-to guide, none of which is in the repository. The three scripts that produced `a6_keys.json` and the two measurement files behind it (a5_key_probe.py, a6_dis_headroom.py, a6_freeze_keys.py) appear only in the STATUS script list, with no place in the order. Register row: [R-A1x-01](../reconciliation/register/A1x.md#r-a1x-01).

<!-- register-addition:end -->

## Files to read, in order

1. [okg_manifest.json](../../data/manifest/okg_manifest.json) and [a1_decisions.json](../../data/manifest/a1_decisions.json): what a pin and a frozen decision look like.
2. [a2_canon_edges.py](../../scripts/a2_canon_edges.py): read the header comment on `endpoint_key`, then lines 131–137.
3. [a6_keys.json](../../data/manifest/a6_keys.json): the three joins, their measured reach and the reasoning for not building a conversion table.
4. [a5_gold_set.py](../../scripts/a5_gold_set.py): how trial rows become a labelled table.
5. [a6_decisions.json](../../data/manifest/a6_decisions.json): the collapse rules.
6. [a5_circularity.json](../../data/manifest/a5_circularity.json): read it now; Module 4 explains it.

## Discrepancies and traps

- ⚠ **Several near-identical numbers mean different things** (errata E16, E21, E22, E24, E25). 982 is drugs outside the main component (they have edges). 984 is Launched Broad compounds with no graph node. 1,734 is Launched compounds that match before the off-component exclusion, 1,713 after, and 1,700 is the final node count. 7,236 is Broad compounds that have an InChIKey, not the 7,540 total. 75 is all shared-key drug groups; 69 was an earlier, narrower count. Checked against [a4_manifest.json](../../data/manifest/a4_manifest.json), [a3_lcc_excluded.json](../../data/manifest/a3_lcc_excluded.json) and the raw Broad files.
- ⚠ **Disease reach is 717, but one frozen file still says 719** (erratum E23). [a6_keys.json](../../data/manifest/a6_keys.json) records 719; the later ruling, 717, is in [a6_coverage.json](../../data/manifest/a6_coverage.json). `a5_gold_set.py` still compares against 719 and passes with a warning because it tolerates a difference of 5.
- 🔴 **Three scripts exist in two versions and the suffix does not tell you which is current.** For the pin and census scripts the `_2` file produced the stored outputs: only [a1_pin_okg_2.py](../../scripts/a1_pin_okg_2.py) writes the `checksum_dispute` entries found in the manifest, and only [a1_census_okg_2.py](../../scripts/a1_census_okg_2.py) writes the `variants` block that [a3_emit_csvs.py](../../scripts/a3_emit_csvs.py#L74-L80) requires. For the source-policy script it is the reverse: only the un-suffixed [a2_source_policy.py](../../scripts/a2_source_policy.py) writes the `infer_rows_nodes` field present in [a2_source_policy.json](../../data/manifest/a2_source_policy.json). The STATUS script list names only un-suffixed files. This is M12 register item C6.
- 🔴 **"614 status conflicts, all resolved to positive" is wrong.** The Phase A STATUS (section 4) says so and breaks the pairs down as 7,776 + 614 + 2,212. In [repodb_pairs.parquet](../../data/gold/repodb_pairs.parquet) the flag only means "more than one distinct status": 371 of the 614 include an approval and are positive; 243 mix failure statuses only and are negative. The true breakdown is 8,019 approved-only plus 371 mixed positives, and 1,969 single-status plus 243 mixed negatives. The 8,390 and 2,212 totals are unaffected.
- 🔴 **The "34 collision groups" in the A4 output are 19 real ones plus 15 false ones.** Erratum E25 notes three counts (34, 49, 19) and leaves the cause open. In [a4_inchikey_collisions.parquet](../../data/manifest/a4_inchikey_collisions.parquet), 19 groups hold two different nodes with one marked chosen. The other 15 hold the same node listed twice, both marked chosen, which is not a collision; 19 + 2 × 15 gives the 49 "chosen" rows. All 19 real choices agree with the frozen map.
- 🔴 **The "21 two-node CUIs" include one three-node CUI**, and several involve Orphanet nodes, not only EFO plus MONDO ([a6_disease_collapse.parquet](../../data/manifest/a6_disease_collapse.parquet)). The rule handles them correctly; only the wording in the STATUS and code comments is loose.
- 🔴 **The report names the wrong join keys.** Section 5 of the report (`git show cf4ef46:ReTraceRx_Report.md`) says entities are resolved on "InChIKey (drugs) and MONDO (diseases)". In the code, repoDB drugs match on DrugBank ID and diseases on UMLS CUI; MONDO is only an annotation, and [a6_verify.py](../../scripts/a6_verify.py#L61-L64) checks it is never the key. The same section describes the 49% as the share of held-out diseases present in the graph; it is the share of all repoDB diseases.
- 🔴 **The script that builds the whitelist never reads the frozen collapse map.** `a4_candidate_universe.py` applies its own three-step rule and takes no command-line options, yet the "last resort" in [a6_ratify_drug_collapse.py](../../scripts/a6_ratify_drug_collapse.py#L53-L54) calls it with a `--collapse-map` option. The main-component-first step also exists only in the ratify script. Today both rules give the same 19 answers; a changed rule would not propagate.
- 🔴 **Some recorded values are typed-in constants or stale pointers.** `unscoreable_launched: 984` in `a4_manifest.json` is written from a constant ([line 228](../../scripts/a4_candidate_universe.py#L228)), and that file still calls the collapse rule provisional. `a6_verify.py` compares against literal 717 and 1,905. The header of `a2_verify_canon.py` says "exactly 12 labels are undirected" while its check enforces 13. Two A2 scripts point the reader to `a1_keycoverage.py`, which was retired and is not in the repository.

## Where this is recorded

All IDs are in the [Phase A STATUS](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md): decisions in its section 3, errata in its section 6.

| Statement | ID |
|---|---|
| Pin by release number plus per-file sha256; disputes recorded and shown harmless | D1, D2 |
| Full graph chosen over the main-component version | D3 |
| Node ID never renamed; join IDs copied, not moved | D4, D7, D8 |
| Verified files win; `endpoint_key` on every edge | D5, D6 |
| No conversion table for disease vocabularies; the three join keys | D9, D10 |
| Whitelist keyed on graph node; collapse rule provisional, then ratified | D18, D23, D24 |
| Approval wins; three failure statuses form the negative class | D20, D21 |
| Disease collapse rule; salt rule; the 717 ruling | D25, D26, D27 |
| 13 undirected labels; 36 relations | E1, E2 |
| OBA nodes are not diseases; the empty-prefix trap | E5, E19 |
| repoDB rows are per trial, with four statuses | E7, E8 |
| Broad keys live in the sample file and are salted | E10, E12, E13 |
| DrugBank IDs sit in the source-ID list | E15 |
| The "982 edgeless drugs" have edges | E16 |

<!-- register-addition:start -->

## Corrections and additions from the reconciled register (added 4 December 2026)

This section was added after the module was written. Nothing above it has been removed or reworded. Where a statement above needed a correction, a note beginning "Correction added" stands directly below the paragraph, list or table that holds it. The source is the reconciled register in [docs/reconciliation/](../reconciliation/REGISTER.md): a list of 397 checked points, made by comparing the records of the chats in which the project was built with the code, the stored files and this walkthrough. Each point has an identifier such as R-A7-01, which links to the full entry and its evidence.

### Statements in this module that are corrected

| Where | The module says | What is right | Register row |
|---|---|---|---|
| Section 2 | "each slice matches the corresponding rows of the flat tables" | The second test compares identifiers only. For a node slice it checks that its set of node IDs equals the IDs of that node type in the verified flat node table; for an edge slice it checks the set of (first node, second node, relation) triples. The other columns (names, properties, source lists) are not compared. The test shows that each slice holds the same nodes or edges as the flat table, not that every value is identical. The audit file okg_dispute_audit.json stores the result under the name `keys_match`. | [R-A1-07](../reconciliation/register/A1.md#r-a1-07) |
| Section 4 | "`DB` plus five digits reaches 1,905 drugs (80.0%)" | The 422 and the 1,905 are different drugs; neither group contains the other. The script that builds the answer key (a5_gold_set.py) looks for a DrugBank ID only in the source-ID list, so the 422 repoDB drugs whose graph node is itself named `DRUGBANK:<id>` stay unmatched. Using both routes would reach 2,327 of repoDB's 2,381 drugs (97.7%). The 422 drugs appear in 903 positive and 289 negative repoDB pairs; in 517 and 227 of those the disease is also found in the graph. | [R-A5-14](../reconciliation/register/A5.md#r-a5-14) |
| Section 4 | "The DrugBank route also reaches biological drugs such as antibodies, which have no InChIKey." | The route the code uses does not reach them. All 1,905 graph nodes matched to a repoDB drug are ChEMBL-named nodes that carry an InChIKey. Biological drugs such as cetuximab, etanercept, adalimumab and trastuzumab sit on nodes named `DRUGBANK:<id>`, which have no InChIKey and which the answer-key script does not match, so every repoDB pair for those four drugs has no graph drug. The frozen keys file a6_keys.json makes the same claim as this sentence; the stored tables do not support it. | [R-A5-14](../reconciliation/register/A5.md#r-a5-14) |
| Section 6 | "Dropping the 21 matched nodes that are off-component drugs leaves 1,713 compounds" | This sentence mixes two counts. Counted as Broad compounds: 1,734 Launched compounds match, and 1,713 still have a node after the off-component drugs are excluded. Counted as graph nodes: the 1,734 compounds reach 1,740 nodes, removing 21 off-component nodes leaves 1,719, and the shared-key collapse removes 19 more (one from each of the 19 two-node groups) to give 1,700. The collapse therefore removes 19 nodes, not the 13 that subtracting 1,700 from 1,713 suggests. | [R-A4-12](../reconciliation/register/A4.md#r-a4-12) |
| "How the code does it" | "The run order is in section 9 of the" | Section 9 of the Phase A STATUS gives commands only for stages A4, A5, A6 (four scripts) and A7, and for the last step of A3 (re-importing the filtered graph into the database). For A1, A2 and the first import of A3 it refers the reader to two handover documents and a how-to guide, none of which is in the repository. The three scripts that produced `a6_keys.json` and the two measurement files behind it (a5_key_probe.py, a6_dis_headroom.py, a6_freeze_keys.py) appear only in the STATUS script list, with no place in the order. | [R-A1x-01](../reconciliation/register/A1x.md#r-a1x-01) |
| Section 6 | "(16,015 drug–target rows, with 66 symbols unmatched)" | The 16,015 is the row count of a table built for every Broad compound that lists a target (5,508 of the 7,540 compounds), not only for the 1,700 drugs on the whitelist. The script keeps the rows whose target name found no gene node, so the figure includes unmatched rows; 66 different names are unmatched. The Broad file itself lists 15,964 compound–target entries, 51 fewer than the table has rows. How many rows carry a gene node cannot be recounted, because the table is kept out of the repository. | [R-A4-13](../reconciliation/register/A4.md#r-a4-13) |

### Points this module did not have

Each line is the title of a register entry that is still open, which means the problem is still in the repository or could not be ruled out without running the project. Three marks say where the point was first written down: ⚠ in the project's own STATUS documents; 💬 in the chat records; 🔴 nowhere, it was found while the register was being built. "Stops or misleads a re-run" means that someone rebuilding the project from a fresh copy would be halted, or would get a different result without being told.

**Belongs with section 1, "Three sources, one job each"**

- 💬 The README states that the graph is derived from PrimeKG, which no project document supports. ([R-E-54](../reconciliation/register/E.md#r-e-54))

**Belongs with section 2, "Pinning: making sure the data cannot change underneath you (A1)"**

- 💬 The working download command is in no usage text or guide; one script prints it under the wrong file name. *Stops or misleads a re-run.* ([R-A1-03](../reconciliation/register/A1.md#r-a1-03))
- 💬 The download script's change check compares only the release number, not the file fingerprints already recorded. ([R-A1-04](../reconciliation/register/A1.md#r-a1-04))
- 💬 Every successful run of the download script replaces the manifest with only the files of that run. ([R-A1-05](../reconciliation/register/A1.md#r-a1-05))
- 💬 The download script's count of checksum-verified files is really the count of files with no recorded dispute. ([R-A1-06](../reconciliation/register/A1.md#r-a1-06))
- 💬 The dispute audit compares identifiers only, while its closing message says the files agree exactly. ([R-A1-07](../reconciliation/register/A1.md#r-a1-07))
- ⚠ The bug report for the graph's makers was drafted and never filed, and the draft is not in the repository. ([R-A1-09](../reconciliation/register/A1.md#r-a1-09))
- 💬 The file that fixes the graph variant was written by hand, from counts produced by a one-off command. ([R-A1-11](../reconciliation/register/A1.md#r-a1-11))
- 💬 If the data host moves past release 2.0, the download script stops and no script can fetch 2.0 by name. ([R-A1-17](../reconciliation/register/A1.md#r-a1-17))
- 💬 The command that records the fingerprints of the two Broad files is in no script. ([R-A2-06](../reconciliation/register/A2.md#r-a2-06))
- 💬 repoDB is fetched by a button on a web page and recorded by a one-off command; its fingerprint was unknown. ([R-A2-07](../reconciliation/register/A2.md#r-a2-07))
- 💬 The fetch time stored for the Broad and repoDB files is when they were recorded, not when they were downloaded. ([R-A2-27](../reconciliation/register/A2.md#r-a2-27))
- 🔴 The Broad join compares only the internal file date with the recorded one, and only warns. ([R-A2-33](../reconciliation/register/A2.md#r-a2-33))

**Belongs with section 3, "One clean copy of the graph, and the column that makes edge removal safe (A2)"**

- 💬 The check of graph totals against the census reads the block for the older published release and passes anyway. ([R-A2-02](../reconciliation/register/A2.md#r-a2-02))
- 💬 The A2 decision file calls the direction-free edge column edge_key; the column is endpoint_key. ([R-A2-13](../reconciliation/register/A2.md#r-a2-13))
- 💬 The A2 decision file and the frozen keys file get a new time stamp on every run, so their fingerprints change. ([R-A2-26](../reconciliation/register/A2.md#r-a2-26))

**Belongs with section 4, "The same drug has several names"**

- 🔴 422 repoDB drugs whose graph node is named by its DrugBank number are never matched to the graph. *Fixing it would change a reported figure.* ([R-A5-14](../reconciliation/register/A5.md#r-a5-14))
- 💬 The probe's table of identifier kinds on drug nodes comes from the first 4,000 nodes only. ([R-A2-34](../reconciliation/register/A2.md#r-a2-34))

**Belongs with section 5, ""Disease" nodes are a mixture, and half of repoDB's diseases are not in the graph"**

- 💬 The status document's list of disease identifier prefixes leaves out six DOID entries. ([R-A1-15](../reconciliation/register/A1.md#r-a1-15))
- 💬 Identifier-prefix counts came from a one-off command; the counting script stores one example per label. ([R-A1-16](../reconciliation/register/A1.md#r-a1-16))
- 🔴 The key probe prints its disease match counts but stores neither; its count with cross-reference codes is in no file. ([R-A2-05](../reconciliation/register/A2.md#r-a2-05))

**Belongs with section 6, "The three frozen outputs: candidate list, answer key, lookup tables (A4–A6)"**

- 💬 The last version of the candidate-list script was never shown running; the stored figures are from the version before. ([R-A4-05](../reconciliation/register/A4.md#r-a4-05))
- 💬 'One graph node per compound' is not enforced: two Broad compounds each keep two nodes in the candidate list. ([R-A4-10](../reconciliation/register/A4.md#r-a4-10))
- 💬 When several Broad compounds reach one graph node, the candidate list keeps one name, chosen by row order. ([R-A4-11](../reconciliation/register/A4.md#r-a4-11))
- 💬 The figure 16,015 'drug-target edges' is a count of table rows that includes names matching no gene. ([R-A4-13](../reconciliation/register/A4.md#r-a4-13))
- ⚠ The retry of 66 unmatched drug-target names against alternative gene names was described and never built. ([R-A4-14](../reconciliation/register/A4.md#r-a4-14))
- 💬 Which Broad name a drug node gets is not fixed when several compounds share a structure key. ([R-A6-13](../reconciliation/register/A6.md#r-a6-13))

**Belongs with no single section**

- 💬 The probe's usage text and the chat's recording command name Broad files that do not exist under those names. *Stops or misleads a re-run.* ([R-A2-29](../reconciliation/register/A2.md#r-a2-29))
- ⚠ The script that lists nodes outside the graph's main body cannot find its input file unless told where it is. *Stops or misleads a re-run.* ([R-A3-01](../reconciliation/register/A3.md#r-a3-01))
- 💬 Running the first A6 script again on its own wipes what the later A6 scripts wrote into the decisions file. *Stops or misleads a re-run.* ([R-A6-01](../reconciliation/register/A6.md#r-a6-01))
- 🔴 The keys file says cross-references add no repoDB disease, yet the two extra diseases can only come from them. ([R-A2-04](../reconciliation/register/A2.md#r-a2-04))
- ⚠ The statement that the description field is empty on all 190,531 nodes was never shown, and a stored file points against it. ([R-A2-15](../reconciliation/register/A2.md#r-a2-15))
- 🔴 A warning in the node script tells the user to raise an option that does not affect nodes. ([R-A2-31](../reconciliation/register/A2.md#r-a2-31))
- 💬 The frozen keys file still marks as open four matching rules that step A6 later settled. ([R-A2-32](../reconciliation/register/A2.md#r-a2-32))
- 💬 The status document blames the wrong Polars call for two warnings the script still prints. ([R-A4-06](../reconciliation/register/A4.md#r-a4-06))
- 💬 The script's warning and the status document name the wrong script as the origin of the frozen 719. ([R-A5-02](../reconciliation/register/A5.md#r-a5-02))
- 💬 The status document ties a library warning to a function the A5 and A6 scripts never call. ([R-A5-10](../reconciliation/register/A5.md#r-a5-10))
- ⚠ The first A6 script still prints a green 'ratified ... OK' line for 19 of 49 and records a ratified status. ([R-A6-02](../reconciliation/register/A6.md#r-a6-02))
- 💬 The ratification script can print RATIFIED when some groups were neither confirmed nor refuted. ([R-A6-07](../reconciliation/register/A6.md#r-a6-07))
- 💬 The status document lists the old 719 twice among superseded beliefs, with two different explanations. ([R-A6-11](../reconciliation/register/A6.md#r-a6-11))
- 💬 The A6 scripts define file names they never read, and the frozen keys file is opened by none of them. ([R-A6-17](../reconciliation/register/A6.md#r-a6-17))

<!-- register-addition:end -->

---
*Re-checked on 2026-11-14 against commit `57edc92`, the files under `data/` and `artifacts/`, and the four STATUS documents in `docs/status/`.*

*Next: [M4 · Leakage, circularity, holdouts](M04-leakage-circularity-holdouts.md) — removing the answer key from the graph, measuring how much of the test was already answered, and building the three frozen test sets.*
