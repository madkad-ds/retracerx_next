# ReTraceRx — Conversation record: Phase E (deployment, demo and report) — Part 8 of 12: evidence — pasted output 2 of 2

Word-for-word material for the Phase E conversation record (Parts 1–5, prefix
`RETRACERX_CHATDOC_E_Deploy_Demo_Report_`). Nothing here is new analysis, and everything is
reproduced as the chat left it.

## Appendix C — Terminal output and other material as the user pasted it (continued)

C14–C21. The notes at the head of Appendix C are in Part 7.

### C14 — What the explorer showed for two diseases; a warning from the terminal (turn 44)

The whole message. Read in §6.4 and §8.1 F6.

```text
shook out a couple of responses.  Hypercholestrolemia split disease_cold has top 3 abstained, 4th is phenytoin (conf 0.65, verified citations) and ungrounded baseline are all statins.  Diabetes has glutamic acid (conf 0.65, verified citations) at top 1 and metformin as top 1 in ungrounded.  This is a result of the hop ceiling, I am aware but just logging it feels a little silly.

`st.components.v1.html` will be removed after 2026-06-01.
2026-08-07 10:10:59.864 Please replace `st.components.v1.html` with `st.iframe`.
keeps showing up on terminal
```

### C15 — The closing table of the demo picker; the user's question (turn 52)

The first and the last line are the user's. The command line is not in the paste. Read in §6.5.

```text
from e6 helper:
=== best demo candidates (grounded recovers a recognizable true drug, ideally where ungrounded misses) ===
  score 182  rank 1   ✓  BIOTIN  (MONDO_0020699)  ← ungrounded MISSES
  score 170  rank 5   ✓  TAZEMETOSTAT  (MONDO_0017387)  ← ungrounded MISSES
  score 139  rank 2   ✓  CARBAMAZEPINE  (EFO_1001219)
  score 136  rank 3   ✓  DEXAMETHASONE  (MONDO_0019801)
  score 136  rank 3   ✓  METHOTREXATE  (MONDO_0018944)
  score 133  rank 4   ✓  RITONAVIR  (EFO_0000764)
  score 133  rank 4   ✓  LIOTHYRONINE  (EFO_1000916)
  score 130  rank 5   ✓  CIMETIDINE  (EFO_0007549)
  score 121  rank 8   ✓  PROMETHAZINE  (EFO_0007533)

however, these are drug names - how to map them to disease(s)? i.e. for what disease does ungrounded miss TAZEMETOSTAT
```

### C16 — The C3 faithfulness file of the headline split, first 60 lines (turn 56)

The first of the six look-ups the reply of turn 55 asked for; the paste ends there. Read in §6.6.

```text
echo "== c3 faithfulness =="; python -m json.tool data/phaseC/c3_faithfulness_disease_cold_plus_true.json | head -60
== c3 faithfulness ==
{
    "split": "disease_cold",
    "mode": "plus_true",
    "n_diseases": 134,
    "n_abstain": 3,
    "grounded": {
        "mean_pick_hallucination": 0.2465,
        "ci95": [
            0.2062,
            0.2887
        ],
        "totals": {
            "n_picks": 1290,
            "n_faithful": 976,
            "n_unsupported": 314,
            "n_citation_failure": 0,
            "n_abstain": 3
        },
        "unfaithful_breakdown": {
            "unsupported_calibration": 314,
            "citation_failure_verifier_catch": 0
        }
    },
    "ungrounded_free": {
        "mean_pick_hallucination": 1.0,
        "note": "by construction (no paths)"
    },
    "hallucination_gap": 0.7535,
    "per_disease": [
        {
            "disease": "DOID_10718",
            "grounded": {
                "abstain": false,
                "n_picks": 10,
                "n_faithful": 8,
                "n_unsupported": 2,
                "n_citation_failure": 0,
                "pick_level_hallucination": 0.2
            },
            "ungrounded_free": {
                "n_mapped": 5,
                "n_picks": 5,
                "n_faithful": 0,
                "n_real_citations": 0,
                "n_hallucinated_citations": 0,
                "pick_level_hallucination": 1.0,
                "claim_level_hallucination": 0.0
            }
        },
        {
            "disease": "DOID_1947",
            "grounded": {
                "abstain": false,
                "n_picks": 10,
                "n_faithful": 3,
                "n_unsupported": 7,
                "n_citation_failure": 0,
                "pick_level_hallucination": 0.7
            },
            "ungrounded_free": {
```

### C17 — The C8 calibration file, the head of the paired summary, the D3 metrics file, the D4 per-query tables (turn 58)

The other five look-ups. `paired_summary.csv` is shown to its eighth line only. Read in §6.6.

```text
echo "== c8 calibration =="; python -m json.tool data/phaseC/c8/c8_calibration_disease_cold.json | head -90
== c8 calibration ==
{
    "split": "disease_cold",
    "mode": "plus_true",
    "n_diseases": 134,
    "n_picks": 1290,
    "abstention": {
        "grounded_abstain_rate": 0.0224,
        "grounded_no_support_rate": 0.0,
        "grounded_answer_rate": 0.9776,
        "grounded_declines_total_rate": 0.0224,
        "ungrounded_abstain_rate": 0.0,
        "abstain_causes": {
            "zero_candidate": 3
        }
    },
    "hallucination_under_pressure": {
        "grounded_confident_but_unverifiable": 0,
        "grounded_confident_invention_rate": 0.0,
        "ungrounded_pick_hallucination": 1.0,
        "note": "grounded never confidently invents (citation-enum + verify); ungrounded always answers, 0 grounded citations"
    },
    "calibration": {
        "auroc_confidence_predicts_faithful": 0.9924,
        "mean_conf_faithful": 0.756,
        "mean_conf_unfaithful": 0.101,
        "reliability_bins": [
            {
                "bin": "[0.0,0.2)",
                "n": 254,
                "frac_faithful": 0.0
            },
            {
                "bin": "[0.2,0.4)",
                "n": 16,
                "frac_faithful": 0.125
            },
            {
                "bin": "[0.4,0.6)",
                "n": 164,
                "frac_faithful": 0.713
            },
            {
                "bin": "[0.6,0.8)",
                "n": 322,
                "frac_faithful": 1.0
            },
            {
                "bin": "[0.8,1.0)",
                "n": 535,
                "frac_faithful": 1.0
            }
        ],
        "caveat": "faithful~=supported under guided decoding; confidence emitted alongside supported -> self-consistency, not external calibration"
    }
}

echo "== paired_summary.csv =="; head -8 data/phaseC/paired/paired_summary.csv
== paired_summary.csv ==
split,baseline,n_pairs,agent_mrr,base_mrr,mrr_delta,ci_lo,ci_hi,ci_excludes_0,discordant_total
disease_cold,kge,31,0.0018,0.0036,-0.0018,-0.0048,+0.0005,no,0
disease_cold,graph_rag,31,0.0018,0.0019,-0.0001,-0.0002,+0.0000,no,0
disease_cold,ungrounded_llm,31,0.0018,0.0020,-0.0002,-0.0003,-0.0001,yes,0
random,kge,38,0.0285,0.0282,+0.0003,-0.0287,+0.0354,no,3
random,graph_rag,38,0.0285,0.0110,+0.0175,-0.0001,+0.0526,no,1
random,ungrounded_llm,38,0.0285,0.0287,-0.0001,-0.0002,-0.0001,yes,0
drug_cold,kge,24,0.0051,0.0111,-0.0060,-0.0184,+0.0039,no,1

echo "== d3 metrics =="; python -m json.tool artifacts/d3_eval/d3_metrics_disease_cold_plus_true.json | head -80
== d3 metrics ==
{
    "split": "disease_cold",
    "candidate_mode": "plus_true",
    "ind_relation": "DRG-DIS__INDICATION",
    "n_positives": 784,
    "stratum_A_independent": {
        "n": 31,
        "MRR": 0.0036,
        "Hits@1": 0.0,
        "Hits@3": 0.0,
        "Hits@10": 0.0
    },
    "stratum_B_circular": {
        "n": 725,
        "MRR": 0.0593,
        "Hits@1": 0.0193,
        "Hits@3": 0.051,
        "Hits@10": 0.1366
    },
    "reachable_scored_AB": {
        "n": 756,
        "MRR": 0.057,
        "Hits@1": 0.0185,
        "Hits@3": 0.0489,
        "Hits@10": 0.131
    },
    "full_with_ceiling_as_miss": {
        "n": 784,
        "MRR": 0.055,
        "Hits@1": 0.0179,
        "Hits@3": 0.0472,
        "Hits@10": 0.1263
    },
    "ceiling": {
        "C_unreachable_pairs": 28,
        "C_unreachable_drugs": 23,
        "C_not_candidate_pairs": 0,
        "a8_unreachable_drug_count": 23,
        "checksum_ok": true,
        "max_achievable_recall": 0.9643,
        "max_recall_reachability_only": 0.9643
    },
    "note": "Stratum A is PRIMARY. plus_true = capability eval (record); whitelist = deployment ceiling. C_unreachable = reachability ceiling; C_not_candidate only appears in whitelist mode (reachable drug absent from the 1,565)."
}

== locate d4 per-query long table ==
./artifacts/d4_harness/d4_perquery_graph_rag_plus_true.csv
./artifacts/d4_harness/d4_perquery_grounded_agent_plus_true.csv
./artifacts/d4_harness/d4_perquery_kge_plus_true.csv
./artifacts/d4_harness/d4_perquery_mock_plus_true.csv
./artifacts/d4_harness/d4_perquery_ungrounded_llm_plus_true.csv
./artifacts/d4_harness/d4_perquery_grounded_agent_plus_true.csv
ranker,split,candidate_mode,disease,drug,stratum,rank
grounded_agent,random,plus_true,EFO_0000274,CHEMBL1200386,B_circular,158
grounded_agent,random,plus_true,EFO_0000274,CHEMBL1201360,A_independent,250
```

### C18 — The D7 folder, and the change of deliverable (turn 62)

The whole message: a folder listing, then the user's three paragraphs (also in §3.2). The attached table of criteria is not in the transcript.

```text
ls -la artifacts/d7_stats
total 36
drwxr-xr-x. 2 ec2-user ec2-user   178 Aug  8 09:35 .
drwxr-xr-x. 9 ec2-user ec2-user   155 Aug  8 09:32 ..
-rw-r--r--. 1 ec2-user ec2-user  1580 Aug  8 09:34 d7_paired_grounded_agent_vs_kge_rotate.json
-rw-r--r--. 1 ec2-user ec2-user  1601 Aug  8 09:35 d7_paired_grounded_agent_vs_ungrounded_llm.json
-rw-r--r--. 1 ec2-user ec2-user   250 Aug  8 09:32 d7_paired_kge_rotate_vs_mock.json
-rw-r--r--. 1 ec2-user ec2-user 22168 Aug  8 09:35 d7_percell_ci.csv

Ran d7_percell_ci.py straight and pairwise.  Above are the files and location.

I checked on the deliverables, and a report is needed, so a dashboard doesn't fit well
"Document detailing the Graph-RAG architecture and methodology. Includes performance analysis from the grounded vs. ungrounded vs. KGE ablation studies, indication recovery/faithfulness data,  and section on system limitations."

of the table attached and removing the asterisked metric/criterion from this iteration, list which have been completed and can be included in report and which ones have not.
```

### C19 — The three D5(b) discrimination files (turn 66)

The whole message. The closing brace of each file is not in the paste. Read in §6.6 and §8.5 O49, O50, O55.

```text
cat artifacts/d5_discrimination/d5b_discrimination_disease_cold.json
{
  "split": "disease_cold",
  "ind_relation": "DRG-DIS__INDICATION",
  "n_pos_total": 784,
  "n_neg_total": 208,
  "neg_dropped_vocab": 0,
  "C_unreachable_pos": 28,
  "discrimination": {
    "full_AB": {
      "n_pos": 756,
      "n_neg": 208,
      "pos_dropped_vocab": 0,
      "neg_dropped_vocab": 0,
      "prevalence": 0.7842,
      "AUROC": 0.4767,
      "AUROC_95CI": [
        0.4356,
        0.5189
      ],
      "AUPRC": 0.7873,
      "AUPRC_95CI": [
        0.7529,
        0.8205
      ]
    },
    "A_only": {
      "n_pos": 31,
      "n_neg": 208,
      "pos_dropped_vocab": 0,
      "neg_dropped_vocab": 0,
      "prevalence": 0.1297,
      "AUROC": 0.4435,
      "AUROC_95CI": [
        0.3326,
        0.556
      ],
      "AUPRC": 0.1831,
      "AUPRC_95CI": [
        0.0876,
        0.3049
      ]
    }
  },
  "note": "AUROC on held-out pos vs frozen-holdout neg; AUPRC baseline = prevalence. full_AB = reachable positives; A_only = graph-independent (honest) positives."

cat artifacts/d5_discrimination/d5b_discrimination_drug_cold.json
{
  "split": "drug_cold",
  "ind_relation": "DRG-DIS__INDICATION",
  "n_pos_total": 916,
  "n_neg_total": 323,
  "neg_dropped_vocab": 0,
  "C_unreachable_pos": 32,
  "discrimination": {
    "full_AB": {
      "n_pos": 884,
      "n_neg": 323,
      "pos_dropped_vocab": 0,
      "neg_dropped_vocab": 0,
      "prevalence": 0.7324,
      "AUROC": 0.5076,
      "AUROC_95CI": [
        0.4726,
        0.5454
      ],
      "AUPRC": 0.7429,
      "AUPRC_95CI": [
        0.7075,
        0.7762
      ]
    },
    "A_only": {
      "n_pos": 24,
      "n_neg": 323,
      "pos_dropped_vocab": 0,
      "neg_dropped_vocab": 0,
      "prevalence": 0.0692,
      "AUROC": 0.5396,
      "AUROC_95CI": [
        0.4058,
        0.665
      ],
      "AUPRC": 0.1856,
      "AUPRC_95CI": [
        0.0629,
        0.3535
      ]
    }
  },
  "note": "AUROC on held-out pos vs frozen-holdout neg; AUPRC baseline = prevalence. full_AB = reachable positives; A_only = graph-independent (honest) positives."

cat artifacts/d5_discrimination/d5b_discrimination_random.json
{
  "split": "random",
  "ind_relation": "DRG-DIS__INDICATION",
  "n_pos_total": 732,
  "n_neg_total": 319,
  "neg_dropped_vocab": 0,
  "C_unreachable_pos": 22,
  "discrimination": {
    "full_AB": {
      "n_pos": 710,
      "n_neg": 319,
      "pos_dropped_vocab": 0,
      "neg_dropped_vocab": 0,
      "prevalence": 0.69,
      "AUROC": 0.437,
      "AUROC_95CI": [
        0.3977,
        0.4759
      ],
      "AUPRC": 0.6509,
      "AUPRC_95CI": [
        0.6122,
        0.6914
      ]
    },
    "A_only": {
      "n_pos": 38,
      "n_neg": 319,
      "pos_dropped_vocab": 0,
      "neg_dropped_vocab": 0,
      "prevalence": 0.1064,
      "AUROC": 0.4465,
      "AUROC_95CI": [
        0.3596,
        0.5379
      ],
      "AUPRC": 0.0941,
      "AUPRC_95CI": [
        0.067,
        0.1434
      ]
    }
  },
  "note": "AUROC on held-out pos vs frozen-holdout neg; AUPRC baseline = prevalence. full_AB = reachable positives; A_only = graph-independent (honest) positives."
```

### C20 — The user's related-work table, and a question (turn 68)

The whole message. The table is the user's own text, not output of the box.

```text
| # | Reference (title, authors, year) | How your project differs or extends it |
|---|----------------------------------|----------------------------------------|
| 1 | Chandak, P., Huang, K., & Zitnik, M. (2023). Building a knowledge graph to enable precision medicine. Scientific data, 10(1), 67. | Provides the knowledge substrate and a temporal holdout validation protocol. Current project adds an agentic LLM retrieval-and-reasoning layer and an explicit faithfulness verification layer that PrimeKG itself does not provide. |
| 2 | Lee, N., Brouwer, E.D., Hajiramezanali, E., Park, C., & Scalia, G. (2025). RAG-Enhanced Collaborative LLM Agents for Drug Discovery. AAAI Conference on Artificial Intelligence. | CLADD is a multi agent RAG system over biomedical knowledge bases that runs on commercial APIs without fine-tuning. Current project self-hosts a fine-tuned reasoner, adds an automatic hallucination metric, and benchmarks serving throughput/cost. |
| 3 | Wang, Z. P., Li, X., Matsumoto, N., Venkatesan, M., Chang, J. H., Moran, J., Choi, H., Li, B., Meng, Y., Hernandez, M. E., & Moore, J. H. (2025). Drug repurposing for Alzheimer's disease using a graph-of-thoughts based large language model to infer drug-disease relationships in a comprehensive knowledge graph. BioData mining, 18(1), 51. | Uses a frontier LLM to reason over PrimeKG paths. Current project constrains citations to retrieved edges, measures the resulting hallucination rate, and runs an ablation isolating the contribution of grounding. |
| 4 | Abdullahi, T., Gemou, I., Nayak, N. V., Murtaza, G., Bach, S. H., Eickhoff, C., & Singh, R. (2025, August). K-paths: Reasoning over graph paths for drug repurposing and drug interaction prediction. In Proceedings of the 31st ACM SIGKDD Conference on Knowledge Discovery and Data Mining V. 2 (pp. 5-16). | Focuses on path based reasoning quality. Current project packages path reasoning into a deployable, served agent with natural language evidence and verifiable citations. |
| 5 | Huang, K., Fu, T., Gao, W., Zhao, Y., Roohani, Y., Leskovec, J., ... & Zitnik, M. (2024). A foundation model for clinician centered drug repurposing. Nature Medicine, 30(9), 2635-2646. | A specialized GNN for zero-shot repurposing. Current project uses a KGE link predictor as a comparable structural baseline/tool and shows that an LLM layer adds interpretable, auditable mechanistic explanations on top of structural scores. |
| 6 | KGE methods: TransE (Bordes et al., 2013), RotatE (Sun et al., 2019); PyKEEN (Ali et al., 2021) | Used as both a candidate scoring tool inside the agent and as a pure structural baseline to demonstrate the added value (and added risk) of LLM reasoning. |

List what other related work claims are needed?
```

### C21 — The user's sketch of a simpler diagram (turn 76)

The whole message. By the user's own word the sketch contains errors; the reply's six corrections are in §8.3.

```text
Can you create a simpler version as well, something like this (but not this, as it contains errors)
[Disease query] ──▶ Agent (LangGraph, reasoner = Qwen3.5-9B) ◀─────────────┐
                              │  plan → retrieve → reason → verify            │
                              ▼                                               │
        ┌─────────────────────────────────────────────┐   evidence paths,    │
        │ Tools                                        │   scores, citations  │
        │ • Entity Linker (disease/drug → CURIE)       │                      │
        │ • KG Path-Finder (OptimusKG, Neo4j Cypher)   │──┐                    │
        │ • KGE Scorer (PyKEEN)                         │  │ graph queries      │
        │ • Property Tool (TxGemma-Predict: tox/ADMET) │  │                    │
        └─────────────────────────────────────────────┘  │                    │
                              │                            ▼                    │
                              │             ┌──────────────────────────────┐   │
                              │             │ OptimusKG (Neo4j)            │   │
                              │             │ + Broad Hub drug space/annot │   │
                              │             └──────────────────────────────┘   │
                              ▼                                                 │
                Faithfulness verifier (cited paths must exist) ────────────────┘
                              │
                              ▼
   [Ranked candidates + mechanistic evidence paths + faithfulness score]  ──▶ evaluated vs drugrepurposing.info gold set
```
