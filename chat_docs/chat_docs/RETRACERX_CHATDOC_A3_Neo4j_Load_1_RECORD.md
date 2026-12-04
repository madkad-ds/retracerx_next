# ReTraceRx — Conversation record: A3 (load OptimusKG into Neo4j) — Part 1 of 3: what happened

**What this is.** A record of one chat conversation in the `retracerx` project, written so that
(1) step A3 can be re-executed on a fresh machine without replaying the chat, and (2) the next
capability iteration can see every decision, limitation and deferred idea that came out of it.

**The record is in three parts** (one file would be too large to save as a single project doc):

| part | file | contents |
|---|---|---|
| 1 | `RETRACERX_CHATDOC_A3_Neo4j_Load_1_RECORD.md` (this file) | §0 reading guide · §1 identity · §2 outcome · §3 inputs · §4 turn log · §5 deliverables · §6 measured results |
| 2 | `RETRACERX_CHATDOC_A3_Neo4j_Load_2_DECISIONS_RERUN.md` | §7 decisions · §8 problems and corrections · §9 open items · §10 re-run recipe · §11 enhancement hooks · §12 gaps and reconciliation |
| 3 | `RETRACERX_CHATDOC_A3_Neo4j_Load_3_EVIDENCE.md` | App. A the hand-written decisions file · App. C terminal output the user pasted · App. D one-off commands written in the chat |

Section numbers run across Parts 1 and 2, so "§10.2" always means the same place. References of the
form *App. C4* point into Part 3.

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
- **Files that are more decision than code are reprinted** in Part 3. For this chat that is
  `a3_decisions.json`.
- **Documents the chat produced** (handover, runbook, status, how-to, known-issues) are listed and
  mapped, not reprinted (§5.2).

---

## 0. Reading guide

### Evidence tags used in this record

| tag | meaning here |
|---|---|
| **[V]** | Visible in the transcript — either output the user pasted, or text/code written in the chat. |
| **[I]** | Inferred by the documenter (reasoning or re-computation). Not stated in the chat. |
| **[U]** | Not recoverable from the transcript (an attachment or paste whose content was not stored). |

These follow the project's own [V]/[I]/[U] letters but describe **evidence for this record**. Inside
quoted project material (errata text, script comments) the letters keep the project's meaning
(*verified against data / inferred / unverified*).

Where it matters, a second marker says **where a result was produced**:
*box* = the EC2 machine against the real data · *sandbox* = the assistant's authoring environment,
synthetic fixtures only · *estimate* = reasoning, never run.

### Jargon (defined once)

| term | meaning |
|---|---|
| OptimusKG (OKG) | The biomedical knowledge graph this project loads; release 2.0 is pinned. |
| Neo4j | A graph database. *Community Edition* hosts exactly one database per server. |
| Cypher | Neo4j's query language. `cypher-shell` is its command-line client. |
| bolt | Neo4j's binary query protocol (port 7687). The browser UI is served separately on port 7474. |
| bulk importer | `neo4j-admin database import` — Neo4j's offline loader. It writes store files directly against a *stopped* database, with its own memory budget. |
| Parquet | A compressed columnar file format; the project's canonical tables are Parquet. |
| Polars | The Python dataframe library the scripts use. |
| label / relation | OKG edge columns. *label* is the endpoint-type pair (e.g. `DRG-DIS`, drug–disease); *relation* is the edge meaning (e.g. `INDICATION`). |
| composite TYPE | The Neo4j relationship type used here: `LABEL__RELATION`, e.g. `DRG_DIS__INDICATION`. |
| leakage surface | The edges that would reveal the answers being tested (drug–indication style edges): 7 (label, relation) pairs, 79,949 edges. |
| anti-join | Keep only the rows of one table that have no match in another. |
| `endpoint_key` | A column A2 added to every edge so anti-joins work on undirected edges: the two endpoint IDs joined by the character U+241F, sorted when the label is undirected. |
| LCC | Largest connected component — the biggest set of nodes all reachable from one another. |
| gate | A check that exits non-zero on failure, so a broken step cannot pass silently. |
| manifest | A JSON record of what a step consumed and produced (with sha256 checksums). |
| sha256 | A checksum; two files with the same sha256 are byte-identical. |
| census | `okg_census.json` — A1's measured counts of the pinned graph. |
| InChIKey | A hashed identifier of a molecule's structure; the Broad→OKG drug join key. |
| CUI | A UMLS concept identifier; the repoDB→OKG disease join key. |
| bind mount | A host directory mapped into a Docker container (here `neo4j/data`, `neo4j/import`). |
| entrypoint | The script a Docker image runs at container start. |
| uid 7474 | The numeric user the Neo4j container runs as. |
| security group / Elastic IP | AWS's per-instance firewall / a fixed public address that survives stop-start. |

**Two different things are both called "variant" and both have a value `full`:**

| axis | values | frozen where | meaning |
|---|---|---|---|
| `graph_variant` | `full` / `lcc` | `a1_decisions.json` (A1.5) | Whether nodes outside the LCC are kept. This project keeps them (`full`). |
| load variant (`--variant`) | `full` / `filtered` | chosen per import | Whether the leakage surface has been removed from the edges loaded into Neo4j. |

And `neo4j-admin database import full` uses "full" a third way: import *mode* (build from scratch).

---

## 1. Identity

| | |
|---|---|
| Chat title | "A3 implementation instructions and code" |
| Link | https://claude.ai/chat/77cce4d1-316e-4dd8-922e-4e81b252fff2 |
| Chat last updated | 2026-07-25 03:11 UTC **[V]** |
| Work on the box | 2026-07-23 **[V]** (Docker status paste; import log stamped `2026-07-23 13:46` UTC; log file `a3_import_full_20260723T135403Z.log`) |
| Size | 90 turns (45 user, 45 assistant), numbered 0–89. Read end to end. |
| Stage | Phase A (Data Foundations), step **A3** — load the canonical graph into Neo4j. Also produced the "A3.5" LCC-exclusion artifact and the end-of-A3 documentation set. |
| Depends on | **A0** (box, Docker, Neo4j container) · **A1** (pinned release, census, `a1_decisions.json`) · **A2** (canonical Parquet, `a2_integrity.json`, `a2_common.py`) |
| Feeds | **A4** (`a3_lcc_excluded.parquet`) · **A6** (collapse-rule targets) · **A7** (the `endpoint_key` contract; A3 Step 5) · **A8** · retrieval work in Phase B (the Neo4j graph and its query conventions) |
| Not done in this chat | **A3 Step 5** (the leakage-filtered re-import). It was blocked on A7's output and was run later (project status doc: 2026-07-27). |

---

## 2. Outcome in brief

- The **full** graph was imported into Neo4j and gated: **190,531 nodes / 21,813,816 relationships
  / 88,009,465 properties**, 57 composite relationship types, gate **8/8** **[V]** (box).
- Two decisions were frozen by the user: filter leakage by **re-import** (not delete-in-place), and
  use a **composite relationship TYPE** (`LABEL__RELATION`).
- Six scripts and one static decisions file were written; four first-run failures were hit and
  fixed in the chat (census key shape, import-dir ownership, a checksum-helper signature, an invalid
  index statement), plus two more on the follow-up script and re-run.
- Measuring the imported graph overturned a how-to claim: the "982 edgeless drugs" **have edges**
  (errata E16). That led to a new artifact, `a3_lcc_excluded.parquet` (1,167 nodes), and four more
  findings (E17–E20) plus an explanation for an older one (E14).
- The chat then produced the A3 handover, an integrated Phase A status document, how-to **v2**, and
  an extension of `KNOWN_ISSUES.md`.
- Last exchange: the user flagged the exclusion of `properties_json` from Neo4j as a decision to
  **revisit after a full run**.

---

## 3. Inputs

### 3.1 Files and context the user supplied

| turn | what | how supplied | recoverable from transcript? |
|---|---|---|---|
| 0 | `ReTraceRx_PhaseA_Data_Foundations_HowTo(1)` | project file | Yes — still a project doc. |
| 0 | A2 handover (`A2_HANDOVER_1_.md`) | upload | **[U]** Content not stored. Its facts appear only as cited by the assistant (G2, G5, G7, E1–E15, failure-log entries #1 and #5, the re-run block). |
| 2 | "context from handover of A1" + note that the box has an Elastic IP | paste/attachment | **[U]** Only the user's one-line instruction is stored. |
| 4 | "further context from A2" (the assistant calls it "the TYPE record") | paste/attachment | **[U]** |
| 26 | `okg_census.json` top-level keys | inside a pasted FATAL | **[V]** (App. C3) |
| 27 | Census contents (57 pair counts, leakage surface, per-label node counts, variant totals) | unclear — they appear inside the assistant's own check script | **[V]** values; the way they reached the chat is **[U]**. |
| 42 | Output of the successful import + gate | not in the message | **[U]** The message is one line; the results are known only from the assistant's reply (turn 43) and the later handover (turn 77). |
| 82 | "all previous hand-off documentation, with errata" | attachments | **[U]** |
| 86 | `KNOWN_ISSUES_1_.md` | upload | **[U]** except the passages the assistant replaced or inserted. |

### 3.2 The user's 45 messages

Instruction messages are reproduced word for word below. Messages that are terminal output are
listed by what they contain and reproduced in App. C.

| turn | message |
|---|---|
| 0 | "Provide step by step instructions including any code/scripts required for A3.  Use project file ReTraceRx_PhaseA_Data_Foundations_HowTo(1) as well as uploaded handover file for context." |
| 2 | "Providing context from handover of A1 [use any updates to any points from A2 as the newest and best info], in case any changes need to be made in steps and scripts provided for A3.  Do not provide changes just yet, just provide brief bullet points of the changes needed if any (also, ec2 box has elastic ip)" |
| 4 | "some further context from A2: Update list of changes based on the additional context if necessary" |
| 6 | "\"but the leakage surface still isn't nameable in Cypher, and `[:INDICATION]` still spans three label groups\" explain further, briefly?" |
| 8 | Quotes the assistant's "New blocker: delete-in-place vs re-import must be decided before the TYPE freeze" bullets, then: "Explain this in detail -- if using jargon explain at first use" |
| 10 | "very briefly explain endpoint_key?" |
| 12 | "As answer to the delete-in-place vs re-import call for the updated list of changes, the call is re-import.  Composite TYPE. Provide the comprehensive list of changes to make, post the call." |
| 14 | "Go.  When using jargon in the instruction, define at first usage." |
| 16 | Quotes the runbook's `ssh -L 7474:localhost:7474 -L 7687:localhost:7687 <host>` comment, then: "Explain this further" |
| 18 | "do I need to run docker here?  Provide exact commands, and exactly what to put into the browser (assume I will change ssh config for next EC2 start)" |
| 20 | "is a3_decisions.json written in the box or should I upload the static file?" |
| 22 | "just fyi:" + `systemctl status docker` output (App. C1) |
| 24 | `docker ps -a` output: container `Exited (0) 9 days ago` (App. C2) |
| 26 | FATAL: could not locate total node count in `okg_census.json` (App. C3) |
| 28 | Emit log ending in `PermissionError … neo4j/import/nodes.csv` (App. C4) |
| 30 | Emit log ending in `AttributeError: 'str' object has no attribute 'open'` (App. C5) |
| 32 | Successful emit log (App. C6) |
| 34 | `head` of `nodes.csv` and `edges_full.csv` (App. C7) |
| 36 | `od -c` of an `endpoint_key` (App. C8) |
| 38 | "cant find the full output on terminal, a snippet toward the end:" + importer tail + index syntax error (App. C9) |
| 40 | `a3_import.sh` FATAL: missing `nodes.csv` (App. C10) |
| 42 | "ran the bash commands and continued with previous a3_import shell script." |
| 44 | "I run the cypher queries in the neo4j browser?  I got the below error for MATCH (d:DRG) WHERE NOT (d)-[]-() RETURN count(d);" + Neo4j Browser "Unknown command" text (App. C10b) |
| 46 | Results of the three isolation queries (App. C11) |
| 48 | "yes" (to writing `a3_lcc_excluded.py`) |
| 50 | "Step 5 is for a7, correct?  Answer very briefly" |
| 52 | FATAL: no LCC node table found, with the full Parquet inventory (App. C12) |
| 54 | Successful `a3_lcc_excluded.py` output (App. C13) |
| 56 | Composition of the 226-node component (App. C14) |
| 58 | Island prefix / InChIKey / relation checks (App. C15) |
| 60 | Name-match result "64 / 62" (App. C16) |
| 62 | Coverage 62/62; 831 duplicated LCC drug names (App. C17) |
| 64 | Duplicate-name buckets (App. C18) |
| 66 | Null-name counts; DrugBank duplication 0 (App. C19) |
| 68 | Null-name DRG detail (App. C20) |
| 70 | `id_prefix` null counts (App. C21) |
| 72 | "help me shut down neo4j, docker and the box gracefully" |
| 74 | `docker stop -t 120 retracerx-neo4j` followed by `channel N: open failed` lines (App. C22) |
| 76 | "provide a full comprehensive handover document" |
| 78 | "what scripts provided in the response above have changed from the version used previously?  Answer very briefly" |
| 80 | "What is the sequence of the next data foundations implementations to run?  You mentioned to go to A7 post A3.  Answer very briefly" |
| 82 | "Here are all previous hand-off documentation, with errata included for certain sub-stages.  Errata from A1 was merged with the previous version of how-to and the merged how-to was uploaded as the how-to project file.  Create an integrated completion and status document that incorporates every relevant previous structuring and can be used along with the how-to document for further sub-stages.  Assume this document will be updated at the end of every further sub-stage.  Create a new updated How-to document for Data Foundations if required that incorporates all errata and changes/modifications as a result of the completion of current (a3) and previous sub-stages (a0, a1, a2) and will be used as background for implementation of future sub-stages" |
| 84 | "update the order of the next implementation, with any updates to what is broadly needed to be achieved (like in the previous order provided)" |
| 86 | "Update (extend) this known issues document to A3 completion.  Point out any errors or inconsistencies in previous points if needed as separate points" |
| 88 | "One decision made that I will likely revisit post a full run.  properties_json was removed/de-prioritized in neo4j since it needed multilines to be read which could be computationally expensive (confirm, very briefly).  However the data in the column could be important context for multihop path finding in drug re-purposing.  What would be two optimal methods to bring in the properties_json column into neo4j?  Answer very briefly" |

### 3.3 State inherited from earlier steps (as the chat relied on it)

| fact | value | first relied on |
|---|---|---|
| Canonical nodes | `data/canon/canon_nodes.parquet`, 190,531 rows | turn 1 |
| Canonical edges | `data/canon/canon_edges/*.parquet`, 27 files, 21,813,816 rows | turn 1 |
| `id` | verbatim, globally unique (A2 gate G2); never renamed. The how-to's `id_curie` does not exist. | turn 1 |
| `description` | NULL on every node (E4) | turn 1 |
| Undirected labels | 13 of 27, each edge stored once (E1) | turn 1 |
| Leakage surface | 7 (label, relation) pairs / 79,949 edges; `DRG-DIS` is entirely leakage (E3) | turn 1 |
| (label, relation) pairs | 57 (from `a2_integrity.json`) | turn 5 |
| Graph variant | `full` (A1.5) | turn 3 |
| Container | `retracerx-neo4j`, image `neo4j:5-community`, auth `neo4j`/`retracerx`, heap and page-cache 4G, ports 7474/7687 published, volumes `neo4j/data` and `neo4j/import` | turn 1, 19 |
| Repo root on the box | `/home/ec2-user/retracerx` **[V]** (traceback paths) | turn 28 |

---

## 4. Turn log

One row per exchange (user turn → assistant reply). "→" points to where the substance is recorded.

| turns | user asked / supplied | what the reply did | → |
|---|---|---|---|
| 0–1 | A3 instructions and scripts | First-draft `a3_emit_csvs.py`, `a3_constraints.cypher`, `a3_import.sh` + a 4-step walk-through. Never run; superseded at turn 15. | §5.3 |
| 2–3 | A1 handover context; "bullets only" | Listed gaps in the first draft: hardcoded counts, no manifest, no gate, unfrozen TYPE scheme, a directed-arrow query bug, ops notes, no variant tracking, docs. | §8 |
| 4–5 | More A2 context | Revised list: composite TYPE becomes a rewrite; new blocker (delete-in-place vs re-import); undirected patterns everywhere; gate additions. | §7 |
| 6–7 | Explain "not nameable in Cypher" | `[:INDICATION]` would merge 57,601 + 1,027 + 62 = 58,690 edges across three labels; the 7 leakage pairs have no names in the type system. | §7 D13 |
| 8–9 | Explain the blocker in detail | Compared the two methods; recommended re-import + composite TYPE. | §7 D12 |
| 10–11 | Explain `endpoint_key` | Orientation-insensitive key for undirected edges. | §0 |
| 12–13 | **The call: re-import, composite TYPE.** Comprehensive change list | 12-part change list. | §7 |
| 14–15 | "Go", define jargon | Wrote `a3_decisions.json`, `a3_common.py`, `a3_emit_csvs.py`, `a3_constraints.cypher`, `a3_import.sh`, `a3_verify.py`, `A3_RUNBOOK.md`; syntax-checked; unit-tested the type round-trip and shape normaliser (sandbox). | §5 |
| 16–17 | Explain the `ssh -L` line | Local port forwarding; why both 7474 and 7687; ssh config form. | §10.7 |
| 18–19 | Docker needed? exact commands + browser entries | Daemon check, container start/recreate commands, readiness check, browser login values. | §10.2, §10.7 |
| 20–21 | Is `a3_decisions.json` generated? | No — static, hand-placed, committed. Which A3 files are generated vs static. | §5.1 |
| 22–23 | Docker status paste | Daemon is enabled at boot and socket-activated; the assistant withdrew its earlier claim. | §8 |
| 24–25 | Container `Exited (0) 9 days ago` | `docker start`; optional `docker update --restart unless-stopped`; check whether anything is loaded. | §10.2 |
| 26–27 | FATAL: census totals not found | Totals are under `variants.<variant>`; fixed, and added five consistency cross-checks, all negative-tested (sandbox). | §8 A3-2 |
| 28–29 | PermissionError writing `nodes.csv` | `chown` the import dir; added a writability preflight. | §8 A3-3 |
| 30–31 | AttributeError in `sha256_file` | Pass a `Path`; declared fallback. | §8 A3-4 |
| 32–33 | Emit succeeded | Check headers, then import; what to expect. | §6.1 |
| 34–35 | Header check output | Headers correct; check the `endpoint_key` separator bytes. | §6.1 |
| 36–37 | `od -c` output | Separator is U+241F; A7 must copy `endpoint_key`, never rebuild it. | §7 C1 |
| 38–39 | Import done; index syntax error | Relationship property indexes need a type in Neo4j 5; removed both; resume commands. | §8 A3-5 |
| 40–41 | FATAL: missing `nodes.csv` | Files were present but unreadable — the Neo4j entrypoint re-chowned the dir at `docker start`. `chown` again; script now distinguishes unreadable from missing. | §8 |
| 42–43 | "ran … and continued" | A3 complete, 8/8. Flagged: M-A3-1 = 0 contradicts "982 edgeless drugs". | §6.3 |
| 44–45 | Browser "Unknown command" | A stray leading `:`; or use `cypher-shell`. | §8 |
| 46–47 | Three isolation queries: 0, 0, only `_Meta` | Errata **E16**; offered `a3_lcc_excluded.py`. | §6.5 |
| 48–49 | "yes" | Wrote and fixture-tested `a3_lcc_excluded.py`. | §5 |
| 50–51 | "Step 5 is for A7?" | Yes — blocked on A7's `removed_edge_ids.csv`. | §9 |
| 52–53 | FATAL: no LCC node table | File is `largest_connected_component_nodes.parquet`; unblock with `--lcc-nodes`; patched discovery. | §8 A3-6 |
| 54–55 | LCC-exclusion output | 1,167 / 1,086 / 430 components / degree 1–63; the 226-node component. | §6.5 |
| 56–57 | 226-component composition | Hypothesis: un-joined RxNorm/MedDRA namespace, possibly InChIKey duplicates. | §6.6 |
| 58–59 | Check results | Hypothesis about InChIKey duplicates **wrong** (0 keys). It is the complete ADR subgraph. | §6.6, §8 A3-8 |
| 60–61 | "64 / 62" | Join not 1:1; coverage check. | §6.6 |
| 62–63 | 62/62; 831 duplicate names | Triage query by InChIKey agreement. | §6.7 |
| 64–65 | Buckets | E14 explained by 69 same-key groups; DrugBank-duplication check. | §6.7 |
| 66–67 | Null names; DrugBank dup 0 | 4,254 null names; check the 2,699 null-name drugs. | §6.8 |
| 68–69 | Null-name DRG detail | Inert nodes; `id_prefix` null for delimiter-free IDs; `<>` three-valued-logic trap. | §6.8 |
| 70–71 | `id_prefix` null counts | Fixed the runbook query; **declared A3 closed**; listed findings. | §6.8 |
| 72–73 | Shut down gracefully | Stop Neo4j with a 120 s grace period, commit, exit, stop instance. | §10.8 |
| 74–75 | `channel N: open failed` | Harmless — browser tab polling a dead tunnel. | §8 |
| 76–77 | Full handover | `A3_HANDOVER.md` (12 sections). | §5.2 |
| 78–79 | What changed vs what was run? | Three files differ from what ran (§5.1 "ran on the box?"). | §5.1 |
| 80–81 | Sequence of next steps | Corrected "A7 next": order is keycoverage → A4 → A5 → A6 → A7 → A3 Step 5 → A8. | §9 |
| 82–83 | Integrated status doc + new how-to | `RETRACERX_PHASE_A_STATUS.md` and how-to **v2**; surfaced the `DRG-DIS` contraindication conflict. | §5.2, §7 |
| 84–85 | Update the order | A4 → A5 → A6 → A7 → A3 Step 5 → A8, with what each must achieve. | §9 |
| 86–87 | Extend `KNOWN_ISSUES` | Added §17–§20 and a corrections block. | §5.2 |
| 88–89 | `properties_json` revisit | Confirmed the reason; two ways to bring it into Neo4j. | §11 H1 |

---

## 5. Deliverables

### 5.1 Scripts and data files

The scripts are **not reprinted** in this record; the repository is their source. The static
decisions file is reprinted in Part 3 (App. A). For checking only, the final version of each file
was rebuilt by replaying every edit made in the chat onto the version first written (turn 15,
turn 49); line numbers in the user's own tracebacks match the rebuilt files exactly (§12.4). The
"lines" column comes from that rebuild — a quick way to see whether a repository copy differs from
what the chat ended with.

| file (repo path) | role | written | edited | lines | ran on the box in its final form? |
|---|---|---|---|---|---|
| `data/manifest/a3_decisions.json` | Frozen decisions + warrants. **Static, hand-placed, committed** — no script writes it. | 15 | — | 103 | Yes (read by the emitter). |
| `scripts/a3_common.py` | Shared helpers: loud manifest lookup (`pick`), sha256, composite-type build/parse. | 15 | 27, 31 | 184 | Yes **[V]** (turn 32, 79). |
| `scripts/a3_emit_csvs.py` | Parquet → importer CSVs; leakage anti-join; disk guard; manifest; variant-marker file. | 15 | 27 (×3), 29 (×2) | 560 | Yes for the `full` variant **[V]**. The `--removed` (filtered) path was **not** run in this chat; the status doc records it run later (A3 Step 5). |
| `scripts/a3_constraints.cypher` | Uniqueness constraint + five node indexes. | 15 | 39 | 59 | Yes **[V]** (turn 79). |
| `scripts/a3_import.sh` | Stop → offline import → start → constraints → marker → gate. | 15 | 41 | 121 | **No.** The user "continued with previous a3_import shell script" (turn 42, 79). The final version adds only the unreadable-vs-missing diagnosis; syntax-checked in the sandbox. |
| `scripts/a3_verify.py` | The gate: 8 checks on `full`, 10 on `filtered`; exits non-zero. | 15 | — | 183 | Yes for `full` **[V]** (turn 43, 79). |
| `scripts/a3_lcc_excluded.py` | Derives the LCC-excluded node set (`a3_lcc_excluded.parquet` + `.json`). | 49 | 53 (×2) | 293 | **No.** The box ran the turn-49 version with `--lcc-nodes` (turn 54, 79). The final version only widens file discovery; fixture-tested in the sandbox. |

Files the scripts **generate** on each run (not hand-authored) **[V]** (turn 21):
`data/manifest/a3_manifest.json`, `data/manifest/a3_type_table.parquet`,
`neo4j/import/nodes.csv`, `neo4j/import/edges_<variant>.csv`, `neo4j/import/a3_meta_<variant>.cypher`,
`data/manifest/a3_lcc_excluded.parquet`, `data/manifest/a3_lcc_excluded.json`,
`logs/a3_import_<variant>_<timestamp>.log`.

What each edit changed:

| turn | file | change | why |
|---|---|---|---|
| 27 | `a3_emit_csvs.py` | Node/edge totals read from `variants.<graph_variant>.n_nodes/n_edges`; FATAL if the variant has no block or if `census_variant` ≠ frozen variant. | Census has no top-level totals. |
| 27 | `a3_emit_csvs.py` | Added self-consistency checks: pair sum = edge total; leakage sum = `leakage_total_edges`; `nodes_by_label` sum = node total; `n_edge_labels`, `n_relations` = observed. | Added "while in there". |
| 27 | `a3_emit_csvs.py` | Added cross-file check: `a2_integrity` pair census must equal the census's own copy. | A negative test showed the two files were never compared. |
| 27 | `a3_common.py` | `fatal()` skips empty detail strings. | Cosmetic. |
| 29 | `a3_emit_csvs.py` | New `preflight_writable()`, called right after the import dir is created. | PermissionError after a full node pass. |
| 31 | `a3_common.py` | `sha256_file` passes a `Path` to `a2_common`; falls back to a local implementation, with one warning, if the signature differs. | `a2_common.sha256_file` calls `path.open`. |
| 39 | `a3_constraints.cypher` | Removed both relationship-property indexes; replaced with a comment explaining why none are created. | Invalid in Neo4j 5 and unnecessary under composite TYPE. |
| 41 | `a3_import.sh` | Input check tests readability; if a file exists but is unreadable, prints ownership and the `chown` fix. | Entrypoint re-chown made files look "missing". |
| 53 | `a3_lcc_excluded.py` | Discovery also matches `largest_connected_component` in the filename; exact-name list widened. | Release spells the name out. |

### 5.2 Documents produced

| document | turn | what it is | where it lives now |
|---|---|---|---|
| `A3_RUNBOOK.md` | 15, edited 71 | Operator steps 0–5 for A3. | Repo root (per the status doc's inventory). Not reprinted here; its steps, with later corrections, are §10. |
| `A3_HANDOVER.md` | 77 | 12-section handover: decisions, scripts, artifacts, gate results, census reconciliation, errata E16–E20, how-to corrections, downstream contracts, failure log, ops notes, re-run, not-A3 list. | Repo root. Not reprinted; every section is carried in §6–§10 of this record. |
| `RETRACERX_PHASE_A_STATUS.md` (end-of-A3 version) | 83 | Living status register: status board, environment, decisions D1–D17, measured facts, artifacts, errata E1–E20, open items, failure log, changelog. | Superseded by project doc `RETRACERX_PHASE_A_STATUS_COMPLETED.md` (updated through A8). |
| `ReTraceRx_PhaseA_Data_Foundations_HowTo_v2.md` | 83 | Rewritten how-to: A0–A3 condensed, A4–A8 with corrected code and measured numbers. | Project doc of the same name. **[I]** Compared against the transcript: the text matches. |
| `KNOWN_ISSUES.md` extension | 87 | New §17 (the 982 have edges), §18 (the ADR island), §19 (duplication and null coverage), §20 (four Neo4j load facts the how-to gets wrong), and a "Corrections to earlier sections" block: its §4 is partly wrong (four "edgeless/isolated" statements) though its decision stands; §11 holds; §12 confirmed; §16 rule 1 resolved and a rule 5 (no DrugBank-side duplication) added. Intro and cross-references updated. Extend-only — earlier sections were not rewritten. | Repo `docs/` (later extended again in the A4 and A5 chats). The base document is **[U]** here. |

The assistant also advised keeping how-to v1 under `docs/` as the historical record, because the
status document's superseded-beliefs table points at it (turn 83).

### 5.3 Superseded first draft (turn 1) — not reproduced

Three files written before the A1/A2 context arrived and replaced wholesale at turn 15. Recorded
because the differences are the reasons for most of the final design:

| first draft | replaced by |
|---|---|
| `EXPECTED_NODES = 190_531`, `EXPECTED_EDGES = 21_813_816` hardcoded | every expectation read from a manifest |
| relationship TYPE = `relation` alone, via a `sanitize_type` regex with a fall-back to `label` | composite TYPE from a proven 57-row table; no fallback, no regex repair |
| missing `endpoint_key` in the removed set → warning, fall back to `(from, to)` | hard FATAL |
| one `edges.csv`, overwritten per variant | `edges_full.csv` and `edges_filtered.csv` kept side by side; `nodes.csv` emitted once |
| counts printed for a human to compare | `a3_verify.py` gate with exit code |
| nothing recorded which variant is loaded | `(:_Meta)` marker node, checked by the gate |
| sample query with directed arrows | undirected patterns by default |
| `--max-off-heap-memory` only; no log | `logs/…` tee, bolt wait with timeout, `db.awaitIndexes(300)` |

---

## 6. Measured results

All **[V]** and produced on the box unless marked. Turn numbers give the source.

### 6.1 Emit (full variant) — turns 32, 34, 36

| measure | value |
|---|---|
| Census self-check line | `57 pairs / 27 labels / 36 relations / 21,813,816 edges / 190,531 nodes / leakage 79,949` |
| `graph_variant` / `dataset_version` | `full` / `2.0` |
| `nodes.csv` | 190,531 rows, ~62 B/row |
| `nodes.csv` header | `id:ID,:LABEL,label,name,id_prefix,inchi_key,umls_cui,symbol` |
| `edges_full.csv` | 21,813,816 rows, ~99 B/row, ~2.16 GB estimated, 57 distinct composite types |
| `edges_full.csv` header | `:START_ID,:END_ID,:TYPE,label,relation,undirected:boolean,endpoint_key` |
| First data row | `UBERON_0000001,UBERON_0000463,ANA_ANA__PARENT,ANA-ANA,PARENT,false,UBERON_0000001␟UBERON_0000463` |
| `endpoint_key` separator | bytes `342 220 237` (octal) = UTF-8 `E2 90 9F` = **U+241F** |
| Node names containing CR/LF/TAB | 0 — **[I]** from the absence of the script's WARN line in the log; the assistant drew the same conclusion at turn 31. |
| Free disk | 136.82 GB before the first emit; 134.22 GB at the next run |

### 6.2 Import (full variant) — turn 38

| measure | value |
|---|---|
| Imported | 190,531 nodes · 21,813,816 relationships · 88,009,465 properties |
| Relationship import / linking / post-processing | 41 s 334 ms / 6 s 485 ms / 2 s 654 ms |
| Total | `IMPORT DONE in 52s 429ms` (first import, turn 38) |
| Peak memory | 549.0 MiB |
| Second import (turn 42) | Output **[U]**. The handover and status doc say "49 s", 30.90 GiB machine RAM, 4 worker threads — presumably from this second run. |

### 6.3 Gate (full variant) — result reported at turn 43, table at turn 77

The gate's own output was not stored (**[U]**, turn 42). The assistant's account:

| check | result |
|---|---|
| G-A3-1 node count | 190,531 = expected |
| G-A3-2 relationship count | 21,813,816 = expected |
| G-A3-3 distinct composite types | 57 = expected = census |
| G-A3-4 no backtick-forcing type names | 0 offending |
| G-A3-5a constraint targets `(:Node).id` | found |
| G-A3-5b duplicate-insert probe | rejected — the constraint enforces |
| G-A3-6 / G-A3-7 leakage absence | skipped on `full` by design |
| G-A3-8 undirected traversal | reverse `-[r]->` matched 0; `-[r]-` matched 1 |
| G-A3-9 marker agrees with measurement | variant = full; edges, nodes, sha256 agree |
| M-A3-1 (measurement, not a gate) drugs with zero edges | **0** |

### 6.4 Census facts confirmed in the chat — turn 27 (sandbox arithmetic on the real census values)

| fact | value |
|---|---|
| (label, relation) pairs / labels / relations | 57 / 27 / 36 |
| Variant totals | `full` 190,531 / 21,813,816 · `lcc` 189,364 / 21,812,730 |
| Leakage surface | `DRG-BPO/INDICATION` 62 · `DRG-DIS/CONTRAINDICATION` 11,718 · `DRG-DIS/INDICATION` 57,601 · `DRG-DIS/OFF_LABEL_USE` 1,061 · `DRG-PHE/CONTRAINDICATION` 8,279 · `DRG-PHE/INDICATION` 1,027 · `DRG-PHE/OFF_LABEL_USE` 201 = **79,949** |
| `DRG-DIS` total | 70,380 = the whole label |
| Undirected labels | 13: ANA-GEN, BPO-GEN, CCO-GEN, DIS-GEN, DIS-PHE, DRG-BPO, DRG-DIS, DRG-PHE, EXP-BPO, EXP-CCO, EXP-MFN, MFN-GEN, PWY-GEN |
| Nodes by label | GEN 61,306 · DIS 36,345 · BPO 25,754 · PHE 19,341 · DRG 16,766 · ANA 13,120 · MFN 10,161 · CCO 4,052 · PWY 2,805 · EXP 881 |
| Longest composite type | `DRG_GEN__NEGATIVE_ALLOSTERIC_MODULATOR` |
| Filtered expectation | 21,813,816 − 79,949 = **21,733,867** edges, 57 − 7 = **50** types (derived; confirmed later at A3 Step 5 per the status doc) |

The full 57-row pair table is in App. C3b.

### 6.5 Nodes outside the LCC — turns 46, 54

| measure | value |
|---|---|
| Nodes with degree 0, any label | **0** (the only degree-0 node is the `_Meta` marker) |
| DRG with degree 0 / ignoring self-loops | 0 / 0 |
| Excluded nodes | **1,167** — DRG 982 · PHE 164 · DIS 15 · EXP 6 |
| Edges among them | **1,086**, all internal |
| Components | **430** — sizes {2: 364, 3: 55, 4: 3, 5: 6, 6: 1, 226: 1} |
| Degree range | 1 – 63 |
| Method | `upstream_lcc_table` (anti-join against the release's own LCC node file) |
| LCC node file | `data/okg_cache/doi_10_7910_DVN_IYNGEV/2.0/largest_connected_component_nodes.parquet` |

### 6.6 The 226-node component — turns 56, 58, 60, 62

| measure | value |
|---|---|
| Composition | 164 PHE + 62 DRG; prefixes MEDDRA 164, RXNORM 62 |
| Share of whole graph | all 62 RXNORM DRG nodes; all 164 `meddra` PHE nodes |
| Edges | 574, all `DRG-PHE / ADVERSE_DRUG_REACTION` (100% of that relation) |
| Island drugs with an InChIKey | 0 |
| Island drugs also present in the LCC by lower-cased name | 62 / 62 distinct; 64 rows because daptomycin and hydroxocobalamin each match 2 LCC nodes |
| Highest-degree members | lenalidomide 63, hydrochlorothiazide 36, Rash 30, bortezomib 29, Headache 29 |
| Rest of the excluded set | 941 nodes / 512 edges / 429 components — a forest (941 − 429 = 512) **[V]** arithmetic at turn 59 |

### 6.7 Name duplication among LCC drugs — turns 62, 64, 66

| measure | value |
|---|---|
| LCC drugs | 15,784 |
| Duplicate-name groups / nodes involved | 830 / 1,665 (10.5%). Turn 62 printed 831; the extra group is the null-name group, which the later query's `is_in` does not match. |
| Buckets | no InChIKey at all 539 · different keys (salt/stereo variants) 127 · one key + null(s) 95 · same key (true duplicate) 69 |
| DrugBank IDs mapping to >1 LCC drug node | 0 |

### 6.8 Null coverage — turns 66, 68, 70

| measure | value |
|---|---|
| `name` NULL | 4,254 nodes: DRG 2,699 · GEN 1,549 · DIS 4 · PWY 2 |
| The 2,699 null-name drugs | all CHEMBL IDs; `inchi_key` present on 0; `id_prefix` NULL on all |
| `id_prefix` NULL | GEN 61,108 · DRG 15,477 = 76,585 nodes (40% of the graph) — every delimiter-free ID |
| DRG total | 16,766 |

### 6.9 Environment facts observed — turns 22, 24, 28, 38, 54

| fact | value |
|---|---|
| Docker service | `enabled`; `active (running)`; `TriggeredBy: docker.socket` |
| Container before start | `Exited (0) 9 days ago`, image `neo4j:5-community`, no restart policy |
| Region | us-west-2 **[V]** (hostname in the pasted journal) |
| Python env | `/home/ec2-user/retracerx/.venv-data/lib/python3.12/` |
| Import dir ownership | owned by the container's user after every `docker start` (diagnosed turns 29, 41) |
| Release file naming | LCC tables are `largest_connected_component_nodes.parquet` / `…_edges.parquet`; per-type files use full entity names (`nodes/drug.parquet`, `edges/drug_disease.parquet`) — no file name uses the 3-letter codes (turn 52–53) |
| LCC edge file as a cross-check | 21,813,816 − 21,812,730 = 1,086 and 190,531 − 189,364 = 1,167, the same deltas the LCC script measured **[I]** (re-computed from the census variant totals; the assistant suggested this check at turn 53) |
