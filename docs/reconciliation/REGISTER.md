# Reconciled register of discrepancies and traps: ReTraceRx, first iteration

Generated on 4 December 2026 by `tools/build_register.py` from the files in `batches/`. Do not edit by hand; change a row in its batch file and run the script again.

## What this is

The first iteration of ReTraceRx was built in fifteen chat sessions with a language model. Those chats were later written up as **chat records** (88 files in `chat_docs/chat_docs/`) by someone who never had the repository. The **walkthrough** (`docs/walkthrough/`) was written from the repository by someone who never had the chats. This register puts the two side by side with the code and the stored data. Each **row** is one thing a person re-running or changing the project needs to know: what the chat records say, what the repository shows, and whether the two agree.

The rules for making a row are in [CONVENTIONS.md](CONVENTIONS.md). Every row carries evidence that a script can find again: a quoted line of a repository file, and a quoted phrase of a chat record. `tools/check_rows.py` re-finds all of it.

## Words used in the tables

**Where the item was first written down**

| sign | meaning |
|---|---|
| ⚠ | the project's own status documents (`docs/status/`) already record it |
| 💬 | first written down by the chat records |
| 🔴 | found during this reconciliation, in the code or the stored files |

**Kind**

| kind | meaning |
|---|---|
| trap | something that goes wrong quietly, or surprises the person who runs or edits it |
| document error | a document states something the evidence does not support |
| missing piece | a file, script or record that should exist and does not |
| hand step | done by hand or by a one-off command; no script does it |
| not reproducible | a re-run will not give the same result |
| open question | unsettled, and the evidence here cannot settle it |

**Verdict**

| verdict | meaning |
|---|---|
| confirmed | the repository still has the problem the records describe |
| contradicted | the repository or the stored data disagrees with the records |
| cannot be checked here | settling it needs the graph database, the graphics card or the original machine |
| resolved | an open question that the stored files answer |
| fixed in the repository | the repository copy already has the fix the chat describes |
| deliberate | an absence the project's author has said is intended |

## Counts

| record | what the chat did | rows | confirmed | contradicted | cannot be checked here | resolved | fixed in the repository | deliberate |
|---|---|---|---|---|---|---|---|---|
| [A0](register/A0.md) | machine and environment set-up | 11 | 5 |  |  | 3 | 3 |  |
| [A1](register/A1.md) | download and pin the graph, count it, choose the variant | 18 | 13 | 3 | 1 | 1 |  |  |
| [A1x](register/A1x.md) | corrections merged into the Phase A guide | 4 | 2 |  |  | 1 | 1 |  |
| [A2](register/A2.md) | one fixed table layout; pin the two outside sources; freeze the join keys | 34 | 18 | 2 | 1 | 2 | 10 | 1 |
| [A3](register/A3.md) | load the graph into the graph database | 21 | 14 |  | 3 |  | 4 |  |
| [A4](register/A4.md) | the list of candidate drugs | 17 | 6 |  | 3 | 3 | 5 |  |
| [A5](register/A5.md) | the answer list from repoDB, and how much of it the graph already holds | 14 | 8 |  |  | 5 | 1 |  |
| [A6](register/A6.md) | identifier translation tables and the rules for merging duplicate nodes | 18 | 11 |  |  | 7 |  |  |
| [A7](register/A7.md) | answer-revealing edges, the held-out test pairs, the reload without them | 23 | 14 |  | 1 | 6 | 1 | 1 |
| [A8](register/A8.md) | training facts for the embedding model; which drugs can reach a disease | 25 | 18 |  | 1 | 3 | 3 |  |
| [A8x](register/A8x.md) | A8's results appended to the Phase A status document | 4 | 4 |  |  |  |  |  |
| [B](register/B.md) | retrieval: name linking, path search, ranking, the tool interface, its evaluation | 39 | 31 |  | 3 | 2 | 3 |  |
| [C](register/C.md) | the grounded agent, its verifier, faithfulness, baselines, calibration | 55 | 42 | 1 | 1 | 3 | 5 | 3 |
| [D](register/D.md) | the embedding baseline, the scoring harness, the final statistics | 48 | 31 | 1 |  | 7 | 6 | 3 |
| [E](register/E.md) | deployment, the demo, the report | 66 | 46 | 1 | 3 | 6 | 8 | 2 |
| **all** | | **397** | **263** | **8** | **17** | **49** | **50** | **10** |

By first written source: ⚠ 86, 💬 281, 🔴 30.

**Second look.** 98 rows were examined a second time by a session that had not written them, with the instruction to try to show the row wrong (see [VERIFY_BRIEF.md](VERIFY_BRIEF.md)): every row marked contradicted or 🔴, every row whose fix would change a reported figure, and a random sample of the rest. 67 held as written and 31 held with a correction, which has been made; none failed. Each of these rows shows a line "Re-check" in its record's page. The other rows have had their quotations re-found by script and nothing more.

## Rows that would stop or mislead a re-run

Still open (confirmed, contradicted, or not checkable here), and marked as stopping or silently misleading a person who re-runs from a fresh copy.

- [R-A0-01](register/A0.md#r-a0-01) 💬 Machine set-up, including creating the database container, exists only as hand-typed commands; no script does it (hand step; confirmed)
- [R-A0-02](register/A0.md#r-a0-02) ⚠ The container A0 created was replaced twice later, so A0's command alone does not serve the later phases (trap; confirmed)
- [R-A1-01](register/A1.md#r-a1-01) 🔴 The download script under its plain name is the unpatched first version; the documented command fails with it (trap; confirmed)
- [R-A1-02](register/A1.md#r-a1-02) 🔴 The counting script under its plain name is the superseded first version and would overwrite the stored counts in an older layout (trap; confirmed)
- [R-A1-03](register/A1.md#r-a1-03) 💬 The working download command is in no usage text or guide; one script prints it under the wrong file name (trap; confirmed)
- [R-A1x-01](register/A1x.md#r-a1x-01) 🔴 None of the Phase A how-to guides is in the repository, although the status document sends readers to them (missing piece; confirmed)
- [R-A2-01](register/A2.md#r-a2-01) 💬 An older copy of the source-policy script sits beside the current one under a _2 name (trap; confirmed)
- [R-A2-29](register/A2.md#r-a2-29) 💬 The probe's usage text and the chat's recording command name Broad files that do not exist under those names (document error; confirmed)
- [R-A3-01](register/A3.md#r-a3-01) ⚠ The script that lists nodes outside the graph's main body cannot find its input file unless told where it is (trap; confirmed)
- [R-A3-02](register/A3.md#r-a3-02) ⚠ The database's import folder must be handed back to the user by hand before every export and every import (hand step; confirmed)
- [R-A3-04](register/A3.md#r-a3-04) 💬 No script creates the database container; the command to create it exists only in the chat records (hand step; confirmed)
- [R-A6-01](register/A6.md#r-a6-01) 💬 Running the first A6 script again on its own wipes what the later A6 scripts wrote into the decisions file (trap; confirmed)
- [R-A7-01](register/A7.md#r-a7-01) 💬 A re-run with the same seed gives a different random split, with the same row counts (not reproducible; confirmed)
- [R-A8-01](register/A8.md#r-a8-01) 💬 One of the five checks on the training file can never fail: it looks for a spelling the file does not use (trap; confirmed)
- [R-A8-07](register/A8.md#r-a8-07) ⚠ The database container must be replaced by hand with one that loads the graph-analysis add-on before reachability can run (hand step; confirmed)
- [R-A8-10](register/A8.md#r-a8-10) 💬 Neither script of this step runs from a fresh copy: the inputs are in a folder kept out of version control (trap; confirmed)
- [R-A8-16](register/A8.md#r-a8-16) 💬 An abandoned shell script for the same measurement is still in the scripts folder and invites being run (trap; confirmed)
- [R-A8-17](register/A8.md#r-a8-17) 💬 A small checking script for the reachability summary has its expected values for two splits swapped (trap; confirmed)
- [R-A8-18](register/A8.md#r-a8-18) 💬 The status document gives no order of commands for this step, and its next-steps section still treats it as not done (document error; confirmed)
- [R-B-02](register/B.md#r-b-02) 💬 Re-running the connection-type discovery script erases the edge counts the ranking needs (trap; confirmed)
- [R-B-04](register/B.md#r-b-04) 💬 The script that counts the hard test pairs reads one split only (hand step; confirmed)
- [R-B-06](register/B.md#r-b-06) ⚠ The database container with the path-search add-on was made by hand; no script or project document holds the command (hand step; confirmed)
- [R-B-07](register/B.md#r-b-07) 💬 The status document's cause for the failed add-on install does not fit the evidence, which points to a version mismatch (document error; cannot be checked here)
- [R-B-29](register/B.md#r-b-29) 💬 The Phase B status document has no run-order section; the commands exist only in chat replies (missing piece; confirmed)
- [R-B-35](register/B.md#r-b-35) 💬 The session helper only prints a warning when the add-on is missing or the wrong graph is loaded (trap; confirmed)
- [R-B-37](register/B.md#r-b-37) 💬 Without the trained embedding models, which are kept out of version control, the ranking quietly drops its embedding score (trap; confirmed)
- [R-B-38](register/B.md#r-b-38) 🔴 Without the canonical edge tables, kept out of version control, every evidence path silently gets an empty source list (trap; confirmed)
- [R-C-03](register/C.md#r-c-03) 💬 Unless REASONER_BACKEND=vllm is set by hand, every Phase C script loads the model inside the Python process (trap; confirmed)
- [R-C-04](register/C.md#r-c-04) 💬 The served model and the in-process model give different answers, although documents and comments call them numerically consistent (document error; confirmed)
- [R-C-24](register/C.md#r-c-24) 💬 Two full runs of the agent over the same questions differ by one or two judgements per split (not reproducible; confirmed)
- [R-C-31](register/C.md#r-c-31) 💬 The table of paired comparisons was pasted together by hand from printed output; no script writes it (hand step; confirmed)
- [R-C-33](register/C.md#r-c-33) ⚠ A scoring run for one split replaces the per-question table of the other splits; all splits must go in one call (trap; confirmed)
- [R-D-03](register/D.md#r-d-03) 💬 A training run resumes from any snapshot left on disk under the same name (trap; confirmed)
- [R-D-04](register/D.md#r-d-04) ⚠ Each run of the scoring harness replaces that system's per-question table; the stored mock table is from an unrecorded run (trap; contradicted)
- [R-D-06](register/D.md#r-d-06) 💬 The training script's built-in settings are not the ones that produced the stored models (trap; confirmed)
- [R-D-28](register/D.md#r-d-28) 💬 The harness's own two language-model rankers only raise an error; the working ones are in a Phase C script (trap; confirmed)
- [R-D-35](register/D.md#r-d-35) 💬 Status document's re-run section stops after the first step and covers two of the three splits (missing piece; confirmed)
- [R-D-36](register/D.md#r-d-36) 💬 Status document says the drug_cold data was not built; it was, but every script leaves it out by default (document error; confirmed)
- [R-E-01](register/E.md#r-e-01) 💬 The start script stops at its Compose command because the Compose file it names was never committed (missing piece; confirmed)
- [R-E-04](register/E.md#r-e-04) 💬 The README gives the failed start script and the missing Compose file as the way to start (document error; confirmed)
- [R-E-06](register/E.md#r-e-06) 💬 No script creates the database container; the session script only starts one that already exists (missing piece; confirmed)

## Rows whose fix would change a reported figure

Still open, and marked as changing at least one reported number if fixed. Under the project's ordering rule these wait until a full replication of the first iteration matches.

- [R-A5-05](register/A5.md#r-a5-05) ⚠ The 94.5% overlap figure and its 217 independent positives were counted before duplicate disease nodes were merged (trap; confirmed)
- [R-A5-14](register/A5.md#r-a5-14) 🔴 422 repoDB drugs whose graph node is named by its DrugBank number are never matched to the graph (trap; confirmed)
- [R-A7-01](register/A7.md#r-a7-01) 💬 A re-run with the same seed gives a different random split, with the same row counts (not reproducible; confirmed)
- [R-A8-13](register/A8.md#r-a8-13) 💬 The per-split figures 23, 16 and 20 count unreachable drugs, not test pairs; the pairs are 28, 32 and 22 (document error; confirmed)
- [R-B-09](register/B.md#r-b-09) ⚠ Three-step path search timed out, so the stored settings use two steps; the script's own default is still three (trap; confirmed)
- [R-B-19](register/B.md#r-b-19) 💬 The 500-path cap is applied before drugs outside the candidate list are dropped, so busy diseases get a cut-short pool (trap; confirmed)
- [R-B-20](register/B.md#r-b-20) 💬 Over-connected nodes are found by counting all connection types, including ones the search never walks (trap; confirmed)
- [R-B-22](register/B.md#r-b-22) ⚠ One set of ranking weights, chosen by looking at one disease, is used for all three test splits (trap; confirmed)
- [R-C-16](register/C.md#r-c-16) ⚠ Every drug outside the agent's 20 retrieved is ranked alphabetically by identifier, which decides most ranks of correct drugs (trap; confirmed)
- [R-C-22](register/C.md#r-c-22) 💬 The baseline's rate of 1.0, its abstention rate of 0.0 and the gap are written-in constants, not measurements (document error; confirmed)
- [R-C-25](register/C.md#r-c-25) 💬 One pick with confidence exactly 0.6 is counted in two confidence groups on every split (trap; confirmed)
- [R-C-34](register/C.md#r-c-34) 💬 The random-order ranker gives a different figure in each process, and the embedding model's files carry two names (trap; confirmed)
- [R-C-52](register/C.md#r-c-52) 💬 The interval of a paired comparison depends on the order of rows in the per-question tables, although the seed is fixed (not reproducible; confirmed)
- [R-D-05](register/D.md#r-d-05) ⚠ The older scorer carries one split's answers into the next split's filter (trap; confirmed)
- [R-D-10](register/D.md#r-d-10) 💬 Early stopping watches a validation sample that is almost all mechanism edges, not drug-for-disease pairs (trap; confirmed)
- [R-D-26](register/D.md#r-d-26) 💬 The chance ranker gives another order in every run; its stored figure differs from the status document's (not reproducible; confirmed)
- [R-D-31](register/D.md#r-d-31) 💬 On the random split 208 of the 319 failed pairs were shown to the model as true treatments (trap; confirmed)
- [R-D-38](register/D.md#r-d-38) 💬 Of the three embedding-against-chance results in the status document, one is stored, with another value (not reproducible; confirmed)
- [R-E-24](register/E.md#r-e-24) 💬 The mode setting reaches no retrieval through the API, for the agent or for the pool baseline (trap; confirmed)
- [R-E-41](register/E.md#r-e-41) 💬 The sentence that every AUROC interval includes 0.5 is false for the random split's full set (document error; confirmed)
- [R-E-42](register/E.md#r-e-42) 💬 The report's sentence that precision-recall area is at or below prevalence is false for two splits (document error; confirmed)
- [R-E-43](register/E.md#r-e-43) 💬 The report gives 94.5%, about 217 and about 49% meanings they do not have in Phase A (document error; confirmed)
- [R-E-45](register/E.md#r-e-45) 💬 The report's pool recall of 0.20 to 0.25 'overall' is over reachable pairs only (document error; confirmed)
- [R-E-47](register/E.md#r-e-47) 💬 The report's paired table leaves out two rows; one has an interval that excludes zero and is not the 'degenerate' case described (document error; confirmed)

## Rows where the repository contradicts the chat records

- [R-A1-08](register/A1.md#r-a1-08) 🔴 The known-issues notes were committed as a file named docs and later deleted; the errata and upstream-issue drafts never arrived (missing piece; contradicted)
- [R-A1-13](register/A1.md#r-a1-13) ⚠ A1's notes count 12 edge labels without direction; the stored counts show 13 (document error; contradicted)
- [R-A1-14](register/A1.md#r-a1-14) ⚠ A1 called the 982 drugs outside the main component edgeless; measured later, every one has edges (document error; contradicted)
- [R-A2-04](register/A2.md#r-a2-04) 🔴 The keys file says cross-references add no repoDB disease, yet the two extra diseases can only come from them (document error; contradicted)
- [R-A2-11](register/A2.md#r-a2-11) 💬 The miniature test dataset builder is in scripts/, not in the tests/ folder the re-run recipe names (missing piece; contradicted)
- [R-C-37](register/C.md#r-c-37) 💬 A one-off inspection script the records list as chat text only is in the repository under another name (hand step; contradicted)
- [R-D-04](register/D.md#r-d-04) ⚠ Each run of the scoring harness replaces that system's per-question table; the stored mock table is from an unrecorded run (trap; contradicted)
- [R-E-27](register/E.md#r-e-27) 💬 The explorer lists drugs in retrieval order, not in the order the agent was evaluated on (trap; contradicted)

## Rows found during this reconciliation

- [R-A0-11](register/A0.md#r-a0-11) 🔴 The database login chosen at A0 is written as a default into eleven tracked scripts, two status documents and the README (trap; confirmed)
- [R-A1-01](register/A1.md#r-a1-01) 🔴 The download script under its plain name is the unpatched first version; the documented command fails with it (trap; confirmed)
- [R-A1-02](register/A1.md#r-a1-02) 🔴 The counting script under its plain name is the superseded first version and would overwrite the stored counts in an older layout (trap; confirmed)
- [R-A1-08](register/A1.md#r-a1-08) 🔴 The known-issues notes were committed as a file named docs and later deleted; the errata and upstream-issue drafts never arrived (missing piece; contradicted)
- [R-A1x-01](register/A1x.md#r-a1x-01) 🔴 None of the Phase A how-to guides is in the repository, although the status document sends readers to them (missing piece; confirmed)
- [R-A2-04](register/A2.md#r-a2-04) 🔴 The keys file says cross-references add no repoDB disease, yet the two extra diseases can only come from them (document error; contradicted)
- [R-A2-05](register/A2.md#r-a2-05) 🔴 The key probe prints its disease match counts but stores neither; its count with cross-reference codes is in no file (missing piece; confirmed)
- [R-A2-31](register/A2.md#r-a2-31) 🔴 A warning in the node script tells the user to raise an option that does not affect nodes (document error; confirmed)
- [R-A2-33](register/A2.md#r-a2-33) 🔴 The Broad join compares only the internal file date with the recorded one, and only warns (trap; confirmed)
- [R-A3-15](register/A3.md#r-a3-15) 🔴 The stored export manifest no longer holds the node file's statistics, because the later partial re-run overwrote them (trap; confirmed)
- [R-A5-14](register/A5.md#r-a5-14) 🔴 422 repoDB drugs whose graph node is named by its DrugBank number are never matched to the graph (trap; confirmed)
- [R-A6-16](register/A6.md#r-a6-16) 🔴 The A6 coverage file records 1,675 marketed-compound keys reaching the graph, beside a frozen 1,734, and nothing compares them (open question; resolved)
- [R-A7-09](register/A7.md#r-a7-09) 🔴 Two checksums tied to the holdout manifest cannot match later even when nothing is wrong (trap; confirmed)
- [R-A8-11](register/A8.md#r-a8-11) 🔴 The training file itself is not in the repository; its 21,728,106 rows are supported by three stored summaries (missing piece; resolved)
- [R-B-38](register/B.md#r-b-38) 🔴 Without the canonical edge tables, kept out of version control, every evidence path silently gets an empty source list (trap; confirmed)
- [R-C-55](register/C.md#r-c-55) 🔴 The stored result of the Phase C start-up check says PASS about a set-up that was later abandoned (trap; confirmed)
- [R-D-27](register/D.md#r-d-27) 🔴 The embedding model is 'kge' on the command line and in file names but 'kge_rotate' inside the tables (trap; confirmed)
- [R-D-43](register/D.md#r-d-43) 🔴 Error-analysis outputs named in the status document are not stored; its mock rows cannot be rebuilt (missing piece; confirmed)
- [R-D-44](register/D.md#r-d-44) 🔴 The error-analysis script is in the status document's inventory but not under version control (missing piece; deliberate)
- [R-D-45](register/D.md#r-d-45) 🔴 The table comparing all systems was put together by hand; no script writes it (hand step; deliberate)
- [R-E-07](register/E.md#r-e-07) 🔴 The session script tries to restart a model-server container that removes itself when it stops (trap; confirmed)
- [R-E-09](register/E.md#r-e-09) 🔴 The session script reads the served model name from the serve script as unexpanded shell text (trap; confirmed)
- [R-E-10](register/E.md#r-e-10) 🔴 Phase E reads the database password under a different variable name from every other script (trap; confirmed)
- [R-E-11](register/E.md#r-e-11) 🔴 The database password and the model server's key are written into scripts and the README (trap; confirmed)
- [R-E-13](register/E.md#r-e-13) 🔴 On a fresh copy the gate fails until the three trained models and the database folders are rebuilt (trap; deliberate)
- [R-E-37](register/E.md#r-e-37) 🔴 The data-file reader pyarrow is one version lower in the serving environment than in the Phase C lock (not reproducible; confirmed)
- [R-E-38](register/E.md#r-e-38) 🔴 The README gives the torch version with a build tag that the lock files do not carry (document error; confirmed)
- [R-E-53](register/E.md#r-e-53) 🔴 The report is not in the working tree, and the README links it three times (missing piece; confirmed)
- [R-E-64](register/E.md#r-e-64) 🔴 The README says the session script asserts the filtered graph; the script only prints a warning (document error; confirmed)
- [R-E-65](register/E.md#r-e-65) 🔴 The README says data and results folders are kept out of git; many result files are tracked (document error; confirmed)

## All rows, by record

### A0: machine and environment set-up

| row | | step | item | kind | verdict | changes figures | stops a re-run | M12 |
|---|---|---|---|---|---|---|---|---|
| [R-A0-01](register/A0.md#r-a0-01) | 💬 | A0 | Machine set-up, including creating the database container, exists only as hand-typed commands; no script does it | hand step | confirmed | no | yes | A6 |
| [R-A0-02](register/A0.md#r-a0-02) | ⚠ | A0 | The container A0 created was replaced twice later, so A0's command alone does not serve the later phases | trap | confirmed | no | yes | module M05 |
| [R-A0-03](register/A0.md#r-a0-03) | 💬 | A0 | Phase B status document says A0 bound a logs folder to the container; A0 bound only two folders | document error | confirmed | no | no | none |
| [R-A0-04](register/A0.md#r-a0-04) | ⚠ | A0 | First package install was unpinned; exact versions were saved afterwards in a lock file that is in the repository | not reproducible | fixed in the repository | no | no | module M02 |
| [R-A0-05](register/A0.md#r-a0-05) | 💬 | A0 | The record could not tell whether the Python version file was committed; it is in the repository | open question | resolved | no | no | none |
| [R-A0-06](register/A0.md#r-a0-06) | 💬 | A0 | The ignore file has duplicate lines from repeated appends; they are harmless, and it also hides the run logs | trap | confirmed | no | no | none |
| [R-A0-07](register/A0.md#r-a0-07) | ⚠ | A3 | A0's advice to raise the database's memory to 8G before the bulk load was never needed | document error | resolved | no | no | none |
| [R-A0-08](register/A0.md#r-a0-08) | ⚠ | A0 | Two machine notes in A0's hand-off were overtaken: the changing public address and starting Docker by hand | document error | resolved | no | no | none |
| [R-A0-09](register/A0.md#r-a0-09) | ⚠ | A3 | The uniqueness rule offered early in A0 named a property that does not exist; the repository's rule uses the right one | trap | fixed in the repository | no | no | none |
| [R-A0-10](register/A0.md#r-a0-10) | ⚠ | A1 | A0's preview of the next step was wrong on four points, all corrected in A1 and in the stored files | document error | fixed in the repository | no | no | none |
| [R-A0-11](register/A0.md#r-a0-11) | 🔴 | A0 | The database login chosen at A0 is written as a default into eleven tracked scripts, two status documents and the README | trap | confirmed | no | no | C10 |

### A1: download and pin the graph, count it, choose the variant

| row | | step | item | kind | verdict | changes figures | stops a re-run | M12 |
|---|---|---|---|---|---|---|---|---|
| [R-A1-01](register/A1.md#r-a1-01) | 🔴 | A1 | The download script under its plain name is the unpatched first version; the documented command fails with it | trap | confirmed | no | yes | C6 |
| [R-A1-02](register/A1.md#r-a1-02) | 🔴 | A1 | The counting script under its plain name is the superseded first version and would overwrite the stored counts in an older layout | trap | confirmed | no | yes | C6 |
| [R-A1-03](register/A1.md#r-a1-03) | 💬 | A1 | The working download command is in no usage text or guide; one script prints it under the wrong file name | trap | confirmed | no | yes | none |
| [R-A1-04](register/A1.md#r-a1-04) | 💬 | A1 | The download script's change check compares only the release number, not the file fingerprints already recorded | trap | confirmed | no | no | none |
| [R-A1-05](register/A1.md#r-a1-05) | 💬 | A1 | Every successful run of the download script replaces the manifest with only the files of that run | trap | confirmed | no | no | none |
| [R-A1-06](register/A1.md#r-a1-06) | 💬 | A1 | The download script's count of checksum-verified files is really the count of files with no recorded dispute | trap | confirmed | no | no | none |
| [R-A1-07](register/A1.md#r-a1-07) | 💬 | A1 | The dispute audit compares identifiers only, while its closing message says the files agree exactly | trap | confirmed | no | no | none |
| [R-A1-08](register/A1.md#r-a1-08) | 🔴 | A1 | The known-issues notes were committed as a file named docs and later deleted; the errata and upstream-issue drafts never arrived | missing piece | contradicted | no | no | module M00 |
| [R-A1-09](register/A1.md#r-a1-09) | ⚠ | A1 | The bug report for the graph's makers was drafted and never filed, and the draft is not in the repository | open question | confirmed | no | no | none |
| [R-A1-10](register/A1.md#r-a1-10) | ⚠ | A6 | The coverage script written in A1 was never run and is not in the repository; one status list still names it | missing piece | confirmed | no | no | module M02 |
| [R-A1-11](register/A1.md#r-a1-11) | 💬 | A1 | The file that fixes the graph variant was written by hand, from counts produced by a one-off command | hand step | confirmed | no | no | none |
| [R-A1-12](register/A1.md#r-a1-12) | 💬 | A7 | The comparison said to rule out a split by date was never shown run, and no script performs it | open question | cannot be checked here | unknown | no | none |
| [R-A1-13](register/A1.md#r-a1-13) | ⚠ | A2 | A1's notes count 12 edge labels without direction; the stored counts show 13 | document error | contradicted | no | no | module M05 |
| [R-A1-14](register/A1.md#r-a1-14) | ⚠ | A3 | A1 called the 982 drugs outside the main component edgeless; measured later, every one has edges | document error | contradicted | no | no | module M03 |
| [R-A1-15](register/A1.md#r-a1-15) | 💬 | A1 | The status document's list of disease identifier prefixes leaves out six DOID entries | document error | confirmed | no | no | none |
| [R-A1-16](register/A1.md#r-a1-16) | 💬 | A1 | Identifier-prefix counts came from a one-off command; the counting script stores one example per label | hand step | confirmed | no | no | none |
| [R-A1-17](register/A1.md#r-a1-17) | 💬 | A1 | If the data host moves past release 2.0, the download script stops and no script can fetch 2.0 by name | not reproducible | confirmed | unknown | unknown | none |
| [R-A1-18](register/A1.md#r-a1-18) | 💬 | A1 | The record could not see the generated files; the stored ones match every figure it quotes | open question | resolved | no | no | none |

### A1x: corrections merged into the Phase A guide

| row | | step | item | kind | verdict | changes figures | stops a re-run | M12 |
|---|---|---|---|---|---|---|---|---|
| [R-A1x-01](register/A1x.md#r-a1x-01) | 🔴 | - | None of the Phase A how-to guides is in the repository, although the status document sends readers to them | missing piece | confirmed | no | yes | module M00 |
| [R-A1x-02](register/A1x.md#r-a1x-02) | 💬 | A1 | The merged guide describes the download script's manifest and change check in ways the script does not match | document error | confirmed | no | no | none |
| [R-A1x-03](register/A1x.md#r-a1x-03) | 💬 | A7 | The merged guide lists five answer-revealing edge kinds in one section and seven in another; the repository uses seven | document error | resolved | no | no | none |
| [R-A1x-04](register/A1x.md#r-a1x-04) | ⚠ | - | The merged guide carries forward statements that later steps overturned; the scripts follow the corrected forms | document error | fixed in the repository | no | no | none |

### A2: one fixed table layout; pin the two outside sources; freeze the join keys

| row | | step | item | kind | verdict | changes figures | stops a re-run | M12 |
|---|---|---|---|---|---|---|---|---|
| [R-A2-01](register/A2.md#r-a2-01) | 💬 | A2 | An older copy of the source-policy script sits beside the current one under a _2 name | trap | confirmed | no | yes | C6 |
| [R-A2-02](register/A2.md#r-a2-02) | 💬 | A2 | The check of graph totals against the census reads the block for the older published release and passes anyway | trap | confirmed | no | no | none |
| [R-A2-03](register/A2.md#r-a2-03) | ⚠ | A6 | The frozen keys file says 719 repoDB diseases are found in the graph; later steps use 717 | document error | confirmed | no | no | module M03 |
| [R-A2-04](register/A2.md#r-a2-04) | 🔴 | A6 | The keys file says cross-references add no repoDB disease, yet the two extra diseases can only come from them | document error | contradicted | unknown | no | none |
| [R-A2-05](register/A2.md#r-a2-05) | 🔴 | A5 | The key probe prints its disease match counts but stores neither; its count with cross-reference codes is in no file | missing piece | confirmed | no | no | none |
| [R-A2-06](register/A2.md#r-a2-06) | 💬 | A4 | The command that records the fingerprints of the two Broad files is in no script | hand step | confirmed | no | no | none |
| [R-A2-07](register/A2.md#r-a2-07) | 💬 | A5 | repoDB is fetched by a button on a web page and recorded by a one-off command; its fingerprint was unknown | hand step | confirmed | no | no | none |
| [R-A2-08](register/A2.md#r-a2-08) | ⚠ | A4 | The Broad and repoDB source files are stored in the repository, against the project's note to ship a download script | document error | confirmed | no | no | B15 |
| [R-A2-09](register/A2.md#r-a2-09) | ⚠ | A4 | The joined Broad compound table must be rebuilt before step A4; the script that builds it is named for A4 | missing piece | deliberate | no | no | A6 |
| [R-A2-10](register/A2.md#r-a2-10) | 💬 | A6 | Three A2 steps left no output in the chat; the stored files show the key freeze and both recordings ran | open question | resolved | no | no | none |
| [R-A2-11](register/A2.md#r-a2-11) | 💬 | A2 | The miniature test dataset builder is in scripts/, not in the tests/ folder the re-run recipe names | missing piece | contradicted | no | no | none |
| [R-A2-12](register/A2.md#r-a2-12) | ⚠ | A2 | Two A2 scripts and the status document's script list still point to a coverage script that was retired and never existed here | document error | confirmed | no | no | C18 |
| [R-A2-13](register/A2.md#r-a2-13) | 💬 | A2 | The A2 decision file calls the direction-free edge column edge_key; the column is endpoint_key | document error | confirmed | no | no | none |
| [R-A2-14](register/A2.md#r-a2-14) | ⚠ | A2 | Identifiers with no colon or underscore get an empty prefix column, which covers all ChEMBL drugs and Ensembl genes | trap | confirmed | no | no | none |
| [R-A2-15](register/A2.md#r-a2-15) | ⚠ | A2 | The statement that the description field is empty on all 190,531 nodes was never shown, and a stored file points against it | document error | cannot be checked here | unknown | no | none |
| [R-A2-16](register/A2.md#r-a2-16) | ⚠ | A2 | The A2 loaders now read the real layout of the A1 files and stop when the fingerprint audit is missing | trap | fixed in the repository | no | no | none |
| [R-A2-17](register/A2.md#r-a2-17) | ⚠ | A2 | Edge evidence lists are decoded with a fixed layout, not one guessed from the first 2,000 rows | trap | fixed in the repository | no | no | none |
| [R-A2-18](register/A2.md#r-a2-18) | ⚠ | A2 | The layout of the cross-reference field is now measured for each node type | trap | fixed in the repository | no | no | none |
| [R-A2-19](register/A2.md#r-a2-19) | ⚠ | A2 | Property fields of nodes are now listed from every row, so disease cross-references are carried over | trap | fixed in the repository | no | no | none |
| [R-A2-20](register/A2.md#r-a2-20) | ⚠ | A2 | The gate on undirected connection types now reads the census; the script's heading still says exactly 12 | trap | fixed in the repository | no | no | C18 |
| [R-A2-21](register/A2.md#r-a2-21) | ⚠ | A2 | Cross-references written as web addresses now take their vocabulary from the address path | trap | fixed in the repository | no | no | none |
| [R-A2-22](register/A2.md#r-a2-22) | 💬 | A4 | Broad header lines padded with tabs no longer make the two files look like different versions | trap | fixed in the repository | no | no | none |
| [R-A2-23](register/A2.md#r-a2-23) | ⚠ | A5 | Marketed Broad compounds are counted once per compound, and the join checks its row count | trap | fixed in the repository | no | no | none |
| [R-A2-24](register/A2.md#r-a2-24) | ⚠ | A5 | The probe no longer labels every short number a PubChem identifier | trap | fixed in the repository | no | no | none |
| [R-A2-25](register/A2.md#r-a2-25) | ⚠ | A6 | The count of disease nodes without any code treats a missing cross-reference list as empty | trap | fixed in the repository | no | no | none |
| [R-A2-26](register/A2.md#r-a2-26) | 💬 | A2 | The A2 decision file and the frozen keys file get a new time stamp on every run, so their fingerprints change | not reproducible | confirmed | no | no | none |
| [R-A2-27](register/A2.md#r-a2-27) | 💬 | A4 | The fetch time stored for the Broad and repoDB files is when they were recorded, not when they were downloaded | document error | confirmed | no | no | none |
| [R-A2-28](register/A2.md#r-a2-28) | 💬 | - | The A2 handover, the known-issues notes, the how-to corrections file and the Phase A guide are not in the repository | missing piece | confirmed | no | no | none |
| [R-A2-29](register/A2.md#r-a2-29) | 💬 | A5 | The probe's usage text and the chat's recording command name Broad files that do not exist under those names | document error | confirmed | no | yes | none |
| [R-A2-30](register/A2.md#r-a2-30) | ⚠ | A4 | Broad has 7,540 compounds; the chat's 7,236 is the number with a structure key, and its 304 mixes two things | document error | resolved | no | no | module M03 |
| [R-A2-31](register/A2.md#r-a2-31) | 🔴 | A2 | A warning in the node script tells the user to raise an option that does not affect nodes | document error | confirmed | no | no | none |
| [R-A2-32](register/A2.md#r-a2-32) | 💬 | A6 | The frozen keys file still marks as open four matching rules that step A6 later settled | document error | confirmed | no | no | none |
| [R-A2-33](register/A2.md#r-a2-33) | 🔴 | A4 | The Broad join compares only the internal file date with the recorded one, and only warns | trap | confirmed | no | no | none |
| [R-A2-34](register/A2.md#r-a2-34) | 💬 | A5 | The probe's table of identifier kinds on drug nodes comes from the first 4,000 nodes only | trap | confirmed | no | no | none |

### A3: load the graph into the graph database

| row | | step | item | kind | verdict | changes figures | stops a re-run | M12 |
|---|---|---|---|---|---|---|---|---|
| [R-A3-01](register/A3.md#r-a3-01) | ⚠ | A3 | The script that lists nodes outside the graph's main body cannot find its input file unless told where it is | trap | confirmed | no | yes | none |
| [R-A3-02](register/A3.md#r-a3-02) | ⚠ | A3 | The database's import folder must be handed back to the user by hand before every export and every import | hand step | confirmed | no | yes | module M05 |
| [R-A3-03](register/A3.md#r-a3-03) | ⚠ | A3 | Both A3 scripts now explain a folder-ownership failure instead of failing with a raw error | trap | fixed in the repository | no | no | module M05 |
| [R-A3-04](register/A3.md#r-a3-04) | 💬 | A3 | No script creates the database container; the command to create it exists only in the chat records | hand step | confirmed | no | yes | A6 |
| [R-A3-05](register/A3.md#r-a3-05) | 💬 | A3 | The import uses a database image name that can point to a newer version on another day | not reproducible | confirmed | unknown | no | none |
| [R-A3-06](register/A3.md#r-a3-06) | ⚠ | A3 | Whether the database container restarts by itself after a machine restart was never settled | hand step | cannot be checked here | no | no | module M05 |
| [R-A3-07](register/A3.md#r-a3-07) | 💬 | A3 | The import script stops the database with the default ten-second wait, shorter than the record recommends | trap | confirmed | no | no | module M05 |
| [R-A3-08](register/A3.md#r-a3-08) | ⚠ | A3 | The two relationship indexes that stopped the first import are gone from the index script | trap | fixed in the repository | no | no | none |
| [R-A3-09](register/A3.md#r-a3-09) | 💬 | A3 | The import script's 'verification FAILED' message can never be printed | trap | confirmed | no | no | none |
| [R-A3-10](register/A3.md#r-a3-10) | ⚠ | A3 | The export script reads its expected totals from the census file's per-variant block, which only one of two census scripts writes | trap | fixed in the repository | no | yes | C6 |
| [R-A3-11](register/A3.md#r-a3-11) | ⚠ | A3 | The checksum helper now accepts a file path given as text | trap | fixed in the repository | no | no | none |
| [R-A3-12](register/A3.md#r-a3-12) | 💬 | A3 | The index script still builds an index on a node field that is empty for four nodes in ten | trap | confirmed | no | no | none |
| [R-A3-13](register/A3.md#r-a3-13) | 💬 | A3 | Two A3 scripts still call the 982 off-main-body drugs 'edgeless', which the same chat disproved | document error | confirmed | no | no | none |
| [R-A3-14](register/A3.md#r-a3-14) | 💬 | A3 | The A3 decisions file keeps three reasons the chat later overturned, and lists five marker fields where eight are written | document error | confirmed | no | no | none |
| [R-A3-15](register/A3.md#r-a3-15) | 🔴 | A3 Step 5 | The stored export manifest no longer holds the node file's statistics, because the later partial re-run overwrote them | trap | confirmed | no | no | none |
| [R-A3-16](register/A3.md#r-a3-16) | 💬 | A3 Step 5 | The reload of the graph without answer-revealing edges happened on 26 July 2026, not 27 July as the status document says | document error | confirmed | no | no | none |
| [R-A3-17](register/A3.md#r-a3-17) | 💬 | - | The runbook, the handover and the known-issues document written in the chats are not in the repository | missing piece | confirmed | no | no | none |
| [R-A3-18](register/A3.md#r-a3-18) | 💬 | A3 | The import time is given as 49 seconds in the status document and 52 seconds in the only visible output | document error | cannot be checked here | no | no | none |
| [R-A3-19](register/A3.md#r-a3-19) | ⚠ | A3 | Counting every node in the database gives 190,532, one more than the graph's 190,531, because of a marker node | trap | confirmed | no | no | module M05 |
| [R-A3-20](register/A3.md#r-a3-20) | 💬 | A3 | The measurements behind four A3 corrections were made with one-off commands that no script repeats | hand step | confirmed | no | no | none |
| [R-A3-21](register/A3.md#r-a3-21) | 💬 | A3 | The last version of the import script never ran in the A3 chat; its later run left no output | open question | cannot be checked here | no | unknown | none |

### A4: the list of candidate drugs

| row | | step | item | kind | verdict | changes figures | stops a re-run | M12 |
|---|---|---|---|---|---|---|---|---|
| [R-A4-01](register/A4.md#r-a4-01) | ⚠ | A4 | The candidate-list script needs a Broad table that a fresh copy does not have; it must be rebuilt first | trap | fixed in the repository | no | yes | A6 |
| [R-A4-02](register/A4.md#r-a4-02) | ⚠ | A4 | The Broad join script in the repository is the original from step A2, not the faulty rewrite made in this chat | trap | fixed in the repository | no | no | none |
| [R-A4-03](register/A4.md#r-a4-03) | ⚠ | A4 | The crash from a column selected twice in the salt-form matching is fixed in the repository copy | trap | fixed in the repository | no | no | none |
| [R-A4-04](register/A4.md#r-a4-04) | ⚠ | A4 | An argument the installed Polars does not accept was added to silence a warning, then taken out again | trap | fixed in the repository | no | no | none |
| [R-A4-05](register/A4.md#r-a4-05) | 💬 | A4 | The last version of the candidate-list script was never shown running; the stored figures are from the version before | open question | cannot be checked here | no | unknown | none |
| [R-A4-06](register/A4.md#r-a4-06) | 💬 | A4 | The status document blames the wrong Polars call for two warnings the script still prints | document error | cannot be checked here | no | no | none |
| [R-A4-07](register/A4.md#r-a4-07) | ⚠ | A4 | Of the 34 'collision groups' of drugs sharing a chemical key, only 19 involve two different graph nodes | document error | resolved | no | no | module M03 |
| [R-A4-08](register/A4.md#r-a4-08) | 💬 | A4 | The count of 984 marketed Broad compounds with no graph node is typed into the script, not measured | trap | confirmed | no | no | C18 |
| [R-A4-09](register/A4.md#r-a4-09) | 💬 | A4 | The A4 manifest still calls the rule for choosing among same-key drug nodes provisional, though step A6 ratified it | document error | confirmed | unknown | no | module M03 |
| [R-A4-10](register/A4.md#r-a4-10) | 💬 | A4 | 'One graph node per compound' is not enforced: two Broad compounds each keep two nodes in the candidate list | document error | confirmed | unknown | no | none |
| [R-A4-11](register/A4.md#r-a4-11) | 💬 | A4 | When several Broad compounds reach one graph node, the candidate list keeps one name, chosen by row order | trap | confirmed | no | no | none |
| [R-A4-12](register/A4.md#r-a4-12) | 💬 | A4 | How 1,734 mapped compounds become 1,713 and then 1,700 nodes was not shown by the run; the stored files show it | open question | resolved | no | no | module M03 |
| [R-A4-13](register/A4.md#r-a4-13) | 💬 | A4 | The figure 16,015 'drug-target edges' is a count of table rows that includes names matching no gene | document error | cannot be checked here | no | no | none |
| [R-A4-14](register/A4.md#r-a4-14) | ⚠ | A4 | The retry of 66 unmatched drug-target names against alternative gene names was described and never built | missing piece | confirmed | unknown | no | none |
| [R-A4-15](register/A4.md#r-a4-15) | 💬 | A4 | The 345 drugs counted as 'approved by Broad but not by the graph' leave out 70 drugs whose approval flag is empty | document error | resolved | no | no | none |
| [R-A4-16](register/A4.md#r-a4-16) | ⚠ | A4 | The Broad file has 7,540 compounds; 7,236 is the number that have a chemical key | document error | fixed in the repository | no | no | module M03 |
| [R-A4-17](register/A4.md#r-a4-17) | ⚠ | A4 | The project's note says to ship a download script for the Broad files, not the files; the repository does the opposite | missing piece | confirmed | no | no | B15 |

### A5: the answer list from repoDB, and how much of it the graph already holds

| row | | step | item | kind | verdict | changes figures | stops a re-run | M12 |
|---|---|---|---|---|---|---|---|---|
| [R-A5-01](register/A5.md#r-a5-01) | 💬 | A5 | The status document says all 614 mixed-outcome pairs count as positive; 243 of them are negatives | document error | resolved | no | no | B8 |
| [R-A5-02](register/A5.md#r-a5-02) | 💬 | A5 | The script's warning and the status document name the wrong script as the origin of the frozen 719 | document error | confirmed | no | no | none |
| [R-A5-03](register/A5.md#r-a5-03) | ⚠ | A5 | A re-run of the answer-list script still compares against the old 719 and prints a fixed warning | trap | confirmed | no | no | module M03 |
| [R-A5-04](register/A5.md#r-a5-04) | ⚠ | A5 | The three corrections from the failed A5 runs are all in the repository copy of the script | trap | fixed in the repository | no | no | none |
| [R-A5-05](register/A5.md#r-a5-05) | ⚠ | A5 | The 94.5% overlap figure and its 217 independent positives were counted before duplicate disease nodes were merged | trap | confirmed | yes | no | module M04 |
| [R-A5-06](register/A5.md#r-a5-06) | 💬 | A5 | The count of 3,713 DrugCentral-sourced matches is taken over edge rows without a test that rows equal pairs | open question | confirmed | no | no | module M04 |
| [R-A5-07](register/A5.md#r-a5-07) | 💬 | A5 | The one-way check of DrugBank numbers on drug nodes is settled: the mapping is one-to-one both ways | open question | resolved | no | no | none |
| [R-A5-08](register/A5.md#r-a5-08) | 💬 | A5 | A5 never counted usable negatives or compared negatives with the graph; the stored table gives 1,425 | open question | resolved | no | no | none |
| [R-A5-09](register/A5.md#r-a5-09) | 💬 | A5 | Percentages and a step number printed by the answer-list script are typed text, not computed | trap | confirmed | no | no | C18 |
| [R-A5-10](register/A5.md#r-a5-10) | 💬 | A5 | The status document ties a library warning to a function the A5 and A6 scripts never call | document error | confirmed | no | no | none |
| [R-A5-11](register/A5.md#r-a5-11) | 💬 | A5 | The A5 guide, the Phase A guide and the known-issues document named by the status document are not in the repository | missing piece | confirmed | no | no | none |
| [R-A5-12](register/A5.md#r-a5-12) | 💬 | A5 | No check compares repoDB's row counts per trial outcome with the pinned record; they do match | trap | resolved | no | no | none |
| [R-A5-13](register/A5.md#r-a5-13) | 💬 | A5 | The disease column has one name in A5's table and another in the test-set files; A7 accepts both | trap | resolved | no | no | none |
| [R-A5-14](register/A5.md#r-a5-14) | 🔴 | A5 | 422 repoDB drugs whose graph node is named by its DrugBank number are never matched to the graph | trap | confirmed | yes | no | none |

### A6: identifier translation tables and the rules for merging duplicate nodes

| row | | step | item | kind | verdict | changes figures | stops a re-run | M12 |
|---|---|---|---|---|---|---|---|---|
| [R-A6-01](register/A6.md#r-a6-01) | 💬 | A6 | Running the first A6 script again on its own wipes what the later A6 scripts wrote into the decisions file | trap | confirmed | no | yes | none |
| [R-A6-02](register/A6.md#r-a6-02) | ⚠ | A6 | The first A6 script still prints a green 'ratified ... OK' line for 19 of 49 and records a ratified status | trap | confirmed | no | no | none |
| [R-A6-03](register/A6.md#r-a6-03) | ⚠ | A4 | The three counts 34, 49 and 19 for shared-structure drug groups are explained by A4's stored file | document error | resolved | no | no | module M03 |
| [R-A6-04](register/A6.md#r-a6-04) | ⚠ | A6 | The gap between 69 and 75 shared-structure drug groups is six pairs whose two nodes have different names | open question | resolved | no | no | module M03 |
| [R-A6-05](register/A6.md#r-a6-05) | 💬 | A6 | The rule that prefers nodes inside the main connected part exists only in the checking script | trap | confirmed | no | no | module M03 |
| [R-A6-06](register/A6.md#r-a6-06) | 💬 | A6 | The status document places a 'ratified' field in the A6 decisions file; the field is in A4's file and says provisional | document error | confirmed | no | no | module M03 |
| [R-A6-07](register/A6.md#r-a6-07) | 💬 | A6 | The ratification script can print RATIFIED when some groups were neither confirmed nor refuted | trap | confirmed | no | no | none |
| [R-A6-08](register/A6.md#r-a6-08) | 💬 | A6 | The ratification script's last-resort rebuild calls the A4 script with an option that script does not accept | trap | confirmed | no | no | C18 |
| [R-A6-09](register/A6.md#r-a6-09) | 💬 | A6 | No script outside A6 reads the table of chosen drug nodes | open question | resolved | no | no | module M03 |
| [R-A6-10](register/A6.md#r-a6-10) | 💬 | A6 | The A6 checks compare against typed numbers and none looks at ratification, yet the script ends with 'A6 complete' | trap | confirmed | no | no | C18 |
| [R-A6-11](register/A6.md#r-a6-11) | 💬 | A6 | The status document lists the old 719 twice among superseded beliefs, with two different explanations | document error | confirmed | no | no | none |
| [R-A6-12](register/A6.md#r-a6-12) | 💬 | A6 | The A5 and A6 scripts spell the DrugBank number pattern differently; on the stored data it makes no difference | trap | resolved | no | no | none |
| [R-A6-13](register/A6.md#r-a6-13) | 💬 | A6 | Which Broad name a drug node gets is not fixed when several compounds share a structure key | not reproducible | confirmed | no | no | none |
| [R-A6-14](register/A6.md#r-a6-14) | 💬 | A6 | The disease identifier table holds 9 nodes from non-disease vocabularies, not the 'about 11' the status document gives | document error | resolved | no | no | none |
| [R-A6-15](register/A6.md#r-a6-15) | 💬 | A6 | The 21 disease codes on several nodes include one on three nodes, and most are not EFO-plus-MONDO pairs | document error | resolved | no | no | B17 |
| [R-A6-16](register/A6.md#r-a6-16) | 🔴 | A6 | The A6 coverage file records 1,675 marketed-compound keys reaching the graph, beside a frozen 1,734, and nothing compares them | open question | resolved | no | no | none |
| [R-A6-17](register/A6.md#r-a6-17) | 💬 | A6 | The A6 scripts define file names they never read, and the frozen keys file is opened by none of them | trap | confirmed | no | no | none |
| [R-A6-18](register/A6.md#r-a6-18) | 💬 | A6 | The A6 guide named in the status document's inventory is not in the repository | missing piece | confirmed | no | no | none |

### A7: answer-revealing edges, the held-out test pairs, the reload without them

| row | | step | item | kind | verdict | changes figures | stops a re-run | M12 |
|---|---|---|---|---|---|---|---|---|
| [R-A7-01](register/A7.md#r-a7-01) | 💬 | A7 | A re-run with the same seed gives a different random split, with the same row counts | not reproducible | confirmed | yes | yes | none |
| [R-A7-02](register/A7.md#r-a7-02) | 💬 | A7 | The list of known treatments to hide at prediction time leaves out the disease-cold test pairs only | trap | confirmed | no | no | C14 |
| [R-A7-03](register/A7.md#r-a7-03) | ⚠ | A7 | The gate that stopped the first run now counts positives before merging duplicate disease nodes | trap | fixed in the repository | no | no | none |
| [R-A7-04](register/A7.md#r-a7-04) | 💬 | A7 | Expected counts are typed into the A7 scripts and copied from there into the decisions file | trap | confirmed | no | no | C18 |
| [R-A7-05](register/A7.md#r-a7-05) | 💬 | A7 | The check behind "fully attributable to the 21 codes" can never fail and skips the negatives | trap | confirmed | no | no | none |
| [R-A7-06](register/A7.md#r-a7-06) | 💬 | A7 | The disease merge is recorded as by disease code but is done by node; a leftover table is unused | document error | confirmed | no | no | none |
| [R-A7-07](register/A7.md#r-a7-07) | 💬 | A7 | The A7 gate reads only the disease-cold files and checks neither split sizes nor most of the negatives | trap | confirmed | no | no | module M04 |
| [R-A7-08](register/A7.md#r-a7-08) | 💬 | A7 | The holdout manifest takes in six earlier manifests, all found; A4, A5 and the A6 decisions file are not among them | open question | resolved | no | no | none |
| [R-A7-09](register/A7.md#r-a7-09) | 🔴 | A7 | Two checksums tied to the holdout manifest cannot match later even when nothing is wrong | trap | confirmed | no | no | none |
| [R-A7-10](register/A7.md#r-a7-10) | 💬 | A7 | Files added to the holdout folder after A7 are not covered by its manifest | trap | confirmed | no | no | none |
| [R-A7-11](register/A7.md#r-a7-11) | 💬 | A7 | The file of holdout positives on edgeless drugs has 15 rows on 13 drugs, not "13 rows" | document error | confirmed | no | no | B17 |
| [R-A7-12](register/A7.md#r-a7-12) | 💬 | A7 | The status document dates A7 and the filtered reload a day late; the stored files say 2026-07-26 | document error | confirmed | no | no | none |
| [R-A7-13](register/A7.md#r-a7-13) | ⚠ | A7 / A8 pre-flight | The abandoned path-search script is still in the repository, in a form older than the chat's last edit | trap | confirmed | no | no | module M04 |
| [R-A7-14](register/A7.md#r-a7-14) | 💬 | A3 Step 5 | The printed output of the filtered load was never stored; its counts rest on a reply and the status document | missing piece | cannot be checked here | no | no | none |
| [R-A7-15](register/A7.md#r-a7-15) | ⚠ | A3 Step 5 | The filtered emit needs a hand command first and the node file left by the full import | hand step | confirmed | no | no | none |
| [R-A7-16](register/A7.md#r-a7-16) | 💬 | A7 | A7 and the edgeless check cannot run from a fresh copy until the cleaned graph is rebuilt | missing piece | deliberate | no | yes | A6 |
| [R-A7-17](register/A7.md#r-a7-17) | ⚠ | A7 | The negative counts 319 and 323 doubted by the Phase D status document are the frozen A7 files | open question | resolved | no | no | C8 |
| [R-A7-18](register/A7.md#r-a7-18) | 💬 | A7 | Twenty-one disease codes give 22 alternate nodes because one code sits on three nodes | open question | resolved | no | no | B17 |
| [R-A7-19](register/A7.md#r-a7-19) | 💬 | A7 | The count of known treatments before subtraction, never printed, is 57,560; 751 of 784 headline positives were graph edges | open question | resolved | no | no | none |
| [R-A7-20](register/A7.md#r-a7-20) | 💬 | A7 | The column okg_dis_id becomes okg_disease_id inside the script that cuts the holdout | open question | resolved | no | no | none |
| [R-A7-21](register/A7.md#r-a7-21) | 💬 | A7 | No script outside A6 reads the table of chosen drug nodes | open question | resolved | no | no | none |
| [R-A7-22](register/A7.md#r-a7-22) | 💬 | A7 | The A7 how-to and how-to v2 named by the status document are not in the repository | missing piece | confirmed | no | no | none |
| [R-A7-23](register/A7.md#r-a7-23) | 💬 | A7 | The calls behind two library warnings are unchanged; the status note blames a different call | trap | confirmed | no | no | none |

### A8: training facts for the embedding model; which drugs can reach a disease

| row | | step | item | kind | verdict | changes figures | stops a re-run | M12 |
|---|---|---|---|---|---|---|---|---|
| [R-A8-01](register/A8.md#r-a8-01) | 💬 | A8 | One of the five checks on the training file can never fail: it looks for a spelling the file does not use | trap | confirmed | no | yes | C4 |
| [R-A8-02](register/A8.md#r-a8-02) | 💬 | A8 | The expected counts are typed into the three scripts instead of being read from the record files of earlier steps | trap | confirmed | no | no | C18 |
| [R-A8-03](register/A8.md#r-a8-03) | 💬 | A8 | The status document's example of a relation name uses the database's spelling, not the spelling in the training file | document error | confirmed | no | no | module M05 |
| [R-A8-04](register/A8.md#r-a8-04) | 💬 | A8 | The step's decisions file does not hold the list of two-way edge labels that the status document says it holds | document error | confirmed | no | no | B17 |
| [R-A8-05](register/A8.md#r-a8-05) | 💬 | A8 | The record file of the training file holds no fingerprints of the 27 edge tables it was built from | document error | confirmed | no | no | none |
| [R-A8-06](register/A8.md#r-a8-06) | 💬 | A8 | The three files that say which drugs can reach a disease have no fingerprint in any record file | missing piece | confirmed | no | no | none |
| [R-A8-07](register/A8.md#r-a8-07) | ⚠ | A8 | The database container must be replaced by hand with one that loads the graph-analysis add-on before reachability can run | hand step | confirmed | no | yes | A6 |
| [R-A8-08](register/A8.md#r-a8-08) | 💬 | A8 | The status document says the step's own guide was corrected; the guide was never corrected and is not in the repository | document error | confirmed | no | no | none |
| [R-A8-09](register/A8.md#r-a8-09) | ⚠ | A8 | The reachability script first given in the chat was an unrunnable excerpt; the repository holds the complete script | missing piece | fixed in the repository | no | no | none |
| [R-A8-10](register/A8.md#r-a8-10) | 💬 | A8 | Neither script of this step runs from a fresh copy: the inputs are in a folder kept out of version control | trap | confirmed | no | yes | A6 |
| [R-A8-11](register/A8.md#r-a8-11) | 🔴 | A8 | The training file itself is not in the repository; its 21,728,106 rows are supported by three stored summaries | missing piece | resolved | no | no | A6 |
| [R-A8-12](register/A8.md#r-a8-12) | 💬 | A8 | The stored reachability files match every figure in the records and give the split of the 135 never measured in the chat | open question | resolved | no | no | none |
| [R-A8-13](register/A8.md#r-a8-13) | 💬 | A8 | The per-split figures 23, 16 and 20 count unreachable drugs, not test pairs; the pairs are 28, 32 and 22 | document error | confirmed | yes | no | module M06 |
| [R-A8-14](register/A8.md#r-a8-14) | 💬 | A8 | Drugs with no edge were never counted for two of the three splits; the stored list gives 13, 9 and 15 | open question | resolved | no | no | none |
| [R-A8-15](register/A8.md#r-a8-15) | 💬 | A8 | The earlier list of held-out drugs with no edge is described as 13 rows; the file has 15 rows for 13 drugs | document error | confirmed | no | no | B17 |
| [R-A8-16](register/A8.md#r-a8-16) | 💬 | A8 | An abandoned shell script for the same measurement is still in the scripts folder and invites being run | trap | confirmed | no | yes | B16 |
| [R-A8-17](register/A8.md#r-a8-17) | 💬 | A8 | A small checking script for the reachability summary has its expected values for two splits swapped | trap | confirmed | no | yes | module M06 |
| [R-A8-18](register/A8.md#r-a8-18) | 💬 | A8 | The status document gives no order of commands for this step, and its next-steps section still treats it as not done | document error | confirmed | no | yes | none |
| [R-A8-19](register/A8.md#r-a8-19) | ⚠ | A8 | The older guide's sample code would have written plain relation names; the repository script writes the combined form | trap | fixed in the repository | no | no | none |
| [R-A8-20](register/A8.md#r-a8-20) | 💬 | A8 | The status document explains the database's one extra node without a query and cites the wrong decision for it | document error | confirmed | no | no | module M05 |
| [R-A8-21](register/A8.md#r-a8-21) | 💬 | A8 | Three statements about the reachability result in the status document rest on no measurement | document error | confirmed | no | no | none |
| [R-A8-22](register/A8.md#r-a8-22) | 💬 | A8 | Edges from a node to itself were dropped without looking at their kinds, and identifiers were never checked for tab characters | open question | cannot be checked here | unknown | no | none |
| [R-A8-23](register/A8.md#r-a8-23) | 💬 | A8 | The figure 217 is quoted as the size of the main test group, but it was counted before any split | document error | confirmed | no | no | module M04 |
| [R-A8-24](register/A8.md#r-a8-24) | ⚠ | A8 | The reachability run prints a deprecation notice from the add-on that is not an error | trap | confirmed | no | no | none |
| [R-A8-25](register/A8.md#r-a8-25) | 💬 | A8 | The checks of the database that the chat suggested doing by hand before the run are done by the script itself | hand step | fixed in the repository | no | no | none |

### A8x: A8's results appended to the Phase A status document

| row | | step | item | kind | verdict | changes figures | stops a re-run | M12 |
|---|---|---|---|---|---|---|---|---|
| [R-A8x-01](register/A8x.md#r-a8x-01) | 💬 | A8 | The status document in the repository is not the one this chat produced; it is a merged version of unknown authorship | missing piece | confirmed | no | no | none |
| [R-A8x-02](register/A8x.md#r-a8x-02) | 💬 | A8 | A sentence in the status document says it replaces an earlier note that the document does not contain | document error | confirmed | no | no | none |
| [R-A8x-03](register/A8x.md#r-a8x-03) | 💬 | A8 | The change log dates step A8 one day before the step that came before it | document error | confirmed | no | no | none |
| [R-A8x-04](register/A8x.md#r-a8x-04) | 💬 | A8 | The A8 decisions and corrections use their own numbering, and the correction numbers repeat in the other status documents | trap | confirmed | no | no | none |

### B: retrieval: name linking, path search, ranking, the tool interface, its evaluation

| row | | step | item | kind | verdict | changes figures | stops a re-run | M12 |
|---|---|---|---|---|---|---|---|---|
| [R-B-01](register/B.md#r-b-01) | ⚠ | B3 | A missing search-settings file makes the search return no drugs without any error | trap | confirmed | no | no | C1 |
| [R-B-02](register/B.md#r-b-02) | 💬 | B3 | Re-running the connection-type discovery script erases the edge counts the ranking needs | trap | confirmed | no | yes | C15 |
| [R-B-03](register/B.md#r-b-03) | ⚠ | B3 | The date-time crash in the connection-type discovery script is fixed in the repository copy | trap | fixed in the repository | no | no | none |
| [R-B-04](register/B.md#r-b-04) | 💬 | B7 | The script that counts the hard test pairs reads one split only | hand step | confirmed | no | yes | module M07 |
| [R-B-05](register/B.md#r-b-05) | 💬 | B7 | The two counts of hard test pairs (38/33/26 and 38/31/24) differ for two exact reasons | open question | resolved | yes | no | B5 |
| [R-B-06](register/B.md#r-b-06) | ⚠ | B3 | The database container with the path-search add-on was made by hand; no script or project document holds the command | hand step | confirmed | no | yes | A6 |
| [R-B-07](register/B.md#r-b-07) | 💬 | B3 | The status document's cause for the failed add-on install does not fit the evidence, which points to a version mismatch | document error | cannot be checked here | no | yes | none |
| [R-B-08](register/B.md#r-b-08) | 💬 | B3 | The final container set-up drops the add-on that the Phase A reachability script needs | open question | cannot be checked here | no | unknown | none |
| [R-B-09](register/B.md#r-b-09) | ⚠ | B3 | Three-step path search timed out, so the stored settings use two steps; the script's own default is still three | trap | confirmed | yes | no | module M07 |
| [R-B-10](register/B.md#r-b-10) | 💬 | B3 | The reason given for ruling out three-step search, that dense diseases are the majority, is not what the count shows | document error | confirmed | unknown | no | none |
| [R-B-11](register/B.md#r-b-11) | ⚠ | B7 | The evaluation script now carries on after a failed disease, but counts any error as an empty result | trap | fixed in the repository | no | no | none |
| [R-B-12](register/B.md#r-b-12) | ⚠ | B4 | A path's rarity score takes its rarest connection, not the average; the fix is in the repository | trap | fixed in the repository | no | no | none |
| [R-B-13](register/B.md#r-b-13) | ⚠ | B3 | Three of the 27 connection types in the search settings can never lie on a two-step path | trap | confirmed | no | no | none |
| [R-B-14](register/B.md#r-b-14) | 💬 | B5 | The check of the output against its schema was a one-off; no script runs it and the install script lacks the package | hand step | confirmed | no | no | B2 |
| [R-B-15](register/B.md#r-b-15) | 💬 | B0 | The install script still re-installs the deep-learning library on a line of its own, which the chat advised skipping | trap | confirmed | no | unknown | none |
| [R-B-16](register/B.md#r-b-16) | 💬 | B2 | The name matcher has no rule for equal scores, so which of two twin disease nodes it returns depends on row order | trap | confirmed | unknown | no | none |
| [R-B-17](register/B.md#r-b-17) | 💬 | B1 | The name dictionary's row order is not fixed, and the search index is built in that order | not reproducible | confirmed | unknown | no | none |
| [R-B-18](register/B.md#r-b-18) | 💬 | B2 | The name-matching index is not in the repository, and rebuilding it downloads a model by name with no fixed version | not reproducible | confirmed | unknown | no | A6 |
| [R-B-19](register/B.md#r-b-19) | 💬 | B3 | The 500-path cap is applied before drugs outside the candidate list are dropped, so busy diseases get a cut-short pool | trap | confirmed | yes | no | C13 |
| [R-B-20](register/B.md#r-b-20) | 💬 | B3 | Over-connected nodes are found by counting all connection types, including ones the search never walks | trap | confirmed | yes | no | none |
| [R-B-21](register/B.md#r-b-21) | 💬 | B4 | The rarity scale covers all 57 counted connection types, removed ones included, and rates drug-handling links above drug targets | trap | confirmed | no | no | none |
| [R-B-22](register/B.md#r-b-22) | ⚠ | B4 | One set of ranking weights, chosen by looking at one disease, is used for all three test splits | trap | confirmed | yes | no | module M07 |
| [R-B-23](register/B.md#r-b-23) | 💬 | B5 | Evidence triples are written in walking order, not in the direction of the connection, and the direction data is unused | trap | confirmed | unknown | no | none |
| [R-B-24](register/B.md#r-b-24) | 💬 | B5 | Four evidence phrases for drug-handling proteins read the wrong way round | trap | confirmed | unknown | no | none |
| [R-B-25](register/B.md#r-b-25) | 💬 | B6 | The retrieval tool discards what the name matcher found, and the combined tool writes no log line | trap | confirmed | no | no | none |
| [R-B-26](register/B.md#r-b-26) | 💬 | B7 | The retrieval evaluation bypasses the name matcher and the tools, and cannot tell why a true drug was missed | trap | confirmed | unknown | no | none |
| [R-B-27](register/B.md#r-b-27) | 💬 | B7 | The zero score on never-in-graph test pairs rests on 13 pairs; most are lost because the drug is off the candidate list | document error | confirmed | no | no | B6 |
| [R-B-28](register/B.md#r-b-28) | 💬 | B5 | The output-format document shows made-up identifiers, old weights and a blank freeze date; its schema is loose | document error | confirmed | no | no | B2 |
| [R-B-29](register/B.md#r-b-29) | 💬 | - | The Phase B status document has no run-order section; the commands exist only in chat replies | missing piece | confirmed | no | yes | none |
| [R-B-30](register/B.md#r-b-30) | 💬 | - | Four small slips in the Phase B status document: a wrong decision number, a mislabelled package, and two doubtful errata | document error | confirmed | no | no | none |
| [R-B-31](register/B.md#r-b-31) | 💬 | B3 | The 233 candidate drugs quoted for type 2 diabetes come from search settings that were later replaced | not reproducible | cannot be checked here | unknown | unknown | none |
| [R-B-32](register/B.md#r-b-32) | 💬 | - | The Phase B findings report written at the end of the chat is not in the repository | missing piece | confirmed | no | no | none |
| [R-B-33](register/B.md#r-b-33) | 💬 | B7 | The per-pair table of the retrieval evaluation is not in the column layout Phase D defines, and nothing reads it | document error | confirmed | no | no | none |
| [R-B-34](register/B.md#r-b-34) | 💬 | B6 | The pair-scoring tool is packaged and announced for the agent, but no later script calls it | document error | confirmed | no | no | none |
| [R-B-35](register/B.md#r-b-35) | 💬 | B3 | The session helper only prints a warning when the add-on is missing or the wrong graph is loaded | trap | confirmed | no | yes | B12 |
| [R-B-36](register/B.md#r-b-36) | 💬 | B2 | The middle, spelling-tolerant layer of the name matcher was never seen to work, yet the status document calls all three layers verified | document error | confirmed | unknown | no | none |
| [R-B-37](register/B.md#r-b-37) | 💬 | B4 | Without the trained embedding models, which are kept out of version control, the ranking quietly drops its embedding score | trap | confirmed | no | yes | A6 |
| [R-B-38](register/B.md#r-b-38) | 🔴 | B5 | Without the canonical edge tables, kept out of version control, every evidence path silently gets an empty source list | trap | confirmed | no | yes | A6 |
| [R-B-39](register/B.md#r-b-39) | ⚠ | B7 | The diseases with no candidate drug in the stored evaluation (3, 11 and 13) are real gaps, not the silent fallback | open question | resolved | no | no | none |

### C: the grounded agent, its verifier, faithfulness, baselines, calibration

| row | | step | item | kind | verdict | changes figures | stops a re-run | M12 |
|---|---|---|---|---|---|---|---|---|
| [R-C-01](register/C.md#r-c-01) | ⚠ | C1 | The script that starts the model server no longer passes the option that made the server exit | trap | fixed in the repository | no | no | none |
| [R-C-02](register/C.md#r-c-02) | ⚠ | C1 | The request sent to the model server carries the two hand edits: output shape under response_format, thinking switched off | trap | fixed in the repository | no | no | none |
| [R-C-03](register/C.md#r-c-03) | 💬 | C1 | Unless REASONER_BACKEND=vllm is set by hand, every Phase C script loads the model inside the Python process | trap | confirmed | no | yes | none |
| [R-C-04](register/C.md#r-c-04) | 💬 | C1 | The served model and the in-process model give different answers, although documents and comments call them numerically consistent | document error | confirmed | no | yes | none |
| [R-C-05](register/C.md#r-c-05) | 💬 | C1 | Leftovers in the server start script: the image is set twice, an unused setting is printed, the container still deletes itself | trap | confirmed | no | no | C9 |
| [R-C-06](register/C.md#r-c-06) | 💬 | C1 | The language model and the SapBERT linker are downloaded by name only, with no revision fixed | not reproducible | confirmed | unknown | no | none |
| [R-C-07](register/C.md#r-c-07) | 💬 | C1 | Two hand edits that re-delivered files kept undoing (model name, dtype argument) are in the repository copies | hand step | fixed in the repository | no | no | none |
| [R-C-08](register/C.md#r-c-08) | 💬 | C1 | The list of exact package versions for Phase C exists, so the installation failures of the chat need not be repeated | open question | resolved | no | no | none |
| [R-C-09](register/C.md#r-c-09) | ⚠ | C2 | The cut-off answers were ended by removing the free-text field from the answer shape; that fix is in the repository | trap | fixed in the repository | no | no | none |
| [R-C-10](register/C.md#r-c-10) | ⚠ | C5 | The agent's ten questions per disease go to the server at the same time; the slow one-by-one path remains the default | trap | fixed in the repository | no | no | none |
| [R-C-11](register/C.md#r-c-11) | 💬 | - | Documents and script comments give Phase C paths under a phaseC/ folder that never existed | document error | deliberate | no | no | A4 |
| [R-C-12](register/C.md#r-c-12) | ⚠ | C7 | The blinded plausibility check was dropped; the status document still calls it deferred, with scripts built and parked | document error | deliberate | no | no | A4 |
| [R-C-13](register/C.md#r-c-13) | 💬 | - | The parked extension files the status document lists (quantised serving, property tool, two READMEs) are not in the repository | missing piece | deliberate | no | no | A4 |
| [R-C-14](register/C.md#r-c-14) | 💬 | C2 | The agent's settings sit below the run-as-script block of the config file, and one smoke-test check cannot fail | trap | confirmed | no | no | none |
| [R-C-15](register/C.md#r-c-15) | 💬 | C2 | The agent judges only the first 10 of the 20 retrieved drugs; documents say it ranks its top-20 pool | document error | confirmed | no | no | none |
| [R-C-16](register/C.md#r-c-16) | ⚠ | C5 | Every drug outside the agent's 20 retrieved is ranked alphabetically by identifier, which decides most ranks of correct drugs | trap | confirmed | yes | no | module M09 |
| [R-C-17](register/C.md#r-c-17) | 💬 | C5 | Two older ranking classes remain whose tail order differs from run to run; the status document names one wrongly | trap | confirmed | no | no | C17 |
| [R-C-18](register/C.md#r-c-18) | 💬 | C2 | The agent decides to abstain from the model's own supported flags, before any citation is checked | trap | confirmed | no | no | none |
| [R-C-19](register/C.md#r-c-19) | 💬 | C3 | The verifier's comment says the path fingerprint ignores edge direction; the fingerprint function does not | document error | confirmed | no | no | B3 |
| [R-C-20](register/C.md#r-c-20) | 💬 | C3 | The check of cited paths against the graph database reports success when it checked nothing, and looks at five diseases only | trap | confirmed | no | no | C16 |
| [R-C-21](register/C.md#r-c-21) | 💬 | C3 | Two functions were written and are called by nothing: the verifier's retry loop and the rank-based score | trap | confirmed | unknown | no | none |
| [R-C-22](register/C.md#r-c-22) | 💬 | C3 | The baseline's rate of 1.0, its abstention rate of 0.0 and the gap are written-in constants, not measurements | document error | confirmed | yes | no | B11 |
| [R-C-23](register/C.md#r-c-23) | ⚠ | C3 | The stored files hold the reported shares 0.2465, 0.2316 and 0.2564; they count declined support, under the name hallucination | trap | confirmed | no | no | module M08 |
| [R-C-24](register/C.md#r-c-24) | 💬 | C8 | Two full runs of the agent over the same questions differ by one or two judgements per split | not reproducible | confirmed | no | yes | B11 |
| [R-C-25](register/C.md#r-c-25) | 💬 | C8 | One pick with confidence exactly 0.6 is counted in two confidence groups on every split | trap | confirmed | yes | no | module M09 |
| [R-C-26](register/C.md#r-c-26) | 💬 | C8 | The reason for each abstention is found by searching the wording of a message the agent writes | trap | confirmed | no | no | C2 |
| [R-C-27](register/C.md#r-c-27) | ⚠ | C8 | Whether the diseases the agent leaves unanswered for lack of candidates are true empty searches was never confirmed | open question | cannot be checked here | unknown | no | none |
| [R-C-28](register/C.md#r-c-28) | 💬 | C6 | No script matches correct answers on the chemical-structure key, although the status document says so; it would change nothing | document error | confirmed | no | no | module M09 |
| [R-C-29](register/C.md#r-c-29) | 💬 | C6 | The second baseline (retrieved drugs, no paths) is in no evaluation; the demo service offers it only as an unused option | trap | confirmed | no | no | none |
| [R-C-30](register/C.md#r-c-30) | 💬 | C5 | The summary sentence that all systems are at chance on the hard test pairs fits one split only | document error | confirmed | no | no | B6 |
| [R-C-31](register/C.md#r-c-31) | 💬 | C5 | The table of paired comparisons was pasted together by hand from printed output; no script writes it | hand step | confirmed | no | yes | A1 |
| [R-C-32](register/C.md#r-c-32) | 💬 | C5 | One of the three comparisons set aside as empty has a real differing question | document error | confirmed | no | no | B17 |
| [R-C-33](register/C.md#r-c-33) | ⚠ | C5 | A scoring run for one split replaces the per-question table of the other splits; all splits must go in one call | trap | confirmed | no | yes | C7 |
| [R-C-34](register/C.md#r-c-34) | 💬 | C5 | The random-order ranker gives a different figure in each process, and the embedding model's files carry two names | trap | confirmed | yes | no | C17 |
| [R-C-35](register/C.md#r-c-35) | 💬 | C5 | The candidate set-up asked for never reaches the search, which always works from the fixed drug list | trap | confirmed | no | no | C3 |
| [R-C-36](register/C.md#r-c-36) | 💬 | C5 | The scoring harness in the repository is the unedited one; the temporary three-line edit is gone | open question | resolved | no | no | none |
| [R-C-37](register/C.md#r-c-37) | 💬 | C5 | A one-off inspection script the records list as chat text only is in the repository under another name | hand step | contradicted | no | no | none |
| [R-C-38](register/C.md#r-c-38) | 💬 | C1 | The log of model calls stores the length of each question, not the question, and is not in the repository | trap | confirmed | no | no | none |
| [R-C-39](register/C.md#r-c-39) | 💬 | C0 | The start-up check compares against a typed-in relation name and needs Python 3.12 | trap | confirmed | no | no | C5 |
| [R-C-40](register/C.md#r-c-40) | 💬 | C3 | A left-over early sample file sits beside the final faithfulness results under a name that looks current | trap | confirmed | no | no | B16 |
| [R-C-41](register/C.md#r-c-41) | 💬 | - | The Phase C status document stops at the end of step C8 and still announces the write-up as the next step | document error | confirmed | no | no | none |
| [R-C-42](register/C.md#r-c-42) | 💬 | - | The Phase D status document still shows two checks as open that the user reported closed, and cites the wrong decision | document error | confirmed | no | no | C8 |
| [R-C-43](register/C.md#r-c-43) | 💬 | C1 | Script comments and the status document speak of a 24 GB graphics card; the work ran on a larger one | document error | confirmed | no | unknown | B14 |
| [R-C-44](register/C.md#r-c-44) | 💬 | - | The Phase C how-to guide that scripts and the status document refer to is not in the repository | missing piece | confirmed | no | no | none |
| [R-C-45](register/C.md#r-c-45) | 💬 | C0 | The start-up check counts a text-constraint library as present if it can be imported, whichever one is selected | trap | confirmed | no | no | none |
| [R-C-46](register/C.md#r-c-46) | 💬 | C2 | The agent's smoke test cites 233 candidates and 296 paths in its header; the agent is handed 20 drugs | document error | confirmed | no | no | none |
| [R-C-47](register/C.md#r-c-47) | 💬 | - | Documents call the drug identifiers underscore form and two test scripts use CHEMBL_1431; real drug identifiers have no underscore | document error | confirmed | no | no | B2 |
| [R-C-48](register/C.md#r-c-48) | 💬 | C6 | The second baseline, offered by the demo service, can list one drug twice and puts no limit on the list's length | trap | confirmed | no | no | none |
| [R-C-49](register/C.md#r-c-49) | ⚠ | C6 | The stored tables bear out the guess that the graph-free model's hits are already-known treatments, not new ones | open question | resolved | no | no | none |
| [R-C-50](register/C.md#r-c-50) | 💬 | C5 | The paired-comparison script ends with a ready-made conclusion about the size of the test set, chosen by one yes-or-no test | trap | confirmed | no | no | none |
| [R-C-51](register/C.md#r-c-51) | 💬 | C5 | Run over all pairs, the paired comparison also counts pairs that no system can rank, as a difference of zero | trap | confirmed | no | no | module M09 |
| [R-C-52](register/C.md#r-c-52) | 💬 | C5 | The interval of a paired comparison depends on the order of rows in the per-question tables, although the seed is fixed | not reproducible | confirmed | yes | no | none |
| [R-C-53](register/C.md#r-c-53) | 💬 | C3 | Zero failed citations and zero answers without support follow almost wholly from how the agent is built | trap | confirmed | no | no | none |
| [R-C-54](register/C.md#r-c-54) | 💬 | C3 | The status document's 'about 7,300 grounded citations verified' gives the number of drugs judged; the stored citations number 15,772 | document error | confirmed | no | no | none |
| [R-C-55](register/C.md#r-c-55) | 🔴 | C0 | The stored result of the Phase C start-up check says PASS about a set-up that was later abandoned | trap | confirmed | no | no | B16 |

### D: the embedding baseline, the scoring harness, the final statistics

| row | | step | item | kind | verdict | changes figures | stops a re-run | M12 |
|---|---|---|---|---|---|---|---|---|
| [R-D-01](register/D.md#r-d-01) | 💬 | D1 | The two path corrections made by hand to the embedding-data script are in the repository copy | hand step | fixed in the repository | no | no | none |
| [R-D-02](register/D.md#r-d-02) | 💬 | D2 | The committed training script is the hand-patched machine version, between two versions given in the chat | hand step | fixed in the repository | no | no | none |
| [R-D-03](register/D.md#r-d-03) | 💬 | D2 | A training run resumes from any snapshot left on disk under the same name | trap | confirmed | no | yes | none |
| [R-D-04](register/D.md#r-d-04) | ⚠ | D4 | Each run of the scoring harness replaces that system's per-question table; the stored mock table is from an unrecorded run | trap | contradicted | no | yes | C7 |
| [R-D-05](register/D.md#r-d-05) | ⚠ | D3 | The older scorer carries one split's answers into the next split's filter | trap | confirmed | yes | no | C8 |
| [R-D-06](register/D.md#r-d-06) | 💬 | D2 | The training script's built-in settings are not the ones that produced the stored models | trap | confirmed | no | yes | A5 |
| [R-D-07](register/D.md#r-d-07) | 💬 | D2 | The stored training record gives the pass limit and the last pass's loss, not the saved model's | trap | confirmed | no | no | none |
| [R-D-08](register/D.md#r-d-08) | ⚠ | D2 | Best training passes of the two cold-split models, listed as not captured, are in the stored training logs | open question | resolved | no | no | B10 |
| [R-D-09](register/D.md#r-d-09) | 💬 | D2 | End-of-training scores are labelled as measured on the validation part; they were measured on test pairs | document error | confirmed | no | no | B10 |
| [R-D-10](register/D.md#r-d-10) | 💬 | D2 | Early stopping watches a validation sample that is almost all mechanism edges, not drug-for-disease pairs | trap | confirmed | yes | no | none |
| [R-D-11](register/D.md#r-d-11) | ⚠ | D1 | Data-assembly script once read the unreachable-drug count under a wrong name and got 0; fixed, default remains | trap | fixed in the repository | no | no | none |
| [R-D-12](register/D.md#r-d-12) | 💬 | D1 | A helper script's expected counts of unreachable drugs have the random and disease_cold splits swapped | document error | confirmed | no | no | C18 |
| [R-D-13](register/D.md#r-d-13) | 💬 | D1 | Which end of a removed edge is the drug is assumed, never checked; the stored data bears it out | open question | resolved | no | no | none |
| [R-D-14](register/D.md#r-d-14) | 💬 | D1 | The leak check offered in the chat never ran; the script's own test and a recount find no leak | open question | resolved | no | no | none |
| [R-D-15](register/D.md#r-d-15) | 💬 | D1 | Twenty-two disease ids are rewritten though the merge table covers 21 codes: one code sits on three nodes | open question | resolved | no | no | B17 |
| [R-D-16](register/D.md#r-d-16) | 💬 | D3 | Status document's rule for spotting unreachable pairs (true drug not on the candidate list) is wrong | document error | confirmed | no | no | none |
| [R-D-17](register/D.md#r-d-17) | 💬 | D0 | The 'inputs verified' step and the 'four of four' gate in the status document have no script | document error | confirmed | no | no | C18 |
| [R-D-18](register/D.md#r-d-18) | 💬 | D1 | The 'strict subset' statement was written without a measurement; the stored files bear it out | open question | resolved | no | no | none |
| [R-D-19](register/D.md#r-d-19) | 💬 | D2 | The model check script prints 'PLUMBING OK' whatever it finds | trap | confirmed | no | no | none |
| [R-D-20](register/D.md#r-d-20) | ⚠ | D2 | Model check script once tested the relation name against a method instead of a table; fixed | trap | fixed in the repository | no | no | none |
| [R-D-21](register/D.md#r-d-21) | ⚠ | D3 | Scorer once read a column the disease crosswalk does not have; fixed in the committed copy | trap | fixed in the repository | no | no | none |
| [R-D-22](register/D.md#r-d-22) | ⚠ | D3 | Scorer's cross-check compared pairs with drugs; fixed, but result files from before the fix are still stored | trap | fixed in the repository | no | no | B16 |
| [R-D-23](register/D.md#r-d-23) | 💬 | D3 | Status document gives about 217 as the size of the primary group; 38, 31 and 24 were scored | document error | confirmed | no | no | none |
| [R-D-24](register/D.md#r-d-24) | 💬 | D3 | In capability mode a true drug the model does not know gets no rank yet stays in a scored group | trap | confirmed | no | no | none |
| [R-D-25](register/D.md#r-d-25) | 💬 | D3 | Status document says the capability mode was 'adopted' as the metric; the chat never decided it | document error | confirmed | no | no | none |
| [R-D-26](register/D.md#r-d-26) | 💬 | D4 | The chance ranker gives another order in every run; its stored figure differs from the status document's | not reproducible | confirmed | yes | no | C17 |
| [R-D-27](register/D.md#r-d-27) | 🔴 | D4 | The embedding model is 'kge' on the command line and in file names but 'kge_rotate' inside the tables | trap | confirmed | no | no | none |
| [R-D-28](register/D.md#r-d-28) | 💬 | D4 | The harness's own two language-model rankers only raise an error; the working ones are in a Phase C script | trap | confirmed | no | yes | none |
| [R-D-29](register/D.md#r-d-29) | 💬 | D5 | 'Every AUROC interval includes 0.5' is false for the random split: its interval lies wholly below | document error | confirmed | no | no | B7 |
| [R-D-30](register/D.md#r-d-30) | 💬 | D5 | 'At or below its baseline' is said of three precision figures; it is true of one | document error | confirmed | no | no | B7 |
| [R-D-31](register/D.md#r-d-31) | 💬 | D5 | On the random split 208 of the 319 failed pairs were shown to the model as true treatments | trap | confirmed | yes | no | none |
| [R-D-32](register/D.md#r-d-32) | 💬 | D5 | Status document still lists the doubt about the negative counts as open; the check ran and saves nothing | document error | confirmed | no | no | C8 |
| [R-D-33](register/D.md#r-d-33) | 💬 | D1 | An erratum queued against the Phase A document has nothing to correct there | document error | confirmed | no | no | none |
| [R-D-34](register/D.md#r-d-34) | 💬 | D4 | Status document's harness row cites the early-stopping decision where the paired-test decision is meant | document error | confirmed | no | no | none |
| [R-D-35](register/D.md#r-d-35) | 💬 | D2 | Status document's re-run section stops after the first step and covers two of the three splits | missing piece | confirmed | no | yes | none |
| [R-D-36](register/D.md#r-d-36) | 💬 | D1 | Status document says the drug_cold data was not built; it was, but every script leaves it out by default | document error | confirmed | no | yes | B10 |
| [R-D-37](register/D.md#r-d-37) | 💬 | D7 | Interval script restarts its random generator for every cell; the paired difference's sign follows the order typed | trap | confirmed | unknown | no | none |
| [R-D-38](register/D.md#r-d-38) | 💬 | D7 | Of the three embedding-against-chance results in the status document, one is stored, with another value | not reproducible | confirmed | yes | no | A2 |
| [R-D-39](register/D.md#r-d-39) | 💬 | D7 | Interval ends change from run to run although the seed is fixed; the status table differs from the stored one | not reproducible | confirmed | no | no | C17 |
| [R-D-40](register/D.md#r-d-40) | 💬 | D5 | Stored AUROC interval ends match neither the status table nor the chat's printout | not reproducible | confirmed | no | no | B10 |
| [R-D-41](register/D.md#r-d-41) | 💬 | D7 | Agent-against-embedding paired figures, which the record could not check against any printout, are stored and agree | open question | resolved | no | no | none |
| [R-D-42](register/D.md#r-d-42) | 💬 | D7 | The 'significant' flag takes no account of sample size; one stored result is flagged on four questions | trap | confirmed | no | no | C19 |
| [R-D-43](register/D.md#r-d-43) | 🔴 | D8 | Error-analysis outputs named in the status document are not stored; its mock rows cannot be rebuilt | missing piece | confirmed | no | no | A2 |
| [R-D-44](register/D.md#r-d-44) | 🔴 | D8 | The error-analysis script is in the status document's inventory but not under version control | missing piece | deliberate | no | yes | A2 |
| [R-D-45](register/D.md#r-d-45) | 🔴 | D6 | The table comparing all systems was put together by hand; no script writes it | hand step | deliberate | no | no | A2 |
| [R-D-46](register/D.md#r-d-46) | ⚠ | D5 | Status document says the blinded plausibility check is deferred; it was dropped | document error | deliberate | no | no | none |
| [R-D-47](register/D.md#r-d-47) | 💬 | D1 | Two different sets of 13 for the drug_cold split are treated as one; they share a single drug | open question | resolved | no | no | B17 |
| [R-D-48](register/D.md#r-d-48) | 💬 | D2 | The random model's folder lacks the training log and triples the status inventory lists for every split | missing piece | confirmed | no | no | module M06 |

### E: deployment, the demo, the report

| row | | step | item | kind | verdict | changes figures | stops a re-run | M12 |
|---|---|---|---|---|---|---|---|---|
| [R-E-01](register/E.md#r-e-01) | 💬 | E1 | The start script stops at its Compose command because the Compose file it names was never committed | missing piece | confirmed | no | yes | A3 |
| [R-E-02](register/E.md#r-e-02) | 💬 | E1 | The start script waits for the model server with a call that sends no key | trap | confirmed | no | no | C9 |
| [R-E-03](register/E.md#r-e-03) | 💬 | E1 | The start script's closing hint names application files that do not exist | document error | confirmed | no | no | A3 |
| [R-E-04](register/E.md#r-e-04) | 💬 | E1 | The README gives the failed start script and the missing Compose file as the way to start | document error | confirmed | no | yes | A3 |
| [R-E-05](register/E.md#r-e-05) | 💬 | E1 | Whether the Compose file matched the model server it was meant to start cannot be checked | open question | cannot be checked here | no | unknown | A3 |
| [R-E-06](register/E.md#r-e-06) | 💬 | E1 | No script creates the database container; the session script only starts one that already exists | missing piece | confirmed | no | yes | A6 |
| [R-E-07](register/E.md#r-e-07) | 🔴 | E1 | The session script tries to restart a model-server container that removes itself when it stops | trap | confirmed | no | no | C9 |
| [R-E-08](register/E.md#r-e-08) | 💬 | E1 | The session script prints 'ready' even when its wait for the model server has timed out | trap | confirmed | no | no | none |
| [R-E-09](register/E.md#r-e-09) | 🔴 | E1 | The session script reads the served model name from the serve script as unexpanded shell text | trap | confirmed | no | no | C9 |
| [R-E-10](register/E.md#r-e-10) | 🔴 | E0 | Phase E reads the database password under a different variable name from every other script | trap | confirmed | no | no | C9 |
| [R-E-11](register/E.md#r-e-11) | 🔴 | E0 | The database password and the model server's key are written into scripts and the README | trap | confirmed | no | no | C10 |
| [R-E-12](register/E.md#r-e-12) | 💬 | E0 | The gate still fails hard without the input files of the dashboard that was dropped | trap | confirmed | no | no | A1 |
| [R-E-13](register/E.md#r-e-13) | 🔴 | E0 | On a fresh copy the gate fails until the three trained models and the database folders are rebuilt | trap | deliberate | no | yes | A6 |
| [R-E-14](register/E.md#r-e-14) | 💬 | E0 | The chat never showed the gate open after its last edit; the stored gate report shows it open | open question | resolved | no | no | module M11 |
| [R-E-15](register/E.md#r-e-15) | 💬 | E0 | The fix for the gate looking in the wrong root folder is in the repository | trap | fixed in the repository | no | no | none |
| [R-E-16](register/E.md#r-e-16) | 💬 | E0 | The fix for the plug-in check is in the repository; the cause of the failure was never tested | trap | fixed in the repository | no | no | none |
| [R-E-17](register/E.md#r-e-17) | 💬 | E0 | The fix for the missing per-cell interval file is in the repository, and the file is now stored | trap | fixed in the repository | no | no | B16 |
| [R-E-18](register/E.md#r-e-18) | 💬 | E0 | The gate checks the contract version and the tools by searching text, not by loading them | trap | confirmed | no | no | C10 |
| [R-E-19](register/E.md#r-e-19) | 💬 | E1 | The healthcheck's fix for the key and the served name is in the repository | trap | fixed in the repository | no | no | none |
| [R-E-20](register/E.md#r-e-20) | 💬 | E1 | The committed serve script is the hand-changed form from the machine, with an old image line left in | open question | resolved | no | no | none |
| [R-E-21](register/E.md#r-e-21) | 💬 | E1 | The healthcheck's leak test looks at one relation type; the Phase A gate tests seven | trap | confirmed | no | no | none |
| [R-E-22](register/E.md#r-e-22) | 💬 | E1 | Two graphics-card checks do not measure what their names say, and the stored run used a 45 GB card | trap | confirmed | no | no | B14 |
| [R-E-23](register/E.md#r-e-23) | 💬 | E1 | On the 24 GB card the README asks for, the healthcheck's free-memory check would presumably fail | trap | cannot be checked here | no | unknown | B14 |
| [R-E-24](register/E.md#r-e-24) | 💬 | E2 | The mode setting reaches no retrieval through the API, for the agent or for the pool baseline | trap | confirmed | yes | no | C3 |
| [R-E-25](register/E.md#r-e-25) | 💬 | E2 | The API warms up in a different mode from its default, and its warm-up time limit is never used | trap | confirmed | no | no | none |
| [R-E-26](register/E.md#r-e-26) | 💬 | E4 | The explorer asks for the evidence in a second call, which returns the same paths as the agent's | trap | confirmed | no | no | none |
| [R-E-27](register/E.md#r-e-27) | 💬 | E4 | The explorer lists drugs in retrieval order, not in the order the agent was evaluated on | trap | contradicted | no | no | B13 |
| [R-E-28](register/E.md#r-e-28) | 💬 | E4 | The 'which disease did you mean' buttons read a name the linker does not give | trap | confirmed | no | no | C19 |
| [R-E-29](register/E.md#r-e-29) | 💬 | E4 | The explorer labels every unsupported pick 'abstained at pick' | document error | confirmed | no | no | none |
| [R-E-30](register/E.md#r-e-30) | 💬 | E4 | After choosing among alternatives the explorer's heading can show an earlier disease's link score | trap | confirmed | no | no | C19 |
| [R-E-31](register/E.md#r-e-31) | 💬 | E4 | The evidence graph colours only MONDO identifiers as diseases, and draws arrows in stored order | trap | confirmed | no | no | C19 |
| [R-E-32](register/E.md#r-e-32) | 💬 | E4 | The explorer's fix for the display warning is in the repository, and the lock gives the installed version | trap | fixed in the repository | no | no | none |
| [R-E-33](register/E.md#r-e-33) | 💬 | E4 | The explorer's speed fix is in the repository; whether it made the page fast was never reported | trap | fixed in the repository | no | no | none |
| [R-E-34](register/E.md#r-e-34) | 💬 | E4 | The evidence graphs need the viewer's browser to reach an outside server | trap | confirmed | no | no | none |
| [R-E-35](register/E.md#r-e-35) | 💬 | E4 | The README's line for starting the explorer now gives the folder; the script's own note does not | document error | fixed in the repository | no | no | none |
| [R-E-36](register/E.md#r-e-36) | 💬 | E0 | The set-up script installs the serving packages without versions and overwrites the lock; nothing installs from it | not reproducible | confirmed | unknown | no | C12 |
| [R-E-37](register/E.md#r-e-37) | 🔴 | E0 | The data-file reader pyarrow is one version lower in the serving environment than in the Phase C lock | not reproducible | confirmed | unknown | no | C11 |
| [R-E-38](register/E.md#r-e-38) | 🔴 | - | The README gives the torch version with a build tag that the lock files do not carry | document error | confirmed | unknown | no | B4 |
| [R-E-39](register/E.md#r-e-39) | 💬 | - | There is no status document for Phase E | missing piece | confirmed | no | no | module M11 |
| [R-E-40](register/E.md#r-e-40) | 💬 | - | The chat ended without a commit; the Phase E files were committed afterwards | open question | resolved | no | no | none |
| [R-E-41](register/E.md#r-e-41) | 💬 | - | The sentence that every AUROC interval includes 0.5 is false for the random split's full set | document error | confirmed | yes | no | B7 |
| [R-E-42](register/E.md#r-e-42) | 💬 | - | The report's sentence that precision-recall area is at or below prevalence is false for two splits | document error | confirmed | yes | no | B7 |
| [R-E-43](register/E.md#r-e-43) | 💬 | - | The report gives 94.5%, about 217 and about 49% meanings they do not have in Phase A | document error | confirmed | yes | no | B9 |
| [R-E-44](register/E.md#r-e-44) | 💬 | - | The report names matching keys for drugs and diseases that the Phase A records do not use | document error | confirmed | no | no | B9 |
| [R-E-45](register/E.md#r-e-45) | 💬 | - | The report's pool recall of 0.20 to 0.25 'overall' is over reachable pairs only | document error | confirmed | yes | no | none |
| [R-E-46](register/E.md#r-e-46) | 💬 | - | The report says a Stratum A pair is defined by sharing no gene; the scoring code defines it otherwise | document error | confirmed | no | no | B6 |
| [R-E-47](register/E.md#r-e-47) | 💬 | - | The report's paired table leaves out two rows; one has an interval that excludes zero and is not the 'degenerate' case described | document error | confirmed | yes | no | A1 |
| [R-E-48](register/E.md#r-e-48) | 💬 | - | The report gives two faithfulness rows as a range; the stored files hold the exact values | document error | resolved | no | no | none |
| [R-E-49](register/E.md#r-e-49) | ⚠ | - | The report calls the origin of the 319 and 323 negatives open, as the Phase D status document does | open question | confirmed | no | no | C8 |
| [R-E-50](register/E.md#r-e-50) | 💬 | - | The report's thirteen recovery values with intervals have a source: the stored per-cell file | open question | resolved | no | no | none |
| [R-E-51](register/E.md#r-e-51) | 💬 | - | The report's interval ends differ from the Phase D status document's, and one script uses another seed | not reproducible | confirmed | unknown | no | C17 |
| [R-E-52](register/E.md#r-e-52) | 💬 | - | The report promises one-command deployment; the chat started the stack by hand and no one command works | document error | confirmed | no | no | A3 |
| [R-E-53](register/E.md#r-e-53) | 🔴 | - | The report is not in the working tree, and the README links it three times | missing piece | confirmed | no | no | B1 |
| [R-E-54](register/E.md#r-e-54) | 💬 | - | The README states that the graph is derived from PrimeKG, which no project document supports | open question | confirmed | no | no | none |
| [R-E-55](register/E.md#r-e-55) | 💬 | - | The README embeds the cleaned simple diagram; the record says it embeds the uncleaned one | document error | fixed in the repository | no | no | none |
| [R-E-56](register/E.md#r-e-56) | 💬 | - | The README names a NOTICE file with attributions that was never written | missing piece | confirmed | no | no | module M02 |
| [R-E-57](register/E.md#r-e-57) | 💬 | - | The README lists and runs the dashboard and picker scripts, which were removed on purpose | document error | confirmed | no | no | A3 |
| [R-E-58](register/E.md#r-e-58) | 💬 | E4 | The split and mode of the picker's run are not in the chat; its output in git history gives them | open question | resolved | no | no | none |
| [R-E-59](register/E.md#r-e-59) | 💬 | E4 | The picker matched drugs on raw identifiers and called every name recognisable; it was a one-off, now removed | trap | deliberate | no | no | none |
| [R-E-60](register/E.md#r-e-60) | 💬 | - | The simple diagram lists the embedding scorer among the agent's tools; the agent never calls it | document error | confirmed | no | no | none |
| [R-E-61](register/E.md#r-e-61) | 💬 | - | The README calls 3-hop retrieval the scoped next lever; Phase B found a plain third hop intractable | document error | confirmed | no | no | none |
| [R-E-62](register/E.md#r-e-62) | 💬 | - | The report's reference list was only partly verified, and the searches are not in the transcript | open question | cannot be checked here | no | no | none |
| [R-E-63](register/E.md#r-e-63) | ⚠ | - | The Phase B caveat that the candidate list holds metabolites and hormones is not in the README | document error | confirmed | no | no | none |
| [R-E-64](register/E.md#r-e-64) | 🔴 | - | The README says the session script asserts the filtered graph; the script only prints a warning | document error | confirmed | no | no | B12 |
| [R-E-65](register/E.md#r-e-65) | 🔴 | - | The README says data and results folders are kept out of git; many result files are tracked | document error | confirmed | no | no | B12 |
| [R-E-66](register/E.md#r-e-66) | 💬 | E4 | The query that gave the nine demo diseases their names is in no script and was not shown run | hand step | confirmed | no | no | none |

## Coverage: the walkthrough's own register (module M12)

Each item of the walkthrough's register, with the rows here that match it. An item with no row was found from the code alone and the chat records do not speak of it.

| M12 item | what it says | rows here |
|---|---|---|
| A1 | No script writes the paired-comparison table | [R-C-31](register/C.md#r-c-31), [R-E-12](register/E.md#r-e-12), [R-E-47](register/E.md#r-e-47) |
| A2 | The summary comparison table (D6) has no script, and the error breakdown (D8) has no stored output | [R-D-38](register/D.md#r-d-38), [R-D-43](register/D.md#r-d-43), [R-D-44](register/D.md#r-d-44), [R-D-45](register/D.md#r-d-45) |
| A3 | Phase E cannot be started with the script and README as written | [R-E-01](register/E.md#r-e-01), [R-E-03](register/E.md#r-e-03), [R-E-04](register/E.md#r-e-04), [R-E-05](register/E.md#r-e-05), [R-E-52](register/E.md#r-e-52), [R-E-57](register/E.md#r-e-57) |
| A4 | The Phase C STATUS describes a `phaseC/` folder that was never created, and lists files that are not here | [R-C-11](register/C.md#r-c-11), [R-C-12](register/C.md#r-c-12), [R-C-13](register/C.md#r-c-13) |
| A5 | Training the embedding model with the script's default settings does not reproduce the stored models | [R-D-06](register/D.md#r-d-06) |
| A6 | A fresh copy of the repository must rebuild the large files before it can run any stage after A2 or start the demo, and nothing says so in one place | [R-A0-01](register/A0.md#r-a0-01), [R-A2-09](register/A2.md#r-a2-09), [R-A3-04](register/A3.md#r-a3-04), [R-A4-01](register/A4.md#r-a4-01), [R-A7-16](register/A7.md#r-a7-16), [R-A8-07](register/A8.md#r-a8-07), [R-A8-10](register/A8.md#r-a8-10), [R-A8-11](register/A8.md#r-a8-11), [R-B-06](register/B.md#r-b-06), [R-B-18](register/B.md#r-b-18), [R-B-37](register/B.md#r-b-37), [R-B-38](register/B.md#r-b-38), [R-E-06](register/E.md#r-e-06), [R-E-13](register/E.md#r-e-13) |
| A7 | The lists of "never present this as new" are written but never read | walkthrough only |
| B1 | The README links a report that is not in the repository | [R-E-53](register/E.md#r-e-53) |
| B2 | The contract document is out of date in its example and in its main table | [R-B-14](register/B.md#r-b-14), [R-B-28](register/B.md#r-b-28), [R-C-47](register/C.md#r-c-47) |
| B3 | Comments say the path fingerprint ignores direction; it does not | [R-C-19](register/C.md#r-c-19) |
| B4 | Two README details | [R-E-38](register/E.md#r-e-38) |
| B5 | Stratum A has two sets of counts | [R-B-05](register/B.md#r-b-05) |
| B6 | "Two-hop search finds no Stratum A answers, by definition" is stronger than the evidence | [R-B-27](register/B.md#r-b-27), [R-C-30](register/C.md#r-c-30), [R-E-46](register/E.md#r-e-46) |
| B7 | Two summary sentences about the embedding model are not what the stored numbers say | [R-D-29](register/D.md#r-d-29), [R-D-30](register/D.md#r-d-30), [R-E-41](register/E.md#r-e-41), [R-E-42](register/E.md#r-e-42) |
| B8 | "614 pairs had conflicting trial outcomes and all were counted as positive" is wrong | [R-A5-01](register/A5.md#r-a5-01) |
| B9 | The report names the wrong matching keys | [R-E-43](register/E.md#r-e-43), [R-E-44](register/E.md#r-e-44) |
| B10 | Several Phase D STATUS statements have been overtaken by the files | [R-D-08](register/D.md#r-d-08), [R-D-09](register/D.md#r-d-09), [R-D-36](register/D.md#r-d-36), [R-D-40](register/D.md#r-d-40) |
| B11 | Two stored runs of the agent disagree by one or two judgements per split | [R-C-22](register/C.md#r-c-22), [R-C-24](register/C.md#r-c-24) |
| B12 | More README statements that do not match the repository | [R-B-35](register/B.md#r-b-35), [R-E-64](register/E.md#r-e-64), [R-E-65](register/E.md#r-e-65) |
| B13 | The demo shows drugs in retrieval order, not in the agent's order | [R-E-27](register/E.md#r-e-27) |
| B14 | Hardware descriptions disagree | [R-C-43](register/C.md#r-c-43), [R-E-22](register/E.md#r-e-22), [R-E-23](register/E.md#r-e-23) |
| B15 | Third-party source files are stored in the repository against the project's own note | [R-A2-08](register/A2.md#r-a2-08), [R-A4-17](register/A4.md#r-a4-17) |
| B16 | Left-over files that look current but are not | [R-A8-16](register/A8.md#r-a8-16), [R-C-40](register/C.md#r-c-40), [R-C-55](register/C.md#r-c-55), [R-D-22](register/D.md#r-d-22), [R-E-17](register/E.md#r-e-17) |
| B17 | Smaller wording slips in the records | [R-A6-15](register/A6.md#r-a6-15), [R-A7-11](register/A7.md#r-a7-11), [R-A7-18](register/A7.md#r-a7-18), [R-A8-04](register/A8.md#r-a8-04), [R-A8-15](register/A8.md#r-a8-15), [R-C-32](register/C.md#r-c-32), [R-D-15](register/D.md#r-d-15), [R-D-47](register/D.md#r-d-47) |
| C1 | A missing search-settings file does not stop the search | [R-B-01](register/B.md#r-b-01) |
| C2 | The reason for each abstention is found by searching for words in a message | [R-C-26](register/C.md#r-c-26) |
| C3 | The `mode` setting never reaches the search | [R-C-35](register/C.md#r-c-35), [R-E-24](register/E.md#r-e-24) |
| C4 | One Phase A check can never fail | [R-A8-01](register/A8.md#r-a8-01) |
| C5 | A name the project says must never be typed in is typed in | [R-C-39](register/C.md#r-c-39) |
| C6 | Three scripts exist in two versions and the name does not say which is current | [R-A1-01](register/A1.md#r-a1-01), [R-A1-02](register/A1.md#r-a1-02), [R-A2-01](register/A2.md#r-a2-01), [R-A3-10](register/A3.md#r-a3-10) |
| C7 | The per-question result file has no split in its name | [R-C-33](register/C.md#r-c-33), [R-D-04](register/D.md#r-d-04) |
| C8 | Two open Phase D errata can now be closed by measurement | [R-A7-17](register/A7.md#r-a7-17), [R-C-42](register/C.md#r-c-42), [R-D-05](register/D.md#r-d-05), [R-D-32](register/D.md#r-d-32), [R-E-49](register/E.md#r-e-49) |
| C9 | Small mismatches in the Phase E start-up scripts | [R-C-05](register/C.md#r-c-05), [R-E-02](register/E.md#r-e-02), [R-E-07](register/E.md#r-e-07), [R-E-09](register/E.md#r-e-09), [R-E-10](register/E.md#r-e-10) |
| C10 | The start-up check inspects code by searching its text | [R-A0-11](register/A0.md#r-a0-11), [R-E-11](register/E.md#r-e-11), [R-E-18](register/E.md#r-e-18) |
| C11 | One package is at a different version in the serving environment | [R-E-37](register/E.md#r-e-37) |
| C12 | The serving lockfile is overwritten by the script that should install from it | [R-E-36](register/E.md#r-e-36) |
| C13 | The 500-path limit is applied before the whitelist filter | [R-B-19](register/B.md#r-b-19) |
| C14 | The known-treatments exclusion list is valid for one split only | [R-A7-02](register/A7.md#r-a7-02) |
| C15 | Re-running one Phase B script would quietly flatten part of the ranking score | [R-B-02](register/B.md#r-b-02) |
| C16 | Three soft spots in the checking code | [R-C-20](register/C.md#r-c-20) |
| C17 | A few results are not exactly repeatable | [R-C-17](register/C.md#r-c-17), [R-C-34](register/C.md#r-c-34), [R-D-26](register/D.md#r-d-26), [R-D-39](register/D.md#r-d-39), [R-E-51](register/E.md#r-e-51) |
| C18 | Expected numbers typed into Phase A and D scripts, and stale comments | [R-A2-12](register/A2.md#r-a2-12), [R-A2-20](register/A2.md#r-a2-20), [R-A4-08](register/A4.md#r-a4-08), [R-A5-09](register/A5.md#r-a5-09), [R-A6-08](register/A6.md#r-a6-08), [R-A6-10](register/A6.md#r-a6-10), [R-A7-04](register/A7.md#r-a7-04), [R-A8-02](register/A8.md#r-a8-02), [R-D-12](register/D.md#r-d-12), [R-D-17](register/D.md#r-d-17) |
| C19 | Small defects in the demo page and helpers, read from the code | [R-D-42](register/D.md#r-d-42), [R-E-28](register/E.md#r-e-28), [R-E-30](register/E.md#r-e-30), [R-E-31](register/E.md#r-e-31) |

Rows with no match in the walkthrough: 226 of 397.

## Coverage: the index of the chat records

The index lists 34 threads that run across records (its Part 5) and 7 amendments (its Part 7). A label marked "left out" was looked at and gives no row, for the reason shown; a label with "no row" has not been taken up.

| label | rows here |
|---|---|
| T1 | [R-A2-10](register/A2.md#r-a2-10) |
| T2 | [R-A5-07](register/A5.md#r-a5-07) |
| T3 | [R-A5-13](register/A5.md#r-a5-13), [R-A7-20](register/A7.md#r-a7-20) |
| T4 | [R-A2-03](register/A2.md#r-a2-03), [R-A2-04](register/A2.md#r-a2-04), [R-A5-02](register/A5.md#r-a5-02), [R-A5-03](register/A5.md#r-a5-03) |
| T5 | [R-A7-03](register/A7.md#r-a7-03) |
| T6 | [R-A3-16](register/A3.md#r-a3-16), [R-A7-12](register/A7.md#r-a7-12), [R-A7-14](register/A7.md#r-a7-14) |
| T7 | [R-A7-08](register/A7.md#r-a7-08) |
| T8 | [R-A6-09](register/A6.md#r-a6-09), [R-A7-21](register/A7.md#r-a7-21) |
| T9 | [R-A6-15](register/A6.md#r-a6-15), [R-A7-18](register/A7.md#r-a7-18), [R-D-15](register/D.md#r-d-15) |
| T10 | [R-A7-17](register/A7.md#r-a7-17), [R-D-32](register/D.md#r-d-32) |
| T11 | [R-A7-19](register/A7.md#r-a7-19) |
| T12 | [R-A7-11](register/A7.md#r-a7-11), [R-D-47](register/D.md#r-d-47) |
| T13 | [R-A7-01](register/A7.md#r-a7-01), [R-A7-02](register/A7.md#r-a7-02) |
| T14 | [R-A8x-01](register/A8x.md#r-a8x-01) |
| T15 | [R-A8-18](register/A8.md#r-a8-18) |
| T16 | [R-A8-13](register/A8.md#r-a8-13), [R-D-22](register/D.md#r-d-22) |
| T17 | [R-A8-04](register/A8.md#r-a8-04) |
| T18 | [R-A8x-01](register/A8x.md#r-a8x-01) |
| T19 | [R-A8-23](register/A8.md#r-a8-23) |
| T20 | [R-A8-23](register/A8.md#r-a8-23), [R-B-05](register/B.md#r-b-05) |
| T21 | [R-B-39](register/B.md#r-b-39), [R-C-27](register/C.md#r-c-27) |
| T22 | [R-A0-02](register/A0.md#r-a0-02), [R-B-08](register/B.md#r-b-08) |
| T23 | left out: a question (what Phase E is) that the Phase E record answers; nothing in the repository to compare |
| T24 | [R-C-42](register/C.md#r-c-42), [R-D-32](register/D.md#r-d-32) |
| T25 | [R-C-43](register/C.md#r-c-43), [R-E-22](register/E.md#r-e-22) |
| T26 | [R-C-08](register/C.md#r-c-08) |
| T27 | [R-D-29](register/D.md#r-d-29), [R-D-40](register/D.md#r-d-40), [R-E-41](register/E.md#r-e-41) |
| T28 | [R-A1-12](register/A1.md#r-a1-12) |
| T29 | [R-A2-15](register/A2.md#r-a2-15) |
| T30 | [R-A4-14](register/A4.md#r-a4-14) |
| T31 | [R-A5-01](register/A5.md#r-a5-01) |
| T32 | [R-A4-07](register/A4.md#r-a4-07), [R-A6-03](register/A6.md#r-a6-03), [R-A6-04](register/A6.md#r-a6-04) |
| T33 | [R-A8-06](register/A8.md#r-a8-06) |
| T34 | [R-A7-14](register/A7.md#r-a7-14) |
| AM1 | left out: a slip inside the A8x record about how the Phase C status document numbers its call-outs, already corrected by the index; it touches no script, data or figure |
| AM2 | left out: the same slip in the Phase B record, already corrected by the index |
| AM3 | [R-A7-19](register/A7.md#r-a7-19), [R-B-05](register/B.md#r-b-05) |
| AM4 | [R-A8-23](register/A8.md#r-a8-23), [R-D-23](register/D.md#r-d-23) |
| AM5 | [R-A3-16](register/A3.md#r-a3-16), [R-A7-12](register/A7.md#r-a7-12) |
| AM6 | [R-A0-02](register/A0.md#r-a0-02), [R-B-08](register/B.md#r-b-08) |
| AM7 | [R-A3-04](register/A3.md#r-a3-04), [R-B-08](register/B.md#r-b-08) |
