# ReTraceRx — Conversation record: Phase C (grounded agent and faithfulness) — Part 5 of 15: open items, re-run recipe, enhancement hooks, gaps and reconciliation

Continues Parts 1–4 (§0–§8). The rules this record follows, the evidence tags and the jargon are
set out at the top and in §0 of Part 1. In brief: **[V]** = visible in the chat transcript ·
**[I]** = the documenter's own inference or observation · **[U]** = not recoverable from the
transcript. *App.* references point into Parts 6–15.

This part is the chat as it stood. Information from later project documents appears only where it
is headed "later status", and in §12.3.

---

## 9. Open and deferred items at the end of the chat

OB-C1 to OB-C9 are the status document's open items (turn 203); the rows without a number are
items the chat raised and the status document does not list, or the documenter's **[I]**.

| item | raised at | state at the end of the chat |
|---|---|---|
| The quantisation environment ("env‑quant") is not built; the parked serve script points at an already-quantised repository | turn 9 | open (S1) |
| S3: TxGemma-Chat as an alternative reasoner behind `generate_json` | turns 11, 13 | open (stretch); the temporal-holdout half is ruled out |
| SMILES source for the TxGemma pre-computation ("wire in your Broad-annotation SMILES (A4) as the fallback join") | turn 1 | open (stretch; script never run) |
| Re-run the Phase B linker checks after the `transformers` upgrade ("re-run your B2/B7 smoke once") | turn 15 | not shown done [U] |
| Does the model mark every candidate supported ("if it rubber-stamps every candidate across many diseases, the calibration/abstention signal (C8) weakens") | turn 55 | answered by the later runs: about a quarter of picks are declined (§6) |
| Non-therapeutic entries at the top of the pool (GLUTAMIC ACID); demotion "is precisely the job of the stretch TxGemma property tool" | turn 47 | open (stretch) |
| Backlog as listed at turn 131 (App. E66): stretch S1 and S3; a larger retrieved pool; per-split weights; full-holdout faithfulness with intervals; split of the unfaithful rate; write-up caveats; remaining core C5, C7, C8, C9/C10 | turn 131 | see the items below for what happened to each |
| Phase B OB-3: a silently empty retrieval would make the agent abstain "for the *wrong reason*" | turns 135, 139 | never checked in the chat (see OB-C6) |
| Phase D ED9 (re-run D3 split by split) and ED10-cand (provenance of 319 / 323 negatives) | turns 135, 139 | both reported closed by the user at turns 217, 219 |
| Check that metabolites and hormones are down-ranked in core reasoning | turns 135, 137 | not done in the chat |
| OB-C1 C7 blinded plausibility (D5d) | turn 198 | deferred by the user to the next iteration; scripts and rubric written, never run |
| OB-C2 raise the retrieved pool for the capability run | turns 118, 179, 181 | open, post-MVP |
| OB-C3 per-split ranking weights | turn 119 | open |
| OB-C4 S1 proper: quantisation and the serving benchmark | turns 2, 147 | open; only FP16 serving was pulled forward |
| OB-C5 S3 TxGemma-Chat reasoner ablation; the property tool | turns 2, 11 | open (stretch; scripts parked, never run) |
| OB-C6 confirm that zero-candidate abstentions are empty retrievals | turns 201, 214 | open; "confirm one" never done in the chat |
| OB-C7 the calibration caveat for the write-up | turn 201 | carried into the report (turn 210) |
| OB-C8 holdout size | turns 139–142, 181 | answered for disease_cold: not enlarged |
| OB-C9 write-up caveats | turns 65, 75, 193 | carried into the report |
| The pseudo-score for a system-level AUROC on non-KGE systems | turns 135, 185 | function written, never used |
| The middle baseline (drugs without paths) | turns 69, 185 | built, then left out of every evaluation path |
| Hand edits that exist only on the box (request body for vLLM; the serve script's flag) | turns 160–165 | never taken into a delivered file |
| Phase D at the end of the chat: D5(d); ED3; the stale definition-of-done table; ratification of the metric of record | turn 220 | open |
| The status document after turn 203 | — | not updated in the chat |

---

## 10. Re-run recipe — Phase C on a fresh machine

Commands are the chat's. Expected output is what the user's pastes showed, in the vLLM series
(§6.11–§6.16). The recipe follows the pipeline as it ended, not the order of the chat.

### 10.1 What must exist before Phase C

| item | from | note |
|---|---|---|
| The repo clone, `.venv-data` (Python 3.12.13; torch `2.13.0+cu130`; polars; the `neo4j` driver; PyKEEN; rapidfuzz), `scripts/okg_env.sh`, `scripts/neo4j_env.sh`, Docker with GPU support | Phases A, B, D | — |
| The filtered Neo4j store, container `retracerx-neo4j` running (50 relationship types) | Phase A / B | The preflight checks it. |
| `docs/retrieval_contract_v1.md` and its schema; `scripts/b5_serialize.py`, `b6_tools.py`, `b4_rank.py`; `data/retrieval/b3_metapath.json`, `b4_config.json` | Phase B | Without the metapath file retrieval returns nothing and the agent abstains everywhere (Phase B's open item OB-3). |
| `data/holdout/candidate_whitelist_reachable.csv` (1,565 rows, with `inchi_key`); `data/holdout/splits/<split>_holdout_positives.csv`; `data/canon/canon_nodes.parquet` | Phase A | — |
| `artifacts/kge_rotate_<split>/trained_model.pkl`, `artifacts/kge_data/<split>/d1_meta.json` for three splits; `scripts/d4_harness.py` | Phase D's first run | The harness must export `Ranker`, `RANKERS`, `evaluate`, `main`. |
| The Phase C scripts in `scripts/` (the chat's deliveries name `phaseC/scripts/`) | the repository | With the hand edits of §10.6 in them. |
| A GPU with about 18 GB free for the FP16 model; about 19 GB of disk for its download; a Hugging Face token with read access | — | App. C6, C31, E75. |

### 10.2 Steps

| # | step | command, as in the chat | expected |
|---|---|---|---|
| 1 | Packages, each with torch held | `uv pip install -U transformers --constraint <(uv pip freeze \| grep -i '^torch==')`; the same form for `accelerate`, `xgrammar`, `langgraph` | torch stays `2.13.0+cu130` (App. E3, E8). Versions installed in the chat are unknown **[U]**. |
| 2 | Session preamble | The four lines of App. D1, then `export REASONER_BACKEND=vllm` | — |
| 3 | Start the model server | `bash scripts/c1_serve_vllm_fp16.sh` — without the flag `--guided-decoding-backend`, with the image `vllm/vllm-openai@sha256:ffb2d59b1c059a5bd8d781320c9f5189de8293693b7d95da54befddaa54abf52` (App. E79, E80) | "Application startup complete." (App. C34). If the container vanishes, run it attached without `--rm` (App. E76). |
| 4 | C0 gate | `python scripts/c0_preflight.py` | Every line PASS; 0 hard, 0 soft (App. C3). |
| 5 | C1 smoke test | `python scripts/c1_smoke_reasoner.py` | The PASS line; one entry citing `p_9f2a1b3c4d` (App. C9 for the format; C37 for the served model's answer). |
| 6 | C2: one disease | `python scripts/c2_agent.py`; `python scripts/c2_smoke_agent.py` | 10 reasoned drugs, pool of 20, no hallucinated citation; the PASS line (App. C12, C13 — in-process figures; confidences differ on the served model). |
| 7 | Verifier self-test | `python scripts/c3_verify.py` | One real, one hallucinated citation (App. C14). |
| 8 | Harness, mock as a check | `python scripts/c5_run.py --ranker mock --splits random` | "[random] A n=38 …  B n=672  C=22p/20d (ok=True)  max_recall=0.9699"; the mock's MRR varies from run to run (App. C30). |
| 9 | Recovery matrix | `python scripts/c5_run.py --ranker <r> --splits random disease_cold drug_cold --candidate-mode plus_true` for `kge`, `graph_rag`, `ungrounded_llm`, `grounded_agent`; the same with `whitelist` (App. E94, Block 1) | One line per split; for the agent and KGE the figures of §6.11–§6.13. **All splits of a ranker in one invocation** (§10.5). |
| 10 | Faithfulness, full holdout | `python scripts/c3_faithfulness_eval.py --split disease_cold`, then `random`, `drug_cold`; a smoke first with `--limit 8` | §6.15; smoke: 0.1625, 13 unsupported (App. C41, C42). |
| 11 | Paired comparisons and their summary file | The second shell block of App. E95 (nine runs of `c5_paired_delta.py … --stratum A_independent --split <split>` scraped into `data/phaseC/paired/paired_summary.csv`) | The nine rows of §6.15. |
| 12 | C8 | `python scripts/c8_calibration_eval.py --split <split>` for the three splits; `--limit 10` for a smoke; `--reaggregate` to recompute from the dump | §6.16 (App. C43). |
| 13 | Determinism check (Block 4 of App. E94) | Copy the agent's per-query CSV, re-run one cell, compare the sorted files | As written the block compares a three-split file with a one-split file; filter the copy to the split first **[I]**. |
| — | C7 (never run) | `python scripts/c7_generate.py --split disease_cold --n-per-stratum 10`; score the worksheet by the rubric (App. A12); `python scripts/c7_aggregate.py` | Untested; see §11, hook 7. |

The chat's own sequence, with the detours, is in §4; its command blocks are App. E30 (C0–C3,
in-process), E74 (the model server), E94 (the full-holdout report), E100 (C8).

### 10.3 Checkpoints at a glance

| after | figure to compare | value in the chat |
|---|---|---|
| step 4 | hard failures / soft warnings | 0 / 0 |
| step 9, agent, disease_cold | harness line | "[disease_cold] A n=31 Hits@10=0.0 MRR=0.0018  B n=725  C=28p/23d (ok=True)  max_recall=0.9643" |
| step 9, KGE, random | harness line | "[random] A n=38 Hits@10=0.0526 MRR=0.0282  B n=672  C=22p/20d (ok=True)  max_recall=0.9699" |
| step 9, agent, random | Stratum A | Hits@10 0.0263, MRR 0.0285 |
| step 10 | grounded mean per split (disease_cold / random / drug_cold) | 0.2465 / 0.2316 / 0.2564; abstained 3 / 17 / 21; citation failures 0 |
| step 10 | graph spot check | 44 / 43 / 47 paths found |
| step 11 | agent against KGE, Stratum A, Δ | −0.0018 / +0.0003 / −0.0060 |
| step 12 | abstain rate; AUROC | 0.0224 / 0.0576 / 0.0595; 0.9924 / 0.9879 / 0.99 |

A re-run should not expect the last digit: two full passes in the chat already differ by one or
two picks per split (§8.5, O105).

### 10.4 If a step stops — or does not stop

| symptom | cause | what the chat did |
|---|---|---|
| `KeyError: 'qwen3_5'` on loading the model | `transformers` older than the model's architecture | Upgrade it under the torch constraint (F1). |
| "No solution found" when torch is named in the install | The `+cu130` build is not on the default index | Use `--constraint` instead of naming torch (F2). |
| `device_map` "requires `accelerate`" | Package missing | Install it (F3). |
| An import error inside lm-format-enforcer | That library does not match the newer `transformers` | Use xgrammar (F4). |
| The wrong model loads, or a `torch_dtype` deprecation warning | A delivered file replaced a hand-edited one | Check the model default in `c0_config.py` and the `dtype=` argument in `c1_reasoner.py` (F5). |
| "guided JSON truncated/invalid" | A free-text field in a guided object: string length is not enforced | Keep guided objects free of free text (F6). |
| The model server's container is gone at once | An argument the image does not know (`--guided-decoding-backend`) | Remove the flag; run attached to see the error (F9). |
| The served model answers with "Thinking Process:" text | The image ignores `guided_json`; thinking mode is on | `response_format` with a JSON schema; `enable_thinking` False (F10). |
| A harness run prints nothing for a long time | In-process: sequential generations, no progress line | Serve the model with vLLM (F8). On vLLM the run also prints nothing until a split is done. |
| A paired comparison finds too few pairs, or a split is missing | The per-query CSV was overwritten by a later run | Re-run the ranker with all splits in one invocation (F11). |
| Every disease abstains | An empty retrieval (Phase B's metapath file missing) | Not met in the chat; the risk named at turns 135, 139, 201. |

### 10.5 Traps already handled — do not re-solve

- The indication relation is spelled with a hyphen for the KGE and with an underscore in Neo4j;
  `c0_config.py` derives both.
- Drug node ids come in two forms; never rewrite the colon of a `DRUGBANK:` id (§6.7).
- The retriever's `k` of 20 does not limit the `plus_true` test: the harness adds the true drug to
  the universe itself (§7.1, D-C8).
- An abstention must return an empty list to the harness, which scores it as a miss.
- The harness file is not edited; the rankers come in through `c5_run.py`.
- The harness names its per-query CSV without the split: one invocation per ranker, all splits.
- The path identifier is always computed by Phase B's `compute_path_id`, never by a second
  implementation.

### 10.6 Later-status notes and what could differ on a fresh machine

- **Hand edits that are in no delivered file** **[I]**: the request body for vLLM in
  `VLLMReasoner.generate_json` (App. E82); the serve script without `--guided-decoding-backend`
  (App. E79) and with the image digest (App. E80). If the repository holds the files as delivered,
  step 5 fails with prose instead of JSON.
- **Where the scripts live**: `scripts/` on the box; `phaseC/scripts/` in the deliveries, the README
  and the status document. The serve script was delivered under `phaseC/stretch/S1_serving/`.
- **The model's answers depend on the serving stack** (§6.18): figures from the in-process model
  will not match §6.15–§6.16.
- **The image**: `vllm/vllm-openai:latest` as pulled on 2026-08-04, digest `sha256:ffb2d59b…54abf52`.
  A newer image may again change flags or request fields.
- **Package versions** are not recorded; `requirements-phaseC.lock` may not exist.
- **Later status — the project documents today** (§12.3): the Phase C status document is the
  turn-203 version; the Phase D status document has the addendum merged in but not the two
  closures of turns 217–220.

### 10.7 Time and resources

- GPU memory of the in-process model: 18,152 MiB (App. C31). First download: 16.6 GB over the
  network, 19.3 GB on disk (App. C6). Loading the weights: 1 minute 55 the first time, 5 seconds
  the second (App. C9).
- No run time is given for any evaluation, in either series **[U]**. In-process, the first harness
  cell did not finish within the user's patience (turns 122–127). On vLLM the agent's batch size is
  16 concurrent requests. The report run goes over each holdout several times: "Reasoning runs ~3×
  over the holdout for the agent" (turn 189), and C8 adds one more pass.
- Dates: the model-server work is of 2026-08-04; nothing else is dated.

---

## 11. Enhancement hooks

Ideas, limits and unanswered questions this chat leaves for a capability iteration. "(chat)" marks
ones the chat itself raised; the rest are the documenter's **[I]**.

| # | hook | why it matters |
|---|---|---|
| 1 | **Retrieval beyond two hops** (chat; Phase B's OB-1). | The chat's conclusion: no ranker can recover a drug that retrieval never returns; on Stratum A none does. |
| 2 | **A larger retrieved pool for the capability run** (chat; OB-C2), and reasoning over more than the first 10 of 20. | Reachable true drugs sit at a median rank near 80 in Phase B's order; today they fall into the tail. |
| 3 | **Order the tail by a score, not by the alphabet.** Drugs the agent did not reason about could follow in KGE or Phase B order. | Today the agent's rank for an unseen true drug is the position of its id string; every recovery figure of the agent, and the "degenerate" paired rows, come from that. |
| 4 | **Measure the ungrounded baseline instead of writing constants**; bring back the middle baseline (drugs without paths) that was built at turn 69. | The gap is currently 1.0 minus the agent's own rate; the fairer baseline the user asked for is in no evaluation. |
| 5 | **Calibration against an outside truth**: confidence against whether a pick is a held-out true drug, or against scored plausibility (chat names the limit). | The reported AUROC compares two outputs of one generation. |
| 6 | **Name the 0.25 for what it is** — the share of picks the model declines — and report failed citations separately (chat, turns 65, 193). | A rate of 0.25 and a rate of 0 are both called hallucination, of the same data. |
| 7 | **C7, when run** (chat; OB-C1): take the highest-confidence faithful pick, not the first in retrieval order; switch thinking off in `generate_text`; use one source for drug names; a rater other than the builder. | The scripts are untested and the worksheet may leak which system wrote an item. |
| 8 | **A system-level score for non-KGE rankers** (chat; D-C11): the pseudo-score function exists and is unused. | Phase D's discrimination test has no agent column. |
| 9 | **Per-split ranking weights** (chat; OB-C3). | One weight set, tuned for disease_cold, serves all splits. |
| 10 | **Quantisation and the serving benchmark** (chat; OB-C4); **TxGemma-Chat as reasoner; the property tool to demote metabolites** (chat; OB-C5). | Stretch items S1 and S3; the top retrieved candidate for type 2 diabetes is a metabolite. |
| 11 | **Explanations in the agent's normal output** (chat defers them to C7). | Since turn 53 a pick carries path ids and a confidence, no text. |
| 12 | **A call log that names the disease, the drug and the prompt.** | A logged decision cannot be traced to its question today. |
| 13 | **A repeatability check that compares picks**, not summaries: diff the per-pick records of two full passes; fix the bin edges of C8. | Two passes differ by one or two decisions per split; one pick is counted in two bins. |
| 14 | **Settle the zero-candidate check with ids** (OB-C6): compare the abstaining diseases with Phase B's list of diseases without candidates. | The counts match; the identity was never checked. |
| 15 | **Bring the files into line with what ran**: the hand edits, the folder, the lock file; a script instead of the shell block for the paired summary; intervals for the C8 figures. | A re-run from the delivered files fails at the first served generation. |
| 16 | **Does InChIKey matching matter at all?** Check whether any of the 28 colon-form drugs has a CHEMBL twin. | A decision of the status document rests on it; no delivered code implements it. |
| 17 | **What the graph spot check covers**: sample cited paths across all diseases, and fail when nothing was checked. | Today it looks at the same five diseases every run and passes silently with zero paths. |

---

## 12. Gaps and reconciliation

### 12.1 Coverage ledger

| what | count | where in this record |
|---|---|---|
| Turns read | 221 of 221 (0–220) | §4, one row per exchange |
| User messages | 110 | §3.2 — instruction messages word for word; pastes in App. C; four are empty in the transcript |
| Pasted outputs | 44 | App. C1–C44 |
| Prompt texts and decision content | 14 entries: nine prompts with their schemas, the request bodies, the rubric, the protocol, the Phase D write-back | App. A1–A14 |
| One-off commands | 5 groups outside the reproduced replies; the rest stand inside App. E | App. D1–D5; E30, E74, E94, E95, E100 |
| Files written | 24 (15 ran on the box) | §5.1 — listed, not reprinted |
| Documents | 6 (the rubric reprinted; the status document, the write-up, two runbooks mapped; the addendum's decision content reprinted) | §5.2 |
| Chat-only texts | 107 entries, covering every reply except those of turns 1, 133, 171, 203, 205, 207 and 212 | App. E1–E107 |
| Replies summarised only | Turns 1, 171, 203 (file deliveries: §5.1, §5.2); 133 (§4); 205, 212 (one word, §4); 207 (tool calls only) | §4, §5 |

### 12.2 Not recoverable from the transcript **[U]**

- The uploaded how-to `ReTraceRx_PhaseC_Agent_Faithfulness_HowTo` (turn 0): never displayed; not a project document.
- Results of the two web searches of turn 1 and all sandbox outputs (syntax checks, file listings).
- The "C0 GATE: PASS" line of the preflight (turn 14 paste ends before it).
- How the model id was set to `Qwen/Qwen3.5-9B` before turn 14.
- Which of the two constraint forms was used at turn 18; the error text of the `/tmp/torch.pin` form (turn 22).
- The versions of `transformers`, `accelerate`, `xgrammar`, `langgraph` installed; whether `requirements-phaseC.lock` was ever written.
- Run times of any step before the vLLM work.
- The content of the empty user messages at turns 46, 50, 52 (truncation traces) and 108 (output of an inspection script).
- Whether the agent's output on the box carried a `rationale` key (turn 54).
- The attached files: `d4_harness.py` (turn 114), `b4_rank.py` (turn 114 or 116), the "synthesized set of points from the status documents" (turn 134).
- Whether the first in-process harness cell with the agent (turn 122) finished or was stopped; whether the kernel install of turn 129 was tried.
- Whether the three-line edit of `d4_harness.py` (made before turn 116) was removed again.
- The harness output of the full matrix (turn 189's Block 1): the per-ranker lines for graph_rag, ungrounded_llm, drug_cold cells, and everything in whitelist mode.
- The outputs of every sandbox check (compile runs, the stand-in tests of the verifier, of `_cover`, of the paired script, of the AUROC helper).
- The C8 smoke run; the per-pick dumps that would explain the one-or-two-pick differences between turns 192 and 200.
- The D3 re-run behind "ED9 is closed clean." and the script behind the ED10-cand output — both run outside this chat.
- The uploaded `RETRACERX_PHASE_D_STATUS.md` of turn 206 (the version the addendum was written against).
- Dates of everything before 2026-08-04; the dates of turns 172–220.

### 12.3 Reconciliation against the project documents

Looked up on 2026-11-18 in the project as it stands. None of this is part of the chat.

| # | finding |
|---|---|
| R1 | **The Phase C status document in the project is the chat's turn-203 version.** `RETRACERX_PHASE_C_STATUS_COMPLETED.md`: 350 lines, as the chat says; twenty distinctive passages found, each once. Nothing later is in it: "Last updated" is still "end of C8", the next step still the write-up and the write-back, OB-C6 open, no word of the report, the addendum or the two errata closures. |
| R2 | **The Phase D status document has the addendum merged.** The file is now `RETRACERX_PHASE_D_STATUS_COMPLETED.md` (592 lines); in the chat it was `RETRACERX_PHASE_D_STATUS.md` (turns 1, 103, 204, 207). Its header says last updated "end of Phase C"; the fact blocks D5(c), D5(d), D6 at lines 243–325, word for word the addendum's Part 1; D-D22 "**DONE**", D-D24 to D-D26 in the register; the status-board rows and the definition-of-done table rewritten; a changelog row of 2026-08-05. Some of the addendum's markup was pasted in with the text (the header's "Stages complete" line). |
| R3 | **The two closures of turns 217–220 are not in the Phase D document.** ED9 still reads "**RESOLVED in harness; D3 re-run DEFERRED**" and ED10-cand "**OPEN — deferred verify**"; both are still listed under deferred verification. Where and when the D3 re-run and the negatives check were run is not known from this chat. |
| R4 | **A wrong cross-reference travelled with the addendum.** The Phase D status board's D4 row says "(harness byte-identical, D-D9/D-C9)"; D-D9 in that document is the early-stopping decision. |
| R5 | **Figures agree across phases.** The KGE cells run through `c5_run.py` equal the Phase D document's table to the digit (§6.18). The mock figures of the addendum and the report (0.0037 / 0.0033 / 0.0014) are Phase D's. Stratum A has 38 / 31 / 24 pairs in the harness and 38 / 33 / 26 in Phase B's own cut, as the chat says. |
| R6 | **Phase B's zero-candidate diseases match the agent's zero-candidate abstentions**: 11 / 3 / 13 per split in the Phase B status document, 11 / 3 / 13 in C8. The open check OB-C6 has, by the counts, the answer it hoped for; the ids were not compared. Phase B's own open item OB-3 (the silent fallback) is still open there. |
| R7 | **A statement of the Phase D document that the Phase C report repeats does not hold in full.** "Every AUROC 95% CI includes 0.5": the document's own row for the random split, full set, reads 0.437 with [0.400, 0.475]. On Stratum A alone the statement holds for all three splits. For the record of the Phase D chat. |
| R8 | **Questions earlier records left for this chat.** (a) The question whether 217 positives are enough, quoted in the A8 chat, is the assistant's own sentence at turn 139 here, expanding an item of the document attached at turn 134; the user chose a paired dry run first (turn 142); it was built and run (turns 171–192) and the holdout was not enlarged. (b) The harness's Stratum-A sizes are 38 / 31 / 24. (c) The ceilings "20" and "23" are unreachable drugs on the random and disease_cold splits, over 22 and 28 pairs. (d) Phase B's scoring tool `score_pair` is not called by the agent; the linker's alternatives are used; tool output is deep-copied. (e) The weights 0.2 / 0.4 / 0.4 are confirmed by the pasted file as one set for all splits; per-split weights are on the backlog. (f) The evidence sentences go into the agent's prompts as they are, so the four that Phase B's record found to read backwards reach the reasoner wherever a path uses those relations; the chat does not look at them. (g) The verifier assumes the shared identifier function normalises edge direction; the Phase B record found the triples are stored in path order, not oriented. Since the verifier recomputes the identifier from the same stored triples, and the graph check matches edges in both directions, neither meets the difference. The `edge_tier` label Phase B dropped is not used anywhere in Phase C. (h) **The document attached at turn 134.** Three passages the replies attribute to it — "100% of citations verify", "log every generation, matching B6's determinism ethos", and the advice to measure whether the agent's re-ranking "lifts true drugs within top‑K vs B4's ranking" — stand in the Phase B chat's last advisory reply (Phase B record, App. E30, its turn 139). Its item on the 217 positives is not in that reply; its source stays unknown. (i) **Place in time.** The Phase B status document, read here at turn 1, carries the date 2026-07-31 in its changelog; turn 134 follows the Phase B chat's turn 139 and precedes the model-server work of 2026-08-04; the Phase B chat was last updated on 2026-08-05, this one on 2026-08-08. |
| R9 | **The GPU.** The replies speak of a 24 GB, "L4-class" card after the how-to; the Phase D status document says its training ran on an L40S. No paste in this chat names the card. |

### 12.4 How this record was checked

- All 221 turns were read through the conversation tool, in 62 pages, and noted on disk page by
  page. User messages, pastes, prompt texts and the replies reproduced in Parts 9–15 were
  transcribed as they were read; markup escapes introduced by the tool were converted back and
  checked for. The documenter's own context was compressed more than once during the work; the
  notes on disk carried it over.
- Parts 6–15 were assembled from those transcriptions by script and then read in full. The tables
  of §3.2, §4, §5.1, §7, §8 and §9 were generated from notes written chunk by chunk; every text in
  double quotation marks in Parts 1–5 was checked by script against the transcriptions or the
  project documents.
- The status document of turn 203 was compared with the project copy by line count, headings and
  twenty passages. Part 1 of the addendum was compared with the project's Phase D document line by
  line (67 lines, all found); its three decision rows likewise.
- Re-computed: the sums and products of §6.18; the mean and spread of the ten in-process rates; the
  integer counts behind every printed share of §6.16; 0.0285 / 0.0110 = 2.6; the times behind the
  call-log stamps. The bin rule of the C8 script was run on test values: a confidence of exactly
  0.6 falls into two bins.
- Not checked, because the documenter has no repository access: any script as it stands today; any
  file on the box. The attached files, the uploaded how-to and the four empty messages could not
  be read. Kinds of space and hyphen characters inside quoted text are as the tool returned them.
