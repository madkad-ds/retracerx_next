# ReTraceRx — Conversation record: Phase B (Graph-RAG retrieval) — Part 5 of 12: re-run recipe, enhancement hooks, gaps and reconciliation

Continues Parts 1–4 (§0–§9). The rules this record follows, the evidence tags and the jargon are
set out at the top and in §0 of Part 1. In brief: **[V]** = visible in the chat transcript ·
**[I]** = the documenter's own inference or observation · **[U]** = not recoverable from the
transcript. *App.* references point into Parts 6–12.

This part is the chat as it stood. Information from later project documents appears only where it
is headed "later status", and in §12.3.

**Amended at the index (2026-11-19).** One statement of the documenter's, the note of §12.3 R13,
was corrected; the earlier wording stands beside it in parentheses. See entry AM3 of the register
of amendments in the project index (`RETRACERX_CHATDOC_INDEX_…`). Nothing else in this part was
changed.

---

## 10. Re-run recipe — Phase B on a fresh machine

Commands are the chat's. Expected output is what the user's pastes showed.

### 10.1 What must exist before Phase B

| item | from | note |
|---|---|---|
| The repo clone, `.venv-data` (Python 3.12.13; torch 2.13.0+cu130; polars; the `neo4j` driver; PyKEEN), `scripts/okg_env.sh`, Docker | A0–A8, Phase D | B0 stops if torch is not 2.13. |
| `data/canon/canon_nodes.parquet`, `data/canon/canon_edges/<LABEL>.parquet` | A2 | Dictionary; sources. |
| `data/manifest/a3_type_table.parquet` | A3 | Edge counts per type, for the ranking. |
| The filtered store in `neo4j/data` (50 relationship types, `_Meta` marker) | A3 Step 5 (A7 chat) | The preamble prints the marker. |
| `data/holdout/candidate_whitelist_reachable.csv` (1,565) | A8 | — |
| `data/holdout/splits/<split>_holdout_positives.csv`, `data/holdout/removed_edge_ids.csv` | A7 | For B7 only. |
| `artifacts/kge_rotate_<split>/trained_model.pkl`, `artifacts/kge_data/<split>/train_factory/`, `d1_meta.json`, for the three splits | Phase D's first run | Without them B4 ranks with a warning and no KGE term. |
| The 13 scripts in `scripts/`; `docs/retrieval_contract_v1.md` | the repository | — |
| `data/retrieval/b3_metapath.json`, `data/retrieval/b4_config.json` | the repository, or App. A9 and A8 | **Without the first, retrieval silently returns nothing useful (§10.4).** |
| Network access to `huggingface.co` (SapBERT) and to the APOC release page | — | Once. |

### 10.2 Steps

**Every session** (repo root; turn 37, App. D1):

```bash
export PATH="$HOME/.local/bin:$PATH"
source .venv-data/bin/activate
source scripts/okg_env.sh
export PYTHONPATH="$PWD/scripts"
source scripts/neo4j_env.sh      # starts container, waits for Bolt, exports NEO4J_*, sanity-pings
```

**Step 0 — the database container, with APOC.** The chat reached the working state by a detour
(§8.2). Its last commands, in the order that works on a machine where the container does not exist
yet (turn 55, App. D13; `<newest_5.26.x>` was 5.26.28 on the box, the server's own version):

```bash
mkdir -p /home/ec2-user/retracerx/neo4j/plugins
sudo chown -R "$(id -u):$(id -g)" /home/ec2-user/retracerx/neo4j/plugins
APOC_VER=<newest_5.26.x>
curl -fL -o /home/ec2-user/retracerx/neo4j/plugins/apoc-core.jar \
  "https://github.com/neo4j/apoc/releases/download/${APOC_VER}/apoc-${APOC_VER}-core.jar"
docker run -d --name retracerx-neo4j \
  -p 7474:7474 -p 7687:7687 \
  -v /home/ec2-user/retracerx/neo4j/data:/data \
  -v /home/ec2-user/retracerx/neo4j/import:/var/lib/neo4j/import \
  -v /home/ec2-user/retracerx/neo4j/plugins:/var/lib/neo4j/plugins \
  -e NEO4J_AUTH=neo4j/retracerx \
  -e NEO4J_server_memory_heap_max__size=4G \
  -e NEO4J_server_memory_pagecache_size=4G \
  neo4j:5-community
sleep 20 && docker logs --tail 30 retracerx-neo4j | grep -iE "bolt enabled|apoc|getIfNull|error"
```

Expect "Bolt enabled on 0.0.0.0:7687." (App. C16), and from the preamble — as `b3_discover_types.py`
printed it (App. C18) — APOC 5.26.28, 50 relationship types, and the marker with
`'graph_variant': 'filtered'`. If a container of that name exists, see §10.4 and §10.6.

**Step 1 — B0.**

```bash
bash   scripts/b0_env_phaseB.sh
uv pip install jsonschema
```

Expect (App. C4): `torch 2.13.0+cu130 | cuda? True` twice, `faiss 1.14.3 | rapidfuzz 3.14.5 |
transformers 4.57.6`, `wrote requirements-phaseB.lock`, `SapBERT cached OK`. The second line is
turn 101's; the lock file is written by the first **[I]**.

**Step 2 — B1.**

```bash
python scripts/b1_build_link_dict.py
```

Expect (App. C3):

```
DIS nodes: 36345 -> 25348 after OBA drop (10997 OBA removed)
surface rows: 83347  by src: {'name': 25344, 'synonym:exact': 57485, 'concept_name': 481, 'snomed_full_name': 37}
excluded (broad/narrow/related) surfaces skipped: 24934
distinct disease nodes: 25344
ambiguous surfaces (same string -> multiple nodes): 2494
```

The validation snippet is App. D2.

**Step 3 — B2.**

```bash
python scripts/b2_build_index.py
python scripts/b2_link.py --selftest --debug
```

The first command's output was never pasted; by the reply it should say `device=cuda`, and
`ntotal=83347`; the index file should be 256,042,029 bytes. The second: App. C5.

**Step 4 — B3.**

```bash
python scripts/b3_discover_types.py
python scripts/b3_compute_hubs.py
```

Expect "relationship types: 50 (expect 50)" and the 33 relation names (App. C18); "blacklisted hubs
(degree >= 3000): 560" (App. C20). Then put the edge counts into `b3_rel_types.json` — the script
does not (turn 87, App. D16):

```bash
python - <<'PY'
import json, polars as pl
tt = pl.read_parquet("data/manifest/a3_type_table.parquet")
counts = {r["type"]: r["census_count"] for r in tt.select(["type","census_count"]).iter_rows(named=True)}
p = "data/retrieval/b3_rel_types.json"
rt = json.load(open(p)); rt["census_counts"] = counts
json.dump(rt, open(p, "w"), indent=2, default=str)
PY
```

(the chat's version also prints the counts, App. C29). With `data/retrieval/b3_metapath.json` in
place in its final form (App. A9):

```bash
python scripts/b3_retrieve.py MONDO_0001024 --show 2
```

Expect (App. C42): `metapath: 27 composite types | hubs blacklisted: 560 | whitelist: 1565` and
`disease MONDO_0001024 -> 20 candidate drugs (20 paths)`.

**Step 5 — B4.** With `data/retrieval/b4_config.json` in place (App. A8):

```bash
python scripts/b4_rank.py MONDO_0005148 --split disease_cold
```

Expect `KGE split=disease_cold: 190284 entities, relation=DRG-DIS__INDICATION`, no warning line,
and the list of App. C31 (first GLUTAMIC ACID, score 0.7164) — see §10.6 on the configuration
under which that list was produced.

**Step 6 — B5.**

```bash
python scripts/b5_serialize.py "type 2 diabetes" --split disease_cold --out /tmp/t2d_contract.json
```

Expect App. C32. To check the contract against its schema, run the command of App. D17 (it writes
`docs/retrieval_contract_v1.schema.json`); expect "contract validates against v1.0 schema".

**Step 7 — B6.**

```bash
python scripts/b6_tools.py "type 2 diabetes"
```

Expect App. C36.

**Step 8 — B7.**

```bash
python scripts/b7_eval.py --split disease_cold
python scripts/b7_eval.py --split random
python scripts/b7_eval.py --split drug_cold
python scripts/b7_stratumA.py
sed 's/b7_disease_cold_perquery/b7_random_perquery/' scripts/b7_stratumA.py > /tmp/sa_random.py && python /tmp/sa_random.py
sed 's/b7_disease_cold_perquery/b7_drug_cold_perquery/' scripts/b7_stratumA.py > /tmp/sa_drug.py && python /tmp/sa_drug.py
```

Expect the tables of App. C43, C46, C47 and the three blocks of App. C45, C47; no "WARN" line.

### 10.3 Checkpoints at a glance

| checkpoint | value |
|---|---|
| Disease nodes / after OBA drop | 36,345 / 25,348 |
| Dictionary rows / nodes / ambiguous surfaces | 83,347 / 25,344 / 2,494 |
| Index | 83,347 vectors × 768 |
| Linker | "type 2 diabetes" → `MONDO_0005148`, 0.98; "asthma" → `MONDO_0004979`, 1.0 |
| Store | 50 types; 12 labels; marker: filtered, 21,733,867 edges |
| Hubs | 560 (ANA 280 · GEN 194 · PHE 78 · CCO 6 · MFN 2) |
| Metapath | 27 types, 2 hops |
| KGE entities | 190,284 (disease_cold) · 190,490 (random) · 190,486 (drug_cold) |
| Positives / diseases | 784 / 134 · 732 / 295 · 916 / 353 |
| Reachable | 507 · 481 · 549 |
| Pool recall, reachable | 0.2544 · 0.2308 · 0.1949 |
| recall@20, reachable | 0.0335 · 0.0478 · 0.0383 |
| Median hit rank | 77 · 83 · 85 |
| Diseases without candidates | 3 · 11 · 13 |
| Stratum A / with reachable drug / found | 33 / 4 / 0 · 38 / 5 / 0 · 26 / 4 / 0 |

### 10.4 If a step stops — or does not stop

The first nine rows occurred in the chat; the rest are read from the script text.

| message or sign | meaning | do |
|---|---|---|
| `APOC: MISSING (…Unknown function 'apoc.version'…)` | No APOC jar in the plugins folder. | Step 0. |
| `neo4j did NOT become ready in ~120s`, then a `ServiceUnavailable` traceback; container "Exited (1)" | The server did not start. In the chat: an APOC jar of version 5.26.2 on server 5.26.28. | `docker logs --tail 60 retracerx-neo4j`. Use the jar whose version is the server's (§8.5 #9). |
| `Warning: Failed to open the file …/neo4j/plugins/apoc-core.jar: Permission denied` | The folder belongs to the container's user after its first start. | `sudo chown -R "$(id -u):$(id -g)" …/neo4j/plugins`. Never on `neo4j/data`. |
| `Error response from daemon: container … is not running` on `docker exec` | The container is stopped. | Work on the host folder instead; then `docker start`. |
| `TypeError: Object of type DateTime is not JSON serializable` | A copy of `b3_discover_types.py` older than turn 59. | Use the repository version. |
| **`metapath: 9 composite types`** and `0 candidate drugs` — no error | `data/retrieval/b3_metapath.json` is missing; the fallback is active. | Put the file in place. The header must read 27. |
| `WARN: no census_counts in b3_rel_types.json — specificity is neutral (0.5).` | The edge counts are not in the file — always the case after `b3_discover_types.py` has run. | The command of Step 4. |
| `ModuleNotFoundError: No module named 'jsonschema'` | Not installed. | `uv pip install jsonschema`. |
| `…TransactionTimedOutClientConfiguration…` from `b3_retrieve.py`, or `WARN <id>: retrieval failed (ClientError) -> 0 candidates` lines in B7 | The path search ran into its time-out. In the chat: `max_level` 3. | Check `max_level` in `b3_metapath.json` (App. D19). |
| `FileNotFoundError: data/canon/canon_nodes.parquet not found. …` | Phase A's output is not where B1 looks. | — |
| `AssertionError: Phase A/D pin torch 2.13.0 — abort, do not clobber it` | Another torch is installed. | Restore the environment; do not let B0 install over it. |
| `FileNotFoundError: Run b2_build_index.py first …` / `RuntimeError: index/meta mismatch — rebuild with b2_build_index.py` | Index missing, or built from another dictionary. | Step 3. |
| `FileNotFoundError: … candidate_whitelist_reachable.csv missing (A8/D35 reachable whitelist).` / `… b3_rel_types.json missing — run b3_discover_types.py first.` | — | A8; Step 4. |
| `RuntimeError: composite_types not in graph: […]` | A type in the config is not in the store. | Compare with App. C19. |
| `WARN: KGE artifacts for split '…' not found (…) — ranking graph-only (kge=None).` | Not a stop. Phase D's files are missing for that split. | Results will differ from §10.3. |
| `RuntimeError: indication relation … absent from factory vocab` | `d1_meta.json` and the factory disagree. | Phase D. |
| `FileNotFoundError: …_holdout_positives.csv not found — check the split name / holdout bundle.` | — | A7. |
| `!! N types, expected 50 — you may be on the FULL (unfiltered) store …` | Not a stop. The store is not the filtered one. | Stop and re-import (A3 Step 5). |

### 10.5 Traps already handled — do not re-solve

- Do not run the Phase B how-to's code as written: paths, column names, the id property, relation
  names and the label filter are wrong for this graph (App. A5).
- The link key is the node's `id` as stored; the colon form is for display.
- Do not harvest every synonym key: broad, narrow and related synonyms are left out.
- Do not put relation names into the metapath; use composite types. `AFFECTS`,
  `PARTICIPATES_IN` and `GENE_ASSOCIATED_WITH_CONDITION` do not exist; the gene–disease type is
  `DIS_GEN__ASSOCIATED_WITH`.
- Do not copy an APOC jar into a container whose plugins folder is not mounted; bind the folder.
- Do not raise `max_level` to 3 with this search: 30 of 134 diseases time out at 30 s, and one
  still at 90 s with four bridge types removed.
- Do not read specificity before the edge counts are in `b3_rel_types.json`.
- The KGE relation is `DRG-DIS__INDICATION`, with a hyphen, read from `d1_meta.json`; score a
  split's pairs with that split's model.
- Do not put a 0 where there is no KGE score.
- Do not re-implement the path identifier; import `compute_path_id`.
- Treat what the tools return as read-only.
- `b7_stratumA.py` reads the disease-cold file whatever split was run last.

### 10.6 Later-status notes and what could differ on a fresh machine

- **The pasted outputs for type 2 diabetes (Steps 5–7) were produced before the metapath was
  changed** — with 31 types and three hops (turns 80–104). No output for that disease under the
  final 27-type, two-hop file is in the chat. If its first 500 drug-ended paths were all two-hop
  paths, as the samples suggest, the results are the same **[I]**; the header line will read 27.
- **Step 0 is not the A8 container.** Step A8 created the container with
  `-e NEO4J_PLUGINS='["graph-data-science"]'` (A8 record, §10). The line above has no such variable.
  To re-run A8's reachability script the GDS plugin has to be present again; whether GDS and APOC
  load side by side in the final container is not shown (§8.5 #9, #10).
- **Order of phases.** Phase C doc: "**A → D (first KGE run) → B → C → D (final matrix)**". Phase B
  needs Phase D's models, not its evaluation.
- **Later status of the two decision files:** the Phase C doc still has the weights at
  0.2 / 0.4 / 0.4 and `TOP_K` at 20, both as open items (OB-C2, OB-C3), and the fallback of
  `b3_retrieve.py` still in place (OB-C6).
- **Row order and ties.** The dictionary's row order is not fixed (§8.5 #1). A rebuild can swap the
  link and the alternative for a disease with two equally scored nodes, and change the order of
  equal-scoring candidates. Counts should not change.
- **Stale text.** The status document's B3 gate "`MONDO_0005148` → 233 candidates" belongs to the
  superseded configuration. `b3_discover_types.py` prints "expect 50" whatever it finds.
- **`limit`.** Raising `limit` in `b3_metapath.json` changes the pool, and with it every figure of
  §6.9 (§8.5 #16).
- **Model downloads and versions.** SapBERT is fetched by name, unpinned. faiss, rapidfuzz,
  transformers and jsonschema were installed without exact pins; the lock file records what was
  resolved on 2026-07-31.
- **Splits other than disease-cold** use the weights of `b4_config.json` as well; the file's
  comment speaks of disease-cold only.

### 10.7 Time and resources

Two commands were timed: the two-hop search for one disease, 0.66 s; the three-hop search that
timed out, 1 min 34 s (App. C41, C42). The replies expect B7 to take "a few minutes" per split; no
figure is pasted **[U]**. The index file is 256 MB. SapBERT and the KGE models use the GPU when one
is present. Neo4j ran with 4 GB heap and 4 GB page cache. The database detour took about 50 minutes
of log time (§8.1 F2).

---

## 11. Enhancement hooks

Ideas, limits and unanswered questions this chat leaves for a capability iteration. "(chat)" marks
ones the chat itself raised; the rest are the documenter's **[I]**.

| # | hook | why it matters |
|---|---|---|
| 1 | **Retrieval beyond two hops by another method** (chat; the user's choice for the next iteration: degree-weighted path counts by matrix products). | The chat's central open item; App. E29 sets out the options. |
| 2 | **Thresholding disease–gene edges by association confidence** (chat: "the cheapest lever"). Whether the edge table carries a score was not looked up. | 9.7 million edges of one type dominate every walk and every count. |
| 3 | **Find out what actually times out** (§8.5 #17): time the third hop for a sparse and for a dense disease; count two-hop drug paths per holdout disease; try the search with disease nodes barred from the middle of a path. | The chat changed its explanation three times and tested none of the three directly. If walks back through other diseases are the cost, a small change to the search restores three hops. |
| 4 | **Remove the four idle types** (§8.5 #14) or raise the depth where they could matter. | They cost traversal and produce no path. |
| 5 | **`limit` before the whitelist** (§8.5 #16): filter on the whitelist inside the search, or page. | The pool for a well-connected disease is the first 500 paths in traversal order. |
| 6 | **Tell the three kinds of miss apart** (§8.5 #28): no path; path beyond the limit; path through a hub. | "Retrieval is the binding constraint" needs to know which. |
| 7 | **The 84 of 97** (§8.5 #29): graph-independent positives whose drug is not on the whitelist. Phase D's "plus_true" mode exists for this. | Under the whitelist the novel cut has 13 scoreable pairs in three splits. |
| 8 | **Look at the 13**, and at a sample of the 378 / 370 / 442 reachable-but-missed pairs. | The "structural" explanation of the zero was never held against a single pair. |
| 9 | **Weights per split, tuned on held-out data** (chat). Every split ran with the disease-cold weights. | Median rank 77–85; the reply calls the ranking "nearly useless here". |
| 10 | **Specificity that knows the gene** (§8.5 #21): a gene's degree or the association's strength, not only the rarity of the relation name. | The term rewards an unusual annotation verb; it cannot tell a promiscuous transporter from a specific target. |
| 11 | **Hub degrees over the metapath's own types; a threshold per label** (chat, turn 65; §8.5 #15). | The blacklist is drawn on edges the walk never uses. |
| 12 | **The fuzzy layer and the thresholds** were never exercised or tuned (§8.5 #3); a middle tier between 0.70 and 0.85 (chat). | Linking is outside every measured number: B7 starts from node ids. |
| 13 | **The tie-break in the linker** (chat, twice). | One line; makes the linked twin reproducible. |
| 14 | **Retrieve for the alternatives too**, or choose the twin with more paths (chat, turns 25, 29). | The reason given for option 1 was that the twins may be connected differently; nothing uses that yet. |
| 15 | **Evidence sentences for the ADME relations** (§8.5 #26); gene symbols instead of long names; which source belongs to which edge. | These sentences are what a language model reads in Phase C. |
| 16 | **Orient the triples, or drop `rel_starts`**; carry the tier in the contract or drop it (§8.5 #25). | Two promised properties are not in the output. |
| 17 | **Metabolites and hormones among the candidates** (chat). | GLUTAMIC ACID leads the list for type 2 diabetes in every version of the ranking. |
| 18 | **Make `b3_discover_types.py` read the type table where it is** (§8.5 #24); drop the fallback (chat). | Two silent failure modes remain armed. |
| 19 | **A run-order section in the status document** (§8.5 #32). | Phase B's commands exist only in the chat. |
| 20 | **A drug dictionary and the two-direction contract** (chat: "a **known future v2.0**"). | Deferred by decision. |
| 21 | **A stricter schema** (§8.5 #7) and a validation step in the tools. | The one validation was a one-off on one contract. |
| 22 | **A cache on disk** for B7 (chat, turn 109); the sources join in one pass (chat, OB-7). | Each split re-ranks every disease. |
| 23 | **Pin and record**: the SapBERT revision; exact package versions; the APOC jar's checksum; the `docker run` line as a script. | The container was rebuilt by hand three times from a remembered line. |
| 24 | **One stratum definition for Phases B and D** (§8.5 #30). | The two phases count 33 and 31, 26 and 24 for the same splits. |

---

## 12. Gaps and reconciliation

### 12.1 Coverage ledger

| what | count | where in this record |
|---|---|---|
| Turns read | 142 of 142 (0–141) | §4, one row per exchange |
| User messages | 71 | §3.2 — instruction messages word for word; pastes in App. C |
| Pasted outputs | 47 | App. C1–C47; C13 is given by reference to C8 |
| One-off commands | 20 groups | App. D1–D20 |
| Scripts written | 13 | §5.1 — listed, not reprinted |
| Decision content | the contract in three stages and as a file; two decision files with their variants; one tier decision; a wording table; metric definitions; two tables of corrections | App. A1–A11 |
| Documents | 3 (the contract, reprinted; the status document and the findings report, mapped) | §5.2 |
| Chat-only texts | 30 replies reproduced | App. E1–E30 |
| Replies summarised only | 41 | §4, §8.2; their commands in App. D |

### 12.2 Not recoverable from the transcript **[U]**

| item | turn | effect |
|---|---|---|
| The Phase B how-to as uploaded | 0 | Known through the replies' quotations and App. A1. Its weights, watch-outs and definition of done are cited, not shown. |
| The Phase D status document as it stood | 1, 77 | The decisions cited from it are in its later version (§12.3). |
| Output of `b2_build_index.py` | after 29 | The file listing proves the run (§6.2). |
| Output of the vocabulary check of turn 79 and of the first three backfill commands | 79–85 | None pasted; the fourth backfill ran (App. C29). |
| Most command lines of the database detour as the user typed them | 47–56 | Known from the replies and from the states the pastes show. |
| Which container the log of turn 54 comes from | 54 | §8.5 #9. |
| Whether GDS loads in the final container | 56 | The log paste is four lines. |
| The contents of `b7_*_metrics.json`, the per-query files, `logs/b6_calls.jsonl`, `/tmp/t2d_contract.json` beyond one path object | — | Only printed figures are known. |
| Any output for type 2 diabetes under the final metapath | after 115 | §10.6. |
| Sandbox tool output | throughout | Known from the replies ("syntax OK"; `p_70a5e04253`). |
| Run times of B1–B7; commit and push; the clean-up of old containers and images | — | Not shown. |
| On which day turns 134–141 were written | — | §8.5 #34. |

### 12.3 Reconciliation against the project documents

Compared with `RETRACERX_PHASE_A_STATUS_COMPLETED.md` (Phase A doc),
`RETRACERX_PHASE_B_STATUS_COMPLETED.md` (Phase B doc), `RETRACERX_PHASE_C_STATUS_COMPLETED.md`
(Phase C doc), `RETRACERX_PHASE_D_STATUS_COMPLETED.md` (Phase D doc) and the conversation records of
A3, A5, A7 and A8.

| # | topic | this chat | project documents | note |
|---|---|---|---|---|
| R1 | Order of phases | Phases A and D have branches; a Phase D status document and trained models exist before B starts | Phase C doc: "**A → D (first KGE run) → B → C → D (final matrix)**"; Phase D doc changelog: D0–D5(b) on 2026-07-27, D5(c) and D6 on 2026-08-05 | Consistent. Phase B is the third chat in time, not the second. |
| R2 | The Phase D status document | Read as `RETRACERX_PHASE_D_STATUS.md`; "D has `pending-B` columns" | The project holds `RETRACERX_PHASE_D_STATUS_COMPLETED.md`, created 2026-08-05, "Last updated \| end of Phase C" | The version this chat read is no longer in the project. |
| R3 | The Phase B status document | Written at turn 133 | Project copy created 2026-08-01 05:20 UTC; same headings, row counts and 13 checked passages | Consistent. The owner has confirmed it was written inside this chat. Not changed since: it still says "Last updated \| end of B7" and E-B8 "OPEN". |
| R4 | Which Phase A status file Phase B was given | The project document, read at turn 1 | Created 2026-07-27 04:52 UTC | Answers a question the A8 record left: this chat worked from the merged document. Who merged it is not shown here either. |
| R5 | Facts taken from Phase A | 36,345 − 10,997 = 25,348; 4 disease nodes without a name; "only ~2,466 diseases touch any drug"; 2,699 drug nodes without a name; EXP 881 nodes; 99.68% of genes with a symbol; D25's order "most edges > prefix > lowest id"; 135 of 1,700 unreachable | The same figures and wording | Consistent. B1's 25,348 reproduces A6's crosswalk count on the box. |
| R6 | The store's marker | All properties printed (App. C7) | Phase A doc: 190,531 nodes / 21,733,867 edges / 50 types; 79,949 edges removed; erratum E30 (190,532 with the marker) | Consistent. First output that shows `imported_at` (2026-07-26 05:24 UTC) and the hash of the edges file. The A7 record has the filtered import only through a reply; this dates it. |
| R7 | The container | Three re-creations; plugins bound from the host; "plugins should have been a volume all along"; "That's a real erratum against A0's container setup." | Phase A doc §2 still lists two volumes; its failure A8-2 records the re-creation at A8 with GDS. A8 record: `-e NEO4J_PLUGINS='["graph-data-science"]'` | The Phase A doc was not amended. The Phase B doc's call-out C-5 names A0 only. See §8.5 #9, #10. |
| R8 | Size of Stratum A | 38 / 33 / 26 (random / disease_cold / drug_cold); with a reachable drug 5 / 4 / 4 | Phase D doc: `plus_true` n = 38 / 31 / 24; "in the 1,565 whitelist = **6/38 (random), 4/31 (disease_cold), 4/24 (drug_cold)**". Phase C doc: the same 38 / 31 / 24 for its `graph_rag` ranker | **Differ** by 2 on two splits and by 1 in the reachable count for `random`. Phase D applies the disease collapse to the removed edges (its D-D3) and sets unreachable drugs apart as a stratum of their own (D-D13); B7 does neither. Not resolved in any chat read so far. |
| R9 | The per-query table | `ranker, split, candidate_mode, disease, drug, reachable, in_pool, rank`, said to be "in Phase D's D-D17 long-table schema" | Phase D doc, D-D17: "(ranker, split, candidate_mode, disease, drug, stratum, rank)"; graph retrieval entered the harness through Phase C's `c5_run.py` | Not the same columns. Nothing in the later documents reads B7's files. |
| R10 | KGE discrimination | "`disease_cold` AUROC ≈ 0.44"; "`random` and `drug_cold` had KGE AUROC 0.44 and 0.54" | Phase D doc, D5(b), Stratum A only: 0.447 / 0.444 / 0.540; all positives: 0.437 / 0.477 / 0.508; "Every AUROC 95% CI includes 0.5" | Consistent with the Stratum-A rows. The Phase C doc says of `random`: "not at chance there". |
| R11 | KGE baseline on Stratum A | Hits@10 0.0526 / 0.0 / 0.0417 | The same, for n = 38 / 31 / 24 | Consistent. 0.0417 is 1 of 24 — a count B7's own stratum (26) does not have. |
| R12 | The coverage ceiling | Reachable 481 / 507 / 549 of 732 / 784 / 916 | Phase D doc: whitelist mode, "max recall 0.60–0.66"; not candidates 229 / 249 / 335 | Consistent: with Phase D's pairs on unreachable drugs (22 for `random`, 32 for `drug_cold`) the complements are B7's 251 and 367 **[I]**. |
| R13 | Circular positives of the headline split | 784 − 33 = 751 | A7 record (§12.3 there): 751 of the 784 as graph indications, by subtraction from Phase D's pool | The same 751 by a second route, and it agrees with Phase D's 31: Phase D's D3 takes pairs with an unreachable drug out before it forms Stratum A, and by the Phase D record's reckoning **[I]** 2 of this split's 33 graph-independent pairs are among the 28 unreachable ones, so 33 − 2 = 31 (amended at the index, 2026-11-19, after the Phase D record, §12.3 R7 there; earlier wording: "The same 751 by a second route; by R8 one of the two is off by 2 against Phase D's 31."). |
| R14 | Weights and `TOP_K` | 0.2 / 0.4 / 0.4, "Provisional"; 20 | Phase C doc: both open (OB-C3, OB-C2); "B4 `TOP_K=20` prunes reachable-but-low-ranked true drugs" | Unchanged through Phase C. |
| R15 | The silent fallback | E-B8 open; "close OB-3 … before C leans on the retriever" | Phase C doc OB-C6: "Confirm none is a silent-empty retrieval (Phase B **OB-3 / E-B8** `mech_relations` fallback)" | Not closed. |
| R16 | Diseases without candidates | 11 / 3 / 13 | Phase C doc: "zero_candidate" abstentions 11 / 3 / 13 | The same diseases, presumably. |
| R17 | Path of the type table | Guessed `data/a3_type_table.parquet` | A3 record: `data/manifest/a3_type_table.parquet`; Phase A doc: "57 rows: label, relation, composite type, census count" | The path was on record. Phase D's ED5 is the same slip for another file, as turn 83 says. |
| R18 | What the leakage filter removed | "leakage removal only touched DRG-DIS/DRG-PHE" | Phase A doc D29; "7 pairs / 79,949 edges" | Consistent. Two `DRG_PHE` types survive (App. C19). |
| R19 | Use of the tools downstream | Three tools packaged | Phase C doc: `b6_tools.{link_entity, retrieve_candidates}`; "`kge_score` inherited from the B4-ranked contract (no live re-score)" | `score_pair` is not called by Phase C. |
| R20 | The verifier | D-B18, D-B19 | Phase C doc: both adopted by number; "citation_failure = 0 across ~7,300 picks" | Consistent. |
| R21 | Next iteration | "improvement using DWPC is next iter" | Phase C and D docs: "3-hop retrieval (next iteration)" | Consistent in substance; the method is not named there. |
| R22 | Date of the work | Changelog row 2026-07-31; box and log times of that day | Phase B doc: the same row | Consistent. |
| R23 | Questions earlier records left for later chats | — | — | In this chat: `a6_drug_collapse.parquet` is read by nothing; `a6_disease_collapse.parquet` is mentioned and not read; the holdout bundle is read, not rebuilt, and no fingerprint is checked; `known_indications_minus_holdout.csv`, the unscoreable-drugs file, `a8_decisions.json` and `a8_reachability.json` are not read; "7,776 approved-only" is not mentioned; no Polars warning appears; how-to v2 and the A8 how-to are not touched. |

### 12.4 How this record was checked

- All 142 turns were read through the conversation tool, in 45 pages, and noted on disk page by
  page. Pastes, decision texts, commands and the replies reproduced in Parts 10–12 were transcribed
  as they were read; markup escapes introduced by the tool were converted back and checked for.
- Parts 6–12 were assembled from those transcriptions by script, then read in full. The paste of
  turn 50 was built by script from that of turn 40 (the same traceback with blank lines added) and
  is given by reference; the second half of turn 96's paste was built from the first (two lines
  differ).
- Pasted figures were cross-checked by script: the two relation lists against each other; the hub
  counts; the four rankings against the scoring formula; every rate of the four evaluation tables
  against whole-number counts; the failed-disease list against the warning lines.
- The path identifier was recomputed for the sandbox example and for the pasted path object.
- Re-computed: 36,345 − 25,348 = 10,997; 25,344 + 57,485 + 481 + 37 = 83,347; 83,347 × 768 × 4 + 45
  = 256,042,029; 280 + 194 + 78 + 6 + 2 = 560; 23 + 5 + 3 = 31; 31 − 4 = 27; 31 + 19 = 50;
  3,027 / 36,345 = 8.3%; 784 − 33 = 751; 33 + 38 + 26 = 97; 4 + 5 + 4 = 13; 9,734,774 / 25,348 = 384.
- The status document of turn 133 was compared with the project copy by headings, row counts and
  thirteen passages; it was not transcribed, so not compared line by line.
- Nothing of the project's was run. The remarks on what the search does at three hops (§8.5 #14,
  #16, #17) are read from the query text and the type list; they were not tested.
- Later-status notes were taken from the Phase A, C and D status documents and the A8 record by
  exact-text search, and appear only in the "later status" columns, §10.6 and §12.3.
- Tables were checked mechanically for column counts; section and appendix references were checked
  against the headings of all twelve parts; quoted phrases were checked against the notes.
