# ReTraceRx — Conversation record: A7 (leakage control and frozen holdout, with A3 Step 5) — Part 1 of 5: what happened

**What this is.** A record of one chat conversation in the `retracerx` project, written so that
(1) step A7 and the filtered re-import that follows it (A3 Step 5) can be re-executed on a fresh
machine without replaying the chat, and (2) the next capability iteration can see every decision,
limitation and deferred idea that came out of it.

**The record is in five parts:**

| part | file | contents |
|---|---|---|
| 1 | `RETRACERX_CHATDOC_A7_Leakage_Holdout_1_RECORD.md` (this file) | §0 reading guide · §1 identity · §2 outcome · §3 inputs · §4 turn log · §5 deliverables · §6 measured results |
| 2 | `RETRACERX_CHATDOC_A7_Leakage_Holdout_2_DECISIONS_PROBLEMS.md` | §7 decisions · §8 problems and corrections · §9 open items |
| 3 | `RETRACERX_CHATDOC_A7_Leakage_Holdout_3_RERUN_GAPS.md` | §10 re-run recipe · §11 enhancement hooks · §12 gaps and reconciliation |
| 4 | `RETRACERX_CHATDOC_A7_Leakage_Holdout_4_EVIDENCE_DECISIONS_OUTPUT.md` | App. A decision content (`a7_decisions.json`, two how-to passages, D29–D35, E26–E27, the resolved contraindication item, the A8 open items, the failure-log rows) · App. C terminal output the user pasted · App. D one-off commands |
| 5 | `RETRACERX_CHATDOC_A7_Leakage_Holdout_5_EVIDENCE_CHAT_TEXTS.md` | App. E texts that exist only as chat messages |

Section numbers run across Parts 1 to 3 and match the other conversation records, so "§10.2"
always means the same place. References of the form *App. C4* point into Parts 4 and 5.

**Rules this record follows** (agreed with the project owner, 2026-11-17):

- **An image of the chat, as it happened.** Content is reproduced as the chat left it. Items that
  are stale, or that a later conversation fixed or contradicted, are left as they stood.
- **Later information is kept apart and labelled.** Where a later project document changes the
  picture, that appears only under a "later status" heading or in §12.3 — never mixed into the
  account of the chat.
- **The documenter's own observations are kept and tagged [I].** They are things noticed while
  documenting that the chat never said.
- **Scripts and config files are not reprinted.** The repository is their source. Each script is
  listed with its role, the turns where it was written and edited, what each edit changed, and
  whether its final form ran (§5.1).
- **Files that are more decision than code are reprinted** in Part 4. For this chat that is the
  decision content of `a7_decisions.json`, two passages of the A7 how-to, the seven decisions and
  two errata as first written, the resolved contraindication item, the A8 open items and the
  failure-log rows.
- **Documents the chat produced** (a how-to for A7; the status document extended to A7
  completion) are listed and mapped, not reprinted (§5.2).
- **Texts that exist only as chat messages** (twelve replies: the contraindication options, the
  reading of each run, the diagnosis of each failure) are reproduced in Part 5, App. E.

---

## 0. Reading guide

### Evidence tags used in this record

| tag | meaning here |
|---|---|
| **[V]** | Visible in the transcript — either output the user pasted, or text/code written in the chat. |
| **[I]** | Inferred by the documenter (reasoning, re-computation, or a comparison with another record). Not stated in the chat. |
| **[U]** | Not recoverable from the transcript (an attachment whose content was not stored, or a run with no output in the chat). |

The project's own [V]/[I]/[U] letters mean *verified against real data / inferred / unverified*.
Inside quoted project material the letters keep that meaning; everywhere else in this record they
describe **evidence for this record**.

Where it matters, a second marker says **where a result was produced**: *box* = the EC2 machine
against the real data · *sandbox* = the assistant's own authoring environment (in this chat it
wrote files there and checked their syntax; it never ran one against data).

### Jargon (defined once)

| term | meaning |
|---|---|
| OptimusKG (OKG) | The biomedical knowledge graph the project builds on. Node type codes: `DRG` drug, `DIS` disease, `PHE` phenotype (an observable trait or symptom), `BPO` biological process, `GEN` gene. |
| label / relation / composite type | An edge's *label* names the two node types it joins (`DRG-DIS`); its *relation* says how (`INDICATION`). The graph database stores each (label, relation) pair as one *composite type*, written `DRG_DIS__INDICATION`. There are 57 of them. |
| indication / contraindication / off-label use | Three relations between a drug and a condition: the drug is approved for it / must not be given when it is present / is used for it without approval. |
| leakage / leakage surface | *Leakage* is test answers reaching the model through its training data or its graph. The *leakage surface* is the set of edges that would carry them: seven (label, relation) pairs, 79,949 edges. |
| gold set / positives / negatives / evaluable | The reference (drug, disease) pairs from step A5: *positives* are approved pairs, *negatives* failed trials. A pair is *evaluable* when both its drug and its disease resolve to a graph node. |
| holdout / split / seed / headline | The *holdout* is the part of the evaluable pairs set aside for testing. A *split* is one way of choosing it: *random* (pairs at random), *drug-cold* (every pair of a random set of drugs), *disease-cold* (every pair of a random set of diseases). The *seed* fixes the random choice. The *headline* split is the one the main results use. |
| disease collapse / alternate / chosen node | Step A6's map for the 21 disease codes that sit on more than one disease node: one *chosen* node per code; the others are *alternates*. Applying it rewrites alternates to the chosen node. |
| `endpoint_key` / U+241F / undirected | A text key built at step A2 from an edge's two ends, joined by the unusual character U+241F. An *undirected* edge is stored once, in one direction; matching on `endpoint_key` finds it whichever way round. |
| join (inner, left, anti) | Matching rows of two tables on a key. *Anti* keeps the rows of the first table that have no match — here, the edges that are not on the removal list. |
| candidate whitelist | The 1,700 graph drug nodes the system may propose (step A4). |
| inference exclusions | Lists of things the system must not propose or consider at prediction time. |
| OBA / LCC-excluded | OBA nodes are traits and measurements stored as diseases (10,997). LCC-excluded nodes lie outside the graph's main body, the *largest connected component*; 982 of them are drugs. |
| circularity | The gold positives and the graph's own indication edges come largely from the same source, so recovering such a pair shows little (A5: 94.5%). |
| full / filtered variant; A3 Step 5 | The graph database as first loaded (*full*) and after the leakage edges are taken out (*filtered*). *A3 Step 5* is the re-import that produces the filtered one; it belongs to step A3 but can only run after A7. |
| Neo4j / Cypher / `LOAD CSV` / `shortestPath` | The graph database / its query language / its command for reading a CSV file into a query / its function for finding a shortest path between two nodes. |
| GDS / WCC | Neo4j's Graph Data Science plugin, and its *weakly connected components* algorithm, which groups nodes that are connected by any path. |
| `01N51` | Neo4j's notification code for a query that names a relationship type which does not exist. |
| edgeless / reachable | A drug is *edgeless* when it has no edge left in the filtered graph; *reachable* when some path leads from it to a disease node. |
| KGE / PyKEEN / triple | *Knowledge-graph embedding*: a model that learns to score (head, relation, tail) *triples*; PyKEEN is the library planned for it (Phase D). |
| retrieval agent | The project's main method: an AI system that searches the graph for paths between a drug and a disease. |
| recall / AUROC / AUPRC | Recall: the share of held-out positives the system recovers. AUROC and AUPRC: two standard scores of how well a ranking separates positives from negatives. |
| ablation | An experiment that changes one thing and measures the difference. |
| gate / FATAL / WARN | A *gate* checks a measured value. A `FATAL` line stops a script (non-zero exit); a warning does not. |
| manifest / SHA-256 | A small JSON file recording what was read and produced / a fingerprint of a file's bytes. |
| Parquet / Polars / `explode` / `map_elements` | A column-oriented table file format / the DataFrame library / its operation that turns a row holding a list into one row per item / its slow way of applying a Python function to every value. |
| deprecation warning | A message that a library's behaviour will change in a future version. Not an error. |
| Docker container / uid / `chown`, `chmod` | The database runs in an isolated environment, a *container*, under its own numeric user (uid 7474). `chown` changes who owns a file; `chmod` changes who may read it. |
| status document / how-to | The project's living record of what is true after each step (`RETRACERX_PHASE_A_STATUS…`) / its step-by-step guide (`…HowTo_v2`). D-numbers are decisions and E-numbers errata in the status document. |
| "prose treated as measurement" | The project's name for a recurring mistake: a number copied from a document is used as if it had been measured. |

---

## 1. Identity

| | |
|---|---|
| Chat title | "A7 step-by-step instructions and code" |
| Link | https://claude.ai/chat/936de8d2-0bd0-442c-892a-85aca8fc7e57 |
| Chat last updated | 2026-07-26 07:52 UTC **[V]** |
| Work on the box | No paste carries a timestamp. The changelog row the assistant wrote into the status document at turn 21 is dated 2026-07-27 **[V]** — a day after the chat's last update (§8.5 #17). |
| Size | 30 turns (15 user, 15 assistant), numbered 0–29. Read end to end. |
| Stage | Phase A, step **A7** (turns 0–11); **A3 Step 5**, the filtered re-import (turns 12–15); two checks ahead of A8 (turns 16–19, 22–27); the status document extended (turns 20–21, 28–29). |
| Depends on | **A2** (`canon_nodes.parquet`, `canon_edges/` with `endpoint_key`); **A3** (`a3_lcc_excluded.parquet`; the scripts `a3_emit_csvs.py`, `a3_import.sh`; the running database); **A4** (`candidate_whitelist.parquet`); **A5** (`gold_positives.parquet`, `gold_negatives.parquet`, `repodb_resolved.parquet`); **A6** (`drug_xwalk.parquet`, `disease_xwalk.parquet`, `a6_disease_collapse.parquet`); the status document as of the end of A6, uploaded to the chat; how-to v2. |
| Feeds | **A8** (the filtered edges; five open items); Phases B, C and D (the frozen holdout bundle, the filtered graph); the write-up. |

---

## 2. Outcome in brief

- **Leakage surface removed**: 7 (label, relation) pairs, **79,949** edges, written to
  `removed_edge_ids.csv` with `endpoint_key`. `DRG-DIS` goes as a whole label (70,380 edges).
- **The one open policy question was decided by the user**: drug–phenotype contraindication edges
  are removed in full, not only for held-out pairs ("Going with A in the current iteration"); an
  ablation is left for the next iteration.
- **Evaluable pairs**: positives **3,969** before the disease collapse — reproducing A5 — and
  **3,943** after it (26 duplicate pairs merged); negatives **1,425**.
- **Holdout frozen** under `data/holdout/`: three splits with seed 20260727; the headline,
  disease-cold, holds **784** positives and **208** negatives. Three exclusion lists: 56,809
  known indications outside the holdout; 10,997 OBA nodes; 982 LCC-excluded drugs.
- **Gate: 10 of 10.**
- **One failed run on the way**: the first version compared the count *after* the collapse with
  A5's 3,969 and stopped at 3,943. The check was reordered (§8.2).
- **A3 Step 5 was run in this chat**: the filtered graph has **21,733,867** relationships in
  **50** composite types; its gate is reported as 10 of 10. **4,333** drugs lose their last edge.
  The output of the import itself was not stored; it is known through the reply (§6.6).
- **Two checks ahead of A8**: 86 of the 1,700 whitelist drugs and 13 of the 466 drugs in the
  headline holdout are edgeless in the filtered graph. A second check — which drugs have no path
  to any disease — failed once on file access and was then stopped after running for more than
  five minutes; it was deferred to A8, to be done with GDS.
- **A second decision by the user** (turn 28): drugs that cannot reach any disease are to be
  excluded from the whitelist — recorded as D35, to be measured at A8.
- **Written in the chat**: four scripts; a how-to for A7; the status document extended in two
  rounds (28 edits: D29–D35, E26, E27, A7-1, A8-1, a block of A8 open items).
- **Left open**: the five A8 items; the reachability script, which never completed a run; the
  how-to, which stops at the gate.

---

## 3. Inputs

### 3.1 Files and context the user supplied

| turn | what | recoverable? |
|---|---|---|
| 0 | `RETRACERX_PHASE_A_STATUS(3)` (upload; read at turn 1 from `/mnt/user-data/uploads/RETRACERX_PHASE_A_STATUS_3_.md` in five views: the whole file, lines 98–320, 177–242, 320–480, 480–575) — the status document as of the end of A6 | **[U]** as a file. The passages edited at turns 21 and 29 are quoted there; where the A6 record reproduces them, they match what the A6 chat wrote **[I]**. The project holds its later descendant, `RETRACERX_PHASE_A_STATUS_COMPLETED.md` (end of A8). |
| 0 | The project file `ReTraceRx_PhaseA_Data_Foundations_HowTo_v2` (named in the request) | In the project. No call reading it is visible **[I]**. |
| 6, 8, 10, 12, 18, 24 | Terminal output | **[V]** App. C1–C6. |
| 14 | A message with no text | **[U]**. Presumably the output of the import command, sent as an attachment; the reply at turn 15 describes it (App. E7). |
| 20, 28 | No new upload: turn 20 names the status file of turn 0; turn 28 names the output of turn 21 | — |

### 3.2 The user's 15 messages

Instruction messages word for word; terminal output is in Appendix C (Part 4).

| turn | message |
|---|---|
| 0 | "Provide step by step instructions including any code/scripts required for A7. Use project file ReTraceRx_PhaseA_Data_Foundations_HowTo_v2 as well as uploaded RETRACERX_PHASE_A_STATUS(3) file for context." |
| 2 | The assistant's paragraph "The one decision you must confirm and freeze: …", quoted in full, then: "Talk me through the pros and cons of each option" |
| 4 | "Going with A in the current iteration.  Perhaps an ablation study for the next, if designed correctly can help understand contraindication as a factor in repurposing.  Respond very briefly" |
| 6 | Output of the first run of `a7_leakage_holdout.py`, ending in a stop message (App. C1) |
| 8 | Output of the second run, which completes (App. C2) |
| 10 | Output of `a7_verify.py` (App. C3) |
| 12 | Output of `a3_emit_csvs.py` for the filtered variant (App. C4) |
| 14 | *(empty — see §3.1)* |
| 16 | "Provide a quick py code that can be run from terminal to Check whether any of the candidate whitelist (1,700) or holdout positive drugs fall into these 4,333." |
| 18 | Output of `a8_edgeless_check.py` (App. C5) |
| 20 | "Update (extend) RETRACERX_PHASE_A_STATUS(3).md document to A6 completion. Point out any errors or inconsistencies in previous points if needed as separate points" |
| 22 | "Write the cypher query for "how many whitelist/holdout drugs have no path to any DIS node in the filtered graph" to be run from the box terminal" |
| 24 | Output of the first run of `a8_reachability_check.sh`, an error (App. C6) |
| 26 | "respond v v briefly.  script has been running for the last 5 minutes at least.  should I expect it to go long?" |
| 28 | "will do this A8 or later.  extend Retracerx phase a status(3) updated to a7 to include the need and approach for this check (GDS/WCC whichever optimal approach), and to exclude from whitelist unreachable to not artificially decrease recall" |

### 3.3 State inherited from earlier steps (as the chat relied on it)

| fact | value | source in the chat |
|---|---|---|
| Repo directory on the box | `/home/ec2-user/retracerx` | App. C1 |
| Leakage surface | `DRG-DIS` INDICATION 57,601 · CONTRAINDICATION 11,718 · OFF_LABEL_USE 1,061; `DRG-PHE` CONTRAINDICATION 8,279 · INDICATION 1,027 · OFF_LABEL_USE 201; `DRG-BPO` INDICATION 62 — 79,949 in all; the first three are "every row in the label" (E3) | turn 1; confirmed in App. C4 |
| Graph census | 21,813,816 edges; 190,531 nodes; 57 (label, relation) pairs from 27 labels and 36 relations; 13 undirected labels | App. C4; turn 1 |
| The A3 contract | `removed_edge_ids.csv` must carry `endpoint_key`, copied from `canon_edges`, separator U+241F; `a3_emit_csvs.py` stops without it; the A3 gate stops on a partly removed `DRG-DIS`; expected after removal: 21,733,867 relationships, 50 composite types | turn 1 |
| The open decision | Whether `DRG-PHE` contraindication edges go in full or "for held-out pairs only" | turn 1 (from the status document) |
| A5 | 8,390 positives; 2,212 negatives (Terminated, Withdrawn, Suspended); 3,969 evaluable positives; circularity 3,752 of 3,969 | turn 1 |
| A6 | `drug_xwalk` 16,766 rows; `disease_xwalk` 25,348; 21 codes in the disease collapse map, with columns `umls_cui`, `chosen_okg_dis_id`, `all_okg_dis_ids` | turn 1 |
| A4, A3 | Whitelist 1,700 nodes; `a3_lcc_excluded.parquet` with 1,167 nodes, 982 of them drugs | turn 1 |
| Earlier rulings taken as given | E3; E7/D21; E15, E18 and "984 keyless Broad" (reasons for keying on node IDs); E16 (exclude LCC outsiders by file, not by degree); E19 (exclude OBA by the ID string); D19 (known indications *minus* the holdout); D9; the temporal split is dropped because release 2.0 is "a property-only refresh" | turn 1 |
| Database | Container `retracerx-neo4j`, image `neo4j:5-community`, without the GDS plugin; nodes carry the label `Node` and the property `id`; 88,009,465 properties in the full variant | turns 15, 23, 25 |
| Sizes quoted in replies | `PHE` 19,341 nodes, `DIS` 36,345; `DRG-GEN` about 20,694 edges; `DIS-GEN` 9.7 million; `ANA-GEN` 8.8 million; 5,761 self-loops | turns 3, 13, 15, 27 |
| Environment | `.venv-data`; Polars 1.42.1 | turns 1 (how-to), 7 |

---

## 4. Turn log

One row per exchange (user turn → assistant reply). "→" points to where the substance is recorded.

| turns | user asked / supplied | what the reply did | → |
|---|---|---|---|
| 0–1 | A7 steps and scripts, using how-to v2 and the uploaded status document | Read the status document. Wrote `a7_leakage_holdout.py`, `a7_verify.py` and a how-to for A7; checked that both scripts compile. "I couldn't run them end-to-end here since the data lives on your box". Names "The one decision you must confirm and freeze": full removal of `DRG-PHE` as well. | §5, §7, App. A1, A2 |
| 2–3 | The pros and cons of each option | A comparison of full removal (A) and held-out-only removal (B) of `DRG-PHE` contraindication edges. "**My read:** take Option A." | App. E1 |
| 4–5 | "Going with A in the current iteration"; an ablation perhaps next | Two notes on how to design that ablation. "Nothing to change in A7 now — it's frozen and correct." | §7.1 D29, App. E2 |
| 6–7 | First run: stops, 3,943 evaluable positives against an expected 3,969 | "the mismatch is my gate being wrong, not your data." The check is reordered: reproduce 3,969 before the collapse, then collapse. Two edits to the script, one to the how-to. | §8.2, App. E3 |
| 8–9 | Second run completes | "That's a clean, healthy run." Reads the counts; next, the gate. | §6.1–§6.4, App. E4 |
| 10–11 | Gate output: 10 of 10 | "A7 is done and the holdout is frozen." Explains two warnings; lists what to record in the status document; gives the three commands of A3 Step 5. | §6.5, App. E5 |
| 12–13 | Output of the filtered emit | "Emit is clean and every number reconciles". Pauses on the 4,333 newly edgeless drugs: check how many whitelist and holdout drugs are among them. | §6.6, App. E6 |
| 14–15 | *(empty message)* | "**A3 Step 5 passed 10/10 — the filtered graph is live.**" Explains seven `01N51` warnings as the pass condition; names the two decisions A8 must take. | §6.6, App. E7 |
| 16–17 | A quick script to check whitelist and holdout drugs against the 4,333 | Wrote `a8_edgeless_check.py`. Caveat: edgeless "is a floor, not the full reachability picture". | §5.1, App. E8 |
| 18–19 | Output: 4,333; 86 of 1,700; 13 of 466 | Reads the two numbers as coverage limits; offers a reachability query. | §6.7, App. E9 |
| 20–21 | Extend the status document "to A6 completion" | Reads this as A7 completion and says so. 25 edits: D29–D34, two fact blocks, E26, E27, contracts marked satisfied, a block of A8 open items, A7-1, run order, changelog. | §5.2, App. A3–A6 |
| 22–23 | The Cypher query for drugs with no path to any disease | Wrote `a8_reachability_check.sh`: a bounded `shortestPath` query, and the exact GDS version as a printed note. | §5.1, App. E10 |
| 24–25 | The run fails: the database cannot load the staged CSV | "a file-access problem, not a query problem". Commands to fix it by hand; the script's staging step extended. | §8.1, App. D1–D4, E11 |
| 26–27 | The script has run for five minutes | "Yes — kill it." Try a bound of 2 hops; the GDS version "is the right tool". | §8.1, App. E12 |
| 28–29 | Do this at A8 or later; record the need and the approach; exclude unreachable drugs from the whitelist | Three edits to the status document: D35, the reachability item rewritten, failure-log row A8-1. | §5.2, App. A3, A5, A6 |

---

## 5. Deliverables

### 5.1 Scripts and data files

The scripts are **not reprinted** in this record; the repository is their source. None takes a
command-line option; paths are constants relative to the repo root.

| file (repo path) | role | written | edited | ran on the box in its final form? |
|---|---|---|---|---|
| `scripts/a7_leakage_holdout.py` | In this order: (1) takes every edge whose (label, relation) is one of the seven leakage pairs and writes `removed_edge_ids.csv`; (2) loads the disease collapse map; (3) builds the evaluable positives and negatives — gold pairs joined to `repodb_resolved.parquet`, both node IDs present, distinct on (drug node, disease node) — checks the positives against A5's 3,969, then applies the collapse and removes duplicates; (4) draws the three splits and writes the headline one as the bundle's holdout; (5) writes the three exclusion lists; (6) checks the whitelist and copies it and the two crosswalks to CSV; (7) writes `a7_decisions.json` and `MANIFEST.json`. | 1 | 7 (two edits) | Yes **[V]** (turn 8, App. C2). |
| `scripts/a7_verify.py` | Ten gates over the bundle (table below). Prints `[PASS]` or `[FAIL]` per check; exit 1 on any failure. | 1 | — | Yes **[V]** (turn 10, App. C3). |
| `scripts/a8_edgeless_check.py` | Rebuilds the filtered edge set (all edges, anti-joined to the removal list on `endpoint_key` and relation), finds the drug nodes that no longer appear on any edge, compares their number with 4,333 (a warning if different), and counts how many distinct whitelist drugs and how many distinct drugs of the headline holdout are among them. Writes the holdout rows of those drugs to `holdout_positives_unscoreable_drugs.csv`. | 17 | — | Yes **[V]** (turn 18, App. C5). |
| `scripts/a8_reachability_check.sh` | A shell script. Copies the whitelist and holdout CSVs into the database's import folder, then asks the database, for each distinct drug, whether `shortestPath` finds a path of at most K = 4 hops, in either direction, to any node labelled `DIS`; counts the drugs without one; writes the whitelist's list of them. Ends by printing, as a note, the GDS/WCC queries for the exact answer. | 23 | 25 | **No.** The first form failed at `LOAD CSV` (turn 24); the second was stopped after more than five minutes (turns 26–27). |

Used but not written here: `scripts/a3_emit_csvs.py` (run with `--removed … --skip-nodes`,
turn 12, App. C4) and `scripts/a3_import.sh --variant filtered` (turn 14; output not stored). Both
are the A3 chat's scripts, unchanged; this is the first run of their filtered path.

All four new scripts were delivered untested against data; each was checked for syntax in the
sandbox (turns 1, 7, 17, 23, 25).

Constants, gates and stops of `a7_leakage_holdout.py` in its final form **[V]** (script text):

| name | value | effect |
|---|---|---|
| `SPLIT_SEED`, `TEST_FRAC` | 20260727, 0.20 | The random draws; "freeze once; never regenerate". |
| `SEED_OFFSET` | random 0, drug_cold 1, disease_cold 2 | Added to the seed for each split. The random split's negatives use a further +100. |
| `HEADLINE_SPLIT` | `disease_cold` | The split written as `holdout_positives.csv` and `holdout_negatives.csv`. |
| `LEAKAGE` | the seven pairs | Matched after turning `_` into `-` in the label. |
| removed-edge gates | count = 79,949; `DRG-DIS` rows = 70,380; every `DRG-DIS` row's `endpoint_key` contains U+241F | Stop. All three numbers are typed into the script. |
| pre-collapse gate (turn 7) | positives before the collapse = 3,969 | Stop: "The join/schema is off". Typed in. |
| attribution check (turn 7) | pairs merged by the collapse ≤ pre-collapse pairs whose disease is an alternate node | Stop if exceeded. It cannot be exceeded (§8.5 #2). |
| class overlap | no pair is both a positive and a negative | Stop. |
| whitelist gates | 1,700 rows; no LCC-excluded drug | Stop. |
| `pick()` | the first of several possible column names that exists | Stop, listing the real columns, if none does. |

How the splits are drawn **[V]**: for a cold split, the distinct drugs (or diseases) of the
*positives* are sorted, each gets a random number, and those below 0.20 are held out; the held-out
positives and negatives are all pairs on those drugs (or diseases). For the random split, each
positive row and each negative row gets its own random number.

`a7_verify.py`, as written at turn 1 and never changed **[V]**:

| gate | checks |
|---|---|
| G1 | `removed_edge_ids.csv` has the five columns (G1a), 79,949 rows (G1b), 70,380 of them `DRG-DIS` (G1c) |
| G2 | Its (label, relation) pairs are exactly the seven |
| G3 | `endpoint_key` on the `DRG-DIS` rows contains U+241F |
| G4 | `holdout_positives.csv` has `okg_drug_id` and `okg_disease_id` (G4a), unique pairs (G4b), no empty key (G4c) |
| G5 | No disease ID in the holdout positives is an alternate of the collapse map |
| G6 | No holdout positive is in `known_indications_minus_holdout.csv` |
| G7 | The whitelist CSV has 1,700 rows (G7a) and no LCC-excluded drug (G7b) |
| G8 | No holdout positive has a disease ID starting with `OBA` |
| G9 | `MANIFEST.json` has `dataset_version`, `graph_variant`, `split_seed`, and a SHA-256 for every output |
| G10 | Holdout positives and holdout negatives share no pair |

Files the scripts **generate** (all under `data/holdout/` unless a path is given):

| file | contents |
|---|---|
| `removed_edge_ids.csv` | 79,949 rows: `from`, `to`, `label`, `relation`, `endpoint_key` |
| `holdout_positives.csv`, `holdout_negatives.csv` | The headline (disease-cold) split: 784 and 208 rows; columns `okg_drug_id`, `okg_disease_id`, `drugbank_id`, `inchikey` |
| `splits/{random,drug_cold,disease_cold}_holdout_{positives,negatives}.csv` | The three splits, same columns |
| `inference_exclusions/known_indications_minus_holdout.csv` | (drug node, disease node) pairs of the graph's `DRG-DIS` indication edges, disease-collapsed, minus the headline holdout's positives: 56,809 |
| `inference_exclusions/oba_disease_ids.csv`, `…/lcc_excluded_drug_ids.csv` | 10,997 disease nodes whose ID starts with `OBA`; 982 drugs of `a3_lcc_excluded.parquet` |
| `candidate_whitelist.csv`, `drug_xwalk.csv`, `disease_xwalk.csv` | CSV copies of the A4 and A6 tables |
| `a7_decisions.json` | The decisions and the fixed and measured counts — App. A1 |
| `MANIFEST.json` | `stage`, `dataset_version` ("2.0"), `graph_variant` ("full"), `split_seed`, `headline_split`, `date`; SHA-256 and size of every file above; SHA-256 of six earlier manifests (`okg_manifest.json`, `a2_canon_manifest.json`, `broad_manifest.json`, `repodb_manifest.json`, `a3_manifest.json`, `a6_manifest.json`), or a note where one is not found |
| `holdout_positives_unscoreable_drugs.csv` | Written by the edgeless check after the manifest: the headline holdout's rows on edgeless drugs |
| `neo4j/import/edges_filtered.csv`, `neo4j/import/a3_meta_filtered.cypher`, `data/manifest/a3_manifest.json` (rewritten) | Written by `a3_emit_csvs.py` at A3 Step 5 |
| `neo4j/import/reach_wl.csv`, `reach_ho.csv` | Copies staged by the reachability script |

What each edit changed:

| turn | script | change | why |
|---|---|---|---|
| 7 | `a7_leakage_holdout.py` | The block that builds the evaluable pairs is rewritten. Before: the collapse was applied to the resolved table first, by disease *code*, and the positives were then compared with 3,969. After: the pairs are built without the collapse and compared with 3,969; then the collapse is applied to the pairs' disease *node* and duplicates are removed; the number merged is printed, with a check that it does not exceed the number of pairs on alternate nodes. | §8.1 A7-1. |
| 7 | `a7_leakage_holdout.py` | In the decisions file: a new block `evaluable_positives` (before, after, merged, a note); the circularity block's key renamed and its note extended. | "so the reduction is documented rather than looking like drift later". |
| 25 | `a8_reachability_check.sh` | The staging step also sets the import folder's mode to 755, tests that the database's user can read the file, copies both files straight into the container if not, and stops with a message if it still cannot. | §8.1, the `LOAD CSV` failure. |

### 5.2 Documents produced

Not reprinted. The project holds a later version of the second.

| document | turn | what it is |
|---|---|---|
| `ReTraceRx_PhaseA_A7_HowTo.md` | 1; one passage replaced at 7 | "the step-by-step runbook that ties it together, in the house style of the other A-stage how-tos". Mapped below; two passages are reprinted in App. A2. |
| The status document — extended to A7 completion | 21 (25 edits), 29 (3 edits) | The uploaded end-of-A6 version, edited as `RETRACERX_PHASE_A_STATUS.md` and delivered as `RETRACERX_PHASE_A_STATUS(3)_updated_to_A7.md`; 768 lines, "up from 672", after turn 21. Mapped below; the decision-bearing additions are in App. A3–A6. |

**`ReTraceRx_PhaseA_A7_HowTo.md` — contents**

| part | content |
|---|---|
| Header | Reads alongside the status document and how-to v2 — "**Where they disagree, STATUS wins.**" Defines leakage and holdout; the project's [V]/[I]/[U] table; the two scripts |
| "Inputs (all on disk after A6)" | Nine inputs with their sizes |
| "The one decision A7 must make and freeze" | → App. A2 |
| "Step 1 — Evaluable positives, keyed on node IDs" | Key on node IDs; apply the disease collapse before keying; the passage on the expected count, replaced at turn 7 → App. A2 |
| "Step 2 — Remove the leakage surface → `removed_edge_ids.csv`" | The seven pairs; "Stripping only `DRG-DIS/INDICATION` leaves **22,348 edges** of surface behind"; why `endpoint_key` must be carried and copied |
| "Step 3 — Choose the split (generate all three; freeze the seed)" | Random, drug-cold, disease-cold "the headline"; temporal "dead. Dropped."; "**Never regenerate the split later "to be safe"**" |
| "Step 4 — Negatives"; "Step 5 — Inference exclusions (three, each reported with a count)" | Three statuses; the three lists and why |
| "Step 6 — Freeze one bundle" | The folder's layout; what the manifest must carry |
| "Circularity caveat — carry to the writeup, don't act in A7" | The 94.5% |
| "Run order" | The three session lines; the two A7 commands; then the three commands of A3 Step 5 and what to expect |
| "What A7 gets right that v1 got wrong (quick diff)" | Six rows |

**Status document — what changed** (§ numbers in the first column are that document's own)

| part | change |
|---|---|
| Header | "Last updated" → "end of A7 (incl. A3 Step 5 filtered re-import + A8 edgeless pre-flight)"; the filtered variant noted; A7 and A3 Step 5 added to "Stages complete"; "Next" → A8 |
| §1 status board | A3 Step 5 and A7 → complete, with their counts and gates; A8 → next; three Definition-of-Done rows closed, "KGE triples emitted" the "only item outstanding" |
| §3 decisions | **D29–D34** (turn 21) and **D35** (turn 29) — §7.1 of this record; text in App. A3 |
| §4 facts | The property count split by variant ("= 88,009,465 − 79,949×4 props … reconciles exactly"); the filtered edge count and the 50 types marked confirmed; the two rows that carry 3,969 marked pre-collapse; two new blocks, "A7 leakage & holdout" (twelve rows) and "A3 Step 5 — filtered variant" (seven rows, among them "import peaked 549 MiB, 43.8 s"), and a paragraph headed ""Edgeless" is a floor, not a ceiling." |
| §5 inventory | Manifests: the rewritten `a3_manifest.json`, `a7_decisions.json`, `MANIFEST.json`. Data: the filtered CSV and marker, the live store "now the `filtered` variant", every file of the bundle, the unscoreable-drugs file ("**13 rows**"). Scripts: `a7_leakage_holdout.py`, `a7_verify.py`, `a8_edgeless_check.py`. Documents: the A7 how-to |
| §6 errata | **E26** and **E27** added, both OPEN — App. A4 |
| §7 open items | The A7 → A3 Step 5 contract marked satisfied; the contraindication item marked "RESOLVED (D29)" — App. A5; the table of drug populations gains 4,333 ("**four distinct populations**"); the A5 → A7 contract marked "ALL SATISFIED (A7)"; a new block "A8 open items [new]" with five items, one of them rewritten at turn 29 — App. A5 |
| §8 failure log | **A7-1** (turn 21) and **A8-1** (turn 29); a paragraph appended to the "pattern" text ("A7 makes it an *eighth* time") — App. A6 |
| §9 run order | "Immediate next: **A8**"; "A7 run order (for reproduction)" — three commands and the expected values; the A3 Step 5 block marked done |
| §10 changelog | A row dated **2026-07-27** for "A7 + A3 Step 5" (turn 21; not extended at turn 29) |

One of the 26 replacement calls at turn 21 did not match the document and was redone in two
smaller ones (§8.4).

### 5.3 Superseded within the chat — not reproduced

| superseded | replaced by |
|---|---|
| The evaluable-pairs block of `a7_leakage_holdout.py` as first written (collapse first, then compare with 3,969) | The turn-7 rewrite. |
| The how-to's sentence "**[V] Expect exactly 3,969 evaluable positives** (both sides resolve). The script FATALs otherwise." | The turn-7 passage (App. A2). |
| The staging step of `a8_reachability_check.sh` as first written | The turn-25 edit. |
| The bounded `shortestPath` query as the way to measure reachability (turn 23) | GDS/WCC, deferred to A8 (turns 27–29). |
| The status document's open item "reachability follow-up (sharper than edgeless)" (turn 21) | The longer item of turn 29 (App. A5). |

---

## 6. Measured results

**[V]** from the user's pasted output (*box*) unless marked.

### 6.1 Leakage surface — turns 6, 8 (App. C1, C2)

79,949 edges in 7 (label, relation) types. The per-type counts are in §6.6.

### 6.2 Evaluable pairs — turn 8 (App. C2)

| item | value |
|---|---|
| Positives before the collapse | 3,969 — A5's figure |
| Positives after the collapse | 3,943; 26 duplicate pairs merged |
| Negatives before and after | 1,425 and 1,425 — none merged **[I]** |

3,943 is 47.0% of the 8,390 gold positives; 1,425 is 64.4% of the 2,212 gold negatives **[I]**.
The first run (turn 6) had stopped at "evaluable positives = 3,943, expected 3,969".

### 6.3 Splits — turn 8 (App. C2)

| split | positives | share of 3,943 **[I]** | negatives | share of 1,425 **[I]** |
|---|---|---|---|---|
| random | 732 | 18.6% | 319 | 22.4% |
| drug_cold | 916 | 23.2% | 323 | 22.7% |
| disease_cold (headline) | 784 | 19.9% | 208 | 14.6% |

### 6.4 Exclusion lists — turn 8 (App. C2)

Known indications minus the holdout: 56,809 pairs. OBA disease nodes: 10,997. LCC-excluded
drugs: 982.

### 6.5 Gate — turn 10 (App. C3)

All fifteen check lines of the ten gates print `[PASS]`: 79,949 rows; 70,380 `DRG-DIS`; exactly
the seven pairs; U+241F present; the holdout's columns are `okg_drug_id`, `okg_disease_id`,
`drugbank_id`, `inchikey`; 0 alternates; 0 overlap with the exclusion list; 1,700; 0 OBA; 0 pairs
in both classes. "[A7 GATE] 10/10 PASS - proceed to A3 Step 5, then A8."

### 6.6 A3 Step 5

**The emit** — turn 12 (App. C4):

| item | value |
|---|---|
| Census | 57 pairs / 27 labels / 36 relations / 21,813,816 edges / 190,531 nodes / leakage 79,949 |
| Removed, by type (removed / census) | `DRG-DIS` INDICATION 57,601 / 57,601 · CONTRAINDICATION 11,718 / 11,718 · OFF_LABEL_USE 1,061 / 1,061 · `DRG-PHE` CONTRAINDICATION 8,279 / 8,279 · INDICATION 1,027 / 1,027 · OFF_LABEL_USE 201 / 201 · `DRG-BPO` INDICATION 62 / 62 |
| Edges after the anti-join on `endpoint_key` and relation | 21,733,867 (79,949 removed) |
| Composite types | 50 |
| Drugs that lose their last edge | 4,333 (16,766 → 12,433 drugs with an edge) |
| File | `edges_filtered.csv`, estimated 2.15 GB; 128.32 GB free |

**The import** — turn 14, output not stored **[U]**. As the reply at turn 15 and the status
document report it: 190,531 nodes / 21,733,867 relationships / 87,689,669 properties / 50
composite types; the gate 10 of 10, with every leakage type returning zero, no `DRG_DIS__*` type
left, and the undirected-traversal check passing; seven `01N51` notifications; 4,333 "reconfirmed";
"import peaked 549 MiB, 43.8 s". The property count fits: 88,009,465 − 87,689,669 = 319,796 =
79,949 × 4 **[I]**.

### 6.7 The edgeless check — turn 18 (App. C5)

| item | value |
|---|---|
| Drug nodes with no edge in the filtered set | 4,333 — equal to the emit's figure |
| Whitelist drugs among them | 86 of 1,700 (5.1%) |
| Drugs of the headline holdout's positives among them | 13 of 466 distinct drugs (2.8%) |

### 6.8 The reachability check — turns 24–27

No result. First run: "Cannot load from URL 'file:///reach_wl.csv'" (App. C6). Second run: no
output after "at least" five minutes (turn 26), then stopped on the assistant's advice.

### 6.9 Checks that passed without printing anything **[I]**

From the script text and the fact that the run went on: the removed-edge count, the `DRG-DIS`
count and the separator check (both runs — so `removed_edge_ids.csv` was already written when the
first run stopped); no pair in both classes; the whitelist's 1,700 rows and freedom from
LCC-excluded drugs.

### 6.10 Warnings

- `DeprecationWarning` about `empty_as_null`, against a line calling `.explode(...)`: once in each
  run of `a7_leakage_holdout.py` (line 156) and once in `a7_verify.py` (line 72). See §8.5 #9.
- `PolarsInefficientMapWarning`, twice in `a7_verify.py` (lines 49 and 55): the label is
  normalised with `map_elements`. The reply calls it "Correct, just slow".

### 6.11 Produced but never shown **[U]**

The contents of `a7_decisions.json` and `MANIFEST.json` on the box (among them the run date and
whether all six earlier manifests were found); the number of known-indication pairs before the
holdout was subtracted; the number of rows in the unscoreable-drugs file; how many pairs sat on
alternate nodes; the output of the import and of its gate.
