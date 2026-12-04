# M3 · Data sources & identity (A1–A6) — three sources, three identifier dialects

> **ReTraceRx walkthrough, module 3 of 12.** Prev: [M2 · Repo anatomy](M02-repo-anatomy.md) · Next: [M4 · Leakage, circularity, holdouts](M04-leakage-circularity-holdouts.md).

---

## Big picture

Three data sources, each contributing one thing the others can't:

- **OptimusKG-2.0** — *the biology*. A PrimeKG-derived knowledge graph (Harvard Dataverse): 190,531 nodes, 21.8M edges, 10 node types (genes 61k, "diseases" 36k, drugs 16.8k, plus GO terms, phenotypes, anatomy, pathways, exposures), 27 edge labels × 36 relations = **57 (label, relation) pairs** — the pair, not either half, is the unit of meaning.
- **repoDB** — *the clinical ground truth*. Trial outcomes per drug–indication pair: Approved → positive; Terminated + Withdrawn + Suspended → negative.
- **Broad Repurposing Hub** — *the pharmacy*. 7,540 compounds; the 2,718 "Launched" ones define the candidate universe (what the system may propose).

Stages A1–A6 do three jobs: **pin** these sources so they can't drift, make them **joinable** despite speaking different identifier dialects, and **freeze every judgment call** in a decisions file with its warrant. Nothing here is glamorous, and everything downstream stands on it.

## Concept 1: pinning a dataset that moves under you (A1)

The Dataverse DOI names a *dataset*, not a release — the client always fetches `latestVersion`, and the dataset silently moved 1.0 → 2.0 before anything ran. So a "pin" is the resolved version string **plus a sha256 for each of the 41 files** (`okg_manifest.json`); the pin script refuses to run on drift. 27 files had published MD5s that don't match their bytes — each was *adjudicated* (bytes unchanged since v1.0; per-type files' keys match the checksum-verified flat tables) rather than suppressed (`okg_dispute_audit.json`). Downstream, the source policy is "**verified bytes win**": every label is read from the checksum-verified flat `nodes.parquet`/`edges.parquet`, never the faster disputed per-type files.

One frozen judgment worth knowing: **`graph_variant = full`**, not the largest connected component. The LCC would silently drop 1,167 nodes (982 of them drugs). The decision record candidly notes the original rationale was wrong (those drugs aren't "edgeless" — erratum E16) but the decision is more correct than its rationale: exclusions should be *counted* downstream, not vanish.

## Concept 2: canonicalization and the one column that prevents leakage (A2)

`data/canon/` is the clean layer: `canon_nodes.parquet` plus one `canon_edges/<LABEL>.parquet` per label. Rules:

- **`id` is verbatim and never rewritten** — Neo4j constraints and the leakage-removal ledger key on it; normalized forms ship as *derived columns* only.
- Join keys are **promoted to typed columns** (`inchi_key`, `umls_cui`, `symbol`) while the full upstream property blob is retained as `properties_json` — promotion is a copy, never a move.
- **`endpoint_key`**: every edge carries its two endpoints joined with separator **U+241F**, *sorted* when the edge is undirected. Thirteen of 27 labels are undirected and stored once in arbitrary orientation, so a naive `(from, to)` join would miss edges stored the other way — and in the leakage-removal step (M4) a missed edge is silent leakage. All removals join on `(endpoint_key, relation)`, and the key is always **copied, never rebuilt**.

## Concept 3: the identity problem

**Drugs — no universal ID.** Graph nodes are 92% ChEMBL, 7% DrugBank. Broad speaks **InChIKey**, but registers *salt forms*: 148 compounds carry >1 key, and the frozen rule matches on **any** key in the list with deliberately **no** desalting (collapsing by connectivity block would merge distinct ChEMBL nodes and duplicate gold pairs). repoDB speaks **DrugBank IDs**, which in the graph hide inside an unlabeled `properties.source_ids` list, found by shape (`^DB\d{5}$`). When one InChIKey hits several nodes (**75** collision groups), a frozen tiebreak picks one representative — *LCC-member first* > most edges > approved > lowest id — because plain "most edges" could pick a disconnected island node.

**Diseases — an ontology merge, half of it out of reach.** The DIS label mixes EFO (11,960), MONDO (11,724), ORPHANET — and **10,997 OBA nodes that are not diseases** (biological attributes), excluded everywhere via `NOT id STARTS WITH 'OBA'`. That exact spelling matters: `id_prefix` is NULL on 40% of the graph, so the seemingly equivalent `WHERE id_prefix <> 'OBA'` silently discards those rows (erratum E19). repoDB speaks **UMLS CUIs**, and only **717 of 1,462 (49.0%)** have a graph node — measured as a graph-content limit, not a mapping failure (86% of unmatched CUIs are absent from the graph entirely, which is why no fuzzy crosswalk was built). 21 CUIs hit *two* nodes (EFO + MONDO twins) and get their own collapse rule. Perspective: of 36,345 DIS nodes, only **2,466 (6.8%) touch any drug**.

**The frozen outputs (A4–A6):** the Broad join yields the **1,700-node candidate whitelist** (2,718 Launched → 1,734 InChIKey-mapped → minus LCC-excluded, collisions collapsed); repoDB collapses to 10,602 unique pairs → **8,390 positives / 2,212 negatives** (614 status conflicts resolved "Approved wins"), of which **3,969 are evaluable** (both sides resolve — pre-collapse; M4 refines this to 3,943); and the **crosswalks** (`drug_xwalk` 16,766 rows, `disease_xwalk` 25,348) key everything on graph node id with InChIKey/DrugBank/CUI as annotations, per `a6_keys.json`.

## Technical detail: the gate discipline in action

Every stage ends in hard assertions; the ones to know:

- `a2_verify_canon.py` G1–G8: exact node/edge counts (190,531 / 21,813,816), global `id` uniqueness, 27 labels / 36 relations, per-label undirectedness vs census, no dangling endpoints, **leakage surface intact** (7 pairs / 79,949 edges — verified *before* removal so the removal can be gated too), spot counts.
- `a4_candidate_universe.py`: exactly 2,718 Launched in; whitelist 1:1 on node id; zero LCC-excluded leaks.
- `a5_gold_set.py`: repoDB sha256 + row/pair counts; drug reach 1,905/2,381 (80.0%) and disease reach 717/1,462 reproduced against the frozen keys.
- `a6_verify.py` G1–G9 + `a6_ratify_drug_collapse.py`: crosswalks 1:1, zero OBA, one chosen node per collapse group, and the shipped whitelist *re-derivable* from the frozen collapse map (ratified 19/19 over the Launched-touching groups — after an earlier guard was caught reporting partial coverage as success, failure A6-2).

**Numbering ≠ chronology.** The stages interleave: `a6_freeze_keys.py` and `a6_dis_headroom.py` ran during A2 (that's why `a6_keys.json` sits in the A2 manifest list), and `a5_gold_set.py` *requires* `a6_keys.json`. If you re-run Phase A, follow the reconstructed order in the Phase A STATUS §0, not the file prefixes.

## Files to read

1. `scripts/a1_pin_okg_2.py` (the **live** pin script — see callouts) + `data/manifest/okg_manifest.json`.
2. `scripts/a2_canon_edges.py` — find the `endpoint_key` construction (~line 132) and hold onto it; M4 depends on it.
3. `scripts/a6_collapse_rules.py` + `data/manifest/a6_keys.json` — the frozen identity decisions.
4. `scripts/a5_gold_set.py` — how clinical truth becomes a labeled table.
5. `data/manifest/a5_circularity.json` — read it now; M4 explains why it's the project's most important measurement.

## Discrepancy callouts

- ⚠ **The recorded errata chain is the main event here** — read Phase A STATUS §6. Highlights: **E16** ("982 edgeless drugs" have degrees 1–63; they're off-LCC, and a degree filter excludes nobody — always use `a3_lcc_excluded.parquet`), **E21** (Broad has 7,540 compounds; 7,236 was the with-key subset), **E23** (disease reach re-frozen 719 → **717**: `concept_ids` doesn't count as native), **E24/E25** (the same-key population is 75, not 69; the ratification denominator is 19, not 34 or 49), **E22** (1,734 / 982 / 984 / 1,700 are four different populations — never substitute).
- 🔴 **Duplicate script generations coexist with an inconsistent convention.** `a1_pin_okg.py`/`a1_pin_okg_2.py` and `a1_census_okg.py`/`a1_census_okg_2.py` both exist; the **`_2` versions are live** (`a2_common.snapshot_root()` names `a1_pin_okg_2.py`). But for `a2_source_policy.py`/`a2_source_policy_2.py` it's **reversed** — the *un*-suffixed file is the newer one (it adds full node-property inventorying). The Phase A STATUS inventory lists only un-suffixed names. A new contributor has no safe rule of thumb; check `a2_common` and the manifests before running any duplicated stage.
- ⚠ A4's collapse rule was applied **provisionally** and only later ratified by A6 (D18 → D24) — if you ever regenerate the whitelist, the ratification step is not optional.

---

*Next: [M4 · Leakage, circularity, holdouts (A7–A8)](M04-leakage-circularity-holdouts.md) — cutting the answer key out of the exam, measuring the 94.5% that was compromised anyway, and the three frozen splits.*
