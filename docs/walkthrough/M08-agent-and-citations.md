# M8 · The agent and citations that cannot be faked (C1–C4) — the mechanism at the centre of the project

> **ReTraceRx walkthrough, module 8 of 12.** Prev: [M7 · Retrieval and the contract](M07-retrieval-and-contract.md) · Next: [M9 · Baselines, harness, calibration](M09-baselines-harness-calibration.md)

<!-- register-addition:start -->

> **Added 4 December 2026.** This module has been compared with the reconciled register in [docs/reconciliation/](../reconciliation/REGISTER.md). 3 statements below carry a correction note directly underneath, and 12 further points are listed in the last section, "Corrections and additions from the reconciled register". The text written on 14 November 2026 is unchanged.

<!-- register-addition:end -->

## The short version

This module answers: how does ReTraceRx stop a language model from inventing evidence? The answer is that the model is never free to write a citation. For each candidate drug it is handed a short list of evidence IDs, and the software that controls its output will only let it produce IDs from that list. A separate checker then re-tests every citation anyway. When the model finds no evidence it can stand behind, the system says so and returns nothing.

Measured over every disease in all three exams, the agent judged 7,304 candidate drugs and cited 15,772 pieces of evidence. None of those citations failed the check. For about a quarter of the drugs the model itself said the evidence was not good enough, and for 2–6% of diseases the agent declined to answer at all.

What this does not show is that the cited evidence is *good*. The checks prove that each citation points at a real retrieved path. Whether that path is a sound reason to use the drug is the model's own judgement.

## Words used in this module

- **Language model**: a program that produces text one small piece at a time, each time choosing among possible next pieces.
- **Token**: one of those small pieces, roughly a word fragment.
- **Agent**: a program that calls a language model as one step among others (looking things up, checking results).
- **Reasoner**: this project's name for its language model, Qwen3.5-9B.
- **JSON**: a plain-text format for structured data, made of named fields and lists.
- **Schema**: a description of what a piece of JSON must look like: which fields, what type each is, what values are allowed.
- **Enum**: a schema rule that a value must be one of a fixed list.
- **Guided decoding** (also called constrained decoding): controlling a language model's output token by token so that it can only produce text that fits a schema.
- **Contract**: the fixed-format bundle of candidate drugs and evidence paths produced by retrieval ([M7](M07-retrieval-and-contract.md)).
- **Path / path ID**: a path is one chain of graph facts linking a disease to a drug. Its ID is a fingerprint computed from the chain.
- **Pick**: one candidate drug that the reasoner has judged.
- **Supported**: the reasoner's own yes/no answer to "does this evidence support using this drug for this disease?"
- **Faithful**: the project's label for a pick that is both supported and backed by at least one citation that passed the check.
- **Abstain**: to decline to answer for a whole disease.
- **Split**: one of the three exams from [M4](M04-leakage-circularity-holdouts.md) (`random`, `disease_cold`, `drug_cold`).

## 1. The agent is a fixed five-step sequence

**What was done.** The agent is built with LangGraph, a library for wiring program steps into a flow that passes shared data along. Many agents built this way are loops in which the language model decides what to do next, over and over. This one is not. It is a straight line of five steps with early exits, defined in [c2_agent.py](../../scripts/c2_agent.py#L256-L273).

| Step | What it does | Can it end the run early? |
|---|---|---|
| 1. Link | Finds the disease's node in the graph | Yes, if the disease cannot be identified |
| 2. Retrieve | Gets the contract for that disease: up to 20 candidate drugs, each with up to 3 evidence paths | Yes, if no drugs come back |
| 3. Reason | Asks the reasoner about the top 10 drugs, one drug per question | Yes, if the reasoner supports none of them |
| 4. Verify | Re-checks every citation the reasoner gave | No |
| 5. Assemble | Orders the drugs and builds the result | — |

After each of the first three steps the agent checks a flag. If the step set "abstain", the run skips straight to step 5.

**Why a fixed sequence.** The agent is scored thousands of times in an evaluation that must give the same result on every re-run. A model that chooses its own next action can take different routes on different runs. A fixed route cannot.

**What the agent is and is not for.** It cannot add a drug that retrieval did not return. Its job is narrower: decide which retrieved drugs have evidence it will stand behind, put those first, push the rest down, and decline when there are none.

## 2. One drug per question

**What was done.** In step 3 the reasoner is asked a separate small question for each of the top 10 drugs ([c2_agent.py:146-168](../../scripts/c2_agent.py#L146-L168)). The question is short. It names the disease by its graph ID, names the drug, lists that drug's evidence paths as sentences with their IDs, and asks for a decision ([c2_agent.py:114-129](../../scripts/c2_agent.py#L114-L129)):

```
Disease: <disease id>
Candidate drug: <drug id> (<drug name>)
Mechanistic evidence paths:
  path <path id>: <the path as a sentence>
  ...
Decide whether these paths support repurposing this drug for the disease. Rules:
1. Cite only path ids listed above; never invent one.
2. confidence in [0,1]; supported=true only if a path plausibly links drug to disease.
Reply as JSON.
```

**Why one at a time.** An earlier design asked for one long ranked list covering every drug. Three things were wrong with it, and the per-drug design fixes each:

| Problem with one long answer | How one-per-drug fixes it |
|---|---|
| The answer ran past the length limit and was cut off mid-way, leaving unusable output | Each answer is three short fields and cannot grow |
| The list of citable IDs had to cover every drug, so the model could cite one drug's evidence for another | Each question's list holds only that drug's own paths |
| One bad answer lost the whole ranking | One bad answer loses one drug |

Each answer is limited to 128 tokens. On the serving setup used for the reported runs, the ten questions for a disease are sent at the same time.

## 3. The reasoner and its two ways of being run

**The model.** The reasoner is `Qwen/Qwen3.5-9B`, a freely downloadable language model with about nine billion internal numbers ("parameters"). It is used as published, with no extra training. It is loaded with each number stored in 16 bits ("FP16"), half the usual size; the Phase C STATUS records about 18 GB of graphics-card memory in use.

**Two ways to run it, one way to call it.** [c1_reasoner.py](../../scripts/c1_reasoner.py) offers the same three functions whichever way the model is run, so the agent's code does not change.

| | Inside the Python program | As a separate server |
|---|---|---|
| Tool | The `transformers` library | vLLM, a program that hosts a model and answers requests over the local network |
| Speed | One question at a time | Many questions at once |
| How the schema is enforced | A library called xgrammar filters each token | The server is sent the schema with the request and enforces it itself |
| Selected by | Default | Setting `REASONER_BACKEND=vllm` before running |

The Phase C STATUS records that all reported results were produced with the server, started by [c1_serve_vllm_fp16.sh](../../scripts/c1_serve_vllm_fp16.sh). The in-program route was too slow for full exams.

**Making answers repeatable.** Language models normally pick the next token with some randomness. Here that is switched off: the model always takes its single most likely token ("greedy" decoding, `temperature 0`), and a fixed starting number (`seed 20260727`) is passed for anything that still depends on chance ([c1_reasoner.py:185-191](../../scripts/c1_reasoner.py#L185-L191)). The server's software version is pinned to an exact fingerprint so that it cannot change between runs. Every question's output is appended to a log file, `logs/c_reasoner_calls.jsonl`.

One more setting matters. Qwen3.5 by default writes out a "thinking" preamble before its answer, which is not valid JSON. Requests to the server switch that off (`enable_thinking: false`).

## 4. How the answer is forced into a fixed shape

This is the mechanism the whole project is built around.

**The shape.** Each answer must be a JSON object with exactly three fields ([c2_agent.py:130-142](../../scripts/c2_agent.py#L130-L142)):

| Field | Type | Rule |
|---|---|---|
| `cited_path_ids` | A list of text values | At most 3 items, and **each item must be one of this drug's own path IDs** |
| `confidence` | A number | The question asks for 0 to 1 |
| `supported` | true or false | — |

**How the list of allowed IDs is built.** For each drug, the agent reads the `path_id` of every evidence path that the contract lists under that drug, and writes those IDs into the schema as the only allowed values for a citation. A drug has at most 3 paths (M7), which is why the list allows at most 3 citations. The schema travels with the question to the reasoner.

**How the rule is enforced.** A language model builds its answer one token at a time. At each step it gives a score to every token it knows. Normally the highest-scoring token is taken. Under guided decoding, a filter sits between the scoring and the choice. The filter knows the schema and knows what has been written so far, and at each step it removes every token that would make the answer break the schema. Only then is the best remaining token taken.

So when the model is part-way through writing a citation, the only tokens left available are ones that continue the spelling of an ID on the list. An ID that is not on the list cannot be produced, in the same way that a form with a drop-down menu cannot return a value that is not in the menu. This is prevention at the moment of writing, not a clean-up afterwards.

**Three consequences of this design.**

- **No free-text field.** The answer contains no explanation in words, deliberately. The filter enforces structure, types and allowed-value lists, but it does not enforce a maximum length for free text. An earlier version had a `rationale` field; the model kept writing until it hit the length limit and the JSON was cut off. Removing the field removed that failure.
- **A drug with no paths is not sent to the model.** A list of allowed values cannot be empty, so such a drug is marked "not supported" directly ([c2_agent.py:154-157](../../scripts/c2_agent.py#L154-L157)).
- **Some things are not enforced.** The schema does not require at least one citation, does not forbid repeating one, and does not limit `confidence` to between 0 and 1. In the stored results every confidence value does fall between 0 and 1.

## 5. Declining to answer: two levels

The system can say "no" at two different levels, and the difference matters for reading the results.

**Level 1: the whole disease (abstain).** The agent returns an empty list of drugs and a reason. There are three triggers:

| Trigger | Where | Reason text returned |
|---|---|---|
| The disease cannot be identified: the linker gave no confident match and its best alternative scores below 0.5 | Step 1 | "link too weak for …" |
| Retrieval returned no candidate drugs | Step 2 | "no 2-hop candidates retrieved (zero-candidate disease)" |
| The reasoner answered `supported: false` for every drug it was asked about | Step 3 | "no candidate had faithful mechanistic support" |

In the evaluation, an abstention counts as a miss for that disease. The agent is not given credit for declining.

**Level 2: a single drug (not supported).** The agent does answer for the disease, but the reasoner said `supported: false` for this particular drug. The drug stays in the list and is moved down.

**How the final list is ordered** ([c2_agent.py:214-246](../../scripts/c2_agent.py#L214-L246)):

1. Faithful picks (supported, with at least one citation that passed the check), highest confidence first.
2. The other judged drugs, in their retrieval order.
3. The retrieved drugs the reasoner was never asked about (positions 11 to 20), in their retrieval order.

Nothing retrieved is dropped, so the agent's list always contains everything retrieval found.

## 6. The verifier: three checks

Section 4 makes an invented citation impossible to write. The verifier, [c3_verify.py](../../scripts/c3_verify.py), checks anyway, so that the claim does not rest on one mechanism working perfectly.

| Check | Question it asks | What it would catch | When it runs |
|---|---|---|---|
| 1. Was it retrieved? | Is the cited ID among the paths in this disease's contract? | A citation of something retrieval never returned | Every citation, every run |
| 2. Does the fingerprint match? | If the ID is recomputed from the path's own chain of facts, is it the same? | A path whose contents were altered or corrupted after its ID was made | Every citation, every run |
| 3. Is it in the graph? | Does each fact in the path exist as an edge in the live graph database? | A stored or copied path that looks right but does not correspond to real edges | A sample, at the start of each evaluation run |

Checks 1 and 2 are one function, [verify_citations](../../scripts/c3_verify.py#L41-L53). It uses the path-ID function from M7. That function turns the chain of facts into compact text, computes a standard fingerprint (a SHA-1 hash) of the text, and keeps the first 10 characters. The verifier imports that one function and never has its own copy, because two copies could drift apart and make every real path look fake.

Check 3 is [sampled_graph_assert](../../scripts/c3_verify.py#L141-L172). The evaluation script takes the first 5 diseases of the exam in alphabetical order of ID, gathers their retrieved paths, picks a quarter of them at random with a fixed seed, and asks the database whether each fact exists, in either direction. If any fact is missing, the run stops. The Phase C STATUS records 44, 43 and 47 paths checked this way for the three exams.

The same verifier scores the comparison system that has no graph ([M9](M09-baselines-harness-calibration.md)), so both are judged by identical code.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "so both are judged by identical code". This is true only in part. Only the citation check is shared. The agent's faithful counts come from flags set inside the agent (a passing citation and `supported: true`). The no-graph system's picks go through a separate roll-up, `score_system` in the verifier file c3_verify.py, with an empty list of paths, where a passing citation alone would count. Its reported unsupported share of 1.0 and the gap (1 minus the agent's share) are then numbers written into the evaluation script c3_faithfulness_eval.py, not totals of that check. Register row: [R-C-22](../reconciliation/register/C.md#r-c-22).

<!-- register-addition:end -->

**What a pick needs to count as faithful:** at least one citation that passes checks 1 and 2, **and** `supported: true` from the reasoner ([c2_agent.py:209](../../scripts/c2_agent.py#L209)).

**What none of the checks test.** They establish that a citation points at a real retrieved path. They do not test whether that path is a good scientific reason. That judgement is the reasoner's `supported` answer and nothing else.

## 7. What was measured

[c3_faithfulness_eval.py](../../scripts/c3_faithfulness_eval.py) runs the agent on every disease in an exam and counts outcomes. The figures below are from the three `c3_faithfulness_*_plus_true.json` files in [data/phaseC/](../../data/phaseC/).

| Exam | Diseases | Diseases where the agent abstained | Drugs judged (picks) | Faithful | Not supported | Supported but no citation passed |
|---|---|---|---|---|---|---|
| disease_cold | 134 | 3 | 1,290 | 976 | 314 | **0** |
| random | 295 | 17 | 2,733 | 2,099 | 634 | **0** |
| drug_cold | 353 | 21 | 3,281 | 2,438 | 843 | **0** |

The project's headline measure, "pick-hallucination", is the share of picks that are not faithful, averaged over diseases: 0.2465 for `disease_cold`, 0.2316 for `random` and 0.2564 for `drug_cold`. Each comes with a 95% confidence interval, a range that expresses how much the figure could move if a different set of diseases had been drawn (for `disease_cold`, 0.206 to 0.289).

**How to read this honestly.**

- **The name is misleading.** The roughly 25% is made up entirely of the "not supported" column: cases where the reasoner itself declined to vouch for a drug. None of it is invented evidence. The correct summary is "no fabricated citations; the model declined about a quarter of the drugs", not "25% hallucination".
- **Part of the zero is guaranteed and part is observed.** That no citation is of a non-retrieved path is guaranteed by section 4. What the data adds is two observations: across 15,772 citations in the stored per-pick records, the filter never let a bad ID through; and the reasoner never said "supported" while citing nothing.
- **The comparison figure is definitional.** The comparison system sees no graph, so it has no path to cite, and its pick-hallucination is 1.0 by definition. The gap of 0.74 to 0.77 shows that grounding makes claims checkable. It does not show the ungrounded model's suggestions are wrong.

The abstention counts match the retrieval figures in M7. For `disease_cold`, all 3 abstentions are diseases where retrieval returned nothing. For `random` and `drug_cold`, 11 and 13 are of that kind, and the remaining 6 and 8 are diseases where the reasoner supported no drug.

## How the code does it

- **Start-up check.** [c0_preflight.py](../../scripts/c0_preflight.py) confirms, before anything runs, that the contract document and schema say version 1.0, that the path-ID function gives the same answer twice, that the retrieval tools exist, that the whitelist has 1,565 rows, and that each exam's KGE files are present. The stored result, [c0_preflight.json](../../data/phaseC/c0_preflight.json), shows a pass with no failures.
- **Settings.** [c0_config.py](../../scripts/c0_config.py#L113-L127) holds them: 10 drugs judged per disease, 128 tokens per answer, 0.5 as the minimum score for accepting a linker alternative, and which way to run the reasoner. Each can be overridden with an environment variable.
- **Passing the disease in.** `run_agent` accepts either a graph ID or typed text ([c2_agent.py:285-289](../../scripts/c2_agent.py#L285-L289)). Every evaluation script passes an ID, so step 1 does no linking during evaluation.
- **Protecting shared data.** The retrieval tools hand back remembered objects that other callers share. The agent makes a full copy before touching them ([c2_agent.py:106](../../scripts/c2_agent.py#L106)).
- **One verifier.** `c2_agent.py` contains a small built-in checker but replaces it with the one from `c3_verify.py` at load time ([c2_agent.py:185-190](../../scripts/c2_agent.py#L185-L190)).
- **To reproduce the reported runs** you must start the model server and set `REASONER_BACKEND=vllm`; the default setting runs the model inside the program.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "and that each exam's KGE files are present". This is true only in part. The start-up check, c0_preflight.py, looks for the trained embedding model (KGE) and its settings file for all three exams, but only `random` and `disease_cold` are required. If the `drug_cold` files are missing or unreadable, the script records a warning and the overall result still says PASS. For each exam it also compares the name of the drug-treats-disease relation read from the settings file with a name typed into the script. Register row: [R-C-39](../reconciliation/register/C.md#r-c-39).

<!-- register-addition:end -->

## Files to read, in order

1. [c2_agent.py](../../scripts/c2_agent.py): the header comment, then `_build_candidate_prompt`, then the five step functions in order.
2. [c3_verify.py](../../scripts/c3_verify.py): `verify_citations`, then `sampled_graph_assert`.
3. [c1_reasoner.py](../../scripts/c1_reasoner.py): compare `generate_json` in the two classes.
4. [c3_faithfulness_eval.py](../../scripts/c3_faithfulness_eval.py): how picks are counted (lines 109–121).
5. [c3_faithfulness_disease_cold_plus_true.json](../../data/phaseC/c3_faithfulness_disease_cold_plus_true.json): the result for the headline exam.

## Discrepancies and traps

Two marks are used. ⚠ means the project's own STATUS documents already record the issue. 🔴 means this walkthrough found it and it is recorded nowhere else.

- 🔴 **Comments say the path-ID function ignores direction. It does not.** The header of [c2_agent.py](../../scripts/c2_agent.py#L27-L30), a second comment at [lines 171–174](../../scripts/c2_agent.py#L171-L174), and the header of [c3_verify.py](../../scripts/c3_verify.py#L8-L14) all say that writing a fact as A-to-B or B-to-A is handled inside the function. The function ([b5_serialize.py:38-42](../../scripts/b5_serialize.py#L38-L42)) fingerprints the text exactly as given, so the two orderings produce different IDs. Checking works today because the ID is recomputed from the very same stored path. Only check 3, against the database, ignores direction. If paths ever arrive from a second source that writes facts in the other order, real paths will fail check 2 and look fabricated. (M12 register item B3; still true.)
- 🔴 **The agent's `mode` setting never reaches retrieval.** `run_agent` accepts `mode` and passes it on only if the retrieval tool has a parameter of that name ([c2_agent.py:69-76](../../scripts/c2_agent.py#L69-L76)). It does not ([b6_tools.py:60](../../scripts/b6_tools.py#L60)), so the value is dropped without notice. The evaluation's agent wrapper in `c5_rankers.py` does not pass it at all. Retrieval is therefore identical in both evaluation modes; the modes differ only later, in how results are scored (M9). (M12 register item C3; still true.)
- 🔴 **The verifier checks a citation against the whole disease, not against the drug.** Step 2 pools every path for every candidate drug into one lookup ([c2_agent.py:110](../../scripts/c2_agent.py#L110)), and check 1 uses that pool. The only thing stopping a citation of another drug's path is the allowed-ID list in section 4. Not a fault today, but the verifier alone would not catch it.
- 🔴 **The database check can pass without checking anything.** It covers only the first 5 diseases by ID, not a spread across the exam. If the database library is missing it prints a message and reports 0 paths checked ([c3_verify.py:154-158](../../scripts/c3_verify.py#L154-L158)); if retrieval fails for all 5 diseases, the failures are printed and it again reports 0 ([c3_faithfulness_eval.py:63-80](../../scripts/c3_faithfulness_eval.py#L63-L80)). In neither case does the run stop. Read the printed count before trusting a run.
- 🔴 **Given typed text, the agent can choose a disease on the user's behalf and not say so.** When the linker returns no confident match, step 1 takes the best alternative if it scores 0.5 or more ([c2_agent.py:93-96](../../scripts/c2_agent.py#L93-L96)). The result records the chosen disease ID but not that it was a fallback or what the score was. This path is not used in evaluation, which always passes an ID.
- 🔴 **Two stored result sets from the same agent differ slightly.** The faithfulness run and the calibration run (M9) judged the same 7,304 picks, but the stored counts of faithful picks differ by one or two per exam: 976 against 975, 2,099 against 2,101, 2,438 against 2,440 (the `c3_faithfulness_*` summaries against the `c8_perpick_*` records in `data/phaseC/c8/`). The Phase C STATUS describes re-runs as identical byte for byte. These two files show that at least a few answers changed between runs.
- 🔴 **Left-overs that can mislead.**
  - `c2_agent.py` still contains its own `GroundedAgentRanker` ([lines 297–310](../../scripts/c2_agent.py#L297-L310)). It fills the end of its list in an order that can change between runs. The evaluation uses the corrected one in `c5_rankers.py`.
  - The result still has a `rationale` field per pick. It is always empty.
  - [c1_smoke_reasoner.py](../../scripts/c1_smoke_reasoner.py) tests the abandoned one-long-list shape, including a free-text field, and its usage note names a different model (`Qwen/Qwen3-8B`).
  - [c3_faithfulness.json](../../data/phaseC/c3_faithfulness.json) (no exam name in the file name) is from the early 10-disease trial and shows 0.38. Do not quote it.
  - The stored start-up check dates from before the switch to xgrammar and the model server; it records a different filtering library (`lmfe`).
- 🔴 **Scripts are not where the documents say.** The Phase C STATUS and the usage notes inside several scripts refer to `phaseC/scripts/` and `phaseC/stretch/`. No `phaseC` folder exists; every script is in `scripts/`. The project's author confirms (2026-11-14) that the folder was never created and the Phase C scripts have always lived directly in `scripts/`, so it is the documents and comments that need correcting, not the files. The server script's own usage line points at a path that does not exist. (Related to M12 register item A4.)
- 🔴 **The server script sets the software image twice.** [Line 19](../../scripts/c1_serve_vllm_fp16.sh#L19) sets "latest" and [line 24](../../scripts/c1_serve_vllm_fp16.sh#L24) replaces it with the pinned fingerprint, so the pinned one is used. The script also reads a "guided backend" setting that it only prints.
- 🔴 **The documents disagree about the graphics card.** The Phase C STATUS and `c0_config.py` describe a 24 GB card; the Phase A STATUS names a machine type (`g6e.xlarge`) and the Phase D STATUS a card (`L40S`) with 48 GB. The repository cannot settle which was used for Phase C.
- ⚠ **Do not add a free-text field back to the answer shape (E-C4, failure C1-1).** It is the recorded cause of the cut-off answers.
- ⚠ **The server options changed under the project (E-C5).** A newer server version dropped the original option for schema enforcement, which is why the image is pinned and why the request uses `response_format`.
- ⚠ **Check that "no candidates" abstentions are real (OB-C6).** A retriever running on its fallback settings also returns nothing (M7, E-B8). The STATUS asks for one spot-check per exam; no record of it is in the repository.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "The repository cannot settle which was used for Phase C.". This has since been settled. The Phase C chat names no card, but the records of the neighbouring phases settle it: the project ran on one machine of type `g6e.xlarge`, whose graphics card is an NVIDIA L40S with about 46 GB of memory, so the Phase A and Phase D documents describe the same machine. The repository agrees: the README says the project was developed on an L40S-class card, and the stored Phase E start-up result records 46,068 MiB. The 24 GB wording is a leftover; no stored file shows a 24 GB card. Register row: [R-C-43](../reconciliation/register/C.md#r-c-43).

<!-- register-addition:end -->

## Where this is recorded

| Statement | ID | Document |
|---|---|---|
| One reasoner model behind one calling interface, two ways to run it | D-C1 | [Phase C STATUS](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| Citations restricted to retrieved path IDs by the schema | D-C3 | Phase C STATUS |
| No free-text field in the answer | D-C4, E-C4, C1-1 | Phase C STATUS |
| One drug per question | D-C5 | Phase C STATUS |
| Verifier: shared path-ID function, three checks | D-C6 | Phase C STATUS |
| Faithfulness measured on every disease, not a sample | D-C13, E-C7 | Phase C STATUS |
| Greedy decoding and fixed seed; every call logged | D-C14 | Phase C STATUS |
| Library changes during the build (model too new; filter library swapped) | E-C2, E-C3 | Phase C STATUS |
| Server options and the "thinking" preamble | E-C5 | Phase C STATUS |
| The 25% is declined picks, not fabrication | §C-2 | Phase C STATUS |
| The comparison system's 1.0 is by definition | §C-3 | Phase C STATUS |
| Spot-check the "no candidates" abstentions | OB-C6 | Phase C STATUS |
| One path-ID function, imported everywhere | D-B18 | [Phase B STATUS](../status/RETRACERX_PHASE_B_STATUS_COMPLETED.md) |
| Paths written disease-first; graph checks ignore direction | D-B19 | Phase B STATUS |
| Retrieval tools return shared objects; copy before changing | D-B21 | Phase B STATUS |
| Hallucination measure and its two parts | D-D24 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |

<!-- register-addition:start -->

## Corrections and additions from the reconciled register (added 4 December 2026)

This section was added after the module was written. Nothing above it has been removed or reworded. Where a statement above needed a correction, a note beginning "Correction added" stands directly below the paragraph, list or table that holds it. The source is the reconciled register in [docs/reconciliation/](../reconciliation/REGISTER.md): a list of 397 checked points, made by comparing the records of the chats in which the project was built with the code, the stored files and this walkthrough. Each point has an identifier such as R-A7-01, which links to the full entry and its evidence.

### Statements in this module that are corrected

| Where | The module says | What is right | Register row |
|---|---|---|---|
| "How the code does it" | "and that each exam's KGE files are present" | The start-up check, c0_preflight.py, looks for the trained embedding model (KGE) and its settings file for all three exams, but only `random` and `disease_cold` are required. If the `drug_cold` files are missing or unreadable, the script records a warning and the overall result still says PASS. For each exam it also compares the name of the drug-treats-disease relation read from the settings file with a name typed into the script. | [R-C-39](../reconciliation/register/C.md#r-c-39) |
| Section 6 | "so both are judged by identical code" | Only the citation check is shared. The agent's faithful counts come from flags set inside the agent (a passing citation and `supported: true`). The no-graph system's picks go through a separate roll-up, `score_system` in the verifier file c3_verify.py, with an empty list of paths, where a passing citation alone would count. Its reported unsupported share of 1.0 and the gap (1 minus the agent's share) are then numbers written into the evaluation script c3_faithfulness_eval.py, not totals of that check. | [R-C-22](../reconciliation/register/C.md#r-c-22) |
| "Discrepancies and traps" | "The repository cannot settle which was used for Phase C." | The Phase C chat names no card, but the records of the neighbouring phases settle it: the project ran on one machine of type `g6e.xlarge`, whose graphics card is an NVIDIA L40S with about 46 GB of memory, so the Phase A and Phase D documents describe the same machine. The repository agrees: the README says the project was developed on an L40S-class card, and the stored Phase E start-up result records 46,068 MiB. The 24 GB wording is a leftover; no stored file shows a 24 GB card. | [R-C-43](../reconciliation/register/C.md#r-c-43) |

### Points this module did not have

Each line is the title of a register entry that is still open, which means the problem is still in the repository or could not be ruled out without running the project. Three marks say where the point was first written down: ⚠ in the project's own STATUS documents; 💬 in the chat records; 🔴 nowhere, it was found while the register was being built. "Stops or misleads a re-run" means that someone rebuilding the project from a fresh copy would be halted, or would get a different result without being told.

**Belongs with section 1, "The agent is a fixed five-step sequence"**

- 💬 The simple diagram lists the embedding scorer among the agent's tools; the agent never calls it. ([R-E-60](../reconciliation/register/E.md#r-e-60))

**Belongs with section 3, "The reasoner and its two ways of being run"**

- 💬 The served model and the in-process model give different answers, although documents and comments call them numerically consistent. *Stops or misleads a re-run.* ([R-C-04](../reconciliation/register/C.md#r-c-04))
- 💬 The language model and the SapBERT linker are downloaded by name only, with no revision fixed. ([R-C-06](../reconciliation/register/C.md#r-c-06))
- 💬 The log of model calls stores the length of each question, not the question, and is not in the repository. ([R-C-38](../reconciliation/register/C.md#r-c-38))

**Belongs with section 6, "The verifier: three checks"**

- 💬 Two functions were written and are called by nothing: the verifier's retry loop and the rank-based score. ([R-C-21](../reconciliation/register/C.md#r-c-21))

**Belongs with section 7, "What was measured"**

- 💬 The status document's 'about 7,300 grounded citations verified' gives the number of drugs judged; the stored citations number 15,772. ([R-C-54](../reconciliation/register/C.md#r-c-54))

**Belongs with no single section**

- 💬 The agent's settings sit below the run-as-script block of the config file, and one smoke-test check cannot fail. ([R-C-14](../reconciliation/register/C.md#r-c-14))
- 💬 The agent judges only the first 10 of the 20 retrieved drugs; documents say it ranks its top-20 pool. ([R-C-15](../reconciliation/register/C.md#r-c-15))
- 💬 The Phase C status document stops at the end of step C8 and still announces the write-up as the next step. ([R-C-41](../reconciliation/register/C.md#r-c-41))
- 💬 The Phase C how-to guide that scripts and the status document refer to is not in the repository. ([R-C-44](../reconciliation/register/C.md#r-c-44))
- 💬 The start-up check counts a text-constraint library as present if it can be imported, whichever one is selected. ([R-C-45](../reconciliation/register/C.md#r-c-45))
- 💬 The agent's smoke test cites 233 candidates and 296 paths in its header; the agent is handed 20 drugs. ([R-C-46](../reconciliation/register/C.md#r-c-46))

<!-- register-addition:end -->

---
*Re-checked on 2026-11-14 against commit `57edc92`, the files under `data/` and `artifacts/`, and the four STATUS documents in `docs/status/`.*

*Next: [M9 · Baselines, harness, calibration](M09-baselines-harness-calibration.md) — how every system is scored by one shared engine, the comparison system with no graph, and what the agent's confidence numbers do and do not mean.*
