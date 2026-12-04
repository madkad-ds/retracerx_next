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


---
---

# M1 · The thirty-second system — what ReTraceRx is and the one mechanism it serves

> **ReTraceRx walkthrough, module 1 of 12.** Prev: [M0 · Orientation](M00-orientation.md) · Next: [M2 · Repo anatomy & run order](M02-repo-anatomy.md).

---

## Big picture

A disease name goes in. Out comes either a **ranked list of repurposing candidates, each carrying citations that are guaranteed to be real graph evidence**, or an explicit **abstention** with a reason. Never a confident invention.

That guarantee — not recovery performance — is the product. On recovering *genuinely novel* indications, ReTraceRx is statistically indistinguishable from every baseline, including chance, and the project says so in its own abstract. What it demonstrably achieves is: **0 fabricated citations across ~7,300 picks**, calibrated abstention (2–6%, confident-invention = 0), and a precise diagnosis of *why* novel recovery is structurally out of reach at 2-hop retrieval.

## Concept 1: one graph, two jobs that conflict

Everything in the system follows from one tension. The biomedical knowledge graph must be:

1. **The evidence library** — the agent may only claim what it can cite, and a citation is a path of real graph edges with provenance.
2. **The exam** — the same graph underpins evaluating whether the system recovers known drug–disease indications it was never shown. An exam must not contain its own answer key.

The graph ships *with* the answer key (a drug–disease INDICATION relation), and worse, that answer key shares an upstream source (DrugCentral) with the gold standard (repoDB). Phase A (modules M3–M4) is the surgical resolution of this conflict; the honest measurement of how compromised the exam remains ("circularity", 94.5%) reframes every result downstream.

## Concept 2: the one mechanism — citations that cannot be faked

Most grounded-LLM systems *discourage* fabrication (prompting) or *catch* it afterwards (filters). ReTraceRx makes it **impossible at generation time**:

1. The retriever serializes each evidence path with a deterministic `path_id` (a hash of its triples).
2. When the LLM judges a candidate drug, it must emit JSON under **guided decoding**, and the schema's `cited_path_ids` field is an **enum restricted to that drug's own retrieved path IDs**. The decoder cannot produce a token sequence that cites anything else — not an invented ID, not even another drug's real path.
3. A verifier independently re-derives each cited ID from its triples and spot-checks edges against the live graph — defence in depth, not the primary gate.

Result across the full holdout: `citation_failure = 0`. The ~25% of picks labelled "unfaithful" are the model itself saying `supported = false` — calibrated declining, not fabrication. Keep those two apart; conflating them is the most common misreading of the results.

## Concept 3: why novel recovery is ≈ 0 for *everyone* (the pincer)

A "novel" (Stratum-A) positive is *defined* as a drug–disease pair that was never an indication edge — which in this graph means the drug does **not** share a disease-gene with the disease. The retriever's only metapath is `disease → shared gene → drug` (2 hops). So the novel candidates are unreachable **precisely because of what makes them novel**. No ranker, embedding, or LLM downstream can surface a drug that never enters the pool. That is why every system — grounded agent, KGE, graph-RAG, ungrounded LLM — sits in the same near-zero band on Stratum A, and why the scoped next lever is 3-hop retrieval (M12).

## Technical detail: the five-phase pipeline

```
 A  Data foundations        pin OptimusKG-2.0 → canonicalize → Neo4j → gold set (repoDB)
                            → leakage removal → frozen holdouts → reachable whitelist (1,565 drugs)
 D1/D2  KGE baseline        per-split RotatE embeddings (the link-prediction floor)
 B  Graph-RAG retrieval     SapBERT/FAISS linker → 2-hop APOC retriever → composite ranker
                            → retrieval contract v1.0 → b6 agent tools
 C  Grounded agent          LangGraph: link → retrieve → reason (guided JSON, enum citations)
                            → verify → assemble | abstain;  + ungrounded baseline, calibration
 D3–D8  Evaluation          one metric engine, pluggable rankers; circularity-stratified matrix,
                            bootstrap + paired CIs, true-negative discrimination
 E  Deployment              Neo4j + vLLM containers, FastAPI, Streamlit evidence explorer
```

Model: Qwen/Qwen3.5-9B, FP16, served on vLLM as `reasoner`; greedy decoding, seed **20260727** everywhere → byte-identical replays. Self-hosted on one 24 GB-class GPU; no commercial API, no fine-tuning.

Headline numbers and where each is measured:

| result | value | artifact |
|---|---|---|
| Fabricated citations (full holdout) | **0** / ~7,300 picks | `data/phaseC/c3_faithfulness_<split>_plus_true.json` |
| Hallucination gap vs ungrounded | 0.74–0.77 (ungrounded = 1.0 *by construction*) | same |
| Abstention / confident-invention | 2–6% / **0** | `data/phaseC/c8/c8_calibration_<split>.json` |
| AUROC(confidence → faithful) | ≈ 0.99 (**self-consistency**, not clinical truth) | same |
| Stratum-A recovery, all systems | ≈ chance, CIs overlap | `artifacts/d7_stats/`, `data/phaseC/paired/paired_summary.csv` |
| KGE true-negative discrimination | all AUROC CIs include 0.5 | `artifacts/d5_discrimination/` |

## Files to read

1. `ReTraceRx_architecture_simple_clean.svg` (repo root) — the agent-and-tools view; `ReTraceRx_architecture.svg` — the five-phase view.
2. Report §§1–3 (`git show cf4ef46:ReTraceRx_Report.md`) — abstract, problem statement, architecture.
3. The docstring of `scripts/c2_agent.py` (first 33 lines) — the agent's job description in the authors' own words: *justify, re-order by faithful support, demote, abstain* — **not** recover.

## Discrepancy callouts

None — this module is the frame. Two readings to hold onto so later discrepancies land correctly:

- The ungrounded baseline's hallucination rate of 1.0 is **definitional** (it has no graph to cite), and the report says so; the gap is a lower bound on what grounding buys, not a defeated strong baseline.
- The ≈0.99 calibration AUROC measures the agent's consistency with **its own** support decision (the code states this caveat itself); it is not validation against clinical ground truth.

---

*Next: [M2 · Repo anatomy & run order](M02-repo-anatomy.md) — the flat `scripts/` layout, the two build-order inversions, environments and pins.*


---
---

# M2 · Repo anatomy & run order — how a flat folder encodes a five-phase pipeline

> **ReTraceRx walkthrough, module 2 of 12.** Prev: [M1 · The thirty-second system](M01-thirty-second-system.md) · Next: [M3 · Data sources & identity](M03-sources-and-identity.md).

---

## Big picture

There is no package structure. Every executable stage is one file in `scripts/`, named `<phase><stage>_<what>.py` — `a7_leakage_holdout.py`, `b4_rank.py`, `c2_agent.py`. The repo ships **code, configuration, manifests, and small frozen artifacts**; bulk data (the graph, the Neo4j store, trained models, FAISS indexes) is gitignored and regenerates from pinned inputs. Reading the `scripts/` listing *is* reading the pipeline — once you know the run order, which is not alphabetical.

## Concept 1: the run order and its two inversions

**`A → D1/D2 → B → C → D3–D8 → E`**

| phase | what it produces |
|---|---|
| **A** (a1–a8) | filtered graph in Neo4j, `kge_triples.tsv`, frozen `data/holdout/`, 1,565-drug whitelist, crosswalks |
| **D1/D2** | per-split RotatE models (`artifacts/kge_rotate_*`) |
| **B** (b0–b7) | linker, 2-hop retriever, ranker, contract v1.0, `b6_tools` |
| **C** (c0–c8) | agent + verifier, baselines, faithfulness + calibration results |
| **D3–D8** | stratified metrics, discrimination, the ablation matrix, bootstrap/paired CIs, error analysis |
| **E** (e0–e4) | preflight, container stack, FastAPI, Streamlit UI |

Two orderings are non-obvious and load-bearing:

1. **The KGE is trained before Phase B exists**, because B4's ranker calls it as a feature (`score_pair`). So Phase D is split: D1/D2 run early, D3–D8 run late.
2. **The evaluation matrix is completed after Phase C**, because its grounded/ungrounded columns come from the agent. `c5_run.py` injects Phase-C rankers into the frozen Phase-D harness (M9) rather than the harness importing Phase C — the dependency arrow never reverses.

## Concept 2: two environments, four lockfiles, two seeds

- **`.venv-data`** (Python 3.12) runs Phases A–D; **`.venv-serve`** runs Phase E (built by `e0_bootstrap.sh`, which installs the Phase-C lock and then adds serving deps *under a torch constraint* so the pin cannot move).
- Lockfiles accrete by phase: `requirements-data.lock` (A: polars, duckdb, pykeen, torch 2.13.0, neo4j driver) → `-phaseB.lock` (+ faiss-cpu, rapidfuzz, sentence-transformers, transformers 4.57.6) → `-phaseC.lock` (transformers **5.14.1**, xgrammar, accelerate, httpx) → `-serve.lock` (+ fastapi, uvicorn, streamlit, pyvis, openai).
- **Seed 20260727** governs splits, bootstraps, sampling, and vLLM; **seed 42** is the KGE training seed. Greedy decoding + 20260727 is what makes agent replays byte-identical.

## Concept 3: shared modules — the import spine

A few files are *libraries* other stages import; these are the coupling points to know before editing anything:

- `a2_common.py`, `a3_common.py` — paths, expected counts, `composite_type()`; shared between emitters and verifiers so naming can't drift.
- `b5_serialize.py` — exports `compute_path_id`, imported (never reimplemented) by `c2_agent` and `c3_verify`. The single most protected function in the repo.
- `b6_tools.py` — the three agent tools; imported by C and by `e2_api`.
- `d3_evaluate_kge.py` — effectively a library: `d4_harness`, `d5b_auroc_kge`, and `check_holdout_negatives` import its loaders and metrics (importing it pulls in torch + pykeen).
- `c0_config.py` / `e0_config.py` — per-phase "single sources of truth" for pins and paths. **They do not import each other**; `e0_config` restates C's constants as literals and regex-parses the vLLM serve script for the image digest, API key, and served model name.

## Technical detail

**Session preamble** (everything assumes it; scripts use bare relative paths, so always run from the repo root):

```bash
export PATH="$HOME/.local/bin:$PATH"
source .venv-data/bin/activate && source scripts/okg_env.sh   # (.venv-serve + serve_env.sh for Phase E)
export PYTHONPATH="$PWD/scripts"
docker start retracerx-neo4j && source scripts/neo4j_env.sh   # when the graph is needed
```

Note the asymmetry: `c0_config.REPO_ROOT` defaults to `os.getcwd()` while `e0_config.REPO` is derived from the file's own location — one more reason "run from repo root" is a hard rule for A–D.

**Committed vs regenerated:**

| committed | gitignored (regenerated) |
|---|---|
| `data/manifest/` (decisions, manifests, censuses), `data/holdout/` (splits, crosswalks, removal ledger), `data/gold/`, `data/retrieval/` configs + metrics, `data/phaseC|phaseE/` results, `artifacts/` metadata + stats, `docs/` | `data/okg_cache/`, `data/canon/`, `data/kge_triples.tsv`, `neo4j/data|import/`, `*.pkl` (trained models), FAISS index, `logs/`, `.venv-data/` |

**Non-stage files** you'll see in `scripts/`: env shells (`okg_env.sh`, `neo4j_env.sh`, `serve_env.sh`, `b0_env_phaseB.sh`), standalone diagnostics (`check_a8_reachability.py`, `check_holdout_negatives.py`), a debug helper (`dump_c5_evaluate_head.sh`), and superseded script generations (`a1_pin_okg.py` vs `a1_pin_okg_2.py` — covered in M3).

## Files to read

1. `README.md` §"Reproduce the pipeline (run-order)" — the dependency spine in the authors' words.
2. `scripts/e0_config.py` and `scripts/c0_config.py` — read both headers; notice they restate rather than share.
3. `.gitignore` and `ls data/manifest/` — internalize the committed/regenerated boundary.
4. `scripts/e0_bootstrap.sh` — how the serve venv is built so the torch pin can't drift.

## Discrepancy callouts

- 🔴 **The Phase C STATUS describes a layout that no longer exists.** It places scripts under `phaseC/scripts/` with a `phaseC/stretch/{S1_serving, property_tool}/` tree; the repo was later flattened into `scripts/`. More importantly, the STATUS lists C7's deliverables (`c7_generate.py`, `c7_aggregate.py`, `c7_rubric.md`) and the stretch serving/property-tool files as "built and parked" — **none of them are in the tree**. Only `c1_serve_vllm_fp16.sh` survived the flattening (and `e0_config.py` still probes the legacy `phaseC/stretch/S1_serving/vllm.env` path).
- 🔴 **README overstates the torch pin.** It says `torch 2.13.0+cu130 (pinned in the lockfiles)`; all four locks pin `torch==2.13.0` **without** the `+cu130` local tag (the CUDA build comes from the install index, not the lock — Phase C's failure log C1-3 explains why the tag can't live in a lock).
- 🔴 **pyarrow disagrees across locks**: 25.0.0 in the data/phaseB locks vs 24.0.0 in the serve lock. Harmless today, but the two venvs do not read parquet with the same code.
- ⚠ The Phase A STATUS's script inventory predates later renames/additions (it lists `a1_keycoverage.py`, which was retired by decision D28 and is absent) — the tree, not the inventory, is current.

---

*Next: [M3 · Data sources & identity](M03-sources-and-identity.md) — OptimusKG, repoDB, Broad, and the identifier problem that consumes stages A1–A6.*


---
---

# M3 · Data sources & identity (A1–A6) — three sources, three identifier dialects

> **ReTraceRx walkthrough, module 3 of 12.** Prev: [M2 · Repo anatomy](M02-repo-anatomy.md) · Next: [M4 · Leakage, circularity, holdouts](M04-leakage-circularity-holdouts.md).

---

## Big picture

Three data sources, each contributing one thing the others can't:

- **OptimusKG-2.0** — *the biology*. A PrimeKG-derived knowledge graph (Harvard Dataverse): 190,531 nodes, 21.8M edges, 10 node types (genes 61k, "diseases" 36k, drugs 16.8k, plus GO terms, phenotypes, anatomy, pathways, exposures), 27 edge labels × 36 relations = **57 (label, relation) pairs** — the pair, not either half, is the unit of meaning.
- **repoDB** — *the clinical ground truth*. Trial outcomes per drug–indication pair: Approved → positive; Terminated + Withdrawn + Suspended → negative.
- **Broad Repurposing Hub** — *the pharmacy*. 7,540 compounds; the 2,718 "Launched" ones define the candidate universe (what the system may propose).

Stages A1–A6 do three jobs: **pin** these sources so they can't drift, make them **joinable** despite speaking different identifier dialects, and **freeze every judgment call** in a decisions file with its warrant. Nothing here is glamorous, and everything downstream stands on it.

## Concept 1: pinning a dataset that moves under you (A1)

The Dataverse DOI names a *dataset*, not a release — the client always fetches `latestVersion`, and the dataset silently moved 1.0 → 2.0 before anything ran. So a "pin" is the resolved version string **plus a sha256 for each of the 41 files** (`okg_manifest.json`); the pin script refuses to run on drift. 27 files had published MD5s that don't match their bytes — each was *adjudicated* (bytes unchanged since v1.0; per-type files' keys match the checksum-verified flat tables) rather than suppressed (`okg_dispute_audit.json`). Downstream, the source policy is "**verified bytes win**": every label is read from the checksum-verified flat `nodes.parquet`/`edges.parquet`, never the faster disputed per-type files.

One frozen judgment worth knowing: **`graph_variant = full`**, not the largest connected component. The LCC would silently drop 1,167 nodes (982 of them drugs). The decision record candidly notes the original rationale was wrong (those drugs aren't "edgeless" — erratum E16) but the decision is more correct than its rationale: exclusions should be *counted* downstream, not vanish.

## Concept 2: canonicalization and the one column that prevents leakage (A2)

`data/canon/` is the clean layer: `canon_nodes.parquet` plus one `canon_edges/<LABEL>.parquet` per label. Rules:

- **`id` is verbatim and never rewritten** — Neo4j constraints and the leakage-removal ledger key on it; normalized forms ship as *derived columns* only.
- Join keys are **promoted to typed columns** (`inchi_key`, `umls_cui`, `symbol`) while the full upstream property blob is retained as `properties_json` — promotion is a copy, never a move.
- **`endpoint_key`**: every edge carries its two endpoints joined with separator **U+241F**, *sorted* when the edge is undirected. Thirteen of 27 labels are undirected and stored once in arbitrary orientation, so a naive `(from, to)` join would miss edges stored the other way — and in the leakage-removal step (M4) a missed edge is silent leakage. All removals join on `(endpoint_key, relation)`, and the key is always **copied, never rebuilt**.

## Concept 3: the identity problem

**Drugs — no universal ID.** Graph nodes are 92% ChEMBL, 7% DrugBank. Broad speaks **InChIKey**, but registers *salt forms*: 148 compounds carry >1 key, and the frozen rule matches on **any** key in the list with deliberately **no** desalting (collapsing by connectivity block would merge distinct ChEMBL nodes and duplicate gold pairs). repoDB speaks **DrugBank IDs**, which in the graph hide inside an unlabeled `properties.source_ids` list, found by shape (`^DB\d{5}$`). When one InChIKey hits several nodes (**75** collision groups), a frozen tiebreak picks one representative — *LCC-member first* > most edges > approved > lowest id — because plain "most edges" could pick a disconnected island node.

**Diseases — an ontology merge, half of it out of reach.** The DIS label mixes EFO (11,960), MONDO (11,724), ORPHANET — and **10,997 OBA nodes that are not diseases** (biological attributes), excluded everywhere via `NOT id STARTS WITH 'OBA'`. That exact spelling matters: `id_prefix` is NULL on 40% of the graph, so the seemingly equivalent `WHERE id_prefix <> 'OBA'` silently discards those rows (erratum E19). repoDB speaks **UMLS CUIs**, and only **717 of 1,462 (49.0%)** have a graph node — measured as a graph-content limit, not a mapping failure (86% of unmatched CUIs are absent from the graph entirely, which is why no fuzzy crosswalk was built). 21 CUIs hit *two* nodes (EFO + MONDO twins) and get their own collapse rule. Perspective: of 36,345 DIS nodes, only **2,466 (6.8%) touch any drug**.

**The frozen outputs (A4–A6):** the Broad join yields the **1,700-node candidate whitelist** (2,718 Launched → 1,734 InChIKey-mapped → minus LCC-excluded, collisions collapsed); repoDB collapses to 10,602 unique pairs → **8,390 positives / 2,212 negatives** (614 status conflicts resolved "Approved wins"), of which **3,969 are evaluable** (both sides resolve — pre-collapse; M4 refines this to 3,943); and the **crosswalks** (`drug_xwalk` 16,766 rows, `disease_xwalk` 25,348) key everything on graph node id with InChIKey/DrugBank/CUI as annotations, per `a6_keys.json`.

## Technical detail: the gate discipline in action

Every stage ends in hard assertions; the ones to know:

- `a2_verify_canon.py` G1–G8: exact node/edge counts (190,531 / 21,813,816), global `id` uniqueness, 27 labels / 36 relations, per-label undirectedness vs census, no dangling endpoints, **leakage surface intact** (7 pairs / 79,949 edges — verified *before* removal so the removal can be gated too), spot counts.
- `a4_candidate_universe.py`: exactly 2,718 Launched in; whitelist 1:1 on node id; zero LCC-excluded leaks.
- `a5_gold_set.py`: repoDB sha256 + row/pair counts; drug reach 1,905/2,381 (80.0%) and disease reach 717/1,462 reproduced against the frozen keys.
- `a6_verify.py` G1–G9 + `a6_ratify_drug_collapse.py`: crosswalks 1:1, zero OBA, one chosen node per collapse group, and the shipped whitelist *re-derivable* from the frozen collapse map (ratified 19/19 over the Launched-touching groups — after an earlier guard was caught reporting partial coverage as success, failure A6-2).

**Numbering ≠ chronology.** The stages interleave: `a6_freeze_keys.py` and `a6_dis_headroom.py` ran during A2 (that's why `a6_keys.json` sits in the A2 manifest list), and `a5_gold_set.py` *requires* `a6_keys.json`. If you re-run Phase A, follow the reconstructed order in the Phase A STATUS §0, not the file prefixes.

## Files to read

1. `scripts/a1_pin_okg_2.py` (the **live** pin script — see callouts) + `data/manifest/okg_manifest.json`.
2. `scripts/a2_canon_edges.py` — find the `endpoint_key` construction (~line 132) and hold onto it; M4 depends on it.
3. `scripts/a6_collapse_rules.py` + `data/manifest/a6_keys.json` — the frozen identity decisions.
4. `scripts/a5_gold_set.py` — how clinical truth becomes a labeled table.
5. `data/manifest/a5_circularity.json` — read it now; M4 explains why it's the project's most important measurement.

## Discrepancy callouts

- ⚠ **The recorded errata chain is the main event here** — read Phase A STATUS §6. Highlights: **E16** ("982 edgeless drugs" have degrees 1–63; they're off-LCC, and a degree filter excludes nobody — always use `a3_lcc_excluded.parquet`), **E21** (Broad has 7,540 compounds; 7,236 was the with-key subset), **E23** (disease reach re-frozen 719 → **717**: `concept_ids` doesn't count as native), **E24/E25** (the same-key population is 75, not 69; the ratification denominator is 19, not 34 or 49), **E22** (1,734 / 982 / 984 / 1,700 are four different populations — never substitute).
- 🔴 **Duplicate script generations coexist with an inconsistent convention.** `a1_pin_okg.py`/`a1_pin_okg_2.py` and `a1_census_okg.py`/`a1_census_okg_2.py` both exist; the **`_2` versions are live** (`a2_common.snapshot_root()` names `a1_pin_okg_2.py`). But for `a2_source_policy.py`/`a2_source_policy_2.py` it's **reversed** — the *un*-suffixed file is the newer one (it adds full node-property inventorying). The Phase A STATUS inventory lists only un-suffixed names. A new contributor has no safe rule of thumb; check `a2_common` and the manifests before running any duplicated stage.
- ⚠ A4's collapse rule was applied **provisionally** and only later ratified by A6 (D18 → D24) — if you ever regenerate the whitelist, the ratification step is not optional.

---

*Next: [M4 · Leakage, circularity, holdouts (A7–A8)](M04-leakage-circularity-holdouts.md) — cutting the answer key out of the exam, measuring the 94.5% that was compromised anyway, and the three frozen splits.*


---
---

# M4 · Leakage, circularity, holdouts (A7–A8) — removing the answer key, then measuring the damage

> **ReTraceRx walkthrough, module 4 of 12.** Prev: [M3 · Data sources & identity](M03-sources-and-identity.md) · Next: [M5 · The database, physically](M05-database-physically.md).

---

## Big picture

M3 made the sources joinable. This module is the exam-integrity work: **cut the answer key out of the graph** (A7), **freeze the test** (the holdout splits), and then do the two measurements that keep the whole evaluation honest — **how much of the exam was compromised anyway** (circularity: 94.5%) and **which questions are unanswerable by construction** (reachability: the ceiling). If you remember one module of the data work, make it this one; every number in M9–M10 is read through these two measurements.

## Concept 1: the answer key is seven relation types

Seven (label, relation) pairs directly state drug–disease/phenotype treatment knowledge — **79,949 edges**:

| label | relation | edges |
|---|---|---|
| DRG-DIS | INDICATION | 57,601 |
| DRG-DIS | CONTRAINDICATION | 11,718 |
| DRG-DIS | OFF_LABEL_USE | 1,061 |
| DRG-PHE | CONTRAINDICATION / INDICATION / OFF_LABEL_USE | 8,279 / 1,027 / 201 |
| DRG-BPO | INDICATION | 62 |

The **entire `DRG-DIS` label goes** (70,380 edges — every row of it; erratum E3: the label is wholly leakage, contraindications included). `DRG-PHE` is also removed in full rather than held-out-only — a genuine judgment call, frozen as D29 with its reasoning (held-out-only scoping can't help the disease-cold headline and would require relaxing an import gate; contraindication-as-a-signal is deferred to an ablation). The removal mechanics are exactly what M3's `endpoint_key` exists for: the ledger `removed_edge_ids.csv` carries `from, to, label, relation, endpoint_key`, the key **copied verbatim** from `canon_edges`, and the script hard-fails if the U+241F separator is missing — a wrong separator would match nothing and remove zero edges *silently*.

The result is a retrieval graph with **zero drug–disease edges of any kind**. (The KGE baseline later gets *train-split* indications back under tight control — that's M6.)

## Concept 2: circularity — the exam and the textbook share an author

repoDB is built from DrugCentral. The graph's `DRG-DIS INDICATION` edges are sourced from DrugCentral (3,713 of the matches name it). So when A5 checked which gold positives *already existed as indication edges*: **3,752 of 3,969 = 94.5%**. "Recovering" one of those is re-deriving a fact the graph held via the same upstream source — through the gene neighborhood that encodes the removed edge's biology — not independent discovery. Removal prevents *reading* the answer; it cannot make the answer independent.

This yields the three **strata** every evaluation reports:

- **Stratum A (graph-independent, ~217 pairs project-wide):** positives that were never an indication edge. The only honest test of novel repurposing. Per split, after resolution: n = **38 / 31 / 24** (random / disease_cold / drug_cold).
- **Stratum B (circular):** the 94.5%. Reported, never headlined.
- **Stratum C (ceiling):** pairs whose drug is unreachable in the filtered graph — a *data property*, scored as a cap, never as a model failure. (In whitelist mode there's also `C_not_candidate`: reachable true drugs outside the 1,565.)

And the structural punchline (M1's pincer, now with its mechanism visible): a Stratum-A pair is *defined* by the drug not sharing a disease-gene with the disease — which is exactly the only 2-hop connection the retriever walks.

## Concept 3: the frozen holdout and the reachability ceiling

**Splits (A7).** From the 3,943 post-collapse evaluable positives, three 20% splits at seed **20260727** (offsets: random +0, drug_cold +1, disease_cold +2; negatives for `random` drawn with a separate generator at seed+100):

| split | positives | negatives | held-out unit |
|---|---|---|---|
| random | 732 | 319 | individual pairs |
| drug_cold | 916 | 323 | every pair touching a held-out **drug** |
| **disease_cold** (headline) | 784 | 208 | every pair touching a held-out **disease** — the zero-shot clinical question |

`holdout_positives.csv` / `holdout_negatives.csv` at the top of `data/holdout/` are the disease_cold split; all three live under `splits/`. A temporal split was evaluated and dropped — v2.0 is a property-only refresh, so a temporal anti-join returns zero.

**Reachability (A8).** Removing 79,949 edges strands drugs. Per-drug path searches blew past 5 minutes and were killed (failure A8-1); the replacement is exact and takes seconds: GDS **weakly-connected components** — a drug can reach *some* disease iff its component contains a disease node. Results: **6,801 unreachable drugs** graph-wide (= 4,333 now-edgeless + 2,468 with edges but no path to any DIS); **135 of the 1,700 whitelist** → the eval whitelist is **`candidate_whitelist_reachable.csv` (1,565 drugs)**. Unreachable *holdout* drugs — **20 / 16 / 23** per random / drug_cold / disease_cold — are **kept** and reported as the ceiling: dropping the whitelist's guaranteed non-answers avoids deflating recall, keeping the holdout's unavoidable misses avoids inflating it.

**Inference exclusions** (what a deployed system must never propose as "novel"): known indications **minus** the holdout (56,809 — subtracting the holdout too would zero recall, D19), the 10,997 OBA ids, and the 982 LCC-excluded drugs.

## Technical detail

- **The 3,969 → 3,943 gate (failure A7-1, the pattern at its best).** A5 measured 3,969 evaluable positives *pre*-collapse. A7's gate first reproduces 3,969 (proving the join), *then* applies the 21-CUI disease collapse, asserts the −26 is fully attributable to those CUIs' alternate nodes, and keys the holdout on the resulting 3,943. The first version gated 3,969 *after* the collapse and correctly FATAL'd — "when a transform moves a number, gate both sides."
- **`a7_verify.py` G1–G10**: 79,949 rows with `endpoint_key` and the U+241F separator; exactly the 7 pairs; holdout keyed `(okg_drug_id, okg_disease_id)`, unique, no nulls, no collapsed-alternate ids, no OBA; holdout ∩ inference-exclusions = ∅; positives ∩ negatives = ∅; whitelist = 1,700 clean of LCC-excluded; MANIFEST carries version + variant + seed + sha256.
- **`a8_emit_kge.py` + `a8_verify.py`**: the filtered edge set is 21,733,867 (the join proof, Gate A) and the emitted KGE file is **21,728,106** (5,761 self-loops dropped as free hits — both counts recorded, C-1); **50** composite relations survive (Gate B = the Neo4j type count, proving composite naming, D-A8-1).
- **The unscoreable-population zoo** — six near-coincident integers, six different scopes. Never substitute one for another: **982** (off-LCC drugs) · **984** (Broad Launched with no graph node) · **4,333** (edgeless after filtering) · **2,468** (edges but no DIS path) · **6,801** (all unreachable = 4,333 + 2,468) · **135** (whitelist unreachable). Phase D must exclude the 135 (use the 1,565 file) — not the 86 (the edgeless *floor*), not the 982.

## Files to read

1. `scripts/a7_leakage_holdout.py` — the `LEAKAGE` table (~L74), split mechanics (~L241–277), and the pre/post-collapse gate.
2. `scripts/a7_verify.py` — G1–G10; the shape of a good gate.
3. `scripts/a8_reachability.py` + `data/holdout/a8_reachability.json` — the WCC measurement and its two guards (unreachable ⊇ edgeless; strictly larger).
4. `data/holdout/` — open `removed_edge_ids.csv` (head), `splits/`, `candidate_whitelist_reachable.csv`, `MANIFEST.json`.
5. Phase A STATUS §C-6 — the "edgeless has meant three different things" lineage note.

## Discrepancy callouts

- ⚠ **ED3 (recorded, still open): the ceiling order is reversed in prose.** The Phase D how-to says "23/16/20 per random/drug_cold/disease_cold"; the artifact (`a8_reachability.json`, `holdout_unreachable_by_split`) measures **random=20, drug_cold=16, disease_cold=23**. Consequence: the *headline* split carries the **largest** ceiling. The artifact wins.
- 🔴 **The README's "reachable whitelist (1,565)" is drugs, not diseases.** The phrasing sits next to disease-related items and is routinely misread; `candidate_whitelist_reachable.csv` is 1,565 candidate **drugs** (1,700 − 135).
- 🔴 **`a8_verify.py` G3 is vacuous.** It asserts no relation `startswith("DRG_DIS__")` — the *Neo4j underscore* spelling — in a file whose relations use the *canonical hyphen* spelling (`DRG-DIS__INDICATION`), so it can never fail regardless of leakage. Actual enforcement lives in `a8_emit_kge`'s Gates A/B and D1's absence assertion (M6). The spelling schism itself is M5's subject.

---

*Next: [M5 · The database, physically](M05-database-physically.md) — the four storage layers, composite relationship types, the hyphen/underscore schism, and the Neo4j operational footguns.*


---
---

# M5 · The database, physically — four storage layers, one graph

> **ReTraceRx walkthrough, module 5 of 12.** Prev: [M4 · Leakage, circularity, holdouts](M04-leakage-circularity-holdouts.md) · Next: [M6 · The KGE baseline](M06-kge-baseline.md).

---

## Big picture

"The database" is not one thing. It's a **four-layer stack**, each layer holding the same graph in the form one consumer needs — and each deliberately *lacking* what the others hold. Knowing which layer owns what answers most "where do I look?" questions:

| layer | form | job | holds that others don't |
|---|---|---|---|
| 1 | `data/okg_cache/` (gitignored) | pinned upstream snapshot | the 41 raw files, checksummed |
| 2 | `data/canon/` Parquet (gitignored, rebuilt) | canonical clean layer | **provenance** (`sources_direct/indirect`), full `properties_json`, `endpoint_key` |
| 3 | Neo4j store (`neo4j/data/` bind, gitignored) | traversal runtime | indexes, composite relationship TYPEs, the `_Meta` marker |
| 4 | `data/kge_triples.tsv` (gitignored) | embedding training input | nothing extra — triples only, by design |

Layers 2–4 are pure functions of layer 1 plus the committed decisions/manifests — that's what "reproducible from pinned inputs" means concretely.

## Concept 1: composite relationship types — and the spelling schism

Neo4j can index a relationship *type* but the unit of meaning is the (label, relation) *pair* (M3). So each pair becomes a composite type: `DRG-GEN` + `TARGET` → **`DRG_GEN__TARGET`**. `a3_common.composite_type()` builds it and asserts the invariants that make it parseable back into its halves (no label contains `_`, no relation contains `__`). 57 types in the full variant, **50** in the filtered one.

Here's the schism: **Cypher syntax can't tolerate a hyphen in a type name**, so Neo4j uses the underscore form (`DRG_DIS__INDICATION`), while the KGE TSV — built straight from the canonical label — keeps the **hyphen** (`DRG-DIS__INDICATION`). Same pair, two spellings, and they must never be cross-used: the Neo4j spelling matches nothing in PyKEEN's vocabulary and vice versa, *silently*. The frozen rule (D-D2, D-C2) is **derive the string per-consumer** — from `d1_meta.json` for the KGE side, via `c0_config.to_neo4j_type()` for the graph side — never hardcode either literal. This schism is also why `a8_verify`'s G3 is vacuous (M4) and why D1 *derives* its relation name and asserts it's absent from the mechanism triples.

## Concept 2: the Neo4j store is a lean runtime, not a second copy

Deliberate omissions and conventions (decisions D12–D17):

- **No provenance, no `properties_json`, no descriptions in Neo4j.** Nodes carry `id, label, id_prefix, name, inchi_key, umls_cui, symbol`; relationships carry `label, relation, undirected, endpoint_key`. Sources are joined back from layer 2 when evidence is serialized (M7). This also keeps the import single-line-per-row fast.
- **One constraint instead of ten**: every node gets its own label *plus* a shared `:Node` label, and uniqueness is declared once on `(n:Node) REQUIRE n.id IS UNIQUE` — proven *enforcing* by a duplicate-insert probe inside a rolled-back transaction (gate G-A3-5b), not just declared.
- **Deliberately no relationship property indexes** (E20): Neo4j 5 requires a type on such an index, and within a composite type `r.relation` is constant — the index is degenerate. Multi-type queries use type disjunction `[r:A|B|C]`, which is index-backed.
- **Undirected edges are stored once**, in whichever orientation the source used. The query convention is therefore **always `-[r]-`**, never `-[r]->` — a directed pattern silently misses half the graph. Gate G-A3-8 verifies this behavior explicitly.
- **Filtering is re-import, not delete-in-place** (D12): the filtered variant is a fresh offline `neo4j-admin database import full` from filtered CSVs (the anti-join happens in Polars on `endpoint_key`), so the store is a pure function of sha256-pinned inputs. A **`(:_Meta {singleton:true})`** node records variant, expected counts, and checksums; `a3_verify.py` cross-checks it (and on the filtered variant, asserts all 7 leakage types return zero — the seven `01N51` "type does not exist" warnings *are* the pass condition, not errors).

Numbers for the filtered store: 190,531 nodes / **21,733,867** relationships / 50 types; import peaked at 549 MiB and took ~44 s (the "raise heap to 8G before import" advice was never needed — the importer runs offline with its own budget; 4G/4G heap/page-cache is sufficient for queries after).

## Concept 3: container operations — the footguns

The container is **stock `neo4j:5-community`** (server 5.26.28) with **APOC 5.26.28** in a **host plugins bind** (`neo4j/plugins/`). That configuration is the survivor of a recorded saga: APOC 5.26.**2** crashed against the image's baked-in GDS (`commons-lang3` clash, E-B5), and the original container kept plugins in the container layer, so recreating it *lost APOC* (E-B6). Operational rules, all learned the hard way:

- The entrypoint **chowns `neo4j/import/` and `neo4j/plugins/` to uid 7474 on every start** — reclaim ownership (`sudo chown -R "$(id -u):$(id -g)" …`) before writing to either. **Never chown `neo4j/data/`** — the database must own it.
- `NEO4J_AUTH` sets the password **only on an empty data volume**; recreating the container against existing data won't reset credentials (`neo4j`/`retracerx`).
- Stop with `docker stop -t 120` (the 10 s default can kill a checkpoint mid-flush). There's no restart policy: after a host reboot, `docker start retracerx-neo4j`.
- Connect as `bolt://localhost:7687`, **not** `neo4j://`. `scripts/neo4j_env.sh` wraps all of this: starts the container, waits for Bolt (via an inline Python heredoc — needs the `neo4j` driver in whatever `python` is active), exports `NEO4J_*`, and prints APOC version + type count (expect 50) + the `_Meta` properties. It warns ("!!!") but never fails — the hard checks live in the verify scripts.
- GDS projections report **190,532** nodes — the extra one is `_Meta` (recorded, E30). Not drift.

## Technical detail: layer schemas at a glance

**Layer 2 nodes**: `id` (verbatim), `label`, derived `id_prefix/local/norm`, `name`, promoted keys (`inchi_key`, `umls_cui`, `symbol`), `umls_cui_xrefs`, `properties_json`, `src_file/src_checksum`. **Layer 2 edges**: `from, to, label, relation, undirected, endpoint_key` (U+241F), `sources_direct` (always a list — there is no `provided_by`), `sources_indirect`, `properties_json`. Two provenance caveats recorded for anyone tempted to weight by source: `sources_indirect` is empty on the two largest mechanism families (`ANA-GEN` 8.8M, `DRG-DRG` 1.3M), and `description` is NULL on all 190,531 nodes — the display surface is `name`.

**Layer 4**: tab-separated `head  relation  tail`, no header, hyphen-spelled composite relations, single orientation (symmetry is handled at training time via PyKEEN inverse triples — M6), self-loops dropped: **21,728,106** rows.

## Files to read

1. `scripts/a3_common.py` — `composite_type()` / `parse_composite()` and the strict manifest reader `pick()`.
2. `scripts/a3_import.sh` — the offline import flow, variant handling, `_Meta` write.
3. `scripts/a3_verify.py` — G-A3-1…9; note the duplicate-insert probe and the undirected-pattern check.
4. `scripts/neo4j_env.sh` — the operational wrapper; compare its warnings to the verify script's hard gates.
5. `scripts/a8_emit_kge.py` — layer 4's producer, with Gates A/B.

## Discrepancy callouts

- 🔴 **`b4_rank.py` hardcodes the hyphen literal the config layer forbids.** `c0_config` (D-C2) rules that the indication-relation string is *derived per consumer, never hardcoded* — yet `b4_rank.py:118` falls back to the literal `"DRG-DIS__INDICATION"` when `d1_meta.json` is missing. It happens to be the correct spelling for the KGE side, so it works — but it's exactly the pattern the decision register outlaws, and it would mask a missing/renamed meta file instead of failing loudly.
- ⚠ **The A0-era container runbooks are superseded** (Phase B §C-5, recorded): the current container is a stock-image recreation with a host plugins bind; any instruction assuming the original container or baked plugins is out of date.
- ⚠ **E30 (recorded):** 190,532 vs 190,531 nodes is the `_Meta` marker, not drift — flagged so nobody "fixes" it.

---

*Next: [M6 · The KGE baseline (D1/D2)](M06-kge-baseline.md) — the floor the agent is measured against, split-aware training-data assembly, and the two kinds of "unscoreable".*


---
---

# M6 · The KGE baseline (D1/D2) — the floor the agent is measured against

> **ReTraceRx walkthrough, module 6 of 12.** Prev: [M5 · The database, physically](M05-database-physically.md) · Next: [M7 · Retrieval & the contract](M07-retrieval-and-contract.md).

---

## Big picture

Before you can claim an LLM agent adds anything, you need the strongest *non-LLM* link predictor on the same data: a **knowledge-graph embedding (KGE)** model. For a life-sciences reader: a KGE learns a vector for every node and every relation such that true triples score higher than corrupted ones — RotatE, the model used here, represents each relation as a rotation in complex space. Trained on the graph plus known train-split indications, it can then score "drug X —INDICATION→ disease Y?" for any pair it has seen the entities of. It is the project's floor, and characterizing it honestly (it turns out to be *at chance* on the splits that matter — M10) is half the evaluation's meaning.

This phase runs **before Phase B** (M2's first inversion): the B4 ranker consumes the trained model as a feature.

## Concept 1: the controlled asymmetry — the KGE sees train indications, the agent sees none

The filtered graph has zero drug–disease edges (M4), so a KGE trained on it alone has no indication relation to learn. D1 therefore **reconstructs indications from the removal ledger** (`removed_edge_ids.csv`) and gives the model back *train-split-only* indications (decision D-D1). The agent's retrieval graph stays fully stripped. The asymmetry is fair by the only criterion that matters: **neither system ever sees a test pair.**

Assembly, per split: pull the 57,601 raw `DRG-DIS / INDICATION` rows from the ledger → apply the disease collapse **before** splitting (22 alternate ids rewritten, 41 duplicates merged → 57,560; skipping this would let a held-out pair re-enter training under an alternate disease id — the same leakage class A7's gate G5 guards) → exclude the split's test material → concatenate with the 21,728,106 mechanism triples.

## Concept 2: split-aware exclusion — "cold" means entity-level, not pair-level

What gets excluded from training differs by split, and getting this wrong quietly voids the zero-shot claim (erratum ED4):

- **random**: drop only the exact held-out (drug, disease) pairs — **693** indications removed.
- **drug_cold / disease_cold**: drop **every** indication touching a held-out drug / disease — **5,493 / 5,707** removed.

Pair-level exclusion on a cold split would leave relation-level signal about the held-out entity in training — the model would not be "cold" at all. The ~8× difference in removed edges *is* the zero-shot enforcement, visible in the meta files: train indications kept = 56,867 / 52,067 / 51,853 (random / drug_cold / disease_cold).

## Concept 3: transduction, inverses, and the two kinds of "unscoreable"

- **Transductive means vocabulary-bound**: a KGE can only score entities it saw in training. Test pairs whose drug or disease is absent from the training vocabulary can't be placed in the test factory at all: **5 / 13 / 1** pairs per split. This is a *different, smaller* set than the topological ceiling from M4 (**20 / 16 / 23** unreachable-drug pairs) — the transductive set is a strict subset, and the evaluation must apply the *A8* figure as the recall cap, identified by whitelist membership (D-D6). Same lesson as "edgeless": attach the scope to every count.
- **Inverse triples**: layer 4 stores undirected edges once (M5); symmetry is realized at train time with PyKEEN's `create_inverse_triples=True`. That's also what lets evaluation rank *drugs for a disease* — it uses the learned inverse of the indication relation. Hence the factories report **102 relations**: (50 mechanism + 1 indication) × 2.
- **One model per split, one provenance**: each split's model is trained from the D1-saved factories (`TriplesFactory.from_path_binary` — never rebuilt, or the entity map could shift under the test factory) and that single `trained_model.pkl` is *also* the `score_pair` tool B4 uses (D-D10). No second copy is ever trained.

## Technical detail

**The GD1 gate (4/4, per split)** — the pattern from M4 applied to training data: (1) zero held-out pairs in train (leakage); (2) `DRG-DIS__INDICATION` present in the relation vocabulary (learnable); (3) `21,728,106 + train_indications = train total`, exactly (no silent row loss on concat); (4) collapse applied before the split.

**Training config (`d2_train_kge.py`)**: RotatE, `embedding_dim=256`, Adam `lr=1e-3`, basic negative sampler (`num_negs_per_pos=1`), sLCWA regime, `random_seed=42`, CUDA. Early stopping on a **5,000-triple validation set carved from train** — manually, via `randperm` + `clone_and_exchange_triples(create_inverse_triples=True)`, because `TriplesFactory.split()` silently drops the inverse-triples flag (failure D2-1). Patience 3, checked every 10 epochs, `relative_delta=0.002` on MRR; checkpoints every 10 epochs; the saved model is the best-epoch weights. All three splits converged to loss ≈ 0.044; the cold splits took ~4–4.6 h each.

**What the pipeline's own metrics mean**: PyKEEN's built-in MRR/Hits are **smoke metrics** — they rank against all ~190k entities, unfiltered and unstratified — recorded in `d2_meta.json` as training health only (D-D11). The project number is D3/D4 (M10). The STATUS additionally warns the smoke rows aren't comparable across splits: `random`'s was recomputed on its 727 test triples, the cold splits' are the stopper's readings on their validation carve.

**Verification**: `d2_verify_ranking.py` is a plumbing check for one disease — head prediction via `predict_target(tail=disease, relation=IND)`, filtered to the 1,565 — proving the model, factory, and whitelist wire together before any real evaluation. `check_a8_reachability.py` exists as archaeology: D1 originally read a nonexistent key (`unreachable_positives`) from `a8_reachability.json`, which fell through to a **silent ceiling of 0** (ED2); the real key is `holdout_unreachable_by_split`, holding counts, not id lists.

## Files to read

1. `scripts/d1_assemble_kge_data.py` — relation derivation, collapse-before-split, split-aware exclusion, the GD1 assertions.
2. `artifacts/kge_data/<split>/d1_meta.json` — the per-split facts (indication counts, unscoreable pairs); the authoritative source for the relation string.
3. `scripts/d2_train_kge.py` — config, the validation carve, checkpointing.
4. `artifacts/kge_rotate_<split>/d2_meta.json` + `results.json` — what actually ran (see first callout).
5. `scripts/d2_verify_ranking.py` and `scripts/check_a8_reachability.py` — the plumbing checks.

## Discrepancy callouts

- 🔴 **The training script's defaults are not what was run.** `d2_train_kge.py` defaults to 50 epochs / batch 4,096; the shipped models were trained at **300 epochs / batch 8,192** (recorded only in `d2_meta.json`). Re-running with defaults will produce different (weaker) models than the committed artifacts while appearing to succeed. If you retrain, read `d2_meta.json` first and pass the real values.
- ⚠ **The `random` model is a checkpoint recovery** (failure D2-3, recorded): a save-time `NameError` struck *after* training finished; the model was rebuilt from the epoch-60 best checkpoint (`d2_meta.json` says `recovered_from`). Functionally equivalent, but its meta has a different shape than the other two — and the best-epoch for `disease_cold`/`drug_cold` was never transcribed ([U] in the STATUS; recoverable from the PyKEEN checkpoints if ever needed).
- ⚠ **The Phase D STATUS is a living doc with visible seams**: its D1 section says `drug_cold` was "not built (deferred, optional)" while its own D2/D3 tables include all three splits — `drug_cold` was built later, and the artifacts (`kge_rotate_drug_cold/`) are the proof. Trust the tree.
- ⚠ **ED2/ED3 (recorded)**: the wrong-accessor-key failure and the reversed ceiling order in prose both live here historically — covered in M4; `check_a8_reachability.py` is their fossil.

---

*Next: [M7 · Retrieval & the contract (B1–B7)](M07-retrieval-and-contract.md) — the three-layer linker, the 2-hop metapath and why 3-hop was intractable, the composite ranker, and the frozen contract v1.0.*


---
---

# M7 · Retrieval & the contract (B1–B7) — from a disease name to citable evidence

> **ReTraceRx walkthrough, module 7 of 12.** Prev: [M6 · The KGE baseline](M06-kge-baseline.md) · Next: [M8 · The agent & un-fakeable citations](M08-agent-and-citations.md).

---

## Big picture

Phase B turns free text ("type 2 diabetes") into a **retrieval contract**: a linked disease node, a ranked list of candidate drugs, and — the part everything downstream depends on — each candidate's supporting **paths**, serialized with deterministic IDs so a later citation can be verified byte-for-byte. The pipeline is linker → retriever → ranker → serializer, packaged as three tools the agent calls. Its honest self-measurement (B7) is also where the project's central limitation was first quantified: the pool contains the true drug for ~20–25% of reachable queries overall, and for **0%** of the genuinely novel ones.

## Concept 1: linking — escalate from cheap to clever, never guess silently

The linker resolves a mention to a `graph_id` in three layers, cheapest first (`b2_link.py`):

1. **Exact match** on a normalized surface, against an 83,347-surface dictionary built from 25,344 disease nodes (OBA excluded; broad/narrow/related synonyms deliberately dropped — they wreck precision; ambiguity fell 2,879 → 2,494 surfaces). The score encodes *provenance*: a name match (1.00) beats an exact-synonym match (0.98) beats a concept/SNOMED name (0.95).
2. **Fuzzy match** (rapidfuzz `token_sort_ratio` ≥ 90), score capped at 0.95 so it can never beat an exact hit.
3. **SapBERT/FAISS embeddings** — biomedical-entity BERT [CLS] vectors, L2-normalized in a flat inner-product index — for paraphrases ("sugar diabetes").

The crucial behavior: below the embedding threshold (0.85), the linker returns **`graph_id = None` plus ranked `alternatives`** — a disambiguation set, never a silent wrong link (D-B7). Confident links still carry near-ties (within 0.03) as alternatives. This propagates all the way to the UI, where "Which disease did you mean?" is a first-class outcome.

## Concept 2: retrieval — one metapath, a hub blacklist, and the measured 3-hop wall

The retriever (`b3_retrieve.py`) runs APOC `path.expandConfig` from the disease node: composite-type whitelist as the relationship filter with **no direction arrows** (undirected store, M5), `labelFilter '/DRG'` (paths must end on a drug), BFS, node-path uniqueness, terminus restricted to the 1,565 reachable whitelist, and **560 hub nodes blacklisted** (any intermediate with degree ≥ 3000 — promiscuous genes/anatomy; drugs and diseases are never blacklisted, since you must not remove the query or a potential answer). The live config (`data/retrieval/b3_metapath.json`) pins **`min_level: 2, max_level: 2`**, limit 500, timeout 90 s.

Two consequences:

- Although the config lists 27 relation types (including pathway/phenotype bridges), at exactly 2 hops the only path that can complete is **disease –ASSOCIATED_WITH– gene –(drug-gene relation)– drug**. The bridges would only matter at 3 hops.
- **3-hop was attempted and is intractable here, measured, not assumed**: 1,901 diseases have >1,000 gene associations, the third hop fans out combinatorially, and runs timed out past 90 s. A per-query "fall back to 2-hop when too big" was ruled out because dense diseases are the *majority*. `max_level 2` is a data-justified decision (D-B11), and 3-hop is the project's scoped next lever (M12).

## Concept 3: ranking and the contract — what a candidate carries

**Ranking (`b4_rank.py`)**: `score = W_kge·kge_norm + W_sup·support + W_spec·specificity`, with the **live weights 0.2 / 0.4 / 0.4** (`data/retrieval/b4_config.json` — KGE demoted after Phase D measured it at chance on disease_cold; see callouts). The components are biology-aware:

- `kge_norm`: the M6 model's raw scores, min-max normalized *within the disease's candidate pool*; a drug the KGE can't score gets **`null`, never 0** (0 silently sinks a candidate; null means "no score exists"), and the weights renormalize over the other two terms.
- `support`: the number of **distinct intermediate genes** (tuples), capped at 5 — "10 paths through 3 genes" counts as 3, de-inflating promiscuous multi-target drugs.
- `specificity`: inverse log-frequency of the path's **rarest** edge type (max, not mean — the mandatory, ubiquitous disease–gene terminus would otherwise dilute every path identically), with the four drug-handling ADME types (transporter/carrier/substrate/enzyme) penalized ×0.5.

Pruning keeps the top **20 candidates × 3 paths each** — a cap that matters later (M9's tail artifact).

**Serialization (`b5_serialize.py`)**: each path becomes `{path_id, triples, nl_evidence, sources}` where `path_id = "p_" + sha1(compact-canonical-JSON of the ordered triples)[:10]` — **the single shared function** (`compute_path_id`, D-B18) that Phase C imports and re-derives; triples run disease-first with composite relation types; `nl_evidence` is templated prose; `sources` is joined back from layer 2 (`canon_edges` `sources_direct`), since Neo4j carries no provenance (M5).

**The contract (v1.0, `docs/retrieval_contract_v1.md`)** is a *frozen interface*, not a discovered output format: `query_disease {text, graph_id, curie, link_score, alternatives[]}` + `candidates[]` pre-sorted by score (`rank == index+1`), each with the scoring components surfaced and its `paths`. Content (weights, K, phrasing) may change freely; any field add/remove/rename/retype requires a version bump. Phase C pins `contract_version == "1.0"`.

**The tools (`b6_tools.py`)**: `link_entity`, `retrieve_candidates` (returns a full contract; default k=20), `score_pair` — deterministic, memoized in-process, and every call appended to `logs/b6_calls.jsonl`. Cached objects are **read-only by convention** (D-B21); consumers deep-copy (M8).

## Technical detail: B7, the retrieval self-measurement

`b7_eval.py` measures retrieval alone, before any LLM — pool recall (true drug anywhere in the pool) and recall@K, over all positives and the reachable subset, plus the coverage ceiling:

| split | coverage ceiling | pool recall (reachable) | recall@20 (reachable) | median hit rank | 0-candidate diseases |
|---|---|---|---|---|---|
| random | 0.657 | 0.231 | 0.048 | 83 | 11 |
| disease_cold | 0.647 | 0.254 | 0.034 | 77 | 3 |
| drug_cold | 0.599 | 0.195 | 0.038 | 85 | 13 |

And the headline cut: **Stratum-A pool recall = 0.0 on all three splits.** The Phase B STATUS calls it the compounding pincer, disease_cold version: 784 positives → 33 graph-independent (circularity, −95.8%) → 4 whose true drug is even in the whitelist (−88%) → 2-hop retriever pools **0**. Every filter is individually justified; stacked, almost nothing novel remains findable. Two readings follow: ranking is strictly second-order (it cannot exceed the pool, and median hit rank ~80 says the composite buries true drugs anyway — a known open item, OB-2), and the only lever that can move Stratum-A off zero is retrieval depth, not any scorer.

## Files to read

1. `docs/retrieval_contract_v1.md` — the frozen semantics table is excellent; read the example with the first callout below in hand.
2. `scripts/b2_link.py` — the three-layer escalation and thresholds (L41–47).
3. `scripts/b3_retrieve.py` — the Cypher (L96–119) — plus `data/retrieval/b3_metapath.json` (the *live* config).
4. `scripts/b4_rank.py` + `data/retrieval/b4_config.json` — defaults vs live weights, null-KGE handling.
5. `scripts/b5_serialize.py` — `compute_path_id` (L38) and the sources join.
6. `data/retrieval/b7_disease_cold_metrics.json` — the measured ceiling.

## Discrepancy callouts

- 🔴 **The contract doc's worked example contradicts the shipped system three ways.** It shows (a) drug-first triples — real contracts are disease-first (D-B19); (b) relation names that **do not exist in this graph** (`AFFECTS`, `GENE_ASSOCIATED_WITH_CONDITION` — the very placeholders erratum E-B3 records as fictitious); and (c) `score = 0.6·kge + 0.3·support + 0.1·spec ("current MVP weights")` — the live weights are **0.2/0.4/0.4**, demoted precisely because the KGE measures at chance. The *semantics table and schema* are authoritative; the example is a fossil of the how-to era. Compounding it: `b4_rank.py`'s in-code defaults are also 0.6/0.3/0.1, so if `b4_config.json` ever went missing, scoring would silently revert to the stale weights.
- 🔴 **Nothing validates contracts against the shipped JSON Schema.** `retrieval_contract_v1.schema.json` exists and `jsonschema` is in the Phase-B lock, but no script calls it: `b5_serialize._assert_shape()` (keys + path_id re-derivation) runs only from B5's own CLI, not inside `b6.retrieve_candidates`, and `c0_preflight` merely checks the schema file's version constant. The contract is enforced by convention and by Phase C's verifier, not by the schema.
- ⚠ **E-B8 / OB-3 (recorded, still open): the silent-fallback hazard is still in the code.** If `b3_metapath.json` is missing or misplaced, `b3_retrieve.py` falls back to built-in placeholder relations and returns **0 candidates with no error** — indistinguishable from "disease has no candidates", and it has already caused two incidents. The STATUS queues removing the fallback (OB-3); it hasn't been removed. Until it is: a healthy retriever logs ~27 metapath types at startup, not 9, and any surprising zero-candidate result should be checked against this first (Phase C's OB-C6 makes the same point about "zero-candidate" abstentions).

---

*Next: [M8 · The agent & un-fakeable citations (C1–C4)](M08-agent-and-citations.md) — the fixed LangGraph plan, the guided-JSON schema that makes fabrication impossible, abstention, and the verifier.*


---
---

# M8 · The agent & un-fakeable citations (C1–C4) — the heart of the project

> **ReTraceRx walkthrough, module 8 of 12.** Prev: [M7 · Retrieval & the contract](M07-retrieval-and-contract.md) · Next: [M9 · Baselines, harness, calibration](M09-baselines-harness-calibration.md).

---

## Big picture

Everything before this module built evidence that can be cited; everything after measures the outcome. This module is the mechanism itself: an agent whose **citations cannot be fabricated because the decoder is grammatically incapable of emitting one**, plus a verifier that re-checks them anyway, plus the discipline of abstaining instead of inventing. Measured on the full holdout: **~7,300 picks, zero fabricated citations**, on every split.

## Concept 1: a fixed plan, not a ReAct loop — and one drug per call

`c2_agent.py` is a LangGraph `StateGraph`, but deliberately *not* an open tool-choosing loop: a fixed pipeline **link → retrieve → reason → verify → assemble**, with conditional edges that jump straight to `assemble` the moment any stage sets `abstain`. The docstring states why: *a fixed plan beats an open ReAct loop for a scored eval* — determinism and replayability over flexibility. The agent's job (its own words): **justify, re-order by faithful mechanistic support, demote unfaithful, abstain** — it structurally cannot recover a drug the 2-hop pool lacks.

Reasoning is **per-candidate** (top 10; D-C5): one small guided-JSON call per drug, batched to vLLM. Three reasons, each learned the hard way: a bounded per-drug object can't truncate (the earlier one-big-ranking-array design ran out of tokens mid-JSON — failure C1-1); the citation enum can be tightened to **that drug's own paths**; and one bad generation loses one drug, not the whole ranking.

## Concept 2: the schema is the faithfulness mechanism

`_build_candidate_prompt` (c2_agent.py:114–143) emits, per drug, this guided-decoding schema:

```python
"cited_path_ids": {"type": "array", "maxItems": 3,
                   "items": {"type": "string", "enum": path_ids}},   # THIS drug's paths only
"confidence":     {"type": "number"},
"supported":      {"type": "boolean"},
```

Three properties to internalize:

- **The enum is the wall.** `path_ids` holds only this candidate's retrieved paths, so the decoder cannot emit an invented ID *or another drug's real one*. Fabrication is prevented at token level, not filtered afterwards.
- **There is deliberately no free-text field.** xgrammar (and vLLM's guided decoding) enforce structure, enums, and `required` — but **not string `maxLength`** (erratum E-C4). An earlier unbounded `rationale` field ran to the token budget and truncated the JSON repeatedly; the fix was structural: no free text in any guided object (rationales were moved to a separate, non-fatal text path). A residue remains: downstream code still reads a `rationale` key that is now always empty.
- **An empty enum is invalid JSON Schema**, so a candidate with no paths is marked `supported=false` *without calling the model*.

Serving (`c1_reasoner.py`) hides two backends behind one `generate_json` interface: in-process transformers (xgrammar logits processor) and **vLLM** over HTTP — `temperature 0.0, top_p 1.0, seed 20260727`, `response_format: json_schema`, and `chat_template_kwargs: {enable_thinking: false}`, without which Qwen3.5 prefixes a "Thinking Process:" that breaks JSON (E-C5; also why the image is digest-pinned — `:latest` removed the old guided-decoding flag mid-project). Greedy + seed makes replays **byte-identical**, verified cross-process. Every generation is logged to `logs/c_reasoner_calls.jsonl`.

## Concept 3: abstention and the verifier

**Three abstention triggers**, in pipeline order: (1) the link is too weak (no confident `graph_id`, best alternative < 0.5); (2) zero retrieved candidates; (3) **no candidate came back `supported`** — the agent found evidence for nothing and says so. An abstention returns an empty ranking plus a reason string. (Those exact strings turn out to be load-bearing — M9.)

**The verifier is defense-in-depth, not the gate.** `c3_verify.verify_citations` declares a citation real iff the `path_id` is among the retrieved paths **and** `compute_path_id(p["triples"])` re-derives to the same ID — the shared B5 function, imported, never reimplemented (D-B18). Note what this is: a *consistency check against the retrieved contract*, not a graph query. The only live-graph check is `sampled_graph_assert`: shuffle all paths (seed 20260727), sample 25%, and `MATCH` each triple **undirected** against Neo4j, raising on any miss — this is what catches a hypothetical denormalized cache that hashes correctly but isn't real edges. In `c2_agent`, a minimal local `_verify_entry` is **shadowed by the canonical C3 verifier via a try/except import**, so the agent and the ungrounded baseline are scored by identical code. A pick is `faithful = (≥1 verified citation) AND supported`.

**The two unfaithfulness species** (`c3_faithfulness_eval.py`): `unsupported` — the model itself said no (a *calibration* signal), vs `citation_failure` — claimed support with no verifiable citation (a *verifier catch*, i.e. actual fabrication). The headline result, full holdout, per split:

| split | diseases | picks | pick-hallucination (95% CI) | unsupported | **citation_failure** | abstentions |
|---|---|---|---|---|---|---|
| disease_cold | 134 | 1,290 | 0.2465 [0.206, 0.289] | 314 | **0** | 3 |
| random | 295 | 2,733 | 0.2316 [0.204, 0.260] | 634 | **0** | 17 |
| drug_cold | 353 | 3,281 | 0.2564 [0.229, 0.284] | 843 | **0** | 21 |

The ~0.25 "unfaithful" rate is entirely the model declining to vouch — the correct headline is "**0 fabricated citations**," never "25% unfaithful." The ungrounded baseline's 1.0 is definitional (M1). The eval runs the *full* holdout by design (an earlier version computed its own recovery on a 10-disease sample — a parallel-eval-path violation, rewritten; E-C7) and spot-checks graph integrity on 5 diseases before starting.

## Technical detail: assembly and the harness adapter

`assemble_node` orders the final ranking: **faithful picks by confidence (desc) → unfaithful picks → the rest of the retrieved pool in B4 order** (kept for recall). The result object carries `abstain/abstain_reason`, the per-pick verification details (`cited_path_ids`, `hallucinated_path_ids`, `confidence`, `supported`, `faithful`), and counts. `run_agent(disease_graph_id=…, split=…, mode=…)` is the entry point (`e2_api` imports it directly); a `GroundedAgentRanker` adapter exposes `rank(disease, universe)` for the evaluation harness — superseded by the one in `c5_rankers.py` (M9).

## Files to read

1. `scripts/c2_agent.py` — all 323 lines; start with the docstring, then `_build_candidate_prompt`, then the node functions in order.
2. `scripts/c3_verify.py` — `verify_citations`, `score_system`, `sampled_graph_assert`.
3. `scripts/c1_reasoner.py` — the backend seam; compare `TransformersReasoner` and `VLLMReasoner` request shapes.
4. `scripts/c3_faithfulness_eval.py` — the definitions (~L112) and the bootstrap.
5. `scripts/c1_smoke_reasoner.py`, `c2_smoke_agent.py` — the determinism and enum smoke tests.

## Discrepancy callouts

- 🔴 **"Undirected handled inside `compute_path_id`" is false.** Both `c2_agent.py` (docstring, ~L29) and `c3_verify.py` (~L11) claim the shared hash handles undirectedness (citing D-B18/B19). It doesn't — `compute_path_id` is a plain SHA-1 of the ordered canonical JSON with no orientation logic. Verification works because the ID is re-derived from the *retrieved* triples (identical bytes in → identical hash out); only `sampled_graph_assert` matches undirected, against the live graph. This matters the day anyone verifies paths from a *second* source (a cache, a 3-hop retriever, a re-serialization): triples stored in the opposite orientation would hash differently and make **real paths look fabricated**. The decision register (D-B19) says "verifier matches UNDIRECTED"; the implementation realizes that only in the sampled graph check.
- 🔴 **The agent's `mode` argument never reaches retrieval.** `run_agent(..., mode=)` flows into `retrieve_node`, which passes kwargs by introspection (`_call_with_supported`) — and `b6.retrieve_candidates` has no `mode` parameter, so it's silently dropped. Retrieval is identical in `plus_true` and `whitelist` runs; the modes differ only in the harness's candidate universe (M9). Benign today (and the agent's per-(disease, split) cache is *reused* across modes, consistently), but a trap for anyone who assumes mode-aware retrieval exists because the signature advertises it.
- ⚠ **The truncation saga is recorded** (E-C4 / C1-1) and is why the schema has no free-text field — if you add one back, you are re-opening a closed failure class. Rationale generation belongs on the separate text path.

---

*Next: [M9 · Baselines, harness discipline, calibration (C5–C8)](M09-baselines-harness-calibration.md) — one metric engine with pluggable rankers, the ungrounded baseline, the top-20 tail artifact, and what the 0.99 AUROC does and doesn't mean.*


---
---

# M9 · Baselines, harness discipline, calibration (C5–C8) — proving five systems were measured identically

> **ReTraceRx walkthrough, module 9 of 12.** Prev: [M8 · The agent & un-fakeable citations](M08-agent-and-citations.md) · Next: [M10 · The evaluation matrix](M10-evaluation-matrix.md).

---

## Big picture

An ablation is only as good as the guarantee that every system saw identical data. This project makes that guarantee **structural**: one metric engine owns the holdout, the candidate universe, the strata, and the filtering; each system is reduced to a single function, `rank(disease, universe) → best-first drug ids`. A ranker *cannot* diverge the metric. The proof that the refactor is faithful: the KGE ranker reproduces the standalone D3 evaluation **to the digit**, and a seeded mock ranker reproduces the chance floor.

## Concept 1: the harness is frozen; Phase C injects into it

`d4_harness.py` is a **frozen Phase D artifact** — it ships with the KGE and mock rankers working and the LLM rankers as `NotImplementedError` stubs. Phase C does not edit it (D-C9: *C consumes D, never the reverse*; editing would void the reproduces-D3 guarantee). Instead, `c5_run.py` does `import d4_harness as H`, overwrites entries in `H.RANKERS` with the real classes from `c5_rankers.py`, and calls `H.main()`. Three injected systems:

- **`grounded_agent`** — wraps `run_agent`; abstention returns `[]`, which the harness scores as a miss (an honest one; abstention is tracked separately by C8).
- **`ungrounded_llm`** — the same Qwen model with **no graph** (`c6_ungrounded.py`): guided to emit drug *names*, which are mapped to whitelist IDs (exact match, then rapidfuzz `WRatio ≥ 90`). It always answers, never cites — pick-hallucination 1.0 *by construction*. (A second variant, `run_ungrounded_pool`, sees the retrieved drug names but no paths — the "fair middle" the API's contrast view uses.)
- **`graph_rag`** — the retrieved pool in B4 order with **no LLM at all** (D-C12). This is the fair within-pool baseline: agent-vs-graph_rag isolates exactly what LLM re-ranking adds, on the same pool.

Every ranker ends with `_cover()`: its ordering restricted to the universe, then the **unranked remainder appended in sorted order** — a deterministic full permutation, so ranks replay exactly.

## Concept 2: two universes, one artifact to beware

- **`plus_true`** (capability): universe = the 1,565 whitelist ∪ {the true drug}. Asks "can the system rank the true drug above 1,565 distractors?" — and keeps Stratum A at a usable n (24–38), since ~84% of novel true drugs aren't whitelist members.
- **`whitelist`** (deployment): universe = the 1,565 only. Asks "what could a fixed-shortlist product recover?" — with an explicit coverage ceiling. Its Stratum-A cells have n = 4–6 and are **never quoted as point estimates** (D-D21).

The two answer different questions and are **never averaged** (D-D14). Now the artifact (erratum E-C8): the agent reasons over its top-20 retrieved pool and `_cover` sorts the remaining ~1,545 drugs **alphabetically**. Full-universe MRR therefore punishes the agent for a tail it never ranked — an early pooled comparison made it look like "KGE beats grounding" purely through tail placement. The valid recovery comparisons are *within-pool* (agent vs graph_rag) and *Stratum-A paired* (M10). Recovery matching itself is done on **InChIKey**, not raw node ids, because 28 of the 1,565 are DrugBank colon-form ids while the holdout is 100% ChEMBL (D-C10 — and never normalize the colons: the colon form *is* the graph key for those nodes).

## Concept 3: calibration that knows its own limits (C8)

`c8_calibration_eval.py` measures the *decline* behavior: abstention rate by cause, **confident-invention** (`supported` but not faithful — the dangerous quadrant), and AUROC of the model's stated confidence against faithfulness (a hand-written Mann-Whitney with tie handling; 5 reliability bins):

| split | abstain rate | causes | confident-invention | AUROC(conf→faithful) | mean conf faithful / unfaithful |
|---|---|---|---|---|---|
| disease_cold | 0.0224 | zero_candidate 3 | **0** | 0.9924 | 0.756 / 0.101 |
| random | 0.0576 | zero_candidate 11 · no_faithful_support 6 | **0** | 0.9879 | 0.733 / 0.119 |
| drug_cold | 0.0595 | zero_candidate 13 · no_faithful_support 8 | **0** | 0.9900 | 0.737 / 0.116 |

Reliability is monotone (low-confidence bins ~0% faithful, high ~100%); the ungrounded baseline abstains 0% (always answers). **The caveat the code itself states** (and the report repeats): under guided decoding `faithful ≈ supported`, and confidence is emitted *alongside* the support decision — so AUROC ≈ 0.99 measures the agent's **self-consistency with its own support call**, a trustworthy decline signal, *not* calibration to clinical ground truth. There is no self-consistency *sampling* here either — decoding is greedy; "self-consistency" names what is measured, not a sampling method. `--reaggregate` recomputes from the per-pick dump without re-running the agent (and reproduces byte-identically — determinism doing real work).

## Technical detail

- **The per-query long table is the shared substrate** (D-D17): every run appends rows `(ranker, split, candidate_mode, disease, drug, stratum, rank)` to `artifacts/d4_harness/d4_perquery_<ranker>_<mode>.csv`. D6/D7/D8 and the paired tests are straight reads of this one schema — no per-system metric code anywhere.
- **Agent results are cached per (disease, split) and reused across both modes** — consistent because retrieval is mode-blind anyway (M8's second callout).
- **Pseudo-scores**: non-KGE systems emit no calibrated score, so any AUROC-style use takes `1/rank`, one convention for all (D-C11) — using the agent's confidence would be asymmetric (ungrounded has none).
- **Known operational trap (recorded, C5-1)**: the per-query CSV name carries ranker and mode but **not split** — split is a column. Run all splits in one invocation (`--splits a b c`); re-running a single split overwrites the file.

## Files to read

1. `scripts/d4_harness.py` — `evaluate()` and `KGERanker`/`MockRanker`; notice the stubs for the LLM rankers.
2. `scripts/c5_run.py` — eight lines that explain the whole dependency discipline.
3. `scripts/c5_rankers.py` — `_cover()`, the caching, `pseudo_scores`.
4. `scripts/c6_ungrounded.py` — both variants and the name→ID mapping.
5. `scripts/c8_calibration_eval.py` — the cause classifier (~L56) and the AUROC (~L67).

## Discrepancy callouts

- 🔴 **C8 classifies abstention causes by substring-matching the agent's reason strings.** `c2_agent` writes free-text `abstain_reason` messages; `c8_calibration_eval.py` buckets them (`zero_candidate`, `no_faithful_support`, `link_fail`) by matching substrings of those messages. Reword an abstain message in the agent and the calibration breakdown silently misclassifies. If you touch `c2_agent`'s abstention strings, grep c8 first — or better, refactor to an enum field.
- 🔴 **`paired_summary.csv` has no producer in the tree.** `c5_paired_delta.py` computes paired deltas but only **prints** them; nothing writes `data/phaseC/paired/paired_summary.csv` — yet `e0_config` points at it and `e0_preflight` gates on it as a **HARD** check, and the report quotes it. The committed CSV was evidently assembled outside the surviving scripts (likely a casualty of the repo flattening, M2). Reproducing it today means re-running `c5_paired_delta` per (split, baseline) and re-tabulating by hand.
- 🔴 **Stratum-A n differs between B7 and the harness.** `b7_stratumA.py` / the Phase B STATUS report n = 38/33/26 (random/disease_cold/drug_cold); the harness and everything downstream use **38/31/24**. Same concept ("graph-independent"), two operationalizations at different pipeline points (B7's retrieval-side cut vs the harness's post-resolution strata). The canonical numbers are the harness's; don't mix the two when quoting.
- ⚠ **E-C8 (recorded)**: never compare agent-vs-KGE on the full universe — the alphabetical-tail artifact. Within-pool or paired Stratum-A only.

---

*Next: [M10 · The evaluation matrix (D3–D8)](M10-evaluation-matrix.md) — the results themselves: why "everything ≈ chance on novel pairs" is the finding, degenerate significance, discrimination at chance, and the error taxonomy.*


---
---

# M10 · The evaluation matrix (D3–D8) — what the numbers honestly say

> **ReTraceRx walkthrough, module 10 of 12.** Prev: [M9 · Baselines, harness, calibration](M09-baselines-harness-calibration.md) · Next: [M11 · Serving & demo](M11-serving-and-demo.md).

---

## Big picture

This is where the project's intellectual honesty pays out. The matrix (systems × splits × strata × modes) could have been reported as "the agent matches a strong KGE baseline" — instead it is reported as what it is: **on novel (Stratum-A) recovery, every system is statistically indistinguishable from every other, and from chance**; the KGE can't even tell trial failures from approvals (discrimination at chance); and the differentiation between systems lives *entirely* in faithfulness and abstention (M8–M9). The finding is the diagnosis, and the statistics are built to prevent over-claiming in either direction.

## Concept 1: how a recovery number is actually computed (D3)

For each held-out disease, score every candidate (for the KGE: head prediction via the learned inverse of the indication relation), restrict to the mode's universe, then apply the **filtered ranking protocol**: remove *other known-true drugs* for that disease (the stripped indication edges ∪ this split's positives) before reading the true drug's rank — a correct-but-different drug must not push the target down. Report Hits@1/3/10 and MRR (a miss counts as 0) **per stratum**, with a reconciliation gate: A + B + C_unreachable + C_not_candidate = total positives, and the Stratum-C checksum counts **distinct drugs** against A8's figure (an earlier version compared pairs to drug-counts and falsely failed — erratum ED8; granularity is itself a fact to track).

The D3 ↔ D4 relationship is the integrity proof from M9: the harness reproduces D3 to the digit. One recorded subtlety (ED9): D3's own `known` filter is *mutated across splits* if you run several splits in one process — the harness fixed this with a per-split copy; the D3-side confirmation re-run is still deferred (non-adverse: the leak could only remove competitors, never the target).

## Concept 2: the recovery result, and how not to over-read it

**Stratum-A `plus_true` MRR** (95% bootstrap CIs, 2,000 resamples, seed 20260727):

| system | disease_cold (n=31) | random (n=38) | drug_cold (n=24) |
|---|---|---|---|
| grounded agent | 0.0018 [0.0012, 0.0026] | 0.0285 [0.0018, 0.0814] | 0.0051 [0.0024, 0.0095] |
| KGE (RotatE) | 0.0036 [0.0015, 0.0066] | 0.0282 [0.0045, 0.0612] | 0.0111 [0.0028, 0.0226] |
| graph-RAG | 0.0019 | 0.0110 | 0.0052 |
| ungrounded LLM | 0.0020 | 0.0287 | 0.0082 |
| mock (chance) | 0.0033 | 0.0040 | 0.0014 |

Every cell sits in the same near-zero band; on the zero-shot disease_cold split, every system's Stratum-A Hits@10 is exactly **0**. Three statistical disciplines keep this honest:

- **Bootstrap the per-query values, never the aggregate** (D-D21) — and never quote the `whitelist` Stratum-A cells (n = 4–6; CIs span most of the achievable range) as point estimates.
- **Paired deltas on identical query indices** (D-D22) isolate the system effect: agent − KGE, agent − graph_rag, agent − ungrounded. Every non-degenerate CI includes 0.
- **Recognize degenerate significance.** Two agent-vs-ungrounded cells have CIs excluding 0 at |ΔMRR| ≈ 0.0001–0.0002 with **zero discordant pairs** — both systems miss everything, and the "difference" is only *where in the alphabetical deep tail* each buries the unrecovered drug. Reported as artifacts, not effects. (The lone directional hint anywhere: on `random`, agent vs graph_rag ΔMRR +0.0175 — LLM re-ranking lifting the true drug within the shared pool — but the CI grazes 0 with discordance 1. Underpowered, noted, not claimed.)

The paired machinery also supports the **"don't enlarge the holdout" conclusion** (C-8): zero discordance at every k means there is no signal to power — a bigger n would only tighten a CI around zero. The ceiling is retrieval, and the lever is 3-hop.

## Concept 3: discrimination and the error taxonomy

**D5b — true-negative discrimination.** Against the frozen per-split holdout negatives (random 319 / disease_cold 208 / drug_cold 323 — the pre-resolved, split-scoped sets, deliberately *not* A5's broader 2,212), the KGE scores positives vs trial failures with `score_hrt` on the forward indication relation. Result: **AUROC 0.437–0.540, every 95% CI includes 0.5** — chance, on every split and stratum. Because the reachable holdouts are *positive-heavy* (prevalence 0.69–0.78), AUPRC is read only against its prevalence baseline — and on the honest `A_only` stratum it sits at or below prevalence. No precision signal either. This is why B4 demoted the KGE weight (M7).

**D8 — error taxonomy.** Misses decompose into the structural ceiling (unreachable pairs — a data property) and ranking misses; the agent adds an explicit **abstention** bucket (2–6%); retrieval/reasoning/hallucination buckets are N/A for the KGE by construction (it ranks the whole pool — every reachable error is a ranking miss). The measured shape: deep misses dominate (the 101+ rank band holds ~85–100% of ranking misses vs 2–3 near-misses at 11–50) — **weak global signal, not top-k miscalibration**; re-ranking the top 50 wouldn't help. But see the first callout: the D8 code and artifacts are gone from the tree.

## Technical detail

- `d7_bootstrap_ci.py`: loads *all* `d4_perquery_*.csv`, dedupes, computes per-query RR + hit indicators, resamples with one shared index per iteration (N_BOOT=2,000, seed 20260727), writes `d7_percell_ci.csv`; paired mode resamples the same indices for both systems. The shipped paired JSONs cover agent-vs-KGE, agent-vs-ungrounded, and KGE-vs-mock (where `random`/`drug_cold` exclude 0 but `disease_cold` does not — the KGE is genuinely ≈ chance on the zero-shot split, which is the floor the agent "must beat" and doesn't need to).
- `d5b_auroc_kge.py`: vocabulary-missing pairs dropped and counted; 2,000-iteration bootstrap per pair (seed 0 — the one bootstrap not on 20260727); emits `full_AB` and `A_only`.
- Where everything lands: `artifacts/d3_eval/`, `artifacts/d4_harness/`, `artifacts/d5_discrimination/`, `artifacts/d7_stats/`, `data/phaseC/paired/`.

## Files to read

1. `scripts/d3_evaluate_kge.py` — the filtered protocol, strata, reconciliation (and remember it's secretly a library, M2).
2. `scripts/d7_bootstrap_ci.py` — per-query bootstrap + paired delta mechanics.
3. `scripts/d5b_auroc_kge.py` + `artifacts/d5_discrimination/d5b_discrimination_disease_cold.json`.
4. `artifacts/d7_stats/d7_percell_ci.csv` — the full matrix with CIs; report §8 reads straight off it.
5. `scripts/c5_paired_delta.py` — the Stratum-A paired test (reciprocal-rank bootstrap + exact McNemar).

## Discrepancy callouts

- 🔴 **D8 is documented but absent.** The Phase D STATUS lists `scripts/d8_error_analysis.py` and `artifacts/d8_error/{d8_ranking_miss_by_stratum.csv, d8_ceiling_buckets.csv, d8_error_summary.json}` as complete deliverables (with measured results quoted above), and the README's layout line says "D8 errors" — but **no `d8_*` script or artifact exists in the tree** (verified). Same flattening-casualty family as the missing `paired_summary.csv` producer (M9) and the C7/stretch files (M2). The D8 *numbers* survive only in the STATUS document.
- 🔴 **The agent-vs-graph_rag paired JSON is also missing**: `artifacts/d7_stats/` holds agent-vs-KGE, agent-vs-ungrounded, and KGE-vs-mock, but the agent-vs-graph_rag deltas quoted in the report exist only in `paired_summary.csv` — the file with no producer (M9). The report's paired table is thus only partially reproducible from committed code + artifacts.
- ⚠ **ED9 (recorded, open)**: the D3 cross-split `known`-filter mutation — harness-side fixed, D3-side confirmation re-run still deferred. Non-adverse by analysis, but if you ever re-run D3 standalone, do it **one split per process**.
- ⚠ **ED10 (recorded, open)**: the `random`/`drug_cold` negative counts (319/323) are unconfirmed provenance (only disease_cold's 208 matches the frozen-bundle listing). The qualitative D5b result is robust to this; confirm before quoting AUROC denominators.

---

*Next: [M11 · Serving & demo (E)](M11-serving-and-demo.md) — the gate chain, the two containers, the API, the evidence-subgraph UI, and the largest cluster of unrecorded discrepancies in the repo.*


---
---

# M11 · Serving & demo (Phase E) — the stack, the gates, and the demo's two faces

> **ReTraceRx walkthrough, module 11 of 12.** Prev: [M10 · The evaluation matrix](M10-evaluation-matrix.md) · Next: [M12 · Discrepancy register & extension map](M12-register-and-extensions.md).

---

## Big picture

Phase E turns the pipeline into a runnable thing: **two containers** (Neo4j with the filtered graph + APOC; vLLM serving Qwen3.5-9B FP16 under a digest pin) plus a **host application** — a FastAPI service that imports the agent *in-process*, and a Streamlit explorer that talks to it over HTTP. The demo has two faces: an **evidence-subgraph explorer** (disease → ranked candidates → cited paths rendered as an interactive subgraph beside the triples and sources, with disambiguation and abstention as first-class outcomes) and a **grounded-vs-ungrounded contrast** (the same disease with and without the graph — verifiable citations vs confident zero-citation answers).

Fair warning: this phase carries the repo's **largest cluster of unrecorded discrepancies**, because the cleanup commits that removed the report also removed working files the scripts still reference.

## Concept 1: the gate chain — Phase A's discipline, applied to deployment

Deployment is gated the same way data was:

1. **`e0_preflight.py`** — the *input* gate: 43 checks, file-and-shape only, no model loads (it's stdlib-importable on purpose, so it runs before the venv is even complete). HARD checks include: contract docs present and versioned; `compute_path_id` and the four b6 tools exist (by regex — see callouts); whitelist CSV has exactly 1,565 rows; per-split KGE model + meta + holdout positives exist; Neo4j binds + APOC present; the serve script carries a `vllm/vllm-openai@sha256:` digest; `nvidia-smi` reports ≥ 22,000 MiB; the C3/C8 dashboard inputs exist for every split. The committed run (`data/phaseE/e0_preflight.json`) passed: 0 hard, 4 soft.
2. **`e1_up.sh`** — bring-up (but see the first callout).
3. **`e1_healthcheck.py`** — the *live* gate (committed run: 11/11): the served model identifies as Qwen3.5-9B (read from `/v1/models`' `root` field, since the id is renamed to `reasoner`); a guided-JSON request parses and contains no "Thinking Process"; **two identical calls return byte-identical text** — determinism verified live, not assumed; Neo4j answers over Bolt, `apoc.version()` works, and the leakage probe `MATCH ()-[r:DRG_DIS__INDICATION]-() RETURN count(r)` returns **0** (the filtered-variant assertion, now enforced at serve time too); GPU ≥ 22,000 MiB total with ≥ 3.0 GB free for KV-cache.

`e0_config.py` is the Phase-E single source of truth (ports 8000/7687/7474/8080/8501; GPU budget facts: 18.1 GB FP16 weights resident, ≥3 GB KV headroom; the leakage probe label; `HEADLINE_SPLIT = disease_cold`). Characteristically, it *derives* rather than hardcodes where it can: `resolve_vllm_image()/api_key()/served_model_name()` regex-parse the serve script, so the script stays the one place the digest lives.

## Concept 2: the stack as it actually runs

- **vLLM**: `c1_serve_vllm_fp16.sh` does a raw `docker run -d --rm --name retracerx-vllm` — digest-pinned image, `--served-model-name reasoner --dtype float16 --max-model-len 8192 --seed 20260727 --gpu-memory-utilization 0.90 --enable-prefix-caching`, API key from `VLLM_API_KEY` (default `retracerx-local`), HF cache mounted. Clients reach `http://localhost:8000/v1` as model **`reasoner`** with a Bearer key.
- **Neo4j**: the container from M5, *assumed to already exist* — `neo4j_env.sh` only `docker start`s it, waits for Bolt, exports `NEO4J_*`, and prints (never fails on) APOC version, the 50-type count, and the `_Meta` marker.
- **Host app**: `uvicorn e2_api:app --port 8080` (run from `scripts/` or with it on `PYTHONPATH`) and `streamlit run scripts/e4_ui.py --server.port 8501`. Over SSH: forward 8080 and 8501. The API is deliberately local-only — no auth, no CORS, bind 127.0.0.1.

## Concept 3: the API and the UI carry the semantics through

**`e2_api.py`** imports `run_agent`, `run_ungrounded`, `run_ungrounded_pool`, and `b6_tools` directly — the service is the agent, not a proxy. Endpoints: `GET /health` (backend/model/warnings), `POST /link`, `POST /contract` (link-if-needed + raw contract; 422 on an unconfident link), `POST /repurpose` (grounded or ungrounded `free`/`pool` variants, `split`, `mode` = `whitelist` default or `plus_true`, `top_k`). Design notes that reflect the whole project's values: a **low-confidence link returns `needs_disambiguation` + alternatives** rather than guessing; **abstention passes through untouched** (`{abstain, abstain_reason}`); blocking work runs in a thread pool with a 180 s timeout → 504; results are **deep-copied so the b6 in-process caches stay read-only** (D-B21 enforced at the API layer); startup warms the agent once on type 2 diabetes. Drug names are joined on from the whitelist CSV for display.

**`e4_ui.py`** never imports the agent — pure HTTP client, `st.cache_data` everywhere (safe *because* responses are deterministic). Flow: `/link` → disambiguation buttons if no `graph_id` → grounded `/repurpose` + `/contract` → build a `path_id → path` lookup (this is how the agent's `cited_path_ids` become displayable evidence) → per candidate, a badge: **"verified citations"** (faithful), **"fabricated citation caught"** (`hallucinated_path_ids` non-empty — structurally shouldn't occur; the UI would surface a verifier catch), or **"abstained at pick"** — plus a pyvis subgraph of the cited paths (node types guessed from id prefixes: MONDO→disease, ENSG→gene, CHEMBL/DRUGBANK→drug) beside the `nl_evidence`, triples, and source chips. A toggle fetches the ungrounded `free` ranking, each pick marked "0 citations".

## Files to read

1. `scripts/e0_config.py` — read top to bottom; it's the map of everything Phase E touches.
2. `scripts/e0_preflight.py` and `scripts/e1_healthcheck.py` — the two gates; note which checks are HARD vs SOFT.
3. `scripts/e2_api.py` — `_call`, the `Req` model, the dispatch in `/repurpose`.
4. `scripts/e4_ui.py` — the contract-join that turns citations into evidence panels.
5. `scripts/c1_serve_vllm_fp16.sh`, `scripts/serve_env.sh`, `scripts/neo4j_env.sh` — the operational truth (vs `e1_up.sh`'s aspiration).

## Discrepancy callouts

- 🔴 **`e1_up.sh` cannot run as committed.** It invokes `docker compose -f scripts/docker-compose.phaseE.yml up`, and **the compose file is not in the tree** (README references it too). `e5_dashboard.py` and `e6_pick_demos.py` are likewise README-documented (the demo-disease picker even has a worked command line) but **absent**. The stack that actually works is plain `docker run` via `c1_serve_vllm_fp16.sh` + `neo4j_env.sh`. Same cleanup-commit family as the missing report, D8, and `paired_summary.csv` producer.
- 🔴 **`e1_up.sh`'s "next steps" are wrong even where it would run**: it prints `uvicorn api.main:app` and `streamlit run ui/app.py` — neither exists; the real entry points are `e2_api:app` and `scripts/e4_ui.py`.
- 🔴 **Env-var name mismatch**: `e0_config.py` reads `NEO4J_PASS`; `neo4j_env.sh` exports `NEO4J_PASSWORD`. It works only because both default to `retracerx` — set a non-default password via the env script and `e0_config` silently keeps the default.
- 🔴 **The readiness probe ignores the API key**: `e1_up.sh` polls `/v1/models` with no Authorization header, so against the key-protected server it 401s until the 120×5 s timeout — the stack can be healthy and the probe still "fail".
- 🔴 **`--rm` vs `docker start`**: the vLLM container is run with `--rm`, so once stopped it's deleted — `serve_env.sh`'s recovery path (`docker start retracerx-vllm`) can never work; you must re-run the serve script (which needs `HF_TOKEN` and a populated HF cache).
- 🔴 **Dead code in the serve script**: `IMAGE` is assigned twice (the digest line wins), `BACKEND=xgrammar` is computed and never passed, and the usage comment cites the pre-flattening `phaseC/stretch/S1_serving/` path.
- ⚠ **Credentials are hardcoded by design but worth knowing**: vLLM key `retracerx-local` and Neo4j `neo4j/retracerx` appear in multiple scripts; fine for a localhost demo, not for anything exposed.
- ⚠ **The UI always runs in `whitelist` mode** (it never sends `mode`, and the API defaults to `whitelist`): the demo answers the *deployment* question, while the report's headline capability numbers are `plus_true`. Not a bug — but know which question the demo is answering. Also minor: `e0_preflight` checks code by regex (e.g. "does `b5_serialize.py` contain `def compute_path_id`"), not by import — renames pass, behavioral breaks don't fail it.

---

*Next (final): [M12 · Discrepancy register & extension map](M12-register-and-extensions.md) — every ⚠/🔴 in one table with severity, the recommended reading order, and what 3-hop retrieval would actually touch.*


---
---

# M12 · Discrepancy register & extension map — closing the tour

> **ReTraceRx walkthrough, module 12 of 12.** Prev: [M11 · Serving & demo](M11-serving-and-demo.md) · Index: [M0 · Orientation](M00-orientation.md).

---

## Big picture

Two closing questions: **what can you trust, and what would you build next?** The short answers: trust anything a gate measured (manifests, verify outputs, the determinism machinery — these held up everywhere this walkthrough checked); verify before relying on anything in the *missing-file families* or the *stale-example family* below. And the one extension the whole project points at is 3-hop retrieval — the only lever that can move novel recovery off zero.

## The consolidated register

### Group A — gaps that block reproduction or deployment (fix first)

| # | finding | where | suggested fix |
|---|---|---|---|
| A1 | 🔴 `data/phaseC/paired/paired_summary.csv` **has no producer in the tree** — `c5_paired_delta.py` only prints; yet `e0_preflight` gates on the file (HARD) and the report quotes it | M9 | write a small driver that loops `c5_paired_delta` over (split, baseline) and emits the CSV |
| A2 | 🔴 **D8 error analysis is documented but absent**: no `d8_error_analysis.py`, no `artifacts/d8_error/`; its results survive only in the Phase D STATUS. The agent-vs-graph_rag paired JSON is missing from `d7_stats/` too | M10 | recover from git history if it ever was committed; else re-author from the STATUS spec |
| A3 | 🔴 **Phase E can't come up as committed**: `docker-compose.phaseE.yml`, `e5_dashboard.py`, `e6_pick_demos.py` missing; `e1_up.sh` depends on the compose file and prints wrong next-steps (`api.main:app`, `ui/app.py`) | M11 | either restore the compose file or rewrite `e1_up.sh` around `c1_serve_vllm_fp16.sh` + `neo4j_env.sh` (the stack that actually works) |
| A4 | 🔴 **C7 and the stretch tree are gone**: `c7_generate/aggregate/rubric` + `S1_serving/property_tool` files listed as "built and parked" in the Phase C STATUS are absent; `e0_config` still probes the legacy path | M2 | recover or mark deferred-and-lost; prune the legacy path probe |
| A5 | 🔴 **Retraining with `d2_train_kge.py` defaults (50 epochs / batch 4096) will not reproduce the shipped models (300 / 8192)** — truth lives only in `d2_meta.json` | M6 | set the defaults to the shipped values, or gate on d2_meta at load |

### Group B — things that will mislead a reader

| # | finding | where | suggested fix |
|---|---|---|---|
| B1 | 🔴 README links the deleted report (recover: `git show cf4ef46:ReTraceRx_Report.md`); the STATUS docs (tier-2 truth, cited by code comments as D-*/E-* IDs) aren't in the repo at all | M0 | restore the report; commit the four STATUS records under `docs/` |
| B2 | 🔴 **Contract doc's example is stale three ways**: drug-first triples, relation names that don't exist in this graph, 0.6/0.3/0.1 weights vs live **0.2/0.4/0.4** — and `b4_rank.py`'s in-code defaults match the stale weights | M7 | fix the example; make b4 fail loudly without `b4_config.json` |
| B3 | 🔴 "Undirected handled inside `compute_path_id`" (docstrings in `c2_agent.py`, `c3_verify.py`) is **false** — it's a plain ordered-JSON SHA-1; only `sampled_graph_assert` is undirected. Bites anyone verifying paths from a second source | M8 | fix docstrings now; add orientation canonicalization *with a version bump* if a second path source ever lands |
| B4 | 🔴 README's "reachable whitelist (1,565)" is **drugs** (1,700 − 135), not diseases; README also claims torch `+cu130` is "pinned in the lockfiles" (locks carry plain 2.13.0) | M4, M2 | one-line doc fixes |
| B5 | 🔴 Stratum-A n: B7 reports 38/33/26, the harness (canonical) 38/31/24 — same concept, two operationalizations | M9 | note in b7 output or docs; always quote the harness numbers |

### Group C — latent traps (know before you edit)

| # | finding | where |
|---|---|---|
| C1 | ⚠ **E-B8/OB-3 still open**: missing `b3_metapath.json` → silent placeholder fallback → 0 candidates with no error. A healthy retriever logs ~27 types at startup, not 9 | M7 |
| C2 | 🔴 `c8` buckets abstention causes by **substring-matching** `c2_agent`'s reason strings — rewording silently misclassifies | M9 |
| C3 | 🔴 The agent's `mode` arg is silently dropped before retrieval (introspection; `b6.retrieve_candidates` has no such param) | M8 |
| C4 | 🔴 `a8_verify` G3 is vacuous (greps the underscore spelling in a hyphen-spelled file); real enforcement is `a8_emit_kge` Gates A/B + D1's assertion | M4 |
| C5 | 🔴 `b4_rank.py:118` hardcodes the hyphen indication literal as a fallback, against the derive-never-hardcode rule (D-C2) | M5 |
| C6 | 🔴 Script generations with inconsistent suffix convention: `a1_*_2.py` are live, but plain `a2_source_policy.py` is newer than its `_2` — check `a2_common`/manifests before running duplicated stages | M3 |
| C7 | ⚠ C5-1: the per-query CSV filename omits the split — run all splits in one invocation or you overwrite | M9 |
| C8 | ⚠ ED9/ED10 open: re-run D3 one split per process; confirm the 319/323 negative provenance before quoting D5b denominators | M10 |
| C9 | 🔴 Phase E trio: `NEO4J_PASS` vs `NEO4J_PASSWORD`; unauthenticated readiness poll vs keyed server; `--rm` vs `docker start` recovery; plus dead code in the serve script | M11 |
| C10 | ⚠ Hardcoded local credentials; preflight checks code by regex, not import; the UI always answers the `whitelist` (deployment) question while headlines are `plus_true` | M11 |
| C11 | ⚠ pyarrow 25 vs 24 across locks — the two venvs don't read parquet with identical code | M2 |

### The recorded-errata canon (read, don't re-litigate)

The project's own registers remain the richest safety documentation: Phase A **E1–E30** (especially E3 whole-label leakage, E16/E22/E27 the population confusions, E19 the NULL-prefix trap) and §C-6 ("'edgeless' has meant three things — attach the scope"); Phase B **E-B1–E-B10**; Phase C **E-C1–E-C9** (especially E-C4 no-free-text and E-C8 the tail artifact); Phase D **ED1–ED10**. The meta-lesson, stated by the project itself: *prose treated as measurement* — gate on files, never on numbers copied from sentences.

## Reading order (if you read only six things)

1. `git show cf4ef46:ReTraceRx_Report.md` — the why.
2. `docs/retrieval_contract_v1.md` — the B↔C interface (semantics table; ignore the example, B2).
3. `scripts/c2_agent.py` — the whole agent, 323 lines; `_build_candidate_prompt` is the thesis.
4. `scripts/b5_serialize.py` + `scripts/c3_verify.py` — the faithfulness pair.
5. `scripts/a7_leakage_holdout.py` — exam integrity.
6. `scripts/d4_harness.py` (+ `c5_run.py`, 8 lines) — measurement integrity.

## The extension map: 3-hop retrieval (OB-1)

**Why it's the lever**: Stratum-A pool recall is 0 *by construction* at 2 hops (M4's pincer); the Phase B STATUS notes every Stratum-A miss is plausibly a drug one interaction away from a disease gene (e.g. `disease → gene → pathway/gene → drug`).

**What's already known** (don't re-learn it): naive `expandConfig` at 3 hops times out past 90 s — 1,901 diseases have >1,000 gene associations, and dense diseases are the *majority*, so a per-query 2-hop fallback is ruled out (E-B9/D-B11). The viable shapes named in the registers: strict per-level BFS limits, or precomputed mechanism subgraphs.

**What changes, and what deliberately doesn't:**

| touchpoint | change |
|---|---|
| `data/retrieval/b3_metapath.json` | `max_level: 3`; the currently-inert bridge types (`PWY_GEN__INTERACTS_WITH`, `PHE_GEN__ASSOCIATED_WITH`, `DIS_PHE__PHENOTYPE_PRESENT`) become live |
| `scripts/b3_retrieve.py` | the real work: per-level capped BFS or precomputed subgraphs; remove the silent fallback (OB-3) while you're in there; revisit the hub threshold per level |
| `scripts/b4_rank.py` | mostly ready: the `2/n_hops` length factor and max-edge specificity generalize; support counts intermediate *tuples*, so 3-hop tuples work; re-tune weights after (OB-2 — strictly second-order) |
| `scripts/b5_serialize.py` | `compute_path_id` handles any path length unchanged — **but** honor B3's finding: if a new retrieval path serializes triples in a different orientation, hashes diverge and real paths look fabricated (B3 above). Keep one serializer, or bump the contract version |
| contract v1.0 | **no change** — the shape was frozen for exactly this day; only contents (path lengths) change |
| `scripts/c2_agent.py` | no structural change; watch the per-candidate token budget as `nl_evidence` grows |
| evaluation | re-run B7 (expect Stratum-A pool recall > 0 as the success criterion), then C3/C5/C8 and D6/D7; add the queued Stratum-A bootstrap CIs (OB-4); C7 blinded plausibility un-defers once recovery > chance (OB-C1) |

**Secondary levers, in order**: raise retrieval `k` past 20 for capability runs (OB-C2 — irrelevant until the pool contains the drugs); per-split B4 weights (OB-C3); contraindication-as-signal ablation (deferred at D29).

## Where to go from here

This tour's modules live in `docs/walkthrough/M00–M12`. Three low-cost repo improvements would make the next person's onboarding trivial: restore `ReTraceRx_Report.md`, commit the four STATUS records under `docs/`, and fix the Group A items — A1 and A3 are an afternoon each.

---

*Tour complete. Index: [M0](M00-orientation.md) · [M1](M01-thirty-second-system.md) · [M2](M02-repo-anatomy.md) · [M3](M03-sources-and-identity.md) · [M4](M04-leakage-circularity-holdouts.md) · [M5](M05-database-physically.md) · [M6](M06-kge-baseline.md) · [M7](M07-retrieval-and-contract.md) · [M8](M08-agent-and-citations.md) · [M9](M09-baselines-harness-calibration.md) · [M10](M10-evaluation-matrix.md) · [M11](M11-serving-and-demo.md) · M12 (this file).*


---
---

