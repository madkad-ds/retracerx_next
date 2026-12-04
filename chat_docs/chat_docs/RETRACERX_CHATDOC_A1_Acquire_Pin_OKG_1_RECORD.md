# ReTraceRx — Conversation record: A1 (acquire and pin OptimusKG) — Part 1 of 3: what happened

**What this is.** A record of one chat conversation in the `retracerx` project, written so that
(1) step A1 can be re-executed on a fresh machine without replaying the chat, and (2) the next
capability iteration can see every decision, limitation and deferred idea that came out of it.

**The record is in three parts** (one file would be too large to save as a single project doc):

| part | file | contents |
|---|---|---|
| 1 | `RETRACERX_CHATDOC_A1_Acquire_Pin_OKG_1_RECORD.md` (this file) | §0 reading guide · §1 identity · §2 outcome · §3 inputs · §4 turn log · §5 deliverables · §6 measured results |
| 2 | `RETRACERX_CHATDOC_A1_Acquire_Pin_OKG_2_DECISIONS_RERUN.md` | §7 decisions · §8 problems and corrections · §9 open items · §10 re-run recipe · §11 enhancement hooks · §12 gaps and reconciliation |
| 3 | `RETRACERX_CHATDOC_A1_Acquire_Pin_OKG_3_EVIDENCE.md` | App. A the hand-written decisions file · App. C terminal output the user pasted · App. D one-off commands written in the chat · App. E texts that exist only as chat messages |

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
  `a1_decisions.json`.
- **Documents the chat produced** (known-issues, how-to errata, upstream issue draft) are listed
  and mapped, not reprinted (§5.2).
- **Texts that exist only as chat messages** (the opening hand-off message, the turn-41 task list,
  the closing note) are reproduced in Part 3, App. E.

---

## 0. Reading guide

### Evidence tags used in this record

| tag | meaning here |
|---|---|
| **[V]** | Visible in the transcript — either output the user pasted, or text/code written in the chat. |
| **[I]** | Inferred by the documenter (reasoning or re-computation). Not stated in the chat. |
| **[U]** | Not recoverable from the transcript (an attachment or paste whose content was not stored). |

The project's own [V]/[I]/[U] letters first appear in this chat (the how-to errata, turn 39), where
they mean *verified against the pinned release / inferred / unverified*. Inside quoted project
material the letters keep that meaning; everywhere else in this record they describe **evidence
for this record**.

Where it matters, a second marker says **where a result was produced**:
*box* = the EC2 machine against the real data · *sandbox* = the assistant's own authoring
environment (it unpacked the `optimuskg` package there and syntax-checked scripts; it never held
the data) · *estimate* = reasoning, never run.

### Jargon (defined once)

| term | meaning |
|---|---|
| OptimusKG (OKG) | The biomedical knowledge graph (a network of drugs, diseases, genes and other entities joined by typed links) that the project builds on. |
| Harvard Dataverse | The public data repository that hosts OptimusKG's files. |
| DOI | Digital Object Identifier — a permanent handle. Here `doi:10.7910/DVN/IYNGEV` names the *dataset*; versions (1.0, 2.0) sit underneath it. |
| client vs release | The *client* is the Python package `optimuskg` (version 1.0.0) that downloads the files. The *release* (or `dataset_version`) is the version of the graph data itself. They are numbered independently. |
| pin | Fix exactly which data is used, so a later run gets the same bytes or fails visibly. |
| manifest | A small JSON file recording what was downloaded: version, file list, sizes, checksums. |
| checksum / MD5 / SHA-256 | A short fingerprint of a file's bytes; two kinds of fingerprint. A mismatch means the bytes differ from what was expected. |
| drift | The upstream data changing after it was pinned. |
| datafile ID / predecessor | Dataverse's numeric ID for one stored file. When a file is replaced in a new version, the new entry points back to the old one (`rootDataFileId`, `previousDataFileId`). |
| Parquet | A compressed, column-oriented file format for tables. |
| Polars / lazy scan | A DataFrame library. A *lazy scan* (`scan_parquet`) reads only the columns and rows a query needs; an *eager* read loads the whole file. |
| flat vs stratified files | The release ships each graph twice: *flat* (`nodes.parquet`, `edges.parquet`, all types in one table) and *stratified* (one file per type, e.g. `nodes/drug.parquet`). |
| `properties` | The column holding each node's or edge's attributes — a JSON text string in the flat files, a typed structure (*Struct*) in the stratified ones (as stated in the chat). |
| LCC / `full` | *Largest connected component*: the biggest part of the graph in which every node can reach every other. The release ships an LCC-only copy as well as the `full` graph. "Graph variant" means which of the two is used. |
| label codes | Node types: `DRG` drug, `DIS` disease, `GEN` gene, `PHE` phenotype, `ANA` anatomy, `BPO` biological process, `CCO` cellular component, `MFN` molecular function, `PWY` pathway, `EXP` exposure. An edge *label* joins two of them (`DRG-DIS`); an edge *relation* says what kind of link it is (`INDICATION`). |
| census | The project's counted inventory of the pinned graph (`okg_census.json`). |
| leakage / leakage surface | *Leakage* is test answers being visible during training or retrieval. The *leakage surface* is the set of edge types that state "this drug is used for this condition" and so must be removed before evaluation. |
| holdout / split | The drug–disease pairs set aside for testing. *Drug-cold* and *disease-cold* splits hold out whole drugs or diseases; a *temporal* split tests on facts that appeared after the training data. |
| anti-join | Keep the rows of one table that have no match in another. |
| InChIKey | A 27-character fingerprint of a chemical structure; the same compound gets the same key in different databases. |
| ChEMBL, DrugBank, RxNorm, DrugCentral | Drug databases, each with its own ID scheme. |
| UMLS CUI | Concept Unique Identifier from the Unified Medical Language System — an ID for a medical concept. |
| MONDO, EFO, OBA, Orphanet | Ontologies (controlled vocabularies). MONDO and Orphanet cover diseases; EFO is Open Targets' mixed disease/trait vocabulary; OBA (Ontology of Biological Attributes) covers traits and measurements, not diseases. |
| repoDB | A public list of drug–indication pairs with trial outcomes; the project's gold standard for evaluation (step A5). |
| Broad Repurposing Hub | A curated list of drugs with clinical phase and targets; the project's candidate-drug list (step A4). |
| UniChem, OxO | Web services that translate IDs between chemistry databases (UniChem) and between ontologies (OxO). |
| HGNC / Ensembl | Two gene-naming schemes: HGNC gives symbols (`NOS1`); Ensembl gives IDs (`ENSG…`). |
| KGE | Knowledge-graph embedding — a model that scores how plausible a missing link is (Phase D). |
| `tee`, `jq`, `scp`, `tmux` | Command-line tools: copy output to a log file; query JSON; copy files over SSH; keep a session alive if the connection drops. |

---

## 1. Identity

| | |
|---|---|
| Chat title | "Retracerx Data Foundations A1" |
| Link | https://claude.ai/chat/d96701d4-c949-4f73-9382-54dfce56c292 |
| Chat last updated | 2026-07-22 13:14 UTC **[V]** — the same stamp as the A0 chat, so **[I]** it is not the work date |
| Work on the box | 2026-07-15, as written into `a1_decisions.json` at turns 31 and 35 (`"decided_on"`). No pasted output carries a timestamp. |
| Size | 44 turns (22 user, 22 assistant), numbered 0–43. Read end to end. |
| Stage | Phase A (Data Foundations), step **A1** — acquire and pin OptimusKG — including **A1.5**, the graph-variant decision. |
| Depends on | A0 (the machine, the repo clone, the Python environment); the Phase A how-to (v1), uploaded to the chat. |
| Feeds | **A2** (the census is its schema reference); every later step, through the pinned snapshot and `a1_decisions.json`; the later chat that applied this chat's errata to the how-to. |

---

## 2. Outcome in brief

- **The how-to's A1 did not pin anything.** `set_doi()` selects a dataset, not a version, and the
  client always takes the latest version. The latest was **2.0** (published 2026-05-06), not the
  1.0 that the client and the upstream documentation describe.
- **Release 2.0 pinned**: all 41 files (877.3 MB) downloaded, each with its own SHA-256 recorded in
  `data/manifest/okg_manifest.json`; a later run exits non-zero if Dataverse serves another version.
- **27 of the 41 files publish an MD5 that does not match their bytes.** Investigated over turns
  8–25 and judged benign: the 27 are exactly the files unchanged since 1.0. Recorded in the
  manifest, not suppressed.
- **Census written** (`okg_census.json`): 190,531 nodes / 21,813,816 edges, 10 node labels,
  27 edge labels, 36 relations; leakage surface 7 label/relation pairs, 79,949 edges. Counts equal
  the published 1.0 figures, so 2.0 was judged a property-only refresh.
- **Graph variant frozen as `full`** (`a1_decisions.json`): the LCC copy would drop 1,167 nodes,
  982 of them drugs.
- **Findings for later steps**: node IDs are mixed-namespace (drugs 92% ChEMBL; diseases split
  across EFO, MONDO and OBA); about 30% of `DIS` nodes are traits, not diseases; the real column
  names differ from the how-to's.
- **Written in the chat**: six scripts (five run, one deliberately left for A6), one environment
  file, one decisions file, three documents (`KNOWN_ISSUES.md`, `HOWTO_ERRATA.md`,
  `UPSTREAM_ISSUE.md`).
- **End state**: committed and pushed (turn 42). Left open: the upstream issue not filed;
  `a1_keycoverage.py` not run; the temporal-split check not run.

---

## 3. Inputs

### 3.1 Files and context the user supplied

| turn | what | recoverable? |
|---|---|---|
| 0 | `ReTraceRx_PhaseA_Data_Foundations_HowTo.md` (upload; the reply's first action was to read `/mnt/user-data/uploads/ReTraceRx_PhaseA_Data_Foundations_HowTo.md`) | **[U]** Content not stored. Fragments are quoted in turns 7 and 39. The project holds a later version with this chat's errata merged (`ReTraceRx_PhaseA_Data_Foundations_HowTo(1).md`). |
| 0 | The A0 hand-off, pasted as the opening message | **[V]** App. E1. |

Sources the assistant consulted itself at turn 1 **[V]** (the calls are visible; their returned
content is not stored): a web search for the `optimuskg` package; `pypi.org/project/optimuskg/`;
the Dataverse API for the DOI; `optimuskg.ai/docs`, `/docs/optimuskg-client`,
`/docs/graph-schema/nodes`, `/docs/graph-schema/edges`; the Dataverse dataset page; and the
`optimuskg` 1.0.0 package itself, downloaded and unpacked in the sandbox (`__init__.py`,
`_config.py`, `_paths.py`, `_dataverse.py`, `api.py`, `_graph.py`).

### 3.2 The user's 22 messages

Instruction messages word for word; terminal output is in Appendix C.

| turn | message |
|---|---|
| 0 | The A0 hand-off (ten bullets, App. E1) followed by: "Provide step by step instructions including any code/scripts required for A1" |
| 2 | "python -c "import optimuskg, polars; print(optimuskg.__version__, polars.__version__)" output is: 0.1.0 1.42.1" |
| 4 | "okay - so is it not necessary to import the right version of optimuskg python library to the env?" |
| 6 | Output of `a1_pin_okg.py --list` (App. C1) |
| 8 | First pin run, stopping at `nodes/gene.parquet` (App. C2) |
| 10 | Dataverse metadata for `gene.parquet`, two download hashes, parquet columns and rows (App. C3) |
| 12 | Predecessor hash and the 41-row replacement table (App. C4) |
| 14 | Output of the three tests (App. C5) |
| 16 | The turn-14 output again, then the output of `a1_diag_gene.py` (App. C6) |
| 18 | `a1_pin_okg.py: error: unrecognized arguments: --allow-checksum-dispute` (App. C7) |
| 20 | "there is a single version of a1_pin_okg provided, two versions of a1_census_okg copied separately (_2 suffix for second script) and one version of a1_diag_gene" |
| 22 | Tail of the full pin run: 41 files, 14 checksum-verified, 27 disputes (App. C8) |
| 24 | *(empty in the stored chat)* **[U]** — the reply shows it carried the output of `a1_audit_disputes.py` |
| 26 | "output of census is truncated in the terminal. how to view written file?" — the reply refers to "what you pasted" (census output); that paste is not in the stored message **[U]** |
| 28 | ID-prefix histogram, 24 rows (App. C9) |
| 30 | "okay, I will run a1_key_coverage.py but before I do; A1.4 is done - confirm?  Then what further steps remaining in A1?" |
| 32 | Census summary JSON (App. C10) |
| 34 | LCC-dropped nodes by label (App. C11) |
| 36 | "provide updated KNOWN_ISSUES.md file" |
| 38 | "Provide a md file with all known changes required for ReTraceRx_PhaseA_Data_Foundations_HowTo.md" |
| 40 | "Provide a bullet point list of all tasks accomplished for A1" |
| 42 | "changes committed and pushed to remote branch on git.  just for logging, no response required." |

### 3.3 State inherited from A0 (as the opening message states it)

| fact | value |
|---|---|
| Access | `ssh retracerx`, user `ec2-user`; ports 7474/7687 tunnelled; only port 22 open |
| Instance | g6e.xlarge, Amazon Linux GPU AMI; public DNS changes on every stop/start (no Elastic IP) |
| Repo | public repo cloned over HTTPS; pushing needs a PAT (personal access token); work from the repo root |
| `.gitignore` | `.venv-data/`, `neo4j/data/`, `neo4j/import/`, `data/okg_cache/` |
| Python | `.venv-data` on 3.12.13; `uv` at `~/.local/bin`, put on PATH by an `export` line |
| Packages | `optimuskg==1.0.0`, `polars==1.42.1`, `pyarrow==25.0.0`, `rdkit==2026.3.3`, `duckdb==1.5.4`, `neo4j==6.2.0`, `pykeen==1.11.1`, `torch==2.13.0`, `requests==2.34.2` (78 in all) |
| Neo4j | container `retracerx-neo4j` — stopped; not used in A1 |
| Repo directory on the box | `/home/ec2-user/retracerx` **[V]** (cache path printed at turn 6) |

---

## 4. Turn log

One row per exchange (user turn → assistant reply). "→" points to where the substance is recorded.

| turns | user asked / supplied | what the reply did | → |
|---|---|---|---|
| 0–1 | A0 state; asks for A1 steps and scripts | Read the how-to; checked PyPI, Dataverse, the upstream docs and the unpacked package. Said A1 as written "won't do what it claims": `set_doi()` pins nothing, `__version__` is the wrong string, `get_file()` checks no integrity, `load_graph()` is eager. Wrote `a1_pin_okg.py` and `a1_census_okg.py` (first versions). Steps A1.0–A1.6. Listed how the real schema differs from the how-to; said drug IDs are DrugBank and disease IDs MONDO. | §5, §7, §8.3 |
| 2–3 | Version check prints `0.1.0 1.42.1` | "That's the bug": the 1.0.0 package hardcodes `__version__ = "0.1.0"`. Added the missing `mkdir logs` and its `.gitignore` line. Asked for the `--list` output. | §6.1, App. D1 |
| 4–5 | Is the right library version needed? | The library is right (1.0.0 is the newer of two PyPI releases). Two separate things: the library version pins the *code*; `dataset_version` + SHA-256 pins the *graph*. Lock the environment with `uv pip freeze`. | §7 |
| 6–7 | `--list`: version 2.0, 41 files, 877.3 MB | The docs describe 1.0; the client had silently served 2.0. Withdrew its memory warning. Download everything (`--all`). Rewrote the census script. Proposed a temporal split from 1.0 vs 2.0. | §5.1, §8.3 |
| 8–9 | First pin run stops: MD5 mismatch on `nodes/gene.parquet` | Not truncation — the size check had passed. Three candidate causes and a diagnostic. Patched the pin script: retry, print both hashes, `--allow-checksum-dispute`. | §8.2, App. D2 |
| 10–11 | Metadata; two identical downloads; parquet reads 61,306 rows | "Your bytes are correct; Dataverse's metadata is stale" — hypothesis: checksum carried over from the replaced file. Test: hash the predecessor; list which files were replaced. | §8.2, App. D3 |
| 12–13 | Predecessor's hash equals the user's bytes; 41 files shown as REPLACED | Hypothesis reversed: Dataverse may be serving 1.0 bytes — "Don't run" the dispute flag. Own audit bug: `root = -1` means *no* predecessor (40 of 41 replaced). Three further tests. | §8.2, App. D4 |
| 14–15 | disease 2.0 ≠ 1.0; GEN in LCC = 61,306; `versions/1.0` → HTTP 200 | Called its own test 2 "badly designed" (equal is inconclusive). Wrote `a1_diag_gene.py`: compare GEN rows across MD5-verified 1.0 and 2.0 LCC node tables. Temporal split "confirmed". | §8.2, §5.1 |
| 16–17 | `a1_diag_gene.py`: GEN identical across releases | Verdict: the file is correct and the 2.0 metadata MD5 is wrong; now run with `--allow-checksum-dispute`. First `KNOWN_ISSUES.md` (two sections). A1 checklist. | §8.2, §5.2 |
| 18–19 | `unrecognized arguments: --allow-checksum-dispute` | The box still has the pre-patch script. `grep` checks; copy by `scp`, or commit on the laptop and pull. | §8.1 F2, App. D5 |
| 20–21 | One pin file, two census files (`_2`), one diag file had been downloaded | The patched pin script had been re-presented under the same filename. Re-issued both scripts as `…_v2.py` with reference MD5s; corrected its own `grep` counts. | §8.1 F2, App. D5 |
| 22–23 | Full pin run: 41 files, 14 verified, 27 disputed | Systemic, not isolated. Hypothesis: the 27 are exactly the files unchanged since 1.0. Wrote `a1_audit_disputes.py` (two tests). Every file on the critical path is among the verified 14. | §6.4, §8.2 |
| 24–25 | *(message empty in the stored chat)* | "Perfect partition": 14/14 verified files changed since 1.0; 0/27 disputed files did; all 27 agree with the verified flat tables. Caveat on its own script: test 2 compares keys, not properties. Drafted `UPSTREAM_ISSUE.md`. | §6.5, §5.2 |
| 26–27 | Census output scrolls off the terminal — how to view the file? | `less` and `jq`. Every edge count equals 1.0's, so 2.0 is a property refresh and the temporal split is "probably dead, and I oversold it three times". `id_examples` is a one-row sample; prefix-histogram command. | §6.6, App. D6–D8 |
| 28–29 | Prefix histogram | Node totals also equal 1.0's. Drugs 92% ChEMBL; diseases a mix of EFO, MONDO and OBA; about 30% of `DIS` are OBA traits. Wrote `a1_keycoverage.py`. | §6.7, §5.1 |
| 30–31 | Is A1.4 done? What remains? | Done, pending a check that `lcc_delta` is populated. Remaining: A1.5 (variant — recommends `full`) and A1.6 (commit). `a1_keycoverage.py` "is misnamed — it's an A6 gate". Draft `a1_decisions.json`. | §7, App. A2 |
| 32–33 | Census summary | Drift against 1.0 = 0 nodes, 0 edges. 27 labels, 36 relations. LCC drops 1,167 nodes — its earlier "~0.1%" was "off by 6x". Command to break the dropped nodes down by label. | §6.6, App. D10 |
| 34–35 | Dropped nodes: DRG 982, PHE 164, DIS 15, EXP 6 | Decision `full`; final `a1_decisions.json`. Three findings to add to `KNOWN_ISSUES.md`. "That's A1 complete." | §7 D3, App. A1 |
| 36–37 | "provide updated KNOWN_ISSUES.md file" | Full rewrite, eight sections. | §5.2 |
| 38–39 | A file of all changes the how-to needs | `HOWTO_ERRATA.md`: 55 tagged items, section by section; pitfalls re-ranked. | §5.2 |
| 40–41 | Bullet list of everything accomplished in A1 | The list. | App. E2 |
| 42–43 | Committed and pushed (logging only) | "Logged — A1 closed"; named the three files that are the contract for later steps and A2's starting point. | App. E3 |

---

## 5. Deliverables

### 5.1 Scripts and data files

The scripts are **not reprinted** in this record; the repository is their source. The decisions file
is reprinted in Part 3 (App. A). The "reference MD5" column is the fingerprint the chat itself gave
for the final version of a script (turns 21, 23, 29) — a quick way to check whether a repository
copy is the version the chat ended with.

| file (repo path) | role | written | edited | reference MD5 (chat) | ran on the box in its final form? |
|---|---|---|---|---|---|
| `scripts/okg_env.sh` | Environment file, sourced from the repo root: sets `OPTIMUSKG_DOI`, `OPTIMUSKG_SERVER` and `OPTIMUSKG_CACHE_DIR` (= `$PWD/data/okg_cache`). Typed in by a shell here-document. | 1 | — | — | Yes **[V]** (sourced in the user's pastes at turns 16, 18). |
| `scripts/a1_pin_okg.py` | Resolves the latest Dataverse version and its file table; refuses a non-released version; drift check against an existing manifest; disk-headroom check; downloads through the client; verifies size and published checksum; records its own SHA-256; writes `okg_manifest.json`. Options `--list`, `--all`, `--files`, `--verify`, `--allow-checksum-dispute`. | 1 | 9 (two edits) | `cb719ad8fc6aa9fc12d9cfb21e1d3c01` | Yes **[V]** (turn 22). The first version ran at turns 6 (`--list`) and 8 (default file set; stopped). |
| `scripts/a1_census_okg.py` | Counts the pinned snapshot with lazy scans and writes `okg_census.json`. | 1 | 7 (rewritten whole) | `74b9a9fe2339dd9bd585f2ef05ebd517` | Yes **[V]** — the summary at turn 32 has keys only the turn-7 version writes. No sign the first version was ever run. |
| `scripts/a1_diag_gene.py` | Downloads the 1.0 LCC node table, MD5-verifies it and the 2.0 one, and compares the GEN rows (ids and `properties`) across releases. | 15 | — | none given | Yes **[V]** (turn 16). |
| `scripts/a1_audit_disputes.py` | Adjudicates every disputed file: test 1 — does it hash to its 1.0 predecessor's MD5; test 2 — do its keys match its slice of the checksum-verified flat table. Writes `okg_dispute_audit.json`. Refuses to run if a flat table is itself disputed. | 23 | — | `7f017978c36a809519fad503ed868d33` | Yes — result reported at turn 25; the raw output is **[U]** (turn 24 is empty in the stored chat). |
| `scripts/a1_keycoverage.py` | Intended A6 gate: lists the fields of the drug and disease `properties` and measures how many nodes carry `inchi_key` / `umls_cui`, by ID prefix, with a collision count. Would write `okg_key_coverage.json`. | 29 | — | `6ecf41acde7b4858ceee802e2ec0a4ff` | **No.** Turn 31: "an A6 gate, not an A1 step"; turn 41: "written, not yet run". |

Files the scripts and commands **generate** (not hand-authored):
`data/manifest/okg_manifest.json`, `data/manifest/okg_census.json`,
`data/manifest/okg_dispute_audit.json`, the 41 files under `data/okg_cache/` (git-ignored),
`data/okg_cache/_diag_v1/lcc_nodes_v1.parquet` (the 1.0 LCC node table fetched by
`a1_diag_gene.py`, 163.9 MB), `logs/a1_pin.log`, `logs/a1_census.log`, `logs/a1_diag_gene.log`,
`logs/a1_audit.log`, and `requirements-data.lock` (`uv pip freeze`).

Hand-authored, no script writes it: `data/manifest/a1_decisions.json` (App. A1).

What each edit changed:

| turn | file | change | why |
|---|---|---|---|
| 7 | `a1_census_okg.py` | Rewritten. The published 1.0 figures are no longer asserted; they are kept as a reference and the difference is reported (`drift_vs_reference`). | The published figures describe 1.0; against 2.0 the first version would raise a false alarm. |
| 7 | `a1_census_okg.py` | Counts **both** flat pairs when both are present (`variants.full`, `variants.lcc`) and measures the LCC difference directly (`lcc_delta`), instead of subtracting from a published number. Per-label tables are taken from the full pair when present (`census_variant`). | With `--all`, both pairs are on disk. |
| 7 | `a1_census_okg.py` | Output keys changed: `graph_variant`, top-level `n_nodes`/`n_edges`, `lcc_nodes_dropped`, `lcc_edges_dropped` removed; `reference_release`, `variants`, `lcc_delta`, `drift_vs_reference`, `census_variant` added. The fallback for older Polars was dropped. | Follows from the two changes above. |
| 9 | `a1_pin_okg.py` | Verification block replaced. A size mismatch now retries once before exit 7. The checksum algorithm is taken from the metadata (MD5 or SHA-256). On a mismatch both hashes are printed and the file is downloaded again: if the retry matches, continue; if the retry is byte-identical to the first download, exit 8 unless `--allow-checksum-dispute` is given, in which case a `checksum_dispute` entry (reason, algorithm, remote hash, local hash) is stored with the file; if the two downloads differ from each other, exit 8. Where no checksum is published, or it is of a kind the script cannot compute, the SHA-256 is recorded unverified (the second case as a dispute). | The first version's message said "corrupt/truncated" although the size had matched, and did not print the hashes. |
| 9 | `a1_pin_okg.py` | New flag `--allow-checksum-dispute`. The closing summary reports how many files are checksum-verified and lists the disputed ones. | So a dispute is recorded and visible, not skipped. |

Exit codes of `a1_pin_okg.py` **[V]** (script text): 2 latest version is not `RELEASED` · 3 drift
(manifest pins another version) · 4 a requested file is not in the release · 5 less than 1.3× the
download size free on disk · 6 `--verify`: file missing from the cache · 7 size still wrong after
one retry · 8 checksum mismatch.

Shape of `okg_manifest.json` **[V]** (script text): top level `step`, `doi`, `server`,
`dataset_version`, `version_state`, `release_time`, `resolved_at_utc`, `client` (`package`,
`dist_version`, `dunder_version`), `pinning_note`, and `files` — **an object keyed by relative
path**, each entry holding `dataverse_file_id`, `filesize_bytes`, `remote_checksum_type`,
`remote_checksum_value`, `local_path` (repo-relative), `sha256`, and `checksum_dispute` where one
was recorded.

Shape of `okg_census.json` **[V]** (turn-7 script text): `doi`, `dataset_version`,
`reference_release`, `variants` (`full` and `lcc`, each `n_nodes`, `n_edges`), `lcc_delta`,
`drift_vs_reference`, `census_variant`, `node_columns`, `edge_columns`, `nodes_by_label`,
`edges_by_label_relation`, `n_edge_labels`, `n_relations`, `directionality`, `leakage_surface`,
`leakage_total_edges`, `id_examples`.

### 5.2 Documents produced

Not reprinted; the repository's `docs/` folder is their source (turn 41 lists them there; the
status document's inventory agrees).

| document | turn | what it is |
|---|---|---|
| `KNOWN_ISSUES.md` — first draft | 17 | Two sections: the `nodes/gene.parquet` checksum dispute (then thought to be a single file) and "the DOI does not pin a release". Replaced at turn 37. |
| `UPSTREAM_ISSUE.md` | 25 | Draft bug report for `mims-harvard/optimuskg`: "Release 2.0: 27 of 41 Dataverse files publish an MD5 that does not match the bytes served". Summary; worked example (`nodes/gene.parquet`, both storage identifiers); a snippet to reproduce; the two checks showing content is correct; the 27 affected and 14 correct files; two client notes (`get_file()` checks no integrity; stale `__version__`); a request for a `set_version()` option. **Not filed** at the end of the chat (turn 41). |
| `KNOWN_ISSUES.md` — rewrite | 37 | Eight sections, mapped below. |
| `HOWTO_ERRATA.md` | 39 | Corrections to the how-to, section by section, each tagged [V]/[I]/[U] in the project's sense. Mapped below. Kept "alongside the how-to rather than merged into it — the original is your reasoning trail". |

**`KNOWN_ISSUES.md` (turn 37) — section map**

| § | title | carried in this record at |
|---|---|---|
| 1 | The DOI does not pin a release *(upstream client defect)*; also the stale `__version__` | §7 D1, §6.1 |
| 2 | 27 of 41 files publish an MD5 that doesn't match their bytes *(adjudicated: benign)* — partition table, worked example, the two tests, the keys-only caveat, the 14 verified files | §6.3–§6.5, §8.2 |
| 3 | Release 2.0 is a property-only refresh of 1.0 — "confirmed four independent ways"; implication for the temporal split | §6.6, §7.2 |
| 4 | `lcc=True` silently deletes 982 drugs (5.9% of the drug universe); decision `full` | §6.8, §7 D3 |
| 5 | The how-to's schema assumptions are wrong (A2 will fail with a `KeyError`) — column table; JSON string vs Struct | §6.6, §7.2 |
| 6 | Node ID namespaces are heterogeneous — the how-to's A6 plan is half wrong | §6.7, §7.2 |
| 7 | `DIS` is not a disease-only label — about 30% are not diseases (OBA) | §6.7, §7.2 |
| 8 | The A7 leakage surface is 7 label/relation pairs, not 1; possible circularity between repoDB and the graph's own indication edges | §6.6, §7.2 |

**`HOWTO_ERRATA.md` (turn 39) — item map.** 55 tagged items **[I]** (counted here): 42 [V], 11 [I],
2 [U], in the project's sense of those letters.

| how-to section | items (project tag) |
|---|---|
| Front matter | Definition of Done needs the release version + per-file SHA-256, and the variant decision [V]. Keep inline jargon, but the MONDO definition is "load-bearing and wrong for this graph" [V]. |
| A0 | `uv venv --python 3.12` [V]. The PATH line [V]. `networkx` and `platformdirs` arrive as dependencies [V]. The heap/page-cache warning is aimed at the wrong thing — the bulk import runs offline with its own memory setting [I]. Add the security-group / tunnel note [V]. Public DNS changes on every stop/start [V]. |
| A1 | "Rewrite this section." `set_doi()` pins nothing [V]. `__version__` is wrong twice [V]. "100+ releases" is false — two exist [V]. Drop `lcc=True` [V]. `load_graph()` is eager [V]; delete the RAM scare [V]. `get_file()` checks no integrity [V]. 27 of 41 MD5s mismatch [V]. Add A1.5, the variant decision [V]. Counts are 10 node types, 27 edge labels, 36 relations, not "26 relation types" [V]. |
| A2 | The canonicalization code fails with a `KeyError`; real columns are `id, label, properties` and `from, to, label, relation, undirected, properties` [V]. Provenance is `properties.sources.direct` / `.indirect` — lists, not `provided_by` [V]. `properties` is a JSON string in the flat tables and a Struct in the stratified ones [V]. Read the per-edge `undirected` flag; `DRG-DIS` is undirected [V]. Relations are codes, not Biolink identifiers [V]. Working predicates listed: five indication pairs; mechanism edges `DRG-GEN`, `DIS-GEN/ASSOCIATED_WITH`, `PWY-GEN/INTERACTS_WITH`, `GEN-GEN/INTERACTS_WITH` [V]. |
| A3 | CSV headers are wrong [V]. The constraint on `(:Node).id_curie` matches nothing [V]. `neo4j-admin` must run inside the container against a stopped database [I]. Add a Parquet-to-CSV step and stream it [I]. Leakage is 7 pairs / 79,949 edges [V]. |
| A4 | Broad file formats are unverified [U]. The target-list split on space-pipe-space is fragile [I]. Missing join: Broad targets are HGNC symbols, graph genes are Ensembl — bridge through `properties.symbol` [V]. The graph already carries approval status; use Broad as a cross-check [V]. "982 drugs have no edges at all" — exclude by anti-join on `edges.parquet` [V]. Licence note under-stated [I]. |
| A5 | repoDB format, column names and counts are unverified [U]. Circularity warning: the graph's `DRG-DIS` edges and repoDB both derive from DrugCentral — measure the overlap [V]. The true-negatives argument stands [I]. |
| A6 | "Standardize on MONDO" is wrong — use `properties.umls_cui`; revised crosswalk columns [V]. InChIKey for drugs is correct [V]. The RDKit step is mostly unnecessary — the key is already on the node [V]. Untested shortcut through DrugCentral `struct_id` [I]. Exclude OBA before computing coverage [V]. IDs are not uniformly formatted [V]. The first-14-characters fallback needs a collision check [I]. Soften "the hardest part" [V]. |
| A7 | Leakage surface table, 7 pairs [V]. Decide `CONTRAINDICATION` explicitly — recommends removing for held-out pairs only [I]. The temporal split is "almost certainly dead" [V]. Inference exclusions: add OBA nodes and the 982 drugs [V]. Frozen-bundle contents corrected; `MANIFEST.json` must carry `dataset_version` and `graph_variant` [V]. Keep "never regenerate the split later" [V]. |
| A8 | Join columns are `from, to, relation` [V]. Decide what to do with undirected labels — "12 of the 27 edge labels" [I]. About 21.7M triples; stream the output [I]. |
| Pitfalls | Re-ranked: unpinned OptimusKG from #5 to **#1**; leakage stays #2; entity resolution from #1 to #3; Neo4j import scale from #3 to #4; dropped provenance from #4 to #5; new #6 "trusting the upstream docs". |

### 5.3 Superseded within the chat — not reproduced

| superseded | replaced by |
|---|---|
| `a1_census_okg.py` as first written (turn 1): asserted the published 1.0 totals; reported one variant | the turn-7 rewrite (§5.1) |
| `a1_pin_okg.py` as first written (turn 1): on a checksum mismatch, printed "corrupt/truncated download" and exited 8 | the turn-9 patch (§5.1) |
| `KNOWN_ISSUES.md` first draft (turn 17) | the turn-37 rewrite |
| `a1_decisions.json` draft (turn 31), with a rationale of "<0.1%" | the turn-35 version, with measured numbers (App. A1; the draft is App. A2) |

---

## 6. Measured results

**[V]** from the user's pasted output (*box*) unless marked. Where a paste was not stored, the
value is quoted from the assistant's reply and marked so.

### 6.1 Client and environment — turns 2, 5, 6, 8

| measure | value |
|---|---|
| `optimuskg.__version__` | `0.1.0` (turn 2) |
| Installed package version | 1.0.0 (A0 install log); the assistant read `__version__ = "0.1.0"` in the unpacked 1.0.0 package (*sandbox*, turn 5) |
| PyPI releases of `optimuskg` | two, 0.1.0 and 1.0.0, "both published Apr 17 2026" (assistant, turn 5) |
| `polars` | 1.42.1 |
| Cache directory | `/home/ec2-user/retracerx/data/okg_cache` |
| Free disk | 129.2 GB (turn 8) |

### 6.2 The release as listed — turn 6 (App. C1)

| measure | value |
|---|---|
| DOI / server | `doi:10.7910/DVN/IYNGEV` / `https://dataverse.harvard.edu` |
| Latest version | **2.0**, state `RELEASED`, released `2026-05-06T21:18:30Z` |
| Files | **41**, total **877.3 MB**: 4 flat tables, 27 under `edges/`, 10 under `nodes/` |
| Flat tables | `edges.parquet` 169.3 MB · `nodes.parquet` 156.3 MB · `largest_connected_component_edges.parquet` 169.2 MB · `largest_connected_component_nodes.parquet` 156.3 MB |
| Largest stratified files | `edges/disease_gene.parquet` 69.4 MB · `nodes/gene.parquet` 41.3 MB · `edges/anatomy_gene.parquet` 40.6 MB · `nodes/drug.parquet` 36.2 MB · `edges/drug_drug.parquet` 13.8 MB |
| Default download set of the first pin run (turn 8) | 9 files, 478.3 MB |

### 6.3 The `nodes/gene.parquet` investigation — turns 8–16 (App. C2–C6)

| fact | value | turn |
|---|---|---|
| 2.0 datafile ID | `13835027` | 10 |
| Metadata `filesize` | `43273429` — equals the downloaded size | 10 |
| Metadata checksum (type `MD5`) | `e19d8d3832f0983be0319802a51d91a5` | 10 |
| MD5 of the bytes downloaded, twice | `bdd6b20ced62280c90d47c35a7256ee1` both times | 10 |
| Parquet readable | columns `['id', 'label', 'properties']`, 61,306 rows | 10 |
| `rootDataFileId` = `previousDataFileId` | `13668877` | 10 |
| MD5 of the predecessor's bytes (`13668877`) | `bdd6b20ced62280c90d47c35a7256ee1` — the same | 12 |
| Storage identifiers | 2.0 `s3://dvn-cloud-iqss:19dfb50dcca-5055afc66e1a`; 1.0 `s3://dvn-cloud-iqss:19d89876b3c-ea965dc87b28` | 10, 14 |
| Files with a predecessor | 40 of 41; `edges/drug_biological_process.parquet` has root `-1` (none). The printed table says "41 of 41" (§8.3). | 12, 13 |
| `nodes/disease.parquet` | 2.0 (`13835021`) `aca02e0ded15b965ae57fde94bf6369c`; 1.0 (`13668895`) `84a32e2ca23e06fadbced25481f1837f` — they differ | 14 |
| GEN rows in the 2.0 LCC node table | 61,306 | 14 |
| `…/versions/1.0` endpoint | HTTP 200 | 14 |
| 1.0 `edges/drug_disease.parquet` | id `13668887`, md5 `69e0f7c8edbdabb54c6bb1964f5d612e` | 14 |
| LCC node table, 1.0 | id `13668904`, 163.9 MB, md5 `68f02e6152a966b8ab7c1c74d48b2c41` (verified) | 16 |
| LCC node table, 2.0 | id `13835036`, md5 `8bd09df2721d121334f484c43598a19c` (verified) | 16 |
| GEN rows 1.0 vs 2.0 | 61,306 vs 61,306; id sets identical `True`; `properties` identical `True` | 16 |

### 6.4 The full pin run — turn 22 (App. C8)

| measure | value |
|---|---|
| Closing line | `Pinned: doi:10.7910/DVN/IYNGEV @ version 2.0 (41 files, 14 checksum-verified)` |
| Disputed | **27** files — listed in App. C8 |
| Verified (14), listed by the assistant by elimination (turn 23) | `edges.parquet`, `nodes.parquet`, both `largest_connected_component_*` tables, `nodes/drug.parquet`, `nodes/disease.parquet`, `nodes/phenotype.parquet`, `edges/drug_disease.parquet`, `edges/drug_gene.parquet`, `edges/drug_phenotype.parquet`, `edges/drug_biological_process.parquet`, `edges/disease_gene.parquet`, `edges/phenotype_gene.parquet`, `edges/exposure_exposure.parquet` |

SHA-256 values as far as the pastes show them (first 12 hex characters; the full values are in the
repository's `okg_manifest.json`):

| file | sha256 begins | published MD5 verified? |
|---|---|---|
| `largest_connected_component_nodes.parquet` | `5eb164fba6e8` | yes (`8bd09df2721d…`) |
| `largest_connected_component_edges.parquet` | `62e0a4cec032` | yes (`4fcbdd69e4cc…`) |
| `nodes.parquet` | `0601aaf9a659` | yes (`5e0609a5cfdd…`) |
| `nodes/drug.parquet` | `6b735706a094` | yes (`a04006837f84…`) |
| `nodes/disease.parquet` | `46b41e6553e7` | yes (`aca02e0ded15…`) |
| `nodes/phenotype.parquet` | `a0dc2ed859e0` | yes (`43af0769a411…`) |
| `edges/phenotype_gene.parquet` | `e74e01754c8b` | yes (`c2211777806f…`) |
| `nodes/gene.parquet` | `4d394d15b6fd` | disputed |
| `edges/gene_gene.parquet` | `a1b12cfba849` | disputed |
| `edges/molecular_function_gene.parquet` | `c7f352ce2d3c` | disputed |
| `edges/molecular_function_molecular_function.parquet` | `e0be83960153` | disputed |
| `nodes/molecular_function.parquet` | `d78c660c3f7d` | disputed |
| `edges/pathway_gene.parquet` | `80e8d10cd87f` | disputed |
| `nodes/pathway.parquet` | `c27f5947c749` | disputed |
| `edges/pathway_pathway.parquet` | `2a27a1f948b1` | disputed |
| `edges/phenotype_phenotype.parquet` | `6797e6b7333a` | disputed |

The two LCC values are the same at turn 8 and turn 22. The paste at turn 22 begins part-way through
the run, with one `sha256 e8eea4823a2f…` line whose file name is cut off.

### 6.5 The dispute audit — reported at turn 25 (raw output **[U]**)

| measure | value (assistant's reply) |
|---|---|
| Verified files whose content changed since 1.0 | 14 of 14 |
| Disputed files whose content changed since 1.0 | 0 of 27 |
| Test 1 — disputed files that hash to their 1.0 predecessor's MD5 | 27 of 27 (turns 25, 37, 41) |
| Test 2 — disputed files whose keys match the verified flat table | 27 of 27 |
| What test 2 compares | keys only: `id` for nodes; `from`, `to`, `relation` for edges — not `properties` |

### 6.6 The census — turns 27, 29, 32, 33, 37, 39

The summary at turn 32 is pasted (App. C10). The full printout was supplied at turn 26 but is not
stored; per-label values below are as the assistant quoted them.

| measure | value | source |
|---|---|---|
| Full graph | **190,531 nodes / 21,813,816 edges** | C10 |
| LCC graph | 189,364 nodes / 21,812,730 edges | C10 |
| LCC difference | 1,167 nodes (0.612%) / 1,086 edges (0.005%) | C10 |
| Drift vs the published 1.0 figures | 0 nodes, 0 edges | C10 |
| Edge labels / distinct relations | **27 / 36** | C10 |
| Leakage surface total | **79,949** edges | C10 |
| Variant the per-label tables describe | `full` | C10 |
| Nodes by label | GEN 61,306 · DIS 36,345 · BPO 25,754 · PHE 19,341 · DRG 16,766 · ANA 13,120 · MFN 10,161 · CCO 4,052 · PWY 2,805 · EXP 881 | turn 29 |
| Edges by label, as quoted | `ANA-GEN` 8,787,955 · `DRG-DRG` 1,345,376 · `GEN-GEN` 327,924 · `BPO-GEN` 158,410 · `DIS-PHE` 157,144 · `CCO-GEN` 105,309 · `MFN-GEN` 90,933 · `DRG-DIS` 70,380 · `PWY-GEN` 46,977 · `BPO-BPO` 44,494 · `DIS-DIS` 44,215 · `PHE-PHE` 24,862 · `DRG-GEN` 20,694 · `ANA-ANA` 17,082 · `DRG-PHE` 13,758 · `MFN-MFN` 12,587 · `DRG-BPO` 62 | turn 27 |
| Single pairs quoted | `DIS-GEN/ASSOCIATED_WITH` 9,734,774 · `PWY-GEN/INTERACTS_WITH` 46,977 · `GEN-GEN/INTERACTS_WITH` 327,924 | turn 39 |
| `DRG-GEN` | 23 relations: `TARGET` 9,465 · `ENZYME` 4,857 · `TRANSPORTER` 2,764 · `INHIBITOR` 845 · `AGONIST` 499 · … | turn 39 |
| ID examples the census recorded | `DRG` → `CHEMBL1000`; `DIS` → `DOID_0050890` (one arbitrary row per label) | turn 27 |
| Columns | nodes `id, label, properties`; edges `from, to, label, relation, undirected, properties` | turns 1, 10, 37 |

Leakage surface, pair by pair (turn 37):

| label | relation | edges |
|---|---|---|
| `DRG-DIS` | `INDICATION` | 57,601 |
| `DRG-DIS` | `CONTRAINDICATION` | 11,718 |
| `DRG-DIS` | `OFF_LABEL_USE` | 1,061 |
| `DRG-PHE` | `CONTRAINDICATION` | 8,279 |
| `DRG-PHE` | `INDICATION` | 1,027 |
| `DRG-PHE` | `OFF_LABEL_USE` | 201 |
| `DRG-BPO` | `INDICATION` | 62 |

Arithmetic checked here **[I]**: the ten node counts sum to 190,531. The three `DRG-DIS` rows sum
to 70,380 (the whole label); the three `DRG-PHE` rows to 9,507; all seven to 79,949. The edge
labels quoted above, with `DIS-GEN/ASSOCIATED_WITH`, sum to 21,002,936, leaving 810,880 edges for
the labels the chat did not quote (`PHE-GEN`, `CCO-CCO`, `PWY-PWY`, the six `EXP-*` labels and any
other `DIS-GEN` relation).

### 6.7 ID prefixes — turn 28 (App. C9)

| label | prefixes (node count) |
|---|---|
| `DRG` (16,766) | CHEMBL 15,477 · DRUGBANK 1,227 · RXNORM 62 |
| `DIS` (36,345) | EFO 11,960 · MONDO 11,724 · OBA 10,997 · Orphanet 1,637 · OTAR 9 · DOID 6 · OBI 4 · NCIT 3 · MP 2 · PATO 2 · OGMS 1 |
| `GEN` (61,306) | ENSG 61,108 · NCBIGene 198 |
| `PHE` (19,341) | HP 19,177 · meddra 164 |
| single-prefix labels | `ANA` UBERON 13,120 · `BPO` GO 25,754 · `CCO` GO 4,052 · `MFN` GO 10,161 · `PWY` REACT 2,805 · `EXP` MESH 881 |

Each label's prefixes sum to its node count **[I]** (checked).

### 6.8 Nodes outside the LCC — turns 32, 34 (App. C10, C11)

| label | dropped by the LCC | of total | rate |
|---|---|---|---|
| `DRG` | 982 | 16,766 | 5.86% |
| `PHE` | 164 | 19,341 | 0.85% |
| `EXP` | 6 | 881 | 0.68% |
| `DIS` | 15 | 36,345 | 0.04% |
| all | 1,167 | 190,531 | 0.61% |

No `GEN`, `ANA`, `BPO`, `CCO`, `MFN` or `PWY` node is dropped. The 164 `PHE` equal the number of
`meddra`-prefixed nodes in §6.7 (the chat's observation, turn 35).

*Continues in Part 2 (§7–§12).*
