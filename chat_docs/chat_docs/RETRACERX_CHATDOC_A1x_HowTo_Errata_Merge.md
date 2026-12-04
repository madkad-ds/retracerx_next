# ReTraceRx — Conversation record: applying A1's errata to the Phase A how-to (document maintenance, between A1 and A2)

**What this is.** A record of one chat conversation in the `retracerx` project, written so that
the next capability iteration can see what was changed in the project's how-to, why, and what was
left unresolved.

**A document-maintenance chat.** It ran no pipeline step: no command was run on the machine, no
data was read, no script was written. It took two uploaded files — the how-to and the errata list
produced by the A1 chat — and produced one revised how-to. The sections of the usual template that
do not apply are kept and marked *not applicable*, so that section numbers match the other
conversation records. The label "A1x" in the file name only places it between A1 and A2.

**One file.** The record and its one piece of word-for-word evidence (Appendix E) fit in a single
project doc.

**Rules this record follows** (agreed with the project owner, 2026-11-17):

- **An image of the chat, as it happened.** Content is reproduced as the chat left it. Items that
  are stale, or that a later conversation fixed or contradicted, are left as they stood.
- **Later information is kept apart and labelled.** It appears only under a "later status" heading
  or in §12.3 — never mixed into the account of the chat.
- **The documenter's own observations are kept and tagged [I].**
- **Documents the chat produced are listed and mapped, not reprinted.** The one document this chat
  produced is in the project as `ReTraceRx_PhaseA_Data_Foundations_HowTo(1).md` (§12.3).
- **Texts that exist only as chat messages are reproduced.** Here that is the reply's list of 70
  changes (App. E1) — the only record of how the revised how-to differs from the original.

---

## 0. Reading guide

| tag | meaning here |
|---|---|
| **[V]** | Visible in the transcript. |
| **[I]** | The documenter's own inference or observation. Not stated in the chat. |
| **[U]** | Not recoverable from the transcript. |

The how-to itself uses the same three letters with the project's meaning — *verified against the
pinned release / inferred / unverified*. Inside quoted project material the letters keep that
meaning.

| term | meaning |
|---|---|
| how-to | `ReTraceRx_PhaseA_Data_Foundations_HowTo.md`, the step-by-step guide for Phase A (steps A0–A8). Later documents call the version produced here "how-to v1". |
| errata | A list of corrections to a document. Here `HOWTO_ERRATA.md`, written at the end of the A1 chat: 55 tagged corrections plus a re-ranking of the how-to's pitfalls list. |
| confidence tags | The [V]/[I]/[U] markers the errata attached to each correction. |
| sandbox | The assistant's own working environment, where it read the uploads and wrote the output file. It had no access to the project's machine or data. |
| OptimusKG (OKG) | The biomedical knowledge graph the project builds on; release 2.0 is the one pinned (fixed) at A1. |
| census | The project's counted inventory of the pinned graph (`okg_census.json`), produced at A1. |
| LCC | Largest connected component — the biggest part of the graph in which every node can reach every other. |
| leakage surface | The edge types that state "this drug is used for this condition", which must be removed before evaluation so that test answers are not visible. |
| holdout | The drug–disease pairs set aside for testing. |
| crosswalk | A lookup table translating one ID scheme into another. |
| InChIKey / UMLS CUI | A fingerprint of a chemical structure, used as the drug key / a concept ID from the Unified Medical Language System, used as the disease key. |
| MONDO, EFO, OBA | Ontologies (controlled vocabularies): two for diseases and mixed disease/traits, one (OBA) for traits and measurements. |
| Broad Repurposing Hub / repoDB | The project's candidate-drug list (step A4) / its gold-standard list of drug–indication pairs (step A5). |
| KGE | Knowledge-graph embedding — the baseline model of Phase D. |

---

## 1. Identity

| | |
|---|---|
| Chat title | "Applying errata to RetraceRx documentation" |
| Link | https://claude.ai/chat/a3c5feb8-0568-49bf-9155-ef05b7ce06ec |
| Chat last updated | 2026-07-22 13:14 UTC **[V]** |
| When the work was done | Not shown. **[I]** After the A1 chat wrote `HOWTO_ERRATA.md` (its decisions file is dated 2026-07-15) and no later than 2026-07-22 13:16 UTC, when the output was saved as a project doc (that doc's creation stamp). |
| Size | 2 turns (1 user, 1 assistant), numbered 0–1. Read end to end. |
| Stage | Phase A (Data Foundations). Not a pipeline step. |
| Depends on | The A1 chat (which wrote the errata); the original how-to. |
| Feeds | The revised how-to was the project's how-to for A2 and A3. The A3 chat was told so (its turn 82) and rewrote it as how-to v2. |

---

## 2. Outcome in brief

- One file produced: a revised `ReTraceRx_PhaseA_Data_Foundations_HowTo.md` with the errata
  applied, reported as **70 numbered changes** across the front matter, A0–A8 and the pitfalls list.
- The [V]/[I]/[U] confidence tags were carried into the how-to itself, with a legend at the top —
  the assistant's own editorial choice, flagged as such.
- Two points flagged by the assistant: it wrote `label:LABEL` where the errata said
  `category:LABEL`; and the repoDB `status` values remain the paper's, tagged [U].
- Nothing was run and no data was touched. Every number in the document is carried from the errata.
- The output is the project doc `ReTraceRx_PhaseA_Data_Foundations_HowTo(1).md` (§12.3).

---

## 3. Inputs

### 3.1 Files the user supplied

| turn | what | recoverable? |
|---|---|---|
| 0 | `HOWTO_ERRATA.md` (upload; read in two views, the second covering lines 178–290) | Not stored in this chat. The A1 chat wrote a file of this name at its turn 39; its items are mapped in the A1 record, §5.2. That the upload was that text is not shown **[U]**; the change list follows its items one for one **[I]**. |
| 0 | `ReTraceRx_PhaseA_Data_Foundations_HowTo.md` (upload; the original how-to) | **[U]** Not stored, and not in the project. What it said can be partly inferred from the phrases the change list quotes as replaced (App. E1). |

### 3.2 The user's one message

| turn | message |
|---|---|
| 0 | "Use the errata file to modify the RetraceRx_PhaseA_Data_Foundations_HowTo.md file and report back the full list of changes made.  Provide a new .md file after modifications." |

### 3.3 State inherited

Step A1 complete: release 2.0 pinned, census written, graph variant frozen as `full`, and the
errata written from those results (A1 record). Nothing from the machine was used in this chat.

---

## 4. Turn log

| turns | user asked / supplied | what the reply did | → |
|---|---|---|---|
| 0–1 | Apply the errata to the how-to; list every change; provide the new file | Read the errata (in two parts — the first view was truncated) and the how-to; wrote the revised how-to in one pass; listed 70 changes by section; flagged one editorial decision and two points for attention. | §5.2, App. E1 |

---

## 5. Deliverables

### 5.1 Scripts and data files

*Not applicable.* None were written or changed.

### 5.2 Documents produced

| document | turn | what it is | where it lives now |
|---|---|---|---|
| `ReTraceRx_PhaseA_Data_Foundations_HowTo.md` (revised) | 1 | The Phase A how-to with the A1 errata applied. Written under the same file name as the input. | Project doc `ReTraceRx_PhaseA_Data_Foundations_HowTo(1).md`. Not reprinted here. |

**Section map of the revised how-to**, with the change numbers of App. E1:

| section | what it now contains | changes |
|---|---|---|
| Front matter | Goal of Phase A; a banner pinning the document to OptimusKG 2.0 and saying the census wins over the upstream documentation; the tag legend; the Definition of Done with two additions (release version + per-file SHA-256; graph-variant decision). | 1–4 |
| A0 | Environment and container commands with `uv venv --python 3.12` and the PATH line; notes on heap/page-cache, the security group and tunnel, and the changing public address. | 5–10 |
| A1 | Rewritten: `set_doi()` pins nothing; two releases; pin by resolved version and per-file checksums; never use `__version__`; load `full`, not the LCC; no memory cliff; `get_file()` checks no integrity; 27 of 41 checksum disputes; new sub-steps A1.5 (record the variant) and A1.6 (census: 10 node types, 27 edge labels, 36 relations). | 11–21 |
| A2 | The real columns; canonical-table code; provenance as lists under `properties.sources`; `properties` as JSON string vs typed structure; measured indication and mechanism relations; the `undirected` flag. | 22–31 |
| A3 | Four numbered steps: generate CSVs by streaming; typed headers; import inside the container against a stopped database; a uniqueness constraint with two options. Leakage watch-out strengthened. | 32–36 |
| A4 | An "unverified" banner over the Broad file formats; safer target splitting; the gene-symbol-to-Ensembl bridge; the graph's own approval fields as a cross-check; exclusion of 982 drugs; licence note. | 37–42 |
| A5 | "Unverified" flag on the repoDB format and counts; join on CUIs directly; circularity warning and an instruction to measure the overlap; the drugrepurposing.info supplement kept as it was. | 43–47 |
| A6 | Retitled. Diseases keyed on `properties.umls_cui`, not MONDO; drugs on InChIKey; RDKit only as a fallback; a DrugCentral shortcut to test; exclude OBA; normalize ID formats; collision check; revised crosswalk columns. | 48–57 |
| A7 | The 7-pair leakage table; an explicit `CONTRAINDICATION` decision; the temporal split struck through; three inference exclusions; corrected bundle contents and `MANIFEST.json` fields. | 58–65 |
| A8 | Corrected join columns; a note on undirected labels; a scale note with streamed output. | 66–68 |
| Pitfalls | Re-ranked, with a new sixth item, "trusting the upstream docs". | 69–70 |

### 5.3 Superseded within the chat

*Not applicable.* The file was written once.

---

## 6. Measured results

*Not applicable.* Nothing was measured in this chat. The numbers in the revised how-to are the
errata's, which come from the A1 run (A1 record, §6).

---

## 7. Decisions

"Later status" is taken from `RETRACERX_PHASE_A_STATUS_COMPLETED.md` ("status doc"),
`ReTraceRx_PhaseA_Data_Foundations_HowTo_v2.md` ("how-to v2") and the A1 and A3 conversation
records — not from this chat. IDs are this record's.

| ID | decision | rationale | alternatives | decided by | later status |
|---|---|---|---|---|---|
| X-1 | **Merge** the errata into the how-to, giving one document | The user's instruction. | Keeping the errata as a separate file beside an untouched how-to — the A1 chat's advice at its turn 39 ("the original is your reasoning trail"). | User, turn 0. | The merged file became the project's how-to and was replaced by how-to v2 at A3. The status doc's changelog records "Errata merged into how-to v1". |
| X-2 | Carry the **[V]/[I]/[U] tags into the how-to**, with a legend in the front matter | "Rather than silently absorbing the corrections, since the errata explicitly warns that the Broad and repoDB sections rest on unverified assumptions." | Applying the corrections unmarked. | Assistant; flagged as "one editorial decision worth flagging". | The tags stayed in use: the status doc and how-to v2 carry the same three letters. |
| X-3 | Output written under the **same file name** as the input | Not discussed. | A versioned name. | Assistant (implicit). | The project copy is named `…HowTo(1).md`. **[I]** That suffix is what a browser adds when a second file of the same name is downloaded. |
| X-4 | In A3, the label column is written `label:LABEL`, not the errata's `category:LABEL` | "`category` no longer exists as a column per the A2 correction." | Following the errata literally. | Assistant; flagged. | A3 emitted a shared `Node` label through `<LABEL>;Node` (status doc D14). |
| X-5 | The repoDB `status` values and counts stay as the paper's, under an "unverified" flag | The file had not been downloaded; "they're tagged [U] and remain unresolved until the file is downloaded". | — | Assistant; flagged. | Measured at A2: four status levels; 13,558 rows, 10,602 unique pairs (status doc E7, E8). |
| X-6 | The temporal split is **struck through**, not deleted | Follows the errata: "Confirm, then drop it from the plan." | Removing the bullet. | Assistant (implicit). | Dropped at A7 (status doc D32). |
| X-7 | A1 gains sub-steps **A1.5** (record the variant) and **A1.6** (census) | The errata: "Add A1.5"; the node and relation counts "are A1 census outputs". | — | Assistant. | **[I]** The numbering differs from the A1 chat's own steps, where the census was A1.4 and A1.6 was the commit. |
| X-8 | Kept as they were: the inline-jargon convention, InChIKey for drugs, the true-negatives argument, "never regenerate the split later", and the drugrepurposing.info supplement | The errata says to keep the first four; it does not mention the fifth. | — | Assistant. | drugrepurposing.info was dropped at A2 by the user's decision (status doc D11). |

---

## 8. Problems and corrections

### 8.1 Failures hit

*Not applicable.* Nothing was run.

### 8.2 Points the chat itself flagged

| point | what the reply said |
|---|---|
| A3 label column | "The errata's A3 fix suggests `category:LABEL` → `GEN;Node`, but `category` no longer exists as a column per the A2 correction, so I wrote it as `label:LABEL`." |
| A5 status values | "A5's `status` filter values are still the paper's — they're tagged **[U]** and remain unresolved until the file is downloaded." |

### 8.3 Small operational notes

| turn | what happened |
|---|---|
| 1 | The first view of the errata file was cut short; the assistant read the remainder (lines 178–290) with a second view before starting. |

### 8.4 The documenter's observations **[I]**

From reading the transcript and comparing with the A1 record. Nothing was run.

| where | observation |
|---|---|
| Coverage | Every one of the errata's 55 tagged items, and its pitfalls re-ranking, has a counterpart among the 70 changes (checked item by item against the A1 record, §5.2). The count is higher because the reply splits some errata items into several changes (the A2 schema item becomes changes 22–25) and adds a few that follow from them (44, 61). |
| A1 code block | Two statements here are **not in the errata** and were written without sight of the script: the manifest is shown as `"files": [{"name", "sha256", "bytes"}...]`, and the pin script is said to exit non-zero "if the resolved version or any sha256 differs from the pinned manifest". As the script was written in the A1 chat, `files` is an object keyed by path with different field names, and the drift check compares the version only (A1 record, §12.3 R9 and R10). |
| A1 code block | The snippet is illustrative, not runnable: `manifest` is never defined and `polars` is imported but unused. |
| A2 vs A3 | The A2 code still renames the node key to `id_curie`; A3 step 4 says "the property is `id`, not `id_curie`". |
| A2 vs A7 | A2 lists five indication pairs to remove; A7 lists seven (adding the two `CONTRAINDICATION` pairs). Carried over from the errata, which has the same difference. |
| Front-matter banner | It says all schema facts and counts "come from `data/manifest/okg_census.json`". The Broad and repoDB figures come from papers (and are flagged [U] where they appear), and the property field names the document relies on were not measured in the A1 chat (A1 record, §8.5). |
| A6 | `scripts/a1_keycoverage.py` is cited twice as what "reports" coverage. At that point the script had been written but not run. |
| File name | Writing the output under the input's name means the two cannot sit in one folder under their own names; see X-3. |
| Carried forward | The errata's statements that a later step overturned are all carried into the how-to unchanged; they are listed in §12.3. |

---

## 9. Open and deferred items at the end of the chat

| item | state at end of chat | later status |
|---|---|---|
| repoDB format, `status` values, counts | Unverified ([U]) in the document. | Measured at A2 (status doc E7–E9). |
| Broad file formats | Unverified ([U]) in the document. | Measured at A2 (status doc E10–E13). |
| Temporal split | "Confirm, then remove it from the plan." | Dropped at A7 (D32). |
| Coverage of `inchi_key` and `umls_cui` | To be reported by `a1_keycoverage.py`. | Measured at A2 by other scripts and frozen in `a6_keys.json`; `a1_keycoverage.py` was retired unrun (D28). |
| `CONTRAINDICATION` edges | "Decide explicitly"; recommendation given. | Decided at A7 (D29) — removed in full, not for held-out pairs only. |
| Undirected labels in the KGE triples | "Decide once, and record it." | Decided at A8 (D-A8-2). |
| The original how-to and the separate errata file | Not discussed. | The status doc lists `docs/HOWTO_ERRATA.md` in the repository; the A3 chat advised keeping how-to v1 under `docs/`. The original, pre-errata how-to is not in the project. |

---

## 10. Re-run recipe

*Not applicable as a pipeline step.* This chat changes no data, script or decision; a re-run of
the pipeline on a fresh machine can skip it.

For completeness, to reproduce the document: give the original how-to and `HOWTO_ERRATA.md` (the
latter is in the repository's `docs/` folder, per the status doc) with the instruction in §3.2.
The result is already in the project (§12.3).

**Later-status note for anyone using the document.** The revised how-to is superseded by how-to v2
(written at the end of A3) and, where they disagree, by the status doc, which says of itself that
it "wins". The statements in the revised how-to that later steps overturned are listed in §12.3.

---

## 11. Enhancement hooks

| # | hook | origin | notes |
|---|---|---|---|
| H1 | **Name the how-to's versions.** Three exist — the original, this merged one, and v2 — and only the last carries a version in its name. | **[I]** X-3 | The project copy of this one is `…HowTo(1).md`. |
| H2 | **Keep the original alongside the merged document**, or keep a change list with it. | A1 chat, turn 39; **[I]** | App. E1 is now the only record of what the original said. |
| H3 | **Check descriptions of script behaviour against the scripts.** | **[I]** §8.4 | The manifest shape and the "any sha256 differs" claim entered the how-to here, unverified. |
| H4 | **One list of leakage edge types**, referred to from every section. | **[I]** §8.4 | A2 and A7 list different sets in the same document. Later status: `removed_edge_ids.csv` and the A7 decisions file fix the seven pairs. |
| H5 | **Confidence tags in living documents.** | X-2 | Adopted; a candidate convention for Phases B–E documents. |
| H6 | **drugrepurposing.info case studies** — a hand-picked, literature-validated supplement for the demo and report. | Kept in this how-to (A5) | Later dropped (D11), which "costs only qualitative case-study material". |
| H7 | **Measure the Broad-vs-graph approval disagreement** and the **gene-symbol bridge** before relying on either. | Changes 39, 40 | Later status: both measured at A4. |

---

## 12. Gaps and reconciliation

### 12.1 Coverage ledger

| check | result |
|---|---|
| Turns in the chat / turns read | 2 / 2 |
| User messages / rows in §3.2 | 1 / 1 |
| Exchanges / rows in §4 | 1 / 1 |
| Files written / mapped in §5.2 | 1 / 1 |
| Changes reported / reproduced in App. E1 | 70 / 70 |
| Errata items with a counterpart among the changes | 55 of 55 tagged items, plus the pitfalls re-ranking |
| Scripts, decision files, terminal output, one-off commands | none in this chat (no Appendix A, C or D) |

### 12.2 Not recoverable **[U]**

- Both uploaded files as they stood: the original how-to and the errata file.
- The date the chat took place.

### 12.3 Reconciliation against the project documents

**The output and the project doc.** `ReTraceRx_PhaseA_Data_Foundations_HowTo(1).md` was read in
full and compared with the file text in the transcript: same title, same sections in the same
order, and no difference found in any section **[I]**. Its creation stamp is 2026-07-22 13:16 UTC.

**Statements in the revised how-to that later project documents changed** (flagged, not applied;
"how-to" below means the document this chat produced):

| # | item | the revised how-to | project docs (status doc unless noted) |
|---|---|---|---|
| R1 | The 982 drugs | "982 drugs have no edges at all"; exclude by anti-join on `edges.parquet` (A4, A7) | E16: they have edges (degree 1–63); that anti-join "excludes nobody"; use `a3_lcc_excluded.parquet`. |
| R2 | Undirected labels | "12 of the 27 edge labels" (A8) | E1: 13. |
| R3 | Stratified files | "Prefer the stratified files where they are checksum-verified" (A2) | A2 routed every label to the flat pair (D5). |
| R4 | Node key | `id_curie` alias in the A2 code | D4: `id` is never renamed. |
| R5 | Neo4j relationship type | `relation:TYPE` (A3) | D13: composite type `LABEL__RELATION`. |
| R6 | Heap and page-cache | "Raise both" (A0) | Never raised; the import peaked at 549 MiB. |
| R7 | Public address | "Changes on every stop/start" (A0) | Elastic IP allocated. |
| R8 | repoDB counts and statuses | 6,677 approved / 4,123 failed; `Approved` / `Terminated` (A5, flagged [U]) | E7, E8: four status levels; 10,602 unique pairs in the 2022 export. |
| R9 | repoDB drug join | UniChem to InChIKey, or a `struct_id` shortcut; "repoDB carries DrugCentral IDs too" (A6) | E9, D10: repoDB ships only DrugBank IDs; the join is through `properties.source_ids`. |
| R10 | Broad files | One InChIKey per drug, taken from the sample file after de-duplicating on `pert_iname` (A4 code, flagged [U]) | E11–E13: the sample file has several rows per compound; 148 compounds carry more than one distinct key; the file name is not its version. D26 matches on any of a compound's keys. |
| R11 | Disease coverage | `umls_cui` join "subject to coverage" (A6) | 717 of 1,462 repoDB concepts (49.0%) — bounded by the graph. |
| R12 | Holdout key | `(inchikey, okg_disease_id)` (A7) | D30: `(okg_drug_id, okg_disease_id)`. |
| R13 | Contraindication edges | Remove "for held-out pairs only" (A7) | D29: removed in full. |
| R14 | Removed-edge file and KGE join | `(from, to, label, relation)`; join on `from, to, relation` (A7, A8) | The file must carry `endpoint_key`, and the anti-join is on it. |
| R15 | KGE relation | `relation` alone (A8) | E28, D-A8-1: composite `label__relation`. |
| R16 | Gold-set supplement | drugrepurposing.info kept (front matter, A5) | D11: dropped. |
| R17 | Coverage script | `a1_keycoverage.py` "reports" coverage (A6) | D28: retired, never run. |
| R18 | Manifest shape and drift check | List of `{name, sha256, bytes}`; fails on any SHA-256 difference (A1) | See §8.4; the status doc's failure A2-1 confirms `files` is keyed by path. |

### 12.4 How this record was checked

- Both turns were read. The 70 changes in App. E1 were counted and matched to the sections of the
  file text in the transcript.
- The errata's items (as mapped in the A1 record) were ticked off against the change list.
- The project doc was read in full and compared with the transcript's file text.
- Nothing was run; there is nothing in this chat to run.

---

## Appendix E — Text that exists only as a chat message, verbatim

### E1 — The reply's report of changes (turn 1)

> All errata items are applied. One editorial decision worth flagging: I carried the **[V] / [I] / [U]** confidence tags into the document itself rather than silently absorbing the corrections, since the errata explicitly warns that the Broad and repoDB sections rest on unverified assumptions. A legend sits in the front matter.
>
> ## Changes by section
>
> **Front matter**
> 1. Added a pinning header: OptimusKG 2.0, DOI, publish date, census-wins-over-docs rule, pointer to `KNOWN_ISSUES.md`.
> 2. Added the [V]/[I]/[U] tag legend.
> 3. DoD: added **release version + per-file sha256** and **graph variant decision (full vs LCC)**, frozen in `a1_decisions.json`.
> 4. Kept "jargon defined inline"; the wrong MONDO definition is corrected at A6.
>
> **A0**
> 5. `uv venv` → `uv venv --python 3.12` (optimuskg needs ≥3.12; system Python is 3.9).
> 6. Added the `export PATH="$HOME/.local/bin:$PATH"` line.
> 7. Noted `networkx` / `platformdirs` arrive as optimuskg dependencies.
> 8. Rewrote the heap/page-cache watch-out — import runs offline with its own `--max-off-heap-memory`; heap/page-cache matter for post-import Cypher. **[I]**
> 9. Added the security-group / SSH `LocalForward` note (only 22 open).
> 10. Added the public IPv4 DNS churn / `~/.ssh/config` note.
>
> **A1 — rewritten**
> 11. `set_doi()` doesn't pin — it's the hardcoded `DEFAULT_DOI` and `latestVersion` resolves unconditionally; removed the false comment. Replaced with resolve-version + manifest + fail-on-drift.
> 12. "100+ releases" → exactly two (1.0, 2.0).
> 13. `optimuskg.__version__` → `importlib.metadata.version()` for client, `dataset_version` for graph; flagged the `"0.1.0"`-in-1.0.0 bug.
> 14. Dropped `lcc=True` → `full`; documented the cost (982 drugs / 5.86%, 164 PHE, 15 DIS, 6 EXP).
> 15. Noted `load_graph()` is eager; prefer `get_file()` + `scan_parquet()`, skip `properties`.
> 16. **Deleted the RAM scare** (877 MB / 41 files; edges.parquet 169 MB).
> 17. Added: `get_file()` does no integrity check; verify against Dataverse MD5.
> 18. Added the 27-of-41 checksum-dispute warning.
> 19. Added **A1.5** — freeze the graph variant.
> 20. Added **A1.6** — census as the only 2.0 schema reference: **10 node types, 27 edge labels, 36 relations** (was "10 / 26"; PyPI's 26 is wrong).
> 21. Added script references (`a1_pin_okg.py`, `a1_census_okg.py`, `a1_audit_disputes.py`).
>
> **A2**
> 22. Replaced the assumed schema with the real one (nodes `id/label/properties`; edges `from/to/label/relation/undirected/properties`); added the comparison table.
> 23. Noted `name`/`description` live inside `properties`; no `category`; `label` is a 3-letter code (10 listed).
> 24. Replaced the census code with `group_by("label")` / `group_by(["label","relation"])`.
> 25. Rewrote canonicalization to stop producing a `KeyError`.
> 26. Provenance → `properties.sources.direct` / `.indirect`, **lists**; reframed the mental model ("contributed *or referenced*").
> 27. Added: `properties` is JSON string in flat tables, native Struct in stratified files; prefer stratified where checksum-verified.
> 28. Rewrote the directionality watch-out — read the `undirected` flag; `DRG-DIS` is `undirected: true`.
> 29. Corrected "Biolink predicates" — grounded in Biolink, but relations are codes, not CURIEs.
> 30. Replaced the vague predicate guidance with the measured indication/mechanism lists and counts.
> 31. Added the `DRG-GEN` sparsity reality check (20,694 edges / 16,766 drugs).
>
> **A3**
> 32. Added the missing **Parquet→CSV generation step** (`sink_csv`, streamed).
> 33. Fixed both CSV headers; noted `name`/`text` need extraction and `source` doesn't exist.
> 34. Fixed the no-op constraint/index (no `Node` label; property is `id`) — gave both the `GEN;Node` and ten-constraint options.
> 35. Replaced bare `neo4j-admin` with the containerized, stopped-DB `docker run`.
> 36. Strengthened the leakage watch-out to 7 pairs / 79,949 edges.
>
> **A4**
> 37. Added the **[U]** banner over the whole Broad section.
> 38. Replaced `str.split(" | ")` with the strip-based split.
> 39. Added the missing **HGNC → Ensembl** join via `properties.symbol` (+ synonym/obsolete fallbacks).
> 40. Added OptimusKG's own approval fields; demoted Broad to cross-check and called for measuring disagreement.
> 41. Added the 982-edgeless-drugs anti-join with a reported count.
> 42. Extended the license note to OptimusKG (65 resources, mixed terms).
>
> **A5**
> 43. Added the **[U]** flag on repoDB format/counts (from the paper, not the file).
> 44. Removed "you'll map CUIs → MONDO in A6" → CUI join direct.
> 45. Added the **circularity warning** (DrugCentral on both sides) with its three consequences.
> 46. Added the overlap measurement instruction.
> 47. Kept the true-negatives argument.
>
> **A6**
> 48. Retitled — "the hardest part, budget for it" → "start it Day 1 — probably to find out it's cheap."
> 49. Replaced MONDO with **UMLS CUI** as the disease key; added the 32% / EFO-backbone / Open Targets facts.
> 50. Deleted the OxO/MONDO-xref dependency.
> 51. Kept InChIKey; added the DRG prefix breakdown and the 1,227-of-16,766 ceiling.
> 52. Demoted RDKit to a fallback (`inchi_key` is already on the node); kept UniChem for repoDB DrugBank only.
> 53. Added the **[I]** `struct_id`/`cd_id` DrugCentral shortcut to test first.
> 54. Added: exclude **OBA (10,997 / 30%)** before computing coverage; review PATO/MP/OBI.
> 55. Added the ID-normalization note (`DOID_…` vs `MONDO:…` vs lowercase `meddra`).
> 56. Added the collision check on the first-14-character fallback (ChEMBL salt forms).
> 57. Revised `disease_xwalk` schema → `okg_id | umls_cui | prefix | name | mondo_if_present`.
>
> **A7**
> 58. Replaced "the indication predicate" with the **7-pair / 79,949-edge table**; noted the 22,348-edge residue.
> 59. Added the explicit **`CONTRAINDICATION`** decision + recommendation.
> 60. Struck the **temporal split** (2.0 is a property-only refresh); headline stays drug-cold/disease-cold.
> 61. Step 1 now resolves on UMLS CUI, not MONDO.
> 62. Step 5 now lists three exclusions with counts (Broad + OBA + edgeless).
> 63. Fixed the bundle contents (`okg_disease_id` not `mondo`; `from/to/label/relation` not `subject/predicate/object`; whitelist minus edgeless).
> 64. `MANIFEST.json` now requires `dataset_version` + `graph_variant`.
> 65. Kept "never regenerate the split later" verbatim.
>
> **A8**
> 66. Fixed the anti-join and select column names.
> 67. Added the `undirected` decision note (12 of 27 labels, including `DRG-DIS`).
> 68. Added the ~21.7M scale note; `write_csv` → `sink_csv`.
>
> **Pitfalls**
> 69. Reordered: Unpinned OptimusKG **1**, Leakage **2**, Entity resolution **3**, Neo4j **4**, Provenance **5**, each with its revised rationale.
> 70. Added new pitfall **#6 — trusting the upstream docs**.
>
> Two items I'd draw your attention to: the errata's A3 fix suggests `category:LABEL` → `GEN;Node`, but `category` no longer exists as a column per the A2 correction, so I wrote it as `label:LABEL`. And A5's `status` filter values are still the paper's — they're tagged **[U]** and remain unresolved until the file is downloaded.
