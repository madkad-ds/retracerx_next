# ReTraceRx — Conversation record: A7 (leakage control and frozen holdout, with A3 Step 5) — Part 2 of 5: decisions, problems and corrections, open items

Continues `RETRACERX_CHATDOC_A7_Leakage_Holdout_1_RECORD.md` (§0–§6). The rules this record
follows, the evidence tags and the jargon are set out at the top and in §0 of Part 1. In brief:
**[V]** = visible in the chat transcript · **[I]** = the documenter's own inference or observation ·
**[U]** = not recoverable from the transcript. *App.* references point into Part 4 (A, C, D) and
Part 5 (E).

This part is the chat as it stood. Information from later project documents appears only where it
is headed "later status". The re-run recipe (§10), the enhancement list (§11) and the
reconciliation against other documents (§12) are in Part 3.

---

## 7. Decisions

"Later status" is taken from the project docs `RETRACERX_PHASE_A_STATUS_COMPLETED.md` ("status doc",
as of the end of A8), the Phase B, C and D status documents and
`ReTraceRx_PhaseA_Data_Foundations_HowTo_v2.md` ("how-to v2"), not from this chat. D29–D35 are the
numbers the chat itself gave these decisions when it wrote them into the status document at turns
21 and 29 (text in App. A3).

### 7.1 Frozen decisions

| ID | decision | rationale | alternatives rejected | decided by | later status |
|---|---|---|---|---|---|
| D29 | **Contraindication policy: the whole `DRG-DIS` label is removed, and `DRG-PHE` is removed in full** — all three of its relations, not only edges on held-out pairs. | `DRG-DIS`: "E3 governs". `DRG-PHE`: held-out-only "can only be scoped by *drug* — PHE≠DIS, so it does nothing for the disease-cold headline", and it "leaves the type alive, requiring a coordinated relaxation of `a3_emit_csvs.py:load_removed()` + the A3 gate". "Full removal is the conservative choice and keeps A3 Step 5 turnkey (50 types)." | Option B: keep the `DRG-PHE` contraindication edges except those on held-out drugs (8,279 edges at stake). | **The user**, turn 4, after asking for the pros and cons (turn 2) and receiving the assistant's recommendation of A (turn 3). The script had been written with A at turn 1. | Stands. The ablation is still listed as deferred. |
| D30 | **The holdout is keyed on (`okg_drug_id`, `okg_disease_id`)**, with InChIKey and DrugBank ID as annotations. | "E15 (repoDB reaches OKG via DrugBank), E18 (69 InChIKey collisions), 984 keyless Broad compounds. Node IDs are globally unique and 1:1." | Keying on (InChIKey, disease), as the first how-to had it. | A recommendation already in the status document; adopted by the assistant at turn 1. | Stands. |
| D31 | **The disease collapse of A6 is applied before the holdout is keyed.** | "The 21 two-node CUIs are un-collapsed in `repodb_resolved.parquet`; keying first double-counts." | — | The A5 and A6 chats' contract; implemented at turn 1, reworked at turn 7. | Stands. Phase D does the same for the edges it reconstructs (D-D3). |
| D32 | **Splits: disease-cold is the headline; drug-cold and random are also written; seed 20260727, test fraction 0.20; no temporal split.** | Release 2.0 "is a property-only refresh (DRG-DIS/INDICATION identical across releases) → temporal anti-join returns zero." "Seed frozen — never regenerate." | A temporal split (ruled out earlier). | Assistant, turn 1, following how-to v2. | Stands. Phase D confirms 732 and 784 held-out positives against its own data and uses the same seed for its resampling. |
| D33 | **Three inference exclusions**: known indications minus the holdout; OBA nodes by the ID string; LCC-excluded drugs by A3's file. | "Excluding the holdout too zeroes recall (D19)"; "`id_prefix <> 'OBA'` silently drops 40% of the graph (E19)"; "the 982 have degree 1–63, not 0 (E16)." | Excluding all known indications; filtering by `id_prefix`; filtering by degree. | Earlier rulings; implemented at turn 1. | Stands. E27 (this chat) notes it does not cover the 4,333 newly edgeless drugs. |
| D34 | **The evaluable set is the one after the collapse (3,943)**; the script first reproduces A5's 3,969 before the collapse "to prove the join", then collapses. | "A5's 3,969 was measured pre-collapse. Gating on 3,969 *after* the collapse would be prose-treated-as-measurement (see A7-1)". | Relaxing or removing the check. | Assistant, turn 7, after the first run stopped. | Stands. |
| D35 | **Drugs with no path to any disease node in the filtered graph are to be excluded from the whitelist before evaluation**; held-out positives on such drugs are "unavoidable misses → report as a coverage boundary". "Count TBD at A8". "Approach: **GDS WCC**". | Leaving such a drug in "only inflates the denominator and **artificially depresses recall**". | Keeping them and reporting the reduction (offered at turn 19 as equally acceptable). | **The user**, turn 28 ("to exclude from whitelist unreachable to not artificially decrease recall"). | Resolved at A8: 135 of the 1,700 are unreachable and dropped, leaving 1,565; unreachable holdout positives are kept and reported (23, 16 and 20 drugs in the three splits). |

### 7.2 Design choices recorded in the scripts or the replies

| choice | rationale | turn |
|---|---|---|
| `endpoint_key` is copied from the edge table and its separator is asserted | "A rebuilt key with the wrong separator matches nothing and the downstream anti-join removes **zero** edges silently." | 1 |
| Column names are looked up among alternatives (`pick()`) | "so minor column-name drift FATALs loudly instead of silently". This is also where `okg_dis_id` becomes `okg_disease_id`. | 1 |
| The bundle's `holdout_positives.csv` and `holdout_negatives.csv` are the disease-cold split | It is "the headline". | 1 |
| Cold-split negatives are the negatives on the same held-out drugs or diseases | "so AUROC/AUPRC … are honest." | 1 |
| Known indications are the graph's own `DRG-DIS` indication edges, with the disease collapsed | D19. | 1 |
| The manifest carries `dataset_version` and `graph_variant` and the checksums of earlier manifests | "the DOI does NOT identify the data (A1)". | 1 |
| Both evaluable counts, and the number merged, are written to `a7_decisions.json` | "so a future reader doesn't re-chase this as drift." | 7 |
| The Polars warning and the `map_elements` warning are left alone | "Leave it until the Polars bump." "Optional — don't re-verify a passing gate just to quiet a style hint". | 7, 11 |
| The seven `01N51` notifications are left visible | "they're a visible audit trail that the types are gone." | 15 |
| The edgeless check rebuilds the filtered edge set itself | "Self-contained, no dependency on whether A3 persisted the list." | 17 |
| The reachability query traverses edges in both directions | "The 13 undirected labels are stored one-way … so a directed pattern would silently miss half of them". | 23 |
| Reachability is to be measured with connected components, not per-drug path search | It "ran >5 min at K=4 and was killed (A8-1)." | 27, 29 |
| "A6 completion" in the user's request is read as A7 completion | "If you truly wanted it frozen at A6, say so and I'll revert." | 21 |
| The status document's 3,969 rows are re-labelled, not replaced | "kept 3,969 explicitly tagged as the pre-collapse figure." | 21 |

### 7.3 Hand-offs and contracts created for later steps

C1–C5 are the block "A8 open items [new]" of the status document (App. A5).

| ID | for | content | status at end of chat | later status |
|---|---|---|---|---|
| C1 | A8 | Decide and record how undirected edges are given to the embedding library: both directions or one. "**13** undirected labels (E1, not 12)". Expect 21,733,867 triples; anti-join on `endpoint_key`. | Open. | One direction on disk; inverses added inside the library (D-A8-2). 21,733,867 filtered edges reproduced. |
| C2 | A8 | Decide whether the 5,761 self-loops are kept. | Open. | Dropped from the triples (D-A8-3): 21,728,106 emitted. |
| C3 | A8 / evaluation | Measure reachability to a disease with GDS/WCC; exclude unreachable drugs from the whitelist (D35); "freeze the excluded-drug id list (⊇ the 86 edgeless) in the eval bundle". | Open; D35 "pending measure". | Done at A8 with GDS 2.13.11: 6,801 drugs unreachable graph-wide, 2,468 of them not edgeless; whitelist 135 of 1,700. |
| C4 | evaluation | The 13 unavoidable misses are for the disease-cold holdout only; repeat for the other splits. | Open. | 23 of 466, 16 of 318 and 20 of 480 drugs unreachable (disease-cold, drug-cold, random). |
| C5 | evaluation | "whitelist hygiene": drop the edgeless drugs or keep and report. | Open (and overtaken by D35 at turn 29). | Dropped; `candidate_whitelist_reachable.csv`, 1,565 rows. |
| C6 | the next iteration | A contraindication ablation: "**Vary only `DRG-PHE/CONTRAINDICATION`**", same holdout, seed and negatives; read it "mainly on the agent, and on drug-cold/random". | Deferred by the user (turn 4). | Still deferred. |
| C7 | Phase D, evaluation | The frozen bundle; "Never regenerate the split"; negatives per split; the circularity caveat written into `a7_decisions.json`. | Delivered. | Used by Phases B, C and D. Phase D takes the per-split holdout negatives as its negative set (D-D18). |
| C8 | write-up | Report 86 / 13 "as coverage boundaries"; negatives 1,425; the 3,969 as a pre-collapse denominator. | Stated. | The edgeless figures are superseded by the reachability figures (E29). |

---

## 8. Problems and corrections

### 8.1 Failures (in order)

The IDs are the ones the chat wrote into the status document; two problems got none.

| ID | turn | what | surfaced as | fix | cost |
|---|---|---|---|---|---|
| A7-1 | 6 | The script collapsed the disease nodes and then compared the number of evaluable positives with A5's 3,969, which had been measured without the collapse. | A stop: "evaluable positives = 3,943, expected 3,969 (A5)" (App. C1) | The check is moved before the collapse; the reduced count is reported (turn 7). E26, D34. | One failed run. `removed_edge_ids.csv` had already been written. |
| — | 24 | The reachability script staged two CSV files in the database's import folder; the database could not load them. | "Cannot load from URL 'file:///reach_wl.csv'" (App. C6) | Three commands to run by hand (App. D1); the script's staging step extended (turn 25). The cause given — folder permissions after `chown` — was not confirmed by any output. | One failed run. |
| A8-1 | 26–27 | The bounded path query, one search per drug at up to 4 hops, did not finish. | No output after "at least" five minutes | "Yes — kill it." Deferred to A8 with GDS/WCC (turns 27–29). | No result in this chat. |
| — | 21 | One replacement in the status document did not match. | (tool output not stored; the reply moves on to locate the block) | Redone in two parts. | None. See §8.4. |

The chat's own summary of A7-1 (turn 21, in the status document): "3,969-vs-3,943 is the same
family, but the lesson is about **gate order under a transform**: a number measured *before* a
collapse must not gate the quantity *after* it."

### 8.2 The 3,943-against-3,969 stop, step by step

| step | turn | what happened |
|---|---|---|
| 1 | 1 | The script applies the collapse to the resolved table, builds the pairs, and requires exactly 3,969 positives. The how-to says: "Expect exactly 3,969 evaluable positives". |
| 2 | 6 | First run. The leakage step passes; the positives come to 3,943; the script stops. |
| 3 | 7 | "The FATAL is correct behavior — the gate caught a mismatch — but the mismatch is my gate being wrong, not your data." A5's figure is pre-collapse; "**3,943 = 3,969 − 26 duplicate pairs removed**". The block is rewritten: count before the collapse and require 3,969; collapse; report the reduced count; check that the reduction does not exceed the pairs on alternate nodes. The how-to passage is replaced. (App. E3) |
| 4 | 8 | Second run: "pre-collapse positives 3,969 (reproduces A5)", "post-collapse positives 3,943 (-26 duplicate pairs merged)". The run completes. |
| 5 | 9, 11 | "the script confirmed the reduction is fully attributable to the 21 collapsed CUIs." The reply asks for both numbers to be recorded, "or it'll read as drift later". |
| 6 | 21 | E26, D34 and A7-1 are written; the two 3,969 rows of the status document are marked pre-collapse. |

What this sequence did and did not establish is in §8.5 #1–#3.

### 8.3 Statements the chat itself corrected

| said at | statement | corrected at | correction |
|---|---|---|---|
| 1 | "**[V] Expect exactly 3,969 evaluable positives**" after the collapse (how-to; script) | 7 | 3,969 before, 3,943 after. |
| 1 | The scripts "gate on the frozen counts rather than trusting them" | 7 | "I used a pre-collapse figure to gate a post-collapse quantity, which is the exact "prose-treated-as-measurement" failure mode". |
| 23 | The bounded query is tractable: "only the unreachable ones pay the full search, and they sit in small DIS-free islands"; "I'd expect the bounded count to land only slightly above 86 / 13." | 27 | "it's not short-circuiting the way I hoped: the `NULL` (unreachable) drugs are forcing full 4-hop undirected expansion through the dense hubs". No count was obtained. |
| 23 | The pure-Cypher bounded version is "the practical, mechanistically-meaningful answer" | 29 | "⚠️ **Do NOT use per-drug bounded `shortestPath((d)-[*1..K]-(:DIS))`**". |
| 19 | Dropping the edgeless drugs from the whitelist or keeping them: "either is fine as long as it's declared." | 28–29 | The user decides: exclude (D35). |
| 21 (first attempt) | The holdout is keyed on "`(okg_drug_id, okg_dis_id)`" | 21 | "`(okg_drug_id, okg_disease_id)`" in the calls that went through. |
| before the chat (status document) | Newly edgeless drugs after filtering: "**[U]**"; filtered edge count and types: "derived" | 12–21 | 4,333 measured; 21,733,867 and 50 "confirmed". |

### 8.4 Small operational confusions

| turn | what happened | resolution |
|---|---|---|
| 14 | The user's message is empty in the transcript. | The reply treats it as the import's output and reports its figures (§6.6). |
| 20 | The user asks to extend the status document "to A6 completion". | The reply notes the document is already there, extends it through A7, and offers to revert. No objection follows. |
| 21 | One replacement, meant to rewrite the A5 → A7 contract and add the A8 items in one go, did not match. The reply: "The match likely tripped on a curly-vs-straight apostrophe." | Redone in two smaller calls. The text of the failed call differs from the working one in a column name (§8.5 #18). |
| 25–26 | Two remedies were offered for the file-access failure: commands to run by hand, and the re-delivered script. | Which was used is not shown; the next message says the script "has been running". Whether it was then stopped is not stated either. |
| 16–19 | The check is named `a8_edgeless_check.py` and called an "A8 pre-flight", but it is written and run here, and the status document lists it in the "A7 run order". | — |
| 11, 19, 27 | Offers and suggestions not taken up in this chat: silencing the `map_elements` warning (11); repeating the edgeless check for the other two splits (19); trying a bound of 2 hops (27). | The second was done at A8, by another method (§7.3 C4). |
| 1, 21 | The assistant's files were written under `/home/claude/` in its sandbox; the status document was delivered as `RETRACERX_PHASE_A_STATUS(3)_updated_to_A7.md`. | — |

### 8.5 The documenter's observations **[I]**

Things noticed while documenting; none is stated in the chat.

| # | observation | basis |
|---|---|---|
| 1 | **The stop was a correct count meeting a stale constant.** The replies say the gate "stopped before writing a holdout built on double-counted pairs". At the moment of the stop the pairs were already collapsed — 3,943 was the right number; nothing double-counted was about to be written. What was wrong was the typed 3,969. Also, at turn 7 "3,943 = 3,969 − 26" was arithmetic on A5's figure: this script first measured the pre-collapse count at the next run. | Turn-1 script text; App. C1, E3 |
| 2 | **The "fully attributable" check cannot fail.** It stops the script if more pairs were merged than there were pairs on alternate nodes. The pairs are distinct before the collapse and the collapse changes only pairs on alternate nodes, so the number merged can never exceed that number. The check is an inequality, the count it compares with is not printed, and the negatives get no such check. D31 ("Verified: … fully attributable to the 21 CUIs") and A7-1 ("asserts the −26 is fully attributable") rest on it. | Turn-7 edit; App. A3, A6 |
| 3 | **After turn 7 the collapse is by node, not by disease code.** D31 and `a7_decisions.json` describe it as "umls_cui → chosen node". The final script rewrites alternate *node IDs* to the chosen node; the code-to-node map is still built and no longer used. The result is the same for these data. | Script text, turns 1, 7 |
| 4 | **The typed numbers stayed typed.** 79,949, 70,380, 3,969 and 1,700 are constants in both scripts, under a reply that speaks of "gate on the file, never on a number copied from a sentence". `a7_decisions.json` writes `edges_removed`, `drg_dis_removed` and the circularity figures from those constants, not from the run; the "-26" in one of its notes is typed too. | Script text; App. A1 |
| 5 | **The random split may not be reproducible.** It marks rows by position in a table that comes out of a de-duplication step with no fixed row order. With the same seed a different row order gives a different holdout. The two cold splits draw on sorted lists of drugs or diseases and do not have this problem. "Seed frozen — never regenerate" (D32) therefore protects the random split only as long as the files are not rebuilt. | Script text |
| 6 | **The known-indication list subtracts the headline holdout only.** `known_indications_minus_holdout.csv` leaves out the disease-cold positives only. Held-out positives of the drug-cold and random splits that are graph indications remain on the exclusion list; used with those splits, the list would exclude the very pairs to be recovered — the effect D19 warns of. Gate G6 checks the headline holdout only. | Script text; App. A3 (D33) |
| 7 | **How the cold-split negatives arise.** Entities are drawn from the positives, so a negative is held out only if its drug (or disease) also has a positive pair. The disease-cold holdout has 208 negatives, 14.6% of the pool, against 19.9% of the positives. No rule fixes the ratio. | Script text; App. C2 |
| 8 | **What the gate does not look at.** The two evaluable counts; the sizes of the splits; the negatives (G5 and G8 test positives only); the drug-cold and random files; the counts of the exclusion lists. G9 passes if every *output* has a checksum; an earlier manifest that was not found is written with a note and does not fail it. | Script text; App. C3 |
| 9 | **The warning comes from `explode`, a fourth time.** In both scripts it is printed against a line calling `.explode(...)`. The replies (turns 7, 9, 11) tie it to the status document's note on `json_path_match` and to A4-5, and advise not to pin the argument. By the A4 conversation record's test, `empty_as_null=True` on the `explode` call removes it under Polars 1.42.1. | App. C1–C3, E3, E5; A4 record §8.5 #1 |
| 10 | **What the manifest inherits.** Six earlier manifests: the graph pin, A2, Broad, repoDB, A3 and A6's manifest. Not A4's or A5's, and not `a6_decisions.json`, which the A6 how-to had said "feeds A7's `MANIFEST.json`". Whether all six were found on the box is not shown. The file the edgeless check adds to the bundle folder is written after the manifest and is not in it. | Script text; A6 record §7.3 C3 |
| 11 | **13 is a count of drugs.** The edgeless check prints the number of edgeless *drugs* in front of the words "unavoidable-miss holdout rows"; the file holds every holdout row on those drugs, a number that was not printed. "13 drugs → 13 rows" (turn 19) and "**13 rows**" (status document) are not shown. Likewise 466 is distinct drugs, while recall is counted in pairs (784): "13/466 excluded as unreachable" mixes the two. | Script text; App. C5, E9 |
| 12 | **The import is known at second hand.** The message that carried its output is empty; every figure of §6.6's second half comes from the assistant's reply and its status edits. One of them, the peak of "549 MiB", is the same as the peak the A3 record gives for the full import (549.0 MiB). | Turns 14, 15, 21; A3 record §6 |
| 13 | **Two small slips in the replies about the import.** "784 disease-cold holdout-positive drugs" (turn 15): 784 is pairs; the drugs are 466. And the emit's own note, "distinct from A1's 982 edgeless drugs", is praised at turn 13 as labelled correctly, though E16 had established that those 982 are not edgeless. | App. C4, E6, E7 |
| 14 | **The count of known indications before the subtraction was never printed**, so "consistent" (turn 9) could not be checked in the chat. See §12.3 R8 for a later figure that fits. | App. C2, E4 |
| 15 | **The reachability script is unfinished business.** Its final form never completed a run; the 2-hop bound was not tried; the GDS part is only a printed note, though the header says it is "guarded by an availability check". The script is in neither the status document's script inventory nor its run order. Where the five minutes went ("×1,700", "the *reachable* drugs short-circuit fast") is the assistant's reading of a run that printed nothing; "exactly and in seconds" for WCC was a prediction. | Turns 23–29 |
| 16 | **Loose ends of the turn-29 edit.** The D35 row has four cells in a five-column table. The open item "whitelist hygiene" still offers "drop … or keep + report" beside D35's "exclude". The header and the changelog row were not extended, so the changelog does not mention D35 or A8-1. | App. A3, A5 |
| 17 | **The changelog row is dated 2026-07-27.** The chat was last updated on 2026-07-26 at 07:52 UTC, and the A6 row is dated 2026-07-26. No remark is made about the date. (The split seed is 20260727.) The run date that `a7_decisions.json` records was not pasted. | Turn 21 |
| 18 | **The replacement that missed.** Its text had the holdout keyed on (`okg_drug_id`, `okg_dis_id`); the document says `okg_disease_id`, and the calls that worked use that name. The cause was the column name, not an apostrophe. It is the same pair of names the A5 and A6 records flagged. | Turn 21 |
| 19 | **The how-to stops at the gate.** After its one correction at turn 7 it was not touched: it does not mention the 4,333, the edgeless check, the reachability question or D35, and its expected output for A3 Step 5 is the pre-run expectation. | Turns 1–29 |
| 20 | **Three threads from earlier records.** No A7 script reads `a6_drug_collapse.parquet`. The disease map's `n_nodes` and the number of alternate nodes are not shown here either. And the rename from `okg_dis_id` to `okg_disease_id` happens in `a7_leakage_holdout.py`, when the pairs are built. | Script text; A6 record §8.5 #19, #20, §11 #8 |

### 8.6 Errata and log numbering

Raised in this chat, with the numbers the status document keeps: decisions **D29–D35**; errata
**E26** (3,969 is pre-collapse) and **E27** (4,333 newly edgeless drugs), both OPEN; failure-log
entries **A7-1** and **A8-1**. The known-issues document was not updated in this chat.

---

## 9. Open and deferred items at the end of the chat

| # | item | state at end of chat | later status |
|---|---|---|---|
| 1 | Reachability of whitelist and holdout drugs to any disease node | Deferred to "A8 or later"; GDS/WCC | Measured at A8 (§7.3 C3, C4). |
| 2 | D35 — excluding unreachable drugs from the whitelist | "Count TBD at A8" | 135 dropped; 1,565 remain. |
| 3 | Orientation of undirected edges; self-loops | For A8 | Decided at A8 (§7.3 C1, C2). |
| 4 | The edgeless check for the drug-cold and random splits | Not run | Superseded by the per-split reachability figures. |
| 5 | The contraindication ablation | "for the next" iteration | Still deferred. |
| 6 | `a8_reachability_check.sh` | Never completed a run (§8.5 #15) | Not in the status doc's script inventory; a script `a8_reachability.py` is listed for A8. |
| 7 | The `explode` warning; the `map_elements` warning | Left | Unchanged. See §8.5 #9. |
| 8 | The A7 how-to | Not brought up to the end of the chat (§8.5 #19) | Listed in the status doc's document inventory; not among the project docs. |
| 9 | How-to v2's A7 section | Not touched | Heading still "⬜ pending"; still "DECISION REQUIRED — the CONTRAINDICATION question". |
| 10 | E26, E27 | OPEN | Still OPEN at the end of A8. |
| 11 | The random split's dependence on row order (§8.5 #5); the exclusion list's dependence on the headline split (§8.5 #6) | Not raised in the chat | Not raised in the documents read. |
| 12 | Commit and push | Not shown **[U]** | — |
