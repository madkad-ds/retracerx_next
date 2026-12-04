# ReTraceRx — Conversation record: A8 (KGE triples and DIS-reachability) — Part 1 of 5: what happened

**What this is.** A record of one chat conversation in the `retracerx` project, written so that
(1) step A8 can be re-executed on a fresh machine without replaying the chat, and (2) the next
capability iteration can see every decision, limitation and deferred idea that came out of it.

**The record is in five parts:**

| part | file | contents |
|---|---|---|
| 1 | `RETRACERX_CHATDOC_A8_KGE_Triples_1_RECORD.md` (this file) | §0 reading guide · §1 identity · §2 outcome · §3 inputs · §4 turn log · §5 deliverables · §6 measured results |
| 2 | `RETRACERX_CHATDOC_A8_KGE_Triples_2_DECISIONS_PROBLEMS.md` | §7 decisions · §8 problems and corrections · §9 open items |
| 3 | `RETRACERX_CHATDOC_A8_KGE_Triples_3_RERUN_GAPS.md` | §10 re-run recipe · §11 enhancement hooks · §12 gaps and reconciliation |
| 4 | `RETRACERX_CHATDOC_A8_KGE_Triples_4_EVIDENCE_DECISIONS_OUTPUT.md` | App. A decision content · App. C terminal output the user pasted · App. D one-off commands and queries |
| 5 | `RETRACERX_CHATDOC_A8_KGE_Triples_5_EVIDENCE_CHAT_TEXTS.md` | App. E texts that exist only as chat messages |

Section numbers run across Parts 1 to 3 and match the other conversation records, so "§10.2"
always means the same place. References of the form *App. C4* point into Parts 4 and 5.

**Rules this record follows** (agreed with the project owner, 2026-11-17):

- **An image of the chat, as it happened.** Content is reproduced as the chat left it. Items that
  are stale, or that a later conversation fixed or contradicted, are left as they stood.
- **Later information is kept apart and labelled.** It appears only under a "later status" heading
  or column, in §10.6 and in §12.3 — never mixed into the account of the chat.
- **The documenter's own observations are kept and tagged [I]** (§8.5).
- **Scripts and config files are not reprinted.** The repository is their source. Each script is
  listed with its role, the turns where it was written and edited, and whether its final form ran
  (§5.1). Two of the three scripts exist in the chat only as code blocks inside a how-to.
- **Files that are more decision than code are reprinted** in Part 4. For this chat that is: the
  how-to's section on the three decisions; the query that defines "unreachable"; the decision
  content of the three JSON files the scripts write; and, from the status update written at turn
  19, its opening block, the status-board block, the decision rows, the closed open items with the
  contract for Phase D, and the errata and corrections.
- **Documents the chat produced** (a how-to for A8; a status update written as a file of edits) are
  listed and mapped, not reprinted in full (§5.2). The parts of the status update that are not
  reprinted stand word for word in a later document, the project doc
  `RETRACERX_PHASE_A_STATUS_COMPLETED.md`.
- **Texts that exist only as chat messages** are reproduced in Part 5 where they hold something no
  file holds: the corrected way to recreate the database container, the account of the complete
  reachability script, the reading of the reachability result, the hand-over of the status update,
  and the answer on statistical power.

---

## 0. Reading guide

### Evidence tags used in this record

| tag | meaning here |
|---|---|
| **[V]** | Visible in the transcript — either output the user pasted, or text/code written in the chat. |
| **[I]** | Inferred by the documenter (reasoning, re-computation, or a comparison with another record or project document). Not stated in the chat. |
| **[U]** | Not recoverable from the transcript (an attachment whose content was not stored, or a run with no output in the chat). |

The project's own [V]/[I]/[U] letters mean *verified against real data / inferred / unverified*.
Inside quoted project material the letters keep that meaning; everywhere else in this record they
describe **evidence for this record**.

Where it matters, a second marker says **where a result was produced**: *box* = the project's
machine in the cloud, against the real data · *sandbox* = the assistant's own authoring
environment. In this chat the sandbox only read one upload and wrote three files; it ran nothing.

### Jargon (defined once)

| term | meaning |
|---|---|
| OptimusKG / `DRG`, `DIS`, `GEN`, `PWY`, `ANA`, `PHE` | The biomedical knowledge graph the project builds on, and its node type codes: drug, disease, gene, pathway, anatomy, phenotype. An edge *label* such as `PWY-GEN` names the two types an edge joins; its *relation* (`INTERACTS_WITH`) names the kind of link. |
| KGE / triple / `kge_triples.tsv` / TSV | *Knowledge-graph embedding*: a model that learns a vector for every node and relation and scores how likely a missing edge is. It is trained on *triples* (head, relation, tail). The file is the output of step A8, in tab-separated form (TSV). |
| PyKEEN / inverse triples | The embedding library planned for Phase D. Its option `create_inverse_triples=True` adds the reverse of every triple during training. |
| composite / bare relation | The relation name prefixed with the edge label and two underscores, against the relation name alone. |
| self-loop | An edge from a node to itself. |
| undirected / orientation | An undirected edge is stored once, in one direction ("single orientation"). |
| leakage / removed edges / filtered graph / A3 Step 5 | *Leakage*: answers to the test already present in the training graph. Step A7 listed 79,949 such edges in `removed_edge_ids.csv`. The graph without them is the *filtered* graph; A3 Step 5 is its import into the database. |
| `canon_edges` / `endpoint_key` / anti-join | The edge tables written at step A2. `endpoint_key` is a text key built there from an edge's two ends, in an order that does not depend on direction, with the separator character U+241F. An *anti-join* keeps the rows of one table that have no match in another. |
| Neo4j / Cypher / `shortestPath` | The graph database / its query language / its function for the shortest path between two nodes. |
| container / `docker` / bind mount / plugin | The database runs in a *container*, an isolated software package managed with the `docker` command. A *bind mount* makes a folder of the machine visible inside the container, so the database files outlive it. A *plugin* is an add-on loaded at start. |
| GDS / WCC / component / projection / heap | Neo4j's *Graph Data Science* library / *weakly connected components*: the groups of nodes linked to each other by some path, whatever the edge direction / one such group / the in-memory copy of the graph that GDS works on / the memory given to the database process. |
| edgeless / unreachable / unscoreable / floor | *Edgeless*: a drug node with no edge at all (degree 0). *Unreachable* (in full, DIS-unreachable): a drug with no path to any disease node. Either way the system can never propose the drug for a disease — it is *unscoreable*. Every edgeless drug is unreachable, so the edgeless count is a *floor* for the unreachable count. |
| whitelist / holdout / splits / holdout positives | The candidate whitelist is the list of 1,700 drug nodes the system may propose (step A4). The holdout is the set of gold drug–disease pairs kept back for testing (step A7), drawn three ways: disease-cold, drug-cold and random. Its true pairs are the *holdout positives*. |
| recall / denominator / coverage ceiling | *Recall*: the share of true answers a system finds. Candidates that can never be found enlarge the denominator. A *coverage ceiling* is the best recall the data allows. |
| MRR / Hits@k | Two standard scores of how well a model ranks true answers. |
| gate / GATE A, GATE B / G1–G5 / guard | A *gate* stops a script when a measured value is not what was expected. GATE A and B are the two gates of the emit script, G1–G5 the five of the verify script; the reachability script calls its two checks *guards*. |
| manifest / decisions file / SHA-256 | Small JSON files recording what a step read and produced / what it decided. SHA-256 is a fingerprint of a file's bytes. |
| CURIE | A compact identifier of the form `prefix:local`; the graph's node IDs. |
| LCC | *Largest connected component* — the biggest part of the graph in which every node can reach every other. |
| circularity / graph-independent positives | (Step A5) Most gold pairs are also indication edges of the graph, from the same upstream source. About 217 of 3,969 are not: the *graph-independent* positives. |
| status document / how-to v2 / A8 how-to / DoD | The project's living record of what is true after each step (`RETRACERX_PHASE_A_STATUS…`), with numbered decisions (D), errata (E) and a failure log / its step-by-step guide for Phase A / the separate guide this chat wrote for A8 / *Definition of Done*, the status document's checklist. |
| result envelope | The metadata the Neo4j Browser shows around a query result (query text, status, server), without the result rows. |
| deprecation warning | A message that a feature will change or go away in a later version. Not an error. |
| egress / security group | Outgoing network traffic / the cloud firewall rules of the machine. |
| paired test / discordant pairs / McNemar's test / power | (Turns 20–21) A *paired* test compares two systems on the same items. For yes/no outcomes only the *discordant* items, where the two systems differ, carry information; McNemar's test works on those. *Power* is the chance that a test detects a difference that is really there. |

---

## 1. Identity

| | |
|---|---|
| Chat title | "A8 implementation instructions and setup" |
| Link | https://claude.ai/chat/ecf521a1-337d-4278-85c6-0311cd5369b1 |
| Chat last updated | 2026-08-04 01:38 UTC **[V]** |
| Work on the box | One paste carries timestamps: the container log of turn 8, stamped 2026-07-26 12:38 UTC **[V]**. The changelog row written at turn 19 is dated 2026-07-26. **[I]** Turns 20–21 are a later addition, most likely of 2026-08-04; nothing in them carries a date. |
| Size | 22 turns (11 user, 11 assistant), numbered 0–21. Read end to end. |
| Stage | Phase A (Data Foundations), step **A8** — the KGE triples — and the reachability measurement that closes decision D35. Turns 18–19 write the status update. Turns 20–21 are a question on the evaluation of Phase C. |
| Depends on | **A2** (`canon_edges` with `endpoint_key`); **A3 Step 5** (the database holding the filtered graph); **A4** (`candidate_whitelist.parquet`); **A7** (`removed_edge_ids.csv`, the split files, `holdout_positives_unscoreable_drugs.csv`, decision D35, five open items for A8, failure A8-1); the status document as of the end of A7, uploaded to the chat; how-to v2. |
| Feeds | The chat recorded as **A8x**, which merges the status update of turn 19 into the status document; **Phases B and C** (the reachable whitelist of 1,565); **Phase D** (`kge_triples.tsv`, the reachability files, inverse triples at training); the write-up. |

---

## 2. Outcome in brief

- **Triples emitted and verified**: `data/kge_triples.tsv` holds **21,728,106** triples —
  21,733,867 filtered edges minus 5,761 self-loops — with **50** composite relations. The emit
  script passed on its first run; the verify script reported five passes.
- **Three decisions taken with the file**: composite relation, single orientation, self-loops
  dropped. The assistant recommended them in the how-to; the user ran the script that had them set.
  They were not put to the user as a choice (§8.5 #7).
- **Reachability measured**: the database container was recreated with the GDS plugin (one failure
  on the way, a container-name conflict). **6,801** drug nodes cannot reach any disease node: 4,333
  edgeless and 2,468 with edges. In the whitelist **135 of 1,700** are unreachable, leaving
  **1,565**. Among the holdout positives' drugs: 23 of 466 (disease-cold), 16 of 318 (drug-cold),
  20 of 480 (random).
- **D35 closed**: unreachable drugs are dropped from the whitelist for evaluation; unreachable
  holdout positives stay in the test set and are reported as a coverage ceiling.
- **A script was missing**: the how-to gave `a8_reachability.py` as an excerpt. The user asked
  whether it was complete; the full script was written at turn 15 and ran at the first attempt.
- **Written in the chat**: a how-to for A8 (turn 1, never revised); the complete reachability
  script; a status update as a file of edits (turn 19), not the updated status document.
- **Raised**: decisions D-A8-1 to D-A8-3; errata E28–E30; failure-log entries A8-2 and A8-3; six
  corrections C-1 to C-6; a contract for Phase D.
- **Turns 20–21**: whether 217 graph-independent positives suffice for a paired comparison of the
  agent with the baseline. The answer: run both systems first and test on the discordant pairs.
- **Left open**: E28–E30; how-to v2 not patched; the A8 how-to not corrected; and several points
  the documenter raises in §8.5, the first being that one of the five verify gates could not fail.

---

## 3. Inputs

### 3.1 Files and context the user supplied

| turn | what | recoverable? |
|---|---|---|
| 0 | `RETRACERX_PHASE_A_STATUS(3)_updated_to_A7` (upload; read at turn 1 from `/mnt/user-data/uploads/RETRACERX_PHASE_A_STATUS_3__updated_to_A7.md`, in six views: the whole file, then lines 98–340, 161–278, 341–520, 520–684 and 402–460) — the status document as of the end of A7 | **[U]** as a file. The A7 record maps it (its §5.2). **[I]** It is the version with D35 and A8-1: the how-to of turn 1 cites both. |
| 0 | The project file `ReTraceRx_PhaseA_Data_Foundations_HowTo_v2` (named in the request) | In the project. The reply says it is "in context"; no call reads it. |
| 2 | Output of the emit script | **[V]** App. C1. |
| 4 | Output of the verify script | **[V]** App. C2. |
| 6 | The container-name conflict | **[V]** App. C3. |
| 8 | The container log after the restart with the plugin | **[V]** App. C4. |
| 10 | A result envelope for the memory estimate, without the values | **[V]** App. C5. |
| 12 | The two values of the estimate | **[V]** App. C6. |
| 16 | Output of the reachability script | **[V]** App. C7. |
| 20 | A quoted question on the 217 positives | Its source is not named, and it is in no project doc. |

### 3.2 The user's 11 messages

Instruction messages word for word; terminal output is in Appendix C (Part 4).

| turn | message |
|---|---|
| 0 | "Provide step by step instructions including any code/scripts required for A8. Use project file ReTraceRx_PhaseA_Data_Foundations_HowTo_v2 as well as uploaded RETRACERX_PHASE_A_STATUS(3)_updated_to_A7 file for context." |
| 2 | Output of `a8_emit_kge.py` (App. C1) |
| 4 | Output of `a8_verify.py` (App. C2) |
| 6 | The error message of `docker run` + "Stop command was made previous to the command to run with the plugin" (App. C3) |
| 8 | Container log lines (App. C4) |
| 10 | A result envelope (App. C5) |
| 12 | Two values (App. C6) |
| 14 | "is the a8_reachability python script provided in line in a8 how-to complete?  The top comment says excerpt, and the previous script in a7 does not have gds lines" |
| 16 | Output of `a8_reachability.py` (App. C7) |
| 18 | "Update (extend) RETRACERX_PHASE_A_STATUS(3)_updated_to_A7.md document to A8 completion. Point out any errors or inconsistencies in previous points if needed as separate points" |
| 20 | "For this question: "is 217 enough to detect a real agent‑vs‑baseline difference, or should the holdout be enlarged before C's final run?"  Is there a statistical test to determine if 217 is enough?  Or how many more than 217 is required for the paired agent‑vs‑baseline delta on identical pairs to have any power?" |

### 3.3 State inherited from earlier steps (as the chat relied on it)

All of it taken from the uploaded status document, as the how-to of turn 1 states it.

| fact | value | where the chat states it |
|---|---|---|
| Edge tables | `data/canon/canon_edges/*.parquet`: 27 files, 21,813,816 rows, each with `from`, `to`, `label`, `relation`, `undirected`, `endpoint_key` | How-to §0; script text |
| Removed edges | `data/holdout/removed_edge_ids.csv`: 79,949 rows, with `endpoint_key` | How-to §0 |
| Filtered edges | 21,733,867 — "the A3 Step 5 import produced exactly 21,733,867 relationships and gated 10/10" | How-to §0 |
| Composite types after filtering | 50, "the same 50 composite types A3 Step 5 gated after removing the 7 leakage pairs" | How-to §1 |
| `DRG-DIS` | Removed as a whole label, 70,380 edges (E3) | How-to, opening note |
| Self-loops | 5,761, kept at A2; none among the removed edges | How-to §1 |
| Undirected labels | 13 of 27 (E1), `DRG-DIS` among them | How-to §1 |
| Composite relationship type in the database | Decision D13 | How-to §1 |
| D35 and its floor | Unreachable drugs are to be kept out of the whitelist; 86 whitelist drugs and 13 holdout drugs are edgeless (`a8_edgeless_check.py`) | How-to §4 |
| Failure A8-1 | A path search per drug was stopped after more than five minutes | How-to §4 |
| Database | Container `retracerx-neo4j`, image `neo4j:5-community`, user and password `neo4j/retracerx`, data in `neo4j/data` | How-to §4a |
| Python driver | `neo4j` 6.2.0, "already in `.venv-data` per STATUS §2" | Turn 15 |
| Whitelist and splits | `data/canon/candidate_whitelist.parquet` (1,700 rows, column `okg_drug_id`); `data/holdout/splits/{split}_holdout_positives.csv`; `data/holdout/holdout_positives_unscoreable_drugs.csv` | Script text, turn 15 |
| Positives per split | 784 / 916 / 732 (disease-cold / drug-cold / random), decision D32 | Status update, turn 19 |
| Provenance and circularity | `sources_indirect` is empty on `ANA-GEN` and `DRG-DRG`; 94.5% of evaluable positives are indication edges, about 217 are not | How-to §6 |
| Environment | `.venv-data`, `scripts/okg_env.sh` | How-to §0 |

---

## 4. Turn log

One row per exchange (user turn → assistant reply). "→" points to where the substance is recorded.

| turns | user asked / supplied | what the reply did | → |
|---|---|---|---|
| 0–1 | A8 steps and scripts, using how-to v2 and the uploaded status document | Read the status document in six views. Wrote `ReTraceRx_PhaseA_A8_HowTo.md`, with two scripts inside it as code blocks and a third as an excerpt. Flagged one "judgment call": the composite relation is its own inference, "you may want to ratify it before running". | §5.1, §5.2, §7, App. A1 |
| 2–3 | Emit output: both gates pass; 21,728,106 triples | "Clean run — every number reconciles to a measured upstream fact". Next: the verifier, which "re-reads the TSV cold and re-checks independently of the emit script". Suggests checking for stray tabs or line breaks in the IDs. | §6.1, App. C1 |
| 4–5 | Verify output: five passes | "5/5 pass, cold-read — the triples file is done and independently verified." Calls G3 "the one that matters most". Lists what remains (reachability, whitelist decision) and what to enter in the status document. | §6.2, §8.5 #1, App. C2 |
| 6–7 | `docker run` fails: the container name is in use | "That's a gap in my 4a snippet": the stopped container must be removed first. Gives the corrected commands, what to watch, and two checks. | §8.1 A8-2, App. C3, E1 |
| 8–9 | Log: GDS 2.13.11 installed | "GDS loaded". Gives three checks of the store and a memory estimate to run before projecting. | §6.3, App. C4, D6, D7 |
| 10–11 | A result envelope without the values | "the response you pasted is the **metadata envelope**, not the row values". Says where to find them; expects "on the order of **1–2 GiB**". | App. C5, D7 |
| 12–13 | The values: 56 to 88 MiB | "it's tiny". Project and run WCC; describes the two guards; a clean-up query. | §6.3, App. C6, D8 |
| 14–15 | Is the reachability script in the how-to complete? | "Straight answer: no, it's an excerpt, not complete". Wrote the complete `a8_reachability.py` as a file and described it. | §5.1, §8.1 A8-3, App. A3, E2 |
| 16–17 | Reachability output: 6,801 unreachable; whitelist 135 of 1,700 | Reads the result; explains the extra node and the warnings; states how to treat the two sides of D35; lists the status entries to make. | §6.4, §7.1, App. C7, E3 |
| 18–19 | Extend the status document to A8 completion, with inconsistencies as separate points | Wrote `RETRACERX_PHASE_A_STATUS_updated_to_A8.md`: a file of edits by section, with a block "§C" of six corrections. Not the updated document. Offers to patch how-to v2. | §5.2, App. A5–A7, E4 |
| 20–21 | Is 217 enough for a paired comparison; is there a test | No test on the number alone; power depends on the discordant pairs. Two tables, a recommended order of work, three caveats. | §7.2, §11, App. E5 |

---

## 5. Deliverables

### 5.1 Scripts and data files

The scripts are **not reprinted** in this record; the repository is their source.

| file (repo path) | role | written | edited | ran on the box in its final form? |
|---|---|---|---|---|
| `scripts/a8_emit_kge.py` | Reads the removed edges and checks their number. Anti-joins all edge tables to them on (`endpoint_key`, `relation`) and checks the count (GATE A). Builds the relation as label, two underscores, relation; checks the number of distinct relations (GATE B). Counts self-loops and, by setting, drops them. By setting, writes each undirected edge once or in both directions. Writes the triples as a tab-separated file without header, then a decisions file and a manifest. | 1, as a code block inside the how-to; the chat holds no file of it | — | Yes **[V]** (turn 2, App. C1), on its first run. |
| `scripts/a8_verify.py` | Reads the triples file back and the decisions file; runs five checks, G1–G5; ends with exit code 1 if any fails. | 1, as a code block inside the how-to | — | Yes **[V]** (turn 4, App. C2). |
| `scripts/a8_reachability.py` | Checks that GDS answers and that the database holds 21,733,867 relationships. Projects the whole graph without direction, runs WCC, and lists the drug nodes whose component holds no disease node; lists the drug nodes of degree 0. Two guards. Then counts the unreachable drugs in the whitelist and among each split's holdout positives, and writes the list with flags, a whitelist without the unreachable drugs, and a JSON file of counts. | 1, as an excerpt inside the how-to; 15, as a complete file (`/mnt/user-data/outputs/a8_reachability.py`) | — | Yes **[V]** (turn 16, App. C7), on its first run. The excerpt never ran. |

None of the three was run in the sandbox. The chat does not call them untested: the how-to
"ships two runnable scripts", and turn 15 offers "the complete, runnable version" **[V]**.

Settings, typed expectations and gates of `a8_emit_kge.py` **[V]** (script text, turn 1). The
script has no command-line options.

| name | value | effect |
|---|---|---|
| `CANON_EDGES`, `REMOVED` | `data/canon/canon_edges/*.parquet`, `data/holdout/removed_edge_ids.csv` | Inputs. |
| `OUT_TSV`, `DEC_JSON`, `MAN_JSON` | `data/kge_triples.tsv`, `data/manifest/a8_decisions.json`, `data/manifest/a8_manifest.json` | Outputs. |
| `REL_GRANULARITY` | `"composite"` | Recorded only; the script always builds the composite relation. |
| `UNDIRECTED` | `"single"` (or `"both"`) | `"both"` adds a swapped copy of every undirected edge that is not a self-loop. |
| `SELF_LOOPS` | `"drop"` (or `"keep"`) | `"drop"` removes rows whose two ends are the same node. |
| removed-file checks | columns `endpoint_key` and `relation` present; 79,949 rows (typed) | Stop: "A7 contract violated", "wrong holdout bundle". |
| GATE A | filtered rows = 21,733,867 (typed, `EXPECT_FILTERED`) | Stop on any difference. |
| GATE B | distinct composite relations = 50 (typed, `EXPECT_COMPOSITE`) | Stop on any difference. |
| self-loop count | 5,761 (typed, `EXPECT_SELFLOOPS`) | A `[A8] WARN` line on a difference; no stop. |

The five checks of `a8_verify.py` **[V]** (script text, turn 1):

| check | passes when |
|---|---|
| G1 "row count" | The file's row count equals `counts.emitted_triples` in the decisions file. |
| G2 "composite relations" | The file holds 50 distinct relations (typed); checked only for single orientation. |
| G3 "no DRG-DIS leakage" | No relation starts with `DRG_DIS__`. |
| G4 "self-loops dropped" | No row has the same head and tail (or, if kept, their number equals the recorded one). |
| G5 "all relations composite" | Every relation contains two underscores in a row. |

Inputs, typed expectation and guards of `a8_reachability.py` **[V]** (script text, turn 15):

| name | value | effect |
|---|---|---|
| connection | `bolt://localhost:7687`, user `neo4j`, password `retracerx`; projection name `okg_filtered` | — |
| inputs | the whitelist Parquet file, the three split files and the 13-drug file of §3.3 | A missing split file is skipped with a warning. |
| store check | relationship count = 21,733,867 (typed) | Stop: "the FILTERED variant is not the live store (wrong bind mount?)". |
| GDS check | `gds.version()` answers | Stop: "plugin not loaded". |
| GUARD 1 | every drug of degree 0 is in the unreachable set | Stop. |
| GUARD 2 | the unreachable set is larger than the edgeless set | A `WARN` line if the two are of equal size; silent otherwise. |
| pre-flight check | every drug of `holdout_positives_unscoreable_drugs.csv` is unreachable | Stop. |

The query that defines "unreachable" is reprinted in App. A3.

Files the scripts **generate**:

| file | contents |
|---|---|
| `data/kge_triples.tsv` | 21,728,106 rows of head, relation, tail, separated by tabs, without a header. The relation is the edge label as stored, two underscores, the relation name. |
| `data/manifest/a8_decisions.json` | The three settings, four counts, a note for Phase D — App. A4. |
| `data/manifest/a8_manifest.json` | Path, SHA-256 and row count of the triples file; the pattern of the edge files; path and SHA-256 of the removed-edges file — App. A4. |
| `data/holdout/a8_unreachable_drugs.parquet` | One row per unreachable drug (6,801): `okg_drug_id`, `in_whitelist`, `is_edgeless`, and one flag per split (`holdout_disease_cold`, `holdout_drug_cold`, `holdout_random`). |
| `data/holdout/candidate_whitelist_reachable.csv` | The rows of the whitelist whose drug is reachable (1,565). |
| `data/holdout/a8_reachability.json` | Method, GDS version, the counts, the two guard results, the whitelist policy — App. A4. |

No script was edited in the chat. The one change is from the excerpt of turn 1 to the complete
`a8_reachability.py` of turn 15, which adds: the query itself (the excerpt had a placeholder in its
place); the two start-up checks; the degree-0 query and both guards; the per-split counts; the
flags; the reachable whitelist; the JSON file.

### 5.2 Documents produced

Neither is reprinted in full.

| document | turn | what it is |
|---|---|---|
| `ReTraceRx_PhaseA_A8_HowTo.md` | 1 | A step-by-step guide to A8. Mapped below; its decision passages are in App. A1 and A2, its commands in App. D1–D5. Not revised after turn 1 (§8.5 #10). |
| `RETRACERX_PHASE_A_STATUS_updated_to_A8.md` | 19 | "A8 completion update": 218 lines of edits for the status document, by section, to be applied in place. Mapped below; decision content in App. A5–A7. The status document itself was not edited. |

**`ReTraceRx_PhaseA_A8_HowTo.md` (turn 1) — contents**

| part | content |
|---|---|
| Header | Reads alongside how-to v2 and the status document; "**the status document wins**". Goal: `data/kge_triples.tsv`, "the **only** Phase A Definition-of-Done item still outstanding". The project's [V]/[I]/[U] table. A note "What A8 is really doing" (App. A2). |
| §0 "Preconditions (all satisfied — confirm, don't re-run)" | Three inputs: the edge tables (labelled "filtered edges", described as "full, pre-filter"), the removed edges, the census. "**[V] Expected result: 21,733,867 triples** = 21,813,816 − 79,949." The session lines (App. D1). |
| §1 "The three decisions A8 must freeze *before* writing the file" | Relation granularity, undirected orientation, self-loops — App. A1, in full. |
| §2 "Emit the triples — `scripts/a8_emit_kge.py`" | "Write the gate first; read every expectation from a manifest/census, never from a sentence." The script. A paragraph on why the anti-join uses `endpoint_key`: a join on (`from`, `to`) would "**under-remove leakage with no visible symptom**". |
| §3 "Verify — `scripts/a8_verify.py`" | The script. Expected: "**G1** 21,728,106 · **G2** 50 · **G3** 0 · **G4** 0 · **G5** 0". |
| §4 "D35 — DIS-reachability & candidate-whitelist hygiene" | The problem; "**Do NOT probe this with per-drug bounded paths**". 4a: the container with the GDS plugin (App. D3), the WCC query (App. D4), the excerpt of `a8_reachability.py`. 4b: a two-hop proxy without the plugin, "fallback only" (App. D5). 4c: deliverable and whitelist policy, "[decide]" (App. A2). |
| §5 "Run order" | Three commands (App. D2) and the expected values: 21,728,106 triples, 50 relations, no `DRG_DIS__*`, no self-loops; the unreachable list "⊇ the 86 whitelist / 13 holdout edgeless floor". |
| §6 "Provenance caveat carried into Phase D (do not lose it)" | `sources_indirect` is empty on `ANA-GEN` and `DRG-DRG`; the triples carry no provenance; the circularity caveat of A5. |

**`RETRACERX_PHASE_A_STATUS_updated_to_A8.md` (turn 19) — contents.** § numbers in the first column
are the status document's own. The last column is later status: where the block's lines stand,
word for word, in the project doc `RETRACERX_PHASE_A_STATUS_COMPLETED.md` (§12.3 R1).

| block | lines | what it holds | in this record | later status: in the project doc |
|---|---|---|---|---|
| Opening | 1–24 | Title; "How to use this file" — the edits are to be applied in place; a table "Measured this stage" of 12 figures | App. A5, in full | Not there. |
| §1 status board | 28–52 | "Replace the A8 row and flip the DoD:"; the A8 row as complete; the header values; two DoD rows; "**Phase A Definition of Done: all ✅.**"; a warning on the deliverable count | App. A5, in full | The row, the DoD rows and the warning: lines 46 and 59–67. The header values are in its header table. |
| §3 decisions | 56–63 | D-A8-1, D-A8-2, D-A8-3; D35 as resolved | App. A6, in full | Lines 169–172. |
| §4 measured facts | 67–94 | Tables "A8 KGE triples" (6 rows) and "A8/D35 DIS-reachability" (9 rows); "Distinct drugs per split" | Figures in §6. Not reprinted. | Lines 333–358. |
| §5 inventory | 98–120 | Three scripts, with a sentence that they "supersede the STATUS §5 note" on the excerpt; two manifests; four data files; the A8 how-to | Listed in §5.1. Not reprinted. | Within lines 369–460. |
| §7 open items | 124–147 | The five A8 open items closed; "New forward contract → Phase D", four points | App. A6, in full | Lines 620–641. |
| §8 failure log | 151–160 | A8-2, A8-3; a closing paragraph | §8.1. Not reprinted. | Lines 716–721. |
| §10 changelog | 164–168 | One row dated 2026-07-26 | Not reprinted. | Line 835. |
| §6 / §C | 172–218 | Errata E28–E30, all OPEN; corrections C-1 to C-6 | App. A7, in full | Lines 531–533 and 837–872. |

The update has no block for the status document's §2 (environment) or §9 (run order).

### 5.3 Superseded within the chat — not reproduced

| superseded | replaced by |
|---|---|
| The excerpt of `a8_reachability.py` in the how-to (turn 1): a placeholder for the query; a check against the 13-drug file only | The complete script (turn 15). The how-to keeps the excerpt. |
| The how-to's container commands (turn 1): stop, then run | Stop, remove, run (turn 7, App. E1). The how-to keeps the first form. |
| The how-to's WCC query (turn 1, App. D4), which collects the node labels of every component | The script's query (turn 15, App. A3), which collects the components of the disease nodes. |
| The check of the excerpt, "no_path is a superset of edgeless", against the holdout's 13 drugs | GUARD 1 against all drugs of degree 0 in the database, plus the pre-flight check. |
| The expectation "on the order of **1–2 GiB**" for the projection (turn 11) | The estimate, 56 to 88 MiB (turn 12). |

---

## 6. Measured results

**[V]** from the user's pasted output (*box*) unless marked.

### 6.1 The triples — turn 2 (App. C1)

| item | value |
|---|---|
| Filtered edges (GATE A) | 21,733,867 |
| Distinct composite relations (GATE B) | 50 |
| Self-loops among the filtered edges | 5,761 — the difference the run prints; no warning line, so the count met the typed 5,761 **[I]** |
| Triples written | 21,728,106 |

Re-computed **[I]**: 21,813,816 − 79,949 = 21,733,867; 21,733,867 − 5,761 = 21,728,106.

### 6.2 The verify run — turn 4 (App. C2)

| check | printed |
|---|---|
| G1 | 21,728,106 == 21,728,106 |
| G2 | 50 == 50 |
| G3 | `DRG_DIS__*` rows = 0 |
| G4 | self-loops = 0 |
| G5 | bare-relation rows = 0 |

What each check can and cannot show is in §8.5 #1 and #4.

### 6.3 The database and GDS — turns 8, 10, 12 (App. C4–C6)

| item | value |
|---|---|
| GDS version installed | 2.13.11, fetched from `graphdatascience.ninja`; licence state "unlicensed" |
| Time of the container log | 2026-07-26 12:38:09 (+0000) |
| Database server | Neo4j 5.26.28 (in the result envelope) |
| Memory estimate for the undirected projection | "[56 MiB ... 88 MiB]"; upper bound 92,657,208 bytes — 88.4 MiB **[I]** |

### 6.4 Reachability — turn 16 (App. C7)

| item | value |
|---|---|
| Relationships in the database | 21,733,867 |
| Projection | 190,532 nodes / 43,467,734 relationships |
| Unreachable drug nodes, graph-wide | 6,801 |
| Drug nodes of degree 0 | 4,333 |
| GUARD 1 | passed |
| Pre-flight drugs (13) | all unreachable |
| Disease-cold holdout | 23 of 466 drugs unreachable |
| Drug-cold holdout | 16 of 318 |
| Random holdout | 20 of 480 |
| Whitelist | 135 of 1,700 unreachable; 1,565 left |

Re-computed **[I]**: 6,801 − 4,333 = 2,468 drugs with edges and no path to a disease; 2 ×
21,733,867 = 43,467,734; 190,531 + 1 = 190,532; 135 / 1,700 = 7.9%; 23 / 466 = 4.9%; 16 / 318 =
5.0%; 20 / 480 = 4.2%. The denominators 466, 318 and 480 are distinct drugs among each split's
positives, not pairs.

### 6.5 Gates that passed without printing anything **[I]**

| gate | passed in | implied |
|---|---|---|
| Removed-edges file: both columns present; 79,949 rows | the emit run | The file is A7's. |
| Self-loop count equals 5,761 | the emit run | No warning line. |
| `gds.version()` answers | the reachability run | It printed 2.13.11. |
| GUARD 2 | the reachability run | Silent when the two sets differ in size: 6,801 against 4,333. |
| No split file missing | the reachability run | Three split lines, no warning. |

### 6.6 Warnings and notices

| where | what |
|---|---|
| App. C4 | "GDS license state: unlicensed" and "GDS metrics disabled" — read at turn 9 as the free edition and switched-off telemetry. |
| App. C7 | A notification, twice, once per `gds.graph.drop` call: the field `schema` of that procedure is deprecated (status `01N03`). Read at turn 17 as cosmetic. |

### 6.7 Stated in the chat but not measured in it **[I]**

| statement | where | basis |
|---|---|---|
| The bare relation "would give ~33" relations | Turns 1, 19 | None shown. |
| 13 undirected labels; their counts after filtering | Turns 1, 5, 19 | The 13 is the status document's figure for the full graph. No count was made on the filtered edges. |
| 46,977 `PWY-GEN` and 327,924 `GEN-GEN` edges with `INTERACTS_WITH` | Turns 1, 19 | From the status document. |
| 86 edgeless whitelist drugs; 13 edgeless holdout drugs | Turns 1, 13, 17, 19 | From the A7 chat's check. This chat re-measured the graph-wide 4,333 and the 13, not the 86. |
| The database holds 190,531 graph nodes and one marker node | Turns 17, 19 | The projection's 190,532 is the only node count in the chat. |
| Which labels the 5,761 self-loops carry | — | Not looked at. |
| How many positive pairs fall on unreachable drugs | — | Not counted. |
