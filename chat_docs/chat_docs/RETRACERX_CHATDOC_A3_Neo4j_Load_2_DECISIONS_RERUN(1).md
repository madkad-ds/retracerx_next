# ReTraceRx — Conversation record: A3 (load OptimusKG into Neo4j) — Part 2 of 3: decisions, problems, re-run recipe, enhancement hooks

Continues `RETRACERX_CHATDOC_A3_Neo4j_Load_1_RECORD.md` (§0–§6). The rules this record follows, the evidence tags and the jargon are set
out at the top and in §0 of Part 1. In brief: **[V]** = visible in the chat transcript ·
**[I]** = the documenter's own inference or observation · **[U]** = not recoverable from the
transcript. *App.* references point into `RETRACERX_CHATDOC_A3_Neo4j_Load_3_EVIDENCE.md` (Part 3).

This part is the chat as it stood. Information from later project documents appears only where it
is headed "later status", and in §12.3.

**Amended at the index (2026-11-19).** One later-status cell, in the first row of §9, was
corrected; the earlier wording stands beside it in parentheses. See entry AM5 of the register of
amendments in the project index (`RETRACERX_CHATDOC_INDEX_…`). Nothing else in this part was
changed.

The re-run recipe is **§10**; the list for the capability iteration is **§11**.

---

## 7. Decisions

"Later status" is taken from the project doc `RETRACERX_PHASE_A_STATUS_COMPLETED.md`, not from this
chat.

### 7.1 Frozen decisions

| ID | decision | rationale | alternatives rejected | decided by | later status |
|---|---|---|---|---|---|
| D12 | Remove leakage by **re-import** | The filter stays in Polars on `endpoint_key`, where A2 measured it safe. The Neo4j store is then a pure function of checksummed inputs. Both variants are one command away. | **Delete-in-place** (seven `MATCH … DELETE` statements): fast, but one-directional, needs the 7 pairs expressed in Cypher (a dropped `WHERE` silently over-deletes), leaves no route back to the full graph without re-import, and Neo4j does not reclaim space. | **User**, turn 12, on the assistant's recommendation (turn 9). The assistant noted the answer could flip if the leakage definition were iterated often. | Stands. |
| D13 | **Composite relationship TYPE** `LABEL__RELATION`, 57 types | A relationship has one type. `relation` alone merges `INDICATION` across three labels; `label` alone merges `INDICATION` with `CONTRAINDICATION`. The pair is the unit the leakage surface is defined in. Double underscore is reversible because no label contains `_` and no relation contains `__` (asserted at emit). | `relation` as type (first draft); `label` as type. | **User**, turn 12. | Stands; reused for the KGE relation at A8 (D-A8-1). |
| D14 | Shared `Node` label (`<LABEL>;Node`); uniqueness constraint on `(:Node).id` | One constraint instead of ten; `id` is A2's verbatim unique key. Proven enforcing by a duplicate-insert probe. | Ten per-label constraints (kept as commented "Option B"); the how-to's `id_curie` (does not exist → silent no-op). | Assistant; accepted with "Go" (turn 14). | Stands. |
| D15 | Neo4j carries **no** `properties_json`, provenance columns, or `description` | Neo4j is the traversal layer; Parquet stays authoritative. `properties_json` is the only field that could force the slow `--multiline-fields=true` import path. `description` is NULL everywhere. | Loading the whole blob. | Assistant (turns 1, 13, 15). | Stands — **flagged by the user at turn 88 to revisit after a full run** (§11 H1). |
| D16 | Query convention: undirected pattern `-[r]-` by default | 13 labels are undirected and stored one way only; a directed pattern from the wrong end returns nothing. `r.undirected` is loaded so a query author can tell. | Directed arrows (first draft's sample). | Assistant. | Stands. |
| D17 | **No relationship property indexes** | Neo4j 5 requires a type on such an index. Under composite TYPE `r.relation` is constant within a type, so a per-type index is degenerate; cross-group questions use type disjunction (several types in one pattern, as in the second query of §10.7), backed by the automatic type lookup index. Nothing queries `r.endpoint_key` from Cypher. | Untyped indexes (invalid); 57 per-type indexes (cost, no consumer). | Assistant, turn 39, after the syntax error. | Stands. |

### 7.2 Design choices recorded in `a3_decisions.json` or the scripts

| choice | rationale | turn |
|---|---|---|
| `graph_variant` is read from `a1_decisions.json`, never assumed | Every count depends on it; the census carries both variants. | 13, 27 |
| Node properties loaded: `id, label, id_prefix, name, inchi_key, umls_cui, symbol` | `id_prefix` intended for the OBA exclusion (see §8 — it turned out NULL on 40% of nodes). | 15 |
| Relationship properties loaded: `label, relation, undirected, endpoint_key` | Readability, the `undirected` flag, per-edge lookup. | 13, 15 |
| Declared transformation: CR/LF/TAB in node `name` flattened to a space in `nodes.csv` only | Avoids `--multiline-fields`. Count recorded in the manifest; it was 0. | 15 |
| `nodes.csv` emitted once; `edges_full.csv` and `edges_filtered.csv` both kept | Node set is identical across variants; switching costs only an import. | 13 |
| `(:_Meta {singleton:true})` variant marker, without the `:Node` label | Nothing else in a one-database server says which variant is loaded. The gate fails if the marker disagrees with measured counts. | 13, 15 |
| `--variant` is mandatory on `a3_import.sh` | Importing the wrong variant is invisible afterwards. | 15 |
| Missing `endpoint_key` in the removed set is a hard FATAL | The `(from, to)` fallback under-removes silently. | 13, 15 |
| Removed set must lie inside the census leakage surface; every key must match an edge; **partial `DRG-DIS` coverage is FATAL**, partial coverage elsewhere is a warning | `DRG-DIS` is entirely leakage (E3). | 15 |
| `a3_lcc_excluded.py` uses the release's own LCC node file; local recomputation only behind `--compute-lcc`, recorded as a different method | Use upstream's definition, not a reconstruction. | 49 |
| Drift gate on the LCC-excluded counts | A re-run must reproduce the pinned set or fail. | 49 |
| Disk guard before each CSV is written: bytes-per-row measured on a 10,000-row sample, free space must be ≥ 3× the estimate (`--headroom-factor`) | Both CSVs and the Neo4j store share one volume. | 13, 15 |
| No guessing of manifest layouts: every lookup goes through `pick()`, which exits listing the keys actually present | An earlier step (A2) had failed by guessing A1's JSON shapes. | 13, 15 |
| All output of `a3_import.sh` is also written to `logs/` | Convention from earlier steps. | 15 |

### 7.3 Contracts and rulings created for later steps

| ID | contract / ruling | status at end of chat | later status |
|---|---|---|---|
| C1 | A7's `removed_edge_ids.csv` must carry `endpoint_key` (with `from, to, label, relation`), **copied from `canon_edges`, never rebuilt**; separator U+241F. | Open, blocking A3 Step 5. | Satisfied at A7; 79,949 edges removed. |
| C2 | A4's whitelist and A7's inference exclusion must anti-join `a3_lcc_excluded.parquet` on `id`, not filter on degree. | Open. | Applied (A4 dropped 21 nodes; A7 excludes 982). |
| C3 | **`DRG-DIS` contraindication conflict.** A3's gate FATALs on partial `DRG-DIS` removal; how-to v1 recommended removing contraindications for held-out pairs only. Ruling adopted by the assistant: delete the whole `DRG-DIS` label; held-out-only stays possible for `DRG-PHE`. If A7 decides otherwise, `load_removed()` in `a3_emit_csvs.py` must be relaxed in the same commit. | Assistant's judgement call (turn 83), marked for A7 to confirm. | Resolved as D29: `DRG-DIS` whole label **and** `DRG-PHE` removed in full; contraindication-as-a-factor deferred to an ablation. |
| C4 | Key the holdout on `(okg_drug_id, okg_disease_id)` instead of `(inchikey, okg_disease_id)`. | Assistant's inference (turn 83), offered for review. | Adopted as D30. |
| C5 | Inference exclusion must be *known indications minus the holdout set*; the reverse silently zeroes recall. | Noted in how-to v2 (turn 83). | Adopted (D19, D33). |
| C6 | A6 collapse rule should target the 69 same-key duplicate groups; salt handling the 127 different-key groups; no rule needed on the DrugBank side. | Open. | Resolved at A6 — but the full same-key population was measured as **75**, not 69 (E24). |

### 7.4 Sequence decided for the remaining steps (turn 85, replacing turn 81)

1. **A4** — whitelist (Broad Launched ∩ OKG by InChIKey, minus `a3_lcc_excluded`), drug→target via `symbol`, known indications from the graph's own edges, approval cross-check.
2. **A5** — repoDB gold set (independent of A4): collapse per-trial rows to pairs, status-conflict rule, negatives = Terminated + Withdrawn + Suspended, circularity measurement.
3. **A6** — crosswalks keyed on OKG node id; collapse rules; decide whether to run or retire `a1_keycoverage.py`.
4. **A7** — freeze the contraindication ruling; emit `removed_edge_ids.csv` with `endpoint_key`; splits; frozen bundle.
5. **A3 Step 5** — filtered re-import.
6. **A8** — KGE triples; anti-join on `endpoint_key`; decide the undirected orientation.

---

## 8. Problems and corrections

### 8.1 Failures hit while running (in order)

IDs A3-1 … A3-8 are the project's own failure-log IDs.

| ID | turn | symptom | root cause | fix | cost |
|---|---|---|---|---|---|
| A3-1 | 1→3 | (caught before any run) | Counts hardcoded from prose into the first-draft emitter. | All expectations read from manifests. | none |
| A3-2 | 26 | `[A3][FATAL] could not locate total node count in okg_census.json`, listing the real keys | Totals assumed top-level; they are under `variants.<variant>`. | Variant-keyed lookup (turn 27). | one failed run, seconds |
| A3-3 | 28 | `PermissionError: Permission denied (os error 13): neo4j/import/nodes.csv` after the node estimate | Bind-mounted import dir owned by the container's user. | `sudo chown -R "$(id -u):$(id -g)" neo4j/import; chmod 755 neo4j/import` + writability preflight (turn 29). **Only the import dir** — `neo4j/data` must stay owned by the database. | one failed run |
| A3-4 | 30 | `AttributeError: 'str' object has no attribute 'open'` in `a2_common.sha256_file`, after both CSVs were written | The A3 wrapper passed `str(path)`; A2's helper expects a `Path`. | Pass `Path`; declared fallback (turn 31). Re-run redid the edge pass. | one full emit pass |
| A3-5 | 38 | `Invalid input ']': expected ':'` on `CREATE INDEX rel_relation … FOR ()-[r]-() ON (r.relation)` | Neo4j 5 relationship property indexes require a type. `set -euo pipefail` aborted the script after a successful import; `awaitIndexes`, marker and gate never ran. | Both relationship indexes removed (turn 39). Resume without re-import (constraints are `IF NOT EXISTS`) or simply re-run the script. | script aborted mid-way |
| — | 40 | `[A3][FATAL] missing …/neo4j/import/nodes.csv — run a3_emit_csvs.py first.` | Files existed. The Neo4j image's entrypoint re-chowns its mounted dirs on **every `docker start`**; the start at the end of the aborted run hid them from `ec2-user`. | `chown` again, re-run (turn 41). Script now tells unreadable from missing. | one failed start |
| A3-6 | 52 | `[A3][FATAL] no LCC node table found in the pinned file inventory` + inventory | Discovery looked for `lcc` in the filename; the file is `largest_connected_component_nodes.parquet`. | Ran with `--lcc-nodes <path>`; discovery widened (turn 53). | one failed run, seconds |

### 8.2 Analytical errors corrected by measurement

| ID | turn | claim | what measurement showed |
|---|---|---|---|
| A3-7 | 47→55 | "~81 small components" among the excluded nodes (assumed a forest: nodes − edges) | **430** components; the ADR island alone holds 349 surplus edges. |
| A3-8 | 57→59 | The RxNorm island drugs are InChIKey duplicates of LCC drugs and explain E14's ~75 collisions | 0 of them carry an InChIKey. E14 is explained instead by the 69 same-name-same-key groups. |
| — | 19→23 | "Amazon Linux does not start [Docker] on boot by default" | On this box the service is `enabled` and socket-activated. |
| — | 67→69 | 2,699 null-name drugs are "17% of DRG" | 2,699 / 16,766 = 16.1% **[I]** (re-computed); turn 69 says 16%. |
| — | 67→69 | Null-name drugs "need an `id` fallback" in the demo | They also lack `inchi_key` and `id_prefix` — inert; excluding them loses no candidate. |
| — | 47, how-to | "982 drugs have no edges at all" | Zero nodes have degree 0; the 982 are outside the LCC with degrees 1–63 (**E16**). |
| — | 81→85 | "`a1_keycoverage.py` first" in the run order | Dropped to a decision inside A6; A2's probes already covered its purpose. |

### 8.3 Errata raised (project IDs)

| ID | finding | consequence |
|---|---|---|
| E16 | The "982 edgeless drugs" have edges. Zero nodes have degree 0; the 1,167 LCC-excluded nodes carry 1,086 internal edges in 430 components, degrees 1–63. | An anti-join on edges to exclude them excludes nobody. Use `a3_lcc_excluded.parquet`. The `graph_variant = full` decision stands; only its "edgeless" rationale was wrong. |
| E17 | The 226-node component is the complete RxNorm/MedDRA adverse-drug-reaction subgraph (62 drugs × 164 phenotypes, all 574 ADR edges, 0 InChIKeys, all 62 drugs also present under CHEMBL IDs). | Excluding it costs no candidate drug. The type `DRG_PHE__ADVERSE_DRUG_REACTION` is unreachable from the main graph — ADR evidence will never surface in retrieval. This is upstream, not a pipeline defect. |
| E18 | 830 duplicate-name groups / 1,665 LCC drugs: 539 keyless, 127 different-key, 95 partial, 69 same-key. DrugBank-side duplication is zero. | The 69 explain E14 (10,446 DRG nodes with an InChIKey against 10,371 distinct keys — an excess of 75). The repoDB drug join is 1:1 on the graph side; only the Broad/InChIKey route needs a collapse rule. |
| E19 | `name` NULL on 4,254 nodes (2,699 inert DRG). `id_prefix` NULL on 40% of the graph. | Display with `coalesce(n.name, n.id)`. `WHERE n.id_prefix <> 'OBA'` silently drops every null-prefix node (`NULL <> 'OBA'` is NULL); use `NOT n.id STARTS WITH 'OBA'`. |
| E20 | Neo4j 5 relationship property indexes require a type. | No relationship indexes; use type disjunction. |
| E14 (older) | ~75 DRG nodes share an InChIKey. | Marked **resolved by E18** in this chat. |

Wording the assistant drafted for the project write-up on E16/E17 (turn 61): *"The LCC exclusion
removes 982 DRG nodes. 62 of these form a disconnected RxNorm/MedDRA ADR subgraph whose drugs are
name-level duplicates of CHEMBL nodes already in the graph; they carry no InChIKey and could not
join to any external source. Exclusion therefore costs no candidate drug — only an ADR annotation
layer that was already unreachable from the main graph."*

How-to corrections recorded for A3 (turn 77 §7): (1) the `id_curie` constraint is a silent no-op;
(2) `relation:TYPE` alone drops `label`; (3) the leakage surface is 7 pairs / 79,949 edges, and
`DRG-DIS` goes entirely; (4) relationship property indexes need a type; (5) "982 drugs have no
edges" is false.

### 8.4 Small operational confusions

| turn | symptom | explanation |
|---|---|---|
| 44 | Neo4j Browser: `Unknown command ":MATCH …"` | The editor content began with `:`; anything starting with a colon is a browser command. Clear the editor, paste one statement at a time — or use `cypher-shell` on the box. |
| 74 | `channel 5: open failed: connect failed: Connection refused` after `docker stop` | An open Neo4j Browser tab polling the SSH tunnel after Neo4j stopped. Harmless. |
| 43 | Garbled `...rent populations.` tail on the terminal | Redraw artefact of `tee`; the log file is clean (assistant's explanation). |
| 62→64 | 831 vs 830 duplicate-name groups | The null-name group drops out because `is_in` does not match nulls. |
| 60 | 64 rows from 62 island drugs | Two drugs each match two LCC nodes; coverage is 62/62. |
| 66 | `DeprecationWarning: In Polars 2.0, the default behavior for empty_as_null will change` | Harmless here (`str.json_path_match` in snippet D8b). The assistant suggested pinning `empty_as_null=True` if the snippet became a script; the status doc later records that this keyword does not exist in Polars 1.42.1 (failure A4-5). |

### 8.5 Known stale or inconsistent text left in the deliverables **[I]**

Found by reading the final files against later turns of the same chat. None affects results.

| where | issue |
|---|---|
| `a3_decisions.json` → `relationship_properties_emitted.warrant[0]` | Says the properties keep cross-group queries possible "without enumerating types". After E20 (turn 39) enumerating types *is* the recommended route. The assistant suggested amending this "when you next touch it"; no edit was made in the chat. |
| `a3_decisions.json` → `a7_contract` | Does not mention that `endpoint_key` must be copied (separator U+241F). Suggested at turn 37; not edited. |
| `a3_decisions.json` → `node_properties_emitted.warrant` | Justifies `id_prefix` for the OBA exclusion; turn 69 showed `id STARTS WITH 'OBA'` is the safe filter. |
| `a3_constraints.cypher` | Still creates `node_id_prefix` index on a column NULL for 40% of nodes. |
| `a3_emit_csvs.py` (`measure_newly_edgeless_drugs`) and `a3_verify.py` (M-A3-1 message) | Both still say "A1's 982 edgeless drugs", wording E16 disproved. |
| `a3_import.sh` | After `python scripts/a3_verify.py`, the `RC=$?` / "verification FAILED" block cannot run on failure: under `set -euo pipefail` the shell exits at the failing command. The exit code still propagates; only the explanatory message is lost. |
| Turn 17 ssh config sample | Uses `ServerAliveKeepAlive yes`. To the documenter's knowledge that is not an OpenSSH option (not tested here). The turn-19 sample (`ServerAliveCountMax 3`) is the one to use. |
| Import duration | Transcript shows 52 s 429 ms (first import); handover and status doc say 49 s (see §6.2). |

The `RC` point was confirmed with a three-line shell test; the others are from reading only.

### 8.6 The pattern the chat drew from its own failures (turn 77)

Every failure that came from a wrong assumption about a file or environment (A3-2, A3-3, A3-4,
A3-6) stopped **loudly and specifically**, because the guard had been written before the first run.
The two analytical estimates (A3-7, A3-8) were corrected only by measuring. Nothing failed
silently. The same root cause the project tracks across stages recurred here: a number or claim
written in a document treated as a measurement ("982 edgeless drugs", the hardcoded counts).

---

## 9. Open and deferred items at the end of the chat

"Later status" from the project status doc.

| item | state at end of chat | later status |
|---|---|---|
| A3 Step 5 — filtered re-import | Blocked on A7's `removed_edge_ids.csv`. Two commands once it exists. | Done on 2026-07-26: the store's own marker, printed in the Phase B chat, stamps the import 2026-07-26 05:24 UTC, and the run is in the A7 chat (its turns 12–15), which was last updated that day. The status doc's changelog dates it 2026-07-27. Figures as the status doc has them: 190,531 / 21,733,867 / 87,689,669 properties, 50 types, gate 10/10 (amended at the index, 2026-11-19, after the A7 record, §8.5 #17 and §12.3 R7 there, and the Phase B record, §12.3 R6 there; earlier wording: "Done 2026-07-27: 190,531 / 21,733,867 / 87,689,669 properties, 50 types, gate 10/10."). |
| M-A3-1 on the filtered variant (drugs that lose their last edge) | Unmeasured; trivially 0 on `full`. | Measured: **4,333** (E27). |
| `DRG-DIS` contraindication ruling (C3) | Needs A7's confirmation. | D29. |
| Holdout key (C4) | Offered for review. | D30. |
| A6 collapse rule for same-key duplicates (C6) | Open. | Resolved; population re-measured as 75 (E24). |
| File E16–E20 into `docs/KNOWN_ISSUES.md` / `docs/HOWTO_ERRATA.md` | `KNOWN_ISSUES.md` extended at turn 87 (§17–§20). `HOWTO_ERRATA.md` not touched; how-to v2 absorbed the corrections. | Status doc §7 still lists both as "not yet written" — see §12.3. |
| Amend `a3_decisions.json` (stale warrants, §8.5) | Suggested twice, not done. | Not mentioned in the status doc. **[U]** |
| Reconnecting the ADR island by drug name | Recorded as an observation, deliberately not acted on (name matching is the fuzzy join the project ruled out). | Unchanged. |
| Staging directory for emitted CSVs (to end the chown contest) | Offered at turn 41 ("say the word"); not requested. | Not implemented. |
| `docker update --restart unless-stopped` | Suggested (turn 25); whether it was run is **[U]**. The status doc says "No restart policy set". | — |
| `a1_keycoverage.py` — run or retire | Deferred into A6. | Retired (D28). |
| `docs/UPSTREAM_ISSUE.md` | Drafted earlier, not filed. | Still not filed. |
| `properties_json` in Neo4j | User will "likely revisit post a full run" (turn 88). | Open — §11 H1. |

---

## 10. Re-run recipe — A3 on a fresh machine

Written for re-executing the pipeline, not replaying the chat. Every dead end in §8.1 is already
handled by the final scripts or by an explicit step below.

### 10.1 What must exist before A3 (outputs of A0–A2)

| needed | detail | source |
|---|---|---|
| Machine | g6e.xlarge, Amazon Linux GPU AMI, user `ec2-user`, 30.90 GiB RAM, ~135 GB free disk; security group opens port 22 only; Elastic IP | status doc §2; free disk **[V]** turn 28 |
| Repo | cloned at `~/retracerx`; all commands run from the repo root | **[V]** |
| Python env | `.venv-data`, Python 3.12, with `polars` (1.42.1 on the original box) and the `neo4j` driver (6.2.0) | status doc §2 |
| `scripts/okg_env.sh`, `scripts/a2_common.py` | `a2_common.sha256_file(path: Path)` is used if present | **[V]** turn 30 |
| `data/canon/canon_nodes.parquet` | 190,531 rows; columns include `id, label, name` (required) and `id_prefix, inchi_key, umls_cui, symbol` (optional, all present) | **[V]** turn 32 |
| `data/canon/canon_edges/*.parquet` | 27 files, 21,813,816 rows; columns `from, to, label, relation, undirected, endpoint_key` | **[V]** |
| `data/manifest/a1_decisions.json` | `graph_variant` = `full` | **[V]** turn 32 |
| `data/manifest/okg_census.json` | keys used: `dataset_version`, `variants.full.n_nodes`, `variants.full.n_edges`, `census_variant`, `nodes_by_label` (list of `{label, len}`), `edges_by_label_relation`, `n_edge_labels`, `n_relations`, `leakage_surface`, `leakage_total_edges`, `lcc_delta.nodes_dropped`, `lcc_delta.edges_dropped` | **[V]** turns 26, 27, 49 |
| `data/manifest/a2_integrity.json` | `edges_by_label_relation` | **[V]** |
| `data/manifest/okg_manifest.json` | `files` — the pinned inventory, keyed by relative path | **[V]** turn 52 |
| LCC node file | `data/okg_cache/doi_10_7910_DVN_IYNGEV/2.0/largest_connected_component_nodes.parquet` | **[V]** turn 54 |
| Neo4j container | `retracerx-neo4j` (below) | **[V]** turn 19 |

Container creation command, if it does not exist yet (turn 19; `--restart unless-stopped` is the
assistant's addition to the A0 command):

```bash
docker run -d --name retracerx-neo4j \
  --restart unless-stopped \
  -p 7474:7474 -p 7687:7687 \
  -e NEO4J_AUTH=neo4j/retracerx \
  -e NEO4J_server_memory_heap_max__size=4G \
  -e NEO4J_server_memory_pagecache_size=4G \
  -v $PWD/neo4j/data:/data -v $PWD/neo4j/import:/var/lib/neo4j/import \
  neo4j:5-community
```

`NEO4J_AUTH` only sets the password on an **empty** data volume. Do **not** raise heap or page-cache
for the import — the importer has its own budget and peaked at 549 MiB.

### 10.2 Steps

**Step 1 — put the A3 files in place.** Six scripts into `scripts/` (from the repository; listed in
§5.1) and the static decisions file into `data/manifest/a3_decisions.json` (reprinted in Part 3,
App. A). Check and commit:

```bash
python3 -c "import json;d=json.load(open('data/manifest/a3_decisions.json'));print(d['step'], d['frozen'], d['relationship_type_scheme']['format'])"
# expected: A3 True LABEL__RELATION
git add scripts/a3_* data/manifest/a3_decisions.json && git commit -m "A3: freeze composite TYPE + re-import"
```

Notes from turn 21: the file can be copied with `scp` or pasted on the box through a heredoc with a
quoted `'EOF'` (so the shell does not expand `$` or backticks). Its `graph_variant.value` is a
pointer (`READ_FROM:data/manifest/a1_decisions.json#graph_variant`), deliberately — the emitter
reads `a1_decisions.json` itself. `frozen_date` is `2026-07-23`, the day the decision was made; on a
re-run keep it unless the decisions are being re-made.

**Step 2 — session setup, container up, import dir writable.**

```bash
cd ~/retracerx
export PATH="$HOME/.local/bin:$PATH"
source .venv-data/bin/activate && source scripts/okg_env.sh
export PYTHONPATH="$PWD/scripts"

docker ps -a --filter name=retracerx-neo4j        # "Exited" after any instance stop/start
docker start retracerx-neo4j
docker exec retracerx-neo4j cypher-shell -u neo4j -p retracerx "RETURN 1;"   # retry until it returns 1

sudo chown -R "$(id -u):$(id -g)" neo4j/import && chmod 755 neo4j/import
```

Order matters: `docker start` hands `neo4j/import` back to uid 7474, so the `chown` comes **after**
the start and must be **repeated before every emit and every import**. Never chown `neo4j/data`.

**Step 3 — emit the full-variant CSVs.**

```bash
python scripts/a3_emit_csvs.py
```

Expected (turn 32; free-disk figures will differ):

```
[A3] census self-consistent: 57 pairs / 27 labels / 36 relations / 21,813,816 edges / 190,531 nodes / leakage 79,949
[A3] graph_variant=full (from a1_decisions.json) | dataset_version=2.0 | emitting 'full'
[A3] composite TYPE table built: 57 distinct types from 27 labels x 36 relations (not their product)
[A3] nodes.csv: ~62 B/row x 190,531 rows = ~0.01 GB estimated; free 134.22 GB; required 0.04 GB (x3.0)
[A3] nodes.csv: 190,531 nodes, columns ['id:ID', ':LABEL', 'label', 'name', 'id_prefix', 'inchi_key', 'umls_cui', 'symbol'] -> neo4j/import/nodes.csv
[A3] edges_full.csv: ~99 B/row x 21,813,816 rows = ~2.16 GB estimated; free 134.22 GB; required 6.48 GB (x3.0)
[A3] edges_full.csv: 21,813,816 edges, 57 distinct composite types -> neo4j/import/edges_full.csv
[A3] variant marker cypher: neo4j/import/a3_meta_full.cypher
[A3] manifest written: data/manifest/a3_manifest.json
[A3] done. Next: bash scripts/a3_import.sh --variant full
```

Optional 30-second check of the typed headers (turn 34):

```bash
head -1 neo4j/import/nodes.csv        # id:ID,:LABEL,label,name,id_prefix,inchi_key,umls_cui,symbol
head -2 neo4j/import/edges_full.csv   # :START_ID,:END_ID,:TYPE,label,relation,undirected:boolean,endpoint_key
```

**Step 4 — import, constrain, mark, gate.**

```bash
sudo chown -R "$(id -u):$(id -g)" neo4j/import     # again, if the container was started since Step 2
bash scripts/a3_import.sh --variant full           # OFFHEAP=2G bash … if 4G is too much for the box
```

Expected: importer ends with `IMPORT DONE in ~50s` and `Imported: 190531 nodes / 21813816
relationships / 88009465 properties`, `Peak memory usage: 549.0MiB`; then constraints, index wait,
marker, and the gate with 8 passes (§6.3), `G-A3-6/7 skipped`, `M-A3-1 … 0`, and
`[A3] 8/8 checks passed.` Everything is also written to `logs/a3_import_full_<timestamp>.log`.
The browser tab (if open) goes dead during the import because the script stops the container;
reload afterwards. The import uses `--overwrite-destination`: whatever was in the database before
is replaced wholesale (turn 25).

**Step 5 — derive the LCC-excluded set.**

```bash
python scripts/a3_lcc_excluded.py
# The form that actually ran on the original box (use it if auto-discovery complains):
# python scripts/a3_lcc_excluded.py --lcc-nodes data/okg_cache/doi_10_7910_DVN_IYNGEV/2.0/largest_connected_component_nodes.parquet
```

Expected (turn 54; the first line reads `(from okg_manifest.json#files)` when auto-discovered):

```
[A3] excluded nodes: 1,167 (method=upstream_lcc_table)
[A3] excluded nodes carry 1,086 edges, all internal — this is why a degree filter selects nothing
[A3] per-label: {'DRG': 982, 'PHE': 164, 'DIS': 15, 'EXP': 6}
[A3] components: 430; size histogram (size: count) {'2': 364, '3': 55, '4': 3, '5': 6, '6': 1, '226': 1}
[A3] degree range: 1–63
[A3] no previous pin — this run establishes it
[A3] manifest written: data/manifest/a3_lcc_excluded.json
[A3] done. A4 whitelist and A7 exclusion #3 anti-join a3_lcc_excluded.parquet on `id`.
```

**Step 6 — commit.**

```bash
git add -A && git commit -m "A3 complete: full graph imported, gated 8/8, LCC exclusion pinned"
```

(`neo4j/data/`, `neo4j/import/`, `data/okg_cache/` and `logs/` are git-ignored.)

**Step 7 (after A7) — the filtered re-import.** Not run in this chat; commands from turn 15/77,
expectations from the project status doc:

```bash
sudo chown -R "$(id -u):$(id -g)" neo4j/import
python scripts/a3_emit_csvs.py --removed data/holdout/removed_edge_ids.csv --skip-nodes
bash   scripts/a3_import.sh --variant filtered
```

Expect 21,733,867 relationships, 50 composite types, 87,689,669 properties, gate 10/10, and
`M-A3-1` = 4,333 newly edgeless drugs. Seven "type does not exist" notifications during the gate are
the pass condition for G-A3-6, not errors (status doc).

### 10.3 Optional — reproduce the findings

The queries and one-off Polars snippets that produced E16–E19 are in App. D, with the outputs they
gave in App. C11–C21. They are diagnostics; nothing downstream reads their output.

### 10.4 Time and resources (original run)

| step | observed |
|---|---|
| Emit | no timing in the transcript; the assistant estimated "a couple of minutes" for the edge pass (*estimate*) |
| Import | 52 s (first run) **[V]**; peak 549 MiB |
| Disk | `nodes.csv` ~12 MB, `edges_full.csv` ~2.16 GB; free space went 136.82 → 134.22 GB |
| Gate, LCC script | seconds (no timing recorded) |

### 10.5 Traps already handled — do not re-solve

| trap | handled by |
|---|---|
| Census totals are variant-keyed | final `a3_emit_csvs.py` |
| `a2_common.sha256_file` wants a `Path` | final `a3_common.py` |
| Untyped relationship indexes | final `a3_constraints.cypher` (none created) |
| LCC file name spelled out | final `a3_lcc_excluded.py` (or `--lcc-nodes`) |
| Import dir not writable / files "missing" | Step 2 and Step 4 `chown`; both scripts print the fix |
| Raising heap/page-cache "for the import" | not needed |
| `systemctl start docker` | not needed on this AMI |

### 10.6 What could still differ on a fresh machine **[I]**

- **Image tag floats.** `neo4j:5-community` resolved to server 5.26.28 at the time. A newer 5.x
  should behave the same; pinning the exact tag would make the re-run reproducible.
- **Library versions.** The scripts ran under Polars 1.42.1. Rebuilt copies also ran end to end
  under Polars 2.1.0 on synthetic fixtures (§12.4), but that is not the real data.
- **Dataset drift.** The OKG DOI resolves to the latest release; A1's pin script is what guards
  this, and the emitter refuses to run if census and canonical tables disagree.
- **Later phases needed a Neo4j plugin.** The status doc records that A8 recreated the container to
  add the Graph Data Science plugin (failure A8-2). If the whole pipeline is being re-run, creating
  the container with that plugin from the start avoids the recreate.
- **`a3_import.sh` and `a3_lcc_excluded.py` final versions were never run on the box** (§5.1). The
  differences from what ran are small and isolated, but the first run on a fresh machine is their
  first real run.

### 10.7 Looking at the graph from a laptop

`~/.ssh/config` (turn 19):

```
Host retracerx
    HostName <Elastic IP>
    User ec2-user
    IdentityFile ~/.ssh/<key>.pem
    LocalForward 7474 localhost:7474
    LocalForward 7687 localhost:7687
    ServerAliveInterval 60
    ServerAliveCountMax 3
```

`ssh retracerx`, then open `http://localhost:7474`. Login form: Connect URL `bolt://localhost:7687`
(not `neo4j://`), database blank, username `neo4j`, password `retracerx`. Both forwards are needed:
the page is served on 7474 but the page itself then connects to 7687. The tunnel dies with the SSH
session; `ssh -f -N retracerx` holds a tunnel-only connection in the background. If local port 7474
is taken, forward a different local port (`-L 7475:localhost:7474`), but 7687 must stay 7687 because
the page is told to connect there (turn 17). Which variant is loaded:

```cypher
MATCH (m:_Meta {singleton:true}) RETURN m.graph_variant, m.expected_edges, m.imported_at;
```

The gate does not need the tunnel; it connects to `bolt://localhost:7687` on the box itself.

Query conventions to carry forward (turns 15, 39, 71):

```cypher
// Mechanism path: drug -> gene -> disease. Undirected patterns throughout.
MATCH p = (d:DRG)-[:DRG_GEN__TARGET]-(:GEN)-[:DIS_GEN__ASSOCIATED_WITH]-(dis:DIS)
WHERE NOT dis.id STARTS WITH 'OBA'    // 10,997 OBA nodes are attributes, not diseases
  AND d.name IS NOT NULL              // 2,699 DRG nodes are inert: no name, no inchi_key
RETURN coalesce(d.name, d.id), coalesce(dis.name, dis.id) LIMIT 5;

// Cross-group question: type disjunction, not a property scan.
MATCH ()-[r:DRG_DIS__INDICATION|DRG_PHE__INDICATION|DRG_BPO__INDICATION]-()
RETURN r.label, count(*) ORDER BY count(*) DESC;
```

5,761 self-loops import fine but should generally be excluded from path queries
(`WHERE startNode(r) <> endNode(r)`).

### 10.8 Shutting down (turn 73)

```bash
docker stop -t 120 retracerx-neo4j             # default 10 s grace can cut a checkpoint short
docker ps -a --filter name=retracerx-neo4j     # want Exited (0)
docker logs --tail 15 retracerx-neo4j          # want "Stopped."
git status --short && git add -A && git commit -m "…" && git push
exit
```

Then stop the instance from the AWS console or CLI. Before using `sudo shutdown -h now` from inside
the box, confirm the instance's shutdown behaviour is "Stop", not "Terminate" (turn 73 also gives
the commands for reading the instance ID from the instance metadata service). After an explicit
`docker stop`, expect to run `docker start retracerx-neo4j` (and the `chown`) next session even with
a restart policy. A stopped box still accrues a small charge for the Elastic IP and disk.

---

## 11. Enhancement hooks

Ideas, limitations and deferred options raised in this chat, for the capability iteration. Ordered
by how directly they bear on retrieval quality.

| # | hook | origin | notes |
|---|---|---|---|
| H1 | **Bring `properties_json` content into Neo4j.** Two methods given: (1) *selective promotion* — parse the JSON in Polars at emit time and load only the fields multi-hop paths use (mechanism direction, affinity, evidence level, `sources_direct`) as typed properties; recommended default. (2) *Whole blob, sanitised* — replace CR/LF/TAB (or base64-encode) so `--multiline-fields` stays off; parse at query time with `apoc.convert.fromJsonMap()`; costs store size. | User, turn 88 ("will likely revisit post a full run"); answer turn 89 | Method 2's parsing function needs the APOC plugin **[I]**. Either way `endpoint_key` keeps A7 working unchanged. Would change D15 and `a3_decisions.json`. |
| H2 | **The ADR layer is unreachable.** 574 adverse-drug-reaction edges hang off 62 RxNorm duplicates of drugs that also exist under CHEMBL IDs. A name-based bridge could reconnect them. | Turns 59–61 | Deliberately not done: name matching is the fuzzy join the project ruled out on evidence. A deliberate, audited exception would be a design decision. |
| H3 | **Drug→gene edges are sparse** — `DRG-GEN` is 20,694 edges across 16,766 drugs, so mechanism paths are missing for most drugs; Broad's drug→target reference matters more than it looks. | How-to v2, turn 83 | A4 later built `drug_targets.parquet` (16,015 edges) as a table; whether to load it into the graph is open **[I]**. |
| H4 | **Query templates for retrieval**: undirected by default, `coalesce(name, id)`, OBA filter by `id STARTS WITH`, self-loop exclusion, type disjunction. | Turns 13, 39, 71 | Conventions exist; no template file was written. |
| H5 | **Per-type `endpoint_key` index**, if any Cypher-side per-edge lookup is ever needed. | Turn 39 | "Add one for a specific type if that ever changes." |
| H6 | **Staging directory for emitted CSVs**, copied into `neo4j/import` just before import — ends the repeated `chown`. | Turn 41 (offered) | Small script change. |
| H7 | **Container restart policy** (`--restart unless-stopped`). | Turns 19, 25 | Removes one manual step per session, except after an explicit stop. |
| H8 | **Clean up stale text** in `a3_decisions.json`, the "edgeless" messages, the unreachable `RC` block, and the low-value `node_id_prefix` index (§8.5). | **[I]** | Changing `a3_decisions.json` touches a frozen file — record it as an amendment. |
| H9 | **Delete-in-place could be reconsidered** if the leakage definition is ever iterated frequently. | Turn 9 | The assistant's stated condition for the D12 answer flipping. |
| H10 | **Pin the Neo4j image tag** and record it in `a3_manifest.json`. | **[I]** | Reproducibility. |
| H11 | **Null-name drugs (2,699) and keyless duplicate-name groups (539)** are present in the graph and can appear on paths; they are filtered only at display. | Turns 65–69 | Whether to exclude them from retrieval candidates upstream is undecided **[I]**. |

---

## 12. Gaps and reconciliation

### 12.1 Coverage ledger

| check | result |
|---|---|
| Turns in the chat / turns read | 90 / 90 (0–89; the last page carried no continuation token) |
| User messages / rows in §3.2 | 45 / 45 |
| Exchanges / rows in §4 | 45 / 45 |
| Files written in the chat / rows in §5 | 7 scripts-and-data + 5 documents + 3 superseded first-draft files; all listed |
| Edits made in the chat / rows in §5.1 edit table | 11 find-and-replace edits to scripts, in 9 rows (the turn-29 and turn-53 rows each cover two edits) + 1 runbook edit (turn 71) + 2 `KNOWN_ISSUES` edits (turn 87) |
| Terminal outputs pasted / in App. C | 22 / 22 (C1–C22), plus the Neo4j Browser message of turn 44 (C10b) |
| Diagnostic commands the user was given and ran / in App. D | all (D1–D10); D11–D12 are resume and housekeeping commands |
| Sections of `A3_HANDOVER.md` / carried here | 12 / 12 — decisions §7, scripts §5, artifacts §5.1, gate §6.3, census reconciliation §5.1 + §6.4, errata §8.3, how-to corrections §8.3, contracts §7.3, failure log §8.1–§8.2 + §8.6, ops §10, re-run §10.2, not-A3 §9 |

### 12.2 Not recoverable from the transcript **[U]**

- The contents of every attachment and context paste (§3.1): the A2 handover, the A1 handover
  context, the "TYPE record", the previous hand-off documents, and the base `KNOWN_ISSUES` file.
- The terminal output of the successful import and gate (turn 42).
- Anything that happened on the box between messages (for example whether
  `docker update --restart unless-stopped` was run, and the exact commit history).
- Whether the scripts committed to the repo are byte-identical to the versions the chat ended
  with (they are not reprinted here). The rebuilt copies match the tracebacks the user pasted
  (§12.4), which is strong evidence for the two files those tracebacks cover, at the two moments
  they cover.

### 12.3 Reconciliation against the project documents

Compared with `RETRACERX_PHASE_A_STATUS_COMPLETED.md` (end of A8) and
`ReTraceRx_PhaseA_Data_Foundations_HowTo_v2.md`.

**Agree** — every A3 number in §6, decisions D12–D17, errata E16–E20, failure-log rows A3-1…A3-8,
and the artifact list match the status doc. How-to v2 in the project matches the text written at
turn 83.

**Disagreements and later changes** (not resolved here, only flagged):

| # | item | this chat | project docs |
|---|---|---|---|
| R1 | Import duration | 52 s 429 ms is the only timing visible (turn 38) | "49 s" (status §2, how-to v2). Likely the second import, whose output was not stored. |
| R2 | "E16–E20 not yet written into `docs/KNOWN_ISSUES.md` / `docs/HOWTO_ERRATA.md`" | `KNOWN_ISSUES.md` was extended with §17–§20 at turn 87, after the status doc's first version was written at turn 83. | Status doc §7 still carries the item as open at end of A8. Stale for `KNOWN_ISSUES.md`. |
| R3 | Same-key duplicate groups | 69 (E18) | 75 is the full population; 69 is scoped to duplicate-*name* groups within the LCC (E24, A6). |
| R4 | `DRG-PHE` contraindications | Held-out-only left possible | Removed in full (D29, A7). |
| R5 | Newly edgeless drugs after filtering | Unmeasured | 4,333 (E27); and 6,801 drugs have no path to any disease (A8). |
| R6 | Node count in the store | 190,531 | 190,532 when the `_Meta` marker is counted (E30). The gate excludes `_Meta`. |
| R7 | Facts quoted in the turn-83 documents from earlier steps | Broad "7,236 compounds"; disease reach "719 / 49.2%"; "34" collision groups | 7,540 (E21); 717 / 49.0% (E23, D27); 19 (E25). None originate in this chat. |
| R8 | Restart policy | Suggested | Status doc: "No restart policy set". |

### 12.4 How this record was checked

- **Script reconstruction.** For checking only, the six scripts and the decisions file were
  rebuilt by applying the chat's 11 edits, each required to match exactly once, to the versions
  first written. The rebuilt scripts are not part of this record. Line numbers quoted in
  the user's tracebacks then match the rebuilt files: `a3_emit_csvs.py` lines 270 / 485 / 534
  (turn 28) and 523 / 560 (turn 30), and `a3_common.py` line 53 (turn 30).
- **Syntax.** All four Python files compile; `a3_import.sh` passes `bash -n`; the JSON parses and
  the turn-21 check prints `A3 True LABEL__RELATION`.
- **Behaviour (sandbox, synthetic fixtures, Polars 2.1.0).** `read_expectations` + `build_type_table`
  on the real census values give 57 types and the seven leakage type names; the emitter ran end to
  end for both `full` and `--removed` on a 6-node fixture (including an undirected edge stored in the
  opposite orientation, removed correctly via `endpoint_key`); `a3_lcc_excluded.py` ran twice on a
  fixture with the real file naming and the drift gate held.
- **Arithmetic.** Every sum and percentage quoted in §6 was recomputed (pair sum, leakage sum, node
  sum, component sizes, forest check, percentages). One slip found: "17%" at turn 67 (§8.2).
- **Not checked.** Nothing here was run against the real graph or a real Neo4j server.
