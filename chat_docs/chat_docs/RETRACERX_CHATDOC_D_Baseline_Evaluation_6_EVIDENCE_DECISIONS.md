# ReTraceRx — Conversation record: Phase D (KGE baseline and evaluation) — Part 6 of 12: evidence — decision content and one-off commands

Word-for-word material for the Phase D conversation record (Parts 1–5, prefix
`RETRACERX_CHATDOC_D_Baseline_Evaluation_`). Nothing here is new analysis, and everything is
reproduced as the chat left it.

| appendix | part | contents |
|---|---|---|
| **A** | 6 (this file) | Decision content: what the three status-document files written in the chat hold that the project's status document no longer has in that wording |
| **C** | 7 | Terminal output and file content the user pasted (34 entries) |
| **D** | 6 (this file) | One-off commands |
| **E** | 8–12 | Texts that exist only as chat messages (64 replies) |

(There is no Appendix B.) The ten scripts the chat wrote are **not** reprinted: the repository is
their source. They are described in §5.1 of Part 2. The chat wrote **no prompt text**: its two
language-model rankers are empty stubs, so there is nothing to reprint under the rule that prompt
texts count as decision content.

---

## Appendix A — Decision content

The chat wrote the Phase D status document in three files: a base document at turn 15 and two
extension files at turns 83 and 115, which the user merged outside the chat. The project's
`RETRACERX_PHASE_D_STATUS_COMPLETED.md` holds nearly all of their text word for word — every decision
row D-D1 to D-D23 but one, every erratum ED1 to ED10-cand, the fact tables, the failure log, the
changelog rows and the call-outs C-D1 to C-D9 (mapped with line numbers in §5.2 of Part 2). They are
therefore not reprinted. What follows is the remainder: the passages that the project document no
longer has, or has in a later wording. A line `[…]` marks where text that stands in the project
document is left out.

Two further pieces of decision content stand inside the replies of Appendix E and are not repeated
here: the table of what can be built before Phases B and C (turn 85, App. E40) and the miss taxonomy
mapped onto the KGE baseline (turn 111, App. E53).

### A1 — The first status document, `RETRACERX_PHASE_D_STATUS.md`: header, status board and definition-of-done table as first written (turn 15)

Cut by script from a full transcription of the file. Of its 218 non-blank lines, 196 stand word for
word in the project document; the rest are the lines below (apart from the heading "### Scripts" and
its table header, which the merged document dropped, and the row of erratum ED3, which stands there
with a note added behind it).

````text
| | |
|---|---|
| **Last updated** | end of D1 |
| **Depends on** | Phase A **COMPLETE** (`A0…A8`); consumes the frozen `data/holdout/` bundle, `kge_triples.tsv` (**21,728,106**), and the A6/A8 reachability + collapse artifacts |
| **Toolchain** | `pykeen==1.11.1`, `polars==1.42.1`, `torch==2.13.0`+CUDA 13, seed frozen `20260727` (splits) / `42` (training, D2) |
| **Stages complete** | `D0 · **D1**` |
| **Next** | **D2 — Train the KGE model** *(KGE = Knowledge Graph Embedding: learns a vector per node/relation so a missing edge can be scored)* |

[…]

## 1. Status board

| stage | state | deliverable | gate |
|---|---|---|---|
| **D0** Inputs & Definition of Done | ✅ complete | frozen-input inventory verified present (§below) | manual (all artifacts exist) |
| **D1** Assemble the KGE data | ✅ **complete** | `artifacts/kge_data/{random,disease_cold}/{train_factory,test_factory,d1_meta.json}` | **GD1 checks 4/4** — leakage assertion, IND-in-vocab, mech+train_ind reconciliation, collapse-applied (see §4) |
| **D2** Train the KGE model | ⬜ **NEXT** | `artifacts/kge_rotate_<split>/` (RotatE, `embedding_dim=256`) | pipeline completes; inverse relations present |
| **D3** Circularity-stratified, reachability-capped eval | ⬜ | Hits@k / MRR per stratum, filtered, per split | ranks only over reachable whitelist (1,565) |
| **D4** Shared harness (one scorer, three rankers) | ⬜ | `evaluate(ranker, holdout, strata, split)` | identical holdout/whitelist/strata for every ranker |
| **D5** Metrics | ⬜ | recovery (stratified) · AUROC/AUPRC · hallucination · blinded plausibility | — |
| **D6** Ablation matrix | ⬜ | matrix × split × stratum | — |
| **D7** Statistical rigor | ⬜ | bootstrap CIs, paired per-query deltas | — |
| **D8** Error analysis | ⬜ | miss distribution by stratum + reachability bucket | — |
| **D9** Write results back to the status record | 🔄 ongoing | errata + decisions folded into Phase A / this doc | — |

[…]

**Phase D Definition of Done — current state** *(from how-to D0)*

| item | state |
|---|---|
| KGE **data** assembled (mechanism ∪ train-indications; test = held-out indications; inverse triples) | ✅ **D1** — `random` + `disease_cold` built and gated; no test pair leaks into train |
| KGE trained (composite relations + inverses, reachable-whitelist candidates) | ⬜ D2 |
| Circularity-stratified Hits@k/MRR on `random` + `disease_cold` | ⬜ D3 |
| Shared harness scoring all systems on the identical holdout | ⬜ D4 |
| Recovery (stratified) + AUROC/AUPRC + hallucination + blinded plausibility | ⬜ D5 |
| Ablation matrix with bootstrap CIs | ⬜ D6/D7 |
| Error analysis by stratum | ⬜ D8 |
| Decisions written back to the status record | 🔄 D9 (D1 decisions recorded here; Phase A erratum queued, §7) |
````

Later status (not from this chat): in the project document the header reads "end of Phase C", every
row of the status board from D2 on has been rewritten, and the definition-of-done table has ticks on
every row (§12.3 of Part 5).

### A2 — The D2–D3 extension, `RETRACERX_PHASE_D_STATUS_D2_D3_EXTENSION.md`: head, bridging passages and one paragraph of the failure log (turn 83)

````text
# ReTraceRx — Phase D Status Record · D2–D3 Extension

**Coalescing note.** This file extends `RETRACERX_PHASE_D_STATUS.md`; it contains **only** the D2 and
D3 additions. To merge, append each block below into the matching section of the base record
(status board rows into §1, decisions into §3, facts into §4, and so on). Decision IDs continue from
**D-D7**, errata from **ED5**, failures from **D1-2**. No historical D0/D1 content is repeated here.
Precedence unchanged: Phase A record > this record > the how-to.

| | |
|---|---|
| **Last updated** | end of D3 (both candidate modes emitted) |
| **Stages added** | `D2` (train), `D3` (evaluate) |
| **Metric of record** | **deferred to the report** — D3 emits both `plus_true` (capability) and `whitelist` (deployment) for all three splits; selection left to the writeup |
| **Next** | **D4 — shared harness (one scorer, three rankers)** |

[…]

| **D4** Shared harness | ⬜ **NEXT** | `evaluate(ranker, holdout, strata, split)` over the identical holdout/whitelist/strata | — |

**DoD items now satisfied:** KGE trained (composite relations + inverses, reachable-whitelist
candidates) ✅ D2 · circularity-stratified Hits@k/MRR on all splits ✅ D3. Still open: shared harness
(D4), AUROC/AUPRC + hallucination + plausibility (D5), ablation + CIs (D6/D7), error analysis (D8).

[…]

**Benign, not failures (recorded so they aren't re-investigated):** CUDA `memory allocation failed with
OOM … Evaluating` lines during D2 evaluation are the evaluator's memory optimizer probing large eval
batches and backing off to one that fits — evaluation completed at 153–283 triple/s each time.
````

The last paragraph is the only body text of this file that the project document lacks: it has no
sentence on the out-of-memory lines printed during evaluation **[I]**.

### A3 — The D4–D8 extension, `RETRACERX_PHASE_D_STATUS_D4_D8_EXTENSION.md`: head, status-board rows, decision D-D22 as first written, opening of the failure log (turn 115)

The header's "Scope" line and the five status-board rows are the "pending-B" and "pending-B+C"
wording that the Phase B conversation record asks about (§12.3 of Part 5, R12).

````text
# ReTraceRx — Phase D Status Record · D4–D8 Extension (pre-B/C block)

**Coalescing note.** Extends `RETRACERX_PHASE_D_STATUS.md` and the D2–D3 extension; contains **only** the
D4, D5(b), D7, and D8 additions. Append each block into the matching section of the base record.
Decision IDs continue from **D-D15**, errata from **ED8**, failures from **D3-1**. This block closes every
Phase D sub-stage buildable **before Phases B and C exist**; the remaining columns are gated on them.
Precedence unchanged: Phase A record > this record > the how-to.

| | |
|---|---|
| **Last updated** | end of D8 (KGE baseline fully characterized) |
| **Stages added** | `D4` harness · `D5(b)` discrimination · `D7` bootstrap CIs · `D8` error analysis |
| **Scope** | **KGE baseline only.** Ungrounded-LLM column = **pending-B**; grounded-agent column + D5(c/d) + D6 full matrix + paired significance = **pending-B+C** |
| **Metric of record** | still **deferred to the report** (`plus_true` vs `whitelist` both emitted) |
| **Next** | Phase B (retrieval + name→CURIE linker), then Phase C (agent); their rankers append into the frozen per-query schema |

---

## 1. Status board — updated rows

| stage | state | deliverable | gate |
|---|---|---|---|
| **D4** Shared harness | ✅ **KGE complete** (both modes); LLM **pending-B**, agent **pending-B+C** | `evaluate(ranker, split, mode)`; `d4_perquery_<ranker>_<mode>.csv` | KGE reproduces D3 to the digit; mock gives the random-chance floor |
| **D5** Metrics | 🔶 **partial** — (a)=D3 ✅, **(b) discrimination ✅ (KGE)**; (c) hallucination **pending-C**, (d) plausibility **pending-B+C** | `d5b_discrimination_<split>.json` (AUROC/AUPRC + CIs) | held-out positives vs frozen holdout negatives; vocab-filtered |
| **D6** Ablation matrix | ⬜ **pending-B+C** | matrix × system × split × stratum | needs all system columns |
| **D7** Statistical rigor | ✅ **KGE cells + paired machinery**; paired *report* pending-C | `d7_percell_ci.csv`, `d7_paired_*` | per-query bootstrap, 2,000 resamples, seed 20260727 |
| **D8** Error analysis | ✅ **KGE (ceiling + ranking miss)**; retrieval/reasoning/hallucination **N/A pending-B/C** | `d8_ranking_miss_by_stratum.csv`, `d8_ceiling_buckets.csv` | taxonomy mapped onto KGE |

[…]

| **D-D22** | D7 | **Paired significance = bootstrap the per-query RR difference between two rankers on the SAME queries; CI excluding 0 ⇒ significant.** Machinery proven on kge-vs-mock; the *report* comparison is grounded-agent-vs-baseline (post-C) | Resampling the same query indices for both systems isolates the system effect. This is the headline contribution test once the agent exists. | `d7_paired_*.json` |

[…]

## 8. Consolidated failure log — D4-x, D5-x

No hard crashes in D4/D5(b)/D7/D8 runs. Recorded items are correctness/provenance, same two root causes.
**(a)** prose treated as measurement · **(b)** a filename, field, or slice treated as its content.
````

Later status (not from this chat): the project document has D-D22 as "**DONE** — computed in Phase C"
with the same warrant, and the five status-board rows in a wording written after Phase C; the rows
of ED9 and ED10-cand stand as the chat wrote them, each with a note in quotation marks added behind
it (§12.3 of Part 5).

---

## Appendix D — One-off commands

Commands that were not part of any script. The two that changed files on the box are reproduced as
commands; the others are listed with the reply that holds them. The run commands of the scripts
themselves are in §10.2 of Part 5.

### D1 — Recovering the random-split model from PyKEEN's training checkpoint (turn 43; ran, output in App. C11)

Run from the repository root. It loads `model_state_dict` from `rotate_random.pt` into a fresh RotatE
model built on the D1 training factory and saves the model object as
`artifacts/kge_rotate_random/trained_model.pkl`.

```bash
python - <<'EOF'
import torch
from pathlib import Path
from pykeen.triples import TriplesFactory
from pykeen.models import RotatE

split = "random"
CKPT  = "/home/ec2-user/.data/pykeen/checkpoints/rotate_random.pt"

tr = TriplesFactory.from_path_binary(f"artifacts/kge_data/{split}/train_factory")
model = RotatE(triples_factory=tr, embedding_dim=256, random_seed=42)

ckpt = torch.load(CKPT, map_location="cpu", weights_only=False)
if isinstance(ckpt, dict):
    print("checkpoint keys:", list(ckpt.keys()))
    state = next((ckpt[k] for k in ("model_state_dict", "model", "state_dict") if k in ckpt), None)
    if state is None:
        state = ckpt.get("model_weights") or ckpt
else:
    state = ckpt

missing, unexpected = model.load_state_dict(state, strict=False)
assert not missing and not unexpected, f"weight mismatch\nmissing={missing}\nunexpected={unexpected}"
model.eval()

out = Path(f"artifacts/kge_rotate_{split}"); out.mkdir(parents=True, exist_ok=True)
torch.save(model, out / "trained_model.pkl")

emb = model.entity_representations[0]().detach()
print(f"recovered -> {out/'trained_model.pkl'}")
print(f"entity emb shape={tuple(emb.shape)}  finite={torch.isfinite(emb).all().item()}  mean_abs={emb.abs().mean().item():.4f}")
EOF
```

### D2 — Regenerating `d2_meta.json` for the random-split model (turn 59; ran, output in App. C15)

It evaluates the recovered model on the 727 test triples with PyKEEN's rank-based evaluator, filtered
with the training triples, and writes the two smoke metrics into
`artifacts/kge_rotate_random/d2_meta.json`.

```bash
python - <<'EOF'
import json, torch
from pathlib import Path
from pykeen.triples import TriplesFactory
from pykeen.evaluation import RankBasedEvaluator

split = "random"
tr = TriplesFactory.from_path_binary(f"artifacts/kge_data/{split}/train_factory")
te = TriplesFactory.from_path_binary(f"artifacts/kge_data/{split}/test_factory")
model = torch.load(f"artifacts/kge_rotate_{split}/trained_model.pkl", weights_only=False).to("cuda")

r = RankBasedEvaluator().evaluate(model, te.mapped_triples,
        additional_filter_triples=[tr.mapped_triples])   # filtered, matches training-time eval
meta = {"split": split, "model": "RotatE", "embedding_dim": 256, "batch_size": 8192, "seed": 42,
        "recovered_from": "rotate_random.pt (epoch-60 best)",
        "smoke_metrics_all_entity_ranking": {
            "MRR_all_entities": r.get_metric("inverse_harmonic_mean_rank"),
            "Hits@10_all_entities": r.get_metric("hits_at_10")},
        "note": "smoke metrics rank against ALL entities; the project metric is D3 (whitelist+strata)"}
Path(f"artifacts/kge_rotate_{split}").mkdir(parents=True, exist_ok=True)
json.dump(meta, open(f"artifacts/kge_rotate_{split}/d2_meta.json", "w"), indent=2)
print(json.dumps(meta, indent=2))
EOF
```

### D3 — Other one-off commands, by reply

| turn | command (in brief) | where | shown to have run? |
|---|---|---|---|
| 7 | A Polars snippet that counts indication edges touching a held-out disease that are not in the holdout positives ("leaky") | App. E3 | No |
| 37 | `ls -la artifacts/kge_rotate_random/` and `ls -lt ~/.data/pykeen/checkpoints/` | App. E18 | The second: App. C10 |
| 37, 39 | Two earlier forms of the recovery, from the best-weights file and from the checkpoint in two steps | App. E18, E19 | No; replaced by D1 |
| 53 | `cat` of both `d2_meta.json` files; `ls -la` of both model folders; `tmux capture-pane -pt <session> \| tail -40` | App. E25 | The disease_cold file's content was pasted: App. C13 |
| 55 | `wc -c` and `python -m json.tool` on the random meta file; a heredoc that loads the random model and prints "loaded ok" | App. E26 | The heredoc: App. C14 |
| 85 | A snippet that bootstraps a 95% interval for one Stratum-A cell from the per-query table | App. E40 | No; `d7_bootstrap_ci.py` took its place |
| 91 | `python -c` printing the value counts of `resolved_class` in `repodb_resolved.parquet` | App. E43 | No |
| 93 | `python -c` printing the columns and shape of `gold_negatives.parquet` | App. E44 | Yes: App. C27 |
| 107 | `python scripts/d4_harness.py --ranker mock --splits disease_cold drug_cold`, then `python scripts/d7_bootstrap_ci.py` | App. E51 | Yes: App. C31 |
| 119 | A shell loop running the harness for two rankers in both modes; two `--paired` runs of `d7_bootstrap_ci.py` | App. E57 | The loop: no. Paired runs of that kind were made (their output is not in the transcript; App. E60, E61) |
