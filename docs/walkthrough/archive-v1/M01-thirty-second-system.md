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
