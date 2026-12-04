# ReTraceRx codebase walkthrough

A 13-module onboarding tour of this repository, written for a reader who is new to the codebase, comfortable with LLM engineering, and coming from a life-sciences background. Each module follows the same shape: **big picture → concept → technical detail → files to read → discrepancy callouts**.

Discrepancy marks: **⚠ recorded** = logged in the project's own errata registers (the phase STATUS documents); **🔴 unrecorded** = found during this walkthrough, flagged nowhere else. Source-of-truth hierarchy (established in M0): measured artifacts > phase STATUS records > report/README > how-tos.

Read in order, or jump:

| module | subject |
|---|---|
| [M0 · Orientation](M00-orientation.md) | How to read this codebase: the source-of-truth hierarchy and the "prose treated as measurement" failure mode |
| [M1 · The thirty-second system](M01-thirty-second-system.md) | What ReTraceRx is; the central tension; the enum-constrained citation mechanism |
| [M2 · Repo anatomy & run order](M02-repo-anatomy.md) | The flat `scripts/` layout, the A→D1/D2→B→C→D3–D8→E spine, environments, pins |
| [M3 · Data sources & identity (A1–A6)](M03-sources-and-identity.md) | OptimusKG, repoDB, Broad; pinning; the identifier problem; collapse rules |
| [M4 · Leakage, circularity, holdouts (A7–A8)](M04-leakage-circularity-holdouts.md) | The 79,949-edge removal; 94.5% circularity; strata; splits; reachability → 1,565 |
| [M5 · The database, physically](M05-database-physically.md) | Four storage layers; composite types; the hyphen/underscore schism; Neo4j footguns |
| [M6 · The KGE baseline (D1/D2)](M06-kge-baseline.md) | RotatE per split; entity-level cold exclusion; transduction; the GD1 gate |
| [M7 · Retrieval & the contract (B1–B7)](M07-retrieval-and-contract.md) | Three-layer linking; the 2-hop metapath and the 3-hop wall; ranking; contract v1.0 |
| [M8 · The agent & un-fakeable citations (C1–C4)](M08-agent-and-citations.md) | The fixed LangGraph plan; the guided-JSON schema; abstention; the verifier |
| [M9 · Baselines, harness, calibration (C5–C8)](M09-baselines-harness-calibration.md) | One metric engine, pluggable rankers; the tail artifact; self-consistency calibration |
| [M10 · The evaluation matrix (D3–D8)](M10-evaluation-matrix.md) | Why "everything ≈ chance on novel pairs" is the finding; paired CIs; discrimination |
| [M11 · Serving & demo (Phase E)](M11-serving-and-demo.md) | The gate chain; the two containers; API and evidence-subgraph UI |
| [M12 · Discrepancy register & extension map](M12-register-and-extensions.md) | Every ⚠/🔴 in one table; reading order; what 3-hop retrieval would touch |

Single-file version: [ReTraceRx_Walkthrough.md](ReTraceRx_Walkthrough.md) (all modules concatenated).

*Generated 2026-11-12 from the repository at commit `57edc92`, the project report (recoverable via `git show cf4ef46:ReTraceRx_Report.md`), and the four `RETRACERX_PHASE_{A,B,C,D}_STATUS_COMPLETED.md` records (held by the author; not in the tree — see M0).*
