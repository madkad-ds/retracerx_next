# M4 · Leakage, circularity, holdouts (A7–A8) — removing the answer key, then measuring what is left

> **ReTraceRx walkthrough, module 4 of 12.** Prev: [M3 · Data sources and identity](M03-sources-and-identity.md) · Next: [M5 · The database, physically](M05-database-physically.md)

<!-- register-addition:start -->

> **Added 4 December 2026.** This module has been compared with the reconciled register in [docs/reconciliation/](../reconciliation/REGISTER.md). 7 statements below carry a correction note directly underneath, and 14 further points are listed in the last section, "Corrections and additions from the reconciled register". The text written on 14 November 2026 is unchanged.

<!-- register-addition:end -->

## The short version

This module answers: how is the test kept honest, and how much can the test actually tell us?

Think of the evaluation as an exam. The questions are "which drug treats this disease?", and the knowledge graph is the textbook the system may consult. The textbook originally contains the answers, as edges that say "drug X is indicated for disease Y". Stage A7 removes all 79,949 such edges and sets aside three fixed sets of exam questions. Two measurements then say how far the exam can be trusted. First, 94.5% of the exam questions are facts the textbook itself held before the removal, taken from the same upstream database as the answer key, so only about 217 questions test anything new. Second, removing the edges leaves some answer drugs with no route to any disease, so a perfect score is impossible; that gap is counted and reported, not hidden. Every result in Modules 9 and 10 is read through these two measurements.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "so only about 217 questions test anything new". This is true only in part. The 94.5% and the 217 were measured on the whole pool of 3,969 known treatments (positives), before any exam was cut from it and before duplicated disease identifiers were merged; after the merge the figure is 216. They are not counts of exam questions. Each exam is about a fifth of the pool, so the questions that were not already a treatment edge in the graph (Stratum A, section 3) number 38 in the random exam, 24 in the drug-cold exam and 31 in the disease-cold exam. Register rows: [R-A8-23](../reconciliation/register/A8.md#r-a8-23), [R-A5-05](../reconciliation/register/A5.md#r-a5-05).

<!-- register-addition:end -->

## Words used in this module

- **Pair**: one drug plus one disease.
- **Positive / negative**: a positive is a pair where the drug is an approved treatment for the disease. A negative is a pair whose clinical trials were terminated, withdrawn or suspended.
- **Edge, label, relation**: an edge is one stated relationship between two things in the graph. Its label names the two kinds of thing it joins (`DRG-DIS` is drug to disease); its relation names the relationship (`INDICATION` means "treats").
- **Leakage**: the system being able to look up a test answer instead of working it out.
- **Holdout**: the pairs set aside as exam questions.
- **Split**: one way of choosing the holdout. The project builds three.
- **Seed**: the starting number for a random-number generator. The same seed gives the same "random" choices every time.
- **Cold**: a drug or disease about which the system has been given no treatment information at all.
- **Circular**: a positive pair that was already written in the graph as a treatment edge before the removal.
- **Stratum** (plural strata): a named subset of the exam questions that is scored separately. There are three: A, B and C.
- **Hop**: one step along one edge. "Disease to gene to drug" is two hops.
- **Connected component**: a group of nodes in which you can get from any one to any other by following edges. This module calls it an island.
- **Whitelist**: the fixed list of drugs the system may propose (1,700 marketed drugs from Module 3).
- **Recall**: the share of correct answers a system finds. A **ceiling** is the highest recall that is possible at all.
- **Gate**: a check in a script that stops the pipeline if a count is wrong.
- **Fingerprint (sha256 checksum)**: a short code computed from a file's contents; if the file changes, the code changes.
- **Stages A5, A7, A8**: the project's numbered data-preparation steps. A5 built the answer key, A7 removes the edges and builds the exams, A8 measures what is still reachable.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "The same seed gives the same "random" choices every time.". This is true only in part. A seed fixes the sequence of random numbers, and nothing else. The choices repeat only if the items being chosen from arrive in the same order each time. Stage A7 picks the random exam by row position in a table whose row order is not fixed (it changes from one run to the next), so the same seed, 20260727, picks different pairs on each run. The two cold exams sort their drugs or diseases before drawing, so for them the same seed does give the same choice. Register row: [R-A7-01](../reconciliation/register/A7.md#r-a7-01).

<!-- register-addition:end -->

Two marks are used in the last section: ⚠ means the project's own STATUS documents already record the problem; 🔴 means this walkthrough found it and it is recorded nowhere else.

## 1. The answer key is seven kinds of edge, and all 79,949 are removed

**What was done.** Every edge that directly states a clinical use of a drug was deleted from the graph the system searches. That is seven label-and-relation combinations:

| Edge joins | Relation | Edges removed |
|---|---|---|
| drug and disease | `INDICATION` (treats) | 57,601 |
| drug and disease | `CONTRAINDICATION` (must not be used in) | 11,718 |
| drug and disease | `OFF_LABEL_USE` | 1,061 |
| drug and phenotype | `CONTRAINDICATION` | 8,279 |
| drug and phenotype | `INDICATION` | 1,027 |
| drug and phenotype | `OFF_LABEL_USE` | 201 |
| drug and biological process | `INDICATION` | 62 |
| | **Total** | **79,949** |

A phenotype here is an observable trait or symptom. The counts were re-read from [removed_edge_ids.csv](../../data/holdout/removed_edge_ids.csv).

**Why more than the treatment edges.** The first three rows are every drug–disease edge in the graph, 70,380 in all. Removing only the 57,601 treatment edges would have left 12,779 other drug–disease edges, and 22,348 clinical-use edges in all. A drug's contraindications and off-label uses come from the same body of prescribing knowledge as its approved uses, so they give the answer away almost as well. After the removal, the searchable graph has no direct drug–disease edge of any kind.

**The judgement call.** For the drug–phenotype edges there was a narrower option: remove contraindications only for the drugs in the exam. The project removed all three clinical relations in full instead (9,507 edges). Two reasons are recorded: the narrow option can only be scoped by drug, so it does nothing for the main exam, which holds out diseases; and it would have left that edge type partly alive, which the database-loading check is written to reject. Other drug–phenotype edges (4,251 association and side-effect edges) stay. Whether contraindications would help as evidence was deferred to a later experiment.

**How.** The script matches the seven combinations against the clean edge tables and writes the matches to a ledger, `removed_edge_ids.csv`. Each row carries the two node IDs, the label, the relation and the `endpoint_key`. The `endpoint_key` (Module 3) is an order-independent ID for an edge; it is copied, never rebuilt, because every later step removes edges by matching on it, and a wrongly rebuilt key matches nothing without raising an error. The script stops unless exactly 79,949 edges are found, exactly 70,380 of them are drug–disease, and the key contains its special separator character. The database is then rebuilt from scratch without these edges (Module 5): 21,813,816 edges become 21,733,867, and the 57 label-and-relation combinations become 50.

**Why it matters later.** After removal a drug is attached to the graph only through drug–gene edges (20,694), drug–drug edges (1.3 million) and the remaining drug–phenotype edges. Any route from a disease to a drug must pass through something else, usually a gene. The comparison model in Module 6 (a statistical model trained on the graph's edges) is given some treatment edges back under strict control; the searchable graph never is.

## 2. Circularity: most exam questions were already written in the textbook

**What was measured.** Before removing anything, stage A5 took the 3,969 positives whose drug and disease both exist in the graph and asked: how many of these pairs were already a treatment edge in the graph? The answer is **3,752 of 3,969, or 94.5%**. Only 217 were not ([a5_circularity.json](../../data/manifest/a5_circularity.json)).

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "stage A5 took the 3,969 positives whose drug and disease both exist in the graph". This is true only in part. The 3,969 are the positives whose drug and disease stage A5 managed to match to a graph node, which is fewer than those that exist in the graph. Of the 476 answer-key drugs A5 left unmatched, 422 have a graph node whose identifier is the text DRUGBANK: followed by the drug's DrugBank number, a form A5 never tries. Those 422 drugs carry 517 further positive pairs (and 227 negative pairs) whose disease was matched. These pairs are in no exam and are not part of the 94.5% measurement. Register row: [R-A5-14](../reconciliation/register/A5.md#r-a5-14).

<!-- register-addition:end -->

**Why it happens.** The answer key, repoDB, is built from a drug-information database called DrugCentral. The graph's treatment edges also come largely from DrugCentral: 3,713 of the 3,752 matching edges list it as a source. The exam and the textbook share an author.

**Why removal does not cure it.** Removing the edges stops the system from reading the answer directly. It does not make the answer independent. If the system "rediscovers" one of those 3,752 pairs by walking from the disease through a gene to the drug, it has reconstructed a fact the graph's own sources already asserted. That is a useful check that the machinery works, but it is not evidence that the system can find a treatment nobody has recorded. The project's rule is therefore: results on the 94.5% are reported but never used as the headline. The headline is the small remainder.

**A note on the number.** The 94.5% was measured before the 21 duplicated disease identifiers were merged (Module 3). After the merge the pool is 3,943 pairs; by my recomputation from the stored files, 3,727 are circular and 216 are not. No project file records the after-merge figure, and the conclusion is unchanged.

## 3. The three strata, and why "Stratum A" has several counts

**The definition the code uses.** The scoring code sorts every exam question into one of three strata, in this order:

1. **Stratum C (ceiling)**: the answer drug has no route to any disease in the searchable graph (section 5). Counted, not scored.
2. **Stratum B (circular)**: otherwise, the pair was one of the removed treatment edges. Scored, reported, not headlined.
3. **Stratum A (independent)**: everything else. The only test of finding something new.

Per exam, from the scoring output in [artifacts/d4_harness/](../../artifacts/d4_harness/) (I reproduced the same numbers from the holdout files):

| Exam | Positives | Stratum A | Stratum B | Stratum C |
|---|---|---|---|---|
| random | 732 | 38 | 672 | 22 pairs (20 drugs) |
| drug_cold | 916 | 24 | 860 | 32 pairs (16 drugs) |
| disease_cold | 784 | 31 | 725 | 28 pairs (23 drugs) |

**Why other numbers appear elsewhere.** Five different "Stratum A" counts are in circulation. They are all correct for what they count:

| Count | What it counts | Where it comes from |
|---|---|---|
| 217 | all non-circular positives, project-wide, before the disease merge | `a5_circularity.json` |
| 216 | the same after the merge | recomputed here |
| 38 / 24 / 31 | per exam, as scored (random / drug_cold / disease_cold) | the scoring code |
| 38 / 26 / 33 | per exam, in the retrieval report of Module 7 | [b7_stratumA.py](../../scripts/b7_stratumA.py) |
| 6 / 4 / 4 | per exam, when the answer drug must also be on the candidate list | the scoring code, "whitelist" mode |

The scored and retrieval-report counts differ for two reasons, which I confirmed by recomputing both. The retrieval script does not set aside pairs whose drug is stranded (that adds 1, 3 and 2 pairs). It also treats a pair as circular if it matches any removed drug–disease edge, including contraindication and off-label edges, where the scoring code looks only at treatment edges (that removes 1, 1 and 0 pairs). The two effects cancel for the random exam, which is why both say 38. Quote the scored counts.

The last row comes from a second scoring mode that only accepts answer drugs on the 1,565-drug candidate list. In that mode the pairs whose drug is reachable but not on the list form an extra "not a candidate" group: 229, 335 and 249 pairs for the random, drug_cold and disease_cold exams.

**What Stratum A is not.** The report says a Stratum A pair is "defined" by the drug sharing no disease gene with the disease, and the README and Phase B STATUS argue the same way: a two-hop search cannot find such pairs by construction. The code defines Stratum A only as "not a removed treatment edge". Nothing in the repository tests whether these pairs share a gene. What was measured is narrower: in the retrieval output, only 5, 4 and 4 Stratum A pairs per exam have an answer drug that is on the candidate list at all, and none of those 13 was retrieved. Most Stratum A pairs are out of reach because their drug is not a candidate. Of the 216 project-wide, only 47 have a drug on the final candidate list.

## 4. The frozen holdout: three exams from one pool

**What was done.** From the 3,943 usable positives the project builds three separate exams. They overlap (195 pairs are in both the drug-cold and disease-cold exams), so they are three different tests of one pool, not three slices of it.

| Exam | How questions are chosen | What it tests | Positives / negatives |
|---|---|---|---|
| random | each pair independently has a 20% chance | the easiest case: the drug and the disease both still appear in other pairs | 732 / 319 |
| drug_cold | each drug has a 20% chance; if chosen, every pair containing it is held out (318 of 1,445 drugs) | "here is a drug with no treatment record; what does it treat?" | 916 / 323 |
| disease_cold (headline) | the same, by disease (134 of 619 diseases) | "here is a disease with no known treatment; what might treat it?" | 784 / 208 |

**Why disease-cold is the headline.** It is the real repurposing question: a disease for which the system has been told nothing about treatments.

**Why the sizes are not exactly 20%.** Selection is a separate random draw per item, not "take exactly one fifth". In the cold exams a chosen drug or disease brings all its pairs with it, so drug_cold ends up with 23% of the pairs. Negatives for the cold exams are the failed-trial pairs that involve the same held-out drugs or diseases. Negatives for the random exam are drawn separately, with their own generator.

**What "frozen" means.** The random draws use a fixed seed, 20260727, with a small offset per exam so the three draws differ; re-running gives identical exams. Every output file's sha256 fingerprint is written to [MANIFEST.json](../../data/holdout/MANIFEST.json), so any later change is detectable. The code comment says: freeze once, never regenerate "to be safe".

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "re-running gives identical exams". This is true only in part. Re-running stage A7 with the same seed gives the same drug_cold and disease_cold exams (the same pairs, in a different row order, so the file fingerprints differ). It does not give the same random exam: that exam keeps rows by their position in a table whose row order changes from run to run, so a re-run holds 732 positives and 319 negatives again but mostly different pairs (about 130 to 150 of the 732 positives are shared). The stored files under data/holdout/splits/ are the only copy of the random exam. Register row: [R-A7-01](../reconciliation/register/A7.md#r-a7-01).

<!-- register-addition:end -->

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "Every output file's sha256 fingerprint is written to". This is true only in part. The record file MANIFEST.json holds fingerprints for the 16 files stage A7 itself wrote, and all 16 still match. Four files added to data/holdout/ later are in no record file: the three reachability outputs of stage A8 (a8_reachability.json, a8_unreachable_drugs.parquet and the 1,565-drug candidate list candidate_whitelist_reachable.csv) and holdout_positives_unscoreable_drugs.csv from the edgeless check. A change to any of these four cannot be detected from a stored fingerprint. No script compares fingerprints; the A7 check script only tests that the entries exist. Register rows: [R-A7-10](../reconciliation/register/A7.md#r-a7-10), [R-A8-06](../reconciliation/register/A8.md#r-a8-06).

<!-- register-addition:end -->

**Two details.** The files `holdout_positives.csv` and `holdout_negatives.csv` at the top of [data/holdout/](../../data/holdout/) are the disease-cold exam; their fingerprints equal those of the disease-cold files under `splits/`. And a fourth exam based on dates (test on treatments approved after a cut-off) was dropped, because the two releases of the graph contain identical treatment edges, so there is nothing newer to test on.

**The count that moved.** Stage A5 had measured 3,969 usable positives. Merging the duplicated disease identifiers removes 26 double-counted pairs, giving 3,943. The first version of the script checked for 3,969 after the merge and correctly stopped with an error. The fix checks 3,969 before the merge (which proves the tables were matched correctly), applies the merge, then checks that the loss is fully explained by pairs that involved a merged identifier. The project's lesson: when a step changes a count, check the count on both sides of the step.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "then checks that the loss is fully explained by pairs that involved a merged identifier". This is true only in part. The check after the merge cannot fail. It stops the script only if more positive pairs disappeared than the number of pairs that sat on one of the 22 alternate disease identifiers, and a pair can only disappear if it sat on one. It prints neither number and does not look at the negatives at all. For the stored data the claim it was meant to prove is nonetheless true: 26 positive pairs sat on an alternate identifier and 26 were merged away, and the negatives stay at 1,425. Register row: [R-A7-05](../reconciliation/register/A7.md#r-a7-05).

<!-- register-addition:end -->

## 5. The reachability ceiling

**The problem.** Removing 79,949 edges leaves some drugs with no route to any disease. A system that works by following edges can never propose such a drug, whatever its quality.

**How it is measured.** The graph is divided into islands (connected components, ignoring edge direction). A drug can reach some disease if and only if its island contains at least one disease. This is exact and takes seconds. An earlier attempt searched for a path drug by drug, ran past five minutes and was abandoned.

**What was found** ([a8_reachability.json](../../data/holdout/a8_reachability.json) and `a8_unreachable_drugs.parquet`):

| Group | Stranded drugs |
|---|---|
| All 16,766 drugs in the graph | 6,801 |
| of which have no edges left at all | 4,333 |
| of which still have edges, but on an island with no disease | 2,468 |
| The 1,700 candidate drugs | 135 (86 with no edges, 49 on a disease-free island) |
| Answer drugs in the random exam | 20 of 480 |
| Answer drugs in the drug_cold exam | 16 of 318 |
| Answer drugs in the disease_cold exam | 23 of 466 |

The per-exam figures count distinct drugs. One stranded drug can be the answer to several questions, so the affected pairs are 22, 32 and 28.

**Two lists, two opposite treatments.**

- **Candidate list: stranded drugs are dropped.** They can never be supported by evidence, so keeping them only adds noise. The list used from here on is [candidate_whitelist_reachable.csv](../../data/holdout/candidate_whitelist_reachable.csv), with **1,565 drugs**.
- **Exam: stranded answers are kept.** Deleting questions after discovering they cannot be answered would make the score look better than it is. They become Stratum C and set the ceiling: in the disease-cold exam the best possible recall is 96.4%.

The headline exam carries the largest number of stranded answer drugs (23).

**Two cautions.** "No edges left" undercounts: an earlier quick check found 86 candidate drugs and 13 disease-cold answer drugs with no edges, but the island method found 135 and 23, because a drug can keep edges and still be cut off from every disease. And the ceiling is generous. "Reachable" means a path of any length to any disease. The search in Module 7 walks two hops to the one disease being asked about, so what it can actually find is far less than this ceiling suggests.

## 6. Inference exclusions

Stage A7 also writes three lists of things a deployed system should never present as a new discovery:

| List | Rows | What it is |
|---|---|---|
| Known treatments, minus the holdout | 56,809 pairs | The treatment edges that were removed from the graph. The exam's own answers are left off the list, because forbidding them would force the score to zero. |
| OBA identifiers | 10,997 | Entries filed as diseases that are measurable traits, not diseases (Module 3). |
| Off-main-graph drugs | 982 | Drugs outside the main connected body of the original graph (Module 3). |

Two facts about these lists are in the discrepancy section: nothing reads them, and the first one is correct for only one of the three exams.

## How the code does it

- **Removal.** The seven combinations are listed at [a7_leakage_holdout.py:74-82](../../scripts/a7_leakage_holdout.py#L74-L82); the match and its three checks are at [lines 113–136](../../scripts/a7_leakage_holdout.py#L113-L136). The expected counts (79,949; 70,380; 3,969; 1,700) are constants typed into the script at [lines 83–86](../../scripts/a7_leakage_holdout.py#L83-L86).
- **The before-and-after check on 3,969.** [Lines 199–222](../../scripts/a7_leakage_holdout.py#L199-L222).
- **Splits.** [Lines 245–266](../../scripts/a7_leakage_holdout.py#L245-L266); the headline copy and the exclusion lists follow at [lines 273–312](../../scripts/a7_leakage_holdout.py#L273-L312).
- **A7 checks.** [a7_verify.py](../../scripts/a7_verify.py) runs ten checks. Those about the holdout itself (unique keys, merged disease IDs, no overlap between positives and negatives, no overlap with the exclusion list) read only the top-level files, that is, only the disease-cold exam.
- **Edge list for the comparison model.** [a8_emit_kge.py](../../scripts/a8_emit_kge.py#L53-L71) re-applies the removal and stops unless exactly 21,733,867 edges and 50 edge types remain. It then drops 5,761 edges that join a node to itself, writing 21,728,106 rows.
- **Islands.** The query is at [a8_reachability.py:54-63](../../scripts/a8_reachability.py#L54-L63). It needs the running database with its graph-algorithms plugin, so it cannot be re-run here. One safety check is a hard stop (every edgeless drug must be in the stranded set); the other only prints a warning.
- **Strata.** The circular set is built at [d3_evaluate_kge.py:77-91](../../scripts/d3_evaluate_kge.py#L77-L91) and applied at [d4_harness.py:127-131](../../scripts/d4_harness.py#L127-L131).

## Files to read, in order

1. [a7_leakage_holdout.py](../../scripts/a7_leakage_holdout.py): the list of seven, the before-and-after check, the splits.
2. [a7_decisions.json](../../data/holdout/a7_decisions.json): the judgement calls in the project's own words.
3. [a5_circularity.json](../../data/manifest/a5_circularity.json): a short file holding the most important measurement in the project.
4. [a8_reachability.py](../../scripts/a8_reachability.py) and [a8_reachability.json](../../data/holdout/a8_reachability.json).
5. [data/holdout/splits/](../../data/holdout/splits/) and [candidate_whitelist_reachable.csv](../../data/holdout/candidate_whitelist_reachable.csv).

## Discrepancies and traps

- ⚠ **The stranded-drug counts are often quoted in the wrong order (erratum ED3, still open).** The measured values are random 20, drug_cold 16, disease_cold 23. The [Phase A STATUS](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) writes "23/16/20 per split" without labels in four places (decision D35, section 7 items 3 and 4, and the A8 changelog entry). That order matches its own section 4 table (disease_cold, drug_cold, random) but not the usual order (random first), and, according to the Phase D STATUS, a how-to document (not in the repository) attached the usual labels to it. The unlabelled triple also survives in comments at [d1_assemble_kge_data.py:19](../../scripts/d1_assemble_kge_data.py#L19) and [check_a8_reachability.py:3](../../scripts/check_a8_reachability.py#L3). The same STATUS rows call these "holdout positives"; they are drugs. Checked against `a8_reachability.json`.
- ⚠ **Drugs and pairs are different counts (erratum ED8).** 20/16/23 are drugs; 22/32/28 are pairs. Checked in `artifacts/d4_harness/`.
- 🔴 **Nothing reads the three exclusion lists.** No script except the one that writes them and `a7_verify.py` mentions `inference_exclusions/` (searched across `scripts/`), and the retrieval, agent and serving scripts contain no other filter for known treatments. Nothing stops the deployed system presenting a known treatment as new.
- 🔴 **The known-treatments list is valid for the disease-cold exam only.** It subtracts just the headline holdout ([line 277](../../scripts/a7_leakage_holdout.py#L277)). 574 of the 732 random-exam positives and 698 of the 916 drug-cold positives are still on it, so applying it to those exams would forbid most of their correct answers. The check that guards against this reads only the disease-cold files.
- 🔴 **Check G3 in [a8_verify.py](../../scripts/a8_verify.py#L19) can never fail.** It looks for relation names starting `DRG_DIS__` (underscore), but the file it checks spells them `DRG-DIS__` (hyphen). Removal is really enforced by the two counts in `a8_emit_kge.py` and by an assertion at [d1_assemble_kge_data.py:64](../../scripts/d1_assemble_kge_data.py#L64). This is M12 register item C4, still true.
- 🔴 **"Stratum A pairs share no disease gene by definition" is an interpretation, not something the code checks.** See section 3. The zero in the retrieval report rests on 13 pairs across three exams.
- 🔴 **Two Stratum A counts, 38/24/31 and 38/26/33.** See section 3 for the cause. `b7_stratumA.py` also has the disease-cold file name typed in, so it reports one exam per edit. This is M12 register item B5.
- 🔴 **`holdout_positives_unscoreable_drugs.csv` has 15 rows, not 13.** It lists 15 pairs covering 13 drugs. The Phase A STATUS and a comment at [a8_reachability.py:42](../../scripts/a8_reachability.py#L42) say "13 rows", and the script that writes it prints the drug count as the row count ([a8_edgeless_check.py:55-60](../../scripts/a8_edgeless_check.py#L55-L60)).
- 🔴 **"1,565" in the README has no unit.** [README.md](../../README.md) line 126 says "reachable whitelist (1,565)". It is 1,565 drugs (1,700 minus 135). This is half of M12 register item B4; the README does not say "diseases", it just does not say.
- 🔴 **The abandoned path-search script is still in the tree.** [a8_reachability_check.sh](../../scripts/a8_reachability_check.sh) is the drug-by-drug search that ran past five minutes. Use `a8_reachability.py`.
- 🔴 **Not re-runnable from the repository alone.** The A7 and A8 scripts read `data/canon/`, which is excluded from version control, and `a8_reachability.py` needs the live database. The exclusion is deliberate: the project's author confirms (2026-11-14) that the cleaned graph was too bulky to store on the remote Git host. To re-run these stages, rebuild `data/canon/` with stages A1 and A2 first.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "To re-run these stages, rebuild `data/canon/` with stages A1 and A2 first.". This is true only in part. Stages A1 and A2 are not enough. Stage A4 (a4_candidate_universe.py) must also be re-run, because it writes the candidate list data/canon/candidate_whitelist.parquet (1,700 drugs), which the A7 script, the edgeless check and the reachability script all read. And re-running A7 is not harmless: it overwrites the stored exam files, and the random exam would come back with mostly different pairs (see the note in section 4), so the published random-exam results could no longer be reproduced. Keep a copy of data/holdout/ first. Register rows: [R-A7-16](../reconciliation/register/A7.md#r-a7-16), [R-A8-10](../reconciliation/register/A8.md#r-a8-10), [R-A7-01](../reconciliation/register/A7.md#r-a7-01).

<!-- register-addition:end -->

## Where this is recorded

Decisions are in section 3 and errata in section 6 of each STATUS document; failures are in section 8.

| Statement | ID | Document |
|---|---|---|
| The whole drug–disease label is leakage | E3 | [Phase A STATUS](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| Drug–phenotype clinical relations removed in full | D29 | Phase A STATUS |
| Holdout keyed on graph node IDs; disease merge applied first | D30, D31 | Phase A STATUS |
| Three splits, seed, 20%, date-based split dropped | D32 | Phase A STATUS |
| The three exclusion lists | D19, D33 | Phase A STATUS |
| 3,969 before the merge, 3,943 after | D34, E26, A7-1 | Phase A STATUS |
| Drop stranded candidates, keep stranded answers | D35 | Phase A STATUS |
| "Edgeless" undercounts; path search abandoned | E27, E29, A8-1 | Phase A STATUS |
| 94.5% circularity | section 4 | Phase A STATUS |
| Stratum A is primary; strata built from the stranded-drug file | D-D12, D-D13 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| Order of 20/16/23; drugs versus pairs | ED3, ED8 | Phase D STATUS |
| Retrieval report's Stratum A counts | section 4 | [Phase B STATUS](../status/RETRACERX_PHASE_B_STATUS_COMPLETED.md) |

<!-- register-addition:start -->

## Corrections and additions from the reconciled register (added 4 December 2026)

This section was added after the module was written. Nothing above it has been removed or reworded. Where a statement above needed a correction, a note beginning "Correction added" stands directly below the paragraph, list or table that holds it. The source is the reconciled register in [docs/reconciliation/](../reconciliation/REGISTER.md): a list of 397 checked points, made by comparing the records of the chats in which the project was built with the code, the stored files and this walkthrough. Each point has an identifier such as R-A7-01, which links to the full entry and its evidence.

### Statements in this module that are corrected

| Where | The module says | What is right | Register row |
|---|---|---|---|
| Section 4 | "re-running gives identical exams" | Re-running stage A7 with the same seed gives the same drug_cold and disease_cold exams (the same pairs, in a different row order, so the file fingerprints differ). It does not give the same random exam: that exam keeps rows by their position in a table whose row order changes from run to run, so a re-run holds 732 positives and 319 negatives again but mostly different pairs (about 130 to 150 of the 732 positives are shared). The stored files under data/holdout/splits/ are the only copy of the random exam. | [R-A7-01](../reconciliation/register/A7.md#r-a7-01) |
| "The short version" | "so only about 217 questions test anything new" | The 94.5% and the 217 were measured on the whole pool of 3,969 known treatments (positives), before any exam was cut from it and before duplicated disease identifiers were merged; after the merge the figure is 216. They are not counts of exam questions. Each exam is about a fifth of the pool, so the questions that were not already a treatment edge in the graph (Stratum A, section 3) number 38 in the random exam, 24 in the drug-cold exam and 31 in the disease-cold exam. | [R-A8-23](../reconciliation/register/A8.md#r-a8-23), [R-A5-05](../reconciliation/register/A5.md#r-a5-05) |
| "Words used in this module" | "The same seed gives the same "random" choices every time." | A seed fixes the sequence of random numbers, and nothing else. The choices repeat only if the items being chosen from arrive in the same order each time. Stage A7 picks the random exam by row position in a table whose row order is not fixed (it changes from one run to the next), so the same seed, 20260727, picks different pairs on each run. The two cold exams sort their drugs or diseases before drawing, so for them the same seed does give the same choice. | [R-A7-01](../reconciliation/register/A7.md#r-a7-01) |
| Section 2 | "stage A5 took the 3,969 positives whose drug and disease both exist in the graph" | The 3,969 are the positives whose drug and disease stage A5 managed to match to a graph node, which is fewer than those that exist in the graph. Of the 476 answer-key drugs A5 left unmatched, 422 have a graph node whose identifier is the text DRUGBANK: followed by the drug's DrugBank number, a form A5 never tries. Those 422 drugs carry 517 further positive pairs (and 227 negative pairs) whose disease was matched. These pairs are in no exam and are not part of the 94.5% measurement. | [R-A5-14](../reconciliation/register/A5.md#r-a5-14) |
| Section 4 | "then checks that the loss is fully explained by pairs that involved a merged identifier" | The check after the merge cannot fail. It stops the script only if more positive pairs disappeared than the number of pairs that sat on one of the 22 alternate disease identifiers, and a pair can only disappear if it sat on one. It prints neither number and does not look at the negatives at all. For the stored data the claim it was meant to prove is nonetheless true: 26 positive pairs sat on an alternate identifier and 26 were merged away, and the negatives stay at 1,425. | [R-A7-05](../reconciliation/register/A7.md#r-a7-05) |
| "Discrepancies and traps" | "To re-run these stages, rebuild `data/canon/` with stages A1 and A2 first." | Stages A1 and A2 are not enough. Stage A4 (a4_candidate_universe.py) must also be re-run, because it writes the candidate list data/canon/candidate_whitelist.parquet (1,700 drugs), which the A7 script, the edgeless check and the reachability script all read. And re-running A7 is not harmless: it overwrites the stored exam files, and the random exam would come back with mostly different pairs (see the note in section 4), so the published random-exam results could no longer be reproduced. Keep a copy of data/holdout/ first. | [R-A7-16](../reconciliation/register/A7.md#r-a7-16), [R-A8-10](../reconciliation/register/A8.md#r-a8-10), [R-A7-01](../reconciliation/register/A7.md#r-a7-01) |
| Section 4 | "Every output file's sha256 fingerprint is written to" | The record file MANIFEST.json holds fingerprints for the 16 files stage A7 itself wrote, and all 16 still match. Four files added to data/holdout/ later are in no record file: the three reachability outputs of stage A8 (a8_reachability.json, a8_unreachable_drugs.parquet and the 1,565-drug candidate list candidate_whitelist_reachable.csv) and holdout_positives_unscoreable_drugs.csv from the edgeless check. A change to any of these four cannot be detected from a stored fingerprint. No script compares fingerprints; the A7 check script only tests that the entries exist. | [R-A7-10](../reconciliation/register/A7.md#r-a7-10), [R-A8-06](../reconciliation/register/A8.md#r-a8-06) |

### Points this module did not have

Each line is the title of a register entry that is still open, which means the problem is still in the repository or could not be ruled out without running the project. Three marks say where the point was first written down: ⚠ in the project's own STATUS documents; 💬 in the chat records; 🔴 nowhere, it was found while the register was being built. "Stops or misleads a re-run" means that someone rebuilding the project from a fresh copy would be halted, or would get a different result without being told.

**Belongs with section 2, "Circularity: most exam questions were already written in the textbook"**

- 🔴 422 repoDB drugs whose graph node is named by its DrugBank number are never matched to the graph. *Fixing it would change a reported figure.* ([R-A5-14](../reconciliation/register/A5.md#r-a5-14))

**Belongs with section 4, "The frozen holdout: three exams from one pool"**

- 💬 A re-run with the same seed gives a different random split, with the same row counts. *Stops or misleads a re-run.* *Fixing it would change a reported figure.* ([R-A7-01](../reconciliation/register/A7.md#r-a7-01))
- 💬 The check behind "fully attributable to the 21 codes" can never fail and skips the negatives. ([R-A7-05](../reconciliation/register/A7.md#r-a7-05))
- 💬 The disease merge is recorded as by disease code but is done by node; a leftover table is unused. ([R-A7-06](../reconciliation/register/A7.md#r-a7-06))
- 🔴 Two checksums tied to the holdout manifest cannot match later even when nothing is wrong. ([R-A7-09](../reconciliation/register/A7.md#r-a7-09))
- 💬 Files added to the holdout folder after A7 are not covered by its manifest. ([R-A7-10](../reconciliation/register/A7.md#r-a7-10))

**Belongs with section 5, "The reachability ceiling"**

- 💬 The three files that say which drugs can reach a disease have no fingerprint in any record file. ([R-A8-06](../reconciliation/register/A8.md#r-a8-06))
- 💬 Three statements about the reachability result in the status document rest on no measurement. ([R-A8-21](../reconciliation/register/A8.md#r-a8-21))

**Belongs with no single section**

- 💬 The status document gives no order of commands for this step, and its next-steps section still treats it as not done. *Stops or misleads a re-run.* ([R-A8-18](../reconciliation/register/A8.md#r-a8-18))
- 💬 The comparison said to rule out a split by date was never shown run, and no script performs it. ([R-A1-12](../reconciliation/register/A1.md#r-a1-12))
- 💬 The A7 how-to and how-to v2 named by the status document are not in the repository. ([R-A7-22](../reconciliation/register/A7.md#r-a7-22))
- 💬 The calls behind two library warnings are unchanged; the status note blames a different call. ([R-A7-23](../reconciliation/register/A7.md#r-a7-23))
- 💬 The status document says the step's own guide was corrected; the guide was never corrected and is not in the repository. ([R-A8-08](../reconciliation/register/A8.md#r-a8-08))
- ⚠ The reachability run prints a deprecation notice from the add-on that is not an error. ([R-A8-24](../reconciliation/register/A8.md#r-a8-24))

<!-- register-addition:end -->

---
*Re-checked on 2026-11-14 against commit `57edc92`, the files under `data/` and `artifacts/`, and the four STATUS documents in `docs/status/`.*

*Next: [M5 · The database, physically](M05-database-physically.md) — how the graph is stored, how edge types are named, and the hyphen-versus-underscore spelling that caused the G3 problem above.*
