# ReTraceRx — Phase D Status & Completion Record

**Living document.** Updated at the end of every sub-stage. Read alongside
`ReTraceRx_PhaseD_Baseline_Evaluation_HowTo_v2.md` — the how-to says *how*, this says *what is
true now*. Where they disagree, **this document wins** and the how-to is out of date. Where *this*
document and `RETRACERX_PHASE_A_STATUS_COMPLETED.md` disagree on any frozen Phase A fact, **the Phase A
record wins** (it is the upstream source of truth; Phase D only consumes its artifacts).

*Phase D is now KGE **and** agent/ungrounded/graph-RAG complete through D6: on
novel Stratum-A recovery all systems are statistically indistinguishable at chance
(retrieval ceiling), and the grounded agent's contribution is faithfulness
(100% citation verification, gap 0.74–0.77) plus calibrated abstention — with
blinded plausibility (D5(d)) the one remaining deferred cell.*

| | |
|---|---|
| **Last updated** | end of Phase C |
| **Stages complete**  | `D0 · **D1**` `D2` (train), `D3` (evaluate) `D4` harness · `D5(b)` discrimination · `D7` bootstrap CIs · `D8` error analysis · D5(b) · `*`D5(c) hallucination · D6 recovery+faithfulness matrix · D-D22 paired report`*` · `D7 · D8`|
| **Scope** | "All system columns landed. Ungrounded-LLM and grounded-agent columns complete (Phase C); D5(c) complete; **D6 recovery + faithfulness/abstention complete**; paired significance (D-D22) computed. **D5(d) plausibility deferred** to the recovery>chance iteration (C7 parked)." |
| **Depends on** | Phase A **COMPLETE** (`A0…A8`); consumes the frozen `data/holdout/` bundle, `kge_triples.tsv` (**21,728,106**), and the A6/A8 reachability + collapse artifacts |
| **Toolchain** | `pykeen==1.11.1`, `polars==1.42.1`, `torch==2.13.0`+CUDA 13, seed frozen `20260727` (splits) / `42` (training, D2) |
| **Metric of record** | "`plus_true` Stratum-A adopted as the capability metric for the agent comparison (D6/paired); `whitelist` retained for deployment framing. Final metric of record still confirmed at report time." |
| **Next** | "Phase B + Phase C complete. Next = report writeup (C9/C10) and the **C7 blinded-plausibility run** once 3-hop retrieval (next iteration) lifts recovery off chance." |

### Confidence tags (used throughout)

| tag | meaning |
|---|---|
| **[V]** | Verified — measured by a script in this repo against real data |
| **[I]** | Inferred from verified data, not executed |
| **[U]** | Unverified — depends on work not yet done |

### Update convention

At the end of each sub-stage, edit **§1** (status board), **§3** (decisions), **§4** (facts),
**§5** (artifacts), **§6** (errata), **§7** (open items), **§8** (failure log), **§10** (changelog).
Never delete a superseded row — mark it `SUPERSEDED` with a pointer. The value of this document is
that it records what was believed as well as what is true.

---

## 1. Status board

| stage | state | deliverable | gate |
|---|---|---|---|
| **D0** Inputs & Definition of Done | ✅ complete | frozen-input inventory verified present (§below) | manual (all artifacts exist) |
| **D1** Assemble the KGE data | ✅ **complete** | `artifacts/kge_data/{random,disease_cold}/{train_factory,test_factory,d1_meta.json}` | **GD1 checks 4/4** — leakage assertion, IND-in-vocab, mech+train_ind reconciliation, collapse-applied (see §4) |
| **D2** Train the KGE model | ✅ **complete** | `artifacts/kge_rotate_{random,disease_cold,drug_cold}/trained_model.pkl` (RotatE, dim 256, early-stopped) | inverse triples present; all three converged to loss ≈ 0.044 |
| **D3** Stratified, reachability-capped eval | ✅ **complete** | `artifacts/d3_eval/d3_metrics_<split>_<mode>.json` + per-query CSVs, `plus_true` **and** `whitelist` | Stratum-C checksum **ok on all 3 splits**; A+B+C reconciles to positives |
| **D4** Shared harness | ✅ **complete (all rankers)** | `evaluate(ranker, split, mode)`; `d4_perquery_<ranker>_<mode>.csv` | grounded_agent, ungrounded_llm, and graph_rag injected via `c5_run.py` (harness byte-identical, D-D9/D-C9); KGE still reproduces D3 to the digit; mock = chance floor. |
| **D5** Metrics |  🔶 **partial** — *"(a) ✅ (b) ✅ **(c) ✅ hallucination (D-D24; gap 0.74–0.77, citation_failure 0)**; (d) plausibility **⏸ deferred** (C7 parked)."* | `d5b_discrimination_<split>.json` (AUROC/AUPRC + CIs) | held-out positives vs frozen holdout negatives; vocab-filtered |
| **D6** Ablation matrix | 🔶 **recovery + faithfulness complete** | matrix × system × split × stratum | systems × split × stratum matrix built (D-D25); recovery all-indistinguishable on Stratum-A, differentiation on faithfulness/abstention. Plausibility column ⏸ deferred (D5(d)) |
| **D7** Statistical rigor | ✅ **complete** | `d7_percell_ci.csv`, `d7_paired_*` | paired report comparison done — agent vs {kge, graph_rag, ungrounded} Stratum-A ΔMRR with CIs (D-D22); all non-degenerate CIs include 0. |
| **D8** Error analysis | ✅ **KGE + agent** | `d8_ranking_miss_by_stratum.csv`, `d8_ceiling_buckets.csv` | agent columns now populable: faithfulness (D5(c)) and a new **abstention** bucket (2–6%); reasoning/hallucination buckets available from `c3`/`c8`. |

**Phase D Definition of Done — current state** *(from how-to D0)*

| item | state |
|---|---|
| KGE data assembled (mechanism ∪ train-indications; test = held-out indications; inverse triples) | ✅ D1 — `random` + `disease_cold` built and gated; no test pair leaks into train |
| KGE trained (composite relations + inverses, reachable-whitelist candidates) | ✅ D2 |
| Circularity-stratified Hits@k/MRR on `random` + `disease_cold` | ✅ D3 |
| Shared harness scoring all systems on the identical holdout | ✅ D4 |
| Recovery (stratified) + AUROC/AUPRC + hallucination + blinded plausibility | ✅ D5 - Recovery + AUROC/AUPRC + hallucination ✅ (plausibility ⏸)
| Ablation matrix with bootstrap CIs | ✅ D6/D7 - Ablation matrix + bootstrap CIs ✅ (recovery + faithfulness)
| Error analysis by stratum | ✅ D8 - Error analysis by stratum ✅ |
| Decisions written back to the status record | ✅ |

> ⚠️ **Two "unscoreable" populations are NOT the same number** and D3 must treat them separately —
> the **transductive** *(a KGE can only score entities/relations it saw in training)* missing-entity
> drop measured at factory-build (random **5**, disease_cold **1**) is a strict subset of the **A8
> WCC** *(weakly connected components — treat every edge as undirected; a drug and disease in
> different components have no path)* topological ceiling (random **20**, disease_cold **23**). See §4
> and forward contract §7.

---

## 2. Environment state

Inherits Phase A's environment verbatim (§2 of `RETRACERX_PHASE_A_STATUS_COMPLETED.md`): same box,
`.venv-data` (Python 3.12.13), same `requirements-data.lock`. No new dependencies were added at D1.

- **[V]** D1 runs CPU-only (data assembly, no training); the GPU is first exercised at D2.
- **[V] Artifact locations confirmed at runtime** (two differ from the how-to's inline paths):
  `a6_disease_collapse.parquet` lives under **`data/manifest/`** (not `data/`); `a8_reachability.json`
  and `removed_edge_ids.csv` live under **`data/holdout/`**. Both corrected in `d1_assemble_kge_data.py`
  (see ED5, D1-2).

---

## 3. Frozen decisions register

| # | stage | decision | warrant | file |
|---|---|---|---|---|
| **D-D1** | D1 | **The KGE baseline is given train-split indication edges** reconstructed from `removed_edge_ids.csv`; the agent's retrieval graph stays fully stripped | The whole `DRG-DIS` label was removed at A7 (E3), so `kge_triples.tsv` has **zero** drug→disease edges — a transductive KGE has no `treats` relation to score. Adding *train-split only* indications teaches the relation while test pairs stay unseen. The asymmetry (KGE sees train indications, agent sees none) is fair: neither sees *test* pairs. | `artifacts/kge_data/*/d1_meta.json` |
| **D-D2** | D1 | **Derive the composite indication relation string from the file, never hardcode it.** Result = **`DRG-DIS__INDICATION`** (hyphen), learned from the surviving `DRG-DRG` convention | The how-to hardcoded it inconsistently as both `DRG-DIS__INDICATION` and `DRG_DIS__INDICATION` (ED1). The TSV/PyKEEN composite keeps the **hyphen**; Neo4j (A3 D13) uses the **underscore** `DRG_DIS__INDICATION` because Cypher's `-[:TYPE]->` collides with a hyphen. Two artifacts, two casings — never cross-use. Canonical source of truth is the `(label, relation)` pair in `canon_edges`. | `d1_meta.json.ind_relation` |
| **D-D3** | D1 | **Apply `a6_disease_collapse` to reconstructed indications BEFORE the train/test split** | Mirrors A7's D31. `removed_edge_ids.csv` carries raw graph node ids including non-chosen alternates; the holdout is keyed on *chosen* ids. Without normalization a held-out pair re-enters train under an alternate disease id → silent leakage (the class A7 gate G5 guards). Measured: **22** alternate ids rewritten, **41** duplicate edges merged (57,601 → 57,560). | `d1_meta.json` |
| **D-D4** | D1 | **Split-aware exclusion:** `random` = pair-level anti-join on `(drug,disease)`; `drug_cold`/`disease_cold` = exclude **every** indication touching a held-out **drug**/**disease** | Pair-level exclusion is correct for `random` but under-excludes for the cold splits: it leaves relation-level signal for a held-out entity in train, quietly voiding the zero-shot *(the model has seen zero training indications for that entity)* premise the project headlines. Confirmed by the train_ind deltas: `random` removed **693** indications (pair-level), `disease_cold` removed **5,707** (set-level). | `d1_assemble_kge_data.py:kge_factory_for_split` |
| **D-D5** | D1 | **`create_inverse_triples=True` on the training `TriplesFactory`** *(TriplesFactory = PyKEEN's indexed (head, relation, tail) container)* | Realizes A8's deferred D-A8-2 (single-orientation on disk; symmetry handled at train time). Ranking drugs *for* a disease uses the **inverse** of the indication relation. Inverses are added in-memory, not by duplicating rows on disk. | `train_factory/` |
| **D-D6** | D1 | **Keep the two unscoreable populations distinct; D3 applies the reachability ceiling by whitelist membership, not by the missing-entity drop** | Missing-entity (random 5 / disease_cold 1) = drug/disease absent from *all* mechanism triples → cannot be placed in the test factory. A8 WCC unreachable (20 / 23) = drug has no *path to any DIS* but may still carry non-DIS edges (so it is in-vocab yet unrankable). The ceiling D3 must report is the A8 figure; identify those pairs by `true_drug ∉ candidate_whitelist_reachable.csv`. | `d1_meta.json.n_test_unscoreable`, `a8_reachability.json` |
| **D-D7** | D1 | **Read the A8 ceiling from `holdout_unreachable_by_split` (integer counts), not `unreachable_positives`** | The how-to's accessor key does not exist in the artifact and the values are counts, not id-lists (ED2). Correct per-split ceilings: **random=20, drug_cold=16, disease_cold=23** — the how-to prose "23/16/20 per random/drug_cold/disease_cold" reversed `random` and `disease_cold` (ED3). | `a8_reachability.json` |
| **D-D8** | D2 | **One RotatE model per split**, trained from the D1-saved factories via `from_path_binary` — never rebuilt. Config: `embedding_dim=256`, Adam `lr=1e-3`, basic negative sampler (`num_negs_per_pos=1`), `seed=42`, device CUDA (L40S) | Each split excludes different indications (693 / 5,707 / 5,493), so each yields distinct embeddings. Loading the saved factory guarantees the model shares its `test_factory`'s entity/relation map (transductive requirement). | `artifacts/kge_rotate_<split>/` |
| **D-D9** | D2 | **Early stopping on a 5,000-triple validation set carved from TRAIN** (never from `te`/the D3 holdout). Carve via `clone_and_exchange_triples(create_inverse_triples=True)`, not `TriplesFactory.split()`. `num_epochs=300` ceiling, `patience=3` @ `frequency=10`, `relative_delta=0.002`, metric MRR. Saved model = best-epoch weights (reloaded on stop) | Lets the data set the epoch count instead of a guess. The carve keeps the D3 holdout untouched; `.split()` silently drops the inverse-triple flag (D2-1), so a manual `randperm` + clone is required. Stopper metric is all-entity MRR — a training-health signal, not the D3 objective. | `~/.data/pykeen/checkpoints/rotate_<split>.pt` |
| **D-D10** | D2 | **The trained model is the single artifact reused as the Phase B `score_pair` tool** — never retrain a second copy | One provenance for KGE scores across evaluation and the agent's tool. | `artifacts/kge_rotate_<split>/trained_model.pkl` |
| **D-D11** | D2 | **PyKEEN's built-in `pipeline` metrics are all-entity SMOKE metrics, not the project metric.** Recorded in `d2_meta.json` only as training health | They rank each test tail against all ~190k entities, unfiltered by whitelist and unstratified by circularity. The project number is D3. | `d2_meta.json` |
| **D-D12** | D3 | **Evaluation is FILTERED, whitelist-scoped, circularity-stratified; Stratum A (graph-independent) is PRIMARY** | Realizes the how-to's D-D2 intent, now actually implemented (its snippet computed neither the filter nor the strata). With 94.5 % circularity, only Stratum A tests novel prediction. | `d3_evaluate_kge.py` |
| **D-D13** | D3 | **Stratum C (reachability ceiling) derived from `a8_unreachable_drugs.parquet`; checksum on DISTINCT DRUGS vs `holdout_unreachable_by_split`** (20/23/16) | a8 counts unreachable **drugs**; a held-out positive is a **pair** — one unreachable drug can span many pairs (drug_cold: 16 drugs → 32 pairs). Comparing pairs to drug-counts falsely fails (ED8). Both `pairs` and `drugs` are reported; all three splits check out. | `d3_metrics_*` `ceiling` block |
| **D-D14** | D3 | **Two candidate modes retained, both emitted.** `plus_true` = capability eval (rank the true drug among the 1,565 as distractors); `whitelist` = deployment eval over the fixed 1,565 with an explicit **candidate-coverage ceiling** *(held-out true drugs absent from the whitelist — unrankable by design)*. Metric of record chosen at report time | The how-to assumed every held-out drug is a whitelist candidate; ~84 % of graph-independent positives are not (ED6). `plus_true` measures capability honestly (Stratum A n = 24–38); `whitelist` measures what a fixed-shortlist deployment could recover (max recall 0.60–0.66). They answer different questions — keep both. | `d3_metrics_<split>_{plus_true,whitelist}.json` |
| **D-D15** | D3 | **Filtered ranking removes other known-true drugs for the disease** — the stripped-indication pool ∪ this split's held-out positives — before the target's rank is read | Standard KGE filtered protocol; a correct-but-different drug for the same disease must not push the target down. | `d3_evaluate_kge.py` |
| **D-D16** | D4 | **One metric engine, many pluggable rankers** via `rank(disease, universe) → best-first drug ids`. The harness owns holdout/whitelist/strata/filter/ceilings; rankers only score | Freezing the interface *structurally* guarantees the how-to's hard rule (identical holdout/whitelist/strata for every system) — a ranker cannot diverge the metric. KGE reproduces D3 exactly, proving the generalization is faithful. | `d4_harness.py` |
| **D-D17** | D4 | **The per-query long table `(ranker, split, candidate_mode, disease, drug, stratum, rank)` is the shared substrate** for D6/D7/D8; every system appends rows in this schema | One table, one schema → D6 matrix, D7 CIs, D8 error analysis are straight reads/appends; no per-system metric code. | `d4_perquery_<ranker>_<mode>.csv` |
| **D-D18** | D5(b) | **Negative set of record = the frozen per-split holdout negatives** (`holdout_negatives.csv` / `splits/<split>_holdout_negatives.csv`), NOT A5's 2,212 `gold_negatives` | The holdout negatives are already okg-keyed, collapse-remapped, split-scoped, and held-out — no drugbank→okg resolution risk, no cross-split mixing, no train/test leak. A5's set is broader but unresolved and not split-scoped. | `data/holdout/holdout_negatives.csv` |
| **D-D19** | D5(b) | **Report AUROC (with CI) as the discrimination signal; report AUPRC only against its prevalence baseline.** Emit `A_only` (honest) beside `full_AB` | The holdouts are **positive-heavy** (prevalence 0.69–0.78), so AUPRC is trivially high — the inverse of the usual rare-positive case. AUROC + CI is the real signal. | `d5b_discrimination_*` |
| **D-D20** | D5(b) | **Score via `model.score_hrt` on the FORWARD indication relation; positives = held-out only** | Forward relation valid because inverse triples were trained (D-D5). Held-out positives ⇒ AUROC not inflated by trained-on edges. | `d5b_auroc_kge.py` |
| **D-D21** | D7 | **Bootstrap the PER-QUERY values (2,000 resamples, seed 20260727), not the aggregate.** `whitelist` Stratum-A cells (n=4–6) are too wide to interpret and **must not be reported as point estimates** | The n=24–38 Stratum-A caveat is resolved by putting CIs on every cell; the whitelist survivorship cells (n=4–6) have CIs spanning most of the range — quoting their point estimates would be misleading. | `d7_percell_ci.csv` |
| **D-D22** | D7 | **DONE** — computed in Phase C (`paired_summary.csv`): agent vs kge/graph_rag/ungrounded, Stratum-A `plus_true`; all non-degenerate CIs include 0 (agent indistinguishable from every baseline on novel recovery). Machinery still proven on kge-vs-mock. | Resampling the same query indices for both systems isolates the system effect. This is the headline contribution test once the agent exists. | `d7_paired_*.json` |
| **D-D23** | D8 | **Miss taxonomy mapped onto KGE = structural ceiling (C) + ranking miss (all reachable misses).** Retrieval / reasoning / hallucination are **N/A for KGE** (agent-only) | KGE ranks the entire reachable pool, so a reachable target is always surfaced → it *cannot* have a retrieval miss; 100 % of reachable errors are ranking misses. The three agent buckets are emitted as explicit N/A so the agent appends without schema change. | `d8_ranking_miss_by_stratum.csv` |
| **D-D24** | D5(c) | **Hallucination metric = grounded pick-level unfaithfulness (`NOT(supported ∧ ≥1 verified citation)`), full holdout, same verifier on the ungrounded baseline; `unsupported` and `citation_failure` reported separately.** | The split isolates calibration (declined picks) from verifier-catches (claimed-but-unverifiable); under guided decoding `citation_failure`→0, so the headline is "0 fabricated citations," not "0.25 unfaithful." Ungrounded = 1.0 by construction (Phase C C-2/C-3). | `c3_faithfulness_eval.py`, `data/phaseC/c3_faithfulness_<split>_plus_true.json` |
| **D-D25** | D6 | **D6 recovery cells = `plus_true` Stratum-A (D-D14 capability mode); `graph_rag` (B4-only) is the fair within-pool recovery baseline; faithfulness/abstention are agent-vs-ungrounded columns; paired significance per D-D22.** | Full-universe agent-vs-KGE is unfair (agent ranks its top-20 pool + alphabetical tail; Phase C E-C8); `graph_rag` shares the pool so the delta is pure re-ranking. Faithfulness/abstention are N/A for the non-citing rankers. | `c5_rankers.py`, `c5_paired_delta.py`, `data/phaseC/paired/paired_summary.csv` |
| **D-D26** | D5(b)/D6 | **Rank-derived pseudo-score `1/rank` is the single convention for any AUROC on non-KGE systems** (agent, ungrounded, graph_rag), applied identically; computable from the harness `rank` column. | None emits a calibrated triple score; using the agent's `confidence` (which ungrounded lacks) would be asymmetric. Phase C reported **C8 calibration** (confidence→faithful AUROC, self-consistency) in lieu of a system-level AUROC pending the recovery-signal iteration. | `c5_rankers.py:pseudo_scores`, `c8_calibration_eval.py` |

---

## 4. Measured facts register

Numbers downstream stages depend on. All **[V]** (measured by `d1_assemble_kge_data.py`) unless tagged.

### D1 inputs consumed (from Phase A, frozen)
| fact | value | source |
|---|---|---|
| mechanism triples (`kge_triples.tsv`) | **21,728,106** | A8 (single-orientation, self-loops dropped) |
| composite relation convention | `LABEL__RELATION`, **hyphen** in label | derived from `DRG-DRG` in the TSV |
| reachable eval whitelist | **1,565** | A8/D35 `candidate_whitelist_reachable.csv` (1,700 − 135) |
| disease-collapse map | **21** CUIs → chosen node | A6 `a6_disease_collapse.parquet` (`data/manifest/`) |

### D1 indication reconstruction
| fact | value | note |
|---|---|---|
| indication relation string (derived) | **`DRG-DIS__INDICATION`** | joiner `'-'` learned from `DRG-DRG`; **absent** from mech (confirms whole-label removal, E3) |
| raw `DRG-DIS`/`INDICATION` edges recovered | **57,601** | from `removed_edge_ids.csv` (`label=='DRG-DIS' & relation=='INDICATION'`) |
| alternate disease ids rewritten by collapse | **22** | D-D3 leakage safeguard |
| duplicate edges merged post-collapse | **41** | 57,601 → **57,560** |
| indication pool after collapse + dedupe | **57,560** | the train + circular-test indication universe |

### D1 per-split factories (measured)
| fact | `random` | `disease_cold` | note |
|---|---|---|---|
| exclusion mode | pair-level anti-join | set-level (held-out disease) | D-D4 |
| held-out positives (test) | **732** | **784** | == Phase A A7 holdout (732 / 784) — [V] alignment confirmed |
| test **scoreable** (entities in train vocab) | **727** | **783** | placed in `test_factory` |
| test **unscoreable — missing entity** (transductive) | **5** | **1** | strict subset of the A8 ceiling; cannot be placed in the factory |
| **A8 WCC unreachable ceiling** (topological, report in D3) | **20** | **23** | `holdout_unreachable_by_split`; identify by whitelist membership |
| indications excluded from train | **693** | **5,707** | pair-level vs set-level — the delta *is* the zero-shot enforcement |
| **train indications kept** | **56,867** | **51,853** | — |
| **train triples total** | **21,784,973** | **21,779,959** | reconciles: 21,728,106 + train_ind ✓ |

### GD1 gate checks (all pass)
| check | result | what it proves |
|---|---|---|
| **GD1-1** no-leakage assertion | ✅ 0 held-out pairs in train (both splits) | test never leaks into train |
| **GD1-2** IND-in-vocab | ✅ `DRG-DIS__INDICATION` ∈ `tf_tr.relation_to_id` | the relation is learnable |
| **GD1-3** reconciliation | ✅ 21,728,106 + train_ind = train total (both) | no silent row loss on concat |
| **GD1-4** collapse-applied | ✅ 22 ids rewritten before split | no alternate-id leakage (mirrors A7 G5) |

### Not run at D1 (deferred, optional)
`drug_cold` was not built (how-to marks it optional; `random` main + `disease_cold` headline suffice
for D2/D3). For reference its A8 ceiling is **16 / 318** distinct drugs. Build it later by
`--splits drug_cold` if the ablation matrix needs the third column.

All **[V]** (measured this run) unless tagged. Values not transcribed into this record live in the
emitted JSON (`d2_meta.json`, `d3_metrics_*`).

### D2 — training (RotatE, dim 256, seed 42, batch 8192, CUDA/L40S)
| fact | random | disease_cold | drug_cold |
|---|---|---|---|
| entities / relations | 190,490 / 102 | (not transcribed) / 102 | 190,486 / 102 |
| `create_inverse_triples` | True | True | True |
| base train triples (D1) | 21,784,973 | 21,779,959 | 21,780,173 |
| trained-on after 5k val carve | 21,779,973 | 21,774,959 [I] | 21,775,173 |
| final loss | 0.0443 | 0.0436 | 0.0439 |
| early-stop best epoch | **60** (stopped @ 90) | early-stopped [U — not in meta] | early-stopped [U — not in meta] |
| wall time | ~ (recovered) | 275.8 min | 234.5 min |
| **smoke MRR (all-entity)** | **0.0673** (on 727 **test**) | **0.0282** (on 5k **val** carve) | **0.0300** (on 5k **val** carve) |
| smoke Hits@10 (all-entity) | 0.1389 (test) | 0.0549 (val) | 0.0537 (val) |

> ⚠️ **Smoke metrics are NOT comparable across the row as printed:** `random`'s were recomputed on the
> 727 held-out **test** triples (post-recovery); `disease_cold`/`drug_cold`'s were the stopper's
> readings on their 5,000-triple **validation** carve. Same-set figures (`random` on val ≈ **0.198**
> MRR at epoch 60) exist in the training log. Either way these are all-entity smoke numbers, **not**
> the D3 result. [V]

### D3 — `plus_true` (capability eval) · Stratum A is PRIMARY
| split | positives | **A n** | **A Hits@10** | **A MRR** | B n | C_unreach pairs/drugs (a8) | checksum | C_notcand | max recall (reach-only) |
|---|---|---|---|---|---|---|---|---|---|
| random | 732 | **38** | **0.0526** | **0.0282** | 672 | 22 / 20 (20) | ✅ ok | 0 | 0.9699 |
| disease_cold | 784 | **31** | **0.0000** | **0.0036** | 725 | 28 / 23 (23) | ✅ ok | 0 | 0.9643 |
| drug_cold | 916 | **24** | **0.0417** | **0.0111** | 860 | 32 / 16 (16) | ✅ ok | 0 | 0.9651 |

### D3 — `whitelist` (deployment eval) · fixed 1,565 shortlist
| split | positives | A n | A Hits@10 | A MRR | B n | C_unreach pairs/drugs (a8) | checksum | **C_notcand** | **max recall** |
|---|---|---|---|---|---|---|---|---|---|
| random | 732 | 6 | 0.3333 | 0.1472 | 475 | 22 / 20 (20) | ✅ ok | **229** | **0.6571** |
| disease_cold | 784 | 4 | 0.0000 | 0.0103 | 503 | 28 / 23 (23) | ✅ ok | **249** | **0.6467** |
| drug_cold | 916 | 4 | 0.0000 | 0.0076 | 545 | 32 / 16 (16) | ✅ ok | **335** | **0.5993** |

**Reconciliation (both modes):** A + B + C_unreach(pairs) + C_notcand = positives, for every split. [V]
**Hits@1 / Hits@3, and the B / reachable_scored_AB / full-with-ceiling-as-miss metric blocks** are in
the emitted `d3_metrics_<split>_<mode>.json` (not transcribed here). [V in JSON]

### D3 — cross-mode reading (facts, not yet a chosen metric)
- **Candidate-coverage ceiling, quantified:** graph-independent Stratum-A positives whose true drug is
  in the 1,565 whitelist = **6/38 (random), 4/31 (disease_cold), 4/24 (drug_cold)** → **~84 %/87 %/83 %
  of novel-prediction positives have true drugs outside the Launched whitelist.** [V]
- **`whitelist` Stratum-A MRR reads higher (0.147 vs 0.028 on random) but on n=6 vs n=38** — a
  survivorship subset *(only the easily-recoverable whitelisted positives survive the filter)*, not a
  better score. [I]
- **`disease_cold` (zero-shot) recovers 0/31 graph-independent positives in the top 10 under
  `plus_true`.** [V]

All **[V]** (measured this run). Values not transcribed live in the emitted JSON/CSV.

### D4 — harness validation
- **[V] KGE reproduces D3 to the digit** in both candidate modes (Stratum A `plus_true` n = 38/31/24, Hits@10 0.0526/0.0/0.0417; `whitelist` n = 6/4/4) — the refactor is faithful.
- **[V] Mock ranker = random-chance floor** (Stratum A Hits@10 = 0 all splits; MRR 0.0037/0.0033/0.0014) — the engine works with no model.

### D5(b) — discrimination (AUROC / AUPRC, 2,000-boot 95% CI)
Negatives (per split, frozen holdout): random **319**, disease_cold **208**, drug_cold **323**.
Positives scored = reachable & in-vocab subset (below the 732/784/916 totals; gap = vocab/ceiling drop, consistent with D1 missing-entity counts).

| split | set | pos | neg | prevalence | **AUROC** | AUROC 95%CI | AUPRC | AUPRC 95%CI |
|---|---|---|---|---|---|---|---|---|
| random | full_AB | 710 | 319 | 0.690 | **0.437** | [0.400, 0.475] | 0.651 | [0.613, 0.692] |
| random | A_only | 38 | 319 | 0.106 | **0.447** | [0.361, 0.531] | 0.094 | [0.068, 0.142] |
| disease_cold | full_AB | 756 | 208 | 0.784 | **0.477** | [0.433, 0.521] | 0.787 | [0.751, 0.822] |
| disease_cold | A_only | 31 | 208 | 0.130 | **0.444** | [0.333, 0.552] | 0.183 | [0.094, 0.302] |
| drug_cold | full_AB | 884 | 323 | 0.732 | **0.508** | [0.472, 0.544] | 0.743 | [0.708, 0.778] |
| drug_cold | A_only | 24 | 323 | 0.069 | **0.540** | [0.413, 0.675] | 0.186 | [0.065, 0.343] |

> **[V] Every AUROC 95% CI includes 0.5** → KGE discrimination is statistically indistinguishable from
> chance on all splits/strata. AUPRC only interpretable vs prevalence: `A_only` AUPRC sits **at or below**
> its baseline (0.094 vs 0.106; 0.183 vs 0.130; 0.186 vs 0.069) → no lift on the honest stratum.

### D5(c) — hallucination (grounded vs ungrounded, full holdout, `plus_true`)

Same verifier (`c3_verify`, shared `compute_path_id`, undirected + sampled Neo4j
`-[r]-` re-check) applied to both systems. "Unfaithful" pick = NOT (`supported`
∧ ≥1 citation that verifies). Split into `unsupported` (agent declined to vouch —
calibration) vs `citation_failure` (claimed support, no citation verified —
verifier-catch).

| split | diseases | picks | grounded pick-hallucination | 95% CI | gap vs ungrounded | `unsupported` | `citation_failure` |
|---|---|---|---|---|---|---|---|
| random | 295 | 2,733 | **0.2316** | [0.2041, 0.2598] | **0.7684** | 634 | **0** |
| disease_cold | 134 | 1,290 | **0.2465** | [0.2062, 0.2887] | **0.7535** | 314 | **0** |
| drug_cold | 353 | 3,281 | **0.2564** | [0.2293, 0.2835] | **0.7436** | 843 | **0** |

- **[V] `citation_failure` = 0 across ~7,300 grounded picks, all three splits** —
  every cited path verifies. The ~0.25 unfaithful rate is entirely `supported=false`
  (calibrated pick-level abstention), **not** fabrication.
- **[V] Ungrounded pick-hallucination = 1.000 by construction** (no retrieved path
  to cite) → the gap is a *lower bound* on what grounding buys in citability, not a
  claim the base model is weak.
- **[V] Sampled graph-integrity assertion passed every run** (44 / 43 / 47 sampled
  path edges verified in-graph, undirected, 5 diseases each) → the verifier's
  citations correspond to real edges; no cache/denormalization drift.

### D5(d) — blinded plausibility — **DEFERRED to the recovery > chance iteration**

⏸ **Not run.** The protocol, rubric, and tooling are built and parked
(`c7_generate.py`, `c7_aggregate.py`, `c7_rubric.md`): stratified `plus_true`
sample, single-hop-constrained rationales, blind 1–5 mechanistic-coherence scoring,
bootstrap CIs. **Deferred because** plausibility is scored on each system's *top
proposed candidate*, and while novel recovery is at chance (D6) the top picks carry
weak signal — blinded scoring is best spent once 3-hop retrieval surfaces
candidates above chance. `[U]` — pending the C7 run.

### D6 — ablation matrix (systems × split × stratum)

**Recovery — Stratum-A, `plus_true`, MRR** (the honest novel-prediction cut;
per-query CIs in `d7_percell_ci.csv` / `paired_summary.csv`):

| system | random (n=38) | disease_cold (n=31) | drug_cold (n=24) |
|---|---|---|---|
| **kge** (RotatE) | 0.0282 | 0.0036 | 0.0111 |
| **graph_rag** (B4-only) | 0.0110 | 0.0019 | 0.0052 |
| **grounded_agent** | 0.0285 | 0.0018 | 0.0051 |
| **ungrounded_llm** | 0.0287° | 0.0020° | 0.0082° |
| **mock** (chance floor) | 0.0037 | 0.0033 | 0.0014 |

Hits@10 (measured): kge 0.0526 / 0.0 / 0.0417 · grounded_agent 0.0263 / 0.0 / 0.0 ·
mock 0.0 all. ° ungrounded MRR is tail-dominated (unrecovered true drug buried in
the alphabetical tail); its apparent parity with KGE/agent is degenerate (below).

**Faithfulness / abstention — agent vs ungrounded** (KGE / graph_rag / mock emit no
citations → N/A):

| system | pick-hallucination | `citation_failure` | abstain rate | confident-invention | AUROC(conf→faithful) |
|---|---|---|---|---|---|
| **grounded_agent** | 0.23–0.26 | **0** | 2.2 / 5.8 / 6.0 % | **0** | ≈ 0.99 (self-consistency) |
| **ungrounded_llm** | 1.000 (by constr.) | N/A | **0 %** | — (always answers) | — |

**Paired significance (D-D22) — agent − baseline, Stratum-A `plus_true` ΔMRR:**

| split | vs kge | vs graph_rag | vs ungrounded_llm |
|---|---|---|---|
| random | +0.0003 [−0.029, +0.035] ns | **+0.0175 [−0.0001, +0.053] ns¹** | degenerate² |
| disease_cold | −0.0018 [−0.0048, +0.0005] ns | −0.0001 [−0.0002, 0] ns | degenerate² |
| drug_cold | −0.0060 [−0.018, +0.004] ns | −0.0001 [−0.0004, 0] ns | degenerate² |

¹ The **only** directional recovery signal: on `random`, LLM re-ranking lifts the
true drug ~2.6× over B4 order within the shared pool — but the CI grazes 0 and
discordance = 1 (underpowered at n=38). ² **Degenerate** — ΔMRR ≈ 2e-4 with **zero
discordant pairs**; both miss everything, so a CI excluding 0 is an artifact of
deep-tail placement, not an effect (do not report as significant).

**[V] D6 reading.** On novel (Stratum-A) recovery, **grounded_agent ≈ kge ≈
graph_rag — all statistically indistinguishable, all at chance** (every non-
degenerate paired CI includes 0). Recovery is retrieval-bound (Phase B C-1): the
2-hop pool doesn't contain the novel true drugs, so neither embeddings nor LLM
re-ranking can surface them. **Differentiation is entirely on faithfulness and
abstention**: the agent verifies 100 % of citations and declines the hard cases;
the ungrounded LLM hallucinates by construction and never abstains. *The matrix's
message is "grounding buys verifiability and calibrated abstention, not recovery,"*
which scopes the remaining work to 3-hop retrieval (Phase B OB-1).

### D7 — per-cell CIs (Stratum A, primary) and paired significance
| ranker | split | mode | MRR | 95% CI | Hits@10 | 95% CI | n |
|---|---|---|---|---|---|---|---|
| kge | random | plus_true | 0.0282 | [0.0050, 0.0632] | 0.0526 | [0.0, 0.1316] | 38 |
| kge | drug_cold | plus_true | 0.0111 | [0.0027, 0.0228] | 0.0417 | [0.0, 0.125] | 24 |
| kge | disease_cold | plus_true | 0.0036 | [0.0016, 0.0067] | 0.0 | [0.0, 0.0] | 31 |
| kge | random | whitelist | 0.1472 | [0.0104, 0.3125] | 0.3333 | [0.0, 0.6667] | **6 — uninterpretable** |
| kge | disease_cold | whitelist | 0.0103 | [0.0010, 0.0281] | 0.0 | [0.0, 0.0] | **4 — uninterpretable** |
| kge | drug_cold | whitelist | 0.0076 | [0.0007, 0.0199] | 0.0 | [0.0, 0.0] | **4 — uninterpretable** |
| mock | random | plus_true | 0.0037 | [0.0023, 0.0055] | 0.0 | — | 38 |
| mock | disease_cold | plus_true | 0.0033 | [0.0017, 0.0056] | 0.0 | — | 31 |
| mock | drug_cold | plus_true | 0.0014 | [0.0011, 0.0017] | 0.0 | — | 24 |

**Paired RR delta, KGE − mock (Stratum A, plus_true):**
| split | ΔRR | 95% CI | verdict |
|---|---|---|---|
| random | **0.0245** | [0.0009, 0.060] | **significant** (CI excludes 0) |
| drug_cold | **0.0097** | [0.0013, 0.0214] | **significant** |
| disease_cold | **0.0003** | [−0.0029, 0.0039] | **NOT significant** (CI includes 0) — KGE ≈ chance |

### D8 — error analysis (Stratum A, plus_true; pool ≈ 1,565)
| ranker | split | n | top10 | ranking_miss | median rank | (pct of pool) | bands 11–50 / 51–100 / 101+ |
|---|---|---|---|---|---|---|---|
| kge | random | 38 | 2 | 36 | 508 | 0.32 | 3 / 2 / 31 |
| kge | drug_cold | 24 | 1 | 23 | 420 | 0.27 | 2 / 0 / 21 |
| kge | disease_cold | 31 | 0 | 31 | 610 | 0.39 | 2 / 0 / 29 |
| mock | drug_cold | 24 | 0 | 24 | 942 | 0.60 | 0 / 0 / 24 |
| mock | disease_cold | 31 | 0 | 31 | 655 | 0.42 | 1 / 1 / 29 |

**Ceiling buckets (structural, not model failures):** unreachable = random 22p/20d · disease_cold 28p/23d · drug_cold 32p/16d; `not_candidate` = 0 (plus_true). [V]

**Readings:** (i) KGE median rank sits below mock on every split — large gap on drug_cold (420 vs 942)
and random, small gap on disease_cold (610 vs 655); consistent with D7's significant/significant/null.
(ii) Deep misses dominate — the 101+ band holds 29/21/31 of misses vs only 2–3 near-misses (11–50) →
failure mode is **weak global signal, not top-k calibration** (reranking the top 50 wouldn't help). [V]

---

## 5. Artifact inventory

### D1 outputs (`artifacts/kge_data/<split>/`)
| file | stage | contents |
|---|---|---|
| `train_factory/` | D1 | PyKEEN `TriplesFactory` (binary): mechanism ∪ train-indications, `create_inverse_triples=True` |
| `test_factory/` | D1 | PyKEEN `TriplesFactory` (binary): held-out indications, scoreable subset, shares train entity/relation maps |
| `d1_meta.json` | D1 | `ind_relation`, triple counts, `n_test_positives/scoreable/unscoreable`, `a8_unreachable`, and the **unscoreable pair list** (for D3's ceiling bookkeeping) |
| `scripts/d1_assemble_kge_data.py` | D1 | Derives IND, applies collapse, split-aware exclusion, builds + saves both factories, asserts no leakage |
| `scripts/check_a8_reachability.py` | D1 | Diagnostic that mapped `a8_reachability.json` and located the correct `holdout_unreachable_by_split` accessor (ED2/ED3) |
| `artifacts/kge_rotate_<split>/trained_model.pkl` | D2 | RotatE model (best-epoch weights), one per split |
| `artifacts/kge_rotate_<split>/{training_triples/,results.json,d2_meta.json}` | D2 | training factory copy, pipeline results, run metadata (config, wall, smoke) |
| `~/.data/pykeen/checkpoints/rotate_<split>.pt` | D2 | full training checkpoint (weights+optimizer+stopper+RNG); resume-on-rerun; holds `best_epoch_model_checkpoint` |
| `artifacts/d3_eval/d3_metrics_<split>_{plus_true,whitelist}.json` | D3 | per-stratum Hits@1/3/10 + MRR, ceilings, checksum (6 files) |
| `artifacts/d3_eval/d3_perquery_<split>_{plus_true,whitelist}.csv` | D3 | one row per held-out positive: `split,disease,drug,stratum,rank` — feeds D4 harness / D8 error analysis (6 files) |
| `scripts/d2_train_kge.py` · `scripts/d2_verify_ranking.py` · `scripts/d3_evaluate_kge.py` | D2/D3 | training, plumbing check, evaluation |
| `artifacts/d4_harness/d4_<ranker>_<split>_<mode>.json` · `d4_perquery_<ranker>_<mode>.csv` | D4 | per-run summaries + the shared per-query substrate |
| `artifacts/d5_discrimination/d5b_discrimination_<split>.json` | D5(b) | AUROC/AUPRC + bootstrap CIs, full_AB & A_only |
| `artifacts/d7_stats/d7_percell_ci.csv` · `d7_paired_<a>_vs_<b>.json` | D7 | per-cell recovery CIs; paired RR-delta significance |
| `artifacts/d8_error/d8_ranking_miss_by_stratum.csv` · `d8_ceiling_buckets.csv` · `d8_error_summary.json` | D8 | miss taxonomy + rank distributions + ceilings |
| `scripts/d4_harness.py` · `d5b_auroc_kge.py` · `d7_bootstrap_ci.py` · `d8_error_analysis.py` | D4–D8 | harness, discrimination, CIs, error analysis |


### Consumed (read-only, frozen upstream)
`data/kge_triples.tsv` · `data/holdout/removed_edge_ids.csv` · `data/manifest/a6_disease_collapse.parquet` ·
`data/holdout/disease_xwalk.parquet` · `data/holdout/a8_reachability.json` ·
`data/holdout/candidate_whitelist_reachable.csv` · `data/holdout/splits/{split}_holdout_positives.csv` ·
`data/holdout/a8_unreachable_drugs.parquet` *(graph-wide unreachable DRG + membership flags — available for D3 provenance)*.

---

## 6. Errata register

Status: **OPEN** (still true, act on it) · **RESOLVED** (fixed in D1) · **SUPERSEDED**.
Same two root causes as Phase A recur: **(a)** prose treated as measurement; **(b)** a filename,
field name, or slice treated as its content.

| # | stage | status | finding |
|---|---|---|---|
| **ED1** | D1 | **RESOLVED (D-D2)** | **The how-to hardcodes the indication relation two different ways** — `DRG-DIS__INDICATION` (code, L51) and `DRG_DIS__INDICATION` (prose L42 / D9). The TSV/PyKEEN composite keeps the **hyphen**; Neo4j (A3 D13) uses the **underscore**. Root cause (b): a name treated as content. Fix: derive from the file; canonical form is the `(label, relation)` pair. |
| **ED2** | D1 | **RESOLVED (D-D7)** | **`a8_reachability.json` has no `unreachable_positives` key**; the per-split counts live under **`holdout_unreachable_by_split`** and are **integers, not id-lists**. The how-to accessor returned `None` → `.get(split, [])` fell through to `[]` → **silent ceiling of 0**. Root cause (b). Fix: correct key + int-safe read. |
| **ED3** | D1 | **OPEN (Phase A erratum queued, §7)** | **The how-to prose "23/16/20 per random/drug_cold/disease_cold" reverses `random` and `disease_cold`.** The frozen artifact reads **random=20, drug_cold=16, disease_cold=23**. Root cause (a): prose treated as measurement — the artifact wins. **Consequence:** `disease_cold` (the headline split) has the **highest** reachability ceiling (23), not the lowest. *unchanged:* still OPEN, queued against the Phase A record; Phase C does not touch it. Note the D6 headline split (`disease_cold`) still carries the **highest** reachability ceiling (23). |
| **ED4** | D1 | **RESOLVED (D-D3/D-D4)** | **The how-to D1 sketch omits the disease-collapse map and uses a per-row `map_elements` UDF for train/test separation**, and excludes only exact test pairs for *all* splits. Two defects: (i) a held-out pair can re-enter train under a non-chosen alternate disease id (leakage, the A7 G5 class); (ii) cold splits under-exclude, leaking relation-level signal for held-out entities. Fix: pre-split collapse + anti-join + set-level exclusion for cold splits. |
| **ED5** | D1 | **RESOLVED (D1-2)** | **`a6_disease_collapse.parquet` is under `data/manifest/`, not `data/`** as the how-to's inline path implies. Root cause (b): a path assumed rather than read. Fix: `COLLAPSE_PQ = MANIFEST / "a6_disease_collapse.parquet"`. |
| **ED9** | D4 (re: D3) | **RESOLVED in harness; D3 re-run DEFERRED** | **`d3_evaluate_kge.load_reference` builds the `known` filter once and `evaluate_split` mutates it in place**, so running multiple splits in one process leaks each split's positives into the next split's filter. The harness takes a **per-split copy** (`known = {k: set(v) …}`). Effect on the D3 numbers is almost certainly negligible and **non-adverse** (the leak only adds *genuine* known-true drugs to the filter, which can only remove competitors, never the target). **Action:** re-run D3 split-by-split once to confirm the D3 numbers don't move; harness numbers already isolated. *"D6 is built on the harness (per-split-copy) numbers, which are already leak-isolated, so **ED9 does not affect the D6/paired results**. The standalone D3-vs-harness confirmation re-run remains deferred (non-adverse, negligible expected effect)."* |
| **ED10-cand** | D5(b) | **OPEN — deferred verify** | **Per-split negative counts random 319 / drug_cold 323 are unconfirmed provenance.** Only disease_cold (208) matches the frozen-bundle listing (784/208). The 319/323 came from `splits/{random,drug_cold}_holdout_negatives.csv`. **Action (script, later):** confirm these are the intended frozen artifacts, keyed `(okg_drug_id, okg_disease_id)` and collapse-consistent, and reconcile 319/208/323 against A5/A7 provenance and the 2,212 `gold_negatives` superset. Until confirmed, treat random/drug_cold AUROC denominators as provisional. Root-cause class (b). *"Still OPEN. Unaffected by Phase C — D5(c)/D6 do not use the D5(b) negative sets. The qualitative D5(b) result (KGE discrimination at chance, all CIs include 0.5) is robust to the 319/323 provenance; confirm before quoting AUROC denominators."* |
| **ED6** | D3 | **RESOLVED (D-D14)** | **The how-to's D3 assumes every held-out true drug is in the 1,565 whitelist.** ~84 % of graph-independent positives are not, so its snippet (a) would crash on the missing rank and (b) starves Stratum A to n=4–6. Root cause: an unstated population assumption. Fix: `--candidate-mode plus_true` (add the true drug to the pool) as the capability eval; keep `whitelist` + a reported candidate-coverage ceiling for deployment. |
| **ED7** | D3 | **RESOLVED (D-D13)** | **Same `["unreachable_positives"]["random"]` accessor as ED2 reappears in the how-to's D3 snippet** — wrong key, values are counts not pair-lists. Fix: derive Stratum C from `a8_unreachable_drugs.parquet`. Root cause (b). |
| **ED8** | D3 | **RESOLVED (D-D13)** | **Stratum-C checksum initially compared PAIRS to a8's DRUG counts** and falsely failed (22≠20, 28≠23, 32≠16). a8 counts distinct unreachable drugs; a positive is a pair. Fix: checksum on `n_unique(drug)` (20=20, 23=23, 16=16 ✅). Root cause: one count granularity (drugs) treated as another (pairs). |

### Superseded beliefs (kept deliberately)
| belief | held in | superseded by |
|---|---|---|
| "The KGE relation string is `DRG_DIS__INDICATION`" | how-to D1/D9 | **ED1 / D-D2** — TSV uses hyphen `DRG-DIS__INDICATION`; underscore is the Neo4j form only |
| "Unreachable holdout positives are 23/16/20 for random/drug_cold/disease_cold" | how-to D0/D3 | **ED3** — measured **20/16/23**; random and disease_cold reversed |
| "Excluding the listed test pairs is sufficient for every split" | how-to D1 code | **ED4 / D-D4** — cold splits require held-out-entity-set exclusion |
| "Use A5's `gold_negatives` (2,212) for AUROC" | pre-D5(b) guidance | **D-D18** — the frozen per-split holdout negatives are pre-resolved, split-scoped, and leak-free |
| "Rank the fixed 1,565 whitelist; every held-out drug is a candidate" | how-to D3 | **ED6 / D-D14** — ~84 % of Stratum-A drugs are non-candidates; `plus_true` is the capability eval |
| "Stratum C should equal the a8 count directly (22/28/32)" | first D3 run | **ED8** — those are pair counts; a8 is drug counts (20/23/16) |

---

## 7. Open items & inter-stage contracts

### Forward contract → D2 (Train the KGE model)
- **[V] Load the saved factories; do not rebuild.** `TriplesFactory.from_path_binary(artifacts/kge_data/<split>/train_factory)` and `.../test_factory`. Rebuilding risks a different entity/relation map.
- **[V] The trained model is also the Phase B `score_pair` tool** (how-to D2) — reuse the one artifact; do not train a second copy.
- **[I] Scale.** 21.78M training triples is heavy; if `RotatE` `embedding_dim=256` over-runs the GPU budget, train on the repurposing-scoped subgraph (drug/disease/gene/pathway/phenotype + connecting composite relations), documented exactly, per how-to D2.
- **[V] Inverse relations are already in the factory** (D-D5) — ranking drugs for a disease uses the inverse of `DRG-DIS__INDICATION`; do not add a second inversion in D3.

### Forward contract → D3 (evaluation)
- **[V, hard] Rank over `candidate_whitelist_reachable.csv` (1,565) only** — never the 1,700 or the 86 or the 982 (Phase A §C-3).
- **[V, hard] Report the A8 ceiling as a recall cap, do not score it.** Use **20 / 23** (random / disease_cold); identify the ceiling pairs by `true_drug ∉ reachable_whitelist`, and cross-check the count against `a8_reachability.json` as a checksum. The `d1_meta.json` `unscoreable_pairs` list is the transductive subset (5 / 1) — a *different, smaller* set (D-D6); do not conflate.
- **[V, hard] Stratify by circularity** (`a5_circularity.json`): Stratum A (~217 graph-independent) is **primary**; B (circular-but-reachable) secondary; C (unreachable) is the ceiling. 94.5% circularity means raw recovery is mostly re-derivation — lead with Stratum A.

### Queued Phase A write-back (D9)
- **File ED3 as a Phase A erratum** against the how-to/status prose: the `holdout_unreachable_by_split` order is **20/16/23**; `a8_reachability.json` is authoritative. Note the headline consequence (disease_cold ceiling is the largest).
- **Add D-D2 note** to the Phase A composite-relation lineage: the KGE/PyKEEN form is hyphenated (`DRG-DIS__INDICATION`), distinct from the Neo4j underscore TYPE (D13) — same `(label, relation)` pair, two casings.

### Non-blocking
- **[U→D6] `drug_cold` factory not built.** Build with `--splits drug_cold` before the ablation matrix if the third column is wanted (ceiling 16 / 318).
- **[I→writeup] Proximity-only KGE baseline** (no train indications) is teed up by the how-to D6 as the strictly-structural comparator; it reuses D1 with the indication concat skipped.

### Forward contract → D4 (shared harness)
- **[V] Feed the `d3_perquery_<split>_<mode>.csv` schema** (`split,disease,drug,stratum,rank`) — the LLM and agent rankers must emit rows in the same shape on the **identical** holdout, reachable whitelist, and strata (any divergence voids the ablation).
- **[V] Pick ONE candidate mode as the metric of record** for the cross-system comparison, and report the other as a ceiling/caveat. Both are already computed; this is a reporting choice, not a rerun.
- **[V] Reuse the D2 model as `score_pair`** (D-D10) — do not train a KGE inside the harness.

### Forward contract → D7 (statistics) — **hard gate on interpretation**
- **[V, hard] Stratum A n = 24–38 (plus_true) / 4–6 (whitelist).** Hits@k move in ~3–4-point chunks and a single hit swings MRR. **No Stratum-A delta may be called significant without D7 bootstrap CIs.** Let the KGE-vs-agent *gap*, not the KGE point estimate, carry the argument.

### Forward contract → D5 / writeup
- **[V] Report both ceilings with exact counts:** reachability (drugs 20/23/16 → max recall ≈ 0.97 in plus_true) and candidate-coverage (whitelist C_notcand 229/249/335 → max recall 0.60–0.66).
- **[I] The KGE Stratum-A number is the FLOOR** the grounded agent must beat; `disease_cold` 0/31 top-10 is the honest zero-shot floor.

### Non-blocking
- **[U] `disease_cold` / `drug_cold` best-epoch not captured** (older `d2_meta` format lacked `stopped_epoch`); recoverable from `~/.data/pykeen/checkpoints/rotate_<split>.pt` if needed for the writeup.
- **[U] `disease_cold` entity count** not transcribed; in its `train_factory` metadata.

### Forward contract → Phase B (retrieval + linker)
- **[V] Ungrounded-LLM ranker** plugs into the frozen `Ranker` interface — needs the **name→CURIE linker** to map generated drug names to okg ids, then intersect with the reachable whitelist. Emit rows in the D-D17 schema; use rank-derived pseudo-scores for D5(b) with a **calibration caveat** (D-D19).
- **[V] D8 retrieval-miss bucket** becomes real only with Phase B retrieval (a reachable target the retriever failed to surface). On the *same* held-out pairs in the *same* table, retrieval-miss vs ranking-miss tells you whether to fix Phase B metapaths/hubs or the scorer.

### Forward contract → Phase C (agent)
- **[V] Grounded-agent ranker** → the D-D17 schema; then D5(c) hallucination (Phase C verifier), D5(d) blinded plausibility, D6 full matrix, and the **D-D22 paired significance test** (`grounded_agent` − baseline) become computable. The paired harness is proven and waiting.
- **[V, hard] The KGE baseline is the FLOOR.** disease_cold KGE ≈ chance (ΔRR CI includes 0; AUROC CI includes 0.5) ⇒ almost any disease_cold signal the agent shows is contribution, not baseline.

### Deferred verification (non-blocking)
- **ED9** — D3 split-by-split re-run to confirm the `known`-mutation had negligible effect.
- **ED10-cand** — negative-count provenance script (random 319 / drug_cold 323).

---

## 8. Consolidated failure log

The same two root causes as Phase A. Everything below is one of them.
**(a)** Prose treated as measurement. **(b)** A filename, field name, or slice treated as its content.

| # | stage | what | surfaced as | fix |
|---|---|---|---|---|
| **D1-1** | D1 | Read the A8 ceiling from `["unreachable_positives"][split]` (wrong key; values are counts, not lists) | silent `a8 graph-unreachable = 0` in the D1 print, both splits | accessor → `holdout_unreachable_by_split`, int-safe read (ED2, D-D7); confirmed via `check_a8_reachability.py` |
| **D1-2** | D1 | `COLLAPSE_PQ` pointed at `data/` | would `FileNotFound` at `build_disease_remap` | `COLLAPSE_PQ = MANIFEST / "a6_disease_collapse.parquet"` (ED5) |
| **D2-1** | D2 | `TriplesFactory.split()` used to carve validation | `AssertionError` — `create_inverse_triples` came back false on the split outputs | manual `randperm` partition + `clone_and_exchange_triples(create_inverse_triples=True)` (D-D9) |
| **D2-2** | D2 | passed `evaluator_kwargs=dict(automatic_memory_optimization=True)` | `TypeError: unexpected keyword argument` (pykeen 1.11.1) | removed the line (auto-memory-optimization is default-on) |
| **D2-3** | D2 | val-carve edit deleted the `out = OUT / …` assignment | `NameError: 'out' is not defined` at save — **after** `random` finished training | re-added `out` line; recovered `random` from `rotate_random.pt` (`model_state_dict`) → rebuilt RotatE from D1 factory → saved `trained_model.pkl`; regenerated `d2_meta.json` via `RankBasedEvaluator` on test |
| **D2-4** | D2 | verify assert used `tr.relations_to_ids` (a method) | `TypeError: argument of type 'method' is not iterable` | `assert IND in tr.relation_to_id` (isolated to `d2_verify_ranking.py`) |
| **D3-1** | D3 | `disease_xwalk` read as `okg_id` | `ColumnNotFoundError` (real column `okg_dis_id`) | `select(okg_id="okg_dis_id", …)` alias (same class as ED5). Root cause (b) |
| **D5-1** | D5(b) | initial plan pointed at A5 `gold_negatives.parquet` (2,212, drugbank-keyed) | would need drugbank→okg resolution + split scoping; leakage/mismatch risk | switched to frozen per-split holdout negatives (D-D18) — pre-resolved, split-scoped |
| **D4/D3-known** | D4 | shared `known` filter mutated across splits in D3 | latent cross-split leak (ED9) | per-split copy in the harness; D3 re-run deferred |

---

## 9. Reproduction

**Session preamble** (identical to Phase A §9):
```bash
export PATH="$HOME/.local/bin:$PATH"
source .venv-data/bin/activate && source scripts/okg_env.sh
export PYTHONPATH="$PWD/scripts"
```

**D1 run order:**
```bash
python scripts/check_a8_reachability.py                       # one-time: confirm the ceiling accessor
python scripts/d1_assemble_kge_data.py --splits random disease_cold
```
Expect: IND `DRG-DIS__INDICATION`; 57,601 raw → 57,560 after collapse; `random` train 21,784,973
(train_ind 56,867, test 727, missing-entity 5, a8 ceiling 20); `disease_cold` train 21,779,959
(train_ind 51,853, test 783, missing-entity 1, a8 ceiling 23). GD1 4/4.

---

## 10. Changelog

| date | stage | change |
|---|---|---|
| **2026-07-27** | **D0** | Frozen-input inventory verified present against how-to D0; precedence fixed (Phase A record > this doc > how-to). |
| **2026-07-27** | **D1** | **KGE data assembled for `random` + `disease_cold`.** Indication relation **derived** as `DRG-DIS__INDICATION` (ED1/D-D2); `a6_disease_collapse` applied pre-split (22 ids rewritten, 41 dupes merged, 57,601→57,560; D-D3); **split-aware exclusion** (pair-level `random` 693 removed, set-level `disease_cold` 5,707 removed; D-D4); inverse triples in-factory (D-D5). Factories saved with `d1_meta.json`. **GD1 4/4** (no-leakage, IND-in-vocab, reconciliation, collapse-applied). Two unscoreable populations separated (transductive 5/1 vs A8 WCC 20/23; D-D6). New scripts `d1_assemble_kge_data.py`, `check_a8_reachability.py`. **ED1–ED5 raised** (ED1/2/4/5 resolved; ED3 open → Phase A write-back). Failure log **D1-1/D1-2**. |
| **2026-07-27** | **D2** | Trained one RotatE model per split from D1 factories (dim 256, seed 42, batch 8192, Adam 1e-3, basic sampler, CUDA/L40S) with early stopping on a 5k train-carved validation set (D-D8/D-D9). All three converged to loss ≈ 0.044. `random` best epoch 60 (stopped 90, val MRR 0.198); recovered from checkpoint after a save-time `NameError` (D2-3). Smoke metrics recorded as training-health only (D-D11). Fixes D2-1…D2-4. |
| **2026-07-27** | **D3** | Circularity-stratified, filtered, reachability-capped evaluation for all three splits in **both** candidate modes (D-D12/D-D14/D-D15). Stratum C derived from `a8_unreachable_drugs.parquet` with a distinct-drug checksum (D-D13) — **ok on all splits** (20/23/16). `plus_true` Stratum A n = 38/31/24 (Hits@10 0.053/0.000/0.042); `whitelist` A n = 6/4/4 with candidate-coverage ceiling 229/249/335. Metric of record deferred to the report. Errata ED6–ED8; failure D3-1. |
| **2026-07-27** | **D4** | Shared harness built (one metric engine, pluggable `Ranker`; D-D16/D-D17). KGE reproduces D3 to the digit in both modes; mock validates the random-chance floor. Deferred rankers (LLM/agent) stubbed to a frozen interface. ED9 raised (per-split `known` copy). |
| **2026-07-27** | **D5(b)** | Discrimination for KGE on frozen per-split holdout negatives (D-D18/D-D19/D-D20). **AUROC ≈ chance on all splits/strata (every 95% CI includes 0.5)**; AUPRC read only vs prevalence (positive-heavy holdouts). Negative-count provenance flagged (ED10-cand). |
| **2026-07-27** | **D7** | Per-query bootstrap CIs on all recovery cells (D-D21); whitelist Stratum-A cells (n=4–6) flagged uninterpretable. Paired KGE−mock: **random & drug_cold significant, disease_cold NOT significant** (ΔRR 0.0003, CI includes 0) — KGE ≈ chance on the zero-shot split (D-D22). |
| **2026-07-27** | **D8** | Error analysis by stratum + reachability bucket (D-D23). KGE errors = structural ceiling + deep ranking misses (101+ band dominates; near-misses rare); retrieval/reasoning/hallucination = N/A (agent-only). Median-rank contrast vs mock corroborates D7. |
| **2026-08-05** | D5(c) · D6 · D7-paired* | *Phase C completed → filled the pending cells. **D5(c)** hallucination gap 0.74–0.77 (`citation_failure` 0 across ~7,300 picks, 3 splits; D-D24). **D6** recovery matrix — grounded_agent ≈ kge ≈ graph_rag, all indistinguishable at chance on Stratum-A (D-D25); differentiation on faithfulness (100% citations verify) + abstention (2–6% vs 0%). **D-D22 paired report** computed (all non-degenerate CIs include 0). **D5(d) plausibility deferred** (C7 parked, OB-C1). New decisions D-D24/25/26. Errata ED9/ED10-cand refined. Metric of record: `plus_true` Stratum-A adopted for the capability comparison. |

### §C — Corrections carried into Phase D (the separate call-outs)

**C-D1 — the reachability ceiling order was reversed in the how-to.** The how-to states "23/16/20 per
random/drug_cold/disease_cold". `a8_reachability.json` (`holdout_unreachable_by_split`) measures
**random=20, drug_cold=16, disease_cold=23**. `drug_cold=16` matches; `random` and `disease_cold` are
swapped. The artifact is authoritative (ED3). This is the same *prose-treated-as-measurement* family as
Phase A A2-5 / A7-1 — a number written in a document, then used as a fact. The practical consequence is
non-trivial: the **headline `disease_cold` split carries the largest recall ceiling (23)**, so D3's
honest primary number is capped harder than the how-to implies.

**C-D2 — the KGE relation string is hyphenated; the Neo4j TYPE is not.** `kge_triples.tsv` (and every
PyKEEN factory built from it) uses **`DRG-DIS__INDICATION`**; the A3 Neo4j store uses
**`DRG_DIS__INDICATION`** (D13) because Cypher relationship syntax collides with a hyphen. Both are the
same `(label, relation)` pair rendered under two conventions. Generate the composite per-consumer from
the `canon_edges` pair; never hardcode either literal (D-D2). The word after `__` (`INDICATION`) is
consistent across both; only the label half differs.

**C-D3 — "unscoreable" already means two different things in Phase D.** At factory build, a test pair is
dropped iff an entity is absent from the training vocabulary (**transductive** miss: 5 / 1). A8's WCC
measures a *topological* miss (no path to any DIS: 20 / 23). The first is a strict subset of the second.
D3 must apply the **A8** figure as the recall ceiling (by whitelist membership), not the factory drop —
using the smaller number would inflate recall the way A8/D35 warned against. Attach the scope every time,
exactly as Phase A had to for "edgeless" (§C-6 there).

**C-D4 — the KGE baseline is weak on genuine novel prediction, and that is the finding.** Under the
capability eval (`plus_true`, Stratum A), the model recovers Hits@10 ≈ 0.05 / 0.00 / 0.04 across
random / disease_cold / drug_cold, and **0 of 31** graph-independent positives in the top 10 on the
zero-shot `disease_cold` split. Once circular DRG-DIS edges are stripped, structural embedding carries
little repurposing signal — this is the honest floor the grounded agent must beat, not a defect. The
94.5 %-circularity context (Phase A) is why full-set/Stratum-B recovery looks high while Stratum A does
not; report Stratum A as primary.

**C-D5 — the two candidate modes answer different questions; do not average or substitute them.**
`plus_true` measures *capability* (can the model rank the true drug above 1,565 distractors) and gives a
usable Stratum-A sample (n=24–38). `whitelist` measures *fixed-shortlist deployment* (max recall
0.60–0.66) and exposes a **candidate-coverage ceiling**: ~84 % of novel-prediction true drugs are not
Launched-whitelist candidates. The higher `whitelist` Stratum-A MRR is survivorship, not skill. Choose
the metric of record explicitly in the report and cite the other as a ceiling.

**C-D6 — a count's granularity is itself a fact to track (drugs ≠ pairs).** a8's per-split ceiling counts
distinct **drugs** (20/23/16); a held-out positive is a **pair**, and one unreachable drug spans several
pairs (drug_cold: 16 drugs, 32 pairs). The first checksum failed only because it compared the two
granularities. This is the same *slice-treated-as-content* family as the Phase A filename/field errata —
attach the unit (drugs vs pairs) to every ceiling number in the writeup.

**C-D7 — the KGE baseline is fully characterized, and it is a genuine floor.** Recovery: weak-but-real
signal above chance on `random` and `drug_cold` (paired ΔRR CIs exclude 0) but **no signal on the
zero-shot `disease_cold` split** (ΔRR 0.0003, CI [−0.003, 0.004]; median rank ≈ mock). Discrimination:
**AUROC ≈ chance everywhere** (all CIs include 0.5), no AUPRC lift over prevalence on Stratum A. Error
structure: misses are **deep and global** (majority beyond rank 100), not near-misses — so the deficit is
signal, not calibration. Net: once the grounded agent exists, most disease_cold signal it shows is
contribution, not baseline.

**C-D8 — never quote the `whitelist` Stratum-A cells as point estimates.** n=4–6, and the bootstrap CIs
span most of the achievable range (random Hits@10 0.333 with CI [0.0, 0.667]). These are survivorship
subsets (only whitelisted positives survive the filter); the honest capability number is `plus_true`
Stratum A (n=24–38), reported *with* its CI.

**C-D9 — the shared harness makes the ablation's integrity structural, not procedural.** Because every
system plugs into one `rank()` interface and appends to one per-query schema (D-D16/D-D17), the how-to's
"identical holdout/whitelist/strata for every ranker" is guaranteed by construction — the metric code
never changes when the LLM (post-B) and agent (post-C) columns land, and D6/D7/D8 are straight
reads/appends. This is the same *measure-don't-assume* discipline as Phase A: the invariant is enforced
by the code path, not by remembering to keep three scripts in sync.
