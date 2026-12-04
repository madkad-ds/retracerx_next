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
