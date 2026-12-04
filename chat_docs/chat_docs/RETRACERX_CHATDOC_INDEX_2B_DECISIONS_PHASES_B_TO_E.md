# ReTraceRx — Index to the conversation records — Part 2 of 7: every decision — file 2B: Phases B to E

**What this file is.** The continuation of Part 2 of the index: the decision tables of Phases B,
C, D and E. How to read the tables — where the rows come from, what the columns mean, what a
reference inside a cell points to — is said in §1, in file 2A. Part 1
(`RETRACERX_CHATDOC_INDEX_1_START_HERE.md`) explains the project and the words used here.

**Part 2 is in three files.** Section numbers run through all three, so "Part 2 §9" means the
same place wherever it is cited.

| file | sections |
|---|---|
| `RETRACERX_CHATDOC_INDEX_2A_DECISIONS_OVERVIEW_PHASE_A.md` | §1 how to read this part · §2 the decisions that shape everything else · §3 the decisions the user made · §4 Phase A, record by record |
| `RETRACERX_CHATDOC_INDEX_2B_DECISIONS_PHASES_B_TO_E.md` (this file) | §5 Phase B · §6 Phase C · §7 Phase D · §8 Phase E |
| `RETRACERX_CHATDOC_INDEX_2C_HANDOFFS_CHOICES_NOTES.md` | §9 hand-offs and contracts · §10 the smaller design choices · §11 notes on the status documents' registers |

---

## 5. Phase B — retrieval (record B, §7.1)

| ID | decision | decided by | later status |
|---|---|---|---|
| D-B1 | **The retrieval contract, version 1.0, is an interface frozen before B2–B5 are written.** Over the how-to's shape it adds a version, `link_score` and `alternatives`, a composite `score` with `rank`, a `kge_score` that may be null, the split into graph id and display CURIE, and `sources` always as a list. | Assistant proposed (turn 11); **user** accepted (turn 12): "Use this as the retrieval contract shape going forward." | Pinned by Phase C ("retrieval contract **v1.0**"). |
| D-B2 | **A disease that exists as two nodes is returned with the second as an alternative; nothing is merged.** | **User**, turn 24: "Let us go with option 1." | Phase C doc does not mention alternatives. |
| D-B3 | **The link key is the node's `id` as stored; the CURIE is for display only.** Both are carried everywhere. | Assistant, turn 1. | — |
| D-B4 | **Surfaces = name + exact synonyms + `concept_names` + `snomed_full_names`; broad, narrow and related synonyms are dropped.** | Assistant proposed (turn 19); **user**: "yes" (turn 20). | — |
| D-B5 | **OBA nodes are left out of the dictionary.** | Assistant, turn 1. | — |
| D-B6 | **Three layers: exact, then fuzzy, then embedding;** the score reflects where the surface came from (1.00 / 0.98 / 0.95), fuzzy at most 0.95, embedding = cosine. | Assistant, turn 29. | — |
| D-B7 | **An embedding match below 0.85 gives no link; the candidates go into `alternatives`.** | Assistant, turn 29. | Thresholds never tuned (§9 #9). |
| D-B8 | **`link_entity` returns the contract's whole `query_disease` block,** not the how-to's pair of CURIE and score. | Assistant, turn 29. | Phase C uses `b6_tools.link_entity`. |
| D-B9 | **The metapath is built from the types found in the store, never from the how-to's names; an empty metapath stops the script.** | Assistant, turn 35. | See §8.5 #13: the guard did not stop the run of turn 66. |
| D-B10 | **The metapath is an explicit list of composite types.** | Assistant, turn 63. | — |
| D-B11 | **Two hops for the MVP; three hops deferred.** | Assistant ("for this B7 pass", turn 115); the user set the value and ran (turns 116–120). | Phase C doc: recovery "is retrieval-bound; the lever is 3-hop"; deferred to the next iteration. |
| D-B12 | **Edges are walked in both directions; paths must end on the reachable whitelist (1,565).** | Assistant, turn 35. | Phase C doc: whitelist = 1,565. |
| D-B13 | **Hubs: degree ≥ 3,000, never a drug or a disease.** | Assistant, turn 35; kept at turn 73 ("**3,000 looks fine after all.**"). | — |
| D-B14 | **`score_pair` is Phase D's trained model for the split in question; it is never retrained; no score if a node is outside its vocabulary.** | Phase D; taken over at turn 77. | Phase C doc: "`kge_score` inherited from the B4-ranked contract (no live re-score)". |
| D-B15 | **Score = weighted sum of normalised KGE score, support and specificity; weights 0.2 / 0.4 / 0.4 for `disease_cold`; "Provisional".** | **Assistant**, turn 91 ("I picked 0.2/0.4/0.4"). The user placed the file (turn 92); no word of acceptance. | Phase C doc, open item OB-C3: the file "holds the disease_cold set (0.2/0.4/0.4)"; "`random` may warrant restoring KGE weight (not at chance there)." |
| D-B16 | **Specificity of a path = that of its rarest edge type (inverse frequency from the A3 type table), halved for the four ADME types, times 2 / hops.** | **Assistant**, turn 89, in the same reply that raised the question. The ADME tier: assistant proposed (turn 73), **user**: "Yes, drop ADME edges to second tier" (turn 74). | — |
| D-B17 | **Support = number of distinct sets of intermediate nodes, capped at 5.** | Assistant, turn 77. | — |
| D-B18 | **One function, `compute_path_id`, makes the path identifier; Phase C imports it.** | Assistant, turn 95. | Phase C doc: "shared `compute_path_id` (imported, never reimplemented; D-B18)". |
| D-B19 | **Triples are written in path order, disease first, with the composite type; a verifier must match edges in either direction.** | Assistant, turn 95. | Phase C doc: "UNDIRECTED (D-B19)", plus a sampled re-check against Neo4j. |
| D-B20 | **Sources are joined from `canon_edges/<LABEL>.parquet`.** | Assistant, turns 35, 95. | — |
| D-B21 | **The tools are deterministic, cached for the life of the process, and logged; what they return is read-only.** | Assistant, turns 103, 109. | Phase C consumes `b6_tools.{link_entity, retrieve_candidates}`. |
| D-B22 | **Metrics: pool recall and recall@K, over all positives and over the reachable ones; the graph-independent cut is the headline.** | Assistant, turn 103; the stratum cut at turn 123. | Phase D doc measures recovery on its own cut: `plus_true`, Stratum A n = 38 / 31 / 24 (§12.3 R8). |
| D-B23 | **APOC sits in a plugins folder bound from the host, on a container made from the stock image.** | Assistant, turns 47–55; the user ran the commands. | — |

---

## 6. Phase C — the agent (record C, §7.1)

This table has another layout than the others: the Phase C status document groups several rulings
under one number, and the chat took decisions the status document does not number. The first
column gives the status document's number where there is one; "user" marks a ruling of the user
that the register does not carry. Who decided is said inside the third column.

| status-document id | turns | decision, who made it, what was set aside |
|---|---|---|
| D-C1 scope | 2–3 | Serving optimisation (vLLM) and quantisation = stretch S1; TxGemma property tool = stretch ablation; core reasoner = Qwen 3.5-9B through plain `transformers`, FP16, in the data environment. Decided by the USER at turn 2 against the turn-1 deliverable ("Let's stick to the core work for phase C and after completion of MVP look to add S1."). Alternative (built at turn 1, parked): AWQ INT4 model on a vLLM server + TxGemma pre-computation. |
| D-C1 model | 4–5 | Model = the chat ("instruct") release `Qwen/Qwen3.5-9B`, not `Qwen/Qwen3.5-9B-Base`, Ollama or ModelScope. Recommended by the assistant; reasons: the prompts are instruction-style; Base has no chat template; guided JSON "constrains shape but doesn't teach instruction‑following"; Ollama "bypasses the core design". The plan's "base + prompting first" is kept "as a fallback experiment". Adopted by the user (turn 14's log loads `Qwen/Qwen3.5-9B`). |
| user | 12–13 | Temporal holdout is ruled out ("temporal holdout is a no go, this was found in phase 1."); S3 reduces to the TxGemma-Chat reasoner ablation. Not in the status document's register. |
| D-C2 | 1 | The indication relation's spelling is derived per consumer: KGE hyphen form read from `d1_meta.json`, Neo4j form by `to_neo4j_type()`. In `c0_config.py` from its first version. |
| D-C14 seed | 1 | Greedy decoding and one seed, 20260727 ("project split seed, reused for reproducibility"). Turn 3: "Greedy transformers decoding is a STRONGER determinism guarantee than a batched server". |
| E-C3 | 26 | Guided-decoding library = xgrammar. Decided by the USER ("I'd rather do option B.") against the assistant's recommendation ("Recommendation: **use Option A now**", a shim that re-exposes the moved symbol for lm-format-enforcer). Other alternative: outlines. Implemented turn 27; first worked turn 28. |
| D-C3 | 35 | The faithfulness constraint is built into generation: the citation field of the guided JSON can only take path identifiers that were retrieved (from turn 51: only the paths of the drug in question). Alternative named in the status document, reject-and-regenerate: its function `self_correct` was written at turn 59 and is called by nothing. |
| D-C5 | 51 | Reasoning is per candidate: one small object per drug, not one array for the whole ranking. Decided by the assistant after three truncations ("Three truncations in a row on the same node is the signal to stop tuning the budget and change the design."). Reasons given: it "tightens each drug's citation enum to its OWN paths, and keeps one bad generation from losing the whole ranking". Alternatives tried and dropped: a larger token budget (turn 41); fewer candidates with bounded fields (turn 47). |
| D-C4 | 53 | No free-text field in any guided object: "**drop the rationale from the constrained decision object.**" The rationale is deferred to C7 ("the rationale is interpretability, which C7 generates only for its ~30–50 sampled explanations"). |
| D-C6 part | 59 | One verifier for both systems; a citation is real iff the path was retrieved and its identifier re-derives through the shared `compute_path_id`, imported from Phase B, never reimplemented. |
| D-C10 | 81–89 | Drug node ids come in two forms (CHEMBL ids; 28 of the 1,565 whitelist drugs with a colon-form DrugBank id). "treat the verbatim node id as the key and never normalize colons." Recovery is matched on InChIKey. Alternative proposed at turn 77 and dropped at turn 81: rewrite the colon as an underscore. |
| D-C8 | 102–103 | `plus_true` is the harness's construct: universe = the true drug plus the 1,565 whitelist drugs; the retriever's `k` does not bound it. Raised by the USER ("this was an intentional decision, check status document for B and D."). Consequence: `k` stays at its Phase B default 20; the `RETRIEVE_K` knob proposed at turn 101 is not built; the recovery column of the standalone evaluation is "a sanity signal, not a reported recovery metric." |
| D-C7 | 107 | A ranker orders the universe the harness hands it and never retrieves a universe of its own; full coverage by `sorted(universe − ranked)`; an abstention returns `[]`, which the harness scores as a miss (confirmed turn 109: "do not set `ABSTAIN_FULL_COVER=1`"). |
| D-C9 | 120–121 | The Phase D harness file is not edited. A runner, `c5_run.py`, replaces the two placeholder entries of the harness's registry at run time and calls the harness's own `main()`. Prompted by the USER's question (turn 120). Reason: "it's a **frozen Phase D artifact**, and making it `import` Phase C code … inverts the dependency direction (Phase C consumes Phase D, not the reverse)." Alternative dropped: the three-line edit of turn 115. |
| user → OB-C2 | 118 | Raising the retrieved pool for the capability run is deferred: "Log Raise the retrieved pool for the capability run as a point to circle back to post MVP, in the improvement iters". The MVP runs at 20. |
| user → OB-C8 | 142 | The holdout is not enlarged now: "in phase C I'd rather do a dry run for both reciprocal-rank delta and for hits@k delta for the 217 (minus unreachable) to gauge discordance, before carrying out the more expensive holdout enlargement." |
| user + assistant | 144–146 | The serving half of stretch S1 is pulled forward, before the evaluation fixes, for throughput: "Would a vLLM implementation before the fixes be more efficient?" — "Yes." |
| D-C1 backend | 147 | One interface, two backends (`transformers` in-process, `vllm` over HTTP); the served model is FP16, not AWQ: "so numbers stay consistent with your transformers runs (AWQ stays as the S1 benchmark)". "this is the S1 serving pull‑forward, not the S1 *deliverable*". |
| E-C5 | 161 | The vLLM image is to be pinned by digest: `vllm/vllm-openai@sha256:ffb2d59b1c059a5bd8d781320c9f5189de8293693b7d95da54befddaa54abf52`. An instruction; the edit of the serve script is not shown. |
| E-C5 | 165 | Structured output on vLLM through `response_format` of type `json_schema`, with the model's thinking switched off (`enable_thinking` False): "Worth a line in the Phase C env decisions". |
| D-C14 log | 147 | Every generation is logged to `logs/c_reasoner_calls.jsonl`. |
| D-C12 | 183–185 | A graph-RAG ranker — the retrieved pool in Phase B's order, no reasoner — is the fair within-pool baseline: "agent vs graph_rag share the exact same retrieved pool and tail behavior, so the delta is purely \"does LLM reasoning re‑order better than B4's score\"". |
| D-C11 | 185 | One rank-derived pseudo-score, 1/rank, for every non-KGE system where a score is needed. Defined; not used in the chat. |
| D-C6 third check | 184 | Decided by the USER: "1. sampled assertion, but sample often". Alternative offered at turn 183: a hard gate on every citation. Built as a seeded quarter of the retrieved paths of the first five diseases, checked at the start of every evaluation run. |
| D-C13 | 184 | Decided by the USER: "2. keep the grounded‑vs‑ungrounded hallucination gap over the full holdout instead of a sample". With it: no second evaluation path (recovery only from the harness); unfaithful picks split into `unsupported` and `citation_failure`. |
| OB-C8 | 180–181 | The holdout is not enlarged: on disease_cold Stratum A the paired dry run shows no discordant pair at any k — "This is the answer to your original question — **do not enlarge the holdout for disease_cold.**" |
| user → OB-C1 | 198 | C7 is deferred: "Made the decision to defer the domain expert blinded scoring to the next iteration.  Would make more sense to do this when the graphrag-agent is surfacing candidates better than chance." The scripts stay, unrun. |
| user | 209 | The deferral of the plausibility scoring will be stated in the report: "Yup, will be sure to state the deferral explicitly in the report." |
| user → Phase D record | 217 | "mark ED9 RESOLVED, no restatement of any D3/D4 number needed." |
| → Phase D record | 219–220 | ED10-cand RESOLVED — the assistant's reading of the check output the user pasted; new status line given at turn 220. |

How the fourteen register entries map onto the rows above: D-C1 — three rows (scope, model,
backend); D-C6 — two rows (the shared identifier function; the sampled graph check); D-C14 — two
rows (seed and greedy decoding; the call log); the others one row each. E-C3 and E-C5 are errata in
the status document whose content is a decision.

---

## 7. Phase D — baseline and evaluation (record D, §7.1)

The number in brackets after each ID is the line of the project's Phase D status document on which
the decision stands. D-D24 to D-D26 are not in this table: they were not made in the Phase D chat
(§11).

| ID | decision | decided by | later status |
|---|---|---|---|
| D-D1 (line 95) | The KGE baseline is trained with the training-split indication edges, rebuilt from the removed-edges file; the agent's graph stays stripped. | How-to; assistant, turn 3. | Stands. |
| D-D2 (96) | The relation string is derived from the file, never typed in. Result `DRG-DIS__INDICATION`. | Assistant, turn 3; user's question, turn 4. | Stands. Phase B reads `ind_relation` from `d1_meta.json`. |
| D-D3 (97) | The disease collapse is applied to the rebuilt indications before the split. | Assistant, turn 3. | Stands. |
| D-D4 (98) | Exclusion by split: listed pairs for `random`; every edge of a held-out drug or disease for the cold splits. | Assistant, turn 3 ("One judgment call I made"); explained at turn 7; not contested. | Stands. |
| D-D5 (99) | Inverse triples are created on the training set. | How-to; assistant, turn 3. | Stands. |
| D-D6 (100) | The two "unscoreable" populations are kept apart; D3 applies the reachability ceiling by whitelist membership. | Assistant, turns 13, 15. | Row unchanged. The method named in it was replaced at turn 63 by the per-drug table (§8.5 O34). |
| D-D7 (101) | The A8 ceiling is read from `holdout_unreachable_by_split` (counts). Random 20, drug_cold 16, disease_cold 23. | Assistant, turn 13, after the check of turn 12. | Stands. |
| D-D8 (102) | One RotatE model per split, from the saved D1 sets; dimension 256, Adam 0.001, one negative per positive, seed 42. | Assistant, turn 21. | Stands. |
| D-D9 (103) | Early stopping on 5,000 triples carved from training; ceiling 300 epochs, patience 3, every 10 epochs, relative delta 0.002. | User's question (turn 22); assistant, turns 23–29. | Stands. A wrong reference to "D-D9" came into the document later with the Phase C addendum (§12.3). |
| D-D10 (104) | The trained model is the one artifact reused as Phase B's `score_pair` tool. | How-to (by turn 15); written at turn 83. | Phase B's ranking loads it; the Phase C agent does not call `score_pair` (Phase C record). |
| D-D11 (105) | PyKEEN's own metrics are smoke metrics, not the project metric. | Assistant, turn 21. | Stands. |
| D-D12 (106) | Evaluation is filtered, whitelist-scoped and stratified; Stratum A is primary. | How-to; assistant, turn 63. | Stands. |
| D-D13 (107) | Stratum C comes from `a8_unreachable_drugs.parquet`; the checksum compares distinct drugs. | Assistant, turns 63, 75. | Stands. |
| D-D14 (108) | Two candidate modes are kept and both emitted; "Metric of record chosen at report time". | **The user**, turn 82: "I will decide and include the metric of record in the report later." | The project document's header: `plus_true` Stratum A "adopted as the capability metric for the agent comparison", the final choice "still confirmed at report time". No turn of this chat ratifies a metric. |
| D-D15 (109) | The filter removes other known-true drugs of the disease: the stripped indications and the split's held-out positives. | Assistant, turn 63. | Stands. |
| D-D16 (110) | One metric engine, many rankers through `rank(disease, universe)`. | How-to; assistant, turn 85. | Phase C plugged its rankers in from outside and left the harness file unchanged (Phase C record). |
| D-D17 (111) | The per-query table is the shared substrate for D6, D7, D8. | Assistant, turn 85. | Stands; see §8.1 F10 on how the table is written. |
| D-D18 (112) | Negatives of record: the per-split holdout negatives, not A5's 2,212. | Assistant, turn 97, after the user's paste of turn 96. | Stands. |
| D-D19 (113) | AUROC with its interval is the signal; AUPRC only against prevalence; Stratum A beside the full set. | Assistant, turn 99. | Stands. |
| D-D20 (114) | Scores by `score_hrt` on the forward relation; held-out positives only. | Assistant, turn 99. | Stands. |
| D-D21 (115) | Bootstrap of per-query values, 2,000 re-samples, seed 20260727; whitelist Stratum-A cells are not to be reported as point estimates. | Assistant, turns 105, 107. | Stands. |
| D-D22 (App. A3) | Paired significance: bootstrap of the per-query difference between two rankers on the same queries. | Assistant, turn 105. | Rewritten in the project document: "**DONE** — computed in Phase C". |
| D-D23 (117) | Miss taxonomy for KGE: ceiling and ranking miss; retrieval, reasoning, hallucination not applicable. | Assistant, turn 111. | Stands; the agent's columns were filled in Phase C. |

---

## 8. Phase E — deployment and report (record E, §7.1)

Phase E has no status document. The labels DE1 to DE23 are the record's own.

| ID | turn | decision | decided by | later status |
|---|---|---|---|---|
| DE1 | 2 | No `phaseE/` folder; the Phase E scripts go under `scripts/` | user | none on record |
| DE2 | 1 | One file, `e0_config.py`, holds every pin, path, port and seed of Phase E | assistant | none on record |
| DE3 | 1 | The E0 gate: HARD failures block, SOFT ones warn; standard library only; it loads no model; checks of running services belong to E1 | assistant | none on record |
| DE4 | 1 | The host application runs outside the containers, from an environment `.venv-serve` built from the Phase C lock file with the PyTorch version held | assistant, after the how-to | none on record |
| DE5 | 1, 17 | Two containers, database and model server. E1 counts as met when the healthcheck passes against what is running: "If that comes back healthy, E1's Definition of Done is already met against the warm stack — no bounce needed." | assistant; the user followed | none on record. The Compose path stayed untried (§8.1 F4) |
| DE6 | 5, 19, 21 | The image digest, the key and the served name are read from the Phase C serve script; variables of the environment win | assistant | none on record |
| DE7 | 7 | APOC is tested by a live call when the container runs. A missing per-cell file no longer blocks the gate when `paired_summary.csv` exists | assistant | The per-cell file exists from 8 August (App. C18) |
| DE8 | 25–27 | A session script `serve_env.sh`, and a preamble of six lines for Phase E (App. A2) | assistant, on the user's question (turn 24) and word (turn 26) | The README repeats it in four lines (App. A7) |
| DE9 | 33 | The API links the typed disease once and then calls the agent or a baseline. Defaults: mode `whitelist`, split `disease_cold`. The contrast shown is the free baseline; the within-pool baseline only on request | assistant | none on record |
| DE10 | 41 | Drug names come from the whitelist file. A new address `/contract` returns the retrieval result, and the explorer finds the cited paths in it | assistant | none on record |
| DE11 | 38 | The explorer opens on one disease; evidence is shown as graph and text side by side | user | none on record |
| DE12 | 45 | Results that the 2-hop ceiling makes look poor are not to be "fixed"; demo diseases are to be chosen | assistant; the user asked for the helper (turn 46) | none on record |
| DE13 | 49–51 | The drawing library is loaded from a CDN; graph pages are cached; each candidate keeps its own expander | assistant; user for the layout | none on record |
| DE14 | 47 | The demo score (App. A4); the picker's default mode is `plus_true`; its result is "a curation aid, not an eval" | assistant | none on record |
| DE15 | 59 | The dashboard: three sections; recovery intervals computed by the page itself; the paired differences from the file | assistant | Dropped by DE16 |
| DE16 | 62, 72 | The deliverable is a written report, not a dashboard | user | none on record |
| DE17 | 64 | The four criteria not completed are parked and not mentioned in the report. What was analysed is reported as it is, not bent to the table's criteria. The report is a markdown file after the user's skeleton; the run order goes into a README; the demo is a screen recording | user | none on record |
| DE18 | 65–67 | The report's line: the contribution is faithfulness, abstention and the diagnosis of the ceiling, not recovery. Recovery is given as MRR on Stratum A in mode `plus_true`, with intervals and paired differences; Stratum-A cells of mode `whitelist` are not given as single values | assistant, after the skeleton | Fits the Phase D status document's "Metric of record" line, which left the final word to "report time" (§12.3 R13) |
| DE19 | 72–73 | References go at the end as a list, not a table. Results stay in the report's evaluation section; the deployment section describes the system and the walkthrough | user (list); assistant (placement) | none on record |
| DE20 | 75–77, 86–87 | Two diagrams: one of five lanes for the report, one simple. The simple one departs from the user's sketch in six points (§8.3) | assistant; user for the two removals of turn 86 | none on record |
| DE21 | 79 | The README's run order is by phase: `A → D1/D2 → B → C → D3–D8 → E`. The dashboard is listed as optional | assistant | none on record |
| DE22 | 80–85 | **Discussed, not applied:** group the report into three parts by one more heading level — "Motivation & Approach", "System & Evidence", "Assessment & Outlook" | user to decide | not known whether applied **[U]** |
| DE23 | 91 | **Proposed, not applied:** say in the report that 3-hop retrieval was tried and is not tractable on this graph (the wording is in App. E46) | assistant; the user did not answer | not known whether applied **[U]** |
