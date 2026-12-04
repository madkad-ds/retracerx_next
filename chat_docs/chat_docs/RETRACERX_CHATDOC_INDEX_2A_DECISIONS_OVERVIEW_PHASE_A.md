# ReTraceRx — Index to the conversation records — Part 2 of 7: every decision — file 2A: overview and Phase A

**What this part is.** One list of every decision taken in the fifteen chats of the `retracerx`
project: what was decided, who decided it, and what later chats did to it. Part 1
(`RETRACERX_CHATDOC_INDEX_1_START_HERE.md`) explains the project, the records and the words used
here; a reader new to the project should read its §1 and §8 first.

**Part 2 is in three files.** Section numbers run through all three, so "Part 2 §9" means the
same place wherever it is cited.

| file | sections |
|---|---|
| `RETRACERX_CHATDOC_INDEX_2A_DECISIONS_OVERVIEW_PHASE_A.md` (this file) | §1 how to read this part · §2 the decisions that shape everything else · §3 the decisions the user made · §4 Phase A, record by record |
| `RETRACERX_CHATDOC_INDEX_2B_DECISIONS_PHASES_B_TO_E.md` | §5 Phase B · §6 Phase C · §7 Phase D · §8 Phase E |
| `RETRACERX_CHATDOC_INDEX_2C_HANDOFFS_CHOICES_NOTES.md` | §9 hand-offs and contracts · §10 the smaller design choices · §11 notes on the status documents' registers |

---

## 1. How to read this part

**Where the rows come from.** The tables of §4 to §8 are the "frozen decisions" tables of the
records (§7.1 of each; §7 in the two one-file records), cut by script. Three columns are kept
word for word: the decision, who made it, and the later status. Two are left in the records: the
reason given and the alternatives that were set aside. To see them, open the record named in the
heading at its §7.1 (Part 1 §4.2 says which file that is).

**The ID column.** Where a status document gave the decision a number, the number is used: D1 to
D35 and D-A8-1 to D-A8-3 for Phase A, D-B… for Phase B, D-C… for Phase C, D-D… for Phase D. Where
the chat numbered nothing, the documenter's label stands: A0-1 …, A1-4 …, X-1 …, DE1 …. A label is
only safe together with its phase (Part 1 §8).

**"Decided by".** The assistant proposed most things and the user ran them. A decision counts as
the user's only where the user's own message makes the choice. §3 lists those.

**"Later status".** What a later document or a later chat says about the decision — not part of
the chat in which the decision was taken. "Status doc" is the status document of that phase.

**References inside a cell** — "§8.3", "App. A2", "turn 12" — point into the record the table
comes from, not into this index.

**How many.** 145 rows in §4 to §8, plus the 30 rows of the Phase C table, which is laid out
differently (§6).

---

## 2. The decisions that shape everything else

Twenty-one rulings carry most of the project's shape. Each is given in plain words, with its label,
who made it, and the one thing a reader should know about what became of it. The full rows are in
§4 to §8.

**About the data**

1. **The graph is fixed by version and by fingerprint, not by its address** (D1, Phase A;
   assistant). The address the guide used names the dataset, not a version; the data had moved
   from release 1.0 to 2.0 before anything ran. Every later figure rests on release 2.0.
2. **The full graph is used, not its largest connected part** (D3, Phase A; assistant, committed
   by the user). The reason first given — that the 982 drugs outside the main body have no edges —
   was wrong; they have edges. The decision stood for another reason: their exclusion is counted
   later instead of happening silently.
3. **Nothing in the graph is renamed, merged or dropped when the tables are rewritten** (D4, D6,
   D7, Phase A; assistant). Node identifiers stay as stored. Every edge gets a key that works in
   either direction (`endpoint_key`). All later matching of edges uses that key.
4. **Two outside sources only: the Broad Repurposing Hub for candidate drugs, repoDB for the
   answers** (D11, Phase A; **the user**). A third source was dropped.
5. **How outside lists are matched to the graph** (D10, Phase A; assistant). Broad drugs by
   chemical-structure fingerprint; repoDB drugs by DrugBank number; repoDB diseases by one
   concept-code column. No translation table between disease vocabularies is built (D9). The
   consequence, measured: only about 49% of repoDB's diseases find a node. This bounds the size
   of every test set.

**About what the systems may see**

6. **Answer edges are removed by reloading the database without them, not by deleting inside
   it** (D12, Phase A; **the user**). The reload — "A3 Step 5" — was run inside the A7 chat.
7. **An edge type in the database is the pair of node types plus the relation** (D13, Phase A;
   **the user**), as in `DRG_GEN__TARGET`. The training file for the embedding model spells the
   same thing with a hyphen (`DRG-DIS__INDICATION`; D-A8-1, D-D2). Code that compares the two
   must convert (§11).
8. **All drug–disease edges go, and all drug–phenotype edges too** (D29, Phase A; **the user**).
   The milder option — remove contraindication edges only for held-out pairs — was left as an
   experiment for later. 79,949 edges are removed.
9. **Only matched, marketed, reachable drugs may be proposed.** The candidate list is keyed on
   the graph node (D18; assistant): 1,700 nodes. Drugs with no path to any disease are taken off
   it (D35; **the user**), leaving 1,565. Held-out pairs with such a drug stay in the test and are
   reported as misses nobody could avoid.

**About the test**

10. **A pair counts as a positive if any of its trials was approved; the negatives are
    terminated, withdrawn and suspended trials** (D20, D21, Phase A; from the guide, adopted by
    the assistant).
11. **Disease nodes that carry the same concept code are merged before the holdout is cut**
    (D25, D31, Phase A; assistant). This takes the positives that can be scored from 3,969 to
    3,943.
12. **Three splits, one seed, no split by date** (D32, Phase A; assistant after the guide).
    Disease-cold is the main one. The seed is 20260727. The bundle is frozen: "Never regenerate
    the split" (A7 §7.3 C7).
13. **Results are reported by stratum, and Stratum A is the one that counts** (D-D12, Phase D;
    from the guide). Stratum A is the held-out pairs the graph never held and whose drug can be
    reached.
14. **Two ways of forming the candidate list are both kept** (D-D14, Phase D). With the true drug
    added (`plus_true`) Stratum A has 38, 31 and 24 pairs; with the fixed list alone (`whitelist`)
    it has 6, 4 and 4. Which of the two is "the metric of record" **the user** reserved for the
    report: "I will decide and include the metric of record in the report later." No chat records
    that choice; the report uses `plus_true` (DE18).
15. **One scoring program for all systems** (D-D16, Phase D; D-C7, D-C9, Phase C). Every system
    orders the list the harness hands it. Phase C did not edit the harness; a runner plugs its
    systems in at run time.

**About retrieval and the agent**

16. **The retrieval output has a fixed shape, version 1.0, frozen before the code behind it was
    written** (D-B1, Phase B; proposed by the assistant, accepted by **the user**).
17. **Two hops, not three** (D-B11, Phase B; assistant, with the user setting the value). Three
    hops timed out. This is the single largest limit on what the agent can find; every later
    document names three-hop retrieval as the next step.
18. **The ranking weights 0.2 / 0.4 / 0.4 were chosen by the assistant after looking at one
    disease** (D-B15, Phase B). The user placed the file without comment. They are marked
    "provisional" and were never re-tuned.
19. **The model can only cite what was fetched, and it reasons about one drug at a time**
    (D-C3, D-C5, Phase C; assistant). The citation field is restricted, while the answer is being
    written, to the path identifiers fetched for that drug. That is why no citation can fail the
    check. It follows from the design; it is not a finding.
20. **The core of Phase C is the plain model; serving and compression are extras** (D-C1,
    Phase C; **the user**). Serving was later pulled forward for speed (turns 144–147 of that chat).
    All reported figures are from the served, uncompressed model. Scoring by a domain expert (step
    C7) was deferred by **the user**; the holdout was not enlarged (OB-C8).

**About the deliverable**

21. **A written report, not a dashboard** (DE16, Phase E; **the user**). Four of the user's ten
    criteria were not completed and were left out of the report by the user's decision (DE17).

---

## 3. The decisions the user made

Most decisions were proposed by the assistant and went into force when the user ran the script
that contained them. The rows below are the ones where the user's own message makes the choice,
changes it, or sets it aside. The words in quotation marks are the user's, as the records give
them.

| phase | label | what the user decided | how |
|---|---|---|---|
| A | A0-3 | Work inside a clone of the user's existing repository | turn 10 of chat A0 |
| A | X-1 (A1x) | Merge the corrections into the guide, giving one document | turn 0 of chat A1x |
| A | D8 | Keep curated and cross-reference disease codes in separate columns | "yes" to the assistant's proposal (turn 43 of chat A2) |
| A | D9 | No translation table between disease vocabularies; fold the findings into the keys file | "yes fold all into a6_keys.json" (turn 95 of chat A2) |
| A | D10 | The DrugBank route for repoDB drugs was first raised by the user; every candidate key was to be measured | turns 59 and 61 of chat A2 |
| A | D11 | Drop the third source, drugrepurposing.info | turn 61 of chat A2 |
| A | D12 | Remove answer edges by reloading, not by deleting in place | turn 12 of chat A3, on the assistant's recommendation |
| A | D13 | The composite edge type | turn 12 of chat A3 |
| A | D15 | Flagged for another look: the database carries no property text | turn 88 of chat A3: to be revisited after a full run |
| A | D29 | Remove drug–phenotype contraindication edges in full; try the milder option later | "Going with A in the current iteration" (turn 4 of chat A7) |
| A | D35 | Take drugs that cannot reach any disease off the candidate list | "to exclude from whitelist unreachable to not artificially decrease recall" (turn 28 of chat A7) |
| A | X-1 (A8x) | Extend the status document, do not rewrite it | turn 0 of chat A8x |
| B | D-B1 | The fixed output shape of retrieval | "Use this as the retrieval contract shape going forward." (turn 12) |
| B | D-B2 | A disease that exists as two nodes: return the second as an alternative, merge nothing | "Let us go with option 1." (turn 24) |
| B | D-B4 | Which names of a disease the linker knows | "yes" (turn 20) |
| B | D-B16, in part | Edges about how the body handles a drug count for less | "Yes, drop ADME edges to second tier" (turn 74) |
| B | hand-off C8 | Three-hop retrieval by another method is for the next round | "improvement using DWPC is next iter" (turn 138) |
| C | D-C1 scope | Core work first; serving and compression later | "Let's stick to the core work for phase C and after completion of MVP look to add S1." (turn 2) |
| C | not in the register | No split by date | "temporal holdout is a no go, this was found in phase 1." (turn 12) |
| C | E-C3 | The library that forces the output shape: xgrammar — against the assistant's recommendation | "I'd rather do option B." (turn 26) |
| C | §10.9, turns 66–68 | A fairer baseline for recovery, after the user's challenge | "this feels a bit like stacking the deck" |
| C | D-C8 | The candidate list of the test is the harness's, not the retriever's; retrieval depth stays at 20 | "this was an intentional decision, check status document for B and D." (turn 102) |
| C | OB-C2 | A larger retrieved pool: later | turn 118 |
| C | OB-C8 | A paired trial run before any enlargement of the holdout | turn 142 |
| C | D-C6, third check | Check a sample of cited paths against the database, often — not every one | "1. sampled assertion, but sample often" (turn 184) |
| C | D-C13 | Measure the gap between the agent and the baseline over the whole holdout, not a sample | turn 184 |
| C | OB-C1 | Scoring by a domain expert deferred | "Would make more sense to do this when the graphrag-agent is surfacing candidates better than chance." (turn 198) |
| C | → Phase D | One Phase D erratum to be marked closed | "mark ED9 RESOLVED, no restatement of any D3/D4 number needed." (turn 217) |
| D | D-D14 | Which candidate mode is the metric of record: reserved | "I will decide and include the metric of record in the report later." (turn 82) |
| E | DE1 | No separate folder for Phase E scripts | turn 2 |
| E | DE11 | The explorer's layout | turn 38 |
| E | DE16 | A written report instead of a dashboard | "a report is needed, so a dashboard doesn't fit well" (turn 62) |
| E | DE17 | The four unfinished criteria are parked and left out of the report | turn 64 |
| E | DE19 | References as a list at the end | turn 72 |

**Decisions that were not the user's, although a reader might assume so.** The records note them
because they bear on how firmly a ruling stands:

- **D23** (Phase A): the map of same-structure drug groups covers 75 groups. The user had asked
  for 69 and objected afterwards ("did not validate"); the assistant kept 75 (A6 §8.2).
- **D-A8-1 to D-A8-3** (Phase A): the three properties of the training file were recommendations
  in a guide, in force once the user ran the script; they were not put to the user as a choice
  (A8 §8.5 #7).
- **D35, second half**: that held-out pairs with an unreachable drug stay in the test was added by
  the assistant when the decision was closed (A8 §8.5 #8).
- **D-B15** (Phase B): the ranking weights. "I picked 0.2/0.4/0.4" — the assistant, turn 91; the
  user placed the file and said nothing (B §8.5 #23).
- **The phrase "metric of record"** and the recommendation behind it were the assistant's
  (D §8.5 O46); the sentence in the Phase D status document that `plus_true` Stratum A was
  "adopted" came with a Phase C addendum, and no message of the user adopts it (C §7.3, turn 208).

---

## 4. Phase A — data foundations

### 4.1 A0 — environment set-up (record A0, §7)

The chat numbered nothing; the labels A0-1 to A0-12 are the documenter's.

| ID | decision | decided by | later status |
|---|---|---|---|
| A0-1 | Reach the box by a named SSH host with `LocalForward` on 7474 and 7687; keep those ports **closed** in the security group (only 22 open) | Assistant, turn 1; followed by the user. | Stands. |
| A0-2 | SSH user `ec2-user` | Found by the user, turn 4. | Stands. |
| A0-3 | Work inside a **clone of the user's existing repo**, from its root | User, turn 10. | Stands. |
| A0-4 | Read access needs no credential (public repo over HTTPS). Pushing from the box will need a PAT with *Contents: Write*; prefer the in-memory `cache` credential helper over `store`. | Assistant's recommendation, turns 13, 17. Not acted on in this chat. | Status doc: "Push requires a PAT (Contents: Write)". |
| A0-5 | Python 3.12 for the venv, fetched by `uv` (`uv venv .venv-data --python 3.12`) | Assistant, turn 19, after the failure. | Stands (3.12.13). |
| A0-6 | Packages installed unpinned: `optimuskg polars pyarrow rdkit duckdb neo4j pykeen requests` | How-to / assistant, turn 1. | Status doc: versions "locked in `requirements-data.lock`". |
| A0-7 | Neo4j as a Docker container: image `neo4j:5-community`, auth `neo4j`/`retracerx`, heap 4G, page-cache 4G, volumes `<repo>/neo4j/data` and `<repo>/neo4j/import` | Assistant, turn 1; unchanged at turn 23. | The settings stand, but this `docker run` line was superseded twice: the container was re-created at A8 to add the Graph Data Science plugin, and again in Phase B with a plugins folder bound from the host for the APOC jar (Phase B status doc: "A0's container is superseded"). Status doc: no restart policy was set (amended at the index, 2026-11-19, after the Phase B record, §8.5 #9, #10 and §12.3 R7 there; earlier wording: "Stands. Status doc: no restart policy was set."). |
| A0-8 | Git ignores `.venv-data/`, `neo4j/data/`, `neo4j/import/`, `data/okg_cache/`; **`data/` is not ignored wholesale** | Assistant, turns 11 and 37. | Status doc: `.gitignore` also covers `logs/`. |
| A0-9 | Do not create the A3 constraint and index early | Not done — recorded at turn 43. | The offered constraint used `n.id_curie`; A2/A3 later established that property does not exist, so it would have enforced nothing. |
| A0-10 | Stop (never terminate) the instance when idle; stop the container first | Assistant, turn 29. | Stands. A3 later added a longer grace period (`docker stop -t 120`). |
| A0-11 | Elastic IP: explained and recommended as a convenience; **not allocated** at the end of the chat | Left to the user. | Allocated later: status doc "Elastic IP allocated. `HostName` … is stable", superseding this chat's hand-off note. |
| A0-12 | Raise heap and page-cache to ~8G before the A3 bulk import (recreate the container then) | Carried as a note for later, turns 1 and 43. | Never needed: the import runs offline with its own memory budget and peaked at 549 MiB; the container was not recreated for it. |

### 4.2 A1 — acquire and pin OptimusKG (record A1, §7.1)

D1 to D3 are in the Phase A status document's register. A1-4 to A1-14 are decisions of the chat
that the register does not carry; the labels are the documenter's.

| ID | decision | decided by | later status |
|---|---|---|---|
| D1 | Pin by the **resolved `dataset_version` plus a SHA-256 per file**, written to `okg_manifest.json`; a later run fails if Dataverse serves another version | Assistant, turn 1; borne out at turn 6. | Stands (D1). |
| D2 | Checksum disputes are **recorded in the manifest and adjudicated**, not skipped | Assistant, turns 9–25. Its advice on using the flag changed twice (§8.3). | Stands (D2). |
| D3 | **`graph_variant = full`** — build Phase A on `nodes.parquet` / `edges.parquet`, not the LCC copy | Assistant recommended `full` at turn 31, before the breakdown; fixed at turn 35 after it. The user committed it. | Stands (D3). The status doc adds that the rationale's premise — that the 982 have no edges — was wrong (its erratum E16): "The decision is more correct than its original rationale." |
| A1-4 | Download **all 41 files** (`--all`) | Assistant, turn 7. | Status doc lists "the pinned 41-file snapshot". |
| A1-5 | Read with `get_file()` and lazy scans, not `load_graph()` | Assistant, turns 1 and 7. | — |
| A1-6 | The **census is the schema reference** for 2.0, not the upstream documentation | Assistant, turns 7, 17, 43. | How-to v2: `okg_census.json` and A2's `a2_integrity.json` are "the only schema references for 2.0". |
| A1-7 | Lock the environment: `uv pip freeze > requirements-data.lock`, committed | Assistant, turn 5. | Status doc: versions "locked in `requirements-data.lock`". |
| A1-8 | Settings live in the repo (`scripts/okg_env.sh`, committed); `data/okg_cache/` stays ignored; `logs/` is created and git-ignored | Assistant, turns 1 and 3. | Status doc: `.gitignore` covers `logs/`. |
| A1-9 | The variant decision goes in its own file, `a1_decisions.json`, "where a re-run of the pin script won't clobber it"; later steps read `source_tables` from it instead of hardcoding file names | Assistant, turn 31. | A3's decisions file reads `graph_variant` from this file (A3 record, App. A). |
| A1-10 | `a1_keycoverage.py` belongs to A6 and is not run in A1 | Assistant, turn 31, in answer to the user's question about what remained. | Never run; retired at A6 (status doc D28). |
| A1-11 | The temporal split is not pursued; headline split stays drug-cold / disease-cold | Assistant, turn 27. | Dropped at A7 (status doc D32). |
| A1-12 | The errata are a **separate file**; the how-to is left as it was | Assistant, turn 39. | The errata were later merged into the how-to in a separate chat (status doc changelog; A3 chat, turn 82). |
| A1-13 | Report the checksum defect upstream (`mims-harvard/optimuskg`), attaching `okg_dispute_audit.json` | Assistant, turns 23 and 25. Left to the user. | Not filed as of the end of A8 (status doc). |
| A1-14 | For the 27 disputed files, read `properties` from the checksum-verified **flat** tables wherever property values matter; use stratified files where they are verified | Assistant, turns 25 and 37. | A2 routed every label to the flat pair (status doc D5); "Prefer the stratified per-type files" is listed there as a superseded belief. |

### 4.3 A1x — the corrections applied to the guide (record A1x, §7)

A documents-only chat. The labels X-1 to X-8 are the documenter's.

| ID | decision | decided by | later status |
|---|---|---|---|
| X-1 | **Merge** the errata into the how-to, giving one document | User, turn 0. | The merged file became the project's how-to and was replaced by how-to v2 at A3. The status doc's changelog records "Errata merged into how-to v1". |
| X-2 | Carry the **[V]/[I]/[U] tags into the how-to**, with a legend in the front matter | Assistant; flagged as "one editorial decision worth flagging". | The tags stayed in use: the status doc and how-to v2 carry the same three letters. |
| X-3 | Output written under the **same file name** as the input | Assistant (implicit). | The project copy is named `…HowTo(1).md`. **[I]** That suffix is what a browser adds when a second file of the same name is downloaded. |
| X-4 | In A3, the label column is written `label:LABEL`, not the errata's `category:LABEL` | Assistant; flagged. | A3 emitted a shared `Node` label through `<LABEL>;Node` (status doc D14). |
| X-5 | The repoDB `status` values and counts stay as the paper's, under an "unverified" flag | Assistant; flagged. | Measured at A2: four status levels; 13,558 rows, 10,602 unique pairs (status doc E7, E8). |
| X-6 | The temporal split is **struck through**, not deleted | Assistant (implicit). | Dropped at A7 (status doc D32). |
| X-7 | A1 gains sub-steps **A1.5** (record the variant) and **A1.6** (census) | Assistant. | **[I]** The numbering differs from the A1 chat's own steps, where the census was A1.4 and A1.6 was the commit. |
| X-8 | Kept as they were: the inline-jargon convention, InChIKey for drugs, the true-negatives argument, "never regenerate the split later", and the drugrepurposing.info supplement | Assistant. | drugrepurposing.info was dropped at A2 by the user's decision (status doc D11). |

### 4.4 A2 — canonical tables, outside sources, join keys (record A2, §7.1)

| ID | decision | decided by | later status |
|---|---|---|---|
| D4 | Node **`id` is never renamed or rewritten**; the normalized form ships as extra columns (`id_prefix`, `id_local`, `id_norm`). Edges are keyed on (`from`, `to`, `label`, `relation`). | Assistant, turn 1. | Stands (D4). |
| D5 | **Source policy: verified bytes win** (`verified_only`). With A1's `source_tables` every label is read from the two flat tables. | Assistant, turns 1 and 12, following A1's `source_tables`. | Stands (D5). |
| D6 | **`endpoint_key` on every edge**, unordered when the edge is undirected; stored orientation kept; nothing re-oriented or de-duplicated. | Assistant, turn 1. | Stands (D6). A3, A7 and A8 all use the column. |
| D7 | **Promotion is a copy, not a move**: `properties_json` keeps the whole original text. | Assistant, turn 1; explained at turn 24. | Stands (D7). |
| D8 | **Curated and cross-reference keys stay in separate columns** (`umls_cui` vs `umls_cui_xrefs`); every cross-reference CUI is kept, not the first. | Proposed by the assistant at turn 42; the user's "yes" at turn 43. | Stands (D8). At A6 only the native column was used for the join (D27). |
| D9 | **No MeSH / OMIM / MedDRA / MONDO → UMLS crosswalk.** | Assistant: "My read: don't build any crosswalk" (turn 94). User: "yes fold all into a6_keys.json" (turn 95). | Stands (D9). |
| D10 | **Join keys, one per source and side**: Broad → OKG drug by **InChIKey**; repoDB → OKG drug by **DrugBank ID found in `properties.source_ids`**; repoDB → OKG disease by **`umls_cui`**. Text in App. A1. | Assistant, turns 80–82 and 96, after the user's turn-61 instruction to measure every candidate; the DrugBank route was first raised by the user (turn 59). | Stands (D10). Disease reach re-frozen at 717 of 1,462 = 49.0% at A6 (D27) — §12.3 R1. |
| D11 | **drugrepurposing.info is dropped**; Broad and repoDB only. Uses confirmed in the reply (turn 62): Broad — the candidate list (Launched drugs), the drug→target reference, and the known indications to exclude at inference; repoDB — the evaluation gold set (approved pairs as positives, failed-trial pairs as negatives). | **User**, turn 61. | Stands (D11). |

### 4.5 A3 — the graph database (record A3, §7.1)

| ID | decision | decided by | later status |
|---|---|---|---|
| D12 | Remove leakage by **re-import** | **User**, turn 12, on the assistant's recommendation (turn 9). The assistant noted the answer could flip if the leakage definition were iterated often. | Stands. |
| D13 | **Composite relationship TYPE** `LABEL__RELATION`, 57 types | **User**, turn 12. | Stands; reused for the KGE relation at A8 (D-A8-1). |
| D14 | Shared `Node` label (`<LABEL>;Node`); uniqueness constraint on `(:Node).id` | Assistant; accepted with "Go" (turn 14). | Stands. |
| D15 | Neo4j carries **no** `properties_json`, provenance columns, or `description` | Assistant (turns 1, 13, 15). | Stands — **flagged by the user at turn 88 to revisit after a full run** (§11 H1). |
| D16 | Query convention: undirected pattern `-[r]-` by default | Assistant. | Stands. |
| D17 | **No relationship property indexes** | Assistant, turn 39, after the syntax error. | Stands. |

### 4.6 A4 — candidate drugs (record A4, §7.1)

| ID | decision | decided by | later status |
|---|---|---|---|
| D18 | The whitelist is **keyed on the graph node ID** (`okg_drug_id`). Nodes that share an InChIKey are collapsed to one by a **provisional** rule: most edges, then `is_approved`, then lowest ID. | Assistant, turn 1; written up as D18 at turn 19. The rule's wording matches how-to v2's suggestion **[I]**. | **Ratified at A6** (D24) in a form that puts LCC membership first; checked as "the shipped whitelist is derivable from the frozen map" over 19 groups, 19 of 19; no A4 re-run. The "34 groups" was later called an over-read (E25) — §12.3 R1. |
| D19 | The known-indication set is **the graph's own `DRG-DIS`/`INDICATION` edges** (removed at A7), **not a mapping of Broad's free text**. Broad's `indication` and `disease_area` are kept as annotation only. At inference the exclusion is **known indications minus the holdout set**. | How-to v2, adopted by the assistant at turn 1; written up as D19 at turn 19. | Stands. Applied at A7 (D33: 56,809 known indications minus holdout). |

### 4.7 A5 — the answer list (record A5, §7.1)

| ID | decision | decided by | later status |
|---|---|---|---|
| D20 | **Approved wins.** A pair whose trials carry more than one status is a positive if any trial was approved. | How-to v2 ("Freeze the resolution rule"), adopted by the assistant at turn 1; written up as D20 at turn 17. | Stands. |
| D21 | **The negative class is Terminated + Withdrawn + Suspended** — pairs with at least one such trial and none approved. | The status document (E7) and how-to v2, adopted at turn 1; written up as D21 at turn 17. | Stands. 1,425 of the 2,212 negatives proved evaluable at A7. |
| D22 | **A5 resolves repoDB to the graph for measurement only** (coverage and circularity). Emitting the crosswalks and every collapse rule stay with A6; the 21 CUIs on two disease nodes are "left-joined and flagged, not merged". | Assistant, turn 1 ("Scope boundary"); written up as D22 at turn 17. | Stands. A6 emitted the crosswalks and froze the disease collapse rule (D25); A7 applied it (D31), which took the evaluable positives from 3,969 to 3,943 (E26, D34). |

### 4.8 A6 — identifier tables and merge rules (record A6, §7.1)

| ID | decision | decided by | later status |
|---|---|---|---|
| D23 | **The drug collapse map covers every same-InChIKey group of drug nodes (75), not E18's 69.** | The first script built the 75-group map at turn 1 without the question being posed. Kept by the assistant at turn 11, against the user's turn-10 wording, after the user asked for that thinking to be validated; the user objected at turn 14 ("did not validate"), the assistant conceded part of the point at turn 15 and kept 75. Written up as D23 at turn 17. | Stands. E24, which records the 69-against-75 difference, is still OPEN. |
| D24 | **Ratification means: the whitelist that A4 shipped can be derived from the frozen map, tested over the Launched-touching groups (19)** — not agreement with A4's `chosen` flags. With it, an "LCC-aware rule: **`lcc_member` > most edges > `is_approved` > lowest id**". | Assistant, turn 11; measured at turn 12; written up at turn 17. | Stands. The LCC term is in the checking script only (§8.5 #5). |
| D25 | **Disease collapse rule for the 21 CUIs on more than one node: most edges > prefix EFO > MONDO > other > lowest id.** | Assistant, turn 1 (script and how-to); written up at turn 17. | Stands. Applied at A7 before the holdout was keyed (D31): 26 duplicate positive pairs merged, 3,969 → 3,943. Applied again in Phase D (D-D3). Phase B notes that it covers "only the 21 CUI-keyed duplicates". |
| D26 | **Salt rule: match a Broad compound on any key in its `inchikeys` list; no desalting by the first-14 connectivity block.** | Assistant, turn 1, choosing between the two options the status document had listed. Recorded as text; no A6 code enforces it (§8.5 #12). | Stands. |
| D27 | **E23 ruling: the native disease key is the `umls_cui` column only; `concept_ids` does not count. Reach re-frozen at 717 / 1,462 = 49.0%.** | Assistant, turn 1 — written into the decisions file and the how-to before any run; 717 measured at turn 6; written up at turn 17. | Stands. See §8.5 #1 on what was and was not established. |
| D28 | **`a1_keycoverage.py` is retired, never having run.** | Assistant, turn 1 ("**Decision: retire it.**"); written up at turn 17. | Stands. |

### 4.9 A7 — leakage filter and holdout (record A7, §7.1)

| ID | decision | decided by | later status |
|---|---|---|---|
| D29 | **Contraindication policy: the whole `DRG-DIS` label is removed, and `DRG-PHE` is removed in full** — all three of its relations, not only edges on held-out pairs. | **The user**, turn 4, after asking for the pros and cons (turn 2) and receiving the assistant's recommendation of A (turn 3). The script had been written with A at turn 1. | Stands. The ablation is still listed as deferred. |
| D30 | **The holdout is keyed on (`okg_drug_id`, `okg_disease_id`)**, with InChIKey and DrugBank ID as annotations. | A recommendation already in the status document; adopted by the assistant at turn 1. | Stands. |
| D31 | **The disease collapse of A6 is applied before the holdout is keyed.** | The A5 and A6 chats' contract; implemented at turn 1, reworked at turn 7. | Stands. Phase D does the same for the edges it reconstructs (D-D3). |
| D32 | **Splits: disease-cold is the headline; drug-cold and random are also written; seed 20260727, test fraction 0.20; no temporal split.** | Assistant, turn 1, following how-to v2. | Stands. Phase D confirms 732 and 784 held-out positives against its own data and uses the same seed for its resampling. |
| D33 | **Three inference exclusions**: known indications minus the holdout; OBA nodes by the ID string; LCC-excluded drugs by A3's file. | Earlier rulings; implemented at turn 1. | Stands. E27 (this chat) notes it does not cover the 4,333 newly edgeless drugs. |
| D34 | **The evaluable set is the one after the collapse (3,943)**; the script first reproduces A5's 3,969 before the collapse "to prove the join", then collapses. | Assistant, turn 7, after the first run stopped. | Stands. |
| D35 | **Drugs with no path to any disease node in the filtered graph are to be excluded from the whitelist before evaluation**; held-out positives on such drugs are "unavoidable misses → report as a coverage boundary". "Count TBD at A8". "Approach: **GDS WCC**". | **The user**, turn 28 ("to exclude from whitelist unreachable to not artificially decrease recall"). | Resolved at A8: 135 of the 1,700 are unreachable and dropped, leaving 1,565; unreachable holdout positives are kept and reported (23, 16 and 20 drugs in the three splits). |

### 4.10 A8 — training triples and reachability (record A8, §7.1)

| ID | decision | decided by | later status |
|---|---|---|---|
| D-A8-1 | **The KGE relation is the composite** of edge label and relation name, not the bare relation name. | Assistant, in the how-to ("[I, recommended]"), flagged at turn 1: "you may want to ratify it before running". In force from the user's run at turn 2 (§8.5 #7). | Same row in the status doc. Phase D takes the relation names from the file and finds them spelled with the label's hyphen (§12.3 R3). How-to v2 unchanged. |
| D-A8-2 | **Undirected edges are written once**, in the stored direction; symmetry is left to training, with PyKEEN's `create_inverse_triples=True`. | Assistant, in the how-to ("[decide + record; recommend single-orientation]"). In force from turn 2. | Same row. Phase D: "inverse triples in-factory (D-D5)". |
| D-A8-3 | **Self-loops are dropped from the triples** and stay in the graph and in the edge tables. | Assistant, in the how-to ("[decide + record; recommend drop for the baseline]"). In force from turn 2. | Same row. |
| D35 (resolved) | **Unreachable drugs are dropped from the whitelist for evaluation; unreachable holdout positives are kept** and reported as a coverage ceiling. | **[I]** The exclusion from the whitelist goes back to the user's instruction in the A7 chat (A7 record). In this chat the how-to left the policy as "[decide]"; the script of turn 15 fixed it as DROP; the second half was stated by the assistant at turn 17 and written up at turn 19 (§8.5 #8). | Same row. The Phase B, C and D status docs work with the whitelist of 1,565; Phase D reports the ceiling and checks it against `a8_reachability.json`. |

### 4.11 A8x — the status document extended (record A8x, §7.1)

A documents-only chat. The labels X-1 to X-6 are the documenter's; they are not the X-1 to X-8 of
A1x. The decisions the appended text carries (D-A8-1 to D-A8-3, D35) are A8's and stand in §4.10.

| ID | decision | decided by | later status |
|---|---|---|---|
| X-1 | **Extend only.** The A7 document is kept as it is; the A8 content is appended. | User, turn 0. | The project's end-of-A8 status document is an in-place merge (§12.3 R1). |
| X-2 | **The A8 document's instructions serve as an outline, not as steps.** Part II keeps their order by section (§1, §3, §4, §5, §7, §8, §10, §6/§C) "so a reader can see exactly which section each addition belongs to". | Assistant, on the user's wording. | — |
| X-3 | **Supersession is declared inside the appended part.** "Where a §1/DoD row here supersedes one above, **this appended part wins** (it is later)." The superseded rows are named in Part II; the rows themselves get no mark. | Assistant. | Moot in the project doc, where the rows were rewritten. |
| X-4 | **Copy first, then append, then prove the copy.** The body is produced by `cp`; the first 781 lines of the result are compared with the upload. | Assistant. | — |
| X-5 | **One block, one append.** All of Part II is written by a single command; an empty line is added first to "ensure a clean newline boundary". | Assistant. | — |
| X-6 | **Output name** `RETRACERX_PHASE_A_STATUS_updated_to_A8_full.md`. | Assistant (implicit). | The project doc is named `RETRACERX_PHASE_A_STATUS_COMPLETED.md`. |
