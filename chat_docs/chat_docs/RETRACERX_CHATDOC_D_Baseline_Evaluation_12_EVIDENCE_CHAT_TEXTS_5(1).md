# ReTraceRx — Conversation record: Phase D (KGE baseline and evaluation) — Part 12 of 12: evidence — chat texts 5 of 5

Word-for-word material for the Phase D conversation record (Parts 1–5, prefix `RETRACERX_CHATDOC_D_Baseline_Evaluation_`).
Nothing here is new analysis, and everything is reproduced as the chat left it.

## Appendix E — Texts that exist only as chat messages (continued: E59–E64, turns 125–135)

The conventions are set out at the head of Part 8: a line in square brackets marks a tool
call, a written file or a script that is left out.

### E59 — The D3 re-run and the full D7 table read (turn 125)

The D7 table the reply reads is not in the transcript.

````text
Two important things from these outputs — one reassuring, one that changes your headline.

**ED9 is closed clean.** The D3 re-run matches the prior D3 numbers to the digit across all splits and both modes (A n=38/31/24, Hits@10 0.0526/0.0/0.0417, all ceilings and checksums identical). So the `known`-filter cross-split mutation had zero measurable effect — mark ED9 RESOLVED, no restatement of any D3/D4 number needed.

**But the D7 full table says the agent did NOT beat the KGE floor — this is the finding, and it's not the one the project was hoping for.** Look at Stratum A `plus_true` MRR, agent vs kge:

| split | grounded_agent | kge_rotate | ungrounded_llm | graph_rag |
|---|---|---|---|---|
| random | 0.0285 [0.002, 0.081] | 0.0282 [0.005, 0.063] | 0.0287 [0.002, 0.082] | 0.011 |
| drug_cold | 0.0051 [0.002, 0.009] | **0.0111** [0.003, 0.022] | 0.0082 | 0.0052 |
| disease_cold | 0.0018 [0.001, 0.003] | 0.0036 [0.002, 0.006] | 0.0020 | 0.0019 |

On the headline zero-shot split, the grounded agent (0.0018) is **at or below** the KGE floor (0.0036) and essentially identical to the ungrounded LLM (0.0020) and graph_rag (0.0019) — all four are pinned near zero with massively overlapping CIs. On drug_cold the agent is actually *lower* than KGE. On random they're indistinguishable. Nowhere does grounded_agent clear the baseline on Stratum A.

Before you write that conclusion, **the paired tests are what adjudicate it — and the run only printed kge−mock, not the agent comparisons.** Per-cell CI overlap is a weak test (it ignores the pairing that gives power). You need the explicit paired runs:

```bash
python scripts/d7_bootstrap_ci.py --paired grounded_agent kge_rotate
python scripts/d7_bootstrap_ci.py --paired grounded_agent ungrounded_llm
```

Those write the per-query ΔRR CIs on the same pairs. My strong expectation from the point estimates: `grounded_agent − kge_rotate` on disease_cold will have a CI including 0 (no improvement), and possibly a *negative* delta on drug_cold. If so, the honest result is: **grounding did not beat the structural baseline on novel prediction, and adding the graph over the bare LLM changed nothing** (grounded_agent ≈ ungrounded_llm ≈ graph_rag everywhere).

A few things to check before locking that in, because a null this clean sometimes hides a wiring issue rather than a true result:

- **Did the agent actually run per-split-stripped graphs?** If grounded_agent and ungrounded_llm are near-identical on *every* cell, one possibility is the true finding (grounding adds nothing at n=24–38); another is that the agent's retrieval returned little and it fell back on LLM priors. D8's retrieval-miss bucket answers this directly — check whether the agent's misses are retrieval misses (target never surfaced) or ranking misses (surfaced, ranked low). If disease_cold is mostly retrieval misses, the story is "retrieval couldn't reach these," not "reasoning failed."
- **The `random / whitelist` cells are still n=6 and uninterpretable** for every system (agent 0.1688, kge 0.1472, llm 0.169) — don't let anyone read the agent's 0.169 as a win; the CI is [0.001, 0.502].
- **Don't lean on Hits@10 anywhere on Stratum A** — it's 0 in almost every cell; MRR and the paired ΔRR are the only things with resolution at these n.

So the current status: D7 full per-cell table generated, ED9 closed. The recovery result is pointing at a null (grounding ≈ baseline ≈ ungrounded on novel prediction), but that's not final until the paired ΔRR CIs and the D8 retrieval-vs-reasoning breakdown are in — and it's worth checking whether recovery is even the right lens, since the agent's real value proposition (D5c faithfulness/abstention, D6) may be where it separates, not raw ranking. Want me to lay out how to read D6 + the paired tests together so the writeup frames a recovery-null-but-faithfulness-win correctly, if that's where it lands?
````

### E60 — The paired test read: agent against KGE (turn 127)

The output the reply reads (turn 126) is not in the transcript.

````text
The paired test settles the recovery question, and it's a clean null — with one trap you must not fall into.

**On every interpretable cell, grounded_agent does not beat kge_rotate on recovery.** The `plus_true` deltas (the meaningful ones):
- random: ΔRR +0.0003, CI [−0.029, 0.036] — null
- drug_cold: ΔRR −0.006, CI [−0.019, 0.004] — null (point estimate *negative*)
- disease_cold: ΔRR −0.0018, CI [−0.005, 0.0004] — null (point estimate *negative*, CI barely includes 0)

So on Stratum A recovery, grounding provides **no lift over the structural baseline**, and the point estimates actually lean slightly negative. That's the honest headline for the recovery axis.

**Now the trap: the one "SIGNIFICANT" line is an artifact — do not report it.** `disease_cold whitelist ΔRR −0.0094, CI [−0.0264, −0.0002]` is on **n=4**, and it excludes 0 only at the very edge (upper bound −0.0002). You already have a standing decision (D-D21/C-D8) that whitelist Stratum-A cells at n=4–6 are uninterpretable. A four-pair "significant" result — and one saying the agent is *worse*, at that — is exactly the kind of noise that decision exists to suppress. It's also directionally consistent with the nulls (agent ≤ kge), so it adds nothing except a false air of significance. Log it explicitly as suppressed-by-n, not as a finding.

**The deeper result, from the per-cell table: grounding the LLM changed essentially nothing.** grounded_agent ≈ ungrounded_llm ≈ graph_rag across every Stratum-A cell (disease_cold 0.0018 / 0.0020 / 0.0019; drug_cold 0.0051 / 0.0082 / 0.0052; random 0.0285 / 0.0287 / 0.011). The graph retrieval and the agent scaffolding did not move recovery over a closed-book LLM. That's a strong, publishable negative result *about recovery* — but it makes the next point critical.

**Recovery is now demonstrably the wrong axis to judge the agent on — pivot the headline to D5(c)/D6.** Four systems all pinned near zero on Stratum A recovery means recovery lacks the resolution to separate them (n=24–38, near-total misses). The project's actual thesis — grounding buys *faithfulness*, not raw hit-rate — lives in the columns you've already computed: D5(c) hallucination and D6's faithfulness/abstention. The likely true story is "recovery is a wash across all systems, but the grounded agent hallucinates far less and abstains correctly, which is the point of grounding." Go read those now:

- **D6 faithfulness/abstention** — does grounded_agent hallucinate less than ungrounded_llm, and does it abstain on the unreachable/no-evidence cases instead of confabulating? That contrast, if it holds, is your result.
- **D8 retrieval-miss vs reasoning-miss for the agent** — this diagnoses *why* recovery is null. If disease_cold misses are overwhelmingly retrieval misses (target never surfaced), the story is "the evidence to predict these simply isn't reachable in the graph," which reframes the recovery null as a data-ceiling finding, not an agent failure. If they're reasoning misses (surfaced, ranked low), that's a scorer problem. These lead to very different writeups.

So the status: recovery axis is a confirmed null across all four systems (paired CIs all include 0 on interpretable cells; the lone n=4 "significant" is a suppressed artifact). ED9 closed. The report should not be framed as "does the agent beat the baseline at recovery" — it doesn't, nobody does — but as "recovery is a wash at this evaluable scale; the separation, if any, is in faithfulness/abstention (D5c/D6) and the recovery null itself is explained by the retrieval-miss breakdown (D8)."

Want me to lay out exactly how to read D5(c) + D6 + the D8 agent retrieval/reasoning split together into a coherent "recovery-null, faithfulness-win (or not)" framing before you write it up? That's the decision that determines whether this phase reports a positive contribution or a clean double-null.
````

### E61 — The paired test read: agent against the ungrounded language model (turn 129)

The output the reply reads (turn 128) is not in the transcript.

````text
Read these deltas carefully, because "SIGNIFICANT" here means the opposite of good — and the magnitudes tell you it's mostly not even real.

**Every paired delta is negative: grounding makes recovery the same or slightly *worse* than the bare LLM.** grounded_agent − ungrounded_llm is negative in all six cells. So not only did grounding fail to help recovery (the kge comparison), it didn't help over a closed-book LLM either — the graph retrieval and agent scaffold add nothing to ranking and, at the margin, cost a hair.

**But look at the magnitudes — these "significant" results are significant-but-null in practice.** Four of the six deltas are −0.0001 to −0.0006. A ΔRR of −0.0001 means the agent's mean reciprocal rank is lower by one ten-thousandth — i.e., the two systems are producing nearly identical orderings and the bootstrap is detecting a microscopic, consistent tie-break difference. The CIs exclude 0 only because the difference, though vanishingly small, is *extremely consistent* across resamples (tight variance, not large effect). This is the classic **statistical-significance-without-practical-significance** trap, and it's the mirror image of the D-D21 small-n trap: there, tiny n made noise look null; here, a near-deterministic tiny difference makes a null look significant.

The one delta with any magnitude is drug_cold plus_true: −0.0032 [−0.0088, −0.0003], n=24. That's the only cell where grounding measurably (slightly) *hurt* recovery, and even it is tiny and on the second-tier split.

**Why are the two systems almost identical? That's the real finding, and D8 must confirm it.** grounded_agent ≈ ungrounded_llm to four decimal places on most cells strongly suggests **the agent is falling back on LLM priors — the graph evidence rarely changed its ranking.** Either retrieval surfaced little for these graph-independent Stratum-A pairs (plausible — they're graph-*independent* by definition, so the stripped graph may hold no path to them), or the reasoner ignored what was retrieved. The D8 agent retrieval-miss vs reasoning-miss breakdown answers which, and it's now the most important number you haven't looked at:

- If disease_cold Stratum-A misses are overwhelmingly **retrieval misses** → the honest story is "these novel indications have no supporting evidence in the graph, so grounding *cannot* help by construction; the agent correctly defaults to the LLM." That reframes the whole recovery null as a **data-ceiling result**, not an agent failure — and it's consistent with graph-independent pairs being exactly the ones the graph can't reach.
- If they're **reasoning misses** (evidence surfaced, agent ranked low) → grounding had a chance and the reasoner wasted it.

I'd bet heavily on the former given these are Stratum A (graph-independent) — which would mean the recovery axis was structurally incapable of showing a grounding benefit on the honest split, and you should say so plainly.

**So the recovery verdict is now complete and unambiguous:** across kge, ungrounded_llm, graph_rag, and grounded_agent, recovery on novel (Stratum A) pairs is a **flat null** — no system beats another by any practically meaningful margin, and grounding is at best neutral, at worst trivially negative. Do not report the −0.0001 "significant" cells as an agent deficiency; report them as "systems statistically indistinguishable in practice; the tiny consistent negative deltas reflect near-identical orderings, not a grounding penalty." The drug_cold −0.0032 is the only one worth a footnote.

This makes the pivot mandatory, not optional: **the recovery experiment has answered its question (grounding ≠ better ranking at this evaluable scale), and the project's contribution — if it exists — is entirely in D5(c) faithfulness/hallucination and D6 abstention.** That's where a grounded system is *supposed* to win: not ranking the right drug higher, but refusing to fabricate one and citing real evidence when it does answer. You've computed those columns. Go read them next — specifically:

- grounded_agent hallucination rate vs ungrounded_llm (D5c): if the agent hallucinates materially less, *that's* your result, and it's independent of the recovery null.
- abstention correctness on the unreachable/no-evidence cases (D6): does the agent correctly say "no supported answer" where the LLM confabulates?

If those show separation, the paper writes itself as "grounding doesn't improve recovery at this scale — recovery is ceiling-limited for novel pairs — but it substantially improves faithfulness and appropriate abstention, which is the actual safety-relevant contribution for clinical repurposing." If they *don't* separate either, then it's an honest full double-null and the contribution is the rigorous evaluation methodology itself (the circularity stratification, the reachability ceilings, the leak-controlled holdout) that exposed why this class of claim is usually overstated.

Want me to lay out the exact D5(c)/D6/D8 reads — which cells, which comparisons, what thresholds — to determine which of those two writeups you're in?
````

### E62 — What to read on the faithfulness side (turn 131)

````text
Understood — the recovery null isn't news, it was already established in Phase C, and D5(c)/D6/D7/D8 are all done. So there's nothing left to run; the question is how to read the faithfulness/abstention side, which is where the actual contribution lives.

I don't have those outputs in front of me — you've run D5(c) and D6 but haven't pasted them. So rather than guess, here's the specific set of numbers to pull and exactly how to judge whether you're writing a "faithfulness-win" paper or an "honest double-null + methodology" paper:

**From D5(c) — the hallucination contrast.** The single comparison that matters: grounded_agent hallucination rate vs ungrounded_llm, on the same held-out queries. This is where grounding is *supposed* to pay off, and it's independent of the recovery null. Read it paired if you can (same-query, like D7) so it has power the recovery axis lacked. A large, CI-separated drop in hallucination is your headline; graph_rag sitting between the two tells you how much comes from retrieval vs the full agent.

**From D6 — abstention correctness.** Does the agent correctly abstain on the unreachable / no-evidence cases (Stratum C, and the disease_cold pairs where retrieval found nothing) instead of confabulating a drug? The KGE can't abstain and the ungrounded LLM won't — so this is a capability only the grounded system has. High correct-abstention on exactly the cases where recovery is structurally impossible is a coherent, defensible contribution.

**From D8 — the reason recovery was null.** The agent's retrieval-miss vs reasoning-miss split on disease_cold Stratum A. If misses are overwhelmingly retrieval misses, that *converts* the recovery null from a failure into a data-ceiling finding — "graph-independent pairs have no supporting evidence by construction, so grounding cannot lift them, and the agent correctly falls back rather than fabricating." That single number reframes the whole story.

The logic that ties them together: recovery is a confirmed flat null across all systems and is ceiling-limited on novel pairs (D8 tells you if that's retrieval-driven). If D5(c)+D6 show the agent hallucinates less and abstains correctly with CI separation, the paper is "grounding doesn't improve ranking at this evaluable scale — that axis is ceiling-bound — but it substantially improves faithfulness and appropriate abstention, the safety-relevant contribution for clinical repurposing." If D5(c)+D6 are *also* flat, it's an honest double-null and the contribution is the evaluation methodology that exposed why grounding claims are usually overstated — the circularity stratification, reachability ceilings, and leak-controlled holdout.

Paste the D5(c) and D6 outputs and I'll tell you which of those two you're in, and flag any significant-but-tiny traps like the ones in the D7 paired deltas. One caution to carry in: apply the same n=4–6 whitelist suppression and the same practical-vs-statistical significance check to the faithfulness cells — a hallucination delta on four pairs is as uninterpretable there as it was for recovery.
````

### E63 — Is ED10-cand critical; the check script (turn 133)

````text
Short answer: **conditionally.** It does *not* affect your recovery result (that's a null and doesn't touch negatives) and it does *not* change the KGE discrimination conclusion (AUROC came back ≈ chance with CIs spanning 0.5 — a plausible count error can't flip "chance" into "signal"). So it's not blocking the recovery narrative.

It **becomes critical if the negatives feed your reported contribution** — i.e., D5(b) discrimination and any D6 abstention metric that uses the negative set as ground truth. If your headline is faithfulness/abstention, a label-integrity problem in the negatives (a positive leaking in, non-collapsed disease ids, wrong keying) would bias the exact number you're publishing. So: verify before the faithfulness/discrimination numbers go in the report; ignore for the recovery story.

The two checks that actually matter are **positive/negative overlap** (label leakage) and **collapse-consistency** (canonical disease ids); provenance/count is secondary. Here's the script:

[tool call: bash — writes /mnt/user-data/outputs/check_holdout_negatives.py with `cat > check_holdout_negatives.py << 'PYEOF'` and syntax-checks it with `ast.parse`; the script is not reproduced]

```bash
python scripts/check_holdout_negatives.py --splits random disease_cold drug_cold
```

How to read the verdict:

The script **exits 1 and refuses** if any of the three critical checks fail — leakage (a negative pair that's also a positive), collapse-inconsistency (non-canonical disease ids), or bad keying. Those are the ones that would actually corrupt a discrimination or abstention number. Counts and provenance are printed for the record but don't fail the run, because a count that differs from an undocumented expectation isn't wrong, just unconfirmed.

What each result means for your decision:

- **All pass** → the negatives are integrity-clean; the random 319 / drug_cold 323 counts are simply the true per-split sizes (disease_cold's 208 will confirm against the frozen value), and you can publish D5(b)/D6-abstention as-is. ED10-cand closes.
- **Leakage > 0** → critical and rare, but if it fires, some "negatives" are actually held-out positives, which would have *deflated* your discrimination and inflated apparent abstention errors — fix before any faithfulness claim.
- **Collapse changed > 0** → the negatives carry non-chosen alternate disease ids, so a fraction were silently dropped at scoring time (wrong denominator). Re-key them through the A6 collapse, same as D1 did.

Two caveats on the script itself: the provenance check is best-effort — it depends on `repodb_resolved.parquet` having okg id columns and a `resolved_class`, and it guesses the failed-class labels by keyword, so treat a partial provenance match as "investigate," not "fail." And it only knows one frozen count (disease_cold=208) since that's the only one the bundle listing documented; the other two are reported for you to reconcile against A5/A7 provenance manually if you want belt-and-suspenders.

Given where your project actually landed — recovery is a null, and the contribution (if any) is faithfulness/abstention — I'd run this before finalizing D5(b)/D6, because those are now the load-bearing numbers. If it comes back clean, ED10-cand is closed and you can state the negative set is verified in the record.
````

### E64 — The negatives check read: ED10-cand declared closed (turn 135)

The last turn of the chat.

````text
Clean across the board — **ED10-cand is closed, fully resolved, not just "deferred-checked."** Every dimension that could have corrupted a discrimination or abstention number passed:

- **Leakage: 0** on all three splits — no negative is secretly a positive, so D5(b)/D6 labels are trustworthy.
- **Collapse-consistent: 0 rewritten** — every disease id is already canonical, so nothing was silently dropped at scoring time; the AUROC denominators (319/208/323) are the true counts.
- **Keying + nulls: clean** — all keyed `(okg_drug_id, okg_disease_id)`, zero nulls.
- **Provenance: 100%** — all 883 negatives (319+208+323) trace to repoDB's `negative` resolved_class. That confirms these are the intended A5-derived failed-trial negatives, not some ad-hoc set. The random/drug_cold counts (319/323) were never wrong — just previously unconfirmed; now they're provenance-verified.

Two useful facts this surfaced for the record. The single failed class is literally named `negative` (1,763 pairs total in repodb_resolved), and your per-split holdout negatives are subsets of it — so the "2,212 gold_negatives vs 1,425 vs 1,763" numbers you've bumped into are all different filtering stages of the same underlying set; worth a one-line note in the record reconciling them so nobody re-litigates it later. And the pos:neg ratios (2.3 / 3.8 / 2.8 : 1) confirm the positive-heavy imbalance behind D-D19 — so keep reporting AUPRC against prevalence, as decided.

For the status record: mark **ED10-cand RESOLVED** (was OPEN — deferred verify), citing this run — negatives integrity-clean, provenance-confirmed against repodb_resolved `negative` class, disease_cold matching the frozen 208. That clears the last of the two verification debts (ED9 closed by the D3 re-run, ED10 closed here), so every negatives-dependent metric — D5(b) discrimination and D6 abstention — now rests on a verified negative set.

With both errata closed, the recovery null confirmed and pre-established in Phase C, and the faithfulness/abstention columns (D5c/D6) being where the real contribution sits, the only thing left before the writeup is reading those faithfulness numbers with the same rigor — n-suppression on whitelist cells, and the practical-vs-statistical-significance check that caught the −0.0001 traps in the paired recovery deltas. Paste D5(c)/D6 when you want that read.
````
