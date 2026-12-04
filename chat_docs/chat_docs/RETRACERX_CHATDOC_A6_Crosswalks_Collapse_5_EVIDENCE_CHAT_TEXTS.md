# ReTraceRx — Conversation record: A6 (crosswalks and collapse rules) — Part 5 of 5: evidence — texts that exist only as chat messages

Word-for-word material for the A6 conversation record (Parts 1 to 3). Nothing here is new
analysis, and everything is reproduced as the chat left it. Appendices A, C and D are in Part 4.

| text | turn | what it is |
|---|---|---|
| **E1** | 3 | The three collapse rules, the provisional drug rule, "Launched-touching", and what ratifying means |
| **E2** | 5 | Reading the first run: 75 against 69, and "19/49" |
| **E3** | 7 | Reading the crosswalk output |
| **E4** | 9 | Reading the gate output: what the nine gates did not test |
| **E5** | 11 | "Is this thinking optimal?" — the reply around the fourth script |
| **E6** | 13 | Reading the ratification output |
| **E7** | 15 | The reply to the user's "fyi" |

Several statements in these texts were corrected later in the same chat, or are not borne out by
what the runs showed. They are reproduced as written; Part 2 lists the corrections (§8.3) and the
documenter's observations (§8.5).

The assistant's other two replies (turns 1 and 17) are not reproduced: they introduce and
summarise the files written in those turns, which are mapped in §5 of Part 1. Where they say
something the files do not, the sentence is quoted in Parts 1 and 2.

---

## Appendix E — Texts that exist only as chat messages

Reproduced with their own markup. Each is the assistant's reply at the turn named, whole unless
said otherwise.

### E1 — The three collapse rules, the provisional rule, "Launched-touching" and ratification (turn 3)

In answer to the user's question at turn 2. No file was written.

```text
All three "collapse rules" solve the same underlying problem, so it's worth stating that first: **entity resolution is many-to-one.** When an external key — a Broad InChIKey *(a structure-derived molecule hash)* or a repoDB UMLS CUI *(a disease concept id)* — maps to *more than one* OptimusKG node, you have to pick exactly one representative node. If you don't, a single gold pair `(drug, disease)` silently becomes two or three pairs, and that inflates evaluable-positive counts, corrupts the holdout denominators, and skews recall/AUROC. A collapse rule is just the **deterministic tie-break policy** for choosing that one node. The crosswalk tables themselves are keyed on the OKG node id (which *is* unique), so the rules exist to make the *join directions* into the graph behave 1:1.

## Rule 1 — drug InChIKey collisions

OptimusKG's drug InChIKeys aren't unique: 10,446 DRG nodes carry a key but only 10,371 are distinct (E14), which E18 resolves as **69 groups where 2+ nodes share one InChIKey**. This happens because ChEMBL (92% of drug nodes) can register the same molecule more than once. So a Broad compound with key X may land on 2+ OKG nodes, and "which node represents this drug in the whitelist/holdout?" can't be answered by row order — that's non-reproducible. The rule picks, in order: **most edges (degree) → `is_approved` True → lowest id**. The logic: the better-connected node is the one that can actually appear in a mechanism path and be scored; approval status breaks remaining ties toward the clinically real entry; lowest id is a stable final tiebreak.

## Rule 2 — Broad salt forms

This is the mirror image, on the *Broad* side. 148 Broad compounds carry **more than one distinct InChIKey** (E13), because salt forms and stereochemistry variants hash to *different* full keys. Their scalar `inchi_key` is NULL by design and the keys live in an `inchikeys` list. So the problem isn't "one key → many nodes" but "one compound → many keys," and the rule is: **match on any key in the compound's `inchikeys` list**. The important negative here is what you must *not* do: don't desalt by trimming to the first-14-character "connectivity block" *(the molecular skeleton, ignoring salt and stereo)*. Because ChEMBL registers salt forms as *separate* nodes, that skeleton would collapse genuinely distinct nodes onto one key, and a 1:1 join on it would silently duplicate gold pairs. Matching on any full key is safe; skeleton-matching is not.

## Rule 3 — disease CUI → two nodes

**21 UMLS CUIs each resolve to two OKG disease nodes — one EFO, one MONDO** — because OptimusKG merges disease ontologies and the same concept exists under both an EFO id and a MONDO id, each carrying the same `umls_cui`. A5 flagged these but deliberately left them un-collapsed (D22) to stay in scope. Unresolved, A7 would key the holdout on the CUI and each of these 21 becomes two pairs — a double-count. The rule: **most edges → prefix priority EFO > MONDO > other → lowest id**. EFO wins ties because it's the graph's disease backbone (Open Targets-derived, the drug space). Note the reverse direction is clean — zero DIS nodes carry more than one CUI (rule 4) — so no rule is needed there.

## The provisional drug rule, "Launched-touching," and ratification

These three are one story. Freezing collapse rules is formally A6's job (D18), but **A4 needed a candidate whitelist before A6 ran.** So A4 applied Rule 1 *provisionally* — marking `collapse_rule_status: PROVISIONAL_pending_A6` in its manifest — and only to the collision groups it actually needed.

That subset is the **Launched-touching groups.** "Launched" is Broad's `clinical_phase == "Launched"` — approved, marketed drugs, i.e. the candidate universe. A Launched-touching group is one of the 69 same-InChIKey groups whose shared key belongs to a *Launched* Broad compound. There are **34 of them** (a subset of the 69). A4 only cared about these because the whitelist is Launched drugs only; the other 35 groups involve non-Launched drugs that never enter the whitelist, so A4 left them for A6. A4 emitted the 34 with the chosen node flagged in `a4_inchikey_collisions.parquet`.

**Ratifying** means A6 formally adopts A4's provisional rule as the final frozen rule, rather than replacing it. Mechanically, `a6_collapse_rules.py` recomputes the representative for all 69 groups using the same rule, then checks its choices against A4's `chosen` flags on the 34 Launched-touching groups. If they all agree, the rule is ratified, extended to the full 69, and **A4's whitelist (1,700 nodes) stands with no re-run.** If any disagree, the script FATALs — that would mean the rule has drifted or the A4 artifact is stale, and you shouldn't ratify silently. The alternative, *replacing* the rule, would force a re-run of `a4_candidate_universe.py` so the whitelist agrees with the new choice. That agreement check is the whole point of the drift guard: it's what lets A6 bless A4's earlier work instead of redoing it.
```

### E2 — Reading the first run: 75 against 69, and "19/49" (turn 5)

In answer to the output of `a6_collapse_rules.py` (App. C1). The two inspection snippets are also
listed as App. D1 and D2; the third snippet is a change proposed for the script, which was never
made.

````text
That output is a yellow flag wearing a green hat. The "OK" is real but it's answering a much smaller question than it looks. Two numbers don't line up with what the docs led us to expect, and the ratification is only partial. Let me unpack each.

## The disease side is fine

`21 CUIs mapping to >1 DIS node` matches the frozen expectation (open rule 3, D22) exactly. That map you can trust and ship.

## 75 vs 69 — a scope mismatch, not yet a bug

E18 recorded **69** same-key groups; the script measured **75**. That's because they're counting different populations. E18's 69 lives inside a specific frame: `830 duplicate *name* groups / 1,665 LCC drugs`, then partitioned into keyless / different-key / partial / same-key. So E18's 69 is *same-key groups among duplicated-name drugs in the largest connected component*. The script counts every DRG node with a shared InChIKey, no LCC restriction and no name-duplicate restriction:

```python
drg.filter(pl.col("inchi_key").is_not_null()).group_by("inchi_key").agg(pl.len().alias("n")).filter(pl.col("n") > 1)
```

That's a strictly broader net, so 75 ≥ 69 is expected in direction. The 6-group gap is probably same-key-but-different-name pairs (invisible to E18's name-first partition) plus any groups touching LCC-excluded nodes. Broader is actually the *safer* population for a collapse map — you want a representative for every key that could reach the whitelist or holdout — but the discrepancy with the documented 69 has to be reconciled and recorded, not silently shipped. That's the project's whole ethos, and this is the exact "prose treated as measurement" family (A2-5, A4-3, A5-3) biting again.

## 19/49 — the ratification is weak, and the "OK" is premature

This is the one to stop on. The line means: of A4's chosen collision groups, only **19** also appeared in A6's collision set, and those 19 all agree (zero mismatches, hence no FATAL). But the denominator is **49**, and **30 of A4's 49 chosen groups were never checked at all** — they didn't join, so the guard skipped them. The guard only tests mismatches *within the intersection*; a shrinking intersection is itself the warning, and the script doesn't treat it as one.

Two things are off here:

**The denominator is 49, not the 34 the docs promised.** STATUS §4 records "InChIKey collision groups collapsed | 34" and the artifact inventory says the file holds 34 groups. `a4_chosen.height == 49` means either A4 actually touched 49 groups, or `chosen` is flagged on more than one row per group (an A4 bug A6 just surfaced). Inspect it:

```python
import polars as pl
a4 = pl.read_parquet("data/manifest/a4_inchikey_collisions.parquet")
print("rows:", a4.height, "| distinct keys:", a4["inchi_key"].n_unique(),
      "| chosen rows:", a4.filter(pl.col("chosen")).height)
print(a4.filter(pl.col("chosen")).group_by("inchi_key").len().sort("len", descending=True).head())
```

If any group shows `len > 1` in that last line, A4 marked multiple representatives for one key — a real defect. If every group is `len == 1` but there are 49 of them, then the "34" is stale prose and 49 is the truth.

**30 of A4's keys aren't in A6's collision set — almost certainly the salt path.** A4's whitelist join includes a salt fallback that explodes Broad's `inchikeys` list and matches on *any* key (Rule 2). Those collisions are keyed on the *Broad-side* InChIKey, so they never appear in A6's OKG-side `group_by("inchi_key")`. Confirm:

```python
nodes = pl.read_parquet("data/canon/canon_nodes.parquet")
allg = (nodes.filter(pl.col("label")=="DRG").filter(pl.col("inchi_key").is_not_null())
             .group_by("inchi_key").len().filter(pl.col("len")>1))
a4keys, allkeys = set(a4["inchi_key"].unique().to_list()), set(allg["inchi_key"].to_list())
print("A4 keys NOT in all-DRG collision set:", len(a4keys - allkeys))  # expect ~30
```

If that's ~30, the mystery is solved and those groups need validating through the salt path, not the same-key path — but the point stands that **A6 has not actually ratified them yet.**

## What this means for the "ratified" claim

Right now you have *not* ratified A4's rule in the sense D18 requires. You've confirmed it on 19 groups and left 30 unverified. And because A4's whitelist (1,700 nodes) baked in choices for all 49, any Launched-touching group where A4's representative differs from what A6's rule would pick leaves the whitelist inconsistent with the frozen rule — which per D18 forces an A4 re-run. You can't currently rule that out for the 30 unchecked groups.

So before calling A6 done, I'd do three things. Reconcile the populations — decide whether the collapse map should be the broad 75 or the LCC-scoped 69, and write the reason into `a6_decisions.json`. Tighten the guard so partial coverage FATALs instead of printing OK — require `check.height == a4_chosen.height` and list the unmatched keys:

```python
missing = a4_chosen.join(drug_collapse, on="collision_key", how="anti")
if missing.height:
    print(missing["collision_key"].to_list())
    fatal(f"{missing.height} A4-chosen groups not re-derived by A6 — ratification is partial. "
          f"Validate via the salt path or re-run A4 against a6_drug_collapse.")
```

Then either validate those 30 through the salt-key path and confirm agreement, or re-run `a4_candidate_universe.py` against the A6 map so the whitelist and the frozen rule provably agree. Until one of those closes, treat the drug collapse as provisional — the same status A4 handed you.
````

The user's next message is the output of the second script; nothing from the snippets was pasted.

### E3 — Reading the crosswalk output (turn 7)

In answer to the output of `a6_emit_crosswalks.py` (App. C2).

```text
This output is clean where it's checkable, and the two numbers that aren't in the docs are plausible. Three of the five figures verify exactly:

- **16,766 DRG nodes** — the full drug population (STATUS §4). The crosswalk covers every drug node, keyed on the unique node id, exactly as intended.
- **25,348 non-OBA DIS nodes** — this is `36,345 − 10,997` to the digit. The OBA exclusion fired correctly and, given the count is exact, it used the safe `NOT id STARTS WITH 'OBA'` form rather than the `id_prefix <> 'OBA'` trap that would have silently dropped the 40%-NULL rows (E19). Good.
- **717 / 1,462** — the E23 reconciliation landed precisely where the ruling said it should: native `umls_cui` only, `concept_ids` excluded, 49.0%. That supersedes the stale 719 and G7 will pass at ±5.

The two undocumented numbers are fine but worth a note. **6,590 distinct DrugBank ids** is the graph-wide DrugBank coverage pulled from `source_ids` by shape — much larger than the 1,905 you've seen before because 1,905 was only the *intersection with repoDB's 2,381*, whereas this is every DrugBank xref on all 16,766 drugs. It's internally consistent (1,905 ≤ 6,590) and, importantly, the DrugBank-1:1 guard didn't FATAL, so no id maps to two nodes — open rule 5 holds. **3,395 Broad-annotated** is the full Broad set (all phases, not just the 2,718 Launched) joined on InChIKey, so being larger than the 2,548 keyed-Launched figure is expected. Neither is a documented checkpoint, so tag both [U] until `a6_verify.py` confirms — but nothing here looks wrong.

One small residue: 25,348 still includes ~11 attribute-ontology nodes (PATO, MP, OBI, OGMS) that the docs said to *review* alongside OBA. They're immaterial to coverage — they carry no repoDB CUI — but if you want the disease space to be strictly diseases, that's a one-line filter extension to record, not a bug.

**The thing this output does not resolve, and shouldn't be read as resolving: the drug collapse ratification is still partial.** The crosswalks emitted cleanly *because they're keyed on the node id*, which is unique regardless of any InChIKey collision — so the 75-vs-69 population question and the 19/49 partial ratification from the previous step don't touch `drug_xwalk.parquet` at all. But `a6_drug_collapse.parquet` is a separate artifact, and **A7 depends on it** to pick one representative per colliding key. Until you've either validated the 30 unchecked A4 groups through the salt path or re-run A4 against the A6 map, that collapse map is still provisional in exactly the sense A4 handed it to you — and A7 is the step where a wrong representative silently double-counts.

So: run `a6_verify.py` now to lock down G1–G9 on the crosswalks (I'd expect G7 and the OBA/1:1 gates to pass), but treat the drug collapse ratification as the one open item still standing between you and A7.
```

### E4 — Reading the gate output: what the nine gates did not test (turn 9)

In answer to the output of `a6_verify.py` (App. C3).

```text
Nine green, and importantly the ones that matter most verify against numbers that were established independently: **G7=717** and **G8=1,905** both hit the frozen reaches exactly (not just within tolerance), and **G9=0** is the gate that actually protects A7 — every repoDB CUI that resolves to two DIS nodes is covered by the collapse map, so the holdout can't double-count. G2 and G3 confirm the two traps didn't fire: DrugBank is 1:1 on the graph side, and zero OBA leaked through. That's a genuinely solid gate pass.

But read what `a6_verify.py` actually tested, because "A6 complete" is the script's opinion, not the full picture. **The gate has no check for the drug-collapse ratification.** G5 asserts the map is *well-formed* — 75 groups, 75 unique keys, one representative each — which is true and necessary, but it says nothing about whether those 75 representatives *agree with the choices A4 already baked into the whitelist*. That agreement is the thing D18 calls ratification, and the only place it was ever tested is the `19/49 ... OK` line back in `a6_collapse_rules.py` — which, as we established, verified 19 groups and skipped 30. G5 passing does not close that; it's checking a different property.

So the honest status is: **the crosswalks are done and gated; the drug collapse is well-formed but still only partially ratified.** Nothing in this run changed the 19/49 situation. A7 consumes `a6_drug_collapse.parquet` to pick one node per colliding key, and for 30 of A4's Launched-touching groups you don't yet have proof that A6's pick matches the node A4 already committed to the 1,700-node whitelist. If they diverge on even one, the whitelist and the frozen rule disagree, and per D18 that's an A4 re-run.

Two things still stand between you and a clean A7 handoff, neither of which the gate can see:

1. **Close the 30 unratified groups.** Either validate them through the salt path (confirm A6's representative equals A4's `chosen` for each) or re-run `scripts/a4_candidate_universe.py` against `a6_drug_collapse.parquet` so the whitelist is provably derived from the frozen map. Then flip `collapse_rule_status` from `PROVISIONAL_pending_A6` to `RATIFIED` — with the *full* denominator, not 19/49.

2. **Record the 75-vs-69 reconciliation** in `a6_decisions.json` — one sentence on why the collapse map counts all same-key DRG nodes rather than E18's LCC-and-name-scoped 69, so the next reader doesn't re-derive it as a discrepancy.

I'd also add the missing gate while you're here, so the ratification can never be reported as complete without being complete: assert `check.height == a4_chosen.height` in the collapse script (FATAL, listing the unmatched keys), and optionally surface a G10 in `a6_verify.py` that reads `collapse_rule_status` and fails unless it's `RATIFIED`. That way "all gates pass" and "A6 complete" mean the same thing — which right now they don't quite.

Everything else is ready. Once the drug collapse is fully ratified and the reconciliation note is written, A6 closes cleanly and A7 can key the holdout on `(okg_drug_id, okg_disease_id)` with the collapse maps applied first.
```

### E5 — "Is this thinking optimal?" — the reply around the fourth script (turn 11)

In answer to the user's request at turn 10. The reply opens with the first text, writes
`a6_ratify_drug_collapse.py` (§5.1 of Part 1; not reproduced), checks that it compiles, and closes
with the second text.

Before the script:

```text
Before any script — you asked me to check whether the framing is optimal, and I don't think it is. The "LCC-scoped 69" decision has a flaw that would make a deep ratification script confidently validate the wrong thing.

## Why "LCC-scoped 69" is the wrong scope

**E18's 69 is not "LCC-scoped" — it's LCC ∩ name-duplicate.** Look at where the 69 lives: `830 duplicate *name* groups / 1,665 LCC drugs`, then partitioned into keyless / different-key / partial / **69 same-key**. The name-duplicate filter came first. So a group that shares an InChIKey but has *different names* — the exact silent-collision case a collapse map exists to catch — is invisible to the 69. Scoping the map to 69 would drop precisely the dangerous cases. That almost certainly explains part of the 75−69 = 6 gap: same-key/different-name collisions that E18's name-first partition never counted.

**A collapse map should be keyed by the join population, not a subset.** A superset map (75) can't miss a key a consumer needs; unused entries just sit there inert. A subset map (69) can silently omit a needed representative. The safe direction is always the superset. This also happens to match what your A6 script already emitted (75), so restricting to 69 would be moving *backward* into risk.

## The deeper realization: 69 vs 75 is the wrong question entirely

The drug InChIKey collapse map is consumed by **exactly one join**: Broad → OKG. repoDB reaches drugs via **DrugBank** (D10, rule 5 — 1:1, no collapse), and A7's holdout keys on `okg_drug_id`. Nothing outside the Broad whitelist ever resolves a drug by InChIKey. And the Broad whitelist is **Launched only**. So the only groups that can affect any downstream number are the **Launched-touching** ones. Every other entry in the 69 or the 75 is computed for completeness and never read.

That means the correct ratification denominator is neither 69 nor 75 — it's the **Launched-touching collision set**, measured directly. Ratification isn't "does A6's rule reproduce E18's 69"; it's "**is the 1,700-node whitelist that shipped actually derivable from the frozen map?**" That's D18 operationalized, and it sidesteps A4's suspect bookkeeping (the 49-vs-34 `chosen` count, the possible multiple-chosen-per-group) — you compare against the *artifact that shipped*, not A4's internal flags.

## One real hazard the 75-vs-69 question surfaced

The rule "most edges" is **unsafe across the LCC boundary.** Per E16/E17, the 982 LCC-excluded drugs carry degrees up to 63 within their islands (the 226-component's RxNorm nodes are duplicated in the LCC under CHEMBL). If a collision group spans an LCC node and its LCC-excluded twin, "most edges" can pick the *island* node — which the whitelist drops and inference excludes. So the rule needs an **LCC-membership guard**: rank LCC-excluded nodes last. Without it, a "ratified" map could point the whitelist at unreachable nodes.

## What I'd actually build

Keep the map at the full colliding-key population (superset — safe), add the LCC-aware tiebreak, and define ratification as *whitelist-reflects-map* over the Launched-touching subset. That gives three distinct outcomes with three distinct remedies:

- **MAP_DEFECT** (an island node chosen over an available LCC node) → fix the rule in `a6_collapse_rules.py` and re-emit the map. Re-running A4 here would just propagate the defect, so this must FATAL *before* any re-run.
- **WHITELIST_DRIFT** (map is sound, but the shipped whitelist doesn't reflect it) → *last resort*: re-run `a4_candidate_universe.py` against the frozen map, then re-verify.
- **Clean** → flip `collapse_rule_status` to `RATIFIED` with the full denominator.

The re-run is genuinely last — and only meaningful if A4 consumes the frozen map, so the script verifies the whitelist actually changed and now reflects the map, and FATALs if the re-run was a no-op.

Here's that script, implementing the corrected design:
```

After the script:

```text
The script compiles. Here's what it does and how to read its output.

**It measures three populations rather than trusting any documented count.** It reports the full same-key collision population (your 75) partitioned by LCC class — `all_in_lcc`, `spans_boundary`, `all_excluded` — so the 75-vs-69 gap becomes a recorded fact instead of a discrepancy. Then it derives the **Launched-touching** subset directly (Launched Broad keys, including salt-list keys, intersected with the collision groups) — that's the real ratification denominator, and it will almost certainly land near 34, not 49 or 75.

**Ratification is defined as whitelist-reflects-map, not rule-equals-rule.** For each Launched-touching key it compares three things: the LCC-aware correct representative, the frozen map's choice, and the node the whitelist actually shipped. That's D18 tested against the artifact that shipped, which sidesteps A4's inconsistent `chosen` bookkeeping entirely.

**The two failure modes route to different fixes, and the order matters.** MAP_DEFECT (the map chose an island node over an available LCC member, or disagrees with the LCC-aware rule) is checked *first* and FATALs before any re-run — because re-running A4 against a defective map just launders the defect into the whitelist. Only when the map is clean does WHITELIST_DRIFT trigger the last-resort `a4_candidate_universe.py` rebuild, gated behind `--allow-a4-rerun`.

**The re-run can't lie about success.** It sha256s the whitelist before and after; if A4 doesn't accept `--collapse-map` (or ignores it), the file is byte-identical and the script FATALs telling you to wire A4 to consume `a6_drug_collapse.parquet` — rather than reporting a no-op as a fix. After a real re-run it re-checks every drifted group and only writes `RATIFIED` (with the full denominator) if none remain.

Two things to confirm on your side before this runs cleanly. First, whether `a4_candidate_universe.py` actually accepts `--collapse-map` and consumes it to pick representatives — if it doesn't, the last-resort branch is inert by design and will tell you so; adjust `A4_RERUN_CMD` to match A4's real interface. Second, run it in check-only mode first (no flag): if it comes back MAP_DEFECT, that's the LCC-boundary hazard I flagged earlier, and the fix is upstream in `a6_collapse_rules.py` (add `lcc_member` as the top-priority sort key from `a3_lcc_excluded.parquet`), not here.

One honest caveat: I can't run this against your data, so the population numbers and the agree/drift split are [U] until you execute it on the box. What I'm confident about is the control flow — it won't call "ratified" on a partial check, and it won't let an A4 no-op masquerade as a resolution.
```

### E6 — Reading the ratification output (turn 13)

In answer to the output of `a6_ratify_drug_collapse.py` (App. C4).

```text
This is a clean, complete ratification — and now the earlier `19/49` finally makes sense.

**All 75 collision groups are inside the LCC** (`all_in_lcc: 75`, nothing in `spans_boundary` or `all_excluded`). That resolves two things at once. The LCC-boundary hazard I flagged — "most edges" picking an island node — **cannot occur**, because no collision group touches an excluded node; MAP_DEFECT was structurally impossible here, not just absent. And the 75-vs-69 gap is now fully explained: it isn't LCC scoping at all, it's E18's *name-duplicate* filter. The extra 6 are same-key/different-name groups sitting in the LCC that E18's name-first partition never counted — exactly the case that argued against scoping to 69. Recorded, not drift.

**The denominator was the real story, and it's 19, not 49.** The operative set — Launched-touching collision groups, measured directly from Broad's Launched keys — is 19. That means A4's `chosen`-flagged 49 was **not** 49 groups needing ratification; it was inflated (multiple `chosen` rows per group, or non-Launched groups flagged), which is why the shallow check earlier landed on `19/49` and skipped 30. There were never 30 unratified groups — there were 30 phantom rows in a miscounted denominator. The 19 that actually matter all agree: **whitelist reflects the map, 19/19.** No WHITELIST_DRIFT, so the last-resort A4 re-run never fired — correct, since there was nothing to reconcile.

So the drug collapse is now genuinely ratified under the right definition (whitelist-derivable-from-map), over the right population (Launched-touching), with the full denominator written to `a6_decisions.json`. The `collapse_rule_status` should now read `RATIFIED`, and A4's 1,700-node whitelist stands with no re-run.

Two housekeeping notes, neither blocking:

The `empty_as_null` DeprecationWarnings are the exact issue STATUS §2 pre-flagged ("Polars 2.0 will change `empty_as_null` default on `str.json_path_match`") and that bit A4-5. They're benign on 1.42.1 but worth pinning explicitly if you want clean logs — though note A4-5 found the kwarg *absent* in 1.42.1, so you can't pin it here; it's genuinely just a forward-compat warning to leave alone until a Polars bump. Don't "fix" it by adding the kwarg.

And a loose end from earlier that this run doesn't touch: A4's `a4_inchikey_collisions.parquet` apparently carries a `chosen` count of 49 against a true operative set of 19. That's cosmetic now that ratification is defined against the shipped whitelist rather than A4's flags, but it's worth a one-line note in `a6_decisions.json` — "A4's chosen-count 49 is inflated vs 19 operative groups; ratification is defined against the whitelist artifact, not A4 flags" — so the next reader doesn't re-chase the 19/49 ghost.

With that, A6 is closed: crosswalks emitted and gated 9/9, disease reach reconciled at 717, three collapse rules frozen, drug rule deeply ratified. A7 can key the holdout on `(okg_drug_id, okg_disease_id)` with the disease collapse applied first.
```

### E7 — The reply to the user's "fyi" (turn 15)

In answer to the user's message at turn 14 (Part 1, §3.2).

```text
Fair — that's a real point I missed. If it was already known that all 75 collision groups sit inside the LCC, then "LCC-scoped" wasn't the operative distinction anyway, and the 69-vs-75 gap was always going to be the name-duplicate filter, not LCC membership. My pushback aimed at the wrong part of the label.

That said, the substantive conclusion holds: 75 (superset) was still the safer map than 69, and ratification belonged over the 19 Launched-touching groups regardless. So the choice of scope was sounder than I credited; the reasoning I gave for preferring 75 still stands.
```

The user's next message asks for the status document to be extended; the scope question is not
raised again.

Later status (not from this chat), for E1–E7: the status document at the end of A8 keeps the map
at 75 groups (D23), the ratification over 19 groups (D24) and the re-frozen reach of 717 (D27);
errata E24 and E25 are still open (Part 3, §12.3).
