# ReTraceRx — Conversation record: Phase E (deployment, demo and report) — Part 4 of 12: problems and corrections

Continues Parts 1 to 3. The rules this record follows, the evidence tags and the jargon are set
out at the top and in §0 of Part 1. In brief: **[V]** = visible in the chat transcript ·
**[I]** = the documenter's own inference or observation · **[U]** = not recoverable from the
transcript. *App.* references point into Parts 6–12.

---

## 8. Problems and corrections

### 8.1 Failures (in order)

| # | turn | step | what happened | cause as the chat gave it | what was done | evidence |
|---|---|---|---|---|---|---|
| F1 | 4 | gate, first run | 33 hard failures. Every path printed begins `/home/ec2-user/` without the repository's folder; the report file was written outside the repository | "That's a single bug from flattening out the `phaseE/` subfolder": the config took as root the folder two levels above itself — right under `phaseE/scripts/`, one too many under `scripts/` | The root is one level up. In the same turn the serve script's place and the image look-up were changed (11 edits, 5 files) | App. C1, E3 |
| F2 | 6 | gate, second run | `[FAIL] APOC jar in plugins bind: []` | "my glob only looked one level deep in `neo4j/plugins` for a lowercase `*apoc*.jar`" — a cause that does not fit what the Phase B documents say of that folder (§8.5 O8) | The check asks the running database instead | App. C2, E4 |
| F3 | 6 | gate, second run | `[FAIL] d7_percell_ci.csv`: not under `artifacts/d7_stats/` | The path was taken from the Phase D status document; the user: `paired_summary.csv` stands for it | Five places are searched; absence only warns when `paired_summary.csv` exists | App. C2, E4. The file is there on 8 August (App. C18) |
| F4 | 16 | `e1_up.sh` | By the user: it "threw up a "Run 'docker COMMAND --help' for more information on a command." error" | Two guesses: containers of the same names were already running; or `docker compose` in its second version is not installed. A trace was asked for and never pasted | **Not resolved.** The healthcheck was run on its own against the running containers (§7.1 DE5) | App. E9 |
| F5 | 18 | healthcheck | `[FAIL] vLLM serves pinned model: []` and `401 Unauthorized` on the chat call | Turn 19: "your running vLLM was started **with an API key**". Turn 21, after two look-ups: the key's default stands in a `${VAR:-default}` form the new resolver did not read, and the model is served as `reasoner`, not under its repository name | The key is sent; the served name is read from the server | App. C6, C7, E10, E11. Healthy at turn 22 (App. C8) |
| F6 | 44 | explorer | A warning that "keeps showing up on terminal": `st.components.v1.html` "will be removed after 2026-06-01" | The installed Streamlit has a newer call for the same thing | `st.iframe` is used when it exists | App. C14, E23 |
| F7 | 48 | explorer | "new e4_ui.py is very slow" | "the app builds a pyvis graph for **every** candidate on **every** rerun", each "a ~700 KB HTML blob with vis.js inlined". Reasoned, not timed | The drawing library from a CDN; the graph page cached; one selector, then (turn 51) an expander per candidate again | App. E25, E26. Whether it became fast is not reported |

No failure of this chat lost data or results. F4 is the one that was walked around, not solved.

### 8.2 Seven threads, step by step

**1. The gate (turns 1–8).** The six files of turn 1 were written for a folder `phaseE/` and for
Phase C serving files under `phaseC/stretch/S1_serving/` — the layout the Phase C status
document describes. The user wrote at turn 2 that there would be no such folder; the reply
agreed and changed no file. The first run (turn 4) then failed on every path (F1). Turn 5 fixed
the root and, "while I'm in there", gave up the `vllm.env` file for a search of the serve
script. The second run (turn 6) left two failures (F2, F3); turn 7 turned both into checks that
pass or only warn on this box. The user's next message is the end of the set-up script's output
(turn 8). **No run of the final gate is in the transcript.**

**2. The stack and the healthcheck (turns 16–22).** `e1_up.sh` failed on its first and only run
(F4). The user asked whether to stop the two containers, which had been running before. The
reply: "No — not to make progress." The healthcheck, run alone, failed on the model server (F5).
Round one read the 401 as a missing key and added a resolver, asking in the same reply for the
serve script's key line and the container's arguments. Those showed that the resolver could not
have found the key and that the model has another name (App. C7). Round two fixed both; the
run of turn 22 was healthy. From here on "E1" means: the containers Phase C started, found
healthy. The Compose file was not touched again.

**3. The preamble (turns 22–27, 34–35).** Asked for the session lines, the reply first gave
three (turn 23): go to the repository, activate `.venv-serve`, source `neo4j_env.sh`. The user:
"per-session preamble for a fresh shell doesn't need retracerx-vllm up?" The reply: "For Phase
E it's a real gap", and five lines with a start-and-wait for the model server (turn 25); then,
on the user's word, the script `serve_env.sh` and six lines that take in the lines of Phase A
(turn 27; App. A2). At turn 34 the user started the API from a fresh shell in the home folder
and got `uvicorn: command not found`; the reply gave the six lines again.

**4. What the agent's code really takes and returns (turns 28–43).** The API was first written
on call shapes from the how-to and the status documents, with the request to check them
(turn 29). The user's two pastes (turns 30, 32) showed other shapes: `run_agent` takes an id or
a text by keyword, with a split and a mode; `run_ungrounded` takes an id and a count only. The
API was rewritten to link once and dispatch (turn 33) and passed its smoke test (turn 36). The
replies still expected a pick to carry paths, sources and a name; the real answer (turn 40)
carries ids only. Turn 41 added names from the whitelist and an address that returns the
retrieval result, so that the explorer can look the cited path ids up there. The user's paste of
that result (turn 42) showed the three ids cited for the first candidate. The explorer was
then written (turn 43).

**5. The explorer's speed and layout (turns 44–51).** First form: an expander per candidate,
each with a graph page that carries the drawing library inside it. Turn 45 changed only the call
that shows the page (F6). The user then found it "very slow" (F7). Turn 49: library from a CDN,
page cached, and one selector in place of the expanders. The user asked for the expanders back
(turn 50); turn 51 restored them with CDN and cache. The reply's own caveat: "an expander's body
runs even while collapsed, so on the first load of a disease all N graphs get built".

**6. From dashboard to report (turns 54–73).** The dashboard was designed (turn 55), fed with
the heads of five files (turns 56, 58) and written (turn 59). The next working message
(turn 62, a day later by the file dates) says a report is what the submission asks for. The
reply classified the user's table of criteria (§7.4). The user parked four criteria and asked
for the report after a skeleton (turn 64). The report (turn 65) still described a dashboard as
part of the application; the user called that "an error" at turn 72, and edit RE5 removed it
from the deployment section. Two tables of the report were filled at turn 67 from the user's
D5(b) paste and from a file the transcript does not hold.

**7. One sentence through seven places.** The Phase D status document says that every interval
of the KGE's AUROC includes 0.5. The chat repeats it before and after the user pasted the
figures — nine times in all: six times in four replies, twice in the report (as first written and
as edited) and once in the README:

| turn | where | wording |
|---|---|---|
| 63 | reply | "KGE discrimination is at chance (every AUROC CI includes 0.5)" |
| 65 | reply (twice) | "AUROC at chance, all CIs include 0.5." |
| 65 | report, evaluation section | "**at chance: every AUROC 95% CI includes 0.5** on all splits and strata" |
| 66 | *the user's paste* | random, `full_AB`: `0.437`, interval `0.3977` to `0.4759` |
| 67 | report, edit RE2 | the six values with their intervals, then: "**Every one of these six 95% CIs includes 0.5.**" |
| 67 | reply (twice) | "every one of the six 95% CIs includes 0.5" |
| 69 | reply | "KGE AUROC CIs all include 0.5" |
| 79 | README, key results | "**AUROC CIs all include 0.5**" |

Five of the six intervals include 0.5. The sixth, printed in the same paragraph of the report,
does not (§8.5 O49).

### 8.3 Statements the chat itself corrected

| said | turn | corrected | turn |
|---|---|---|---|
| The files live under `phaseE/scripts/` and `phaseE/serving/` | 1 | By the user: no such folder. The files were adapted two turns later, after the first run failed | 2, 5 |
| `paired_summary.csv == d7_percell_ci.csv` (the user) | 6 | "They're related but not identical — per-cell CIs vs paired-delta CIs" | 7 |
| "That error just means no venv is active in this shell" | 11 | "Stacked prefixes — `.venv-serve` got activated on top of `.venv-data`."; by the user, the cause was a tmux session started after the earlier preamble | 13, 14 |
| "Both remaining failures are the *same* root cause" — the key | 19 | Two causes: the key, and the served name | 21 |
| The key resolver of turn 19 | 19 | "My resolver's regex didn't catch the `${VAR:-default}` shell form, so it found nothing." | 21 |
| The preamble in three lines, without the model server | 23 | "For Phase E it's a real gap: the demo stack needs **both** containers" | 25 |
| The API calls `fn(disease_text, mode=mode)` | 29 | "the real signatures diverge from the how-to's sketch" | 31, 33 |
| A grounded pick carries `paths` and `sources` | 29, 37 | It carries `cited_path_ids` "but **not the path bodies**" | 41 |
| The graph page is "self-contained", with "no CDN dependency" | 43 | The library is loaded from a CDN: "the graph needs internet in the browser" | 49 |
| One selector for the evidence of all candidates | 49 | An expander per candidate again, on the user's request | 51 |
| The paired intervals "all straddle zero" | 55 | "the "yes" rows are degenerate near-zero deltas (−0.0002)" | 59 |
| The report's deployment section presents a results dashboard | 65 | By the user: "is an error" | 72, 73 |
| Three rows of the user's related-work table (a fine-tuned reasoner and a throughput benchmark; a temporal holdout; "mechanistic explanations") | 68 | "Both are wrong for this iteration"; "Your holdout isn't temporal"; "overstates it" | 69 |
| The user's sketch of the architecture, which "contains errors" by the user's own word | 76 | Six points: the gold set is repoDB; no property tool; the agent's five steps; citations constrained at decoding; the whitelist in place of "Broad Hub drug space/annot"; the linker is for diseases | 77 |
| "Nothing in the materials we've worked from … states *why* 3-hop wasn't done." | 89 | "I was wrong to hedge — the status docs *do* state the reason explicitly, in Phase B." | 91 |

### 8.4 Small operational confusions

| turn | what | how it ended |
|---|---|---|
| 8–15 | Which environment is active. The gate had been run in `.venv-data`; `deactivate` was "not found"; then the prompt showed two prefixes | A tmux session held the earlier preamble (turn 14) |
| 16 | `e1_up.sh` was run with both containers already up | The user asked whether to stop them; not needed |
| 22 | The user pasted the container's arguments again above the healthy run | — |
| 34 | The API was started from a fresh shell in the home folder | The preamble again (turn 35). The alternative given there, `.venv-serve/bin/python -m uvicorn e2_api:app`, leaves out the `PYTHONPATH` line that the same reply says is needed **[I]** |
| 41 | A changed `e2_api.py` needs a restart of the server | Said in the reply |
| 56 | The paste broke off after the first of six look-ups | The reply asked again; the rest came at turn 58 |
| 62 | "Ran d7_percell_ci.py straight and pairwise." No script of that name exists; the script is `d7_bootstrap_ci.py`, and `d7_percell_ci.csv` is its output **[I]** | The same slip is in the Phase D chat (Phase D record, §8.4) |
| 64 | "the note completed metrics" stands for *not completed* | Read so by the reply |
| 67 | An edit call to the report was sent without a file path, then again with one | Same text both times |
| 77, 91 | The reply speaks of the user in the third person ("their example has a few real errors") and of the project's own Phase B work as someone else's ("They patched B7") | — |
| 86–87 | The user asked for `ReTraceRx_architecture_simple.svg` without two texts; the reply made a third file of another name | Left to the user (§7.3 C7) |

### 8.5 The documenter's observations **[I]**

Things the chat did not notice or did not say. None is a quotation unless marked; each rests on
the transcript, on arithmetic, or on a project document or earlier record that is named.
"Status document" means the project's `RETRACERX_PHASE_x_STATUS_COMPLETED.md`.

| # | turn | observation | where |
|---|---|---|---|
| O1 | 1 | The first reply built its tree after the Phase C status document, whose "Repo" lines read `phaseC/scripts/`, `phaseC/stretch/{S1_serving,property_tool}/`. On the box every phase's scripts lie flat in `scripts/`, the serve script among them, and no `vllm.env` was found. The status documents do not describe the layout of the box. | §12.3 R2 |
| O2 | 1 | The gate's check named `contract.version==1.0` passes when the contract text holds the characters `1.0` anywhere and one of two phrases. It does not read the schema. | script text |
| O3 | 1, 4, 18 | Comments and check names speak of a 24 GB card ("fit the L4", `GPU total is 24 GB-class`). The box reports 46,068 MiB. The thresholds are floors, so everything passes, and the line reads `GPU total is 24 GB-class: 45.0 GB`. Turn 5 remarks on the size; the names stay. The README says "developed on an L40S-class card". | App. C1, C6 |
| O4 | 1, 5, 20 | The Compose file was never brought in line with the server it was meant to start. Its model-server command has no served name, no key and no memory share; the running container has `--served-model-name reasoner`, a key, and `--gpu-memory-utilization 0.90`. A server started from the file would answer under the repository name and without a key, while the agent's code calls `reasoner`. `e1_up.sh` waits for the server with a call that sends no key, which the present server answers with 401. And the file names the stock image `neo4j:5-community`, while the Phase B status document speaks of an image with the GDS plug-in baked in. | App. C7; §12.3 R3 |
| O5 | 4 | The first run wrote `/home/ec2-user/data/phaseE/e0_preflight.json`, making two folders outside the repository. No reply mentions it. | App. C1 |
| O6 | 5 | Two statements of the fix rest on nothing the user had pasted: "there's no `vllm.env` in your listing" and that the serve script "is in `scripts/`". The listings were of `data/holdout/` and `docs/`. The second run bore both out. | App. C1, C2 |
| O7 | 5, 6 | "Fix that and ~30 of the 33 hard fails clear immediately": 31 cleared. | §6.9 |
| O8 | 6–7 | The cause given for F2 does not fit. By the Phase B status document and record, the jar is `neo4j/plugins/apoc-core.jar`: one level deep, in lower case — the pattern matches that name. The Phase B record also notes that the folder is given to user id 7474 when the container starts. A folder the user cannot list yields an empty result without an error; that is the likelier cause, and it was not tested. The new check does not need the answer. | §12.3 R4 |
| O9 | 7–8 | After turn 7 the gate can open without the per-cell file that the dashboard was to show, and with APOC tested only if the container runs. Whether `E0 GATE: OPEN` was ever printed is not in the transcript. | §6.1 |
| O10 | 7 | The digest "matches the Phase C record": the gate prints its first 12 hex characters; the Phase C status document gives the first 8 and the last 7 (`ffb2d59b…54abf52`). Eight characters can be compared. The stand-in digests typed in the sandbox at turns 5 and 21 carry exactly those two ends. | App. C2 |
| O11 | 6–7 | `paired_summary.csv` is not a product of D7. By the Phase D status document it was "computed in Phase C"; the per-cell file is written by `d7_bootstrap_ci.py`. By the Phase D record that script ran on 27 July and writes into `artifacts/d7_stats/`; on 7 August the file is not there, and on 8 August the folder `artifacts/` itself changed at 09:32, the minute of the first new file. The folder was probably made anew then. What became of the July files is not shown. | App. C2, C18 |
| O12 | 11–14 | The gate ran in `.venv-data`, which is harmless (standard library only). The reply of turn 11 took a missing `deactivate` for proof that no environment was active; the prompt at turn 12 shows two. | App. C4, C5 |
| O13 | 16–17 | F4 was never explained. Neither guess was tested. The quoted line is the end of docker's usage text, which is also what `docker compose` prints where the Compose plug-in is absent — the reply's second guess. From here on nothing in the chat shows that Compose works on the box; the README still requires "Compose v2" and gives `bash   scripts/e1_up.sh` as the way to bring the stack up. | App. E9 |
| O14 | 18–19 | The leakage check counts edges of one type, `DRG_DIS__INDICATION`. The database answers that the type does not exist; the reply calls that "the *good* outcome". By the Phase A status document this is right — "the seven `01N51` "type does not exist" warnings ARE the pass condition" — but Phase A's gate tests seven types, this one tests one. (On first reading the documenter suspected the name; the Phase D status document confirms the underscore form for the database and the hyphen form for the KGE files.) | §12.3 R5 |
| O15 | 18–19 | Two GPU checks do not measure what their names say. `weights resident ~ 18 GB` passes on 14 GB of memory in use by anything; the 39.6 GB seen is the server's share of 0.90 of the card (§6.9), as the reply says itself. `KV-cache headroom` is what lies outside that share. | App. C6, C7 |
| O16 | 19–21 | The failure took two rounds because the first fix was written before the facts were asked for. With the key alone the model check would still have failed; and the first resolver could not find the key in this serve script (no `--api-key`; the literal form yields `${API_KEY}`, which it passes over). No run of the turn-19 form is pasted. | App. C7 |
| O17 | 21 | The resolvers were tested on a serve script typed by the assistant from two pasted lines and the container's arguments, and reported as working "against your actual serve-script pattern". The real script was never shown. Its key lines differ from the one-line form the Phase C chat wrote (Phase C record), so it was changed by hand since. | App. C7; §12.3 R3 |
| O18 | 23 | "it fails open, not closed": that a server started without the key variable accepts any caller is stated, not tested. It is what the Compose file would start (O4). | App. E12 |
| O19 | 27 | "deliberately the Phase B preamble with three edits" names two. `serve_env.sh` waits at most 120 s for the model server, prints a time-out, and then prints `ready` all the same; `e1_up.sh` allows 600 s for the same wait. | App. E14 |
| O20 | 27, 61 | The chat speaks twice of a Phase E status document — "When you next update the Phase E status doc" and "next session I can capture it as `RETRACERX_PHASE_E_STATUS.md`". None was written; the project holds none. | — |
| O21 | 29, 37 | "Compose is up" (turn 29) is not so: the containers are Phase C's. Turn 37 counts E3 as effectively done on the same footing. | — |
| O22 | 29–33 | The first API would have failed on its first call: it passed the typed text where the agent expects a node id by keyword, and gave the baseline a `mode` it does not take. It never ran; the reply had asked the user to check the call shapes first. | App. C9 |
| O23 | 31 | Two slips in the reply to the pasted definitions: `run_ungrounded` is said to take a split (the paste shows an id and a count), and the agent's need of a split is put down to "its `score_pair`", a tool the agent does not call by the Phase C record. | App. C9 |
| O24 | 32 | `retrieve_candidates(disease_id, k=20, split)` has no `mode`. The pool function of the baseline passes `mode` on only if the tool takes it — so through this path the mode never reaches retrieval. | App. C10 |
| O25 | 33 | The warm-up call runs in mode `plus_true`, the API's default is `whitelist`. A setting for the warm-up's time limit is read and no longer used. "Three concrete facts" are four. "the status record wins over the how-to": what won was the code on the box. | script text |
| O26 | 36 | Of the smoke test only the last line is known. | — |
| O27 | 40 | The ranking is not in order of confidence (0.65, 0.85, 0.65, 0.65): the order is the agent's, confidence a separate field. | App. C12 |
| O28 | 41–42 | The explorer shows evidence that is retrieved a second time, by `/contract`, not what the agent itself read. This holds as long as both retrievals return the same paths. It was seen to hold for one candidate (three ids). `/contract` always asks for 20 candidates and knows no mode. The block it returns gives the disease's link score as 1.0, because it looks up an id, not the typed text. | App. C12, C13 |
| O29 | 41–43 | The badges. The green one, `✓ verified citations`, shows a property that the constrained decoding guarantees (a thread from the Phase C record). The grey one, `abstained at pick`, is given to every pick that is not both faithful and supported — that is, to the unsupported picks which Phase C counts as about a quarter of all. In the project's figures abstention is a matter of whole diseases (3 of 134 on the headline split). A viewer reads "abstained" three times before the first supported drug. | App. A3 |
| O30 | 42–43 | After a choice among alternatives the heading can show the link score of an earlier disease, or the contract's 1.0. | script text |
| O31 | 42–43 | The graph draws each triple in its stored order, disease first. An edge of type `DRG_GEN__TARGET` therefore points from the gene to the drug and is labelled `target` (D-B19: triples follow the path, the verifier ignores direction). | App. C13 |
| O32 | 43 | The explorer was compiled, not run: two attempts to import it under a stand-in for Streamlit failed. Its helper functions were tested as copies. The reply says the ranking and the contract are fetched "in parallel"; the code fetches one after the other. | App. E22 |
| O33 | 43 | The field names the explorer reads from an alternative (`name`, `graph_id`, `curie`) are assumed: no paste shows a list of alternatives that is not empty. | App. C13 |
| O34 | 44–45 | What the first two diseases showed is the project's main result in small: in the deployed mode the agent's first "verified" pick for diabetes is glutamic acid, on paths through folylpolyglutamate synthase and glutamate decarboxylase 2 (App. C13), while the model without the graph names metformin. "Verified" means the cited edges exist. The reply does not ask why three unsupported picks stand ahead of a supported one in the agent's own order. | App. C14 |
| O35 | 45 | "the installed Streamlit (1.61.1)" is the one just installed in the sandbox. The box's version is whatever the set-up script drew that day; `requirements-serve.lock` records it and is not shown. | — |
| O36 | 47 | In the picker: an error message names two options the script does not have; a parameter is unused; a disease with several held-out drugs is scored on the first one met; `recognizable` is true for any id that contains a letter, so for every CHEMBL id; a full run sends two live calls per disease. | script text; App. A4 |
| O37 | 47 | "the holdout is 100% CHEMBL, matching graph ids, so no InChIKey mapping needed — D-C10's colon-form caveat doesn't bite here" reads D-C10 the wrong way round. D-C10 says that because the holdout is all CHEMBL, "raw-id matching under-counts recovery for those 28 drugs" whose node id is the DrugBank form. | §12.3 R11 |
| O38 | 47, 53 | The picker's default mode is `plus_true`, in which the true drug is put among the candidates. The explorer never sends a mode and so shows `whitelist`. A disease chosen from the picker's table may not show its drug in the demo. Turn 47 says the two modes differ; turn 53 sends the user to the explorer with the table and does not repeat it. The mode of the pasted table is unknown. | §6.5 |
| O39 | 49 | The cause of the slowness is argued, not measured; "two-to-three orders of magnitude" is an estimate. The user's word was that the *new* file is slow — the one that only changed the display call. The CDN makes the demo depend on a third party's server at the moment of recording. | App. E25 |
| O40 | 52 | Not shown of the picker's run: the command, the split, the mode, how many diseases were probed and how many abstained, the output file. In seven of the nine rows the baseline finds a held-out drug as well. | App. C15 |
| O41 | 53 | The query for the disease names matches on the `id` property without a node label. It is not shown run, and the user's question — which disease is tazemetostat's — is not answered in the chat. | App. E27 |
| O42 | 55 | The dashboard's design states its results before any file was read: intervals that "all straddle zero", `citation_failure`=0, AUROC≈0.99. The first is wrong for two rows of the file pasted three turns later. | App. C17 |
| O43 | 58 | The five calibration bins hold 1,291 picks, the file says 1,290. The Phase C record found the same excess of one on all three splits (its O104). | §6.9 |
| O44 | 58, 65–67 | Only seven rows of `paired_summary.csv` reached the chat (three splits against three baselines make nine). The reply of turn 65 says "I have the full `paired_summary.csv`" and, in the same sentence, that two cells — drug_cold against graph-RAG and against the baseline — "weren't in what I've seen". Turn 67 filled the MRR values of those two cells into the recovery table; their paired differences were never added, and the report's paired table keeps seven rows without a mark that two are missing. The Phase D status document has them (drug_cold against graph-RAG: −0.0001 [−0.0004, 0]; against the baseline: degenerate). | §12.3 R9 |
| O45 | 59 | The dashboard prints results as fixed text — "AUROC(confidence→faithful) ≈ 0.99 on every split", "Confident invention: 0 on all splits", "citation_failure = 0 across all splits" — though the chat saw one split's files. It computes its own intervals for recovery, a third set beside D7's and the paired file's. It was never shown run. | App. A5 |
| O46 | 62 | A day lies between turns 61 and 62, and in it a run of the D7 script outside this chat. The Phase D chat was last updated on 2026-08-08 at 09:48 UTC — thirteen minutes after the last file's time, if the box's clock runs on UTC; its turns 119 and 120 hold the commands and the same slip of the script's name. No file compares the agent with graph-RAG. | App. C18; §12.3 R8 |
| O47 | 62–63 | The table of criteria is known only through the reply. Where it comes from — a course rubric, a proposal — is not said. | §7.4 |
| O48 | 63 | "100% of citations structurally verify, exceeding the ≥95% target … Target **met and exceeded**" sets a property of the decoding rule against a target as if it were a measured rate. The Phase C record makes the same point about the zero. | App. E32 |
| O49 | 63–79 | **The sentence that every AUROC interval includes 0.5 is false on the chat's own numbers** (thread 7 of §8.2). For the random split's full set the interval is [0.3977, 0.4759]: there the KGE scores held-out positives *below* failed pairs, beyond chance. It comes from the Phase D status document ("**[V] Every AUROC 95% CI includes 0.5**"), where the Phase D record already marks it (its O59, R14; Phase C record R7). Phase E carries it into the report and the README, and restates it in the paragraph that prints the interval. | App. C19; §12.3 R6 |
| O50 | 67 | "AUPRC is 0.18 / 0.09 / 0.19 — at or below prevalence": the three prevalences are 0.1297, 0.1064, 0.0692. Two values lie above (drug_cold by a factor of 2.7); one below. What holds is that each interval includes its prevalence. The wording follows the Phase D status document (Phase D record, O60). | §6.9 |
| O51 | 65 | The reply claims more than the pastes hold: "all three C8 splits" (one was pasted) and "the full `paired_summary.csv`" (seven rows, O44). The calibration rows for random and drug_cold equal the Phase C status document's table. The skeleton it follows is not shown, nor any call that reads it. | §12.3 R10 |
| O52 | 65 | The report's data section gives earlier figures a new meaning. (a) "**94.5%** of evaluable positives are *circular* — the held-out drug is reachable from the held-out disease through a shared gene": in the Phase A status document 94.5% is the share of 3,969 pairs that are "already a `DRG-DIS/INDICATION` edge" in the graph. It says nothing of genes. (b) "Only **~217** positives are **graph-independent (Stratum A)**": 217 is the rest of that count, before any split; Stratum A in the evaluation has 31, 38 and 24 pairs. (c) "roughly half of held-out diseases are representable": the 49% is 717 of 1,462 repoDB disease codes that reach a node (A5 record). (d) "Entity resolution keys on **InChIKey** (drugs) and **MONDO** (diseases)": repoDB was joined through DrugBank ids and UMLS codes (A5 record); InChIKey is the key of the whitelist. (e) "**70,380 edges**" is the size of the drug–disease label; the filter removed 79,949 edges of seven kinds (Phase A status document). | §12.3 R7 |
| O53 | 65 | The report's retrieval section. "**Pool recall ≈ 0.20–0.25** overall": that range is over positives whose drug is in the reachable whitelist; over all positives it is 0.117 to 0.165 (Phase B record). "A Stratum-A (graph-independent) positive is *defined* by the true drug **not** sharing a direct disease-gene": Stratum A is defined by the missing indication edge; that such a pair also lacks a 2-hop path is a finding of Phase B (recall 0.0), not the definition. | §12.3 R7 |
| O54 | 65, 73 | Inside the report: a "five-stage pipeline" of six names; "two faces" followed by three bullets (two after RE5); "a results dashboard" still in the architecture section after RE5; "**One-command deployment**", where the chat shows a stack started by two scripts of earlier phases and an application started by hand in two shells; the ESCARGOT remark "distinct from an unrelated preprint that was rejected" stands unsourced. | — |
| O55 | 66 | The D5(b) files pasted here have the same point values as the Phase D chat's paste of 27 July and other interval ends (random, full set: [0.3977, 0.4759] here, [0.3998, 0.475] there). The files on the box come from another run; the script's bootstrap does not repeat. | §12.3 R6 |
| O56 | 67 | The 13 recovery cells of edit RE1 have no source in the transcript. The reply speaks of "the two files you dumped"; turn 66 holds the D5(b) files only, so the per-cell file was presumably attached. The KGE intervals differ from the Phase D status document's (random [0.0045, 0.0612] against [0.0050, 0.0632]) — the D7 intervals move between runs (Phase D record, O66). The mock has a cell for random only, 0.0040: a fourth value for that cell (0.0037 in Phase D; 0.0025 and 0.0046 in Phase C). The caption's "2,000 resamples, seed `20260727`" agrees with D-D21. | §12.3 R8 |
| O57 | 63–67 | The provenance of the negatives' counts is called open three times in the report ("a documented open verification item") and once in the reply (ED10-cand). By the Phase D record the check ran in that chat's second period (its turn 134) and passed; this was never written into a status document, so Phase E could not know. ED9, the other deferred check, is not mentioned. | §12.3 R12 |
| O58 | 68–69 | The user's related-work table reads like a text from before the build (a fine-tuned reasoner, a throughput benchmark, a temporal holdout). The reply corrects three rows and lets a fourth stand: that the KGE is "a candidate scoring tool inside the agent". "six threads plus four tool citations" counts the tools twice. | App. C20 |
| O59 | 71 | Eight web searches; their results are not in the transcript, only one-line remarks. "Everything else above carries a verified venue/DOI", yet several entries have no DOI. No search was made for the model's own citation, and the reply doubts that a report for a model named `Qwen3.5` exists — the name the project has used since Phase C. | App. E36 |
| O60 | 73 | The reference list holds details no visible search gave, and two entries that were never searched (RotatE; Toutanova & Chen). The note under it says the five extra works "are cited in the report"; the report's text cites none of the nineteen or the five — its related-work section names four systems and was not rewritten. | App. A6 |
| O61 | 75–77 | The diagrams. Both draw the KGE score as a tool the agent calls (`score_pair`); by the Phase C record the agent does not call it. The large one places the KGE under "Data foundations" and repeats "abstain 2–6%". The simple one keeps "mechanistic evidence paths", a phrase the reply of turn 69 had called an overstatement, and lists "560 hubs blacklisted" under the KGE scorer. The sketch's "Broad Hub" is the Broad Institute's drug list, the origin of the whitelist; the reply takes it for hub nodes ("hubs are *blacklisted*, not a drug space"). | App. A8, C21 |
| O62 | 79 | The README. Its run order is by phase, with file patterns, not by step. It states the graph is "derived from PrimeKG" while the reply asks the user to confirm just that. The name comes into the chat with the user's related-work table (turn 68, rows 1 and 3); "PrimeKG" is in no project document, and the A1 record gives the graph's source as Harvard Dataverse (`doi:10.7910/DVN/IYNGEV`), with `mims-harvard/optimuskg` as the upstream repository. The licence line is called "verified earlier"; no check of a licence is in the chat. Step 1 of its set-up installs the Phase C lock file into `.venv-data` and speaks of "the phase-A/B locks" without naming a file. Its preamble for Phases A to D starts the database, which the first steps of Phase A do not have and Phase D does not use. | App. A7; §12.3 R14 |
| O63 | 87 | The cleaned diagram is a third file. The README embeds the uncleaned one. | — |
| O64 | 89–91 | The answer of turn 89 was given without looking; the Phase B status document, read in parts at turns 1, 27 and 63, has the reason under D-B11 and E-B9. The correction quotes those entries accurately. Its proposed wording — tried, not tractable, the lever is a bounded search — was not taken up; the report and the README keep "the scoped lever". | App. E46; §9 |
| O65 | 93 | The summary has 47 words. It repeats "~7,300 picks" and "2–6%". | §6.9 |
| O66 | whole | Testing. Nothing was run in the sandbox against data or services. Of twelve files, eight are seen to have run on the box in some form; the final forms of three of those are not seen run (gate, explorer, picker). `serve_env.sh` ran by inference only; `e1_up.sh` failed; the Compose file and the dashboard never ran. | §5.1 |
| O67 | whole | The chat ends without a commit, a status document or a list of what is done. Its last working state is spread over replies. | — |
| O68 | whole | Threads of earlier records that this chat leaves where they were: no reader for `a6_drug_collapse.parquet`, no fingerprint for the reachability files of A8, no word on `known_indications_minus_holdout.csv`. The listing of `data/holdout/` shows the reachability files there, and every file with one time stamp, 31 July 05:47 — days after the A7 and A8 runs, so the folder was copied, unpacked or written again then. | App. C1 |
| O69 | whole | The how-to for Phase E is an upload, like the how-tos of Phases B to D: it is not in the project and is known here only through the replies (§5.2). | — |
| O70 | 43, 59, 79 | The start lines for the explorer and the dashboard name the file without a folder (`streamlit run e4_ui.py`), while the files lie in `scripts/` and the preamble leaves the shell in the repository's root. Streamlit takes a file path; the API's line works from the root only because `PYTHONPATH` holds `scripts/`. The explorer did run, so the user started it from `scripts/` or with the path; which of the two is not shown. The README repeats the line. | App. E22, A7 |

### 8.6 Labels and numbering

| label | meaning | where |
|---|---|---|
| F1–F7 | failures | §8.1 |
| DE1–DE23 | decisions of this chat — this record's labels; Phase E has no project numbers | §7.1 |
| C1–C11 | hand-offs | §7.3 |
| O1–O70 | the documenter's observations | §8.5 |
| R1–R20 | reconciliation rows | §12.3 |
| RE1–RE7 | the seven edits to the report | §5.2 |
| d1–d12 | rows of the table of one-off commands | App. D |
| D-B…, D-C…, D-D…, E-B…, E-C…, OB-…, ED… | decisions, errata and open items of the Phase B, C and D status documents, as the chat cites them | those documents |
| E0–E6 | the steps of Phase E after the how-to. E3 (launching the application) has no file of its own; the picker took the name `e6_` although the how-to's E6 is a wrap-up | §5.2 |
