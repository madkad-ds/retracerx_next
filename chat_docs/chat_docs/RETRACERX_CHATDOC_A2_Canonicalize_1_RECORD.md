# ReTraceRx — Conversation record: A2 (canonicalize the graph; pin Broad and repoDB; freeze the join keys) — Part 1 of 5: what happened

**What this is.** A record of one chat conversation in the `retracerx` project, written so that
(1) step A2 and the key-measurement work that followed it can be re-executed on a fresh machine
without replaying the chat, and (2) the next capability iteration can see every decision,
limitation and deferred idea that came out of it.

**The record is in five parts** (the chat is 107 turns; one file would be too large to save as a
single project doc):

| part | file | contents |
|---|---|---|
| 1 | `RETRACERX_CHATDOC_A2_Canonicalize_1_RECORD.md` (this file) | §0 reading guide · §1 identity · §2 outcome · §3 inputs · §4 turn log |
| 2 | `RETRACERX_CHATDOC_A2_Canonicalize_2_DELIVERABLES_DECISIONS.md` | §5 deliverables · §6 measured results · §7 decisions |
| 3 | `RETRACERX_CHATDOC_A2_Canonicalize_3_PROBLEMS_RERUN.md` | §8 problems and corrections · §9 open items · §10 re-run recipe · §11 enhancement hooks · §12 gaps and reconciliation |
| 4 | `RETRACERX_CHATDOC_A2_Canonicalize_4_EVIDENCE_FILES_COMMANDS.md` | App. A decision files · App. D one-off commands written in the chat · App. E texts that exist only as chat messages |
| 5 | `RETRACERX_CHATDOC_A2_Canonicalize_5_EVIDENCE_OUTPUT.md` | App. C terminal output the user pasted |

Section numbers run across Parts 1–3 and match the other conversation records, so "§10.2" always
means the same place. *App. A, D, E* are in Part 4; *App. C* is in Part 5.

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
- **Files that are more decision than code are reprinted** in Part 4. For this chat those are the
  decision texts of `a6_keys.json` and `a2_decisions.json`. Both files are *generated* by scripts,
  so what is reprinted is the wording the scripts hold, with the stamped numbers marked.
- **Documents the chat produced** (`A2_HANDOVER.md` in two versions, the extended
  `KNOWN_ISSUES.md`) are listed and mapped, not reprinted (§5.2).
- **Texts that exist only as chat messages** (the relationship-type record of turn 104) are
  reproduced in Part 4, App. E.

---

## 0. Reading guide

### Evidence tags used in this record

| tag | meaning here |
|---|---|
| **[V]** | Visible in the transcript — either output the user pasted, or text/code written in the chat. |
| **[I]** | Inferred by the documenter (reasoning or re-computation). Not stated in the chat. |
| **[U]** | Not recoverable from the transcript (an attachment, paste or message whose content was not stored). |

The project's own [V]/[I]/[U] letters mean *verified against real data / inferred / unverified*.
Inside quoted project material (the handover, `KNOWN_ISSUES.md`, App. E1) the letters keep that
meaning; everywhere else in this record they describe **evidence for this record**.

Where it matters, a second marker says **where a result was produced**:
*box* = the EC2 machine against the real data · *sandbox* = the assistant's own authoring
environment, where it ran every script against a small synthetic copy of the data (it never held
the real data; its tool output is not stored in the transcript, so sandbox results are known only
from what the reply says) · *estimate* = reasoning, never run.

### Jargon (defined once)

| term | meaning |
|---|---|
| OptimusKG (OKG) | The biomedical knowledge graph (a network of drugs, diseases, genes and other entities joined by typed links) the project builds on. Release 2.0 was pinned in step A1. |
| canonicalize | Rewrite the downloaded tables into one fixed layout that every later step reads, without changing what the graph says. |
| Parquet / Polars | A compressed, column-oriented table file format / the DataFrame library used to read it. A *lazy scan* reads only what a query needs. |
| manifest / pin / SHA-256 / MD5 | A *manifest* is a small JSON file recording what was downloaded or produced. To *pin* is to fix exactly which bytes are used. SHA-256 and MD5 are fingerprints of a file's bytes. |
| checksum dispute | A1's finding that 27 of the 41 release files publish an MD5 that does not match their bytes (judged harmless there). |
| flat vs stratified files | The release ships the graph twice: *flat* (`nodes.parquet`, `edges.parquet`) and *stratified* (one file per type, e.g. `nodes/drug.parquet`). |
| `properties` / JSON / Struct | The column holding each node's or edge's attributes. In the flat files it is JSON text (a string that must be parsed, "decoded"); a *Struct* is the same data stored as typed sub-columns. |
| dtype / schema inference | A column's data type. Polars can *infer* it by looking at a sample of rows — which goes wrong if the sample is not representative. |
| promote | Copy one attribute out of the `properties` text into its own typed column. |
| label codes | Node types: `DRG` drug, `DIS` disease, `GEN` gene, `PHE` phenotype, `ANA` anatomy, `BPO` biological process, `CCO` cellular component, `MFN` molecular function, `PWY` pathway, `EXP` exposure. An edge *label* joins two of them (`DRG-DIS`); an edge *relation* says what kind of link it is (`INDICATION`). |
| undirected / orientation | An undirected edge means the same thing in both directions but is stored with one node in the `from` column and the other in `to`; which way round is its *orientation*. |
| `endpoint_key` | A column A2 adds to every edge: the two node IDs joined by a separator, sorted first when the edge is undirected, so the same pair gives the same key whichever way round it is stored. |
| census | A1's counted inventory of the pinned graph (`okg_census.json`). |
| gate | A check that stops the pipeline (non-zero exit) when a measured value differs from the expected one. Here G1–G8; M1–M5 are measurements that only report. |
| leakage / leakage surface | *Leakage* is test answers being visible during training or retrieval. The *leakage surface* is the set of edge types that state "this drug is used for this condition": 7 label/relation pairs, 79,949 edges. |
| provenance | Which source databases an edge came from (`properties.sources.direct` / `.indirect`). |
| self-loop / dangling endpoint | An edge from a node to itself / an edge that names a node missing from the node table. |
| fixture | A small synthetic data set built to exercise code (here `tests/a2_fixture.py`). |
| anti-join | Keep the rows of one table that have no match in another. |
| InChIKey / salt form | A 27-character fingerprint of a chemical structure. The same drug sold as different salts has different InChIKeys. |
| biologic | A drug that is a protein or antibody, not a small molecule; it has no InChIKey. |
| DrugBank, ChEMBL, DrugCentral, RxNorm, PubChem | Drug databases, each with its own ID scheme (`DB00341` is a DrugBank ID). |
| UMLS CUI | Concept Unique Identifier from the Unified Medical Language System — an ID for a medical concept (`C0025202`). MRCONSO and MRREL are UMLS's licensed bulk tables of names and of links between concepts. |
| xrefs / CURIE | *Cross-references*: IDs for the same concept in other vocabularies, stored on a node. A CURIE is the compact `VOCAB:ID` form (`UMLS:C1510471`). |
| EFO, MONDO, OBA, Orphanet, DOID, MeSH, OMIM, MedDRA, MedGen, NCIT, SNOMED | Vocabularies. EFO, MONDO, Orphanet and DOID cover diseases; OBA (Ontology of Biological Attributes) covers traits and measurements, not diseases; the rest are medical term systems that appear in `xrefs`. |
| crosswalk | A lookup table translating one vocabulary's IDs into another's. |
| Broad Repurposing Hub | A curated list of drugs with clinical phase and targets — the project's candidate-drug list (step A4). `pert_iname` is its drug-name key; `Launched` is its clinical phase for marketed drugs. |
| repoDB | A public list of drug–indication pairs with trial outcomes — the project's evaluation gold set (step A5). Built from DrugCentral and AACT (a database of ClinicalTrials.gov records). |
| gold set, positives, negatives | Known answers used to score the system: approved drug–disease pairs (positives) and failed-trial pairs (negatives). AUROC and AUPRC are scores that need both. |
| holdout | The pairs set aside for testing (step A7). |
| HGNC / Ensembl | Two gene-naming schemes: HGNC gives symbols (`NOS1`); Ensembl gives IDs (`ENSG…`). |
| KGE / PyKEEN | Knowledge-graph embedding — a model that scores how plausible a missing link is / the library planned for it (step A8, Phase D). |
| Neo4j, relationship type, Cypher | The graph database (step A3); the single type name each stored link carries; its query language. |
| heredoc | A shell construct (`python - <<'PY' … PY`) that runs a few lines of Python pasted into the terminal. |

---

## 1. Identity

| | |
|---|---|
| Chat title | "A2 implementation steps and code" |
| Link | https://claude.ai/chat/545d24df-d44e-4ad4-b476-a2521fe3ef36 |
| Chat last updated | 2026-07-25 02:56 UTC **[V]** |
| Work on the box | Two date clues only. Turn 56 searches a transcript archive named `2026-07-15-13-39-17-retracerx_a2_scripts.txt`, so **[I]** the first part of the chat had been archived by 2026-07-15 13:39. `broad_manifest.json` was written at 2026-07-17T10:32:27Z **[V]** (turn 73). No other paste carries a timestamp. |
| Size | 107 turns, numbered 0–106: 53 user, 54 assistant (the opening reply spans turns 1 and 2). Read end to end. |
| Stage | Phase A (Data Foundations), step **A2** — canonicalize (turns 0–56). The chat then went on to pin the Broad and repoDB sources and measure and freeze the join keys for **A4, A5 and A6** (turns 57–98), set out the relationship-type question for **A3** (turns 99–104), and extend `KNOWN_ISSUES.md` (turns 105–106). |
| Depends on | A0 (machine, environment); A1 (the pinned 41-file snapshot, `okg_manifest.json`, `okg_census.json`, `okg_dispute_audit.json`, `a1_decisions.json`); the how-to with A1's errata merged. |
| Feeds | **A3** (canonical tables; the 57-pair count and the relationship-type notes); **A4** (`broad_compounds.parquet`, the InChIKey key, the gene-symbol bridge); **A5** (pinned repoDB, status and row findings); **A6** (`a6_keys.json`, the no-crosswalk ruling, the open rules); **A7** (`endpoint_key`, the leakage surface); **A8** (orientation and self-loop facts). |

---

## 2. Outcome in brief

- **Canonical graph written and gated.** `data/canon/canon_nodes.parquet` (190,531 rows) and
  `data/canon/canon_edges/<LABEL>.parquet` (27 files, 21,813,816 rows). All nine gates pass on the
  real data (reported at turn 36; visible at turn 47). The edge pass took 17.4 s.
- **Everything is read from the two flat tables.** A1 had frozen `source_tables` to the flat pair,
  and both store `properties` as text, so the typed per-type files the how-to preferred are out of
  scope. The flat pair is checksum-verified, so the 27-file MD5 dispute never touches the output.
- **Nothing is dropped or edited.** `id` is kept verbatim; a few fields are copied out into typed
  columns and the whole `properties` text is kept as `properties_json`. Self-loops (5,761) are
  kept; there are no duplicate edges; nothing is re-oriented or removed.
- **Findings about the graph**: 13 edge labels are undirected, not 12 (the missed one is
  `DIS-PHE`), each stored one way only; the whole `DRG-DIS` label (70,380 edges) is leakage;
  about 30% of `DIS` nodes are OBA traits; only 2,466 `DIS` nodes touch a drug; `xrefs` has a
  different shape per label; 57 distinct (label, relation) pairs.
- **Disease keys**: 1,073 `DIS` nodes carry a `umls_cui` — 2.95% of all, 43.5% of the 2,466 that
  touch a drug. Cross-references add 406 more of those (60.0%). Kept in two separate columns.
- **Broad and repoDB pinned** by SHA-256 plus their own dates (`broad_manifest.json`,
  `repodb_manifest.json`). The user dropped drugrepurposing.info (turn 61).
- **Join keys measured and frozen** in `a6_keys.json`: Broad→OKG by InChIKey, 1,734 of 2,718
  Launched compounds (63.8%); repoDB→OKG drugs by DrugBank ID found in `properties.source_ids`,
  1,905 of 2,381 (80.0%); repoDB→OKG diseases by `umls_cui`, 719 of 1,462 (49.2%).
- **No disease crosswalk.** Of the 743 unmatched repoDB CUIs, 637 have no name-alike in the graph
  at all; a MONDO/DOID bridge would address under 4% of the keyless nodes.
- **Ten faults in the chat's own code** (nine are numbered in the handover), each found by a loud
  failure, a gate or a figure that looked wrong (§8.1).
- **Written in the chat**: twelve scripts and a test fixture; two one-off pin commands; two
  versions of `A2_HANDOVER.md`; `KNOWN_ISSUES.md` extended with sections 9–16.
- **Left open**: three join rules for A6 (shared InChIKeys, salt forms, CUIs that map to two
  nodes); the relationship type for Neo4j (recommended, not frozen); whether `a4_broad_join.py`
  and `a6_freeze_keys.py` ran on the box (no output of either is in the chat).

---

## 3. Inputs

### 3.1 Files and context the user supplied

| turn | what | recoverable? |
|---|---|---|
| 0 | "a handover checklist after A1" (upload) | **[U]** Content not stored. One sentence is quoted at turn 32: "12 of 27 edge labels are undirected". |
| 0 | The how-to "updated after A1 was completed" (upload; the reply's first action reads `/mnt/user-data/uploads/ReTraceRx_PhaseA_Data_Foundations_HowTo_1_.md`) | **[U]** in this chat. **[I]** It is the project doc `ReTraceRx_PhaseA_Data_Foundations_HowTo(1).md` (the errata-merge chat's output; see that chat's record). |
| 85 | A screenshot of the Broad browser's columns with some check-marked | **[U]** The reply's column table (turn 86) shows which columns were meant. |
| 105 | `KNOWN_ISSUES.md` (upload; turn 106 reads `/mnt/user-data/uploads/KNOWN_ISSUES.md`) | **[U]** as a file. **[I]** It is the eight-section version written in the A1 chat; turn 106 quotes its header and three passages. |

Sources the assistant consulted itself **[V]** (the calls are visible; their returned content is
not stored): a web search on drugrepurposing.info (turn 40); the Broad Repurposing Hub page and the
repoDB source code on GitHub, `unmtransinfo/DrugRepoDB` (`assemble.R`, `R/repodb/app.R`), fetched
with `curl` in the sandbox (turn 62); a fetch of the Broad file URL, refused by the site's
`robots.txt` (turn 68); a web search on a Broad public API (turn 86).

### 3.2 The user's 53 messages

Instruction messages word for word; terminal output is in Appendix C (Part 5).

| turn | message |
|---|---|
| 0 | "Here is a handover checklist after A1  was completed (A0 completed previous to A1) and a how-to, which updated after A1 was completed. Provide step by step instructions including any code/scripts required for A2" |
| 3 | "provide very brief context on why canonicalize?" |
| 5 | "after running a2_source_policy.py:" + output ending in a FATAL (App. C1) |
| 7 | "just fyi: ls data/manifest/{okg_manifest,okg_census,okg_dispute_audit,a1_decisions}.json" + the listing (App. C2) |
| 9 | Output of the first shape dump (App. C3) |
| 11 | Output of the targeted dump (App. C4) |
| 13 | "nodes.parquet String" / "edges.parquet String" (App. C5) |
| 15 | "are you sure the new source policy py file provided in the previous message is fixed?  it is giving the same error:" + the same output (App. C6) |
| 17 | `python scripts/a2_source_policy_2.py` and its output — step 1 succeeds (App. C7) |
| 19 | Field inventory for three labels (App. C8) |
| 21 | Node run succeeds; `DIS-GEN` edge run fails (App. C9) |
| 23 | "In the earlier run canon_nodes python script first lines of output was: promoted node fields: {'name': 'String', 'description': 'String', 'inchi_key': 'String', 'umls_cui': 'String', 'symbol': 'String'} What fields were dropped?  How exactly is nested data in properties handled?" |
| 25 | Node re-run and the `DIS-GEN` run with timing (App. C10) |
| 27 | Full edge run and the first gate run — G5 fails (App. C11) |
| 29 | "provide the check code for "G5 — 13 undirected labels vs census 12" as py script?  doesn't run well as is" |
| 31 | Output of `a2_diag_undirected.py` (App. C12) |
| 33 | "okay, which of the three above scripts to run, and in what order?" |
| 35 | *(empty in the stored chat)* **[U]** — the reply shows it carried the passing gate output |
| 37 | One disease node's properties and four coverage figures (App. C13) |
| 39 | "what if I also want to use https://drugrepurposing.info/ I am happy to register and extract data manually within reason" |
| 41 | Output of `a2_diag_dis_keys.py` (App. C14) |
| 43 | "yes" |
| 45 | Node rebuild fails on `xrefs` (App. C15) |
| 47 | Node rebuild passes; all nine gates pass (App. C16) |
| 49 | Source policy re-run and node rebuild (App. C17). The gate output the reply goes on to quote is not in the stored message **[U]** |
| 51 | "special-case URL-form xrefs" |
| 53 | Tail of the node rebuild (App. C18). The gate output the reply quotes is not in the stored message **[U]** |
| 55 | "Yes" |
| 57 | "Help me clear up one thing:  Per the run scripts, DRG nodes have inchi_keys for only 60% of the nodes in OptimusKG?  Why might this be?  And the plan is to use these keys to map to Broad's repurposing hub?" |
| 59 | "would `drugbank_id` work as a key for joining optimusDB and repoDB?" |
| 61 | "Okay, I'm making the decision to drop drugrepurposing.info data entirely.  Instead we'll stick to Broad data and repoDB data for the uses previously discussed (confirm them in the response).  Let's figure out the keys to use for each of these right now - get the data for Broad and repodDB, then pull out all possible candidates from the top level or from properties of optimusKG and check against Broad and repoDB separately for now, and then do the join later downstream." |
| 63 | "provide directions or commands on how to sha256 the manually downloaded repoDB file" |
| 65 | The probe command pasted on one line with its backslashes, and the resulting error (App. C19) |
| 67 | "this is the link (https://repo-hub.broadinstitute.org/public/data/repo-sample-annotation-20240610.txt) that opens from Sample Information Latest Version 8/19/2025 hyperlink" |
| 69 | "for sample:File_date 8/18/2025  for drug information:File_date 8/18/2025" (tab characters shown here as spaces; exact text in App. D11) |
| 71 | "Something wrong in the code re reading dates:" + the FATAL (App. C20) |
| 73 | "Works now.  Output below" + `broad_manifest.json` (App. C21) |
| 75 | "Unable to see the whole output.  Pasting what is visible here:" — the paste itself is not in the stored message **[U]** |
| 77 | *(empty in the stored chat)* **[U]** |
| 79 | "FYI, I'd prompted about DrugBank: would `drugbank_id` work as a key for joining optimusDB and repoDB? [just for logging no response required]" |
| 81 | *(empty in the stored chat)* **[U]** — the reply shows it carried the corrected probe output |
| 83 | "Explain briefly why the repoDB → OKG diseases need to be joined?" |
| 85 | "One identified issue is that for Broad data while bulk download (ie html page) of sample has InChI key, the annotation aka full file from bulk download does not.  It can only be got from the public API.  Screenshot of all available keys from their browser.   Provide information and scripts about how to get the full data and the check marked keys (in screenshot) using public API for Broad" |
| 87 | "Got it - naming of these files is confusing.  sample landed as a sampling rather than a physical sample information file.  No response required." |
| 89 | "repoDB → OKG diseases apart from umls_cui, can MeSH IDs, OMIM IDs, MedDRA Codes (found in stratified nodes/DIS.parquet files in the properties key, that contains xref key) be used to join as well.  ie. join all possible by umls_cui then all possible by MeSH IDs, then by OMIM IDs and so on." |
| 91 | "How about using a translation bridge from MONDO/DOID in OKG to UMLS CUIs?  Are there enough nodes in OKG without UMLS CUIs to make this worth the effort to map and then to join with repoDB CUIs?" |
| 93 | Output of `a6_dis_headroom.py` (App. C22) |
| 95 | "yes fold all into a6_keys.json" |
| 97 | "Provide updated A2 comprehensive handover checklist along with errata" |
| 99 | "Provide context on all checks, results/confirmations and decisions made about relationship TYPE for neo4j as bullet points" |
| 101 | "distinct (label,relation) pairs: 57" and the per-label top five (App. C23) |
| 103 | "provide the full set of bullet points re relationship-TYPE updated with the new information" |
| 105 | "Provide KNOWN_ISSUES.md updated to A2 completion" |

### 3.3 State inherited from A1 (as the chat found it)

| fact | value | seen at |
|---|---|---|
| Repo directory on the box | `/home/ec2-user/retracerx` | App. C1 |
| The four A1 files | `data/manifest/okg_manifest.json`, `okg_census.json`, `okg_dispute_audit.json`, `a1_decisions.json` | App. C2 |
| Snapshot location | `data/okg_cache/doi_10_7910_DVN_IYNGEV/2.0/` — 41 files | App. C4 |
| `okg_manifest.json` → `files` | An **object keyed by relative path** (not a list). Each entry: `dataverse_file_id`, `filesize_bytes`, `remote_checksum_type`, `remote_checksum_value`, `local_path`, `sha256`, and `checksum_dispute` (`reason`, `algorithm`, `remote`, `local`) on the 27 disputed files. | App. C4 |
| `okg_dispute_audit.json` | Top level `dataset_version`, `n_disputed` (27), `test1`, `test2`. `test1[file]` = `local_md5`, `v1_md5`, `v2_metadata_md5`, `identical_to_v1`; `test2[file]` = `flat_rows`, `strat_rows`, `keys_match`. It stores evidence, not a verdict per file. | App. C3, C4 |
| `a1_decisions.json` | `graph_variant` = `full`; `dataset_version` = `2.0`; `source_tables` = `["nodes.parquet", "edges.parquet"]` | App. C4 |
| Census | 190,531 nodes; 21,813,816 edges; 10 node labels; 27 edge labels; 36 relations; `directionality` array with 13 entries `undirected: true`; leakage surface 7 pairs / 79,949 edges | App. C11, C12 |
| Python environment | `.venv-data`, Python 3.12, Polars — as left by A0/A1 | App. C9 (paths in the traceback) |

---

## 4. Turn log

One row per exchange (user turn → assistant reply). "→" points to where the substance is recorded.

| turns | user asked / supplied | what the reply did | → |
|---|---|---|---|
| 0–2 | A1 handover and the how-to; asks for A2 steps and scripts | Read the how-to; tried Polars behaviour in the sandbox; wrote five scripts and a synthetic fixture (39 nodes, 82 edges). Four steps: source policy → nodes → edges → verify. Said every count gate is "[U] until it meets the real 877 MB". Expected drugs and diseases to take the typed per-type files. Two errata for the how-to. | §5.1, §7 |
| 3–4 | Why canonicalize? | Four reasons: one layout decided once; the choice of source file is a judgement; A6 can only be a join if the keys survive; a reproducible result needs a row to point at. "Canonicalize ≠ clean". | §7.2 |
| 5–6 | First run of step 1 stops with a FATAL | "my loaders guessing at A1's output shape and guessing wrong — not data problems." The audit warning should have been fatal. "I'm not going to guess a third time" — a command to print the real shapes. | §8.1 A2-1, App. D1 |
| 7–8 | Listing of the four A1 files | Diagnosis unchanged; asks for the dump. | — |
| 9–10 | Dump output (two keys per file) | Its dump function "was badly written … my error, twice over now". A targeted dump. | App. D2 |
| 11–12 | Targeted dump: the real shapes | Loaders rewritten to the real shapes; file status derived from the audit's evidence; a missing audit is now fatal. `source_tables` = the flat pair "is a real A1 decision, not a bug", so the per-type files are out of scope, the typed fast path does not exist, and the `--stratified-policy` option is inert. Fixture rewritten. Check the `properties` type. | §5.1, §7.1 D5, App. D3 |
| 13–14 | Both flat tables: `String` | The field inventory from step 1 is "now load-bearing". Decoding is narrow (edges: only `sources`; nodes: only the promoted fields). The cost is 27 passes over `edges.parquet`, kept for per-label restart. Timing command for the largest label. | §7.2 |
| 15–16 | "it is giving the same error" | "Yes — but you're running the wrong file": both messages come from `a2_common.py`, which was not replaced. Checks for the right copy. | §8.4, App. D4 |
| 17–18 | Step 1 succeeds (run as `a2_source_policy_2.py`) | Step 1 is green. Check that four fields are in the inventory before the long pass. | §6.2, App. D5 |
| 19–20 | Inventory: all four present | Property blobs are wide (43 / 23 / 28 fields). Go ahead with nodes, then time `DIS-GEN`. | §6.2 |
| 21–22 | Nodes written; `DIS-GEN` fails to decode | "Real bug, and my design error": a type inferred from a sample was used as the decode type. `sources` now decoded at a fixed shape; node fields decoded as text; regression added to the fixture. | §8.1 A2-2 |
| 23–24 | What was dropped? How is nested data handled? | "Nothing was dropped." Promotion is a copy; `properties_json` is the original string. | §7.1 D7 |
| 25–26 | `DIS-GEN`: 9,734,774 rows in 9.6 s | Performance worry unfounded; no rewrite. Run all labels, then the gate. | §6.3 |
| 27–28 | All 27 labels in 17.4 s; gate G5 fails (13 vs 12); M1–M4 | "the gate failure is not the important one." Do not edit the expected value — find out who is right. "umls_cui at 2.95% is the real news"; bets the IDs sit in `concept_ids`. Two check commands. | §6.4–§6.5, App. D6, D7 |
| 29–30 | Asks for the G5 check as a script | `a2_diag_undirected.py`. Suspects the 12 came from A1 prose; guesses `DIS-PHE`. | §5.1 |
| 31–32 | Flat 13 = stratified 13 = census 13 | "The 12 is mine — I lifted it from A1's prose handover … The gate caught my constant, not your data." G5 now compares the set of undirected labels with the census array. | §8.1 A2-5 |
| 33–34 | Which of the three files to run? | Only `a2_verify_canon.py`; the other two are a module and the test harness. | — |
| 35–36 | *(empty)* | "A2 is done. 9/9 gates, exit 0". What each later step inherits. Says `description` is absent from every label. Two errata. Open: `umls_cui` at 2.95%. | §6.4, §8.5 |
| 37–38 | One disease node; coverage of four fields | "My hypothesis was wrong": `concept_ids` is the same 3%. "36,345 is the wrong denominator" — wrote `a2_diag_dis_keys.py`. | §8.3 |
| 39–40 | Could drugrepurposing.info be used too? | "Worth doing, but not as a graph source": an evaluation set, with licence, terms-of-service and versioning cautions. | §7.1 D11 |
| 41–42 | 1,073 of 2,466 drug-touched = 43.5% | "43.5%, not 2.95%. M3's denominator was wrong". Three findings: all of `DRG-DIS` is leakage; OBA is 30% of `DIS`; `xrefs` is a second route (estimated ~60%). Proposes two new columns and a measurement M5. | §6.6 |
| 43–44 | "yes" | Added `umls_cui_xrefs`, `xref_vocabs` and M5. | §5.1 |
| 45–46 | Node rebuild fails: an object where a string was expected | "Real regression, mine, from an hour ago": gene `xrefs` are objects. Shape now measured per label; a shape that cannot be proven is not promoted. "Three bugs today, all one mistake". | §8.1 A2-3 |
| 47–48 | Rebuild passes; nine gates pass; disease `xrefs` not promoted, M5 shows 0 | The 2,000-row sample, sized for edge files, had been applied to the node file. Node labels now inventoried in full. | §8.1 A2-4 |
| 49–50 | Policy re-run; disease `xrefs` promoted | "60.0%, up from 43.5%"; over all `DIS`, 2.9% → 24.0%; 987 drug-touched diseases have no key. `https` appears as a vocabulary. "A2 is complete." | §6.6 |
| 51–52 | "special-case URL-form xrefs" | Vocabulary recovered from the URL path. CUIs deliberately not harvested from URLs. | §8.1 A2-6 |
| 53–54 | Node rebuild | `URL` now 14th in the vocabulary list; M5 unchanged. "A2 is closed." | — |
| 55–56 | "Yes" (to a handover) | `A2_HANDOVER.md`, first version. | §5.2 |
| 57–58 | Why do only 60% of drugs have an InChIKey? Is that the Broad key? | Two explanations (a structure-derived key cannot exist for biologics, or an unfilled field) and a test. For Broad, the coverage that matters runs from Broad to OKG. | §8.3, App. D8 |
| 59–60 | Would `drugbank_id` work for repoDB? | As the node ID, no (7.3% of drugs). As a cross-reference inside `properties`: possibly, but unmeasured. | §8.3, App. D9 |
| 61–62 | **Decision**: drop drugrepurposing.info; get Broad and repoDB; measure every candidate key | Confirmed the uses. Read repoDB's source code: eight columns, four status values, one row per trial, no DrugCentral ID. Wrote `a5_key_probe.py`. Download instructions. | §7.1 D11, §5.1 |
| 63–64 | How to SHA-256 the repoDB download | Commands, and a one-off that writes `repodb_manifest.json`: "A bare hash in a shell history isn't a pin". | App. D10 |
| 65–66 | Probe fails to parse its arguments | The pasted backslashes. Warns that the two Broad files look like different vintages. | §8.4 |
| 67–68 | The "latest 8/19/2025" link serves a file named `…20240610.txt` | "Broad's filename is not its version" — read the `!File_date` header line. | App. D11 |
| 69–70 | Both files say `8/18/2025` | "My mismatch warning was wrong; ignore it." One-off pin of both files → `broad_manifest.json`. | App. D12 |
| 71–72 | The pin refuses: "different vintages" | Header lines are padded with tabs; strip them. | §8.1 |
| 73–74 | Works; manifest pasted | "I was wrong that InChIKey is Broad's only bridge" (there is a PubChem column). The sample file has one row per physical sample. Probe gains a salt-form check and a PubChem route. | §5.1 |
| 75–78 | Partial probe output (not stored); turns 76 and 77 are empty | "Two of my bugs in there, and one big finding": Launched counted per sample row (9,009); any number classed as PubChem; and DrugBank IDs inside `source_ids` reach 80.0% of repoDB's drugs. Probe corrected. | §8.1 A2-7, A2-8 |
| 79–80 | Logs the earlier DrugBank question | "Your instinct was right and my framing buried it under a caveat." | — |
| 81–82 | *(empty)* | "Keys are settled": 63.8% / 80.0% / 49.0%. New: OKG InChIKeys are not unique; 148 Broad compounds have more than one. | §6.8–§6.9 |
| 83–84 | Why must repoDB diseases be joined to OKG? | Without the link A7 cannot define evaluable positives or remove leakage, and A8 cannot score. The other CUIs are "unaskable questions". | — |
| 85–86 | Asks for a Broad public-API script | "you don't need the API, and there isn't one." The browser view is the join of the two files — `a4_broad_join.py`. | §5.1 |
| 87–88 | File naming was confusing (no response required) | "Sample" means a physical specimen. | — |
| 89–90 | Could MeSH, OMIM, MedDRA IDs be joined in turn? | repoDB has only the CUI, so every route must end at a CUI. Measure the ceiling first — `a6_dis_headroom.py`. | §5.1 |
| 91–92 | A MONDO/DOID → UMLS bridge? | "Same denominator trap": the cap is repoDB's unmatched CUIs. On the cross-reference route: "we've already run this experiment" (717 → 717). Script reports the namespace of keyless nodes; null-versus-empty bug fixed. | §8.1 A2-9 |
| 93–94 | Headroom output | "a MONDO/DOID bridge is close to useless here." 49.2% is "a coverage boundary". "My read: don't build any crosswalk." | §6.10, §7.1 D9 |
| 95–96 | "yes fold all into a6_keys.json" | `a6_freeze_keys.py`, a generator that stamps the measured numbers into the decision file. | App. A1 |
| 97–98 | Updated comprehensive handover with errata | `A2_HANDOVER.md`, second version: 15 errata, 9 failures, the keys. | §5.2 |
| 99–100 | Context on the Neo4j relationship type | "no relationship-TYPE decision has been frozen." Constraints and a command to count the pairs. | App. D13 |
| 101–102 | 57 pairs | Favours a composite type; the delete-or-re-import choice "comes first". | §7.3 |
| 103–104 | Full updated bullet list | "Relationship TYPE for Neo4j — full record". | App. E1 |
| 105–106 | `KNOWN_ISSUES.md` to A2 completion | Extended, not rewritten: header, three stamps on A1 sections, new sections 9–16. | §5.2 |
