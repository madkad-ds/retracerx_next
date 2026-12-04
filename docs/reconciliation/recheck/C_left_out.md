# Record C, §8.5: what became of each observation

Re-check of the earlier session's judgement that about 70 of the observations in §8.5 of
`RETRACERX_CHATDOC_C_Grounded_Agent_4_PROBLEMS.md` concern the conduct of the chat only.

§8.5 has 119 observations, O1 to O119. Before this re-check the 43 rows of
`batches/C.jsonl` named 42 of them in `source_ids`. The other 77 were tested here.

- **row R-C-nn**: already covered by that row. Where the label is not in the row's `source_ids`
  the entry says "in substance" (the existing rows were not altered).
- **new row R-C-nn**: added by this re-check (R-C-44 to R-C-54).
- **left out**: not a register item, with the reason.

Totals: 42 covered by label, 16 more covered in substance by an existing row, 16 labels covered
by 11 new rows, 45 left out.

| obs. | outcome |
|---|---|
| O1 | left out: which file the user's first message meant; chat only |
| O2 | new row R-C-44 |
| O3 | row R-C-39 |
| O4 | row R-C-13, in substance: the parked files are not in the repository, so their stale paths cannot be seen (stale `phaseC/` comments that remain: R-C-11) |
| O5 | row R-C-13, in substance: the compose file is one of the parked files not in the repository; its list of services cannot be checked. The status document's "(Neo4j + vLLM + app)" stands unverified |
| O6 | left out: slip in a reply |
| O7 | row R-C-11 |
| O8 | left out: how the model name was set on the machine is not shown; repository copy has the right name (R-C-07) |
| O9 | left out: wording of the Phase C README, which is not in the repository |
| O10 | row R-C-39 |
| O11 | left out: about version 1 of the reasoner; the repository copy has all three library paths |
| O12 | left out: claim in a reply, no trace |
| O13 | left out: shell form tried in the chat, no trace |
| O14 | left out: wrong explanation in a reply; the fix itself is R-C-07 |
| O15 | left out: wrong explanation of a timing in a reply |
| O16 | new row R-C-45 |
| O17 | row R-C-14 |
| O18 | row R-C-17 |
| O19 | row R-C-08 |
| O20 | left out: assumption in a reply |
| O21 | left out: chat conduct |
| O22 | left out: empty user messages; nothing to test |
| O23 | row R-C-09 |
| O24 | new row R-C-46 |
| O25 | row R-C-24, in substance: "deterministic" claims that rest on unrepeated or uncompared runs |
| O26 | row R-C-18 |
| O27 | left out: how the verifier was tried in the assistant's sandbox |
| O28 | row R-C-19 |
| O29 | row R-C-22, in substance: the baseline's 1.0 is by construction |
| O30 | row R-C-23 |
| O31 | row R-C-20 |
| O32 | left out: retrieval matter of Phase B (metabolite ranked first); see R-E-63 |
| O33 | row R-C-11 |
| O34 | new row R-C-47 (identifier spelling); the "known indications" half is in new row R-C-49 |
| O35 | left out: version 1 of the evaluation; the repository version stores both counts |
| O36 | new row R-C-48 (repeated identifiers); the rest concerns version 2 of the evaluation, superseded |
| O37 | row R-C-28, in substance: hand edits for the structure-key matching, superseded by the rewrite |
| O38 | new row R-C-49 |
| O39 | new row R-C-49 |
| O40 | new row R-C-47 |
| O41 | left out: self-contradiction in a reply |
| O42 | row R-C-28 |
| O43 | left out: argued answer in a reply, no trace |
| O44 | left out: confirms a figure (784); no discrepancy |
| O45 | left out: interval quoted in a reply for the superseded 10-disease sample |
| O46 | row R-C-28, in substance: stored tables show no CHEMBL twin for the 28 drugs |
| O47 | row R-C-40 |
| O48 | new row R-C-49 |
| O49 | row R-C-35 |
| O50 | left out: recall column of the superseded evaluation version |
| O51 | left out: the status document itself says step C4 lives inside C1/C2, and the C6 script exists |
| O52 | row R-C-16 |
| O53 | left out: the `--sanity` option is in no repository script |
| O54 | left out: wording of a reply |
| O55 | row R-C-16, in substance: alphabetical tail gives unretrieved drugs a rank |
| O56 | left out: terminal set-up of the chat |
| O57 | left out: attachments not in the transcript |
| O58 | row R-C-29, in substance (middle baseline leaves the evaluation path); the line count is a slip |
| O59 | left out: earlier file name of the Phase D status document |
| O60 | row R-C-34 |
| O61 | left out: basis of a claim in a reply |
| O62 | left out: wording of a reply |
| O63 | left out: premature claim in a reply |
| O64 | left out: an attachment that is not a project document |
| O65 | left out: wording of a reply; the code decodes greedily on both paths |
| O66 | left out: order of delivery in the chat; the method exists in the repository |
| O67 | left out: arithmetic in a reply; the figure is in no project document |
| O68 | row R-C-16, in substance |
| O69 | left out: advice never tried; the slow default path is R-C-10 |
| O70 | row R-C-04 |
| O71 | row R-C-02 |
| O72 | row R-C-38 |
| O73 | rows R-C-11 and R-C-13 |
| O74 | left out: guesses in a reply; outcome is R-C-01 and R-C-02 |
| O75 | left out: explanation in a reply |
| O76 | left out: estimate in a reply |
| O77 | row R-C-16, in substance |
| O78 | row R-C-24, in substance: basis of the determinism statement |
| O79 | new row R-C-50 |
| O80 | left out: dating of the chat. Note for the reader: the stored start-up result `data/phaseC/c0_preflight.json` is dated 2026-08-02, two days before the first date in the status document's change log (2026-08-04); R-C-39 cites that file |
| O81 | row R-C-04 |
| O82 | row R-C-34 |
| O83 | left out: reference in a reply to a run not shown |
| O84 | new row R-C-51 |
| O85 | new row R-C-51 |
| O86 | rows R-C-30 and R-C-34 |
| O87 | row R-C-20 |
| O88 | row R-C-22 |
| O89 | row R-C-29 |
| O90 | row R-C-16, in substance |
| O91 | row R-C-23 |
| O92 | left out: run block of the chat, in no repository file |
| O93 | row R-C-31 |
| O94 | new row R-C-52 |
| O95 | row R-C-32 |
| O96 | new row R-C-53 |
| O97 | row R-C-22 |
| O98 | row R-C-30 |
| O99 | row R-C-12 |
| O100 | row R-C-12, in substance: the blinded scoring was dropped |
| O101 | left out: wording of a reply; the explanation step never ran (R-C-12) |
| O102 | rows R-C-22 and R-C-26 |
| O103 | new row R-C-53 |
| O104 | row R-C-25 |
| O105 | row R-C-24 |
| O106 | row R-C-24 |
| O107 | left out: two slips in a reply; the stored counts are right |
| O108 | row R-C-27 |
| O109 | rows R-C-04, R-C-08, R-C-11, R-C-20, R-C-24, R-C-43 |
| O110 | row R-C-28 |
| O111 | row R-C-15; the "0.5–0.7" half is in new row R-C-49 |
| O112 | left out: how the status document was prepared; the document itself explains step C4 |
| O113 | left out: chat conduct |
| O114 | row R-C-42, in substance (wrong decision label); the constant is R-C-22, the mock row R-D-04; the Phase D status document itself says the "2.6 times" rests on one differing question |
| O115 | new row R-C-54 (count of citations); the shuffle point is R-C-34 |
| O116 | left out: chat conduct; the missing error table belongs to record D (R-D-43) |
| O117 | row R-C-42, in substance: closure reported without output |
| O118 | row R-C-42, in substance: the negatives check compares only one split with a frozen count (see also R-A7-17, R-D-32) |
| O119 | row R-C-41 |

## Points to know

- **O115 is partly wrong.** The record says citations exist only on the supported picks. The
  stored per-pick files show citations on every pick, supported or not: 15,772 verified
  citations on 7,304 picks. Row R-C-54 says so.
- **O94.** The stored interval is reproduced from the committed tables. The same pairs and seed
  in sorted order give other end-points. Row R-C-52.
- **O96 and O103** are nearly, not strictly, true by construction: the answer shape allows an
  empty citation list on a supported pick. The stored files have none. Row R-C-53.
- §8.2 and §8.3 were read. Their items are covered by rows R-C-01 to R-C-10, R-C-33, R-C-36 and
  R-C-37, or by the §8.5 observations above; they gave no further row.
