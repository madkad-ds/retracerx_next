# ReTraceRx — Conversation record: Phase C (grounded agent and faithfulness) — Part 4 of 15: problems and corrections

Continues Parts 1–3 (§0–§7). The rules this record follows, the evidence tags and the jargon are
set out at the top and in §0 of Part 1. In brief: **[V]** = visible in the chat transcript ·
**[I]** = the documenter's own inference or observation · **[U]** = not recoverable from the
transcript. *App.* references point into Parts 6–15.

---

## 8. Problems and corrections

### 8.1 Failures (in order)

Eleven stops and failures, labelled F1–F11 by this record. The status document's own numbers are
given at the end of each row; F5 and F7 have none (§8.6).

| # | what failed, why, and what ended it |
|---|---|
| **F1** | turn 14 → fixed by turn 20. First load of the model: `KeyError: 'qwen3_5'`, then ValueError "model type `qwen3_5` but Transformers does not recognize this architecture". Cause (turn 15): "your pinned `transformers` (4.57.6 from Phase B) predates the `qwen3_5` architecture". Fix: upgrade `transformers` with torch held. Status document: E-C2, failure C1-2. |
| **F2** | turn 16 → 17. `uv pip install -U transformers torch==2.13.0+cu130` (the command of turn 15): "No solution found". Cause: "`+cu130` is a **local version tag** on a wheel that lives on PyTorch's CUDA index". Fix: upgrade `transformers` alone under `--constraint <(uv pip freeze \| grep -i '^torch==')`. Status document: failure C1-3. |
| **F3** | turn 18 → 19. `device_map` "requires `accelerate`". Fix: install `accelerate` under the same constraint. Status document: C1-4. Same paste: "`torch_dtype` is deprecated! Use `dtype` instead!" → hand edit. |
| **F4** | turns 20, 22 → 26–28. lm-format-enforcer cannot import `PreTrainedTokenizerBase` from `transformers.tokenization_utils` (reported, misleadingly, as transformers not installed). Upgrading it does not help: "the current *released* lmfe still hard-codes the old `transformers.tokenization_utils` import path". Way out chosen by the user: xgrammar. Status document: E-C3. |
| **F5** | turns 27–31, again at 35, 41, 47; ended at 51. Files re-delivered by the assistant revert edits the user had made by hand. The assistant edits its own sandbox copies, which never received the edits it had told the user to make on the box (model default, turn 5; `dtype=`, turn 19). First effect: the smoke test of turn 28 runs on `Qwen/Qwen3-8B`. Turn 42 (user): "the wrong model in the config file error persists btw. last two files contain wrong model.  only for logging." Turn 43 promises the fix at the next edit; turn 47 edits the file and does not fix it; turn 48 (user): "Yet again"; turn 51 fixes the default in the file. The `dtype=` edit is lost again at turn 41 (warning in the paste of turn 44) and is not mentioned by either side. Not in the status document. |
| **F6** | turns 40, 46, 50, 52 → 53. The guided JSON is cut off before it closes, four times: at character 6102 (20 candidates, 2048 tokens), 6794 (4096 tokens), 3413 (10 candidates), 260 (one candidate). Root cause (turn 53): "`maxLength: 160` isn't being enforced — **xgrammar constrains structure, types, enums, and `required`, but not string `minLength`/`maxLength`.**" "Every truncation this whole time traces to that one field." Fix: remove the rationale from the guided object. Status document: E-C4, failure C1-1. |
| **F7** | turns 107–115. The first C5 driver assumed how `evaluate` is called (keyword `name`, mode as a ranker property); the harness's real shape — four positional arguments, a `ref` object, rankers built as `(split, device)` — came out through the inspect step and two pastes, before anything ran. The wiring was redesigned three times (turns 113, 115, 121). Not in the status document. |
| **F8** | turns 122–127 → 147. The first harness cell with the agent prints nothing after the model loads and cannot be timed: "the harness reasons **silently in a per‑disease loop with no progress print.**" — ten sequential generations per disease over the whole holdout, on the un-accelerated attention path. "Rough time: (#diseases × ~REASON_TOP_K generations) on the slow fallback = many minutes to hours." Way out: serve the model with vLLM and batch the calls (turns 144–147). Status document: E-C9. |
| **F9** | turns 152–160. The vLLM container exits at once and `--rm` removes it with its logs ("Error response from daemon: No such container: retracerx-vllm"). Cause, found by running it attached: "vllm: error: unrecognized arguments: --guided-decoding-backend xgrammar" — a flag written into the scripts at turns 1 and 147 that the image of 2026-08-04 no longer has. Fix: the user removes the flag. Status document: failure C2-1, E-C5. |
| **F10** | turns 164–166. On that image the request field `guided_json` is ignored and the model answers with its reasoning text ("Thinking Process:"), so nothing parses. Fix (turn 165), by hand: `response_format` with a JSON schema, and `enable_thinking` False. Status document: E-C5. |
| **F11** | turns 172–173. The harness names its per-query CSV by ranker and mode only (`d4_perquery_{ranker}_{mode}.csv`), so a run for another split replaces the earlier rows; the agent's disease_cold rows of turn 166 were lost this way. Fix: several splits in one invocation; the split is a column. Status document: failure C5-1. |

### 8.2 Four investigations, step by step

Numbers are turns.

- **F4.** 20: import error on first use → 21: upgrade → 22: same error; the file-form constraint "errors out" → 23: shim or xgrammar → 26: user picks xgrammar → 27: branch written → 28: works (on the wrong model) → 32: works on the right model.
- **F6.** 40: crash in the reason node → 41: "it hit the ~2048‑token cap before closing the string"; budget doubled, bounds added → 46/47: cut at 6794; "dense JSON … tokenizes at ~1.6 chars/token"; fewer candidates → 50/51: cut at 3413; "a *completion-enforcement* gap in one big nested generation"; one candidate per call → 52/53: cut at 260 inside a rationale; the bound was never enforced → 54: runs.
- **F9.** 152: container gone → 153: four likely causes, "My bet is #1" (the GPU still held by the in-process run) → 158: the real cause is the flag → 159: drop it → 160: the server starts.
- **F10.** 164: prose instead of JSON → 165: two request fields → 166: both smoke tests pass → 168: the call log shows the leak before and the JSON after.

### 8.3 Statements the chat itself corrected

The left column gives the turn of the statement and the turn that replaced it. Two rows are
marked as never corrected in the chat; they are here because later figures contradict them.

| said → corrected | statement, and what replaced it |
|---|---|
| 1 → 3 | The first deliverable made vLLM serving with an AWQ INT4 model and a TxGemma pre-computation part of core C1. The user's turn 2 moved both to stretch; turn 3 rewrote four files and parked five. Status document: E-C1. |
| 3 → 147 | "greedy `transformers` decoding is more deterministic than a batched server, which is exactly what the D4 harness wants when it replays the agent. You give that up (and manage it) only when you climb to S1." The reported results were later all produced on the batched server. |
| 15 → 17 | "`uv pip install -U transformers torch==2.13.0+cu130`" cannot be resolved. |
| 21 → 23 | "upgrade lmfe to a version that matches the new transformers" → "`-U` can't help". |
| 19, 21 → 25 | The `/tmp/torch.pin` constraint: "Logged: the earlier `/tmp/torch.pin` constraint instruction was my mistake — the `<(...)` form you found was correct". |
| 29 → 31 | "`REASONER_MODEL_REPO` wasn't set in this shell" → "my last message wrongly blamed a missing shell export." |
| 41 → 47, 53 | "`maxItems`/`maxLength` in the guided schema is a cleaner way to enforce it than prompt-begging the model to be brief." The length bound was never enforced. |
| 47 → 50 | "worst case ≈3.8 KB ≈ ~2,300 tokens — comfortably inside 4096" → the next run stops at character 3413. |
| 51 → 53 | "the model is emitting EOS before closing the object's required trailing fields" → the cause was the unbounded rationale. |
| 63 → 65 | "Expect grounded ≈ 0" and "if any disease shows grounded > 0, the verifier caught the agent citing something unretrieved" → the first evaluation gives 0.28, read as "the agent *declining to vouch*". |
| 63, 77 → 81 | "`drug_graph_id` must be the underscore graph id (e.g. `DRUGBANK_DB06655`)"; "the underscore form is almost certainly the key." → the look-up of turn 80 finds the node under the colon form only: "**the graph key is the colon form**". Status document: E-C6. |
| 81 → 83 → 85 | "So the recovery bug I worried about **doesn't exist** for the ungrounded_free baseline" → "the `ungrounded_free` 0.7 is very likely **over**‑stated" → the 0.7 "might nudge to 0.8 … or stay 0.7". |
| 95–101 → 103 | A series of replies treated the retriever's top 20 as the bound on recovery and proposed a `RETRIEVE_K` knob and an uncapped recall run. After the user's pointer to the status documents: "**Consequence for the k=20 rabbit hole I sent you down:** raising `retrieve_candidates`'s `k` does **not** change `plus_true` recovery". |
| 97 → 99 | "The pool size is exactly **20**. That's your `REASON_TOP_K` cap leaking into the diagnostic" (`REASON_TOP_K` is 10 and the diagnostic does not use it) → "`retrieve_candidates` is applying a fixed top‑K=20." |
| 107 → 113 → 115 | "The driver constructs **one ranker per (split, mode)**" → constructor `(split, device)`, "Drop `mode`/`mode_aware` entirely"; "you're adding, not replacing" → "**Don't add to `RANKERS` — *replace* the two placeholders.**" |
| 115 → 121 | "Net: C5 is a two‑line import edit" → the edit "was imprecise, and there's a cleaner answer that touches the harness **zero** times." |
| 103 → 117 | "leave `retrieve_candidates` k at its Phase B default" because `k` does not move the `plus_true` figure → turn 117 offers raising the pool again, now because a larger pool lets reachable true drugs reach the agent's ranking instead of the sorted tail. The user parks it (turn 118). |
| 153 → 158 | "My bet is #1" (GPU memory) → an argument error. |
| 159, 161 → 165 | "your per‑request `guided_json` still works"; "leave `guided_json`, which is what enforces the enum" → the build ignores `guided_json`. |
| 147 → 168 (by the figures; never said in the chat) | "FP16 serving … so the C3 numbers you already smoke‑tested won't shift under the backend swap". |
| 109 → 179 | The sorted tail is "fine for MRR/Hits (it's a ceiling miss either way)" → "full‑universe MRR is dominated by the agent's alphabetical tail (TOP_K=20 artifact)". Status document: E-C8. |
| 173 → 175 | "the join is safe as‑is" → "the **aggregate stats (mean Δ, CI, McNemar) are pooled across both splits**". |
| 179 → 181 | "pull the `TOP_K`/retrieve‑`k` fix forward from the backlog" → "The TOP_K=20 fix is no longer urgent". |
| 187 (never corrected in the chat) | "Note this smoke's 0.16 differs from the earlier 0.28 because it's 8 different diseases" — they are the first eight of the same ten (see the observation below). |
| 199 → 200 (unremarked) | "`abstain_causes` should be dominated by `no_faithful_support` with some `zero_candidate`" → the runs show the reverse: 3 / 11 / 13 zero-candidate against 0 / 6 / 8. |
| 201, inside one reply | "The reliability curve is the standout — and it's a *real* external signal, not just self‑consistency." → next paragraph: "The bins prove that's *exactly* what's happening" (self-consistency) and "it is **not** \"confidence predicts whether the recommendation is *correct*.\"" The second reading is the one carried forward; the first sentence stands uncorrected. |

### 8.4 Small operational confusions

- **Turn 24.** The user objects to the parenthesis of turn 23, "(And yes — keep using the `<(...)` process-substitution form for the constraint; that's fine.)": "it's okay to admit you made a mistake.  your response is condescending.  No response required. Just log."
- **Turns 36–37.** "Yes." answers "no need to run c2_agent.py first?" — a yes to a negative question; the sentence after it shows the meaning (do run it first). The user then ran the smoke test, not `c2_agent.py` (turn 40).
- **Turns 70–71.** The user wrote "re-run for the second time prev version of c3_faithfulness_eval:" — the repeat run turn 65 had asked for. The reply confirms determinism and then treats it as an oversight: "**But you ran the old script — the three‑system + recovery version didn't execute.**"
- **Turns 90–91.** A paste without a word; the reply: "Nothing to react to here on its own."

### 8.5 The documenter's observations **[I]**

Things noticed while documenting that the chat did not say. They are numbered O1–O119 in the order
of the chat. The ones that bear on what the reported figures mean:

| theme | observations |
|---|---|
| **Two series of figures.** The served model does not reproduce the in-process model; the early smoke figures (0.28, 0.38, pool recall 0.7 and 0.5) and the reported ones are not comparable. | O70, O81, O109 |
| **Constants and results that hold by construction.** The ungrounded 1.0, the ungrounded abstention 0.0 and the gap are written into the final scripts, not measured; zero citation failures and zero unsupported-but-answered diseases follow from how the agent is built. | O29, O88, O96, O97, O102, O103 |
| **The alphabetical tail.** A drug the agent did not reason about is ranked by its id string; the agent's recovery figures on Stratum A, and its comparisons with the baselines, are shaped by that. | O52, O55, O77, O85, O90, O95 |
| **What "hallucination" names.** The grounded rate of about 0.25 is the share of picks the model declined to support. | O30, O91 |
| **Repeatability.** Shown for one cell re-run by the user; the mock ranker differs between processes; two full passes of the agent differ by one or two decisions per split; a bin edge counts one pick twice. | O25, O53, O60, O78, O94, O104, O105, O106 |
| **"At chance".** True of disease_cold; on the random split the agent and KGE are several times above the mock and the graph-RAG baseline. | O86, O98 |
| **What ran is not what was delivered.** Scripts live in another folder than documented; edits exist only on the box; one listed artifact comes from a shell block; a decision of the status document describes code that no longer exists. | O7, O37, O71, O73, O93, O110 |
| **Checks that were not made.** Whether zero-candidate abstentions are real (the counts match Phase B's); whether InChIKey matching can change anything; what the graph check covers; whether the C7 generation works on the served model. | O42, O46, O87, O99, O108 |
| **The three documents against the chat.** | O109–O115 |

| # | turn | observation |
|---|---|---|
| O1 | 0 | The user's first message names `RETRACERX_PHASE_C_STATUS_COMPLETED.md` as a project file — before Phase C had run. The reply opened the Phase A, Phase B and Phase D documents; no view of a Phase C document appears. Probably the Phase B document was meant. |
| O2 | 1 | The uploaded how-to (`ReTraceRx_PhaseC_Agent_Faithfulness_HowTo`) is never shown by a tool call; the reply cites it throughout ("The how-to pins \"Qwen 3.5-9B AWQ (INT4), Apache-2.0\""), so its text was in the assistant's context. Its content is not in the transcript and not in the project. |
| O3 | 1 | Check 6 of `c0_preflight.py` compares the relation read from `d1_meta.json` with the typed literal `DRG-DIS__INDICATION` — the literal the config's docstring says never to hardcode. |
| O4 | 3 | The parked files were moved, not edited: the two TxGemma scripts import `c0_config` through their own folder, and the serve script and compose file still name `phaseC/scripts/` and `phaseC/docker/` paths in their comments. Not touched again in the chat. |
| O5 | 9 | "the Compose spine (Neo4j + vLLM + app) is written" — the compose file of turn 1 has a vLLM and a Neo4j service and no app service. |
| O6 | 13 | The user wrote "phase 1"; the reply logs "ruled out in Phase A". |
| O7 | 14 | The traceback shows `/home/ec2-user/retracerx/scripts/c1_reasoner.py`: the Phase C scripts sit in the repository's `scripts/` folder on the box, not in `phaseC/scripts/` as the README and, later, the status document say. Every later command in the chat is `python scripts/c….py`. |
| O8 | 14 | The model id in the log is already `Qwen/Qwen3.5-9B`; whether by environment variable or by an edit of the default is not shown. (It matters at turn 27.) |
| O9 | 1, 7 | The torch build is written "2.13.0+CUDA13" in the README and "2.13.0+cu130" from turn 7 on. |
| O10 | 3 | One f-string in check 7 of `c0_preflight.py` v2 breaks a quoted string across two lines inside the braces — valid only from Python 3.12 on (the box has 3.12.13). |
| O11 | 21 | "Both are already wired in `c1_reasoner.py`" — true of lm-format-enforcer and outlines; xgrammar, which the config comment and the preflight name, would have raised an error in version 1. |
| O12 | 23 | "This keeps the backend whose `_gen_lmfe` path you've already validated." No run of that path had succeeded on the box. |
| O13 | 25 | At turn 17 the process-substitution form was the assistant's own first suggestion and the file its fallback; turns 19 and 21 then used the file only. Why the file form fails is never shown. |
| O14 | 31 | "When I rewrote the file for core scope, it went out with the `Qwen/Qwen3-8B` placeholder still in it" — that rewrite was turn 3, before the model was chosen; the loss came from the re-delivery of turn 27. |
| O15 | 33, 39 | "Second run was fast (5s vs 1m55s) because the weights were cached from the first pull." The slow run's own log shows nothing downloaded; the difference is reading from disk into memory. |
| O16 | 14 vs 20 | The preflight reported the lm-format-enforcer library present — importable as a package; its `transformers` integration fails only on first use. |
| O17 | 35 | The three C2 knobs are appended below the `__main__` block of `c0_config.py`; check 1 of `c2_smoke_agent.py` cannot fail (the ranked ids start with the reasoned drugs); the run lines in the reply say `python phaseC/scripts/…` while the box runs `python scripts/…`. |
| O18 | 35 | In `GroundedAgentRanker.rank` the tail is `ranked += [d for d in universe if d not in seen]` over a set: its order differs between processes unless string hashing is fixed. (Replaced by a sorted tail in C5.) |
| O19 | 15–33 | The installed versions of `transformers`, `accelerate`, `xgrammar` and, later, `langgraph` are never printed. `uv pip freeze > requirements-phaseC.lock` is advised at least six times and never shown run. |
| O20 | 43 | "Your working copy is only correct because you're setting `REASONER_MODEL_REPO=Qwen/Qwen3.5-9B` in the shell each session" — an assumption; the user had said at turn 30 that the default was replaced in the file. |
| O21 | 49 | The assistant replies although the message says "Don't respond."; it counts "the third time" at what is the fourth delivery with the placeholder (turns 27, 35, 41, 47). |
| O22 | 46, 50, 52, 108 | Four user messages are empty in the transcript; the replies quote results from them. Their content (pastes or attachments) is not recoverable. |
| O23 | 54 | The pasted entries have no `rationale` key, although the delivered code writes one (turn 53: "The assembled output keeps a `rationale` field"). No tool call removes it. Either the file on the box differs or the paste was trimmed. |
| O24 | 54 | `n_pool` is 20 — the ranking cap of Phase B (`TOP_K` 20) — where the smoke script's docstring speaks of Phase B's probe with "233 candidates / 296 paths". Half the pool is reasoned, half appended in retrieval order. |
| O25 | 55, 57 | "deterministic" is logged for the agent after a single run; no repeat run is shown before the vLLM work. |
| O26 | 51 | Whole-disease abstention tests the model's `supported` flags before verification. |
| O27 | 59 | First script the assistant executed rather than only compiled — against invented data and "a local stub for the shared hash, since `b5_serialize` isn't in this sandbox". The reply: "the verifier logic is unit-tested above". |
| O28 | 59 | The verifier's docstring says the shared function "normalizes" edge direction, "so re-deriving from the stored triples is the undirected check". That is an assumption about Phase B's code; the chat never tests it. (The Phase B record found the identifier is computed from the triples as written.) |
| O29 | 59 | The baseline has no path to cite, so the verifier can only return 1.0 for it: the gap measures the design, not behaviour. The reply says so: "that ungrounded 1.0 is **by construction**". |
| O30 | 59 | The grounded "pick-level hallucination" counts every reasoned drug that is not faithful — a failed citation and a declined support alike. An abstaining disease enters the mean as 0.0, and so does a baseline answer with no mapped name. |
| O31 | 59 | `edge_exists_undirected` matches nodes by `id` without a label. |
| O32 | 47 | "Top candidate was GLUTAMIC ACID — that's exactly the metabolite Phase B OB‑8 flagged": the first-ranked retrieved candidate for type 2 diabetes is a metabolite. |
| O33 | 61 | The run-order block mixes `python phaseC/scripts/c0_preflight.py` with `python scripts/…` for everything else. |
| O34 | 62 | All ten names the baseline gives for type 2 diabetes are licensed diabetes drugs: it lists known indications. The drug ids in the output are `CHEMBL1431`, without underscore; the preflight's toy path and the smoke prompt write `CHEMBL_1431`. |
| O35 | 65 | "Your JSON already has both fields per disease" — the file holds counts of hallucinated citations and of faithful picks; it does not store the `supported` flag, so the split follows only where no citation failed. |
| O36 | 69 | In version 2 of the evaluation the per-disease line prints "Ufree=1.00 Upool=1.00" as fixed text. "pool_recall" means two things: for the agent and the middle baseline the list is the whole retrieved pool, for the free baseline it is the at most ten mapped names. A baseline answer with no mapped name would enter the mean as 0.0. In `run_ungrounded_pool` the model's ids are not de-duplicated and the array has no upper bound. |
| O37 | 73, 89 | Two more edits handed to the user to make in `c3_faithfulness_eval.py`; the sandbox copy stays unchanged. Whether they were in the file for a given run cannot be seen (nothing prints them). |
| O38 | 74 | The retrieved pool holds a held-out true drug for none of the ten diseases; the graph-free model names one for seven of ten, at median best rank 1. |
| O39 | 75 | "The 0.7 is almost certainly circular/memorized, not novel repurposing" — a supposition; the strata of these hits are never computed in the chat. |
| O40 | 81 | "CHEMBL nodes use `CHEMBL1431`" is called "underscore-style" although it has no underscore. The Phase B contract says the graph id is the verbatim id "(underscore form)" — true of the disease ids (`MONDO_…`, `EFO_…`), not of the drug ids. |
| O41 | 83 | The reply says the 0.7 is "very likely **over**‑stated" and then describes under-counting ("recovery **under**‑counted"). |
| O42 | 85, 91 | InChIKey matching changes a result only where one molecule has both a CHEMBL node and a DrugBank node with the same key. Whether any of the 28 colon-form drugs has such a twin is never checked; the one-off of turn 91 shows only that the row carries a key. |
| O43 | 87 | The answer on training is argued, not checked: no Phase A or D artifact is opened. (A typo stands in the reply: "confirdmation".) |
| O44 | 84 | 784 is the number of rows of the disease_cold holdout positives — the figure the Phase B and D documents give. |
| O45 | 93 | "With n=10 your grounded 0.28 has a 95% CI roughly ±0.09". From the ten rates of §6.5: standard deviation 0.225, standard error 0.071, so about ±0.14. |
| O46 | 93 | "the reconciliation works: `DRUGBANK:DB06655` now carries an InChIKey, so that pick will match its CHEMBL holdout counterpart." That a CHEMBL counterpart with the same key exists is not shown. |
| O47 | 94 | Both smoke runs write `data/phaseC/c3_faithfulness.json`: the random run replaced the disease_cold result. DOID_1947 is in both samples, 0.60 on disease_cold and 0.50 on random. The KGE entity count differs by split (190,284 and 190,490). |
| O48 | 94 | On the random split too, the top 20 hold the true drug for none of the ten diseases; turn 75 had expected otherwise there. |
| O49 | 95 | The evaluation's `--mode plus_true` default has no effect on its recovery column: the Phase B tool takes no mode. |
| O50 | 98 | Phase B's own recall figure ("pool_recall", any rank) was measured on the whole retrieved pool, not on the top 20 the tool returns; the recall column of this evaluation is the stricter question. |
| O51 | 105 | The list of what is left has no C4 and no C6: the constraint (C4) is the guided citation list already built, and the baseline (C6) came with C3 at turn 59. |
| O52 | 107 | With the sorted tail, every drug the agent did not reason about is ranked alphabetically by id. A true drug outside the retrieved 20 — the usual case — gets the rank of its id string among about 1,565. Recovery figures for such drugs measure the alphabet. The older class of the same name in `c2_agent.py`, with the unsorted tail, stays in that file. |
| O53 | 107 | The `--sanity` check calls `rank()` twice in one process; the second call is served from the cache, so "det=True" shows that the covering step repeats, not that the model does. |
| O54 | 109 | "But **C also exposes a real bug in your `_cover`** that you must fix:" — the two points that follow end "Keep it" and "no change needed. Confirmed correct."; no bug is named. |
| O55 | 109 | "an unreached true drug gets a **deterministic mid-pack rank** (alphabetical position in ~1,565). That's fine for MRR/Hits (it's a ceiling miss either way)" — it is not a miss: the drug has a rank, which enters the reciprocal-rank mean and can fall inside the top 10 for an early id. |
| O56 | 110 | The box session runs inside tmux and long outputs are cut — a likely reason for the partial pastes and the empty messages. |
| O57 | 114, 116 | `d4_harness.py` and, later, `b4_rank.py` reach the assistant as attachments; their text is not in the transcript. |
| O58 | 115 | "Net: C5 is a two‑line import edit" — the snippet has three lines. The middle baseline drops out of the harness path here without a remark. The sandbox copies of the three C5 files are not changed at this turn. |
| O59 | 103 | The project's Phase D status file is `RETRACERX_PHASE_D_STATUS.md` at this point (also at turns 1, 204, 207). |
| O60 | 116, 122 | The mock ranker gives MRR 0.0025 through the harness and 0.0046 through the runner — the same ranker, split and mode in two processes. Turn 117 had called 0.0025 "exactly the Phase D random‑chance floor (D3/D8)". The mock ranker is not repeatable across processes. |
| O61 | 117 | The reply describes the inside of `b4_rank.py` (its hardcoded weights, its `_cfg()` override). "split threading … proven correct — from your own logs" rests on the two KGE entity counts, which show that a different model was loaded per split, not the whole chain. |
| O62 | 119 | "So your instinct about the global‑vs‑per‑split weights was already anticipated and parked by Phase B." The user had not raised per-split weights in this chat. |
| O63 | 133 | "the MVP’s core - agent, verifier, harness wiring - is functionally complete and correct" — no harness cell with the agent had completed. |
| O64 | 134 | The attached "synthesized set of points from the status documents" is not in the transcript and is not a project document; from here on the replies call it "the synth" and quote it. The question whether 217 positives are enough comes from it ("the synth flags this"), and turn 139's sentence is the one the user later quotes in the A8 chat. |
| O65 | 135 | "We've been foregrounding random." — the chat had run disease_cold first and the random split once. "guided decoding constrains `drug_graph_id` to the retrieved candidate enum" — true of the first agent only; since turn 51 there is no drug field. "Determinism — greedy (temp 0)" — the in-process path sets no temperature. |
| O66 | 137 | `generate_text` is named as an existing method; `c1_reasoner.py` gets it at turn 147. |
| O67 | 139 | "currently ~217 total, splitting to n≈24–38 per split": 217 is a count over the whole gold set; each split has its own holdout, so 217 does not divide into the three Stratum-A counts (38, 31, 24). |
| O68 | 141 | "0 when unranked/missed" holds for abstentions only; with the sorted tail an unretrieved true drug has a rank. |
| O69 | 129 | The kernel install proposed here is never reported tried. |
| O70 | 147–168 | The served model does not give the in-process model's outputs. The smoke rationale differs from turn 32's; for type 2 diabetes the candidate citing paths `p_ff35ba4e05` / `p_4be5b164f6` gets confidence 0.65 (0.6 in-process, turn 54) and the one citing `p_b654eae567` / `p_8eadf763cc` gets 0.85 (0.8 in-process). Same weights and precision, another decoding stack, thinking switched off. The figures of turns 54–94 and the figures from turn 166 on are two measurement series. |
| O71 | 165 | The three request-body edits exist only on the box. The `c1_reasoner.py` the assistant delivered at turn 147 — the last delivery of that file — would send `guided_json` and get prose back from the pinned image. |
| O72 | 147 | The call log stores the prompt's length, not the prompt, and the schema's property names, not its allowed values: a logged decision cannot be tied to a disease or a drug from the log alone. |
| O73 | 147 | The serve script is delivered under `stretch/S1_serving/` although it is now on the core path; on the box it runs from `scripts/` (turn 152). |
| O74 | 159 | "In current vLLM, guided decoding is on by default"; "newer vLLM ignores unknown body fields" — guesses about the installed build; the second proved true of `guided_json` itself. |
| O75 | 165 | "This is also why the transformers backend was slower and verbose" — in-process, the grammar forced JSON from the first token; no paste shows thinking text there. |
| O76 | 167 | "~31 diseases × up‑to‑REASON_TOP_K calls" — the cell runs the agent on every holdout disease of the split (134); 31 is the number of Stratum-A pairs. |
| O77 | 167 | A mean reciprocal rank of 0.0018 on Stratum A is about 1/560: ranks in the hundreds, which is what the alphabetical tail gives a drug the agent never saw. |
| O78 | 169 | "Real reasoning happened." — the three decision lines in the log are from the one-disease smoke test at 04:34 UTC, not from the harness cell. The determinism statement rests on the user's sentence "re-run for determinism outputs the exact same" and one JSON. |
| O79 | 171 | The paired script was run in the sandbox on ten invented rows (after an install of polars there). Its closing advice on enlarging the holdout is fixed text chosen by one test (any discordant pair or none). |
| O80 | 158, 168 | The only dates in the chat: a container log line "08-04 03:27:23" and call-log timestamps of 2026-08-04 04:24–04:34 UTC. Everything before the vLLM work is undated. |
| O81 | 186 | The eight diseases of the smoke run are the first eight of the ten of turn 64 (both scripts take the first n ids in sorted order). In-process these eight gave 0.20, 0.60, 0.10, 0.00, 0.20, 0.50, 0.30, 0.60 — mean 0.3125, 55 of 80 picks faithful; on vLLM they give 0.1625, 67 of 80. The change of serving stack moved 12 of 80 decisions from unsupported to supported. |
| O82 | 172 | Hits@10 0.0526 of 38 is two pairs, 0.0263 is one. The KGE ranker's registry key is `kge`, its name `kge_rotate`: the JSON is named by the name, the CSV by the key. |
| O83 | 173 | "earlier you ran KGE on disease_cold" — no such run is shown before this turn. |
| O84 | 178 | "stratum=all" includes the unreachable pairs (784 and 732 are the full counts), which have no rank for either system. |
| O85 | 181 | "The pooled \"KGE beats agent\" from before is now explained and dismissed." It is a measured result — over all pairs KGE ranks held-out drugs far better than twenty retrieved drugs plus an alphabetical tail — set aside as not the question. The test proposed at turn 179 (a larger pool, re-run) was not run. |
| O86 | 181 | "both at chance": on the random split the mock ranker's Stratum-A MRR was 0.0025 and 0.0046 (Phase D's document: 0.0037); the agent and KGE have 0.0285 and 0.0282 — several times the mock's. On disease_cold 0.0018 and 0.0036 are at the mock's level (0.0033 in the Phase D document). |
| O87 | 185 | The graph check passes silently with nothing checked if the driver is missing or no path is found. It samples the retrieved paths of the same five diseases with the same seed in every run — not the paths the agent cites, and not other diseases. |
| O88 | 185 | In version 3 the ungrounded figure is not measured: the summary writes `"mean_pick_hallucination": 1.0` and the gap as 1.0 minus the grounded mean; the printed line "(by construction)" is fixed text. The baseline is still run for every disease. |
| O89 | 185 | The middle baseline built at turn 69 at the user's request is now in no evaluation path. The hand edits of turns 73 and 89 are superseded by the rewrite. The agent can abstain (an empty list); the graph-RAG ranker never does. |
| O90 | 186 | Agent 0.0018 against graph-RAG 0.0019 on Stratum A: the two orders differ only in how the retrieved twenty sit above the same alphabetical tail. |
| O91 | 187 | The grounded rate is now read as declined support ("it's **all calibration, zero hallucination‑by‑fabrication**") and still reported under the name hallucination ("hallucination 0.16 vs 1.0"). |
| O92 | 189 | "Neo4j up, vLLM container up and healthy, both models loaded." — one model is served; the KGE models load in-process. Block 4 as written cannot print DETERMINISTIC after Block 1: it compares a per-query file holding three splits with a re-run holding one. |
| O93 | 191 | `data/phaseC/paired/paired_summary.csv` is made by a shell block that scrapes printed text, not by a script. Its `discordant_total` adds the discordant counts of k = 1, 3 and 10, so one pair can be counted three times (random against KGE: 3 = 1 + 1 + 1). The file has no McNemar p-value, though the status document describes it as "paired ΔMRR + McNemar per (split, baseline)". |
| O94 | 192 | Random against KGE: interval [−0.0287, +0.0354] here, [−0.0293, +0.0360] at turn 180 — same pairs, same seed. The per-query files had been re-made in between; a changed row order changes which pairs a resample draws. |
| O95 | 193 | The three "yes" rows are treated alike ("a parsing/degenerate artifact"), but drug_cold against the ungrounded baseline has one discordant pair and Δ −0.0032 [−0.0088, −0.0003]. Where there is no discordant pair, the near-constant difference arises because both systems leave an unretrieved true drug in the same alphabetical tail, pushed down by the number of drugs each puts ahead of it. |
| O96 | 193 | "100% of its citations verify": the decoder can only write one of the drug's own retrieved path ids, and the verifier recomputes each id from the same stored triples. Zero failures is what the construction guarantees; it tests the plumbing. |
| O97 | 193 | "the gap" of 0.74–0.77 is the constant 1.0 minus the share of picks the agent declined to support — which the same reply says is "**calibration, not hallucination.**" |
| O98 | 181–193 | "All at chance" fits disease_cold. On the random split the agent's and KGE's Stratum-A MRR (0.0285, 0.0282) are well above graph-RAG's 0.0110 and the mock's level. |
| O99 | 195 | The docstring of `c7_generate.py` says the agent's top-1 candidate is explained; the code takes the first faithful drug in retrieval order, not the one with the highest confidence. `generate_text` on vLLM sends no switch for the model's thinking mode (the hand edit of turn 165 touched `generate_json` only), so the explanations may come back as thinking text — untested, since C7 never ran. The worksheet shows a drug name taken from the retrieval contract for one system and from the model's own wording for the other. |
| O100 | 195, 198 | Turn 195 has the project owner score the worksheet ("you score"); the user's turn 198 speaks of "domain expert blinded scoring". |
| O101 | 197 | "So nothing was lost" — the agent's normal output carries no explanation per candidate; explanations exist only through the separate, unrun C7 generation. "(and vLLM's guided decoding)" does not enforce string length: observed in-process only. |
| O102 | 199 | In C8 the ungrounded figures are constants in the report (`"ungrounded_abstain_rate": 0.0`, `"ungrounded_pick_hallucination": 1.0`); the baseline is still run for every disease and only its pick count is kept. The cause of an abstention is read from the wording of the agent's reason text. C8 is a third full pass of the agent over each holdout (after the harness and the faithfulness run). It has no intervals. |
| O103 | 200 | `no_support` is 0.0 on every split by construction: a disease that does not abstain has at least one supported pick, and a supported pick cannot lose its citation. |
| O104 | 200 | The bin counts add up to one more than the picks on every split (1,291 / 2,734 / 3,282 against 1,290 / 2,733 / 3,281). The bin edges are built as `lo + 0.2`; in floating point 0.4 + 0.2 is 0.6000000000000001, so a confidence of exactly 0.6 falls into both "[0.4,0.6)" and "[0.6,0.8)" (tested). One pick per split is counted twice. |
| O105 | 192, 200 | The faithful picks implied by the bins are 976 / 2,102 / 2,441; with the doubly counted pick removed (it lies in a bin that is all faithful) C8 has 975 / 2,101 / 2,440 faithful picks. The faithfulness run of turn 192 printed 976 / 2,099 / 2,438. The two full passes therefore differ by one or two decisions per split out of thousands. Pick counts and abstention totals (3 / 17 / 21) agree. Not noticed in the chat; the per-pick dump would settle it. |
| O106 | 201 | "**Reaggregate is byte‑identical** to the live run — determinism holds through the C8 pass too." The re-aggregation reads the dump the live run wrote: it shows that the summary is a pure function of the dump, nothing about a second model pass. The comparison above points the other way, slightly. |
| O107 | 201 | Two slips: "`no_support=0.0` on disease_cold because those 6/8 `no_faithful_support` cases *abstained*" (the 6 and 8 are on random and drug_cold); "`zero_candidate` (3/11/13, matching your earlier abstain counts)" (the earlier counts 3 / 17 / 21 match the totals of both causes). |
| O108 | 200 and the Phase B status document | The zero-candidate abstentions — 11 (random), 3 (disease_cold), 13 (drug_cold) — equal the numbers of diseases with zero candidates that Phase B measured per split with its metapath configuration loaded and no failure. Equal counts, identity of the diseases not compared: a strong sign that these abstentions are the known empty-retrieval diseases and not a new silent fallback. Nobody in the chat made this comparison; the check asked for at turn 201 ("confirm one") was not done. |
| O109 | 203 | The status document against the chat: (a) "FP16 keeps outputs numerically consistent with the in-proc transformers runs" — the two series differ (see the observation at turn 186); (b) "vLLM FP16 confirmed byte-identical cross-process" rests on the user's one re-run of one cell (turn 168); (c) "Lockfile `requirements-phaseC.lock`" is listed as existing, never shown written; (d) the scripts are listed under `phaseC/scripts/`, the box runs them from `scripts/`; (e) the changelog's "2026-08-04 → 08-05": only 4 August is evidenced, and everything before the vLLM work is undated; (f) "≈ **18.1 GB** resident" is the 18,152 MiB of turn 132 divided by 1,000; (g) the T2D probe "deterministic across two invocations": the agent ran twice on that disease (turns 54, 56), and the two outputs were never compared; (h) "44/43/47 sampled path edges": the output counts paths. |
| O110 | 203 | D-C10 in the status document says recovery "is matched on **InChIKey**" and names `c3_faithfulness_eval.py` and `c6_ungrounded.py`. The InChIKey matching existed only as the user's hand edit of turn 89 in the second version of the evaluation; the rewrite of turn 185 removed recovery from that script, and no other delivered file contains it. The reported recovery figures come from the harness, which matches drug ids. |
| O111 | 203 | §C-3 of the status document speaks of the baseline's "Stratum-A recovery (~0.5–0.7 in the earlier standalone check)". Those were pool-recall figures over ten diseases of all strata (turns 74, 94), in the in-process series. E-C8 and, in the addendum, D-D25 say the agent "ranks its top-20 pool": it reasons over the first 10 of 20 retrieved; the other 10 follow in retrieval order. |
| O112 | 203 | Only the Phase B status document was opened before writing; the Phase A document the user also named was not ("if your Phase A uses a §9, add it for parity"). "Stages complete" lists C4, which never appears as a step of its own in the chat: it is the citation list enforced by guided decoding since turn 35. |
| O113 | 205–208 | "No." — the assistant can read the project folder and cannot write to it; the write-back then comes as a separate file. Turns 207 and 208 are two assistant turns in a row. "Read fully." — the tool calls shown print lines 1–60 and 183–271 of the uploaded document and 80 lines of pattern matches. |
| O114 | 208 | In the addendum: the mock row (0.0037 / 0.0033 / 0.0014) is Phase D's, not measured here; "(harness byte-identical, D-D9/D-C9)" cites D-D9, which in the Phase D register is the early-stopping decision — the harness decisions are D-D16 and D-D17; "Same verifier … applied to both systems" — since turn 185 the ungrounded figure is a constant; "~2.6×" on the random split rests on one discordant pair. |
| O115 | 210 | In the report: "**Every one of the ~7,300 grounded citations verified.**" — about 7,300 is the number of picks; citations exist only on the 5,513 supported picks, and their number was never printed. "Mock — a deterministic shuffle" — not repeatable across processes here. "every 95 % CI spanning 0.5" for the Phase D discrimination test — the Phase D document's own table has one interval entirely below 0.5 (random, full set: [0.400, 0.475]). "zero paired discordance at any k" — at k = 1, 3, 10. "~94–96 % of held‑out positives are removed indication edges" is not a figure of this chat (Phase A: 94.5 % over the gold set; Stratum B is 91.8–93.9 % of the three holdouts). The report does not say that the in-process figures differ from the served ones. |
| O116 | 212, 216 | "No." answers a negatively put question again; the user's next message shows how it was read. "D8 — agent error columns populable": no such table was produced. |
| O117 | 217–218 | The D3 re-run is not in this chat: no command and no output, only the user's summary. Turn 218 adds a mechanism the user did not state ("the leak only ever adds genuine known‑true drugs to the filter") and has a slip: "Worth nothing in the report's methods/limitations" for "worth noting". |
| O118 | 219–220 | "The five checks each address a distinct failure mode" — four bullets follow. "correctly `(okg_drug_id, okg_disease_id)`‑keyed" — the paste names no key columns. Only the disease_cold count is compared with a frozen value in the output ("== frozen ✓"). |
| O119 | 220 | The chat ends on the assistant's turn. After turn 203 no document is re-issued: the status document still says "Next … proceed to C9/C10 writeup", and neither the addendum nor the report takes in the two closures. |

### 8.6 Errata and log numbering

The Phase C status document (turn 203) has an errata register E-C1 … E-C9, a failure log of six
entries and eight interpretation call-outs C-1 … C-8. This record's labels F1–F11 (§8.1) and
O1–O119 (§8.5) are the documenter's.

| status document | its subject | in this record |
|---|---|---|
| E-C1 | The how-to scoped vLLM serving and AWQ as core | §8.3, turn 1 → 3; §7.1 (scope) |
| E-C2 · failure C1-2 | `transformers` too old for the model type | F1 |
| failure C1-3 | The torch tag cannot be resolved | F2 |
| failure C1-4 | `accelerate` missing | F3 |
| E-C3 | lm-format-enforcer import error; xgrammar | F4; §7.1 |
| E-C4 · failure C1-1 | String length not enforced; truncation | F6 |
| E-C5 · failure C2-1 | vLLM: a removed flag, an ignored request field, thinking text | F9, F10; §7.1 |
| E-C6 | Mixed-form node ids | §8.3, turns 63, 77 → 81; §7.1 (D-C10); O110 |
| E-C7 | The standalone evaluation as a second evaluation path | §7.2 (turn 135); §7.1 (D-C13) |
| E-C8 | The all-strata comparison with KGE as an effect of the tail | §8.3, turn 109 → 179; O85 |
| E-C9 | The un-accelerated attention path | F8 |
| failure C5-1 | The per-query CSV overwritten | F11 |
| — | Re-delivered files revert hand edits | F5 — not in the status document |
| — | The first C5 driver assumed the harness's call shape | F7 — not in the status document |
| C-1 … C-8 | Interpretation call-outs | §5.2 (map); remarks in O109–O111 |
