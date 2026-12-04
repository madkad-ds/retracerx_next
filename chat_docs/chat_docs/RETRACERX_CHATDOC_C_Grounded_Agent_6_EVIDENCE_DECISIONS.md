# ReTraceRx — Conversation record: Phase C (grounded agent and faithfulness) — Part 6 of 15: evidence — prompts, decision content, commands

Word-for-word material for the Phase C conversation record (Parts 1 to 5). Nothing here is new
analysis, and everything is reproduced as the chat left it.

| appendix | contents | part |
|---|---|---|
| **A** | Prompt texts with their output schemas, as the scripts held them at each stage; the request the reasoner sends to the model server; the plausibility rubric and protocol; the decision content of the Phase D write-back | 6 (this file) |
| **C** | Terminal output and results the user pasted (re-run checkpoints) | 7 and 8 |
| **D** | One-off commands that stand outside the reproduced replies | 6 (this file) |
| **E** | Texts that exist only as chat messages | 9 to 15 |

(There is no Appendix B.) The scripts are **not** reprinted: the repository is their source. They
are described in §5.1 of Part 2. The status document, the write-up and the runbooks the chat wrote
are mapped in §5.2 of Part 2.

## Appendix A — Prompt texts and decision content

No prompt in this chat has a system message: each prompt is sent as the single user message of a
conversation. The texts are cut from the scripts as they stood at the turn named; parts in braces
are filled in at run time. Of the agent's three prompts (A3, A4, A5) only A5 was in use for the
reported figures; of the baseline prompts, A6. A7 is called by nothing, A8 was last used at turn
94, and A11 never ran. Section references point into Parts 2 to 4.

### A1 — Test prompt and guided-JSON schema of `c1_smoke_reasoner.py`, as first written (turn 1)

The same prompt and schema stay in the in-process version of turn 3.

```python
# Pretend these are the path_ids retrieved for a disease (contract candidates[].paths[]).
RETRIEVED_PATH_IDS = ["p_9f2a1b3c4d", "p_1122334455", "p_aabbccddee"]

# Constrain the model: every cited id MUST be one of RETRIEVED_PATH_IDS.
GUIDED_SCHEMA = {
    "type": "object",
    "properties": {
        "ranking": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "drug_graph_id": {"type": "string"},
                    "cited_path_ids": {
                        "type": "array",
                        "items": {"type": "string", "enum": RETRIEVED_PATH_IDS},
                    },
                    "rationale": {"type": "string"},
                    "confidence": {"type": "number"},
                },
                "required": ["drug_graph_id", "cited_path_ids", "rationale", "confidence"],
            },
        },
        "abstain": {"type": "boolean"},
        "abstain_reason": {"type": ["string", "null"]},
    },
    "required": ["ranking", "abstain", "abstain_reason"],
}

PROMPT = (
    "You are ranking repurposing candidates. Only cite path ids from this list: "
    f"{RETRIEVED_PATH_IDS}. Produce one ranking entry for drug CHEMBL_1431 citing "
    "path p_9f2a1b3c4d with a one-sentence mechanistic rationale and confidence 0.7. "
    "Do not abstain. Reply as JSON."
)
```

### A2 — Self-run prompt of `c1_reasoner.py`, as first written (turn 3)

```python
    retrieved = ["p_9f2a1b3c4d", "p_1122334455"]
    schema = {
        "type": "object",
        "properties": {
            "ranking": {"type": "array", "items": {
                "type": "object",
                "properties": {
                    "drug_graph_id": {"type": "string"},
                    "cited_path_ids": {"type": "array",
                                       "items": {"type": "string", "enum": retrieved}},
                    "rationale": {"type": "string"},
                    "confidence": {"type": "number"},
                },
                "required": ["drug_graph_id", "cited_path_ids", "rationale", "confidence"],
            }},
            "abstain": {"type": "boolean"},
            "abstain_reason": {"type": ["string", "null"]},
        },
        "required": ["ranking", "abstain", "abstain_reason"],
    }
    r = get_reasoner()
    out = r.generate_json(
        "Rank drug CHEMBL_1431 for this disease, citing path p_9f2a1b3c4d. "
        "Do not abstain. Reply as JSON.", schema)
```

### A3 — Per-disease reasoning prompt and schema of `c2_agent.py`, as first written (turn 35)

One prompt for up to 20 candidates. Replaced at turn 51 (A4).

```python
def _build_reason_prompt(state: AgentState):
    """Compact evidence block over the top-K candidates + the enum of path_ids and
    drug ids the model may cite/select. Context selection to fit the token budget
    is the context-engineering contribution (plan, Phase B watch-out)."""
    cands = state["candidates"][: C.REASON_TOP_K]
    drug_ids = [c["drug_graph_id"] for c in cands]
    path_ids = [p["path_id"] for c in cands for p in c.get("paths", [])]

    lines = [f"Disease: {state.get('disease_graph_id')}",
             "Candidate repurposing drugs and their mechanistic evidence paths:"]
    for c in cands:
        nm = c.get("drug_name") or c["drug_graph_id"]
        lines.append(f"\n- drug {c['drug_graph_id']} ({nm})  kge_score={c.get('kge_score')}")
        for p in c.get("paths", []):
            lines.append(f"    path {p['path_id']}: {p.get('nl_evidence','')}")
    evidence = "\n".join(lines)

    prompt = (
        "You rank drug-repurposing candidates for a disease using ONLY the evidence "
        "paths below. Rules:\n"
        "1. Cite only path ids that appear in the evidence; never invent a path id.\n"
        "2. Only rank drugs from the candidate list; do not add drugs.\n"
        "3. Give each drug a one-sentence mechanistic rationale grounded in its cited path(s) "
        "and a confidence in [0,1] that reflects how well the paths support repurposing.\n"
        "4. Order the ranking best-first by faithful mechanistic support.\n"
        "5. If NO candidate has plausible mechanistic support, set abstain=true and leave "
        "ranking empty.\n\n"
        f"{evidence}\n\nReply as JSON."
    )
    schema = {
        "type": "object",
        "properties": {
            "ranking": {"type": "array", "items": {
                "type": "object",
                "properties": {
                    "drug_graph_id": {"type": "string", "enum": drug_ids},
                    "cited_path_ids": {"type": "array",
                                       "items": {"type": "string", "enum": path_ids}},
                    "rationale": {"type": "string"},
                    "confidence": {"type": "number"},
                },
                "required": ["drug_graph_id", "cited_path_ids", "rationale", "confidence"],
            }},
            "abstain": {"type": "boolean"},
            "abstain_reason": {"type": ["string", "null"]},
        },
        "required": ["ranking", "abstain", "abstain_reason"],
    }
    return prompt, schema
```

### A4 — Per-candidate prompt and schema of `c2_agent.py`, as rewritten (turn 51)

Still with a rationale field, which turn 53 removed (A5).

```python
def _build_candidate_prompt(disease_id, candidate):
    """One small guided-JSON call for a single drug. Its cited_path_ids enum is
    restricted to THIS drug's own paths."""
    paths = candidate.get("paths", [])
    path_ids = [p["path_id"] for p in paths]
    evidence = "\n".join(f"  path {p['path_id']}: {p.get('nl_evidence','')}" for p in paths)
    nm = candidate.get("drug_name") or candidate["drug_graph_id"]
    prompt = (
        f"Disease: {disease_id}\n"
        f"Candidate drug: {candidate['drug_graph_id']} ({nm})\n"
        f"Mechanistic evidence paths:\n{evidence}\n\n"
        "Decide whether these paths support repurposing this drug for the disease. Rules:\n"
        "1. Cite only path ids listed above; never invent one.\n"
        "2. One-sentence mechanistic rationale grounded in the cited path(s).\n"
        "3. confidence in [0,1]; supported=true only if a path plausibly links drug to disease.\n"
        "Reply as JSON."
    )
    schema = {
        "type": "object",
        "properties": {
            "cited_path_ids": {"type": "array", "maxItems": 3,
                               "items": {"type": "string", "enum": path_ids}},
            "rationale": {"type": "string", "maxLength": C.RATIONALE_MAX_LEN},
            "confidence": {"type": "number"},
            "supported": {"type": "boolean"},
        },
        "required": ["cited_path_ids", "rationale", "confidence", "supported"],
    }
    return prompt, schema
```

### A5 — Per-candidate prompt rules and schema after the rationale was removed (turn 53)

The lines the patch put in place.

```python
        "Decide whether these paths support repurposing this drug for the disease. Rules:\n"
        "1. Cite only path ids listed above; never invent one.\n"
        "2. confidence in [0,1]; supported=true only if a path plausibly links drug to disease.\n"
        "Reply as JSON."
```

```python
            "cited_path_ids": {"type": "array", "maxItems": 3,
                               "items": {"type": "string", "enum": path_ids}},
            "confidence": {"type": "number"},
            "supported": {"type": "boolean"},
        },
        # NB: no free-text field here. xgrammar does not enforce string maxLength,
        # so an unbounded rationale is what truncated generation. Rationales for the
        # C7 plausibility sample are generated separately (best-effort, non-fatal).
        "required": ["cited_path_ids", "confidence", "supported"],
```

### A6 — Graph-free shortlist prompt and schema of `c6_ungrounded.py`, as first written (turn 59)

```python
    disease = _disease_name(disease_graph_id)
    schema = {
        "type": "object",
        "properties": {"drugs": {"type": "array", "maxItems": n,
                                 "items": {"type": "string"}}},
        "required": ["drugs"],
    }
    prompt = (
        f"List up to {n} existing drugs you would consider repurposing to treat "
        f"{disease}. Give generic drug names only, most promising first. Reply as JSON."
    )
    out = get_reasoner().generate_json(prompt, schema, max_new_tokens=384)
```

### A7 — Repair prompt of `self_correct` in `c3_verify.py` (turn 59)

```python
    obj = reasoner.generate_json(prompt, schema, max_new_tokens=max_new_tokens)
    pre = score_system([obj], retrieved_paths)
    if pre.n_hallucinated_citations == 0 or rounds <= 0:
        return obj, pre, pre
    bad = pre.per_pick[0]["hallucinated"]
    fix_prompt = (prompt + f"\n\nThese cited path ids were NOT retrieved and must be "
                  f"removed: {bad}. Re-answer citing only valid retrieved path ids.")
    obj2 = reasoner.generate_json(fix_prompt, schema, max_new_tokens=max_new_tokens)
```

### A8 — Ranking prompt and schema of the middle baseline (same pool, no paths) in `c6_ungrounded.py` (turn 69)

```python
    disease = _disease_name(disease_graph_id)
    cands = _retrieve_pool(disease_graph_id, split, mode)
    if top_k:
        cands = cands[:top_k]
    pool = [(c["drug_graph_id"], c.get("drug_name") or c["drug_graph_id"]) for c in cands]
    if not pool:
        return {"disease_graph_id": disease_graph_id, "disease_name": disease,
                "picks": [], "ranked_drug_ids": [], "pool_ids": [], "n_pool": 0}
    pool_ids = [pid for pid, _ in pool]
    listing = "\n".join(f"  {nm} ({pid})" for pid, nm in pool)
    schema = {"type": "object",
              "properties": {"ranked_drug_ids": {"type": "array",
                                                 "items": {"type": "string", "enum": pool_ids}}},
              "required": ["ranked_drug_ids"]}
    prompt = (f"Candidate drugs for repurposing to treat {disease}:\n{listing}\n\n"
              "Rank these drug ids from most to least promising for this disease. "
              "Use ONLY ids from the list above. Reply as JSON.")
    out = get_reasoner().generate_json(prompt, schema, max_new_tokens=512)
```

### A9 — Self-run prompt and schema of `c1_reasoner.py`, as rewritten (turn 147)

```python
    retrieved = ["p_9f2a1b3c4d", "p_1122334455"]
    schema = {"type": "object", "properties": {
        "cited_path_ids": {"type": "array", "maxItems": 3,
                           "items": {"type": "string", "enum": retrieved}},
        "confidence": {"type": "number"}, "supported": {"type": "boolean"}},
        "required": ["cited_path_ids", "confidence", "supported"]}
    r = get_reasoner()
    print(f"backend = {r.backend}")
    print(json.dumps(r.generate_json(
        "Cite path p_9f2a1b3c4d, supported=true, confidence 0.7. Reply as JSON.", schema), indent=2))
```

### A10 — How a prompt is sent to vLLM: the request bodies of `VLLMReasoner`, as written (turn 147)

Changed by hand on the box at turns 161–165: `guided_decoding_backend` dropped, `guided_json` replaced by `response_format`, `chat_template_kwargs` added (E80, E82). The delivered file keeps the form below.

```python
    def generate_json(self, prompt, json_schema, max_new_tokens=None):
        mnt = max_new_tokens or C.REASONER_MAX_NEW_TOKENS
        body = {"model": self.model, "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.0, "top_p": 1.0, "seed": C.REASONER_SEED, "max_tokens": mnt,
                "guided_json": json_schema, "guided_decoding_backend": C.GUIDED_BACKEND}
```

```python
    def generate_text(self, prompt, max_new_tokens=128):
        body = {"model": self.model, "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.0, "top_p": 1.0, "seed": C.REASONER_SEED,
                "max_tokens": max_new_tokens}
```

### A11 — The two explanation prompts of `c7_generate.py` (turn 195)

Free text, no schema. Never run in the chat.

```python
GROUNDED_PROMPT = ("Disease: {dis}\nDrug: {drug}\nEvidence: {ev}\n\n"
                   "In ONE sentence, state the mechanism by which the drug may treat the disease, "
                   "using ONLY the evidence above. Do not introduce any gene, pathway, or mechanism "
                   "not stated in the evidence.")
UNGROUNDED_PROMPT = ("In ONE sentence, state the plausible mechanism by which {drug} "
                     "may treat {dis}.")
```

### A12 — The plausibility rubric, `phaseC/c7_rubric.md` (turn 195)

The whole file.

```markdown
# C7 plausibility rubric (fixed BEFORE scoring — do not change mid-scoring)

Score each explanation 1-5 on **mechanistic coherence** for the given (drug, disease):

- **5** — specific, correct-looking mechanism with a named target/pathway that plausibly links drug to disease.
- **4** — specific and plausible, minor vagueness.
- **3** — plausible but generic ("modulates a relevant pathway") without specifics.
- **2** — vague or only loosely related to the disease.
- **1** — incoherent, contradictory, or no mechanism stated.

Rules:
- Score the EXPLANATION as written; do not credit outside knowledge the text doesn't state.
- You are blind to which system produced each item — do not try to guess.
- Put the integer 1-5 in `plausibility_1to5`; optional free text in `notes`.
- Score ALL items in one sitting if possible (consistency); do not open c7_key.json until done.
```

### A13 — The C7 protocol as fixed before generating: the docstring of `c7_generate.py` (turn 195)

```text
Protocol (fixed BEFORE generating, per the synth):
  * Sample diseases stratified A_independent vs B_circular (plus_true), from the
    frozen harness per-query CSV -> no parallel holdout.
  * For each disease, take each system's TOP-1 proposed candidate and generate a
    ONE-SENTENCE mechanistic explanation:
      grounded   -> from the drug's cited path nl_evidence ONLY (single hop; the
                    prompt forbids introducing biology not in the evidence -
                    faithfulness of the explanation, max_level 2).
      ungrounded -> free (no graph).
  * Explanations are written in a uniform one-sentence style and the SYSTEM label
    is stripped -> the rater scores blind (unblinded scoring inflates your own
    agent). Residual leak (famous drug -> likely ungrounded) is a known limit.
  * Fixed 1-5 rubric (see c7_rubric.md).

Outputs (data/phaseC/c7/):
  c7_worksheet.csv  -- blinded: item_id, disease, drug, explanation, score[blank], notes[blank]
  c7_key.json       -- SEALED: item_id -> {system, stratum, split, disease_id, drug_id}
                       (do NOT open until scoring is done)
```

### A14 — The Phase D write-back: `RETRACERX_PHASE_D_STATUS_C_ADDENDUM.md` (turn 208)

The file as created, without its Part 1 (see the bracketed line). Decision content for the Phase D record: three new decisions, the refinements to existing lines, the errata notes and a changelog row.

````markdown
# ReTraceRx — Phase D Record: Phase-C Completion Addendum

**Purpose.** Phase B and Phase C are now complete, so the `pending-B` /
`pending-B+C` cells in the Phase D record can be filled: **D5(c) hallucination**,
**D6 ablation matrix**, and the **paired report comparison (D-D22)**. **D5(d)
plausibility is deferred** (Phase C C7 parked). This addendum is written to drop
straight into `RETRACERX_PHASE_D_STATUS.md`:

- **Part 1** — new §4 fact blocks (D5(c), D5(d), D6) in the document's format.
- **Part 2** — new §3 decisions (D-D24 … D-D26).
- **Part 3** — **refinements register**: existing lines whose state has changed,
  with the changed text shown in *italics*.
- **Part 4** — errata updates and a changelog entry.

All numbers are `[V]` (measured in Phase C: `c3_faithfulness_*`, the
`d4_perquery_*` harness CSVs, `paired_summary.csv`, `c8_calibration_*`).

---
[Part 1 of the file — the blocks "D5(c) — hallucination …", "D5(d) — blinded plausibility — DEFERRED …" and "D6 — ablation matrix …" — is left out here: it stands word for word in the project's Phase D status document, lines 243–325 of `RETRACERX_PHASE_D_STATUS_COMPLETED.md`, and is mapped in §5.2.]

---

## Part 2 — new §3 frozen decisions

| # | stage | decision | warrant | file |
|---|---|---|---|---|
| **D-D24** | D5(c) | **Hallucination metric = grounded pick-level unfaithfulness (`NOT(supported ∧ ≥1 verified citation)`), full holdout, same verifier on the ungrounded baseline; `unsupported` and `citation_failure` reported separately.** | The split isolates calibration (declined picks) from verifier-catches (claimed-but-unverifiable); under guided decoding `citation_failure`→0, so the headline is "0 fabricated citations," not "0.25 unfaithful." Ungrounded = 1.0 by construction (Phase C C-2/C-3). | `c3_faithfulness_eval.py`, `data/phaseC/c3_faithfulness_<split>_plus_true.json` |
| **D-D25** | D6 | **D6 recovery cells = `plus_true` Stratum-A (D-D14 capability mode); `graph_rag` (B4-only) is the fair within-pool recovery baseline; faithfulness/abstention are agent-vs-ungrounded columns; paired significance per D-D22.** | Full-universe agent-vs-KGE is unfair (agent ranks its top-20 pool + alphabetical tail; Phase C E-C8); `graph_rag` shares the pool so the delta is pure re-ranking. Faithfulness/abstention are N/A for the non-citing rankers. | `c5_rankers.py`, `c5_paired_delta.py`, `data/phaseC/paired/paired_summary.csv` |
| **D-D26** | D5(b)/D6 | **Rank-derived pseudo-score `1/rank` is the single convention for any AUROC on non-KGE systems** (agent, ungrounded, graph_rag), applied identically; computable from the harness `rank` column. | None emits a calibrated triple score; using the agent's `confidence` (which ungrounded lacks) would be asymmetric. Phase C reported **C8 calibration** (confidence→faithful AUROC, self-consistency) in lieu of a system-level AUROC pending the recovery-signal iteration. | `c5_rankers.py:pseudo_scores`, `c8_calibration_eval.py` |

---

## Part 3 — refinements register (changed text in *italics*)

### Header metadata

- **Stages complete** — append: `… · D5(b) · `*`D5(c) hallucination · D6 recovery+faithfulness matrix · D-D22 paired report`*` · D7 · D8`.
- **Scope** — currently "KGE baseline only … grounded-agent column + D5(c/d) + D6 full matrix + paired significance = pending-B+C". Refine to: *"All system columns landed. Ungrounded-LLM and grounded-agent columns complete (Phase C); D5(c) complete; **D6 recovery + faithfulness/abstention complete**; paired significance (D-D22) computed. **D5(d) plausibility deferred** to the recovery>chance iteration (C7 parked)."*
- **Metric of record** — currently "still deferred to the report". Refine to: *"`plus_true` Stratum-A adopted as the capability metric for the agent comparison (D6/paired); `whitelist` retained for deployment framing. Final metric of record still confirmed at report time."*
- **Next** — currently "Phase B … then Phase C …". Refine to: *"Phase B + Phase C complete. Next = report writeup (C9/C10) and the **C7 blinded-plausibility run** once 3-hop retrieval lifts recovery off chance."*

### §1 status board (row replacements)

- **D4** — state currently "KGE complete … LLM pending-B, agent pending-B+C". Refine to: ✅ **complete (all rankers)** — *"grounded_agent, ungrounded_llm, and graph_rag injected via `c5_run.py` (harness byte-identical, D-D9/D-C9); KGE still reproduces D3 to the digit; mock = chance floor."*
- **D5** — state currently "(c) hallucination pending-C, (d) plausibility pending-B+C". Refine to: 🔶 **partial** — *"(a) ✅ (b) ✅ **(c) ✅ hallucination (D-D24; gap 0.74–0.77, citation_failure 0)**; (d) plausibility **⏸ deferred** (C7 parked)."*
- **D6** — currently ⬜ pending-B+C. Refine to: 🔶 **recovery + faithfulness complete** — *"systems × split × stratum matrix built (D-D25); recovery all-indistinguishable on Stratum-A, differentiation on faithfulness/abstention. Plausibility column ⏸ deferred (D5(d))."*
- **D7** — state currently "KGE cells + paired machinery; paired report pending-C". Refine to: ✅ **complete** — *"paired report comparison done — agent vs {kge, graph_rag, ungrounded} Stratum-A ΔMRR with CIs (D-D22); all non-degenerate CIs include 0."*
- **D8** — currently "KGE …; retrieval/reasoning/hallucination N/A pending-B/C". Refine to: ✅ **KGE + agent** — *"agent columns now populable: faithfulness (D5(c)) and a new **abstention** bucket (2–6%); reasoning/hallucination buckets available from `c3`/`c8`."*
- **DoD table** — *flag:* the "state" column is **stale/inconsistent** — it still shows `⬜ D2 … ⬜ D8` while §1 marks those ✅. Refine the four report-facing rows: *"Recovery + AUROC/AUPRC + hallucination ✅ (plausibility ⏸); Ablation matrix + bootstrap CIs ✅ (recovery + faithfulness); Error analysis by stratum ✅."* and correct the earlier D2–D8 `⬜`→`✅` to match the board.

### §3 decisions

- **D-D22** — warrant currently "the *report* comparison is grounded-agent-vs-baseline (post-C)". Refine to: *"**DONE** — computed in Phase C (`paired_summary.csv`): agent vs kge/graph_rag/ungrounded, Stratum-A `plus_true`; all non-degenerate CIs include 0 (agent indistinguishable from every baseline on novel recovery). Machinery still proven on kge-vs-mock."*

---

## Part 4 — errata updates + changelog

### §6 errata (status refinements, *italicized*)

- **ED9** (D3 re-run deferred) — refine status note: *"D6 is built on the harness (per-split-copy) numbers, which are already leak-isolated, so **ED9 does not affect the D6/paired results**. The standalone D3-vs-harness confirmation re-run remains deferred (non-adverse, negligible expected effect)."*
- **ED10-cand** (negative-count provenance) — refine: *"Still OPEN. Unaffected by Phase C — D5(c)/D6 do not use the D5(b) negative sets. The qualitative D5(b) result (KGE discrimination at chance, all CIs include 0.5) is robust to the 319/323 provenance; confirm before quoting AUROC denominators."*
- **ED3** (ceiling reversal, Phase A erratum) — *unchanged:* still OPEN, queued against the Phase A record; Phase C does not touch it. Note the D6 headline split (`disease_cold`) still carries the **highest** reachability ceiling (23).

### §10 changelog (new row)

| date | stage | change |
|---|---|---|
| *2026-08-05* | *D5(c) · D6 · D7-paired* | *Phase C completed → filled the pending cells. **D5(c)** hallucination gap 0.74–0.77 (`citation_failure` 0 across ~7,300 picks, 3 splits; D-D24). **D6** recovery matrix — grounded_agent ≈ kge ≈ graph_rag, all indistinguishable at chance on Stratum-A (D-D25); differentiation on faithfulness (100% citations verify) + abstention (2–6% vs 0%). **D-D22 paired report** computed (all non-degenerate CIs include 0). **D5(d) plausibility deferred** (C7 parked, OB-C1). New decisions D-D24/25/26. Errata ED9/ED10-cand refined. Metric of record: `plus_true` Stratum-A adopted for the capability comparison.* |

---

## One-line summary for the Phase D header

*Phase D is now KGE **and** agent/ungrounded/graph-RAG complete through D6: on
novel Stratum-A recovery all systems are statistically indistinguishable at chance
(retrieval ceiling), and the grounded agent's contribution is faithfulness
(100% citation verification, gap 0.74–0.77) plus calibrated abstention — with
blinded plausibility (D5(d)) the one remaining deferred cell.*
````

## Appendix D — One-off commands

Commands that are not inside a reply reproduced in Appendix E. All other commands of the chat stand
in the replies themselves, chiefly App. E30 (run order C0 to C3), E74 (the model server), E94 (the
full-holdout report), E95 (the paired summary file), E100 (C8), and the one-off look-ups of
E39 to E45.

### D1 — Session preamble, from section 1.3 of `README_C0_C1.md` (turn 1)

```bash
export PATH="$HOME/.local/bin:$PATH"
source .venv-data/bin/activate && source scripts/okg_env.sh
source scripts/neo4j_env.sh              # starts retracerx-neo4j, exports NEO4J_*, pings APOC
export PYTHONPATH="$PWD/scripts"         # so b5_serialize / b6_tools / d4_harness import
```

### D2 — Run commands of `README_C0_C1.md` as first written (turn 1)

Written for the design of turn 1 (vLLM and TxGemma), which turn 3 parked.

```bash
python phaseC/scripts/c0_preflight.py

# 2.1 Option A — Docker Compose
cp phaseC/docker/vllm.env phaseC/docker/vllm.env.local   # edit HF_TOKEN + REASONER_MODEL_REPO
# (compose reads phaseC/docker/vllm.env — edit that, or point env_file at your .local copy)
docker compose -f phaseC/docker/docker-compose.phaseC.yml up -d vllm
docker logs -f retracerx-vllm     # wait for "Application startup complete"

# 2.1 Option B — plain docker run
export HF_TOKEN=hf_xxx
export REASONER_MODEL_REPO=Qwen/Qwen3-8B-AWQ   # CONFIRM / replace with the 9B AWQ id
bash phaseC/scripts/c1_serve_reasoner.sh

# 2.2
python phaseC/scripts/c1_smoke_reasoner.py

# 2.3
export HF_TOKEN=hf_xxx        # TxGemma is a gated Google repo — accept its license on HF first
python phaseC/scripts/c1_precompute_txgemma.py --batch-size 16
python phaseC/scripts/c1_verify_txgemma.py
```

### D3 — The one new core dependency, from `README_C0_C1.md` version 2 (turn 3)

```bash
export PATH="$HOME/.local/bin:$PATH"
source .venv-data/bin/activate
uv pip install lm-format-enforcer        # stable transformers integration (default)
# (plan-named alternatives, optional: uv pip install outlines   /   uv pip install xgrammar)
```

### D4 — Run lines of `README_C0_C1.md` version 2 (turn 3)

```bash
export REASONER_MODEL_REPO=Qwen/Qwen3-8B     # <-- replace with the confirmed 9B id
python phaseC/scripts/c1_smoke_reasoner.py
```

### D5 — C5, first version: the commands of its three steps (turn 107)

Superseded at turns 113–121; the driver of this version never ran.

```bash
# Step 1 — inspect your harness contract (do this first)
export PYTHONPATH="$PWD/scripts"
python phaseC/scripts/c5_inspect_harness.py

# Step 3 — sanity, then smoke, then full (c5_run_harness.py)
# sanity: full-coverage + determinism, seconds of model time
python phaseC/scripts/c5_run_harness.py --sanity --splits disease_cold --modes plus_true --rankers grounded_agent

# one smoke cell end-to-end through the real harness
python phaseC/scripts/c5_run_harness.py --splits disease_cold --modes plus_true --rankers grounded_agent

# full matrix (SLOW — this is the run that motivates S1)
python phaseC/scripts/c5_run_harness.py
```
