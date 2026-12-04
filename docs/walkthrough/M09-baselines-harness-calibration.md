# M9 · Baselines, harness, calibration (C5–C8) — one scorer for every system, and what the confidence check really measures

> **ReTraceRx walkthrough, module 9 of 12.** Prev: [M8 · The agent & un-fakeable citations](M08-agent-and-citations.md) · Next: [M10 · The evaluation matrix](M10-evaluation-matrix.md)

<!-- register-addition:start -->

> **Added 4 December 2026.** This module has been compared with the reconciled register in [docs/reconciliation/](../reconciliation/REGISTER.md). 3 statements below carry a correction note directly underneath, and 6 further points are listed in the last section, "Corrections and additions from the reconciled register". The text written on 14 November 2026 is unchanged.

<!-- register-addition:end -->

## The short version

This module answers one question: **when the project says "the agent is no better and no worse than the baselines at finding new drug uses", how do we know the comparison was fair?**

The answer is that every system is scored by the same piece of code, on the same exam questions, against the same list of candidate drugs. Each system only supplies an ordered list of drugs per disease; it never touches the scoring. Four things follow from that design, and each is covered below:

- A fair comparison system exists for each claim: a chance-level shuffle, an embedding model, the retrieval step without the language model, and the language model without the graph.
- One early comparison was misleading, because systems that rank only a handful of drugs have the rest of the list filled in by identifier order. The project caught this and stopped using that comparison.
- A paired comparison, which looks at the same exam questions for two systems, shows no real difference between the agent and any baseline on genuinely new drug–disease pairs.
- The agent declines to answer for 2–6% of diseases, and its stated confidence tracks whether it vouched for a pick almost perfectly. That second number measures the agent agreeing with itself. It does not measure medical correctness.

Two marks are used for problems: ⚠ means the project's own STATUS documents already record it; 🔴 means this walkthrough found it and nothing else records it.

## Words used in this module

- **Pair**: one drug plus one disease.
- **Holdout / exam**: the approved drug–disease pairs set aside as test questions ([M4](M04-leakage-circularity-holdouts.md)). There are three exams, called splits: `random`, `drug_cold` and `disease_cold`.
- **Candidate list (the "whitelist")**: the 1,565 marketed drugs a system is allowed to propose.
- **Ranker**: any system wrapped so that, given a disease, it returns candidate drugs ordered best first.
- **Harness**: the shared scoring program, [d4_harness.py](../../scripts/d4_harness.py).
- **Rank**: the position of the correct drug in a system's ordered list. Rank 1 is the top.
- **Stratum A / B / C**: three groups of exam questions. A = "genuinely new" pairs the graph never held as a treatment edge. B = "circular" pairs the graph did hold before the answer key was removed. C = pairs whose drug cannot be reached in the graph at all, or is not on the candidate list.
- **`plus_true` and `whitelist`**: the two ways the candidate list is set up for scoring (explained in section 3).
- **Grounded / ungrounded**: with / without access to the knowledge graph.
- **Abstention**: the agent returning "I cannot answer this" instead of a list.
- **Faithful pick**: a drug the agent both vouched for and backed with at least one citation that checks out against the graph ([M8](M08-agent-and-citations.md)).
- **Calibration**: whether a system's stated confidence matches how often it is right.
- **Bootstrap confidence interval**: a range for a result obtained by re-drawing the exam questions at random many times (worked example in section 5).

## 1. One scoring program; each system only hands over an ordered list

**What was done.** All scoring lives in one function, `evaluate()` in [d4_harness.py](../../scripts/d4_harness.py#L108-L162). A system takes part by providing a single method, `rank(disease, universe)`, which returns drug identifiers ordered best first. "Universe" is the set of drugs the harness allows for that exam.

**How.** For each exam, the harness itself:

1. Loads the exam questions and the 1,565 candidate drugs.
2. Decides which group (A, B or C) each question belongs to.
3. Asks the ranker once per disease for its ordered list.
4. Removes other drugs already known to treat that disease, so a correct-but-different answer does not push the target down (this is called filtered ranking; [M10](M10-evaluation-matrix.md) walks through it).
5. Reads off the rank of the correct drug and writes one row per exam question.

The output is one long table with the columns `ranker, split, candidate_mode, disease, drug, stratum, rank`, saved under [artifacts/d4_harness/](../../artifacts/d4_harness/). Every later analysis reads that table. No system has its own scoring code.

**Why this way.** If each system were scored by its own script, a small difference (a different candidate list, a different way of handling ties) could create or hide a gap between systems. With one scorer the comparison cannot drift, because a ranker has no access to the scoring.

**How Phase C plugged in without editing the harness.** The harness was written in Phase D, before the agent existed. It shipped with two working rankers (the embedding model and a random shuffle) and two placeholders that raise an error. Phase C did not edit the file. Instead, [c5_run.py](../../scripts/c5_run.py#L14-L20) imports the harness, replaces the placeholders in its lookup table with the real classes from [c5_rankers.py](../../scripts/c5_rankers.py), and calls the harness's own `main()`. The reason is the dependency direction: Phase C uses Phase D's scorer, so changing the scorer to suit Phase C would undo the guarantee that earlier results still reproduce.

**What was found.** The STATUS documents state that the embedding ranker run through the harness reproduces the earlier standalone evaluation exactly. I compared the two sets of committed per-question files. They agree on every row for `random` and `disease_cold`. For `drug_cold`, 13 of 916 rows differ by exactly one rank position, and no reported number changes at four decimal places. The cause is explained in [M10](M10-evaluation-matrix.md) (a known issue in the older script, fixed in the harness).

## 2. The five systems being compared

Each row is one ranker. The "what it isolates" column is why it exists.

| Name in files | What it is | What it isolates |
|---|---|---|
| `mock` | A random shuffle of the candidate list | The score you get by chance |
| `kge_rotate` | The embedding model from [M6](M06-kge-baseline.md): it learned a list of numbers for every node in the graph and scores how well a drug and a disease fit together | A standard graph-only method with no language model |
| `graph_rag` | The drugs found by graph retrieval ([M7](M07-retrieval-and-contract.md)), in the order the retrieval ranker gave them. No language model. | What retrieval alone achieves |
| `grounded_agent` | The agent from [M8](M08-agent-and-citations.md): retrieval plus the language model reasoning over the retrieved evidence | What the language model adds on top of retrieval |
| `ungrounded_llm` | The same language model asked for drug names with no graph at all | What the graph adds to the language model |

Details that matter when reading results:

- **`graph_rag` is the fair partner for the agent.** Both start from exactly the same retrieved drugs. Any difference between them is the effect of the language model re-ordering that list.
- **The agent's order** is: picks it vouched for and could cite, highest confidence first; then picks it did not vouch for; then the rest of the retrieved drugs in retrieval order ([c2_agent.py](../../scripts/c2_agent.py#L223-L234)). If the agent abstains, it returns an empty list and the harness scores every question for that disease as a miss.
- **The ungrounded model** is asked for up to 10 generic drug names ([c6_ungrounded.py](../../scripts/c6_ungrounded.py#L89-L111)). Each name is matched to the candidate list, first exactly and then by a fuzzy text match with a similarity threshold of 90 out of 100 ([c6_ungrounded.py](../../scripts/c6_ungrounded.py#L71-L86)). On average about 7 names per disease match a candidate drug.
- **A second ungrounded variant**, `run_ungrounded_pool`, shows the model the names of the retrieved drugs but not the evidence paths. It is used by the demo's side-by-side view ([M11](M11-serving-and-demo.md)), not by the harness.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "It is used by the demo's side-by-side view". This is not right. The demo page never runs this variant. The web service behind the demo, e2_api.py, imports the function and calls it only when a request sets the baseline option to 'pool'. The option's default is 'free', which runs the first ungrounded variant, and neither the demo page (e4_ui.py) nor the service's own test script sends the option. No evaluation script calls the function either. Its only stored output is in the leftover 10-disease sample file c3_faithfulness.json. Register row: [R-C-29](../reconciliation/register/C.md#r-c-29).

<!-- register-addition:end -->

## 3. Filling the rest of the list, and the misleading comparison it caused

**The problem to solve.** The harness needs a position for the correct drug among roughly 1,565 candidates. The embedding model scores every candidate, so it always has one. The agent orders at most about 20 retrieved drugs. The ungrounded model orders about 7.

**What was done.** Every Phase C ranker finishes with a helper called `_cover` ([c5_rankers.py](../../scripts/c5_rankers.py#L31-L39)). It keeps the system's own ordering, then appends every remaining candidate sorted by identifier text. The sort is there for repeatability: without it, the leftover drugs would come out in whatever order the computer happened to store them, and ranks would change from run to run.

**The side effect.** If the correct drug was not among the handful a system ranked, its position is decided purely by how its identifier sorts. For example, the drug with identifier `CHEMBL977` sits near rank 1,470 to 1,511 for the agent, for `graph_rag` and for the ungrounded model alike, because that identifier sorts near the end. That position says nothing about any system's judgment.

**Why it caused a wrong conclusion.** An early comparison averaged a score over all reachable exam questions for the agent and for the embedding model. The embedding model looked clearly better. Reading the committed harness summaries, the gap on the score called MRR (defined in section 4) is 0.0905 against 0.0186 on `random` and 0.0570 against 0.0122 on `disease_cold`. But most of that gap comes from questions where the agent never ranked the correct drug and the filler order placed it somewhere arbitrary, while the embedding model had a real score for it. The comparison was measuring "ranked everything versus ranked 20", not "better versus worse".

**What the project does instead.** Two comparisons are treated as valid:

- **Agent against `graph_rag`.** Same retrieved drugs, same filler for the rest, so the filler cancels out.
- **Any system against any other on Stratum A only, as a paired comparison** (next section). On these questions almost nothing is ranked by anyone, and the result is "no difference".

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "On these questions almost nothing is ranked by anyone". This is true only in part. This holds for the agent, `graph_rag` and the ungrounded model, but not for the embedding model, which gives a real score to every candidate on all 93 Stratum A questions (31, 38 and 24 per exam). The agent has only 1 of those 93 correct drugs within its first 20 places; 5 have no rank because the agent abstained, and the other 87 take their rank from the alphabetical filler. The Stratum A comparison of the agent with the embedding model therefore still sets a real ranking against filler order. Register row: [R-C-16](../reconciliation/register/C.md#r-c-16).

<!-- register-addition:end -->

**A related point about the two candidate set-ups.** In `plus_true` scoring the correct drug is added to the 1,565 candidates, so the question is "can the system pick the right drug out of a line-up that is guaranteed to contain it?". In `whitelist` scoring only the fixed 1,565 are allowed, so a correct drug that is not on the list is an automatic miss. These are different questions and their scores are never averaged. [M10](M10-evaluation-matrix.md) covers them in detail.

## 4. The paired comparison

**The scores, with a small example.** Suppose three exam questions, and a system places the correct drugs at ranks 1, 4 and 200.

- **Hits at 10** is the share of questions where the correct drug is in the top 10. Here two of three, so 0.67.
- **Reciprocal rank** is 1 divided by the rank: 1.0, 0.25 and 0.005. A miss counts as 0.
- **Mean reciprocal rank (MRR)** is the average of those: (1.0 + 0.25 + 0.005) / 3 = 0.42. It rewards putting the correct drug near the top and barely distinguishes rank 200 from rank 1,000.

**What "paired" means.** Stratum A has only 38, 31 and 24 questions in the three exams. With so few, one lucky question moves a system's average a lot. A paired comparison removes that noise by comparing two systems question by question: for each question, take system A's reciprocal rank minus system B's. If the systems are equally good, those differences average to zero.

**What "discordant" means.** A question is discordant when one system gets a hit (correct drug in the top 1, 3 or 10) and the other does not. Discordant questions are the only ones that carry information about which system is better at hitting. If there are none, the two systems hit and missed on exactly the same questions.

**How the range is computed.** [c5_paired_delta.py](../../scripts/c5_paired_delta.py#L51-L63) re-draws the list of per-question differences 10,000 times (drawing with replacement, so some questions appear twice and some not at all), averages each re-draw, and reports the middle 95% of those averages. If that range contains zero, the data do not show a difference.

**What was found.** These are the nine rows of [paired_summary.csv](../../data/phaseC/paired/paired_summary.csv): agent minus baseline, Stratum A, `plus_true`. I re-ran `c5_paired_delta.py` on the committed per-question tables for all nine combinations and every value matched.

| Exam | Baseline | Questions | Agent MRR | Baseline MRR | Difference | 95% range | Discordant |
|---|---|---|---|---|---|---|---|
| disease_cold | embedding model | 31 | 0.0018 | 0.0036 | −0.0018 | −0.0048 to +0.0005 | 0 |
| disease_cold | graph_rag | 31 | 0.0018 | 0.0019 | −0.0001 | −0.0002 to 0.0000 | 0 |
| disease_cold | ungrounded | 31 | 0.0018 | 0.0020 | −0.0002 | −0.0003 to −0.0001 | 0 |
| random | embedding model | 38 | 0.0285 | 0.0282 | +0.0003 | −0.0287 to +0.0354 | 3 |
| random | graph_rag | 38 | 0.0285 | 0.0110 | +0.0175 | −0.0001 to +0.0526 | 1 |
| random | ungrounded | 38 | 0.0285 | 0.0287 | −0.0001 | −0.0002 to −0.0001 | 0 |
| drug_cold | embedding model | 24 | 0.0051 | 0.0111 | −0.0060 | −0.0184 to +0.0039 | 1 |
| drug_cold | graph_rag | 24 | 0.0051 | 0.0052 | −0.0001 | −0.0004 to 0.0000 | 0 |
| drug_cold | ungrounded | 24 | 0.0051 | 0.0082 | −0.0032 | −0.0088 to −0.0003 | 1 |

The "Discordant" column adds up discordant questions across the top-1, top-3 and top-10 checks, so one question can be counted up to three times.

**How to read it.**

- **Against the embedding model and against `graph_rag`, every range contains zero.** The agent is not distinguishable from either.
- **The +0.0175 on `random` against `graph_rag` is one question.** The agent placed valproic acid for epilepsy at rank 1; `graph_rag` had it at rank 3. (1 − 1/3) / 38 = 0.0175. Section "Discrepancies and traps" in [M10](M10-evaluation-matrix.md) explains why that particular pair is a doubtful member of the "genuinely new" group.
- **Two ungrounded rows have a range that excludes zero and no discordant questions.** This is not a real effect. Both systems missed every one of those questions. The correct drug sat in the filler section for both, a few places deeper for the agent because the agent puts about 10 to 20 of its own drugs ahead of the filler and the ungrounded model only about 7. A typical question has the correct drug at rank 526 for the agent and 515 for the ungrounded model. Every difference is tiny and has the same sign, so the range excludes zero, but neither system found anything.
- **The third ungrounded row (`drug_cold`) is different in kind.** Its difference is larger (−0.0032) and it has one discordant question: the ungrounded model put uridine for orotic aciduria at rank 9 and the agent missed it. One question is not evidence of a real advantage, but this row is not the "both missed everything" case.

<!-- register-addition:start -->

> **Correction added 4 December 2026.** The text above says: "Both systems missed every one of those questions.". This is true only in part. This is true of the `disease_cold` row only. On `random`, the agent and the ungrounded model both placed the same correct drug, valproic acid for epilepsy, at rank 1. Because both hit the same question it is not discordant, and that one question supplies 0.0263 (1 divided by 38 questions) of each system's score of 0.0285 and 0.0287. On the other 37 `random` questions and all 31 `disease_cold` questions neither system has the correct drug in its first 20 places; those differences come from the filler. Register row: [R-C-30](../reconciliation/register/C.md#r-c-30).

<!-- register-addition:end -->

**Why the result argues against a bigger exam.** When two systems disagree on no questions, adding more questions of the same kind cannot produce a difference. The limit is that graph retrieval does not bring the correct drugs into the agent's view ([M7](M07-retrieval-and-contract.md)), not the number of questions.

## 5. Abstention and the confidence check

[c8_calibration_eval.py](../../scripts/c8_calibration_eval.py) runs the agent on every disease in an exam and records, for every pick, the agent's confidence (a number from 0 to 1), whether it vouched for the pick (`supported`), and whether the pick was faithful.

**Abstention.** The agent declines for one of two reasons seen in these runs: graph retrieval returned no candidate drugs at all, or it reasoned over the candidates and vouched for none.

| Exam | Diseases | Declined | No candidates retrieved | Vouched for none |
|---|---|---|---|---|
| disease_cold | 134 | 3 (2.2%) | 3 | 0 |
| random | 295 | 17 (5.8%) | 11 | 6 |
| drug_cold | 353 | 21 (6.0%) | 13 | 8 |

Numbers are from the three [c8_calibration files](../../data/phaseC/c8/). The "no candidates" counts equal the number of diseases for which retrieval found nothing in Phase B.

**"Confident invention".** This is the code's name for a pick the agent vouched for that did not turn out faithful, meaning it claimed support but no citation checked out. The count is 0 in all three exams, across 7,304 picks.

**The confidence check.** The script asks: if you take one faithful pick and one unfaithful pick at random, how often does the faithful one have the higher confidence? That probability is called AUROC (area under the receiver operating characteristic curve). A value of 0.5 means confidence is no better than a coin flip at telling the two apart; 1.0 means it separates them perfectly.

| Exam | Picks | AUROC | Average confidence, faithful picks | Average confidence, unfaithful picks |
|---|---|---|---|---|
| disease_cold | 1,290 | 0.9924 | 0.756 | 0.101 |
| random | 2,733 | 0.9879 | 0.733 | 0.119 |
| drug_cold | 3,281 | 0.9900 | 0.737 | 0.116 |

Grouping picks by confidence gives the same picture. In `disease_cold`, none of the 254 picks with confidence below 0.2 is faithful, 71% of those between 0.4 and 0.6 are, and all of those at 0.6 or above are.

**Why this is not a measure of correctness.** A pick is faithful when the agent vouched for it and a citation checks out. Citations always check out, because the agent can only cite paths it was given ([M8](M08-agent-and-citations.md)). So "faithful" reduces to "the agent vouched for it". I checked the three per-pick files: `supported` and `faithful` are identical on all 7,304 picks. The model writes its confidence in the same short answer as its vouch/decline decision. The 0.99 therefore says that when the agent declines to vouch it also reports low confidence. That is a useful, consistent decline signal. It says nothing about whether the drugs it vouched for actually treat the disease. The code states this caveat in its own output, and so do the report and the STATUS documents.

"Self-consistency" here names what is measured. It is not a sampling technique: the model produces one answer per pick, always choosing its most likely next word, with a fixed seed.

**The ungrounded side.** The script reports the ungrounded model's abstention rate as 0 and its share of unsupported picks as 1.0. The 1.0 is true by definition, since it has no graph paths to cite. Both figures are fixed values in the code rather than measurements; see the traps below.

## How the code does it

- **The lookup table of rankers** is the dictionary `RANKERS` in [d4_harness.py](../../scripts/d4_harness.py#L103-L104). `c5_run.py` changes three entries (`grounded_agent`, `ungrounded_llm`, `graph_rag`) before calling `main()`.
- **Output files.** Each run writes one summary per exam, `d4_<ranker>_<split>_<mode>.json`, and one per-question table for the whole run, `d4_perquery_<ranker>_<mode>.csv` ([d4_harness.py](../../scripts/d4_harness.py#L181-L189)). The embedding ranker's table is named `..._kge_...` while its rows say `kge_rotate`.
- **Caching.** The Phase C rankers remember results per disease within one run ([c5_rankers.py](../../scripts/c5_rankers.py#L26-L28)). The docstring says one agent run can serve both candidate set-ups. That holds inside one Python process; the command line takes one set-up per run, so in practice each set-up is its own run.
- **Scores for systems that do not produce one.** If a later analysis needs a numeric score from the agent, `graph_rag` or the ungrounded model, the convention is 1 divided by rank for all three ([c5_rankers.py](../../scripts/c5_rankers.py#L85-L90)). The agent's own confidence is not used, because the ungrounded model has no equivalent.
- **The faithfulness run** ([c3_faithfulness_eval.py](../../scripts/c3_faithfulness_eval.py)) covers every disease in an exam and computes only the share of unfaithful picks; it takes no part in ranking scores. Its results are in [M8](M08-agent-and-citations.md).
- **Re-doing the confidence report without re-running the model.** `c8_calibration_eval.py --reaggregate` rebuilds the report from the saved per-pick file ([c8_calibration_eval.py](../../scripts/c8_calibration_eval.py#L196-L198)).
- **The AUROC in C8** is computed by hand with a rank-sum formula that averages tied values ([c8_calibration_eval.py](../../scripts/c8_calibration_eval.py#L67-L83)).

## Files to read, in order

1. [d4_harness.py](../../scripts/d4_harness.py): `evaluate()` and the two working rankers; note the two placeholders.
2. [c5_run.py](../../scripts/c5_run.py): 23 lines that show how Phase C plugs in.
3. [c5_rankers.py](../../scripts/c5_rankers.py): `_cover()` and the three ranker classes.
4. [c6_ungrounded.py](../../scripts/c6_ungrounded.py): the prompt, and how names become candidate drugs.
5. [c5_paired_delta.py](../../scripts/c5_paired_delta.py), then [paired_summary.csv](../../data/phaseC/paired/paired_summary.csv).
6. [c8_calibration_eval.py](../../scripts/c8_calibration_eval.py), then one of the [c8_calibration files](../../data/phaseC/c8/).

## Discrepancies and traps

- 🔴 **Nothing in the repository writes `paired_summary.csv`.** The README and the report quote it, and the deployment check [e0_preflight.py](../../scripts/e0_preflight.py#L163-L172) fails hard if it is missing. `c5_paired_delta.py` only prints to the screen, for one exam and one baseline per run. The file's contents are sound: running the script nine times on the committed tables reproduces every number. What is missing is the small wrapper that loops and saves. Anyone regenerating the per-question tables must re-type this file by hand. (M12 register item A1.)
- 🔴 **The two stages count "genuinely new" pairs differently.** Phase B reports 38, 33 and 26 such pairs (random, disease_cold, drug_cold); the harness reports 38, 31 and 24. Two rule differences explain it exactly. First, [b7_stratumA.py](../../scripts/b7_stratumA.py#L14) does not set aside pairs whose drug is unreachable, and the harness does: 1, 2 and 3 pairs. Second, the Phase B script treats a pair as already known if any removed drug–disease edge linked it, including off-label use; the harness looks at approved-indication edges only, which adds 1, 0 and 1 pairs. The matching 38 for `random` is a coincidence: the two sets differ by one pair each way. Quote the harness numbers. (M12 register item B5.)
- 🔴 **The abstention reasons are classified by matching words in a sentence.** [c8_calibration_eval.py](../../scripts/c8_calibration_eval.py#L56-L64) looks for phrases such as "no 2-hop" and "faithful mechanistic support" inside the free-text reason written by [c2_agent.py](../../scripts/c2_agent.py#L108-L109) (and [here](../../scripts/c2_agent.py#L166-L167)). Rewording a message in the agent silently changes the breakdown. The last test also matches any reason containing the word "link". (M12 register item C2.)
- 🔴 **Two of the ungrounded figures are constants, not measurements.** The abstention rate 0.0 and the unsupported share 1.0 are written directly into [c8_calibration_eval.py](../../scripts/c8_calibration_eval.py#L148-L155) and [c3_faithfulness_eval.py](../../scripts/c3_faithfulness_eval.py#L144). The saved per-disease files show 1, 4 and 7 diseases (disease_cold, random, drug_cold) where none of the ungrounded model's names matched a candidate drug, so it contributed no pick at all. "It always answers" is true of the text it generates, not of usable picks.
- 🔴 **The faithfulness run and the calibration run disagree by one or two picks.** [c3_faithfulness files](../../data/phaseC/) count 976, 2,099 and 2,438 faithful picks; the [c8 per-pick files](../../data/phaseC/c8/) count 975, 2,101 and 2,440, out of the same totals. Either the agent's output is not perfectly repeatable between two full runs, or the code changed between them; the repository does not say which. The STATUS documents describe agent replays as byte-identical.
- 🔴 **One pick per exam is counted in two confidence groups.** The group boundaries are built by adding 0.2 repeatedly, which makes the upper edge of the 0.4–0.6 group slightly larger than 0.6. A pick with confidence exactly 0.6 falls in both that group and the next ([c8_calibration_eval.py](../../scripts/c8_calibration_eval.py#L134-L139)). The group sizes therefore add up to one more than the number of picks. The effect on the reported shares is negligible.
- 🔴 **"Recovery is matched on InChIKey" is not in the code.** The Phase C STATUS says correct answers are matched on a chemical-structure key (InChIKey) because 28 of the 1,565 candidates use a different identifier style from the exam. The harness and the rankers compare node identifiers directly; the word "inchi" does not appear in any of them. I checked the consequence: no exam drug shares a structure key with any of those 28 candidates, so the results are unaffected.
- 🔴 **Unused look-alike classes with an unrepeatable filler order.** [c2_agent.py](../../scripts/c2_agent.py#L297-L310) and [c6_ungrounded.py](../../scripts/c6_ungrounded.py#L167-L179) each contain an older ranker class that appends the leftover drugs in storage order instead of sorted order. The harness run uses the classes in `c5_rankers.py`, which are correct. Importing the wrong class would give ranks that change between runs.
- 🔴 **A leftover 10-disease result file sits next to the real ones.** [c3_faithfulness.json](../../data/phaseC/c3_faithfulness.json) is from an early sample on `random` (unfaithful share 0.38). The full-exam files are the three named `c3_faithfulness_<split>_plus_true.json`.
- ⚠ **The per-question table's file name has no exam in it.** Running one exam at a time overwrites the previous exam's table. Run all three in one command. The committed `mock` table contains only `random`, which is consistent with this. (Phase C failure log C5-1; M12 register item C7.)
- ⚠ **Never compare the agent with the embedding model over all questions.** That is the filler-order effect from section 3. (Phase C erratum E-C8.)
- ⚠ **Check that "no candidates retrieved" is a real empty result.** The retrieval step has a known silent failure that also returns nothing ([M7](M07-retrieval-and-contract.md)). The project lists a spot check as still to do. (Phase C open item OB-C6.)

All new 🔴 items above are listed in the [M12 register](M12-register-and-extensions.md).

## Where this is recorded

| Statement | ID | Document |
|---|---|---|
| One scorer, many rankers; rankers only order drugs | D-D16 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| The per-question table is the shared input for all later analysis | D-D17 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| The harness file is left unchanged; Phase C plugs in from outside | D-C9 | [Phase C STATUS](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| Rankers order the list they are handed; leftover drugs appended in sorted order; abstention returns an empty list | D-C7 | [Phase C STATUS](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| `plus_true` = correct drug plus the 1,565; never averaged with `whitelist` | D-C8, D-D14 | [Phase C](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md), [Phase D](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| `graph_rag` is the fair same-list baseline | D-C12, D-D25 | [Phase C](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md), [Phase D](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| 1 divided by rank as the stand-in score | D-C11, D-D26 | [Phase C](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md), [Phase D](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| Mixed identifier styles; match on structure key | D-C10, E-C6 | [Phase C STATUS](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| The filler-order effect in the all-questions comparison | E-C8, §C-4 | [Phase C STATUS](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| Paired comparison is the test of record; results | D-D22 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| "Significant" rows with no discordant questions are not effects | §C-5 | [Phase C STATUS](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| Do not enlarge the exam | OB-C8, §C-8 | [Phase C STATUS](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| Faithfulness run covers the full exam and computes no ranking scores | D-C13, E-C7 | [Phase C STATUS](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| Fixed seed and most-likely-word decoding | D-C14 | [Phase C STATUS](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| Confidence check measures self-consistency | OB-C7, §C-6 | [Phase C STATUS](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| Per-question file overwritten when exams are run separately | C5-1 | [Phase C STATUS](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |

<!-- register-addition:start -->

## Corrections and additions from the reconciled register (added 4 December 2026)

This section was added after the module was written. Nothing above it has been removed or reworded. Where a statement above needed a correction, a note beginning "Correction added" stands directly below the paragraph, list or table that holds it. The source is the reconciled register in [docs/reconciliation/](../reconciliation/REGISTER.md): a list of 397 checked points, made by comparing the records of the chats in which the project was built with the code, the stored files and this walkthrough. Each point has an identifier such as R-A7-01, which links to the full entry and its evidence.

### Statements in this module that are corrected

| Where | The module says | What is right | Register row |
|---|---|---|---|
| Section 4 | "Both systems missed every one of those questions." | This is true of the `disease_cold` row only. On `random`, the agent and the ungrounded model both placed the same correct drug, valproic acid for epilepsy, at rank 1. Because both hit the same question it is not discordant, and that one question supplies 0.0263 (1 divided by 38 questions) of each system's score of 0.0285 and 0.0287. On the other 37 `random` questions and all 31 `disease_cold` questions neither system has the correct drug in its first 20 places; those differences come from the filler. | [R-C-30](../reconciliation/register/C.md#r-c-30) |
| Section 3 | "On these questions almost nothing is ranked by anyone" | This holds for the agent, `graph_rag` and the ungrounded model, but not for the embedding model, which gives a real score to every candidate on all 93 Stratum A questions (31, 38 and 24 per exam). The agent has only 1 of those 93 correct drugs within its first 20 places; 5 have no rank because the agent abstained, and the other 87 take their rank from the alphabetical filler. The Stratum A comparison of the agent with the embedding model therefore still sets a real ranking against filler order. | [R-C-16](../reconciliation/register/C.md#r-c-16) |
| Section 2 | "It is used by the demo's side-by-side view" | The demo page never runs this variant. The web service behind the demo, e2_api.py, imports the function and calls it only when a request sets the baseline option to 'pool'. The option's default is 'free', which runs the first ungrounded variant, and neither the demo page (e4_ui.py) nor the service's own test script sends the option. No evaluation script calls the function either. Its only stored output is in the leftover 10-disease sample file c3_faithfulness.json. | [R-C-29](../reconciliation/register/C.md#r-c-29) |

### Points this module did not have

Each line is the title of a register entry that is still open, which means the problem is still in the repository or could not be ruled out without running the project. Three marks say where the point was first written down: ⚠ in the project's own STATUS documents; 💬 in the chat records; 🔴 nowhere, it was found while the register was being built. "Stops or misleads a re-run" means that someone rebuilding the project from a fresh copy would be halted, or would get a different result without being told.

**Belongs with section 2, "The five systems being compared"**

- 💬 The second baseline (retrieved drugs, no paths) is in no evaluation; the demo service offers it only as an unused option. ([R-C-29](../reconciliation/register/C.md#r-c-29))
- 💬 The second baseline, offered by the demo service, can list one drug twice and puts no limit on the list's length. ([R-C-48](../reconciliation/register/C.md#r-c-48))

**Belongs with section 4, "The paired comparison"**

- 💬 The interval of a paired comparison depends on the order of rows in the per-question tables, although the seed is fixed. *Fixing it would change a reported figure.* ([R-C-52](../reconciliation/register/C.md#r-c-52))
- 💬 The paired-comparison script ends with a ready-made conclusion about the size of the test set, chosen by one yes-or-no test. ([R-C-50](../reconciliation/register/C.md#r-c-50))

**Belongs with no single section**

- 💬 A one-off inspection script the records list as chat text only is in the repository under another name. ([R-C-37](../reconciliation/register/C.md#r-c-37))
- 💬 Status document's harness row cites the early-stopping decision where the paired-test decision is meant. ([R-D-34](../reconciliation/register/D.md#r-d-34))

<!-- register-addition:end -->

---
*Re-checked on 2026-11-14 against commit `57edc92`, the files under `data/` and `artifacts/`, and the four STATUS documents in `docs/status/`.*

*Next: [M10 · The evaluation matrix](M10-evaluation-matrix.md) — how each exam question is scored, the results for every system, and how to read the uncertainty around them.*
