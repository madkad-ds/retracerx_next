# ReTraceRx — Conversation record: Phase D (KGE baseline and evaluation) — Part 8 of 12: evidence — chat texts 1 of 5

Word-for-word material for the Phase D conversation record (Parts 1–5, prefix `RETRACERX_CHATDOC_D_Baseline_Evaluation_`).
Nothing here is new analysis, and everything is reproduced as the chat left it.

## Appendix E — Texts that exist only as chat messages

Sixty-four of the chat's 68 assistant turns, in turn order, each reproduced with its own markup
(App. E1–E64, over Parts 8–12). The other four are quoted in the turn log (§4 of Part 1): the
reply that broke off at turn 1, and the one-line replies of turns 45, 77 and 123.

A line in square brackets inside a reproduced reply marks what was left out at that place: a
tool call, a file the reply wrote, a script. Scripts and whole functions are not reproduced
(§5.1 of Part 2 describes them). Short code that a reply gave for editing a script by hand, and
commands to paste into the terminal, are part of the reply and stay in it: for most of the
edits made on the box they are the only record of what was changed.

The replies are reproduced as they were written. Where a later turn corrected one, or where
the documenter found a statement that the chat's own pastes do not bear out, that is recorded
in §8.3 and §8.5 of Part 4, not here.

### E1 — D1: three corrections to the how-to's sketch, and what the script does (turn 3)

````text
The Phase D file came through this time. Let me read it.

[tool call: view of /mnt/user-data/uploads/ReTraceRx_PhaseD_Baseline_Evaluation_HowTo_v2_1_.md]

I've read the full Phase D how-to and cross-checked it against the Phase A status record. Here's the important part before any code: **the D1 sketch in the how-to has three gaps that the Phase A record itself flags as recurring failure modes**, so I'm going to give you a corrected, runnable version and explain each divergence. Let me define terms as they come up.

## What D1 is actually doing

**KGE** *(Knowledge Graph Embedding — it learns a vector for every node and every relation so that a missing edge can be scored for plausibility)* is **transductive** *(it can only score entities and relations it saw during training)*. Phase A removed the entire `DRG-DIS` label from `kge_triples.tsv`, so the indication ("treats") relation is simply *not in the file*. If you train on the file as-is, the baseline has no `treats` relation to score and silently becomes meaningless (Phase D pitfall #1).

So D1's job is to rebuild one training table per **holdout** *(a fixed test set, frozen once and never trained on)* split:

> **train = mechanism triples ∪ train-split indication edges**, **test = held-out indication edges**, with an ironclad guarantee that no test pair leaks into train.

## Three corrections I'm making to the how-to's D1 code

1. **Don't hardcode the relation string.** The how-to writes `IND = "DRG-DIS__INDICATION"` but elsewhere spells it `DRG_DIS__INDICATION` (hyphen vs. underscore), and D9 explicitly says to file errata "if the exact relation string differs." Guessing the casing of a composite relation is exactly Phase A pitfall #3 ("read the census array, not the sentence about it"). So the script **derives** the composite convention from the surviving `DRG-*` relations actually present in `kge_triples.tsv`.

2. **Apply the A6 disease-collapse map before splitting.** A6 collapsed 21 UMLS CUIs *(Concept Unique Identifiers — the disease IDs in the UMLS medical thesaurus)* that each pointed at two OptimusKG disease nodes down to one "chosen" node, and the holdout is keyed on the *chosen* IDs. But `removed_edge_ids.csv` carries the graph's raw node IDs, which include the *non-chosen alternates*. If you split without normalizing, a held-out pair can slip back into training under its alternate disease ID — silent leakage, the precise bug class the Phase A record guards against (G5). The how-to's D1 skips this.

3. **Split-aware exclusion, and via anti-join not a per-row Python UDF.** For the `random` split, excluding the exact test pairs is right. But for the cold splits the definition is "hold out *all* indications for a set of diseases/drugs" — so `disease_cold` must drop every indication edge touching a held-out *disease*, not just the listed pairs, or the "zero-shot" premise the project headlines is quietly violated. An **anti-join** *(keep only left rows with no match on the right)* is faster and less fragile than the sketch's `map_elements` lambda over ~57k rows.

Here's the consolidated script:

[file created: /mnt/user-data/outputs/d1_assemble_kge_data.py — not reproduced]

## Step-by-step (what the script does, in order)

**Step 0 — Prerequisites.** Activate the Phase A venv (`source .venv-data/bin/activate`); it already has `pykeen` and `polars`. Confirm these frozen inputs exist: `data/kge_triples.tsv`, `data/holdout/removed_edge_ids.csv`, `data/a6_disease_collapse.parquet`, `data/holdout/disease_xwalk.parquet`, `data/holdout/a8_reachability.json`, and the per-split positives file. The one path I couldn't verify from the documents is the per-split positives filename — the how-to uses `data/holdout/splits/{split}_holdout_positives.csv`, while the Phase A bundle listed a single `holdout_positives.csv`. Check your actual `data/holdout/` layout and adjust `SPLIT_POS` if needed.

**Step 1 — Derive the composite indication relation string.** Load `kge_triples.tsv`, take the unique relation strings, find a surviving `DRG-*` relation, read the joiner character it uses, and build `DRG<joiner>DIS__INDICATION` to match. The script asserts the string is *absent* from the file — if it's present, `DRG-DIS` was not fully stripped and you should stop and recheck A7. This replaces the hardcoded guess.

**Step 2 — Build the disease-collapse remap.** Join `disease_xwalk` (`okg_id → umls_cui`) to `a6_disease_collapse` (`umls_cui → chosen_okg_dis_id`) to get `alternate_okg_id → chosen_okg_id`, keeping only the ~handful of real rewrites. If your collapse parquet uses different column names, the assertion will tell you immediately rather than failing silently downstream.

**Step 3 — Recover and normalize indication edges.** Filter `removed_edge_ids.csv` to `label == DRG-DIS` and `relation == INDICATION`, rename `from/to → drug/disease`, apply the remap to the disease column, then dedupe. This is the pool that becomes train + circular-test indications.

**Step 4 — Per split, build the factory pair.** Read that split's held-out positives, normalize their disease IDs the same way (idempotent, since the holdout is already collapsed — it just guarantees one ID space). Then exclude training indications by split type: exact pairs for `random`, all edges touching a held-out **drug** for `drug_cold`, all edges touching a held-out **disease** for `disease_cold`. Assert zero held-out pairs survive in train. Concatenate `mechanism ∪ train-indications`, write to a temp TSV, and build the training `TriplesFactory` with `create_inverse_triples=True` — this is where the inverse/directionality handling that A8 deferred (D-A8-2) actually lands, so ranking drugs *for* a disease uses the inverse of the indication relation. **inverse triples** *(automatically generated reverse edges so the model can score both directions of a relation)*.

**Step 5 — Guard the transductive test vocabulary.** Because KGE can only score entities it trained on, the test factory keeps only pairs whose drug and disease both appear in the training vocabulary; it reports how many are dropped and prints the split's expected unreachable count (23/16/20) from `a8_reachability.json` for cross-checking. These unscoreable pairs are the recall-ceiling set that D3 reports rather than scores — the script saves them into `d1_meta.json` so D3 can pick them up directly.

**Output.** Per split, `artifacts/kge_data/<split>/` gets a `train_factory/`, a `test_factory/`, and `d1_meta.json` (relation string, triple counts, unscoreable pairs). D2 loads those two factories straight into `pipeline(...)` — no rebuild.

I couldn't execute this here since the `data/` tree isn't in this environment, so treat the counts as populated at runtime. Two things worth watching when you run it: the printed `unscoreable(missing entity)` count should line up closely with the a8 unreachable count for that split (a large gap means an ID-space mismatch somewhere upstream), and the derived `IND` string should be logged to `d1_meta.json` so D9's erratum step can confirm it against the A2 census.

One judgment call I made rather than leave implicit: for `disease_cold` I exclude by held-out **disease set**, not just the listed test pairs. If your frozen `disease_cold` positives are already exhaustive per disease, this changes nothing; if they aren't, it's the difference between a true zero-shot test and a leaky one. If you have a reason to prefer pair-level exclusion there, that's the one line to change.
````

### E2 — The relation string: hyphen in the triples, underscore in Neo4j (turn 5)

````text
[tool call: project_knowledge_search, query "Neo4j relationship type underscore composite label relation hyphen"]

Confirmed — true, and it's in the record.

- **KGE triples (`kge_triples.tsv` / PyKEEN):** hyphen — `DRG-DIS__INDICATION`. The composite is built from the verbatim edge `label` column, which keeps the hyphen.
- **Neo4j (A3, decision D13):** underscore — `DRG_DIS__INDICATION`. Cypher's `-[:TYPE]->` syntax collides with a hyphen in the type name, so A3 normalized `-`→`_` to avoid backtick-escaping everywhere.

Two artifacts, two casings, same underlying `(label, relation)` pair.

**Optimal handling going forward:** treat the `(label, relation)` two-column pair in `canon_edges` as the single source of truth, and never hardcode the composite string. Generate it per-consumer with one tiny helper and a documented rule:

```python
def composite(label: str, relation: str, target: str) -> str:
    lab = label.replace("-", "_") if target == "neo4j" else label   # PyKEEN/TSV keep hyphen
    return f"{lab}__{relation}"
```

For D1 specifically, the safest form isn't even the helper — it's to **derive the string from the file you're operating on** (which the script already does), so it self-corrects to whatever casing that artifact actually uses rather than trusting a constant. Record the derived string in `d1_meta.json` so D9's erratum check can confirm it against the A2 census once.
````

### E3 — Pair-level against set-level exclusion on the cold splits (turn 7)

````text
The distinction is about *what counts as leakage* in the `disease_cold` split, so let me build it up from the pieces.

A **holdout** *(a fixed set of drug→disease pairs set aside and never trained on)* can be carved out of the data in different ways, called **splits**. The `disease_cold` split *(a "cold-start" partition where you hold out a whole set of diseases, so none of their indications appear in training)* has a specific promise baked into its name: the test diseases must be **zero-shot** *(the model has seen zero training examples of that disease in the "treats"/indication relation)*. That promise is the entire reason the split exists — line 78 of the how-to says the model "must predict indications zero-shot from mechanism structure." If a held-out disease sneaks even one indication edge into training, the split quietly stops being zero-shot.

Now the two ways to remove training indications:

- **Pair-level exclusion** (what the how-to sketch does, and what's correct for `random`): drop only the exact `(drug, disease)` pairs that are listed in the holdout positives file.
- **Set-level exclusion** (my change for `disease_cold`): drop *every* indication edge whose disease is one of the held-out diseases, whether or not that specific pair is in the holdout list.

Here's the concrete leak. Say disease **D** is held out, and the holdout positives list `(drugA, D)` and `(drugB, D)` — the two pairs you'll score at test time. But in the full graph, **D** also had an indication edge to **drugC**, and `(drugC, D)` never made it into the holdout positives (maybe drugC isn't in the reachable whitelist, or it was dropped as non-evaluable for some other reason). With pair-level exclusion, `(drugC, D)` stays in training. The model now *has* seen D participate in the indication relation — it learns how D attaches via "treats" — which helps it rank drugs for D at test time. The specific test pairs never leaked, but the relation-level signal for D did. Your `disease_cold` score comes out better than a genuine zero-shot test should allow. Set-level exclusion removes `(drugC, D)` too, enforcing the real definition: D appears in zero training indications.

Two things make this safe rather than a judgment call I'm imposing blindly. First, set-level exclusion for `disease_cold` can only ever remove *more* edges than pair-level, never fewer — and every extra edge it removes is, by construction, an indication touching a held-out disease, which is exactly what the split says must be absent. There's no scenario where it removes something it shouldn't. (It only touches `ind_edges`; mechanism edges like DIS-GEN stay, so D still *exists* in the graph — that's what lets the model predict from structure at all.) Second, whether it changes anything is empirically checkable rather than assumed:

```python
# indication edges touching a held-out disease but NOT in the holdout positives
leaky = (ind_edges.filter(pl.col("disease").is_in(list(heldout_diseases)))
                  .join(test.select("drug", "disease"), on=["drug", "disease"], how="anti"))
print(leaky.height)   # 0  => holdout is exhaustive per disease; pair- and set-level are identical
                      # >0 => set-level prevents exactly this many leaks
```

If that prints `0`, your frozen `disease_cold` positives are already exhaustive per disease — every indication of each held-out disease is in the list — and the two approaches remove the same edges, so it makes no difference which you use. If it prints anything above `0`, that number is precisely how much leakage pair-level exclusion would have let through, and set-level is the correct choice. Given the Phase A record's repeated "measure, don't assume" stance, running that check first is the honest move rather than trusting exhaustiveness.

The "one line to change" is the `disease_cold` branch. Set-level (my default) is:

```python
train_ind = ind_edges.filter(~pl.col("disease").is_in(list(heldout_diseases)))
```

and if you'd rather do pair-level there (identical to the `random` branch), it becomes:

```python
train_ind = ind_edges.join(test.select("drug", "disease"), on=["drug", "disease"], how="anti")
```

The only real reason to prefer pair-level is auditability under a *verified* exhaustiveness guarantee: if the holdout was constructed and checked to contain every indication of each held-out disease, some teams prefer eval code that touches only the frozen holdout and never re-derives an exclusion set of its own. That's a defensible preference — but it's only equivalent when the check above returns `0`, so it's worth confirming before relying on it. The same logic applies symmetrically to `drug_cold` (exclude by held-out *drug* set), which is why the script handles that branch the same way.
````

### E4 — Set-level exclusion confirmed from the counts; the reachability figure printed as 0 (turn 9)

````text
Yes — set-level exclusion ran for `disease_cold`. The numbers prove it: `random` kept `train_ind=56,867` (≈ 57,560 total − ~700 test pairs = pair-level), while `disease_cold` kept only `51,853` — about **5,000 fewer**. Pair-level would have left ~56,776 (57,560 − 784), roughly the same as `random`. That extra ~5,000-edge drop is exactly the indications touching held-out diseases beyond the 784 listed pairs — i.e., the `~pl.col("disease").is_in(heldout_diseases)` branch fired. So the zero-shot guarantee held.

One quick flag for D3, not D1: both splits printed `a8 unreachable for split=0`, but the record expects 23/20. Your `a8_reachability.json` key path or split naming likely differs from `["unreachable_positives"][split]` — worth confirming before D3 applies the reachability ceiling, or that ceiling will silently be empty.
````

### E5 — How to read the output of `check_a8_reachability.py` (turn 11)

````text
Here's a focused introspection script. It doesn't assume any structure — it maps the JSON, then reports every path whose value plausibly holds per-split unreachable positives, so you can read off the correct accessor.

[file created: /mnt/user-data/outputs/check_a8_reachability.py — not reproduced]

How to read the output. Section 1 dumps the top-level keys so you see the real container name (it may be `unreachable_holdout`, `holdout_unreachable`, `reachability`, or nested under something like `positives`). Sections 3 and 4 are the payoff: section 3 finds any list of length 23/16/20 regardless of where it sits, and section 4 finds any dict actually keyed by the split names and prints its per-split counts. Whichever path shows `{random: 23, drug_cold: 16, disease_cold: 20}` is your correct accessor. Section 5 confirms why the current `["unreachable_positives"][split]` returned 0 — most likely that key is absent (so `.get` yielded `None`, and D1's `reach.get(...).get(split, [])` fell through to an empty list, hence the silent 0).

Two things worth checking while you're in there. The split names might differ (`disease-cold` with a hyphen, or `dz_cold`), which section 4 will surface by simply not listing a split that's present under another spelling. And the value might be a **count** rather than a **list of pair IDs** — if it's a bare integer, D3 gets the ceiling number but not *which* pairs to exclude from scoring, so prefer a path that gives you the actual pair identifiers if one exists.

Once you've identified the path, the D1 fix is the one `reach` line, e.g. `reach["<container>"][split]` in `kge_factory_for_split`, plus the matching `REACH_JSON` location you already corrected for the collapse parquet. Then D3 inherits the non-empty ceiling automatically.
````

### E6 — The reachability key, counts instead of lists, and the transposed order (turn 13)

````text
Found it — two things were wrong, and one of them is mine to correct.

**1. Wrong key name (the silent-zero cause).** The counts live under `holdout_unreachable_by_split`, not `unreachable_positives`. That key was absent, so `.get(...)` returned `None` and D1 fell through to `0`.

**2. The values are counts, not pair-ID lists.** Section 4 shows plain ints (`{random: 20, drug_cold: 16, disease_cold: 23}`), so `len()` would crash once you point at the right key. The accessor has to take the int directly.

**3. The order I gave you earlier was transposed — the artifact wins.** I said "23/20" for random/disease_cold, echoing the how-to's prose ("23/16/20 per random/drug_cold/disease_cold"). The frozen `a8_reachability.json` says the opposite for those two: **random=20, drug_cold=16, disease_cold=23**. drug_cold=16 matches; random and disease_cold are swapped in the how-to. This is exactly the prose-treated-as-measurement pattern the Phase A errata keep flagging — the measured artifact is authoritative, so the real ceilings are 20/16/23. Note the consequence: `disease_cold`, your headline split, has the *highest* ceiling (23), not the lowest.

Here's the D1 patch (the accessor block inside `kge_factory_for_split`):

```python
    ents = set(tf_tr.entity_to_id)
    scoreable = test.filter(pl.col("drug").is_in(list(ents)) & pl.col("disease").is_in(list(ents)))
    dropped   = test.height - scoreable.height
    # a8_reachability.json stores COUNTS (ints) under this key, not pair-id lists:
    by_split = reach.get("holdout_unreachable_by_split", {})
    _v = by_split.get(split, 0)
    unreach_expected = len(_v) if isinstance(_v, list) else int(_v)   # int today, list-safe if A8 re-emits ids
    print(f"[{split}] test positives={test.height} scoreable={scoreable.height} "
          f"unscoreable(missing entity)={dropped}  (a8 graph-unreachable={unreach_expected})")
```

**Keep the two exclusion sets distinct** — this is the substantive point for D3. Your `unscoreable(missing entity)` counts (5 and 1) are a **transductive** limitation *(KGE can't score an entity that never appeared in its training triples)*. The a8 `graph-unreachable` counts (20 and 23) are a **topology** limitation from **WCC** *(weakly connected components — treat every edge as undirected and find the disconnected islands; a held-out pair whose drug and disease sit in different islands has no path)*. They're different pairs and shouldn't be merged.

**And the ceiling needs pair IDs, which this file doesn't give you.** Since a8 only stored counts, D3 can't exclude the specific unreachable positives from the count alone. The clean re-derivation: a held-out positive is graph-unreachable exactly when its true drug isn't in `candidate_whitelist_reachable.csv` (1,565) — those drugs aren't even candidates, so `rank_drugs_for_disease` returns no rank for them. So identify the unreachable pairs in D3 by `true_drug ∉ reachable_whitelist`, and use the a8 counts (20/16/23) purely as a **checksum** that D3 found the right number. If they don't match, something upstream drifted.

For D9's write-back: log an erratum that the how-to's random/disease_cold ceiling order was reversed versus the frozen `a8_reachability.json` (correct: random=20, disease_cold=23), and note that a8 emits counts only — pair-level unreachability is re-derived from whitelist membership.
````

### E7 — The first status document, described by the reply (turn 15)

````text
I'll match the Phase A status document's structure exactly. Let me read it in full first.

[tool call: view of /mnt/project/RETRACERX_PHASE_A_STATUS_COMPLETED.md — whole file, then view ranges [85, 340], [161, 264], [340, 560], [560, 690]]

Let me read the middle sections to capture every section header and convention.

That's the full structure. I'll mirror it exactly — same section numbering, confidence tags, decision/errata registers, failure log, and the "prose-treated-as-measurement" framing — and populate it from your two D1 runs plus the Phase A facts. Writing it now.

[file created: /mnt/user-data/outputs/RETRACERX_PHASE_D_STATUS.md — see the separate transcription]

Done — `RETRACERX_PHASE_D_STATUS.md`, D1 complete, built on the Phase A record's exact skeleton: header block with precedence rule, confidence tags, the ten numbered sections (status board → changelog), and the same `§C` corrections call-out and `(a)/(b)` failure-log root causes.

What's captured from your two runs, all cross-reconciled:

- **§3 decisions** D-D1…D-D7 — the seven frozen D1 choices (train-indication asymmetry, derive-don't-hardcode the relation, pre-split collapse, split-aware exclusion, in-factory inverses, the two-population rule, the corrected ceiling accessor).
- **§4 facts** — the per-split table with the reconciliation that matters: `21,728,106 + train_ind = train total` for both splits, plus the `693` vs `5,707` exclusion delta that *proves* set-level exclusion fired on `disease_cold`.
- **§6 errata** ED1–ED5 and **§8** failures D1-1/D1-2, each tagged to root cause (a) or (b) the way Phase A does.
- **§7 forward contracts** to D2 (load the saved factories, don't rebuild; inverses already present) and D3 (rank over 1,565; report 20/23 as ceiling by whitelist membership, not the 5/1 factory drop).

Two things I'd flag as needing your action, both recorded in the doc rather than silently absorbed:

**ED3 is left OPEN on purpose.** It's the one erratum that isn't yours to close inside Phase D — the how-to's "23/16/20" reverses random and disease_cold versus the frozen `a8_reachability.json` (真 20/16/23). I queued it in §7 and §C-D1 as a Phase A write-back, since the how-to prose is the artifact that's wrong. The consequence is worth internalizing: your headline `disease_cold` split has the *largest* ceiling (23), so D3's honest primary number is capped harder than the how-to led you to expect.

**`drug_cold` is genuinely absent, marked `[U]`.** If the D6 ablation matrix wants the third column, build it with `--splits drug_cold` before D2 so all three train under the same seed.
````

### E8 — One run for all three splits (turn 17)

````text
Either works — same result. But run all three together:

```bash
python scripts/d1_assemble_kge_data.py --splits random disease_cold drug_cold
```

It reloads the 21.7M-row mech file once instead of three times, and `random`/`disease_cold` just overwrite identically (deterministic). One run, one log to check.
````

### E9 — The drug_cold figures, logged (turn 19)

````text
Logged for the D2 write-back. `drug_cold`: test 916→903 (13 missing-entity), a8 ceiling 16, train_ind 52,067, train 21,780,173 — reconciles (21,728,106 + 52,067). All three splits now built; matches Phase A's 916/318 and the 13-drug pre-flight floor. I'll fold it in with the D2 update.
````

### E10 — D2: three adjustments to the how-to, and the steps (turn 21)

````text
Read the D2 section against everything D1 froze. The how-to's D2 snippet needs three adjustments before it's correct for your setup, and I'll fold them into the script:

1. **Load the D1-saved factories — don't call `kge_factory_for_split` again.** The how-to rebuilds the factory inline, which re-runs the 21.7M-row assembly and, worse, risks a *different* entity/relation map than the one your `test_factory` was built against. D1 already persisted both with `to_path_binary`; D2 loads them with `TriplesFactory.from_path_binary`. This is the forward contract in the status doc.
2. **Train one model per split.** Each split has a different training set (different indications excluded — 693 / 5,707 / 5,493), so each produces its own embeddings. Three splits → three artifacts.
3. **The pipeline's built-in metrics are a smoke test, not D3.** PyKEEN's automatic evaluation ranks each test tail against *all ~190k entities*, unfiltered by your whitelist and unstratified by circularity. That's a "did it learn?" signal only — the real number is D3's stratified ranking over the 1,565 reachable drugs. I flag this loudly so nobody reports pipeline MRR as the result.

Here's the D2 script:

[file created: /mnt/user-data/outputs/d2_train_kge.py — not reproduced]

Now a small verification script — this exercises D3's exact core operation once (rank reachable drugs for one held-out disease using the inverse of the indication relation), so any plumbing problem surfaces here rather than mid-D3:

[file created: /mnt/user-data/outputs/d2_verify_ranking.py — not reproduced]

## Step-by-step

**Step 0 — Prerequisites.** D1 done for all three splits (you have `artifacts/kge_data/{random,disease_cold,drug_cold}/`). Activate the Phase A venv and confirm the GPU is visible: `python -c "import torch; print(torch.cuda.get_device_name(0))"` — on the g6e.xlarge this should print the L40S. If it prints nothing/CPU, stop and fix CUDA before training; a CPU run of 21.8M triples × 50 epochs is impractical.

**Step 1 — Load the saved factories (not a rebuild).** The script calls `TriplesFactory.from_path_binary` on the D1 outputs and asserts `create_inverse_triples` is on. A **KGE** *(Knowledge Graph Embedding — a learned vector per node and relation, so a missing edge scores by endpoint compatibility)* is **transductive** *(only entities seen in training are scoreable)*, so the model and its test factory must share one entity/relation map — which is exactly why you load D1's saved pair rather than regenerating.

**Step 2 — Optional sanity pass (`--sanity`).** Runs **TransE** *(the cheap translational model)* for 3 **epochs** *(full passes over the training triples)* on the first split and checks the loss falls. This proves the training loop runs and the GPU is engaged before you commit to the real run. Skip it once you trust the setup.

**Step 3 — Train per split.** For each split the script runs PyKEEN's `pipeline` with **RotatE** *(represents each relation as a rotation in complex space; stronger than TransE on biomedical graphs)*, `embedding_dim=256`, **basic negative sampling** *(for each true triple, corrupt an endpoint to make a negative the model must score lower)*, Adam, 50 epochs, seed 42, on CUDA, with checkpointing every 10 minutes so an interrupted run resumes. It saves `trained_model.pkl` + the training factory + `d2_meta.json` to `artifacts/kge_rotate_<split>/`. Because the three splits exclude different indication edges, you get three distinct models — the three columns your D6 ablation matrix needs.

**Step 4 — Verify plumbing (`d2_verify_ranking.py`).** This runs D3's core operation exactly once: rank the 1,565 reachable drugs for one held-out disease using head prediction, which relies on the **inverse** of `DRG-DIS__INDICATION` that D1 baked in (D-D5), then reports where the true drug lands. If this resolves cleanly, D3 will too; if the relation string or inverse plumbing were wrong, it surfaces here instead of deep in the eval harness.

Two things to run and watch:

```bash
python scripts/d2_train_kge.py --splits random disease_cold --sanity
python scripts/d2_train_kge.py --splits drug_cold
python scripts/d2_verify_ranking.py --split disease_cold
```

**Batch size and time.** Default is 4096; the L40S (48 GB) comfortably takes 8192+ for dim-256 RotatE, which roughly halves wall time — raise it with `--batch-size 8192` and drop back only if you hit an out-of-memory error. Expect very roughly 30–90 min per split at 50 epochs; the `d2_meta.json` records the actual wall time.

**The one interpretation trap.** The `smoke` metrics in the log (and in `d2_meta.json`) rank each test tail against *all ~190k entities*, unfiltered by your whitelist and unstratified by circularity. They tell you the model learned *something*; they are **not** the project result and must never be reported as such. The real number — Hits@k/MRR over the 1,565 reachable drugs, split by Stratum A/B/C, capped at the 20/16/23 reachability ceiling — is D3's job. That separation is deliberate, which is why D2 trains and saves but does not evaluate for record.

One scale option held in reserve: if the full 21.8M-triple train is too slow to iterate on, the how-to's D2 sanctions training on the repurposing-scoped subgraph (drug/disease/gene/pathway/phenotype + connecting relations). That changes the entity vocabulary, so it means rebuilding *both* D1 factories against that subgraph — not a `--flag` here — so treat it as a documented fallback, not the default path.

When D2 finishes I'll fold it and the `drug_cold` D1 numbers into the status record together.
````

### E11 — Is 50 epochs enough (turn 23)

````text
Probably not for a final number — 50 is fine for the sanity/first pass, but RotatE on a graph this size (21.8M triples, ~190k entities) is usually still improving past 50. Published KGE runs on comparable biomedical graphs typically go 100–300+ epochs.

Don't guess it, measure it: add `stopper="early"` (patience ~3, evaluate every 10 epochs) and set `num_epochs=300` as a ceiling — it stops when the held-out metric plateaus, so the data picks the number, not you. One caveat: early-stopping evaluates on the all-entity smoke metric, not D3's whitelist metric, so it's a training-health stop, not tuned to your real objective — acceptable for picking epoch count.
````

### E12 — Where `stopper="early"` goes (turn 25)

````text
To `pipeline(...)` in `train_split` — it's a top-level pipeline argument, alongside `training_kwargs`, not inside it:

```python
    result = pipeline(
        training=tr, testing=te,
        model=model, model_kwargs=dict(embedding_dim=dim),
        negative_sampler="basic", negative_sampler_kwargs=dict(num_negs_per_pos=1),
        optimizer="Adam", optimizer_kwargs=dict(lr=1e-3),
        stopper="early",
        stopper_kwargs=dict(frequency=10, patience=3, relative_delta=0.002,
                            metric="inverse_harmonic_mean_rank"),
        training_kwargs=dict(num_epochs=300, batch_size=batch,
                             checkpoint_name=f"{model.lower()}_{split}.pt",
                             checkpoint_frequency=10),
        random_seed=seed, device=device,
    )
```

Note: early stopping needs a validation set. If you don't pass `validation=`, PyKEEN evaluates the stopper on `testing` (`tf_te`) — which peeks at your held-out positives. Cleaner is to carve a small `validation` factory from train and pass it, so the stopper never touches the D3 holdout.
````

### E13 — A validation set carved from train with `split()` (turn 27)

Superseded at turn 29 (App. E14).

````text
Drop this into `train_split`, right after `tr, te = load_factories(split)` and replacing the `pipeline(...)` call. `TriplesFactory.split()` shares `tr`'s entity/relation maps and its coverage method guarantees the training part still contains every entity and relation — so `tr_val`, `te`, and the full D1 `tr` all stay in one id space, and no entity needed at test time goes missing.

```python
    tr, te = load_factories(split)

    # --- carve a SMALL validation factory from TRAIN (never from te / the D3 holdout) ---
    VAL_N = 5_000                                   # keep tiny: the stopper evals this every `frequency` epochs
    val_ratio = VAL_N / tr.num_triples
    tr_core, tr_val = tr.split(
        [1.0 - val_ratio, val_ratio],
        random_state=seed,                          # deterministic carve
        # method='coverage' (default): tr_core keeps >=1 of every entity+relation,
        # so te and tr_val remain fully scoreable; inverse-triple flag is inherited.
    )
    assert tr_core.create_inverse_triples and tr_val.create_inverse_triples, \
        "split lost the inverse-triple flag; rebuild D1 (D-D5)"
    assert tr_val.num_triples > 0 and tr_core.num_entities == tr.num_entities
    print(f"[{split}] val carved from train: core={tr_core.num_triples:,}  val={tr_val.num_triples:,} "
          f"(te untouched: {te.num_triples})")

    t0 = time.time()
    result = pipeline(
        training=tr_core, validation=tr_val, testing=te,   # stopper uses `validation`, not `te`
        model=model, model_kwargs=dict(embedding_dim=dim),
        negative_sampler="basic", negative_sampler_kwargs=dict(num_negs_per_pos=1),
        optimizer="Adam", optimizer_kwargs=dict(lr=1e-3),
        stopper="early",
        stopper_kwargs=dict(frequency=10, patience=3, relative_delta=0.002,
                            metric="inverse_harmonic_mean_rank"),
        training_kwargs=dict(num_epochs=300, batch_size=batch,
                             checkpoint_name=f"{model.lower()}_{split}.pt",
                             checkpoint_frequency=10),
        random_seed=seed, device=device,
    )
```

Two things worth knowing, both fine as-is:

The model is now trained on `tr_core` (5,000 fewer triples out of ~21.8M — negligible), while **D3 still loads the full D1 `train_factory`** for `predict_target`'s id maps and known-true filtering. That's not a mismatch — all four factories share the same id space, and the ~5,000 val edges are legitimate known edges you *want* filtered out during D3 ranking anyway, so using the full `tr` there is actually the more correct choice.

The stopper's metric (`inverse_harmonic_mean_rank` = MRR) is measured on `tr_val` against all entities — a training-health signal that never peeks at your held-out positives. It decides *when to stop*, not your reported number; D3's whitelist-scoped, stratified metric remains the result.
````

### E14 — The carve redone with `clone_and_exchange_triples` (turn 29)

````text
Two things happened. The OOM lines are benign — that's PyKEEN's automatic memory optimizer probing eval batch sizes on the L40S; it recovered and finished (`283 triple/s`). The actual crash is the assert: `TriplesFactory.split()` does **not** reliably carry the `create_inverse_triples` flag onto its outputs (that's the size mismatch you see too — it splits base triples and drops the inverse handling), so `tr_core.create_inverse_triples` came back falsy.

Fix: don't use `.split()`. Partition the base triples yourself and rebuild each factory with `clone_and_exchange_triples`, which *does* take `create_inverse_triples` explicitly. Replace the whole val-carve block with this:

```python
    tr, te = load_factories(split)

    # --- carve a SMALL validation factory from TRAIN (never from te / the D3 holdout) ---
    # NB: tr.split() does not preserve create_inverse_triples (D-D5) -> partition manually + clone.
    import torch
    VAL_N = 5_000
    g = torch.Generator().manual_seed(seed)                 # deterministic carve
    perm = torch.randperm(tr.num_triples, generator=g)
    val_idx, core_idx = perm[:VAL_N], perm[VAL_N:]

    tr_core = tr.clone_and_exchange_triples(
        tr.mapped_triples[core_idx], create_inverse_triples=True)   # force the flag ON
    tr_val = tr.clone_and_exchange_triples(
        tr.mapped_triples[val_idx], create_inverse_triples=True)

    assert tr_core.create_inverse_triples and tr_val.create_inverse_triples
    assert tr_core.num_entities == tr.num_entities          # clone keeps tr's full id space
    print(f"[{split}] val carved from train: core={tr_core.num_triples:,}  val={tr_val.num_triples:,} "
          f"(te untouched: {te.num_triples})")

    t0 = time.time()
    result = pipeline(
        training=tr_core, validation=tr_val, testing=te,
        model=model, model_kwargs=dict(embedding_dim=dim),
        negative_sampler="basic", negative_sampler_kwargs=dict(num_negs_per_pos=1),
        optimizer="Adam", optimizer_kwargs=dict(lr=1e-3),
        stopper="early",
        stopper_kwargs=dict(frequency=10, patience=3, relative_delta=0.002,
                            metric="inverse_harmonic_mean_rank"),
        evaluator_kwargs=dict(automatic_memory_optimization=True),   # keeps the OOM auto-recovery on
        training_kwargs=dict(num_epochs=epochs, batch_size=batch,
                             checkpoint_name=f"{model.lower()}_{split}.pt",
                             checkpoint_frequency=10),
        random_seed=seed, device=device,
    )
```

`clone_and_exchange_triples` reuses `tr`'s entity/relation maps, so `tr_core`, `tr_val`, `te`, and the full D1 `tr` all stay in one id space — the model trains on `tr_core` (5,000 fewer of ~21.8M, negligible), the stopper watches `tr_val`, and the D3 holdout is never touched.

Two notes. Random partitioning doesn't guarantee `tr_core` covers every entity, but the clone keeps `tr`'s full id map so any entity that loses all core occurrences still has an (untrained) embedding slot — harmless for a stopper signal, and vanishingly unlikely at 5k/21.8M anyway. And if the ~45 s eval overhead every 10 epochs adds up over 300 epochs, drop `VAL_N` to 2,000 or set `stopper_kwargs(frequency=20)` — the metric plateau is what matters, not its resolution.
````
