# ReTraceRx — Conversation record: Phase B (Graph-RAG retrieval) — Part 8 of 12: evidence — pasted output, turns 78–130

Word-for-word material for the Phase B conversation record (Parts 1 to 5). Nothing here is new
analysis, and everything is reproduced as the chat left it.

## Appendix C — Terminal output and results as the user pasted them (continued)

Each block is a user message, whole. C1–C24 are in Part 7. Section references point into Part 3
(§6) and Part 4 (§8). The outputs C26–C39 were produced with the 31-type, three-hop metapath, C40
and C41 with two interim states of the file (Part 2, §5.3), C42–C47 with the final 27-type, two-hop
one.

### C25 — The KGE artifacts are in place (turn 78)

```
ls artifacts/kge_rotate_disease_cold/trained_model.pkl \
   artifacts/kge_data/disease_cold/train_factory \
   artifacts/kge_data/disease_cold/d1_meta.json
artifacts/kge_data/disease_cold/d1_meta.json  artifacts/kge_rotate_disease_cold/trained_model.pkl
artifacts/kge_data/disease_cold/train_factory:
base.pth  entity_to_id.tsv.gz  numeric_triples.tsv.gz  relation_to_id.tsv.gz
```

### C26 — `b4_rank.py`, first run (turn 80)

Script weights 0.6 / 0.3 / 0.1; no edge counts yet, so the specificity term is flat (Part 4, §8.1 F6).

```
python scripts/b4_rank.py MONDO_0005148 --split disease_cold
WARN: no census_counts in b3_rel_types.json — specificity is neutral (0.5).
KGE split=disease_cold: 190284 entities, relation=DRG-DIS__INDICATION
MONDO_0005148: 20 ranked candidates (20 KGE-scored, 0 null)
  # 1 CHEMBL575060     GLUTAMIC ACID            score=0.7586 | kge=-19.299 sup=6 spec=0.500 | paths=3 tier1
  # 2 CHEMBL1200430    ESTRADIOL ACETATE        score=0.6975 | kge=-18.517 sup=1 spec=0.375 | paths=1 tier2
  # 3 CHEMBL559        DEXTROTHYROXINE          score=0.6812 | kge=-18.584 sup=1 spec=0.375 | paths=1 tier2
  # 4 CHEMBL2103830    FOSTAMATINIB             score=0.6763 | kge=-19.636 sup=10 spec=0.500 | paths=3 tier1
  # 5 CHEMBL54922      PROLINE                  score=0.6734 | kge=-18.667 sup=1 spec=0.500 | paths=1 tier1
  # 6 CHEMBL930        GLUTAMINE                score=0.6537 | kge=-18.992 sup=2 spec=0.500 | paths=2 tier1
  # 7 CHEMBL628        PENTOXIFYLLINE           score=0.6530 | kge=-18.750 sup=1 spec=0.500 | paths=1 tier1
  # 8 CHEMBL34259      METHOTREXATE             score=0.6440 | kge=-19.226 sup=3 spec=0.375 | paths=3 tier2
  # 9 CHEMBL1434       MINOCYCLINE              score=0.6411 | kge=-19.044 sup=2 spec=0.500 | paths=2 tier1
  #10 CHEMBL1195       PROPOXYCAINE             score=0.6307 | kge=-19.087 sup=2 spec=0.500 | paths=2 tier1
  #11 CHEMBL1511       ESTRADIOL VALERATE       score=0.6089 | kge=-18.879 sup=1 spec=0.375 | paths=1 tier2
  #12 CHEMBL1730       CEFOTAXIME               score=0.6073 | kge=-18.886 sup=1 spec=0.375 | paths=1 tier2
  #13 CHEMBL81421      (+)-ALPHA-TOCOPHERYL SUC score=0.5991 | kge=-19.216 sup=2 spec=0.500 | paths=2 tier1
  #14 CHEMBL109        VALPROIC ACID            score=0.5976 | kge=-19.713 sup=4 spec=0.500 | paths=3 tier1
  #15 CHEMBL431701     SILYBIN A                score=0.5973 | kge=-19.172 sup=2 spec=0.375 | paths=2 tier2
  #16 CHEMBL698        TETRACAINE               score=0.5948 | kge=-19.233 sup=2 spec=0.500 | paths=2 tier1
  #17 CHEMBL495        ALPROSTADIL              score=0.5929 | kge=-18.945 sup=1 spec=0.375 | paths=1 tier2
  #18 CHEMBL1200761    CHLOROTRIANISENE         score=0.5903 | kge=-18.955 sup=1 spec=0.375 | paths=1 tier2
  #19 CHEMBL1200973    ESTRADIOL CYPIONATE      score=0.5653 | kge=-19.058 sup=1 spec=0.375 | paths=1 tier2
  #20 CHEMBL741        LAMOTRIGINE              score=0.5589 | kge=-19.380 sup=2 spec=0.500 | paths=2 tier1
```

### C27 — "um", and a listing of `data/retrieval` (turn 82)

```
um
ls -la data/retrieval
total 254780
drwxr-xr-x. 2 ec2-user ec2-user     16384 Jul 31 09:20 .
drwxr-xr-x. 9 ec2-user ec2-user       134 Jul 31 06:31 ..
-rw-r--r--. 1 ec2-user ec2-user       761 Jul 31 06:40 b1_link_dict_stats.json
-rw-r--r--. 1 ec2-user ec2-user       926 Jul 31 09:20 b3_metapath.json
-rw-r--r--. 1 ec2-user ec2-user      4656 Jul 31 09:10 b3_rel_types.json
-rw-r--r--. 1 ec2-user ec2-user 256042029 Jul 31 07:45 faiss_disease.index
-rw-r--r--. 1 ec2-user ec2-user   2401629 Jul 31 07:45 faiss_disease_meta.parquet
-rw-r--r--. 1 ec2-user ec2-user      4687 Jul 31 09:14 hub_nodes.parquet
-rw-r--r--. 1 ec2-user ec2-user   2401629 Jul 31 06:40 link_dict_disease.parquet
```

### C28 — The columns of `a3_type_table.parquet` (turn 86)

```
python - <<'PY'
import pandas as pd 
print(pd.read_parquet('data/manifest/a3_type_table.parquet').dtypes)
PY
label             str
relation          str
type              str
census_count    int64
dtype: object
```

### C29 — Edge counts of the 31 metapath types, from the backfill that ran (turn 88)

```
9,734,774  DIS_GEN__ASSOCIATED_WITH
     793,279  PHE_GEN__ASSOCIATED_WITH
     327,924  GEN_GEN__INTERACTS_WITH
     158,410  BPO_GEN__INTERACTS_WITH
     157,144  DIS_PHE__PHENOTYPE_PRESENT
     105,309  CCO_GEN__INTERACTS_WITH
      90,933  MFN_GEN__INTERACTS_WITH
      46,977  PWY_GEN__INTERACTS_WITH
       9,465  DRG_GEN__TARGET
       4,857  DRG_GEN__ENZYME
       2,764  DRG_GEN__TRANSPORTER
         845  DRG_GEN__INHIBITOR
         711  DRG_GEN__CARRIER
         564  DRG_GEN__POSITIVE_ALLOSTERIC_MODULATOR
         499  DRG_GEN__AGONIST
         475  DRG_GEN__ANTAGONIST
         241  DRG_GEN__BLOCKER
         108  DRG_GEN__POSITIVE_MODULATOR
          35  DRG_GEN__MODULATOR
          35  DRG_GEN__PARTIAL_AGONIST
          21  DRG_GEN__STABILISER
          17  DRG_GEN__NEGATIVE_ALLOSTERIC_MODULATOR
          16  DRG_GEN__ALLOSTERIC_ANTAGONIST
          10  DRG_GEN__OPENER
           7  DRG_GEN__ACTIVATOR
           6  DRG_GEN__INVERSE_AGONIST
           6  DRG_GEN__RELEASING_AGENT
           4  DRG_GEN__BINDING_AGENT
           3  DRG_GEN__NEGATIVE_MODULATOR
           3  DRG_GEN__SUBSTRATE
           2  DRG_GEN__DEGRADER
backfilled 57 types; 31/31 metapath types have counts
```

### C30 — Two rankings with edge counts: the maximum rule and the mean rule (turn 90)

Both with the script weights 0.6 / 0.3 / 0.1. The words "After the max change:" and "Before:" are
the user's.

```
After the max change:
python scripts/b4_rank.py MONDO_0005148 --split disease_cold
KGE split=disease_cold: 190284 entities, relation=DRG-DIS__INDICATION
MONDO_0005148: 20 ranked candidates (20 KGE-scored, 0 null)
  # 1 CHEMBL575060     GLUTAMIC ACID            score=0.7537 | kge=-19.299 sup=6 spec=0.450 | paths=3 tier1
  # 2 CHEMBL1200430    ESTRADIOL ACETATE        score=0.6865 | kge=-18.517 sup=1 spec=0.265 | paths=1 tier2
  # 3 CHEMBL2103830    FOSTAMATINIB             score=0.6713 | kge=-19.636 sup=10 spec=0.450 | paths=3 tier1
  # 4 CHEMBL559        DEXTROTHYROXINE          score=0.6702 | kge=-18.584 sup=1 spec=0.265 | paths=1 tier2
  # 5 CHEMBL54922      PROLINE                  score=0.6684 | kge=-18.667 sup=1 spec=0.450 | paths=1 tier1
  # 6 CHEMBL1195       PROPOXYCAINE             score=0.6495 | kge=-19.087 sup=2 spec=0.689 | paths=2 tier1
  # 7 CHEMBL930        GLUTAMINE                score=0.6488 | kge=-18.992 sup=2 spec=0.450 | paths=2 tier1
  # 8 CHEMBL628        PENTOXIFYLLINE           score=0.6480 | kge=-18.750 sup=1 spec=0.450 | paths=1 tier1
  # 9 CHEMBL1434       MINOCYCLINE              score=0.6361 | kge=-19.044 sup=2 spec=0.450 | paths=2 tier1
  #10 CHEMBL34259      METHOTREXATE             score=0.6331 | kge=-19.226 sup=3 spec=0.265 | paths=3 tier2
  #11 CHEMBL698        TETRACAINE               score=0.6137 | kge=-19.233 sup=2 spec=0.689 | paths=2 tier1
  #12 CHEMBL1511       ESTRADIOL VALERATE       score=0.5979 | kge=-18.879 sup=1 spec=0.265 | paths=1 tier2
  #13 CHEMBL1730       CEFOTAXIME               score=0.5964 | kge=-18.886 sup=1 spec=0.265 | paths=1 tier2
  #14 CHEMBL81421      (+)-ALPHA-TOCOPHERYL SUC score=0.5942 | kge=-19.216 sup=2 spec=0.450 | paths=2 tier1
  #15 CHEMBL109        VALPROIC ACID            score=0.5926 | kge=-19.713 sup=4 spec=0.450 | paths=3 tier1
  #16 CHEMBL431701     SILYBIN A                score=0.5863 | kge=-19.172 sup=2 spec=0.265 | paths=2 tier2
  #17 CHEMBL495        ALPROSTADIL              score=0.5819 | kge=-18.945 sup=1 spec=0.265 | paths=1 tier2
  #18 CHEMBL741        LAMOTRIGINE              score=0.5778 | kge=-19.380 sup=2 spec=0.689 | paths=2 tier1
  #19 CHEMBL1200761    CHLOROTRIANISENE         score=0.5775 | kge=-18.955 sup=1 spec=0.247 | paths=1 tier2
  #20 CHEMBL220492     TOPIRAMATE               score=0.5637 | kge=-19.438 sup=2 spec=0.689 | paths=2 tier1

Before:
python scripts/b4_rank.py MONDO_0005148 --split disease_cold
KGE split=disease_cold: 190284 entities, relation=DRG-DIS__INDICATION
MONDO_0005148: 20 ranked candidates (20 KGE-scored, 0 null)
  # 1 CHEMBL575060     GLUTAMIC ACID            score=0.7312 | kge=-19.299 sup=6 spec=0.225 | paths=3 tier1
  # 2 CHEMBL1200430    ESTRADIOL ACETATE        score=0.6733 | kge=-18.517 sup=1 spec=0.133 | paths=1 tier2
  # 3 CHEMBL559        DEXTROTHYROXINE          score=0.6570 | kge=-18.584 sup=1 spec=0.133 | paths=1 tier2
  # 4 CHEMBL2103830    FOSTAMATINIB             score=0.6488 | kge=-19.636 sup=10 spec=0.225 | paths=3 tier1
  # 5 CHEMBL54922      PROLINE                  score=0.6459 | kge=-18.667 sup=1 spec=0.225 | paths=1 tier1
  # 6 CHEMBL930        GLUTAMINE                score=0.6263 | kge=-18.992 sup=2 spec=0.225 | paths=2 tier1
  # 7 CHEMBL628        PENTOXIFYLLINE           score=0.6255 | kge=-18.750 sup=1 spec=0.225 | paths=1 tier1
  # 8 CHEMBL34259      METHOTREXATE             score=0.6198 | kge=-19.226 sup=3 spec=0.133 | paths=3 tier2
  # 9 CHEMBL1195       PROPOXYCAINE             score=0.6151 | kge=-19.087 sup=2 spec=0.344 | paths=2 tier1
  #10 CHEMBL1434       MINOCYCLINE              score=0.6136 | kge=-19.044 sup=2 spec=0.225 | paths=2 tier1
  #11 CHEMBL1511       ESTRADIOL VALERATE       score=0.5846 | kge=-18.879 sup=1 spec=0.133 | paths=1 tier2
  #12 CHEMBL1730       CEFOTAXIME               score=0.5831 | kge=-18.886 sup=1 spec=0.133 | paths=1 tier2
  #13 CHEMBL698        TETRACAINE               score=0.5792 | kge=-19.233 sup=2 spec=0.344 | paths=2 tier1
  #14 CHEMBL431701     SILYBIN A                score=0.5731 | kge=-19.172 sup=2 spec=0.133 | paths=2 tier2
  #15 CHEMBL81421      (+)-ALPHA-TOCOPHERYL SUC score=0.5716 | kge=-19.216 sup=2 spec=0.225 | paths=2 tier1
  #16 CHEMBL109        VALPROIC ACID            score=0.5701 | kge=-19.713 sup=4 spec=0.225 | paths=3 tier1
  #17 CHEMBL495        ALPROSTADIL              score=0.5686 | kge=-18.945 sup=1 spec=0.133 | paths=1 tier2
  #18 CHEMBL1200761    CHLOROTRIANISENE         score=0.5651 | kge=-18.955 sup=1 spec=0.123 | paths=1 tier2
  #19 CHEMBL741        LAMOTRIGINE              score=0.5433 | kge=-19.380 sup=2 spec=0.344 | paths=2 tier1
  #20 CHEMBL1200973    ESTRADIOL CYPIONATE      score=0.5410 | kge=-19.058 sup=1 spec=0.133 | paths=1 tier2
```

### C31 — The ranking with `b4_config.json` in place (turn 92)

Weights 0.2 / 0.4 / 0.4. The paste has no header lines.

```
after config was placed
  # 1 CHEMBL575060     GLUTAMIC ACID            score=0.7164 | kge=-19.299 sup=6 spec=0.450 | paths=3 tier1
  # 2 CHEMBL2103830    FOSTAMATINIB             score=0.6889 | kge=-19.636 sup=10 spec=0.450 | paths=3 tier1
  # 3 CHEMBL109        VALPROIC ACID            score=0.6027 | kge=-19.713 sup=4 spec=0.450 | paths=3 tier1
  # 4 CHEMBL1195       PROPOXYCAINE             score=0.5891 | kge=-19.087 sup=2 spec=0.689 | paths=2 tier1
  # 5 CHEMBL698        TETRACAINE               score=0.5771 | kge=-19.233 sup=2 spec=0.689 | paths=2 tier1
  # 6 CHEMBL741        LAMOTRIGINE              score=0.5652 | kge=-19.380 sup=2 spec=0.689 | paths=2 tier1
  # 7 CHEMBL220492     TOPIRAMATE               score=0.5605 | kge=-19.438 sup=2 spec=0.689 | paths=2 tier1
  # 8 CHEMBL108        CARBAMAZEPINE            score=0.5593 | kge=-19.452 sup=2 spec=0.689 | paths=2 tier1
  # 9 CHEMBL1068       OXCARBAZEPINE            score=0.5374 | kge=-19.721 sup=2 spec=0.689 | paths=2 tier1
  #10 CHEMBL45         MELATONIN                score=0.5137 | kge=-19.779 sup=2 spec=0.642 | paths=2 tier1
  #11 CHEMBL930        GLUTAMINE                score=0.5014 | kge=-18.992 sup=2 spec=0.450 | paths=2 tier1
  #12 CHEMBL1434       MINOCYCLINE              score=0.4972 | kge=-19.044 sup=2 spec=0.450 | paths=2 tier1
  #13 CHEMBL34259      METHOTREXATE             score=0.4883 | kge=-19.226 sup=3 spec=0.265 | paths=3 tier2
  #14 CHEMBL81421      (+)-ALPHA-TOCOPHERYL SUC score=0.4832 | kge=-19.216 sup=2 spec=0.450 | paths=2 tier1
  #15 CHEMBL477772     PAZOPANIB                score=0.4799 | kge=-20.026 sup=2 spec=0.607 | paths=2 tier1
  #16 CHEMBL10878      AGOMELATINE              score=0.4792 | kge=-19.221 sup=1 spec=0.642 | paths=1 tier1
  #17 CHEMBL50         QUERCETIN                score=0.4774 | kge=-20.268 sup=3 spec=0.450 | paths=3 tier1
  #18 CHEMBL16         PHENYTOIN                score=0.4669 | kge=-19.604 sup=1 spec=0.689 | paths=1 tier1
  #19 CHEMBL643        PROMETHAZINE             score=0.4509 | kge=-19.612 sup=2 spec=0.450 | paths=2 tier1
  #20 CHEMBL1200374    EXEMESTANE               score=0.4507 | kge=-19.403 sup=1 spec=0.607 | paths=1 tier1
```

### C32 — Two runs of `b5_serialize.py`: from the disease text and from the node id (turn 96)

```
python scripts/b5_serialize.py "type 2 diabetes" --split disease_cold --out /tmp/t2d_contract.json
KGE split=disease_cold: 190284 entities, relation=DRG-DIS__INDICATION
query: type 2 diabetes -> MONDO_0005148 (link 0.98, 0 alternatives)
candidates: 20
  # 1 GLUTAMIC ACID (score=0.7164, kge=-19.299, paths=3)
      p_04a65c1bb6  sources=['DRUG_BANK', 'OPEN_TARGETS']
      type 2 diabetes mellitus is associated with folylpolyglutamate synthase; folylpolyglutamate synthase is a target of GLUTAMIC ACID.
  # 2 FOSTAMATINIB (score=0.6889, kge=-19.636, paths=3)
      p_3905c8dc9d  sources=['DRUG_BANK', 'OPEN_TARGETS']
      type 2 diabetes mellitus is associated with mitogen-activated protein kinase kinase 5; mitogen-activated protein kinase kinase 5 is a target of FOSTAMATINIB.
  # 3 VALPROIC ACID (score=0.6027, kge=-19.713, paths=3)
      p_1b9ff9f98e  sources=['DRUG_BANK', 'OPEN_TARGETS']
      type 2 diabetes mellitus is associated with sodium voltage-gated channel alpha subunit 7; sodium voltage-gated channel alpha subunit 7 is a target of VALPROIC ACID.
  # 4 PROPOXYCAINE (score=0.5891, kge=-19.087, paths=2)
      p_434d12e6b1  sources=['DRUG_BANK', 'OPEN_TARGETS']
      type 2 diabetes mellitus is associated with sodium voltage-gated channel alpha subunit 7; sodium voltage-gated channel alpha subunit 7 is blocked by PROPOXYCAINE.
  # 5 TETRACAINE (score=0.5771, kge=-19.233, paths=2)
      p_96227bf51f  sources=['DRUG_BANK', 'OPEN_TARGETS']
      type 2 diabetes mellitus is associated with sodium voltage-gated channel alpha subunit 7; sodium voltage-gated channel alpha subunit 7 is blocked by TETRACAINE.
wrote /tmp/t2d_contract.json

python scripts/b5_serialize.py MONDO_0005148 --id --split disease_cold --out /tmp/t2d_contract.json
KGE split=disease_cold: 190284 entities, relation=DRG-DIS__INDICATION
query: MONDO_0005148 -> MONDO_0005148 (link 1.0, 0 alternatives)
candidates: 20
  # 1 GLUTAMIC ACID (score=0.7164, kge=-19.299, paths=3)
      p_04a65c1bb6  sources=['DRUG_BANK', 'OPEN_TARGETS']
      type 2 diabetes mellitus is associated with folylpolyglutamate synthase; folylpolyglutamate synthase is a target of GLUTAMIC ACID.
  # 2 FOSTAMATINIB (score=0.6889, kge=-19.636, paths=3)
      p_3905c8dc9d  sources=['DRUG_BANK', 'OPEN_TARGETS']
      type 2 diabetes mellitus is associated with mitogen-activated protein kinase kinase 5; mitogen-activated protein kinase kinase 5 is a target of FOSTAMATINIB.
  # 3 VALPROIC ACID (score=0.6027, kge=-19.713, paths=3)
      p_1b9ff9f98e  sources=['DRUG_BANK', 'OPEN_TARGETS']
      type 2 diabetes mellitus is associated with sodium voltage-gated channel alpha subunit 7; sodium voltage-gated channel alpha subunit 7 is a target of VALPROIC ACID.
  # 4 PROPOXYCAINE (score=0.5891, kge=-19.087, paths=2)
      p_434d12e6b1  sources=['DRUG_BANK', 'OPEN_TARGETS']
      type 2 diabetes mellitus is associated with sodium voltage-gated channel alpha subunit 7; sodium voltage-gated channel alpha subunit 7 is blocked by PROPOXYCAINE.
  # 5 TETRACAINE (score=0.5771, kge=-19.233, paths=2)
      p_96227bf51f  sources=['DRUG_BANK', 'OPEN_TARGETS']
      type 2 diabetes mellitus is associated with sodium voltage-gated channel alpha subunit 7; sodium voltage-gated channel alpha subunit 7 is blocked by TETRACAINE.
wrote /tmp/t2d_contract.json
```

### C33 — One path object of the written contract (turn 98)

```
python -c "import json; c=json.load(open('/tmp/t2d_contract.json')); print(json.dumps(c['candidates'][1]['paths'][0], indent=2, ensure_ascii=False))"
{
  "path_id": "p_3905c8dc9d",
  "triples": [
    [
      "MONDO_0005148",
      "DIS_GEN__ASSOCIATED_WITH",
      "ENSG00000137764"
    ],
    [
      "ENSG00000137764",
      "DRG_GEN__TARGET",
      "CHEMBL2103830"
    ]
  ],
  "nl_evidence": "type 2 diabetes mellitus is associated with mitogen-activated protein kinase kinase 5; mitogen-activated protein kinase kinase 5 is a target of FOSTAMATINIB.",
  "sources": [
    "DRUG_BANK",
    "OPEN_TARGETS"
  ]
}
```

### C34 — `jsonschema` is not installed (turn 100)

```
ModuleNotFoundError: No module named 'jsonschema'
```

### C35 — The contract validates; "yes" to B6 and B7 together (turn 102)

```
extracted schema -> docs/retrieval_contract_v1.schema.json
contract validates against v1.0 schema

Want to do B6 and B7 together? yes
```

### C36 — `b6_tools.py`, smoke test (turn 104)

```
python scripts/b6_tools.py "type 2 diabetes"
link_entity: {'graph_id': 'MONDO_0005148', 'curie': 'MONDO:0005148', 'link_score': 0.98}
KGE split=disease_cold: 190284 entities, relation=DRG-DIS__INDICATION
retrieve_candidates: 5 candidates
  top: GLUTAMIC ACID score 0.716389
  score_pair(top): -19.299406051635742
calls logged to logs/b6_calls.jsonl
```

### C37 — `b7_eval.py`, first run: a transaction times out (turn 106)

```
python scripts/b7_eval.py --split disease_cold
split=disease_cold: 784 positives, 134 unique diseases | keyed on ('okg_drug_id', 'okg_disease_id') | reachable whitelist=1565
Traceback (most recent call last):
  File "/home/ec2-user/retracerx/scripts/b7_eval.py", line 130, in <module>
    main(a.split, out)
  File "/home/ec2-user/retracerx/scripts/b7_eval.py", line 69, in main
    cands = b4_rank.rank_candidates(dis, split=split, k=EVAL_K_MAX)
            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/ec2-user/retracerx/scripts/b4_rank.py", line 179, in rank_candidates
    cands = b3_retrieve.retrieve_paths(disease_id)
            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/ec2-user/retracerx/scripts/b3_retrieve.py", line 134, in retrieve_paths
    rows = [r.data() for r in tx.run(CYPHER, **params)]
                              ^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/ec2-user/retracerx/.venv-data/lib/python3.12/site-packages/neo4j/_sync/work/result.py", line 409, in __iter__
    self._connection.fetch_message()
  File "/home/ec2-user/retracerx/.venv-data/lib/python3.12/site-packages/neo4j/_sync/io/_common.py", line 193, in inner
    func(*args, **kwargs)
  File "/home/ec2-user/retracerx/.venv-data/lib/python3.12/site-packages/neo4j/_sync/io/_bolt.py", line 868, in fetch_message
    res = self._process_message(tag, fields)
          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/ec2-user/retracerx/.venv-data/lib/python3.12/site-packages/neo4j/_sync/io/_bolt5.py", line 1202, in _process_message
    response.on_failure(summary_metadata or {})
  File "/home/ec2-user/retracerx/.venv-data/lib/python3.12/site-packages/neo4j/_sync/io/_common.py", line 263, in on_failure
    raise self._hydrate_error(metadata)
neo4j.exceptions.ClientError: {neo4j_code: Neo.ClientError.Transaction.TransactionTimedOutClientConfiguration} {message: The transaction has been terminated. Retry your operation in a new transaction, and you should see a successful result. The transaction has not completed within the timeout specified at its start by the client. You may want to retry with a longer timeout. } {gql_status: 50N42} {gql_status_description: error: general processing exception - unexpected error. Unexpected error has occurred. See debug log for details.}
```

### C38 — The cache check and its output (turn 108)

```
python - <<'PY'
import b6_tools
a = b6_tools.retrieve_candidates("MONDO_0005148", k=5)
b = b6_tools.retrieve_candidates("MONDO_0005148", k=5)
print("same object (cache hit):", a is b)
print("deterministic top:", a["candidates"][0]["drug_graph_id"] == b["candidates"][0]["drug_graph_id"])
PY
KGE split=disease_cold: 190284 entities, relation=DRG-DIS__INDICATION
same object (cache hit): True
deterministic top: True
```

### C39 — `b7_eval.py` completes with 30 diseases failed (turn 110)

Three hops, time-out 30 seconds. Not a result (Part 4, §8.1 F9; §6.9).

```
python scripts/b7_eval.py --split disease_cold
split=disease_cold: 784 positives, 134 unique diseases | keyed on ('okg_drug_id', 'okg_disease_id') | reachable whitelist=1565
  WARN DOID_10718: retrieval failed (ClientError) -> 0 candidates
  WARN DOID_1947: retrieval failed (ClientError) -> 0 candidates
KGE split=disease_cold: 190284 entities, relation=DRG-DIS__INDICATION
  ranked 25/134 diseases
  WARN EFO_0005224: retrieval failed (ClientError) -> 0 candidates
  WARN EFO_0007204: retrieval failed (ClientError) -> 0 candidates
  WARN EFO_0007211: retrieval failed (ClientError) -> 0 candidates
  WARN EFO_0007220: retrieval failed (ClientError) -> 0 candidates
  WARN EFO_0007228: retrieval failed (ClientError) -> 0 candidates
  WARN EFO_0007315: retrieval failed (ClientError) -> 0 candidates
  WARN EFO_0007324: retrieval failed (ClientError) -> 0 candidates
  WARN EFO_0007379: retrieval failed (ClientError) -> 0 candidates
  WARN EFO_0007420: retrieval failed (ClientError) -> 0 candidates
  WARN EFO_0007477: retrieval failed (ClientError) -> 0 candidates
  ranked 50/134 diseases
  WARN EFO_0007543: retrieval failed (ClientError) -> 0 candidates
  WARN EFO_0007549: retrieval failed (ClientError) -> 0 candidates
  WARN EFO_0020094: retrieval failed (ClientError) -> 0 candidates
  WARN EFO_1000334: retrieval failed (ClientError) -> 0 candidates
  WARN EFO_1000729: retrieval failed (ClientError) -> 0 candidates
  WARN EFO_1000916: retrieval failed (ClientError) -> 0 candidates
  WARN EFO_1000964: retrieval failed (ClientError) -> 0 candidates
  WARN EFO_1001021: retrieval failed (ClientError) -> 0 candidates
  ranked 75/134 diseases
  WARN EFO_1001212: retrieval failed (ClientError) -> 0 candidates
  WARN EFO_1002023: retrieval failed (ClientError) -> 0 candidates
  WARN MONDO_0001024: retrieval failed (ClientError) -> 0 candidates
  WARN MONDO_0001280: retrieval failed (ClientError) -> 0 candidates
  WARN MONDO_0001650: retrieval failed (ClientError) -> 0 candidates
  WARN MONDO_0002040: retrieval failed (ClientError) -> 0 candidates
  ranked 100/134 diseases
  WARN MONDO_0004944: retrieval failed (ClientError) -> 0 candidates
  WARN MONDO_0012521: retrieval failed (ClientError) -> 0 candidates
  ranked 125/134 diseases
  WARN MONDO_0020699: retrieval failed (ClientError) -> 0 candidates
  WARN MONDO_0042972: retrieval failed (ClientError) -> 0 candidates
  ranked 134/134 diseases
  30 diseases failed retrieval (timeout/error): ['DOID_10718', 'DOID_1947', 'EFO_0005224', 'EFO_0007204', 'EFO_0007211', 'EFO_0007220', 'EFO_0007228', 'EFO_0007315', 'EFO_0007324', 'EFO_0007379', 'EFO_0007420', 'EFO_0007477', 'EFO_0007543', 'EFO_0007549', 'EFO_0020094', 'EFO_1000334', 'EFO_1000729', 'EFO_1000916', 'EFO_1000964', 'EFO_1001021', 'EFO_1001212', 'EFO_1002023', 'MONDO_0001024', 'MONDO_0001280', 'MONDO_0001650', 'MONDO_0002040', 'MONDO_0004944', 'MONDO_0012521', 'MONDO_0020699', 'MONDO_0042972']
=== B7 retrieval recall ===
positives 784 | reachable 507 (64.7% coverage ceiling)
pool_recall: all=0.153  reachable=0.2367
   K | recall@K all | recall@K reachable
   5 |       0.0064 |             0.0099
  10 |       0.0102 |             0.0158
  20 |       0.0166 |             0.0256
  50 |       0.0408 |             0.0631
 100 |       0.0918 |              0.142
median hit rank (reachable): 86.5
!! 33 diseases returned 0 candidates (retrieval gap — check metapath/hub/limit, not the LLM)
wrote data/retrieval/b7_disease_cold_metrics.json and data/retrieval/b7_disease_cold_perquery.csv

python -c "import json; print(json.load(open('data/retrieval/b7_disease_cold_metrics.json'))['diseases_retrieval_failed_ids'])"
['DOID_10718', 'DOID_1947', 'EFO_0005224', 'EFO_0007204', 'EFO_0007211', 'EFO_0007220', 'EFO_0007228', 'EFO_0007315', 'EFO_0007324', 'EFO_0007379', 'EFO_0007420', 'EFO_0007477', 'EFO_0007543', 'EFO_0007549', 'EFO_0020094', 'EFO_1000334', 'EFO_1000729', 'EFO_1000916', 'EFO_1000964', 'EFO_1001021', 'EFO_1001212', 'EFO_1002023', 'MONDO_0001024', 'MONDO_0001280', 'MONDO_0001650', 'MONDO_0002040', 'MONDO_0004944', 'MONDO_0012521', 'MONDO_0020699', 'MONDO_0042972']
```

### C40 — A failed disease probed at two hops (turn 112)

```
max_level->2, timeout->90

python scripts/b3_retrieve.py EFO_0007204 --show 3
metapath: 31 composite types | hubs blacklisted: 560 | whitelist: 1565
disease EFO_0007204 -> 83 candidate drugs (86 paths)
  CHEMBL1536 (ERGOCALCIFEROL) — 2 paths
    (2h) chickenpox =[ASSOCIATED_WITH]= -> calcium voltage-gated channel subunit alpha1 B =[TARGET]= ERGOCALCIFEROL
    (2h) chickenpox =[ASSOCIATED_WITH]= -> GC vitamin D binding protein =[CARRIER]= ERGOCALCIFEROL
  CHEMBL930 (GLUTAMINE) — 2 paths
    (2h) chickenpox =[ASSOCIATED_WITH]= -> glutaminase 2 =[ENZYME]= GLUTAMINE
    (2h) chickenpox =[ASSOCIATED_WITH]= -> transglutaminase 3 =[ENZYME]= GLUTAMINE
  CHEMBL2103830 (FOSTAMATINIB) — 2 paths
    (2h) chickenpox =[ASSOCIATED_WITH]= -> zeta chain of T cell receptor associated protein kinase 70 =[TARGET]= FOSTAMATINIB
    (2h) chickenpox =[ASSOCIATED_WITH]= -> TYRO3 protein tyrosine kinase =[TARGET]= FOSTAMATINIB
```

### C41 — "Option 2" at three hops: time-out after 94 seconds (turn 114)

```
time python scripts/b3_retrieve.py MONDO_0001024 --show 2
metapath: 27 composite types | hubs blacklisted: 560 | whitelist: 1565
Traceback (most recent call last):
  File "/home/ec2-user/retracerx/scripts/b3_retrieve.py", line 161, in <module>
    cands = retrieve_paths(a.disease_id)
            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/ec2-user/retracerx/scripts/b3_retrieve.py", line 134, in retrieve_paths
    rows = [r.data() for r in tx.run(CYPHER, **params)]
                              ^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/ec2-user/retracerx/.venv-data/lib/python3.12/site-packages/neo4j/_sync/work/result.py", line 409, in __iter__
    self._connection.fetch_message()
  File "/home/ec2-user/retracerx/.venv-data/lib/python3.12/site-packages/neo4j/_sync/io/_common.py", line 193, in inner
    func(*args, **kwargs)
  File "/home/ec2-user/retracerx/.venv-data/lib/python3.12/site-packages/neo4j/_sync/io/_bolt.py", line 868, in fetch_message
    res = self._process_message(tag, fields)
          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/ec2-user/retracerx/.venv-data/lib/python3.12/site-packages/neo4j/_sync/io/_bolt5.py", line 1202, in _process_message
    response.on_failure(summary_metadata or {})
  File "/home/ec2-user/retracerx/.venv-data/lib/python3.12/site-packages/neo4j/_sync/io/_common.py", line 263, in on_failure
    raise self._hydrate_error(metadata)
neo4j.exceptions.ClientError: {neo4j_code: Neo.ClientError.Transaction.TransactionTimedOutClientConfiguration} {message: The transaction has been terminated. Retry your operation in a new transaction, and you should see a successful result. The transaction has not completed within the timeout specified at its start by the client. You may want to retry with a longer timeout. } {gql_status: 50N42} {gql_status_description: error: general processing exception - unexpected error. Unexpected error has occurred. See debug log for details.}
real    1m34.165s
user    0m0.813s
sys     0m0.131s
```

### C42 — The same disease at two hops (turn 116)

```
time python scripts/b3_retrieve.py MONDO_0001024 --show 2
metapath: 27 composite types | hubs blacklisted: 560 | whitelist: 1565
disease MONDO_0001024 -> 20 candidate drugs (20 paths)
  CHEMBL2105059 (MORNIFLUMATE) — 1 paths
    (2h) pneumonic plague =[ASSOCIATED_WITH]= -> leukotriene B4 receptor =[TARGET]= MORNIFLUMATE
  CHEMBL941 (IMATINIB) — 1 paths
    (2h) pneumonic plague =[ASSOCIATED_WITH]= -> BCR activator of RhoGEF and GTPase =[INHIBITOR]= IMATINIB
real    0m0.661s
user    0m0.788s
sys     0m0.147s
```

### C43 — `b7_eval.py`, disease-cold split, two hops: no failed disease (turn 120)

```
python scripts/b7_eval.py --split disease_cold
split=disease_cold: 784 positives, 134 unique diseases | keyed on ('okg_drug_id', 'okg_disease_id') | reachable whitelist=1565
KGE split=disease_cold: 190284 entities, relation=DRG-DIS__INDICATION
  ranked 25/134 diseases
  ranked 50/134 diseases
  ranked 75/134 diseases
  ranked 100/134 diseases
  ranked 125/134 diseases
  ranked 134/134 diseases
=== B7 retrieval recall ===
positives 784 | reachable 507 (64.7% coverage ceiling)
pool_recall: all=0.165  reachable=0.2544
   K | recall@K all | recall@K reachable
   5 |       0.0115 |             0.0178
  10 |       0.0128 |             0.0197
  20 |       0.0217 |             0.0335
  50 |        0.051 |             0.0789
 100 |       0.1033 |             0.1598
median hit rank (reachable): 77
!! 3 diseases returned 0 candidates (retrieval gap — check metapath/hub/limit, not the LLM)
wrote data/retrieval/b7_disease_cold_metrics.json and data/retrieval/b7_disease_cold_perquery.csv
```

### C44 — Two column lists and the density count (turn 122)

```
python - <<'PY'
import polars as pl
pq = pl.read_csv("data/retrieval/b7_disease_cold_perquery.csv")
# join to circularity: which (drug,disease) were NOT already indication edges
circ = pl.read_parquet("data/gold/repodb_resolved.parquet")  # has okg_drug_id/okg_dis_id + edge flag
print("perquery cols:", pq.columns)
print("circ cols:", circ.columns)
PY
perquery cols: ['ranker', 'split', 'candidate_mode', 'disease', 'drug', 'reachable', 'in_pool', 'rank']
circ cols: ['drugbank_id', 'ind_id', 'statuses', 'n_trials', 'phases', 'drug_name', 'ind_name', 'ind_id_norm', 'resolved_class', 'status_conflict', 'okg_drug_id', 'okg_dis_id']

python - <<'PY'
import os
from neo4j import GraphDatabase
drv = GraphDatabase.driver(os.environ["NEO4J_URI"], auth=(os.environ["NEO4J_USER"], os.environ["NEO4J_PASSWORD"]))
with drv.session(database=os.environ["NEO4J_DB"]) as s:
    q = """MATCH (d:DIS) WITH d, COUNT{ (d)-[:`DIS_GEN__ASSOCIATED_WITH`]-() } AS deg
           RETURN sum(CASE WHEN deg>500 THEN 1 ELSE 0 END) AS dense500,
                  sum(CASE WHEN deg>1000 THEN 1 ELSE 0 END) AS dense1000,
                  count(d) AS total_dis"""
    print(s.run(q).single().data())
drv.close()
PY
{'dense500': 3027, 'dense1000': 1901, 'total_dis': 36345}
```

### C45 — `b7_stratumA.py`, disease-cold split (turn 126)

```
python scripts/b7_stratumA.py
removed_edge cols: ['from', 'to', 'label', 'relation', 'endpoint_key']
ALL: n=784
  pool_recall=0.1645  recall@10=0.0128  recall@20=0.0217  recall@50=0.051
Stratum A (graph-independent): n=33
  pool_recall=0.0  recall@10=0.0  recall@20=0.0  recall@50=0.0
Stratum A ∩ reachable: n=4
  pool_recall=0.0  recall@10=0.0  recall@20=0.0  recall@50=0.0
```

### C46 — `b7_eval.py`, random split (turn 128)

```
python scripts/b7_eval.py --split random
split=random: 732 positives, 295 unique diseases | keyed on ('okg_drug_id', 'okg_disease_id') | reachable whitelist=1565
KGE split=random: 190490 entities, relation=DRG-DIS__INDICATION
  ranked 25/295 diseases
  ranked 50/295 diseases
  ranked 75/295 diseases
  ranked 100/295 diseases
  ranked 125/295 diseases
  ranked 150/295 diseases
  ranked 175/295 diseases
  ranked 200/295 diseases
  ranked 225/295 diseases
  ranked 250/295 diseases
  ranked 275/295 diseases
  ranked 295/295 diseases
=== B7 retrieval recall ===
positives 732 | reachable 481 (65.7% coverage ceiling)
pool_recall: all=0.152  reachable=0.2308
   K | recall@K all | recall@K reachable
   5 |       0.0164 |             0.0249
  10 |       0.0219 |             0.0333
  20 |       0.0314 |             0.0478
  50 |       0.0478 |             0.0728
 100 |       0.0833 |             0.1268
median hit rank (reachable): 83
!! 11 diseases returned 0 candidates (retrieval gap — check metapath/hub/limit, not the LLM)
wrote data/retrieval/b7_random_metrics.json and data/retrieval/b7_random_perquery.csv
```

### C47 — The stratum cut for the random split; `b7_eval.py` and the cut for the drug-cold split (turn 130)

```
sed 's/b7_disease_cold_perquery/b7_random_perquery/' scripts/b7_stratumA.py > /tmp/sa_random.py && python /tmp/sa_random.py
removed_edge cols: ['from', 'to', 'label', 'relation', 'endpoint_key']
ALL: n=732
  pool_recall=0.1516  recall@10=0.0219  recall@20=0.0314  recall@50=0.0478
Stratum A (graph-independent): n=38
  pool_recall=0.0  recall@10=0.0  recall@20=0.0  recall@50=0.0
Stratum A ∩ reachable: n=5
  pool_recall=0.0  recall@10=0.0  recall@20=0.0  recall@50=0.0

python scripts/b7_eval.py --split drug_cold
split=drug_cold: 916 positives, 353 unique diseases | keyed on ('okg_drug_id', 'okg_disease_id') | reachable whitelist=1565
KGE split=drug_cold: 190486 entities, relation=DRG-DIS__INDICATION
  ranked 25/353 diseases
  ranked 50/353 diseases
  ranked 75/353 diseases
  ranked 100/353 diseases
  ranked 125/353 diseases
  ranked 150/353 diseases
  ranked 175/353 diseases
  ranked 200/353 diseases
  ranked 225/353 diseases
  ranked 250/353 diseases
  ranked 275/353 diseases
  ranked 300/353 diseases
  ranked 325/353 diseases
  ranked 350/353 diseases
  ranked 353/353 diseases
=== B7 retrieval recall ===
positives 916 | reachable 549 (59.9% coverage ceiling)
pool_recall: all=0.117  reachable=0.1949
   K | recall@K all | recall@K reachable
   5 |       0.0098 |             0.0164
  10 |       0.0142 |             0.0237
  20 |       0.0229 |             0.0383
  50 |       0.0415 |             0.0692
 100 |       0.0688 |             0.1148
median hit rank (reachable): 85
!! 13 diseases returned 0 candidates (retrieval gap — check metapath/hub/limit, not the LLM)
wrote data/retrieval/b7_drug_cold_metrics.json and data/retrieval/b7_drug_cold_perquery.csv

sed 's/b7_disease_cold_perquery/b7_drug_cold_perquery/' scripts/b7_stratumA.py > /tmp/sa_drug.py && python /tmp/sa_drug.py
removed_edge cols: ['from', 'to', 'label', 'relation', 'endpoint_key']
ALL: n=916
  pool_recall=0.1168  recall@10=0.0142  recall@20=0.0229  recall@50=0.0415
Stratum A (graph-independent): n=26
  pool_recall=0.0  recall@10=0.0  recall@20=0.0  recall@50=0.0
Stratum A ∩ reachable: n=4
  pool_recall=0.0  recall@10=0.0  recall@20=0.0  recall@50=0.0
```
