# ReTraceRx — Index to the conversation records — Part 6 of 7: enhancements — file 6A: the ideas by theme

**What this part is.** The consolidated list of everything the fifteen records of the `retracerx`
project note for a next round of work: ideas for improvement, limits that were found, and
questions nobody answered. There are 237 of them. This file sorts them into themes; file 6B gives
every one in full. Part 1 (`RETRACERX_CHATDOC_INDEX_1_START_HERE.md`) explains the project, the
records and the words used here.

**Part 6 is in two files.** Section numbers run through both.

| file | sections |
|---|---|
| `RETRACERX_CHATDOC_INDEX_6A_ENHANCEMENTS_BY_THEME.md` (this file) | §1 how to read this part · §2 the ideas by theme |
| `RETRACERX_CHATDOC_INDEX_6B_ENHANCEMENTS_BY_RECORD.md` | §3 every idea, record by record |

---

## 1. How to read this part

**Where the ideas come from.** Every record ends its account of a chat with a section
"Enhancement hooks" (§11). Some ideas were raised in the chat itself, by the assistant or by the
user. The others are the documenter's: things noticed while writing the record. File 6B shows
which is which.

**How an idea is cited.** By record and number: "B: 9" is idea 9 in the Phase B record's list,
"A3: H1" idea H1 of the A3 record. The full text of each is in file 6B, §3, under that record.

**Every one of the 237 ideas is in the tables below exactly once** (checked by script). The
sorting into themes, and the sentences that describe each theme, are this index's **[I]**; nothing
in them goes beyond what the cited ideas say.

**What this part does not do.** It does not rank the ideas by cost, and it does not say which
should be done. One ordering does come from the chats themselves and is given in §2.1.

**Open items and ideas overlap.** An idea here is often the remedy for an open item in Part 5.
Part 5 §2 names the open points that matter most; this part lists what could be done about them.

---

## 2. The ideas by theme

### 2.1 What the chats themselves put first

Three statements recur across the phases and set an order:

1. **Retrieval is the limit.** "grounding buys faithfulness, not recovery; the recovery ceiling is
   retrieval, and 2‑hop retrieval is the bottleneck" (the assistant, turn 75 of the Phase C chat).
   No system can rank a drug that the path search never returns. The user's choice for the next
   round: three-hop retrieval by another method (theme 1).
2. **The main test set is too small to show a difference.** 38, 31 and 24 pairs; one hit moves
   the share-in-first-ten by three to four points (themes 11 and 19).
3. **Expert scoring of the agent's explanations waits until retrieval is better.** The user:
   "Would make more sense to do this when the graphrag-agent is surfacing candidates better than
   chance." (theme 23).

### 2.2 Finding more of the true drugs

| # | theme | what the ideas say | ideas |
|---|---|---|---|
| 1 | **Retrieval beyond two hops** | Do the third hop by another method: path counts by matrix products, a search bounded at each level, or sub-graphs computed in advance. First find out what actually times out — the chat gave three explanations and tested none. A drug that is "reachable" may still be reachable only by long paths. Bring in evidence from outside the graph | B: 1, 3, 4 · C: 1 · E: 1 · A8: 8 · D: 6 |
| 2 | **Make the search itself cheaper and fairer** | Thin the 9.7 million disease–gene edges by their confidence; apply the candidate filter inside the search instead of cutting at 500 paths first; draw the list of over-connected nodes on the edge types the search actually uses | B: 2, 5, 11 |
| 3 | **Know why a drug was missed** | Three kinds of miss are not told apart: no path, a path beyond the cut, a path through a barred node. Record at retrieval time whether the true drug was fetched. Look at single missed pairs. Compare the diseases with empty retrieval by identifier | B: 6, 8 · D: 14 · C: 14 |
| 4 | **A larger pool, and an honest order for the rest** | Reason about more than 10 of 20 drugs. Order the drugs the agent never looked at by a score, not by the alphabet | C: 2, 3 |
| 5 | **Ranking of the retrieved drugs** | Weights per split, tuned on held-out data; a rarity term that knows the gene and not only the name of the relation | B: 9, 10 · C: 9 |
| 6 | **More mechanism in the graph** | Drug–gene edges are sparse (20,694 for 16,766 drugs); 4,333 drugs have nothing but "used for" edges. Load Broad's drug–target table as edges; retry the 66 unmatched target names; bring edge properties (evidence level, direction, sources) into the database; look at what the 2,468 connected-but-unreachable drugs hang on; reconnect the adverse-reaction island; decide about drugs without a name | A1: H10, H13 · A2: 7, 8 · A3: H1, H2, H3, H11 · A4: 1, 2 · A7: 12 · A8: 6, 18, 19 · A8x: 8, 11 |
| 7 | **Name-to-node matching** | The middle layer of the linker never fired and its thresholds were never tuned; a tie-break is missing; a disease that exists as two nodes is searched from one only | B: 12, 13, 14 · A6: 10 |
| 8 | **The evidence sentences the model reads** | Four relation phrases read backwards; triples are not oriented; gene names are long; two promised fields are not in the output. Structure pictures of drugs, and Broad's text on indication and mechanism, are in the data, unused | B: 15, 16 · A1: H17 · A4: 5 |

### 2.3 Which drugs may be proposed

| # | theme | what the ideas say | ideas |
|---|---|---|---|
| 9 | **The candidate list is narrow** | About 1,000 of 2,718 marketed Broad compounds are not candidates; drugs without a structure key (all biologics) are out by construction; later-phase compounds could be added by a setting; most true drugs of the main test set are not on the list. A second drug key may hide in an unattributed number. Broad's "Launched" and the graph's approval flag disagree for 345 drugs | A2: 4, 5 · A4: 3, 4, 6 · B: 7 · D: 5 |
| 10 | **Things on the list that are not medicines in the usual sense** | Metabolites and hormones come out on top. A drug-property model was planned to rank them down and never run | B: 17 · C: 10 · E: 13 |

### 2.4 The test

| # | theme | what the ideas say | ideas |
|---|---|---|---|
| 11 | **A larger test set that the graph does not already contain** | Only about 5% of the answer pairs are independent of the graph. They were never listed or looked at. A second, independent source of answers was dropped early (drugrepurposing.info: 888 links with literature). Test on the pairs where two systems differ | A1: H12 · A1x: H6 · A2: 9 · A5: 1, 2, 3 · A7: 11 · A8: 11 · D: 4 |
| 12 | **More of repoDB's diseases and drugs matched** | Half of repoDB's diseases and a fifth of its drugs find no node. About 106 diseases are present under another code and could be reached through links between codes; 637 are absent; other vocabularies sit on the nodes unused; the identifier tables are thin | A2: 2, 3, 6, 18 · A5: 4, 5 · A6: 13 |
| 13 | **Better negatives** | Every failed trial counts as a negative, whatever the reason for failure; trial phase and dates are dropped; the rule for pairs with mixed outcomes was adopted without looking at the 614 such pairs; negatives were never compared with the graph; their number per split is an accident of the draw | A2: 10 · A5: 6, 7, 8, 13 · A7: 9, 10 · D: 10 |
| 14 | **The splits** | Make the random split reproducible; one exclusion list per split; confirm by a run that a split by date is empty, or build one from a named earlier release | A7: 2, 3 · A1: H1, H5 |
| 15 | **One classification of test pairs, counted in pairs** | Phases B and D count the same stratum differently; ceilings were given in drugs where recall is counted in pairs | B: 24 · D: 18 · A7: 8 · A8: 7 · A8x: 7 |
| 16 | **The contraindication experiment** | 8,279 drug–phenotype contraindication edges were removed to be safe. Put them back, hold everything else fixed, and measure | A1: H11 · A7: 1 |
| 17 | **Nodes filed as diseases that are not diseases** | 10,997 trait nodes are excluded by a prefix; about 11 others remain in the disease table; a clean split of the node type was never made | A1: H9 · A2: 11 · A6: 11 |

### 2.5 The baselines and the statistics

| # | theme | what the ideas say | ideas |
|---|---|---|---|
| 18 | **A fairer embedding baseline** | Training stops on the wrong signal (mechanism edges, not "used for" edges); one untuned configuration was run; a baseline trained without any "used for" edge — the one that shares the agent's information — was never built; nothing records what was trained. Choices made for the training file were not examined: self-loops dropped unseen, the undirected labels never counted | D: 1, 2, 3, 12 · A8: 3, 5, 9, 10 · A8x: 12 |
| 19 | **Chance, intervals and tables that can be reproduced** | The chance floor is one shuffle that cannot be repeated; intervals move between runs on the same data; a system's result table is replaced by the next run; one erratum was "closed" by a run that could not test it; on the random split the baseline scores below chance and the documents say otherwise | D: 7, 8, 9, 11 · E: 17 · C: 13 |
| 20 | **Comparing like with like** | A score for systems that only produce an order, so that all can enter the same discrimination test; the baseline without the graph measured instead of written as a constant; the middle baseline (drugs without paths) brought back | D: 13 · C: 4, 8 |
| 21 | **The metric of record** | Decide it. Deferred three times | D: 16 |

### 2.6 The agent

| # | theme | what the ideas say | ideas |
|---|---|---|---|
| 22 | **Say what the faithfulness figures measure** | The 0.25 is the share of picks the model declines, not invented citations; calibration compares two outputs of one generation and needs an outside truth; the check of cited paths against the database looks at the same five diseases every run; a badge in the explorer uses the word abstention for something else; one decision of the status document rests on a check never made | C: 5, 6, 16, 17 · E: 12 |
| 23 | **Explanations and expert scoring** | Since turn 53 of the Phase C chat a pick carries path identifiers and a confidence, no text. The expert-scoring step is written, untested, and may reveal which system wrote an item | C: 7, 11 · E: 6 |
| 24 | **Trace a pick back to its question** | The log of model calls names neither disease, drug nor prompt; the explorer shows evidence fetched a second time, not what the agent read | C: 12 · E: 11 |
| 25 | **Measurements parked in Phase E** | Linker accuracy on labelled names; cited paths over retrieved paths; direction and sign of cited edges; throughput; latency; a run on made-up diseases expecting no answer; a longer context on the 48 GB card | E: 2, 3, 4, 8 |

### 2.7 Checks, tests and warnings

| # | theme | what the ideas say | ideas |
|---|---|---|---|
| 26 | **Checks that can fail, on values that are read and not typed** | Several checks in the scripts cannot fail, cover only a part, or compare against numbers typed into the code: the leakage check of A8, the attribution check of A7, the ratification line of A6, the tolerance of A5's gate, "D0 complete" in Phase D, the leak test of Phase E's healthcheck. The download's drift check looks at the version only | A1: H2, H3 · A1x: H3 · A2: 12 · A4: 9 · A5: 10, 11, 14 · A6: 5, 6, 7, 14, 15 · A7: 4, 5, 6 · A8: 1, 2 · D: 17 · E: 14 |
| 27 | **Test data** | No step has a test that runs automatically. Where a small fixture existed (A2) it was never shown run on the box. Branches that real data did not reach have never been exercised | A2: 16 · A4: 11 · A5: 16 · A6: 18 |
| 28 | **Warnings that can be silenced now** | One argument on each `explode` call; one deprecated field of a GDS call | A4: 10 · A5: 15 · A6: 17 · A7: 15 · A8: 16 · A8x: 13 |
| 29 | **Phase A questions that one query would settle** | Which two disease codes made 719; the six groups between 69 and 75; what the 49 flagged rows are; whether `description` is really empty; what the tie-breaks of the merge rules actually decide; which properties and identifiers exist beyond a sample. And three structural points: one merge rule in one place, a table that nothing reads, a rule that is only a sentence | A1: H6, H7 · A2: 1, 15 · A4: 7, 8 · A5: 9, 12 · A6: 1, 2, 3, 4, 8, 9, 12, 16 · A8: 15, 17 |

### 2.8 Rebuilding the project

| # | theme | what the ideas say | ideas |
|---|---|---|---|
| 30 | **Fix every version** | Python, packages, the database image, the add-on file, the language-model revision; fingerprints for the edge tables and the reachability files; manifests that cover the whole chain; source downloads as scripts, not pasted commands; keep the output of the database load | A0: H2, H3, H9 · A1: H15 · A2: 13, 14 · A3: H10 · A7: 13, 17 · A8: 4 · B: 23 |
| 31 | **The machine and the database container** | One set-up script; a restart policy; a staging folder to end the fight over file ownership; the container change as a script; one way to start the two services of Phase E instead of two descriptions; credentials for pushing; a cheaper machine for Phase A | A0: H1, H4, H5, H7, H8 · A3: H6, H7 · A8: 14 · E: 9 |
| 32 | **Files brought into line with what ran** | The hand edits on the box, the folder layout and the lock file of Phase C; a script for the paired summary; the two silent failure modes of Phase B's retrieval; the unfinished reachability script; stale text in A3's files; a stricter output schema, a cache, and the planned second version of the contract; query templates and an index that were discussed and not written | C: 15 · B: 18, 20, 21, 22 · A7: 14 · A3: H4, H5, H8, H9 · A1: H16 |
| 33 | **Outside the project** | File the issue with the graph's makers (27 wrong fingerprints; no way to ask for a version); a conflict between two licence statements of Broad | A1: H4, H14 · A2: 17 |

### 2.9 The documents

| # | theme | what the ideas say | ideas |
|---|---|---|---|
| 34 | **Guides and status documents that say what ran** | The step guides of A5 to A8 and how-to v2 describe something other than what ran. No status document has a run order for A8, for Phase B, or for D2 to D8; Phase E has no status document; the README has the order of phases only. The Phase D status document misses two closures | A5: 17 · A6: 19 · A7: 16 · A8: 12, 13 · A8x: 3, 9 · B: 19 · D: 15 · E: 18, 19 |
| 35 | **Names, numbers and versions of documents** | Three how-tos and four status-document files without version names; label series that restart in each phase; two ways of superseding a row; changelog dates set by judgment; one list of leakage edge types instead of several; four close integers (982, 984, 4,333, 135) to keep apart | A1x: H1, H2, H4 · A8x: 1, 2, 4, 5, 6, 10 |
| 36 | **The report** | Say that the baseline is below chance on the random split; give the right meaning of 94.5%, 217, 49%, 70,380 and of pool recall; a summary figure for the walkthrough | E: 15, 16, 20 |

### 2.10 The demonstration

| # | theme | what the ideas say | ideas |
|---|---|---|---|
| 37 | **The explorer** | Gene names instead of identifiers; draw a graph only when asked; a switch for the candidate mode, so that a picked disease shows what the picker saw | E: 5, 7, 10 |

### 2.11 Ideas a later chat took up

Listed for completeness; nothing remains to do.

| idea | what happened |
|---|---|
| A0: H6 — a fixed public address for the machine | Allocated later |
| A1: H8 — record the list of property fields when fixing the download | A2's source-policy file holds such a list |
| A1x: H5 — evidence tags in living documents | Adopted in the status documents and in how-to v2 |
| A1x: H7 — measure the approval disagreement and the gene-name bridge | Both measured at A4 |
| A7: 7 — measure reachability, not the absence of edges | Done at A8 |
