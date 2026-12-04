# ReTraceRx — Conversation record: Phase C (grounded agent and faithfulness) — Part 14 of 15: evidence — texts that exist only as chat messages, turns 183–201

Word-for-word material for the Phase C conversation record (Parts 1 to 5). Nothing here is new
analysis, and everything is reproduced as the chat left it.

## Appendix E — Texts that exist only as chat messages (continued)

How these texts are reproduced is set out at the head of Part 9.
E1–E25 are in Part 9; E26–E40 are in Part 10; E41–E54 are in Part 11; E55–E70 are in Part 12; E71–E89 are in Part 13; E90–E101 are here; E102–E107 are in Part 15.

### E90 — Scope of the four evaluation fixes; two questions (turn 183)

Whole.

```text
Good call to close these before moving on — they're the eval‑hygiene fixes, and doing them now means every subsequent run is on the corrected instruments. Here's the scope of each, in dependency order (do them top‑to‑bottom; later ones depend on earlier).

**1. `c5_rankers.py` — add the graph‑RAG (B4‑only) ranker + rank‑derived pseudo‑score.**
- New `GraphRAGRanker` class: `rank(disease, universe)` returns B4's ranked order (from `b4_rank.rank_candidates`, no reasoner) covered over the universe with the sorted tail — same `_cover` discipline. This is the baseline that isolates "does the LLM re‑ranking add anything over B4's order."
- Pseudo‑score convention: since neither agent nor ungrounded has a calibrated triple score, define one function (e.g. `1/rank`) applied **identically** to agent, ungrounded, *and* graph‑RAG for any AUROC/D5b use. Put it here so all non‑KGE rankers share it.
- Constructor stays `(split, device)` to match the harness.

**2. `c5_run.py` — register the new ranker.**
- One line: `H.RANKERS["graph_rag"] = GraphRAGRanker`. That's it — `main()`'s `choices` picks it up.

**3. `c3_verify.py` — decide the third verifier check.**
- Either enable `edge_exists_undirected` (Neo4j `-[r]-` re‑check) as a real third gate in `verify_citations`, or add a documented waiver explaining that contract‑membership + `compute_path_id` re‑derivation subsumes it (paths are graph‑derived by construction, so a re‑derivable contract path *is* a real edge). The synth's "read the artifact, don't trust the sentence" argues for enabling it, at least as an assertion you run once over a sample. Small change either way; the decision is the substance.

**4. `c3_faithfulness_eval.py` — the big one: stop being a parallel eval path.**
- Remove its independent recovery computation entirely; recovery comes from the harness per‑query CSVs now (you just validated those work).
- Compute hallucination over the **full frozen holdout** on the **same pairs** the harness scores — not `--n-diseases 10` sampling (which also breaks D‑D22 pairing).
- Default to disease_cold as the lead split.
- Add the `n_unsupported` vs `n_citation_failure` split (the two‑liner) so C8's calibration signal is separable from C3's verifier‑catch signal.

One sequencing note: fixing #4 well depends on deciding *where* faithfulness reads its pairs from. Cleanest is to have it iterate the **same holdout positives the harness iterates** (so hallucination and recovery are on identical pairs), rather than re‑deriving a disease list. That keeps it inside the D‑D16 discipline (no parallel holdout) even though it computes a non‑harness metric.

Two small clarifications before I write them, since they change the code:

1. **Third verifier check (#3):** enable the Neo4j `-[r]-` re‑check as a hard third gate, or keep it as an optional/sampled assertion with a documented waiver? (Hard gate = slower, one Neo4j round‑trip per cited path; sampled = cheap, catches systematic breakage.)

2. **Faithfulness output (#4):** should `c3_faithfulness_eval.py` still run the ungrounded baselines for the hallucination gap (grounded 0.28 vs 1.0), or become grounded‑only now that the ungrounded *recovery* comes from the harness? I'd keep the grounded‑vs‑ungrounded hallucination gap here (it's the C3 headline and the harness doesn't compute hallucination), just over the full holdout instead of a sample.

Tell me those two, and I'll provide the four files as drop‑ins.
```

### E91 — The four fixes: opening (turn 185)

The opening line of the reply.

```text
All four fixes. Decisions applied: third verifier check = **sampled assertion run every eval** (high rate), and the eval **keeps the grounded‑vs‑ungrounded hallucination gap over the full holdout**. Dependency order: rankers → run → verify → eval.
```

### E92 — The four fixes: what changed, and the run order (turn 185)

The text of the reply after its tool calls.

````text
All four fixes applied and compiling. Summary of what changed:

**1. `c5_rankers.py`** — added `GraphRAGRanker` (`name="graph_rag"`): ranks the retrieved pool in B4 composite‑score order with no reasoner, so agent‑vs‑graph_rag isolates the LLM's re‑ranking value‑add on the identical pool. Plus `pseudo_scores()` — the one `1/rank` convention for AUROC/D5b, applied identically to all non‑KGE systems (computable straight from the harness `rank` column).

**2. `c5_run.py`** — registers `graph_rag` into `H.RANKERS`. Now runnable: `python scripts/c5_run.py --ranker graph_rag --splits disease_cold --candidate-mode plus_true`.

**3. `c3_verify.py`** — added `sampled_graph_assert()`: samples a fraction (default 25%) of retrieved paths and asserts each edge exists in Neo4j under undirected `-[r]-` matching. Run every eval, raises on mismatch — the sampled‑often third check you specified.

**4. `c3_faithfulness_eval.py`** — rewritten:
- **No recovery** (that's the harness's job now — parallel path removed).
- **Full holdout** by default (no `--n-diseases` sampling; `--limit` exists only for smoke).
- **Keeps the grounded‑vs‑ungrounded hallucination gap**, over the full holdout, with a bootstrap CI over diseases.
- **Splits the unfaithful rate** into `n_unsupported` (C8 calibration) vs `n_citation_failure` (C3 verifier‑catch).
- **Runs the sampled graph‑integrity spot‑check** at the start (fail‑fast).
- **Leads with disease_cold.**

Run order to validate:
```bash
export REASONER_BACKEND=vllm
# smoke the new eval first:
python scripts/c3_faithfulness_eval.py --split disease_cold --limit 8
# then the graph-RAG baseline through the harness:
python scripts/c5_run.py --ranker graph_rag --splits random disease_cold --candidate-mode plus_true
# and the agent-vs-B4 within-pool comparison you now have:
python scripts/c5_paired_delta.py \
  artifacts/d4_harness/d4_perquery_grounded_agent_plus_true.csv \
  artifacts/d4_harness/d4_perquery_graph_rag_plus_true.csv \
  --stratum A_independent --split disease_cold --label-a agent --label-b graphrag
```

That last comparison is the newly‑enabled, *fair* one: agent vs graph_rag share the exact same retrieved pool and tail behavior, so the delta is purely "does LLM reasoning re‑order better than B4's score" — no universe‑size artifact, unlike agent‑vs‑KGE.

Two things to confirm on first run:
- **The graph spot‑check** — if `sampled_graph_assert` raises, it's caught a real path‑vs‑graph mismatch (cache/denormalization), which is exactly the failure mode the synth warned about; investigate before trusting any faithfulness number. If it prints "N sampled paths verified," the verifier's graph grounding is confirmed.
- **The unsupported vs citation‑failure split** — expect `citation_failure ≈ 0` under guided decoding (citations are enum‑constrained). If it's nonzero, that's a genuine verifier catch worth inspecting; if `unsupported` is substantial, that's the agent's calibration (declining to vouch) — the C8 signal, now cleanly separated.

That closes the four eval‑hygiene fixes. The instruments are now harness‑disciplined (no parallel path), full‑holdout, stratified, and self‑checking — ready for the C7/C8 work.
````

### E93 — Reading: the four fixes validated; retrieval is the ceiling (turn 187)

Whole.

```text
Both new instruments are behaving exactly as designed, and together they close the story cleanly. Three things worth reading carefully:

**The four fixes are validated by this run:**
- **Graph‑integrity spot‑check passed** — "44 sampled paths verified in‑graph (undirected) across 5 diseases." The verifier's citations correspond to real graph edges; no cache/denormalization drift. The sampled‑often third check is live and green.
- **`citation_failure = 0`** — under guided decoding the agent never cited a path that failed verification. So the entire unfaithful rate is `unsupported=13` (agent set `supported:false`) — i.e. it's **all calibration, zero hallucination‑by‑fabrication**. That's the ideal decomposition: the C3 verifier‑catch signal is clean‑zero, and what looks like "unfaithful" is actually the agent *correctly declining to vouch*. That distinction is now measured, not asserted — exactly why you added the split.
- **The gap holds over the full‑holdout instrument** — grounded 0.16 (CI [0.04, 0.34]) vs ungrounded 1.0, gap 0.84. Note this smoke's 0.16 differs from the earlier 0.28 because it's 8 different diseases; the CI is wide at n=8 (as expected), which is exactly why you run the full holdout for the report.

**The agent‑vs‑graph_rag paired delta is the genuinely new, important result.** MRR 0.0018 vs 0.0019, Δ ≈ 0, CI essentially [0,0], **zero discordance at every k**. This is the *fair* within‑pool comparison — same retrieved pool, same tail — so it isolates one question: does LLM reasoning re‑rank better than B4's composite score? Answer on disease_cold Stratum‑A: **no difference, because there's nothing in the pool to re‑rank correctly.** The true drugs aren't retrieved, so neither B4's score nor the LLM's reasoning can surface them. This *cleanly separates* the two possible failure modes:
- agent‑vs‑KGE (earlier): looked like KGE won — but that was the universe‑size/tail artifact.
- agent‑vs‑graph_rag (now): identical pool → dead‑even → confirms the ceiling is **retrieval**, not ranking and not the reasoner.

So you now have the airtight, triangulated conclusion:

> On novel (disease_cold Stratum‑A) repurposing, the grounded agent is statistically indistinguishable from both the KGE baseline *and* the graph‑RAG (B4‑only) baseline — all at chance — because the 2‑hop retriever doesn't contain the true drugs. Re‑ranking (LLM or B4) cannot help what retrieval never surfaced. Recovery is retrieval‑bound; the fix is 3‑hop (next iteration). Grounding's demonstrated payoff is faithfulness (hallucination 0.16 vs 1.0, and zero fabricated citations) and calibrated abstention (all unfaithful picks are honest `supported:false`, not hallucinations).

That's a strong, defensible portfolio result — and the agent‑vs‑graph_rag equivalence is what lets you say the reasoner isn't *hurting* either; it's faithful and calibrated without degrading rank.

Before the full report run, two notes:

- **Run the full holdout now that it's fast** (drop `--limit`): `python scripts/c3_faithfulness_eval.py --split disease_cold` and `--split random`. The n=8 CI [0.04, 0.34] is too wide to quote; the full holdout tightens it. That's the reportable faithfulness number.
- **`unsupported=13 of 80` is itself a C8 result** — the agent declines to vouch for ~16% of its picks. Worth carrying into C8 as the calibration baseline: does confidence track faithful support, and does it abstain entirely on zero‑candidate diseases (0 abstentions here, but the full holdout will include the zero‑candidate ones).

Net: the eval‑hygiene fixes are done and self‑validating, and the graph‑RAG baseline delivered the fair comparison that converts "KGE beats the agent" (artifact) into "agent ties graph‑RAG on the same pool, both ceiling‑bound" (true). Ready for the full‑holdout report runs and then C7/C8.
```

### E94 — Run order for the full-holdout report (turn 189)

Whole.

````text
Full‑holdout report run order. Prerequisites: Neo4j up, vLLM container up and healthy, both models loaded. Run each block top‑to‑bottom; blocks 1→3 depend on the CSVs from earlier blocks.

**Session preamble (once)**
```bash
export PATH="$HOME/.local/bin:$PATH"
source .venv-data/bin/activate && source scripts/okg_env.sh
source scripts/neo4j_env.sh
export PYTHONPATH="$PWD/scripts"
export REASONER_BACKEND=vllm
export REASONER_MODEL_REPO=Qwen/Qwen3.5-9B
python scripts/c5_run.py --ranker mock --splits random     # sanity: harness intact (chance floor)
```

**Block 1 — recovery/capability matrix** (one invocation per ranker×mode, all splits inside; cheap → expensive)
```bash
# baselines (fast: no reasoner)
python scripts/c5_run.py --ranker kge       --splits random disease_cold drug_cold --candidate-mode plus_true
python scripts/c5_run.py --ranker kge       --splits random disease_cold drug_cold --candidate-mode whitelist
python scripts/c5_run.py --ranker graph_rag --splits random disease_cold drug_cold --candidate-mode plus_true
python scripts/c5_run.py --ranker graph_rag --splits random disease_cold drug_cold --candidate-mode whitelist

# LLM systems (slow: reasoner; vLLM-batched)
python scripts/c5_run.py --ranker ungrounded_llm --splits random disease_cold drug_cold --candidate-mode plus_true
python scripts/c5_run.py --ranker ungrounded_llm --splits random disease_cold drug_cold --candidate-mode whitelist
python scripts/c5_run.py --ranker grounded_agent --splits random disease_cold drug_cold --candidate-mode plus_true
python scripts/c5_run.py --ranker grounded_agent --splits random disease_cold drug_cold --candidate-mode whitelist
```

**Block 2 — faithfulness, full holdout** (per split; plus_true)
```bash
python scripts/c3_faithfulness_eval.py --split disease_cold
python scripts/c3_faithfulness_eval.py --split random
python scripts/c3_faithfulness_eval.py --split drug_cold
```

**Block 3 — paired deltas** (the reportable comparisons; Stratum‑A, per split, plus_true)
```bash
for S in disease_cold random drug_cold; do
  for B in kge graph_rag ungrounded_llm; do
    python scripts/c5_paired_delta.py \
      artifacts/d4_harness/d4_perquery_grounded_agent_plus_true.csv \
      artifacts/d4_harness/d4_perquery_${B}_plus_true.csv \
      --stratum A_independent --split $S --label-a agent --label-b $B
  done
done
```

**Block 4 — determinism confirmation** (run once, cheap insurance the report is reproducible)
```bash
cp artifacts/d4_harness/d4_perquery_grounded_agent_plus_true.csv /tmp/g1.csv
python scripts/c5_run.py --ranker grounded_agent --splits disease_cold --candidate-mode plus_true
diff <(sort /tmp/g1.csv) <(sort artifacts/d4_harness/d4_perquery_grounded_agent_plus_true.csv) \
  && echo "DETERMINISTIC" || echo "DRIFT — re-serve vLLM with STRICT=1"
```
(Note: this run overwrites the plus_true CSV with disease_cold‑only — re‑run the Block 1 grounded_agent plus_true line afterward to restore all splits, or skip Block 4 if you've already seen determinism hold.)

Notes worth heeding:

- **Reasoning runs ~3× over the holdout** for the agent (plus_true harness, whitelist harness, faithfulness eval) — separate processes, so the `_AGENT` cache doesn't persist across them. With vLLM batching this is fine; just expect Block 1's two grounded lines + Block 2's disease_cold to each traverse the full disease set. If you want to trim, `whitelist` mode is secondary for the recovery story (plus_true is the capability number) — you can defer the grounded/ungrounded `whitelist` runs.
- **Run order matters for Block 3** — it reads the CSVs Block 1 wrote, so don't run Block 4 (which overwrites) before Block 3.
- **Also run Block 3 with `--stratum B_circular`** for the appendix (where any signal would show); and `--candidate-mode whitelist` variants if you ran them. Core report is Stratum‑A plus_true.
- **Outputs feeding D6/writeup**: per‑(ranker,split,mode) JSON summaries + per‑(ranker,mode) CSVs in `artifacts/d4_harness/`, faithfulness JSONs in `data/phaseC/`. Those are the D6 ablation‑matrix substrate and the D5(c) inputs.

Expectation to hold you steady when the numbers land: on disease_cold Stratum‑A all four rankers should be indistinguishable and near zero (retrieval ceiling), faithfulness gap ~0.8+ with citation‑failure ≈ 0, and abstention showing up on the zero‑candidate diseases the full holdout now includes. That's the honest, complete portfolio result — recovery ceiling‑bound, contribution in faithfulness/calibration.
````

### E95 — Writing the paired comparisons to files: two shell blocks (turn 191)

The text of the reply; a tool call that only echoes a preface is left out. The second block is what produced `data/phaseC/paired/paired_summary.csv`.

````text
Two options depending on what you want downstream.

**Option A — capture the full human‑readable reports (one file per comparison + a combined log):**
```bash
OUT=data/phaseC/paired; mkdir -p "$OUT"
: > "$OUT/paired_all.txt"
for S in disease_cold random drug_cold; do
  for B in kge graph_rag ungrounded_llm; do
    F="$OUT/paired_agent_vs_${B}_${S}.txt"
    python scripts/c5_paired_delta.py \
      artifacts/d4_harness/d4_perquery_grounded_agent_plus_true.csv \
      artifacts/d4_harness/d4_perquery_${B}_plus_true.csv \
      --stratum A_independent --split "$S" --label-a agent --label-b "$B" \
      | tee "$F" >> "$OUT/paired_all.txt"
    echo -e "\n========================================\n" >> "$OUT/paired_all.txt"
  done
done
echo "wrote per-comparison .txt + combined $OUT/paired_all.txt"
```

**Option B — parse the key numbers into one tidy CSV** (best for the D6 matrix / writeup table). This greps the script's own output lines, so no code change needed:
```bash
OUT=data/phaseC/paired; mkdir -p "$OUT"
CSV="$OUT/paired_summary.csv"
echo "split,baseline,n_pairs,agent_mrr,base_mrr,mrr_delta,ci_lo,ci_hi,ci_excludes_0,discordant_total" > "$CSV"
for S in disease_cold random drug_cold; do
  for B in kge graph_rag ungrounded_llm; do
    T=$(python scripts/c5_paired_delta.py \
      artifacts/d4_harness/d4_perquery_grounded_agent_plus_true.csv \
      artifacts/d4_harness/d4_perquery_${B}_plus_true.csv \
      --stratum A_independent --split "$S" --label-a agent --label-b "$B" 2>&1)
    NP=$(sed -n 's/^matched pairs: \([0-9]*\).*/\1/p' <<<"$T")
    AM=$(sed -n 's/.*agent MRR = \([0-9.]*\).*/\1/p' <<<"$T")
    BM=$(sed -n 's/.*MRR = [0-9.]*   '"$B"' MRR = \([0-9.]*\).*/\1/p' <<<"$T")
    read D LO HI <<<"$(sed -n 's/.*mean delta (A-B) = \([+-][0-9.]*\)   95% CI \[\([+-][0-9.]*\), \([+-][0-9.]*\)\].*/\1 \2 \3/p' <<<"$T")"
    EX=$(grep -q "EXCLUDES 0" <<<"$T" && echo yes || echo no)
    DISC=$(awk '/^ *[0-9]+ /{b+=$3;c+=$4} END{print b+c+0}' <<<"$T")
    echo "$S,$B,$NP,$AM,$BM,$D,$LO,$HI,$EX,$DISC" >> "$CSV"
  done
done
column -t -s, "$CSV"; echo "wrote $CSV"
```

Use **B** for the report table (it yields a `split,baseline,n_pairs,agent_mrr,base_mrr,mrr_delta,ci_lo,ci_hi,ci_excludes_0,discordant_total` row per comparison — directly the D6 substrate), and run **A** alongside if you want the full McNemar tables archived for the appendix.

Two caveats on B's parsing:
- The `base_mrr` regex keys off the label `$B` in the "agent MRR = … `$B` MRR = …" line — that's why passing `--label-b "$B"` matters (keep it). If you rename labels, update the sed.
- `discordant_total` sums the `A_only(b)+B_only(c)` columns across the k rows; `0` there is the "no signal → don't enlarge" flag, machine‑readable now. `ci_excludes_0=yes` with a **negative** `mrr_delta` is the case to inspect (agent worse) — but on Stratum‑A you expect `no`/near‑zero across the board.

If you'd rather have the JSON summaries (structured, no fragile grepping), the cleaner long‑term move is a `--json` flag on `c5_paired_delta.py` that dumps the metrics dict — say the word and I'll add it; for a one‑time report run, Option B is enough.
````

### E96 — Reading of the full-holdout results (turn 193)

Whole.

```text
This is a complete, coherent, reportable result set. Let me pull out what's solid, what's a parsing artifact, and the one number that's genuinely interesting.

**Faithfulness — the headline, now on the full holdout with tight CIs and consistent across all three splits:**
- grounded 0.247 [0.206, 0.289] (disease_cold) / 0.232 [0.204, 0.260] (random) / 0.256 [0.229, 0.284] (drug_cold) vs ungrounded 1.0 → **gap ≈ 0.74–0.77, remarkably stable across splits.**
- **`citation_failure = 0` on all three splits, thousands of picks.** This is the strong claim: *the grounded agent never once cited a path that failed verification.* 100% of its citations verify. That's the "a graph‑RAG system whose selling point is faithfulness must be able to say 100% of citations verify" bar from the Phase B synth — met exactly.
- The entire ~0.25 "unfaithful" rate is `unsupported` (314/634/843) — the agent declining to vouch, i.e. **calibration, not hallucination.** So the honest phrasing is: hallucination ≈ 0 (zero fabricated citations); the 0.25 is calibrated abstention‑at‑the‑pick‑level.
- **Graph‑integrity spot‑check passed every run** (44/43/47 sampled paths verified in‑graph) — the verifier's grounding holds across the full holdout.
- Abstention scales sensibly (3/17/21 diseases) — the zero‑candidate cases the full holdout now includes. That's your C8 raw material.

**Recovery — triangulated and unambiguous:** on Stratum‑A, agent ties graph_rag on all three splits (Δ ≈ 0, discordance 0–1, CI includes 0). Agent‑vs‑KGE also indistinguishable (CIs include 0). All at chance, retrieval‑bound. Confirmed.

**Two things in the table to handle before you quote them:**

1. **The `ungrounded_llm ci_excludes_0 = yes` rows are a parsing/degenerate artifact, not a finding.** Look: disease_cold agent 0.0018 vs ungrounded 0.0020, Δ=−0.0002, CI [−0.0003, −0.0001], discordant=0. A CI that excludes 0 with *zero discordant pairs* and a delta of 2e‑4 is not a real effect — it's the bootstrap collapsing onto a near‑constant tiny difference in deep‑tail reciprocal ranks (both systems miss everything; the "difference" is where in the alphabetical tail each buries the true drug). **Ignore these three `yes` flags** — with discordant_total=0 there is no hit either system lands, so "significant" here is meaningless. Worth noting in the log so nobody later reads "agent significantly differs from ungrounded on recovery."

2. **`random / graph_rag`: agent 0.0285 vs graph_rag 0.0110, Δ=+0.0175, CI [−0.0001, +0.0526].** This is the one genuinely interesting cell — the agent's reciprocal rank is ~2.6× graph_rag's on random Stratum‑A, and the CI *barely* includes 0 (lower bound −0.0001). That's a hint that **on the easier split, LLM re‑ranking may lift the true drug above B4's raw order within the shared pool** — exactly C's claimed value‑add ("re‑ranking within the retrieved pool"). It's not significant (CI grazes 0, discordant=1), but it's the only place any signal appears, and it's in the right direction. Don't overclaim it, but flag it: *"suggestive of within‑pool re‑ranking benefit on random (Δ MRR +0.018, CI [−0.0001, 0.053]); underpowered at n=38."* This is also the one cell where the parked TOP_K/retrieve‑k fix could plausibly convert a hint into a result — worth the improvement‑iter run there specifically.

**The reportable conclusion, fully supported:**
> Grounding delivers faithfulness (100% of citations verify — zero verifier‑catches across ~7,300 picks over three splits) and calibrated abstention (declines to vouch on ~25% of picks and abstains entirely on zero‑candidate diseases), a 0.74–0.77 hallucination gap vs an ungrounded LLM. On novel recovery it is statistically indistinguishable from KGE and from graph‑RAG on all splits — all at chance — because 2‑hop retrieval is the ceiling. The lone directional hint of within‑pool re‑ranking benefit (random, +0.018 MRR, underpowered) is the only recovery signal and motivates the 3‑hop retrieval upgrade.

For the log: C3/C5 full‑holdout complete. Numbers are clean, CIs tight on faithfulness, and the graph_rag baseline did its job (killed the KGE‑artifact scare, isolated the re‑ranking question). The two carries into the writeup are (a) reframe the 0.25 as calibration not hallucination — lead with citation_failure=0, and (b) footnote the ungrounded "significant" cells as degenerate.

Next is C7 (blinded plausibility) and C8 (formalize the abstention/calibration you now have raw numbers for) — both much cheaper than what you just ran.
```

### E97 — C7, blinded plausibility: steps and run order (turn 195)

The text of the reply outside its tool calls.

````text
C7 is the blinded plausibility protocol (D5d) — and per the synth, the rubric and blinding are **decided before generating, not after**. It's human‑in‑the‑loop, so the scripts bracket the manual scoring: `c7_generate` (sample → generate explanations → **blinded** worksheet + sealed key), you score, then `c7_aggregate` (unblind → means + CIs). The rationale you deferred from C2 comes back here — generated only for the sampled cases, constrained to the **single hop** (no embellishment past the cited evidence).

[one shell call writes c7_generate.py, c7_aggregate.py and c7_rubric.md; py_compile; present_files]

Three files: `c7_generate.py`, `c7_aggregate.py`, and `c7_rubric.md` (the fixed rubric, decided before scoring).

## Run order and steps

**Step 0 — read the rubric first (it's the protocol, fixed before you generate).**
```bash
cat phaseC/c7_rubric.md
```

**Step 1 — generate the blinded worksheet** (needs vLLM up, Neo4j up, and the grounded per‑query CSV from C5):
```bash
export REASONER_BACKEND=vllm
export PYTHONPATH="$PWD/scripts"
python scripts/c7_generate.py --split disease_cold --n-per-stratum 10
# ~10 A + 10 B diseases -> up to ~40 explanations (grounded + ungrounded top-1 each)
```
Produces `data/phaseC/c7/c7_worksheet.csv` (blinded) and `c7_key.json` (**sealed — don't open**).

**Step 2 — score, blind.** Open `c7_worksheet.csv`, fill `plausibility_1to5` (integer 1–5) per `c7_rubric.md`, in one sitting, without opening the key. Each row shows only disease, drug, explanation — no system label.

**Step 3 — unblind and aggregate:**
```bash
python scripts/c7_aggregate.py
```
Writes `data/phaseC/c7/c7_plausibility.json` (the D5d output): mean plausibility per system, per system×stratum, and the paired grounded−ungrounded delta with bootstrap CIs.

## Design choices, grounded in the synth

- **Single‑hop constraint.** The grounded rationale is generated from the drug's cited path `nl_evidence` only, and the prompt forbids introducing any gene/pathway not in the evidence — so the explanation can't embellish past the `max_level 2` one‑hop evidence. That keeps the *explanation* as faithful as the citation.
- **Blinding is real but has a known residual leak.** System labels are stripped and items shuffled, but a rater may still guess "famous drug → ungrounded." Both explanations are one‑sentence and uniformly formatted to minimize it; note the limitation in the writeup rather than claiming perfect blinding.
- **Stratified `plus_true`, not `whitelist`.** Sampling is A_independent vs B_circular from the plus_true per‑query CSV — never `whitelist` Stratum‑A (n=4–6, uninterpretable per D‑D21). CIs come from the same bootstrap machinery as everywhere else.
- **Paired by disease.** Grounded and ungrounded explain the same disease (different top picks), so the paired delta controls for disease difficulty.

## Two things to expect / verify

- **Scored unit is the systems' *top pick*, not the held‑out true drug.** On Stratum‑A the true drug isn't recovered, so there's no explanation for it — plausibility measures the coherence of what each system *recommends*, which is C's interpretability contribution ("plausible explanations on Stratum‑B cases"). Say this explicitly so no one reads it as "plausibility of correct recovery."
- **The interesting comparison is grounded vs ungrounded coherence.** Ungrounded (a fluent LLM naming famous drugs) may actually score *high* on coherence — it writes plausible‑sounding mechanisms. If grounded ≈ ungrounded on plausibility, the story isn't "grounded explanations are more coherent" — it's "grounded explanations are equally coherent *and* verifiable (100% citation‑verified), whereas ungrounded's are coherent but ungroundable." Plausibility is the one axis where ungrounded can compete; faithfulness is where it can't. Frame accordingly.

Sizing note: `--n-per-stratum 10` gives ~40 items (the how‑to's 30–50). If B_circular is scarce on a split it'll sample fewer; the aggregate handles uneven n. For a tighter D5d you can bump to 15–20/stratum, but hand‑scoring cost is the real limit — 40 is the sweet spot.

After scoring, C8 (abstention/calibration) is next and needs no new generation — it reads the faithfulness JSONs and per‑query CSVs you already have.
````

### E98 — What was deferred from C2 (turn 197)

Whole.

```text
Briefly: back in **C2**, the per‑candidate guided‑JSON object originally had a free‑text `rationale` field. It kept truncating — because **xgrammar (and vLLM's guided decoding) enforce structure/enums/`required` but *not* string `maxLength`**, so the model wrote unbounded rationale text until it hit the token budget, cutting the JSON mid‑string.

The fix was to **remove `rationale` from the guided decision object entirely**, leaving only the bounded fields the ranking needs: `cited_path_ids` (enum), `confidence` (number), `supported` (bool). Those can't run away, so generation became reliable. We noted at the time that rationales would be **regenerated separately, only for the sampled cases, when C7 needs them** — which is exactly what `c7_generate.py` now does via `generate_text` (unconstrained, one sentence, single‑hop‑constrained), outside the guided object.

So nothing was lost — the rationale just moved out of the hot path (every candidate, every run) into C7's small sampled set, where its being free text can't break anything and a truncation just means a slightly shorter sentence.
```

### E99 — C7 parked; what C8 is (turn 199)

The opening of the reply.

```text
Sound call on C7 — plausibility of top picks is a weak signal when nothing clears chance; revisit it once 3‑hop lifts recovery. The C7 scripts are parked and ready for that iteration.

C8 is the reframed contribution — **"an agent that knows what it doesn't know."** It needs per‑pick data (confidence, supported, faithful) that the faithfulness JSONs don't store, so C8 runs its own fast full‑holdout pass, dumps per‑pick records, and computes three things: abstention (rate + causes), hallucination‑under‑pressure (invent vs decline), and calibration (does confidence track faithful support). No human scoring, no new generation beyond the agent pass.
```

### E100 — C8, abstention and calibration: run order, how to read it, the caveat (turn 199)

The text of the reply after its tool calls.

````text
One script, `c8_calibration_eval.py` (AUROC helper unit‑tested: 1.0 for perfect separation, 0.5 for no signal).

## Run order and steps

```bash
export PATH="$HOME/.local/bin:$PATH"
source .venv-data/bin/activate && source scripts/okg_env.sh
source scripts/neo4j_env.sh
export PYTHONPATH="$PWD/scripts"
export REASONER_BACKEND=vllm        # vLLM + Neo4j both up

# smoke first:
python scripts/c8_calibration_eval.py --split disease_cold --limit 10

# full holdout, all three splits (the report numbers):
python scripts/c8_calibration_eval.py --split disease_cold
python scripts/c8_calibration_eval.py --split random
python scripts/c8_calibration_eval.py --split drug_cold

# re-aggregate without re-running (e.g. after tweaking bins):
python scripts/c8_calibration_eval.py --split disease_cold --reaggregate
```

Outputs per split in `data/phaseC/c8/`: `c8_perpick_<split>.jsonl` (audit trail), `c8_perdisease_<split>.json`, and `c8_calibration_<split>.json` (the D5‑adjacent report).

## What it measures, and how to read it

- **Abstention** — grounded `declines_total` (abstains + reasons‑but‑supports‑nothing) vs ungrounded's flat `0.0`, with causes broken out (`zero_candidate` / `no_faithful_support` / `link_fail`). This is the headline: the agent declines a meaningful fraction; the ungrounded LLM never does.
- **Hallucination‑under‑pressure** — `grounded_confident_but_unverifiable` (supported=true yet no citation verifies). You already know this is **0** from C3's `citation_failure=0` — here it's reframed as "the agent never confidently invents," against ungrounded's 1.0 pick‑hallucination.
- **Calibration** — `AUROC(confidence → faithful)`, mean confidence for faithful vs unfaithful picks, and a 5‑bin reliability table. AUROC > 0.5 means higher confidence does track faithful support.

## The caveat you must carry (it's baked into the JSON, don't hide it)

Under guided decoding `citation_failure ≈ 0`, so **faithful ≈ supported**, and the model emits `confidence` *alongside* `supported`. So the calibration AUROC largely measures the model's **self‑consistency** (does it lower confidence when it declines to support?), not externally‑validated calibration against ground truth. That's still a real, reportable property — "the agent's confidence tracks its own support decisions" — but frame it as self‑consistency, not "calibrated against correctness." The genuinely external calibration signal is the abstention behavior itself: it declines on the hard cases.

## The honest C8 conclusion this will support

> The grounded agent declines on ~X% of holdout diseases (abstain + no‑support), abstaining outright on the zero‑candidate cases, while the ungrounded LLM answers 100% of the time with 0% verifiable grounding. It never confidently invents (0 confident‑but‑unverifiable picks vs ungrounded's 1.0 hallucination), and its confidence separates faithful from unfaithful picks (AUROC ≈ …). Given the retrieval‑bound recovery ceiling, *knowing what it doesn't know* — calibrated abstention plus zero fabrication — is the agent's demonstrated contribution.

That's the reframe the whole phase was building toward: recovery is ceiling‑bound and at chance, but faithfulness (C3: 100% citations verify) + calibrated abstention (C8) is a real, measured, defensible result.

Two expectation‑setters for first run: `abstain_causes` should be dominated by `no_faithful_support` with some `zero_candidate` (the 3/17/21 you saw) — if `zero_candidate` is unexpectedly high, that's the OB‑3 silent‑empty‑retrieval risk resurfacing, worth a look. And the reliability bins may be sparse if the model clusters confidence at a few values (0.6/0.7/0.85 as you've seen) — that's fine, just report the bins as‑is rather than forcing a smooth curve.
````

### E101 — Reading of the C8 result (turn 201)

Whole.

````text
C8 is done, consistent across all three splits, and the reliability curve is genuinely strong — but two of these numbers need careful framing before they go in the writeup, and one earlier reading of mine needs correcting.

**The reliability curve is the standout — and it's a *real* external signal, not just self‑consistency.** Look at the bins: `[0,0.2)→0.0 faithful`, `[0.4,0.6)→0.71`, `[0.6,0.8)→1.0`, `[0.8,1.0)→1.0`, monotonic on all three splits, AUROC ≈ 0.99. Confidence almost perfectly separates faithful from unfaithful picks (mean 0.74 vs 0.11). This is a clean, publishable calibration result.

**But I need to correct my earlier caveat — it's now the load‑bearing interpretation.** I said calibration ≈ self‑consistency because `faithful ≈ supported` under guided decoding. The bins prove that's *exactly* what's happening: the low‑confidence bin (`[0,0.2)`, n=254) is `frac_faithful=0.0` — those are the `supported:false` picks (confidence ~0.1, unfaithful by definition), and the high bins are the `supported:true` picks (all faithful because citation_failure=0). So the AUROC is measuring **"does the model assign low confidence when it declines to support a candidate?"** — and it does, near‑perfectly. That's a real and useful property (the agent's confidence is a trustworthy decline signal), but it is **not** "confidence predicts whether the recommendation is *correct*." Frame it precisely: *the agent's confidence is well‑calibrated to its own support decision*, not to ground‑truth repurposing validity. Overclaiming AUROC 0.99 as "calibrated to correctness" is the one thing a reviewer would catch.

**Abstention is modest but clean and correctly caused.** declines_total 2.2% / 5.8% / 6.0% — dominated by `zero_candidate` (3/11/13, matching your earlier abstain counts) plus a little `no_faithful_support` on random/drug_cold. Two things:
- `no_support=0.0` on disease_cold because those 6/8 `no_faithful_support` cases *abstained* (caught in reason_node) rather than reasoning‑but‑emitting‑nothing — so they're counted under abstain, not no_support. That's correct; the two categories don't double‑count.
- **The `zero_candidate` counts are your OB‑3 check.** 3/11/13 zero‑candidate diseases — are those genuinely zero 2‑hop neighbourhoods, or silent retrieval failures? Worth spot‑confirming one (`python scripts/b4_rank.py <a_zero_cand_disease> --split random`) returns truly 0 candidates, not an error swallowed into empty. If they're real, this is honest abstention; if any is a silent OB‑3 empty, it's a false abstention inflating the rate. Given the counts are small and match expectations, likely real — but confirm one.

**Reaggregate is byte‑identical** to the live run — determinism holds through the C8 pass too. Good.

The honest C8 conclusion, precisely worded:

> The grounded agent declines on 2–6% of holdout diseases (abstaining on zero‑candidate cases; ungrounded never declines), never confidently invents (0 confident‑but‑unverifiable picks across ~7,300, vs ungrounded's 1.0 pick‑hallucination), and its confidence is near‑perfectly calibrated to its own support decision (AUROC ≈ 0.99; low confidence ⇔ declined pick). Confidence is a trustworthy *decline* signal, not a predictor of ground‑truth validity — the latter is retrieval‑bound and at chance. "Knowing what it doesn't know" is demonstrated as calibrated abstention + zero fabrication, not as recovery.

For the log — C8 complete, three splits, deterministic:
- abstention: 2.2/5.8/6.0% grounded vs 0% ungrounded; causes = zero_candidate (dominant) + no_faithful_support.
- under‑pressure: 0 confident inventions vs ungrounded 1.0.
- calibration: AUROC ≈ 0.99, monotonic reliability bins — **framed as calibrated‑to‑own‑support, not to correctness** (the caveat is now the headline qualifier, not a footnote).
- one open check: confirm a `zero_candidate` disease is truly empty (OB‑3), not a swallowed retrieval error.

That closes the core Phase C measurement work: C3 (faithfulness, 100% verify), C5 (recovery, ceiling‑bound/at‑chance, triangulated), C8 (abstention + calibration). C7 is parked for the 3‑hop iteration. What remains is C9/C10 — the writeup framing and writing D5(c)/D5(d)/D6 back to the status records.
````
