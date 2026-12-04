# M1 · The thirty-second system — what ReTraceRx does, and the one thing it guarantees

> **ReTraceRx walkthrough, module 1 of 12.** Prev: [M0 · Orientation](M00-orientation.md) · Next: [M2 · Repo anatomy & run order](M02-repo-anatomy.md)

<!-- register-addition:start -->

> **Added 4 December 2026.** This module has been compared with the reconciled register in [docs/reconciliation/](../reconciliation/REGISTER.md). 2 statements below carry a correction note directly underneath, and 1 further point is listed in the last section, "Corrections and additions from the reconciled register". The text written on 14 November 2026 is unchanged.

<!-- register-addition:end -->

## The short version

You type in a disease. ReTraceRx returns a ranked list of existing drugs that might treat it, and for each drug it points to specific chains of known biological facts that connect the drug to the disease. If it cannot find such evidence, it says so and returns nothing. It never returns a drug with made-up evidence.

That last sentence is the whole point of the project. The system was tested on three sets of exam diseases (134, 295 and 353 diseases). Across them it judged 7,304 drug suggestions, and not one cited evidence that failed to check out. What it does **not** do is find genuinely new drug uses better than chance, and neither does any system it was compared with. The project measured that honestly and worked out why. This module explains the system from start to finish, the mechanism behind the guarantee, and the reason new uses stay out of reach.

## Words used in this module

- **Drug repurposing**: finding a new disease that an already-approved drug could treat.
- **Indication**: a disease a drug is approved to treat. "Metformin is indicated for type 2 diabetes."
- **Knowledge graph**: a database made of **nodes** (things such as drugs, genes and diseases) and **edges** (known relationships between two things, such as "this drug blocks this gene's protein").
- **Path**: a chain of edges that leads from one node to another. A path from a disease to a drug is a piece of evidence that the two are biologically connected.
- **Hop**: one edge along a path. "Disease to gene to drug" is a two-hop path.
- **Large language model (LLM)**: a text-generating program such as the one used here, Qwen 3.5-9B. It produces fluent text and can state false things confidently.
- **Fabricated citation**: a reference to evidence that does not exist. The project's documents also call this hallucination.
- **Grounded**: restricted to answering from supplied evidence. The **grounded agent** is the system this project built. The **ungrounded LLM** is the same language model asked the same question with no graph to consult.
- **Retrieval**: the search step that collects candidate drugs and their paths from the graph before the language model sees anything.
- **Holdout**: a set of known-correct drug–disease pairs hidden from the system and used as exam questions. The project made three, called **splits**: random, drug-cold and disease-cold (M4).
- **Candidate list**: the 1,565 marketed drugs the system is allowed to suggest. The code calls it the whitelist.
- **Stratum A**: the exam questions whose answer was *not* already written in the original graph as an indication. These are the only fair test of finding something new. Stratum B is the rest.
- **Baseline**: a simpler system run on the same exam for comparison.
- **Abstention**: the system declining to answer.

## 1. What goes in and what comes out

The running system is a fixed sequence of five steps. Nothing in it loops or improvises.

| step | what happens | example |
|---|---|---|
| 1. Link | The disease text is matched to one node in the graph. Exact name match is tried first, then near-spellings, then a meaning-based match. If the match is weak the system offers alternatives or stops. | "type 2 diabetes" becomes node `MONDO_0005148` |
| 2. Retrieve | A graph search walks two hops out from the disease: first to genes associated with the disease, then to drugs that act on those genes. Only drugs on the candidate list are kept. The drugs are scored and the top 20 are kept, each with up to 3 of its best paths. | 233 drugs found for type 2 diabetes, per the Phase B record |
| 3. Reason | The language model is shown the top 10 drugs one at a time, each with its own paths, and must answer three things: which of these paths it cites, how confident it is (0 to 1), and whether the paths support the drug (yes or no). | one small answer per drug |
| 4. Verify | A separate piece of code re-checks every cited path. | see section 3 |
| 5. Assemble | Drugs the model supported, with checked citations, are returned in ranked order. If there are none, the system abstains and gives the reason. | ranked list, or "no candidate had support" |

The model is Qwen 3.5-9B, an openly downloadable language model, run on the project's own machine rather than through a commercial service. It is used as downloaded, with no extra training. It is run with settings that remove all randomness, so the same question gives exactly the same answer every time.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "It is run with settings that remove all randomness, so the same question gives exactly the same answer every time.". This is true only in part. The settings make one request repeatable, and a recorded check confirmed that for one pair of requests. Two complete runs over the same exam questions were not identical. The stored fabrication files count 314, 634 and 843 picks marked 'not supported' (disease-cold, random, drug-cold); the stored per-pick files of the confidence measurement, from a second run, count 315, 632 and 841. The way the model is loaded matters too: for the same ten diseases, the model loaded inside the Python process supported 62 of 100 picks, the served model 73. Register rows: [R-C-24](../reconciliation/register/C.md#r-c-24), [R-C-04](../reconciliation/register/C.md#r-c-04).

<!-- register-addition:end -->

The whole project is five phases of work, of which the running system above is the end product:

| phase | what it builds | covered in |
|---|---|---|
| A. Data | The knowledge graph, the exam questions, the candidate list | M3, M4, M5 |
| D, first part | A statistical baseline that predicts drug–disease links from the graph's shape alone | M6 |
| B. Retrieval | Steps 1 and 2 above | M7 |
| C. Agent | Steps 3 to 5 above, plus the ungrounded comparison | M8, M9 |
| D, second part | The exam results for every system | M10 |
| E. Serving | A web page and programming interface for trying it | M11 |

## 2. One graph has to do two jobs, and they conflict

The knowledge graph is called OptimusKG. The version used has 190,531 nodes and 21,813,816 edges. The project needs it for two things at once.

**Job one: the evidence library.** The system may only claim what it can cite, and a citation is a path through this graph.

**Job two: the exam.** To test whether the system can discover drug uses, you hide some known uses and see whether it finds them. The list of known uses comes from a public dataset called repoDB: 8,390 drug–disease pairs with an approved use, of which 3,943 could be matched to nodes in this graph.

The conflict is that the graph arrives with the answers already in it. It contains edges that directly say "this drug is indicated for this disease". A system allowed to read those would score perfectly by looking the answer up. So the project removed every edge saying that a drug treats, is used off-label for, or must not be used for a disease or symptom: 79,949 edges, including all 70,380 edges of any kind between a drug and a disease. The graph the system searches has no direct drug-to-disease edge left.

Removing the answers stops the system from reading them. It does not make the exam independent of the graph, and this is the subtle part. The project checked how many of its exam answers had been sitting in the graph as indication edges before removal:

- 3,752 of 3,969 matched pairs, which is 94.5%, were already indication edges.
- Those edges and the exam answers trace back to the same upstream database (DrugCentral is named as a source on 3,713 of the 3,752).
- Only 217 pairs, 5.5%, were not.

The project calls this **circularity**. When the system "finds" one of the 94.5%, it is rebuilding a fact the graph's makers already knew, using the genes and other facts that sit around that drug and disease in the graph. That is a real test of something, but it is not discovery. The small remainder, Stratum A, is the only place where finding the answer would mean finding something the graph did not already state. After the pairs are divided into the three exams, Stratum A contains 38 questions in the random exam, 31 in the disease-cold exam and 24 in the drug-cold exam.

Every result in this project has to be read with that split in mind. M4 covers how it was done.

## 3. The guarantee: a citation cannot be invented

Most systems that try to keep a language model honest either ask it nicely in the instructions or check its output afterwards and discard bad answers. ReTraceRx does something stricter. It makes an invented citation impossible to write in the first place. There are three parts.

**Part one: every path gets a fingerprint.** When the retrieval step collects a path, it computes a short identifier from the path's exact contents, such as `p_3fa9c1d2e0`. The same path always gets the same identifier, and any change to the path changes the identifier. The code is five lines in [b5_serialize.py](../../scripts/b5_serialize.py#L38-L42).

**Part two: the model can only pick from a list.** A language model writes its answer one small piece at a time. A technique called **guided decoding** lets the surrounding software restrict which pieces are allowed next, so that the finished answer is forced to fit a template. Here the template says the citations must be chosen from a fixed list (programmers call such a list an **enum**), and the list is exactly the identifiers of the paths retrieved for the one drug being judged. The model cannot type an identifier that is not on the list, because the software will not let those characters come out. It cannot even cite a real path that belongs to a different drug. The template is built in [c2_agent.py](../../scripts/c2_agent.py#L114-L143).

The template has no free-text field at all. The model returns only a list of up to three identifiers, a confidence number and a yes or no. The project learned the hard way that a free-text field can run on until the answer is cut off mid-way, so it removed it.

**Part three: a second check anyway.** After the model answers, separate code confirms that each cited identifier is one that was retrieved and that it still matches its path's contents ([c3_verify.py](../../scripts/c3_verify.py#L41-L53)). During testing, a sample of the retrieved paths is also looked up edge by edge in the graph database to confirm they exist ([c3_verify.py](../../scripts/c3_verify.py#L141-L153)). This is a safety net. Part two is what does the work.

**What was measured.** A "pick" is one drug judged for one disease.

| exam | diseases | picks | picks with a citation that failed checking | picks the model itself marked "not supported" | diseases where the system abstained |
|---|---|---|---|---|---|
| disease-cold | 134 | 1,290 | 0 | 314 | 3 |
| random | 295 | 2,733 | 0 | 634 | 17 |
| drug-cold | 353 | 3,281 | 0 | 843 | 21 |

Sources: the three files named `c3_faithfulness_<exam>_plus_true.json` in [data/phaseC/](../../data/phaseC/).

Three things about these numbers are easy to misread.

1. **About a quarter of picks are reported as "unfaithful", and that does not mean fabricated.** The result files give a figure of 0.23 to 0.26 per exam. Every one of those picks is the model saying "these paths do not support this drug". That is the model declining to vouch for a candidate, which is the behaviour you want. The count of picks where it claimed support and the citation failed is zero in all three exams.
2. **The ungrounded comparison scores 1.0 by definition.** The same language model asked without the graph has no paths to cite, so every one of its picks counts as uncited. The gap of 0.74 to 0.77 between the two systems shows that grounding makes checking possible. It does not show that the underlying model is poor.
3. **The confidence score is consistent with the model's own verdict, not with medical truth.** The model's confidence separates its supported picks from its unsupported ones almost perfectly (a score of 0.99 on a scale where 0.5 is coin-flipping and 1.0 is perfect; see [c8_calibration_disease_cold.json](../../data/phaseC/c8/c8_calibration_disease_cold.json)). But confidence and verdict are produced together by the same model in the same answer. The figure shows the model is self-consistent. Nobody has checked the confidence against whether the drug actually works.

What the guarantee covers, then, is narrow and solid: **every cited path is a real path in the graph.** It does not promise that the path is a good reason to use the drug.

## 4. Why no system finds genuinely new uses

Section 2 said Stratum A is the fair test of discovery. Here is how every system did on it. The measure is **mean reciprocal rank (MRR)**: for each exam question, find the position of the correct drug in the system's ranked list, take one divided by that position, and average over all questions. A system that always ranks the correct drug first scores 1.0. Each ranking is over the 1,565 candidate drugs, plus the correct drug when it is not one of them.

| system | random exam (38 questions) | disease-cold exam (31) | drug-cold exam (24) |
|---|---|---|---|
| Grounded agent | 0.0285 | 0.0018 | 0.0051 |
| Graph search and scoring only, no language model | 0.0110 | 0.0019 | 0.0052 |
| Statistical baseline (M6) | 0.0282 | 0.0036 | 0.0111 |
| Ungrounded LLM | 0.0287 | 0.0020 | 0.0082 |
| Drugs in shuffled order | 0.0040 | not run | not run |

Source: [d7_percell_ci.csv](../../artifacts/d7_stats/d7_percell_ci.csv), rows for stratum `A_independent` and mode `plus_true`.

All of these are close to zero. On the disease-cold exam, which the project treats as its main result, no system placed a single Stratum-A answer in its top 10. When the agent is compared with each other system question by question, none of the differences is statistically meaningful ([paired_summary.csv](../../data/phaseC/paired/paired_summary.csv); M10 explains how to read it).

For the two systems that rely on the graph search, the agent and the search-only baseline, the cause is that the correct drug almost never reaches the list the model gets to judge. Two limits stack on top of each other.

**Limit one: most of the answers are not on the candidate list.** The search only returns drugs on the 1,565-drug candidate list ([b3_retrieve.py line 109](../../scripts/b3_retrieve.py#L109)). Of the 93 Stratum-A questions across the three exams, the correct drug is on that list for only 14: 6 in the random exam, 4 in disease-cold and 4 in drug-cold. For the other 79 the search cannot return the right answer however far it walks.

**Limit two: the two-hop search misses the rest.** The search follows one pattern: disease to an associated gene, then gene to a drug that acts on it. A drug connected to the disease only through a longer chain, for example through a second gene or a biological pathway, is invisible to it. Of the 14 questions that survive limit one, the search found the correct drug for 1.

That single find is worth a closer look, because it is the agent's only Stratum-A success (it ranked the drug first). The pair is valproic acid for epilepsy. It counts as Stratum A because it was not an *indication* edge in the original graph, but it *was* present as an "off-label use" edge, which was also removed. So even the one hit is not a new discovery.

The statistical baseline and the ungrounded model do not depend on the search, and they are near zero for their own reasons, which M6 and M9 cover.

The project's stated next step is to extend the search to three hops. A plain three-hop search was tried and did not finish in the 90-second time limit, because many diseases are linked to more than a thousand genes and each extra hop multiplies the work. M7 and M12 discuss what a workable version would need. Note what limit one implies, though: a longer search can only help with questions whose answer is on the candidate list.

## How the code does it

- The five steps are five functions in [c2_agent.py](../../scripts/c2_agent.py): `link_node`, `retrieve_node`, `reason_node`, `verify_node` and `assemble_node`. The file's opening comment ([lines 2 to 33](../../scripts/c2_agent.py#L2-L33)) states the agent's job in the author's words: to justify, re-order, demote and abstain, not to recover new drugs.
- The agent reaches the graph only through helper functions in [b6_tools.py](../../scripts/b6_tools.py#L44-L69) (`link_entity`, `retrieve_candidates`, `score_pair`), which wrap the linking, search and scoring code from Phase B.
- The search pattern and its limits are settings in [b3_metapath.json](../../data/retrieval/b3_metapath.json): minimum and maximum path length are both 2, at most 500 paths, 90-second time limit. The numbers "top 20 drugs, 3 paths each" are `TOP_K` and `TOP_M` in [b4_config.json](../../data/retrieval/b4_config.json). "Top 10 judged" is `REASON_TOP_K` in [c0_config.py](../../scripts/c0_config.py#L114).
- Randomness is removed by two settings sent with every request to the model: temperature 0, which makes it always choose its single most likely next piece of text, and a fixed starting number for any remaining random choices (a **seed**, here 20260727). See [c1_reasoner.py](../../scripts/c1_reasoner.py#L188). A recorded check confirmed two identical requests gave byte-for-byte identical answers ([e1_healthcheck.json](../../data/phaseE/e1_healthcheck.json)).
- Whether an exam question is Stratum A is decided in one line of the scoring code ([d3_evaluate_kge.py line 84](../../scripts/d3_evaluate_kge.py#L84)): a pair is "circular" only if it was a removed edge of the kind `INDICATION` between a drug and a disease.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "Randomness is removed by two settings sent with every request to the model". This is true only in part. The two settings are sent only when the model is reached through the vLLM server. That happens only if the setting REASONER_BACKEND is set to vllm by hand; the Phase E session file serve_env.sh sets it, and the session lines for Phases A to D do not. Otherwise the Phase C scripts load the model inside the Python process, which gives different answers. The recorded check compares one pair of identical requests; two complete runs stored in the repository differ by one or two picks per exam. Register rows: [R-C-03](../reconciliation/register/C.md#r-c-03), [R-C-24](../reconciliation/register/C.md#r-c-24).

<!-- register-addition:end -->

## Files to read, in order

1. [ReTraceRx_architecture_simple_clean.svg](../../ReTraceRx_architecture_simple_clean.svg): a one-picture view of the agent and its tools. [ReTraceRx_architecture.svg](../../ReTraceRx_architecture.svg) shows all five phases.
2. The report, sections 1 to 3: `git show cf4ef46:ReTraceRx_Report.md`.
3. [c2_agent.py](../../scripts/c2_agent.py#L2-L33), the opening comment, then the function `_build_candidate_prompt` on [lines 114 to 143](../../scripts/c2_agent.py#L114-L143). Those thirty lines are the guarantee.
4. [c3_faithfulness_disease_cold_plus_true.json](../../data/phaseC/c3_faithfulness_disease_cold_plus_true.json): the top of the file holds the totals quoted in section 3.
5. [a5_circularity.json](../../data/manifest/a5_circularity.json): the 94.5% measurement, in a file short enough to read in full.

## Discrepancies and traps

Marks: ⚠ = already recorded in the project's STATUS documents; 🔴 = found by this walkthrough and recorded nowhere else.

- 🔴 **"Stratum-A retrieval is zero on all three exams" is not what the scoring files show.** The Phase B STATUS document, the report (section 6) and the [README](../../README.md#L187) say the two-hop search finds none of the Stratum-A answers, and present this as true by definition because such a drug "lacks a shared disease-gene". Under the definition the scoring code actually uses, one of the 38 Stratum-A answers in the random exam is found (valproic acid for epilepsy), and the agent ranks it first. That is why the agent's top-10 rate on that exam is 1 in 38 and not zero. The cause is two different definitions. The scoring code treats a pair as already-known only if it was an `INDICATION` edge ([d3_evaluate_kge.py line 84](../../scripts/d3_evaluate_kge.py#L84)). The Phase B script that produced the "zero" treats a pair as already-known if it was any removed drug–disease edge, including off-label use ([b7_stratumA.py lines 12 to 21](../../scripts/b7_stratumA.py#L12-L21); the comment on line 12 says "indication rows" but the filter on line 14 keeps every drug–disease row). Why it matters: "Stratum A" does not mean exactly the same set of questions in Phase B as in the final results, and "zero by definition" overstates it. Checked by joining [d4_perquery_kge_plus_true.csv](../../artifacts/d4_harness/d4_perquery_kge_plus_true.csv) with [b7_random_perquery.csv](../../data/retrieval/b7_random_perquery.csv) and looking the pair up in [removed_edge_ids.csv](../../data/holdout/removed_edge_ids.csv). Listed in the [M12 register](M12-register-and-extensions.md).
- 🔴 **Stratum A is "not an indication edge", not "no shared gene".** The report describes a circular pair as one where the drug and disease share a gene, and a Stratum-A pair as one that does not. The measurement in [a5_circularity.json](../../data/manifest/a5_circularity.json) and the scoring code define it purely by whether the pair existed as an indication edge. The shared-gene description is an explanation of why two-hop search tends to find circular pairs. It is not how pairs were sorted.
- ⚠ **Most Stratum-A answers are outside the candidate list, which a longer search cannot fix.** The STATUS documents record the counts (Phase D notes that about 84% of these answers are not candidates; Phase B lists the same narrowing step by step). They still describe three-hop search as the only way to raise Stratum-A retrieval above zero. That holds for the 14 answers on the list and not for the other 79, because the search discards any drug not on the list. Checked against [candidate_whitelist_reachable.csv](../../data/holdout/candidate_whitelist_reachable.csv) and [b3_retrieve.py line 109](../../scripts/b3_retrieve.py#L109).
- ⚠ **The ungrounded model's 1.0 is a definition, not a measurement of how often it is wrong.** The result files label it "by construction (no paths)". Do not quote the 0.74 to 0.77 gap as "the grounded system is that much more accurate".
- ⚠ **The 0.99 confidence score measures self-consistency.** The STATUS documents and the report both say so. It is not evidence that confident picks are medically correct.

## Where this is recorded

| statement | ID | document |
|---|---|---|
| All drug–disease edges removed, 79,949 edges in total | E3, D29 | [Phase A](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| 94.5% circularity; lead with the 217 | section 4 "Circularity"; D22 | [Phase A](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| Stratum A is the primary result | D-D12 | [Phase D](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| Citations restricted to a list at generation time | D-C3 | [Phase C](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| One drug per model call | D-C5 | [Phase C](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| No free-text field in the template | D-C4, E-C4 | [Phase C](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| One shared fingerprint function | D-B18 | [Phase B](../status/RETRACERX_PHASE_B_STATUS_COMPLETED.md) |
| The three verifier checks | D-C6 | [Phase C](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| "Unfaithful" split into declined versus failed citation | D-D24; C-2 | [Phase D](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md); [Phase C](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| Ungrounded 1.0 is by construction | C-3 | [Phase C](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| Confidence score is self-consistency | OB-C7, C-6 | [Phase C](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| No randomness: temperature 0 and seed 20260727 | D-C14 | [Phase C](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| Search limited to two hops; three hops timed out | D-B11, E-B9 | [Phase B](../status/RETRACERX_PHASE_B_STATUS_COMPLETED.md) |
| Search returns only candidate-list drugs | D-B12 | [Phase B](../status/RETRACERX_PHASE_B_STATUS_COMPLETED.md) |
| Stratum-A retrieval reported as zero | section 4 "B7 Stratum-A"; C-1 | [Phase B](../status/RETRACERX_PHASE_B_STATUS_COMPLETED.md) |
| About 84% of Stratum-A answers are not candidates | ED6, D-D14 | [Phase D](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| Three-hop search as the next step | OB-1 | [Phase B](../status/RETRACERX_PHASE_B_STATUS_COMPLETED.md) |

<!-- register-addition:start -->

## Corrections and additions from the reconciled register (added 4 December 2026)

This section was added after the module was written. Nothing above it has been removed or reworded. Where a statement above needed a correction, a note beginning "Correction added" stands directly below the paragraph, list or table that holds it. The source is the reconciled register in [docs/reconciliation/](../reconciliation/REGISTER.md): a list of 397 checked points, made by comparing the records of the chats in which the project was built with the code, the stored files and this walkthrough. Each point has an identifier such as R-A7-01, which links to the full entry and its evidence.

### Statements in this module that are corrected

| Where | The module says | What is right | Register row |
|---|---|---|---|
| "How the code does it" | "Randomness is removed by two settings sent with every request to the model" | The two settings are sent only when the model is reached through the vLLM server. That happens only if the setting REASONER_BACKEND is set to vllm by hand; the Phase E session file serve_env.sh sets it, and the session lines for Phases A to D do not. Otherwise the Phase C scripts load the model inside the Python process, which gives different answers. The recorded check compares one pair of identical requests; two complete runs stored in the repository differ by one or two picks per exam. | [R-C-03](../reconciliation/register/C.md#r-c-03), [R-C-24](../reconciliation/register/C.md#r-c-24) |
| Section 1 | "It is run with settings that remove all randomness, so the same question gives exactly the same answer every time." | The settings make one request repeatable, and a recorded check confirmed that for one pair of requests. Two complete runs over the same exam questions were not identical. The stored fabrication files count 314, 634 and 843 picks marked 'not supported' (disease-cold, random, drug-cold); the stored per-pick files of the confidence measurement, from a second run, count 315, 632 and 841. The way the model is loaded matters too: for the same ten diseases, the model loaded inside the Python process supported 62 of 100 picks, the served model 73. | [R-C-24](../reconciliation/register/C.md#r-c-24), [R-C-04](../reconciliation/register/C.md#r-c-04) |

### Points this module did not have

Each line is the title of a register entry that is still open, which means the problem is still in the repository or could not be ruled out without running the project. Three marks say where the point was first written down: ⚠ in the project's own STATUS documents; 💬 in the chat records; 🔴 nowhere, it was found while the register was being built. "Stops or misleads a re-run" means that someone rebuilding the project from a fresh copy would be halted, or would get a different result without being told.

**Belongs with section 1, "What goes in and what comes out"**

- 💬 The served model and the in-process model give different answers, although documents and comments call them numerically consistent. *Stops or misleads a re-run.* ([R-C-04](../reconciliation/register/C.md#r-c-04))

<!-- register-addition:end -->

---
*Re-checked on 2026-11-14 against commit `57edc92`, the files under `data/` and `artifacts/`, and the four STATUS documents in `docs/status/`.*

*Next: [M2 · Repo anatomy & run order](M02-repo-anatomy.md) — how one flat folder of scripts holds a five-phase pipeline, the order to run it in, and what is and is not stored in the repository.*
