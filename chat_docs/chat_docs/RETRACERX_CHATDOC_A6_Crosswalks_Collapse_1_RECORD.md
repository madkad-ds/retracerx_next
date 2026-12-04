# ReTraceRx — Conversation record: A6 (crosswalks and collapse rules) — Part 1 of 5: what happened

**What this is.** A record of one chat conversation in the `retracerx` project, written so that
(1) step A6 can be re-executed on a fresh machine without replaying the chat, and (2) the next
capability iteration can see every decision, limitation and deferred idea that came out of it.

**The record is in five parts:**

| part | file | contents |
|---|---|---|
| 1 | `RETRACERX_CHATDOC_A6_Crosswalks_Collapse_1_RECORD.md` (this file) | §0 reading guide · §1 identity · §2 outcome · §3 inputs · §4 turn log · §5 deliverables · §6 measured results |
| 2 | `RETRACERX_CHATDOC_A6_Crosswalks_Collapse_2_DECISIONS_PROBLEMS.md` | §7 decisions · §8 problems and corrections · §9 open items |
| 3 | `RETRACERX_CHATDOC_A6_Crosswalks_Collapse_3_RERUN_GAPS.md` | §10 re-run recipe · §11 enhancement hooks · §12 gaps and reconciliation |
| 4 | `RETRACERX_CHATDOC_A6_Crosswalks_Collapse_4_EVIDENCE_DECISIONS_OUTPUT.md` | App. A decision content (`a6_decisions.json`, `a6_coverage.json`, the decision sections of the A6 how-to, D23–D28, E23–E25, the resolved open rules, the failure-log rows) · App. C terminal output the user pasted · App. D one-off commands |
| 5 | `RETRACERX_CHATDOC_A6_Crosswalks_Collapse_5_EVIDENCE_CHAT_TEXTS.md` | App. E texts that exist only as chat messages |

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
  decision content of `a6_decisions.json` and `a6_coverage.json`, the decision sections of the A6
  how-to, the six decisions and three errata as first written, the open rules as resolved, and the
  failure-log rows.
- **Documents the chat produced** (a how-to for A6; the status document extended to A6
  completion) are listed and mapped, not reprinted (§5.2).
- **Texts that exist only as chat messages** (the seven replies that explain the rules, read each
  run's output, and argue about what "ratified" should mean) are reproduced in Part 5, App. E.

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
wrote files there and checked that the four scripts compile; it never ran one against data).

### Jargon (defined once)

| term | meaning |
|---|---|
| OptimusKG (OKG) | The biomedical knowledge graph the project builds on. Node type codes: `DRG` drug, `DIS` disease. Every node has an `id` that is unique across the graph. |
| crosswalk / `drug_xwalk`, `disease_xwalk` | A lookup table from one identifier system to another. The two tables this step emits list every drug node and every disease node (OBA nodes left out) with the outside identifiers it carries. |
| collapse rule / representative / collapse map | When one outside key matches several graph nodes, a *collapse rule* picks one of them — the *representative* — by a fixed order of tie-breaks. A *collapse map* is the resulting table: one chosen node per key. |
| InChIKey / same-key group (collision group) | An InChIKey is a 27-character fingerprint of a chemical structure. A *same-key group* is a set of drug nodes that share one InChIKey. |
| salt form / `inchikeys` / connectivity block | The same drug as different salts has different InChIKeys. A Broad compound with several keys carries them in a list, `inchikeys`, and has an empty single `inchi_key`. The *connectivity block* is the first 14 characters of an InChIKey — the same for every salt of one molecule. |
| Broad / `pert_iname` / Launched | The Broad Institute's Drug Repurposing Hub, the project's list of candidate drugs. `pert_iname` is its compound name; *Launched* is its `clinical_phase` value for marketed drugs. |
| whitelist | `candidate_whitelist.parquet`: the 1,700 graph drug nodes that step A4 matched to Launched Broad compounds — the drugs the system may propose. |
| Launched-touching | Said of a same-key group whose key belongs to a Launched Broad compound. |
| provisional rule / ratify / replace | A4 needed a collapse rule before A6 existed and applied one *provisionally*. To *ratify* it is for A6 to adopt it as final; to *replace* it would mean rebuilding the whitelist. |
| degree / "most edges" | The number of edges at a node. |
| `is_approved` | A yes/no field inside a drug node's properties. |
| LCC / LCC-excluded / island | *Largest connected component*: the main body of the graph. 1,167 nodes (982 of them drugs) lie outside it in small *islands*, listed in `a3_lcc_excluded.parquet`. |
| ChEMBL | The chemical database that supplies 92% of the graph's drug nodes. |
| repoDB / DrugBank ID / `source_ids` | repoDB is the public dataset of drug–disease pairs behind the gold set (step A5). Its drug key is a DrugBank ID (shape `DB00341`), which the graph holds in `source_ids`, an unlabelled list inside each drug node's properties. |
| UMLS CUI / `umls_cui` / `concept_ids` / `umls_cui_xrefs` | A CUI is a code for one medical concept; it is repoDB's disease key. Graph disease nodes carry it in the column `umls_cui`. `concept_ids` is a secondary field in a node's properties; `umls_cui_xrefs` holds CUIs collected from cross-references at step A2. |
| native key | The project's word for a key read from the graph's own column (here `umls_cui`), as against one reached through another field. |
| reach | How many of one source's distinct identifiers find a match in the graph. |
| EFO / MONDO / OBA / `id_prefix` | EFO and MONDO are two disease naming schemes; some diseases exist as two nodes, one from each. OBA (Ontology of Biological Attributes) nodes are traits and measurements stored under `DIS`. `id_prefix` is a column with the part of an ID before its separator; it is empty on 40% of nodes. |
| gold set / pair / holdout / double-count | The reference (drug, disease) pairs used for scoring (A5); the *holdout* is the part set aside for testing (A7). A pair is *double-counted* when its disease exists as two nodes and nothing merges them. |
| superset / denominator / drift | A *superset* contains another set. A *denominator* is the total a count is taken out of ("19 of 49": 49). *Drift* is a change in data or rule between two runs. |
| gate / guard / FATAL / WARN | A *gate* or *guard* checks a measured value. A `FATAL` line stops a script (non-zero exit); a `WARN` line does not. `a6_verify.py` prints `PASS` or `FAIL` for each gate. |
| manifest / SHA-256 | A *manifest* is a small JSON file recording what was read and produced. SHA-256 is a fingerprint of a file's bytes. |
| join (inner, left, anti) / fan-out | Matching rows of two tables on a key. *Inner* keeps matches only; *left* keeps every row of the first table; *anti* keeps the rows of the first table that have no match. A join *fans out* when one row matches several. |
| Parquet / Polars / `explode` | A column-oriented table file format / the DataFrame library used to read it / its operation that turns a row holding a list into one row per list item. |
| deprecation warning | A message that a library's behaviour will change in a future version. Not an error. |
| Neo4j | The graph database the graph was loaded into at step A3. No A6 script uses it. |
| status document / how-to / failure log | The project's living record of what is true after each step (`RETRACERX_PHASE_A_STATUS…`) / its step-by-step guide (`…HowTo_v2`) / the status document's list of things that went wrong, with IDs such as A6-2. D-numbers are decisions and E-numbers are errata in the status document. |
| "prose treated as measurement" | The project's name for a recurring mistake: a number copied from a sentence in a document is used as if it had been measured. |

---

## 1. Identity

| | |
|---|---|
| Chat title | "A6 step by step instructions with code" |
| Link | https://claude.ai/chat/8eb6bbb2-2ba6-4750-85c7-54a5a7f5c2ca |
| Chat last updated | 2026-07-26 02:47 UTC **[V]** |
| Work on the box | No paste carries a timestamp. The changelog row the assistant wrote into the status document at turn 17 is dated 2026-07-26 **[V]**. |
| Size | 18 turns (9 user, 9 assistant), numbered 0–17. Read end to end. |
| Stage | Phase A (Data Foundations), step **A6** — crosswalk tables and collapse rules. Turns 16–17 extend the status document to A6 completion. |
| Depends on | **A2** (`canon_nodes.parquet`, `canon_edges/`, `a2_canon_manifest.json`); **A3** (`a3_lcc_excluded.parquet`); **A4** (`broad_compounds.parquet`, `candidate_whitelist.parquet`, `a4_inchikey_collisions.parquet`); **A5** (`repodb_pairs.parquet`, `repodb_resolved.parquet`); the status document as of the end of A5, uploaded to the chat; how-to v2. `a6_keys.json` is named as an input but no A6 script reads it **[I]**. |
| Feeds | **A7** (the disease collapse map, to be applied before the holdout is keyed; the two crosswalks); the write-up (the 49% disease boundary); and, by later documents, Phase B and Phase D (§12.3). |

---

## 2. Outcome in brief

- **Two crosswalks emitted**, both keyed on the graph node ID: `drug_xwalk.parquet` (**16,766**
  rows, one per drug node; 6,590 carry a DrugBank ID; 3,395 carry a Broad name) and
  `disease_xwalk.parquet` (**25,348** rows, OBA nodes left out).
- **Two collapse maps written**: one chosen node for each of **75** same-InChIKey drug groups, and
  one for each of **21** CUIs that sit on more than one disease node. A third rule (salt forms) is
  recorded as text only.
- **Disease reach re-measured at 717 of 1,462** and written down as the new frozen value;
  erratum E23 is marked resolved by a ruling that `concept_ids` does not count as a native key.
  The ruling was written before any run, and nothing in the chat tested where the old 719 came
  from (§8.5 #1).
- **`a6_verify.py`: nine gates, all pass**, on its first run.
- **"Ratified" took two attempts.** The first script's check against A4's flags printed
  "19/49 … OK"; the assistant called that partial. A fourth script then defined ratification
  differently — the whitelist A4 shipped must hold exactly the node the map chooses, for every
  Launched-touching group — and reported **19 of 19**. The A4 whitelist stands; A4 was not re-run.
- **Two documented figures did not reproduce**: 69 same-key groups (measured: 75, all inside the
  LCC) and 34 Launched-touching groups (measured: 19; A4's file has 49 flagged rows). Raised as
  errata **E24** and **E25**, both left open.
- **A disagreement on scope.** The user asked for the map to be scoped to "the LCC-scoped 69" and
  asked the assistant to validate that thinking first; the assistant argued against it and kept
  75; the user objected afterwards; the map stayed at 75 (§8.2).
- **No run failed.** Four scripts were written, none was edited after delivery, and each ran once
  on the box. The three "failure log" entries the status document gained are not stops (§8.1).
- **Written in the chat**: four scripts; a how-to for A6 (not revised afterwards); the status
  document extended to A6 completion (20 edits: D23–D28, E24, E25, A6-1 … A6-3).
- **Left open**: E24 and E25, including a re-audit of A4's collision file; about 11 disease-table
  nodes that are not diseases; two checks proposed and not built; the A6 how-to and how-to v2's
  A6 section, both out of line with what ran.

---

## 3. Inputs

### 3.1 Files and context the user supplied

| turn | what | recoverable? |
|---|---|---|
| 0 | `RETRACERX_PHASE_A_STATUS(2)` (upload; read at turn 1 from `/mnt/user-data/uploads/RETRACERX_PHASE_A_STATUS_2_.md` in five views: the whole file twice, lines 106–499, lines 201–404, lines 299–316) — the status document as of the end of A5 | **[U]** as a file. The passages edited at turn 17 are quoted there; where the A5 record reproduces them, they match what the A5 chat wrote at its turn 17 **[I]**. The project holds its later descendant, `RETRACERX_PHASE_A_STATUS_COMPLETED.md` (end of A8). |
| 0 | The project file `ReTraceRx_PhaseA_Data_Foundations_HowTo_v2` (named in the request) | In the project. The reply says "the v2 how-to is already available to me"; no call reading it is visible **[I]**. |
| 4, 6, 8, 12 | The output of each of the four scripts | **[V]** App. C1–C4. |
| 16 | No new upload: the request names the same status file as turn 0, and turn 17 copies that upload | — |

### 3.2 The user's 9 messages

Instruction messages word for word; terminal output is in Appendix C (Part 4).

| turn | message |
|---|---|
| 0 | "Provide step by step instructions including any code/scripts required for A6. Use project file ReTraceRx_PhaseA_Data_Foundations_HowTo_v2 as well as uploaded RETRACERX_PHASE_A_STATUS(2) file for context." |
| 2 | "Explain the three collapse rules and provisional drug rule.  What is the launched-touching group and what is getting ratified?" |
| 4 | Output of `a6_collapse_rules.py` (App. C1) |
| 6 | Output of `a6_emit_crosswalks.py` (App. C2) |
| 8 | Output of `a6_verify.py` (App. C3) |
| 10 | "Provide a script that checks deeply ratification on the decision that the collapse map should be the LCC-scoped 69 and does the validation with the a4_candidate_universe re-run as the last resort.  But before writing the script validate whether this thinking is optimal" |
| 12 | Output of `a6_ratify_drug_collapse.py` (App. C4) |
| 14 | "just an fyi, 75 collision groups inside the lcc was the reason the decision for collapse map being the lcc-scoped 69 was made in the last input that you did not validate as a sound choice. very brief response needed" |
| 16 | "Update (extend) RETRACERX_PHASE_A_STATUS(2).md document to A6 completion. Point out any errors or inconsistencies in previous points if needed as separate points" |

### 3.3 State inherited from earlier steps (as the chat relied on it)

| fact | value | source in the chat |
|---|---|---|
| Repo directory on the box | `/home/ec2-user/retracerx` | App. C4 |
| Where A6 stood | "partially done": join keys frozen in `a6_keys.json` (D10); crosswalk tables not written; three open collapse rules; E23 open; `a1_keycoverage.py` "written, never run" | turn 1 |
| Open rule 1 (drug) | "69 same-InChIKey duplicate groups (E18)"; A4 applied a provisional rule — most edges, then `is_approved`, then lowest ID — "to the 34 that touch a Launched compound" (`a4_inchikey_collisions.parquet`, D18); "A6 must ratify or replace it." | turn 1 |
| Open rule 2 (salt) | "148 Broad salt forms — A4's fallback already matches on any key; the desalting rule itself is A6's to freeze." | turn 1 |
| Open rule 3 (disease) | "21 CUIs → 2 OKG DIS nodes (EFO + MONDO)", flagged and not collapsed at A5 (D22) | turn 1 |
| Clean directions | No disease node carries more than one CUI; no DrugBank ID sits on two nodes | turn 1 (script and how-to) |
| E23 | Disease reach 719 in `a6_keys.json` against 717 measured at A5 | turn 1 |
| Frozen reach | Broad → drug by InChIKey 1,734 of 2,718 Launched (63.8%, "pre-LCC"); repoDB → drug by DrugBank ID 1,905 of 2,381 (80.0%); repoDB → disease by `umls_cui` 717 (A5) or 719 (`a6_keys.json`) of 1,462 | turn 1 (how-to) |
| Errata and decisions taken as given | E13 (148 Broad compounds with several keys); E14 (10,446 drug nodes with a key, 10,371 distinct keys); E15 (DrugBank IDs are in `source_ids`, found by shape); E16/E17 (the 982 LCC-excluded drugs have degrees up to 63); E18 ("830 duplicate *name* groups / 1,665 LCC drugs", of which 69 same-key); E19 (exclude OBA by `NOT id STARTS WITH 'OBA'`; `id_prefix` is empty on 40% of the graph); D9 (no further crosswalk: the cross-reference route "added CUIs to 406 nodes and produced **zero** extra matches"); D10; D18; D22 | turns 1, 3, 5, 11 |
| Graph totals | 16,766 drug nodes; 36,345 disease nodes, 10,997 of them OBA; `canon_edges/` is "27 per-label parquet files", about 21.8 million rows | turns 1, 7 |
| Canonical nodes | `data/canon/canon_nodes.parquet` with `id`, `label`, `name`, `inchi_key`, `umls_cui`, `id_prefix`, `properties_json` | script text |
| Broad table | `data/canon/broad_compounds.parquet`, "one row per compound (7,540)", with `inchi_key`, `inchikeys`, `pert_iname`, `clinical_phase` | script text |
| A3 file | `data/manifest/a3_lcc_excluded.parquet` ("id, label, degree, component_id, ...") | script text, turn 11 |
| A4 files | `data/manifest/a4_inchikey_collisions.parquet` ("inchi_key, id, name, is_approved, degree, chosen"); `data/canon/candidate_whitelist.parquet` ("okg_drug_id, inchi_key, pert_iname, ..."), 1,700 nodes; A4's manifest carries `collapse_rule_status: PROVISIONAL_pending_A6` | script text; turn 3 |
| A5 files | `data/gold/repodb_pairs.parquet` (10,602 pairs, column `ind_id`); `data/gold/repodb_resolved.parquet` (`drugbank_id`, `ind_id`, `okg_drug_id`, `okg_dis_id`) | script text |
| A2 manifest | `data/manifest/a2_canon_manifest.json`, with `dataset_version` and `graph_variant` | script text |
| Environment | `.venv-data`; Polars 1.42.1 | turns 1 (how-to), 13 |

---

## 4. Turn log

One row per exchange (user turn → assistant reply). "→" points to where the substance is recorded.

| turns | user asked / supplied | what the reply did | → |
|---|---|---|---|
| 0–1 | A6 steps and scripts, using how-to v2 and the uploaded status document | Read the status document. Listed what A6 still owed. Wrote `a6_collapse_rules.py`, `a6_emit_crosswalks.py` (one garbled line removed before delivery), `a6_verify.py` and a how-to for A6; checked that the three scripts compile. "I can't execute them here—the data lives on the EC2 box—so treat the coverage numbers as **[U]** until `a6_verify.py` confirms them." Names three decisions "that the source docs left open": the E23 ruling, ratifying the drug rule, retiring `a1_keycoverage.py`. | §5, §7, App. A1–A3 |
| 2–3 | What are the three collapse rules, the provisional drug rule, a Launched-touching group, and what is being ratified? | An explanation, no files. "A collapse rule is just the **deterministic tie-break policy** for choosing that one node." States that 34 of the 69 groups are Launched-touching. | App. E1 |
| 4–5 | First run of `a6_collapse_rules.py`: 75 groups; "ratified against A4 on 19/49 Launched groups: OK"; 21 CUIs | "That output is a yellow flag wearing a green hat." The disease side is fine. 75 against 69 is "a scope mismatch, not yet a bug". The "OK" covers 19 groups and skips 30: "A6 has not actually ratified them yet." Two inspection snippets and a tighter guard are proposed. | §6.1, §8.2, App. D1–D2, E2 |
| 6–7 | Output of `a6_emit_crosswalks.py` | "Three of the five figures verify exactly": 16,766, 25,348, 717 of 1,462. The two others (6,590 and 3,395) are "plausible". Notes about 11 nodes that are not diseases. The drug collapse ratification "is still partial". | §6.2, App. E3 |
| 8–9 | Output of `a6_verify.py`: nine gates pass | The closing line is "the script's opinion, not the full picture. **The gate has no check for the drug-collapse ratification.**" Two things still to do: close "the 30 unratified groups"; record the 75-against-69 reconciliation. Proposes a tenth gate. | §6.3, App. E4 |
| 10–11 | A script that checks ratification deeply, on the decision that the map should be "the LCC-scoped 69", with an A4 re-run as last resort; but first, is this thinking optimal? | "I don't think it is." Argues that 69 is the wrong scope, that the question is which groups are Launched-touching, and that "most edges" is unsafe across the LCC boundary. Wrote `a6_ratify_drug_collapse.py` "implementing the corrected design"; checked that it compiles. | §5.1, §7.1, §8.2, App. A1, E5 |
| 12–13 | Output of `a6_ratify_drug_collapse.py`: 75 groups, all inside the LCC; 19 Launched-touching; 19/19 agree; RATIFIED | "This is a clean, complete ratification". "There were never 30 unratified groups — there were 30 phantom rows in a miscounted denominator." The warnings are called benign. "With that, A6 is closed". | §6.4, §6.6, App. E6 |
| 14–15 | "just an fyi": that the 75 groups are inside the LCC was the reason for the LCC-scoped 69, which the assistant did not validate | "Fair — that's a real point I missed." "My pushback aimed at the wrong part of the label." But "75 (superset) was still the safer map than 69". | §8.2, App. E7 |
| 16–17 | Extend the status document to A6 completion, with inconsistencies as separate points | 20 edits: A6 complete; decisions D23–D28; an A6 facts block; E23 resolved; errata E24 and E25; open rules marked resolved; failure log A6-1 … A6-3; run order; changelog. | §5.2, App. A4–A7 |

---

## 5. Deliverables

### 5.1 Scripts and data files

The scripts are **not reprinted** in this record; the repository is their source. None takes a
command-line option except the fourth; all paths are constants relative to the repo root.

| file (repo path) | role | written | edited | ran on the box in its final form? |
|---|---|---|---|---|
| `scripts/a6_collapse_rules.py` | **Drug side:** groups every drug node by InChIKey and keeps the keys that sit on more than one node. In each group it picks the node with the most edges (edges counted from `canon_edges/` as appearances at either end), then `is_approved` true (read from the node's properties; empty counts as false), then the lowest ID. Where a key also has a row flagged `chosen` in A4's collision file, it compares the two picks: any disagreement stops the script; otherwise it prints how many keys were compared out of how many flagged rows. Writes `a6_drug_collapse.parquet`. **Disease side:** disease nodes whose ID does not start with `OBA`, grouped by `umls_cui`; keeps the CUIs on more than one node; picks most edges, then ID prefix in the order EFO, MONDO, ORPHANET, NCIT, anything else, then the lowest ID. Writes `a6_disease_collapse.parquet`. **Decisions:** writes `a6_decisions.json` whole on every run — five rules, the E23 ruling, the retirement of `a1_keycoverage.py`. | 1 | — | Yes **[V]** (turn 4, App. C1). |
| `scripts/a6_emit_crosswalks.py` | **Drug crosswalk:** every drug node with its InChIKey, the DrugBank ID found in `source_ids` (elements matching `^DB\d+$`), a Broad name matched on InChIKey (a compound's single key, or for compounds with an empty single key any key of its `inchikeys` list) and the node name. Stops if a DrugBank ID sits on two nodes, or if the table is not one row per node. **Disease crosswalk:** every disease node whose ID does not start with `OBA`, with `umls_cui`, `id_prefix`, name, and `mondo_if_present` (the ID itself when it starts with `MONDO`). **Coverage:** repoDB disease reach (distinct `ind_id` of `repodb_pairs.parquet` found among the crosswalk's `umls_cui`), written to `a6_coverage.json` and back into `a6_decisions.json` as the frozen reach; repoDB drug reach read from A5's `repodb_resolved.parquet`; Launched Broad keys found on drug nodes; counts of the disease space. **Manifest:** `a6_manifest.json`. | 1 | 1 (same turn, before delivery) | Yes **[V]** (turn 6, App. C2). |
| `scripts/a6_verify.py` | Nine gates over the four tables and the two A5 files (table below). Prints `PASS` or `FAIL` with the measured number; exit 1 on any failure. | 1 | — | Yes **[V]** (turn 8, App. C3). |
| `scripts/a6_ratify_drug_collapse.py` | (1) Classes every same-key group by whether its nodes are inside the LCC, outside it, or both, using `a3_lcc_excluded.parquet`. (2) Finds the Launched-touching groups: same-key groups whose key is a Launched Broad compound's single key or, for compounds with an empty single key, one of its `inchikeys`. (3) For each, works out the node an LCC-aware order would pick (inside the LCC first, then most edges, `is_approved`, lowest ID), and compares it with the map's node and with the node(s) the whitelist holds for that key. A map that disagrees with that order, or lacks the key, is a `MAP_DEFECT` and stops the script. A whitelist that holds anything other than exactly the map's node is `WHITELIST_DRIFT`: a stop, unless `--allow-a4-rerun` is given, in which case it runs `a4_candidate_universe.py --collapse-map …`, checks that the whitelist file changed, and checks again. (4) Otherwise sets rule 1's status in `a6_decisions.json` to `RATIFIED` and adds a `ratification` block. | 11 | — | Yes **[V]** (turn 12, App. C4). Whether the option was passed is not shown; the branch it enables did not run. |

All four were delivered untested against data. Each was checked for syntax in the sandbox
(`py_compile`, turns 1 and 11); the tool output is not in the transcript, the replies say "They
compile cleanly" and "The script compiles."

The one edit: as first written at turn 1, `a6_emit_crosswalks.py` had the line
`OUT_DIS_XW.write_parquet(OUT_DIS_XW := OUT_DIS_XW)  # keep path` before the real write of the
disease crosswalk. "I left a garbled line in the disease-crosswalk write. Let me fix it." It was
removed in the same turn.

Gates, stops and warnings **[V]** (script text):

| script | check | effect |
|---|---|---|
| collapse | A required input is missing | Stop. |
| collapse | A6's pick differs from A4's `chosen` node on a key present in both | Stop ("Do not ratify silently."). Keys present on one side only are not looked at. |
| collapse | A4's collision file is absent | `WARN`, and the rule is "applied fresh". |
| emit | A DrugBank ID on more than one drug node | Stop. |
| emit | `drug_xwalk` or `disease_xwalk` not one row per node | Stop. |
| emit | Disease reach more than 5 away from 717; drug reach more than 5 away from 1,905 | `WARN` only. Both numbers are typed into the script. |
| emit | `repodb_pairs.parquet` absent; `a2_canon_manifest.json` absent | `WARN` ("E23 left unresolved"; "dataset_version UNKNOWN"). |
| verify G1 | `drug_xwalk` has one row per `okg_drug_id` | `FAIL` otherwise. |
| verify G2 | No `drugbank_id` on more than one node | |
| verify G3 | `disease_xwalk` has one row per `okg_dis_id` and no ID starting with `OBA` | |
| verify G4 | Every non-empty `mondo_if_present` starts with `MONDO` | |
| verify G5 | Drug collapse map: one row per `collision_key` | |
| verify G6 | Disease collapse map: one row per `umls_cui` | |
| verify G7 | Disease reach within 5 of 717 | Skipped if `repodb_pairs.parquet` is absent. |
| verify G8 | Drug reach within 5 of 1,905, counted in `repodb_resolved.parquet` | Skipped, with G9, if that file is absent. |
| verify G9 | Every CUI that has more than one `okg_dis_id` in `repodb_resolved.parquet` is in the disease collapse map | |
| ratify | `MAP_DEFECT`; `WHITELIST_DRIFT`; a re-run that fails, changes nothing, or leaves drift | Stop (§10.4). |

Files the scripts **generate**:

| file | contents |
|---|---|
| `data/manifest/a6_drug_collapse.parquet` | One row per same-InChIKey group (75): `collision_key`, `chosen_id`, `all_ids` (list), `n_nodes` |
| `data/manifest/a6_disease_collapse.parquet` | One row per CUI on more than one disease node (21): `umls_cui`, `chosen_okg_dis_id`, `all_okg_dis_ids` (list), `n_nodes` |
| `data/manifest/a6_decisions.json` | Written by the first script; the second adds the frozen disease reach; the fourth sets the ratified status and adds a block — decision content in App. A1 |
| `data/holdout/drug_xwalk.parquet` | One row per drug node (16,766): `okg_drug_id`, `inchi_key`, `drugbank_id`, `broad_pert_iname`, `name` |
| `data/holdout/disease_xwalk.parquet` | One row per disease node outside OBA (25,348): `okg_dis_id`, `umls_cui`, `id_prefix`, `name`, `mondo_if_present` |
| `data/manifest/a6_coverage.json` | Four coverage blocks with fixed notes — App. A2. Its values were never pasted. |
| `data/manifest/a6_manifest.json` | `stage`; `dataset_version` and `graph_variant` copied from `a2_canon_manifest.json` (or "UNKNOWN"); row count and SHA-256 of the two crosswalks; `keys`: "frozen in a6_keys.json (D10); this stage emits, does not re-decide"; `collapse_rules`: the path of the decisions file |

### 5.2 Documents produced

Not reprinted. The project holds a later version of the second.

| document | turn | what it is |
|---|---|---|
| `ReTraceRx_PhaseA_A6_HowTo.md` | 1 | "the runbook that ties it together, in the project's per-stage how-to style". Mapped below; its decision sections are reprinted in App. A3. Not revised after turn 1 (§8.5 #17). |
| `RETRACERX_PHASE_A_STATUS.md` — extended to A6 completion | 17 | The uploaded end-of-A5 version with 20 edits. Mapped below; the decision-bearing additions are reprinted in App. A4–A7. |

**`ReTraceRx_PhaseA_A6_HowTo.md` (turn 1) — contents**

| part | content |
|---|---|
| Header | Reads with how-to v2 and the status document — "**Where they disagree, STATUS wins.**" State at entry; a line of jargon; the project's [V]/[I]/[U] table, with [U] as "measured by the A6 scripts on first run" |
| Definition of Done | Both crosswalks "emitted and keyed on the OKG node id"; "three collapse rules frozen in `a6_decisions.json`"; coverage "**with denominators**"; "E23 reconciled and disease reach re-frozen"; `a6_verify.py` passes; "`a1_keycoverage.py` formally retired" |
| "What A6 must NOT re-open" | "The keys are **frozen** (D10). A6 emits them; it does not re-decide them." A table of the three keys with their reach — the disease row already reads "717 / 1,462 = 49.0% *(E23 — see below)*". Two inherited rulings: no further crosswalk (D9); "Do not standardize on MONDO" |
| "The three traps A6 exists to avoid" | DrugBank IDs are found in `source_ids` by shape; OBA is excluded by the ID string, never by `id_prefix`; the crosswalks are keyed on the node ID — "**InChIKey is not unique (E18: 69 collision groups)**" |
| "Collapse rules — what's open and how A6 closes each" | A table of rules 1–5 and "Why rule 3 is not optional" → App. A3 |
| "E23 — reconcile the disease reach, then re-freeze" | → App. A3 |
| "`a1_keycoverage.py` — the decision STATUS asked for" | "**Decision: retire it.**" → App. A3 |
| "Run order" | The three session lines; three commands (`a6_collapse_rules.py`, `a6_emit_crosswalks.py`, `a6_verify.py`) with the files each writes; the eight input files |
| "Gate reference (`a6_verify.py`)" | G1–G9 with one line each on why it matters |
| "What A6 hands to A7 (the contract)" | Four points and a "Carry to the writeup" paragraph → App. A3 |

**Status document (turn 17) — what changed** (§ numbers in the first column are that document's own)

| part | change |
|---|---|
| Header | "Last updated" end of A5 → end of A6; A6 added to "Stages complete"; "Next" → A7 |
| §1 status board | A6 → complete, with its six files and "`a6_verify.py` **9/9** + `a6_ratify_drug_collapse.py` **RATIFIED 19/19**"; the Definition-of-Done row for crosswalks closed |
| §3 decisions | **D23–D28** added — §7.1 of this record; text in App. A4 |
| §4 facts | The disease-reach row struck through: "~~**719 / 1,462 = 49.2%**~~ **SUPERSEDED → 717 / 1,462 = 49.0%**". New block "A6 crosswalks & collapse" with eleven rows: the figures of §6, the note "all_in_lcc = 75", "the ratification denominator — measured, not 34/49 (E25)", and "`collapse_rule_status: RATIFIED`" |
| §5 inventory | Manifests: `a6_decisions.json`, the two collapse maps, `a6_coverage.json`, `a6_manifest.json`. Data: the two crosswalks. Scripts: the four A6 scripts, and `a1_keycoverage.py` struck through "*(retired, D28)*". Documents: `ReTraceRx_PhaseA_A6_HowTo.md` |
| §6 errata | **E23** → "RESOLVED (A6, D27)", its text shortened; **E24** and **E25** added, both OPEN — App. A5. Three rows added to "Superseded beliefs" |
| §7 open items | "A6 open rules — ALL RESOLVED (A6)": rules 1–3 rewritten as resolved, 4 and 5 confirmed. The last point of the A5 → A7 contract extended. `a1_keycoverage.py` and the E23 reconciliation marked resolved. Two new non-blocking items: re-audit A4's collision file; about 11 nodes that are not diseases — App. A6 |
| §8 failure log | The A5-3 row gains "**resolved at A6 (D27): re-frozen at 717**"; rows **A6-1 … A6-3** added; a paragraph appended to the "pattern" text ("A6 makes it a *sixth* and *seventh* time, and adds a new lesson.") — App. A7 |
| §9 run order | "Immediate next: **A7**"; A6 marked done; A7's line gains "APPLY a6_disease_collapse (umls_cui -> chosen_okg_dis_id) BEFORE keying; key on (okg_drug_id, okg_disease_id)"; "A6 run order (for reproduction)" — the four commands of §10.2 and the expected values |
| §10 changelog | A row dated **2026-07-26** for A6 |

The reply at turn 17 closes with an offer: "I can also patch the v2 how-to's A6 section so it
stops describing 719 and 69 as live, but I left it untouched here since the STATUS doc is
authoritative where they disagree." The chat ends there.

### 5.3 Superseded within the chat — not reproduced

| superseded | replaced by |
|---|---|
| `a6_emit_crosswalks.py` with the garbled write line (turn 1) | The same-turn removal. |
| The check against A4's `chosen` flags as the test of ratification (turn 1; "19/49 … OK" at turn 4) | `a6_ratify_drug_collapse.py` (turn 11), whose header says it "Supersedes the shallow `19/49 ... OK` check in a6_collapse_rules.py". The check itself is still in the first script. |
| Rule 1's status `RATIFIED_from_A4` in `a6_decisions.json` (written at the turn-4 run) | `RATIFIED` plus a `ratification` block (the turn-12 run). |
| The tighter guard and the tenth gate proposed at turns 5 and 9 | Never built; the fourth script took their place. |
| A map scoped to "the LCC-scoped 69" (the user, turn 10) | Not built; the map stayed at 75 (turn 11). |

---

## 6. Measured results

**[V]** from the user's pasted output (*box*) unless marked.

### 6.1 Collapse maps — turn 4 (App. C1)

| item | value |
|---|---|
| Same-InChIKey drug groups | 75 |
| Compared with A4's flagged rows | 19 keys compared, of 49 rows flagged `chosen`; no disagreement on the 19 |
| CUIs on more than one disease node | 21 |

Not compared: 49 − 19 = 30 flagged rows whose key is not among the 75 **[I]**; and 75 − 19 = 56
groups with no flagged row **[I]**. What the 49 rows are is in §8.5 #2.

### 6.2 Crosswalks — turn 6 (App. C2)

| item | value | what it counts (script text) |
|---|---|---|
| `drug_xwalk` rows | 16,766 | Drug nodes |
| Distinct DrugBank IDs | 6,590 | Distinct values of `drugbank_id`. As no ID is on two nodes and no node has two IDs (§8.5 #10), also the number of nodes with one — 39.3% **[I]** |
| "Broad-annotated" | 3,395 | Drug *nodes* with a non-empty `broad_pert_iname` — 20.2% **[I]** |
| `disease_xwalk` rows | 25,348 | Disease nodes whose ID does not start with `OBA`; 36,345 − 10,997 = 25,348 (turn 7) |
| Disease reach | 717 of 1,462 — 49.0% **[I]** | Distinct repoDB `ind_id` equal to some `umls_cui` in the crosswalk |

### 6.3 Gates — turn 8 (App. C3)

| gate | printed |
|---|---|
| G1 | 16766 rows / 16766 unique `okg_drug_id` |
| G2 | 0 DrugBank IDs on more than one node |
| G3 | 25348 rows / 25348 unique / 0 OBA |
| G4 | 0 non-MONDO values in `mondo_if_present` |
| G5 | 75 groups / 75 unique keys |
| G6 | 21 CUIs / 21 unique |
| G7 | reach=717 |
| G8 | reach=1905 |
| G9 | 0 multi-node repoDB CUIs missing from the disease collapse map |

Nine of nine pass. The closing line reads "A6 complete — proceed to A7."

### 6.4 Ratification — turn 12 (App. C4)

| item | value |
|---|---|
| Same-key groups, by LCC class | 75, all `all_in_lcc`; none spans the boundary, none is wholly outside |
| Launched-touching groups | 19 |
| Whitelist holds exactly the map's node | 19 of 19 |
| Outcome | No `MAP_DEFECT`, no `WHITELIST_DRIFT`; `a6_decisions.json` updated; the A4 re-run did not happen |

### 6.5 Checks that passed without printing anything **[I]**

These follow from the script text and from the fact that the runs went on.

| check | passed in | implies |
|---|---|---|
| No DrugBank ID on two nodes; `drug_xwalk` one row per node after a left join to (node, DrugBank ID) pairs | the emit run | Every node carries at most one DrugBank ID, and every ID sits on one node (§8.5 #10). |
| No `WARN` line in the emit paste | the emit run | Disease reach within 5 of 717 (it is 717); drug reach within 5 of 1,905; `a2_canon_manifest.json` present with a `dataset_version`. Holds only if the paste is complete (§6.6). |
| No `MAP_DEFECT` | the ratify run | For each of the 19 groups the map's node is the one the LCC-aware order picks. With every node inside the LCC, that order and the map's own are the same. |

### 6.6 The warnings — turn 12 (App. C4)

Two `DeprecationWarning`s, no error, each printed against a line that calls `.explode(...)` (lines
150 and 166 of `a6_ratify_drug_collapse.py`): "In Polars 2.0, the default behavior for
`empty_as_null` will change to `False`". The reply at turn 13 calls them benign. See §8.5 #14.

The paste of the emit run (turn 6) shows no such warning, though that script calls `explode`
twice in the same way. The paste begins at the script's first `[a6]` line **[U]**.

### 6.7 Produced but never shown **[U]**

The contents of `a6_coverage.json` (the drug-reach denominator, the Launched Broad key reach, the
counts of the disease space), of `a6_manifest.json` (the two SHA-256 values, `dataset_version`),
of `a6_decisions.json` as it stands on the box, and of the two collapse maps (which node was
chosen for which key; `n_nodes`). Only the printed counts are known.
