# ReTraceRx — Conversation record: A2 (canonicalize the graph; pin Broad and repoDB; freeze the join keys) — Part 2 of 5: deliverables, measured results, decisions

Continues `RETRACERX_CHATDOC_A2_Canonicalize_1_RECORD.md` (§0–§4). The rules this record follows,
the evidence tags and the jargon are set out at the top and in §0 of Part 1. In brief:
**[V]** = visible in the chat transcript · **[I]** = the documenter's own inference or observation ·
**[U]** = not recoverable from the transcript. *App. A, D, E* are in Part 4; *App. C* is in Part 5.

This part is the chat as it stood. Information from later project documents appears only where it
is headed "later status", and in §12.3 (Part 3).

The decisions are **§7**, at the end of this part.

---

## 5. Deliverables

### 5.1 Scripts and data files

The scripts are **not reprinted** in this record; the repository is their source. All are run from
the repo root with `PYTHONPATH` pointing at `scripts/` (the `a2_*` scripts import `a2_common`).

| file (repo path) | role | written | edited | ran on the box in its final form? |
|---|---|---|---|---|
| `scripts/a2_common.py` | Shared module, not run directly. Paths; the expected totals (`EXPECT`: release 2.0, 190,531 nodes, 21,813,816 edges, 10 / 27 / 36 labels and relations, undirected labels); readers for A1's files (`manifest_files()`, `dispute_status()`, `resolve_path()`); the census cross-check; the mapping from file names to label codes, checked against each file's own `label` column; ID-splitting helpers. | 1 | 1, 12, 32 | Yes — imported by every run **[V]**. The turn-32 state was in place by turn 47 **[I]**: the gate would warn if the constant disagreed with the census array, and App. C16 shows no such warning. |
| `scripts/a2_source_policy.py` | **Step 1.** Decides which file each label is read from (rank: checksum status, then per-type file, then typed `properties`, then rows), restricted to A1's `source_tables`; lists each label's property fields from a sample; writes `a2_source_policy.json` and `a2_decisions.json`. Options `--stratified-policy verified_only` (default) or `adjudicated_ok`, `--infer-rows` (edges, default 2,000), `--node-infer-rows` (default 250,000, i.e. whole labels). | 1 | 1, 12, 48 | Yes **[V]** (turn 49, App. C17). On the box the user's copy was named `a2_source_policy_2.py` at turn 17 (App. C7). |
| `scripts/a2_canon_nodes.py` | **Step 2.** Writes `canon_nodes.parquet`. Keeps `id` verbatim; derives `id_prefix`, `id_local`, `id_norm`; promotes `name`, `description`, `inchi_key`, `umls_cui`, `symbol`; builds `umls_cui_xrefs` and `xref_vocabs` from `properties.xrefs`; keeps the whole `properties` text as `properties_json`. Stops if the row count is not 190,531. Option `--dry-run`. | 1 | 1, 22, 44, 46, 52 | Yes **[V]** (turn 53, App. C18). |
| `scripts/a2_canon_edges.py` | **Step 3.** Writes one file per edge label. Keeps `from`, `to`, `label`, `relation`, `undirected`; adds `endpoint_key`; promotes `properties.sources` to `sources_direct` / `sources_indirect`; keeps `properties_json`. Stops if the total is not 21,813,816. Options `--only <LABEL>`, `--dry-run`. | 1 | 22 | Yes **[V]** (turns 25 and 27, App. C10, C11). |
| `scripts/a2_verify_canon.py` | **Step 4.** Gates G1–G8 (nine checks with G1b) and measurements M1–M5; writes `a2_integrity.json` and `a2_canon_manifest.json`; exit code 1 if any gate fails. | 1 | 32, 44 | Yes **[V]** (turn 47, App. C16). Run again at turns 49 and 53; those outputs are **[U]**. |
| `tests/a2_fixture.py` | Builds a synthetic snapshot (39 nodes, 82 edges, all 27 labels) plus imitation A1 files in a directory, to exercise the four steps: `python tests/a2_fixture.py /tmp/a2fix`. Written as `gen_fixture.py`, renamed at turn 2. | 1 | 12, 22, 32, 44, 46, 48, 52 | *sandbox* only; no box run appears in the chat. |
| `scripts/a2_diag_undirected.py` | Read-only. Compares the `undirected` flag per label between the flat edge table and the per-type edge files, flags labels that are mixed, and prints what the census recorded. Option `--json`. | 30 | 30 (before delivery) | Yes **[V]** (turn 31, App. C12). |
| `scripts/a2_diag_dis_keys.py` | Read-only. ID-prefix distribution of `DIS`; `umls_cui` coverage on the diseases touched by any `DRG-DIS` edge; a histogram of `xrefs` vocabularies on a sample of up to 400 of them; how many keyless ones carry `xrefs`. | 38 | — | Yes **[V]** (turn 41, App. C14). |
| `scripts/a5_key_probe.py` | Measures candidate keys; changes no table. Part 1: every `DRG` / `DIS` property field whose values look like an identifier, by shape (sample of 4,000 nodes, `--sample-rows`). Part 2: Broad ∩ OKG on InChIKey both ways, Launched compounds, salt forms, a PubChem route. Part 3: repoDB ∩ OKG — drugs by node ID and by `DB#####` anywhere in the properties; diseases by `umls_cui` and by the cross-reference CUIs. Writes `a5_key_probe.json`. Options `--broad-drug`, `--broad-sample`, `--repodb`. | 62 | 74, 78 | The turn-78 version ran, per the reply at turn 82; the output itself is **[U]** (turn 81 is empty in the stored chat). |
| `scripts/a4_broad_join.py` | Reads both Broad files and their `!` header lines; stops if the two `!File_date` values differ; aggregates the sample file to one row per compound; joins it to the drug file one-to-one and asserts the row count is unchanged; writes `data/canon/broad_compounds.parquet`. `inchi_key` is filled only when a compound has exactly one key. Options `--drug`, `--sample`. | 86 | — | **[U]** — no output of it appears in the chat. Both handovers list its output as produced. |
| `scripts/a6_dis_headroom.py` | Read-only. For repoDB's unmatched CUIs: (1) how many have a name that matches an OKG disease name or synonym — an upper bound on what any crosswalk could recover; (2) the ID namespace and `xrefs` vocabularies of drug-touched diseases with no CUI; (3) CUIs that map to more than one node, and nodes with more than one CUI. Writes `a6_dis_headroom.json`. Options `--repodb`, `--examples`. | 90 | 92 | Yes **[V]** (turn 93, App. C22). |
| `scripts/a6_freeze_keys.py` | Reads `a5_key_probe.json` and `a6_dis_headroom.json` (stops if either is missing) and writes `data/manifest/a6_keys.json`: the decision text of App. A1 with the measured numbers stamped in. Takes the repo root from the environment variable `RETRACERX_ROOT`, defaulting to the current directory. | 96 | — | **[U]** — no output of it appears in the chat. The second handover and `KNOWN_ISSUES.md` treat `a6_keys.json` as written. |

**Reference MD5.** The chat gave one fingerprint only: `70c139726f95f2c2928d6bd36a0ba8c4` for
`a2_common.py` as it stood at turn 16 (App. D4). The file was edited again at turn 32, so this does
**not** identify the final version.

**Never shipped**: `tests/patch_expect.py` (turn 1), a sandbox helper that swaps the expected totals
in a throw-away copy so the fixture can pass the count gates **[I]** (it is not among the files
staged at turn 2).

Files the scripts and commands **generate**:

| file | written by | contents (keys named in the chat) |
|---|---|---|
| `data/manifest/a2_source_policy.json` | `a2_source_policy.py` | Per label, under `nodes` and `edges`: `file`, `path`, `stratified`, `properties_repr`, `checksum`, `rows_in_file`, `columns`, `chosen_because`, `alternatives`, `property_fields` (field → type); `infer_rows_edges`, `infer_rows_nodes` |
| `data/manifest/a2_decisions.json` | `a2_source_policy.py` (rewritten on every run) | `generated_at`, `dataset_version`, `graph_variant`, `frozen`, five `decisions`, the SHA-256 of the policy file — text in App. A2 |
| `data/canon/canon_nodes.parquet` | `a2_canon_nodes.py` | 190,531 rows; schema below |
| `data/canon/canon_edges/<LABEL>.parquet` | `a2_canon_edges.py` | 27 files, 21,813,816 rows; schema below |
| `data/manifest/a2_integrity.json` | `a2_verify_canon.py` | Gate results, M1–M5 (`disease_join_keys` holds M5), `edges_by_label_relation` (a list of `label`, `relation`, count — read by App. D13) |
| `data/manifest/a2_canon_manifest.json` | `a2_verify_canon.py` | `dataset_version`, `graph_variant`, SHA-256 of every output file |
| `data/manifest/repodb_manifest.json` | the one-off in App. D10 | `source`, `url`, `download`, `license`, `fetched_utc`, `sha256`, `bytes`, `rows`, `columns`, `unique_drug_indication_pairs`, `unique_drugbank_ids`, `unique_ind_ids_umls_cui`, `status_counts`, `upstream_versions_per_release_notes`, `note`. Its content was never pasted **[U]**. |
| `data/manifest/broad_manifest.json` | the one-off in App. D12 | As pasted in App. C21 |
| `data/manifest/a5_key_probe.json` | `a5_key_probe.py` | Among others `canon_nodes`, `broad` (`launched_compounds`, `launched_in_okg`), `repodb` (`repodb_drugbank`, `repodb_hit_via_id`, `repodb_hit_via_props`) — the keys `a6_freeze_keys.py` reads |
| `data/canon/broad_compounds.parquet` | `a4_broad_join.py` | One row per compound: the drug file's columns plus `n_samples`, `inchikeys`, `smiles_list`, `broad_ids`, `pubchem_cids`, `vendors`, `deprecated_ids`, `n_inchikeys`, `targets` (the `target` text split on the pipe character), `inchi_key` |
| `data/manifest/a6_dis_headroom.json` | `a6_dis_headroom.py` | `repodb_cuis`, `reachable_today`, `unmatched`, `ceiling_name_alike`, `absent_from_graph`, `best_case_coverage`, `nocui_drug_touched`, `nocui_id_prefixes`, `vocabs_on_nocui_nodes`, `cuis_to_many_nodes`, `nodes_with_many_cuis`, `note` |
| `data/manifest/a6_keys.json` | `a6_freeze_keys.py` | App. A1 |

Downloaded by hand into `data/sources/` (§10.2): `repo-drug-annotation-20200324.txt`,
`repo-sample-annotation-20240610.txt`, `repodb_full.csv`.

**Canonical node table** (second handover, turn 98):

```text
id              str        VERBATIM. Never rewritten. A3's constraint keys on this.
label           str        GEN/DIS/DRG/BPO/PHE/ANA/MFN/CCO/PWY/EXP
id_prefix/local/norm       derived annotations (DOID_0050890 -> DOID:0050890)
name            str|null   promoted
description     str|null   promoted — ALWAYS NULL (errata E4)
inchi_key       str|null   promoted — Broad drug key
umls_cui        str|null   promoted — repoDB disease key
symbol          str|null   promoted — A4 Broad HGNC gene bridge
umls_cui_xrefs  list[str]  UMLS CUIs recovered from properties.xrefs (ALL of them)
xref_vocabs     list[str]  which vocabularies each node cross-references
properties_json str        the WHOLE blob, verbatim. Nothing dropped.
src_file/src_checksum      provenance of the source row
```

**Canonical edge table**:

```text
from, to         str       VERBATIM, stored orientation preserved
label, relation  str
undirected       bool
endpoint_key     str       unordered when undirected  <- A7 anti-joins on THIS
sources_direct   list[str] properties.sources.direct   (LIST — there is no provided_by)
sources_indirect list[str] properties.sources.indirect (LIST)
properties_json  str       the WHOLE blob, verbatim
src_file/src_checksum
```

Details from the script text **[V]**: the ID split uses the pattern
`^([A-Za-z][A-Za-z0-9.]*)[:_](.+)$` and upper-cases the prefix, so an ID with no `:` or `_` gets no
prefix; the `endpoint_key` separator is the character U+241F; output is Parquet with `zstd`
compression; `umls_cui_xrefs` is null (not an empty list) on a node with no `xrefs`.

What each edit changed:

| turn | file | change | why |
|---|---|---|---|
| 1 | `a2_common.py`, `a2_canon_nodes.py` | ID-splitting and type helpers moved from the node script into the shared module. | Both canon steps need them. |
| 1 | `a2_source_policy.py` | Field inventory done by decoding a sample column directly; `source_tables` matched by **exact relative path**, not file name; stops with diagnostics if nothing matches; the "non-verified source" warning states the real reason. | Found on the fixture before delivery: matching by file name "let an lcc/ file back in". |
| 12 | `a2_common.py` | `manifest_files()` reads `files` as an object keyed by relative path and stops if an entry has no `sha256`. `dispute_status()` derives one of `verified` / `disputed_adjudicated_benign` / `disputed_unadjudicated` from the audit's evidence (no dispute entry → verified; `identical_to_v1` true and `keys_match` not false → benign); **a missing audit file is now fatal**. `resolve_path()` trusts the manifest's `local_path`. | The first versions guessed A1's shapes (§8.1 A2-1). |
| 12 | `a2_source_policy.py` | Status looked up by relative path. | Same. |
| 22 | `a2_canon_edges.py` | `sources` is decoded at a fixed shape (two lists of text). The inventory now decides only whether the field is present; a non-list value stops the run. | §8.1 A2-2. |
| 22 | `a2_canon_nodes.py` | Promoted fields are decoded as text; the type is never taken from the sample. | "identical latent defect". |
| 32 | `a2_verify_canon.py` | New `census_directionality()`; G5 compares the **set** of undirected labels with the census array and names any extra or missing label; falls back to the constant only if the array is absent, and says so. | §8.1 A2-5. |
| 32 | `a2_common.py` | `EXPECT["undirected_labels"]` 12 → 13, with a comment on where the number comes from. | Same. |
| 44 | `a2_canon_nodes.py` | New columns `umls_cui_xrefs` (every `UMLS:` cross-reference, prefix removed) and `xref_vocabs` (sorted distinct vocabulary names). | A second route to a disease CUI, kept apart from the curated one. |
| 44 | `a2_verify_canon.py` | New measurement M5 (disease join keys: all `DIS` and drug-touched `DIS`; native, via `xrefs`, either; top vocabularies). Skips with a warning if the node table predates the new columns. | Same. |
| 46 | `a2_canon_nodes.py` | The shape of `xrefs` is measured per label from the inventory: text items (`VOCAB:LOCAL`) or objects with source and id fields. A label whose shape cannot be proven is **not promoted**, with a warning naming the label and the reason. | §8.1 A2-3. |
| 48 | `a2_source_policy.py` | Node labels are inventoried over `--node-infer-rows` (default 250,000 — every row); edges keep `--infer-rows` 2,000. Both sizes are recorded in the policy file. | §8.1 A2-4. |
| 52 | `a2_canon_nodes.py` | For cross-references written as URLs, `xref_vocabs` takes the vocabulary from the last path segment (`…/obo/DOID_0050890` → `DOID`), otherwise `URL`. `umls_cui_xrefs` is untouched: CUIs are deliberately not taken from URL paths. | §8.1 A2-6. |
| 74 | `a5_key_probe.py` | Salt-form check (compounds with more than one InChIKey); a PubChem route; the real Broad file layouts recorded in the header comment. | The pasted manifest showed a `pubchem_cid` column and 22,612 sample rows for 7,540 drugs. |
| 78 | `a5_key_probe.py` | Launched counted as distinct compounds, with a compound's sample keys aggregated first and any one of them reaching OKG counted; intersections on distinct keys, flagging keys shared by several nodes; the any-number shape renamed from `pubchem` to `numeric` ("shape only, no vocabulary implied"). | §8.1 A2-7, A2-8. |
| 92 | `a6_dis_headroom.py` | Reports the ID namespace of the keyless drug-touched nodes and a "CAP" message; treats a null `umls_cui_xrefs` as zero items. | The question at turn 91; §8.1 A2-9. |

The fixture was extended in step with each fix (turns 12, 22, 32, 44, 46, 48, 52), each time first
reproducing the failure with the old code, as the replies report (*sandbox*).

### 5.2 Documents produced

Not reprinted. The second handover and `KNOWN_ISSUES.md` are the versions the chat ended with.

| document | turn | what it is |
|---|---|---|
| `A2_HANDOVER.md` — first version | 56 | Status; what A2 produced (six artifacts, both schemas); six frozen decisions; six errata; what A3, A4, A6, A7, A8 inherit; what A2 did not do; re-running A2; failure log #1–#6; three open questions. Replaced at turn 98. |
| `A2_HANDOVER.md` — second version, "comprehensive" | 98 | Mapped below. |
| `KNOWN_ISSUES.md` — extended to A2 completion | 106 | Mapped below. Sections 1–8 (from A1) kept word for word. |

**`A2_HANDOVER.md` (turn 98) — section map**

| § | title | carried in this record at |
|---|---|---|
| — | Status line ("A2 complete, and the A4/A5/A6 join keys are measured and frozen … A3 may proceed"); the project's tag table | §2 |
| 1 | Artifacts produced — the canonical graph, nine manifests, `broad_compounds.parquet`, both schemas | §5.1 |
| 2 | Frozen decisions (A2), six | §7.1 D4–D8 |
| 3 | Errata against the how-to, E1–E15 | list below; §6 |
| 4 | What each downstream step inherits — A3, A4, A6, A5, A7, A8 | §7.3 |
| 5 | Join keys frozen in `a6_keys.json`; the no-crosswalk ruling; four open rules | §6.8–§6.10, §7.1 D9, D10, §9, App. A1 |
| 6 | What A2 deliberately did not do | §7.2 |
| 7 | Failure log, nine entries | §8.1 |
| 8 | Re-running the pipeline | §10 |
| 9 | Open items for A3+, five | §9 |

Its errata, by number (the same numbers the later status document uses): **E1** 13 undirected
labels, not 12 (`DIS-PHE`) · **E2** 36 relations, not 26 · **E3** `DRG-DIS` is entirely leakage ·
**E4** `description` is null on all 190,531 nodes · **E5** `DIS` is an ontology merge, about 30% is
not diseases · **E6** `xrefs` has no single shape · **E7** repoDB `status` has four levels ·
**E8** repoDB rows are per trial, not per pair · **E9** repoDB ships only DrugBank IDs ·
**E10** the Broad drug file has no InChIKey · **E11** the Broad file name is not its version ·
**E12** a Broad "sample" is a physical specimen · **E13** Broad InChIKeys are salted, 148 compounds
carry more than one · **E14** OKG InChIKeys are not unique · **E15** repoDB's DrugBank IDs are in
`properties.source_ids`.

**`KNOWN_ISSUES.md` (turn 106) — what changed** (§ numbers in the first column are that document's own)

| part | change | carried in this record at |
|---|---|---|
| Header | Sections 1–8 attributed to A1, 9–16 to A2 and "the A4/A5/A6 key probing"; the evidence list extended with the nine new manifests; the rule widened from "the census wins" to "the measurement wins — the census for the graph, the pinned source files for Broad/repoDB"; a status block ("A2 status: complete … A3 may proceed") | §2 |
| §3 stamp "[A2 confirmed]" | The temporal split "has no new pairs to hold out. Treat it as dead; do not implement." | §8.5 |
| §6 stamp "[A2/A6 measured — two corrections]" | The DrugCentral-ID path is dead for repoDB, DrugBank from `source_ids` reaches 80.0%; `umls_cui` reaches 719 of 1,462 and "`concept_ids` is the same ~3% population … not a second route" | §6.9, §6.10 |
| §8 stamp "[A2/A6 measured]" | Circularity "now quantifiable": `sources_direct` is filled on every `DRG-DIS` edge; cross-reference CUIs add no repoDB match; "the disease join works *because* the sources are related" | §9 |
| new §9 | `properties` is text everywhere; the typed fast path is out of scope | §7.1 D5 |
| new §10 | `xrefs` shape is per label; URL-form cross-references | §6.6 |
| new §11 | 13 undirected labels, each stored one way only | §6.5 |
| new §12 | `description` null on every node; `DRG-DIS` is 100% leakage | §6.4, §8.5 |
| new §13 | Disease coverage bounded at 49.2%; no crosswalk | §6.10, §7.1 D9 |
| new §14 | Broad and repoDB as they really are | §6.8, §6.9 |
| new §15 | Join keys are per source; DrugBank in `source_ids` | §7.1 D10 |
| new §16 | Four non-one-to-one joins A6 must rule on | §9 |
| Cross-references | Which file holds decisions, measurements, pins | §5.1 |

### 5.3 Superseded within the chat — not reproduced

| superseded | replaced by |
|---|---|
| Loaders that expected `files` as a list and a per-file verdict in the audit (turn 1) | the turn-12 rewrite |
| Decode types taken from a sample (turn 1) | fixed shapes (turn 22) |
| `EXPECT["undirected_labels"] = 12` and a G5 that compared a count (turn 1) | 13, and a set comparison against the census array (turn 32) |
| One `xrefs` shape for every label (turn 44) | per-label shape (turn 46) |
| A single 2,000-row inventory sample for nodes and edges (turn 1) | separate sizes (turn 48) |
| The inline checks of turn 28 (App. D6, D7) | `a2_diag_undirected.py`, `a2_diag_dis_keys.py` |
| `a5_key_probe.py` as first written and as edited at turn 74 (Launched counted per sample row; any number classed as PubChem) | the turn-78 version |
| `A2_HANDOVER.md` first version (turn 56) | the turn-98 version |
| The Broad pin command as first given (turn 70) | the turn-72 correction (App. D12 shows the corrected form) |

---

## 6. Measured results

**[V]** from the user's pasted output (*box*) unless marked. Where a paste was not stored, the value
is quoted from the assistant's reply or handover and marked so.

### 6.1 A1's files as found — turns 5–13 (App. C1–C5)

The shapes are in §3.3 (Part 1). Both flat tables hold `properties` as `String`.

### 6.2 Step 1, source policy — turns 17, 19, 49 (App. C7, C8, C17)

| item | value |
|---|---|
| Files in the manifest | 41, of which 27 carry a published-MD5 dispute |
| Audit verdicts | 14 verified / 27 disputed-but-benign / 0 unadjudicated |
| Restricted by `a1_decisions.source_tables` | to 2 of 41 files (39 dropped — the list is in App. C7) |
| Routed | 10 node labels and 27 edge labels, all to `nodes.parquet` / `edges.parquet` |
| Labels sourced from non-verified files | 0 |
| Property fields | `DRG` 43 · `DIS` 23 · `GEN` 28 |
| `DRG-DIS` `sources` | a structure of two lists of text, `direct` and `indirect` |

### 6.3 The canonical tables — turns 21–27 (App. C9–C11)

Nodes: 190,531 rows, all ten labels from `nodes.parquet`. Edges, all from `edges.parquet`:

| label | rows | label | rows | label | rows |
|---|---|---|---|---|---|
| ANA-ANA | 17,082 | DRG-BPO | 62 | EXP-GEN | 2,989 |
| ANA-GEN | 8,787,955 | DRG-DIS | 70,380 | EXP-MFN | 47 |
| BPO-BPO | 44,494 | DRG-DRG | 1,345,376 | GEN-GEN | 327,924 |
| BPO-GEN | 158,410 | DRG-GEN | 20,694 | MFN-GEN | 90,933 |
| CCO-CCO | 4,639 | DRG-PHE | 13,758 | MFN-MFN | 12,587 |
| CCO-GEN | 105,309 | EXP-BPO | 2,260 | PHE-GEN | 793,279 |
| DIS-DIS | 44,215 | EXP-CCO | 13 | PHE-PHE | 24,862 |
| DIS-GEN | 9,734,774 | EXP-DIS | 2,391 | PWY-GEN | 46,977 |
| DIS-PHE | 157,144 | EXP-EXP | 2,443 | PWY-PWY | 2,819 |

Total 21,813,816 **[V]**; the 27 rows sum to that figure **[I]** (re-added).

| run | wall-clock time |
|---|---|
| `a2_canon_edges.py --only DIS-GEN` (9,734,774 rows) | 9.6 s (`real 0m9.637s`) |
| `a2_canon_edges.py`, all 27 labels | 17.4 s (`real 0m17.376s`, `user 0m53.160s`) |
| `a2_canon_nodes.py` | not timed; the handover says "seconds" |

### 6.4 Gates — turns 27 and 47 (App. C11, C16)

| gate | result on the final run (turn 47) |
|---|---|
| G1 node count | 190,531 (census 190,531) |
| G1b node labels | 10 (census 10) |
| G2 node `id` unique | 190,531 distinct of 190,531 rows |
| G3 edge count | 21,813,816 (census 21,813,816) |
| G4 labels / relations | 27 labels, 36 distinct relations ("PyPI's 26 is wrong") |
| G5 `undirected` per label | 13 undirected labels (census `.directionality`: 13); constant within every label. **Failed at turn 27** as "13 undirected labels (census 12)". |
| G6 dangling endpoints | 0 |
| G7 leakage surface | 7 pairs, 79,949 edges; "DRG-DIS/INDICATION alone would leave 22,348 behind" |
| G8 census spot checks | all match (the script checks `DIS-GEN`/`ASSOCIATED_WITH` 9,734,774; `GEN-GEN`/`INTERACTS_WITH` 327,924; `PWY-GEN`/`INTERACTS_WITH` 46,977) |

Every run prints "census cross-check OK: nodes_total = 190,531 (.reference_release.nodes)" — see
the observation in §8.5.

`description`: the replies at turns 36 and 50 and both handovers state it is absent or null on every
node. No pasted output measures it — see §8.5.

### 6.5 Measurements M1–M4 — turn 27 (App. C11)

- **M1, how undirected labels are stored.** Stored once: all 13 — `ANA-GEN`, `BPO-GEN`, `CCO-GEN`,
  `DIS-GEN`, `DIS-PHE`, `DRG-BPO`, `DRG-DIS`, `DRG-PHE`, `EXP-BPO`, `EXP-CCO`, `EXP-MFN`,
  `MFN-GEN`, `PWY-GEN`. Stored in both orientations: none. `a2_diag_undirected.py` (turn 31):
  the flat file, the per-type files and the census all give 13 (App. C12).
- **M2, provenance** (ten largest labels): `sources_direct` is filled on 100% of edges in each.
  `sources_indirect`: `ANA-GEN` 0% · `DRG-DRG` 0% · `PHE-GEN` 0.17% · `DIS-GEN` 0.26% ·
  `DRG-DIS` 78.6% · `GEN-GEN`, `BPO-GEN`, `DIS-PHE`, `CCO-GEN`, `MFN-GEN` 100%.
- **M3, promoted keys**: `inchi_key` on 10,446 of 16,766 `DRG` (62.3%); `umls_cui` on 1,073 of
  36,345 `DIS` (2.95%); `symbol` on 61,108 of 61,306 `GEN` (99.68%).
- **M4**: 5,761 self-loops; 0 duplicate (`from`, `to`, `label`, `relation`) rows. Not removed.

### 6.6 Disease keys and `xrefs` — turns 37–54 (App. C13, C14, C16–C18)

| population | nodes | native `umls_cui` | via `xrefs` | either | `xrefs` adds | source |
|---|---|---|---|---|---|---|
| every `DIS` node | 36,345 | 1,073 (2.9%) | 8,052 (22.1%) | 8,720 (24.0%) | 7,647 | first handover, turn 56; the gate output is **[U]** |
| `DIS` touching a `DRG-DIS` edge | 2,466 | 1,073 (43.5%) | 811 (32.9%) | 1,479 (60.0%) | 406 | same; turn 50 quotes 1,479 / 2,466 |

- Every one of the 1,073 nodes with a native `umls_cui` touches a drug (1,073 overall = 1,073
  drug-touched, App. C14); the reply calls the field "a curation marker".
- 987 drug-touched diseases have no CUI by either route.
- The diseases touched by the three gold relations (`INDICATION`, `CONTRAINDICATION`,
  `OFF_LABEL_USE`) are the same 2,466; the three relations sum to 57,601 + 11,718 + 1,061 = 70,380,
  the whole `DRG-DIS` label (turn 42).
- Fields on `DIS` (share of nodes with a non-empty value, App. C13): `concept_ids` 3.0%,
  `concept_names` 3.0%, `code` 99.4%, `xrefs` 23.9%.
- `DIS` ID prefixes (App. C14; one row hidden by the display): EFO 11,960 · MONDO 11,724 ·
  OBA 10,997 · ORPHANET 1,637 · OTAR 9 · OBI 4 · NCIT 3 · MP 2 · PATO 2 · OGMS 1.
- `xrefs` vocabularies on up to 400 drug-touched diseases (App. C14): MEDGEN 394, UMLS 394,
  NCIT 384, SCTID 355, DOID 319, ICD9 277, NANDO 272, MESH 261, GARD 222, Orphanet 213,
  icd11.foundation 167, MedDRA 124, NORD 107, ICD10CM 83, OMIM 80. Over all `DIS` after the URL
  change, ranked (first handover): MEDGEN · UMLS · GARD · Orphanet · DOID · SCTID · NCIT · OMIM ·
  MESH · icd11.foundation · MONDO · ICD9 · NANDO · URL · NORD.
- **`xrefs` shape per label** (App. C16, C17): text items on `ANA`, `BPO`, `CCO`, `DIS`, `MFN`,
  `PHE` (for example `"UMLS:C1510471"`); objects with `id` and `source` on `GEN` (for example
  `{"id": "51632", "source": "HGNC"}`); no `xrefs` field on `DRG`, `EXP`, `PWY`.

### 6.7 Drug keys inside OKG — turns 27, 60, 78, 82, 98

| fact | value | source |
|---|---|---|
| `DRG` nodes with `inchi_key` | 10,446 of 16,766 (62.3%) | App. C11 |
| Distinct InChIKeys among them | 10,371 — about 75 nodes share a key | reply, turn 82 (probe output **[U]**) |
| `DRG` whose node ID is a DrugBank ID | 1,227 (7.3%) | reply, turn 60 |
| `DRG` with a `DB#####` value in `source_ids` | 39.8% | second handover (probe output **[U]**) |
| `source_ids` | an unlabelled list, for example `["DB00341", "3561"]`; the numeric item cannot be attributed to a vocabulary | reply, turn 82 |
| `DRG` with a PubChem ID field | 0 | reply, turn 78 |

### 6.8 Broad Repurposing Hub — turns 73–88 (App. C21)

| item | drug file | sample file |
|---|---|---|
| Local path | `data/sources/repo-drug-annotation-20200324.txt` | `data/sources/repo-sample-annotation-20240610.txt` |
| SHA-256 | `5f8284538e73c19a316d1cf45ea10300de6e15c555d75ced7c1b7387457fc523` | `06eb19ad48f0e3301dbead3e184c14fd37b31c220151d5cd87fa487483db73fd` |
| Bytes | 661,900 | 4,072,927 |
| Rows | 7,540 | 22,612 |
| `!File_date` | 8/18/2025 | 8/18/2025 |
| Columns | `pert_iname`, `clinical_phase`, `moa`, `target`, `disease_area`, `indication` | `broad_id`, `pert_iname`, `qc_incompatible`, `purity`, `vendor`, `catalog_no`, `vendor_name`, `expected_mass`, `smiles`, `InChIKey`, `pubchem_cid`, `deprecated_broad_id` |
| `!Restrictions` | "The Drug Repurposing Hub data is provided for non-commercial use only." | the same |

Manifest written 2026-07-17T10:32:27Z. The page labelled both links "8/19/2025" (turns 62, 67).

Broad against OKG, from the corrected probe run (reply at turn 82; the output is **[U]**):

| fact | value |
|---|---|
| Launched compounds | 2,718 |
| … with any InChIKey | 2,548 (93.7%) — 170 have none |
| … reaching an OKG node by InChIKey | **1,734 (63.8%)** — a further 814 have a key but no node |
| … "unscoreable" | 984 (170 + 814) |
| Compounds with more than one distinct InChIKey | 148 (examples given: netupitant, dinaciclib, PF-03758309; TC-H-106, bithionol, atosiban) |
| Samples per compound | "22,612 physical vials of 7,236 compounds" (turn 88) |
| Compounds in the drug file with no sample row | "~304" (turn 86) |

The first probe run had reported "Launched drugs: 9,009", 98.1% and 72.1% — counts of sample rows,
not compounds (§8.1 A2-7).

### 6.9 repoDB — turns 62, 78, 82

From the probe output as the replies report it (the output is **[U]**); the schema facts are from
repoDB's own source code, read at turn 62.

| fact | value |
|---|---|
| Columns of `full.csv` | `drug_name`, `drugbank_id`, `ind_name`, `ind_id` (the UMLS CUI), `NCT`, `status`, `phase`, `DetailedStatus` |
| Rows | 13,558 — one per drug, indication and trial |
| Unique (`drugbank_id`, `ind_id`) pairs | 10,602 |
| Distinct drugs / distinct CUIs | 2,381 / 1,462 |
| `status` (rows) | Approved 8,931 · Terminated 3,392 · Withdrawn 1,108 · Suspended 127 |
| Build | 2022 (DrugCentral 2022-08-22, AACT 2022-09, UMLS 2022AA, per repoDB's release notes); the paper's 6,677 / 4,123 / 1,571 describe the 2017 build |
| Drugs reaching OKG by node ID | 422 of 2,381 (17.7%) |
| Drugs reaching OKG by `DB#####` in `source_ids` | **1,905 of 2,381 (80.0%)** |
| CUIs reaching OKG by native `umls_cui` | 717 of 1,462 (49.0%); with the cross-reference CUIs added, still 717 |

Using `status == "Terminated"` alone as the negative class leaves out 1,108 + 127 = 1,235 of the
4,627 non-approved rows (26.7%).

### 6.10 Disease headroom — turn 93 (App. C22)

| fact | value |
|---|---|
| repoDB CUIs | 1,462 |
| Reachable today | **719 (49.2%)** — the figure later stamped into `a6_keys.json` |
| Unmatched | 743 (50.8%) |
| Unmatched whose name matches an OKG disease name or synonym | 106 (14.3%) — 91,656 names indexed, 88,868 of them synonyms |
| Best case if every such match were real | 825 of 1,462 (56.4%) |
| Unmatched with no name-alike at all | 637 |
| Drug-touched `DIS` nodes with no CUI | 987 — EFO 897 · ORPHANET 51 · MONDO 35 · DOID 2 · MP 2 |
| Vocabularies those 987 carry | SCTID 9 · MESH 8 · GARD 8 · Orphanet 8 · NCIT 6 · ICD9 6 · DOID 5 · MedDRA 4 · NANDO 4 · icd11.foundation 3 · MONDO 2 · NORD 2 |
| CUIs mapping to more than one `DIS` node | 21 (for example `C0041234` → `EFO_0008559` and `MONDO_0001444`) |
| `DIS` nodes with more than one CUI | 0 |

The probe (turn 82) and this script give 717 and 719 for what the chat treats as the same quantity —
see §8.5.

### 6.11 (label, relation) pairs — turns 101–104 (App. C23)

57 distinct pairs. `DRG-GEN` 23 · `DRG-PHE` 5 · `DRG-DIS` 3 · `ANA-GEN` 2 · `DRG-DRG` 2; the other
22 labels have one relation each **[I]** (57 − 35 = 22 pairs over 22 labels). The reply at turn 102
lists `DRG-GEN` relations `TARGET` 9,465, `ENZYME` 4,857, `TRANSPORTER` 2,764, `INHIBITOR` 845,
`AGONIST` 499 across 20,694 edges; no paste in this chat shows those five counts.

### 6.12 Sandbox results, as the replies report them

The fixture chain passed "9/9 gates, exit 0" after the fixes of turns 12, 22, 32, 44 and 46; each
failure was first reproduced with the old code; `a6_freeze_keys.py` produced a file with the
expected structure and stopped when a probe file was missing (turn 96). The tool output behind
these statements is not stored.

---

## 7. Decisions

"Later status" is taken from the project docs `RETRACERX_PHASE_A_STATUS_COMPLETED.md` ("status doc")
and `ReTraceRx_PhaseA_Data_Foundations_HowTo_v2.md` ("how-to v2"), not from this chat. IDs D4–D11
are the status doc's numbers for these decisions; the chat itself did not number them.

### 7.1 Frozen decisions

| ID | decision | rationale | alternatives rejected | decided by | later status |
|---|---|---|---|---|---|
| D4 | Node **`id` is never renamed or rewritten**; the normalized form ships as extra columns (`id_prefix`, `id_local`, `id_norm`). Edges are keyed on (`from`, `to`, `label`, `relation`). | A3's uniqueness constraint and A7's removed-edge list key on `id`. The how-to's snippet aliases `id` to `id_curie`, which would make the A3 constraint "a silent no-op". | The how-to's `id_curie` alias. | Assistant, turn 1. | Stands (D4). |
| D5 | **Source policy: verified bytes win** (`verified_only`). With A1's `source_tables` every label is read from the two flat tables. | "'adjudicated benign' is a judgement, 'checksum-verified' is a fact." The flat pair is checksum-verified, so the 27-file MD5 dispute never reaches the output. Both flat tables store `properties` as text, so the typed per-type files are "out of scope by A1's own decision". | `adjudicated_ok` (prefer the typed per-type files wherever the dispute was judged harmless) — what the how-to's "prefer stratified" amounted to, and what the reply at turn 2 expected for drugs and diseases. | Assistant, turns 1 and 12, following A1's `source_tables`. | Stands (D5). |
| D6 | **`endpoint_key` on every edge**, unordered when the edge is undirected; stored orientation kept; nothing re-oriented or de-duplicated. | A7 anti-joins and A8 emits directed triples; both break if an undirected edge is stored the other way round from the gold pair. Borne out at turn 27: all 13 undirected labels are stored one way only. | Re-orienting edges into a canonical direction; joining on (`from`, `to`). | Assistant, turn 1. | Stands (D6). A3, A7 and A8 all use the column. |
| D7 | **Promotion is a copy, not a move**: `properties_json` keeps the whole original text. | "Nothing was dropped" (turn 24); later steps can always re-derive. Per-label field sets differ, so one table cannot hold them as typed structures. | Keeping native structures; dropping the fields that were not promoted. | Assistant, turn 1; explained at turn 24. | Stands (D7). |
| D8 | **Curated and cross-reference keys stay in separate columns** (`umls_cui` vs `umls_cui_xrefs`); every cross-reference CUI is kept, not the first. | "A2 records; A6 decides" — A6 can then weigh a curated key against a cross-reference. | Merging both into one key column. | Proposed by the assistant at turn 42; the user's "yes" at turn 43. | Stands (D8). At A6 only the native column was used for the join (D27). |
| D9 | **No MeSH / OMIM / MedDRA / MONDO → UMLS crosswalk.** | Measured (App. C22): 637 of 743 unmatched repoDB CUIs have no name-alike in the graph; the 987 keyless drug-touched diseases are 91% EFO and under 4% MONDO or DOID; the cross-reference route gave 406 nodes a CUI and added no repoDB match; the cost is a licensed download and a new pinned source; a crosswalk "SHIFTS which diseases are evaluable". | A cascade through MeSH, OMIM, MedDRA (user, turn 89); a MONDO/DOID → UMLS bridge (user, turn 91); MedGen; UMLS MRCONSO; MONDO's own mapping file; a hand-made crosswalk for the unmatched CUIs (assistant, turn 82). | Assistant: "My read: don't build any crosswalk" (turn 94). User: "yes fold all into a6_keys.json" (turn 95). | Stands (D9). |
| D10 | **Join keys, one per source and side**: Broad → OKG drug by **InChIKey**; repoDB → OKG drug by **DrugBank ID found in `properties.source_ids`**; repoDB → OKG disease by **`umls_cui`**. Text in App. A1. | "Keys are per-SOURCE, not universal." Broad ships no DrugBank ID; repoDB is keyed on DrugBank and ships nothing else. Measured reach: 63.8%, 80.0%, 49.2%. | One universal drug key; DrugBank as the node ID (17.7%); DrugCentral's `struct_id` (not in repoDB's export); UniChem. | Assistant, turns 80–82 and 96, after the user's turn-61 instruction to measure every candidate; the DrugBank route was first raised by the user (turn 59). | Stands (D10). Disease reach re-frozen at 717 of 1,462 = 49.0% at A6 (D27) — §12.3 R1. |
| D11 | **drugrepurposing.info is dropped**; Broad and repoDB only. Uses confirmed in the reply (turn 62): Broad — the candidate list (Launched drugs), the drug→target reference, and the known indications to exclude at inference; repoDB — the evaluation gold set (approved pairs as positives, failed-trial pairs as negatives). | Removes a share-alike licence, unseen terms of service and an A7 amendment; "costs only qualitative case-study material". A5 is repoDB alone. | Using it as an evaluation set (the assistant's turn-40 suggestion). | **User**, turn 61. | Stands (D11). |

### 7.2 Design choices recorded in the scripts or in `a2_decisions.json`

| choice | rationale | turn |
|---|---|---|
| A2 "canonicalizes; it does not edit the graph": no de-duplication (none exist), self-loops kept, no re-orientation, no leakage removal, no OBA exclusion, no merging of key columns | Each is a decision for a later step, which A2 records the facts for. | 1, 27, 56 |
| Provenance as two list columns, `sources_direct` and `sources_indirect` | "There is no provided_by column"; both sides are lists. | 1 |
| One output file per edge label, built in 27 passes over `edges.parquet` | Any label can be rebuilt alone (`--only`); a single-pass split was considered and not taken. | 1, 14 |
| Decode only what is needed, at a fixed shape; the sampled inventory decides whether a field is present, never its type | A type inferred from a sample is true of the sample only. | 14, 22 |
| Gates read the census file; G5 compares the label set with the census array | "The gate caught my constant, not your data." | 32 |
| The shape of `xrefs` is measured per label; a shape that cannot be proven is not promoted, with a warning | Guessing either crashes or silently loses values. | 46 |
| Node labels are inventoried over every row; edges over 2,000 | A sample size reasoned for 21.8M-row edge files does not suit a 190K-row node file. | 48 |
| For URL-form cross-references the vocabulary is read from the path; CUIs are never taken from URLs | NCIT IDs also start with `C`; a pattern match on the URL "would mint fake CUIs". | 52 |
| A missing dispute audit is fatal; `source_tables` entries are matched by exact relative path | A silent "UNKNOWN" would quietly weaken the policy; matching by file name lets a same-named file in another folder through. | 1, 12 |
| Broad and repoDB are pinned by SHA-256 plus their own date (`!File_date`; fetch date), in manifests beside `okg_manifest.json` | Neither has a DOI or a release field; "the filename pins nothing". | 64, 70 |
| The Broad join stops if the two files' `!File_date` differ | They join on `pert_iname`; a mismatched pair "drops drugs silently". | 70, 86 |
| `broad_compounds.parquet` has one row per compound; `inchi_key` is left empty when a compound has more than one key, with all keys kept in `inchikeys` | Choosing one would silently choose a salt form. | 86 |
| `a6_keys.json` is generated from the two probe files, not typed by hand | "the frozen record can't drift from what was measured". | 96 |
| Diagnostics are separate read-only scripts | They adjudicate a disagreement without touching the output. | 30, 38 |
| `KNOWN_ISSUES.md` is extended, not rewritten | The eight A1 sections "were correct". | 106 |

### 7.3 Findings, recommendations and contracts handed to later steps

| ID | for | content | status at end of chat | later status |
|---|---|---|---|---|
| C1 | A3 | The constraint must key on `id`. `description` is null everywhere — use `name`. All 27 edge files can be read as one table with a `*.parquet` scan. | Stated. | Constraint on `(:Node).id` (D14). `name` itself is null on 4,254 nodes (E19). |
| C2 | A3 | Relationship type: **recommended, not frozen** — a composite of label and relation named like `DRG_DIS__INDICATION`; also ship `label`, `relation`, `undirected`, `endpoint_key` as properties; consider a shared `Node` label; settle delete-in-place versus re-import first; freeze in `a3_decisions.json` with the 57 count as the reason. Full text in App. E1. | Open. | Frozen at A3: re-import (D12), composite type, 57 types (D13), shared `Node` label (D14). |
| C3 | A3 | Queries over undirected labels must not use a directed pattern. | Stated. | D16. |
| C4 | A4 | Candidate universe = Launched compounds reaching OKG by InChIKey (1,734). Gene bridge: Broad's HGNC symbols to OKG genes through `symbol` (99.68%). Use `broad_compounds.parquet`. "Do NOT confuse 984 unscoreable with A1's 982 edgeless drugs". | Stated. | Whitelist is 1,700 nodes (E22). The parquet was not on disk at A4 and was rebuilt (A4-1). |
| C5 | A5 | Collapse rows to pairs before any comparison. Negative class = Terminated **+ Withdrawn + Suspended**. Measure and state the circularity with the graph's own indication edges. | Recommended. | D21; "Approved wins" for mixed pairs (D20); circularity measured at 94.5%. |
| C6 | A6 | Rules owed: (1) about 75 shared InChIKeys; (2) 148 salt-form compounds; (3) 21 CUIs that map to two nodes. (4) No node has more than one CUI — no rule needed. | Open. | All resolved at A6 (D23–D26). |
| C7 | A7 | Anti-join on `endpoint_key`, not (`from`, `to`). `DRG-DIS` goes as a whole label. Removing only `DRG-DIS`/`INDICATION` leaves 22,348 edges. Inherit the SHA-256 rows of `a2_canon_manifest.json`. | Stated. | Applied (D29–D31). |
| C8 | A8 | Decide explicitly whether to emit both orientations of undirected edges and whether to keep self-loops. Do not rely on `sources_indirect`. | Open. | D-A8-2 (single orientation), D-A8-3 (self-loops dropped from the triples only). |
| C9 | A6 | "`a1_keycoverage.py` is the formal gate against `canon_nodes.parquet`." | Not run. | Retired, never run (D28). |
| C10 | A7 | Temporal split: "Treat it as dead; do not implement." | Stated (`KNOWN_ISSUES.md` stamp). | Dropped (D32). |
| C11 | write-up | Report 49.2% disease coverage as a measured boundary; state the circularity; ship the Broad download script, not the file. | Stated. | Carried in the status doc (as 49.0%). |
