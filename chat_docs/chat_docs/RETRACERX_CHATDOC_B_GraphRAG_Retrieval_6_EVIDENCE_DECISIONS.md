# ReTraceRx — Conversation record: Phase B (Graph-RAG retrieval) — Part 6 of 12: evidence — decision files and decision content

Word-for-word material for the Phase B conversation record (Parts 1 to 5). Nothing here is new
analysis, and everything is reproduced as the chat left it.

| appendix | contents | part |
|---|---|---|
| **A** | Decision content: the retrieval contract in its stages and as a file; the corrections the how-to needed; the two JSON files that fix the metapath and the ranking weights, with their variants; the tier decision; the wording table of the evidence sentences; the metric definitions | 6 (this file) |
| **C** | Terminal output and results the user pasted (re-run checkpoints) | 7 and 8 |
| **D** | One-off commands | 9 |
| **E** | Texts that exist only as chat messages | 10, 11 and 12 |

(There is no Appendix B.) The thirteen scripts are **not** reprinted: the repository is their
source. They are described in §5.1 of Part 2. The status document and the findings report the chat
wrote are mapped in §5.2 of Part 2.

---

## Appendix A — Decision content

Inside the reproduced texts, [V], [I] and [U] have the project's meaning. Identifiers, relation
names and sources inside the contract examples are the chat's placeholders; they are not what the
store holds (Part 4, §8.5 #6).

### A1 — The how-to's contract shape, as the chat reproduced it (turn 9)

The Phase B how-to itself is not in the transcript (Part 5, §12.2). This is the reply to the
user's request to see the shape as it stood, whole.

````text
The contract as it currently stands in the Phase B how-to (disease-only, before the typed generalization):

```json
{
  "query_disease": {"text": "...", "curie": "MONDO:0005148"},
  "candidates": [
    {
      "drug_curie": "CHEMBL:...", "drug_name": "metformin", "kge_score": 0.83,
      "paths": [
        {
          "path_id": "p_9f2a...",                       // stable hash of the ordered triples
          "triples": [["CHEMBL:..","AFFECTS","NCBIGene:..."],
                      ["NCBIGene:..","GENE_ASSOCIATED_WITH_CONDITION","MONDO:0005148"]],
          "nl_evidence": "Metformin affects gene PRKAA1, which is associated with type 2 diabetes.",
          "sources": ["DGIdb", "OpenTargets"]           // provenance, for citations
        }
      ]
    }
  ]
}
```

Two notes before you build against it, both from your Phase A ground truth: the how-to's CURIE values here are colon-form display strings, but your B3 Cypher matches Neo4j on the **verbatim `id`** (`MONDO_0005148`, `CHEMBL_1431`) — so in practice you need both a graph-key field and this display field even in the disease-only version. And `path_id → triples` is the anchor the Phase C faithfulness verifier re-derives, so keep that mapping exact and stable whichever shape you freeze.
````

### A2 — A shape for disease or drug input — proposed, not adopted (turn 7)

The reply to the user's question at turn 6, whole. The user kept one direction at turn 10; the
contract file (App. A4) defers the two-direction shape to a later version.

````text
Generalize the anchor from disease-specific to a **typed query + typed candidates**, keeping the path machinery byte-for-byte identical (it's already direction-agnostic). Define this *now*, before C locks in — it's a version bump on the contract you just froze, and doing it later means reworking C.

```json
{
  "query": {
    "text": "metformin",
    "graph_id": "CHEMBL_1431",     // verbatim id — the B3 Cypher key
    "curie": "CHEMBL:1431",        // colon form — display only
    "kind": "drug"                 // "drug" | "disease"
  },
  "candidates": [
    {
      "graph_id": "MONDO_0005148",
      "curie": "MONDO:0005148",
      "name": "type 2 diabetes",
      "kind": "disease",           // always the opposite of query.kind
      "kge_score": 0.83,
      "paths": [
        {
          "path_id": "p_9f2a...",
          "triples": [["CHEMBL_1431","AFFECTS","NCBIGene_5562"],
                      ["NCBIGene_5562","GENE_ASSOCIATED_WITH_CONDITION","MONDO_0005148"]],
          "nl_evidence": "Metformin affects PRKAA1, associated with type 2 diabetes.",
          "sources": ["DGIdb","OpenTargets"]
        }
      ]
    }
  ]
}
```

The one change that matters: replace `query_disease` + `drug_curie`/`drug_name` with neutral, typed `query` / `candidates[].{graph_id,curie,name,kind}`. Everything else (`path_id`, `triples`, `nl_evidence`, `sources`) is unchanged — a drug→disease path and a disease→drug path are the same graph object, so the faithfulness verifier needs no edits.

Four asymmetries live in the *retrieval logic*, not the shape:

1. **Candidate restriction flips.** Disease-query → candidates restricted to the reachable whitelist (1,565 drugs). Drug-query → candidates are DIS nodes minus OBA (E5); there is no approval whitelist disease-side, and only ~2,466 diseases touch any drug, so that space is naturally small — reachability capping matters less.
2. **B3 `labelFilter` flips** — `/Drug` terminus for a disease query, `/Disease` for a drug query.
3. **Linker returns `kind`.** Resolve the input against both `link_dict_disease` and `link_dict_drug`; if a string matches both, return both with scores and let the agent disambiguate (your B2 low-confidence path).
4. **`score_pair(drug, disease)` is unchanged** — the KGE scores a (drug, disease) pair regardless of which end was typed, so the signature stays put.
````

### A3 — The shape that was adopted: proposal (turn 11) and the locked form (turn 13)

The proposal, whole. The user accepted its four changes at turn 12.

````text
Reading "original formulation" as the single-direction, disease-in / drug-candidates-out shape (correct me if you meant literal drug-as-input). Beyond the curie/graph_id split, four changes I'd make — each earns its place from prior work, nothing gold-plated:

```json
{
  "contract_version": "1.0",
  "query_disease": {
    "text": "...", "graph_id": "MONDO_0005148", "curie": "MONDO:0005148",
    "link_score": 0.91, "alternatives": []        // B2 low-confidence disambiguation
  },
  "candidates": [
    {
      "rank": 1,
      "drug_graph_id": "CHEMBL_1431", "drug_curie": "CHEMBL:1431", "drug_name": "metformin",
      "score": 0.79,                              // the composite B4 actually sorts on
      "kge_score": 0.83,                          // nullable; primary signal, not the sort key
      "support_count": 3, "specificity": 0.6,     // B4 components, for reproducibility
      "paths": [
        { "path_id": "p_9f2a...", "triples": [...], "nl_evidence": "...", "sources": ["DGIdb","OpenTargets"] }
      ]
    }
  ]
}
```

- **`link_score` + `alternatives` on the query.** B2's own watch-out says return top-k with scores when confidence is low so the agent disambiguates instead of silently linking wrong. The contract should carry that, or C can't act on it.
- **Expose the composite `score` and its components; pre-sort by it; add `rank`.** Right now only `kge_score` is visible, but B4 ranks on `kge + support + specificity`. B4 says log the exact scoring for reproducibility, and B7's recall@K and D's harness both need the ordering to be explicit, not implied.
- **`kge_score` nullable.** A8 established that reachability/transductivity mean not every surfaced drug is scoreable — document null semantics rather than defaulting to 0 (which silently sinks a candidate to the bottom).
- **`contract_version` + `sources` (plural, consistently).** Version-stamp so you can iterate contents while C pins the shape; and standardize on the list-valued `sources` (matches A2's `sources_direct`) — the how-to slips into singular `source` in the DoD.

I'd stop there. Per-path `hops`/hub flags are tempting but B4 explicitly warns against over-engineering the MVP ranker.
````

The reply of turn 13, whole.

````text
Locked. Phase B retrieval contract **v1.0**, disease-in / drug-candidates-out:

```json
{
  "contract_version": "1.0",
  "query_disease": {
    "text": "...", "graph_id": "MONDO_0005148", "curie": "MONDO:0005148",
    "link_score": 0.91, "alternatives": []
  },
  "candidates": [
    {
      "rank": 1,
      "drug_graph_id": "CHEMBL_1431", "drug_curie": "CHEMBL:1431", "drug_name": "metformin",
      "score": 0.79,
      "kge_score": 0.83,
      "support_count": 3, "specificity": 0.6,
      "paths": [
        { "path_id": "p_9f2a...", "triples": [["CHEMBL_1431","AFFECTS","NCBIGene_5562"],
                                              ["NCBIGene_5562","GENE_ASSOCIATED_WITH_CONDITION","MONDO_0005148"]],
          "nl_evidence": "...", "sources": ["DGIdb","OpenTargets"] }
      ]
    }
  ]
}
```

Frozen semantics, so B and C agree without re-litigating:
- `graph_id` = Neo4j/B3 key (verbatim); `curie` = display only.
- `candidates` arrive **pre-sorted by `score` desc**; `rank` mirrors that order.
- `score` is the B4 composite (the sort key); `kge_score` is the primary signal but **nullable** — `null` = unscoreable (A8 reachability/transductive), never coerce to 0.
- `path_id → triples` exact and stable (Phase C verifier re-derives it).
- `sources` always a list; `alternatives` empty unless B2 link confidence is low.

Shape is fixed at v1.0; iterate contents freely and bump the version only if a field changes. I'll build B2–B5 to emit exactly this. Want it as a committable `docs/retrieval_contract_v1.md` (schema + these notes) so C has a single source of truth to pin against?
````

### A4 — `retrieval_contract_v1.md`, the contract as a file (turn 15)

The file as written, whole. Its place in the repository is `docs/retrieval_contract_v1.md`. The
chat did not change it afterwards; the date in its change log was left open. The JSON Schema inside
it is the one cut out to `docs/retrieval_contract_v1.schema.json` at turn 101 (App. D17).

````markdown
# ReTraceRx — Retrieval Contract v1.0

**Status:** FROZEN (shape). **Direction:** disease-in / drug-candidates-out.
**Producer:** Phase B (`retrieve_candidates`). **Consumer:** Phase C (agent + faithfulness verifier), Phase D harness.

This is an **interface contract**, not an output format to be discovered. B emits exactly this;
C is built against it. The *shape* is fixed at v1.0 — iterate contents (ranking, path counts, K,
evidence phrasing) freely, and bump `contract_version` only if a field is added, removed, renamed,
or changes type.

---

## Shape (annotated example)

```json
{
  "contract_version": "1.0",
  "query_disease": {
    "text": "type 2 diabetes",          // the raw user string, verbatim
    "graph_id": "MONDO_0005148",         // Neo4j key (verbatim id) — what B3 Cypher matches on
    "curie": "MONDO:0005148",            // colon-form CURIE — DISPLAY ONLY
    "link_score": 0.91,                  // B2 linker confidence in [0,1]
    "alternatives": []                   // populated only when link confidence is low (see below)
  },
  "candidates": [
    {
      "rank": 1,                         // 1-based; mirrors sort order exactly
      "drug_graph_id": "CHEMBL_1431",    // Neo4j key (verbatim id)
      "drug_curie": "CHEMBL:1431",       // display only
      "drug_name": "metformin",
      "score": 0.79,                     // B4 composite — THE sort key
      "kge_score": 0.83,                 // primary signal; NULLABLE (see semantics)
      "support_count": 3,                // # independent paths (B4 component)
      "specificity": 0.6,                // path-quality term (B4 component)
      "paths": [
        {
          "path_id": "p_9f2a1b3c4d",     // stable hash of the ordered triples
          "triples": [
            ["CHEMBL_1431", "AFFECTS", "NCBIGene_5562"],
            ["NCBIGene_5562", "GENE_ASSOCIATED_WITH_CONDITION", "MONDO_0005148"]
          ],
          "nl_evidence": "Metformin affects PRKAA1, which is associated with type 2 diabetes.",
          "sources": ["DGIdb", "OpenTargets"]
        }
      ]
    }
  ]
}
```

---

## Frozen semantics

| Field | Rule |
|---|---|
| `graph_id` / `drug_graph_id` | The **verbatim** OptimusKG `id` (underscore form). The only key Neo4j and B3 match on. Never substitute the display CURIE here. |
| `curie` / `drug_curie` | Colon-form CURIE for display/citation only. Never used as a graph key. |
| `candidates` order | **Pre-sorted by `score` descending.** Consumers must not re-sort to interpret rank. |
| `rank` | 1-based, mirrors the sorted order. `rank == index+1`. |
| `score` | The B4 composite (`0.6·kge + 0.3·min(support,5)/5 + 0.1·specificity`, current MVP weights). This is the sort key. |
| `kge_score` | Primary signal but **nullable**. `null` = the drug is unscoreable by the KGE (A8 reachability / transductive missing-entity). **Never coerce `null` to 0** — 0 silently sinks a candidate; `null` says "no score exists." A `null`-KGE candidate can still rank on path support. |
| `support_count`, `specificity` | B4 components, surfaced for reproducibility (B4: log the exact scoring). |
| `path_id` → `triples` | Deterministic, exact, stable. The Phase C faithfulness verifier **re-derives `path_id` from `triples`** to confirm the model didn't cite a fabricated path. Do not change the hashing without a version bump. |
| `triples` | Ordered list of `[head_graph_id, RELATION, tail_graph_id]`, all verbatim graph ids, RELATION = the composite `LABEL__RELATION` type (50 surviving types, A3 Step 5). |
| `sources` | **Always a list** (matches A2 `sources_direct`), even with one element. Carried for citation. |
| `alternatives` | Empty by default. When `link_score` is low, B2 returns competing `{text, graph_id, curie, link_score}` objects here so the agent can disambiguate instead of the retriever silently linking wrong. |

---

## JSON Schema (for programmatic validation)

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "ReTraceRx Retrieval Contract v1.0",
  "type": "object",
  "required": ["contract_version", "query_disease", "candidates"],
  "properties": {
    "contract_version": {"const": "1.0"},
    "query_disease": {
      "type": "object",
      "required": ["text", "graph_id", "curie", "link_score", "alternatives"],
      "properties": {
        "text": {"type": "string"},
        "graph_id": {"type": "string"},
        "curie": {"type": "string"},
        "link_score": {"type": "number", "minimum": 0, "maximum": 1},
        "alternatives": {
          "type": "array",
          "items": {
            "type": "object",
            "required": ["text", "graph_id", "curie", "link_score"],
            "properties": {
              "text": {"type": "string"},
              "graph_id": {"type": "string"},
              "curie": {"type": "string"},
              "link_score": {"type": "number", "minimum": 0, "maximum": 1}
            }
          }
        }
      }
    },
    "candidates": {
      "type": "array",
      "items": {
        "type": "object",
        "required": ["rank", "drug_graph_id", "drug_curie", "drug_name",
                     "score", "kge_score", "support_count", "specificity", "paths"],
        "properties": {
          "rank": {"type": "integer", "minimum": 1},
          "drug_graph_id": {"type": "string"},
          "drug_curie": {"type": "string"},
          "drug_name": {"type": ["string", "null"]},
          "score": {"type": "number"},
          "kge_score": {"type": ["number", "null"]},
          "support_count": {"type": "integer", "minimum": 0},
          "specificity": {"type": "number"},
          "paths": {
            "type": "array",
            "items": {
              "type": "object",
              "required": ["path_id", "triples", "nl_evidence", "sources"],
              "properties": {
                "path_id": {"type": "string"},
                "triples": {
                  "type": "array",
                  "items": {
                    "type": "array",
                    "minItems": 3, "maxItems": 3,
                    "items": {"type": "string"}
                  }
                },
                "nl_evidence": {"type": "string"},
                "sources": {"type": "array", "items": {"type": "string"}}
              }
            }
          }
        }
      }
    }
  }
}
```

---

## Versioning policy

- **v1.0 shape is frozen.** C pins to `contract_version == "1.0"`.
- Content tuning (weights, K, M paths/candidate, phrasing) does **not** change the version.
- Any field add/remove/rename/type-change → new version (`1.1`, `2.0`) + a migration note here.
- The typed / bidirectional generalization (drug-in *or* disease-in) is a **known future v2.0**, deliberately deferred; do not retrofit it into v1.0.

## Change log

| version | date | change |
|---|---|---|
| 1.0 | (freeze date) | Initial frozen shape. Adds `contract_version`, `link_score`/`alternatives`, composite `score`+`rank`, nullable `kge_score`, `graph_id`/`curie` split, list-valued `sources` over the how-to draft. |
````

### A5 — Corrections the how-to needed (turns 1 and 35)

For B1 — the opening of the reply of turn 1, up to the steps.

```text
I've now got the ground truth from the Phase A record. Before the steps, one thing matters a lot: **the Phase B how-to's B1 code references columns and paths that don't exist in your actual Phase A output.** If you run it verbatim it will throw immediately. Here are the corrections B0/B1 must apply (Phase A `RETRACERX_PHASE_A_STATUS_COMPLETED.md` §4/§5 wins over the how-to):

| How-to (draft) | Your real Phase A artifact | Why it matters |
|---|---|---|
| `data/canon_nodes.parquet` | `data/canon/canon_nodes.parquet` | Wrong path → `FileNotFoundError`. |
| `category == "Disease"` | `label == "DIS"` (drug = `"DRG"`) | Column is `label`; values are 3-letter codes, not "Disease". |
| `id_curie` | `id` (verbatim, never renamed — decision D4) | Neo4j keys on `id`; there is no `id_curie` column or property. |
| synonyms in a `text` column | synonyms live inside `properties_json` (a verbatim JSON string); promoted columns are `name`, `id_prefix/local/norm`, `inchi_key`, `umls_cui`, `symbol`, `umls_cui_xrefs`, `xref_vocabs` | There is no `text`/`synonym` column to select. |
| (no filter) | exclude `OBA` disease nodes (erratum E5): DIS is an ontology merge, ~30% aren't diseases; A6 already excludes OBA (`NOT id STARTS WITH 'OBA'`) → its 25,348-row `disease_xwalk` | Linking to biological-attribute nodes produces wrong candidates. |

One more consequence that ripples into B2/B3: **the contract's display CURIE (`MONDO:0005148`, colon form) is not the graph key.** Neo4j (A3) stores nodes keyed on the *verbatim* `id` (underscore form, e.g. `MONDO_0005148`). So B1 must carry **both** — the `graph_id` your B3 Cypher matches on, and a colon-form `curie` for the contract JSON. (Your B3 Cypher also needs `{id: $disease_curie}`, not `{id_curie: ...}`, but that's a B3 fix.)
```

For B3 — the opening of the reply of turn 35, up to the steps.

```text
B3 is where the linker's output stops being a JSON block and starts driving Neo4j: given the disease `graph_id` from B2, find **metapaths** (typed templates for a path, e.g. Disease→Gene→Drug — they constrain which node/edge types a walk may use) through the leakage-filtered graph that terminate on a whitelisted drug. The how-to's B3 Cypher, run verbatim, fails on your graph — here are the corrections it needs against your actual Phase A schema:

| How-to (draft) | Your real graph | Why |
|---|---|---|
| `{id_curie: $disease_curie}` | `{id: $disease_curie}`, value = verbatim `graph_id` (`MONDO_0005148`) | Neo4j keys on `id` (D4); `id_curie` doesn't exist. B2 already returns this as `graph_id`. |
| `relationshipFilter: "GENE_ASSOCIATED_WITH_CONDITION\|AFFECTS\|..."` (bare relations) | composite **`LABEL__RELATION`** types (e.g. `GEN_DIS__GENE_ASSOCIATED_WITH_CONDITION`) | A3/D13: relationship TYPE is composite (50 surviving). Bare relation names aren't the graph's types. |
| `labelFilter: "/Drug"` | `labelFilter: "/DRG"` | Node labels are the 3-letter codes (`DRG`), not "Drug". |
| `drug.id_curie IN $whitelist` | `drug.id IN $whitelist`, using **`candidate_whitelist_reachable.csv` (1,565)** | D35/C-3: exclude the 135 DIS-unreachable drugs — they can never yield a path; the raw 1,700 just inflates the denominator. |
| `size((n)--())` for degree | `COUNT { (n)--() }` | `size((n)--())` was removed in Neo4j 5. |

And two facts that don't come from the how-to at all: the **actual relation names are unknown to us** — the how-to says "substitute the real types from your census," so B3 must *discover* them, not guess; and **`sources` for B5 aren't in Neo4j** (D15 — the store carries no provenance), so B5 will join back to `canon_edges`, and B3 just needs to return enough to reconstruct each edge.

So B3 is three scripts, in the project's discover→freeze→use pattern.
```

Both tables were written before the store's types were listed at turns 60–62 (App. C18, C19); the
composite type shown as an example in the second table is not among them.

### A6 — `b3_metapath.json` as first written: 31 composite types, three hops (turn 63)

The file as presented at turn 63, whole. It did not reach the box at that turn (Part 4, §8.1 F5).
The form created on the box at turn 71 is the heredoc of App. D14: the same 31 types and the same
four values, without the `_comment` key.

```json
{
  "_comment": "Explicit composite-type metapath for DRG->GEN->...->DIS repurposing. Built from the real b3_rel_types.json vocabulary. Ontology (PARENT/IS_A), drug-drug, ADR, and EXP edges deliberately excluded.",
  "composite_types": [
    "DRG_GEN__TARGET", "DRG_GEN__INHIBITOR", "DRG_GEN__AGONIST", "DRG_GEN__ANTAGONIST",
    "DRG_GEN__ACTIVATOR", "DRG_GEN__MODULATOR", "DRG_GEN__POSITIVE_MODULATOR",
    "DRG_GEN__NEGATIVE_MODULATOR", "DRG_GEN__ALLOSTERIC_ANTAGONIST",
    "DRG_GEN__POSITIVE_ALLOSTERIC_MODULATOR", "DRG_GEN__NEGATIVE_ALLOSTERIC_MODULATOR",
    "DRG_GEN__PARTIAL_AGONIST", "DRG_GEN__INVERSE_AGONIST", "DRG_GEN__BINDING_AGENT",
    "DRG_GEN__BLOCKER", "DRG_GEN__OPENER", "DRG_GEN__RELEASING_AGENT",
    "DRG_GEN__STABILISER", "DRG_GEN__CARRIER", "DRG_GEN__DEGRADER",
    "DRG_GEN__ENZYME", "DRG_GEN__SUBSTRATE", "DRG_GEN__TRANSPORTER",
    "GEN_GEN__INTERACTS_WITH", "PWY_GEN__INTERACTS_WITH", "BPO_GEN__INTERACTS_WITH",
    "CCO_GEN__INTERACTS_WITH", "MFN_GEN__INTERACTS_WITH",
    "DIS_GEN__ASSOCIATED_WITH", "PHE_GEN__ASSOCIATED_WITH", "DIS_PHE__PHENOTYPE_PRESENT"
  ],
  "min_level": 2,
  "max_level": 3,
  "limit": 500,
  "timeout_s": 30
}
```

### A7 — The tier decision (turn 75)

The reply to the user's instruction of turn 74, whole. The `edge_tier` field it announces is not
in the contract (Part 4, §8.5 #25).

```text
Logged — B3 metapath decision:

**Tier 1 (mechanism-of-action, primary):** `DRG_GEN__TARGET`, `INHIBITOR`, `AGONIST`, `ANTAGONIST`, `ACTIVATOR`, `MODULATOR`, `POSITIVE_MODULATOR`, `NEGATIVE_MODULATOR`, `ALLOSTERIC_ANTAGONIST`, `POSITIVE_ALLOSTERIC_MODULATOR`, `NEGATIVE_ALLOSTERIC_MODULATOR`, `PARTIAL_AGONIST`, `INVERSE_AGONIST`, `BINDING_AGENT`, `BLOCKER`, `OPENER`, `RELEASING_AGENT`, `STABILISER`, `DEGRADER` — plus the bridge/terminus edges `GEN_GEN__INTERACTS_WITH`, `PWY_GEN__INTERACTS_WITH`, `BPO_GEN__INTERACTS_WITH`, `CCO_GEN__INTERACTS_WITH`, `MFN_GEN__INTERACTS_WITH`, `DIS_GEN__ASSOCIATED_WITH`, `PHE_GEN__ASSOCIATED_WITH`, `DIS_PHE__PHENOTYPE_PRESENT`.

**Tier 2 (ADME / pharmacokinetic, demoted):** `DRG_GEN__TRANSPORTER`, `CARRIER`, `SUBSTRATE`, `ENZYME` — these encode drug handling, not disease mechanism (the SLCO2B1 recurrence across valproic acid / prasterone / quercetin was the tell).

**Open (B4 to resolve):** whether Tier 2 is *excluded* from the metapath or *retained but specificity-penalized* in ranking. Leaning toward retain-and-penalize so the evidence still surfaces when a drug has no Tier-1 path, but that's a B4 call.

I'll carry this into B4 — the tiering becomes an input to the specificity term, and I'll add an `edge_tier` field so B4/B5 can weight and label paths by tier.
```

### A8 — `b4_config.json`: the ranking weights (turn 91)

The file as written, whole. It overrides the constants of `b4_rank.py` (Part 2, §5.1). All three
evaluations ran with it.

```json
{
  "_comment": "disease_cold weights: KGE demoted because Phase D D5(b) proved it is at chance on this split (AUROC 0.44, CI spans 0.5). Graph evidence (support + specificity) leads. Revisit per-split after B7 recall.",
  "W_KGE": 0.2,
  "W_SUP": 0.4,
  "W_SPEC": 0.4,
  "SUP_CAP": 5,
  "TIER2_PENALTY": 0.5,
  "TOP_K": 20,
  "TOP_M": 3,
  "DEFAULT_SPLIT": "disease_cold"
}
```

### A9 — "Option 2": the metapath with four bridge types removed (turn 113), and the final state

The file as the heredoc of turn 113 wrote it to the box: 27 types, three hops, 90 seconds.

```json
{
  "composite_types": [
    "DRG_GEN__TARGET","DRG_GEN__INHIBITOR","DRG_GEN__AGONIST","DRG_GEN__ANTAGONIST",
    "DRG_GEN__ACTIVATOR","DRG_GEN__MODULATOR","DRG_GEN__POSITIVE_MODULATOR",
    "DRG_GEN__NEGATIVE_MODULATOR","DRG_GEN__ALLOSTERIC_ANTAGONIST",
    "DRG_GEN__POSITIVE_ALLOSTERIC_MODULATOR","DRG_GEN__NEGATIVE_ALLOSTERIC_MODULATOR",
    "DRG_GEN__PARTIAL_AGONIST","DRG_GEN__INVERSE_AGONIST","DRG_GEN__BINDING_AGENT",
    "DRG_GEN__BLOCKER","DRG_GEN__OPENER","DRG_GEN__RELEASING_AGENT",
    "DRG_GEN__STABILISER","DRG_GEN__CARRIER","DRG_GEN__DEGRADER",
    "DRG_GEN__ENZYME","DRG_GEN__SUBSTRATE","DRG_GEN__TRANSPORTER",
    "PWY_GEN__INTERACTS_WITH",
    "DIS_GEN__ASSOCIATED_WITH","PHE_GEN__ASSOCIATED_WITH","DIS_PHE__PHENOTYPE_PRESENT"
  ],
  "min_level": 2, "max_level": 3, "limit": 500, "timeout_s": 90
}
```

The draft of the same file in the assistant's sandbox carried a comment key that is not in the
heredoc:

```text
"_comment": "Option 2: 3-hop allowed ONLY through the sparse pathway layer. The dense gene-gene/BPO/CCO/MFN INTERACTS_WITH bridges are REMOVED (they caused 3-hop explosion across the EFO_0007xxx band, B7). PWY_GEN retained as the pathway route. Reinstate the others only with per-hop restriction if B7 recall demands it."
```

**Final state.** At turn 115 a one-off command set `max_level` to 2 (App. D19). From then on the
file on the box holds the 27 types above with `"min_level": 2, "max_level": 2, "limit": 500,
"timeout_s": 90` — the state in which the three evaluations ran (App. C42, C43, C46, C47). The
chat never printed the file in that state; the values follow from the commands and from the
header line of App. C42 **[I]**.

### A10 — The wording of the evidence sentences and the path identifier (turn 95)

A listing made from the text of `b5_serialize.py` as written at turn 95 — the phrase table is a
dictionary in the script, the two recipes are its functions. The listing is the documenter's; the
phrases are the script's, word for word.

```text
relation                          phrase placed between the two node names (path order: nearer the disease first)
ASSOCIATED_WITH                   "is associated with"
INTERACTS_WITH                    "interacts with"
PHENOTYPE_PRESENT                 "presents phenotype"
TARGET                            "is a target of"
INHIBITOR                         "is inhibited by"
AGONIST                           "is agonised by"
ANTAGONIST                        "is antagonised by"
ACTIVATOR                         "is activated by"
MODULATOR                         "is modulated by"
POSITIVE_MODULATOR                "is positively modulated by"
NEGATIVE_MODULATOR                "is negatively modulated by"
POSITIVE_ALLOSTERIC_MODULATOR     "is positively allosterically modulated by"
NEGATIVE_ALLOSTERIC_MODULATOR     "is negatively allosterically modulated by"
ALLOSTERIC_ANTAGONIST             "is allosterically antagonised by"
PARTIAL_AGONIST                   "is partially agonised by"
INVERSE_AGONIST                   "is inverse-agonised by"
BLOCKER                           "is blocked by"
OPENER                            "is opened by"
BINDING_AGENT                     "is bound by"
RELEASING_AGENT                   "is released by"
STABILISER                        "is stabilised by"
DEGRADER                          "is degraded by"
CARRIER                           "is carried by"
TRANSPORTER                       "is transported by"
ENZYME                            "is enzymatically processed by"
SUBSTRATE                         "is a substrate of"
any other relation                "is linked (<relation in lower case, underscores as spaces>) to"

sentence for a path:  "<name> <phrase> <name>; <name> <phrase> <name>."   (a node without a name is shown by its id)
path identifier:      "p_" + the first 10 hexadecimal digits of the SHA-1 of the ordered triples written as
                      compact JSON (separators "," and ":", non-ASCII characters kept), UTF-8 encoded
```

### A11 — The metric definitions of `b7_eval.py` (turn 103)

From the header comment of the script as written at turn 103.

```text
Metrics (all reported; each answers a different question):
  * coverage_ceiling   — fraction of true drugs that are even IN the reachable whitelist.
                         A true drug outside it CANNOT be returned (D-D14) — a data
                         property, not a model failure. This is the hard cap on raw recall.
  * pool_recall        — true drug found at ANY rank (did B3 retrieve it at all?). The
                         retriever's own ceiling, independent of B4 ranking.
  * recall@K           — true drug in the top-K after B4 ranking. The deployed metric.
                         pool_recall - recall@K = ranking loss (found but ranked > K).
  Each is reported over ALL positives and over the REACHABLE subset (the retriever's
  actual reach). The reachable-subset recall@K is the honest retrieval-quality number.
```
