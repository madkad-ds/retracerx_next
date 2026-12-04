# ReTraceRx — Conversation record: Phase C (grounded agent and faithfulness) — Part 15 of 15: evidence — texts that exist only as chat messages, turns 208–220

Word-for-word material for the Phase C conversation record (Parts 1 to 5). Nothing here is new
analysis, and everything is reproduced as the chat left it.

## Appendix E — Texts that exist only as chat messages (continued)

How these texts are reproduced is set out at the head of Part 9.
E1–E25 are in Part 9; E26–E40 are in Part 10; E41–E54 are in Part 11; E55–E70 are in Part 12; E71–E89 are in Part 13; E90–E101 are in Part 14; E102–E107 are here.

### E102 — The addendum presented; three things about the refinements (turn 208)

The text of the reply before and after the file.

````text
Read fully. Phase D's D5(c)/D5(d)/D6 were left `pending-B+C`, and several existing rows now describe a state that's changed. Since I can't write to the project copy, I've produced a drop‑in addendum: the new D5(c)/D5(d)/D6 content in Phase D's exact format, plus a refinements register where every change to an existing line is shown with the changed text in *italics*.

[tool calls: create_file RETRACERX_PHASE_D_STATUS_C_ADDENDUM.md (block 4); present_files]

`RETRACERX_PHASE_D_STATUS_C_ADDENDUM.md` — drops into the Phase D record. Structure:

**Part 1 — the three filled cells**, in Phase D's exact §4 table format:
- **D5(c) hallucination** — grounded 0.23–0.26 vs ungrounded 1.0, gap 0.74–0.77, `citation_failure = 0` across ~7,300 picks, with the `unsupported`/`citation_failure` split and the graph‑integrity check.
- **D5(d) plausibility — deferred** (C7 parked), with the reason stated so it reads as a scoped decision, not an omission.
- **D6 ablation matrix** — recovery MRR for all five systems × three splits (Stratum‑A `plus_true`), the faithfulness/abstention columns (agent vs ungrounded), and the paired‑significance table with the degenerate cells flagged and the lone random graph‑RAG hint noted.

**Part 2 — three new decisions** (D‑D24 hallucination metric, D‑D25 D6 construction, D‑D26 pseudo‑score convention), matching the D‑Dxx register format.

**Part 3 — refinements register** (what you asked for): every existing Phase D line whose state changed, with the changed text in *italics* — the header `Scope`/`Metric of record`/`Next`, the §1 board rows D4/D5/D6/D7/D8, and D‑D22's warrant.

**Part 4 — errata + changelog**: ED9/ED10‑cand refined, ED3 confirmed untouched, plus a changelog row.

Three things worth calling out about the refinements, since they're the substantive edits:

- **The DoD sub‑table in §1 was already stale** before Phase C — it shows `⬜ D2 … ⬜ D8` while the status board above it marks those ✅. I flagged that inconsistency rather than silently fixing it, since it predates this update and you'll want to correct it deliberately.
- **ED9 is now effectively moot for the matrix** — D6 is built on the harness (per‑split‑copy) numbers, which are already leak‑isolated, so the deferred standalone D3 re‑run doesn't gate anything in D6. I refined the note to say so, but left the re‑run itself deferred (it's a confirmation, not a blocker).
- **The Stratum‑A n's are consistent** between Phase C and Phase D (38/31/24), so no conflict there — but note Phase B's B7 used 33/26 for disease_cold/drug_cold (its retrieval cut, a different classification). If anyone cross‑reads B and D, that's the one place to add a footnote so they're not read as contradictory.

The only genuinely open item this surfaces for *you* to decide before the final report: **D5(d)** stays deferred, which means the D6 matrix has a plausibility column that's blank by choice. That's defensible (recovery‑at‑chance makes top‑pick plausibility weak), but the report should state the deferral explicitly rather than leave the cell looking unfinished — the addendum's D5(d) block gives you that language.
````

### E103 — The write-up presented; the deliverable set (turn 210)

The text of the reply before and after the file. The file itself is mapped in §5.2.

````text
This is the C9/C10 writeup — the honest report synthesizing C3/C5/C8, leading with faithfulness/abstention, reporting recovery as ceiling‑bound, and stating the D5(d) deferral explicitly.

[tool calls: create_file RETRACERX_PHASE_C_REPORT.md (block 2); present_files]

`RETRACERX_PHASE_C_REPORT.md` — the Phase C writeup. It leads with the honest headline and carries every interpretation call‑out from the status doc into prose:

- **Summary + §1 background** frame Phase C as testing *trustworthiness under a limited retriever*, not recovery — so the ceiling‑bound result reads as the designed question, not a failure.
- **§3.1 faithfulness** is the headline: 0.74–0.77 gap, `citation_failure = 0` across ~7,300 picks, and the reframe that the ~0.25 is calibrated abstention, not fabrication.
- **§3.2 recovery** reports agent ≈ KGE ≈ graph‑RAG, all at chance, with the paired CIs — and explicitly footnotes the degenerate ungrounded cells and the tail artifact so a reader can't misread them.
- **§3.3 calibration** states the self‑consistency caveat inline (AUROC ≈ 0.99 is calibration to the agent's *own support decision*, not to correctness).
- **§3.4 makes the D5(d) deferral explicit** as a scoped decision, exactly as you said you'd state it.
- **§4–6** carry the "capability without verifiability" contrast, name three‑hop retrieval as the scoped lever, and close on the one‑line result.

Every number matches the measured outputs and the status/addendum docs, and the limitations section pre‑empts the specific things a reviewer would probe (small n, degenerate cells, self‑consistency, full‑universe unfairness, deferred plausibility).

You now have the full Phase C deliverable set in `/mnt/user-data/outputs/phaseC/`:
- **Scripts** — c0–c8 pipeline, rankers, paired‑delta, C7 (parked), C8, plus stretch.
- **`RETRACERX_PHASE_C_STATUS_COMPLETED.md`** — the frozen status record (A/B format).
- **`RETRACERX_PHASE_D_STATUS_C_ADDENDUM.md`** — D5(c)/D5(d)/D6 + italicized refinements to drop into the Phase D record.
- **`RETRACERX_PHASE_C_REPORT.md`** — this writeup.

Two small things worth doing when you fold the report into whatever final document format you're using: reconcile the Stratum‑A n footnote between Phase B (33/26) and Phase C/D (31/24) so they don't look contradictory, and — if the final venue wants it — the report is structured to convert cleanly to a docx/PDF later without rework. The science is complete and, importantly, honestly bounded: grounding made the agent trustworthy, and you've named exactly what would make it accurate.
````

### E104 — Phase D items still to close (turn 214)

Whole.

````text
Straight from the Phase D record's own open items and the addendum — the still‑open Phase D closures, beyond D5(d):

- **ED9 — D3 re-run, still deferred.** Re-run D3 split-by-split to confirm the published KGE numbers don't move under the known-filter fix. Non-adverse and moot for D6 (which uses the isolated harness numbers), but the standalone confirmation is unpaid.
- **ED10-cand — negative-count provenance.** Confirm the per-split holdout negatives (random 319 / drug_cold 323) are the intended frozen artifacts, collapse-consistent and correctly keyed; until then D5(b) AUROC denominators for those two splits are provisional.
- **ED3 — ceiling reversal (Phase A erratum queued).** The how-to's 23/16/20 vs measured 20/16/23; open against the Phase A record, not fixable in D itself, but flagged as an outstanding cross-doc correction.
- **DoD sub-table stale.** The §1 Definition-of-Done table still shows `⬜` for D2–D8 while the status board marks them ✅ — a documentation inconsistency to reconcile.
- **Metric of record — formally confirm.** Still "deferred to the report"; `plus_true` Stratum-A is the de facto capability metric, but the final choice should be explicitly ratified.

Two that are Phase-C/next-iteration flavored but touch the final D matrix:
- **OB-C6 — confirm zero-candidate abstentions are genuine** (not Phase B OB-3 silent-empty retrieval), since false abstentions would perturb the D6 abstention column.
- **D5(d) itself** (the one you already named) — the only *missing* matrix cell.

None are blockers for the current D6 conclusions; ED9 and the metric-of-record ratification are the two worth closing before a final freeze, the rest are confirmations and documentation hygiene.
````

### E105 — Phase D tasks completed in Phase C (turn 216)

Whole.

````text
Phase D items that were `pending-B`/`pending-B+C` and are now closed by Phase C work:

- **D4 harness — all ranker columns landed.** The `grounded_agent`, `ungrounded_llm`, and `graph_rag` rankers were implemented against the frozen `rank(disease, universe)` interface and run through `evaluate` — the harness's `pending-B`/`pending-B+C` ranker slots are filled (`d4_grounded_agent_*`, `d4_ungrounded_llm_*`, `d4_graph_rag_*` + per-query CSVs).
- **D5(c) — hallucination.** Grounded‑vs‑ungrounded pick‑hallucination over the full holdout, all three splits: gap 0.74–0.77, `citation_failure = 0` across ~7,300 picks. Was `pending-C`; now complete.
- **D6 — ablation matrix (recovery + faithfulness/abstention).** Systems × split × stratum built: recovery (KGE/graph‑RAG/agent/ungrounded/mock, Stratum‑A `plus_true`) plus the agent/ungrounded faithfulness and abstention columns. Was `pending-B+C`; now complete except the deferred D5(d) plausibility column.
- **D7 — paired significance, the report comparison (D‑D22).** Agent − baseline ΔMRR with bootstrap CIs on the same queries, vs KGE / graph‑RAG / ungrounded, all three splits. The machinery existed (proven on kge‑vs‑mock); Phase C supplied the actual grounded‑agent report comparison it was waiting on.
- **D8 — agent error columns populable.** The agent‑only buckets that were "N/A pending‑B/C" now have data: faithfulness (D5(c)) and a new abstention bucket (2–6 %), from the C3/C8 outputs.

Supporting decisions Phase C added to the Phase D register to make the above well‑defined: **D‑D24** (hallucination metric), **D‑D25** (D6 construction / graph‑RAG as the fair within‑pool baseline), **D‑D26** (rank‑derived pseudo‑score convention).

Still not done (for completeness): **D5(d) plausibility** — deferred; and the housekeeping/confirmation items from the previous list (ED9 re‑run, ED10‑cand, DoD table, metric‑of‑record ratification).
````

### E106 — ED9 closed: the new status line (turn 218)

Whole.

````text
Good — that closes ED9 cleanly and confirms the leak was inert. The re‑run matching to the digit (A n=38/31/24, Hits@10 0.0526/0.0/0.0417, ceilings/checksums identical) is the strongest possible outcome: it means every downstream artifact built on the D3/D4 numbers — the D6 matrix, the paired deltas, D5(b) — stands without restatement.

For the Phase D record, the ED9 status line moves from *"RESOLVED in harness; D3 re-run DEFERRED"* to:

> **ED9 — RESOLVED.** D3 re-run split‑by‑split, both modes, matches the prior published numbers to the digit (A n=38/31/24, Hits@10 0.0526/0.0/0.0417; all ceilings and checksums identical). The `known`‑filter cross‑split mutation had **zero measurable effect** — confirming the predicted non‑adverse direction (the leak only ever adds genuine known‑true drugs to the filter, which can remove competitors but never the target). No D3/D4/D5(b)/D6 number requires restatement.

And in the addendum's errata note, the earlier hedge — *"ED9 does not affect the D6/paired results … standalone confirmation remains deferred"* — upgrades to *"ED9 confirmed inert; the standalone re-run is done and matches."* One clean line, no number changes anywhere.

This also tightens the writeup slightly: the D3/D4 KGE baseline the whole Phase C comparison rests on is now re‑verified reproducible, not just "isolated in the harness." Worth nothing in the report's methods/limitations that the baseline was re‑run and reproduced to the digit — it removes a threat‑to‑validity a reviewer might otherwise raise about the KGE numbers the agent is compared against.

That leaves the Phase D closable list at: **D5(d)** (deferred by choice), **ED10‑cand** (negative‑count provenance confirmation), **ED3** (Phase A ceiling erratum, cross‑doc), the **stale DoD sub‑table**, and **metric‑of‑record ratification** — all confirmations or housekeeping, none blocking. ED9 is done.
````

### E107 — ED10-cand closed: the new status line; what is left (turn 220)

Whole. The last turn of the chat.

````text
That's ED10‑cand closed — and cleanly on every axis that mattered. The five checks each address a distinct failure mode, and all pass:

- **Provenance** — 319/319 and 323/323 (and 208/208) negatives trace to a repoDB failed class (the `repodb_resolved failed classes=['negative'] → 1763` superset). So the earlier "unconfirmed provenance" on random/drug_cold is resolved: they're the intended frozen artifacts, not a wrong slice.
- **Keying/collapse** — 0 disease ids rewritten under collapse ⇒ collapse‑consistent, correctly keyed on chosen ids; the D‑D3 leakage class doesn't apply.
- **No pos/neg overlap** — the AUROC denominators are clean (no positive masquerading as a negative).
- **No nulls**, and the counts are now explained: disease_cold 208 matches the frozen‑bundle listing; random 319 / drug_cold 323 are confirmed against the repoDB failed‑class provenance rather than the 784/208 bundle line.

So the D5(b) AUROC denominators are no longer provisional — the "treat random/drug_cold AUROC denominators as provisional" caveat is lifted. And it doesn't change any number: the D5(b) result was already KGE‑at‑chance with every CI spanning 0.5, and clean negatives only *confirm* that reading.

For the Phase D record, the ED10‑cand line moves from *"OPEN — deferred verify"* to:

> **ED10‑cand — RESOLVED.** Per‑split holdout negatives verified integrity‑clean: counts random 319 / disease_cold 208 / drug_cold 323 (disease_cold matches the frozen bundle; random/drug_cold confirmed via repoDB failed‑class provenance, 319/319·208/208·323/323). Collapse‑consistent (0 rewritten), no pos/neg overlap, no nulls, correctly `(okg_drug_id, okg_disease_id)`‑keyed. D5(b) AUROC denominators are no longer provisional; no number changes.

That takes the closable Phase D list down to housekeeping plus one deferred item:

- **D5(d) plausibility** — deferred by choice (the only missing matrix cell).
- **ED3** — Phase A ceiling‑reversal erratum (cross‑doc, queued against the Phase A record, not fixable in D).
- **Stale DoD sub‑table** — the §1 `⬜` D2–D8 rows vs the ✅ status board; documentation reconciliation.
- **Metric‑of‑record ratification** — formally confirm `plus_true` Stratum‑A as the capability metric.

Both substantive errata (ED9, ED10‑cand) are now RESOLVED with no restatement of any measured value — the KGE baseline the whole Phase C comparison rests on is provenance‑clean *and* reproduced to the digit. The remaining four are a documentation pass and one deliberate deferral, none of which touch a result.
````
