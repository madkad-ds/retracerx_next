# ReTraceRx — Conversation record: A7 (leakage control and frozen holdout, with A3 Step 5) — Part 3 of 5: re-run recipe, enhancement hooks, gaps and reconciliation

Continues Parts 1 and 2 (§0–§9). The rules this record follows, the evidence tags and the jargon
are set out at the top and in §0 of Part 1. In brief: **[V]** = visible in the chat transcript ·
**[I]** = the documenter's own inference or observation · **[U]** = not recoverable from the
transcript. *App.* references point into Part 4 (A, C, D) and Part 5 (E).

Information from later project documents appears only where it is headed "later status", in §10.6
and in §12.3.

---

## 10. Re-run recipe — A7 and A3 Step 5 on a fresh machine

Commands are the chat's. Expected output is what the user's pastes showed.

### 10.1 What must exist before A7

| item | from | note |
|---|---|---|
| The repo clone, `.venv-data` (Polars 1.42.1, NumPy), `scripts/okg_env.sh` | A0, A1 | — |
| `data/canon/canon_nodes.parquet`, `data/canon/canon_edges/*.parquet` | A2 | The edges must carry `endpoint_key`. |
| `data/manifest/a3_lcc_excluded.parquet`; the scripts `a3_emit_csvs.py`, `a3_import.sh`; the database container; `neo4j/import/nodes.csv` from the full import | A3 | The filtered emit reuses `nodes.csv` (`--skip-nodes`). |
| `data/canon/candidate_whitelist.parquet` | A4 | Must have 1,700 rows. |
| `data/gold/gold_positives.parquet`, `gold_negatives.parquet`, `repodb_resolved.parquet` | A5 | — |
| `data/holdout/drug_xwalk.parquet`, `disease_xwalk.parquet`; `data/manifest/a6_disease_collapse.parquet` | A6 | — |
| Six manifests under `data/manifest/` (`okg_`, `a2_canon_`, `broad_`, `repodb_`, `a3_`, `a6_manifest.json`) | A1–A6 | Their checksums are copied into `MANIFEST.json`; a missing one is noted there, not a stop. |
| `scripts/a7_leakage_holdout.py`, `a7_verify.py`, `a8_edgeless_check.py` | the repository | The final forms. An older `a7_leakage_holdout.py` gives itself away by the first message of §10.4. |

### 10.2 Steps

**Every session** (repo root; the three lines of the A7 how-to's "Run order"):

```bash
export PATH="$HOME/.local/bin:$PATH"
source .venv-data/bin/activate && source scripts/okg_env.sh
export PYTHONPATH="$PWD/scripts"
```

**Step 1 — remove the leakage surface and freeze the holdout.**

```bash
python scripts/a7_leakage_holdout.py
```

Expect (App. C2; one `DeprecationWarning` about `empty_as_null` prints after the third line):

```
== Step 2: leakage surface -> removed_edge_ids.csv ==
   removed_edge_ids.csv: 79,949 edges (7 types)
== Loading a6_disease_collapse (21 two-node CUIs) ==
== Step 1: evaluable positives / negatives ==
   pre-collapse positives 3,969 (reproduces A5) | negatives 1,425
   post-collapse positives 3,943 (-26 duplicate pairs merged) | negatives 1,425
   evaluable positives 3,943 | negatives 1,425
== Step 3: splits (random / drug_cold / disease_cold) ==
   random        positives   732 | negatives   319
   drug_cold     positives   916 | negatives   323
   disease_cold  positives   784 | negatives   208
== Step 6: inference exclusions ==
   known-minus-holdout 56,809 | OBA 10,997 | LCC-excluded drugs 982
== candidate_whitelist.csv + crosswalks ==
== a7_decisions.json ==
== MANIFEST.json ==
== A7 done. Now run: python scripts/a7_verify.py ==
```

The step labels are the script's own and are not in numerical order. This run **draws the splits
again**; see §10.6 on what should and may not reproduce.

**Step 2 — the gate.**

```bash
python scripts/a7_verify.py
```

Expect fifteen `[PASS]` lines (App. C3) and "[A7 GATE] 10/10 PASS - proceed to A3 Step 5, then
A8.", with two `PolarsInefficientMapWarning`s and one `DeprecationWarning` among them.

**Step 3 — A3 Step 5: emit the filtered edges.** The first line gives the import folder back to
the logged-in user (the database's start-up takes it over).

```bash
sudo chown -R "$(id -u):$(id -g)" neo4j/import
python scripts/a3_emit_csvs.py --removed data/holdout/removed_edge_ids.csv --skip-nodes
```

Expect (App. C4), among other lines:

```
[A3] anti-join on endpoint_key+relation: 21,813,816 -> 21,733,867 (79,949 removed)
[A3] edges_filtered.csv: 21,733,867 edges, 50 distinct composite types -> neo4j/import/edges_filtered.csv
[A3] M-A3-1 newly edgeless drugs: 16,766 -> 12,433 (4,333 lose their last edge to leakage removal)
[A3] done. Next: bash scripts/a3_import.sh --variant filtered
```

and seven coverage lines, each showing the removed count equal to the census count.

**Step 4 — A3 Step 5: import the filtered variant.**

```bash
bash   scripts/a3_import.sh --variant filtered
```

No output of this command is in the chat **[U]**. By the reply and the status document, expect
190,531 nodes, 21,733,867 relationships, 87,689,669 properties and 50 composite types, and the A3
gate passing 10 of 10. Seven `01N51` "type does not exist" notifications during the gate are the
pass condition for the leakage check, not errors. After this step the live database is the
filtered variant.

**Step 5 — the edgeless check.**

```bash
python scripts/a8_edgeless_check.py
```

Expect (App. C5):

```
edgeless DRG nodes in filtered variant: 4,333 (M-A3-1 expected 4,333)
candidate whitelist (1,700): 86 / 1,700 (5.1%) are edgeless in the filtered graph
holdout-positive drugs      : 13 / 466 (2.8%) are edgeless in the filtered graph
  -> wrote 13 unavoidable-miss holdout rows to data/holdout/holdout_positives_unscoreable_drugs.csv (report as coverage boundary)
```

It needs only the files of step 1; the status document's "A7 run order" lists it directly after
the gate. **Do not run `a8_reachability_check.sh`**: it did not finish in the chat (§8.1 A8-1).

### 10.3 Checkpoints at a glance

| checkpoint | value |
|---|---|
| Edges removed / types | 79,949 / 7 |
| Evaluable positives before and after the collapse | 3,969 / 3,943 (26 merged) |
| Evaluable negatives | 1,425 |
| Splits, positives / negatives | random 732 / 319 · drug_cold 916 / 323 · disease_cold 784 / 208 |
| Exclusion lists | 56,809 · 10,997 · 982 |
| A7 gate | 10 of 10 |
| Filtered graph | 21,733,867 relationships; 50 composite types; 87,689,669 properties |
| Newly edgeless drugs | 4,333 |
| Edgeless in the whitelist / among the headline holdout's drugs | 86 of 1,700 / 13 of 466 |

### 10.4 If a step stops

Only the first row occurred in the chat (with an earlier form of the script); the rest are read
from the script text. `{…}` stands for a value the script fills in.

| message | meaning | do |
|---|---|---|
| `[A7 FATAL] evaluable positives = 3,943, expected 3,969 (A5). Check the repodb_resolved schema / disease collapse.` | The turn-1 copy of the script, which counts after the collapse. | Use the repository version. |
| `[A7 FATAL] removed {n} edges, expected 79,949. …` / `DRG-DIS removed = {n}, expected 70,380 (E3: the WHOLE label).` | The edge tables are not the A2 output, or the graph release changed. | Go back to A2. The constants are typed in; a new release needs new ones. |
| `[A7 FATAL] endpoint_key on DRG-DIS rows is missing the U+241F separator - …` | The key column was rebuilt with another separator. | Rebuild `canon_edges/` at A2; do not patch the key. |
| `[A7 FATAL] none of {names} in columns {columns}` | An input table lacks an expected column. | The message lists the real columns; compare with A5 and A6. |
| `[A7 FATAL] PRE-collapse evaluable positives = {n}, expected 3,969 (A5). The join/schema is off - check repodb_resolved / gold columns.` | A5's tables are not the ones that gave 3,969. | Re-run A5; do not edit the constant. |
| `[A7 FATAL] collapse removed {n} positive pairs but only {m} touched a collapsed alternate node - …` | Should not be able to occur (§8.5 #2). | Treat as a defect in the collapse map's file. |
| `[A7 FATAL] {n} pairs are in BOTH positives and negatives - Approved-wins violated.` | A pair resolves to the same nodes in both classes — possible after the collapse if a positive and a negative pair differ only by an alternate node **[I]**. | Stop and look at the pairs; the chat had none. |
| `[A7 FATAL] whitelist = {n}, expected 1,700 (A4/A6 RATIFIED).` / `whitelist contains an LCC-excluded drug id - A4/A6 invariant broken.` | The whitelist is not A4's. | Re-run A4. |
| `[FAIL] G…` and `[A7 GATE] FAILED: […] - do NOT proceed.` | A gate failed; exit 1. | Do not go on to step 3. |
| The emit script stops for want of `endpoint_key`, or its coverage lines show a removed count below the census count | `removed_edge_ids.csv` is not the file of step 1. | Repeat step 1. |
| The import's gate fails | A leakage type still has edges, or a `DRG_DIS__*` type survives. | Repeat steps 3 and 4; see the A3 record. |
| `[WARN] does not match M-A3-1 4,333 - investigate before trusting.` (edgeless check) | Not a stop. The rebuilt filtered set differs from the emit's. | Compare `removed_edge_ids.csv` with the one the emit used. |

### 10.5 Traps already handled — do not re-solve

- Do not remove only `DRG-DIS` indication edges: the surface is seven pairs. Do not remove
  `DRG-DIS` in part.
- Do not key the holdout on InChIKey; key on the two node IDs.
- Do not rebuild `endpoint_key`, and do not anti-join on (`from`, `to`).
- Do not expect 3,969 after the collapse. It is the count before; 3,943 is the count after.
- Do not exclude all known indications at prediction time; subtract the holdout — and note
  which holdout the file subtracts (§8.5 #6).
- Do not exclude OBA by `id_prefix`, nor LCC outsiders by degree.
- Do not add `empty_as_null` to `json_path_match`; the warning is from `explode`.
- Do not read the seven `01N51` notifications as errors.
- Do not measure reachability with one bounded path search per drug.
- Do not regenerate the splits once results depend on them.

### 10.6 Later-status notes and what could differ on a fresh machine

- **A re-run draws the holdout again.** The two cold splits depend on sorted lists and the seed,
  and should come out the same if the inputs are the same. The random split depends on row order
  and may not (§8.5 #5). Compare the six counts of step 1 with the checkpoints, and the files'
  checksums with the original bundle's `MANIFEST.json`, before using a rebuilt bundle with results
  from the old one. Phase D confirmed 732 and 784 held-out positives against its own data.
- **The whitelist for evaluation is 1,565, not 1,700** (status doc D35 as resolved at A8, E29):
  135 whitelist drugs cannot reach any disease node. The bundle's `candidate_whitelist.csv` still
  has 1,700; A8 adds `candidate_whitelist_reachable.csv`.
- **Unreachable drugs among the holdout positives**, measured at A8 with GDS: 23 of 466
  (disease-cold), 16 of 318 (drug-cold), 20 of 480 (random). They are kept and reported, not
  removed. The edgeless figures of this chat (86, 13) are a lower bound.
- **A8's two decisions**: undirected edges are written once and inverted inside the library
  (D-A8-2); self-loops are dropped from the triples (D-A8-3): 21,728,106 triples.
- **Phase D** takes its negatives from the per-split holdout files (D-D18) and lists the 319 and
  323 as of "unconfirmed provenance" (ED10-cand); they are the figures step 1 prints.
- **E26 and E27 are still open** at the end of A8.
- **Dates.** The status document dates A7 and A3 Step 5 2026-07-27 (§8.5 #17).
- **The A7 how-to** covers steps 1–4 only and expects the pre-run figures (§8.5 #19). How-to v2's
  A7 section still calls the contraindication decision open.
- **Polars.** Pinned at 1.42.1. Under Polars 2 the default of `explode` changes; the exploded
  lists here are never empty, so the outputs should not change **[I]**.
- **Order.** A7 needs A2–A6. A3 Step 5 needs A7 and replaces the live database's contents.

### 10.7 Time and resources

The filtered import is reported at 43.8 s with a peak of 549 MiB (§8.5 #12). The filtered CSV is
about 2.15 GB; the emit script wanted 6.46 GB free and found 128.32 GB. No other run was timed
**[U]**. The bounded reachability query ran for more than five minutes without finishing. No GPU,
no network.

---

## 11. Enhancement hooks

Ideas, limits and unanswered questions this chat leaves for a capability iteration. "(chat)" marks
ones the chat itself raised; the rest are the documenter's **[I]**.

| # | hook | why it matters |
|---|---|---|
| 1 | **The contraindication ablation** (chat; the user, turn 4): keep or remove `DRG-PHE` contraindication edges, everything else fixed; read on the agent and on the drug-cold and random splits. | 8,279 edges of "genuinely mechanistic signal" were removed to be safe; the cost is unmeasured. |
| 2 | **Make the random split reproducible** — sort the pairs before drawing (§8.5 #5). | A frozen seed does not freeze a split drawn by row position. |
| 3 | **One exclusion list per split** (§8.5 #6): subtract each split's own holdout. | Used with the drug-cold or random split, the present list hides the pairs to be found. |
| 4 | **Replace the typed constants by values read from files** (§8.5 #4): the census for 79,949 and 70,380, A5's manifest for 3,969, A4's for 1,700; and write measured values into `a7_decisions.json`. | The chat's one failed run came from a typed number; four remain. |
| 5 | **A real attribution check** (§8.5 #2): print the pairs on alternate nodes; require that every merged pair maps to a chosen node of the map; do the same for negatives. | D31 says "Verified"; the present check proves nothing. |
| 6 | **Gate what is not gated** (§8.5 #8): the evaluable counts, the split sizes, the negatives' disease IDs, the other two splits, the presence of every inherited manifest. | The gate passed 10 of 10 without looking at the numbers the status document then recorded. |
| 7 | **Reachability, not edgelessness** (chat): which whitelist and holdout drugs have a path to a disease. | Later status: done at A8; 135 and 23 against this chat's 86 and 13. |
| 8 | **Report misses in pairs** (§8.5 #11): how many holdout *pairs* sit on unscoreable drugs, per split. | Recall is counted in pairs; the chat's "13 of 466" is in drugs. |
| 9 | **Negatives are an afterthought of the split** (§8.5 #7): the number of held-out negatives falls out of which entities were drawn (208, 319, 323). Neither a ratio nor a minimum is set, and only positives define the entities. | AUROC and AUPRC depend on the mix; the headline holdout is 3.8 to 1. |
| 10 | **Negatives resolve more often than positives** (chat, status document: 64% against 47%). Why was not looked at. | "base rate in the evaluable set ≠ raw gold ratio". |
| 11 | **Only about 5% of the holdout is independent of the graph** (chat: the circularity caveat). No split or report separates the roughly 217 graph-independent positives. | The same limit as at A5; A7 froze a holdout without a stratum for it. |
| 12 | **4,333 drugs have nothing but indication edges** (chat: E27), and the drug-to-gene layer is "sparse to begin with (DRG-GEN only ~20,694 edges across 16,766 drugs)". | It bounds what any path-based method can score; adding mechanism edges would move it. |
| 13 | **The manifest does not cover the whole chain** (§8.5 #10): A4's and A5's manifests and `a6_decisions.json` are not inherited, and files added to the bundle later are not recorded. | The bundle is meant to be the one frozen reference. |
| 14 | **The reachability script should be retired or finished** (§8.5 #15), and the 2-hop bound was never tried. | It is in the repository's history as delivered, with a misleading header. |
| 15 | **Silence the two warnings** (chat for `map_elements`; §8.5 #9 for `explode`). | One argument and one expression. |
| 16 | **Bring the A7 how-to to the end of the chat, and how-to v2's A7 section up to date** (§8.5 #19). | Both stop before the measurements. |
| 17 | **Keep the import's output** (§8.5 #12). | The filtered graph's gate result exists in this record only as a reply's summary. |

---

## 12. Gaps and reconciliation

### 12.1 Coverage ledger

| what | count | where in this record |
|---|---|---|
| Turns read | 30 of 30 (0–29) | §4, one row per exchange |
| User messages | 15 (one of them empty) | §3.2 — instruction messages word for word; pastes in App. C |
| Pasted outputs | 6 | App. C1–C6, complete |
| One-off commands | 4 | App. D1–D4 |
| Scripts written | 4 | §5.1 — listed, not reprinted |
| Decision content | 1 JSON file; 2 how-to passages; 7 decisions; 2 errata; the resolved contraindication item and the A8 open items; 2 failure-log rows and 1 paragraph | App. A1–A6 |
| Documents | 2 (the A7 how-to, the status document) | §5.2 — mapped, not reprinted |
| Chat-only texts | 12 of the assistant's 15 replies | App. E1–E12. The replies at turns 1, 21 and 29 introduce and summarise the files they wrote; they are covered in §4 and §5.2 |

### 12.2 Not recoverable from the transcript **[U]**

| item | turn | effect |
|---|---|---|
| The status document as uploaded (end of A6) | 0 | Its edited passages are quoted at turns 21 and 29; the rest is known through the A6 record and its later version. |
| The user's message at turn 14 | 14 | The import's output and its gate lines. Known only from the reply (§8.5 #12). |
| The command lines the user ran | 6–26 | No paste includes one. The recipe uses the how-to's and the status document's. |
| Whether the hand-run permission commands were used, their output, and whether the long-running query was stopped | 25–27 | The cause of the `LOAD CSV` failure stays unconfirmed. |
| The contents of `a7_decisions.json`, `MANIFEST.json` and the bundle's files | — | Only the printed counts are known (§6.11). |
| Sandbox tool output (file views, syntax checks, the counts taken at turn 21) | 1–29 | Known from the replies only. |
| Run times other than the import's; commit and push | — | Not shown. |

### 12.3 Reconciliation against the project documents

Compared with `RETRACERX_PHASE_A_STATUS_COMPLETED.md` (status doc, end of A8), the Phase B, C and
D status documents, `ReTraceRx_PhaseA_Data_Foundations_HowTo_v2.md` (how-to v2) and the A3, A4, A5
and A6 conversation records.

| # | topic | this chat | project documents | note |
|---|---|---|---|---|
| R1 | Leakage surface | 79,949 edges, 7 pairs, with `endpoint_key` | Same; A3 record: the contract "Satisfied at A7; 79,949 edges removed." | Consistent. |
| R2 | Evaluable positives | 3,969 before, 3,943 after, 26 merged | E26, D34: same | This chat is the source. The A5 record's open point is closed by it. |
| R3 | Evaluable negatives | 1,425 | Same | Consistent. |
| R4 | Splits | 732 / 319, 916 / 323, 784 / 208 | Same. Phase D: "== Phase A A7 holdout (732 / 784) — [V] alignment confirmed"; ED10-cand: "random 319 / drug_cold 323 are unconfirmed provenance" | **[I]** App. C2 shows 319 and 323 as printed by the A7 run that wrote those files. |
| R5 | Decisions | D29–D34; D35 "pending measure" | D29–D34 unchanged. D35 rewritten at A8: "Drop DIS-unreachable drugs from the candidate whitelist for eval; KEEP unreachable holdout positives and report as a coverage ceiling" | D35 refined later: the chat's wording did not yet say the holdout positives stay in. |
| R6 | Errata | E26, E27, both OPEN | Unchanged. E29 (A8): ""Edgeless" understates unscoreable by ~57%." | Carried forward. |
| R7 | A3 Step 5 | Run at turns 12–15 | A3 record: the filtered path "was **not** run in this chat"; "Done 2026-07-27: 190,531 / 21,733,867 / 87,689,669 properties, 50 types, gate 10/10." | This chat is where it happened; the handover's open question is answered. |
| R8 | Known indications | 56,809 after subtracting the holdout; the count before was not printed | Phase D: 57,601 indication edges become 57,560 pairs after the same collapse | **[I]** 57,560 − 56,809 = 751: by these figures 751 of the 784 headline positives (95.8%) were indication edges of the graph — in line with A5's 94.5%. |
| R9 | Unscoreable drugs | 4,333 edgeless; 86 of 1,700; 13 of 466 | Same rows kept; A8: 6,801 unreachable, 2,468 of them with edges; 135 of 1,700; 23 of 466 | Superseded as the operative figures; the chat called its own "a floor". |
| R10 | How to measure reachability | Bounded path search abandoned; GDS/WCC proposed | A8-1 unchanged; the A8 items note: "A8-1 (bounded-path blow-up) avoided — WCC ran in seconds"; "GDS 2.13.11" | The prediction held. |
| R11 | Scripts | `a8_reachability_check.sh` written, not finished | Not in the inventory; `a8_reachability.py` is | See §8.5 #15. |
| R12 | A8's open items | Five, as written here | "✅ ALL RESOLVED (A8)" | Completed later (§7.3). |
| R13 | How-to v2, A7 section | Not touched | Heading "⬜ pending"; "⚠️ **DECISION REQUIRED — the CONTRAINDICATION question.**" | Written before A7 ran. The status doc wins by the project's rule. |
| R14 | A7 how-to | Written at turn 1, corrected once | In the status doc's document inventory; not among the project docs | Not available to check. |
| R15 | Changelog dates | A7 + A3 Step 5 dated 2026-07-27 | The same row; the A8 row, a later step, is dated 2026-07-26 | **[I]** The two dates are out of order; see §8.5 #17. |
| R16 | Polars warning | Tied to `json_path_match` three more times | The status doc's note is unchanged | All differ from the A4 record's test (§8.5 #9). |
| R17 | Disease collapse | 26 positive pairs merged; no negative pair | Phase D: "**22** alternate ids rewritten, **41** duplicate edges merged" | The A6 record's question — 21 codes but 22 alternate IDs — is not answered here: the map's contents were not shown (§8.5 #20). |
| R18 | Reader of A6's drug collapse map | None of this chat's scripts | The status doc names none | The A6 record's open point stands. |
| R19 | The manifest | Inherits six manifests | A6 how-to: `a6_decisions.json` "feeds A7's `MANIFEST.json`" | It does not (§8.5 #10). |
| R20 | Column names | `okg_dis_id` renamed to `okg_disease_id` when the pairs are built | Phase D, D3-1: a later script read the crosswalk's column under a wrong name | The rename the A5 and A6 records asked about is located (§8.5 #20). |
| R21 | "7,776 approved-only" (A5 record) | Not mentioned | — | Still unverified. |
| R22 | Import peak | "549 MiB" for the filtered import | A3 record: 549.0 MiB for the full import | **[I]** The same figure for both; the output is not stored (§8.5 #12). |

### 12.4 How this record was checked

- All 30 turns were read through the conversation tool, page by page, and noted to disk as each
  page was read.
- The six pastes, the commands, the decision texts and the twelve chat texts were transcribed as
  each page was read, with the tool's markup escapes converted back. Parts 4 and 5 were assembled
  from those transcriptions by a script, not retyped, and read in full.
- Every count in §6 was traced to a paste, or marked as reported; what each count measures was
  taken from the script text in the chat.
- Re-computed: 57,601 + 11,718 + 1,061 = 70,380; 70,380 + 8,279 + 1,027 + 201 + 62 = 79,949;
  79,949 − 57,601 = 22,348; 21,813,816 − 79,949 = 21,733,867; 57 − 7 = 50; 16,766 − 4,333 = 12,433;
  88,009,465 − 87,689,669 = 319,796 = 79,949 × 4; 3,969 − 3,943 = 26; 3,943 / 8,390 = 47.0%;
  1,425 / 2,212 = 64.4%; the shares of §6.3; 86 / 1,700 = 5.1%; 13 / 466 = 2.8%; 784 / 208 = 3.8;
  57,560 − 56,809 = 751; 751 / 784 = 95.8%; 768 − 672 = 96.
- Every phrase in quotation marks in Parts 1 to 3 was checked by script against the
  transcriptions and the project documents. Five phrases that the transcriptions did not hold
  were looked up again in the chat and found word for word.
- Nothing of the project's was run, and nothing was tested while documenting; the remark on
  `explode` relies on the test recorded in the A4 conversation record.
- Later-status notes were taken from the status documents of Phases A to D and from how-to v2 as
  read in this session, and appear only in the "later status" columns, §10.6 and §12.3.
- Tables were checked mechanically for column counts; section and appendix references were
  checked against the headings of all five parts.
