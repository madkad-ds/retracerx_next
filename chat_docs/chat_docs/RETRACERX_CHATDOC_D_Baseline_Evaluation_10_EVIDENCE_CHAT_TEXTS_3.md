# ReTraceRx — Conversation record: Phase D (KGE baseline and evaluation) — Part 10 of 12: evidence — chat texts 3 of 5

Word-for-word material for the Phase D conversation record (Parts 1–5, prefix `RETRACERX_CHATDOC_D_Baseline_Evaluation_`).
Nothing here is new analysis, and everything is reproduced as the chat left it.

## Appendix E — Texts that exist only as chat messages (continued: E36–E48, turns 75–101)

The conventions are set out at the head of Part 8: a line in square brackets marks a tool
call, a written file or a script that is left out.

### E36 — The first D3 run read: a checksum on the wrong unit, and a starved Stratum A (turn 75)

````text
Stop before trusting these — two separate things are happening, and the second one matters far more than the checksum warning.

**The checksum failure is benign — it's a granularity mismatch, not a data error.** a8's `holdout_unreachable_by_split` counts **distinct unreachable drugs**; my `C_unreachable` counts **positive pairs**. An unreachable drug that appears in several held-out pairs inflates the pair count above the drug count. The proof is in `drug_cold`: 16 drugs → 32 pairs, almost exactly 2×, because `drug_cold` holds out whole drugs so each unreachable drug drags in multiple disease pairs. The data is fine; the checksum is comparing drugs to pairs. Fix it to compare distinct drugs:

```python
    C_un_pairs = rec.filter(pl.col("stratum") == "C_unreachable").height
    C_un_drugs = rec.filter(pl.col("stratum") == "C_unreachable")["drug"].n_unique()   # checksum granularity
    C_nc       = rec.filter(pl.col("stratum") == "C_not_candidate").height
    full = scored + [None] * (C_un_pairs + C_nc)
    ...
        ceiling=dict(
            C_unreachable_pairs=C_un_pairs, C_unreachable_drugs=C_un_drugs,
            C_not_candidate_pairs=C_nc, a8_unreachable_drug_count=a8_ceiling,
            checksum_ok=(a8_ceiling is None or C_un_drugs == a8_ceiling),
            max_achievable_recall=round((n - C_un_pairs - C_nc) / n, 4),
            max_recall_reachability_only=round((n - C_un_pairs) / n, 4),
        ),
    ...
    if a8_ceiling is not None and C_un_drugs != a8_ceiling:
        print(f"  ⚠️ [{split}] Stratum C drugs ({C_un_drugs}) != a8 ({a8_ceiling})")
```

**The real problem: your primary metric has 4–6 data points, and it's largely an artifact of how you're excluding drugs.** Look at the numbers — Stratum A is n=6 / 4 / 4. Hits@10 on n=4 is either 0 or 0.25; that's not a measurement, it's noise. And `C_not_candidate` is 229 / 249 / 335 — roughly **a third of every holdout** is being dropped because the true drug is reachable but not one of the 1,565 Launched candidates.

These two facts are linked. A graph-independent positive (Stratum A material — the "genuine novel prediction" cases) tends to be a drug that was peripheral in the graph, which is exactly the kind of drug that isn't in the Launched candidate whitelist. So your current code sends most graph-independent positives into `C_not_candidate` instead of Stratum A — it's *starving the primary metric* by construction. That's why 217 graph-independent positives project to only ~4–6 scorable ones per split.

This is a genuine design decision the how-to never resolved (its snippet would have crashed on these, so it silently assumed they didn't exist):

- **Fixed shortlist** (current): rank only the 1,565; a true drug outside it is unrecoverable. Deployment-honest — an agent proposing from a fixed candidate list truly can't surface those — but caps recall at ~66% and leaves Stratum A too sparse to report.
- **Include the true drug** (standard capability eval): rank the true drug against the 1,565 distractors *with it added to the pool*. Non-whitelist reachable positives become scorable, most graph-independent ones move from C back into A, and Stratum A recovers toward ~40 per split — enough for a real number.

For the ablation's purpose (comparing KGE vs LLM vs agent capability) the include-true-drug variant is the meaningful one; the fixed-shortlist coverage ceiling is a *separate thing you report alongside*, not a reason to throw the pairs out. Add a mode:

```python
    ap.add_argument("--candidate-mode", choices=["whitelist", "plus_true"], default="plus_true")
```
```python
            # classification
            if true_drug in unreachable:
                records.append((split, dis, true_drug, "C_unreachable", None)); continue
            if candidate_mode == "whitelist" and true_drug not in reachable:
                records.append((split, dis, true_drug, "C_not_candidate", None)); continue
            stratum = "B_circular" if (true_drug, dis) in circular else "A_independent"
            ...
            pool = reachable | ({true_drug} if candidate_mode == "plus_true" else set())
            df = df[df[col].isin(pool)].sort_values("score", ascending=False)
```

**My recommendation:** run `--candidate-mode plus_true` as the metric of record, keep the fixed-shortlist coverage ceiling (the 229/249/335) as a reported deployment caveat, and don't write *any* D3 numbers into the status doc until Stratum A has enough pairs to mean something. Rerun:

```bash
python scripts/d3_evaluate_kge.py --splits random disease_cold drug_cold --candidate-mode plus_true
```

Then check whether Stratum A n climbs into the dozens. If it does, we have a reportable primary metric and I'll fold D2+D3 in. If it's *still* tiny even in plus_true mode, that's itself the headline finding — the honest evaluable set for novel repurposing is genuinely small — and we'd write the phase up around that rather than around a Hits@10 computed on four pairs. Either way, the checksum was the least of it; these two are what decide whether D3 is trustworthy.
````

### E37 — The rewritten D3 script: what changed (turn 79)

````text
Here's the complete corrected script — both fixes threaded through: the `--candidate-mode` argument (default `plus_true`, the capability eval), and the checksum now comparing distinct unreachable *drugs* against a8's drug count rather than pairs.

[tool call: create_file /mnt/user-data/outputs/d3_evaluate_kge.py — the full script, not reproduced]
[tool call: bash — the same script written again over the file with `cat > d3_evaluate_kge.py << 'PYEOF'`, then a syntax check with `ast.parse`]

Both fixes are in and the file parses clean. What changed:

**Checksum now compares distinct drugs.** `C_un_drugs = ...["drug"].n_unique()` is checked against a8's drug count, while `C_un_pairs` is kept separately for the recall denominator. Your `drug_cold` case (16 drugs → 32 pairs) will now read `checksum_ok=True` because it compares 16 drugs to a8's 16, not 32 pairs to 16. Both numbers are reported in the JSON so nothing is hidden.

**`--candidate-mode plus_true` is the default.** In this mode the target's pool is `reachable | {true_drug}`, so a reachable held-out drug outside the 1,565 is scored against the whitelist as distractors instead of being discarded — which moves the graph-independent positives that were landing in `C_not_candidate` back into Stratum A where they belong. `C_not_candidate` is 0 in this mode by construction (the `if candidate_mode == "whitelist"` guard is skipped). Filenames now carry the mode tag (`d3_metrics_<split>_plus_true.json`) so the two eval regimes don't overwrite each other.

Run the capability eval first — this is your metric of record:

```bash
python scripts/d3_evaluate_kge.py --splits random disease_cold drug_cold
```

Then, separately, the deployment ceiling for the writeup caveat:

```bash
python scripts/d3_evaluate_kge.py --splits random disease_cold drug_cold --candidate-mode whitelist
```

The decisive thing to look at in the `plus_true` run is **Stratum A's `n`**. If it climbs from 4–6 into the dozens, you have a reportable primary metric and we can write D2+D3 into the status doc. If it stays tiny even here, that small evaluable set is itself the honest headline finding, and the phase gets written up around it rather than around a Hits@10 on a handful of pairs. Also confirm all three now print `ok=True` on the checksum. Paste the output and I'll read it with you before anything goes into the record.
````

### E38 — The D3 result read: the KGE floor and the two modes (turn 81)

````text
Both fixes are confirmed working — checksum reads `ok=True` on all three splits in both modes, and `plus_true` pulled Stratum A up to n=38/31/24 from the starved 6/4/4. So D3 is now trustworthy. Let me read the actual result with you, because it's more interesting than "the metric works."

**The KGE baseline is weak on genuine novel prediction, and that's the real finding — not a bug.** Look at Stratum A in `plus_true` (your metric of record): Hits@10 of 0.053 / 0.0 / 0.042 and MRR 0.028 / 0.004 / 0.011. On `disease_cold` — the honest zero-shot split — the KGE recovers *zero* of 31 graph-independent positives in the top 10. That's the number that answers "isn't structural embedding just memorization?" — and the answer is that once you strip the circular edges, the KGE has very little genuine repurposing signal. This is exactly the story the phase was designed to surface, and it's a *floor* for the agent to beat, not a disappointment.

**Note what the two modes are actually telling you** — the mode flips MRR in opposite directions for A and B, and the reason matters:

- Stratum A: `whitelist` MRR (0.147 on random, n=6) *looks* better than `plus_true` (0.028, n=38), but that's survivorship — whitelist mode only kept the 6 graph-independent positives that happened to be Launched candidates, and those are easier. `plus_true`'s n=38 at 0.028 is the honest number; the whitelist 6 are a biased subsample, not a better score.
- The `whitelist` A-counts (6/4/4) versus `plus_true` (38/31/24) quantify your **candidate-coverage ceiling directly**: ~84% of graph-independent positives (32 of 38 on random) have true drugs outside the 1,565 Launched whitelist. That's a large, real deployment ceiling and belongs in the writeup as its own sentence.

**So the reporting split for the phase is clean:**
- **Metric of record: `plus_true`, Stratum A.** KGE Hits@10 ≈ 0.05 / 0.00 / 0.04 — the capability floor.
- **Deployment ceiling (from `whitelist`): max recall 0.66 / 0.65 / 0.60**, driven by C_not_candidate = 229 / 249 / 335, i.e. a third of held-out positives aren't in the Launched candidate set at all.
- **Reachability ceiling (both modes, now checksummed): 20 / 23 / 16 drugs** → max recall ~0.97 in plus_true.

One caution before this goes in the record: Stratum A n is 24–38, so Hits@1/3/10 move in chunks of ~3–4 points and a single hit swings MRR noticeably. These are directionally solid (KGE ≈ floor) but need the D7 bootstrap confidence intervals before any of the A-stratum deltas are stated as significant — so report them with CIs, and let the KGE-vs-agent *gap*, not the KGE point estimate, carry the argument.

Want me to fold D2 and D3 into the status record now? If so I'll enter `plus_true` Stratum A as the metric of record, log both ceilings with their exact counts, add decisions for the candidate-mode choice and the drug-vs-pair checksum, and mark D3 complete with the n=24–38 small-sample caveat flagged for D7.
````

### E39 — The D2–D3 extension, described by the reply (turn 83)

````text
Here's a merge-ready extension covering only D2 and D3 — same section numbering and conventions as the base record, continuing the decision IDs (D-D8→), errata (ED6→), and failure log (D2-x/D3-x), so you can drop each block into the matching section later. Both candidate modes are recorded side by side with no metric-of-record chosen.

[tool call: bash — writes /mnt/user-data/outputs/RETRACERX_PHASE_D_STATUS_D2_D3_EXTENSION.md with `cat > … << 'MDEOF'`, then counts its lines]

Extension written — D2 and D3 only, ready to fold into `RETRACERX_PHASE_D_STATUS.md`. Every block continues the base record's numbering (decisions D-D8→D-D15, errata ED6→ED8, failures D2-1→D3-1, changelog, §C corrections C-D4→C-D6), so merging is section-by-section append with no renumbering.

Both D3 modes sit side by side in §4 as separate tables, and the metric of record is left explicitly unchosen — flagged in the header, in D-D14, and in the D4 forward contract as a reporting decision for you. No point estimate is privileged.

A few deliberate honesty markers I want to flag so you're not surprised when you read them:

- **Smoke metrics carry a warning banner**, because `random`'s 0.067 (test set) and the other two's 0.028/0.030 (val carve) aren't the same measurement — recorded as fact but marked non-comparable and non-authoritative.
- **A handful of `[U]`/`[I]` tags** where the logs didn't capture something (`disease_cold`/`drug_cold` best epoch and entity count, and the trained-on triple counts I inferred by subtracting the 5k carve). I marked these rather than invent them; all are recoverable from the checkpoints/factory metadata if the writeup needs them.
- **Hits@1/Hits@3 and the B/full metric blocks are pointed to in the JSON, not transcribed** — I only wrote down what the run actually printed.

The three findings that will drive the writeup are captured as §C call-outs: the KGE floor (C-D4), the two-modes-answer-different-questions point with the ~84% candidate-coverage ceiling (C-D5), and the drugs-vs-pairs granularity lesson (C-D6). And the D7 hard gate is in §7 — no Stratum-A delta called significant without bootstrap CIs, given n=24–38.

When you're ready for D4, the per-query CSV schema is already the contract the harness builds on.
````

### E40 — D4: what can be built before Phases B and C, and the harness (turn 85)

````text
Let me pull the exact D4/D5 text so I anchor the dependency call correctly.

[tool call: view of the uploaded how-to, lines 135–195]

Pulled the exact D4/D5 spec. The short answer to your dependency question: **D4 forks — build the harness and the KGE column now; the other two columns are gated on later phases, and the how-to itself says so.** Here's the map before the code, because it's the crux of your question:

| D4/D5+ piece | build now? | why |
|---|---|---|
| Harness scaffold (`evaluate`, per-query schema, identical-holdout/whitelist/strata) | ✅ now | it's D3 generalized |
| **KGE-only** ranker | ✅ now | model exists (D2), ranking exists (D3) |
| **Ungrounded LLM** ranker | ⛔ **post-Phase B** | needs the Phase B name→CURIE **linker** to map generated drug names to okg ids |
| **Grounded agent** ranker | ⛔ **post-Phase B+C** | the how-to labels it "(after Phase C)": needs Phase B retrieval + Phase C reasoning/verifier |
| D5(a) recovery | ✅ now (KGE) | = D3 |
| D5(b) AUROC/AUPRC | ✅ now (KGE), rest post-B/C | needs repoDB negatives file + a per-pair scorer; KGE can score today |
| D5(c) hallucination | ⛔ post-C | "from the Phase C verifier"; n/a for KGE |
| D5(d) blinded plausibility | ⛔ post-B+C | needs generated explanations from LLM/agent |
| D6 ablation matrix (full) | ⛔ post-B+C | needs all three columns |
| D7 bootstrap CIs | ✅ now (KGE cells), paired post-C | per-query values exist for KGE |
| D8 error analysis | ✅ now (KGE, by stratum), retrieval-miss bucket post-B | the retrieval-vs-reasoning split needs Phase B |

So the deliverable now is the **harness plus the KGE column, with empty slots for the two deferred rankers wired to a fixed interface** — that way when B and C land, they plug in without touching the metric code (which is what guarantees the "identical holdout/whitelist/strata" the ablation depends on).

Here's the harness:

[tool call: bash — writes /mnt/user-data/outputs/d4_harness.py with `cat > d4_harness.py << 'PYEOF'` and syntax-checks it with `ast.parse`; the script is not reproduced]

## Step-by-step

**Step 0 — Prerequisites.** D3 done (which means `d3_evaluate_kge.py` is importable — the harness reuses its `load_reference` and `metrics` so there's one metric engine, not two). Put `d4_harness.py` in the same `scripts/` dir.

**Step 1 — Understand the design.** The harness is "one scorer, many rankers": `evaluate(ranker, split, mode)` owns the holdout, whitelist, strata, filtering, and ceilings; each ranker only implements `rank(disease, universe) → best-first drug ids`. That single interface is what enforces the how-to's hard rule — identical holdout/whitelist/strata for every system — because no ranker can touch the metric code.

**Step 2 — Smoke-test the harness with the mock ranker.** Before trusting anything, run the deterministic mock so you know the plumbing works with zero model dependency:

```bash
python scripts/d4_harness.py --ranker mock --splits random
```

A random ranker should give near-floor Hits@10 and a valid checksum — if that runs clean, the engine is sound.

**Step 3 — Run the KGE column and confirm it reproduces D3.** This is the refactor correctness check:

```bash
python scripts/d4_harness.py --ranker kge --splits random disease_cold drug_cold
```

The Stratum-A n and Hits@10 should match your D3 `plus_true` numbers (38/0.053, 31/0.000, 24/0.042). If they match, the harness is a faithful generalization; if they don't, something drifted and you stop before adding more systems.

**Step 4 — The output is the cross-system substrate.** It writes `d4_perquery_<ranker>_<mode>.csv` with schema `ranker,split,candidate_mode,disease,drug,stratum,rank`. When the LLM and agent rankers exist, they append rows in *this exact schema* — D6 (ablation matrix), D7 (bootstrap CIs), and D8 (error analysis) all read this one long table.

Two things worth knowing:

**I fixed a latent D3 bug in the harness (flag it as ED9).** In D3, `load_reference()` builds the `known` filter dict once and `evaluate_split` mutates it in place, so running all three splits in one process leaks each split's positives into the next split's filter. The harness takes a per-split copy (`known = {k: set(v) for ...}`), isolating them. The effect on your D3 numbers is almost certainly negligible and non-adverse — the leak only adds *genuine* known-true drugs to the filter, which can only remove competitors, never the target — but it's a cross-split purity break worth recording as an erratum and, if you want the D3 record airtight, worth a quick re-run of D3 split-by-split to confirm the numbers don't move. I'd log it, not panic over it.

**The two deferred rankers raise `NotImplementedError` on construction, by design.** `python scripts/d4_harness.py --ranker ungrounded_llm ...` will stop with a clear message pointing at the Phase B linker. That's intentional — the interface is frozen now so the metric code never changes when they land.

Two now-buildable KGE extensions that finish the baseline column without any B/C dependency — I'd do these next while B/C are in flight:

**D5(b) AUROC/AUPRC for KGE** — needs the repoDB 1,425-negatives file (verify its path in your bundle) and scores positives + negatives with the model via `pykeen.predict.predict_triples`, then `roc_auc_score`/`average_precision_score`. Clean for KGE; the LLM/agent columns fill in post-B/C.

**D7 bootstrap CIs on the KGE cells** — this directly resolves the n=24–38 small-sample caveat. Bootstrap the per-query reciprocal ranks from the `d4_perquery` CSV:

```python
import numpy as np, polars as pl
rec = pl.read_csv("artifacts/d4_harness/d4_perquery_kge_plus_true.csv")
a = rec.filter((pl.col("split")=="disease_cold") & (pl.col("stratum")=="A_independent"))
rr = np.array([1/r if r is not None else 0.0 for r in a["rank"].to_list()])
boot = [np.mean(np.random.choice(rr, len(rr), replace=True)) for _ in range(2000)]
print("MRR 95% CI:", np.percentile(boot, [2.5, 97.5]))
```

Everything past this — the ungrounded LLM column (post-B), and the grounded agent column, hallucination rate, blinded plausibility, the full D6 matrix, and the paired grounded-vs-baseline stats (all post-B+C) — waits on those phases by necessity, since you can't score a system that doesn't exist yet. The harness is deliberately built so that when they do exist, they're a new `Ranker` subclass and nothing in the metric path changes.

When you've run the KGE column through D4 (and optionally the two KGE-now extensions), I can fold D4 into the status record — with ED9 logged and the deferred columns marked as pending-B/C in the status board.
````

### E41 — The harness validated: the mock floor and the KGE column (turn 87)

````text
Both checks pass, and cleanly:

**Mock ranker** — Stratum A Hits@10=0.0, MRR=0.0037 on n=38. That's the random-chance floor (≈1/41 candidates ≈ 0.024 expected reciprocal rank, and near-zero top-10 hits over ~1,565), and the checksum/strata all reconcile. The engine works with no model attached.

**KGE ranker reproduces D3 exactly** — 38/0.0526/0.0282, 31/0.0/0.0036, 24/0.0417/0.0111 across the three splits, matching your D3 `plus_true` numbers to the digit. That's the refactor correctness proof: the harness is a faithful generalization of D3, so nothing drifted when the metric logic moved behind the `Ranker` interface.

One quiet but important confirmation from the mock: KGE's MRR (0.028 on random) sits *above* random chance (mock 0.0037) — nearly an order of magnitude — even while its Hits@10 is low. So the KGE isn't noise; it has weak-but-real signal that ranks the true drug better than chance on average, just rarely into the top 10. That nuance belongs in the writeup: the baseline floor is "better than random, far below useful," which is a more honest framing than "fails."

So D4 is complete for everything buildable now: harness validated, KGE column locked, per-query substrate written in the schema the LLM and agent columns will append to. The `d4_perquery_kge_plus_true.csv` is now the file D6/D7/D8 read.

Sensible next moves, all B/C-independent:
- Run `--candidate-mode whitelist` through the harness too, so both KGE columns live in the same per-query substrate.
- The two KGE-now extensions from before — D5(b) AUROC/AUPRC (needs the repoDB negatives path) and D7 bootstrap CIs (resolves the n=24–38 caveat).

When you want it in the record, I'll fold D4 in, log ED9 (the per-split `known`-copy fix), and mark the ungrounded-LLM and grounded-agent columns as pending-B and pending-B+C in the status board.
````

### E42 — The whitelist column through the harness (turn 89)

````text
That matches your D3 `whitelist` run to the digit (A n=6/4/4, Hits@10 0.333/0.0/0.0, C_notcand implied by the max_recall 0.657/0.647/0.599), so the harness reproduces both candidate modes faithfully. Both KGE columns now live in the same per-query substrate — you have `d4_perquery_kge_plus_true.csv` and `d4_perquery_kge_whitelist.csv`, both in the schema the LLM and agent columns will append to.

So D4 is fully done for the KGE baseline: harness validated against the mock floor, KGE column locked in both modes, cross-system substrate written. Everything else in D4 (the two remaining columns) is gated on B/C by necessity.

Worth restating the one interpretation trap now that both modes are side by side in the harness: `whitelist` random shows A MRR 0.147 vs `plus_true` 0.028 — do **not** read that as the whitelist model being better. It's n=6 survivors vs n=38; the 6 are the easily-recoverable whitelisted positives. `plus_true` n=38 is the honest capability number. Keep them labeled as capability-vs-deployment, never averaged.

Two clean next moves, both B/C-independent, if you want the KGE column metric-complete before the record update:
- **D5(b) AUROC/AUPRC** — needs the repoDB negatives file path from your bundle; then score positives + negatives with the model and compute the two metrics.
- **D7 bootstrap CIs** — run the snippet from earlier on the four `d4_perquery` files to put intervals on the A-stratum cells and settle the small-n caveat.

Say the word and I'll fold D4 into the status record — logging ED9 (the per-split `known`-copy isolation), marking D4's KGE column complete in both modes, and setting the ungrounded-LLM column to pending-B and the grounded-agent column to pending-B+C on the status board.
````

### E43 — Where the negatives might come from (turn 91)

````text
Neither of those is the negatives file — both are the full/positive-leaning repoDB tables. The 1,425 true negatives (trial *failures*) would be derived from the `statuses`/`resolved_class` fields in `repodb_resolved.parquet`, filtered to the failed class (e.g. "Withdrawn"/"Terminated"/"Suspended" — repoDB's NOT-approved outcomes).

As for which A sub-stage: repoDB was ingested and resolved for **A5 (circularity)** and consumed by **A7 (holdout)**, per the second row's own note. So the negatives are a by-product of the **A5** resolution step, not a separately emitted file — check whether A5 wrote a negatives/`resolved_class`-split artifact, and if not, derive them from `repodb_resolved.parquet` by selecting the failed `resolved_class`. Quick check:

```bash
python -c "import polars as pl; df=pl.read_parquet('data/gold/repodb_resolved.parquet'); print(df['resolved_class'].value_counts())"
```

That tells you the class labels and whether the failed bucket is ~1,425.
````

### E44 — `gold_negatives.parquet` and the figure 1,425 (turn 93)

````text
That's the file — `data/gold/gold_negatives.parquet` (2,212 negatives), the A5 output. Note it's 2,212, not the how-to's "1,425 true negatives" — that's the same prose-vs-artifact gap you've hit before, so the A5 artifact is authoritative and the 1,425 figure is likely a stale or differently-filtered number. Worth checking what the gap is before using it.

The 2,212 is the raw A5 negative set; for D5(b) AUROC/AUPRC you need the subset that's actually **scoreable** by the KGE — i.e. negatives whose drug and disease both resolve to okg ids present in the model vocab, and (to be consistent with the positives) reachable. So expect the usable count to drop below 2,212 once you intersect with the reachable/whitelist space, and the how-to's 1,425 might even be that post-filter number. Quick look before wiring it in:

```bash
python -c "import polars as pl; df=pl.read_parquet('data/gold/gold_negatives.parquet'); print(df.columns); print(df.shape)"
```

Confirm it carries `okg_drug_id` / `okg_dis_id` (or needs the same collapse-remap as the positives). Once you know the columns, D5(b) is: score positives + these negatives with `predict_triples` on `(drug, IND, disease)`, label 1/0, run `roc_auc_score` / `average_precision_score` — and stratify the same way (report AUROC on the reachable, id-resolved subset, and note the count you dropped as a coverage caveat, exactly like the ranking ceilings).
````

### E45 — A plan to resolve A5's negatives to graph ids (turn 95)

Abandoned at turn 97 (App. E46).

````text
That schema tells you two things, both of which shape D5(b).

**It's not yet keyed to okg ids.** The negatives carry `drugbank_id` + `ind_id_norm` (repoDB/UMLS space), not `okg_drug_id`/`okg_dis_id`. So before the KGE can score them you have to resolve both endpoints into okg ids — the same crosswalk A5/A7 used for the positives. `repodb_resolved.parquet` is almost certainly where that resolution already lives (it was built for exactly this), so the clean path is to join these negatives to `repodb_resolved` on `(drugbank_id, ind_id_norm)` to pick up the okg ids, then apply the A6 disease-collapse remap so the disease ids match the model vocab. Anything that doesn't resolve or isn't in vocab is a coverage drop you report, not a silent loss — same discipline as the ranking ceilings.

**The failed-outcome definition lives in `resolved_class`/`statuses`.** These 2,212 are already A5's negative call, so you can take the file as-is — but check `resolved_class.value_counts()` once to confirm it's a single "failed"-type class and to see whether `status_conflict=True` rows should be dropped (a pair that was both failed and approved is not a clean negative). That filter, plus the resolve+vocab intersection, is very plausibly what turns 2,212 into the how-to's ~1,425 — so the 1,425 may be the *scoreable* count, not a contradiction. Worth confirming so you can state the number with its scope attached.

So D5(b), concretely: resolve negatives → okg ids (join `repodb_resolved`, apply collapse), drop `status_conflict` if present, intersect with model vocab, then score positives and negatives with `predict_triples` on `(okg_drug, IND, okg_disease)`, label 1/0, and compute `roc_auc_score` / `average_precision_score` — reporting the scoreable N and the dropped count as a coverage caveat. Do it per split's model, and ideally per stratum for the positives.

One caution specific to discrimination: the positives you score against these negatives should be the **held-out** positives (not training indications), or AUROC is measured on edges the model was trained on and will be inflated — the same train/test hygiene D1 enforced for ranking applies here.
````

### E46 — The frozen holdout's own negatives (turn 97)

````text
This is the cleaner path for D5(b) — you don't need to touch `gold_negatives.parquet` or do any of the drugbank→okg resolution I described. **`data/holdout/holdout_negatives.csv` already exists, pre-resolved and split-matched:** `disease_cold` 784 positives / 208 negatives, keyed on `(okg_drug_id, okg_disease_id)` with the same annotations as the positives. It's the frozen holdout's own negatives, so it's already collapse-remapped, split-scoped, and train/test-clean — exactly the hygiene D5(b) needs, with none of the crosswalk risk.

So D5(b) simplifies to: for each split, load `holdout_positives.csv` (label 1) and `holdout_negatives.csv` (label 0), score both with the KGE via `predict_triples` on `(okg_drug_id, IND, okg_disease_id)`, intersect with model vocab (report drops), then `roc_auc_score` / `average_precision_score`. Because these are held-out, AUROC isn't inflated by trained-on edges. Note the class balance is uneven (784/208 ≈ 3.8:1), which is exactly why AUPRC matters alongside AUROC — report both.

Two things to confirm before wiring it:
- **Per-split negatives exist.** The table shows `disease_cold` 784/208; check that `random` and `drug_cold` have their own `holdout_negatives` (per-split files or a split column), since discrimination must use each split's own negatives against its own model — mixing them voids the comparison the way holdout drift would.
- **These 208 are the ranking-consistent negatives**, distinct from A5's 2,212 `gold_negatives`. Decide which is your negative set of record: the holdout's 208 (split-matched, ranking-consistent — I'd use these for the D5 AUROC that sits beside your D3/D4 recovery numbers) versus A5's larger repoDB set (broader, but needs resolution and isn't split-scoped). They answer slightly different questions; state which one each AUROC uses.

Also relevant from this listing: `holdout_positives_unscoreable_drugs.csv` is the **13** edgeless-drug rows — that's the transductive missing-entity set (the `unscoreable(missing entity)=13` you saw for `drug_cold` in D1), so it's a ready-made file for the coverage caveat rather than something you recompute.
````

### E47 — D5(b): the steps, and how to read prevalence (turn 99)

````text
This is the cleanest path — using the frozen holdout's own negatives (`holdout_negatives.csv`), which are already okg-keyed, collapse-remapped, split-matched, and held-out, so there's zero resolution risk and no train/test leakage. Here's the script:

[tool call: bash — writes /mnt/user-data/outputs/d5b_auroc_kge.py with `cat > d5b_auroc_kge.py << 'PYEOF'` and syntax-checks it with `ast.parse`; the script is not reproduced]

## Step-by-step

**Step 0 — Prerequisites.** D2 models saved, D3 importable (the script reuses `load_reference`/`apply_remap`), and the frozen negatives present. Confirm each split has its own negatives file before running — the script errors clearly if not, because using one split's negatives against another's model would void the comparison the same way holdout drift does.

**Step 1 — Load model + both label sets.** Per split, load the RotatE model and its D1 train factory (for the id maps and the `INDICATION` relation). Load `splits/<split>_holdout_positives.csv` (label 1) and the matching `holdout_negatives.csv` (label 0), and re-apply the A6 disease collapse to both so drug/disease ids live in the model's id space. **AUROC** *(probability a random positive scores above a random negative; 0.5 = chance)* and **AUPRC** *(area under precision–recall; more informative than AUROC under class imbalance)* both need this shared id space.

**Step 2 — Tag positives by stratum, drop the ceiling.** Each positive is A (graph-independent), B (circular), or C (unreachable drug). Stratum C drugs aren't in vocab and can't be scored, so they're excluded — you compute discrimination on what's actually scoreable, and the dropped count is reported, not hidden.

**Step 3 — Score with `score_hrt` on the forward indication relation.** Map each `(drug, disease)` to `(head_id, IND_id, tail_id)` and score the batch. This uses the forward `INDICATION` relation directly — valid because the model was trained with inverse triples (D-D5). Any pair whose endpoints aren't in vocab is dropped and counted (the coverage caveat, tied to the 13 edgeless / a8 unreachable).

**Step 4 — Compute AUROC/AUPRC two ways, with bootstrap CIs.** The script reports `full_AB` (all reachable positives vs negatives) and `A_only` (graph-independent positives vs negatives — the honest discrimination number), each with a 2,000-resample 95% CI. The CIs matter here because the A-only positive count and the 208 negatives are small.

Run:

```bash
python scripts/d5b_auroc_kge.py --splits random disease_cold drug_cold
```

Three things to read carefully in the output:

**Watch the prevalence line — it reframes AUPRC.** For `disease_cold` the holdout is positive-heavy (784 pos / 208 neg ≈ 0.79 prevalence), so a trivial constant classifier already scores AUPRC ≈ 0.79. That means **AUPRC will look high for reasons that have nothing to do with skill** — read AUROC (and its CI) as the real discrimination signal here, and always report AUPRC against its prevalence baseline so it isn't misread. This is the inverse of the usual rare-positive setting the how-to's "better under class imbalance" note assumes, so state the direction explicitly in the writeup.

**`A_only` is the number that pairs with your D3/D4 Stratum-A recovery.** `full_AB` includes the circular positives, which the model can lean on structurally, so it'll read higher; `A_only` is discrimination on genuinely novel pairs and is the honest figure. Expect it to be modest, and expect its CI to be wide given the small A-count — which is fine, it's the honest floor, and the CI is exactly why you don't over-read a point estimate.

**Confirm the drop counts are small and explained.** `neg_dropped_vocab` and `pos_dropped_vocab` should be small; if a chunk of negatives drops, check whether those negative drugs are simply not in the graph (a coverage fact to report) rather than an id-space bug.

One methodological caution for the writeup: AUROC/AUPRC use the KGE's raw triple score, which is clean for KGE and (later) the grounded agent, but the how-to flags that the ungrounded LLM has no natural score — it'll need rank-derived pseudo-scores with a calibration caveat. That's a post-B concern; the KGE column is clean today.

When you've run it, I can fold D5(b) into the status record alongside D4 — logging the negative set of record (holdout's 208, not A5's 2,212), the prevalence caveat, and the A-only vs full-AB distinction.
````

### E48 — The D5(b) result read (turn 101)

````text
These numbers are coherent, and they sharpen the D3/D4 story rather than complicate it — but read them carefully, because the headline is stark.

**The KGE cannot discriminate held-out positives from real negatives — AUROC sits at chance.** Every cell is ~0.44–0.54, and crucially every 95% CI straddles 0.5: full_AB 0.437 [0.40, 0.48], 0.477 [0.43, 0.52], 0.508 [0.47, 0.54]; A_only 0.447 [0.36, 0.53], 0.444 [0.33, 0.55], 0.540 [0.41, 0.67]. Not one interval excludes 0.5. So on the discrimination task, the KGE baseline is **statistically indistinguishable from a coin flip**. That's consistent with D3/D4 (weak-but-real *ranking* signal, near-zero top-10) — ranking a true drug slightly above average is a much easier bar than separating true indications from failed ones, and the KGE clears the first only marginally and the second not at all.

**Two AUROCs land slightly *below* 0.5 (random full_AB 0.437, several A_only ~0.44).** Don't over-read this as "anti-predictive" — with CIs spanning 0.5 it's just noise around chance. But it's worth one glance at score orientation: `score_hrt` returns higher = more plausible, so `roc_auc_score(y, scores)` is oriented correctly. A sub-0.5 point estimate that's CI-consistent with 0.5 is expected sampling scatter, not an inverted metric. If a *tight* CI ever sat well below 0.5, that would signal a flipped sign — not the case here.

**Ignore the AUPRC point values; they're prevalence artifacts, exactly as flagged.** full_AB AUPRC (0.65 / 0.79 / 0.74) just tracks the positive-heavy prevalence (0.69 / 0.78 / 0.73) — a constant classifier scores there. The only AUPRC worth reading is A_only against its low baseline: 0.094 vs prev 0.106, 0.183 vs 0.130, 0.186 vs 0.069. Two of three sit *at or below* their prevalence baseline — again, no lift. So AUPRC corroborates AUROC: no discrimination signal on the honest stratum.

One data note worth a check before this goes in the record: your negative counts differ from what the bundle listing implied — random neg=319, disease_cold neg=208, drug_cold neg=323. The 208 matches the listed `disease_cold` headline, good — so per-split negative files *do* exist (random/drug_cold pulled 319/323 from their own `splits/*_holdout_negatives.csv`). That confirms the per-split wiring worked and no split reused another's negatives. Also note pos counts here (710/756/884) are the reachable-and-in-vocab subset, slightly below the 732/784/916 totals — the small gap is the vocab/ceiling drop the script reported, consistent with D1's missing-entity counts.

So the D5(b) finding for the writeup, stated honestly: **the RotatE baseline shows no better-than-chance ability to distinguish true from failed indications (AUROC CIs all include 0.5), and no AUPRC lift over prevalence on the graph-independent stratum.** That's a *strong* floor — it means almost any discrimination the grounded agent shows is contribution, not baseline. The KGE-vs-agent gap, once C exists, is where the signal will be.

For the record update, I'd log: negative set of record = per-split holdout negatives (319/208/323, not A5's 2,212); AUROC ≈ chance with CIs including 0.5 across all splits/strata; AUPRC read only against prevalence; and the A_only cells flagged small-n (pos 24–38) but CI-bounded. Want me to fold D5(b) into the status extension now, or hold until you've run the D7 ranking-CI piece so D5 and D7 land together?
````
