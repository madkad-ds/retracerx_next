# ReTraceRx — Conversation record: Phase E (deployment, demo and report) — Part 12 of 12: evidence — chat texts 4 of 4

Word-for-word material for the Phase E conversation record (Parts 1–5, prefix
`RETRACERX_CHATDOC_E_Deploy_Demo_Report_`). Nothing here is new analysis, and everything is
reproduced as the chat left it.

## Appendix E — Texts that exist only as chat messages (continued)

E36–E47. The notes at the head of Appendix E are in Part 9.

### E36 — The searches, and the references found (turn 71)

Reply to turn 70. The eight web searches are marked by bracket lines with their query text; their results are not in the transcript.

```text
I'll verify each anchor. Starting with the tool citations (repoDB, SapBERT, vLLM, Qwen), then the mechanism anchors (constrained decoding, RAG attribution, abstention/selective prediction, biomedical hallucination, KG-eval leakage).

[web search: repoDB standard database drug repositioning Brown Patel Scientific Data 2017]

repoDB confirmed: Brown, Adam S., and Chirag J. Patel. 2017. "A standard database for drug repositioning." Scientific Data 4 (1): 170029. doi:10.1038/sdata.2017.29. Now SapBERT.

[web search: SapBERT self-alignment pretraining biomedical entity representations Liu 2021 NAACL]

SapBERT confirmed: Liu, F., Shareghi, E., Meng, Z., Basaldella, M., & Collier, N. (2021). Self-Alignment Pretraining for Biomedical Entity Representations. NAACL-HLT 2021, 4228–4238. Now vLLM/PagedAttention and constrained decoding (Outlines).

[web search: Efficient Memory Management Large Language Model Serving PagedAttention vLLM Kwon 2023 SOSP]

vLLM confirmed: Kwon et al. (2023), SOSP '23, 611–626, doi:10.1145/3600006.3613165. Now constrained decoding (the project used xgrammar → `response_format`, so I'll get both Outlines and XGrammar).

[web search: Willard Louf efficient guided generation large language models Outlines regex finite state machine 2023]

Constrained decoding confirmed: Willard, B. T., & Louf, R. (2023). Efficient Guided Generation for Large Language Models. arXiv:2307.09702 (the Outlines paper — the canonical anchor; XGrammar is the specific engine the project used). Now the attribution/faithfulness anchor for RAG.

[web search: Rashkin measuring attribution natural language generation models AIS 2023 Computational Linguistics]

Attribution confirmed: Rashkin et al. (2023), Computational Linguistics 49(4), 777–840, doi:10.1162/coli_a_00486. Now the two highest-value remaining anchors — selective prediction/abstention, then KG-evaluation leakage/circularity (the one that legitimizes your headline honest result).

[web search: selective prediction abstention question answering language models "know what they don't know" calibration survey]

Abstention anchors found (Kamath, Jia & Liang 2020 ACL for selective QA; Geifman & El-Yaniv 2017 for the classical reject-option; plus the 2024 abstention survey). Now the most important anchor — evaluation leakage/circularity in biomedical KG link prediction, which is what legitimizes your headline honest result.

[web search: understanding performance knowledge graph embeddings drug discovery Bonner degree bias evaluation link prediction biomedical]

Strong anchors found for the evaluation-leakage thread — Bonner et al. (2022) on topology/degree bias, Celebi et al. (2019) on disjoint cold splits, and a 2025 leakage benchmark. One thread left: biomedical/clinical LLM hallucination (anchors §2 and legitimizes the ungrounded=1.0 baseline).

[web search: large language models hallucinate medical clinical factual errors fabricate references survey 2023 2024]

All six threads are anchored and the tool citations verified. Here's the consolidated set — corrections to three of your existing rows first, then the verified drop-in references grouped by the claim each supports, then what still needs your confirmation.

## Corrections to your existing table

**Row 2 (CLADD)** — remove "fine-tuned" and "benchmarks serving throughput/cost." Both are false for this iteration (the reasoner is fine-tuning-free; the throughput benchmark is parked). Reword the differentiator to: *self-hosts an open-weights, **fine-tuning-free** reasoner and makes citation fabrication **structurally impossible via constrained decoding**, with an automatic hallucination metric.*

**Row 1 (PrimeKG)** — don't claim you adopt a "temporal holdout protocol"; yours is **cold-disease / cold-drug / random splits with whole-relation leakage removal and circularity stratification.** Also reconcile the substrate: PrimeKG is ~129K nodes / ~4M edges, but your report says OptimusKG-2.0 is ~190K / ~21.7M — if OptimusKG-2.0 is PrimeKG-derived, say so and explain the delta; if not, rows 1 and 3 shouldn't imply you reason "over PrimeKG paths."

**Row 5 (TxGNN)** — "interpretable mechanistic **explanations**" overstates it (C7 rationale is parked). Reword to *auditable, **verifiable evidence paths** (cited triples + serialized evidence)*.

## Verified references to add (drop-in)

**Constrained decoding** — anchors your central novelty (enum-constrained, un-fakeable citations). Willard, B. T., & Louf, R. (2023). Efficient Guided Generation for Large Language Models. arXiv:2307.09702 — reformulates guided generation as finite-state-machine transitions over the vocabulary. (XGrammar is the engine you actually used; cite Willard & Louf as the mechanism.)

**RAG attribution / faithfulness** — anchors "verifiable citations" + the verifier. Rashkin, H., Nikolaev, V., Lamm, M., et al. (2023). Measuring Attribution in Natural Language Generation Models. Computational Linguistics, 49(4), 777–840. doi:10.1162/coli_a_00486 — the AIS framework, where NLG output must be verifiable against an independent source.

**Selective prediction / abstention** — anchors calibrated abstention + confident-invention=0. Kamath, A., Jia, R., & Liang, P. (2020). Selective Question Answering under Domain Shift. ACL 2020 (selective QA + calibration), plus the classical reject-option root Geifman & El-Yaniv (2017, NeurIPS, "Selective Classification for Deep Neural Networks") and the recent survey "The Art of Refusal: A Survey of Abstention in Large Language Models" (2024), arXiv:2407.18418.

**KG-evaluation leakage / circularity / degree bias** — the most important anchor, because it legitimizes your headline honest result. Bonner, S., Barrett, I. P., Ye, C., Swiers, R., Engkvist, O., Hoyt, C. T., & Hamilton, W. L. (2022). Understanding the performance of knowledge graph embeddings in drug discovery. Artificial Intelligence in the Life Sciences, 2 (arXiv:2105.10488) — shows these methods are driven by high-degree hub nodes rather than nuanced biological mechanism, anchoring both your 560-hub blacklist *and* your circularity diagnosis. Pair with Celebi et al. (2019), Evaluation of knowledge graph embedding approaches for drug-drug interaction prediction in realistic settings, BMC Bioinformatics 20(1) — introduced drug-wise/pairwise disjoint test classes to fix evaluation bias (anchors your cold splits) — and the recent "Benchmarking the Impact of Data Leakage on the Performance of Knowledge Graph Embedding Models for Biomedical Link Prediction" (bioRxiv 2025, 10.1101/2025.01.23.634511), which is specifically about leakage when predicting indication triples for repurposing (anchors your whole-relation removal). The classic root is Toutanova & Chen (2015).

**Biomedical / clinical hallucination** — anchors §2 and legitimizes the ungrounded=1.0 baseline. Ji, Z., Lee, N., Frieske, R., et al. (2023). Survey of Hallucination in Natural Language Generation. ACM Computing Surveys, 55(12) for the general phenomenon; for medical specificity, Asgari et al. (2025), A framework to assess clinical safety and hallucination rates of LLMs for medical text summarisation, NPJ Digital Medicine 8(1):274, and for fabricated references specifically, Agrawal, Mackey & Kalai (2023), Do language models know when they're hallucinating references?, arXiv:2305.18248.

**Tool citations you use but don't cite:** repoDB — Brown, A. S., & Patel, C. J. (2017). A standard database for drug repositioning. Scientific Data, 4, 170029. doi:10.1038/sdata.2017.29 (your gold pos/neg source); SapBERT — Liu, F., Shareghi, E., Meng, Z., Basaldella, M., & Collier, N. (2021). Self-Alignment Pretraining for Biomedical Entity Representations. NAACL-HLT 2021, 4228–4238. doi:10.18653/v1/2021.naacl-main.334 (your linker); vLLM/PagedAttention — Kwon, W., Li, Z., Zhuang, S., et al. (2023). Efficient Memory Management for Large Language Model Serving with PagedAttention. SOSP '23, 611–626. doi:10.1145/3600006.3613165 (your serving engine — cite as architecture, **not** a throughput claim).

## Still needs your confirmation

Three things I could not settle by search: the **Qwen3.5-9B** citation — I could not verify that a "Qwen3.5" technical report exists (the public series is Qwen2.5 / Qwen3), so cite the actual model card/report for the exact version you're running rather than a fabricated one; the **PrimeKG↔OptimusKG-2.0** substrate reconciliation (internal to your project); and the exact author lists for the two most recent items (the abstention survey arXiv:2407.18418 and the 2025 leakage bioRxiv), which I'd confirm against the papers before final submission. Everything else above carries a verified venue/DOI.

Want me to fold these into the report's §4 as a rewritten table plus a formatted reference list, or hand them back for you to place?
```

### E37 — References appended; the deployment section corrected (turn 73)

Reply to turn 72.

```text
I'll append the reference list and fix §10. But first, the design question you asked, since it changes what §10 should say.

**Would a results table/dashboard be optimal in §10?** No — and there are two separate points here.

A live *dashboard* doesn't belong in a written report at all: it's an interactive artifact the reader can't operate on a page. That's the error you flagged, and it should come out. But you shouldn't over-correct into removing the *results themselves* from the deliverable — the fix is that the numbers live as **static tables/figures in §8 (Evaluation)**, which they already do (the recovery matrix with CIs, the paired ΔMRR table, the faithfulness and calibration tables). §8 is the right and sufficient home for them.

So §10 should present only what the *deployment* genuinely is — the two-container stack plus the host **evidence-subgraph explorer** and the **grounded-vs-ungrounded contrast** — and, for the demo, describe the recorded walkthrough as opening on the faithfulness contrast and an honest abstention and **closing on the explorer**, not on a dashboard. Duplicating §8's results as a "dashboard panel" in §10 would be redundant and would blur the section's purpose (deployment/demo vs evaluation). Keep results in §8; keep §10 about the deployed system and the walkthrough.

One caveat worth a sentence in §10: a single small **summary figure** — the faithfulness gap bar, or the paired-significance forest — is legitimately useful in the *demo/walkthrough* as the closing "here's that it generalizes" beat, referencing §8 rather than re-tabulating it. That's a figure callout, not a dashboard. I'll phrase §10 so the walkthrough can close on that figure if you record it, without implying a live results dashboard exists.

Let me make both edits: rewrite the §10 deployment/demo passage, and append the reference list.

[one edit to the report: §10]

Now append the reference list at the end:

[one edit to the report: a References section appended; the report presented]

Both edits are in.

**§10 fixed** — the "honest results dashboard" bullet is gone, and the walkthrough now closes on the evidence-subgraph explorer, referencing §8's results as the "does it generalize" beat rather than implying a live dashboard. I added one sentence making the boundary explicit: the evaluation numbers live as static tables/figures in §8 and aren't re-presented in §10, so deployment/demo and evaluation stay cleanly separated. That directly answers your question — a results table/dashboard is *not* optimal in §10; §8 is its correct and sufficient home, and duplicating it would be redundant.

**Reference list appended** — an alphabetical prose bibliography at the end (no table), covering the verified additions (constrained decoding, RAG attribution, selective prediction, KG-evaluation leakage/bias, biomedical hallucination) and the tool citations (repoDB, SapBERT, vLLM/PagedAttention), plus the systems your original table named (PrimeKG, CLADD, ESCARGOT, K-Paths, TxGNN) and RotatE/Toutanova & Chen. Everything with a confirmed venue/DOI is in the main list.

I kept the five unverified items in a clearly-marked trailing note rather than the main list — the abstention survey and the 2025 leakage bioRxiv (author lists unconfirmed), PyKEEN and TransE (real and standard, but I didn't verify their exact strings this session), and **Qwen3.5-9B**, which is the one to watch: I could not confirm a "Qwen3.5" technical report exists, so that note tells you to cite the actual model card/report for the deployed version rather than a fabricated paper. Finalize those five against their sources before submission and move them up into the main list.

Two report-level threads still open from earlier, neither blocking: the §3 architecture diagram is referenced but not produced, and the Phase-A counts (node/edge totals, the 70,380 leakage figure, ~217 Stratum-A, and the PrimeKG↔OptimusKG-2.0 substrate reconciliation) are worth a cross-check against your Phase A artifacts since they anchor §5 and row 1 of the related work. I can generate the architecture diagram, do that Phase-A reconciliation if you paste the relevant artifact, or convert the report to Word/PDF for submission — whichever's most useful next.
```

### E38 — The architecture diagram (turn 75)

Reply to turn 74. The picture's wording is in App. A8.

```text
A diagram belongs in a report as a portable, scalable file, so I'll produce a standalone SVG (embeds in the markdown, converts cleanly to PDF/Word). It captures the five-phase pipeline with the faithfulness mechanism as the highlighted centerpiece, bound to the real components and figures from the report.

[the diagram written as one SVG file, ReTraceRx_architecture.svg]

Let me verify the SVG is well-formed and renders (rasterize a quick PNG check).

[sandbox: the SVG parsed as XML and its elements counted; a PNG made from it and looked at]

It renders cleanly. Now let me wire it into the report's §3 so the figure reference points at the actual file.

[one edit to the report: §3 figure reference; both files presented]

Architecture diagram done — `ReTraceRx_architecture.svg`, validated and rendered above. It's a five-lane flow bound to the real components and figures:

**A · Data foundations** — OptimusKG-2.0 → leakage control (remove DRG–DIS, 70,380 edges) → filtered Neo4j → frozen holdouts + RotatE(KGE). **B · Retrieval** — SapBERT/FAISS linker → 2-hop retriever (560 hubs blacklisted) → ranker (KGE `score_pair` shown as a dashed tool edge) → Contract v1.0. **C · Agent & faithfulness** — the LangGraph agent and verifier flanking the amber highlight, which is the centerpiece: `cited_path_ids ⊆ retrieved path_ids`, fabrication impossible at decode time. **D · Evaluation** — shared harness → stratified matrix with CIs → the honest findings. **E · Deployment** — two-container stack + host app. The caption restates why the amber block matters.

Design choices worth noting: SVG so it scales and converts cleanly to PDF/Word; the faithfulness mechanism is visually dominant (thick amber border, tinted fill) because it's the report's thesis; recovery is labeled "≈ chance (2-hop ceiling)" right in the Findings box so the diagram itself tells the honest story rather than implying a recovery win; and phase lanes are color-coded but muted for a professional report look.

I wired it into §3 with a Markdown image embed pointing at the file. One rendering caveat: GitHub and most Markdown viewers display an embedded `.svg` fine, but a few (and some PDF converters) prefer PNG — if your pipeline balks, I can drop a PNG alongside and switch the embed. If you tweak any numbers later (e.g. the Phase-A counts we flagged for cross-check), the diagram has them in three boxes (OptimusKG-2.0 node/edge counts, the 70,380 leakage figure), so update there too or tell me and I'll regenerate.

That closes the two open report threads except the Phase-A reconciliation. Remaining options whenever you want them: the Phase-A count cross-check (paste the artifact), converting the report to Word/PDF for submission, or the repo README.
```

### E39 — The simple diagram (turn 77)

Reply to turn 76 (App. C21). The picture's wording is in App. A8.

```text
Yes — and their example has a few real errors worth fixing rather than reproducing. Before I render it, here's what I corrected against the actual project:

- **Gold set is repoDB, not drugrepurposing.info** (Brown & Patel 2017; 8,390 pos / 2,212 neg).
- **Dropped the "Property Tool (TxGemma)"** — that's deferred/future work (§11), not a built tool, so it shouldn't sit in the core architecture as active.
- **Agent loop is `link → retrieve → reason → verify → assemble`**, not "plan → retrieve → reason → verify."
- **Faithfulness is enum-constrained at decode time**, with the verifier as the re-check — so the diagram shows both, not just "cited paths must exist."
- **"Broad Hub drug space/annot" → the leakage-filtered graph + the 1,565 reachable candidate whitelist** (and hubs are *blacklisted*, not a drug space).
- Entity linker is disease-focused (SapBERT/FAISS → graph node); I didn't overstate drug linking.

Let me build the simple agent-centric version.

[the diagram written as one SVG file, ReTraceRx_architecture_simple.svg; parsed as XML, a PNG made from it and looked at]

Renders cleanly. The retrieve loop reads correctly (agent → tools → graph → back to agent with evidence), the faithfulness block is the amber centerpiece, and the corrections are all in. Presenting both figures.

[both SVG files presented]

There's the simplified version — `ReTraceRx_architecture_simple.svg`, agent-centric like your sketch but corrected. It reads as a loop: **Disease query → Agent → Tools → OptimusKG (Neo4j) → back to the Agent** with evidence paths/scores/citations, then **Agent → Faithfulness (enum-constrained + verified) → Ranked candidates → evaluated vs repoDB**. The amber Faithfulness block is the visual anchor, and the deferred items (TxGemma property tool, 3-hop retrieval) are noted in a footnote as roadmap rather than shown as built.

You now have two figures: this simple one for a quick "how it works" read (talks/README/intro), and the detailed five-phase `ReTraceRx_architecture.svg` for §3 of the report. A couple of choices to make:

Which goes in the report? My suggestion is the **detailed** one in §3 (it maps to the phase structure the report is organized around) and the **simple** one earlier — in §1/§2 or the demo/README — as the at-a-glance orientation. If you'd rather lead §3 with the simple figure and move the detailed one to an appendix, that's a one-line swap in the embed; tell me which and I'll set it.

One accuracy note carried into both diagrams: the OptimusKG node/edge counts and the "1,565 reachable whitelist" are from the status records — still worth the Phase-A cross-check we flagged, since both figures now display those numbers. If any change, I'll regenerate both so they stay consistent.

Want me to update the report to embed the simple figure somewhere, do the Phase-A reconciliation, or convert everything to Word/PDF for submission?
```

### E40 — The README (turn 79)

Reply to turn 78. The README file is marked by a bracket line; it is mapped in §5.2.

```text
The run-order skeleton is essentially README material, and the pieces (structure, preambles, deploy commands, artifacts) are all established. I'll write a repo README bound to the actual flat layout and the two-venv workflow, following the report's honest framing.

[the README written as one file, README.md; a sandbox check of its length, of four strings and of the three files it links to; the file presented]

`README.md` is done — bound to the actual flat repo layout and the two-venv workflow, following the report's honest framing. It cross-references the report and both architecture figures (all confirmed present alongside it).

What's in it: the thesis + a key-results table (with the artifact path for each number), the simple architecture figure embedded up top, the flat `scripts/` layout, requirements, three-part setup (uv envs / Neo4j / vLLM), the **reproduction run-order** with the dependency-spine note (`A → D1/D2 → B → C → D3–D8 → E`) and **both** session preambles (data-pipeline vs serving), a phase table with honest statuses, the Phase-E deploy/demo commands (preflight → `e1_up` → healthcheck → `uvicorn`/`streamlit`, plus the SSH port-forward and the demo picker), a "where the results live" map, determinism notes, limitations/roadmap, and an attribution/licensing section.

A few deliberate choices worth confirming against your intent:

I kept the **dashboard out of the main flow** per your decision — `e5_dashboard.py` is listed once as an optional local viz with an explicit "not a deliverable" note, since the file exists in the repo but the evaluation deliverable is the report. C7 is marked **deferred** in the phase table rather than omitted. The **attribution section** states what I'm confident about (repoDB CC-BY 4.0 requiring AACT/DrugCentral/UMLS citation, verified earlier) and flags everything else — especially the OptimusKG↔PrimeKG derivation and license — as "verify against the distribution before release," rather than asserting license terms I can't confirm.

Two things still carried over as your call, both flagged in the README itself: the **Phase-A counts** (node/edge totals, 1,565 whitelist, the leakage figure) appear in the README, report, and both diagrams, so if the cross-check shifts any of them, tell me and I'll update all four consistently; and whether OptimusKG-2.0 is PrimeKG-derived needs your confirmation for the attribution line. If you'd like, I can add license badges, a `NOTICE` file skeleton, or convert the report + README to PDF/Word for submission.
```

### E41 — Grouping the report into parts (turn 81)

Reply to turn 80. Discussion only, as the user asked.

````text
Good instinct — the report currently jumps from the front-matter sections (§1–§4: Abstract, Problem, Approach, Related work) straight into the phase-by-phase sections (§5–§10) at the same heading level, so there's no visual signal that §5–§10 are a different *kind* of content (the system-and-results walkthrough) than §1–§4 (the framing).

**The clean option: introduce a heading hierarchy (a "part" level above the sections).**

Right now everything is `##` (H2), so all twelve sections sit flat. The fix is to add one level above. Since your sections are already `##`, you have two workable routes:

The **more robust route** is to demote the sections to `###` and use `##` as the grouping "part" level. So you'd get something like three parts — a framing part (§1–§4), a system-and-evidence part (§5–§10), and a closing part (§11–§12) — each as an `##`, with the numbered sections beneath them as `###`. Markdown only gives you six heading levels and no native "part" construct, so borrowing the top level for parts and shifting sections down one is the idiomatic way to express "these belong together."

The **lighter-touch route**, if you don't want to touch all twelve section headings, is to leave the sections at `##` and insert a single `#` (H1) "part" heading before §5 (and optionally before §1 and §11). H1 above H2 reads as a super-group. The catch: many reports reserve H1 for the document title, so if your report has a top-level title as `#`, adding more `#`s competes with it and can look odd in rendered output and auto-generated tables of contents. That's why demoting to `###` and using `##` for parts is usually cleaner.

**How the markdown change looks (illustrative — not applied to your file):**

Under the lighter route, before your current `## 5. Data foundations (Phase A)` you'd insert a divider and a part heading:

```markdown
---

# Part II — System & Evidence
```

Under the robust route, that part heading stays `##` and every section from §5 to §10 changes its leading `##` to `###`:

```markdown
## Part II — System & Evidence

### 5. Data foundations (Phase A)
...
### 10. Deployment & demo (Phase E)
```

**A naming suggestion for the group**, since §5–§10 are the phase walkthrough plus reproducibility and deployment: something like *"System & Evidence,"* *"The System, End to End,"* or *"Pipeline & Results (Phases A–E)."* If you also group §1–§4 and §11–§12, a symmetric trio reads well: *Framing* (1–4) → *System & Evidence* (5–10) → *Assessment & Outlook* (11–12).

**Two practical notes.** First, if you renumber or re-level, check anything that references section numbers — you have inline cross-references like "reported as static tables in §8" and "see §11," and an auto-generated table of contents if your renderer builds one; those should still point correctly. Keeping the `§N` numbers as-is while only adding part groupings avoids that entirely, which is another argument for the lighter route or for keeping section numbers unchanged when demoting. Second, whichever route you pick, put a `---` rule before each part heading — it reinforces the grouping visually in renderers that don't style heading levels very distinctly.

My recommendation: the robust route (parts at `##`, sections demoted to `###`) if you're willing to touch the six-to-twelve headings, because it survives PDF/Word conversion and TOC generation cleanly; the single-`#`-before-§5 route if you want a one-line change and your document has no competing `#` title. Want me to apply whichever you choose?
````

### E42 — A heading for the first part (turn 83)

Reply to turn 82.

```text
Following the symmetric trio, **Part I covers §1–§4 — the Abstract, Problem statement, Approach & architecture, and Related work & novelty.** The connective tissue there is that none of them are results yet; they set up *what the project claims and why it's positioned the way it is*. So the heading wants to signal "framing / motivation / setup," to contrast with Part II's "system & evidence" and Part III's "assessment."

Good options, roughly best-first for a technical report:

- **Motivation & Approach** — the most accurate, since §1–§4 are exactly problem-motivation plus the proposed approach and how it differs from prior work. Pairs cleanly with "System & Evidence" and "Assessment & Outlook."
- **Framing & Positioning** — leans into the fact that §2 (relevance) and §4 (novelty vs CLADD/K-Paths/etc.) are about *positioning* the work; fits your report's "framing rule" language nicely.
- **Overview & Context** — safe and conventional; reads as the orienting front-matter before the deep dive.
- **Problem & Approach** — plainest; mirrors the two load-bearing sections (§2 problem, §3 approach) and is very common in papers.

I'd pick **"Motivation & Approach"** — it's the most faithful to what §1–§4 actually contain, and the three parts then read as a clean progression: *Motivation & Approach → System & Evidence → Assessment & Outlook*.

One caveat worth a glance before you commit: the Abstract (§1) sitting *inside* a part called "Motivation & Approach" is slightly unusual — abstracts often float above the part structure as standalone front-matter. If that bothers you, two easy fixes: leave §1 above the Part I heading (so Part I opens at §2, "Problem statement"), or rename to something that comfortably includes an abstract, like **"Overview & Context."** If you keep the abstract inside, "Motivation & Approach" still reads fine — just know the abstract is technically a summary of the whole, not only of Part I.
```

### E43 — The markdown for parts, sub-parts and dividers (turn 85)

Reply to turn 84.

````text
Here's the markdown, using the robust route (parts at `##`, the numbered sections demoted to `###`). I'll show the pattern once, then the rules.

## The pattern

```markdown
# ReTraceRx: A Faithfulness-Constrained... Co-Pilot for Drug Repurposing
### with an honest diagnosis of the 2-hop retrieval ceiling

---

## Part I — Motivation & Approach

### 1. Abstract
...body...

### 2. Problem statement & relevance
...body...

### 3. Approach & architecture
...body...

### 4. Related work & novelty
...body...

---

## Part II — System & Evidence

### 5. Data foundations (Phase A)
...body...

### 6. Retrieval (Phase B)
...body...
```

…and so on through §10, then a final `---` and `## Part III — Assessment & Outlook` above §11–§12.

## The rules

**Levels.** `#` (H1) stays as the document title only — one per document. `##` (H2) becomes the **part** level. `###` (H3) becomes the **section** level (your §1–§12). Any subheadings that currently live *inside* a section move down one too — so a `###` inside a section becomes `####`. The shift is uniform: whatever depth something was, add one `#`.

**Dividers.** A horizontal rule is three or more hyphens on their own line, `---`, with a **blank line before and after it** (without the surrounding blank lines some parsers read `text` + `---` as a Setext H2 underline instead of a rule). Put one `---` *before each* `## Part` heading. You do **not** need a `---` between every `###` section — that would over-segment; the part rules are the structural beats. If you want light separation between sections too, a rule between them is optional and purely stylistic.

**Part heading text.** `## Part I — Motivation & Approach`. Use an em dash `—` (or a hyphen) between the label and the name; keep it consistent across all three. The "Part I / II / III" numbering is literal text in the heading, not auto-generated.

**Spacing.** One blank line between a heading and the body that follows it, and a blank line before the next heading. Headings need a space after the `#`s (`### 5. Data…`, not `###5.`).

## Two things to watch when you demote

Because you're changing heading depth, two downstream things can shift:

Your **inline cross-references** (`§8`, `§11`, "reported as static tables in §8") are just literal text, so they keep working — the `§N` numbers don't come from the heading level. Good. But any **auto-generated table of contents** (if your renderer builds one from headings) will re-nest: parts become top-level TOC entries and sections become children. That's the desired outcome, just confirm your converter (especially for PDF/Word) treats `###` as a real outline level and doesn't, say, cap the TOC at H2.

And the **anchor links** some renderers generate from headings are unaffected by level (they're derived from the heading *text*, e.g. `#5-data-foundations-phase-a`), so internal links by slug still resolve; only links that depended on a specific level in a strict outline would need a check.

If you'd rather avoid touching all twelve sections, the lighter alternative keeps sections at `##` and inserts a single `# Part …` (H1) before §5 — but that only works if your document has no `#` title competing with it, which yours does, so the demote-to-`###` route is the clean one here.
````

### E44 — The simple diagram without two texts (turn 87)

Reply to turn 86.

```text
[sandbox: a short script removes " (simplified)" from the title and the footnote line from the simplified diagram and writes the result as a new file, ReTraceRx_architecture_simple_clean.svg; the file parsed as XML, a PNG made from it and looked at]

Both edits applied cleanly — the heading now reads "ReTraceRx — agent & tools" and the deferred footnote at the bottom is gone. Everything else (layout, the retrieve loop, the amber faithfulness block, the repoDB eval) is unchanged.

[file presented]

Done — `ReTraceRx_architecture_simple_clean.svg`, with "(simplified)" removed from the title and the deferred-items footnote removed from the bottom. Validated as well-formed and rendered above to confirm nothing else shifted.

I saved it as a new file rather than overwriting the original, so both versions exist. Two small things to note: the README currently embeds `ReTraceRx_architecture_simple.svg` (the version with those elements), so if you want the README to use this cleaned one, either rename this file over the original or tell me and I'll update the embed reference. And with the TxGemma/3-hop footnote gone, the deferred items are now only mentioned in the report's §11 (Limitations) and the README roadmap — which is fine, since the diagram is meant to show what exists, not the roadmap.
```

### E45 — Why 3-hop retrieval was not done: first answer (turn 89)

Reply to turn 88. Withdrawn at turn 91 (§8.3).

```text
Short answer: I don't actually have that in front of me. Nothing in the materials we've worked from — the Phase A–D status records, the E-stage how-to, or the report — states *why* 3-hop wasn't done. Every reference to it (report §11, the README roadmap, OB-1) frames 3-hop as the **scoped next lever**, i.e. deliberately deferred future work, not something attempted and found impossible. So I'd be inventing a cause if I gave you a definitive one.

That distinction matters for how you phrase it: "not possible" and "not done this iteration" are different claims, and the honest one is the latter. If a grader asks "why not just do 3-hop?", the defensible answer is scoping, plus the concrete costs that make it a non-trivial extension rather than a flip of a parameter. Those costs are inferable from what the project already established, and any of them is a legitimate reason it was out of scope:

The most likely binding one is **combinatorial blow-up on a hub-heavy graph.** You already measured that 2-hop needed 560 hubs blacklisted to stop promiscuous genes from flooding the candidate pool. A third hop multiplies through those high-degree nodes — the Bonner et al. (2022) finding you're citing is exactly that biomedical KG performance is dominated by hub topology — so 3-hop retrieval and scoring explodes in candidate count and query cost unless you design new pruning, which is real work, not a config change.

Second, **evaluation integrity.** Your whole rigor story rests on leakage control and circularity stratification. A longer metapath re-opens the leakage question — a 3-hop path can reconstruct the removed disease–drug relationship through intermediate nodes — so you'd have to re-derive which 3-hop paths are genuinely graph-independent (Stratum-A) versus circular, and re-freeze the strata. Extending the path without redoing that analysis would quietly undermine the honesty that is the project's main claim.

Third, **the contract and faithfulness machinery would need to absorb longer paths** — serialization, `compute_path_id`, the enum-constrained citation set, and the verifier all currently assume the 2-hop shape; none of that is conceptually blocked, but it's engineering that wasn't in scope.

So my honest recommendation: don't write "3-hop was not possible." Write that 2-hop is the *structural cause* of the near-zero novel recovery (a novel candidate lacks the shared disease-gene that a 2-hop path requires), and that 3-hop is the scoped extension to reach those candidates — with the caveats that it requires new hub-pruning and a re-stratification of leakage/circularity before the numbers would be trustworthy. That's both accurate to what you did and stronger than claiming an impossibility.

If there *is* a specific reason in your notes — a compute budget, a Neo4j query-timeout wall you hit, an explicit decision logged somewhere — point me at it and I'll phrase it precisely; I just won't manufacture one.
```

### E46 — Why 3-hop retrieval was not done: after the look-up (turn 91)

Reply to turn 90. Its closing question was not answered (§9).

```text
[a search of all project documents for "3-hop", "2-hop", "OB-1" and similar strings]

I was wrong to hedge — the status docs *do* state the reason explicitly, in Phase B. It's not "not attempted," and it's not a vague scoping choice. It was **attempted, and it failed on tractability.** Here's what the records actually say.

The binding cause is **combinatorial explosion on dense disease-gene fan-out.** Decision D-B11: 3-hop explodes on dense `DIS_GEN` fan-out (1,901 diseases with >1,000 gene associations); intractable even at 90s. The errata entry E-B9 says the same and adds that they tried the obvious escape hatch and it didn't work: 3-hop metapath explodes on dense `DIS_GEN` diseases (1,901 with >1,000 gene assocs); times out even at 90s and pathway-only bridging. Per-query 2-hop fallback ruled out (dense diseases are the majority).

It also **actually broke a run** before they capped it — failure B3-1: 3-hop expansion timed out mid-B7 and crashed the whole run (uncaught `TransactionTimedOutClientConfiguration`). They patched B7 to record a timeout as a 0-candidate outcome, then set `max_level 2` to remove the timeouts entirely.

So the precise, defensible statement is: **3-hop retrieval was attempted and is intractable on this graph with a naive traversal — it times out (>90s, transaction-timeout crashes) because ~1,901 diseases each have >1,000 gene associations, so a third hop fans out combinatorially through those high-degree gene nodes; the natural per-query "fall back to 2-hop only when 3-hop is too big" workaround was ruled out because the dense diseases are the majority, not the exception.** That lines up exactly with the hub-topology cost I inferred earlier, and now you have the specific numbers behind it.

Two important corrections to how this should be framed in the report/README, both grounded in the docs:

First — it's **"intractable without proper machinery," not "impossible."** OB-1 specifies *how* it becomes tractable: Must be BFS with strict per-level `limit`, or precomputed mechanism subgraphs — NOT a per-query 2-hop fallback. So the honest phrasing is "naive 3-hop is intractable; tractable 3-hop requires bounded BFS or precomputed mechanism subgraphs" — which is stronger than "not possible" and matches your roadmap framing.

Second — the docs tie it to the recovery result more tightly than the report currently does: OB-1 is called the only lever that could move Stratum-A recall off 0.0, and notes every Stratum-A miss is plausibly a drug one interaction from the disease gene — i.e. exactly one hop out of reach. That's a compelling sentence worth quoting in §11.

So your report's §11 line ("3-hop is the scoped lever") is directionally right but undersells the evidence. I'd suggest tightening it to something like: *"Naive 3-hop retrieval was attempted and is intractable on this graph — a third hop fans out combinatorially through the ~1,901 diseases with >1,000 gene associations, timing out past 90s (D-B11/E-B9). Tractable 3-hop therefore requires bounded per-level BFS or precomputed mechanism subgraphs (OB-1), not a per-query fallback; it is the single lever that could move Stratum-A recovery off zero, since each novel miss is plausibly one interaction from the disease gene."* Want me to update §11 of the report and the README roadmap with that grounded version?
```

### E47 — The summary (turn 93)

Reply to turn 92. The last turn of the chat.

```text
ReTraceRx is a self-hosted Graph-RAG drug-repurposing agent that grounds an LLM in a leakage-controlled knowledge graph, enum-constraining every citation. Results: zero fabricated citations across ~7,300 picks, calibrated abstention (2–6%), but novel-recovery near-zero for all systems—an honest diagnosis that the 2-hop retrieval ceiling, not reasoning, bounds repurposing performance.
```

---

End of the Phase E conversation record.
