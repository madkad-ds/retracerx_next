# ReTraceRx — Conversation record: A8 (KGE triples and DIS-reachability) — Part 2 of 5: decisions, problems, open items

Continues `RETRACERX_CHATDOC_A8_KGE_Triples_1_RECORD.md` (§0–§6). The rules this record follows,
the evidence tags and the jargon are set out at the top and in §0 of Part 1. In brief:
**[V]** = visible in the chat transcript · **[I]** = the documenter's own inference or observation ·
**[U]** = not recoverable from the transcript. *App.* references point into Parts 4 and 5.

This part is the chat as it stood. Information from later project documents appears only where it
is headed or labelled "later status". The re-run recipe (§10), the enhancement hooks (§11) and the
reconciliation (§12) are in Part 3.

---

## 7. Decisions

"Later status" is taken from the project docs `RETRACERX_PHASE_A_STATUS_COMPLETED.md` ("status
doc", as of the end of A8), the Phase B, C and D status documents and how-to v2 — not from this
chat. D-A8-1 to D-A8-3 are the numbers the chat itself gave; they first appear in the header of the
emit script at turn 1 and were written into the status update at turn 19 (text in App. A6).

### 7.1 Frozen decisions

| ID | decision | rationale | alternatives rejected | decided by | later status |
|---|---|---|---|---|---|
| D-A8-1 | **The KGE relation is the composite** of edge label and relation name, not the bare relation name. | "Same unit-of-meaning logic as the composite Neo4j TYPE (D13)." The bare name merges `INTERACTS_WITH` across `PWY-GEN` and `GEN-GEN`. The file must hold 50 distinct relations, the number of relationship types left in the database after filtering. | The bare relation of how-to v2's snippet. If a tool needs bare relations, a second file is to be written "rather than degrading the primary one". | Assistant, in the how-to ("[I, recommended]"), flagged at turn 1: "you may want to ratify it before running". In force from the user's run at turn 2 (§8.5 #7). | Same row in the status doc. Phase D takes the relation names from the file and finds them spelled with the label's hyphen (§12.3 R3). How-to v2 unchanged. |
| D-A8-2 | **Undirected edges are written once**, in the stored direction; symmetry is left to training, with PyKEEN's `create_inverse_triples=True`. | "Emitting both orientations at file level double-counts only the undirected labels in loss/metrics." The count stays at the gated 21,733,867 before the self-loop step. | Both directions on disk. | Assistant, in the how-to ("[decide + record; recommend single-orientation]"). In force from turn 2. | Same row. Phase D: "inverse triples in-factory (D-D5)". |
| D-A8-3 | **Self-loops are dropped from the triples** and stay in the graph and in the edge tables. | A triple from a node to itself "is an uninformative free hit" for the ranking scores. Both counts are kept: 21,733,867 before, 21,728,106 after. | Keeping them and gating on 21,733,867. | Assistant, in the how-to ("[decide + record; recommend drop for the baseline]"). In force from turn 2. | Same row. |
| D35 (resolved) | **Unreachable drugs are dropped from the whitelist for evaluation; unreachable holdout positives are kept** and reported as a coverage ceiling. | The 135 are "guaranteed non-answers"; left in, they enlarge the denominator. The unreachable holdout drugs are "*unavoidable misses*, a data property, not model failures"; removing them "would inflate recall the other way". | Keeping the unreachable drugs in the whitelist and reporting the reduction (how-to §4c). Removing the unreachable holdout positives. | **[I]** The exclusion from the whitelist goes back to the user's instruction in the A7 chat (A7 record). In this chat the how-to left the policy as "[decide]"; the script of turn 15 fixed it as DROP; the second half was stated by the assistant at turn 17 and written up at turn 19 (§8.5 #8). | Same row. The Phase B, C and D status docs work with the whitelist of 1,565; Phase D reports the ceiling and checks it against `a8_reachability.json`. |

### 7.2 Design choices recorded in the scripts or the replies

| choice | rationale | turn |
|---|---|---|
| The anti-join key is (`endpoint_key`, `relation`), with the key read from the removed-edges file and never rebuilt | Undirected edges are stored one way; "a wrong separator matches nothing and removes zero edges silently". | 1 |
| Every transform is counted before and after | "record the count on both sides of every choice" | 1 |
| The relation is spelled label, two underscores, relation | "matching A3's Neo4j type spelling" (but see §8.5 #2). | 1 |
| Expected values are typed into the scripts as constants | Not discussed (§8.5 #3). | 1, 15 |
| A self-loop count other than 5,761 warns and does not stop | The labels of unexpected self-loops are to be looked at first. | 1 |
| The triples file has no header and no provenance columns | Provenance "lives in `canon_edges` and must be joined back there". | 1 |
| Reachability is decided by connected components, not by a path search per drug | The path search was stopped after five minutes (A8-1); "a drug reaches some disease **iff its component contains a `DIS` node**". | 1 |
| The whole graph is projected, every node and relationship type, without direction | So that components ignore the stored direction. | 1, 15 |
| GDS is added by recreating the container with the plugin setting | "`neo4j:5-community` does **not** ship GDS". | 1, 7 |
| A two-hop query serves as fallback without the plugin, labelled a proxy | It misses paths through pathways or phenotypes and longer paths. Not used. | 1 |
| The memory need is estimated before projecting | "so it fails fast rather than OOM-ing mid-build" | 9 |
| The script checks the relationship count before anything else | "so a wrong bind mount fails loud" | 15 |
| Two guards: a hard one (unreachable contains edgeless) and a warning (the two sets equal in size) | Edgeless implies unreachable; equal sets would mean WCC "only recovered the floor". | 13, 15 |
| The query collects component numbers, never nodes | "Component *ids* (ints) are collected, never nodes, so it stays cheap." | 15 |
| The script projects, queries and drops the projection itself, with a drop at both ends | Safe to run again; no memory held afterwards. | 15 |
| The unreachable list is written for the whole graph with flags; the reachable whitelist is a new file; the whitelist of 1,700 is left as it is | — | 15 |
| Holdout figures count distinct drugs per split | Not discussed (§8.5 #19). | 15 |
| The status update is a file of edits, not the edited document | "Rather than regenerate all 782 lines and risk transcription errors in the existing content, I kept it to the exact edits". | 19 |
| Inconsistencies with earlier points form a block "§C" of separate points | The user's instruction at turn 18. | 19 |
| The changelog row is dated 2026-07-26 | Not discussed; it is the date of the log in App. C4. | 19 |

### 7.3 Hand-offs and contracts

**Closed here** — the five open items the A7 chat left for A8 (A7 record, §7.3 C1–C5), as the
status update closes them (App. A6):

| # | item | closed by |
|---|---|---|
| 1 | Undirected orientation | D-A8-2 |
| 2 | Self-loops | D-A8-3 |
| 3 | DIS-reachability and whitelist exclusion (D35) | The WCC run of turn 16 |
| 4 | Split-specific unscoreable | The per-split counts 23 / 16 / 20 — unreachable drugs; edgeless drugs were not counted per split |
| 5 | Whitelist hygiene | "**DROP** declared"; the reachable whitelist of 1,565 |

**Created here** (IDs are this record's):

| ID | for | content | status at end of chat | later status |
|---|---|---|---|---|
| C1 | Phase D | Use `candidate_whitelist_reachable.csv` (1,565), not the 1,700, for the evaluation denominator. | Stated (turn 19). | Phase D status doc: rank over the 1,565 only, "never the 1,700 or the 86 or the 982 (Phase A §C-3)". |
| C2 | Phase D | Create inverse triples in PyKEEN's `TriplesFactory`, not by duplicating rows on disk. | Stated. | "inverse triples in-factory (D-D5)". |
| C3 | Phase D | The triples carry no provenance; join back to the edge tables. `sources_indirect` is empty on `ANA-GEN` and `DRG-DRG`. | Stated. | Not looked up. |
| C4 | Phase D, write-up | The circularity caveat of A5: about 217 of 3,969 evaluable positives are independent of the graph. | Stated. | Phase D status doc: "Stratum A (~217 graph-independent) is **primary**". |
| C5 | Whoever merges the status document | Apply the edits of the update file in place (App. A5, "How to use this file"). | Not done in this chat. | The A8x chat produced an appended version instead; the project doc is an in-place merge (§12.3 R1). |
| C6 | How-to v2 | Patch its A8 code block to the composite relation; the assistant offers "that one-block diff". | Offered; not taken up. | E28 still OPEN; how-to v2 unchanged. |
| C7 | Phase C evaluation | Run both systems on the 217 first; test the discordant pairs with McNemar's exact test; only then decide on a larger holdout. Before that: count the distinct drugs among the 217, remove those on unreachable drugs, fix one primary endpoint. | Advice (turn 21); no decision. | Phase C status doc, OB-C8: "do NOT enlarge for disease_cold". Phase D: "`plus_true` Stratum A n = 38/31/24" (§12.3 R14). |

---

## 8. Problems and corrections

### 8.1 Failures (in order)

IDs A8-2 and A8-3 are the ones the chat wrote into the status update at turn 19. A8-1 belongs to
the A7 chat.

| ID | turn | what | surfaced as | fix | cost |
|---|---|---|---|---|---|
| A8-2 | 6 | The how-to's commands recreated the container by `docker stop` followed by `docker run`. A stopped container still owns its name. | "Conflict. The container name "/retracerx-neo4j" is already in use" (App. C3) | `docker rm retracerx-neo4j` between the two (turn 7, App. E1). The database files sit in the mounted folder and are re-attached. | One failed command |
| A8-3 | 14 | `a8_reachability.py` stood in the how-to as an excerpt and, by the log row, "was read as runnable". | The user's question at turn 14 | The complete script (turn 15). | No failed run: the user asked before running it |

The chat's own summary (turn 19): "*Both are the recurring documentation-vs-artifact gap, not data
errors. No A8 measurement was affected.*" It adds that A8-1 "was **avoided** in this run".

### 8.2 The reachability measurement, step by step

| step | turn | what happened |
|---|---|---|
| 1 | 1 | The how-to gives: stop the container; run a new one with the GDS plugin; a WCC query; an excerpt of a driver script. |
| 2 | 6 | The user stops the container and runs the new one. The name is taken. |
| 3 | 7 | Remove the stopped container, then run. Run from the repository root. The plugin is downloaded at start; if the firewall blocks it, mount the file or use the two-hop proxy. Two checks: the log, and `RETURN gds.version();`. |
| 4 | 8 | The log shows GDS 2.13.11 downloaded and registered, 2026-07-26 12:38 UTC. |
| 5 | 9 | Three checks of the store (version, node count, relationship count) and a memory estimate are proposed. |
| 6 | 10–12 | The estimate comes back first without values, then as 56 to 88 MiB. The three checks are not reported. |
| 7 | 13 | Project and run WCC by hand, or let the script do it; the two guards are described. |
| 8 | 14–15 | The user asks whether the script is complete. It is not; the complete one is written. |
| 9 | 16 | The script runs: 21,733,867 relationships confirmed; 6,801 unreachable; 4,333 edgeless; both guards hold; the per-split and whitelist counts; three files written. |
| 10 | 17 | The result is read; D35's two sides are stated. |

### 8.3 Statements the chat itself corrected

| said at | statement | corrected at | correction |
|---|---|---|---|
| 1 | Recreate the container by stop, then run (how-to §4a) | 7 | Remove the stopped container in between. The how-to was not changed. |
| 1, 7, 9, 11, 13 | `a8_reachability.py` is a script to run; "If that returns a version, `a8_reachability.py` will run as written." | 15 | "no, it's an excerpt, not complete". |
| 1 | "**[V] Expected result: 21,733,867 triples**" (how-to §0) | 1, 19 | The same how-to gives 21,728,106 in its §1 and §5. Correction C-1 says 21,733,867 is the join proof and 21,728,106 the deliverable — it names the status board, not the how-to. |
| 11 | The projection needs "on the order of **1–2 GiB**" | 13 | 56 to 88 MiB. The earlier expectation is not mentioned. |
| 9, 11, 13 | The store has 190,531 nodes | 17, 19 | The projection shows 190,532; the extra node is put down to the marker node (E30). |
| 1 | 86 whitelist drugs and 13 holdout drugs are unscoreable, "only a **floor**" | 17 | 135 and 23. |

### 8.4 Small operational confusions

| turn | what happened | resolution |
|---|---|---|
| 10 | The user pasted the result envelope of the Neo4j Browser; it holds no rows. | The two values followed at turn 12. |
| 9–13 | Offered and not reported: the three store checks, a second estimate query with node and relationship counts, the projection by hand, the clean-up query. | The script made its own checks at turn 16. |
| 12 | The two values belong to the first estimate query (turn 9), not to the second (turn 11). | — |
| 3 | The suggestion to check the IDs for tabs and line breaks. | Not taken up. |
| 14 | "the previous script in a7": the A7 chat wrote two scripts for this check; which one is meant is not said. | §8.5 #13. |
| 18–19 | The request was to update and extend the status document. The reply delivered a separate file of edits. | Later status: the user took both files to another chat (A8x record). |
| 19 | The offer to patch how-to v2. | Not taken up. |

### 8.5 The documenter's observations **[I]**

Things noticed while documenting; none is stated in the chat. Nothing was run to obtain them.
Comparisons with later documents are marked as later status.

| # | observation | basis |
|---|---|---|
| 1 | **G3 could not fail.** The emit script builds the relation from the label as stored, and the labels carry a hyphen (`DRG-DIS`). G3 counts relations that start with `DRG_DIS__`, with underscores. No relation in the file can start that way, so G3 reports 0 whatever the file holds. Turn 5 calls G3 "the one that matters most" and says "That's the leakage control actually landing, not just asserted." That the file holds no drug–disease edge follows from GATE A (the count after removing A7's list) and from the 50 relations (GATE B, G2), not from G3. Later status: the Phase D status doc records that the file's relations keep the hyphen. | Script text; App. C2; §12.3 R3 |
| 2 | **The example in D-A8-1 is the database's spelling, not the file's.** The decision row and the how-to give `PWY_GEN__INTERACTS_WITH`, and turn 3 says "relations are `LABEL__RELATION`". By the script the file holds `PWY-GEN__INTERACTS_WITH`. The how-to calls its spelling "matching A3's Neo4j type spelling"; the script does not replace the hyphen. | Script text; App. A1, A6 |
| 3 | **The expected values are typed into the scripts.** The how-to says: "read every expectation from a manifest/census, never from a sentence". The emit script types 21,733,867, 50, 5,761 and 79,949; the verify script types 50; the reachability script types 21,733,867. The how-to's table of inputs names the census file, which no script reads. | Script text |
| 4 | **The words "independently verified" say more than the five checks do.** G1 compares the file with the count the emit script itself recorded. G2 repeats the typed 50. G3 cannot fail (#1). G4 and G5 are checks of the file: no self-loop, and two underscores in every relation. | Script text; turns 3, 5 |
| 5 | **The decisions file does not hold the 13 undirected labels.** The how-to asks to record them "with their post-filter edge counts"; turn 5 says they "are in `a8_decisions.json`"; D-A8-2 and the contract for Phase D repeat it. The script — the only version in the chat — writes three settings, four counts and one note. No turn counts undirected labels on the filtered edges, and `DRG-DIS`, one of the 13, is gone. | Script text; App. A4, A6 |
| 6 | **The manifest holds no fingerprints of the edge tables.** The inventory row says "input shas". The script writes the search pattern of the edge files and the fingerprint of the removed-edges file. | Script text; App. A4 |
| 7 | **The three decisions were not put to the user.** They are marked as recommendations to decide; the closing message of turn 1 suggests ratifying the first. The next message is the output of the script as written. Turn 5 then says "G2=50 now ratifies it against the A3 Step 5 count". G2 shows that the composite form gives 50 relations; it does not show a choice. | Turns 1–5 |
| 8 | **D35's wording changed in this chat, by the assistant.** The A7 row said unreachable holdout positives are "not counted against the model". Turn 17 says to "keep them in the test set and report them as a coverage ceiling", "because the script treats the two sides differently on purpose". The script had fixed the whitelist policy as DROP two turns earlier, where the how-to still said "[decide]". The update calls D35 resolved and item 5 "declared"; no message of the user states either half. | Turns 15, 17, 19; A7 record |
| 9 | **The self-loops were dropped without the look the how-to asked for**: "inspect `label__relation` of the 5,761 first". Nothing shows which labels they carry. | App. A1; App. C1 |
| 10 | **The how-to no longer describes what was done, and the failure log says it does.** It was written at turn 1 and not touched again. It still has the stop-then-run commands, the excerpt, "Expected result: 21,733,867 triples" in §0, and a row that labels the full edge tables "filtered edges". The log row A8-2 ends "A8 how-to §4a corrected." The corrected commands exist only in the reply of turn 7 (App. E1). | Turns 1–21 |
| 11 | **The log's account of the excerpt is not accurate.** A8-3 and C-4 say the excerpt left out "imports, the WCC Cypher, per-split loop and parquet freeze"; turn 15 says the same. The excerpt had its import lines and wrote the Parquet file. It lacked the query text, the per-split part, the whitelist handling and the JSON file. | Turn 1 script text; App. E2 |
| 12 | **The excerpt was offered as runnable four times** (turns 7, 9, 11, 13) before the user asked. The log row says it "was read as runnable" and "caught on review"; it was the user who caught it, and the replies that read it so. | Turns 7–14 |
| 13 | **"A7 never touched Neo4j at all" does not match the A7 record.** The A7 chat imported the filtered graph into the database and wrote a shell script that queried it, which ends by printing GDS queries as a note. Its other script, the edgeless check, is the one that works on the Parquet files alone. The assistant of this chat had no view of that chat. | App. E2; A7 record |
| 14 | **E30's explanation is asserted, and its reference is wrong.** No query shows the 190,532nd node. That it is the marker fits the A3 record, where a query for nodes without edges returned only the marker. But E30 cites D15 for the marker; D15 is the decision that the database carries no `properties_json`. | App. E3, A7; A3 record; status doc |
| 15 | **The memory expectation was high by more than ten times**, and "Two orders of magnitude of headroom." is a factor of 46 (4 GiB against 88 MiB). | Turns 11–13 |
| 16 | **4,333 was reproduced by a second method.** The A7 chat counted the edgeless drugs on the Parquet files; this chat counted drug nodes of degree 0 in the database. The two agree, which also supports that the database holds the filtered graph. | App. C7; A7 record |
| 17 | **"86 → 135" and "13 → 23" set figures of two chats side by side.** The script printed neither the whitelist's edgeless count nor the holdout's. 135 − 86 = 49 holds because GUARD 1 passed, so every edgeless drug is among the unreachable ones. The flags `in_whitelist` and `is_edgeless` in the output file would give the 86 directly; nobody looked. | App. C7, E3 |
| 18 | **What the 2,468 are is a guess**: "(DRG-DRG-only, or wired only to genes that touch no disease)". No output shows their edges. | App. E3 |
| 19 | **The ceilings count drugs, not pairs.** The script takes the distinct drugs of each split file. How many of the 784, 916 and 732 positive pairs fall on the 23, 16 and 20 drugs is not counted. | Script text |
| 20 | **"WCC ran in seconds" is not shown.** No run was timed, and no paste carries a duration for the script. | App. A6; App. C7 |
| 21 | **"~57%" fits one of the two pairs.** 135 is 57% above 86; 23 is 77% above 13. | App. A7 |
| 22 | **The reachability outputs have no fingerprint on record.** The script writes three files into the holdout folder, whose manifest was written at A7; `a8_manifest.json` covers the triples file only. | Script text; A7 record |
| 23 | **The file of 13 pre-flight drugs is used here.** The A7 chat wrote it after its manifest and never printed its size; this run prints 13 and checks that all are unreachable. | App. C7; A7 record |
| 24 | **Turn 7 states as fact something that had not happened yet**: "the entrypoint reclaimed `neo4j/import` as uid 7474 on this fresh start". The container had not started. | App. E1 |
| 25 | **The status update gives no run order.** Earlier chats added a reproduction block for their step to the status document; this update has none. The commands are in the how-to's §5 and in the replies of turns 7 and 15. | §5.2 |
| 26 | **The numbers of turn 21 re-compute.** The discordant-pair table follows the usual normal approximation; the totals are that table divided by the discordance rate. The three figures for a continuous score (about 199, 90, 34) are each about 3 above the formula the reply gives (196, 87, 31). | Re-computation; App. E5 |

### 8.6 Errata and log numbering

Raised in this chat, with the numbers the status document keeps: decisions **D-A8-1**, **D-A8-2**,
**D-A8-3**; **D35** resolved; errata **E28** (how-to v2 writes the bare relation), **E29**
(edgeless understates unscoreable), **E30** (190,532 nodes); failure-log entries **A8-2**, **A8-3**;
corrections **C-1** to **C-6**. The decision numbers leave the running series (the last before
them is D35), and "§C" is a section the status document did not have.

---

## 9. Open and deferred items at the end of the chat

| # | item | state at end of chat | later status |
|---|---|---|---|
| 1 | E28 — how-to v2's A8 snippet writes the bare relation | OPEN; a patch was offered | Still OPEN in the status doc; how-to v2 unchanged. |
| 2 | E29 — the evaluation whitelist is 1,565, not 1,700 | OPEN | Still OPEN; the later phases use 1,565. |
| 3 | E30 — 190,532 nodes in the database | OPEN | Still OPEN. |
| 4 | The A8 how-to | Not corrected (§8.5 #10) | Named in the status doc's inventory; not among the project docs. |
| 5 | The status document itself | Not edited; a file of edits to apply | §12.3 R1. |
| 6 | A run order for A8 in the status document | None | None in the status doc: its §9 is still headed "Immediate next: **A8**". |
| 7 | The 13 undirected labels and their counts | Said to be recorded; not shown (§8.5 #5) | No later status document mentions them. |
| 8 | The labels of the 5,761 self-loops | Not inspected | — |
| 9 | Tabs or line breaks in the IDs | Not checked | — |
| 10 | The store checks and the projection by hand (turns 9–13) | Not reported | — |
| 11 | The deprecated field of `gds.graph.drop` | "no code change required" | Same text in the status doc (C-5). |
| 12 | The two-hop proxy | Not needed | — |
| 13 | Whether 217 positives are enough (turns 20–21) | Advice to run first; no decision | Phase C status doc, OB-C8: "Holdout-size decision"; no enlargement for the disease-cold split. |
| 14 | Remove the pairs on unreachable drugs from the 217; count their distinct drugs | Suggested | Phase D derives its "Stratum C" from `a8_unreachable_drugs.parquet`. |
| 15 | Next step named | "Phase A COMPLETE — proceed to Phase D (KGE baseline) / agent eval." | The project holds status documents for Phases B, C and D. |
| 16 | Commit and push | Not shown **[U]** | — |
