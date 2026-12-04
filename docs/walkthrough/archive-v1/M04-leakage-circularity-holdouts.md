# M4 · Leakage, circularity, holdouts (A7–A8) — removing the answer key, then measuring the damage

> **ReTraceRx walkthrough, module 4 of 12.** Prev: [M3 · Data sources & identity](M03-sources-and-identity.md) · Next: [M5 · The database, physically](M05-database-physically.md).

---

## Big picture

M3 made the sources joinable. This module is the exam-integrity work: **cut the answer key out of the graph** (A7), **freeze the test** (the holdout splits), and then do the two measurements that keep the whole evaluation honest — **how much of the exam was compromised anyway** (circularity: 94.5%) and **which questions are unanswerable by construction** (reachability: the ceiling). If you remember one module of the data work, make it this one; every number in M9–M10 is read through these two measurements.

## Concept 1: the answer key is seven relation types

Seven (label, relation) pairs directly state drug–disease/phenotype treatment knowledge — **79,949 edges**:

| label | relation | edges |
|---|---|---|
| DRG-DIS | INDICATION | 57,601 |
| DRG-DIS | CONTRAINDICATION | 11,718 |
| DRG-DIS | OFF_LABEL_USE | 1,061 |
| DRG-PHE | CONTRAINDICATION / INDICATION / OFF_LABEL_USE | 8,279 / 1,027 / 201 |
| DRG-BPO | INDICATION | 62 |

The **entire `DRG-DIS` label goes** (70,380 edges — every row of it; erratum E3: the label is wholly leakage, contraindications included). `DRG-PHE` is also removed in full rather than held-out-only — a genuine judgment call, frozen as D29 with its reasoning (held-out-only scoping can't help the disease-cold headline and would require relaxing an import gate; contraindication-as-a-signal is deferred to an ablation). The removal mechanics are exactly what M3's `endpoint_key` exists for: the ledger `removed_edge_ids.csv` carries `from, to, label, relation, endpoint_key`, the key **copied verbatim** from `canon_edges`, and the script hard-fails if the U+241F separator is missing — a wrong separator would match nothing and remove zero edges *silently*.

The result is a retrieval graph with **zero drug–disease edges of any kind**. (The KGE baseline later gets *train-split* indications back under tight control — that's M6.)

## Concept 2: circularity — the exam and the textbook share an author

repoDB is built from DrugCentral. The graph's `DRG-DIS INDICATION` edges are sourced from DrugCentral (3,713 of the matches name it). So when A5 checked which gold positives *already existed as indication edges*: **3,752 of 3,969 = 94.5%**. "Recovering" one of those is re-deriving a fact the graph held via the same upstream source — through the gene neighborhood that encodes the removed edge's biology — not independent discovery. Removal prevents *reading* the answer; it cannot make the answer independent.

This yields the three **strata** every evaluation reports:

- **Stratum A (graph-independent, ~217 pairs project-wide):** positives that were never an indication edge. The only honest test of novel repurposing. Per split, after resolution: n = **38 / 31 / 24** (random / disease_cold / drug_cold).
- **Stratum B (circular):** the 94.5%. Reported, never headlined.
- **Stratum C (ceiling):** pairs whose drug is unreachable in the filtered graph — a *data property*, scored as a cap, never as a model failure. (In whitelist mode there's also `C_not_candidate`: reachable true drugs outside the 1,565.)

And the structural punchline (M1's pincer, now with its mechanism visible): a Stratum-A pair is *defined* by the drug not sharing a disease-gene with the disease — which is exactly the only 2-hop connection the retriever walks.

## Concept 3: the frozen holdout and the reachability ceiling

**Splits (A7).** From the 3,943 post-collapse evaluable positives, three 20% splits at seed **20260727** (offsets: random +0, drug_cold +1, disease_cold +2; negatives for `random` drawn with a separate generator at seed+100):

| split | positives | negatives | held-out unit |
|---|---|---|---|
| random | 732 | 319 | individual pairs |
| drug_cold | 916 | 323 | every pair touching a held-out **drug** |
| **disease_cold** (headline) | 784 | 208 | every pair touching a held-out **disease** — the zero-shot clinical question |

`holdout_positives.csv` / `holdout_negatives.csv` at the top of `data/holdout/` are the disease_cold split; all three live under `splits/`. A temporal split was evaluated and dropped — v2.0 is a property-only refresh, so a temporal anti-join returns zero.

**Reachability (A8).** Removing 79,949 edges strands drugs. Per-drug path searches blew past 5 minutes and were killed (failure A8-1); the replacement is exact and takes seconds: GDS **weakly-connected components** — a drug can reach *some* disease iff its component contains a disease node. Results: **6,801 unreachable drugs** graph-wide (= 4,333 now-edgeless + 2,468 with edges but no path to any DIS); **135 of the 1,700 whitelist** → the eval whitelist is **`candidate_whitelist_reachable.csv` (1,565 drugs)**. Unreachable *holdout* drugs — **20 / 16 / 23** per random / drug_cold / disease_cold — are **kept** and reported as the ceiling: dropping the whitelist's guaranteed non-answers avoids deflating recall, keeping the holdout's unavoidable misses avoids inflating it.

**Inference exclusions** (what a deployed system must never propose as "novel"): known indications **minus** the holdout (56,809 — subtracting the holdout too would zero recall, D19), the 10,997 OBA ids, and the 982 LCC-excluded drugs.

## Technical detail

- **The 3,969 → 3,943 gate (failure A7-1, the pattern at its best).** A5 measured 3,969 evaluable positives *pre*-collapse. A7's gate first reproduces 3,969 (proving the join), *then* applies the 21-CUI disease collapse, asserts the −26 is fully attributable to those CUIs' alternate nodes, and keys the holdout on the resulting 3,943. The first version gated 3,969 *after* the collapse and correctly FATAL'd — "when a transform moves a number, gate both sides."
- **`a7_verify.py` G1–G10**: 79,949 rows with `endpoint_key` and the U+241F separator; exactly the 7 pairs; holdout keyed `(okg_drug_id, okg_disease_id)`, unique, no nulls, no collapsed-alternate ids, no OBA; holdout ∩ inference-exclusions = ∅; positives ∩ negatives = ∅; whitelist = 1,700 clean of LCC-excluded; MANIFEST carries version + variant + seed + sha256.
- **`a8_emit_kge.py` + `a8_verify.py`**: the filtered edge set is 21,733,867 (the join proof, Gate A) and the emitted KGE file is **21,728,106** (5,761 self-loops dropped as free hits — both counts recorded, C-1); **50** composite relations survive (Gate B = the Neo4j type count, proving composite naming, D-A8-1).
- **The unscoreable-population zoo** — six near-coincident integers, six different scopes. Never substitute one for another: **982** (off-LCC drugs) · **984** (Broad Launched with no graph node) · **4,333** (edgeless after filtering) · **2,468** (edges but no DIS path) · **6,801** (all unreachable = 4,333 + 2,468) · **135** (whitelist unreachable). Phase D must exclude the 135 (use the 1,565 file) — not the 86 (the edgeless *floor*), not the 982.

## Files to read

1. `scripts/a7_leakage_holdout.py` — the `LEAKAGE` table (~L74), split mechanics (~L241–277), and the pre/post-collapse gate.
2. `scripts/a7_verify.py` — G1–G10; the shape of a good gate.
3. `scripts/a8_reachability.py` + `data/holdout/a8_reachability.json` — the WCC measurement and its two guards (unreachable ⊇ edgeless; strictly larger).
4. `data/holdout/` — open `removed_edge_ids.csv` (head), `splits/`, `candidate_whitelist_reachable.csv`, `MANIFEST.json`.
5. Phase A STATUS §C-6 — the "edgeless has meant three different things" lineage note.

## Discrepancy callouts

- ⚠ **ED3 (recorded, still open): the ceiling order is reversed in prose.** The Phase D how-to says "23/16/20 per random/drug_cold/disease_cold"; the artifact (`a8_reachability.json`, `holdout_unreachable_by_split`) measures **random=20, drug_cold=16, disease_cold=23**. Consequence: the *headline* split carries the **largest** ceiling. The artifact wins.
- 🔴 **The README's "reachable whitelist (1,565)" is drugs, not diseases.** The phrasing sits next to disease-related items and is routinely misread; `candidate_whitelist_reachable.csv` is 1,565 candidate **drugs** (1,700 − 135).
- 🔴 **`a8_verify.py` G3 is vacuous.** It asserts no relation `startswith("DRG_DIS__")` — the *Neo4j underscore* spelling — in a file whose relations use the *canonical hyphen* spelling (`DRG-DIS__INDICATION`), so it can never fail regardless of leakage. Actual enforcement lives in `a8_emit_kge`'s Gates A/B and D1's absence assertion (M6). The spelling schism itself is M5's subject.

---

*Next: [M5 · The database, physically](M05-database-physically.md) — the four storage layers, composite relationship types, the hyphen/underscore schism, and the Neo4j operational footguns.*
