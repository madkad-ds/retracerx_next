# ReTraceRx — Conversation record: A8x (the status document extended with A8's results) — Part 3 of 3: evidence

Word-for-word material for the A8x conversation record
(`RETRACERX_CHATDOC_A8x_Status_Extension_1_RECORD.md` and
`RETRACERX_CHATDOC_A8x_Status_Extension_2_DECISIONS_RERUN.md`). Nothing here is new analysis, and
everything is reproduced as the chat left it.

| appendix | contents |
|---|---|
| **A** | Decision content of the text the chat appended to the status document ("Part II"): its opening block; the status-board block; decisions D-A8-1 to D-A8-3 and D35 as resolved; two passages written for the extend-only form; the five A8 open items as closed and the contract for Phase D; errata E28–E30 and corrections C-1 to C-6 |
| **C** | Terminal output pasted by the user — none in this chat |
| **D** | The four commands the reply ran in its own environment |
| **E** | Texts that exist only as chat messages |

(There is no Appendix B.) The chat wrote no script. The one document it produced is mapped in §5.2
of Part 1.

---

## Appendix A — Decision content of the appended part

The chat appended one block of 237 lines to a copy of the status document, with the command in D2.
All of it is visible in the transcript. It is reproduced here in the order it has in the file, in
six pieces, with its own markup. Line numbers of the output file assume a body of 781 lines
(Part 2, §8.5 #2).

| piece | lines of the appended text | lines of the output file |
|---|---|---|
| A1 | 2–33 | 784–815 |
| A2 | 37–62 | 819–844 |
| A3 | 66–76 | 848–858 |
| A4 | 109–113 and 119–122 | 891–895 and 901–904 |
| A5 | 143–166 | 925–948 |
| A6 | 191–237 | 973–1019 |

**Not reprinted:** lines 80–107 (the heading of the §4 block, two tables of measured facts and a
paragraph), 117 and 124–139 (the heading of the §5 block and its inventory tables), 170–179 (the
heading of the §8 block, the failure-log rows A8-2 and A8-3 and their closing paragraph) and
183–187 (the heading of the §10 block and the changelog row). They are mapped and summarised in
Parts 1 and 2 (§5.2, §6.2, §6.3, §8.1). Later status: apart from the four headings they stand word
for word in the project doc `RETRACERX_PHASE_A_STATUS_COMPLETED.md`. Also left out are the empty
lines and dividers between the blocks.

Everything about step A8 in these pieces is carried from the A8 document; none of it was measured
or decided in this chat. Inside the pieces, [V], [I] and [U] have the project's meaning, and
"above" means the A7 body that precedes the appended part.

### A1 — The opening block (turn 1)

These lines exist only in this chat's output.

```text
---
---

# Part II — A8 Completion Update (appended extension)

**Read this after §1–§10 above.** The A7 body above is preserved unchanged; this part **extends**
it rather than editing it in place. The blocks below are keyed to the same sections (§1, §3, §4,
§5, §7, §8, §10, §6/§C) and follow the doc's convention — a superseded row is marked `SUPERSEDED`
with a pointer, never deleted. Where a §1/DoD row here supersedes one above, **this appended part
wins** (it is later). Section **§C** at the end collects the errors and inconsistencies in earlier
points that A8 surfaced, as separate call-outs.

> **Last updated (this part):** end of **A8** — KGE triples emitted + DIS-reachability resolved.
> **Stages complete:** A0 · A1 · A2 · A3 · A4 · A5 · A6 · A7 · A3 Step 5 · **A8**.
> **Next:** **Phase A COMPLETE — proceed to Phase D (KGE baseline) / agent eval.**

Measured this stage (all **[V]** unless tagged):

| quantity | value |
|---|---|
| KGE triples emitted (`kge_triples.tsv`) | **21,728,106** = 21,733,867 filtered − 5,761 self-loops |
| filtered-edge / join-proof count | 21,733,867 (GATE A) |
| distinct composite relations in the file | **50** (GATE B; == A3 Step 5 surviving types) |
| self-loops dropped | **5,761** (A2 kept them in the graph; dropped from KGE only) |
| `a8_verify.py` gates | **G1–G5 PASS** |
| DIS-unreachable drugs, graph-wide (GDS WCC) | **6,801** |
| edgeless (degree-0) drugs, filtered graph | **4,333** (reconciles E27) |
| has-edges-but-no-DIS-path | **2,468** = 6,801 − 4,333 |
| whitelist drugs unreachable | **135 / 1,700** → clean whitelist **1,565** |
| holdout-positive drugs unreachable — disease_cold | **23 / 466** |
| holdout-positive drugs unreachable — drug_cold | **16 / 318** |
| holdout-positive drugs unreachable — random | **20 / 480** |
```

Later status (not from this chat): the project's end-of-A8 status document has no "Part II". It
carries the three header values in its header table and the figures in its §4 (Part 2, §12.3 R1).

### A2 — The §1 block: the status board, superseded from below (turn 1)

```text
## §1 — Status board (A8 additions)

**Supersedes the A8 row and DoD in §1 above.** The A8 row above (`⬜ NEXT`) is now `SUPERSEDED →`
the row below.

| stage | state | deliverable | gate |
|---|---|---|---|
| **A8** KGE triples | ✅ **complete** | `kge_triples.tsv` (**21,728,106**), `a8_decisions.json`, `a8_manifest.json`; `a8_unreachable_drugs.parquet` (**6,801**), `candidate_whitelist_reachable.csv` (**1,565**), `a8_reachability.json` | `a8_verify.py` **5/5** + `a8_reachability.py` guards (unreachable ⊇ edgeless; strictly larger) |

Header block (supersedes the §1 header values above):
- **Stages complete** → `A0 · A1 · A2 · A3 · A4 · A5 · A6 · A7 · A3 Step 5 · A8`
- **Next** → **Phase A COMPLETE — proceed to Phase D (KGE baseline) / agent eval.**

DoD table — last two rows (supersede the "KGE triples emitted ⬜ A8" row above; adds a new row):

| item | state |
|---|---|
| KGE triples emitted | ✅ **A8** — `kge_triples.tsv` = **21,728,106** (single-orientation, self-loops dropped); verified 5/5 |
| *(new)* Candidate whitelist scoreability | ✅ **A8/D35** — unreachable drugs measured (135/1,700) and dropped → `candidate_whitelist_reachable.csv` (1,565) |

**Phase A Definition of Done: all ✅.**

> ⚠️ **Reconcile the A8 deliverable count.** The pre-A8 board listed A8 as `kge_triples.tsv
> (~21,733,867)`. **21,733,867 is the filtered-edge / join-proof count, not the emitted triple
> count.** The delivered file is **21,728,106**, because D-A8-3 drops the 5,761 self-loops. Both are
> correct at their scope; see §C-1.
```

Later status (not from this chat): in the project doc the A8 row and the two DoD rows replace the
old ones in place; the three superseding passages of this block are not there.

### A3 — The §3 block: decisions D-A8-1 to D-A8-3, and D35 as resolved (turn 1)

```text
## §3 — Frozen decisions register (append)

| # | stage | decision | warrant | file |
|---|---|---|---|---|
| **D-A8-1** | A8 | **KGE relation = composite `label__relation`** (e.g. `PWY_GEN__INTERACTS_WITH`), not bare `relation` | Same unit-of-meaning logic as the composite Neo4j TYPE (D13). Bare `relation` merges `INTERACTS_WITH` across `PWY-GEN` (46,977) and `GEN-GEN` (327,924) into one KGE relation. Ratified by GATE B = **50** == A3 Step 5 surviving composite types (bare would be ~33). | `a8_decisions.json` |
| **D-A8-2** | A8 | **Undirected orientation = single** on disk; symmetry handled at training via PyKEEN `create_inverse_triples=True` | 13 undirected labels (E1); `DRG-DIS` already gone. Emitting both orientations at file level double-counts only the undirected labels in loss/metrics. Single-orientation keeps the count clean and gate-able at 21,733,867; the 13 labels + post-filter counts are recorded so the Phase-D config references a frozen fact. | `a8_decisions.json` |
| **D-A8-3** | A8 | **Self-loops = drop from the KGE triples** (kept in the graph & `canon_edges`) | 5,761 self-loops, none in the removed set. A `(h,r,h)` triple is an uninformative free hit that inflates MRR/Hits\@k. Emitted count recorded on **both** sides (21,733,867 → 21,728,106). **Does not reverse A2's keep-in-graph choice** — different artifact. | `a8_decisions.json` |
| **D35** | A8 (**RESOLVED** — was "pending measure" in §3 above) | **Drop DIS-unreachable drugs from the candidate whitelist for eval; KEEP unreachable holdout positives and report as a coverage ceiling** | Measured via GDS WCC: 135/1,700 whitelist unreachable (guaranteed non-answers — leaving them in depresses recall by inflating the denominator); 23/16/20 holdout positives unreachable per split are *unavoidable misses*, a data property, not model failures (removing them would inflate recall the other way). | `a8_reachability.json`, `candidate_whitelist_reachable.csv`, `a8_unreachable_drugs.parquet` |

> **Note on D35.** The §3 D35 row above is marked "A8 (pending measure)". It is now **RESOLVED**;
> treat this appended row as its closure.
```

Later status (not from this chat): the four rows stand in the project doc, the D35 row without the
words "in §3 above" and without the note. On the change in D35's wording against the row the A7
chat wrote, see Part 2, §8.5 #8.

### A4 — Two passages written for the extend-only form, from the §4 and §5 blocks (turn 1)

The note that closes the §4 block, after the fact tables:

```text
> **Cross-reference to §4 above.** The A3 Step 5 rows "whitelist drugs edgeless in filtered
> **86/1,700**" and "holdout-positive drugs edgeless (disease-cold) **13/466**" were correctly
> flagged there as a *floor*. A8 now measures the true unscoreable figures — **135/1,700** and
> **23/466** — via WCC. The 86/13 rows stand as the degree-0 floor; the 135/23 are the operative
> counts for eval (see E29).
```

The Scripts paragraph of the §5 block:

```text
### Scripts
`a8_emit_kge.py` · `a8_verify.py` · `a8_reachability.py`
*(supersedes the §5 note above that `a8_reachability.py` shipped as an "excerpt" — see §C-4; the
complete script is now authored.)*
```

Later status (not from this chat): the note is not in the project doc. The Scripts paragraph is,
with "the STATUS §5 note" for "the §5 note above". On what that note may be, see Part 2, §8.5 #7.

### A5 — The §7 block: the five A8 open items closed, and the contract for Phase D (turn 1)

```text
## §7 — Open items & contracts (close all A8 items)

**A8 open items (from §7 above) — ✅ ALL RESOLVED (A8):**
1. ✅ **undirected orientation** → D-A8-2 (single on disk; inverses in PyKEEN, Phase D).
2. ✅ **self-loops** → D-A8-3 (dropped from KGE; kept in graph).
3. ✅ **DIS-reachability + whitelist exclusion (D35)** → GDS WCC: 6,801 graph-wide, **135** whitelist,
   **23/16/20** holdout per split. `a8_reachability.py` guards passed. **A8-1 (bounded-path blow-up)
   avoided** — WCC ran in seconds.
4. ✅ **split-specific unscoreable** → measured per split (23 / 16 / 20).
5. ✅ **whitelist hygiene** → **DROP** declared; `candidate_whitelist_reachable.csv` (1,565) is the
   eval whitelist. **Holdout positives NOT dropped** — kept and reported as ceiling.

**New forward contract → Phase D:**
- **Use `candidate_whitelist_reachable.csv` (1,565), not the 1,700 whitelist,** for the eval
  denominator. The 135 dropped are guaranteed non-answers (D35).
- **Emit inverse triples in the `TriplesFactory` (`create_inverse_triples=True`)**, not by
  duplicating rows on disk (D-A8-2). The 13 undirected labels + counts are in `a8_decisions.json`.
- **KGE triples carry no provenance by design.** `sources_direct/indirect` live in `canon_edges`;
  join back there, never reconstruct from the TSV. And `sources_indirect` is **0% on `ANA-GEN`
  (8.8M) and `DRG-DRG` (1.3M)** — any indirect-provenance weighting silently treats the two largest
  mechanism families as unsourced.
- **Circularity caveat stands (A5):** only **~217 / 3,969 (5.5%)** evaluable positives are
  graph-independent; 94.5% are `DRG-DIS/INDICATION` edges the graph knew via the same DrugCentral
  source. Do not report raw recovery as independent validation.
```

Later status (not from this chat): the block stands in the project doc, without the words "(from §7
above)". The Phase B and Phase D status documents take up the first, second and fourth points of
the contract (Part 2, §7.3).

### A6 — The §6 / §C block: errata E28–E30 and corrections C-1 to C-6 (turn 1)

```text
## §6 / §C — Errata, and errors & inconsistencies in earlier points (raised as separate points)

### New errata (append to §6 above)

| # | stage | status | finding |
|---|---|---|---|
| **E28** | A8 | **OPEN** | **The how-to v2 §A8 snippet emits BARE `relation`, which conflates distinct edge types.** `relation` alone merges `INTERACTS_WITH` across `PWY-GEN` (46,977) and `GEN-GEN` (327,924) into one KGE relation — the same collapse D13 rejected for the Neo4j TYPE. Correct emission is composite `label__relation` (D-A8-1), ratified by GATE B = **50** (== A3 Step 5 surviving types); bare would give ~33. Same *prose/convenience-code treated as measurement* family. |
| **E29** | A8 | **OPEN** | **"Edgeless" understates unscoreable by ~57%.** The pre-flight floor was 86 whitelist / 13 disease-cold holdout (degree-0). WCC measures **135** whitelist / **23** disease-cold holdout **unreachable**, because **2,468** drugs graph-wide have edges but no path to any DIS. STATUS §4's "[V→A8/writeup] Edgeless is a floor" correctly anticipated this; A8 measures the exact figures. **The eval whitelist is 1,565, not 1,700**, and the operative unscoreable-in-whitelist count is **135**, not 86. |
| **E30** | A8 | **OPEN** | **The Neo4j / GDS store has 190,532 nodes, not 190,531.** The extra node is the `(:_Meta {singleton:true})` A3 variant marker (D15). Census/`canon_nodes` = 190,531 (canonical); the GDS `'*'` projection includes the marker → 190,532. Both correct at their scope. The marker carries no `DRG` label, so it never enters the unreachable-drug result. Flag so a future reader doesn't read 190,532 as drift. |

### §C — Corrections to earlier points (the separate call-outs)

**C-1 — A8 deliverable count was mislabelled on the status board.** The pre-A8 board listed
`kge_triples.tsv (~21,733,867)`. That figure is the **filtered-edge / anti-join count**, reproduced
exactly by GATE A. The **emitted triple count is 21,728,106** — the self-loop drop (D-A8-3) removes
5,761. Every prior "expect 21,733,867" reference for A8 (§7/§9 above, how-to v2 §A8) should read:
*21,733,867 is the join proof; 21,728,106 is the deliverable.* Not a data error — a scope conflation,
now reconciled (§1, §4 above). *(Same family as A7-1: a count measured before a transform must not
label the quantity after it.)*

**C-2 — the how-to v2 A8 code would have shipped bare relations (E28).** Left unamended, Phase D
would have trained on ~33 conflated relations instead of 50, silently merging pathway→gene and
gene→gene interactions. Corrected to composite at A8 and verified by GATE B/G5. Flagging because the
how-to v2 is otherwise the authoritative "how"; its A8 code block is the one place it is wrong.

**C-3 — the inference-exclusion chain does not yet reach the 135.** A7's D33 excludes the **982**
LCC-outsiders; E27 flagged that it does **not** cover the **4,333** newly-edgeless; A8 now sharpens
this a third step: the operative "guaranteed non-answer" set in the *whitelist* is the **135
unreachable**, of which 86 are edgeless and 49 have edges but no DIS path. **Phase D must exclude the
135 (use `candidate_whitelist_reachable.csv`), not the 86 and not the 982.** Four related integers
— 982 / 984 / 4,333 / 135 — four distinct scopes; do not substitute one for another (cf. E16/E22/E27).

**C-4 — `a8_reachability.py` was published as an excerpt (A8-3).** The A8 how-to's inline script was
labelled `(excerpt)` and elided the WCC Cypher, imports, per-split loop and parquet freeze; it was at
risk of being run as-is. The complete script is now authored and its guards executed (unreachable ⊇
edgeless; strictly larger). No measurement depended on the excerpt.

**C-5 — GDS `gds.graph.drop` emits a benign deprecation, not an error.** GDS 2.13.11 warns that the
`schema` return field of `gds.graph.drop()` is deprecated (`01N03`). The drop still executes and heap
is released. Recorded so it is not mistaken for a failure; no code change required. If silenced later,
switch to the newer projection-management call, but it is cosmetic.

**C-6 — "982 edgeless drugs" lineage, for the record.** The original how-to's "982 edgeless drugs"
was corrected to "982 LCC-outsiders with degree 1–63" at E16. A8 closes the loop: the *actual*
degree-0 population in the **filtered** graph is **4,333** (E27), and the *unscoreable* population
(no DIS path) is **6,801**. The word "edgeless" has now meant three different things across the
project — always attach the scope (LCC / filtered-degree-0 / no-DIS-path).
```

Later status (not from this chat): E28–E30 are unchanged and still OPEN in the project doc. The six
corrections stand there after the changelog, with "STATUS §7/§9" for "§7/§9 above" and "(§1, §4)"
for "(§1, §4 above)". The Phase D status document cites C-3 and C-6 by number (Part 2, §12.3 R10).

---

## Appendix C — Terminal output pasted by the user

None. The user sent one message, of text only.

---

## Appendix D — One-off commands

The four shell commands the reply ran in its sandbox, in order. None was run on the project's
machine, and none is for the user to run. Their output is not in the transcript.

### D1 — Copy the A7 document as the base (call c8)

```bash
cd /home/claude && cp "/mnt/user-data/uploads/RETRACERX_PHASE_A_STATUS_3__updated_to_A7.md" ./RETRACERX_PHASE_A_STATUS_updated_to_A8_full.md && wc -l ./RETRACERX_PHASE_A_STATUS_updated_to_A8_full.md && tail -3 ./RETRACERX_PHASE_A_STATUS_updated_to_A8_full.md
```

### D2 — Append Part II (call c9)

The 237 lines between the two `EOF` markers are replaced here by a marker in square brackets; they
are the text mapped in §5.2 of Part 1.

```bash
cd /home/claude && printf '\n' >> ./RETRACERX_PHASE_A_STATUS_updated_to_A8_full.md && cat >> ./RETRACERX_PHASE_A_STATUS_updated_to_A8_full.md << 'EOF'
[… the 237 lines of the appended text …]
EOF
echo "APPEND DONE" && wc -l ./RETRACERX_PHASE_A_STATUS_updated_to_A8_full.md
```

### D3 — Check the boundary and the presence of the A8 content (call c10)

```bash
cd /home/claude && echo "=== BOUNDARY (A7 end → A8 extension start) ===" && sed -n '778,800p' ./RETRACERX_PHASE_A_STATUS_updated_to_A8_full.md && echo "" && echo "=== KEY FIGURE CHECKS ===" && grep -c "21,728,106" ./RETRACERX_PHASE_A_STATUS_updated_to_A8_full.md && echo "occurrences of emitted-triple count ^" && grep -n "E28\|E29\|E30\|D-A8-1\|D-A8-2\|D-A8-3\|A8-2\|A8-3\|C-6" ./RETRACERX_PHASE_A_STATUS_updated_to_A8_full.md | head -40
```

### D4 — Compare the body with the upload (call c11)

```bash
cd /home/claude && head -781 ./RETRACERX_PHASE_A_STATUS_updated_to_A8_full.md > /tmp/a7_from_output.md && diff -q /tmp/a7_from_output.md "/mnt/user-data/uploads/RETRACERX_PHASE_A_STATUS_3__updated_to_A7.md" && echo "IDENTICAL: A7 body preserved verbatim (lines 1-781)" || echo "DIFFERS — investigate"
```

---

## Appendix E — Texts that exist only as chat messages

Reproduced with their own markup. Both are parts of the assistant's one reply.

### E1 — The reply's statement of the task (turn 1, after the last view)

```text
I've now read both documents in full. Let me confirm my understanding of the task before building the output.

The A7 status document is a 782-line living record ending at "A8 is NEXT." The A8 document is a set of section-keyed completion edits. Your instruction is to **extend** the A7 doc with the A8 content and **not modify it in place** — so I'll preserve the entire A7 body verbatim and append the A8 completion record as a clearly-marked extension, using the A8 document's section-keyed structure as the guideline for what to add (rather than surgically rewriting the A7 sections).

Let me start by copying the A7 document verbatim to guarantee the base is untouched.
```

The reply does not wait for an answer; the copy command (D1) follows directly.

### E2 — The closing report (turn 1, after the file was delivered)

```text
Done. The full extended document is ready.

**What I did**

- **Preserved the A7 document verbatim** (lines 1–781, confirmed byte-identical to the source via `diff`). Its top header, status board, all decisions, facts, errata, and changelog rows are untouched — nothing was modified in place.
- **Appended the A8 record as a self-contained "Part II — A8 Completion Update"** extension, separated by a divider. Rather than surgically rewriting the A7 sections, I kept the A8 document's section-keyed structure (§1, §3, §4, §5, §7, §8, §10, §6/§C) as *guidelines* for organizing the appended content, so a reader can see exactly which section each addition belongs to.

**How the extend-only approach handles supersession**

The A8 document's own instructions assume in-place editing (e.g. "replace the A8 row," "flip the DoD"). Since you asked me not to modify in place, I preserved the original rows and instead marked the superseded ones inside the appended part — for example, the extension states that the `A8 ⬜ NEXT` row and the `KGE triples ⬜` DoD line above are now `SUPERSEDED →` the completion rows below, and notes "where a §1/DoD row here supersedes one above, this appended part wins (it is later)." This keeps the document's "never delete a superseded belief" convention intact while remaining purely additive.

**A8 content captured in the extension**
- The measured-this-stage summary (21,728,106 emitted triples = 21,733,867 filtered − 5,761 self-loops; 50 composite relations; WCC reachability figures).
- Decisions D-A8-1/2/3 and D35 resolution.
- New fact tables (KGE triples; DIS-reachability; per-split distinct-drug denominators).
- Artifacts, script additions, the Phase-D forward contract, failure-log rows A8-2/A8-3, the changelog row, errata E28–E30, and corrections C-1 through C-6.

One note for your awareness (carried faithfully from the A8 source, not introduced by me): the deliverable count reconciliation — **21,733,867 is the join-proof/filtered-edge count; 21,728,106 is the emitted-triple deliverable** — is flagged in §1, §4, and §C-1 of the extension so the two scopes aren't conflated downstream.
```

The chat ends here; the user sent no further message.
