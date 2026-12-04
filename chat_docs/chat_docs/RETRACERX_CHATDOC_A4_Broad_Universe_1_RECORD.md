# ReTraceRx — Conversation record: A4 (Broad candidate universe) — Part 1 of 3: what happened

**What this is.** A record of one chat conversation in the `retracerx` project, written so that
(1) step A4 can be re-executed on a fresh machine without replaying the chat, and (2) the next
capability iteration can see every decision, limitation and deferred idea that came out of it.

**The record is in three parts:**

| part | file | contents |
|---|---|---|
| 1 | `RETRACERX_CHATDOC_A4_Broad_Universe_1_RECORD.md` (this file) | §0 reading guide · §1 identity · §2 outcome · §3 inputs · §4 turn log · §5 deliverables · §6 measured results |
| 2 | `RETRACERX_CHATDOC_A4_Broad_Universe_2_DECISIONS_RERUN.md` | §7 decisions · §8 problems and corrections · §9 open items · §10 re-run recipe · §11 enhancement hooks · §12 gaps and reconciliation |
| 3 | `RETRACERX_CHATDOC_A4_Broad_Universe_3_EVIDENCE.md` | App. A decision content of `a4_manifest.json` · App. C terminal output the user pasted · App. D one-off command · App. E texts that exist only as chat messages |

Section numbers run across Parts 1 and 2 and match the other conversation records, so "§10.2"
always means the same place. References of the form *App. C4* point into Part 3.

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
- **Files that are more decision than code are reprinted** in Part 3. For this chat that is the
  decision content of `a4_manifest.json` (the provisional rule, its status, the notes).
- **Documents the chat produced** (the status document and `KNOWN_ISSUES.md`, both extended to A4
  completion) are listed and mapped, not reprinted (§5.2).
- **Texts that exist only as chat messages** (the comparison of two versions of the join script;
  the reading of the run's counts) are reproduced in Part 3, App. E.

---

## 0. Reading guide

### Evidence tags used in this record

| tag | meaning here |
|---|---|
| **[V]** | Visible in the transcript — either output the user pasted, or text/code written in the chat. |
| **[I]** | Inferred by the documenter (reasoning, re-computation, or a check run while documenting). Not stated in the chat. |
| **[U]** | Not recoverable from the transcript (an attachment whose content was not stored, or a run with no output in the chat). |

The project's own [V]/[I]/[U] letters mean *verified against real data / inferred / unverified*.
Inside quoted project material the letters keep that meaning; everywhere else in this record they
describe **evidence for this record**.

Where it matters, a second marker says **where a result was produced**: *box* = the EC2 machine
against the real data · *sandbox* = the assistant's own authoring environment (in this chat it only
searched and syntax-checked the script there; it never ran it on data).

### Jargon (defined once)

| term | meaning |
|---|---|
| OptimusKG (OKG) | The biomedical knowledge graph the project builds on. Its nodes carry type codes: `DRG` drug, `GEN` gene, `DIS` disease. |
| Broad Repurposing Hub | A curated list of drugs with clinical phase, targets and indications. It ships as two files: a *drug* file (one row per compound) and a *sample* file (one row per physical vial of a compound). `pert_iname` is its drug-name key. |
| Launched | Broad's clinical phase for a marketed drug. |
| candidate universe / whitelist | The set of graph drug nodes the system is allowed to propose: here, Launched Broad compounds that can be matched to a node. |
| InChIKey / salt form | A 27-character fingerprint of a chemical structure, used to match Broad compounds to graph drugs. The same drug as different salts has different InChIKeys; 148 Broad compounds carry more than one. |
| key reach | The share of one source's records that find a match in the other by a given key. |
| LCC | *Largest connected component*: the biggest part of the graph in which every node can reach every other. 1,167 nodes (982 of them drugs) lie outside it; step A3 listed them in `a3_lcc_excluded.parquet`. |
| degree | The number of edges touching a node. |
| join (inner, left, anti) | Matching rows of two tables on a key. *Inner* keeps matches only; *left* keeps every row of the first table; *anti* keeps rows of the first table that have no match. |
| collision / collapse rule | A *collision* is one InChIKey shared by more than one graph node. A *collapse rule* picks one node to stand for the group. |
| provisional / ratify | *Provisional*: applied but not yet fixed as a project decision. To *ratify* is to confirm it later (here, at step A6). |
| HGNC / Ensembl | Two gene-naming schemes: HGNC gives symbols (`NOS1`); Ensembl gives IDs (`ENSG…`). Broad's targets are HGNC symbols; graph genes are Ensembl IDs carrying a `symbol` field. |
| target | The gene (protein) a drug acts on. |
| indication | The disease a drug is used for. |
| `is_approved` | A field inside each graph drug's properties saying whether the graph's sources consider it approved. |
| holdout / inference exclusion | The *holdout* is the set of known drug–disease pairs set aside for testing (step A7). The *inference exclusion* is the set of already-known pairs the system must not propose as new. |
| gate / preflight | A *gate* stops a script (non-zero exit) when a measured value is not what was expected. A *preflight* checks that input files exist before any work starts. |
| manifest / SHA-256 / pin | A *manifest* is a small JSON file recording what was read and produced. SHA-256 is a fingerprint of a file's bytes. To *pin* is to fix exactly which bytes are used. |
| Parquet / Polars | A column-oriented table file format / the DataFrame library used to read it. |
| `explode` | A Polars operation that turns a row holding a list into one row per list item. |
| deprecation warning | A message that a library's behaviour will change in a future version. Not an error. |
| status document / how-to | The project's living record of what is true after each step (`RETRACERX_PHASE_A_STATUS…`) / its step-by-step guide (`…HowTo_v2`). D-numbers are decisions and E-numbers are errata in the status document. |
| Neo4j / Docker | The graph database loaded at step A3 / the container system it runs in. Not used in A4. |

---

## 1. Identity

| | |
|---|---|
| Chat title | "A4 step-by-step instructions and code" |
| Link | https://claude.ai/chat/5689db14-3c0c-468c-8151-1b05031edaf6 |
| Chat last updated | 2026-07-25 11:59 UTC **[V]** |
| Work on the box | No paste carries a timestamp. The changelog line the assistant wrote into the status document at turn 19 is dated 2026-07-25 **[V]**. |
| Size | 22 turns (11 user, 11 assistant), numbered 0–21. Read end to end. |
| Stage | Phase A (Data Foundations), step **A4** — Broad candidate universe, drug→target reference, known-indication annotation. Turns 18–21 extend two project documents to A4 completion. |
| Depends on | **A2** (`canon_nodes.parquet`, `canon_edges/`, the pinned Broad files, `a4_broad_join.py`, `broad_manifest.json`); **A3** (`a3_lcc_excluded.parquet`); the status document as of the end of A3, uploaded to the chat; how-to v2. |
| Feeds | **A6** (the provisional collapse rule and `a4_inchikey_collisions.parquet` to ratify); **A7** (`candidate_whitelist` for the frozen bundle; the inference-exclusion rule); the write-up (approval disagreement; coverage figures). |

---

## 2. Outcome in brief

- **Candidate whitelist built**: `data/canon/candidate_whitelist.parquet`, **1,700** graph drug
  nodes, keyed on the node ID (`okg_drug_id`). From 2,718 Launched Broad compounds, 1,713 compounds
  remain mapped after 21 nodes outside the LCC are dropped.
- **Drug→target reference built**: `data/canon/drug_targets.parquet`, 16,015 rows; 66 distinct
  target symbols found no gene.
- **Known indications are not mapped from Broad's free text.** The graph's own indication edges are
  the keyed set (A7 removes them); Broad's text is kept as an annotation file only.
- **Approval cross-check measured**: 345 whitelist nodes have a graph `is_approved` value other than
  true (about 20%). Recorded, not reconciled.
- **The Broad table had to be rebuilt.** `broad_compounds.parquet`, listed as an A2 output, was not
  on disk. It was rebuilt with the A2 chat's own `a4_broad_join.py`, after the assistant's
  reconstruction of that script — written from the status document's description, not from the
  original — was compared with the real one and discarded.
- **A status-document figure was wrong**: Broad has **7,540** compounds; 7,236 is the number with
  any InChIKey. Raised as erratum E21.
- **The rule for nodes sharing an InChIKey is provisional** (most edges, then approved, then lowest
  ID). 34 "collision groups" were reported; A6 was to ratify.
- **Three failures on the way** (missing input; a duplicate column; a keyword the installed Polars
  lacks), each a loud stop (§8.1).
- **Written in the chat**: one script (`a4_candidate_universe.py`, four rounds of edits); one
  discarded script; the status document and `KNOWN_ISSUES.md` extended to A4 completion.
- **Left open**: the collapse rule; the 66 unmatched symbols; whether the script's last version ran
  (no output of it is in the chat).

---

## 3. Inputs

### 3.1 Files and context the user supplied

| turn | what | recoverable? |
|---|---|---|
| 0 | `RETRACERX_PHASE_A_STATUS.md` (upload; read at turn 1 from `/mnt/user-data/uploads/`) — the status document as of the end of A3, 474 lines | **[U]** as a file. The passages edited at turn 19 are quoted there. The project holds its later descendant, `RETRACERX_PHASE_A_STATUS_COMPLETED.md` (end of A8). |
| 0 | The project file `ReTraceRx_PhaseA_Data_Foundations_HowTo_v2` (named in the request) | In the project. No call reading it is visible in the chat **[I]**; the reply's snippets follow its A4 section. |
| 4 | Four file paths on the box, typed into the message | **[V]** App. C1. |
| 8 | The real `a4_broad_join.py` from the A2 chat (the reply speaks of "the uploaded A2 script") | **[U]** No upload or read call is visible in the stored turn. The script is described in the A2 conversation record. |
| 20 | `KNOWN_ISSUES_A3.md` (upload; read at turn 21) — the known-issues document as of the end of A3, 735 lines | **[U]** as a file. The passages edited at turn 21 are quoted there. |

### 3.2 The user's 11 messages

Instruction messages word for word; terminal output is in Appendix C (Part 3).

| turn | message |
|---|---|
| 0 | "Provide step by step instructions including any code/scripts required for A4. Use project file ReTraceRx_PhaseA_Data_Foundations_HowTo_v2 as well as uploaded RETRACERX_PHASE_A_STATUS file for context." |
| 2 | "does it need docker/neo4j spun up?  If so provide commands.  Answer briefly if no spin up required" |
| 4 | "Some issues with filenames and paths:" + four paths + "Error message running the script:" + a traceback (App. C1) |
| 6 | "Provide a4_broad_join?" |
| 8 | "found the broad_join script in A2.  Do a check and return a bulleted brief list if there are any changes from what has been written in the previous response" |
| 10 | Output of `a4_broad_join.py` (App. C2) |
| 12 | A traceback + "from running the latest candidate universe script" (App. C3) |
| 14 | Six warnings, the counts, and the closing `[OK]` line (App. C4) |
| 16 | A traceback (App. C5) |
| 18 | "Update (extend) RETRACERX_PHASE_A_STATUS.md document to A4 completion. Point out any errors or inconsistencies in previous points if needed as separate points" |
| 20 | "Update (extend) this known issues document to A4 completion. Point out any errors or inconsistencies in previous points if needed as separate points" |

### 3.3 State inherited from earlier steps (as the chat relied on it)

| fact | value | source in the chat |
|---|---|---|
| Repo directory on the box | `/home/ec2-user/retracerx` | App. C1 |
| Canonical nodes | `data/canon/canon_nodes.parquet`, 190,531 rows; `inchi_key`, `symbol`, `name` promoted; `properties_json` kept | turn 1 |
| Canonical edges | `data/canon/canon_edges/*.parquet` | script text |
| Nodes outside the LCC | `data/manifest/a3_lcc_excluded.parquet`, 1,167 rows, 982 of them `DRG` | turns 1, 4 |
| Broad raw files | `data/sources/repo-drug-annotation-20200324.txt`, `data/sources/repo-sample-annotation-20240610.txt`; pinned in `data/manifest/broad_manifest.json`, both `!File_date` 8/18/2025 | turns 4, 10 |
| Broad table | `data/canon/broad_compounds.parquet` — listed by the status document as an A2 output; **not on disk** | turn 4 |
| Frozen figures | 2,718 Launched; 1,734 reach a graph node by InChIKey (63.8%); 984 reach none; 148 compounds with more than one InChIKey; gene `symbol` on 99.68% of `GEN` | turn 1 |
| Errata taken as given | E13 (salted keys), E14/E18 (keys shared by nodes; "69 true duplicate groups"), E16 (the 982 have edges; exclude by the A3 file, not by degree) | turn 1 |
| Environment | `.venv-data`, Python 3.12, Polars 1.42.1 | App. C1; turn 17 |

---

## 4. Turn log

One row per exchange (user turn → assistant reply). "→" points to where the substance is recorded.

| turns | user asked / supplied | what the reply did | → |
|---|---|---|---|
| 0–1 | A4 steps and scripts, using how-to v2 and the uploaded status document | Read the status document ("the authoritative source where it disagrees with the how-to"). What A4 inherits; five corrections "to internalise before writing code"; steps (a) whitelist, (b) drug→target, (c) known indications; cross-check; licensing. Wrote `a4_candidate_universe.py` as "one runnable, gated script". Three points for A6 and A7. | §5.1, §7 |
| 2–3 | Does it need Docker or Neo4j? | "No. A4 is pure Polars over frozen Parquet files". The container should stay stopped. | §10.1 |
| 4–5 | Paths on the box; `FileNotFoundError` for `broad_compounds.parquet` | "isn't a path typo on my side": the file "evidently wasn't persisted (or the box was reset)". Look for it; otherwise rebuild with `a4_broad_join.py` — "don't hand-roll the drug⋈sample join inside A4". Added an input preflight. | §8.1 A4-1, App. D1 |
| 6–7 | "Provide a4_broad_join?" | Wrote "a faithful reconstruction" of the A2 script, with hard gates on 22,612 / 7,236 / 2,718 and a manifest write. Said two things were "reconstructed from the documented facts rather than the original source". | §5.3, §8.1 A4-4 |
| 8–9 | Found the real script; asks for the differences | Six differences; the one "that bites": the reconstruction would overwrite `broad_manifest.json`. "Net: discard my `a4_broad_join.py`, run the uploaded one". | App. E1 |
| 10–11 | Output of the real script: 7,540 compounds | "Run is healthy". "7,540 vs 7,236 — a label error in STATUS, not a data problem." The discarded reconstruction "would have false-FATAL'd". | §6.1, §8.3 |
| 12–13 | `DuplicateError` on `inchikeys` | The salt branch selected the column twice; and after `explode` it would clash with the other branch's list column. Mapping block rewritten so both branches share one layout. | §8.1 A4-2 |
| 14–15 | Run completes: six warnings and the counts | "The run succeeded". Reads each count against the frozen figures. "A4 is complete." Patches three kinds of warning and pins `empty_as_null=True` on one call. | §6.2, App. E2 |
| 16–17 | `TypeError`: no such keyword | The installed Polars does not accept it; reverted. Of the two remaining warnings: "They're benign". Offers a larger change to silence them. | §8.1 A4-5 |
| 18–19 | Extend the status document to A4 completion, with inconsistencies as separate points | 14 edits: A4 complete; decisions D18, D19; Broad line corrected; an A4 facts block; errata E21, E22; failure log A4-1 … A4-5; run order; changelog. | §5.2 |
| 20–21 | Extend the known-issues document the same way | New sections 21–23 and a "Corrections to earlier sections (from A4 measurement)" block of five points. | §5.2 |

---

## 5. Deliverables

### 5.1 Scripts and data files

The scripts are **not reprinted** in this record; the repository is their source.

| file (repo path) | role | written | edited | ran on the box in its final form? |
|---|---|---|---|---|
| `scripts/a4_candidate_universe.py` | Reads `broad_compounds.parquet`, `canon_nodes.parquet`, `a3_lcc_excluded.parquet` and (for node degrees only) `canon_edges/`. (a) Launched compounds joined to graph drugs on InChIKey, with a second path for compounds that have several keys; nodes outside the LCC removed by anti-join on `id`; nodes sharing a key collapsed to one; one row per node → `candidate_whitelist.parquet`. (b) Every Broad compound's targets joined to gene `symbol` → `drug_targets.parquet`. (c) Broad's `indication`, `disease_area`, `moa` text → `broad_known_indications.parquet`. Also a collision report, an approval cross-check and `a4_manifest.json`. Two closing gates: the whitelist has one row per node; no LCC-excluded node is in it. No command-line options. | 1 | 5, 13, 15, 17 | The turn-13 version ran **[V]** (turn 14, App. C4). The final version (after turns 15 and 17) has no output in the chat **[U]**; the reply says the numbers "will be identical". |
| `scripts/a4_broad_join.py` — the A2 chat's script | Builds `broad_compounds.parquet` from the two raw Broad files. Not written here; described in the A2 conversation record. | — (A2 chat) | — | Yes **[V]** (turn 10, App. C2). |

Constants and gates in `a4_candidate_universe.py` **[V]** (script text):

| name | value | effect |
|---|---|---|
| `EXPECT_LAUNCHED` | 2718 | Hard gate: stops if the number of Launched compounds differs. |
| `EXPECT_MAPPED_MIN` | 1700 | Warning only, if fewer compounds map. |
| `EXPECT_UNSCOREABLE` | 984 | **Written into the manifest as a constant**; nothing in the script measures it. |
| `GEN_SYMBOL_COVERAGE` | 0.9968 | Hard gate: stops if measured coverage falls more than 0.01 below. |
| `COLLAPSE_RULE` | `"degree_desc > is_approved_desc > id_asc"` | The provisional rule, recorded in the manifest. |
| preflight (turn 5) | — | Stops with a named fix if `broad_compounds.parquet` is missing; lists any other missing input. |
| closing gates | — | Whitelist one row per `okg_drug_id`; no row of `a3_lcc_excluded.parquet` in the whitelist. |

Files the script **generates**:

| file | contents |
|---|---|
| `data/canon/candidate_whitelist.parquet` | One row per graph drug node: `okg_drug_id`, `name`, `inchi_key`, `is_approved`, `clinical_phase`, `pert_iname`, `map_via` (`inchi_key` or `salt_fallback`) |
| `data/canon/drug_targets.parquet` | `pert_iname`, `inchi_key`, `hgnc_symbol`, `okg_gene_id` — one row per compound and target symbol, **all clinical phases**, kept whether or not a gene matched |
| `data/canon/broad_known_indications.parquet` | `pert_iname`, `inchi_key`, `indication`, `disease_area`, `moa` — annotation only |
| `data/manifest/a4_inchikey_collisions.parquet` | For every InChIKey that occurs on more than one mapped row: `inchi_key`, `id`, `name`, `is_approved`, `degree`, `chosen` |
| `data/manifest/a4_approval_crosscheck.parquet` | Whitelist nodes counted by their `is_approved` value |
| `data/manifest/a4_manifest.json` | `stage`; SHA-256 of the three inputs and five outputs; `counts`; `collapse_rule`; `collapse_rule_status`; `notes` — decision content in App. A1 |

Rebuilt in this chat by the A2 script: `data/canon/broad_compounds.parquet` — 7,540 rows, 16 columns
(App. C2).

What each edit to `a4_candidate_universe.py` changed:

| turn | change | why |
|---|---|---|
| 5 | New `preflight()`: checks the three input files exist; for a missing Broad table it prints the search command and the rebuild command. | §8.1 A4-1. |
| 13 | The whitelist mapping block rewritten. The main path now carries only `pert_iname`, `clinical_phase`, `inchi_key`. The salt path selects those plus `inchikeys`, explodes the list, joins each key to the graph drugs, sets `inchi_key` to the matching key and **drops `inchikeys`**, so both paths have the same columns. | §8.1 A4-2: the column was selected twice; and after the explode it would have been a text column clashing with the other path's list column. |
| 15 | Node IDs and duplicate keys passed to `is_in` as plain lists; `collect(engine="streaming")` instead of `collect(streaming=True)`; `empty_as_null=True` added to the `json_path_match` call. | To silence the warnings of the turn-14 run. |
| 17 | The `empty_as_null=True` argument removed again. | §8.1 A4-5. |

In the sandbox the assistant searched the file for leftover names (turn 13) and byte-compiled it
(turns 15, 17). No run against data, real or synthetic, appears in the chat **[I]**.

### 5.2 Documents produced

Not reprinted. Both are project documents; the project holds later versions of the first.

| document | turn | what it is |
|---|---|---|
| `RETRACERX_PHASE_A_STATUS.md` — extended to A4 completion | 19 | The uploaded end-of-A3 version with 14 edits; 474 → 527 lines. Mapped below. |
| `KNOWN_ISSUES.md` — extended to A4 completion | 21 | The uploaded `KNOWN_ISSUES_A3.md` with 5 edits; 735 → 874 lines. Mapped below. |

**Status document (turn 19) — what changed** (§ numbers in the first column are that document's own)

| part | change |
|---|---|
| Header | "Last updated" end of A3 → end of A4; A4 added to "Stages complete"; "Next" → A5 |
| §1 status board | A4 → complete, with deliverables and gate; A5 → next; the "Broad whitelist + drug→target mapped" line of the Definition of Done → done (1,700 nodes, 16,015 edges) |
| §3 decisions | **D18** and **D19** added — §7.1 of this record |
| §4 facts | The Broad line rewritten: "22,612 samples / **7,540 compounds** (~3.0 vials each …) · 2,718 Launched · **7,236 (96.0%) carry any InChIKey** · 18 compounds have no sample row … 148 … Of the 2,718 Launched, **2,548 (93.7%) carry a key**; **984 are unscoreable vs OKG**", marked as superseding "7,236 compounds". New block "A4 whitelist & drug→target" with the ten counts of §6.2 and a note on each |
| §5 inventory | Manifests: `a4_manifest.json`, `a4_inchikey_collisions.parquet`, `a4_approval_crosscheck.parquet`; `broad_manifest.json` noted "read-only in A4 … **not overwritten**". Data: `broad_compounds.parquet` "**rebuilt at A4** (A2 output was not persisted; see A4-1)"; the three A4 outputs. Scripts: `a4_candidate_universe.py` |
| §6 errata | **E21** ("Broad compound count is 7,540, not 7,236") and **E22** ("Three A4 counts are frequently over-read; the whitelist is 1,700 nodes") added; two rows added to "Superseded beliefs" |
| §7 open items | A6 open rule 1 now says A4 applied a provisional rule "to the 34 groups that touch a Launched compound" and that A6 must ratify or replace it; rule 2 notes A4's salt path joins on any key but the rule is still A6's; new block "A4 → A6/A7" (three points) |
| §8 failure log | **A4-1 … A4-5** added; the "pattern" paragraph rewritten ("biting a *fourth* time … gate on the census/file, never on a number copied from a sentence") |
| §9 run order | "Immediate next: A5"; A4 marked done; "A4 run order (for reproduction)" — the two commands of §10.2 |
| §10 changelog | A row dated **2026-07-25** for A4 |

**`KNOWN_ISSUES.md` (turn 21) — what changed** (§ numbers are that document's own)

| part | change |
|---|---|
| Introduction | Sections 21–23 attributed to "the **A4 build**"; the A4 manifests added to the evidence list |
| Status block | "**A4 status: complete.**" placed above the A3 block, ending "A4's measurements correct §14's compound count (7,540, not 7,236) and re-scope §15's 63.8%" |
| new §21 | "The Broad candidate universe is 1,700 nodes — not 1,734, 982, or 984": the four integers in a table; a two-step reconciliation; the provisional rule; the salt path; the gate |
| new §22 | "Drug→target is a plain join now — 16,015 edges, 66 unmatched symbols" |
| new §23 | "Broad `Launched` and OKG `is_approved` disagree on ~20% of the whitelist" |
| new block | "Corrections to earlier sections (from A4 measurement)", five points: §14's "7,236 compounds" is the with-key subset; §15's 63.8% is the reach before the LCC step, not the whitelist; §16 rule 1 "exercised, still A6's to freeze"; §17's remedy "confirmed live" (the anti-join drops 21; "a degree filter would have dropped **0**"); §14's implication that the Broad table exists is stale |
| Cross-references | "A4's collapse rule is **not yet frozen**"; the A4 files added to the measurements list |

### 5.3 Superseded within the chat — not reproduced

| superseded | replaced by |
|---|---|
| **The reconstructed `a4_broad_join.py`** (turn 7). Written from the status document's description, not from the original. It differed from the real script in six ways (App. E1); in particular it stopped unless the compound count was exactly 7,236, and it wrote `broad_manifest.json`. Never run. | The real script from the A2 chat (turn 9: "discard my `a4_broad_join.py`"). |
| `a4_candidate_universe.py` as first written (turn 1), without a preflight and with the duplicate-column fault | the turn-5 and turn-13 edits |
| `a4_candidate_universe.py` with `empty_as_null=True` (turn 15) | the turn-17 revert |

---

## 6. Measured results

**[V]** from the user's pasted output (*box*) unless marked.

### 6.1 Rebuilding the Broad table — turn 10 (App. C2)

| item | value |
|---|---|
| Drug file | 7,540 rows, `!File_date` 8/18/2025 |
| Sample file | 22,612 rows, `!File_date` 8/18/2025 |
| Output | `data/canon/broad_compounds.parquet` — 7,540 compounds, 16 columns |
| Compounds with at least one InChIKey | 7,236 of 7,540 — 96.0% **[I]** |
| Compounds with no sample row | 18 |
| Compounds with more than one InChIKey | 148 |
| Launched compounds | 2,718, of which 2,548 with a key — 93.7% **[I]** |
| Samples per compound | 22,612 / 7,540 = 3.0 **[I]** |

The 16 columns: `pert_iname`, `clinical_phase`, `moa`, `target`, `disease_area`, `indication`,
`n_samples`, `inchikeys`, `smiles_list`, `broad_ids`, `pubchem_cids`, `vendors`, `deprecated_ids`,
`n_inchikeys`, `targets`, `inchi_key`.

### 6.2 The A4 run — turn 14 (App. C4)

The right-hand column says what each number counts, from the script text **[V]**.

| key in the output | value | what it counts |
|---|---|---|
| `launched_compounds` | 2,718 | Broad compounds with `clinical_phase == "Launched"` |
| `mapped_compounds` | 1,713 | Distinct `pert_iname` among mapped rows **after** the LCC anti-join |
| `unscoreable_launched` | 984 | The constant `EXPECT_UNSCOREABLE` — not measured in this run |
| `whitelist_nodes` | 1,700 | Rows of the whitelist = distinct graph node IDs |
| `lcc_excluded_dropped` | 21 | Distinct node IDs before the LCC anti-join minus after |
| `inchikey_collision_groups` | 34 | Distinct InChIKeys that occur on more than one mapped row |
| `drug_target_edges` | 16,015 | Rows of `drug_targets.parquet` |
| `unmatched_target_symbols` | 66 | Distinct target symbols with no matching gene |
| `gen_symbol_coverage` | 0.9968 | `GEN` nodes with a `symbol`, over all `GEN` nodes (measured) |
| `approval_disagreement_nodes` | 345 | Whitelist rows whose `is_approved` text is not `"true"` |

Ratios **[I]**: 1,713 / 2,718 = 63.0%; 345 / 1,700 = 20.3%.

How the reply reconciled these with the frozen figures is in App. E2; what the output does and does
not show of that reconciliation is in §8.5.

### 6.3 Warnings in the turn-14 run (App. C4)

Six `DeprecationWarning` lines, no error:

| lines | message | later treatment in the chat |
|---|---|---|
| 148, 186 — the two `.explode(...)` calls | "In Polars 2.0, the default behavior for `empty_as_null` will change to `False`" | Attributed by the reply to `json_path_match`; the fix failed (turn 16) and was reverted. Left in place. See §8.5 #1. |
| 81, 68, 92 — `is_in(...)` | "`is_in` with a collection of the same datatype is ambiguous and deprecated" | Patched at turn 15 (plain lists). |
| 68 — `collect(streaming=True)` | "the `streaming` parameter was deprecated in 1.25.0; use `engine` instead" | Patched at turn 15. |
