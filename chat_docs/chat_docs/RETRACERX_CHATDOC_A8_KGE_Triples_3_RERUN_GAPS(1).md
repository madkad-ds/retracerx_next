# ReTraceRx — Conversation record: A8 (KGE triples and DIS-reachability) — Part 3 of 5: re-run recipe, enhancement hooks, gaps

Continues `RETRACERX_CHATDOC_A8_KGE_Triples_1_RECORD.md` (§0–§6) and
`RETRACERX_CHATDOC_A8_KGE_Triples_2_DECISIONS_PROBLEMS.md` (§7–§9). The rules this record follows,
the evidence tags and the jargon are set out at the top and in §0 of Part 1. In brief:
**[V]** = visible in the chat transcript · **[I]** = the documenter's own inference or observation ·
**[U]** = not recoverable from the transcript. *App.* references point into Parts 4 and 5.

This part is the chat as it stood. Information from later project documents appears only where it
is headed or labelled "later status", in §10.6 and in §12.3.

**Amended at the index (2026-11-19).** One statement of the documenter's, the note of §12.3 R14,
was corrected; the earlier wording stands beside it in parentheses. See entry AM4 of the register
of amendments in the project index (`RETRACERX_CHATDOC_INDEX_…`). Nothing else in this part was
changed.

---

## 10. Re-run recipe — A8 on a fresh machine

Commands are the chat's. Expected output is what the user's pastes showed.

### 10.1 What must exist before A8

| item | from | note |
|---|---|---|
| The repo clone, `.venv-data` (Polars; the `neo4j` Python driver), `scripts/okg_env.sh` | A0, A1 | — |
| `data/canon/canon_edges/*.parquet` (27 files) | A2 | The emit script reads `from`, `to`, `label`, `relation`, `undirected`, `endpoint_key`. |
| `data/holdout/removed_edge_ids.csv` (79,949 rows) | A7 | The emit script stops on another row count. |
| `data/canon/candidate_whitelist.parquet` | A4 | Column `okg_drug_id`. |
| `data/holdout/splits/{disease_cold,drug_cold,random}_holdout_positives.csv` | A7 | Column `okg_drug_id`. A missing file is skipped with a warning. |
| `data/holdout/holdout_positives_unscoreable_drugs.csv` | A7 chat's `a8_edgeless_check.py` | Optional: the pre-flight check is skipped if the file is absent. |
| The container `retracerx-neo4j` with the filtered graph in `neo4j/data` (21,733,867 relationships) | A3 Step 5 (A7 record) | The reachability script stops on another relationship count. |
| Docker, and a way for the box to fetch the GDS plugin | — | In the chat the plugin was downloaded at start from `graphdatascience.ninja`. |
| `scripts/a8_emit_kge.py`, `scripts/a8_verify.py`, `scripts/a8_reachability.py` | the repository | The first two were given only inside the how-to; the third as a file at turn 15. The how-to's own excerpt of the third is not runnable. |

The triples (steps 1–2) need neither the database nor Docker. The reachability measurement
(steps 3–4) needs the database and does not need the triples file **[I]**.

### 10.2 Steps

**Every session** (repo root; the three lines of the how-to's §0):

```bash
export PATH="$HOME/.local/bin:$PATH"
source .venv-data/bin/activate && source scripts/okg_env.sh
export PYTHONPATH="$PWD/scripts"
```

**Step 1 — emit the triples.**

```bash
python scripts/a8_emit_kge.py
```

Expect (App. C1):

```
[A8] GATE A ok — filtered edges = 21,733,867
[A8] GATE B ok — composite relations = 50
[A8] self-loops drop — rows 21,733,867 -> 21,728,106 (delta 5,761)
[A8] wrote data/kge_triples.tsv — 21,728,106 triples
[A8] a8_decisions.json + a8_manifest.json written
```

It writes `data/kge_triples.tsv`, `data/manifest/a8_decisions.json` and
`data/manifest/a8_manifest.json`.

**Step 2 — verify.**

```bash
python scripts/a8_verify.py
```

Expect (App. C2):

```
[PASS] G1 row count 21,728,106 == 21,728,106
[PASS] G2 composite relations 50 == 50
[PASS] G3 no DRG-DIS leakage DRG_DIS__* rows = 0
[PASS] G4 self-loops dropped self-loops = 0
[PASS] G5 all relations composite bare-relation rows = 0
```

**Step 3 — recreate the database container with the GDS plugin.** From the repository root, so
that `$PWD/neo4j/data` is the folder that holds the database. Stop, **remove**, run — the how-to
has no remove step and fails without it (§8.1 A8-2):

```bash
docker stop -t 120 retracerx-neo4j
docker rm retracerx-neo4j     # remove the stopped container; the DB is untouched

docker run -d --name retracerx-neo4j \
  -p 7474:7474 -p 7687:7687 \
  -e NEO4J_AUTH=neo4j/retracerx \
  -e NEO4J_PLUGINS='["graph-data-science"]' \
  -e NEO4J_server_memory_heap_max__size=4G \
  -e NEO4J_server_memory_pagecache_size=4G \
  -v $PWD/neo4j/data:/data -v $PWD/neo4j/import:/var/lib/neo4j/import \
  neo4j:5-community
```

Then check that the plugin loaded:

```bash
docker logs retracerx-neo4j 2>&1 | grep -i "gds\|graph-data-science\|plugin"
```

Expect lines like those of App. C4: the plugin fetched and installed, then "GDS Memory Facade
registered." In the Neo4j Browser or `cypher-shell`:

```cypher
RETURN gds.version();
```

It returned 2.13.11 in the chat's run (printed by the script at step 4). The further checks and the
memory estimate the chat proposed before step 4 are in App. D6 and D7; the script repeats the
relationship-count check itself, and the estimate came to 56–88 MiB.

**Step 4 — reachability.**

```bash
python scripts/a8_reachability.py
```

Expect first "[A8-reach] GDS 2.13.11", "[A8-reach] filtered store confirmed — 21,733,867
relationships" and "[A8-reach] projected 190,532 nodes / 43,467,734 rels (undirected ~2x stored)",
with a deprecation notification before and after the projection line (not an error; App. C7).
Then:

```
[A8-reach] unreachable DRG (graph-wide) = 6,801
[A8-reach] edgeless   DRG (degree 0)    = 4,333
[A8-reach] GUARD 1 ok — unreachable superset of edgeless
[A8-reach] pre-flight floor (13) ⊆ unreachable ✓
[A8-reach] disease_cold: 23 / 466 holdout-positive drugs unreachable
[A8-reach] drug_cold: 16 / 318 holdout-positive drugs unreachable
[A8-reach] random: 20 / 480 holdout-positive drugs unreachable
[A8-reach] whitelist: 135 / 1700 unreachable
[A8-reach] clean whitelist: 1565 / 1700 (dropped 135 unreachable)
[A8-reach] wrote data/holdout/a8_unreachable_drugs.parquet, data/holdout/candidate_whitelist_reachable.csv, data/holdout/a8_reachability.json
```

It writes `a8_unreachable_drugs.parquet`, `candidate_whitelist_reachable.csv` and
`a8_reachability.json` under `data/holdout/`.

### 10.3 Checkpoints at a glance

| checkpoint | value |
|---|---|
| Filtered edges (GATE A) | 21,733,867 |
| Distinct relations (GATE B, G2) | 50 |
| Self-loops dropped | 5,761 |
| Triples in `kge_triples.tsv` (G1) | 21,728,106 |
| G3, G4, G5 | 0, 0, 0 |
| Relationships in the database | 21,733,867 |
| Projection | 190,532 nodes / 43,467,734 relationships |
| Unreachable drugs / of them edgeless | 6,801 / 4,333 |
| Whitelist unreachable / left | 135 of 1,700 / 1,565 |
| Unreachable holdout drugs | disease_cold 23 of 466 · drug_cold 16 of 318 · random 20 of 480 |

### 10.4 If a step stops

Only the first row occurred in the chat; the others are read from the script text and the replies.

| message | meaning | do |
|---|---|---|
| `docker: Error response from daemon: Conflict. The container name "/retracerx-neo4j" is already in use …` | The stopped container still owns the name. | `docker rm retracerx-neo4j`, then run again. The database files are not in the container. |
| The container starts but the log shows a failed download, or the start hangs | The box cannot reach the plugin's download site. | Put the GDS jar file in a folder and mount it at `/var/lib/neo4j/plugins`; or use the two-hop proxy of App. D5 and label the result a proxy (turn 7). |
| The database looks empty after the restart | `docker run` was started from another folder, so another `neo4j/data` was mounted. | Remove the container and run it from the repository root (turn 7). |
| `[A8 FATAL] removed_edge_ids.csv missing '…' — A7 contract violated` | The removed-edges file lacks `endpoint_key` or `relation`. | Rebuild it at A7. |
| `[A8 FATAL] removed rows … != 79,949 — wrong holdout bundle` | Another removed-edges file. | Use A7's file, or expect other counts throughout. |
| `[A8 FATAL] filtered rows … != 21,733,867 (anti-join drifted — check the U+241F separator was preserved on read)` | The anti-join removed another number of edges. | Check that `endpoint_key` was read as written; compare the edge tables with A2. |
| `[A8 FATAL] composite relations … != 50 (bare-relation conflation, or a label/relation drifted)` | Another number of distinct relations. | Compare labels and relations with A2 and A7. |
| `[A8] WARN self-loops = … (expected 5,761); inspect their label__relation before proceeding` | Not a stop. | Look at the self-loops before trusting the count. |
| `[FAIL] G…` and exit code 1 from the verify script | A check of the triples file failed. | Do not go on to Phase D; re-run step 1. |
| `[A8-reach FATAL] gds.version() failed — plugin not loaded (…)` | The container runs without GDS. | Step 3. |
| `[A8-reach FATAL] relationship count … != 21,733,867 — the FILTERED variant is not the live store (wrong bind mount?)` | The database holds another graph: the full one has 21,813,816 relationships. | Mount the right folder, or redo the filtered import (A3 Step 5). |
| `[A8-reach FATAL] … edgeless drugs are NOT in the unreachable set — reachability query is wrong (orientation? wrong store?) …` | GUARD 1 failed. | Check that the projection is undirected. |
| `[A8-reach] WARN unreachable == edgeless — WCC recovered only the floor; …` | GUARD 2: not a stop. | Investigate before using the whitelist file. |
| `[A8-reach FATAL] … pre-flight edgeless holdout drugs missing from unreachable` | A drug of the 13-drug file is reachable. | As for GUARD 1. |
| `[A8-reach] WARN split file missing, skipping: …` | Not a stop; that split gets no count and no flag. | Restore the split file from A7. |
| `Received notification from DBMS server: … 01N03 … deprecated …` | Not an error (turn 17). | Go on. |
| The Neo4j Browser shows query, status and server but no values | The raw-response view was copied (turn 11). | Read the values in the table view. |

### 10.5 Traps already handled — do not re-solve

- Do not anti-join on (`from`, `to`): undirected edges are stored one way. Use `endpoint_key`
  together with `relation`, and read the key from the file.
- Do not expect 21,733,867 rows in the triples file. That is the count before the self-loops are
  dropped; the file has 21,728,106.
- Do not use the bare relation of how-to v2's snippet.
- Do not write undirected edges twice; inverse triples are a training setting.
- Do not search a path per drug to test reachability (A8-1). Use the component query.
- Do not go from `docker stop` straight to `docker run`.
- Do not run the reachability script from the how-to; it is an excerpt.
- Do not read 190,532 nodes as a change of the graph.
- Do not take 86 for the number of unscoreable whitelist drugs, and do not rank over the 1,700.
- Do not remove the unreachable holdout positives from the test set.

### 10.6 Later-status notes and what could differ on a fresh machine

- **The relations in the file carry the label's hyphen** (`DRG-DRG__…`), not the underscore of the
  database's relationship types. The Phase D status doc records this and derives the names from
  the file. A re-run should not expect `PWY_GEN__INTERACTS_WITH` in the file (§8.5 #2).
- **G3 passes on any file** (§8.5 #1). After a re-run, rely on GATE A and on the 50 relations, or
  look for `DRG-DIS__` yourself.
- **The later phases use the outputs as they are**: the Phase B, C and D status docs work with the
  whitelist of 1,565; Phase D checks its own count of unreachable holdout drugs against
  `a8_reachability.json` and finds it "ok on all splits".
- **Neither the status doc nor how-to v2 holds this recipe.** The status doc has no run order for
  A8; how-to v2's A8 section is still marked pending and writes the bare relation; the A8 how-to is
  not among the project docs.
- **The plugin version is whatever the download site serves** for the server version. The chat got
  2.13.11 for Neo4j 5.26.28. A later download may bring another version and other notifications.
- **Memory.** The container was started with 4 GiB of heap and 4 GiB of page cache (turn 7). The
  projection was estimated at 56–88 MiB.
- **Folder ownership.** The reply of turn 7 says the container takes over `neo4j/import` and gives a
  command to take it back before the next CSV export; no output shows this (§8.5 #24).
- **Order.** Steps 1–2 need A2 and A7. Steps 3–4 need A3 Step 5, A4 and A7.

### 10.7 Time and resources

No run was timed in the chat **[U]**; the status update's "WCC ran in seconds" has no output behind
it. The one duration shown is the 69 milliseconds of the estimate query (App. C5). No GPU. Network
access is needed once, for the plugin.

---

## 11. Enhancement hooks

Ideas, limits and unanswered questions this chat leaves for a capability iteration. "(chat)" marks
ones the chat itself raised; the rest are the documenter's **[I]**.

| # | hook | why it matters |
|---|---|---|
| 1 | **Make the leakage gate able to fail** (§8.5 #1): test the label part with its hyphen, or compare the set of relations with a list. | The check the chat valued most tests nothing. |
| 2 | **Read expected values from the earlier manifests** (§8.5 #3) instead of typing them. | A re-run on other data would fail on the typed numbers, or pass on stale ones. |
| 3 | **Record the undirected labels and their counts after filtering** (§8.5 #5). | Promised three times, for Phase D's inverse-triples setting; not in the file. |
| 4 | **Fingerprint the 27 edge tables and the three reachability files** (§8.5 #6, #22). | Their identity is not on record. |
| 5 | **Look at the 5,761 self-loops** before dropping them (chat, how-to §1). | "some self-loops may be labels you'd want to keep". |
| 6 | **Find out what the 2,468 are** (§8.5 #18): drugs with edges and no path to a disease. | Over a third of the unreachable drugs; 49 sit in the whitelist. |
| 7 | **State the ceiling in pairs**, per split (§8.5 #19), and print the edgeless share per split and for the whitelist from the flags already written (§8.5 #17). | Recall is counted over pairs. |
| 8 | **Reachable is not the same as findable.** A component test says a path of some length exists. The two-hop query of the how-to (chat) would show how many drugs reach a disease only through long paths. | Later path-based steps work with short paths. |
| 9 | **A second triples file with bare relations**, if a tool needs one (chat). | Kept as an option; not built. |
| 10 | **Both directions on disk** as the alternative to inverse triples (chat). | The choice affects how undirected relations weigh in training. |
| 11 | **The evaluation of the agent against the baseline** (chat, turn 21): test on discordant pairs; allow for several pairs per drug; one primary endpoint; an interval instead of a yes/no. | The independent positives are few (§12.3 R14). |
| 12 | **Bring the how-tos into line**: the A8 how-to (§8.5 #10) and how-to v2's A8 block (chat, E28). | Both describe something other than what ran. |
| 13 | **Give the status document a run order for A8** (§8.5 #25). | It is the place earlier steps put theirs. |
| 14 | **Script the container change** — stop, remove, run, check — and keep the plugin file locally. | It failed once by hand, and it depends on a download at start. |
| 15 | **Keep the marker node out of projections**, or count it knowingly (chat, E30). | 190,532 against 190,531 needed an erratum. |
| 16 | **Replace the deprecated field of `gds.graph.drop`** (chat, C-5). | Cosmetic now. |
| 17 | **Check IDs for tabs and line breaks** before writing a tab-separated file (chat, turn 3). | Suggested; not done. |
| 18 | **Indirect provenance is empty on the two largest edge families** (chat, how-to §6). | Any weighting by it would treat them as unsourced. |
| 19 | **By the A7 chat's count, 86 of the 135 dropped whitelist drugs are edgeless**: by erratum E27 their only edges were indications. | The filtered graph cannot say anything about drugs known only through what they treat. |

---

## 12. Gaps and reconciliation

### 12.1 Coverage ledger

| what | count | where in this record |
|---|---|---|
| Turns read | 22 of 22 (0–21) | §4, one row per exchange |
| User messages | 11 | §3.2 — instruction messages word for word; pastes in App. C |
| Pasted outputs | 7 | App. C1–C7, complete |
| One-off commands and queries | 8 groups, plus those inside the reply of turn 7 | App. D1–D8; App. E1 |
| Scripts written | 3 (two as code blocks in the how-to, one also as a file) | §5.1 — listed, not reprinted |
| Decision content | the how-to's decision section and two shorter passages; one query; three JSON listings; five blocks of the status update (128 of its 218 lines) | App. A1–A7 |
| Documents | 2 (the A8 how-to, the status update) | §5.2 — mapped |
| Chat-only texts | 5 | App. E1 (turn 7), E2 (turn 15), E3 (turn 17), E4 (turn 19), E5 (turns 20–21) |
| Replies summarised, not reproduced | 6 (turns 1, 3, 5, 9, 11, 13) | §4, with quotations; their commands in App. D |

### 12.2 Not recoverable from the transcript **[U]**

| item | turn | effect |
|---|---|---|
| The status document as uploaded | 0 | Known through the A7 record and the passages the how-to cites. |
| The command lines the user ran | 2–16 | No paste includes one. The recipe uses the how-to's and the replies' commands. |
| The scripts as they stand in the repository | — | The chat shows the first two only inside the how-to; whether they were saved unchanged is not shown. The pasted output matches their print lines. |
| The content of the six output files on the box; the two fingerprints in the manifest | — | Only the printed counts are known. |
| The store checks of turn 9 and the projection by hand | 9–13 | Not reported. The node count of the database is known only through the projection. |
| The first estimate's output as a table | 10–12 | Only the two values are known, as the user passed them on. |
| Run times; commit and push | — | Not shown. |
| The date of turns 20–21; the source of the quoted question | 20 | Only the chat's last update is known. |

### 12.3 Reconciliation against the project documents and earlier records

Compared with `RETRACERX_PHASE_A_STATUS_COMPLETED.md` (status doc, end of A8), how-to v2, the
Phase B, C and D status documents, and the A3, A7 and A8x conversation records. All of it is later
status or comparison **[I]**.

| # | topic | this chat | project documents and earlier records | note |
|---|---|---|---|---|
| R1 | The status update and the status doc | A file of edits, 218 lines, "Apply them in place" | Status doc: 872 lines, the edits merged into each section; created in the project on 2026-07-27 at 04:52 UTC. A8x record: the other chat appended the edits as a "Part II" instead. | 116 of the update's 151 content lines stand word for word in the status doc. Wherever the A8x text differs from the update in wording, the status doc has the update's wording. So the status doc was made from this file, in place. Who did it is shown in neither chat. |
| R2 | The update and the A8x chat's Part II | — | A8x record, its appendix A | 133 of the 151 content lines are unchanged there. The A8x chat changed 18: the title and the "How to use this file" paragraph, five instruction lines of the §1 block, and pointer words in the D35 row, the Scripts sentence, the open-items line, an errata heading and C-1. The table "Measured this stage" comes from this file; the three header lines above it in Part II do not. |
| R3 | Spelling of the relations | The script joins the label as stored; D-A8-1's example has underscores | Phase D status doc, D-D2: "The TSV/PyKEEN composite keeps the **hyphen**; Neo4j (A3 D13) uses the **underscore**" | Confirms §8.5 #1 and #2. |
| R4 | The filtered graph in the database | 21,733,867 relationships (printed by the script); 190,532 nodes in the projection | A7 record: the import was reported as 190,531 nodes and 21,733,867 relationships, in a reply only | The relationship count is now on pasted output. The number of properties is not shown here. |
| R5 | Edgeless figures | 4,333 graph-wide; the 13 pre-flight drugs | A7 record: 4,333; 86 of 1,700; 13 of 466 | 4,333 and 13 are confirmed by another route; 86 was not measured again. |
| R6 | D35 | Whitelist: drop. Holdout positives: keep, report as ceiling | A7 record: the user asked "to exclude from whitelist unreachable to not artificially decrease recall"; the A7 row had holdout positives "not counted against the model" | See §8.5 #8. |
| R7 | The five A8 open items | Closed | A7 record, §7.3 C1–C5 | Item 4 asked for the edgeless check on the other two splits; it is closed with unreachable counts. |
| R8 | The A7 chat's two scripts | `a8_edgeless_check.py` is named in the how-to; `a8_reachability_check.sh` is not mentioned | A7 record: the shell script never completed a run | The status doc lists `a8_reachability.py`, written here. |
| R9 | How-to v2, A8 section | E28, C-2 | Still "⬜ pending"; the snippet selects `from`, `relation`, `to`; "13 of the 27 labels are `undirected: true`" "including `DRG-DIS`" | E28 fits the text. Not amended. |
| R10 | The A8 how-to | Written at turn 1 | In the status doc's inventory; not a project doc | Cannot be checked against a later version; see §8.5 #10. |
| R11 | Versions | Server Neo4j 5.26.28; driver 6.2.0; GDS 2.13.11 | Status doc, §2: "`neo4j==6.2.0` (driver, works against server 5.26)" | Consistent. |
| R12 | E30's reference | "(D15)" | Status doc: D15 is "Neo4j carries **no** `properties_json`, provenance, or `description`"; the marker is in its §5. A3 record: the marker is a design choice of the A3 chat | See §8.5 #14. |
| R13 | Dates | Log of 2026-07-26; changelog row 2026-07-26 | A7 record: the A7 row is dated 2026-07-27 though that chat ended on 2026-07-26 | The A8 date has evidence; the out-of-order pair comes from the A7 row. |
| R14 | The 217 and the holdout size | Advice at turn 21 | Phase C status doc, OB-C8: "zero paired discordance means no signal to power". Phase D status doc: "`plus_true` Stratum A n = 38/31/24" | The two figures count different things. 217 is A5's count over all evaluable positives, before the disease collapse and before any split. A split's holdout holds 39, 33 and, by Phase B's count, 26 graph-independent pairs (random, disease-cold, drug-cold), of which Phase D's Stratum A ranks 38, 31 and 24: pairs with an unreachable drug are set apart first (amended at the index, 2026-11-19, after the Phase D record, §8.5 O35 and §12.3 R7, R8 there; earlier wording: "By the Phase D status doc, the graph-independent stratum holds 38, 31 and 24 positives in the three splits, not 217."). |
| R15 | Use of the reachability files | Written at turn 16 | Phase D status doc: "Stratum C derived from `a8_unreachable_drugs.parquet` with a distinct-drug checksum (D-D13) — **ok on all splits** (20/23/16)" | Consistent with 20 / 23 / 16. |
| R16 | Rows written at turn 19 | D-A8-1…3, D35, E28–E30, A8-2, A8-3, C-1…C-6, the contract | The same rows, word for word, in the status doc; E28–E30 still OPEN | Carried forward unchanged, including "A8 how-to §4a corrected." |
| R17 | Threads from the A7 record | The 13-drug file is read; the holdout bundle is not rebuilt; `known_indications_minus_holdout.csv` is not mentioned | A7 record, §8.5 | See §8.5 #23. |
| R18 | Length of the A7 status document | "all 782 lines" | A8x record: "782-line", with 781 lines compared | The same figure in both chats. |

### 12.4 How this record was checked

- All 22 turns were read through the conversation tool and noted page by page as they were read.
- The seven pastes, the replies reproduced in Part 5, the decision passages of the how-to and the
  whole status update were transcribed into the working notes; the markup escapes introduced by
  the tool were converted back and checked for. Parts 4 and 5 and the command blocks of §10.2 were
  assembled from the notes by script, not retyped.
- The transcription of the status update was compared line by line, by script, with the A8x
  record's transcription of the other chat's text and with the status doc: every difference is one
  of the wording changes listed in R1 and R2. That also serves as a check of both transcriptions.
- Every count in §6 was traced to a paste; what each count measures was taken from the script text
  in the chat.
- Re-computed: the sums and ratios of §6; 92,657,208 bytes = 88.4 MiB; 4 GiB / 88.4 MiB = 46; the
  tables and the three sample sizes of turn 21 (§8.5 #26).
- Nothing of the project's was run, and nothing was tested while documenting. The point about G3
  rests on the script text and on the Phase D status doc.
- Later-status notes were taken from the project docs and the earlier records as read in this
  session, and appear only where they are labelled.
- Tables were checked mechanically for column counts; section and appendix references were checked
  against the headings of all five parts; quoted phrases were checked against the notes.
