# ReTraceRx — Conversation record: A6 (crosswalks and collapse rules) — Part 2 of 5: decisions, problems and corrections, open items

Continues `RETRACERX_CHATDOC_A6_Crosswalks_Collapse_1_RECORD.md` (§0–§6). The rules this record
follows, the evidence tags and the jargon are set out at the top and in §0 of Part 1. In brief:
**[V]** = visible in the chat transcript · **[I]** = the documenter's own inference or observation ·
**[U]** = not recoverable from the transcript. *App.* references point into Part 4 (A, C, D) and
Part 5 (E).

This part is the chat as it stood. Information from later project documents appears only where it
is headed "later status". The re-run recipe (§10), the enhancement list (§11) and the
reconciliation against other documents (§12) are in Part 3.

---

## 7. Decisions

"Later status" is taken from the project docs `RETRACERX_PHASE_A_STATUS_COMPLETED.md` ("status doc",
as of the end of A8), the Phase B and Phase D status documents and
`ReTraceRx_PhaseA_Data_Foundations_HowTo_v2.md` ("how-to v2"), not from this chat. D23–D28 are the
numbers the chat itself gave these decisions when it wrote them into the status document at turn 17
(text in App. A4). No message of the user's approves or rejects any of them in so many words; the
user ran the scripts and then asked for the status document to be extended.

### 7.1 Frozen decisions

| ID | decision | rationale | alternatives rejected | decided by | later status |
|---|---|---|---|---|---|
| D23 | **The drug collapse map covers every same-InChIKey group of drug nodes (75), not E18's 69.** | "A superset can't silently miss a needed key; the drug InChIKey collapse is consumed by exactly one join (Broad→OKG)." E18's 69 "drops same-key/different-name collisions". "All 75 are in the LCC." | A map scoped to "the LCC-scoped 69" — the user's stated decision at turn 10. | The first script built the 75-group map at turn 1 without the question being posed. Kept by the assistant at turn 11, against the user's turn-10 wording, after the user asked for that thinking to be validated; the user objected at turn 14 ("did not validate"), the assistant conceded part of the point at turn 15 and kept 75. Written up as D23 at turn 17. | Stands. E24, which records the 69-against-75 difference, is still OPEN. |
| D24 | **Ratification means: the whitelist that A4 shipped can be derived from the frozen map, tested over the Launched-touching groups (19)** — not agreement with A4's `chosen` flags. With it, an "LCC-aware rule: **`lcc_member` > most edges > `is_approved` > lowest id**". | "Tests the artifact that shipped, not A4's bookkeeping (whose `chosen`-count 49 is inflated, E25)." Plain "most edges" "can pick an island node across the LCC boundary (E16/E17)". "Result: 19/19 agree; A4's 1,700-node whitelist stands, no re-run." | The turn-1 comparison with A4's flags; tightening that comparison (turns 5, 9); re-running A4 (kept as a last resort behind an option; not needed). | Assistant, turn 11; measured at turn 12; written up at turn 17. | Stands. The LCC term is in the checking script only (§8.5 #5). |
| D25 | **Disease collapse rule for the 21 CUIs on more than one node: most edges > prefix EFO > MONDO > other > lowest id.** | "21 CUIs resolve to 2 DIS nodes; unhandled, A7's holdout double-counts." EFO first because it is "the Open-Targets backbone / drug space" (script text). | None is discussed **[I]**. | Assistant, turn 1 (script and how-to); written up at turn 17. | Stands. Applied at A7 before the holdout was keyed (D31): 26 duplicate positive pairs merged, 3,969 → 3,943. Applied again in Phase D (D-D3). Phase B notes that it covers "only the 21 CUI-keyed duplicates". |
| D26 | **Salt rule: match a Broad compound on any key in its `inchikeys` list; no desalting by the first-14 connectivity block.** | "148 Broad compounds carry >1 key (E13). ChEMBL registers salt forms as separate nodes, so the connectivity block collapses distinct nodes and a 1:1 join duplicates gold pairs." | Desalting to a parent structure; matching on the connectivity block. | Assistant, turn 1, choosing between the two options the status document had listed. Recorded as text; no A6 code enforces it (§8.5 #12). | Stands. |
| D27 | **E23 ruling: the native disease key is the `umls_cui` column only; `concept_ids` does not count. Reach re-frozen at 717 / 1,462 = 49.0%.** | "`a6_keys.json`'s 719 counted 2 CUIs via the secondary `concept_ids` field and labelled them native (E23). One clean definition". "Immaterial to the ~49% ceiling." | Counting `concept_ids` as native (which would keep 719). | Assistant, turn 1 — written into the decisions file and the how-to before any run; 717 measured at turn 6; written up at turn 17. | Stands. See §8.5 #1 on what was and was not established. |
| D28 | **`a1_keycoverage.py` is retired, never having run.** | Its purpose "is now served by `a6_emit_crosswalks.py` + `a6_collapse_rules.py`, which measure directly." The status document had asked: "decide, don't leave it ambiguous". | Running it. | Assistant, turn 1 ("**Decision: retire it.**"); written up at turn 17. | Stands. |

### 7.2 Design choices recorded in the scripts or the replies

| choice | rationale | turn |
|---|---|---|
| Both crosswalks are keyed on the graph node ID and list every node; the collapse maps are separate tables | The node ID is "globally unique, 1:1 by construction (A2 G2)"; "InChIKey is NOT unique (E18) and Broad `pert_iname` is NOT unique — never key on those." | 1 |
| Counts are measured from the node and edge tables, not copied | "No count is copied from prose (the recurring failure mode: A2-5, A3-7, A4-3, A5-3)." (Two reach values are nevertheless typed in — §8.5 #11.) | 1 |
| Degree is counted from `canon_edges/`, for the nodes in question only | "filtered early so the 21.8M-row scan is cheap for ~150 ids". The reply adds a caveat: "if it's slow on the box, you could instead pull those specific degrees from Neo4j — the graph's already loaded." | 1 |
| `is_approved` and `source_ids` are read from the properties text at a fixed shape | "decode at a FIXED shape (A2-2 lesson)". | 1 |
| DrugBank IDs are taken from `source_ids` by shape; other elements are ignored | "the bare-numeric element must not be read as any vocabulary" (E15). | 1 |
| OBA nodes are left out by the ID string, and `id_prefix` is kept only as a column | "`id_prefix` is NULL on 40% of the graph and `NULL <> 'OBA'` is NULL, which silently drops rows (E19)." | 1 |
| MONDO is an annotation column (`mondo_if_present`), not a key | "MONDO is annotation, never the key (D9)". | 1 |
| The first script compares its picks with A4's and stops on any disagreement | "so ratification can't drift silently". | 1 |
| The frozen keys are not re-decided; the re-measured reach goes into `a6_decisions.json` and `a6_coverage.json`, and `a6_keys.json` is left as it is | "this stage emits, does not re-decide". | 1 |
| The disease-reach and drug-reach checks allow a difference of 5 | "Tolerance ±5 (A5-3 precedent)." | 1 |
| Ratification is tested against the whitelist file, over groups measured from Broad's Launched keys | "you compare against the *artifact that shipped*, not A4's internal flags." | 11 |
| A map defect is checked before whitelist drift, and stops the script before any re-run | "re-running A4 against a defective map just launders the defect into the whitelist." | 11 |
| The A4 re-run sits behind an option, and the whitelist's SHA-256 is compared before and after | "it won't let an A4 no-op masquerade as a resolution." | 11 |
| The roughly 11 non-disease nodes stay in `disease_xwalk` | "I logged it as a non-blocking writeup item rather than silently filtering, since it doesn't affect any count." | 7, 17 |
| In the status document, inconsistencies with earlier points are written as separate points (E24, E25, A6-2) | The user's instruction at turn 16. | 17 |
| How-to v2 is left untouched | "the STATUS doc is authoritative where they disagree." | 17 |
| The changelog row for A6 is dated 2026-07-26 | No remark is made about the date. | 17 |

### 7.3 Hand-offs and contracts created for later steps

C1–C3 are "What A6 hands to A7 (the contract)" in the A6 how-to (App. A3) and the extended point
in the status document (App. A6).

| ID | for | content | status at end of chat | later status |
|---|---|---|---|---|
| C1 | A7 | Apply the disease collapse map (`umls_cui` → `chosen_okg_dis_id`) before keying the holdout; key on (`okg_drug_id`, `okg_disease_id`). | Stated. "`a6_verify.py` G9 confirms every repoDB multi-node CUI is covered by the map." | Applied (D31): 26 duplicate positive pairs merged; A7's gate G5 "confirms 0 collapsed-alternate ids leak into the holdout". |
| C2 | A7 | The two crosswalks, "both keyed on the OKG node id". | Emitted. | CSV copies of both are in A7's frozen bundle. |
| C3 | A7 | `a6_decisions.json` "feeds A7's `MANIFEST.json` alongside the A2/A4/A5 manifests". | Stated (how-to). | Not checked for this record. |
| C4 | A4 / the whitelist | The provisional rule is ratified, so the whitelist of 1,700 nodes stands and A4 is not re-run. If the rule were replaced: "set its status to `REPLACED` and re-run `scripts/a4_candidate_universe.py`". | Ratified 19/19. | The whitelist stands; for evaluation a smaller one (1,565 nodes) is used from A8 on, for an unrelated reason (D35). |
| C5 | a follow-up | "Re-audit `a4_inchikey_collisions.parquet` (E25)" and "add a one-line note so the next reader does not re-chase the 19/49/34 discrepancy." | Open. | Still listed, unchanged, at the end of A8. |
| C6 | write-up | Disease coverage is "bounded at ~49% by the graph, not by mapping (D9)"; the A5 circularity caveat still governs; about 11 non-disease nodes are in `disease_xwalk`. | Stated. | Carried in the status doc. |
| C7 | A7, A8 | "**A gate must fail on an incomplete denominator, not just on a mismatch within the sample it happened to cover**". | Written into the status document's pattern text. | The text continues at A7 ("an *eighth* time"). |

---

## 8. Problems and corrections

### 8.1 Failures (in order)

No script stopped and no run was repeated in this chat. The status document nevertheless gained
three failure-log rows at turn 17 (text in App. A7). They are listed here under the IDs it gave
them; what each one was in the chat is in the last column.

| ID | turn | what the status document logs | surfaced as | "fix" as logged | what it was in the chat |
|---|---|---|---|---|---|
| A6-1 | 4–5 | "E18's **69** (LCC∩name-dup scoped) treated as the full same-key population" | "reconciled at run: measured **75**, all in LCC" | Record the difference as E24; build the map on 75. | A count in a successful run that differed from a documented figure. Nothing was changed. |
| A6-2 | 4–13 | "Shallow ratification guard printed `19/49 ... OK` and **skipped 30 groups** with a green pass" | "partial coverage reported as success" | The fourth script; "partial coverage now FATALs". | The assistant read the line this way at turn 5. The guard itself was not changed (§8.5 #7). One more script and one more run. |
| A6-3 | 11 | "(caught, not shipped) "most edges" tiebreak can select an **LCC-island node** across the boundary" | "would point the whitelist at an unreachable node" | "`lcc_member` sorted first; measured moot (all 75 groups in LCC)". | A hazard reasoned out at turn 11. It did not occur in the data. |

The chat's own summary (turn 17, in the status document): "A6 makes it a *sixth* and *seventh*
time, and adds a new lesson." — the two discrepancies "are both prose-treated-as-measurement — but
A6-2 exposes a second failure shape: a **guard that reports partial coverage as success.**"

### 8.2 The two threads, step by step

**(a) What "ratified" should mean — 19, 49 and 34**

| step | turn | what happened |
|---|---|---|
| 1 | 1 | The first script compares its picks with A4's `chosen` rows and treats agreement as ratification. The how-to and the reply speak of "the 34 Launched-touching groups". |
| 2 | 3 | The explanation to the user repeats it: "There are **34 of them** (a subset of the 69)." |
| 3 | 4 | The run prints "ratified against A4 on 19/49 Launched groups: OK". |
| 4 | 5 | The assistant reads this as 19 groups checked and 30 skipped, and the 49 as a third figure beside the documented 34. Two guesses: several `chosen` rows per group, or 49 real groups; and the 30 are "almost certainly the salt path". Two inspection snippets (App. D1, D2) and a tighter guard are offered. "Until one of those closes, treat the drug collapse as provisional". (App. E2) |
| 5 | 6–9 | The user runs the next two scripts instead. No output of the snippets is ever pasted. Both replies repeat that ratification is partial; turn 9 adds: "optionally surface a G10 in `a6_verify.py`". (App. E3, E4) |
| 6 | 10 | The user asks for a script that "checks deeply ratification", with the A4 re-run "as the last resort". |
| 7 | 11 | New definition: "**is the 1,700-node whitelist that shipped actually derivable from the frozen map?**" — over the Launched-touching groups, "measured directly". The assistant expects that count to "land near 34, not 49 or 75". (App. E5) |
| 8 | 12 | 19 Launched-touching groups; the whitelist agrees with the map on all 19. |
| 9 | 13 | "The denominator was the real story, and it's 19, not 49." The 49 is called "inflated (multiple `chosen` rows per group, or non-Launched groups flagged)". (App. E6) |
| 10 | 17 | E25 is written, status OPEN: "34 and 49 are over-reads"; A4's file "should be re-audited to explain the 49". (App. A5) |

**(b) Which groups the map should cover — 69 and 75**

| step | turn | what happened |
|---|---|---|
| 1 | 1 | The script counts groups itself ("do NOT hardcode 69"); the how-to and the script header speak of 69. |
| 2 | 4 | The run measures 75. |
| 3 | 5 | "they're counting different populations": E18's 69 is "*same-key groups among duplicated-name drugs in the largest connected component*"; the script's count has "no LCC restriction and no name-duplicate restriction". The gap of 6 is "probably same-key-but-different-name pairs … plus any groups touching LCC-excluded nodes." The assistant asks for a decision between "the broad 75 or the LCC-scoped 69". |
| 4 | 10 | The user decides for "the LCC-scoped 69" and asks whether "this thinking is optimal". |
| 5 | 11 | "E18's 69 is not "LCC-scoped" — it's LCC ∩ name-duplicate." A map on 69 "would drop precisely the dangerous cases"; and "69 vs 75 is the wrong question entirely", because only Launched-touching groups are ever read. The map stays at 75. A new worry is raised: "most edges" could pick a node outside the LCC. |
| 6 | 12 | All 75 groups are inside the LCC. |
| 7 | 13 | "it isn't LCC scoping at all, it's E18's *name-duplicate* filter. The extra 6 are same-key/different-name groups sitting in the LCC". The LCC hazard "**cannot occur**" here. |
| 8 | 14 | The user: that the 75 groups are inside the LCC "was the reason" for the LCC-scoped 69, "that you did not validate as a sound choice". |
| 9 | 15 | "My pushback aimed at the wrong part of the label." "So the choice of scope was sounder than I credited; the reasoning I gave for preferring 75 still stands." (App. E7) |
| 10 | 17 | D23 and E24 are written: the map is the 75; E24 is OPEN. |

What these two sequences did and did not establish is in §8.5 #2–#4.

### 8.3 Statements the chat itself corrected

| said at | statement | corrected at | correction |
|---|---|---|---|
| 1, 3 | There are 69 same-key groups | 4–5 | 75 measured; 69 belongs to a narrower frame. |
| 3, and the how-to | 34 of the groups are Launched-touching | 12–13 | 19 measured. The how-to was not changed. |
| 1 (script: status `RATIFIED_from_A4`; printed "ratified … OK") | The drug rule is ratified by the first script | 5, 9 | "Right now you have *not* ratified A4's rule in the sense D18 requires." |
| 5 | The 30 unmatched rows are "almost certainly the salt path" | 13 | Not mentioned again; instead "30 phantom rows in a miscounted denominator". Neither was tested. |
| 5 | The gap of 6 may include "groups touching LCC-excluded nodes" | 13 | "it isn't LCC scoping at all". |
| 5, 9 | "30 of A4's 49 chosen groups were never checked at all"; "the 30 unratified groups" | 13 | "There were never 30 unratified groups". |
| 7, 9 | "`a6_drug_collapse.parquet` is a separate artifact, and **A7 depends on it**"; "A7 consumes `a6_drug_collapse.parquet`" | 11 | "The drug InChIKey collapse map is consumed by **exactly one join**: Broad → OKG." "A7's holdout keys on `okg_drug_id`." |
| 8 (the gate script's closing line) | "A6 complete — proceed to A7." | 9 | ""A6 complete" is the script's opinion, not the full picture." |
| 11 | The Launched-touching count "will almost certainly land near 34" | 12 | 19. |
| 11 | "most edges" is "**unsafe across the LCC boundary**" and the map may hold a defect | 13 | "MAP_DEFECT was structurally impossible here, not just absent." |
| 11 | The user's "LCC-scoped 69" is the wrong scope | 15 | "the choice of scope was sounder than I credited" — the conclusion (75) is kept. |
| 1 | A garbled write line in `a6_emit_crosswalks.py` | 1 | Removed before delivery. |

### 8.4 Small operational confusions

| turn | what happened | resolution |
|---|---|---|
| 5 | Two inspection snippets were offered for A4's collision file. | Not reported as run. E25 stays open on exactly this question. |
| 8–12 | The gate script ran before the ratification script existed; the status document's run order lists the ratification script third and the gate script fourth. | The gate script was not run again. It does not read anything the fourth script changed **[I]**. |
| 10–15 | The user asked for a check built "on the decision that the collapse map should be the LCC-scoped 69"; the script delivered keeps 75. | §8.2 (b). The user's turn-14 message asks for nothing to be changed. |
| 3, 9, 13, 17 | `collapse_rule_status` is named as a field of A4's manifest (turn 3), as something to "flip" (turn 9), as something that "should now read `RATIFIED`" (turn 13), and as a field of `a6_decisions.json` (turn 17). | §8.5 #6. |
| 1, 9, 13, 17 | Offers by the assistant not taken up: degrees from Neo4j (1); a tenth gate (9); a one-line note in `a6_decisions.json` on A4's count of 49 (13); patching how-to v2 (17). | The note became an open item in the status document instead. |
| 0, 16 | File names: the status document was uploaded as `RETRACERX_PHASE_A_STATUS(2)`; the output was named `RETRACERX_PHASE_A_STATUS.md`. | — |

### 8.5 The documenter's observations **[I]**

Things noticed while documenting; none is stated in the chat.

| # | observation | basis |
|---|---|---|
| 1 | **E23 was closed by a ruling and a re-measurement, not by finding the two CUIs.** The ruling — `concept_ids` does not count; the 719 "counted 2 CUIs via secondary `concept_ids`" — was typed into the decisions file and the how-to at turn 1, before any run. No A6 script reads `concept_ids`. The run then measured 717 with the same join as A5 (repoDB's CUI against the `umls_cui` column). The status document now states the `concept_ids` route as fact. By the A2 conversation record, the key probe gave 717 and the 719 came from another script, `a6_dis_headroom.py`; which two CUIs that script counted, and how, has still not been shown in any chat documented so far. Also: **`a6_keys.json` is not rewritten.** It still carries 719; the re-frozen 717 lives in `a6_decisions.json` and `a6_coverage.json`. | Turn 1 (App. A1, A3); script text; A2 record §8.5 #3; A5 record §8.5 #1 |
| 2 | **The three figures 34, 49 and 19 fit one explanation, which the chat did not find.** The A4 conversation record observed that A4's collision file counts keys that occur on more than one *row* (a row is a compound–node pair), and flags every row of the winning node — so a key shared by two Broad compounds that map to one single node gives two flagged rows and no competing nodes. Its arithmetic: 19 real groups, plus 15 such keys, is 34; 19 + 2 × 15 = 49. This chat's outputs agree with it at three points: 49 flagged rows; 19 of them join to the map; 19 groups measured directly. And they exclude the chat's second guess ("non-Launched groups flagged"): the map holds *every* same-key group, so a flagged row whose key did not join carries a key that sits on one node only. The 30 unmatched rows are therefore not node collisions of any kind. Not verified against the file; the two snippets that would have shown it were not run. | App. C1, C4, D1, D2; A4 record §8.5 #2, §12.3 R1 |
| 3 | **The 75 groups are 75 pairs.** E14 (quoted at turn 3) has 10,446 drug nodes with a key and 10,371 distinct keys: an excess of 75. Each group of n nodes contributes n − 1 to that excess; 75 groups can add up to 75 only if every group has exactly two nodes. | Turn 3; App. C1 |
| 4 | **"The extra 6 are same-key/different-name groups" was not shown.** The run showed that the gap is not a matter of the LCC. That left the name filter by elimination; no group or name was listed. A same-key pair could also sit inside a name group of three or more nodes that A3 put in another bucket ("different keys", "one key + nulls"). By the A3 record's figures — 830 name groups holding 1,665 nodes, five more than two per group — at most five same-key pairs can be hidden that way, so at least one of the six is a different-name pair; how the six divide is unknown. How-to v2 already called the 69 "same-name-same-InChIKey duplicate groups". | App. C4, E6; A3 record (its appendix C18); how-to v2 |
| 5 | **The LCC-aware order is in the checking script only.** D24, the resolved open rule 1 and A6-3 present "`lcc_member` > most edges > `is_approved` > lowest id" as the rule. The map is built by `a6_collapse_rules.py` with most edges, `is_approved`, lowest ID — no LCC term — and that script was never edited. On this data the two orders coincide. After the fourth script has run, rule 1 in `a6_decisions.json` carries both texts: `rule` (without the LCC term) and `ratification.lcc_aware_rule`. The check covers the 19 Launched-touching groups only. | Script text, turns 1, 11; App. A1, A4 |
| 6 | **No script in this chat writes a key called `collapse_rule_status`.** The fourth script sets `rule_1_drug_inchikey_collapse.status` to `RATIFIED` in `a6_decisions.json`. `collapse_rule_status` was introduced at turn 3 as the field of *A4's* manifest that reads `PROVISIONAL_pending_A6`; nothing here touches that file. The status document (D24, the facts block, the inventory) attributes `collapse_rule_status: RATIFIED` to `a6_decisions.json`. | Script text; turns 3, 9, 13, 17 |
| 7 | **The first script's check is unchanged, and it rewrites the decisions file.** The tighter guard proposed at turns 5 and 9 was never applied, so a re-run prints "ratified against A4 on 19/49 Launched groups: OK" again and writes status `RATIFIED_from_A4` — also when A4's file is absent. Because the script writes `a6_decisions.json` whole, running it again removes the frozen reach added by the second script and the `ratification` block added by the fourth. The order of the scripts matters. | Script text |
| 8 | **The fourth script can report RATIFIED on less than every group.** A Launched-touching key with no row in the whitelist is counted neither as agreeing nor as drift, and the closing line prints the number of groups, not the number that agree. It did not arise (19/19). The failure log's "partial coverage now FATALs" (A6-2) is true of a key missing from the *map*, not of a key missing from the whitelist. | Script text; App. C4 |
| 9 | **The last-resort branch could not have worked as written.** It runs `a4_candidate_universe.py --collapse-map …`. By the A4 conversation record that script takes no command-line options and applies its own rule. The reply did flag this as something "to confirm on your side". The branch never ran. | Turn 11; A4 record §5.1 |
| 10 | **This run shows the DrugBank mapping is one-to-one in both directions.** The emit script stops if an ID sits on two nodes, and it stops if joining nodes to their (node, ID) pairs yields more rows than nodes — which a node with two IDs would cause. Both passed. So 6,590 nodes carry exactly one DrugBank ID each. This answers a point the A5 record left open (its §8.5 #9). | Script text; App. C2, C3 |
| 11 | **What the gates can and cannot show.** G7 and G8 compare with 717 and 1,905 typed into the script, under a header that says "never a number from prose". G8 counts A5's own `repodb_resolved.parquet` again; it does not re-derive the reach from `drug_xwalk` ("established independently", turn 9). G4 cannot fail given how the column is built. G5 and G6 check that keys are unique, not that the chosen node belongs to the group or follows the rule. No gate looks at 6,590 or 3,395, though turn 7 tags both "[U] until `a6_verify.py` confirms". No gate looks at ratification, and the closing line still says "A6 complete". | Script text; App. C3, E3, E4 |
| 12 | **Three loose ends on the Broad side.** (a) 3,395 counts drug *nodes* with a Broad name, not Broad compounds; the status document's "⊇ the 2,548 keyed-Launched" sets it beside a count of compounds. (b) Where several compounds share a key, one name is kept, and the script does not fix which. (c) The salt rule (D26) is text: the emit script uses the `inchikeys` list only for compounds whose single key is empty, and nothing in A6 tests what A4's fallback does. | Script text; App. A4 |
| 13 | **Three spellings of the DrugBank shape.** The emit script matches `^DB\d+$` (any number of digits); A5's script matched `^DB\d{5}$`; the documents write `DB#####`. The 1,905 for repoDB's drugs was counted with A5's pattern (A6 reads it from A5's file); the graph-wide 6,590 was only ever counted with the looser one. | Script text; A5 record §5.1 |
| 14 | **The warning comes from `explode`, again.** Both warnings are printed against `.explode(...)` lines; neither line contains `json_path_match`. The reply ties them to the status document's note on `str.json_path_match` and to A4-5, and says "you can't pin it here" and "Don't "fix" it by adding the kwarg." The A4 conversation record (its §8.5 #1) found by test that `explode` raises this warning under Polars 1.42.1 and that `empty_as_null=True` on the `explode` call removes it. By the same test the emit run must have raised it twice as well; its paste does not show it. | App. C4, E6; A4 record |
| 15 | **"~11" nodes that are not diseases.** The four prefixes named (PATO, MP, OBI, OGMS) add up to 9 in the status document's own prefix table (OBI 4, MP 2, PATO 2, OGMS 1). Nothing in the chat counted them. | Turns 7, 17; status doc §4 |
| 16 | **The status-document edits replaced some earlier wording.** The reply speaks of "preserving every superseded row with a pointer rather than deleting it". E23's original text (whitespace, cross-references, "the two probes disagree") was replaced by a shorter one; open rules 1–3 and two open items were overwritten with their resolutions. One line was left unedited: the "A4 → A6/A7" block still says "The A4 collapse rule is PROVISIONAL." And "1,905 / 2,381 … reproduced exactly by G8": G8 printed 1,905; the 2,381 was not printed in this chat. | Turn 17 (old and new text of each edit); the unedited block as the project's later version of the document has it |
| 17 | **The A6 how-to no longer describes what ran.** Written at turn 1 and not touched again, it has 69 groups, "the 34 Launched-touching groups", ratification by agreement with A4's flags, three scripts in the run order and no mention of `a6_ratify_drug_collapse.py`. | Turns 1–17 |
| 18 | **Unused names in the scripts.** `A6_KEYS` (emit), `CANON_NODES` (verify) and `A4_COLL` (ratify) are defined and never read; the first script has a loop that does nothing and a helper parameter that is ignored. The how-to lists `a6_keys.json` among the inputs; no script opens it. | Script text |
| 19 | **That each of the 21 CUIs sits on exactly two nodes, one EFO and one MONDO, rests on earlier documents.** The run printed 21; `n_nodes` and the prefixes of the chosen and dropped nodes were never shown. See §12.3 R9 for a later figure of 22. | App. C1, E1 |
| 20 | **Column names differ again.** The crosswalk and A5's file have `okg_dis_id`, the map has `chosen_okg_dis_id`, and the holdout key is written (`okg_drug_id`, `okg_disease_id`). | Script text; turn 17 |

### 8.6 Errata and log numbering

Raised in this chat, with the numbers the status document keeps: decisions **D23–D28**; errata
**E24** (69 against 75) and **E25** (34, 49, 19), both OPEN; **E23** marked resolved;
failure-log entries **A6-1 … A6-3**. The known-issues document was not updated in this chat.

---

## 9. Open and deferred items at the end of the chat

| # | item | state at end of chat | later status |
|---|---|---|---|
| 1 | E24 — the six groups between 69 and 75 | OPEN; explained by elimination (§8.5 #4) | Still OPEN at the end of A8. |
| 2 | E25 — what A4's 49 flagged rows are; re-audit of `a4_inchikey_collisions.parquet` | OPEN; "suspected multiple `chosen` rows per group" | Still OPEN; D18 and the A4 facts table still say 34. See §8.5 #2. |
| 3 | The two inspection snippets of turn 5 | Not reported as run | — |
| 4 | The tighter guard in `a6_collapse_rules.py`; a tenth gate in `a6_verify.py` | Proposed at turns 5 and 9; not built | — |
| 5 | A one-line note on A4's count in `a6_decisions.json` | Proposed at turn 13; became an open item in the status document | Unchanged. |
| 6 | About 11 non-disease nodes in `disease_xwalk` | "recorded, not applied" | Unchanged. |
| 7 | Which two CUIs made 719, and by what route | Not looked at; E23 marked resolved | Unchanged (§8.5 #1). |
| 8 | A4's manifest still says `PROVISIONAL_pending_A6` **[I]** | Not touched (§8.5 #6) | The status doc's inventory still lists it so. |
| 9 | The A6 how-to | Not brought into line (§8.5 #17) | Listed in the status doc's document inventory; not among the project docs. |
| 10 | How-to v2's A6 section | Offered at turn 17; not done | Heading still "🟡 keys frozen, tables outstanding"; still 719 and 69. |
| 11 | The `explode` warning | Left; "leave alone until a Polars bump" | Unchanged. See §8.5 #14. |
| 12 | Degrees from Neo4j instead of the edge scan | Offered at turn 1 "if it's slow on the box" | — |
| 13 | The LCC term in the map-building script | Not added; "the fix is upstream in `a6_collapse_rules.py`" was conditional on a defect that did not occur | — |
| 14 | Commit and push | Not shown **[U]** | — |
