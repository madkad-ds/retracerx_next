# ReTraceRx — Conversation record: Phase E (deployment, demo and report) — Part 3 of 12: measured results and decisions

Continues Parts 1 and 2. The rules this record follows, the evidence tags and the jargon are set
out at the top and in §0 of Part 1. In brief: **[V]** = visible in the chat transcript ·
**[I]** = the documenter's own inference or observation · **[U]** = not recoverable from the
transcript. *App.* references point into Parts 6–12.

**A caution on the figures.** This chat measured little of its own: the gate, the healthcheck, a
handful of live answers and one table of the demo picker. Most figures below are **stored results
of Phases C and D** that the user pasted so that a dashboard and then a report could be written
from them. They are given as pasted; where they differ from what the earlier chats show, §8.5 and
§12.3 say so.

---

## 6. Measured results

### 6.1 E0 — the input gate (turns 4, 6; App. C1, C2)

| | first run (turn 4) | second run (turn 6) |
|---|---|---|
| Lines `[PASS]` / `[FAIL]` / `[WARN]` | 5 / 33 / 3 | 38 / 2 / 3 |
| Last line | `E0 GATE: BLOCKED ❌  (33 hard, 3 soft)` | `E0 GATE: BLOCKED ❌  (2 hard, 3 soft)` |
| Report written to | `/home/ec2-user/data/phaseE/e0_preflight.json` | `/home/ec2-user/retracerx/data/phaseE/e0_preflight.json` |
| Cause of the failures | Every path was looked for one folder above the repository (§8.1 F1) | `APOC jar in plugins bind: []`; `d7_percell_ci.csv` not under `artifacts/d7_stats/` (§8.1 F2, F3) |
| Warnings | Ports 8000, 7687, 7474 in use | the same |

What passed in the first run is what needs no path: the GPU (46,068 MiB), `uv` and `docker` on
the path, ports 8080 and 8501 free.

**Facts the second run fixes [V]:** the whitelist has 1,565 rows and the columns `okg_drug_id`,
`name`, `inchi_key`, `is_approved`, `clinical_phase`, `pert_iname`, `map_via`; the model file,
meta file and holdout positives exist for all three splits; `neo4j/plugins` and `neo4j/data` are
folders of the host; the serve script is in `scripts/` and names the image
`vllm/vllm-openai@sha256:ffb2d59b1c05…`; `paired_summary.csv` and the C3 and C8 files of all three
splits exist.

**The gate was not seen open.** A third run, with the edits of turn 7, is not in the transcript.
The next message reports the set-up script finished (App. C3): `serve venv ready:
/home/ec2-user/retracerx/.venv-serve`.

### 6.2 E1 — the healthcheck (turns 18, 22; App. C6, C8)

| check | turn 18 (as first written) | turn 22 (final form) |
|---|---|---|
| Key | — (none sent) | `[PASS] vLLM auth key resolved: from /home/ec2-user/retracerx/scripts/c1_serve_vllm_fp16.sh` |
| Model | `[FAIL] vLLM serves pinned model: []` | `[PASS] vLLM serves pinned model: Qwen/Qwen3.5-9B served as 'reasoner'` |
| Guided JSON | `[FAIL] guided JSON round-trip: Client error '401 Unauthorized' …` | `[PASS] guided JSON parses: {"ok": true}` |
| No thinking text; repeatability | not reached | both `[PASS]` |
| Bolt; APOC | `[PASS]`; `APOC loaded: 5.26.28` | the same |
| Filtered variant | `[PASS] … DRG_DIS__INDICATION count = 0`, after the notice `01N51` that the type does not exist | the same, with the same notice |
| GPU | total 45.0 GB · used 39.6 GB · free 5.3 GB — three `[PASS]` | the same figures |
| Last line | `E1 HEALTH: UNHEALTHY ❌  (2 hard, 0 soft)` | `E1 HEALTH: OK ✅  (0 hard, 0 soft)` |
| Lines | 8 (6 pass, 2 fail) | 11, all pass |

The stack that was checked is the one Phase C left running: both containers were up before
`e1_up.sh` was tried (turn 16), and the model server's arguments (App. C7) are those of the
Phase C serve script. Its served name is `reasoner`; its key comes from the line
`API_KEY="${VLLM_API_KEY:-retracerx-local}"`.

### 6.3 E2 — the API (turns 36, 40, 42; App. C12, C13)

- **Smoke test:** the user's whole message is `SMOKE OK ✅` (turn 36). The four lines above it
  are not pasted.
- **A grounded answer** for the text `type 2 diabetes` with the API's defaults (App. C12, first
  60 lines): the text was linked to `MONDO_0005148`; `split` `disease_cold`, `mode` `whitelist`,
  `abstain` false. A pick holds `drug_graph_id`, `rationale` (empty), `confidence`, `supported`,
  `cited_path_ids`, `hallucinated_path_ids`, `faithful` — no name and no path content.

| place | drug id | confidence | cited paths | supported / faithful |
|---|---|---|---|---|
| 1 | CHEMBL575060 | 0.65 | 3 | true / true |
| 2 | CHEMBL2103830 | 0.85 | 3 | true / true |
| 3 | CHEMBL109 | 0.65 | 3 | true / true |
| 4 | CHEMBL1195 | 0.65 | 2 | true / true |
| 5 | CHEMBL698 | cut off by the paste | | |

- **The contract for the same disease** (App. C13, first 70 lines): `contract_version` `1.0`;
  the first candidate is CHEMBL575060, `drug_name` `GLUTAMIC ACID`, `score` 0.716389,
  `kge_score` −19.299406, `support_count` 6, `specificity` 0.450437. Its first paths carry the
  ids `p_04a65c1bb6`, `p_19f3b1e665`, `p_36c11e3165` — **the same three ids the agent cited for
  that drug** at turn 40. A path's triples are two lists of three ids, disease → gene and
  gene → drug, with relation names `DIS_GEN__ASSOCIATED_WITH` and `DRG_GEN__TARGET`; its sources
  are `DRUG_BANK` and `OPEN_TARGETS`.

### 6.4 E4 — what the explorer showed (turn 44; App. C14)

The user's account of the first two diseases tried — no screen picture, no paste of the page:

| disease as typed | split | grounded | baseline without the graph |
|---|---|---|---|
| "Hypercholestrolemia" | disease_cold | "top 3 abstained, 4th is phenytoin (conf 0.65, verified citations)" | "all statins" |
| Diabetes | not said | "glutamic acid (conf 0.65, verified citations) at top 1" | "metformin as top 1" |

The user's comment: "This is a result of the hop ceiling, I am aware but just logging it feels a
little silly." The reply: "nothing to fix there" (§7.1 DE12). The word "abstained" is the grey
badge of the explorer, which any pick gets that is not both faithful and supported
(App. A3; §8.5 O29, O34).

The warning pasted with it carries the only time stamp of the box in this chat:
`2026-08-07 10:10:59.864`.

At turn 48 the form of turn 45 was "very slow" (§8.1 F7). Nothing was timed.

### 6.5 E6 — the demo picker (turn 52; App. C15)

The closing table of one run. The command line, the split, the mode and the number of diseases
probed are not in the paste; the script's defaults are `disease_cold` and `plus_true`.

| score | place of the true drug | drug | disease id | baseline finds a true drug? |
|---|---|---|---|---|
| 182 | 1 | BIOTIN | MONDO_0020699 | no |
| 170 | 5 | TAZEMETOSTAT | MONDO_0017387 | no |
| 139 | 2 | CARBAMAZEPINE | EFO_1001219 | yes |
| 136 | 3 | DEXAMETHASONE | MONDO_0019801 | yes |
| 136 | 3 | METHOTREXATE | MONDO_0018944 | yes |
| 133 | 4 | RITONAVIR | EFO_0000764 | yes |
| 133 | 4 | LIOTHYRONINE | EFO_1000916 | yes |
| 130 | 5 | CIMETIDINE | EFO_0007549 | yes |
| 121 | 8 | PROMETHAZINE | EFO_0007533 | yes |

All nine carry the mark for a verified pick. The table prints at most ten rows that have a
place; nine are shown, so nine diseases in that run had a held-out drug in the agent's ranking
**[I]**. The disease names were asked for at turn 52; the query given for them (App. D, row d9)
is not shown run.

### 6.6 Stored results of Phases C and D, as pasted here (turns 56, 58, 62, 66; App. C16–C19)

**C3, faithfulness — `c3_faithfulness_disease_cold_plus_true.json` (first 60 lines).**

| item | value |
|---|---|
| Diseases / abstained | 134 / 3 |
| Grounded: mean pick-level hallucination, 95% interval | 0.2465, [0.2062, 0.2887] |
| Grounded totals | 1,290 picks: 976 faithful, 314 unsupported, 0 citation failures |
| Baseline (`ungrounded_free`) | 1.0, with the note `by construction (no paths)` |
| Gap | 0.7535 |

**C8, calibration — `c8_calibration_disease_cold.json` (whole).** Mode `plus_true`; 134 diseases;
1,290 picks.

| item | value |
|---|---|
| Abstention | rate 0.0224; cause `zero_candidate`: 3; answer rate 0.9776 |
| Confident invention | 0; rate 0.0 |
| AUROC, confidence against faithful | 0.9924 |
| Mean confidence, faithful / unfaithful | 0.756 / 0.101 |
| Bins (picks, share faithful) | [0.0, 0.2): 254, 0.0 · [0.2, 0.4): 16, 0.125 · [0.4, 0.6): 164, 0.713 · [0.6, 0.8): 322, 1.0 · [0.8, 1.0): 535, 1.0 |
| The file's own caveat | `faithful~=supported under guided decoding; confidence emitted alongside supported -> self-consistency, not external calibration` |

**The paired comparison — `data/phaseC/paired/paired_summary.csv` (header and seven rows).**
Stratum A, mode `plus_true`; difference = agent − baseline in MRR.

| split | baseline | pairs | agent | baseline | difference | interval | excludes 0 | discordant |
|---|---|---|---|---|---|---|---|---|
| disease_cold | kge | 31 | 0.0018 | 0.0036 | −0.0018 | [−0.0048, +0.0005] | no | 0 |
| disease_cold | graph_rag | 31 | 0.0018 | 0.0019 | −0.0001 | [−0.0002, +0.0000] | no | 0 |
| disease_cold | ungrounded_llm | 31 | 0.0018 | 0.0020 | −0.0002 | [−0.0003, −0.0001] | yes | 0 |
| random | kge | 38 | 0.0285 | 0.0282 | +0.0003 | [−0.0287, +0.0354] | no | 3 |
| random | graph_rag | 38 | 0.0285 | 0.0110 | +0.0175 | [−0.0001, +0.0526] | no | 1 |
| random | ungrounded_llm | 38 | 0.0285 | 0.0287 | −0.0001 | [−0.0002, −0.0001] | yes | 0 |
| drug_cold | kge | 24 | 0.0051 | 0.0111 | −0.0060 | [−0.0184, +0.0039] | no | 1 |

The paste ends there (`head -8`); the two further rows for drug_cold never appear in this chat
(§8.5 O44).

**D3 — `d3_metrics_disease_cold_plus_true.json`.** 784 positives. The relation is written
`DRG-DIS__INDICATION`, with a hyphen.

| set | n | MRR | Hits@1 | Hits@3 | Hits@10 |
|---|---|---|---|---|---|
| Stratum A (`stratum_A_independent`) | 31 | 0.0036 | 0.0 | 0.0 | 0.0 |
| Stratum B (`stratum_B_circular`) | 725 | 0.0593 | 0.0193 | 0.051 | 0.1366 |
| A and B, reachable | 756 | 0.057 | 0.0185 | 0.0489 | 0.131 |
| All, a pair beyond reach counted as a miss | 784 | 0.055 | 0.0179 | 0.0472 | 0.1263 |

Ceiling: 28 pairs and 23 drugs beyond reach; `max_achievable_recall` 0.9643.

**D4 — per-query tables.** Five files under `artifacts/d4_harness/`,
`d4_perquery_<ranker>_plus_true.csv`, for `graph_rag`, `grounded_agent`, `kge`, `mock`,
`ungrounded_llm`. Columns `ranker, split, candidate_mode, disease, drug, stratum, rank`; stratum
values `A_independent`, `B_circular`.

**D7 — the folder listing of turn 62.** `artifacts/d7_stats/` holds
`d7_paired_grounded_agent_vs_kge_rotate.json` (1,580 bytes), `d7_paired_grounded_agent_vs_ungrounded_llm.json`
(1,601), `d7_paired_kge_rotate_vs_mock.json` (250) and `d7_percell_ci.csv` (22,168), all of
8 August, 09:32 to 09:35. Their content is not pasted.

**D5(b), discrimination — the three files of `artifacts/d5_discrimination/` (turn 66).** KGE
score of held-out positives against the holdout's negatives.

| split | positives / negatives / beyond reach | set | pos | neg | prevalence | AUROC [95%] | AUPRC [95%] |
|---|---|---|---|---|---|---|---|
| disease_cold | 784 / 208 / 28 | full_AB | 756 | 208 | 0.7842 | 0.4767 [0.4356, 0.5189] | 0.7873 [0.7529, 0.8205] |
| | | A_only | 31 | 208 | 0.1297 | 0.4435 [0.3326, 0.556] | 0.1831 [0.0876, 0.3049] |
| drug_cold | 916 / 323 / 32 | full_AB | 884 | 323 | 0.7324 | 0.5076 [0.4726, 0.5454] | 0.7429 [0.7075, 0.7762] |
| | | A_only | 24 | 323 | 0.0692 | 0.5396 [0.4058, 0.665] | 0.1856 [0.0629, 0.3535] |
| random | 732 / 319 / 22 | full_AB | 710 | 319 | 0.69 | 0.437 [0.3977, 0.4759] | 0.6509 [0.6122, 0.6914] |
| | | A_only | 38 | 319 | 0.1064 | 0.4465 [0.3596, 0.5379] | 0.0941 [0.067, 0.1434] |

### 6.7 The report's evaluation figures and where each comes from

| figure in the report (final form of this chat) | source visible in this chat | note |
|---|---|---|
| Faithfulness, disease_cold: 0.2465 [0.2062, 0.2887], gap 0.7535 | App. C16 | — |
| Faithfulness, the other two splits: "*(within 0.74–0.77 band)*" | none | from the Phase C status document; never filled in |
| "~7,300 picks", `citation_failure = 0` | 1,290 picks of one split (App. C16) | the total is the status document's (§12.3 R10) |
| Calibration table, disease_cold | App. C17 | — |
| Calibration table, random and drug_cold | none | from the Phase C status document (§8.5 O51) |
| Paired table, seven rows | App. C17 | two rows marked `yes°`; no drug_cold rows for graph-RAG and the baseline |
| Recovery table (edit RE1): 13 cells of MRR with intervals | **none** | by the reply, from a file "you dumped" that the transcript does not hold (§8.5 O56). Point values agree with the paired file where both exist |
| Hits@10: KGE 0.00 / 0.0526 / 0.0417; agent 0.00 / 0.0263 / 0.00 (disease_cold / random / drug_cold) | KGE disease_cold only (App. C17) | 0.0526 = 2 of 38; 0.0417 = 1 of 24; 0.0263 = 1 of 38 **[I]** |
| AUROC, six values with intervals (edit RE2) | App. C19 | copied correctly; the sentence built on them is wrong (§8.5 O49) |
| AUPRC on `A_only`: "0.18 / 0.09 / 0.19" | App. C19 | the comparison with prevalence is wrong for two of three (§8.5 O50) |
| Negatives 319 / 208 / 323 (random / disease_cold / drug_cold) | App. C19 | — |

The recovery table of edit RE1, as the report gives it (Stratum A, `plus_true`, MRR with 95%
interval):

| system | disease_cold (n = 31) | random (n = 38) | drug_cold (n = 24) |
|---|---|---|---|
| grounded agent | 0.0018 [0.0012, 0.0026] | 0.0285 [0.0018, 0.0814] | 0.0051 [0.0024, 0.0095] |
| KGE (RotatE) | 0.0036 [0.0015, 0.0066] | 0.0282 [0.0045, 0.0612] | 0.0111 [0.0028, 0.0226] |
| graph-RAG | 0.0019 [0.0013, 0.0027] | 0.0110 [0.0019, 0.0287] | 0.0052 [0.0025, 0.0091] |
| ungrounded LLM | 0.0020 [0.0013, 0.0029] | 0.0287 [0.0020, 0.0816] | 0.0082 [0.0027, 0.0181] |
| mock | — | 0.0040 [0.0020, 0.0068] | — |

### 6.8 Measured or tested in the sandbox

| turn | what | result as the reply gives it |
|---|---|---|
| 45 | Streamlit installed in the sandbox; signatures of three functions read | version 1.61.1 has `st.iframe` |
| 47 | The picker's score on four made-up records | "best case 182 > contrast-lost 142 > weak 86 > abstain 0" |
| 49 | Size of one graph page with the drawing library inside it and from a CDN | "698 KB to 11 KB" |
| 59 | The dashboard's bootstrap on 31 made-up ranks; parsing of three pasted rows; Altair imported | "All logic checks out"; Altair 6.2.2 |
| 75, 77, 87 | The three pictures parsed as XML and turned into images | "It renders cleanly." |
| 79 | The README searched for four strings; three neighbouring files looked for | "(all confirmed present alongside it)" |

### 6.9 Cross-checks by the documenter **[I]**

| check | result |
|---|---|
| Gate, first run: 5 + 33 + 3 lines | 41 lines; the last line's counts agree |
| Gate, second run: 38 + 2 + 3 | 43 lines; 31 of the 33 failures gone (the reply had said "~30 of the 33") |
| GPU: 45.0 − 39.6 | 5.4 against the printed 5.3 — rounding of MiB values. 0.90 × 46,068 MiB = 41,461 MiB: the memory in use fits the server's share of 0.90, not the weights |
| Picker scores | 97 + 10 + 20 + 15 + 40 = 182; place 5 with contrast 170; places 2, 3, 4, 5, 8 without: 139, 136, 133, 130, 121 — all nine as printed |
| C3: 976 + 314 | 1,290 ✓. 314 / 1,290 = 0.2434; the file's 0.2465 is a mean over diseases. 1 − 0.2465 = 0.7535 ✓ |
| C8: 3 / 134 | 0.0224 ✓ |
| C8: the five bins | 254 + 16 + 164 + 322 + 535 = **1,291**, one more than the 1,290 picks (§8.5 O43) |
| D3: 31 + 725; 756 + 28; 756 / 784 | 756 ✓; 784 ✓; 0.9643 ✓ |
| D5(b): reachable + beyond reach | 756 + 28 = 784; 884 + 32 = 916; 710 + 22 = 732 ✓ |
| D5(b): prevalence | 756/964 = 0.7842; 31/239 = 0.1297; 884/1,207 = 0.7324; 24/347 = 0.0692; 710/1,029 = 0.6900; 38/357 = 0.1064 — all ✓ |
| D5(b): intervals against 0.5 | Five of six hold 0.5. **Random, `full_AB`: [0.3977, 0.4759] lies wholly below it** |
| D5(b): `A_only` AUPRC against prevalence | disease_cold 0.1831 > 0.1297; drug_cold 0.1856 > 0.0692; random 0.0941 < 0.1064. All three intervals hold their prevalence |
| The paired file against D3 | KGE MRR on Stratum A, disease_cold: 0.0036 in both ✓ |
| Summary of turn 93 | 47 words, asked for at 50 |
| Report and README as written | 22,183 bytes, 193 lines; 11,843 bytes, 204 lines (from the transcriptions) |

### 6.10 Facts about the box seen for the first time in this chat

| fact | where |
|---|---|
| The GPU has 46,068 MiB — a 48 GB card, not the 24 GB card the earlier replies and this chat's comments speak of | App. C1, C2 |
| The host is `ip-172-31-58-177` | App. C8 |
| The model-server container is named `retracerx-vllm`; its arguments in full | App. C7 |
| The serve script on the box sets the key in two lines (`API_KEY=…`, then `-e VLLM_API_KEY="${API_KEY}"`) | App. C7 |
| `requirements-phaseC.lock` exists (the set-up script stops without it, and finished) **[I]** | App. C3 |
| `data/holdout/`: 14 files and two folders; every file dated 31 July 05:47; the reachability files of A8 are among them | App. C1 |
| `docs/`: the contract (7,085 bytes) and its schema (3,527 bytes), 1 August 06:57 | App. C1 |
| The definitions of `run_agent`, `run_ungrounded`, `run_ungrounded_pool` and of the four tools, with line numbers; 78 lines of `c6_ungrounded.py` with its two prompt texts | App. C9, C10 |
| Results folders `artifacts/d3_eval/`, `d4_harness/`, `d5_discrimination/`, `d7_stats/` and their file names | App. C17, C18, C19 |

---

## 7. Decisions

Phase E has no status document, so its decisions carry **no project numbers**. The labels DE1 to
DE23 are this record's own. "Later status" has little to draw on, as Phase E is the last chat;
where the column says "none on record", no project document speaks of the matter.

### 7.1 Frozen decisions

| ID | turn | decision | rationale as given | alternatives set aside | decided by | later status |
|---|---|---|---|---|---|---|
| DE1 | 2 | No `phaseE/` folder; the Phase E scripts go under `scripts/` | "It doesn't follow other phases' convention." | The tree `phaseE/scripts/`, `phaseE/serving/` of turn 1 | user | none on record |
| DE2 | 1 | One file, `e0_config.py`, holds every pin, path, port and seed of Phase E | "Mirrors the c0_config.py pattern (Phase C D-C2)" | — | assistant | none on record |
| DE3 | 1 | The E0 gate: HARD failures block, SOFT ones warn; standard library only; it loads no model; checks of running services belong to E1 | "zero hard failures opens the gate"; "Same spirit as Phase C's c0_preflight" | — | assistant | none on record |
| DE4 | 1 | The host application runs outside the containers, from an environment `.venv-serve` built from the Phase C lock file with the PyTorch version held | "containerize the finicky GPU/DB services; run the light app on the host"; the PyTorch pin of Phase C (C1-3) | The application as a third Compose service: "The app is **not** in Compose" | assistant, after the how-to | none on record |
| DE5 | 1, 17 | Two containers, database and model server. E1 counts as met when the healthcheck passes against what is running: "If that comes back healthy, E1's Definition of Done is already met against the warm stack — no bounce needed." | "it doesn't go through Compose" | Stopping and removing the running containers so that Compose starts them: "only worth doing if you actually want Compose to own the lifecycle." | assistant; the user followed | none on record. The Compose path stayed untried (§8.1 F4) |
| DE6 | 5, 19, 21 | The image digest, the key and the served name are read from the Phase C serve script; variables of the environment win | "I won't invent a 64-hex digest"; "so there's one place the key lives"; "rather than hardcoding" | A separate `vllm.env`: "so you won't need a separate `vllm.env`." | assistant | none on record |
| DE7 | 7 | APOC is tested by a live call when the container runs. A missing per-cell file no longer blocks the gate when `paired_summary.csv` exists | "The authoritative test is live (`RETURN apoc.version()`), not a filename guess."; the user's remark of turn 6 | Finding out why no jar matched | assistant | The per-cell file exists from 8 August (App. C18) |
| DE8 | 25–27 | A session script `serve_env.sh`, and a preamble of six lines for Phase E (App. A2) | "For Phase E it's a real gap: the demo stack needs **both** containers, and `neo4j_env.sh` only manages Neo4j." | The three lines of turn 23 | assistant, on the user's question (turn 24) and word (turn 26) | The README repeats it in four lines (App. A7) |
| DE9 | 33 | The API links the typed disease once and then calls the agent or a baseline. Defaults: mode `whitelist`, split `disease_cold`. The contrast shown is the free baseline; the within-pool baseline only on request | "`whitelist` is the honest deployment framing"; "matching `c2_agent`'s own default and the D6 headline" | One common answer format: "I've left both shapes intact rather than forcing a common schema" | assistant | none on record |
| DE10 | 41 | Drug names come from the whitelist file. A new address `/contract` returns the retrieval result, and the explorer finds the cited paths in it | "because `path_id` is deterministic (D-B18), re-retrieving yields the exact ids the agent cited." | — | assistant | none on record |
| DE11 | 38 | The explorer opens on one disease; evidence is shown as graph and text side by side | — (two answers in a question widget) | Opening on the contrast or on a dashboard; graph alone; text alone | user | none on record |
| DE12 | 45 | Results that the 2-hop ceiling makes look poor are not to be "fixed"; demo diseases are to be chosen | "the honest lever is curation"; "not loosening the ceiling." | — | assistant; the user asked for the helper (turn 46) | none on record |
| DE13 | 49–51 | The drawing library is loaded from a CDN; graph pages are cached; each candidate keeps its own expander | Speed (§8.1 F7). The price: "the graph needs internet in the browser" | One selector for all candidates (turn 49; the user asked for the expanders back, turn 50). Offered and not taken: a switch per candidate; a fixed layout | assistant; user for the layout | none on record |
| DE14 | 47 | The demo score (App. A4); the picker's default mode is `plus_true`; its result is "a curation aid, not an eval" | "recovery here is a plain id match against the live ranking" | Matching on InChIKey (§8.5 O37) | assistant | none on record |
| DE15 | 59 | The dashboard: three sections; recovery intervals computed by the page itself; the paired differences from the file | "to honor D-D21 since `d7_percell_ci.csv` isn't on the box" | — | assistant | Dropped by DE16 |
| DE16 | 62, 72 | The deliverable is a written report, not a dashboard | "a report is needed, so a dashboard doesn't fit well"; "As discussed, not going ahead with dashboard." | `e5_dashboard.py` | user | none on record |
| DE17 | 64 | The four criteria not completed are parked and not mentioned in the report. What was analysed is reported as it is, not bent to the table's criteria. The report is a markdown file after the user's skeleton; the run order goes into a README; the demo is a screen recording | — | — | user | none on record |
| DE18 | 65–67 | The report's line: the contribution is faithfulness, abstention and the diagnosis of the ceiling, not recovery. Recovery is given as MRR on Stratum A in mode `plus_true`, with intervals and paired differences; Stratum-A cells of mode `whitelist` are not given as single values | "every low number is presented with its cause and its ceiling named"; D-D21 | — | assistant, after the skeleton | Fits the Phase D status document's "Metric of record" line, which left the final word to "report time" (§12.3 R13) |
| DE19 | 72–73 | References go at the end as a list, not a table. Results stay in the report's evaluation section; the deployment section describes the system and the walkthrough | "Keep results in §8; keep §10 about the deployed system and the walkthrough." | A results table or dashboard in the deployment section | user (list); assistant (placement) | none on record |
| DE20 | 75–77, 86–87 | Two diagrams: one of five lanes for the report, one simple. The simple one departs from the user's sketch in six points (§8.3) | "the diagram itself tells the honest story" | — | assistant; user for the two removals of turn 86 | none on record |
| DE21 | 79 | The README's run order is by phase: `A → D1/D2 → B → C → D3–D8 → E`. The dashboard is listed as optional | "The run-order skeleton is essentially README material"; "per your decision" | — | assistant | none on record |
| DE22 | 80–85 | **Discussed, not applied:** group the report into three parts by one more heading level — "Motivation & Approach", "System & Evidence", "Assessment & Outlook" | "The **more robust route**" keeps one top-level title | A lone top-level heading before section 5 | user to decide | not known whether applied **[U]** |
| DE23 | 91 | **Proposed, not applied:** say in the report that 3-hop retrieval was tried and is not tractable on this graph (the wording is in App. E46) | The Phase B status document: D-B11, E-B9, B3-1, OB-1 | "don't write "3-hop was not possible."" (turn 89) | assistant; the user did not answer | not known whether applied **[U]** |

### 7.2 Design choices recorded in the scripts or the replies

| choice | where | reason given |
|---|---|---|
| GPU thresholds: 22,000 MiB in all; 14 GB in use; 3 GB free | config, healthcheck | Written for a 24 GB card: "bound so weights (~18.1 GB) + KV-cache fit the L4" |
| The Compose database service takes the container name the Phase B tooling uses | compose | "so Compose owns its lifecycle"; dropping the service is called "a one-line change" |
| No `--guided-decoding-backend`, no top-level `guided_json` for the model server | compose | The first is "removed", the second "ignored"; guided JSON goes with each call |
| The probe switches the model's thinking off | healthcheck | E-C5 |
| `serve_env.sh` sets no stop-on-error option | session script | It is sourced into the user's own shell |
| The API returns deep copies | API | "B6 tool objects are cached + read-only (D-B21)" |
| A time limit of 180 s per call; one warm-up call at start | API | "slow path lookup?" |
| The API listens on 127.0.0.1; the browser reaches it through an SSH port-forward | replies of turns 29, 43 | — |
| The explorer calls the API and nothing else | explorer | "clean separation: UI → API → agent" |
| The explorer's calls are cached for the session | explorer | "deterministic responses → safe to cache" |
| Three badges: fabricated citation caught; verified citations; abstained at pick | explorer | "defense-in-depth, D-C3" |
| The baseline's picks are labelled as uncited by construction | explorer | "so the demo doesn't oversell" |
| Gene nodes show their ids | explorer | "the graph triples carry ids, not gene symbols" |
| The picker matches recovery on node ids | picker | "the holdout is 100% CHEMBL" (§8.5 O37) |
| The dashboard never shows Stratum-A cells of mode `whitelist` as single values | reply of turn 55 | D-D21 |
| The report marks two paired rows `yes°` and calls them degenerate | report | The differences are of 0.0001 to 0.0002 with no discordant pair |
| Five references kept apart as not fully verified | report | "author lists and version identifiers were not fully verified" |
| The cleaned diagram is saved under a new name | turn 87 | "so both versions exist" |

### 7.3 Hand-offs and contracts created for later steps

Phase E feeds no later phase. These are what the chat leaves for the user's own finishing of the
submission, or for a next iteration.

| # | what | for | where |
|---|---|---|---|
| C1 | The session preamble of Phase E and `serve_env.sh`: "the session contract E2 onward assumes" | anyone running the demo | App. A2 |
| C2 | The README's run order by phase and its two preambles | anyone re-running the project | App. A7 |
| C3 | Five references to complete before submission | the report | App. A6 |
| C4 | Counts of Phase A to cross-check: nodes and edges, 70,380, ~217, 1,565 — they stand in the report, the README and both diagrams | the user | turns 65, 67, 73, 77, 79 |
| C5 | The origin and licence of the graph: is OptimusKG "PrimeKG-derived"? | the README's attribution line; the related-work rows | turns 68–71, 79 |
| C6 | The wording on 3-hop retrieval for the report's limitations and the README's roadmap | the user | App. E46 |
| C7 | Which simple diagram the README embeds: the file of turn 77 or the cleaned copy of turn 87 | the user | turn 87 |
| C8 | The three-part structure and its markdown | the user's own copy of the report | App. E41–E43 |
| C9 | A `NOTICE` file with the upstream sources | the repository | README, last section but one |
| C10 | The demo: a screen recording; nine diseases from the picker, two of them with the contrast | the user | §6.5; turns 53, 64 |
| C11 | Six criteria of the user's table that the report does not report: two set aside by the user, four parked | a next iteration | §7.4 |

### 7.4 The criteria table as classified at turn 63

The table itself is not in the transcript (§5.2). Names, targets and verdicts are the reply's
(App. E32).

| criterion | marked `*` by the user | target named | verdict of the reply |
|---|---|---|---|
| Mechanistic Plausibility | yes | — | set aside |
| End-to-End User Latency | yes | — | set aside |
| Indication Recovery: Hit@10 | | ≥ 0.30 | "Completed" — analysed; target "**not met**" |
| Indication Recovery: MRR | | ≥ 0.20; "Agent ≥ KGE Baseline" | "Completed" — target not met; the clause "satisfied in the not-inferior sense" |
| Structural Faithfulness Rate | | ≥ 95% | "Completed" — "**met and exceeded**" (§8.5 O48) |
| Negative Control Specificity | | ≥ 95% | "Partial" — D5(b) is "the closest artifact"; three caveats |
| Top-1 & Top-5 Identification Accuracy | | — | not completed: no benchmark of the linker was run |
| Context Precision & Prompt Compression Ratio | | — | not completed: "never computed or dumped" |
| Semantic Faithfulness Rate | | — | not completed: the verifier is "**undirected by design** (D-C6/D-B19)" |
| Inference Throughput | | 1.5× over native `transformers` | not completed: "explicitly outstanding (OB-C4)" |

The user's ruling (turn 64): the four not completed are parked and not mentioned in the report;
"All the other analyses done can be recorded (best not to retrofit into the criteria mentioned in
the table if it doesn't fit but report as is)."
