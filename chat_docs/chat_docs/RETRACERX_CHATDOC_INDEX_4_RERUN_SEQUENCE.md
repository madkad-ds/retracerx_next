# ReTraceRx — Index to the conversation records — Part 4 of 7: the master re-run sequence

**What this part is.** One ordered list of what has to be run, from an empty machine to the
report's figures, for the `retracerx` project — with the numbers each step should print and the
traps that sit *between* steps. Part 1 (`RETRACERX_CHATDOC_INDEX_1_START_HERE.md`) explains the
project, the records and the words used here.

| section | contents |
|---|---|
| §1 | What this sequence is, and what it is not |
| §2 | Before starting: machine, accounts, downloads, time |
| §3 | The database container: three set-ups and what a re-run must do about them |
| §4 | The lines to run at the start of every session |
| §5 | The sequence, stage by stage |
| §6 | What is in no script: hand-written files, one-off commands, edits made on the box |
| §7 | The figures to expect, in one table |
| §8 | What a re-run will not reproduce exactly |

---

## 1. What this sequence is, and what it is not

**It is assembled, not tested.** The project was never run from start to finish in one go. It was
built step by step over five weeks, each step in its own chat. Every record has a re-run recipe
for its own step (§10). This part puts those fifteen recipes in the one order that works and adds
what no single recipe can know: what a later step changed under an earlier one. Nobody has
executed this sequence as a whole **[I]**.

**The record's §10 is the recipe; this is the map.** For every stage the commands here are the
essential ones. The record's §10.2 has them in full, §10.3 the expected figures, §10.4 what to do
when a step stops, §10.5 the traps already solved. Keep the record open beside this part. Where
this part and a record's §10 seem to differ, follow the record and treat the difference as an
error of this index.

**The scripts are not here.** They are in the repository, flat in `scripts/` — also those of
Phases C and E, whose documents place them elsewhere (Part 3 §3.3, row 1). The records list each
script and say whether its final version was ever seen to run (§5.1 of each record).

**Whose figures.** Every figure "to expect" was printed on the original machine and pasted into a
chat, unless marked **[U]** (not pasted) or **[I]**.

**The guides are not a substitute.** The two Phase A guides in the project differ from what ran in
several steps (Part 3 §3.5). The status documents have run orders for some steps only.

---

## 2. Before starting

| what | as in the original run | where |
|---|---|---|
| Machine | One Amazon EC2 instance of type `g6e.xlarge`, Amazon Linux GPU image; 30.90 GiB of memory; about 135 GB of free disk at step A3; one NVIDIA L40S graphics card with 48 GB. The login user is `ec2-user` | A0 §10.1; A3 §10.1; D §12.3 R17 |
| Access | SSH with a named host entry that forwards ports 7474 and 7687 (the database's browser page and query port) to the laptop. Only port 22 is open to the outside | A0 §10.2, step 1 |
| A terminal that survives a dropped connection | `tmux`. Needed for anything long: the download, the model training (hours), the full evaluation | A1 §10.2; D §10.2 |
| Programs | Docker (was pre-installed); `uv`, the Python installer; Python 3.12 (the system's 3.9 is too old) | A0 §10.2, steps 2 to 5 |
| The repository | A clone, with all commands run from its root. Add the ignore entries for `neo4j/data/`, `neo4j/import/`, `.venv-data/`, `data/okg_cache/` **before** the first `git add` | A0 §10.2, step 4 |
| Package versions | The first install was unpinned. Lists of exact versions were written later: `requirements-data.lock` (end of A1), a Phase B list, `requirements-phaseC.lock`, `requirements-serve.lock` (written by Phase E's set-up). A fresh machine should install from them **[I]** | A0 §10.3; A1 §10.2; E §10.2 |
| Downloads from outside | OptimusKG from Harvard Dataverse (41 files, 877.3 MB); two Broad files and one repoDB file, fetched by hand; the GDS add-on (fetched by the container at start, at A8); the APOC add-on file; the name-matching model SapBERT; the language model Qwen 3.5-9B (16.6 GB to download, 19.3 GB on disk) with a Hugging Face access token; the model server's container image | A1, A2, A8, B, C §10.1 |
| Time | Graph download: minutes. Canonical edge tables: about 17 s. Database load: under a minute. **Training the three embedding models: about 11.4 hours.** The full evaluation of the agent over three splits was too slow to finish with the model inside the Python process and was run against the served model; no total time is on record | A2 §6; A3 §10.4; D §10.7; C §8.1 F8 |

---

## 3. The database container: three set-ups

The graph database (Neo4j) runs in a container named `retracerx-neo4j`. The database files live
in the folder `neo4j/data` of the repository and survive when the container is removed and made
again. **The container was made three times, each time with different settings**, because two
add-ons were needed at different moments:

- **GDS** (Graph Data Science) — needed once, by `a8_reachability.py` at step A8, to find the
  drugs with no path to any disease.
- **APOC** — needed from Phase B on, for the bounded path search (`apoc.path.expandConfig`).

| set-up | made at | what distinguishes it | serves |
|---|---|---|---|
| 1 — plain | A0 | Two folders bound from the repository: `neo4j/data` and `neo4j/import`. No add-on | A3 (full load), A3 Step 5 (filtered load) |
| 2 — with GDS | A8 | The same two folders, plus the setting `NEO4J_PLUGINS='["graph-data-science"]'`, which makes the container download GDS at start (2.13.11 in the original run) | A8, reachability only |
| 3 — with APOC | Phase B | **Three** folders bound: data, import and `neo4j/plugins`. In the plugins folder the APOC "core" file of **exactly the server's version** (5.26.28). The `NEO4J_PLUGINS` setting is gone, so GDS is no longer loaded | Phases B, C, E |

All three use the image `neo4j:5-community`, the login `neo4j` / `retracerx`, and 4G each for heap
and page cache. The three `docker run` lines are in A0 §10.2 (step 6), A8 §10.2 (step 3) and
B §10.2 (step 0).

**What a re-run must do.** Two ways, and only the first is known to work:

1. **As in the original run — one set-up after the other.** Make set-up 1 at A0. Before
   `a8_reachability.py`, replace it by set-up 2. Before Phase B, replace it by set-up 3. A
   replacement is always three commands, and the middle one is the one the A8 guide forgot
   (failure A8-2):

   ```bash
   docker stop -t 120 retracerx-neo4j
   docker rm retracerx-neo4j          # the database files in neo4j/data are untouched
   docker run -d --name retracerx-neo4j …   # the line of the set-up wanted
   ```

2. **One container with both add-ons from the start.** This would save both replacements. **It
   was never tried in any chat.** The one failure in which an add-on would not load was at the
   start of Phase B: with an APOC file of version 5.26.2 the server stopped with
   `NoSuchMethodError … ObjectUtils.getIfNull`. The cure was the APOC file of the server's own
   version, 5.26.28. The Phase B status document blames a clash with GDS; the record doubts that
   (Part 3 §3.2, row 1). The container in its final form has no GDS, and no chat shows APOC
   5.26.28 and GDS loaded side by side. So this way is open (B §8.5 #9, #10; B §10.6; Part 5,
   thread T22). Anyone who tries it should test both before relying on it:
   `RETURN gds.version();` and one call of an APOC procedure **[I]**.

**Four things that apply to every set-up:**

- **The image tag floats.** `neo4j:5-community` resolved to 5.26.28 on 2026-07-14. A later pull
  may give another version, and then the APOC file must be the one of *that* version (A0 §11 H9;
  B §8.5 #9).
- **Folder ownership.** At every start the container takes ownership of the folders bound to it.
  Before each write into `neo4j/import` — that is, before every `a3_emit_csvs.py` and every
  `a3_import.sh` — run `sudo chown -R "$(id -u):$(id -g)" neo4j/import; chmod 755 neo4j/import`,
  *after* the container was started. Never change the owner of `neo4j/data`. The plugins folder
  needs the same before the APOC file is downloaded into it (A3 §8.1, A3-3 and the row after
  A3-5; B §8.1 F3).
- **No restart policy was set.** After the machine is started, the container is started by hand:
  `docker start retracerx-neo4j`. Stop it with `docker stop -t 120 retracerx-neo4j` before the
  machine is stopped (A3 §10.8).
- **The database holds one graph at a time.** After A3 Step 5 it holds the *filtered* graph; the
  full one is gone and can be loaded again from the same files.

---

## 4. The lines to run at the start of every session

From the repository root, in every new terminal:

```bash
export PATH="$HOME/.local/bin:$PATH"
source .venv-data/bin/activate && source scripts/okg_env.sh
export PYTHONPATH="$PWD/scripts"
```

`scripts/okg_env.sh` exists from A1 on; `PYTHONPATH` is needed from A2 on. Then, by phase:

| from | add | where |
|---|---|---|
| A3, and whenever the database is used | `docker start retracerx-neo4j`, then the `chown` of §3 | A3 §10.2, step 2 |
| Phase B | `source scripts/neo4j_env.sh` | B §10.2 |
| Phase C | `export REASONER_BACKEND=vllm` — without it the model is loaded inside the Python process, which gives other figures (§8) | C §10.2 |
| Phase E | A different set of six lines, with a second Python environment (`.venv-serve`) and `source scripts/serve_env.sh` | E §10.2; E App. A2 |

---

## 5. The sequence, stage by stage

Stages are numbered 0 to 14 in the order they must run. This is the order of the original run
(Part 1 §6), which is not the order of the letters: **Phase D's first part comes before Phase B.**

### Stage 0 — A0: the machine (record A0, §10)

SSH access, Docker, `uv`, the repository, the Python environment `.venv-data`, the database
container in set-up 1. Check: `docker exec -it retracerx-neo4j cypher-shell -u neo4j -p retracerx
"RETURN 1 AS ok;"` and the database's page at `http://localhost:7474` through the SSH tunnel.

### Stage 1 — A1: download the graph and fix its version (record A1, §10)

| step | command | expect | trap |
|---|---|---|---|
| 1 | `python scripts/a1_pin_okg.py --list` | release 2.0, RELEASED, 41 files, 877.3 MB | The script exits with code 3 if Dataverse has moved past release 2.0. Then the figures of every later step may differ (A1 §11 H1) |
| 2 | `python scripts/a1_pin_okg.py --all --allow-checksum-dispute` | 41 files; 14 verified, 27 disputes | **Not** the option-less form that how-to v2 gives: that one stops at the first disputed file and leaves a manifest with fewer files (Part 3 §3.5, row 1) |
| 3 | `python scripts/a1_audit_disputes.py` | the 27 disputes are exactly the files unchanged since release 1.0 | — |
| 4 | `python scripts/a1_census_okg.py` | 190,531 nodes; 21,813,816 edges; 27 edge labels; 36 relations; leakage surface 79,949 edges | — |
| 5 | write `a1_decisions.json` | `graph_variant = full` | **Written by hand**, not by a script (§6) |
| 6 | `uv pip freeze > requirements-data.lock`; commit | — | — |

### Stage 2 — A2: canonical tables, outside sources, join keys (record A2, §10)

| step | command | expect | trap |
|---|---|---|---|
| 1–4 | `a2_source_policy.py`, `a2_canon_nodes.py`, `a2_canon_edges.py`, `a2_verify_canon.py` | `canon_nodes.parquet` 190,531 rows; 27 edge files, 21,813,816 rows; nine gates pass | — |
| 5 | download the two Broad files by hand and record their fingerprints | `repo-drug-annotation-20200324.txt`, `repo-sample-annotation-20240610.txt`; both carry the internal date 8/18/2025 | The recording command exists only in the record (A2 App. D12). A newer Broad file changes every Broad figure |
| 6 | download repoDB (`full.csv`) by hand to `data/sources/repodb_full.csv` and record its fingerprint | 13,558 rows | Command only in the record (A2 App. D10) |
| 7 | `a4_broad_join.py` | 7,540 compounds; 2,718 Launched; 1,734 matched | Named after A4 but belongs here. **Make sure `broad_compounds.parquet` is on disk afterwards**: in the original run it was missing at A4 (failure A4-1) |
| 8–10 | `a5_key_probe.py`, `a6_dis_headroom.py`, `a6_freeze_keys.py` | `a6_keys.json` with reach 1,734 / 1,905 / 719 | The 719 is what this step writes. Leave it: later scripts tolerate the difference to 717 (Part 5, thread T4) |

### Stage 3 — A3: load the full graph (record A3, §10)

| step | command | expect | trap |
|---|---|---|---|
| 1 | start the container; `chown` (§3) | — | The `chown` comes after the start, every time |
| 2 | `python scripts/a3_emit_csvs.py` | 57 relationship types; `edges_full.csv` with 21,813,816 rows | — |
| 3 | `bash scripts/a3_import.sh --variant full` | 190,531 nodes; 21,813,816 relationships; 88,009,465 properties; gate 8 of 8 | The final versions of this script and of the next were never seen to run (A3 §10.6) |
| 4 | `python scripts/a3_lcc_excluded.py` | 1,167 nodes outside the main body: 982 drugs, 164 phenotypes, 15 diseases, 6 exposures; 430 components | Needed by A4, A6 and A7. If the script cannot find the file of main-body nodes, pass it with `--lcc-nodes` (failure A3-6) |

### Stage 4 — A4: the candidate drugs (record A4, §10)

`python scripts/a4_candidate_universe.py` → 1,713 compounds after 21 nodes outside the main body
are dropped; **1,700** whitelist nodes; 16,015 drug–target rows; 66 target names without a gene;
345 approval disagreements. Run `a4_broad_join.py` first only if `broad_compounds.parquet` is
absent.

### Stage 5 — A5: the answer list (record A5, §10)

| step | command | expect |
|---|---|---|
| 1 | `python scripts/a5_gold_set.py --repodb data/sources/repodb_full.csv` | 10,602 pairs; 8,390 positives; 2,212 negatives; 614 conflicts; drug reach 1,905 of 2,381; disease reach 717 of 1,462, with a warning "717 vs a6_keys 719"; 3,969 evaluable positives |
| 2 | `python scripts/a5_circularity.py` | 3,752 of 3,969 (94.5%) already an edge of the graph |

A5 needs nothing from A3 or A4 and could run before them.

### Stage 6 — A6: identifier tables and merge rules (record A6, §10)

Four scripts, **in this order**:

```bash
python scripts/a6_collapse_rules.py
python scripts/a6_emit_crosswalks.py
python scripts/a6_ratify_drug_collapse.py
python scripts/a6_verify.py
```

Expect: 75 groups of same-structure drug nodes; 21 disease codes on more than one node;
`drug_xwalk` 16,766 rows (6,590 with a DrugBank number, 3,395 with a Broad name); `disease_xwalk`
25,348 rows; reach 717 and 1,905; ratification 19 of 19; nine gates pass.

**Trap.** The first script writes the decisions file whole. Run alone later, it wipes what the
other three added. Never run it on its own again; do not pass `--allow-a4-rerun` to the third
(A6 §8.5 #7; A6 §10.5).

### Stage 7 — A7: the answer edges listed, the holdout cut (record A7, §10)

| step | command | expect | trap |
|---|---|---|---|
| 1 | `python scripts/a7_leakage_holdout.py` | 79,949 edges to remove in 7 (label, relation) pairs; evaluable positives 3,969 before and 3,943 after the merge of duplicate disease nodes; negatives 1,425; splits (positives / negatives) random 732 / 319, drug-cold 916 / 323, disease-cold 784 / 208; exclusion lists 56,809, 10,997 and 982 | **This draws the three splits again.** The two cold splits should come out as before; the random one may not, because its draw depends on the order of rows (A7 §8.5 #5). To reproduce the reported figures, use the frozen bundle of the original run if it is at hand and compare by the checksums in `data/holdout/MANIFEST.json` (§8) |
| 2 | `python scripts/a7_verify.py` | 10 of 10 | — |

### Stage 8 — A3 Step 5: load the graph without the answer edges (record A7, §10; record A3, §10.2 step 7)

```bash
sudo chown -R "$(id -u):$(id -g)" neo4j/import; chmod 755 neo4j/import
python scripts/a3_emit_csvs.py --removed data/holdout/removed_edge_ids.csv --skip-nodes
bash scripts/a3_import.sh --variant filtered
```

Expect: 190,531 nodes; **21,733,867** relationships; 87,689,669 properties; 50 types; gate 10 of
10. The gate prints seven notices with the code `01N51` ("type does not exist"): they are the
pass condition — the seven removed kinds are gone — not errors. The output of this load was never
pasted in a chat **[U]** (A7 §6.6).

Then `python scripts/a8_edgeless_check.py`: 86 of the 1,700 whitelist drugs and 13 of the 466
drugs of the disease-cold holdout have no edge left. **Do not run `a8_reachability_check.sh`**: it
never finished a run (A7 §8.5 #15).

### Stage 9 — A8: training triples and reachability (record A8, §10)

| step | command | expect | trap |
|---|---|---|---|
| 1 | `python scripts/a8_emit_kge.py` | 21,733,867 filtered edges; 50 relations; 5,761 self-loops dropped; `data/kge_triples.tsv` with **21,728,106** triples | Needs no database |
| 2 | `python scripts/a8_verify.py` | five lines `[PASS]` | Its third check cannot fail (Part 3 §3.1, row 7). The real check on answer edges is in Phase D's first step |
| 3 | replace the container by **set-up 2** (§3) | the log shows GDS installed; `RETURN gds.version();` | `docker rm` between stop and run |
| 4 | `python scripts/a8_reachability.py` | GDS 2.13.11; 190,532 nodes projected (one marker node more than the graph); **6,801** unreachable drugs, 4,333 of them without any edge; holdout drugs unreachable: 23 of 466, 16 of 318, 20 of 480 (disease-cold, drug-cold, random); whitelist **135 of 1,700** unreachable, **1,565** left | Use the complete script of turn 15 of the A8 chat, not the excerpt in the A8 guide (failure A8-3). It writes three files under `data/holdout/` |

### Stage 10 — Phase D, first part: the embedding baseline (record D, §10)

No database is needed. All three splits go through each script in one call.

| step | command | expect | trap |
|---|---|---|---|
| 1 | `python scripts/check_a8_reachability.py` | random 20, drug_cold 16, disease_cold 23 | The script's own "expected" marks are wrong; read the numbers |
| 2 | `python scripts/d1_assemble_kge_data.py --splits random disease_cold drug_cold` | relation `DRG-DIS__INDICATION`; 57,601 removed "used for" edges, 57,560 after the merge; 22 identifiers rewritten; test pairs kept / left out 727 / 5, 783 / 1, 903 / 13 | In the original run two things had to be corrected on the box before the first run: the merge table is under `data/manifest/`, and the identifier column is `okg_dis_id`. Check that the repository's copy has both (D §8.1 F1) |
| 3 | `python scripts/d2_train_kge.py --splits random disease_cold drug_cold --sanity --batch-size 8192 --epochs 300` | one RotatE model per split; 2 h 52 min, 4 h 36 min and 234.5 min in the original run | **Remove any leftover checkpoint** `~/.data/pykeen/checkpoints/rotate_<split>.pt` first, or the training resumes from it (D §8.5 O30). The script on the box had been patched by hand (§6). In `tmux` |
| 4 | `python scripts/d2_verify_ranking.py --split disease_cold` | — | — |
| 5 | `python scripts/d3_evaluate_kge.py --splits random disease_cold drug_cold`, and again with `--candidate-mode whitelist` | Stratum A in mode `plus_true`: n 38 / 31 / 24; share in first ten 0.0526 / 0.0 / 0.0417; mean reciprocal rank 0.0282 / 0.0036 / 0.0111. Pairs with an unreachable drug 22 / 28 / 32. In mode `whitelist` Stratum A has 6 / 4 / 4 | — |
| 6 | `python scripts/d4_harness.py --ranker kge …` in both modes, and `--ranker mock` | the same figures as step 5 for the embedding model | **One call per system and mode, with all three splits**: each call replaces that system's result table (D §8.1 F10) |
| 7 | `python scripts/d5b_auroc_kge.py` | AUROC over strata A and B together 0.437 / 0.4767 / 0.5076 | — |
| 8 | `python scripts/d7_bootstrap_ci.py` | embedding model minus random order: 0.0245 / 0.0003 / 0.0097 | Intervals differ a little from run to run (§8) |
| 9 | `python scripts/d8_error_analysis.py` | median rank 508 / 610 / 420 among about 1,565 drugs (D §6.7) | — |

Figures are in the order random / disease-cold / drug-cold. The full options of steps 6 to 9 are
in D §10.2; no project document other than the record has them.

### Stage 11 — Phase B: retrieval (record B, §10)

Needs stage 10: one trained model per split.

| step | what | expect | trap |
|---|---|---|---|
| 0 | Replace the container by **set-up 3** (§3): make `neo4j/plugins`, set its owner, download the APOC core file of the server's version into it, `docker run` with three folders | the log line "Bolt enabled on 0.0.0.0:7687." and APOC found by the session lines | The wrong APOC version stops the server at start. Commands in B §10.2, step 0 |
| 1 | B0: `b0_env_phaseB.sh`; `uv pip install jsonschema` | — | — |
| 2 | B1: `b1_build_link_dict.py` | 36,345 disease nodes, 25,348 kept; 83,347 names over 25,344 nodes | — |
| 3 | B2: `b2_build_index.py`; `b2_link.py --selftest --debug` | — | Downloads the name-matching model once |
| 4 | B3: `b3_discover_types.py`; `b3_compute_hubs.py`; **then the one-off command that writes the edge counts into `b3_rel_types.json`**; put `b3_metapath.json` in place; `b3_retrieve.py MONDO_0001024 --show 2` | 27 composite types in the path template; 560 over-connected nodes; whitelist 1565 | Two silent traps. Without the one-off, every path gets the same rarity value. Without `b3_metapath.json`, the script falls back to a wrong template and returns "0 candidate drugs" with no error (B §8.1 F5, F6). Run `b3_discover_types.py` again and the counts are gone |
| 5 | B4: put `b4_config.json` in place (weights 0.2 / 0.4 / 0.4); `b4_rank.py MONDO_0005148 --split disease_cold` | — | — |
| 6–7 | B5 `b5_serialize.py`; B6 `b6_tools.py` | — | — |
| 8 | B7: `b7_eval.py` once per split; `b7_stratumA.py` | share of reachable true drugs retrieved at any rank 0.2544 / 0.2308 / 0.1949; in the first twenty 0.0335 / 0.0478 / 0.0383; diseases with no candidate 3 / 11 / 13; pairs the graph never held 33 / 38 / 26, none retrieved (order: disease-cold / random / drug-cold) | `b7_stratumA.py` reads the disease-cold file whichever split ran last; copies edited with `sed` were used for the other two (B §10.2, step 8). Keep the retrieval depth at two hops: three hops time out |

The two settings files `b3_metapath.json` and `b4_config.json` are reprinted in B App. A.

### Stage 12 — Phase C: the agent (record C, §10)

Needs stage 11, stage 10 and `d4_harness.py`.

| step | what | expect | trap |
|---|---|---|---|
| 1 | Packages with the PyTorch version held: `uv pip install -U transformers --constraint <(uv pip freeze \| grep -i '^torch==')`, likewise `accelerate`, `xgrammar`, `langgraph` | — | Or install from `requirements-phaseC.lock` **[I]** |
| 2 | Session lines with `export REASONER_BACKEND=vllm` | — | — |
| 3 | `bash scripts/c1_serve_vllm_fp16.sh` | a container `retracerx-vllm` serving the model under the name `reasoner`, with the key `retracerx-local` | **The script as delivered does not work.** It must be run *without* the flag `--guided-decoding-backend` and with the image fixed to the fingerprint `vllm/vllm-openai@sha256:ffb2d59b1c059a5bd8d781320c9f5189de8293693b7d95da54befddaa54abf52`. The served model takes about 18 GB of the graphics card |
| 4 | `c0_preflight.py` | 0 hard, 0 soft | — |
| 5 | `c1_smoke_reasoner.py`; `c2_agent.py`; `c2_smoke_agent.py`; `c3_verify.py` | — | **The request the agent sends must carry the hand edits** (§6): the output shape under `response_format`, and the model's "thinking" switched off. Without them nothing the model returns can be parsed (C §8.1 F10) |
| 6 | `c5_run.py --ranker mock --splits random` | — | — |
| 7 | `c5_run.py --ranker <system> --splits random disease_cold drug_cold --candidate-mode plus_true` for `kge`, `graph_rag`, `ungrounded_llm`, `grounded_agent`; then with `whitelist` | — | All three splits in one call, as in stage 10 step 6 (C §8.1 F11) |
| 8 | `c3_faithfulness_eval.py --split <split>` | share of picks without verified support 0.2465 / 0.2316 / 0.2564; diseases without an answer 3 / 17 / 21; failed citations 0 (order: disease-cold / random / drug-cold) | — |
| 9 | the paired comparison: nine runs of `c5_paired_delta.py`, collected into `data/phaseC/paired/paired_summary.csv` | nine rows; in six the interval of the difference includes zero; the three that exclude it are all against the baseline without the graph and are tiny (−0.0002, −0.0001, −0.0032) (C §6.15) | **A block of shell commands**, not a script (§6) |
| 10 | `c8_calibration_eval.py --split <split>` | abstention 0.0224 / 0.0576 / 0.0595 (order: disease-cold / random / drug-cold) | — |

Step C7 (scoring by a domain expert) is written and was never run.

### Stage 13 — Phase D, second part (record D, §10.2, steps 12 on)

`d7_bootstrap_ci.py` again, now over all systems; then with `--paired grounded_agent kge_rotate`
and `--paired grounded_agent ungrounded_llm`. The output of these runs is not in any transcript
**[U]**; the figures are known through the replies. Then D3 once more and
`check_holdout_negatives.py` (319 / 208 / 323 negatives; clean).

### Stage 14 — Phase E: the web interface, the explorer (record E, §10)

The path that worked uses the two containers as they are — the database in set-up 3, the model
server from stage 12 — and does **not** use the start script `e1_up.sh` or the Compose file, which
failed (E §8.1 F4).

| step | command | expect | trap |
|---|---|---|---|
| 1 | `python scripts/e0_preflight.py` | the gate's last form was not seen to run **[U]** | — |
| 2 | `bash scripts/e0_bootstrap.sh` | a second environment `.venv-serve`; writes `requirements-serve.lock` | Needs `requirements-phaseC.lock` |
| 3 | the six session lines of Phase E | — | E App. A2 |
| 4 | `python scripts/e1_healthcheck.py` | "E1 HEALTH: OK ✅  (0 hard, 0 soft)"; the model served as `reasoner`; APOC 5.26.28 | — |
| 5 | `uvicorn e2_api:app --host 127.0.0.1 --port 8080`; `python scripts/e2_smoke_api.py` | "SMOKE OK ✅" | The start lines name the file without its folder: run from `scripts/` or give the path (E §8.5 O70) |
| 6 | `streamlit run e4_ui.py --server.port 8501`; on the laptop `ssh -N -L 8501:localhost:8501` to the box | the explorer in the browser | — |
| 7 | `python scripts/e6_pick_demos.py` | nine diseases | — |
| leaving | `docker stop retracerx-vllm retracerx-neo4j` | — | — |

The report, the diagrams and the README are documents written in the chat, not outputs of a
script (E §5.2).

---

## 6. What is in no script

A checkout of the repository is not enough. These things were typed, pasted or edited by hand in
the original run. The record named in the last column reprints the text or says how to
reconstruct it.

| stage | what | where |
|---|---|---|
| A1 | `a1_decisions.json`, the file that says the full graph is used | A1 App. A |
| A2 | The downloads of Broad and repoDB, and the two commands that record their fingerprints | A2 App. D10, D12 |
| A3 | `a3_decisions.json`, a fixed file delivered with the scripts | A3 App. A |
| A8 | The three commands that replace the container; the checks in the database before the reachability run | A8 §10.2; A8 App. D6, D7 |
| D | Hand patches to `d2_train_kge.py` on the box; the pasted commands that recovered the first model from its checkpoint | D §8.1 F3 to F5; D App. D1, D2 |
| B | The container commands of step 0; the one-off that writes edge counts into `b3_rel_types.json`; the two settings files; the output schema cut out of the contract document; the edited copies of `b7_stratumA.py` | B §10.2; B App. A, App. D |
| C | **The request body in `VLLMReasoner.generate_json`**, edited three times on the box; **the model server's start script**, with a flag removed and the image fingerprint put in; the shell block that builds `paired_summary.csv`; where the scripts lie (`scripts/`, not `phaseC/scripts/`) | C §10.2; C §8.5 O71; C App. D |
| E | The model server's start script as changed since Phase C; the key `retracerx-local` and the served name `reasoner`, which are in no status document | E §12.3 R3; E §10.2 |

---

## 7. The figures to expect, in one table

Order of the three splits: random / disease-cold / drug-cold.

| after stage | figure | value |
|---|---|---|
| 1 | nodes; edges; edge labels; relations | 190,531; 21,813,816; 27; 36 |
| 1 | edges that give answers away | 79,949 |
| 2 | Broad compounds; Launched; matched by structure | 7,540; 2,718; 1,734 |
| 2 | repoDB rows; unique pairs | 13,558; 10,602 |
| 3 | full load: relationships; types; properties | 21,813,816; 57; 88,009,465 |
| 3 | nodes outside the main body; drugs among them | 1,167; 982 |
| 4 | whitelist nodes | 1,700 |
| 5 | positives; negatives | 8,390; 2,212 |
| 5 | drug reach; disease reach | 1,905 of 2,381; 717 of 1,462 |
| 5 | evaluable positives; already edges | 3,969; 3,752 (94.5%) |
| 6 | drug groups; disease codes merged; ratified | 75; 21; 19 of 19 |
| 7 | evaluable positives after the merge; negatives | 3,943; 1,425 |
| 7 | holdout positives / negatives | 732 / 319 · 784 / 208 · 916 / 323 |
| 8 | filtered load: relationships; types | 21,733,867; 50 |
| 9 | triples | 21,728,106 |
| 9 | unreachable drugs; of the whitelist; candidates left | 6,801; 135; 1,565 |
| 10 | Stratum A, mode `plus_true`: pairs | 38 · 31 · 24 |
| 10 | embedding model on Stratum A: share in first ten | 0.0526 · 0.0 · 0.0417 |
| 10 | pairs with an unreachable drug | 22 · 28 · 32 |
| 11 | share of reachable true drugs retrieved at any rank | 0.2308 · 0.2544 · 0.1949 |
| 11 | diseases with no candidate | 11 · 3 · 13 |
| 12 | agent: share of picks without verified support | 0.2316 · 0.2465 · 0.2564 |
| 12 | agent: diseases without an answer | 17 · 3 · 21 |
| 12 | agent on Stratum A: mean reciprocal rank | 0.0285 · 0.0018 · 0.0051 |

---

## 8. What a re-run will not reproduce exactly

| what | why | where |
|---|---|---|
| The random split | Its draw depends on the order of rows in a table. The seed alone does not fix it | A7 §8.5 #5 |
| The "chance" figures of the random order | The mock system gives another order in every process; four different values for one cell are on record | D §8.5 O49; C §8.5 O60; E §8.5 O56 |
| The ends of the intervals | The re-sampling depends on row order; two pastes of the same quantity differ in the third decimal | D §8.5 O66; E §8.5 O55 |
| The agent's figures with the model inside the Python process | The in-process model and the served model give different outputs. Reported figures are from the served one. Two full passes with the served model still differ by one or two decisions per split | C §8.5 O70, O81, O104 to O106 |
| Anything, if an outside source has moved | Dataverse past release 2.0; a newer Broad or repoDB file; another Neo4j version behind the same image tag; a newer GDS; newer Python packages where no version list is used | A1 §10.6; A2 §10.6; A0 §10.3; A8 §10.6 |
| The embedding models, bit for bit | Not claimed anywhere; two of the three trainings recorded neither their best epoch nor the library versions | D §8.5 O29, O32; D §11 #12 |

If the purpose is to check the reported figures and not to rebuild from nothing, the shortest
sound path is to keep the original `data/holdout/` bundle and the three trained models, and to
start at stage 11 **[I]**.
