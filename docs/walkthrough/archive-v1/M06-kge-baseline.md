# M6 · The KGE baseline (D1/D2) — the floor the agent is measured against

> **ReTraceRx walkthrough, module 6 of 12.** Prev: [M5 · The database, physically](M05-database-physically.md) · Next: [M7 · Retrieval & the contract](M07-retrieval-and-contract.md).

---

## Big picture

Before you can claim an LLM agent adds anything, you need the strongest *non-LLM* link predictor on the same data: a **knowledge-graph embedding (KGE)** model. For a life-sciences reader: a KGE learns a vector for every node and every relation such that true triples score higher than corrupted ones — RotatE, the model used here, represents each relation as a rotation in complex space. Trained on the graph plus known train-split indications, it can then score "drug X —INDICATION→ disease Y?" for any pair it has seen the entities of. It is the project's floor, and characterizing it honestly (it turns out to be *at chance* on the splits that matter — M10) is half the evaluation's meaning.

This phase runs **before Phase B** (M2's first inversion): the B4 ranker consumes the trained model as a feature.

## Concept 1: the controlled asymmetry — the KGE sees train indications, the agent sees none

The filtered graph has zero drug–disease edges (M4), so a KGE trained on it alone has no indication relation to learn. D1 therefore **reconstructs indications from the removal ledger** (`removed_edge_ids.csv`) and gives the model back *train-split-only* indications (decision D-D1). The agent's retrieval graph stays fully stripped. The asymmetry is fair by the only criterion that matters: **neither system ever sees a test pair.**

Assembly, per split: pull the 57,601 raw `DRG-DIS / INDICATION` rows from the ledger → apply the disease collapse **before** splitting (22 alternate ids rewritten, 41 duplicates merged → 57,560; skipping this would let a held-out pair re-enter training under an alternate disease id — the same leakage class A7's gate G5 guards) → exclude the split's test material → concatenate with the 21,728,106 mechanism triples.

## Concept 2: split-aware exclusion — "cold" means entity-level, not pair-level

What gets excluded from training differs by split, and getting this wrong quietly voids the zero-shot claim (erratum ED4):

- **random**: drop only the exact held-out (drug, disease) pairs — **693** indications removed.
- **drug_cold / disease_cold**: drop **every** indication touching a held-out drug / disease — **5,493 / 5,707** removed.

Pair-level exclusion on a cold split would leave relation-level signal about the held-out entity in training — the model would not be "cold" at all. The ~8× difference in removed edges *is* the zero-shot enforcement, visible in the meta files: train indications kept = 56,867 / 52,067 / 51,853 (random / drug_cold / disease_cold).

## Concept 3: transduction, inverses, and the two kinds of "unscoreable"

- **Transductive means vocabulary-bound**: a KGE can only score entities it saw in training. Test pairs whose drug or disease is absent from the training vocabulary can't be placed in the test factory at all: **5 / 13 / 1** pairs per split. This is a *different, smaller* set than the topological ceiling from M4 (**20 / 16 / 23** unreachable-drug pairs) — the transductive set is a strict subset, and the evaluation must apply the *A8* figure as the recall cap, identified by whitelist membership (D-D6). Same lesson as "edgeless": attach the scope to every count.
- **Inverse triples**: layer 4 stores undirected edges once (M5); symmetry is realized at train time with PyKEEN's `create_inverse_triples=True`. That's also what lets evaluation rank *drugs for a disease* — it uses the learned inverse of the indication relation. Hence the factories report **102 relations**: (50 mechanism + 1 indication) × 2.
- **One model per split, one provenance**: each split's model is trained from the D1-saved factories (`TriplesFactory.from_path_binary` — never rebuilt, or the entity map could shift under the test factory) and that single `trained_model.pkl` is *also* the `score_pair` tool B4 uses (D-D10). No second copy is ever trained.

## Technical detail

**The GD1 gate (4/4, per split)** — the pattern from M4 applied to training data: (1) zero held-out pairs in train (leakage); (2) `DRG-DIS__INDICATION` present in the relation vocabulary (learnable); (3) `21,728,106 + train_indications = train total`, exactly (no silent row loss on concat); (4) collapse applied before the split.

**Training config (`d2_train_kge.py`)**: RotatE, `embedding_dim=256`, Adam `lr=1e-3`, basic negative sampler (`num_negs_per_pos=1`), sLCWA regime, `random_seed=42`, CUDA. Early stopping on a **5,000-triple validation set carved from train** — manually, via `randperm` + `clone_and_exchange_triples(create_inverse_triples=True)`, because `TriplesFactory.split()` silently drops the inverse-triples flag (failure D2-1). Patience 3, checked every 10 epochs, `relative_delta=0.002` on MRR; checkpoints every 10 epochs; the saved model is the best-epoch weights. All three splits converged to loss ≈ 0.044; the cold splits took ~4–4.6 h each.

**What the pipeline's own metrics mean**: PyKEEN's built-in MRR/Hits are **smoke metrics** — they rank against all ~190k entities, unfiltered and unstratified — recorded in `d2_meta.json` as training health only (D-D11). The project number is D3/D4 (M10). The STATUS additionally warns the smoke rows aren't comparable across splits: `random`'s was recomputed on its 727 test triples, the cold splits' are the stopper's readings on their validation carve.

**Verification**: `d2_verify_ranking.py` is a plumbing check for one disease — head prediction via `predict_target(tail=disease, relation=IND)`, filtered to the 1,565 — proving the model, factory, and whitelist wire together before any real evaluation. `check_a8_reachability.py` exists as archaeology: D1 originally read a nonexistent key (`unreachable_positives`) from `a8_reachability.json`, which fell through to a **silent ceiling of 0** (ED2); the real key is `holdout_unreachable_by_split`, holding counts, not id lists.

## Files to read

1. `scripts/d1_assemble_kge_data.py` — relation derivation, collapse-before-split, split-aware exclusion, the GD1 assertions.
2. `artifacts/kge_data/<split>/d1_meta.json` — the per-split facts (indication counts, unscoreable pairs); the authoritative source for the relation string.
3. `scripts/d2_train_kge.py` — config, the validation carve, checkpointing.
4. `artifacts/kge_rotate_<split>/d2_meta.json` + `results.json` — what actually ran (see first callout).
5. `scripts/d2_verify_ranking.py` and `scripts/check_a8_reachability.py` — the plumbing checks.

## Discrepancy callouts

- 🔴 **The training script's defaults are not what was run.** `d2_train_kge.py` defaults to 50 epochs / batch 4,096; the shipped models were trained at **300 epochs / batch 8,192** (recorded only in `d2_meta.json`). Re-running with defaults will produce different (weaker) models than the committed artifacts while appearing to succeed. If you retrain, read `d2_meta.json` first and pass the real values.
- ⚠ **The `random` model is a checkpoint recovery** (failure D2-3, recorded): a save-time `NameError` struck *after* training finished; the model was rebuilt from the epoch-60 best checkpoint (`d2_meta.json` says `recovered_from`). Functionally equivalent, but its meta has a different shape than the other two — and the best-epoch for `disease_cold`/`drug_cold` was never transcribed ([U] in the STATUS; recoverable from the PyKEEN checkpoints if ever needed).
- ⚠ **The Phase D STATUS is a living doc with visible seams**: its D1 section says `drug_cold` was "not built (deferred, optional)" while its own D2/D3 tables include all three splits — `drug_cold` was built later, and the artifacts (`kge_rotate_drug_cold/`) are the proof. Trust the tree.
- ⚠ **ED2/ED3 (recorded)**: the wrong-accessor-key failure and the reversed ceiling order in prose both live here historically — covered in M4; `check_a8_reachability.py` is their fossil.

---

*Next: [M7 · Retrieval & the contract (B1–B7)](M07-retrieval-and-contract.md) — the three-layer linker, the 2-hop metapath and why 3-hop was intractable, the composite ranker, and the frozen contract v1.0.*
