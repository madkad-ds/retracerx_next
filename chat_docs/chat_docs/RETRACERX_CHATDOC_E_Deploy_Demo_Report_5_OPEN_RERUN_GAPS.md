# ReTraceRx — Conversation record: Phase E (deployment, demo and report) — Part 5 of 12: open items, re-run recipe, enhancement hooks, gaps and reconciliation

Continues Parts 1–4 (§0–§8). The rules this record follows, the evidence tags and the jargon are
set out at the top and in §0 of Part 1. In brief: **[V]** = visible in the chat transcript ·
**[I]** = the documenter's own inference or observation · **[U]** = not recoverable from the
transcript. *App.* references point into Parts 6–12.

This part is the chat as it stood. Information from the project's documents and from the earlier
records appears only where it is headed "later status", and in §12.3.

---

## 9. Open and deferred items at the end of the chat

No status document lists Phase E's open items. The rows are what the chat itself left open, and
the documenter's **[I]**. Phase E is the last chat of the project, so "later status" can only
draw on the project documents and the earlier records.

| item | raised at | state at the end of the chat | later status |
|---|---|---|---|
| The wording on 3-hop retrieval in the report's limitations and the README's roadmap | 88–91 | A new wording was offered at turn 91 ("Want me to update §11 of the report and the README roadmap with that grounded version?"). The user's next message asks for something else. Both files keep "the scoped lever" as far as the chat shows | none on record |
| Five references "not fully verified": an abstention survey, a leakage benchmark, PyKEEN, the model's own report, TransE | 73 | In a note under the reference list, to be completed "before submission" | none on record |
| The model's citation: "a distinct "Qwen3.5" report was not confirmed" | 71, 73 | Left to the user | none on record |
| Counts of Phase A to cross-check: nodes and edges, 70,380, ~217, 1,565 | 65, 67, 73, 77, 79 | Flagged five times, never done in the chat. They stand in the report, the README and both diagrams | The figures as the Phase A documents have them: §12.3 R7 |
| Is the graph derived from PrimeKG? Its licence | 68, 69, 71, 79 | The user's related-work table says so; the replies doubt it on the graph's size ("needs your confirmation"). The README states the derivation all the same | "PrimeKG" is in no project document (§12.3 R14) |
| The report's related-work section | 65, 67, 69, 71 | "still high-level and unverified"; not rewritten after the searches. The works of the reference list are not cited in the text **[I]** | none on record |
| The report's faithfulness table: two splits given as a band | 65 | Never filled in | The Phase C status document has both rows (§12.3 R10) |
| The report's paired table: no rows for drug_cold against graph-RAG and the baseline | 65 | Not added. Turn 65 names the two cells as not seen; turn 67 puts their MRR values into the recovery table, not their paired differences (§8.5 O44) | The Phase D status document has both (§12.3 R9) |
| `e1_up.sh` and the Compose file | 16–17 | Failed once; cause not found; never tried again. Both are in the README as the way to start the stack | none on record |
| The gate after its last edit | 7–8 | No run pasted | none on record |
| Which simple diagram the README embeds | 87 | "either rename this file over the original or tell me" — no answer | none on record |
| The three-part structure of the report | 80–85 | Discussed only; the user edits the file alone | none on record |
| A `NOTICE` file | 79 | Named in the README; not written | none on record |
| The demo recording; the diseases to show; the names of the nine picked diseases | 53, 64 | To be made by the user "as a screen recording separately". The query for the names is not shown run | none on record |
| A status document for Phase E | 27, 61 | Offered for "next session"; not written | The project holds none (owner, 2026-11-18) |
| The four parked criteria: linker accuracy, context precision and compression, semantic faithfulness, throughput | 63–64 | Parked by the user; not in the report | Throughput is OB-C4 of the Phase C status document |
| The two criteria set aside by the user: mechanistic plausibility, end-to-end latency | 62–63 | Not treated | Blinded plausibility is deferred in the Phase C and D status documents |
| A negative-control run: "fabricated diseases → expect abstention" | 63 | Suggested once | none on record |
| The provenance of the 319 and 323 negatives (ED10-cand) | 63, 65, 67 | Called open in the reply and three times in the report | Checked and declared closed in the Phase D chat, in no status document (§12.3 R12) |
| The dashboard | 59, 62, 72 | Written, dropped; the file remains, "optional" | none on record |
| Gene names on the graph's nodes; an on-demand explanation from the C7 generator; drawing a graph only when its expander is opened | 41, 43, 51 | Offered, not asked for | C7 was written and never run (Phase C record) |
| Word or PDF form of the report | 65 | Offered | none on record |
| The report file outside the repository, `/home/ec2-user/data/phaseE/` | 4 | Not mentioned in the chat **[I]** | none on record |

---

## 10. Re-run recipe — Phase E on a fresh machine

Commands are the chat's. Expected output is what the user's pastes showed. The recipe follows
the path that **worked in the chat** — the containers of the earlier phases, kept up by
`serve_env.sh` — not the Compose path the first reply laid out, which failed and was left
(§8.1 F4). Nothing here re-creates the report: the documents of §5.2 are the product.

### 10.1 What must exist before Phase E

| item | from | note |
|---|---|---|
| The repository (`/home/ec2-user/retracerx` on the box) with every phase's scripts flat in `scripts/` | all phases | The status documents of Phase C describe another layout (§12.3 R2) |
| `uv`, `docker` and `nvidia-smi` on the path | A0 | `e1_up.sh` would also need the Compose plug-in; whether the box has it is not shown |
| A GPU of at least 22,000 MiB | — | The chat's has 46,068 MiB, of which the model server takes a share of 0.90 |
| The filtered graph under `neo4j/data`; `neo4j/plugins` with the APOC jar; the database container `retracerx-neo4j` | Phases A, B | The container must exist already: `neo4j_env.sh` starts it, it does not create it **[I]** |
| `scripts/okg_env.sh`; `scripts/neo4j_env.sh` | Phases A, B | Sourced by the preamble |
| `data/holdout/` with `candidate_whitelist_reachable.csv` (1,565 rows) and `splits/<split>_holdout_positives.csv` | A7, A8 | Read, never rebuilt |
| `docs/retrieval_contract_v1.md` and its schema; `scripts/b5_serialize.py`, `scripts/b6_tools.py` and what the tools load (the linker's dictionary and index) | Phase B | The gate checks the two files and five function names, not the linker's data **[I]** |
| `artifacts/kge_rotate_<split>/trained_model.pkl`; `artifacts/kge_data/<split>/d1_meta.json` | Phase D | For three splits |
| `scripts/c2_agent.py`, `scripts/c6_ungrounded.py` and their own imports; `scripts/c1_serve_vllm_fp16.sh` holding the pinned image, the key's default and the served name | Phase C | The key (`retracerx-local`) and the name (`reasoner`) are written in no status document (§12.3 R3) |
| `requirements-phaseC.lock` in the root | Phase C | The set-up script stops without it |
| `data/phaseC/c3_faithfulness_<split>_plus_true.json`, `data/phaseC/c8/c8_calibration_<split>.json`, `data/phaseC/paired/paired_summary.csv` | Phase C | Needed by the gate only (they were for the dashboard) |
| The twelve files of §5.1 in `scripts/` | this chat | In their final forms |
| For the browser: an SSH port-forward; for the graphs: internet access from the viewer's browser | — | The drawing library comes from a CDN (§7.1 DE13) |

### 10.2 Steps

| # | step | command, as in the chat | expected |
|---|---|---|---|
| 1 | The gate | `python scripts/e0_preflight.py` from the root (any Python; standard library only) | `E0 GATE: OPEN ✅` — **not seen in the chat.** The second run printed 38 passes, 2 failures, 3 warnings (App. C2); the edits of turn 7 were made to remove the two failures. Warnings for ports 8000, 7687, 7474 are expected when the containers are up |
| 2 | The serving environment | `bash scripts/e0_bootstrap.sh` | Ends with `serve venv ready: /home/ec2-user/retracerx/.venv-serve` and the activate hint (App. C3). Writes `requirements-serve.lock` |
| 3 | Session lines, in a fresh shell (App. A2) | `cd /home/ec2-user/retracerx` · `export PATH="$HOME/.local/bin:$PATH"` · `source .venv-serve/bin/activate` · `source scripts/okg_env.sh` · `source scripts/serve_env.sh` · `export PYTHONPATH="$PWD/scripts"` | Not pasted in the chat. By the script: the lines of `neo4j_env.sh`, then `[serve_env] vLLM already up` or a start with dots, then `[serve_env] ready — …`. A check from turn 35: `echo "$REASONER_BACKEND $VLLM_SERVED_MODEL_NAME"` gives `vllm reasoner` |
| 3a | Only if no model-server container exists | `bash scripts/c1_serve_vllm_fp16.sh`, in another shell | By the reply, the model loads in "~30–90s"; not measured here |
| 4 | The healthcheck | `python scripts/e1_healthcheck.py` | The eleven lines of App. C8, all `[PASS]`, one database notice `01N51` among them; `E1 HEALTH: OK ✅  (0 hard, 0 soft)` |
| 5 | The API, in a shell of its own | `uvicorn e2_api:app --host 127.0.0.1 --port 8080` | Starts and makes one warm-up call. Its start-up lines are not pasted |
| 6 | The smoke test | `python scripts/e2_smoke_api.py` | Four check lines, then `SMOKE OK ✅` (turn 36) |
| 7 | A look at real answers (optional) | `curl -s localhost:8080/repurpose -H 'content-type: application/json' -d '{"disease_text":"type 2 diabetes","grounded":true}' \| python -m json.tool \| sed -n '1,60p'`; the same against `/contract` with `"split":"disease_cold"` | App. C12; App. C13 |
| 8 | The explorer, in a third shell | `streamlit run e4_ui.py --server.port 8501` — the file lies in `scripts/`, so from that folder, or with the path `scripts/e4_ui.py` **[I]** (§8.5 O70) | A page titled `ReTraceRx — drug-repurposing explorer` (App. A3) |
| 9 | Reaching it from a laptop | `ssh -N -L 8501:localhost:8501 ec2-user@<your-ec2-host>`, then `http://localhost:8501` | — |
| 10 | Choosing demo diseases | `python scripts/e6_pick_demos.py` — or with `--split random --mode whitelist`, or with `--max 8 --no-ungrounded` for a quick pass | A progress line per disease, then a table like App. C15; a file under `data/phaseE/` |
| 11 | Leaving | `Ctrl-C` in the server shells; detach tmux; to free the GPU, `docker stop retracerx-vllm retracerx-neo4j` | By the reply: "Neo4j data lives in the host bind and vLLM is stateless, so stopping is safe" |

Not part of the working path: `bash scripts/e1_up.sh` (failed); `streamlit run e5_dashboard.py
--server.port 8502` (dropped, never shown run). Between turns 61 and 62 the user ran Phase D's
D7 script; its commands are in the Phase D record's §10.2, step 12.

The replies' own step-by-step texts: App. E1 (E0, E1), E14 (preamble), E15 and E17 (API), E22
(explorer), E24 (picker), E30 (dashboard), E31 (leaving).

### 10.3 Checkpoints at a glance

| after | figure to compare | value in the chat |
|---|---|---|
| step 1 | GPU line; whitelist rows; image | `46068 MiB`; `found 1565`; `vllm/vllm-openai@sha256:ffb2d59b1c05…` found in the serve script |
| step 4 | served model | `Qwen/Qwen3.5-9B served as 'reasoner'` |
| step 4 | key found in | `scripts/c1_serve_vllm_fp16.sh` |
| step 4 | APOC; leak count | `5.26.28`; `DRG_DIS__INDICATION count = 0` |
| step 4 | GPU memory: total / in use / free | 45.0 / 39.6 / 5.3 GB |
| step 7 | `type 2 diabetes` on `disease_cold`, mode `whitelist` | Linked to `MONDO_0005148`; first pick CHEMBL575060 (glutamic acid), confidence 0.65, citing `p_04a65c1bb6`, `p_19f3b1e665`, `p_36c11e3165` |
| step 7 | the contract's first candidate | `score` 0.716389; `kge_score` −19.299406; `support_count` 6; the same three path ids |
| step 10 | the picker's best rows | BIOTIN at place 1 with score 182; TAZEMETOSTAT at place 5 with 170; nine rows in all — for a run whose split and mode are not shown |

What a re-run can expect to match **[I]**: steps 1 and 4 read fixed files and a fixed model, and
the healthcheck's own test says two equal calls give equal text. The agent's answers of step 7
should repeat on the same graph, models and server (greedy decoding with a seed; D-C14) — the
chat shows one answer, not two. The picker's table depends on its mode.

### 10.4 If a step stops

| symptom | cause | what the chat did |
|---|---|---|
| The gate fails on every path, and the paths lack the repository's folder | The config resolves the root from its own place | Fixed for `scripts/` (F1). `RETRACERX_REPO` overrides it |
| `APOC jar in plugins bind: []` | Not established (§8.5 O8) | The final gate asks the running database instead (F2) |
| `d7_percell_ci.csv` not found | It is written by `d7_bootstrap_ci.py` of Phase D | A warning only, when `paired_summary.csv` exists (F3) |
| `deactivate: command not found`; two prefixes in the prompt | An environment activated inside tmux, or one on top of another | A fresh login shell: `exec bash -l`, then the preamble |
| `e1_up.sh` ends with docker's usage text | Not established | Skipped: the healthcheck was run against the running containers (F4) |
| The healthcheck reports `[]` models and `401 Unauthorized` | The server wants its key; and it serves the model under another name | Both are now read from the serve script and the server (F5). `VLLM_API_KEY` and `VLLM_SERVED_MODEL_NAME` in the environment override |
| `uvicorn: command not found` | A shell without the preamble | The six lines again |
| `uvicorn` cannot import `e2_api` | `PYTHONPATH` lacks `scripts/` | Part of the preamble |
| A changed `e2_api.py` shows no effect | The server still runs the old file | Stop and start it |
| The API answers 504 | A call ran longer than 180 s | Not met in the chat. `RETRACERX_REQUEST_TIMEOUT_S` |
| The explorer prints a deprecation warning on every redraw | An older display call | The final form uses `st.iframe` when present (F6) |
| The explorer is slow | By the reply, graph pages of about 700 KB for every candidate | CDN and cache (F7) |
| The graph area stays empty **[I]** | The browser cannot reach the CDN | Not met. The reply: set `cdn_resources` back to `in_line` |
| `[serve_env]` prints a time-out and then `ready` **[I]** | The wait ends after 120 s whatever happened | Not met. Look at `docker logs --tail 40 retracerx-vllm`, as the message says |

### 10.5 Traps already handled — do not re-solve

- The model server needs a key and serves the model as `reasoner`. Neither is in a status
  document; both are read from `c1_serve_vllm_fp16.sh`.
- The key is passed to the container as an environment variable, not as an `--api-key` argument.
- The agent's functions take a node id by keyword, not a text: link first (`link_entity`), then
  call. `run_ungrounded` takes no split and no mode.
- A grounded answer carries path ids only. Names come from the whitelist file, path content from
  a second retrieval (`/contract`).
- Relation names in the database have an underscore (`DRG_DIS__INDICATION`), in the KGE files a
  hyphen (`DRG-DIS__INDICATION`).
- The notice `01N51` in the healthcheck is the expected sign of the filtered graph, not an error.
- `neo4j/data` is never to be given to another owner.
- The API is started by module name and needs `PYTHONPATH`; Streamlit is started by file path.
- The explorer shows mode `whitelist`; the picker's default is `plus_true` (§8.5 O38).

### 10.6 Later-status notes and what could differ on a fresh machine

- **No containers to inherit.** The chat's stack was two containers left running by Phase C. A
  fresh machine must first create the database container as the earlier phases did (the Phase B
  record lists three set-ups of it) and the model server with the Phase C serve script.
  `e1_up.sh` was meant to do both; it is untested, and its Compose file would start a model
  server without the served name and the key (§8.5 O4).
- **The serving packages are not pinned** in the set-up script. A later install may bring
  another Streamlit, pyvis or FastAPI. `requirements-serve.lock`, written on 7 August, holds the
  versions that ran; installing from it would repeat them **[I]**.
- **A 24 GB card**: the thresholds were written for one, the chat ran on 48 GB. With a share of
  0.90 the free-memory check (3 GB) would presumably fail on 24 GB **[I]**: a tenth of 24 GB is
  2.4 GB.
- **The key lines of the serve script** on the box are not the ones the Phase C chat wrote
  (§12.3 R3). Whether the repository holds the box's form is not known.
- **The final forms of four files** — gate, explorer, picker, `serve_env.sh` — are not seen run
  in the transcript (§8.5 O66).
- **The how-to** is an upload, not a project document; what the replies show of it is in §5.2.
- **Later status — the project documents today**: there is no Phase E status document. The four
  status documents were not changed by this chat. What they say about figures the report uses
  is in §12.3.

### 10.7 Time and resources

- Dates: the explorer ran on 2026-08-07 (10:10 by the box's clock); the D7 files of turn 62 are
  of 8 August, 09:32 to 09:35; the chat was last updated on 2026-08-20.
- No run time is shown for any step **[U]**. The picker's count line would show seconds per
  call, the API's `_meta` holds `latency_s`; neither was pasted.
- GPU memory with the model server up: 39.6 GB in use, 5.3 GB free, of 45.0 GB.
- Sizes: the contract 7,085 bytes, its schema 3,527; a graph page 698 KB with the library
  inside, 11 KB without (sandbox figures of the reply).
- A full run of the picker sends two calls to the model per disease of the split (134 diseases
  on the headline split, by the C3 file).

---

## 11. Enhancement hooks

Ideas, limits and unanswered questions this chat leaves for a capability iteration. "(chat)" marks
ones the chat itself raised; the rest are the documenter's **[I]**.

| # | hook | why |
|---|---|---|
| 1 | **Tractable 3-hop retrieval** (chat, turn 91): a search bounded at each level, or mechanism subgraphs computed in advance | By the Phase B status document the only lever for Stratum A; a plain third hop timed out |
| 2 | **A negative-control run** (chat, turn 63): made-up diseases, expecting abstention | Would give the "specificity" criterion a measured figure |
| 3 | **The four parked measurements** (chat, turn 63): accuracy of the linker on a labelled list of names; cited paths over retrieved paths per candidate; a test of direction and sign of cited edges; throughput of the served model against the in-process one | §7.4 |
| 4 | **Latency**: the API already times every call | One of the two criteria the user set aside |
| 5 | **Gene names on the nodes** (chat, turn 43) | The graph shows gene ids |
| 6 | **An explanation on demand** from the C7 generator (chat, turn 41) | `rationale` is empty by design |
| 7 | **Drawing a graph only when asked for; a fixed layout; a cap on paths** (chat, turns 49, 51) | Speed of the explorer |
| 8 | **A longer context** on the 48 GB card (chat, turn 5): `--max-model-len` above 8192 | The limit was set for 24 GB |
| 9 | **One start path.** Bring the Compose file in line with the serve script (served name, key, memory share, the database image), send the key in `e1_up.sh`'s wait — or drop both and document `serve_env.sh` | Two descriptions of the stack exist; one is untested (§8.5 O4, O13) |
| 10 | **A mode switch in the explorer**, or the picker run in `whitelist` | So that a picked disease shows in the demo what the picker saw (§8.5 O38) |
| 11 | **Return the paths with the answer** instead of retrieving them a second time | What the viewer sees would be what the agent read (§8.5 O28) |
| 12 | **Wording of the grey badge**: "not supported" instead of "abstained at pick" | Abstention is a disease-level outcome in the project's figures (§8.5 O29) |
| 13 | **The whitelist holds metabolites and hormones** | Glutamic acid first for diabetes; the Phase B status document already lists this as a caveat (§12.3 R20) |
| 14 | **The healthcheck**: test all seven removed relation types; name the two GPU checks for what they measure | §8.5 O14, O15 |
| 15 | **The report's discrimination paragraph**: on the random split the KGE separates positives from negatives *below* chance; say so, and give AUPRC as lying within its interval of the prevalence | §8.5 O49, O50 |
| 16 | **The report's data and retrieval sections**: the meaning of 94.5%, 217, 49%, 70,380 and of the pool recall | §8.5 O52, O53 |
| 17 | **Intervals that can be regenerated**: the D5(b) and D7 intervals differ from run to run | The report's interval ends cannot be reproduced from the scripts (§12.3 R6, R8) |
| 18 | **A step-level run order** in the README | It has the order of phases only; the step orders are in the §10.2 sections of the conversation records (§12.3 R14) |
| 19 | **A status document for Phase E**, with the key, the served name, the preamble and what ran | None exists; the facts are spread over replies |
| 20 | **A summary figure for the walkthrough** (chat, turn 73); the per-cell file read directly if a dashboard is ever wanted (chat, turn 63) | — |

---

## 12. Gaps and reconciliation

### 12.1 Coverage ledger

| what | count | where in this record |
|---|---|---|
| Turns read | 94 of 94 (0–93) | §4, one row per exchange |
| User messages | 47 | §3.2 — instruction messages word for word; pastes in App. C |
| Pasted outputs and other pasted material | 21 | App. C1–C21 |
| Prompt texts | 1 written by the chat; 2 of Phase C inside a paste | App. A1; App. C10 |
| Decision content | 8 entries | App. A1–A8 |
| One-off commands | 12 rows, listed by reply | App. D |
| Scripts and files written | 12 | §5.1 — listed, not reprinted |
| Documents | the report, the README, three pictures | §5.2 — mapped; decision content in App. A6–A8 |
| Chat-only texts | 47 entries: every reply | App. E1–E47 |
| Replies not reproduced | none. Inside a reply, tool calls and files are marked by a line in square brackets. Of turn 1 the closing text is reproduced; the one-line remarks between its tool calls are summarised in §4 | — |

### 12.2 Not recoverable from the transcript **[U]**

- The text of the uploaded how-to; the table of criteria (turn 62); the report skeleton
  (turn 64); the file or files attached at turn 66 beside the pasted D5(b) files.
- The results of the assistant's own tool calls: its readings of the how-to and of the status
  documents, every sandbox test, the eight web searches, the pictures it looked at.
- The run of the gate after turn 7; any run of the healthcheck between turns 18 and 22.
- What `e1_up.sh` printed before its last line.
- The output of `serve_env.sh`; the start-up lines of the API; the four lines of the smoke test.
- What the explorer looked like; which three picks stood first for hypercholesterolemia; whether
  the forms of turns 49 and 51 were fast.
- The picker's command, split, mode and file; the names of the nine diseases.
- Whether `e5_dashboard.py` was ever started.
- The content of `d7_percell_ci.csv` and of the three `d7_paired_*` files; the two last rows of
  `paired_summary.csv`; the C3 and C8 files of random and drug_cold.
- The serve script as it stands on the box, apart from two lines.
- `requirements-serve.lock`; the versions of Streamlit, pyvis and FastAPI on the box.
- Run times; every date apart from the two given in §1.
- What the user did with the report after turn 79: the part structure, the 3-hop wording, the
  references, the diagram chosen.
- Whether anything was committed.

### 12.3 Reconciliation against the project documents and the earlier records

Looked up on 2026-11-18 in the project as it stands. None of this is part of the chat.

| # | finding |
|---|---|
| R1 | **No status document for Phase E.** The project holds status documents for Phases A to D. The chat offers one at turn 61 and writes none; the owner confirmed on 2026-11-18 that none exists. This record's §7 and §9 stand where a status document's registers would; their labels are the record's own. |
| R2 | **Layout.** The Phase C status document gives the repository as `phaseC/scripts/`, `phaseC/stretch/{S1_serving,property_tool}/`. The box has every script flat in `scripts/` (turns 2, 6, 20), as the Phase C record also notes. The first reply of this chat built on the document and failed on the box (§8.5 O1). |
| R3 | **The serve script, the key, the served name.** The Phase C status document names the image as "**digest-pinned** (`sha256:ffb2d59b…54abf52`, E-C5)" and lists the serve script and a `vllm.env` under `S1_serving/`; "retracerx-local" and the served name are in no status document. The Phase C record has both, from the script as that chat wrote it — with the key in one line. On the box the key is set in two lines (App. C7), so the script was changed by hand. The Phase C status document also says its `S1_serving/` "carries a Docker Compose (Neo4j + vLLM + app) for the demo spine"; this chat wrote a new Compose file and never saw that one. |
| R4 | **The APOC jar.** Phase B status document: "**[V] APOC 5.26.28** installed into the host plugins bind (`apoc-core.jar`)". The gate's first pattern matches that name; its failure is not explained by depth or letter case (§8.5 O8). The Phase B record notes that the folder goes to user id 7474 when the container starts. |
| R5 | **Relation names and the leak test.** Phase A status document: "the seven `01N51` "type does not exist" warnings ARE the pass condition". Phase D status document: Neo4j "uses the **underscore** `DRG_DIS__INDICATION`", the KGE files keep the hyphen — "Two artifacts, two casings — never cross-use." Phase E's probe uses the right form, on one type of seven (§8.5 O14). |
| R6 | **The AUROC sentence, and two sets of intervals.** The sentence is the Phase D status document's: "**[V] Every AUROC 95% CI includes 0.5**". The Phase D record marks it (its O59, R14), the Phase C record finds it in the Phase C report (its R7); Phase E puts it into the report and the README (§8.5 O49). The D5(b) files pasted here have the Phase D paste's point values and other interval ends — random, full set: [0.3977, 0.4759] here, [0.3998, 0.475] in the Phase D record's appendix C29 — so the files on the box come from another run, and the bootstrap of that script does not repeat. The status document's table is the July paste, rounded. In both sets the random interval lies below 0.5. |
| R7 | **Phase A and B figures in the report.** *3,943 / 1,425*: as the Phase A status document has them (positives after the collapse; negatives of 2,212). *94.5% and ~217*: there, 3,752 of 3,969 pairs before the collapse are "already a `DRG-DIS/INDICATION` edge" and 217 are not; the report's "through a shared gene" is in no project document, and its "(Stratum A)" follows a phrase of the Phase D status document ("Stratum A (~217 graph-independent)") while the evaluated Stratum A has 31, 38 and 24 pairs. *~49%*: 717 of 1,462 repoDB disease codes (A5 record). *70,380*: "`DRG-DIS` total … = every row in the label"; the leakage surface is "**7 pairs / 79,949 edges**". *190,531 nodes, 21.7M edges, 50 relations*: as the Phase A status document has them for the filtered store. *83,347 surfaces, 560 hubs*: as the Phase B status document has them. *Pool recall 0.20–0.25*: the Phase B record gives 0.2544 / 0.2308 / 0.1949 over reachable positives and 0.165 / 0.152 / 0.117 over all (§8.5 O53). *InChIKey and MONDO as resolution keys*: the A5 record has DrugBank ids and UMLS codes. |
| R8 | **D7.** The script is `d7_bootstrap_ci.py`; "d7_percell_ci.py" is the user's name for it in both chats. The files of 8 August fit the commands of the Phase D chat's turn 119. The report's KGE intervals ([0.0015, 0.0066], [0.0045, 0.0612], [0.0028, 0.0226]) differ in the last places from the Phase D status document's ([0.0016, 0.0067], [0.0050, 0.0632], [0.0027, 0.0228]); the Phase D record found the same between two runs on unchanged tables (its O66). The mock has one cell, for random: 0.0040 — after 0.0037 in Phase D and 0.0025 and 0.0046 in Phase C (Phase D record R15); a ranker's table holds only the splits of its last run (Phase D record F10). The report's intervals for the agent, graph-RAG and the baseline have no counterpart in a status document. |
| R9 | **The paired table.** The Phase D status document has nine cells; the seven of this chat agree with it after rounding. The two missing: drug_cold against graph-RAG, −0.0001 [−0.0004, 0], not significant; drug_cold against the baseline, "degenerate". Its footnote — a difference of about 2e-4 "with **zero discordant pairs**", "do not report as significant" — is what the report's `yes°` renders. The status document says the file was "computed in Phase C"; the Phase C record says by a shell block. |
| R10 | **Phase C figures.** "~7,300 picks" is 1,290 + 2,733 + 3,281 = 7,304 in the Phase C status document. The two faithfulness rows the report leaves as a band are there: random 0.2316 [0.2041, 0.2598], gap 0.7684; drug_cold 0.2564 [0.2293, 0.2835], gap 0.7436. The report's calibration rows equal that document's table. The excess of one pick in the bins is the Phase C record's O104. |
| R11 | **D-C10.** "holdout is 100% CHEMBL, so raw-id matching under-counts recovery for those 28 drugs" whose node id has the DrugBank form; "Recovery is matched on **InChIKey**". The picker matches raw ids and cites D-C10 as allowing it (§8.5 O37). A true drug whose graph node carries a DrugBank id can therefore not count as recovered in the picker. |
| R12 | **ED9 and ED10-cand; the negatives.** The Phase D status document still reads "**OPEN — deferred verify**" for ED10-cand. By the Phase D record, the check script ran at that chat's turn 134 ("RESULT: negatives are integrity-clean") and the item was declared closed there, in no status file. Phase E read the status document and reports the item as open (§8.5 O57). No line of this chat reconciles 2,212, 1,425 and the per-split counts; ED9 is not mentioned. |
| R13 | **The metric of record.** Phase D status document: "`plus_true` Stratum-A adopted as the capability metric for the agent comparison (D6/paired); `whitelist` retained for deployment framing. Final metric of record still confirmed at report time." The report uses MRR on Stratum A in `plus_true` with intervals and paired differences, Hits@10 for two systems, and gives no `whitelist` figure. Nobody says in the chat that this settles the question; the user took the report over as written. |
| R14 | **The README.** Its order of phases agrees with the Phase C status document's "**A → D (first KGE run) → B → C → D (final matrix)**". It has no step-level order; those are in the §10.2 sections of the records. "PrimeKG" comes into the chat with the user's related-work table (App. C20); it occurs in no status document and in none of the records A0 to A2; the A1 record gives Harvard Dataverse (`doi:10.7910/DVN/IYNGEV`) and the repository `mims-harvard/optimuskg` as the graph's source. Python 3.12 and `.venv-data` for Phases A to D agree with the A0 and Phase C records. |
| R15 | **The GPU** — answers the Phase C record's R9 ("No paste in this chat names the card"). Phase E's gate prints `46068 MiB` twice; the Phase D status document names an L40S. The 24 GB "L4" of the how-tos was never the box's card in Phases C to E. |
| R16 | **3-hop retrieval.** The entries cited at turn 91 read as cited. D-B11: "3-hop explodes on dense `DIS_GEN` fan-out (1,901 diseases >1,000 gene assocs, E-B9); intractable even at 90s." E-B9: "**Per-query 2-hop fallback ruled out** (dense diseases are the majority)." OB-1: "The only lever that could move Stratum-A recall off 0.0." B3-1: the run that crashed on the time-out. |
| R17 | **`requirements-phaseC.lock`** — answers a doubt of the Phase C record, which found the file advised many times and never shown written. Phase E's set-up script stops without it and ran to its end on 7 August: the file existed. |
| R18 | **Threads the Phase D record set for Phase E.** (1) The AUROC sentence is repeated: nine times, in four replies, the report and the README (R6; §8.2, thread 7). The label "val carve" and the "strict subset" claim do not occur. (2) The metric: R13. (3) The closures of ED9 and ED10-cand are not recorded; no reconciling line; the "significant" line on four pairs does not occur — what occurs are two rows marked `yes°` on 31 and 38 pairs (R9, R12). (4) No run order for D2 to D8 and no Phase A erratum (R14). (5) Phase E trains nothing. The gate only checks that the model files exist; by the contract's `kge_score` field the Phase B tools load them inside the API. (6) The mock ranker's table was made again at some time before 8 August: its cell has a new value (R8). |
| R19 | **Other threads.** *The how-to* is an upload, like those of Phases B to D; which chat wrote it is not shown (§5.2, §8.5 O69). *Prompt texts*: the chat wrote one (App. A1); the two baseline prompts inside the paste of turn 32 (App. C10) have the wording of the Phase C record's appendix A. *Not touched*: a reader for `a6_drug_collapse.parquet`; the disease map's contents; "7,776 approved-only"; a fingerprint for the reachability files; who merged the Phase A status document; the output of the filtered import (one of its seven notices is seen, R5). *The holdout bundle*: the listing of turn 4 shows the A8 reachability files inside `data/holdout/`, a folder `inference_exclusions`, and one time stamp for every file, 31 July 05:47. |
| R20 | **Glutamic acid.** The Phase B status document's open item OB-8 lists among its "Writeup caveats": "(c) whitelist contains metabolites/hormones (GLUTAMIC ACID etc. surface on raw top-K)." The explorer's first answer for diabetes is that drug (§6.4). The chat puts the result down to the 2-hop ceiling and does not mention the caveat; the report does not carry it. |

### 12.4 How this record was checked

- All 94 turns were read through the conversation tool, page by page, and noted on disk as they
  were read. User messages, pastes and all 47 replies were transcribed during that reading;
  markup escapes introduced by the tool were converted back. The documenter's own context was
  compressed during the work; the notes on disk carried it over.
- The report and the README were transcribed in full as working copies, so that their mapping
  and every quotation from them could be checked; they are not reprinted.
- Parts 6–12 were assembled from those transcriptions by script and then read in full. Every text
  in double quotation marks in Parts 1–5 was checked by script against the transcriptions or the
  project documents. Tables, code fences and cross-references were checked by script.
- Re-computed: every figure of §6.9; the line counts of the two gate runs; the word count of the
  summary; the sizes of the report and the README.
- Looked up in the project documents for §12.3: the passages quoted there, each read in its
  place. A first search that found nothing was repeated before it was believed.
- Not checked, because the documenter has no repository access: any script as it stands today;
  any file on the box; the report, the README and the pictures as the user finished them.
