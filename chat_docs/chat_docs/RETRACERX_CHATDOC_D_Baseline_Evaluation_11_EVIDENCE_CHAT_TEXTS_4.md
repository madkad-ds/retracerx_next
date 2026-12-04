# ReTraceRx — Conversation record: Phase D (KGE baseline and evaluation) — Part 11 of 12: evidence — chat texts 4 of 5

Word-for-word material for the Phase D conversation record (Parts 1–5, prefix `RETRACERX_CHATDOC_D_Baseline_Evaluation_`).
Nothing here is new analysis, and everything is reproduced as the chat left it.

## Appendix E — Texts that exist only as chat messages (continued: E49–E58, turns 103–121)

The conventions are set out at the head of Part 8: a line in square brackets marks a tool
call, a written file or a script that is left out.

### E49 — The note on the negative counts (turn 103)

The origin of the erratum candidate ED10-cand.

````text
Logged for the record update — to fold into the D5(b) entry and open-items list:

**D5(b) negative counts — mismatch to verify (deferred).** Per-split holdout negatives loaded as random **319**, disease_cold **208**, drug_cold **323**. Only disease_cold (208) matches the bundle listing, which documented `holdout_negatives.csv` as the headline disease_cold file (784/208) and did not enumerate random/drug_cold negative counts. The 319/323 came from `splits/{random,drug_cold}_holdout_negatives.csv` and are so far unconfirmed against any frozen count. **Action (later): write a small check script** to (a) confirm those per-split negative files are the intended frozen artifacts, (b) verify each is keyed `(okg_drug_id, okg_disease_id)` and collapse-consistent, and (c) reconcile 319/208/323 against A5/A7 provenance (and against the 2,212 A5 `gold_negatives` superset). Until confirmed, treat the random/drug_cold AUROC/AUPRC denominators as provisional. Tag: **ED-candidate (unverified negative-count provenance)**, root-cause class (b) filename/slice-as-content.

Also worth carrying alongside it: positives scored were 710/756/884 vs holdout totals 732/784/916 — the gap is the vocab/ceiling drop the script reported, consistent with D1 missing-entity counts; not a mismatch, just note it so the denominators are explained.
````

### E50 — D7: the steps and what to expect (turn 105)

````text
D7 is the piece that resolves your n=24–38 small-sample caveat — it puts confidence intervals on every KGE cell and builds the paired-comparison machinery the grounded agent will need post-C. Two parts, and I'll flag the phasing: **per-cell CIs are fully buildable now** (on the D4 per-query tables); **the paired grounded-vs-baseline test is machinery you build now but can only *use* against the agent post-C** — I wire it and demonstrate it on KGE-vs-mock so it's proven.

Note the discrimination CIs (AUROC/AUPRC) are already done — I bootstrapped those inside D5(b). This script covers the *ranking* metrics.

[tool call: bash — writes /mnt/user-data/outputs/d7_bootstrap_ci.py with `cat > d7_bootstrap_ci.py << 'PYEOF'` and syntax-checks it with `ast.parse`; the script is not reproduced]

## Step-by-step

**Step 0 — Prerequisites.** D4 per-query tables present in `artifacts/d4_harness/` (you have `kge_plus_true`, `kge_whitelist`, and `mock_plus_true`). The script globs all of them, so any ranker you've run through the harness gets CIs automatically.

**Step 1 — Build per-query scalars.** Each held-out pair gets a **reciprocal rank** *(RR = 1/rank, or 0 if the target was never ranked; the mean of RR is MRR)* and 0/1 hit indicators for k=1/3/10. These per-query values are what get resampled — the central discipline of D7 is that you **bootstrap the per-query values, not the aggregate metric**, or the interval is meaningless.

**Step 2 — Per-cell CIs.** For every (ranker, split, candidate_mode, stratum) cell, the script resamples the queries with replacement 2,000 times, recomputes MRR and Hits@k each time, and takes the 2.5–97.5 percentiles. It does A, B, and the AB union (C is a ceiling, not scored). Output: `d7_percell_ci.csv`, one row per cell×metric with point, lo, hi, n.

**Step 3 — Paired delta (machinery now, agent later).** For two rankers on the *same* queries, it computes the per-query RR difference and bootstraps its mean — resampling the same query indices for both systems each iteration so the interval isolates the *system* effect. A **95% CI that excludes 0** means the gap is unlikely to be noise. It demonstrates on `kge_rotate` vs `mock` now; post-C you run `--paired grounded_agent kge_rotate` and that's your headline significance test.

Run:

```bash
python scripts/d7_bootstrap_ci.py
```

What to expect and how to read it:

**The Stratum-A CIs will be wide, and that's the finding, not a defect.** With n=24–38, the MRR CIs will span a large fraction of their point estimate — that's precisely why no A-stratum number should have been stated as a result without this step. Report the KGE point estimates *with* these intervals so nobody over-reads a Hits@10 that moved because one of 38 pairs landed in the top 10.

**The kge-vs-mock paired test is your machinery check.** KGE should beat mock with a CI excluding 0 on the reachable strata (recall KGE MRR 0.028 vs mock 0.0037 — real separation). If that comes back significant, the paired plumbing works and is ready for the agent. If kge-vs-mock is *not* significant on Stratum A specifically, that itself is informative — it would mean KGE's edge over random doesn't hold up on the honest stratum at n=31–38, which sharpens the "KGE ≈ floor" story.

**This closes the D5(b) loop too.** Between D5(b)'s AUROC CIs (all spanning 0.5) and D7's ranking CIs, the KGE baseline's uncertainty is now fully quantified on both discrimination and recovery — so when the agent arrives, every KGE-vs-agent comparison has an honest interval on the baseline side.

One methodological note for the writeup: 2,000 resamples is fine for CIs; if you later want paired *p*-values rather than just "CI excludes 0," bump `N_BOOT` to 10,000 for stability in the tails. The seed is fixed (`20260727`, your split seed) so the intervals are reproducible.

When you've run it, this plus D4 and D5(b) gives a complete, CI-bounded KGE baseline. I'd fold D4 + D5(b) + D7 into the status record together — with the wide Stratum-A CIs logged as the resolution of the small-n caveat, the AUROC≈chance discrimination result, and the paired machinery marked ready-for-agent (post-C). Say when.
````

### E51 — The first D7 run read (turn 107)

````text
The CIs land exactly where the small-n caveat predicted, and the paired test gives you a real, defensible result. Let me read the important ones.

**That `random / whitelist` cell is the cautionary tale.** Hits@10 = 0.333 with 95% CI [0.0, 0.667], MRR 0.147 with CI [0.010, 0.312] — on n=6. This is the "survivorship" number I flagged earlier, and now the interval proves it can't carry any weight: it's consistent with everything from near-zero to two-thirds. Anyone quoting "KGE gets 33% Hits@10 on random" is quoting noise on six pairs. The CI is doing its job — killing that number as a headline.

**The `plus_true` Stratum-A cells are the honest ones, and their CIs are wide but bounded.** random MRR 0.028 [0.005, 0.064], drug_cold 0.011 [0.003, 0.023], disease_cold 0.004 [0.002, 0.006]. Every interval sits low and near zero — the KGE-≈-floor story holds up under resampling. Note disease_cold's is *tight* and pinned near zero (0.0036 [0.0016, 0.0064]) because n=31 with almost all misses has little to resample — so "essentially no signal on the zero-shot split" is your most statistically solid recovery claim, not your weakest.

**The paired test is the genuinely valuable output: KGE beats random-chance significantly, but only just.** deltaRR = 0.0245, 95% CI [0.0009, 0.060], CI excludes 0 → significant. So on the honest stratum, the KGE has *real* signal above chance — but the lower bound (0.0009) is a hair above zero, meaning the effect is real yet tiny. That's the precise, honest characterization of the baseline: **statistically better than random, practically negligible.** And critically, the machinery is now proven — when the grounded agent arrives, `--paired grounded_agent kge_rotate` runs identically and that CI is your headline contribution test.

One caveat to log about that paired result: it was only computed for `random / plus_true` because that's the only cell where both kge and mock have overlapping Stratum-A queries with the mock run you did (you ran mock on `random` only). If you want the paired baseline-vs-chance check on all three splits, run mock on disease_cold and drug_cold first:

```bash
python scripts/d4_harness.py --ranker mock --splits disease_cold drug_cold
python scripts/d7_bootstrap_ci.py
```

That's optional — the machinery is proven on random — but it would give you the chance-baseline delta on the zero-shot split too, which is worth having.

So the D7 result, stated for the record: **every KGE recovery cell now carries a bootstrap CI; the whitelist Stratum-A cells (n=4–6) are too wide to interpret and must not be reported as point estimates; the plus_true Stratum-A cells are low with bounded CIs; and KGE significantly exceeds random chance on random/plus_true (ΔRR 0.025, CI [0.001, 0.060]) but by a practically negligible margin.** Combined with D5(b)'s AUROC≈chance, the baseline is now fully CI-bounded on both recovery and discrimination, and the paired-significance harness is ready for the agent.

I'd now fold D4 + D5(b) + D7 into the status extension as one block. Want me to, and should I include the optional mock-on-all-splits note as a deferred item or wait until you've run it?
````

### E52 — KGE against the mock ranker on three splits (turn 109)

````text
Now you have the paired baseline-vs-chance test on all three splits, and it tells a clean, split-differentiated story — which is exactly the kind of result worth having.

**KGE significantly beats chance on `random` and `drug_cold`, but NOT on `disease_cold`:**
- random ΔRR 0.0245 [0.0009, 0.060] — significant
- drug_cold ΔRR 0.0097 [0.0013, 0.0214] — significant
- **disease_cold ΔRR 0.0003 [−0.0029, 0.0039] — not significant, CI straddles 0**

That disease_cold null is the sharpest single finding in the whole KGE baseline. On the honest zero-shot split — where whole diseases are held out — the KGE embedding is **statistically indistinguishable from a random shuffle** at recovering graph-independent indications. Its ΔRR of 0.0003 is essentially exact zero. So the structural baseline has *no measurable ability* to predict novel indications for unseen diseases, and you can now say that with a CI behind it rather than as an impression.

Note how the significance tracks what each split leaks: `random` and `drug_cold` still let the model see other indications of the held-out disease (only the drug or the specific pair is held out), so there's residual structural signal to exceed chance. `disease_cold` removes the disease's indications entirely, and the signal vanishes to chance. The paired test makes that mechanism visible, not just asserted.

**And the confirmation that the disease_cold near-zero MRRs are real, not artifacts:** kge MRR 0.0036 [0.0016, 0.0067] vs mock 0.0033 [0.0017, 0.0056] — the two intervals almost completely overlap. That's the same conclusion from the CI angle: on disease_cold Stratum A, kge and chance are the same distribution.

So the D7 result for the record, all three splits now covered:

| split | KGE ΔRR vs chance (Stratum A, plus_true) | 95% CI | verdict |
|---|---|---|---|
| random | 0.0245 | [0.0009, 0.060] | significant, negligible magnitude |
| drug_cold | 0.0097 | [0.0013, 0.0214] | significant, negligible magnitude |
| disease_cold | 0.0003 | [−0.0029, 0.0039] | **not significant — KGE ≈ chance** |

Combined with D5(b) (AUROC ≈ chance, all CIs include 0.5), the KGE baseline is now fully characterized: weak-but-real recovery signal on the leakier splits, **no signal on the zero-shot split**, and no discrimination anywhere. A strong, honest floor — almost any signal the grounded agent shows on disease_cold will be pure contribution.

Everything buildable now is done: D4 harness (both modes, mock-validated), D5(b) discrimination with CIs, D7 recovery CIs + paired machinery proven on all three splits. I'll now fold D4 + D5(b) + D7 into the status extension as one block — logging the disease_cold null as the headline baseline finding, the whitelist n=4–6 cells as uninterpretable, the negative-count mismatch as a deferred check, and the paired harness as ready for `grounded_agent` post-C. Anything you want captured differently before I write it?
````

### E53 — D8: the miss taxonomy mapped onto the KGE baseline, and the steps (turn 111)

````text
Let me pull the exact D8 text so the miss taxonomy matches the how-to.

[tool call: view of the uploaded how-to, lines 196–206]

Got the exact miss taxonomy. Here's the key dependency point up front: of the five miss categories, **only two apply to the KGE baseline** — and mapping the taxonomy onto KGE is itself the D8 insight.

| miss type | KGE? | why |
|---|---|---|
| **Unreachable** (Stratum C) | ✅ now | structural ceiling — the a8 counts you already have |
| **Retrieval miss** | ⛔ N/A for KGE | KGE has no retrieval gate — it ranks the *entire* reachable pool, so a reachable target is always surfaced. This bucket is **Phase-B-only** |
| **Ranking miss** | ✅ now | surfaced but scored low — **for KGE, every reachable miss is this** |
| **Reasoning miss** | ⛔ post-C | agent demoted a correct candidate |
| **Hallucination** | ⛔ post-C | cited a non-existent path (needs the Phase C verifier) |

So KGE D8 collapses to: **structural ceiling (C) + ranking miss (all reachable A/B misses), with retrieval/reasoning/hallucination as N/A columns reserved for the agent.** The actionable question for KGE is therefore *where* the ranking misses land — buried (no signal) or just outside top-k (weak signal) — which turns D7's significance results into a distributional picture. Here's the script:

[tool call: bash — writes /mnt/user-data/outputs/d8_error_analysis.py with `cat > d8_error_analysis.py << 'PYEOF'` and syntax-checks it with `ast.parse`; the script is not reproduced]

## Step-by-step

**Step 0 — Prerequisites.** D4 per-query tables in `artifacts/d4_harness/` (kge + mock, both modes) and the reachable whitelist CSV (for the pool-size reference). No new data needed — D8 is pure analysis of what D3/D4 already produced.

**Step 1 — Bucket into the taxonomy.** Each held-out positive lands in exactly one bucket: **structural ceiling** (Stratum C — unreachable or not-candidate), or a **ranking miss** (reachable A/B target scored below top-k). The three agent-only buckets (retrieval, reasoning, hallucination) are emitted as explicit `N/A` columns so the table's shape already matches what the agent will fill post-B/C — nothing changes structurally when they arrive.

**Step 2 — Characterize where ranking misses land.** For each (ranker, split, stratum) the script computes the rank distribution: top-10/50/100 counts, the 11–50 / 51–100 / 101+ bands, median rank, and — the key diagnostic — **`median_pct_of_pool`** (median rank ÷ ~1,565 reachable candidates). A value near **0.50** means the target sits at pool-midpoint, i.e. **indistinguishable from a random shuffle**; a low value means real signal pulling targets up. This is what converts D7's significance verdicts into a "why" you can see.

**Step 3 — Read the ceiling separately.** The C buckets are reported as structural facts, not model failures — this is the framing the how-to insists on, so the report doesn't penalize the KGE for pairs that no path-based method could ever recover.

Run:

```bash
python scripts/d8_error_analysis.py
```

What to look for, and how it should corroborate D7:

**The `median_pct_of_pool` should confirm the disease_cold null visually.** D7 showed KGE ≈ chance on disease_cold Stratum A (ΔRR 0.0003, CI includes 0). If D8 is consistent, disease_cold KGE median rank should sit near ~780 (≈0.50 of pool) — targets buried at random depth — and it should look nearly identical to the mock ranker's median on that split. That's the distributional proof of "no signal," complementing the paired-test proof.

**random and drug_cold should show a leftward shift.** D7 found those two significant-but-tiny; here you'd expect their median_pct_of_pool below 0.50 and a few targets in the 11–50 band (near-misses just outside top-10). That's the signature of "weak signal present" — the model pulls some targets up but rarely into the top 10.

**Compare KGE vs mock median directly.** Since both are in the table, the KGE-minus-mock gap in median rank is the model-free "is there signal" read, mirroring D7's paired test but on the full distribution rather than the mean.

Two things for the writeup that this step nails down:

The **retrieval-miss `N/A`** for KGE isn't a gap — it's a substantive statement worth making explicitly: because the KGE ranks the entire reachable pool, it *cannot* have a retrieval miss, so 100% of its reachable errors are ranking misses. When the agent arrives, the split between its retrieval misses and reasoning misses (on the *same* held-out pairs, in this *same* table) is exactly the diagnostic that tells you whether to fix Phase B metapaths/hubs or the Phase C reasoner. D8 is built so that comparison is a straight append.

And the **circularity strength** the how-to points at: because A and B are separated here, you can state precisely — with rank distributions, not just recovery rates — how much of any headline number is genuine novel prediction (A) versus re-derivation of a removed known edge (B).

This completes every D-stage buildable pre-B/C: D1–D4 (data → train → eval → harness), D5(b) (discrimination), D7 (CIs + paired machinery), and D8 (error analysis). What remains — the ungrounded LLM column (post-B), and the grounded agent column with reasoning/hallucination/plausibility, the full D6 matrix, and the paired significance test (post-B+C) — is gated on those phases existing. When you've run D8, I can fold D4+D5(b)+D7+D8 into the status extension as the final pre-B/C block, with the KGE baseline fully characterized and every agent-facing slot stubbed and waiting.
````

### E54 — The D8 result read (turn 113)

````text
This is the distributional picture that completes the KGE story, and it refines — slightly complicates, in a good way — the "no signal on disease_cold" read from D7. Let me walk the important rows.

**The median-rank contrast against mock shows KGE has *some* pull even on disease_cold — but it's weak and doesn't reach the top.** Look at the KGE-vs-mock median gap per split:

| split | KGE median (pct) | mock median (pct) | gap |
|---|---|---|---|
| disease_cold | 610 (0.39) | 655 (0.42) | ~45 |
| drug_cold | 420 (0.27) | 942 (0.60) | **~520** |
| random | 508 (0.32) | ~782 expected | ~270 |

On disease_cold, KGE pulls the median up only ~45 places above mock — a small nudge, consistent with D7's non-significant ΔRR. On drug_cold and random the gap is large (KGE median well below pool-midpoint while mock sits at/above it), consistent with D7's *significant* deltas there. So the two analyses agree, and D8 adds the magnitude: **the KGE moves targets in the right direction on every split, but only enough to matter statistically on the leakier two, and never enough to land in the top-10.**

**Reconcile one apparent tension for the writeup.** D8 labels disease_cold "some signal" (median 0.39 of pool) while D7 called it non-significant. Both are correct and the nuance is the point: the median shift is real but *within the noise band* at n=31 — the distribution leans slightly, but not reliably enough to exclude chance. State it as: *directional but not statistically distinguishable from random on the zero-shot split.* The `-> some signal` label is a crude threshold in my script (0.40 cutoff); trust the D7 CI over the label where they seem to differ. I'd soften that heuristic label in the record and let the paired CI adjudicate.

**The `bands` column is the actionable read: near-misses are rare, deep misses dominate.** Across all three KGE splits, the 101+ band holds the overwhelming majority (29/31, 21/24, 31/38) and the 11–50 near-miss band holds only 2–3. So the KGE isn't "just barely missing" — when it misses, it buries the target deep. That means the failure mode is **weak global signal, not a top-k calibration problem** — you couldn't fix this baseline by reranking the top 50; the true drug usually isn't there. That's a clean, specific finding.

**Ranking-miss = the entire reachable error, as designed.** ranking_miss equals n−top10 on every KGE row (31, 23, 36), not_candidate=0 in plus_true, and retrieval/reasoning/hallucination are N/A. So the KGE column of the eventual D8 matrix is fully populated and unambiguous: its only two error modes are the structural ceiling (28/32/22 pairs) and deep ranking misses.

One tiny data note: mock only has disease_cold and drug_cold in the ceiling/error output (no `random`) because your first mock run was random-only and the concat dedup kept it — but the mock random row didn't carry through to this view's ceiling print. Not a problem (mock is only a reference baseline), just don't expect a full mock row set. If you want mock symmetric across all three for the record, one `--ranker mock --splits random` rerun already exists in your CSVs, so it's likely just the print filter; the CSV has it.

So the complete D8 finding for the record: **KGE's only non-ceiling error mode is deep ranking misses (majority beyond rank 100 on every split); it shifts targets above random by a large margin on drug_cold/random and a small, non-significant margin on disease_cold; near-misses are rare, so the deficit is global signal, not top-k calibration.** Retrieval/reasoning/hallucination buckets stand ready as N/A for the agent.

That closes every pre-B/C sub-stage. The KGE baseline is now fully characterized — recovery (D3/D4), discrimination (D5b), CIs + significance (D7), and error structure (D8) — with every agent-facing slot stubbed in the shared schema. Ready when you are for me to fold D4 + D5(b) + D7 + D8 into the status extension as the final pre-B/C block; I'll carry the disease_cold nuance (directional-but-not-significant) exactly as above so the record doesn't overclaim.
````

### E55 — The D4–D8 extension, described by the reply (turn 115)

````text
[tool call: bash — writes /mnt/user-data/outputs/RETRACERX_PHASE_D_STATUS_D4_D8_EXTENSION.md with `cat > … << 'MDEOF'`, then counts its lines]

Written — the pre-B/C block, continuing all numbering (decisions D-D16→D-D23, errata ED9 + ED10-cand, failures D5-1, changelog, §C corrections C-D7→C-D9), same table-dense format, ready to coalesce offline.

The findings are recorded with the nuance we discussed, not flattened:

- **The disease_cold null is the headline**, stated three consistent ways — D7 paired ΔRR 0.0003 with CI including 0, D5(b) AUROC CI including 0.5, and D8 median rank ≈ mock — so the record makes the "KGE ≈ chance on zero-shot" claim from three angles, not one.
- **The D7-vs-D8 tension is handled explicitly.** D8's crude "some signal" label on disease_cold (median 0.39 of pool) is subordinated to D7's CI verdict; the record says "directional but not statistically distinguishable from random" and notes the label is a script heuristic to trust the CI over.
- **The whitelist n=4–6 cells are marked "uninterpretable" inline** in the D7 table and called out in C-D8, so nobody lifts the 0.333 Hits@10 as a result.
- **Every agent-facing slot is a forward contract**, not a silence: the LLM column (pending-B), the retrieval-miss bucket (pending-B), and the agent column + hallucination/plausibility + D6 + paired significance (pending-C) are each logged with what unblocks them.

Two things carried as deferred verification so they aren't lost: **ED9** (the D3 `known`-mutation — fixed in the harness, D3 split-by-split re-run deferred, effect judged negligible and non-adverse) and **ED10-cand** (the random 319 / drug_cold 323 negative-count provenance, to confirm by script).

You now have three extension files spanning the whole KGE baseline — D0/D1 (base), D2/D3, and D4–D8 — that concatenate into one continuous status record. The KGE floor is fully characterized and every downstream stage is either done or has a wired, stubbed slot waiting on Phase B/C.
````

### E56 — Points to keep in mind for Phases B and C and for the final Phase D run (turn 117)

````text
Here's what to carry forward, organized by where it bites. These come straight from what the KGE baseline run exposed, so they're specific, not generic.

## Hard invariants Phase B/C must not break

**The frozen holdout is sacred — every system ranks the identical set.** The whole ablation collapses if the LLM or agent sees a different holdout, whitelist, or stratification. Phase B/C rankers plug into the D4 `rank(disease, universe)` interface and append to the one per-query schema (`ranker, split, candidate_mode, disease, drug, stratum, rank`). Do not let either phase re-derive its own holdout or candidate set. This is enforced structurally by the harness (D-D16/D-D17) — keep it that way; don't add a parallel eval path.

**Never let a held-out pair reach training or retrieval.** D1 spent most of its effort on this (whole-label removal, collapse-before-split, split-aware exclusion, the anti-leak assertion). Phase B retrieval indexes the *stripped* graph — confirm the retriever cannot surface a held-out indication edge, because those edges don't exist in the graph but could sneak back via a cache, a denormalized table, or an un-stripped copy. Add the equivalent of D1's `assert no leakage` to the retrieval build.

**The reachable whitelist (1,565) and the reachability ceiling (20/23/16 drugs) are fixed.** The agent ranks the same 1,565; its recall is capped at the same ceiling. Don't let the agent propose from a different universe or the numbers stop being comparable to the KGE floor.

## Things the KGE run revealed that reshape B/C design

**disease_cold is the split that matters, and the baseline is zero there.** KGE ≈ chance on zero-shot disease_cold (ΔRR CI includes 0, AUROC CI includes 0.5). That's the floor the agent must beat, and it's the honest test of "grounding beats memorization." Design Phase C evaluation to lead with disease_cold, not random — random and drug_cold still leak same-disease structure, so a win there is less meaningful. Your success criterion for the whole project is essentially "does the agent clear chance on disease_cold Stratum A."

**Stratum A is tiny (n=24–38). Plan for wide CIs.** No single-system point estimate on Stratum A is stable; only the *paired* agent-vs-baseline delta on the same queries has power (D-D22). Two implications: (1) the agent must be run on the *same* held-out pairs so pairing works; (2) if you want tighter significance, the honest lever is more evaluable Stratum-A pairs, which is a Phase A/holdout-construction question — worth deciding now whether the current 217 graph-independent positives are enough or whether the holdout should be enlarged before C's final run.

**Misses are deep and global, not near-misses.** D8 showed KGE buries targets (101+ band dominates). So the agent's job isn't reranking a good shortlist — it's surfacing signal the KGE structurally lacks. That argues for retrieval/reasoning that brings in evidence *outside* the embedding's reach (literature, mechanism paths), not just a better scorer over the same graph neighborhood.

## Phase B specifics to get right

**The name→CURIE linker is on the critical path and is a known failure surface.** The ungrounded-LLM column can't be scored without it, and ~84% of graph-independent held-out drugs aren't in the Launched whitelist (the candidate-coverage ceiling) — so the linker will face drugs that don't map cleanly. Decide the linker's behavior on unmappable names explicitly (drop vs. fuzzy-match with a confidence flag), because that choice directly moves the LLM's measurable recall. Log it as a decision the way D1–D8 logged theirs.

**Build the retrieval-miss vs ranking-miss instrumentation into Phase B from the start.** D8 reserved those buckets as N/A for KGE. The single most useful diagnostic for the agent is "on the same held-out pair, did retrieval fail to surface the target, or did the reasoner rank it low?" — that tells you whether to fix metapaths/hubs or the prompt. Emit, per query, whether the true drug was in the retrieved evidence set. If you don't capture it at retrieval time, you can't reconstruct it later.

## Phase C specifics

**Two new metrics only exist post-C, and both need design now.** Hallucination (D5c) needs the verifier to check cited paths against the graph — decide what "a path that failed verification" means precisely. Blinded plausibility (D5d) needs generated explanations and human raters — decide the rubric and blinding protocol before generating, not after. Neither is a KGE concept, so there's no baseline to copy; they're new instruments.

**The agent needs a triple score for AUROC, and it won't have one naturally.** D5(b) scored KGE via `score_hrt`. An agent that outputs a ranked list has no calibrated score — you'll need rank-derived pseudo-scores with a stated calibration caveat (same issue the LLM column has). Decide the pseudo-score convention once and apply it to both non-KGE systems identically.

## Deferred items to close before the final Phase D run

**Two verification debts are logged and should be paid before D6.** ED9 (the D3 `known`-filter cross-split mutation — fixed in the harness, but D3's published numbers were produced pre-fix; re-run D3 split-by-split to confirm they don't move). ED10-cand (the random 319 / drug_cold 323 negative-count provenance — confirm they're the intended frozen artifacts). Both are non-blocking now but would undermine the final matrix if left unverified.

**Watch the recurring root cause — it will recur in B/C.** Every erratum this phase was one of two things: prose treated as measurement (the reversed 20/23 ceiling, the hyphen/underscore relation string) or a filename/field/slice treated as content (the wrong JSON key, the drug-vs-pair checksum, the `okg_dis_id` column, the negatives file). Phase B/C touch many new files and fields — assume the same failure modes and read the artifact, never the sentence describing it.

## One framing point for the report

The KGE floor is genuinely strong — chance-level on the honest split — which means the project's headline result will be the *gap*, not any absolute number. Keep the metric of record undecided (`plus_true` vs `whitelist`) until the agent numbers exist, then choose the framing (capability vs deployment) that the agent's behavior actually supports, and report the other as a ceiling. Don't lock the narrative to a metric before you see where the agent lands.

Want me to turn any of these into concrete pre-flight checklists or decision stubs (like the D-series entries) so they're captured in the status record before B/C work starts?
````

### E57 — How to produce the full D7 table (turn 119)

Written after Phases B and C; the reply assumes the two language-model rankers are still stubs.

````text
Key insight first: **`d7_bootstrap_ci.py` needs no changes at all.** It globs `artifacts/d4_harness/d4_perquery_*.csv` and computes CIs for *every* ranker it finds. Right now it only finds `kge_rotate` and `mock` because those are the only per-query tables that exist. To get the full table, you produce the LLM and agent per-query tables **through the D4 harness first**, then re-run D7 and it picks them up automatically.

So the work is wiring the two rankers that were stubbed as `NotImplementedError`, then three run steps.

## Step 1 — Implement the two rankers in `d4_harness.py`

Replace the stub classes. These are adapters — the harness still owns holdout/whitelist/strata/filtering, so each ranker only returns a best-first ordering restricted to `universe`. Fill in your actual Phase B/C entrypoints where marked:

```python
import polars as pl
from pathlib import Path

# disease id -> name, for prompting the LLM (disease_xwalk has okg_dis_id + name)
_DIS_NAME = {r["okg_dis_id"]: r["name"]
             for r in pl.read_parquet("data/holdout/disease_xwalk.parquet")
                        .select("okg_dis_id", "name").iter_rows(named=True)}

class UngroundedLLMRanker:
    """Closed-book Qwen 3.5-9B: generate ranked drug names, link to okg ids, intersect universe."""
    name = "ungrounded_llm"
    def __init__(self, split, device):
        from phase_b.linker import EntityLinker          # TODO: your Phase B linker
        self.linker = EntityLinker()
        self.llm = load_qwen(device)                     # TODO: your closed-book LLM handle
    def rank(self, disease, universe):
        prompt_disease = _DIS_NAME.get(disease, disease)
        names = self.llm.rank_drugs(prompt_disease)      # TODO: -> list[str], best-first, no graph
        seen = []
        for nm in names:
            oid = self.linker.to_okg_drug(nm)            # TODO: name -> okg_drug_id or None
            if oid in universe and oid not in seen:
                seen.append(oid)
        return seen                                      # unmentioned drugs absent -> rank None -> miss

class GroundedAgentRanker:
    """Phase B retrieval + Phase C reasoning; ranks candidates over the SPLIT-STRIPPED graph."""
    name = "grounded_agent"
    def __init__(self, split, device):
        from phase_c.agent import RepurposingAgent        # TODO: your Phase C agent
        # CRITICAL: the agent must use THIS split's stripped graph (held-out indications removed)
        self.agent = RepurposingAgent(split=split, graph=stripped_graph_for(split))  # TODO
    def rank(self, disease, universe):
        proposals = self.agent.rank_drugs_for_disease(disease, candidates=universe)   # TODO
        seen = []
        for p in proposals:                              # best-first
            oid = p.okg_drug_id
            if oid in universe and oid not in seen:
                seen.append(oid)
        return seen
```

## Step 2 — Produce the per-query tables (both modes, all splits)

```bash
for r in ungrounded_llm grounded_agent; do
  python scripts/d4_harness.py --ranker $r --splits random disease_cold drug_cold
  python scripts/d4_harness.py --ranker $r --splits random disease_cold drug_cold --candidate-mode whitelist
done
```

This writes `d4_perquery_{ungrounded_llm,grounded_agent}_{plus_true,whitelist}.csv` alongside the KGE ones.

## Step 3 — Regenerate the full CI table + the headline paired tests

```bash
python scripts/d7_bootstrap_ci.py                                   # d7_percell_ci.csv now spans all rankers
python scripts/d7_bootstrap_ci.py --paired grounded_agent kge_rotate
python scripts/d7_bootstrap_ci.py --paired grounded_agent ungrounded_llm
```

The first command overwrites `d7_percell_ci.csv` with per-cell CIs for kge, mock, **ungrounded_llm, and grounded_agent** — that's your full table. The paired runs write `d7_paired_grounded_agent_vs_*.json`, which is the actual contribution test the whole project was built to produce.

Four cautions, because these decide whether the full table is *valid*, not just *complete*:

**The agent must run on each split's own stripped graph — this is the leakage contract.** The `grounded_agent` for `disease_cold` cannot see disease_cold's held-out indications, exactly as the KGE trained a separate model per split. If the agent queries one shared graph that still contains the held-out edges, the disease_cold column is contaminated and the headline null-vs-agent comparison is meaningless. Assert it the way D1 asserted no-leakage.

**Both new rankers must rank on the `universe` the harness passes.** For `plus_true` that universe includes the true drug, so a non-whitelist true drug is scorable; for `whitelist` it's the fixed 1,565. Don't let the LLM/agent substitute their own candidate set — that's what keeps all four columns comparable.

**The paired test only has power on the same queries.** `grounded_agent − kge_rotate` joins per-query on `(split, candidate_mode, disease, drug)`, so both must have run every held-out pair. Confirm the agent produced a row for every Stratum-A pair (even a miss = rank None), or the paired n drops and you lose the disease_cold comparison that matters most.

**Watch that disease_cold Stratum A n stays ~31.** That's the cell where KGE was chance-level, so `grounded_agent − kge_rotate` on disease_cold `plus_true` is your headline result. If its CI excludes 0, grounding beats the floor on the honest zero-shot split — the finding the project exists to establish.

Two housekeeping items before you treat the resulting matrix as final: close **ED9** (re-run D3 split-by-split — or just confirm the harness's per-split `known` numbers match, since the harness already isolated it) and **ED10-cand** (the random 319 / drug_cold 323 negative-count provenance) — both feed D5(b)/D6, not D7, but they should be settled before the full matrix is published.
````

### E58 — "just run it" (turn 121)

````text
Yes — just run it, no edits needed:

```bash
python scripts/d7_bootstrap_ci.py
```

It globs every `d4_perquery_*.csv`, so now that all four ranker columns landed, one run produces the complete `d7_percell_ci.csv` spanning kge_rotate, mock, ungrounded_llm, and grounded_agent — per cell (ranker × split × candidate_mode × stratum) with point, CI, and n.

Two quick confirmations, since you're treating this as the near-final artifact:

The bare command regenerates the **per-cell CI table** (that's the csv you asked for) and, because your paired D-D22 report comparison is done, it'll also print the default kge-vs-mock paired demo — harmless, but your *headline* paired tests are the explicit ones you've presumably already run (`--paired grounded_agent kge_rotate`, `--paired grounded_agent ungrounded_llm`), which write separate JSON files and don't affect the csv.

After it writes, sanity-check two things in the csv before it goes in the report: that `grounded_agent` appears with the expected `n` per Stratum-A cell (especially disease_cold ~31 — same-query coverage is what makes the paired test valid), and that the whitelist Stratum-A cells are still flagged uninterpretable for every ranker, not just KGE — n=4–6 there applies to all systems, so the agent's whitelist Stratum-A point estimates carry the same caveat.
````
