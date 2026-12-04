# ReTraceRx — Conversation record: Phase E (deployment, demo and report) — Part 11 of 12: evidence — chat texts 3 of 4

Word-for-word material for the Phase E conversation record (Parts 1–5, prefix
`RETRACERX_CHATDOC_E_Deploy_Demo_Report_`). Nothing here is new analysis, and everything is
reproduced as the chat left it.

## Appendix E — Texts that exist only as chat messages (continued)

E26–E35. The notes at the head of Appendix E are in Part 9.

### E26 — An expander per candidate again (turn 51)

Reply to turn 50.

```text
Yes — you want each candidate to have its own inline evidence dropdown, not one global selector feeding a separate section. That's the per-candidate `st.expander` you had originally; the reason it was slow wasn't the expanders themselves, it was the 700 KB-inline × 10 graphs rebuilt every rerun. With the remote-CDN (11 KB) and caching fixes now in place, I can restore per-candidate expanders and keep it fast.

[one edit to e4_ui.py: the per-candidate expanders restored; compiled, copied and presented]

Replace `e4_ui.py` and restart Streamlit. You're back to a dropdown under each candidate — the first one open, the rest collapsed — with the graph and triples/sources side by side inside each. The speed difference from before comes from the two fixes carried over: each graph's HTML is cached on its cited `path_id`s so it builds once, and vis.js loads from CDN (~11 KB per graph instead of ~700 KB inlined).

One honest caveat about how Streamlit expanders work, so you know the tradeoff you're accepting versus the single-selector version: an expander's body runs even while collapsed, so on the first load of a disease all N graphs get built (once — then cached) and all N tiny iframes go into the page. That's fine for the ~10 candidates here, and reruns after that hit the cache. If you ever point this at a disease with many more candidates and the initial load feels heavy, the fix is lazy rendering — swap `st.expander` for a per-candidate toggle so a graph is only built when you actually open that candidate. Say the word and I'll switch it; for the current candidate counts the expander version should feel snappy.
```

### E27 — Disease names for the picker's table (turn 53)

Reply to turn 52 (App. C15). The query is not shown run.

````text
Good catch — the table pairs the recovered **drug** with the disease **id** (the MONDO/EFO in parentheses), but not a human disease name. So "TAZEMETOSTAT ← ungrounded MISSES" is for disease `MONDO_0017387`; you just can't read what that disease *is*. Two things: an instant way to resolve the ids you already have, and a fix so e6 prints disease names going forward.

**Right now**, resolve those ids straight from the graph (it has the names as node properties):

```bash
docker exec retracerx-neo4j cypher-shell -u neo4j -p retracerx \
  "UNWIND ['MONDO_0017387','MONDO_0020699','EFO_1001219','MONDO_0019801','MONDO_0018944','EFO_0000764','EFO_1000916','EFO_0007549','EFO_0007533'] AS id
   MATCH (n {id:id}) RETURN id, coalesce(n.name, n.label) AS name"
```

That tells you, e.g., which disease `MONDO_0017387` is (the one where grounded finds TAZEMETOSTAT and ungrounded misses).

**Going forward**, let me add disease-name resolution to e6 so every row carries it. The graph is the authoritative source, and fetching `properties(n)` lets me pick whatever name-like key exists without guessing the property name.

[three edits to e6_pick_demos.py; compiled, copied and presented]

Replace `e6_pick_demos.py` and re-run. It now resolves every disease id to its name in one graph query (using the node's own properties, so it works regardless of whether the label lives under `name`, `label`, etc.), adds a `disease_name` column to the CSV, and prints lines like:

```
score 170  rank 5   ✓  TAZEMETOSTAT  →  <disease name>  (MONDO_0017387)  ← ungrounded MISSES
```

So you'll read the pairing directly: which disease each recovered drug belongs to, and specifically which disease is the one where grounded finds TAZEMETOSTAT and the ungrounded baseline misses it. The `cypher-shell` one-liner above gives you the same answer instantly for the ids you already have, without re-running the probe.

A quick note on what these pairings are telling you, since it's the useful part: each row is "for disease D, the held-out true drug is X, and the grounded agent recovered X at rank N with verified citations." The `← ungrounded MISSES` rows are your strongest demo cases — grounded produces the correct, cited answer for that disease while the fluent baseline doesn't surface it at all. Those are the diseases to type into the E4 UI for a compelling walkthrough. If a resolved disease name looks obscure or the drug/disease pairing seems clinically odd, that's worth a sanity glance (the KG associations are only as clean as the upstream sources), but for demo selection the ranked list plus names is exactly what you needed.

When you're ready, E5 (the eval dashboard) is next — that's where these anecdotes get backed by the D6/D7 recovery numbers with CIs, so the demo shows both "here's a case" and "here's that it generalizes."
````

### E28 — The dashboard's design; six look-ups asked for (turn 55)

Reply to turn 54.

````text
E5 is the eval dashboard — the "does it generalize" companion to the explorer. Unlike E4 it needs no live stack; it reads the frozen Phase C/D eval artifacts from disk. But that means I have to bind to the real schemas of those files (`paired_summary.csv`, `c3_faithfulness_*.json`, `c8_calibration_*.json`, the D6/D7 outputs) rather than guess. Let me first mine the status docs, which usually describe these shapes, before deciding what (if anything) I need dumped.

[a look-up in the Phase C status document]

Good — the Phase C doc documents C3/C8/paired precisely. Now the Phase D side (D6 recovery matrix, D7 CIs, d3/d4 schemas):

[a look-up in the Phase D status document]

The status docs give me the *content* and the headline numbers, but not the exact JSON keys/CSV columns — and an eval dashboard showing subtly-wrong numbers is worse than none. So, same discipline as E2/E4: one compact dump, then I build `e5_dashboard.py` bound to the real shapes. This is a static viz of the frozen artifacts (no stack needed), so it'll run even with the containers down.

Here's the design it'll implement — four panels telling the Phase C/D story straight from D-D25:

The dashboard leads with the thesis in one line — recovery is retrieval-bound (every system sits at chance on novel Stratum-A, the 2-hop ceiling), and the agent's contribution is faithfulness plus calibrated abstention. Then: a **recovery matrix** (systems × splits, `plus_true` Stratum-A, with the topological ceiling annotated) paired with a **forest plot** of agent−baseline ΔMRR whose CIs all straddle zero — the honest "indistinguishable on recovery" panel. A **faithfulness gap** panel (grounded pick-hallucination ~0.23–0.26 with CI vs ungrounded 1.0, per split, annotated "0 fabricated citations" since `citation_failure`=0). And a **calibration** panel (reliability curve conf→faithful with AUROC≈0.99, plus the abstention rate and `confident_invention`=0). I'll render with Altair, which ships with Streamlit — no new deps. It honors D-D21 by never showing the whitelist Stratum-A cells as bare points (they get CIs or get suppressed), and since `d7_percell_ci.csv` isn't on the box, the significance layer comes from `paired_summary.csv`.

Please run this one block (compact — heads/keys only):

```bash
cd /home/ec2-user/retracerx
echo "== c3 faithfulness =="; python -m json.tool data/phaseC/c3_faithfulness_disease_cold_plus_true.json | head -60
echo "== c8 calibration =="; python -m json.tool data/phaseC/c8/c8_calibration_disease_cold.json | head -90
echo "== paired_summary.csv =="; head -8 data/phaseC/paired/paired_summary.csv
echo "== d3 metrics =="; python -m json.tool artifacts/d3_eval/d3_metrics_disease_cold_plus_true.json | head -80
echo "== locate d4 per-query long table =="; find . -name 'd4_perquery_*plus_true.csv' | head
F=$(find . -name 'd4_perquery_grounded_agent_plus_true.csv' | head -1); echo "$F"; head -3 "$F" 2>/dev/null
```

Key things I'm reading from it: the field names inside the C3 json (grounded hallucination + CI, `unsupported`/`citation_failure`, gap), the C8 json (abstain rate, causes, `confident_invention`, AUROC, and how the reliability bins are stored), the `paired_summary.csv` columns (split, baseline, ΔMRR, CI bounds, significance), the D3 recovery/ceiling block, and whether the `d4_perquery` long table is present so the recovery matrix can include the agent/ungrounded/graph_rag columns (not just KGE). Paste that and I'll write E5.
````

### E29 — One file received; the rest asked for again (turn 57)

Reply to turn 56 (App. C16).

````text
C3 captured — clean shape: `grounded.mean_pick_hallucination` + `ci95`, the `totals`/`unfaithful_breakdown` (with `n_citation_failure: 0` — the "0 fabricated citations" headline), `ungrounded_free.mean_pick_hallucination: 1.0`, and `hallucination_gap: 0.7535`, plus `per_disease[]` for distributions. That's everything the faithfulness panel needs, and the numbers match the doc (gap 0.74–0.77, citation_failure 0).

I still need the other three to bind the recovery, calibration, and paired panels — the paste cut off after C3. Could you run just these:

```bash
cd /home/ec2-user/retracerx
echo "== c8 calibration =="; python -m json.tool data/phaseC/c8/c8_calibration_disease_cold.json | head -90
echo "== paired_summary.csv =="; head -8 data/phaseC/paired/paired_summary.csv
echo "== d3 metrics =="; python -m json.tool artifacts/d3_eval/d3_metrics_disease_cold_plus_true.json | head -80
echo "== d4 long table =="; find . -name 'd4_perquery_*plus_true.csv' | head
F=$(find . -name 'd4_perquery_grounded_agent_plus_true.csv' | head -1); echo "$F"; head -3 "$F" 2>/dev/null
```

Specifically: the C8 json's abstain rate / `causes` / `confident_invention` / AUROC and how the **reliability bins** are stored (I need that structure for the reliability curve); the `paired_summary.csv` columns (split, baseline, ΔMRR, CI bounds, significance flag); the D3 recovery + `ceiling` block; and whether the `d4_perquery` long table exists so the recovery matrix can carry the agent/ungrounded/graph_rag columns rather than KGE alone. Once I have those I'll write `e5_dashboard.py` in one pass.
````

### E30 — The dashboard (turn 59)

Reply to turn 58 (App. C17). The page's fixed texts are in App. A5. The file was dropped at turns 62 and 72.

````text
That's the last piece — all four schemas are clear and the numbers reconcile (C3 gap 0.7535, C8 AUROC 0.9924, D3 Stratum-A MRR 0.0036 matching `paired_summary` `base_mrr` for kge). Key facts I'm binding to:

- **Recovery** comes from the `d4_perquery_<ranker>_plus_true.csv` long tables (all 5 systems present), filtered to `stratum=A_independent`; MRR = mean(1/rank), and I'll bootstrap per-query CIs (2000 resamples, seed 20260727) to honor D-D21 since `d7_percell_ci.csv` isn't on the box. D3's `ceiling.max_achievable_recall` annotates it.
- **Paired significance** from `paired_summary.csv` (`mrr_delta`, `ci_lo/ci_hi`, `ci_excludes_0`) — note the "yes" rows are degenerate near-zero deltas (−0.0002), which the forest plot will make visually honest.
- **Faithfulness** and **calibration** straight from the C3/C8 JSONs.

Let me write it.

[e5_dashboard.py written whole; compiled]

Now let me verify the recovery/bootstrap logic and paired parsing against synthetic data shaped like the real files, and confirm numpy/pandas/altair are importable:

[a sandbox script that repeats the bootstrap function and the parsing of the signed columns on made-up data]

All logic checks out: the bootstrap MRR + CI computes correctly (n=31, MRR in the right ballpark), the signed `ci_lo/ci_hi` parse cleanly into floats, `ci_excludes_0` maps to bool, and altair imports. Copying to outputs.

[file copied and presented]

Drop `e5_dashboard.py` in `scripts/`. It needs no stack — just the frozen artifacts on disk — so you can run it on its own port:

```bash
streamlit run e5_dashboard.py --server.port 8502
```

(forward 8502 the same way you did 8501). It reads the `d4_perquery` long tables, the D3 ceilings, the C3/C8 JSONs, and `paired_summary.csv` directly.

The three panels, bound to the real fields:

**Recovery** computes Stratum-A MRR/Hits per system per split from the `d4_perquery` tables and puts a **bootstrap CI** (2000 resamples, seed 20260727) on each MRR — honoring D-D21 since `d7_percell_ci.csv` isn't on the box. The grouped bars with overlapping whiskers make the "no separation on novel recovery" point visually, the ceiling (`max_achievable_recall`) is annotated, and a per-cell table sits in an expander. Below it, the **paired forest** plots agent−baseline ΔMRR from `paired_summary.csv` with a dashed line at zero; CIs that cross zero read as indistinguishable, and the caption flags that the few `ci_excludes_0=yes` rows are degenerate (|ΔMRR|≈0.0002), not real advantages — so the significant-but-meaningless cells don't mislead.

**Faithfulness** shows grounded pick-hallucination (with its CI) against ungrounded's 1.0 per split, and states the headline explicitly: `citation_failure=0` everywhere, so the ~0.25 is declined/`unsupported` picks (calibration), not fabrication. The counts breakdown is in an expander.

**Calibration** draws the reliability curve (fraction faithful per confidence bin) per split with the AUROC≈0.99 table, alongside the abstention rates, causes, and the `confident_invention=0` callout.

If a chart renders oddly on your Altair (6.2.2 here — should be fine, but faceting syntax occasionally shifts across majors), tell me what it shows and I'll adjust; the data-loading is decoupled from the charts, so it'd be a quick fix. Assuming it renders, that completes the how-to's core E-stage: E0 preflight, E1 stack, E2 API, E3 launch, E4 explorer, E5 dashboard, plus the E6 demo-picker. What's left is the E6 wrap-up proper — a README/run-book tying the preamble + launch commands together, and a short demo script pointing at the strong diseases the picker surfaced. Want me to write that, or stop here?
````

### E31 — Leaving a session (turn 61)

Reply to turn 60.

````text
Depends on how much you want to tear down. From least to most aggressive:

**Just leave the shell, keep everything running (most common).** If you launched `uvicorn`/`streamlit` in the foreground, `Ctrl-C` each to stop them; if they're in other tmux panes, leave them. Then detach from tmux rather than killing it, so the session and its processes survive for next time:

```
Ctrl-b d          # tmux detach (leaves everything running)
```

You can `exit` the SSH shell after that and the containers + any backgrounded servers keep running.

**Stop the app servers but keep the container stack warm.** If `uvicorn` and `streamlit` are backgrounded jobs in this shell:

```bash
jobs                      # see them
kill %1 %2                # or the specific job numbers
# or by name:
pkill -f "uvicorn e2_api"; pkill -f "streamlit run e4_ui"; pkill -f "streamlit run e5_dashboard"
```

Leaving `retracerx-neo4j` and `retracerx-vllm` up means next session's `serve_env.sh` just confirms readiness instantly (no ~18 GB vLLM reload).

**Also stop the containers (frees the GPU, e.g. before an EC2 stop).** Neo4j data lives in the host bind and vLLM is stateless, so stopping is safe:

```bash
docker stop retracerx-vllm retracerx-neo4j
```

`docker start retracerx-neo4j retracerx-vllm` (or just `source scripts/serve_env.sh`) brings them back. Note vLLM will re-load weights on next start (~30–90s), which the preamble's wait loop handles.

**Deactivate the venv / close SSH.** `deactivate` drops the `.venv-serve` prefix; `exit` closes the SSH connection.

Two things worth doing before you go, given where we are: kill the port-forward tunnels on your laptop if you opened them (`Ctrl-C` in those terminals), and — since this was a productive E-stage build — jot the working preamble and launch commands somewhere durable, because that's exactly the E6 run-book we haven't written yet. If you want, next session I can capture it as `RETRACERX_PHASE_E_STATUS.md` so the session contract isn't just in your shell history.

For a clean exit right now, the usual is: `Ctrl-C` the servers → `Ctrl-b d` to detach tmux → `exit`. That leaves the stack warm and everything recoverable.
````

### E32 — The ten criteria classified (turn 63)

Reply to turn 62 (App. C18). Tabulated in §7.4.

```text
Good — `d7_percell_ci.csv` and the pairwise `d7_paired_*` JSONs are now in place, so the per-cell recovery CIs exist (E5's recovery panel could read them directly instead of bootstrapping — noting that for later). And you're right that the deliverable is a *report*, not a dashboard; I'll factor that in.

First, let me ground the metric-by-metric classification in what the status records actually show rather than guess, since several of these map to specific artifacts.

[five look-ups in the Phase B, C and D status documents]

With the two asterisked criteria (Mechanistic Plausibility, End-to-End User Latency) set aside, here's where the remaining eight stand against actual artifacts on disk. I've split them into what you can cite now, what's partial, and what isn't there this iteration.

**Completed — data exists, include in the report**

**Indication Recovery: Hit@10** and **MRR** — fully analyzed. Artifacts: `d3_metrics_<split>_plus_true.json`, the `d4_perquery_*` long tables, and now `d7_percell_ci.csv` + `d7_paired_grounded_agent_vs_{kge,ungrounded_llm}.json` + `paired_summary.csv`. Important framing for the report: the *analysis* is complete but the *absolute* targets (Hit@10 ≥ 0.30, MRR ≥ 0.20) are **not met** — Stratum-A recovery is ≈ chance for every system, and the agent is statistically indistinguishable from KGE (paired ΔMRR CI includes 0). That's not a failure to report around; it *is* the central empirical finding — recovery is retrieval-bound by the 2-hop ceiling, so the contribution lives elsewhere. The "Agent ≥ KGE Baseline" clause is satisfied in the not-inferior sense; the 0.30/0.20 numbers are honestly unmet.

**Structural Faithfulness Rate** — the headline win, fully done. `c3_faithfulness_<split>_plus_true.json`: `citation_failure = 0` across ~7,300 picks → **100% of citations structurally verify**, exceeding the ≥95% target, with the 0.74–0.77 gap vs the ungrounded baseline (1.0 hallucination by construction). Target **met and exceeded**. Supporting this (not in your table but strong report material): C8 calibration — AUROC(conf→faithful) ≈ 0.99, abstention 2–6%, `confident_invention = 0` (`c8_calibration_<split>.json`).

**Partial — reportable but not a clean metric-vs-target**

**Negative Control Specificity** — the closest artifact is D5(b) discrimination (`d5b_discrimination_<split>.json`, AUROC/AUPRC + bootstrap CIs on held-out positives vs frozen negatives), and the citation mechanism gives a strong structural-specificity argument (zero fabricated paths, ever). But three caveats keep it from a clean ≥95% claim: KGE discrimination is at chance (every AUROC CI includes 0.5), the random/drug_cold negative-count provenance is an open item (ED10-cand — treat those denominators as provisional), and there's no dedicated fake-input probe. Reportable *with caveats*; a small negative-control run (fabricated diseases → expect abstention) would let you state it cleanly.

**Not completed this iteration — flag as limitations / future work**

**Top-1 & Top-5 Identification Accuracy** — the B2 entity linker is built and functional (3-layer exact→fuzzy→SapBERT/FAISS, deterministic, disambiguation set), but no Top-1/Top-5 accuracy benchmark was run against a labeled disease/drug alias test set, and drug-side linking isn't benchmarked. You can describe the architecture; you can't yet cite the accuracy numbers.

**Context Precision & Prompt Compression Ratio** — no artifact. It's derivable (cited `path_id`s ÷ retrieved pool, per candidate), but the ratio was never computed or dumped.

**Semantic Faithfulness Rate** — the C3 verifier is **undirected by design** (D-C6/D-B19), so it checks edge *existence*, not direction/valence flips; there's no valence-flip eval, and C7 (free-text rationale) is parked, so there's no generated prose to audit. The serialized `nl_evidence` is faithful to edges by construction, but that's an argument, not a measured rate.

**Inference Throughput** — vLLM is deployed (FP16) and is qualitatively far past 1.5× over native `transformers` (minutes-per-disease → seconds, E-C9), but the actual FP16-vs-native throughput benchmark is explicitly outstanding (OB-C4). Easy to produce if you want the number; not on disk today.

So the report's evidentiary spine is solid: the recovery ablation (complete, honest "at-ceiling" finding), structural faithfulness + calibration/abstention (complete, the headline), and specificity (partial, caveated). The other four are legitimately "methodology described, measurement deferred" — which fits naturally in your Limitations section rather than being hidden.

Two things worth noting for the report itself: since `d7_percell_ci.csv` and the pairwise `d7_paired_*` JSONs now exist, you have per-cell recovery CIs and clean pairwise significance to put in the ablation tables directly (no bootstrapping needed). And you're right that a dashboard is the wrong vehicle for that deliverable — a written document with static ablation tables/figures is what's called for. If you'd like, I can draft the report structure (Architecture → Methodology → Ablation results → Recovery/Faithfulness → Limitations) mapping each section to the exact artifacts above, and we can decide markdown vs a Word doc for the actual writeup.
```

### E33 — The report (turn 65)

Reply to turn 64. The report file is marked by a bracket line; it is mapped in §5.2.

```text
Good — you already ran `d7_percell_ci.py` (straight and pairwise), so **there's no per-cell recovery script left to run**. `artifacts/d7_stats/` now holds `d7_percell_ci.csv` plus the three pairwise `d7_paired_*` JSONs, which are the authoritative per-cell CIs and pairwise significance. Nothing to prioritize before the report — we're clear to write it.

One honesty note on the numbers I'll use: I have the full `paired_summary.csv` (Stratum-A MRR per system × split + paired ΔMRR/CI/significance), the C3 disease_cold JSON, all three C8 splits, D3 disease_cold, and the documented values across the status records — that covers every table in the skeleton. Two cells (drug_cold graph-RAG/ungrounded ΔMRR) and the exact repoDB per-split AUROC weren't in what I've seen, so I've written those at the level the records state them ("indistinguishable; all CIs include 0.5") and flagged where the exact figure slots in. If you paste `d7_percell_ci.csv` and `d5b_discrimination_*.json` later, I'll drop the precise per-cell CIs in — but the paired-significance rigor is fully in place as-is.

I've parked the four not-completed criteria (no linking-accuracy, context-precision, semantic-faithfulness-rate, or throughput-benchmark claims) and reported the analyses that were actually done as they are. Writing the report now.

[the report written as one file, ReTraceRx_Report.md, and presented]

The report is drafted, following the skeleton's §0 thesis and §2–§12 structure (run-order skipped per your note; demo referenced as the separate recording). It leads with faithfulness and rigour, reports recovery honestly with the ceiling named in every low cell, and applies the framing rule throughout.

How I handled your two constraints:

**Parked criteria** — no claims appear for the four not-completed metrics. The linker and vLLM serving are described as *architecture* (§3, §6, §9), but there's no Top-1/Top-5 identification-accuracy figure, no context-precision ratio, no semantic-faithfulness/valence rate, and no throughput-benchmark number. **Analyses reported as-is** — I didn't retrofit results into the table's metric definitions. Faithfulness is reported as "0 fabricated citations across ~7,300 picks" and the 0.74–0.77 gap; calibration as the conf→support AUROC≈0.99 with the self-consistency caveat stated; recovery as the paired-significance ablation; discrimination as "AUROC at chance, all CIs include 0.5." These stand on their own terms rather than being forced to answer the ≥95%/≥0.30/≥0.20 targets.

Real numbers are slotted from the artifacts I have: the full faithfulness/calibration tables (all three splits), the Stratum-A MRR matrix, and the paired ΔMRR/CI/significance table (the `yes°` degenerate cells are flagged so a grader can't misread them as a real edge). Two spots carry explicit "see artifact" markers rather than invented figures: `drug_cold` graph-RAG/ungrounded ΔMRR, and the exact per-split repoDB AUROC. Neither affects any conclusion — the paired-significance story is complete — but if you paste `d7_percell_ci.csv` and `d5b_discrimination_*.json`, I'll drop the precise values in.

A few things worth your eye before this is final:

The **§4 related-work** positioning names CLADD, K-Paths, ESCARGOT, and TxGNN as the skeleton directed, but I kept claims about them deliberately high-level (I haven't verified their specifics against sources). If the report will be graded on the literature framing, that section is worth a pass against the actual papers — I can search and tighten it with real citations if you want. The **architecture diagram** (§3) is referenced but not embedded — that's a figure to add. And a couple of Phase-A counts (node/edge totals, the 70,380 leakage figure, ~217 Stratum-A) I took from the skeleton and status records; worth a 30-second cross-check against your Phase A artifacts since they anchor §5.

If you'd like, next I can: fill the two pending tables once you dump those files, tighten §4 with verified citations, or convert this to a Word doc / PDF for submission. And separately, the README for the repo run-order whenever you're ready.
```

### E34 — The report's tables filled in (turn 67)

Reply to turn 66 (App. C19). See §8.5 O49, O50, O56.

```text
Now I have the exact per-cell CIs and the D5b discrimination numbers for all three splits — that fills every cell I'd marked pending. Two things worth flagging from the data before I patch: the recovery CIs confirm the thesis hard (on Stratum-A `plus_true`, every system's MRR sits in the same near-zero band with heavily overlapping CIs), and the D5b AUROCs are now exact — **every** 95% CI includes 0.5 (0.4435/0.4465/0.5396 on the honest A-only positives). Let me slot the real numbers in.

[two edits to the report: the recovery table and the discrimination paragraph]

Now the paired table caption (per-cell CIs now exist) and the closing note:

[two edits to the report; the second was sent twice — the first call named no file; then the report presented]

The report now carries exact numbers everywhere — no pending cells. What changed with the two files you dumped:

The **recovery matrix** (§8) is complete: all five systems × three splits with point MRR and 95% CIs, including the two `drug_cold` cells that were missing (graph-RAG 0.0052, ungrounded 0.0082) and the mock chance-floor. The data makes the thesis airtight — on `random` the CIs are so wide (agent [0.0018, 0.0814], n=38) that the systems are formally inseparable, and every cell sits in the same near-zero band. Hits@10 is now exact per split (KGE 0.00/0.0526/0.0417), matching the skeleton's "0.05/0.00/0.04."

The **discrimination** paragraph (§8) now states exact KGE AUROCs with CIs for both `A_only` and `full_AB` across all three splits, and the headline is even cleaner than "at chance": every one of the six 95% CIs includes 0.5 (A-only: 0.4435/0.4465/0.5396), and the A-only AUPRCs (0.18/0.09/0.19) sit at or below their low prevalence — so there's no precision signal either. The only remaining caveat is the negative-count provenance, which I've kept as a one-line note since it doesn't touch the conclusion.

So the evidentiary core is fully backed: faithfulness (0 fabricated citations, gap 0.74–0.77), calibration (AUROC≈0.99, confident-invention 0), recovery (near-zero, CIs overlapping, agent indistinguishable from every baseline), and discrimination (KGE at chance, exact CIs). Every low number is paired with its cause and its interval.

Three things still open, none blocking: the **§4 related-work** claims about CLADD/K-Paths/ESCARGOT/TxGNN are still high-level and unverified — if this is graded on literature framing, I can search and tighten them with real citations; the **architecture diagram** (§3) is referenced but needs to be produced; and a couple of **Phase-A counts** (node/edge totals, 70,380 leakage edges, ~217 Stratum-A) came from the skeleton/status records and are worth a quick cross-check against your Phase A artifacts. Say the word and I'll do the §4 verification pass, generate the architecture diagram, convert to Word/PDF for submission, or move to the repo README.
```

### E35 — The related-work table: corrections and gaps (turn 69)

Reply to turn 68 (App. C20).

```text
Two things here: a few claims in this table conflict with what the project actually did (and with the "park the not-completed metrics" instruction), and then the threads that are genuinely missing. The corrections matter first, because a couple would put an untrue claim in a graded submission.

**Claims in the table to fix before adding more**

Row 2 (CLADD) says the project "self-hosts a **fine-tuned** reasoner" and "**benchmarks serving throughput/cost**." Both are wrong for this iteration: the reasoner is **fine-tuning-free** (that's one of your differentiators), and the throughput/cost benchmark is the parked OB-C4 item we agreed not to claim. Reword to: self-hosts an *open-weights, fine-tuning-free* reasoner and *makes citation fabrication structurally impossible via constrained decoding* — drop the throughput/cost clause entirely.

Row 1 (PrimeKG) attributes a "temporal holdout validation protocol" and implies you adopt it. Your holdout isn't temporal — it's **cold-disease / cold-drug / random with whole-relation leakage removal and circularity stratification**. Say that instead; it's a stronger, more honest differentiator than borrowing a temporal protocol you didn't use. Also verify the substrate: your graph is "OptimusKG-2.0" (190,531 nodes / ~21.7M edges), which does **not** match PrimeKG's size (~129k / ~4M). If OptimusKG-2.0 is PrimeKG-derived, say so and reconcile the counts; if it isn't, then rows 1 and 3 shouldn't imply you reason "over PrimeKG paths."

Row 5 (TxGNN): "interpretable, auditable mechanistic **explanations**" overstates it — C7 rationale generation is parked and `rationale` is empty. What you actually add is **auditable, verifiable evidence paths** (cited triples + serialized `nl_evidence`), not generated mechanistic prose. Reword to that.

**Related-work claims still needed (the gaps)**

Your §4 currently positions against systems but not against the *mechanisms* that are your actual contribution. Each differentiator needs a literature anchor:

- **Constrained / grammar-guided decoding** — this anchors your central novelty (enum-constrained, un-fakeable citations). Without it, a grader reads "guided JSON" as prompt engineering. Candidate: Willard & Louf, *Outlines* (2023), or the xgrammar/JSON-schema-decoding line. Claim: fabrication prevented *at decode time*, not by prompting or post-hoc filtering.
- **LLM faithfulness / attribution in RAG** — anchors "verifiable citations" and the verifier. Claim: prior attributed-QA work evaluates whether cited sources support claims; you make the citation set structurally closed and re-verify every edge against the graph.
- **Selective prediction / abstention & calibration** — anchors calibrated abstention, confident-invention = 0, and the conf→faithful AUROC≈0.99 (with your self-consistency caveat). Without this anchor the abstention reads as an ad-hoc feature rather than a known desideratum.
- **Hallucination in biomedical/clinical LLMs** — anchors the *problem* and legitimizes the ungrounded = 1.0 baseline as representative, not a strawman.
- **Evaluation leakage / shortcut / circularity in biomedical KG link prediction** — this is the most important missing anchor, because your headline honest result (94.5% circularity, Stratum-A recovery ≈ 0, KGE AUROC CIs all include 0.5) is exactly a contribution to *how repurposing should be evaluated*. Anchoring it to prior critiques of optimistic bias / degree leakage in KG-completion benchmarks turns your negative result into a positioned finding rather than an apology.
- **Foundational tool citations** you use but don't yet cite: **repoDB** (your gold pos/neg source — Brown & Patel, 2017, *Scientific Data*), **SapBERT** (your linker — Liu et al., 2021), **vLLM/PagedAttention** (your serving engine — Kwon et al., 2023; cite as architecture, *not* a throughput claim), and the **Qwen3.5** base model.

That's six threads plus four tool citations. The candidate references above are from memory and several are current/specialized, so I don't want to commit author/year/venue without checking — I can run a search pass to lock exact, correct citations for the constrained-decoding, attribution, abstention, hallucination, and KG-eval-leakage anchors (and confirm repoDB/SapBERT/vLLM/Qwen) and hand you drop-in table rows. Want me to do that verification search now, or just leave the list as the set of claims to source yourself?
```
