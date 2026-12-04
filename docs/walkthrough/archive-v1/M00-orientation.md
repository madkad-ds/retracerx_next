# M0 · Orientation — how to read this codebase (and this guide)

> **ReTraceRx walkthrough, module 0 of 12.** Next: [M1 · The thirty-second system](M01-thirty-second-system.md).
> Audience: someone new to the repo, life-sciences background, LLM-engineering familiar.
> Each module follows the same shape: **big picture → concept → technical detail → files to read → discrepancy callouts.**

---

## Big picture

ReTraceRx is a drug-repurposing agent whose defining property is that it cannot fabricate a citation. This guide tours the codebase in 13 modules, pipeline order. Before touching any code, you need two things this module provides: a **source-of-truth hierarchy** (the project's documents genuinely disagree in places, and there is a correct order to trust them in), and the project's **own recorded failure mode**, which explains most of the discrepancies you'll meet.

## Concept 1: the source-of-truth hierarchy

When two artifacts disagree, trust them in this order:

1. **Measured artifacts** — manifests, decision records, gate outputs (`data/manifest/*.json`, `data/holdout/MANIFEST.json`, `*_decisions.json`), and the code as it runs.
2. **Phase STATUS records** (`RETRACERX_PHASE_{A,B,C,D}_STATUS_COMPLETED.md`) — living completion records. Each states its own precedence: it beats its how-to, and the Phase A record beats downstream records on frozen Phase A facts.
3. **The report** (`ReTraceRx_Report.md`) and **README** — written for readers, summarize and occasionally simplify.
4. **How-to documents** — the original build instructions; several are explicitly recorded as out of date.

This hierarchy is not my invention — the STATUS docs declare it ("where they disagree, this document wins and the how-to is out of date").

## Concept 2: "prose treated as measurement"

The STATUS docs record the same failure recurring at least eight times across the build: **a number written in a document, later used as a fact** — 12 vs 13 undirected edge labels, "982 edgeless drugs" (they had edges), 7,236 vs 7,540 Broad compounds, 719 vs 717 disease reach, 3,969 gated after a transform that made it 3,943, a ceiling order reversed in prose (20/16/23). The project's countermeasure became its house style:

- every expected count is **read from a manifest or census file**, never copied from a sentence;
- every stage ends in a `*_verify.py` **gate** that fails loudly with the real values attached;
- when a transform changes a count, **both sides are gated** (prove the pre-transform number, apply the transform, assert the delta is fully explained).

Carry this into anything you build here. And read every number in the README or report with the question: *which artifact is this from?*

## Concept 3: confidence tags and discrepancy marks

The STATUS docs tag claims **[V]** (verified by a script against real data), **[I]** (inferred), **[U]** (unverified). This guide adds two marks of its own:

- **⚠ recorded** — a discrepancy the project itself logged (an erratum like E16 or ED3). Pointed at, not re-litigated.
- **🔴 unrecorded** — a discrepancy found during this walkthrough that no project document flags. These are the ones to be most careful around.

## Technical detail: the document inventory

| document | where it lives | role |
|---|---|---|
| `README.md` | repo root | public summary; mostly accurate, a few stale references (see below) |
| `ReTraceRx_Report.md` | **git history only** — `git show cf4ef46:ReTraceRx_Report.md` | the full project report (course deliverable, Aug 2026); deleted from the tree in `54d51e7` |
| `RETRACERX_PHASE_A_STATUS_COMPLETED.md` | **not in the tree** (held by the author) | Phase A completion record: decisions D1–D35, errata E1–E30, failure log |
| `RETRACERX_PHASE_B_STATUS_COMPLETED.md` | not in the tree | Phase B record: D-B1–D-B23, E-B1–E-B10 |
| `RETRACERX_PHASE_C_STATUS_COMPLETED.md` | not in the tree | Phase C record: D-C1–D-C14, E-C1–E-C9 |
| `RETRACERX_PHASE_D_STATUS_COMPLETED.md` | not in the tree | Phase D record: D-D1–D-D26, ED1–ED10 |
| `docs/retrieval_contract_v1.md` + `.schema.json` | repo | the frozen B→C interface (module M7) |
| `data/manifest/*_decisions.json` | repo | the frozen judgment calls, with warrants |
| how-tos (`ReTraceRx_Phase*_HowTo*.md`) | not in the tree | superseded build instructions; referenced by the STATUS docs |

The decision/errata **ID conventions** you'll meet constantly: `D<n>` / `D-B<n>` / `D-C<n>` / `D-D<n>` are frozen decisions per phase; `E<n>` / `E-B<n>` / `E-C<n>` / `ED<n>` are errata; `A2-5`-style IDs are failure-log entries; `OB-*` are open items. When code comments cite "(D-B18)" they are citing these registers.

## Files to read now

1. `README.md` — the 10-minute overview (then forget its numbers until you've seen the artifacts).
2. `git show cf4ef46:ReTraceRx_Report.md` — the report; §§1–3 set the frame for M1.
3. Skim one STATUS doc end to end (Phase A is the richest) to internalize the register style.
4. `ls data/manifest/` — see what "measured artifacts" look like.

## Discrepancy callouts

- 🔴 **The report is referenced but deleted.** `README.md` links `ReTraceRx_Report.md` in three places; the file was removed in commit `54d51e7` ("del report") and exists only in history (`cf4ef46`). Either restore it or fix the links before sharing the repo.
- 🔴 **None of the four STATUS records is in the repo**, despite being the declared second tier of truth (and despite `docs/` existing). A new contributor cloning the repo cannot see the decision/errata registers that the code comments cite. Recommendation: commit them under `docs/` (or state where they're archived).
- ⚠ **The how-tos the STATUS docs correct are also absent** — harmless (they're superseded), but citations like "how-to v2 §A8" currently dangle.

---

*Next: [M1 · The thirty-second system](M01-thirty-second-system.md) — what ReTraceRx is, the central tension, and the one mechanism everything serves.*
