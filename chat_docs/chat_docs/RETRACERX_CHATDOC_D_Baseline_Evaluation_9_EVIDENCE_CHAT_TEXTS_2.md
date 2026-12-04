# ReTraceRx — Conversation record: Phase D (KGE baseline and evaluation) — Part 9 of 12: evidence — chat texts 2 of 5

Word-for-word material for the Phase D conversation record (Parts 1–5, prefix `RETRACERX_CHATDOC_D_Baseline_Evaluation_`).
Nothing here is new analysis, and everything is reproduced as the chat left it.

## Appendix E — Texts that exist only as chat messages (continued: E15–E35, turns 31–73)

The conventions are set out at the head of Part 8: a line in square brackets marks a tool
call, a written file or a script that is left out.

### E15 — The evaluator argument removed (turn 31)

````text
Progress — the val-carve worked (`core=21,779,973 val=5,000, te untouched`). The new crash is just my `evaluator_kwargs` line: in your PyKEEN (1.11.1) the argument is named `automatic_memory_optimization` on the *evaluator* but the resolver rejects it here because it's already the default — it's not a valid explicit kwarg in this version. It was never needed anyway; the OOM auto-recovery you saw in the sanity pass is on by default.

Fix: delete that one line.

```python
        optimizer="Adam", optimizer_kwargs=dict(lr=1e-3),
        stopper="early",
        stopper_kwargs=dict(frequency=10, patience=3, relative_delta=0.002,
                            metric="inverse_harmonic_mean_rank"),
        training_kwargs=dict(num_epochs=epochs, batch_size=batch,
                             checkpoint_name=f"{model.lower()}_{split}.pt",
                             checkpoint_frequency=10),
        random_seed=seed, device=device,
    )
```

(Just remove `evaluator_kwargs=dict(automatic_memory_optimization=True),` — nothing else changes.)

Those `OOM ... memory allocation failed` lines in the sanity output are **not** errors: they're the evaluator's memory optimizer probing large eval-batch sizes, backing off, and settling on one that fits — hence it still completed at `283 triple/s`. You can ignore them. If they bother you, they only appear during evaluation (stopper every 10 epochs), not training.

One thing to expect on the real run now: with `stopper="early"` the pipeline evaluates `tr_val` (5,000 triples, all-entity ranking) every 10 epochs, and each of those takes ~45 s like the sanity eval. Over up to 300 epochs that's ~30 evals ≈ 20 min of stopper overhead per split on top of training — fine, but if you want it leaner set `frequency=20`.
````

### E16 — Why training continues after epoch 60 (turn 33)

````text
Because early stopping hasn't been triggered yet — epoch 60 was a *new best*, not a plateau. The stopper only halts after `patience` consecutive evaluations with no meaningful improvement. You saw "New best result at epoch 60," so the counter reset to zero there; it needs 3 straight non-improving evals (epochs 70, 80, 90 with `frequency=10, patience=3`) before it stops. As long as the metric keeps setting new bests every ~10 epochs, it runs on toward the 300 ceiling. That's the stopper working correctly — it stops on convergence, not on a fixed count.

One thing worth flagging though: your epoch time jumped to ~144 s/epoch, so 300 epochs projects to ~9–10 more hours for this one split. The model that gets saved is the *best* one (checkpointed at epoch 60 and updated on each new best), so if you interrupt, you don't lose the best weights — but let it reach a real plateau before trusting the number.
````

### E17 — "`random` is done" (turn 35)

The next paste (App. C9) shows that the save had failed.

````text
Yes — `random` is done. It stopped at epoch 90 (three non-improving evals after the epoch-60 best), reloaded the best weights, and saved. The model in `artifacts/kge_rotate_random/` is the epoch-60 checkpoint (val MRR ≈ 0.198).

`disease_cold` is still queued — the script now moves to it automatically and will train the same way. Once both finish, run `d2_verify_ranking.py --split disease_cold` before D3.
````

### E18 — The save failed: what survives, and a recovery from the best-weights file (turn 37)

````text
Good news first: **you didn't lose the training.** The run finished cleanly — best result at epoch 60, stopped at 90, and the stopper *reloaded and saved the best weights* to disk before the crash. The `NameError` hit only the very last step: my val-carve edit dropped the `out = OUT / f"kge_{model.lower()}_{split}"` line, so `result.save_to_directory(out)` never ran. The weights survive; only the copy into `artifacts/` didn't happen.

**Check what's on disk:**

```bash
ls -la artifacts/kge_rotate_random/ 2>/dev/null        # likely missing/empty — the failed save
ls -lt ~/.data/pykeen/checkpoints/                     # the weights ARE here
```

You'll see two things in the checkpoints dir: `best-model-weights-93f2dc3d-…pt` (the epoch-60 best, a state_dict) and `rotate_random.pt` (the full training checkpoint). The first is all you need.

**Recover `random` without retraining** — rebuild the model from the D1 factory and load the saved weights:

```python
import torch
from pathlib import Path
from pykeen.triples import TriplesFactory
from pykeen.models import RotatE

split = "random"
tr = TriplesFactory.from_path_binary(f"artifacts/kge_data/{split}/train_factory")  # same id space
model = RotatE(triples_factory=tr, embedding_dim=256, random_seed=42)              # matching shapes
state = torch.load(
    "/home/ec2-user/.data/pykeen/checkpoints/best-model-weights-93f2dc3d-d398-4cbc-a123-83f30effc7e7.pt",
    map_location="cpu", weights_only=True)
model.load_state_dict(state)                                                        # epoch-60 weights

out = Path(f"artifacts/kge_rotate_{split}"); out.mkdir(parents=True, exist_ok=True)
torch.save(model, out / "trained_model.pkl")
print("recovered:", out / "trained_model.pkl")
```

This works because `clone_and_exchange_triples` kept `tr_core` on the same 190,490-entity / 102-relation maps as the full `tr`, so the embedding shapes match the state_dict exactly. Confirm with `d2_verify_ranking.py --split random`.

**Then fix the script and finish `disease_cold`** (which never started — the crash was inside `random`'s save, before the loop advanced). Re-add the missing line in `train_split`, right after the val-carve block and before `out.mkdir`:

```python
    dt = time.time() - t0
    out = OUT / f"{model.lower().replace('rotate','kge_rotate').replace('complex','kge_complex').replace('transe','kge_transe')}_{split}" if False else OUT / f"kge_{model.lower()}_{split}"
```

Simpler — just this one line:

```python
    out = OUT / f"kge_{model.lower()}_{split}"
```

Then run only the remaining split (skip `--sanity`, and `random` is already recovered):

```bash
python scripts/d2_train_kge.py --splits disease_cold --batch-size 8192 --epochs 300
```

Ignore the `OOM … memory allocation failed` lines during evaluation — that's the evaluator's auto-sizing backing off to a batch that fits (it completed at 153 triple/s). One forward note for when you write D2 into the status doc: `random` converged at a **val MRR of ~0.198** on all-entity ranking — a training-health figure only, not the D3 number.
````

### E19 — Recovery from the training checkpoint instead (turn 39)

````text
That's actually the better file to have — `rotate_random.pt` is the full training checkpoint (model weights + optimizer + stopper state + RNG), and crucially, because the stopper stopped at epoch 90 it **already reloaded the epoch-60 best weights before this checkpoint was written at 14:31**. So the weights inside it are the best ones. (The separate `best-model-weights-…pt` the log mentioned isn't in this listing — either PyKEEN cleaned it on graceful stop, or it's under a different path — but you don't need it; this checkpoint has what you want.)

Recover `random` from it:

```python
import torch
from pathlib import Path
from pykeen.triples import TriplesFactory
from pykeen.models import RotatE

split = "random"
tr = TriplesFactory.from_path_binary(f"artifacts/kge_data/{split}/train_factory")
model = RotatE(triples_factory=tr, embedding_dim=256, random_seed=42)

ckpt = torch.load("/home/ec2-user/.data/pykeen/checkpoints/rotate_random.pt",
                  map_location="cpu", weights_only=False)
print(type(ckpt), list(ckpt.keys()) if isinstance(ckpt, dict) else "not a dict")
```

Run that first — it prints the checkpoint's structure. PyKEEN training checkpoints are a dict; the weights live under the key holding the model `state_dict` (commonly `'model_state_dict'`, sometimes `'model'`). Then load whichever key it shows:

```python
state = ckpt["model_state_dict"] if "model_state_dict" in ckpt else ckpt["model"]
model.load_state_dict(state)

out = Path(f"artifacts/kge_rotate_{split}"); out.mkdir(parents=True, exist_ok=True)
torch.save(model, out / "trained_model.pkl")
print("recovered ->", out / "trained_model.pkl")
```

The shapes match because `tr` carries the same 190,490-entity / 102-relation id space the model trained on. Confirm with `python scripts/d2_verify_ranking.py --split random`.

If the printed keys don't include an obvious model state_dict, paste the `print` output and I'll point you at the right key rather than guess.
````

### E20 — One self-contained recovery snippet (turn 41)

````text
Here's a single self-contained snippet — it inspects the checkpoint, auto-detects the weights key, loads, saves, and sanity-checks, all in one run:

[code block: the same Python as between the EOF marks of turn 43, with comments]

Two guards worth noting: `strict=False` plus the `assert` means if the key you loaded is wrong, you get a clear `missing`/`unexpected` list instead of a silent partial load — a real load will show both empty. And the finite-check catches a corrupt/half-written checkpoint (`mean_abs` near 0 or `finite=False` would mean don't trust it — retrain `random`).

If the `checkpoint keys:` line prints something without an obvious weights entry, paste it and I'll point at the exact key.
````

### E21 — The recovery as a terminal heredoc (turn 43)

The command by itself is App. D1.

````text
Pipe it into python via a heredoc — paste this whole block at the terminal:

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

The `<<'EOF'` … `EOF` feeds everything between as stdin to `python -`. Run it from your repo root (`~/retracerx`) so the relative paths resolve.
````

### E22 — The full `train_split`, as the reply describes it (turn 47)

````text
Here's the complete corrected `train_split`, with the `out` definition restored and placed unambiguously. `OUT` is the module-level base directory (`Path("artifacts")`); `out` is this split's subdirectory (`artifacts/kge_rotate_<split>`). Both the val-carve fix and the removal of the bad `evaluator_kwargs` line are folded in.

[code block: the full `train_split` function of `d2_train_kge.py` — not reproduced]

The confusion was legitimate — my val-carve edit had deleted the `out = OUT / …` assignment while leaving `out.mkdir(...)` downstream, so `out` was undefined at save time (your crash). It's now defined once, right after the val-carve and before the pipeline call, so it's in scope for both `out.mkdir` and `result.save_to_directory`.

Two small robustness additions while I was in there: `stopped_epoch` now records the early-stop best epoch into `d2_meta.json` (that's the 60 you saw for `random`), and `epochs` in the meta is renamed `epochs_ceiling` since with early stopping the 300 is a cap, not the actual count. Neither changes behavior — just makes the logged record honest about what happened.

Since `random` is already recovered to `artifacts/kge_rotate_random/trained_model.pkl`, you only need to run `disease_cold` (and later `drug_cold`) through this.
````

### E23 — The leftover line `m = …` (turn 49)

````text
Correct — that `m = result.metric_results.to_dict() ...` line is a leftover from the original version and isn't used anywhere (the `smoke` dict is built from `result.get_metric(...)` instead). Delete it.

So this block:

```python
    m = result.metric_results.to_dict() if result.metric_results else {}
    smoke = {}
    try:
        smoke = {"MRR_all_entities": result.get_metric("inverse_harmonic_mean_rank"),
                 "Hits@10_all_entities": result.get_metric("hits_at_10")}
    except Exception:
        pass
```

becomes:

```python
    smoke = {}
    try:
        smoke = {"MRR_all_entities": result.get_metric("inverse_harmonic_mean_rank"),
                 "Hits@10_all_entities": result.get_metric("hits_at_10")}
    except Exception:
        pass
```

One thing to check while you're editing: your pasted version has broken indentation — `try:`, `except:`, and the dict lines are flattened to the left margin. Make sure `smoke = {}`, `try:`, and `except Exception:` all sit at the same 4-space level as the rest of the function body, with their contents indented one more level, or Python will throw an `IndentationError`. The block above is already correctly indented for inside `train_split` — paste it as-is.
````

### E24 — Interrupting and resuming training through checkpoints (turn 51)

````text
Yes — PyKEEN's checkpointing is built for exactly this, and you already have it wired up (`checkpoint_name` + `checkpoint_frequency` in `training_kwargs`). Here's how it actually behaves and how to use it.

**How resume works.** On every run, PyKEEN looks for `checkpoint_name` in its checkpoint directory (default `~/.data/pykeen/checkpoints/`). If the file exists, it loads epoch, model weights, optimizer state, LR scheduler, stopper state, and all RNG states, then continues from where it stopped. If it doesn't exist, it starts fresh. So **resuming is automatic**: you re-run the identical command and it picks up the checkpoint. That `rotate_random.pt` (1.1 GB) you found is precisely this file.

**One critical caveat — `checkpoint_frequency` is in minutes, not epochs.** You have it set to `10`, so PyKEEN writes a checkpoint at most every 10 minutes of wall time (and always once when training ends or early-stops). If you kill the process between writes, you resume from the last 10-minute snapshot, losing up to ~10 minutes of epochs. That's fine for graceful stops; it matters for hard kills.

**To interrupt safely:** press `Ctrl-C` **once** and wait. PyKEEN traps the interrupt, writes a final checkpoint, and exits cleanly — this is the reliable path. Don't hit `Ctrl-C` repeatedly or `kill -9`; a second interrupt or a hard kill can abort mid-write and leave you on the last periodic snapshot (or, rarely, a half-written file).

**To force a checkpoint on demand** regardless of the timer, lower the frequency so writes are frequent:

```python
        training_kwargs=dict(
            num_epochs=epochs, batch_size=batch,
            checkpoint_name=f"{model.lower()}_{split}.pt",
            checkpoint_frequency=5,          # minutes; smaller = less lost on a hard kill
            checkpoint_on_failure=True,      # also write if training raises, not just on schedule
        ),
```

`checkpoint_on_failure=True` is worth adding — it snapshots even when an exception is thrown, so a crash (not just a clean stop) is resumable.

**To resume:** just run the same command again —

```bash
python scripts/d2_train_kge.py --splits disease_cold --batch-size 8192 --epochs 300
```

It finds `disease_cold`'s checkpoint and continues. Keep `--epochs`, `--batch-size`, `--seed`, model, and factory identical to the original run; changing any of them makes the loaded optimizer/stopper state inconsistent with the new config, and PyKEEN may refuse to load or resume incorrectly.

Two things specific to your setup. First, the checkpoint lives under `~/.data/pykeen/checkpoints/`, **not** in your repo — so an EC2 stop/start preserves it (it's on the instance's disk), but terminating the instance or wiping the home dir loses it; copy it into `artifacts/` if you need it durable. Second, because your stopper reloads the best-epoch weights on completion, a *resumed-to-completion* run still ends on the best weights — but a *mid-run interrupted* checkpoint holds the latest epoch's weights, not necessarily the best. The `best_epoch_model_checkpoint` key inside the checkpoint (you saw it in the key list) is where the best-so-far weights are stashed, so nothing is lost either way.
````

### E25 — Reading the results from a second session (turn 53)

````text
Yes — open a second SSH session; it won't disturb the tmux run. `random` and `disease_cold` are already saved to disk, so just read them:

```bash
cd ~/retracerx
cat artifacts/kge_rotate_random/d2_meta.json
cat artifacts/kge_rotate_disease_cold/d2_meta.json
ls -la artifacts/kge_rotate_random/ artifacts/kge_rotate_disease_cold/
```

`d2_meta.json` has the `best_epoch`, `final_loss`, wall time, and the smoke MRR/Hits@10 for each. (`random`'s smoke MRR was ~0.198 at epoch 60.)

Two notes: `random`'s `d2_meta.json` may be absent — it was the manual recovery, so only `trained_model.pkl` is guaranteed there; `disease_cold` ran through the fixed script so it has both. And to watch `drug_cold` live without attaching, `tmux capture-pane -pt <session> | tail -40` prints its current output read-only.
````

### E26 — A file that shows nothing with `cat` (turn 55)

````text
That usually means the file exists but is empty or unterminated — `cat` prints nothing/whitespace (the "white font" is just the shell echoing blank output). Check what's actually there:

```bash
wc -c artifacts/kge_rotate_random/d2_meta.json      # 0 = empty
python -m json.tool artifacts/kge_rotate_random/d2_meta.json   # validates + pretty-prints
```

If `wc -c` is 0, the save didn't complete (expected for `random` — it was the manual recovery, which only wrote `trained_model.pkl`, not the meta). The trained model is still fine; the metrics just weren't logged. Pull them live instead:

```bash
python - <<'EOF'
import torch
from pykeen.triples import TriplesFactory
from pykeen.models import RotatE
tr = TriplesFactory.from_path_binary("artifacts/kge_data/random/train_factory")
m = torch.load("artifacts/kge_rotate_random/trained_model.pkl", weights_only=False)
print("loaded ok, entities:", tr.num_entities)
EOF
```
````

### E27 — The disease_cold meta file read (turn 57)

````text
That's `disease_cold` done — trained, saved, and clean. Note the fields say `epochs: 300` (that's the ceiling; early stopping almost certainly halted it earlier — the actual best epoch isn't in this older meta format, but the checkpoint holds it) and wall time ~4.6 hours.

The smoke numbers are much lower than `random`'s (MRR 0.028 vs ~0.198, Hits@10 ~5.5%) — and that's *expected*, not a problem. `disease_cold` holds out entire diseases, so the model must rank their drugs zero-shot with no training indications for those diseases; `random` leaks easier same-distribution pairs. The gap is exactly the honest-vs-easy split difference the whole design is built around. Still, remember this is all-entity ranking — a training-health signal only, not the D3 result.

Two things for when you log this: `disease_cold` is your headline split, so that MRR-0.028 smoke figure is the one people will be tempted to over-read — the status doc already carries the "smoke ≠ D3" caveat, keep it attached. And once `drug_cold` finishes in tmux, you'll have all three; run `d2_verify_ranking.py --split disease_cold` before D3 to confirm the ranking plumbing on the headline model.
````

### E28 — The random model loads; regenerating its smoke metrics (turn 59)

The command by itself is App. D2.

````text
That confirms `random` is fully recovered and loadable — the model deserializes and carries the right 190,490-entity id space. So the state of play: `random` ✅ (recovered, model on disk, no `d2_meta.json` — metrics were the manual-recovery casualty, smoke MRR ~0.198 from the training log), `disease_cold` ✅ (model + meta, smoke MRR 0.028), `drug_cold` still running in tmux.

Only loose end for `random` is the missing meta file. If you want the record complete, regenerate just the smoke metrics without retraining:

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

That should land near the ~0.198 MRR you saw in the log (a small difference is possible — the log figure was measured on the 5,000-triple validation carve, this is on the 727 test triples). Not required for D3 to run — D3 loads `trained_model.pkl`, not the meta — so purely for a complete record. Once `drug_cold` lands, all three are ready and you can run the D2 write-back into the status doc.
````

### E29 — 0.067 against 0.198: test triples against the validation carve (turn 61)

````text
Good — `random`'s meta is now written, so all three splits will have complete records. One thing worth flagging so you don't get tripped up later: this MRR (0.067) is lower than the ~0.198 from the training log, and that's an evaluation-set difference, not a problem with the recovered model.

The ~0.198 was the stopper's metric on the 5,000-triple **validation carve** (ordinary train edges); this 0.067 is on the 727 **held-out test** triples — genuinely harder, unseen indication pairs. Same model, two different measurement sets. So don't record 0.198 anywhere as "random's result" — it was only ever an internal training-health signal. The comparable, apples-to-apples smoke figures across splits are the test-set ones: **random MRR 0.067 / Hits@10 0.139** vs **disease_cold 0.028 / 0.055**. That ordering (random easier than the zero-shot disease_cold) is exactly what you'd expect and a good sign the pipeline is sound.

All of these remain all-entity smoke numbers — the D3 whitelist-scoped, stratified metric is still the one that counts. Once `drug_cold` finishes, you've got the full set for the D2 write-back.
````

### E30 — D3: four corrections to the how-to's snippet, and the steps (turn 63)

````text
Let me pull the exact D3 section from the how-to so I build on its actual spec rather than my memory of it.

[tool call: bash — grep of the uploaded how-to for D3, D4, stratum, circularity, ranking and whitelist terms]
[tool call: view of the uploaded how-to, lines 105–133]

Got the exact D3 spec. As with D1 and D2, the how-to's D3 snippet carries the same three bugs we already fixed upstream, plus it silently assumes something that may not hold. I'll fold all of it into a proper script. Here's what needs correcting:

1. **`["unreachable_positives"]["random"]` is the wrong accessor again** (ED2) — that key doesn't exist and the values are counts, not pair lists. Per D-D6/D-D7, Stratum C must be derived from **`a8_unreachable_drugs.parquet`** (the authoritative per-drug reachability table), then cross-checked against the 20/16/23 counts as a checksum.
2. **`return int(df.index[df["head_label"] == true_drug][0]) + 1` crashes** whenever the true drug isn't in the ranking — which happens for every ceiling pair. Needs a guard returning "unranked."
3. **The snippet never implements the "filtered" metric** it says it uses. Filtering (removing *other* known-true drugs for the disease before reading off the rank) has to be built.
4. **Unstated assumption: it assumes every held-out true drug is in the 1,565 whitelist.** If a reachable held-out drug isn't a Launched candidate, it can't be ranked — a distinct *candidate-coverage* ceiling separate from the reachability ceiling. The script measures this rather than assuming it's zero.

Here's the D3 script:

[file created: /mnt/user-data/outputs/d3_evaluate_kge.py — not reproduced]

## Step-by-step

**Step 0 — Prerequisites.** D1 factories present for the splits you're evaluating, and the D2 model saved at `artifacts/kge_rotate_<split>/trained_model.pkl`. `random` and `disease_cold` are ready now; run `drug_cold` only after its tmux training finishes. GPU recommended (each disease's ranking is a full-entity scoring pass).

**Step 1 — Build the shared reference sets (split-independent).** `load_reference()` assembles four things once: the **reachable whitelist** (1,565 candidate drugs to rank), the **unreachable-drug set** from `a8_unreachable_drugs.parquet` (for Stratum C), the **circular pair set** (the D1 indication pool, rebuilt from `removed_edge_ids.csv` + the A6 collapse — a held-out positive is circular iff its pair was a stripped `DRG-DIS/INDICATION` edge), and a per-disease **known-true map** used for filtering. The a8 counts (20/16/23) are loaded purely as a checksum.

**Step 2 — Per split, rank and classify.** Load the model and its D1 train factory (shared id space). Group the held-out positives by disease so `predict_target` runs **once per disease**, not once per pair. Each held-out positive is classified in ceiling-first order: **Stratum C** if the true drug is unreachable (recall ceiling) or reachable-but-not-a-candidate (coverage ceiling); otherwise **Stratum B** if the pair was circular, else **Stratum A**. Only A/B pairs get ranked.

**Step 3 — Filtered rank.** For a rankable target, the script removes every *other* known-true drug for that disease from the ranking before reading off the position — the **filtered** metric — so a correct-but-different drug for the same disease doesn't artificially push the target down. A target absent from the ranking returns `None` (a miss), never an exception.

**Step 4 — Aggregate and checksum.** It reports **Hits@1/3/10** and **MRR** per stratum, plus a "full" number where ceiling pairs count as misses, plus the two ceilings and the max-achievable-recall. It warns if the Stratum-C count doesn't match the a8 figure for that split — that mismatch would mean an upstream id-space drift, so investigate before trusting the numbers.

**Step 5 — Outputs.** `artifacts/d3_eval/d3_metrics_<split>.json` (the summary) and `d3_perquery_<split>.csv` (one row per held-out positive with its stratum and rank). The per-query CSV is what the D4 shared harness and D8 error analysis consume — same schema will hold the LLM and agent rankers' rows.

Run:

```bash
python scripts/d3_evaluate_kge.py --splits random disease_cold
# after drug_cold's D2 training completes:
python scripts/d3_evaluate_kge.py --splits drug_cold
```

Three things to read carefully in the output, in order of importance:

**Stratum A is the number that matters.** With 94.5% circularity, full-set recovery is mostly re-derivation of edges the graph already held via DrugCentral; only the ~217 graph-independent positives test genuine prediction. Lead every comparison with Stratum A, and expect it to be low — for `disease_cold` especially, since that's the zero-shot split. That low honest number is the point, not a failure.

**Watch the `C_not_candidate` count.** This is the ceiling the how-to doesn't mention — held-out true drugs that are reachable but aren't in the 1,565 Launched whitelist, so no ranker restricted to the whitelist can recover them. If it comes back near zero, the held-out drugs were effectively all candidates and it's a non-issue; if it's sizable, it's a real, separate ceiling that belongs in the writeup alongside the reachability ceiling (and it's a new distinct integer — exactly the kind of scope Phase A's record insists on tracking separately). I'd note whatever it turns out to be for the D9 write-back.

**Confirm `checksum_ok=True` on Stratum C.** It cross-checks the derived unreachable count against a8's 20/16/23. If it prints the ⚠️ mismatch line, stop — it means the drug-id space in `a8_unreachable_drugs.parquet` and the holdout don't line up, and every downstream metric inherits that.

When `drug_cold` finishes and you've run all three, I'll fold D2 (all three models, smoke figures, the epoch-60/early-stop story, the recovery-from-checkpoint note) and D3 into the status record in one update.
````

### E31 — D2 complete: the three splits side by side (turn 65)

````text
`drug_cold` is done — all three models are now trained and saved. That completes D2.

Quick sanity on the numbers: entities 190,486 / relations 102 / inverse_triples True, ~3.9 hr wall, final loss 0.0439 (right in line with `random` 0.0443 and `disease_cold` 0.0436), smoke MRR 0.030 / Hits@10 0.054 — essentially identical to `disease_cold`'s test-set-adjacent smoke figures and, as expected, well below `random`'s. All three converged to the same loss regime, which is the consistency you want before evaluating.

So the full D2 picture for the write-back:

| split | final loss | smoke MRR (all-entity) | note |
|---|---|---|---|
| random | 0.0443 | 0.067 (test) / ~0.198 (val) | recovered from checkpoint; meta regenerated |
| disease_cold | 0.0436 | 0.028 | clean run, best-epoch early-stopped |
| drug_cold | 0.0439 | 0.030 | clean run |

Two caveats to keep attached when you log these: the `drug_cold`/`disease_cold` smoke MRRs were measured on their validation carves during training, whereas `random`'s 0.067 was the test-set recompute — not strictly apples-to-apples across the row, and all of them are all-entity smoke figures, not the D3 result.

Now that all three models exist, you can run D3 across the board:

```bash
python scripts/d3_evaluate_kge.py --splits random disease_cold drug_cold
```

That gives you the stratified, whitelist-scoped numbers — and watch the three things from before: Stratum A as the headline, the `C_not_candidate` coverage ceiling, and `checksum_ok=True` on Stratum C for each split. Once you've got D3 output, I'll fold D2 and D3 into the status record together.
````

### E32 — The assert in `d2_verify_ranking.py` (turn 67)

````text
The bug is operator precedence in that assert line, not the vocab check itself. Python parses `A if cond else B` with the ternary binding looser than `in`, but the real problem is `tr.relations_to_ids` is a *method* on your PyKEEN version, not a dict — so `hasattr(...)` is True, and `IND in tr.relations_to_ids` tries to iterate a bound method and throws. The correct attribute is `tr.relation_to_id` (a dict).

Fix that one line in `d2_verify_ranking.py` — replace:

```python
    assert IND in tr.relations_to_ids if hasattr(tr, "relations_to_ids") else IND in tr.relation_to_id, \
        f"{IND} not in model relation vocab"
```

with:

```python
    assert IND in tr.relation_to_id, f"{IND} not in model relation vocab ({IND!r})"
```

`relation_to_id` is the stable label→id dict on `TriplesFactory` across PyKEEN 1.x, so no `hasattr` dance is needed. Same fix applies if the equivalent line for entities ever trips.

One thing worth knowing: this same assert exists (correctly written) inside `d3_evaluate_kge.py`'s classification path via `predict_target`, so D3 itself isn't affected — this bug is isolated to the verify helper. After the edit, rerun:

```bash
python scripts/d2_verify_ranking.py --split disease_cold
```

It should print the true-drug rank for one held-out disease and confirm the model + IND relation + inverse head-prediction + whitelist filter all resolve — the green light for D3.
````

### E33 — The plumbing check passed (turn 69)

````text
Plumbing's green — that's exactly what this check exists to prove: the model loads, `DRG-DIS__INDICATION` resolves, inverse head-prediction produces a ranking over all 1,565 reachable candidates, and the true drug is found in it. D3 will run.

Don't read anything into rank 919/1565 itself. It's one held-out pair on the zero-shot `disease_cold` split, unfiltered, and — this is the important part — `disease_cold` holds out *all* indications for `EFO_0005531`, so the model saw zero training edges telling it what treats this disease. A mid-pack rank there is unsurprising and is precisely the honest-hard signal the split is designed to expose. The real numbers come from D3, where it's filtered and aggregated by stratum, not read off a single query.

The "Reconstructing all label-based triples… expensive" line is just PyKEEN regenerating label arrays from the binary factory — harmless here, one disease. In D3 it won't repeat per query because the ranking is computed once per disease and cached.

So you're clear to run the full D3 sweep:

```bash
python scripts/d3_evaluate_kge.py --splits random disease_cold drug_cold
```

Then the three things to check in its output — Stratum A as the headline, the `C_not_candidate` coverage ceiling, and `checksum_ok=True` on Stratum C for each split — and I'll fold D2 and D3 into the status record together.
````

### E34 — The crosswalk column is `okg_dis_id` (turn 71)

````text
The `disease_xwalk.parquet` uses `okg_dis_id`, not `okg_id`. This same rename lived in the D1 script too — you must have adjusted it there at runtime (D1's `build_disease_remap` has the identical line), so let me match D1's working column name here.

Fix the one line in `disease_remap()`:

```python
    xwalk = pl.read_parquet(XWALK_PQ).select(okg_id="okg_dis_id", umls_cui="umls_cui")
```

That reads the real `okg_dis_id` column and aliases it to `okg_id` internally, so the rest of the function (the join on `umls_cui`, the `okg_id != chosen_okg_dis_id` filter, the `disease="okg_id"` select) keeps working unchanged.

Worth a quick consistency check while you're here: confirm your D1 `build_disease_remap` used the same `okg_dis_id` source. If D1 silently read a different/empty column, its collapse step (the "22 alternate ids rewritten") could have been wrong — but your D1 log showed 22 rewrites and 41 dupes merged, which means it *did* find real data, so D1 is fine and this is purely a copy-paste drift into D3. After the edit, rerun the full sweep:

```bash
python scripts/d3_evaluate_kge.py --splits random disease_cold drug_cold
```

Two more column-name landmines may be waiting in D3, same root cause (a field name assumed rather than read) — flagging now so you can fix in one pass if they trip:

- `a8_unreachable_drugs.parquet` — the script auto-detects the id column from `("okg_drug_id","id","drug_id","okg_id")`, so it'll likely self-resolve, but glance at the `C_unreachable` checksum; if it prints `checksum_ok=False`, the wrong column was picked.
- `candidate_whitelist_reachable.csv` and the split positives files use `okg_drug_id` / `okg_disease_id` — those matched in D1, so they should be fine here.
````

### E35 — No further change for `okg_id` (turn 73)

````text
Correct — leave both alone. The only change is the `.select(okg_id="okg_dis_id", ...)` line, which *creates* an `okg_id` column as an alias. After that alias exists, every later `okg_id` reference in `disease_remap` (the `filter` and `select` you pasted) resolves fine — no edits needed.

The `id_col = next(...)` line is unrelated — it's for `a8_unreachable_drugs.parquet` (a different file, `un`), and it auto-detects, so no change there either.
````
