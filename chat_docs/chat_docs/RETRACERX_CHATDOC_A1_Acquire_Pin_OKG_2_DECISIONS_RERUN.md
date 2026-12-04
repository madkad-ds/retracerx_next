# ReTraceRx — Conversation record: A1 (acquire and pin OptimusKG) — Part 2 of 3: decisions, problems, re-run recipe, enhancement hooks

Continues `RETRACERX_CHATDOC_A1_Acquire_Pin_OKG_1_RECORD.md` (§0–§6). The rules this record follows,
the evidence tags and the jargon are set out at the top and in §0 of Part 1. In brief:
**[V]** = visible in the chat transcript · **[I]** = the documenter's own inference or observation ·
**[U]** = not recoverable from the transcript. *App.* references point into
`RETRACERX_CHATDOC_A1_Acquire_Pin_OKG_3_EVIDENCE.md` (Part 3).

This part is the chat as it stood. Information from later project documents appears only where it
is headed "later status", and in §12.3.

The re-run recipe is **§10**; the list for the capability iteration is **§11**.

---

## 7. Decisions

"Later status" is taken from the project docs `RETRACERX_PHASE_A_STATUS_COMPLETED.md` ("status doc")
and `ReTraceRx_PhaseA_Data_Foundations_HowTo_v2.md` ("how-to v2"), and from the A3 conversation
record — not from this chat. IDs D1–D3 are the status doc's numbers for these decisions; the chat
itself did not number them. IDs of the form A1-n are this record's.

### 7.1 Decisions taken in the chat

| ID | decision | rationale | alternatives rejected | decided by | later status |
|---|---|---|---|---|---|
| D1 | Pin by the **resolved `dataset_version` plus a SHA-256 per file**, written to `okg_manifest.json`; a later run fails if Dataverse serves another version | The DOI names a dataset, not a version; the client always resolves the latest version. Shown live at turn 6: the client had moved from 1.0 to 2.0 with no change in code, DOI or installed packages. | The how-to's `set_doi(...)` (the DOI passed is already the client's default, so the call changes nothing); citing `optimuskg.__version__` as the release. | Assistant, turn 1; borne out at turn 6. | Stands (D1). |
| D2 | Checksum disputes are **recorded in the manifest and adjudicated**, not skipped | "A disagreement is a fact about the provenance chain, and Phase A's whole job is not to quietly lose facts like that." The project's own SHA-256 pins the bytes whatever Dataverse's MD5 says. | A switch that skips the check; dropping `nodes/gene.parquet` from the pinned set and reading genes from the flat table (offered at turn 13 while the file was thought stale). | Assistant, turns 9–25. Its advice on using the flag changed twice (§8.3). | Stands (D2). |
| D3 | **`graph_variant = full`** — build Phase A on `nodes.parquet` / `edges.parquet`, not the LCC copy | The LCC drops 1,167 nodes including 982 drugs (5.86% of all drugs) with no error or log line. `full` costs 0.1 MB. The stated reason is not that the 982 are usable — "full makes the exclusion visible and attributable instead of silent": they should drop out at a step that counts them (A6/A7). | The LCC (`load_graph(lcc=True)` in the how-to; the only argument for it was guaranteed connectivity for path retrieval). | Assistant recommended `full` at turn 31, before the breakdown; fixed at turn 35 after it. The user committed it. | Stands (D3). The status doc adds that the rationale's premise — that the 982 have no edges — was wrong (its erratum E16): "The decision is more correct than its original rationale." |
| A1-4 | Download **all 41 files** (`--all`) | At 877 MB the curated set is "pointless"; later steps need no network; the manifest becomes a complete record of the release. | The nine-file default set of the first run. | Assistant, turn 7. | Status doc lists "the pinned 41-file snapshot". |
| A1-5 | Read with `get_file()` and lazy scans, not `load_graph()` | `load_graph()` reads eagerly; a lazy scan can skip the JSON `properties` column. Argued first as protection against running out of memory, then (turn 7) as "hygiene, not a rescue". | `load_graph()`. | Assistant, turns 1 and 7. | — |
| A1-6 | The **census is the schema reference** for 2.0, not the upstream documentation | The documentation describes 1.0. | — | Assistant, turns 7, 17, 43. | How-to v2: `okg_census.json` and A2's `a2_integrity.json` are "the only schema references for 2.0". |
| A1-7 | Lock the environment: `uv pip freeze > requirements-data.lock`, committed | Pinning the library pins the code; it is half of "the complete pin". | — | Assistant, turn 5. | Status doc: versions "locked in `requirements-data.lock`". |
| A1-8 | Settings live in the repo (`scripts/okg_env.sh`, committed); `data/okg_cache/` stays ignored; `logs/` is created and git-ignored | "Pin the config in the repo, not in your shell." | — | Assistant, turns 1 and 3. | Status doc: `.gitignore` covers `logs/`. |
| A1-9 | The variant decision goes in its own file, `a1_decisions.json`, "where a re-run of the pin script won't clobber it"; later steps read `source_tables` from it instead of hardcoding file names | A decision that changes every downstream count is frozen once, "like the split". | Recording it inside the manifest (turn 1's wording). | Assistant, turn 31. | A3's decisions file reads `graph_variant` from this file (A3 record, App. A). |
| A1-10 | `a1_keycoverage.py` belongs to A6 and is not run in A1 | "Nothing in A1's DoD depends on it." | Running it straight away, as turn 29 had asked. | Assistant, turn 31, in answer to the user's question about what remained. | Never run; retired at A6 (status doc D28). |
| A1-11 | The temporal split is not pursued; headline split stays drug-cold / disease-cold | Every edge count in 2.0 equals 1.0's, so an anti-join of indications would "likely return zero". | Building a temporal holdout from 1.0 vs 2.0 — the assistant's own proposal at turns 7–17. | Assistant, turn 27. | Dropped at A7 (status doc D32). |
| A1-12 | The errata are a **separate file**; the how-to is left as it was | "The original is your reasoning trail, and overwriting it loses the record of what you believed going in." | Merging the corrections into the how-to. | Assistant, turn 39. | The errata were later merged into the how-to in a separate chat (status doc changelog; A3 chat, turn 82). |
| A1-13 | Report the checksum defect upstream (`mims-harvard/optimuskg`), attaching `okg_dispute_audit.json` | 27 of 41 published checksums wrong "is worth reporting, and you have the evidence". | — | Assistant, turns 23 and 25. Left to the user. | Not filed as of the end of A8 (status doc). |
| A1-14 | For the 27 disputed files, read `properties` from the checksum-verified **flat** tables wherever property values matter; use stratified files where they are verified | The audit's second test proves the right rows, not that every property value is current. | — | Assistant, turns 25 and 37. | A2 routed every label to the flat pair (status doc D5); "Prefer the stratified per-type files" is listed there as a superseded belief. |

### 7.2 Findings and recommendations handed to later steps

| for | what the chat said | turn | later status |
|---|---|---|---|
| A2 | Real columns are `id, label, properties` and `from, to, label, relation, undirected, properties`; the how-to's canonicalization code will fail with a `KeyError`; write A2 against the census. | 1, 17, 37 | A2 built on the real columns and kept `id` verbatim (status doc D4). |
| A2 | Provenance is in `properties.sources.direct` and `.indirect` — lists, not one value. | 1, 39 | Carried as `sources_direct` / `sources_indirect` in the canonical edges. |
| A2, A6 | Always name the columns when reading drug nodes — they carry `mol_file_base64` and `mol_image_base64` blobs (about 2.2 KB per drug). | 7 | — |
| A3 | Corrected CSV headers; the how-to's constraint on `(:Node).id_curie` matches nothing; run the importer inside the container on a stopped database; add a Parquet-to-CSV step. | 39 | See the A3 conversation record. |
| A4 | Broad targets are HGNC symbols; bridge to the graph's Ensembl genes through `properties.symbol`. | 39 | Done at A4: 99.68% of `GEN` nodes carry `symbol`; 16,015 drug→target edges. |
| A4 | The graph already carries approval status; treat Broad's "Launched" as a cross-check. | 39 | Measured at A4: 345 of 1,700 disagree. |
| A4 | Exclude the 982 drugs by an anti-join on `edges.parquet` `from`/`to`; check whether they are isolated or sit in small drug–drug components. | 35, 39 | Status doc E16: they have edges (degree 1–63) and that anti-join "excludes nobody"; the exclusion list is `a3_lcc_excluded.parquet`. |
| A5 | Possible circularity: the graph's `DRG-DIS` edges and repoDB both derive from DrugCentral; measure the overlap. | 37, 39 | Measured at A5: 3,752 of 3,969 evaluable positives (94.5%) are already an indication edge. |
| A6 | Drug key is InChIKey (`properties.inchi_key`); repoDB's DrugBank IDs reach it through UniChem; an untested shortcut through DrugCentral `struct_id`. | 1, 27, 29, 39 | Broad joins by InChIKey (63.8% of Launched compounds). repoDB joins by DrugBank IDs found inside `properties.source_ids` (80.0%) — status doc D10, E15. The `struct_id` shortcut is "dead" (E9). |
| A6 | Disease key is `properties.umls_cui`, not MONDO; no OxO mapping needed "if the coverage is there". | 29, 39 | `umls_cui` only (D9, D10, D27); reach 717 of 1,462 repoDB concepts (49.0%). |
| A6 | InChIKeys may collide across nodes; the first-14-characters fallback needs a collision check. | 29, 39 | 75 same-key groups; no first-14 desalting (D23, D26). |
| A7 | The leakage surface is 7 label/relation pairs, 79,949 edges; removing only `DRG-DIS/INDICATION` leaves 22,348 behind. | 1, 37, 39 | All seven pairs removed (D29); `DRG-DIS` is leakage in its entirety (E3). |
| A7 | Decide `CONTRAINDICATION` explicitly; recommended removing it for held-out pairs only. | 39 | Removed in full for both labels (D29). |
| A7 | Exclude the 10,997 OBA nodes from the candidate diseases; review PATO, MP, OBI. | 29, 37, 39 | OBA excluded by `NOT id STARTS WITH 'OBA'` (D33); about 11 other attribute nodes remain, recorded. |
| A7 | The frozen bundle's `MANIFEST.json` must carry `dataset_version` and `graph_variant`; key on graph disease IDs, not MONDO. | 39 | Done; the holdout is keyed on node IDs (D30). |
| A8 | Join on `from, to, relation`; decide once how to treat undirected labels ("12 of the 27"). | 39 | 13 labels are undirected (E1); the join is on `endpoint_key`; one orientation on disk (D-A8-2). |
| how-to A0 | Heap and page-cache do not govern the offline bulk import. | 39 | Confirmed at A3: the import peaked at 549 MiB. |
| all | `DRG-GEN` is sparse: 20,694 edges across 16,766 drugs — "deserves a reality check". | 39 | — |

---

## 8. Problems and corrections

### 8.1 Failures hit while running (in order)

| # | turn | symptom | cause | fix |
|---|---|---|---|---|
| F1 | 8 | `!! MD5 mismatch — corrupt/truncated download` at `nodes/gene.parquet`; the run stops after four files | As established by turn 25: in release 2.0 Dataverse publishes a wrong MD5 for every file whose content is unchanged since 1.0. | Script patched (turn 9); the full run uses `--all --allow-checksum-dispute` (turns 17, 22); all disputes adjudicated by `a1_audit_disputes.py` (turns 23–25). |
| F2 | 18 | `a1_pin_okg.py: error: unrecognized arguments: --allow-checksum-dispute` | The box still had the first version. The patched script had been re-presented under the same file name and the user had downloaded it once, before the patch. | Both patched scripts re-issued as `a1_pin_okg_v2.py` and `a1_census_okg_v2.py`, copied onto the real names, confirmed with `--help` and reference MD5s (turn 21, App. D5). |
| F3 | 26 | The census printout scrolls off the terminal | Scrollback limit, not truncation; the output was also in `logs/a1_census.log`. | `less` on the log, `jq` on the JSON (App. D6). |

Gaps in the instructions that were caught before they failed: turn 1 piped output into `logs/`
without creating the folder (fixed at turn 3); turn 1 wrote `cd ~/ReTraceRx` where the directory is
`~/retracerx` (the replies use the right name from turn 9).

### 8.2 The checksum investigation, step by step

| turn | belief at that point | test | result |
|---|---|---|---|
| 9 | Same size, different hash: either corruption in transit, a stale checksum in Dataverse's metadata, or the script comparing the wrong field. | Fetch the metadata; download twice; open the file (App. D2). | Checksum type is `MD5`; both downloads give `bdd6b20c…`; metadata says `e19d8d38…`; the file opens with 61,306 rows. |
| 11 | "Your bytes are correct; Dataverse's metadata is stale." The file was *replaced* in 2.0 (`id` ≠ `rootDataFileId`), so the MD5 was probably carried over from the predecessor. | Hash the predecessor's bytes; list which files were replaced (App. D3). | The predecessor's bytes hash to `bdd6b20c…` — the same as the user's file, not the metadata value. |
| 13 | Reversed: Dataverse is probably serving the **1.0 bytes** under the 2.0 ID, and the metadata hash is the right one — "your bytes are the wrong file". Supported by 61,306 being the published 1.0 gene count. The dispute flag "is the wrong tool… Don't run it." | (1) Does a verified file differ from its predecessor? (2) Are there more than 61,306 genes in the verified LCC table? (3) Does the `versions/1.0` endpoint work? (App. D4) | (1) Yes — replacement works in general. (2) Exactly 61,306 — inconclusive: "the test could only fire in one direction, and it didn't fire". (3) HTTP 200. |
| 15 | The question narrows to: did the gene table change between 1.0 and 2.0? | `a1_diag_gene.py`: compare the GEN rows of the 1.0 and 2.0 LCC node tables, both MD5-verified first. | Same 61,306 ids, same `properties`, every row. |
| 17 | Verdict: genes did not change, so a 2.0 file identical to its predecessor is correct; the 2.0 metadata MD5 is the error. The dispute flag "is now the right tool". Expectation: if `nodes/gene.parquet` is the only disputed file, it is an isolated metadata error. | The full run with `--all --allow-checksum-dispute`. | 27 of 41 files disputed (turn 22). |
| 23 | Hypothesis: the 27 are exactly the files whose content is unchanged since 1.0. "27 files is too many to accept one on." | `a1_audit_disputes.py`: test 1, provenance; test 2, content against the verified flat tables. | "Perfect partition": 14 of 14 verified files changed; 0 of 27 disputed files changed; all 27 match the flat tables (turn 25). |
| 25 | Closing caveat: test 2 compares keys, not `properties`, so the script's own verdict line "overstates what it measured". | — | Mitigation: every critical-path file is verified outright; genes were compared on `properties` directly; for the rest read `properties` from the flat tables (A1-14). |

### 8.3 Statements the chat itself corrected

| turns | earlier statement | correction |
|---|---|---|
| 1 → 7 | Reading the full edge table eagerly on a 32 GiB machine "is a coin flip". | "That was wrong." The whole release is 877 MB; lazy scanning is "hygiene, not a rescue". |
| 1 → 7 | The census script compared counts with the published totals. | Those totals describe 1.0; script rewritten to measure, not assert. |
| 1 → 27, 29 | Drug nodes "are DrugBank IDs (`DB00001`)… close to a free join"; disease nodes "are MONDO". | Drugs are 92% ChEMBL; diseases are split across EFO, MONDO and OBA. The census's `id_examples` "was worse than useless" — it sampled one row per label. |
| 1 → 33 | Docs and PyPI "disagree on relation-type count (27 vs 26)". | Both count labels; there are 27 labels and 36 distinct relations. |
| 7 → 33 | LCC and full "differ by 0.1 MB… The LCC is essentially the whole graph"; "<0.1%" (turn 31 draft). | The LCC drops 0.61% of nodes — "off by 6x"; file sizes are dominated by embedded blobs and are a poor proxy for row counts. |
| 7, 11, 13, 15, 17 → 27 | The 1.0/2.0 temporal split is "the strongest split in your Phase A design and it just became the cheapest"; `edges/drug_disease.parquet` "genuinely changed". | "The temporal split is probably dead, and I oversold it three times." The change is in `properties`, not in which pairs exist. |
| 8 → 9 | The script's message: "corrupt/truncated download". | "That's my bug, it prejudged the cause" — the size had matched; and it had not printed the two hashes. |
| 9 → 13 → 17 | `--allow-checksum-dispute` offered. | Turn 13: "the wrong tool and I was wrong to offer it here". Turn 17: "now the right tool", on the evidence of the gene comparison. |
| 11 → 13 | "Your bytes are correct; Dataverse's metadata is stale" (checksum carried over from the predecessor). | "Hypothesis dead" — then that reversal was itself overturned at turn 17 (§8.2). |
| 11 → 13 | The audit printed `REPLACED` for all 41 files. | `rootDataFileId = -1` means no predecessor: 40 of 41 were replaced. "My `root != d["id"]` test was too naive." |
| 13 → 15 | "GEN in LCC > 61,306 → conclusive." | "The second test was badly designed": equal counts prove nothing either way. |
| 17 → 23 | The dispute is a single-file matter (first `KNOWN_ISSUES.md`). | 27 of 41: "this isn't an isolated metadata bug". |
| 19 → 21 | `grep -c allow_checksum_dispute` returns 3 on the patched script, `REFERENCE_V1` "4+". | It returns 1 (the flag itself is hyphenated) and 7. "Nonzero = patched, 0 = old." |
| 23 → 25 | The audit's verdict line says "the content is correct". | It compared keys only. |
| 29 → 31 | `a1_keycoverage.py` presented as the next thing to run. | "Misnamed — it's an A6 gate, not an A1 step." |

### 8.4 Small operational confusions

| turn | what happened | explanation given |
|---|---|---|
| 4 | The user asked whether the right version of the library needed installing, after seeing `0.1.0`. | The library is right. Two separate things are pinned: the code (`optimuskg==1.0.0`) and the data (`dataset_version` + SHA-256). |
| 8 | The `!!` error line appears above the header lines in the paste. | The error stream is unbuffered and the normal output is buffered when piped through `tee`; the failure is at `gene.parquet`. |
| 16 | The user's paste repeats the turn-14 output before the new output. | — |
| 20 | "A single version of a1_pin_okg…, two versions of a1_census_okg… (_2 suffix)". | The browser adds a suffix only when a second file of the same name is downloaded. `a1_census_okg_2.py` was the patched one. |
| 36–37 | The rewritten `KNOWN_ISSUES.md` downloads under the same name as the first draft. | "The `_2` is the one you want"; tell them apart with `grep -c "982" KNOWN_ISSUES*.md`. |

### 8.5 The documenter's observations **[I]**

From reading the transcript. Nothing here was run.

| where | observation |
|---|---|
| `a1_pin_okg.py`, drift check | As written in the chat, the drift check compares **only `dataset_version`** with the existing manifest. Nothing compares a newly computed SHA-256 with the one already recorded. A same-version change of bytes would show only through the published-checksum comparison. |
| `a1_pin_okg.py`, manifest writing | Each successful run **rewrites the manifest with only the files requested in that run**, including a `--verify` run. After the 41-file pin, a run without `--all` would leave a manifest of nine files. |
| `a1_pin_okg.py`, re-running | Without `--allow-checksum-dispute` any run that includes a disputed file stops with exit 8 — the default file set includes `nodes/gene.parquet`. With the flag, each of the 27 disputed files is downloaded once more (`force=True`) to test that the download is repeatable. |
| `a1_pin_okg.py`, summary | "14 checksum-verified" is computed as files *without a recorded dispute*. |
| Turn 22 paste | The disputed files show only their `sha256` line; the mismatch messages go to the error stream and are not in the pasted tail. |
| `a1_audit_disputes.py` | Contains one computed-but-unused expression before its "cross-check" line; it does not affect the output. The cross-check compares the 1.0 and 2.0 *metadata* MD5s of the verified files. |
| Turn 1 vs turns 27, 37 | Turn 1 says "`DRG-PHE` carries `INDICATION` and `OFF_LABEL_USE` (13,758)". 13,758 is the whole `DRG-PHE` label (turn 27); its three leakage relations sum to 9,507 (turn 37). |
| `HOWTO_ERRATA.md` | The A2 section lists five indication pairs to remove; the A7 section lists seven (adding the two `CONTRAINDICATION` pairs) and asks for an explicit decision. Both are in the same file. |
| `HOWTO_ERRATA.md`, `KNOWN_ISSUES.md` | Several items tagged [V] name property fields — `inchi_key`, `canonical_smiles`, `umls_cui`, `concept_ids`, `symbol`, `is_approved`, `struct_id`, `source_ids`, `structure_id`, `drug_disease_id`. No output stored in this chat lists the fields of `properties`; the script written to do that (`a1_keycoverage.py`) was not run; and at turn 29 the assistant itself said the documentation's property lists "describe 1.0 and can't be trusted either". Their source in this chat is the upstream documentation read at turn 1, or the census printout that is not stored. |
| `KNOWN_ISSUES.md` §1 | Ends "Filed upstream: see `docs/UPSTREAM_ISSUE.md`", while turn 41 says the issue is "not yet filed". |
| Commit commands | `logs/` is git-ignored at turn 3, yet the commit commands at turns 25, 31, 35 and 37 include `logs/` in `git add`. The closing list at turn 41 omits it. Which command the user ran is not shown. |
| `a1_decisions.json` | The turn-31 draft says the LCC drops "<0.1% of the graph"; the turn-35 version carries the measured 0.612% / 0.005% and the per-label breakdown. Both say `"decided_on": "2026-07-15"`. |
| Turn 33 | "At least 81 separate components" outside the LCC is a lower bound from counts (1,167 nodes, 1,086 edges); "a large share… are isolated nodes with no edges at all" is an inference, not a measurement. See §12.3 R1–R3. |
| Turns 18–21 | Which census script was on the box at turn 18 is not shown; the user held both versions on the laptop. That the final one ran is known only from the keys in the turn-32 output. |

### 8.6 Errata numbering

This chat numbered nothing. Its corrections to the how-to are the 55 items of `HOWTO_ERRATA.md`
(§5.2). The project's E-numbers start at A2; two of them restate findings first made here — E2
(36 relations, not 26) and E5 (about 30% of `DIS` are not diseases) — per the status doc.

---

## 9. Open and deferred items at the end of the chat

| item | state at end of chat | later status |
|---|---|---|
| Commit | Done — "changes committed and pushed to remote branch" (turn 42). Branch name not stated. | — |
| `UPSTREAM_ISSUE.md` | Drafted, not filed (turn 41). | Still "drafted, not filed" at the end of A8. |
| `a1_keycoverage.py` | Written, not run; assigned to A6. | Never run; retired (D28). |
| Temporal split | Expected to be dead; the confirming anti-join (App. D7) was given but no output of it appears. | Dropped (D32). Whether the anti-join was ever run is **[U]**. |
| The 982 drugs outside the LCC | "Whether those 982 drugs are truly isolated or sit in small drug–drug components" left as a note for A4. | Measured at A3: none is isolated; 430 components; degrees 1–63 (E16). |
| Property-level check of the 27 disputed files | Not done (keys only), except genes. | A2 reads every label from the verified flat pair (D5), so the disputed files do not feed the canonical output. |
| A2 | Next: canonicalize against `['id', 'label', 'properties']`, provenance from `properties.sources.direct`. | Done. |
| Applying the errata to the how-to | Kept separate by choice. | Merged later, in a separate chat. |
| Gold-set circularity | Flagged for A5/A7. | Measured at A5 (94.5%). |
| OBA and other non-disease `DIS` nodes | To be excluded at A7 step 5. | Done (D33). |
| `CONTRAINDICATION` edges | Decision requested of A7. | D29. |
| Request for a `set_version()` option upstream | Part of the unfiled issue. | — |

---

## 10. Re-run recipe — A1 on a fresh machine

The corrected path: the commands are the chat's, in the order that works, with the failures of §8.1
already avoided. Expected results are from §6.

### 10.1 What must exist before A1

- The A0 environment: the box, the repo clone, `.venv-data` with `optimuskg==1.0.0` and
  `polars`, `uv` on PATH (A0 record, §10).
- In the repo — the commit reported at turn 42 covered `scripts/`, `docs/`, `data/manifest/` and
  the lock file, going by the command at turn 41: `scripts/okg_env.sh`, the `scripts/a1_*.py`
  scripts, `data/manifest/okg_manifest.json`, `okg_census.json`, `okg_dispute_audit.json`,
  `a1_decisions.json`, and `requirements-data.lock`.
- About 1.1 GB free disk for the release (the script wants 1.3× the download size), plus 164 MB if
  the optional gene comparison is run. Neo4j is **not** needed: "Don't start Neo4j yet — A1
  doesn't touch it."

Because the manifest is committed, a fresh clone starts **with** a pin: the script will compare
what Dataverse serves now against version 2.0 and stop with exit 3 if it has moved (§10.6).

### 10.2 Steps

**Step 0 — session start** (turn 1; directory name corrected to the real one)

```bash
cd ~/retracerx                       # repo root — everything runs from here
export PATH="$HOME/.local/bin:$PATH"
source .venv-data/bin/activate
python -c "import optimuskg, polars; print(optimuskg.__version__, polars.__version__)"
df -h /                              # A1 downloads into data/okg_cache
tmux new -s a1                       # the download outlives an SSH drop
```

Expected: `0.1.0 1.42.1`. The `0.1.0` is the client's stale version string, not a fault (§6.1).

**Step 1 — folders and settings** (turns 1, 3)

```bash
mkdir -p scripts data/manifest logs
grep -qxF 'logs/' .gitignore || echo 'logs/' >> .gitignore
source scripts/okg_env.sh
```

**Step 2 — look before downloading** (turn 1)

```bash
python scripts/a1_pin_okg.py --list
```

Expected (App. C1): `Version: 2.0  (state=RELEASED, released=2026-05-06T21:18:30Z)`, 41 files,
`877.3MB  TOTAL`. Nothing is downloaded.

**Step 3 — download, verify, write the manifest** (turns 17, 21)

```bash
python scripts/a1_pin_okg.py --help | grep allow-checksum   # must print something
python scripts/a1_pin_okg.py --all --allow-checksum-dispute 2>&1 | tee logs/a1_pin.log
```

Expected (App. C8): `Pinned: doi:10.7910/DVN/IYNGEV @ version 2.0 (41 files, 14 checksum-verified)`
followed by `!! 27 file(s) carry a recorded checksum dispute:` and the 27 names. The SHA-256
prefixes in §6.4 should match the new manifest. When a manifest is already present and the version
is unchanged, the script first prints `Manifest agrees with remote (version 2.0).` (script text).

**Step 4 — adjudicate the disputes** (turn 23)

```bash
python scripts/a1_audit_disputes.py 2>&1 | tee logs/a1_audit.log
```

Expected (turn 25): all 27 disputed files identical to their 1.0 predecessors; all 27 match the
verified flat tables; a benign verdict; `data/manifest/okg_dispute_audit.json` written. The script
needs the network for metadata only.

Optional — the gene comparison behind the first verdict (turn 15); downloads the 163.9 MB 1.0 LCC
node table into `data/okg_cache/_diag_v1/`:

```bash
python scripts/a1_diag_gene.py 2>&1 | tee logs/a1_diag_gene.log
```

Expected: App. C6.

**Step 5 — census** (turns 7, 31)

```bash
python scripts/a1_census_okg.py 2>&1 | tee logs/a1_census.log
jq '{variants, lcc_delta, drift_vs_reference, census_variant,
     n_edge_labels, n_relations, leakage_total_edges}' \
   data/manifest/okg_census.json
```

Expected: App. C10 — 190,531 / 21,813,816 full; 189,364 / 21,812,730 LCC; drift 0 / 0; 27 labels;
36 relations; leakage 79,949. The full printout is long; read it with `less logs/a1_census.log`.

**Step 6 — the variant decision** (turns 33, 35)

Run the breakdown of App. D10. Expected: `DRG 982 · PHE 164 · DIS 15 · EXP 6`.
`data/manifest/a1_decisions.json` (App. A1) is hand-written and already in the repo; no script
regenerates it. It is only to be rewritten if the breakdown differs.

**Step 7 — lock and commit** (turns 5, 41)

```bash
uv pip freeze > requirements-data.lock
git add scripts/ docs/ data/manifest/ requirements-data.lock
git commit -m "A1: pin OptimusKG 2.0 (doi:10.7910/DVN/IYNGEV) + manifest, census, dispute audit, variant decision"
# push needs the PAT (Contents: Write)
```

### 10.3 Checkpoints at a glance

| after | check | expected |
|---|---|---|
| Step 2 | version, state, file count, total | 2.0 · RELEASED · 41 · 877.3 MB |
| Step 3 | closing line | 41 files, 14 checksum-verified, 27 disputes |
| Step 4 | partition | 27 of 27 unchanged since 1.0; 27 of 27 match the flat tables |
| Step 5 | totals | 190,531 nodes · 21,813,816 edges · 27 labels · 36 relations · leakage 79,949 |
| Step 5 | LCC difference | 1,167 nodes · 1,086 edges |
| Step 6 | dropped by label | DRG 982 · PHE 164 · DIS 15 · EXP 6 |

### 10.4 If the pin script stops

| exit | meaning | what the chat says to do |
|---|---|---|
| 2 | The latest version is a draft, not released | Do not build on it. |
| 3 | The manifest pins another version than Dataverse now serves | "Do not delete the manifest to clear that error. It means the upstream graph moved and all of Phase A needs re-baselining." |
| 4 | A requested file is not in the release | Run `--list` to see the real paths. |
| 5 | Too little free disk | Grow the volume. |
| 7 | A file is still short after one retry | Truncated download; try again. |
| 8 | Checksum mismatch | If the retry was byte-identical: check that the file opens, then re-run with `--allow-checksum-dispute`. If two downloads differ: the connection is unreliable; retry. |

### 10.5 Traps already handled — do not re-solve

- `optimuskg.__version__` printing `0.1.0` is expected.
- A size-correct file with a wrong MD5 is not a truncated download. The 27 disputes are known and
  adjudicated; they are not corruption.
- `rootDataFileId = -1` means the file has no predecessor.
- A matching row count is not evidence that a file is current (61,306 genes in both releases).
- Check which version of a script is on the box before trusting a flag (`--help`, or the reference
  MD5s in §5.1).
- The upstream documentation describes release 1.0.
- File sizes do not predict row counts here.

### 10.6 Later-status notes and what could differ on a fresh machine

From later project documents (labelled), and the documenter's reading of the scripts **[I]**:

- **Run command.** How-to v2's re-run appendix gives `python scripts/a1_pin_okg.py` with no
  options. **[I]** As the script stood at the end of this chat, that form stops with exit 8 at
  `nodes/gene.parquet`, and a completed run without `--all` would shrink the manifest to nine
  files (§8.5). The command that produced the pinned manifest is the one in Step 3.
- **If Dataverse has moved past 2.0**, Step 2 shows it and Step 3 stops with exit 3. The client
  cannot fetch an older version. **[I]** The chat showed that the Dataverse API serves a named
  version (`…/versions/1.0` returned HTTP 200) and that older files download by datafile ID; the
  committed manifest holds each file's 2.0 datafile ID and SHA-256, so a version-targeted download
  is possible, but no script for it exists (§11 H1).
- **If Dataverse corrects its checksums**, fewer than 27 disputes will be reported. **[I]** The
  SHA-256 values should still equal the committed ones; A2 reads `okg_dispute_audit.json`
  (status doc, failure A2-1), so its behaviour with an empty dispute list would need checking.
- **Comparing with the committed files [I].** After a re-run, the manifest should differ from the
  committed one only in `resolved_at_utc`. In the census, rows with equal counts may change order
  and `id_examples` may sample different rows.
- **File shapes are relied on later.** A2 failed once by guessing that the manifest's `files` was a
  list (it is an object keyed by path), and A3 by assuming top-level census totals (they are under
  `variants.<variant>`) — status doc failures A2-1 and A3-2. The LCC files are spelled
  `largest_connected_component_*`, not `lcc_*` (A3-6).
- **Environment.** An Elastic IP was allocated later, so the "update `HostName`" step of the
  chat's A1.0 no longer applies. From A2 on the session preamble adds
  `export PYTHONPATH="$PWD/scripts"` (status doc §2). **[I]** The A0 install is unpinned; on a new
  machine the committed `requirements-data.lock` is what reproduces the versions used here.
- **`a1_keycoverage.py`** is retired; do not run it (D28).
- **Wording.** "Edgeless", "isolated" and "no edges" in `KNOWN_ISSUES.md` §4, the errata and the
  turn-41 list are superseded by E16; the decision itself stands.

### 10.7 Time and resources

Not measured in the chat **[U]**. Known sizes: 877.3 MB for the release, 163.9 MB for the optional
1.0 LCC node table; 129.2 GB was free on the original run.

---

## 11. Enhancement hooks

| # | hook | origin | notes |
|---|---|---|---|
| H1 | **Fetch a named release** (`--version 2.0`) through `…/versions/{v}` and datafile IDs, so a re-run survives upstream moving on | Turns 7, 13–15, 25 | The endpoint works; `a1_diag_gene.py` already contains a verified fetch by datafile ID. Also the route to a real temporal split if a later release adds edges. |
| H2 | **Compare per-file SHA-256 against the committed manifest** on every run | **[I]** §8.5 | The drift check is on the version only. |
| H3 | **Protect the manifest from partial runs** (merge, or refuse to overwrite a larger manifest) | **[I]** §8.5 | — |
| H4 | **File the upstream issue**, including the `set_version()` request and the two client notes | Turns 23, 25 | Still unfiled at the end of Phase A. |
| H5 | **Confirm the temporal split is empty** with the anti-join of App. D7, and record the count | Turn 27 | The chat inferred it from equal counts; no output of the check is in this chat. |
| H6 | **Property-level verification of the 27 disputed files** | Turn 25 | The audit compares keys only. |
| H7 | **Replace `id_examples` in the census with the prefix histogram** | Turn 27: "the histogram my `id_examples` should have been" | The census script was not updated; the histogram exists only as App. D8 and C9. |
| H8 | **Record the `properties` field inventory** at pin time | Turn 29 (`a1_keycoverage.py` "introspects the struct rather than trusting the docs") | Never run here; later status: A2's `a2_source_policy.json` holds a `property_fields` inventory. |
| H9 | **Non-disease `DIS` nodes** — OBA (10,997) and the PATO / MP / OBI tail | Turns 29, 37 | Later excluded at inference; a candidate for an explicit node-type split. |
| H10 | **The 982 drugs outside the LCC** — what they are and whether they can be connected | Turn 35 | Later status: the 226-node component is an RxNorm/MedDRA adverse-reaction island (E17). |
| H11 | **Contraindication edges** as leakage or as signal | Turn 39 | Later status: removed in full; "contraindication-as-a-factor deferred to an ablation" (D29). |
| H12 | **Gold-set independence**: positives that are not already graph edges | Turns 37, 39 | Later status: only about 217 evaluable positives are graph-independent. |
| H13 | **Sparse `DRG-GEN`**: 20,694 mechanism edges for 16,766 drugs | Turn 39 | Broad's drug→target list "matters more than the doc lets on". |
| H14 | **Client-side fixes**: integrity check in `get_file()`, correct `__version__` | Turns 1, 25 | Upstream. |
| H15 | **Install from the lock file** in A0 | **[I]** | A0 installs unpinned. |
| H16 | **Decide whether run logs are versioned** | **[I]** §8.5 | `logs/` is ignored but appears in the commit commands. |
| H17 | **Blob columns on drug nodes** (`mol_file_base64`, `mol_image_base64`) | Turn 7 | Always select columns; possible candidates for display in a demo. |

---

## 12. Gaps and reconciliation

### 12.1 Coverage ledger

| check | result |
|---|---|
| Turns in the chat / turns read | 44 / 44 (0–43; the last page carried no continuation token) |
| User messages / rows in §3.2 | 22 / 22 — one stored empty (turn 24), one whose paste is not stored (turn 26) |
| Exchanges / rows in §4 | 22 / 22 |
| Scripts and config files written / listed in §5.1 | 7 / 7 (six Python scripts, one environment file) |
| Decision files / in App. A | 1 file, 2 versions / 2 |
| Documents written / mapped in §5.2 | 3 (one written twice) / 3 |
| Terminal outputs stored / in App. C | 11 / 11 (turns 6, 8, 10, 12, 14, 16, 18, 22, 28, 32, 34); turn 2's single line is in §3.2 |
| One-off command blocks / in App. D | 10 / 10 |
| Chat-only texts / in App. E | 3 / 3 (turns 0, 41, 43) |

### 12.2 Not recoverable from the transcript **[U]**

- The how-to as uploaded (v1, before this chat's errata were merged), apart from quoted fragments.
- The user's turn-24 message (the output of `a1_audit_disputes.py`).
- The census printout supplied at turn 26: the full label × relation table, the directionality
  table, the 57 pair counts.
- What the assistant's look-ups at turn 1 returned (PyPI, Dataverse, the upstream docs, the package
  source).
- The contents of the generated files on disk (`okg_manifest.json`, `okg_census.json`,
  `okg_dispute_audit.json`, `requirements-data.lock`) — they are in the repository.
- Whether the optional and proposed checks were run: the dist-version check (App. D1), the
  temporal anti-join (App. D7).
- Which `git add` form was used, which branch was pushed, and whether `UPSTREAM_ISSUE.md` and
  `HOWTO_ERRATA.md` were in that commit (turn 41 lists both under `docs/`).
- Run times.

### 12.3 Reconciliation against the project documents

Compared with `RETRACERX_PHASE_A_STATUS_COMPLETED.md`, `ReTraceRx_PhaseA_Data_Foundations_HowTo(1).md`
(the how-to with this chat's errata merged) and how-to v2.

**Agree:** release 2.0, DOI, publication date, 41 files / 877 MB; decisions D1–D3; 190,531 nodes /
21,813,816 edges; LCC 189,364 / 21,812,730; 10 node labels with the same counts; 27 edge labels;
36 relations; leakage 7 pairs / 79,949; `DRG-DIS` total 70,380; LCC-excluded 1,167 = DRG 982 ·
PHE 164 · DIS 15 · EXP 6 with 1,086 edges; drug prefixes; the script and document lists; the
unfiled upstream issue; `logs/` in `.gitignore`.

**Differences** (flagged, not applied):

| # | item | this chat | project docs |
|---|---|---|---|
| R1 | The 982 drugs | "No edges", "edgeless", "isolated" (turns 33, 35 and 41; `KNOWN_ISSUES.md` §4; errata A4 and A7). `a1_decisions.json` itself does not use those words. | E16: zero nodes of any label have degree 0; the 982 have degree 1–63; an anti-join on `edges.parquet` "excludes nobody". |
| R2 | Components outside the LCC | "At least 81" (turn 33, a lower bound) | 430 measured at A3; the status doc's failure log records an "~81 components" estimate as corrected by measurement (A3-7). |
| R3 | The 164 MedDRA phenotypes | "Almost certainly… sit isolated" (turn 35) | E17: they form one 226-node component with 62 RxNorm drugs and 574 adverse-reaction edges. |
| R4 | Undirected edge labels | "12 of the 27" (errata, A8) | E1: 13 — the missed one is `DIS-PHE`; failure A2-5 traces a failed A2 gate to "12 copied from A1 prose". |
| R5 | Stratified vs flat files | Prefer stratified files (typed `properties`) where verified | A2 routes all labels to the flat pair (D5); listed as a superseded belief. |
| R6 | repoDB drug join | Through InChIKey (UniChem), or a `struct_id` shortcut | DrugBank IDs inside `properties.source_ids` (D10, E15); repoDB ships no `struct_id` (E9). |
| R7 | Disease coverage | `umls_cui` join works "if the coverage is there" | 717 of 1,462 (49.0%) — bounded by the graph, not by the mapping. |
| R8 | Temporal split | Inferred dead from equal counts; the anti-join was proposed, with no output in this chat | D32 states that the temporal anti-join "returns zero" and cites "A1 recon". **[I]** This chat does not show the anti-join being run. |
| R9 | Manifest shape | `files` is an object keyed by relative path (script text) | The merged how-to's comment shows `"files": [{"name", "sha256", "bytes"}...]` — a list with other field names. The status doc's failure A2-1 confirms the object form. |
| R10 | What the pin script checks | Version only (§8.5) **[I]** | The merged how-to says it "exits non-zero if the resolved version or any sha256 differs from the pinned manifest". |
| R11 | Re-run command | `--all --allow-checksum-dispute` | How-to v2 appendix: no options (§10.6). |
| R12 | Errata and the how-to | Kept as a separate file by choice (turn 39) | Status changelog for A1: "Errata merged into how-to v1" — done in a later, separate chat. |
| R13 | `DIS` prefixes | Eleven prefixes including `DOID 6`; `Orphanet` in mixed case | The status doc's list omits `DOID 6` (its ten entries sum to 36,339, not 36,345) and writes `ORPHANET`. **[I]** The capitals may come from A2's derived prefix column. |
| R14 | Upstream issue | `KNOWN_ISSUES.md` §1: "Filed upstream" | Status doc: "drafted, not filed" — consistent with turn 41, not with that line. |
| R15 | Public address | "Changes on every stop/start" (opening message, errata A0) | Elastic IP allocated later. |

### 12.4 How this record was checked

- All 44 turns were read; the message list and the turn log were checked row by row against the
  turn numbers.
- Arithmetic was re-computed: node counts by label, prefix counts per label, the leakage pairs,
  the LCC differences and rates, and the remainder of the edge total (§6.6–§6.8).
- Row counts in Part 3 were checked: 41 files in App. C1, 41 rows in App. C4, 27 disputed files in
  App. C8, 24 rows in App. C9.
- The errata items were counted by tag (§5.2).
- Nothing was run against the data, and the scripts were not rebuilt or executed: under the rules
  they are not reprinted, and §8.5 is a reading of their text in the transcript.
