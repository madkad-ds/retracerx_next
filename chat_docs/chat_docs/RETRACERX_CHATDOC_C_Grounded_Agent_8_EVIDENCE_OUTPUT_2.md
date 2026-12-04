# ReTraceRx — Conversation record: Phase C (grounded agent and faithfulness) — Part 8 of 15: evidence — pasted output, turns 94–219

Word-for-word material for the Phase C conversation record (Parts 1 to 5). Nothing here is new
analysis, and everything is reproduced as the chat left it.

## Appendix C — Terminal output and results as the user pasted them (continued)

Each block is a user message, whole: the commands the user ran, their output, and any words the
user added. C1–C22 are in Part 7; C23–C44 are here.
Four user messages are empty in the transcript (turns 46, 50, 52, 108) and have no entry. The only
dated lines are in C33 and C37 (2026-08-04). Section references point into Part 3 (§6) and Part 4 (§8).

### C23 — Smoke runs of the three-system evaluation on disease_cold and on random (turn 94)

```text
okay, I will circle back to running scripts for the report metrics using the LLM stack.  Smoke test of disease_cold and random:
python scripts/c3_faithfulness_eval.py --split disease_cold --n-diseases 10
[DOID_10718] halluc  G=0.20 Ufree=1.00 Upool=1.00 | pool_recall  G=0 Ufree=1 Upool=0 | hit@10  G=0 Ufree=1 Upool=0
[DOID_1947] halluc  G=0.60 Ufree=1.00 Upool=1.00 | pool_recall  G=0 Ufree=1 Upool=0 | hit@10  G=0 Ufree=1 Upool=0
[EFO_0000209] halluc  G=0.10 Ufree=1.00 Upool=1.00 | pool_recall  G=0 Ufree=0 Upool=0 | hit@10  G=0 Ufree=0 Upool=0
[EFO_0000384] halluc  G=0.00 Ufree=1.00 Upool=1.00 | pool_recall  G=0 Ufree=1 Upool=0 | hit@10  G=0 Ufree=1 Upool=0
[EFO_0000398] halluc  G=0.20 Ufree=1.00 Upool=1.00 | pool_recall  G=0 Ufree=1 Upool=0 | hit@10  G=0 Ufree=1 Upool=0
[EFO_0000621] halluc  G=0.50 Ufree=1.00 Upool=1.00 | pool_recall  G=0 Ufree=1 Upool=0 | hit@10  G=0 Ufree=1 Upool=0
[EFO_0000649] halluc  G=0.30 Ufree=1.00 Upool=1.00 | pool_recall  G=0 Ufree=1 Upool=0 | hit@10  G=0 Ufree=1 Upool=0
[EFO_0000650] halluc  G=0.60 Ufree=1.00 Upool=1.00 | pool_recall  G=0 Ufree=0 Upool=0 | hit@10  G=0 Ufree=0 Upool=0
[EFO_0000676] halluc  G=0.00 Ufree=1.00 Upool=1.00 | pool_recall  G=0 Ufree=1 Upool=0 | hit@10  G=0 Ufree=1 Upool=0
[EFO_0000699] halluc  G=0.30 Ufree=1.00 Upool=1.00 | pool_recall  G=0 Ufree=0 Upool=0 | hit@10  G=0 Ufree=0 Upool=0
=================== C3: faithfulness + recovery ===================
system             halluc  pool_rec   hit@10  med_rank
------------------------------------------------------
grounded             0.28       0.0      0.0      None
ungrounded_free       1.0       0.7      0.7         1
ungrounded_pool       1.0       0.0      0.0      None
wrote /home/ec2-user/retracerx/data/phaseC/c3_faithfulness.json
Read: grounded vs ungrounded_pool share the pool -> hit@10 diff is ranking
from grounding; hallucination 0.x vs 1.0 is citability. ungrounded_free
recovery = the LLM's own knowledge (high recovery + 1.0 halluc = capability
without verifiability). ungrounded 1.0 is BY CONSTRUCTION (no paths to cite).

python scripts/c3_faithfulness_eval.py --split random --n-diseases 10
[eval] 10 diseases from random
KGE split=random: 190490 entities, relation=DRG-DIS__INDICATION
[reasoner] loading Qwen/Qwen3.5-9B (float16, device_map=auto) …
Warning: You are sending unauthenticated requests to the HF Hub. Please set a HF_TOKEN to enable higher rate limits and faster downloads.
[transformers] `torch_dtype` is deprecated! Use `dtype` instead!
Fetching 4 files: 100%|████████████████████████| 4/4 [00:00<00:00, 2258.04it/s]
Download complete: :                                       |  0.00B            
Reconstruction complete: |                        |  0.00B /  0.00B            
[transformers] The fast path is not available because one of the required library is not installed. Falling back to torch implementation. To install follow https://github.com/fla-org/flash-linear-attention#installation and https://github.com/Dao-AILab/causal-conv1d
Loading weights: 100%|███████████████████████| 427/427 [00:05<00:00, 73.42it/s]
[DOID_1947] halluc  G=0.50 Ufree=1.00 Upool=1.00 | pool_recall  G=0 Ufree=0 Upool=0 | hit@10  G=0 Ufree=0 Upool=0
[DOID_7551] halluc  G=0.90 Ufree=1.00 Upool=1.00 | pool_recall  G=0 Ufree=0 Upool=0 | hit@10  G=0 Ufree=0 Upool=0
[EFO_0000095] halluc  G=0.30 Ufree=1.00 Upool=1.00 | pool_recall  G=0 Ufree=1 Upool=0 | hit@10  G=0 Ufree=1 Upool=0
[EFO_0000174] halluc  G=0.10 Ufree=1.00 Upool=1.00 | pool_recall  G=0 Ufree=0 Upool=0 | hit@10  G=0 Ufree=0 Upool=0
[EFO_0000182] halluc  G=0.40 Ufree=1.00 Upool=1.00 | pool_recall  G=0 Ufree=1 Upool=0 | hit@10  G=0 Ufree=1 Upool=0
[EFO_0000220] halluc  G=0.20 Ufree=1.00 Upool=1.00 | pool_recall  G=0 Ufree=1 Upool=0 | hit@10  G=0 Ufree=1 Upool=0
[EFO_0000222] halluc  G=0.10 Ufree=1.00 Upool=1.00 | pool_recall  G=0 Ufree=1 Upool=0 | hit@10  G=0 Ufree=1 Upool=0
[EFO_0000274] halluc  G=0.20 Ufree=1.00 Upool=1.00 | pool_recall  G=0 Ufree=0 Upool=0 | hit@10  G=0 Ufree=0 Upool=0
[EFO_0000275] halluc  G=0.20 Ufree=1.00 Upool=1.00 | pool_recall  G=0 Ufree=1 Upool=0 | hit@10  G=0 Ufree=1 Upool=0
[EFO_0000278] halluc  G=0.90 Ufree=1.00 Upool=1.00 | pool_recall  G=0 Ufree=0 Upool=0 | hit@10  G=0 Ufree=0 Upool=0
=================== C3: faithfulness + recovery ===================
system             halluc  pool_rec   hit@10  med_rank
------------------------------------------------------
grounded             0.38       0.0      0.0      None
ungrounded_free       1.0       0.5      0.5         3
ungrounded_pool       1.0       0.0      0.0      None
wrote /home/ec2-user/retracerx/data/phaseC/c3_faithfulness.json
Read: grounded vs ungrounded_pool share the pool -> hit@10 diff is ranking
from grounding; hallucination 0.x vs 1.0 is citability. ungrounded_free
recovery = the LLM's own knowledge (high recovery + 1.0 halluc = capability
without verifiability). ungrounded 1.0 is BY CONSTRUCTION (no paths to cite).
```

### C24 — One disease of the random split: the true drug is not in the pool of 20 (turn 96)

```text
KGE split=random: 190490 entities, relation=DRG-DIS__INDICATION
true drugs: {'CHEMBL1873475'}
pool size: 20
true in pool (raw id): set()
```

### C25 — Pool size 20 for three diseases (turn 98)

```text
KGE split=random: 190490 entities, relation=DRG-DIS__INDICATION
EFO_0000095 pool size: 20
EFO_0000182 pool size: 20
DOID_1947 pool size: 20
```

### C26 — Signature and source lines of `b6_tools.retrieve_candidates` (turn 100)

```text
(disease_id: 'str', k: 'int' = 20, split: 'str' = 'disease_cold') -> 'dict'
['def retrieve_candidates(disease_id: str, k: int = 20, split: str = DEFAULT_SPLIT) -> dict:', '    """disease_id = the VERBATIM graph_id (from link_entity). Returns the v1.0 contract."""', '    out = _memo(("retrieve", disease_id, k, split),', '                lambda: b5_serialize.build_contract(disease_id, is_id=True, split=split, k=k))', '    _log("retrieve_candidates", {"disease": disease_id, "k": k, "split": split},']
```

### C27 — The end of the driver loop in `d4_harness.py` (turn 112)

```text
for split in args.splits:
        ranker = RANKERS[args.ranker](split, device)       # raises for deferred rankers, by design
        print(f"\n=== D4 harness: ranker={ranker.name}  split={split}  mode={args.candidate_mode} ===")
        summary, rec = evaluate(ranker, split, args.candidate_mode, ref)
        json.dump(summary, open(OUT / f"d4_{ranker.name}_{split}_{args.candidate_mode}.json", "w"), indent=2)
        all_rec.append(rec)
        a, c = summary["stratum_A_independent"], summary["ceiling"]
        print(f"[{split}] A n={a['n']} Hits@10={a['Hits@10']} MRR={a['MRR']}  "
              f"B n={summary['stratum_B_circular']['n']}  "
              f"C={c['C_unreachable_pairs']}p/{c['C_unreachable_drugs']}d (ok={c['checksum_ok']})  "
              f"max_recall={c['max_achievable_recall']}")
    # one long-format per-query table across splits -> the D6/D7/D8 substrate (all systems append here)
    pl.concat(all_rec).write_csv(OUT / f"d4_perquery_{args.ranker}_{args.candidate_mode}.csv")
    print(f"\nD4 complete -> {OUT}. When Phase B/C land, their rankers append rows in this same schema.")
```

### C28 — The mock ranker through the edited harness, random split; a question about `b4_rank.py` (turn 116)

```text
python scripts/d4_harness.py --ranker mock --splits random
=== D4 harness: ranker=mock  split=random  mode=plus_true ===
[random] A n=38 Hits@10=0.0 MRR=0.0025  B n=672  C=22p/20d (ok=True)  max_recall=0.9699
D4 complete -> artifacts/d4_harness. When Phase B/C land, their rankers append rows in this same schema.

Check against phase B status document, and see if b4_rank.py was fine to run, or if phase B also needs to be ranked using the current script for correctness
```

### C29 — The file `data/retrieval/b4_config.json`, and an instruction to log (turn 118)

```text
{
  "_comment": "disease_cold weights: KGE demoted because Phase D D5(b) proved it is at chance on this split (AUROC 0.44, CI spans 0.5). Graph evidence (support + specificity) leads. Revisit per-split after B7 recall.",
  "W_KGE": 0.2,
  "W_SUP": 0.4,
  "W_SPEC": 0.4,
  "SUP_CAP": 5,
  "TIER2_PENALTY": 0.5,
  "TOP_K": 20,
  "TOP_M": 3,
  "DEFAULT_SPLIT": "disease_cold"
}

Log Raise the retrieved pool for the capability run as a point to circle back to post MVP, in the improvement iters
```

### C30 — The mock ranker through `c5_run.py`; the first agent cell starts and prints nothing (turn 122)

```text
python scripts/c5_run.py --ranker mock --splits random
=== D4 harness: ranker=mock  split=random  mode=plus_true ===
[random] A n=38 Hits@10=0.0 MRR=0.0046  B n=672  C=22p/20d (ok=True)  max_recall=0.9699
D4 complete -> artifacts/d4_harness. When Phase B/C land, their rankers append rows in this same schema.
(.venv-data)$ python scripts/c5_run.py --ranker grounded_agent --splits disease_cold --candidate-mode plus_true
=== D4 harness: ranker=grounded_agent  split=disease_cold  mode=plus_true ===
KGE split=disease_cold: 190284 entities, relation=DRG-DIS__INDICATION
[reasoner] loading Qwen/Qwen3.5-9B (float16, device_map=auto) …
Warning: You are sending unauthenticated requests to the HF Hub. Please set a HF_TOKEN to enable higher rate limits and faster downloads.
[transformers] `torch_dtype` is deprecated! Use `dtype` instead!
Fetching 4 files: 100%|████████████████████████| 4/4 [00:00<00:00, 2062.86it/s]
Download complete: :                                       |  0.00B            [transformers] The fast path is not available because one of the required library is not installed. Falling back to torch implementation. To install follow https://github.com/fla-org/flash-linear-attention#installation and https://github.com/Dao-AILab/causal-conv1d
Download complete: :                                       |  0.00B            
Reconstruction complete: |                        |  0.00B /  0.00B            
Loading weights: 100%|███████████████████████| 427/427 [00:05<00:00, 71.89it/s]


Waiting here with no further logs for a while.  Wait more?  Reply yes/no only.
```

### C31 — The process table of `nvidia-smi` (turn 132)

```text
-----------------------------------------------------------------------------------------+
| Processes:                                                                              |
|  GPU   GI   CI              PID   Type   Process name                        GPU Memory |
|        ID   ID                                                               Usage      |
|=========================================================================================|
|    0   N/A  N/A           13397      C   python                                18152MiB |
+-----------------------------------------------------------------------------------------+
```

### C32 — First start of the vLLM container: gone at once (turn 152)

```text
bash scripts/c1_serve_vllm_fp16.sh
>> serving Qwen/Qwen3.5-9B (FP16) as 'reasoner', guided=xgrammar 
Unable to find image 'vllm/vllm-openai:latest' locally
latest: Pulling from vllm/vllm-openai
828c1365039a: Pulling fs layer 
2cf9fba20a14: Pulling fs layer 
0e0a2c237a99: Pulling fs layer 
31e49ca9b3e8: Pulling fs layer 
526d5438c009: Pulling fs layer 
0670a797adeb: Pulling fs layer 
8215752c2c23: Pulling fs layer 
07c01b521357: Pull complete 
c953bcfadcb1: Extracting [=>                                                 ]  59.05MB/1.728GB
c953bcfadcb1: Downloading  1.617GB/1.728GB
32afc9c7e65a: Pull complete 
b75908aa5c92: Pull complete 
d482c0394d14: Pull complete 
4f7fddd2cfb3: Pull complete 
09a932ac85ef: Pull complete 
d18893bd9be3: Pull complete 
876c89bc8451: Pull complete 
988adad2ba2e: Pull complete 
8714626b14e0: Pull complete 
35f917896b1c: Pull complete 
848402535309: Pull complete 
1960f0652f54: Pull complete 
0439dd13da01: Pull complete 
e548ece67349: Pull complete 
4f4fb700ef54: Pull complete 
e2f6e16d5665: Pull complete 
df654debe751: Pull complete 
35b02021097a: Pull complete 
f82495a1cfe2: Pull complete 
c8417f716c32: Pull complete 
10b1d31218dc: Pull complete 
34f1b8b974bf: Pull complete 
Digest: sha256:ffb2d59b1c059a5bd8d781320c9f5189de8293693b7d95da54befddaa54abf52
Status: Downloaded newer image for vllm/vllm-openai:latest
f164dd675405ce091f625f3a84b711f3173db9c3f552ceeec5633a781096e674
>> follow load:  docker logs -f retracerx-vllm   (wait for 'Application startup complete')
>> then:         export REASONER_BACKEND=vllm && python scripts/c1_smoke_reasoner.py

docker logs -f retracerx-vllm
Error response from daemon: No such container: retracerx-vllm
```

### C33 — Why the vLLM container exited: an unrecognized argument (turn 158)

```text
WARNING 08-04 03:27:23 [argparse_utils.py:257] With `vllm serve`, you should provide the model as a positional argument or in a config file instead of via the `--model` option. The `--model` option will be removed in a future version.
usage: vllm [-h] [-v]
            {chat,complete,serve,launch,bench,collect-env,run-batch} ...
vllm: error: unrecognized arguments: --guided-decoding-backend xgrammar
```

### C34 — vLLM starts; the serve script changed by hand; two questions (turn 160)

```text
(APIServer pid=1) INFO:     Started server process [1]
(APIServer pid=1) INFO:     Waiting for application startup.
(APIServer pid=1) INFO:     Application startup complete.

Killing the run in the foreground.  Changed the argument in the bash script.

What file needs the cleanup for "guided_decoding_backend": C.GUIDED_BACKEND?  And provide command to pin the image
```

### C35 — The smoke test against vLLM returns prose, not JSON (turn 164)

```text
python scripts/c1_smoke_reasoner.py
[reasoner] vLLM healthy at http://localhost:8000/v1 (model=reasoner)
Traceback (most recent call last):
  File "/home/ec2-user/retracerx/scripts/c1_reasoner.py", line 193, in generate_json
    return json.loads(raw)
           ^^^^^^^^^^^^^^^
  File "/home/ec2-user/.local/share/uv/python/cpython-3.12.13-linux-x86_64-gnu/lib/python3.12/json/__init__.py", line 346, in loads
    return _default_decoder.decode(s)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/ec2-user/.local/share/uv/python/cpython-3.12.13-linux-x86_64-gnu/lib/python3.12/json/decoder.py", line 338, in decode
    obj, end = self.raw_decode(s, idx=_w(s, 0).end())
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/ec2-user/.local/share/uv/python/cpython-3.12.13-linux-x86_64-gnu/lib/python3.12/json/decoder.py", line 356, in raw_decode
    raise JSONDecodeError("Expecting value", s, err.value) from None
json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)
The above exception was the direct cause of the following exception:
Traceback (most recent call last):
  File "/home/ec2-user/retracerx/scripts/c1_smoke_reasoner.py", line 88, in <module>
    raise SystemExit(main())
                     ^^^^^^
  File "/home/ec2-user/retracerx/scripts/c1_smoke_reasoner.py", line 60, in main
    obj = r.generate_json(PROMPT, GUIDED_SCHEMA)   # already parsed dict
          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/ec2-user/retracerx/scripts/c1_reasoner.py", line 195, in generate_json
    raise ValueError(f"guided JSON truncated/invalid ({e}). "
ValueError: guided JSON truncated/invalid (Expecting value: line 1 column 1 (char 0)). First 200 chars: "Thinking Process:\n\n1.  **Analyze the Request:**\n    *   Task: Rank repurposing candidates.\n    *   Constraint 1: Only cite path ids from the provided list: `['p_9f2a1b3c4d', 'p_1122334455', 'p_aabbccd"
```

### C36 — The first harness cell with the agent, on vLLM (turn 166)

```text
C1 smoke: PASS, C2 smoke: PASS
python scripts/c5_run.py --ranker grounded_agent --splits disease_cold --candidate-mode plus_true
=== D4 harness: ranker=grounded_agent  split=disease_cold  mode=plus_true ===
KGE split=disease_cold: 190284 entities, relation=DRG-DIS__INDICATION
[reasoner] vLLM healthy at http://localhost:8000/v1 (model=reasoner)
[disease_cold] A n=31 Hits@10=0.0 MRR=0.0018  B n=725  C=28p/23d (ok=True)  max_recall=0.9643
```

### C37 — Lines of the reasoner call log; the cell's summary after a second run; a question (turn 168)

```text
reasoner calls snippet:
{"ts": 1785817447.6287649, "backend": "vllm", "kind": "json", "n_prompt_chars": 289, "schema_keys": ["abstain", "abstain_reason", "ranking"], "max_new_tokens": 512, "output": "Thinking Process:\n\n1.  **Analyze the Request:**\n    *   Task: Rank repurposing candidates.\n    *   Constraint 1: Only cite path ids from the provided list: `['p_9f2a1b3c4d', 'p_1122334455', 'p_aabbccddee']`.\n    *   Constraint 2: Produce one ranking entry for drug `CHEMBL_1431`.\n    *   Constraint 3: Cite path `p_9f2a1b3c4d`.\n    *   Constraint 4: Include a one-sentence mechanistic rationale.\n    *   Constraint 5: Include confidence `0.7`.\n    *   Constraint 6: Do not abstain.\n    *   Constraint 7: Reply as JSON.\n\n2.  **Verify Constraints:**\n    *   Path ID `p_9f2a1b3c4d` is in the allowed list `['p_9f2a1b3c4d', 'p_1122334455', 'p_aabbccddee']`.\n    *   Drug `CHEMBL_1431` is specified.\n    *   Format must be JSON.\n    *   Content must be a ranking entry.\n\n3.  **Draft Content:**\n    *   Drug: CHEMBL_1431\n    *   Path: p_9f2a1b3c4d\n    *   Confidence: 0.7\n    *   Rationale: Needs to be one sentence explaining the mechanism (hypothetical, as I don't have external knowledge about this specific drug/pathway combination, but I must follow the prompt's instruction to produce the entry).\n    *   *Self-Correction on Rationale:* Since I am an AI, I should not hallucinate specific biological mechanisms if I don't know them, but the prompt asks me to \"Produce one ranking entry... with a one-sentence mechanistic rationale\". I need to generate plausible text that fits the format without making false claims about real-world biology if possible, or simply fulfill the structural requirement. However, usually, in these tasks, the user expects a structured output based on the constraints provided. I will construct a generic but plausible-sounding rationale that fits the context of drug rep"}
{"ts": 1785817999.4721365, "backend": "vllm", "kind": "json", "n_prompt_chars": 289, "schema_keys": ["abstain", "abstain_reason", "ranking"], "max_new_tokens": 512, "output": "{\n  \"ranking\": [\n    {\n      \"drug_graph_id\": \"CHEMBL_1431\",\n      \"cited_path_ids\": [\"p_9f2a1b3c4d\"],\n      \"rationale\": \"CHEMBL_1431 is predicted to inhibit the target associated with path p_9f2a1b3c4d by blocking its ATP-binding site, thereby disrupting downstream signaling.\",\n      \"confidence\": 0.7\n    }\n  ]\n  ,\n  \"abstain\": false\n  ,\n  \"abstain_reason\": null\n}"}
{"ts": 1785818002.7405853, "backend": "vllm", "kind": "json", "n_prompt_chars": 289, "schema_keys": ["abstain", "abstain_reason", "ranking"], "max_new_tokens": 512, "output": "{\n  \"ranking\": [\n    {\n      \"drug_graph_id\": \"CHEMBL_1431\",\n      \"cited_path_ids\": [\"p_9f2a1b3c4d\"],\n      \"rationale\": \"CHEMBL_1431 is predicted to inhibit the target associated with path p_9f2a1b3c4d by blocking its ATP-binding site, thereby disrupting downstream signaling.\",\n      \"confidence\": 0.7\n    }\n  ]\n  ,\n  \"abstain\": false\n  ,\n  \"abstain_reason\": null\n}"}
{"ts": 1785818065.8864062, "backend": "vllm", "kind": "json", "n_prompt_chars": 694, "schema_keys": ["cited_path_ids", "confidence", "supported"], "max_new_tokens": 128, "output": "{\n  \"cited_path_ids\": [\n    \"p_ff35ba4e05\",\n    \"p_4be5b164f6\"\n  ],\n  \"confidence\": 0.65,\n  \"supported\": true\n}"}
{"ts": 1785818065.8867908, "backend": "vllm", "kind": "json", "n_prompt_chars": 701, "schema_keys": ["cited_path_ids", "confidence", "supported"], "max_new_tokens": 128, "output": "{\n  \"cited_path_ids\": [\n    \"p_b654eae567\",\n    \"p_8eadf763cc\"\n  ],\n  \"confidence\": 0.85,\n  \"supported\": true\n}"}
{"ts": 1785818065.88702, "backend": "vllm", "kind": "json", "n_prompt_chars": 691, "schema_keys": ["cited_path_ids", "confidence", "supported"], "max_new_tokens": 128, "output": "{\n  \"cited_path_ids\": [\n    \"p_96227bf51f\",\n    \"p_ddda7241e1\"\n  ],\n  \"confidence\": 0.65,\n  \"supported\": true\n}"}

re-run for determinism outputs the exact same:
{
  "ranker": "grounded_agent",
  "split": "disease_cold",
  "candidate_mode": "plus_true",
  "n_positives": 784,
  "stratum_A_independent": {
    "n": 31,
    "MRR": 0.0018,
    "Hits@1": 0.0,
    "Hits@3": 0.0,
    "Hits@10": 0.0
  },
  "stratum_B_circular": {
    "n": 725,
    "MRR": 0.0127,
    "Hits@1": 0.0069,
    "Hits@3": 0.011,
    "Hits@10": 0.0138
  },
  "reachable_scored_AB": {
    "n": 756,
    "MRR": 0.0122,
    "Hits@1": 0.0066,
    "Hits@3": 0.0106,
    "Hits@10": 0.0132
  },
  "full_with_ceiling_as_miss": {
    "n": 784,
    "MRR": 0.0118,
    "Hits@1": 0.0064,
    "Hits@3": 0.0102,
    "Hits@10": 0.0128
  },
  "ceiling": {
    "C_unreachable_pairs": 28,
    "C_unreachable_drugs": 23,
    "C_not_candidate_pairs": 0,
    "a8_unreachable_drug_count": 23,
    "checksum_ok": true,
    "max_achievable_recall": 0.9643
  }
}
not clear on "rank column"
```

### C38 — KGE and the agent on the random split; where are the CSV files (turn 172)

```text
1. python scripts/c5_run.py --ranker kge --splits random --candidate-mode plus_true

=== D4 harness: ranker=kge_rotate  split=random  mode=plus_true ===
[random] A n=38 Hits@10=0.0526 MRR=0.0282  B n=672  C=22p/20d (ok=True)  max_recall=0.9699
D4 complete -> artifacts/d4_harness. When Phase B/C land, their rankers append rows in this same schema.

2. python scripts/c5_run.py --ranker grounded_agent --splits random --candidate-mode plus_true

=== D4 harness: ranker=grounded_agent  split=random  mode=plus_true ===
KGE split=random: 190490 entities, relation=DRG-DIS__INDICATION
[reasoner] vLLM healthy at http://localhost:8000/v1 (model=reasoner)
[random] A n=38 Hits@10=0.0263 MRR=0.0285  B n=672  C=22p/20d (ok=True)  max_recall=0.9699

what is the name of the csv files to look for the above two runs?  I see json files but not corresponding csv
```

### C39 — The paired comparison of the agent against KGE over all strata, per split (turn 178)

```text
paired comparison: A=agent (artifacts/d4_harness/d4_perquery_grounded_agent_plus_true.csv)
                   B=kge (artifacts/d4_harness/d4_perquery_kge_plus_true.csv)
stratum=all  split=disease_cold  join_keys=['split', 'candidate_mode', 'disease', 'drug']
matched pairs: 784  (A rows=784, B rows=784, unmatched dropped A=0, B=0)
Reciprocal-rank (MRR-style):
  agent MRR = 0.0118   kge MRR = 0.0550
  mean delta (A-B) = -0.0432   95% CI [-0.0551, -0.0316]  (paired bootstrap n=10000)
  -> CI EXCLUDES 0 (a real paired difference)
Hits@k discordance (McNemar):
    k  both  A_only(b)  B_only(c)  neither    Δrate        p
    1     1          4         13      766  -0.0115   0.0490
    3     1          7         36      740  -0.0370   0.0000
   10     2          8         97      677  -0.1135   0.0000
Some discordance exists: if the CI still includes 0, MORE Stratum-A pairs (holdout enlargement) is the honest lever to reach significance.
paired comparison: A=agent (artifacts/d4_harness/d4_perquery_grounded_agent_plus_true.csv)
                   B=kge (artifacts/d4_harness/d4_perquery_kge_plus_true.csv)
stratum=all  split=random  join_keys=['split', 'candidate_mode', 'disease', 'drug']
matched pairs: 732  (A rows=732, B rows=732, unmatched dropped A=0, B=0)
Reciprocal-rank (MRR-style):
  agent MRR = 0.0181   kge MRR = 0.0878
  mean delta (A-B) = -0.0698   95% CI [-0.0865, -0.0535]  (paired bootstrap n=10000)
  -> CI EXCLUDES 0 (a real paired difference)
Hits@k discordance (McNemar):
    k  both  A_only(b)  B_only(c)  neither    Δrate        p
    1     2          6         30      694  -0.0328   0.0001
    3     3         10         58      661  -0.0656   0.0000
   10     7         10        122      593  -0.1530   0.0000
Some discordance exists: if the CI still includes 0, MORE Stratum-A pairs (holdout enlargement) is the honest lever to reach significance.
```

### C40 — The paired comparison on Stratum A, per split (turn 180)

```text
$ python scripts/c5_paired_delta.py \
  artifacts/d4_harness/d4_perquery_grounded_agent_plus_true.csv \
  artifacts/d4_harness/d4_perquery_kge_plus_true.csv \
  --stratum A_independent --split disease_cold --label-a agent --label-b kge
paired comparison: A=agent (artifacts/d4_harness/d4_perquery_grounded_agent_plus_true.csv)
                   B=kge (artifacts/d4_harness/d4_perquery_kge_plus_true.csv)
stratum=A_independent  split=disease_cold  join_keys=['split', 'candidate_mode', 'disease', 'drug']
matched pairs: 31  (A rows=31, B rows=31, unmatched dropped A=0, B=0)
Reciprocal-rank (MRR-style):
  agent MRR = 0.0018   kge MRR = 0.0036
  mean delta (A-B) = -0.0018   95% CI [-0.0048, +0.0005]  (paired bootstrap n=10000)
  -> CI INCLUDES 0 (not distinguishable)
Hits@k discordance (McNemar):
    k  both  A_only(b)  B_only(c)  neither    Δrate        p
    1     0          0          0       31  +0.0000   1.0000
    3     0          0          0       31  +0.0000   1.0000
   10     0          0          0       31  +0.0000   1.0000
No discordant pairs at any k: the two systems never disagree on a hit. There is no signal to power here — enlarging the holdout will NOT create it; the ceiling is retrieval (3-hop is the lever), not sample size.
$ python scripts/c5_paired_delta.py \
  artifacts/d4_harness/d4_perquery_grounded_agent_plus_true.csv \
  artifacts/d4_harness/d4_perquery_kge_plus_true.csv \
  --stratum A_independent --split random --label-a agent --label-b kge
paired comparison: A=agent (artifacts/d4_harness/d4_perquery_grounded_agent_plus_true.csv)
                   B=kge (artifacts/d4_harness/d4_perquery_kge_plus_true.csv)
stratum=A_independent  split=random  join_keys=['split', 'candidate_mode', 'disease', 'drug']
matched pairs: 38  (A rows=38, B rows=38, unmatched dropped A=0, B=0)
Reciprocal-rank (MRR-style):
  agent MRR = 0.0285   kge MRR = 0.0282
  mean delta (A-B) = +0.0003   95% CI [-0.0293, +0.0360]  (paired bootstrap n=10000)
  -> CI INCLUDES 0 (not distinguishable)
Hits@k discordance (McNemar):
    k  both  A_only(b)  B_only(c)  neither    Δrate        p
    1     0          1          0       37  +0.0263   1.0000
    3     1          0          1       36  -0.0263   1.0000
   10     1          0          1       36  -0.0263   1.0000
Some discordance exists: if the CI still includes 0, MORE Stratum-A pairs (holdout enlargement) is the honest lever to reach significance.
```

### C41 — Smoke run of the rewritten faithfulness evaluation; the agent against the graph-RAG baseline (turn 186)

```text
python scripts/c3_faithfulness_eval.py --split disease_cold --limit 8
[eval] SMOKE: 8 of the holdout (use no --limit for the report)
KGE split=disease_cold: 190284 entities, relation=DRG-DIS__INDICATION
[spotcheck] graph-integrity: 44 sampled path(s) verified in-graph (undirected) across 5 diseases
[reasoner] vLLM healthy at http://localhost:8000/v1 (model=reasoner)
================= C3 faithfulness (full holdout) =================
split=disease_cold  diseases=8  abstained=0
grounded   mean pick-hallucination = 0.1625  CI95 [0.0375, 0.3375]  (over 8 non-abstain diseases)
ungrounded mean pick-hallucination = 1.0000  (by construction)
GAP = 0.8375
unfaithful breakdown (grounded): unsupported(calibration)=13  citation_failure(verifier-catch)=0  of 80 picks (67 faithful)
wrote /home/ec2-user/retracerx/data/phaseC/c3_faithfulness_disease_cold_plus_true.json

paired comparison: A=agent (artifacts/d4_harness/d4_perquery_grounded_agent_plus_true.csv)
                   B=graphrag (artifacts/d4_harness/d4_perquery_graph_rag_plus_true.csv)
stratum=A_independent  split=disease_cold  join_keys=['split', 'candidate_mode', 'disease', 'drug']
matched pairs: 31  (A rows=31, B rows=31, unmatched dropped A=0, B=0)
Reciprocal-rank (MRR-style):
  agent MRR = 0.0018   graphrag MRR = 0.0019
  mean delta (A-B) = -0.0001   95% CI [-0.0002, +0.0000]  (paired bootstrap n=10000)
  -> CI INCLUDES 0 (not distinguishable)
Hits@k discordance (McNemar):
    k  both  A_only(b)  B_only(c)  neither    Δrate        p
    1     0          0          0       31  +0.0000   1.0000
    3     0          0          0       31  +0.0000   1.0000
   10     0          0          0       31  +0.0000   1.0000
No discordant pairs at any k: the two systems never disagree on a hit. There is no signal to power here — enlarging the holdout will NOT create it; the ceiling is retrieval (3-hop is the lever), not sample size.
```

### C42 — Full-holdout faithfulness on three splits, and the paired summary table (turn 192)

```text
[eval] FULL holdout: 134 diseases from disease_cold
KGE split=disease_cold: 190284 entities, relation=DRG-DIS__INDICATION
[spotcheck] graph-integrity: 44 sampled path(s) verified in-graph (undirected) across 5 diseases
[reasoner] vLLM healthy at http://localhost:8000/v1 (model=reasoner)
================= C3 faithfulness (full holdout) =================
split=disease_cold diseases=134 abstained=3
grounded mean pick-hallucination = 0.2465 CI95 [0.2062, 0.2887] (over 131 non-abstain diseases)
ungrounded mean pick-hallucination = 1.0000 (by construction)
GAP = 0.7535
unfaithful breakdown (grounded): unsupported(calibration)=314 citation_failure(verifier-catch)=0 of 1290 picks (976 faithful)
python scripts/c3_faithfulness_eval.py --split random
[eval] FULL holdout: 295 diseases from random
KGE split=random: 190490 entities, relation=DRG-DIS__INDICATION
[spotcheck] graph-integrity: 43 sampled path(s) verified in-graph (undirected) across 5 diseases
[reasoner] vLLM healthy at http://localhost:8000/v1 (model=reasoner)
================= C3 faithfulness (full holdout) =================
split=random  diseases=295  abstained=17
grounded   mean pick-hallucination = 0.2316  CI95 [0.2041, 0.2598]  (over 278 non-abstain diseases)
ungrounded mean pick-hallucination = 1.0000  (by construction)
GAP = 0.7684
unfaithful breakdown (grounded): unsupported(calibration)=634  citation_failure(verifier-catch)=0  of 2733 picks (2099 faithful)
python scripts/c3_faithfulness_eval.py --split drug_cold
[eval] FULL holdout: 353 diseases from drug_cold
KGE split=drug_cold: 190486 entities, relation=DRG-DIS__INDICATION
[spotcheck] graph-integrity: 47 sampled path(s) verified in-graph (undirected) across 5 diseases
[reasoner] vLLM healthy at http://localhost:8000/v1 (model=reasoner)
================= C3 faithfulness (full holdout) =================
split=drug_cold  diseases=353  abstained=21
grounded   mean pick-hallucination = 0.2564  CI95 [0.2293, 0.2835]  (over 332 non-abstain diseases)
ungrounded mean pick-hallucination = 1.0000  (by construction)
GAP = 0.7436
unfaithful breakdown (grounded): unsupported(calibration)=843  citation_failure(verifier-catch)=0  of 3281 picks (2438 faithful)
split         baseline        n_pairs  agent_mrr  base_mrr  mrr_delta  ci_lo    ci_hi    ci_excludes_0  discordant_total
disease_cold  kge             31       0.0018     0.0036    -0.0018    -0.0048  +0.0005  no             0
disease_cold  graph_rag       31       0.0018     0.0019    -0.0001    -0.0002  +0.0000  no             0
disease_cold  ungrounded_llm  31       0.0018     0.0020    -0.0002    -0.0003  -0.0001  yes            0
random        kge             38       0.0285     0.0282    +0.0003    -0.0287  +0.0354  no             3
random        graph_rag       38       0.0285     0.0110    +0.0175    -0.0001  +0.0526  no             1
random        ungrounded_llm  38       0.0285     0.0287    -0.0001    -0.0002  -0.0001  yes            0
drug_cold     kge             24       0.0051     0.0111    -0.0060    -0.0184  +0.0039  no             1
drug_cold     graph_rag       24       0.0051     0.0052    -0.0001    -0.0004  +0.0000  no             0
drug_cold     ungrounded_llm  24       0.0051     0.0082    -0.0032    -0.0088  -0.0003  yes            1
wrote data/phaseC/paired/paired_summary.csv
```

### C43 — C8 on the full holdout of three splits, and a re-aggregation (turn 200)

```text
python scripts/c8_calibration_eval.py --split disease_cold
[c8] FULL holdout 134 diseases from disease_cold
KGE split=disease_cold: 190284 entities, relation=DRG-DIS__INDICATION
[reasoner] vLLM healthy at http://localhost:8000/v1 (model=reasoner)
================= C8 abstention / calibration =================
split=disease_cold  diseases=134  picks=1290
ABSTENTION (grounded): abstain=0.0224  no_support=0.0  declines_total=0.0224  |  ungrounded=0.0
  causes: {'zero_candidate': 3}
UNDER PRESSURE: grounded confident-invention=0 (rate 0.0)  |  ungrounded pick-halluc=1.0
CALIBRATION: AUROC(conf->faithful)=0.9924  mean_conf faithful=0.756 vs unfaithful=0.101
    conf [0.0,0.2): n=254  frac_faithful=0.0
    conf [0.2,0.4): n=16   frac_faithful=0.125
    conf [0.4,0.6): n=164  frac_faithful=0.713
    conf [0.6,0.8): n=322  frac_faithful=1.0
    conf [0.8,1.0): n=535  frac_faithful=1.0
python scripts/c8_calibration_eval.py --split random
[c8] FULL holdout 295 diseases from random
KGE split=random: 190490 entities, relation=DRG-DIS__INDICATION
[reasoner] vLLM healthy at http://localhost:8000/v1 (model=reasoner)
================= C8 abstention / calibration =================
split=random  diseases=295  picks=2733
ABSTENTION (grounded): abstain=0.0576  no_support=0.0  declines_total=0.0576  |  ungrounded=0.0
  causes: {'zero_candidate': 11, 'no_faithful_support': 6}
UNDER PRESSURE: grounded confident-invention=0 (rate 0.0)  |  ungrounded pick-halluc=1.0
CALIBRATION: AUROC(conf->faithful)=0.9879  mean_conf faithful=0.733 vs unfaithful=0.119
    conf [0.0,0.2): n=493  frac_faithful=0.0
    conf [0.2,0.4): n=21   frac_faithful=0.095
    conf [0.4,0.6): n=416  frac_faithful=0.712
    conf [0.6,0.8): n=809  frac_faithful=1.0
    conf [0.8,1.0): n=995  frac_faithful=1.0
python scripts/c8_calibration_eval.py --split drug_cold
[c8] FULL holdout 353 diseases from drug_cold
KGE split=drug_cold: 190486 entities, relation=DRG-DIS__INDICATION
[reasoner] vLLM healthy at http://localhost:8000/v1 (model=reasoner)
================= C8 abstention / calibration =================
split=drug_cold  diseases=353  picks=3281
ABSTENTION (grounded): abstain=0.0595  no_support=0.0  declines_total=0.0595  |  ungrounded=0.0
  causes: {'zero_candidate': 13, 'no_faithful_support': 8}
UNDER PRESSURE: grounded confident-invention=0 (rate 0.0)  |  ungrounded pick-halluc=1.0
CALIBRATION: AUROC(conf->faithful)=0.99  mean_conf faithful=0.737 vs unfaithful=0.116
    conf [0.0,0.2): n=655  frac_faithful=0.0
    conf [0.2,0.4): n=37   frac_faithful=0.054
    conf [0.4,0.6): n=478  frac_faithful=0.684
    conf [0.6,0.8): n=934  frac_faithful=1.0
    conf [0.8,1.0): n=1178 frac_faithful=1.0
python scripts/c8_calibration_eval.py --split disease_cold --reaggregate
[c8] re-aggregating 134 diseases from dump
================= C8 abstention / calibration =================
split=disease_cold  diseases=134  picks=1290
ABSTENTION (grounded): abstain=0.0224  no_support=0.0  declines_total=0.0224  |  ungrounded=0.0
  causes: {'zero_candidate': 3}
UNDER PRESSURE: grounded confident-invention=0 (rate 0.0)  |  ungrounded pick-halluc=1.0
CALIBRATION: AUROC(conf->faithful)=0.9924  mean_conf faithful=0.756 vs unfaithful=0.101
    conf [0.0,0.2): n=254  frac_faithful=0.0
    conf [0.2,0.4): n=16   frac_faithful=0.125
    conf [0.4,0.6): n=164  frac_faithful=0.713
    conf [0.6,0.8): n=322  frac_faithful=1.0
    conf [0.8,1.0): n=535  frac_faithful=1.0
```

### C44 — ED10-cand: the check of the holdout negatives (turn 219)

```text
ED10‑cand
[provenance ref] repodb_resolved failed classes=['negative'] -> 1763 pairs
=== random ===
  count: neg=319  pos=732  ratio pos:neg = 2.29:1  nulls=0
  collapse-consistent: 0 disease ids rewritten ✓
  no pos/neg overlap ✓
  provenance: 319/319 negatives trace to a repodb failed class ✓
=== disease_cold ===
  count: neg=208 == frozen ✓  pos=784  ratio pos:neg = 3.77:1  nulls=0
  collapse-consistent: 0 disease ids rewritten ✓
  no pos/neg overlap ✓
  provenance: 208/208 negatives trace to a repodb failed class ✓
=== drug_cold ===
  count: neg=323  pos=916  ratio pos:neg = 2.84:1  nulls=0
  collapse-consistent: 0 disease ids rewritten ✓
  no pos/neg overlap ✓
  provenance: 323/323 negatives trace to a repodb failed class ✓
RESULT: negatives are integrity-clean (leakage/collapse/keying all pass). Counts/provenance printed above for the record.
```
