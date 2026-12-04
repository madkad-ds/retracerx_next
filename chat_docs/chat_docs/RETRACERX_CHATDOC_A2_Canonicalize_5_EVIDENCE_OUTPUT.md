# ReTraceRx — Conversation record: A2 (canonicalize the graph; pin Broad and repoDB; freeze the join keys) — Part 5 of 5: evidence — terminal output

Appendix C of the A2 conversation record (Parts 1–3:
`RETRACERX_CHATDOC_A2_Canonicalize_1_RECORD.md`,
`RETRACERX_CHATDOC_A2_Canonicalize_2_DELIVERABLES_DECISIONS.md`,
`RETRACERX_CHATDOC_A2_Canonicalize_3_PROBLEMS_RERUN.md`; Appendices A, D and E are in Part 4,
`RETRACERX_CHATDOC_A2_Canonicalize_4_EVIDENCE_FILES_COMMANDS.md`).

Everything below is output the user pasted from the EC2 machine, copied from the transcript as the
chat stored it, including the user's own lead-in words where a message had them. Two elisions are
marked in place (C16, C17). Outputs the stored chat does not hold are listed in §12.2 (Part 3):
the gate runs after turns 49 and 53, and both runs of the key probe (turns 75 and 81).

These are the checkpoints for a re-run (Part 3, §10).

---

## Appendix C — Terminal output as the user pasted it

### C1 — First run of `a2_source_policy.py` (turn 5)

```
after running a2_source_policy.py:
census cross-check OK: nodes_total = 190,531 (.reference_release.nodes)
census cross-check OK: edges_total = 21,813,816 (.reference_release.edges)
WARN: unrecognised shape in /home/ec2-user/retracerx/data/manifest/okg_dispute_audit.json; treating all files as UNKNOWN.
a1_decisions.source_tables: 2 entries — A2 restricted to these.
FATAL: could not find a file list in /home/ec2-user/retracerx/data/manifest/okg_manifest.json (top-level keys: ['step', 'doi', 'server', 'dataset_version', 'version_state', 'release_time', 'resolved_at_utc', 'client', 'pinning_note', 'files'])
```

### C2 — The four A1 manifests exist (turn 7)

```
just fyi: ls data/manifest/{okg_manifest,okg_census,okg_dispute_audit,a1_decisions}.json
data/manifest/a1_decisions.json  data/manifest/okg_dispute_audit.json
data/manifest/okg_census.json    data/manifest/okg_manifest.json
```

### C3 — First shape dump (turn 9; command D1)

```
===== okg_manifest.json =====
<root>: dict[10] keys=['step', 'doi', 'server', 'dataset_version', 'version_state', 'release_time', 'resolved_at_utc', 'client']
  step: str = A1
  doi: str = doi:10.7910/DVN/IYNGEV
===== okg_dispute_audit.json =====
<root>: dict[4] keys=['dataset_version', 'n_disputed', 'test1', 'test2']
  dataset_version: str = 2.0
  n_disputed: int = 27
===== a1_decisions.json =====
<root>: dict[9] keys=['step', 'doi', 'dataset_version', 'graph_variant', 'source_tables', 'rationale', 'lcc_delta', 'decided_on']
  step: str = A1
  doi: str = doi:10.7910/DVN/IYNGEV
```

### C4 — Targeted dump: the real shapes of A1's files (turn 11; command D2)

```
===== manifest['files'] : dict =====
keys=['edges/anatomy_anatomy.parquet', 'edges/anatomy_gene.parquet', 'nodes/anatomy.parquet', 'edges/biological_process_biological_process.parquet', 'edges/biological_process_gene.parquet', 'nodes/biological_process.parquet', 'edges/cellular_component_cellular_component.parquet', 'edges/cellular_component_gene.parquet', 'nodes/cellular_component.parquet', 'edges/disease_disease.parquet', 'edges/disease_gene.parquet', 'nodes/disease.parquet']
{
  "edges/anatomy_anatomy.parquet": {
    "dataverse_file_id": 13835050,
    "filesize_bytes": 73685,
    "remote_checksum_type": "MD5",
    "remote_checksum_value": "6cf97b2e82d34ac094cce222207e164e",
    "local_path": "data/okg_cache/doi_10_7910_DVN_IYNGEV/2.0/edges/anatomy_anatomy.parquet",
    "sha256": "10f2f9fad74c2c2c44d97be14907ecc986b5a550a7cae45466564a8977e29f09",
    "checksum_dispute": {
      "reason": "remote_checksum_disagrees",
      "algorithm": "MD5",
      "remote": "6cf97b2e82d34ac094cce222207e164e",
      "local": "62bbd145216c7061b210fc8702317f53"
    }
  },
  "edges/anatomy_gene.parquet": {
    "dataverse_file_id": 13835039,
    "filesize_bytes": 42537331,
    "remote_checksum_type": "MD5",
    "remote_checksum_value": "964044d91f94929121d384ed6c7b3a68",
    "local_path": "data/okg_cache/doi_10_7910_DVN_IYNGEV/2.0/edges/anatomy_gene.parquet",
    "sha256": "27c5cba6daf0a5b0b830061ca03c17bd5c26ddc57c680d43f09130e2138ee2e3",
    "checksum_dispute": {
      "reason": "remote_checksum_disagrees",
      "algorithm": "MD5",
      "remote": "964044d91f94929121d384ed6c7b3a68",
      "local": "4879da1cd0d70bd901f10b01a5a3a884"
    }
  }
}
===== audit['test1'] : dict =====
keys=['edges/anatomy_anatomy.parquet', 'edges/anatomy_gene.parquet', 'edges/biological_process_biological_process.parquet', 'edges/biological_process_gene.parquet', 'edges/cellular_component_cellular_component.parquet', 'edges/cellular_component_gene.parquet', 'edges/disease_disease.parquet', 'edges/disease_phenotype.parquet', 'edges/drug_drug.parquet', 'edges/exposure_biological_process.parquet', 'edges/exposure_cellular_component.parquet', 'edges/exposure_disease.parquet']
{
  "edges/anatomy_anatomy.parquet": {
    "local_md5": "62bbd145216c7061b210fc8702317f53",
    "v1_md5": "62bbd145216c7061b210fc8702317f53",
    "v2_metadata_md5": "6cf97b2e82d34ac094cce222207e164e",
    "identical_to_v1": true
  },
  "edges/anatomy_gene.parquet": {
    "local_md5": "4879da1cd0d70bd901f10b01a5a3a884",
    "v1_md5": "4879da1cd0d70bd901f10b01a5a3a884",
    "v2_metadata_md5": "964044d91f94929121d384ed6c7b3a68",
    "identical_to_v1": true
  }
}
===== audit['test2'] : dict =====
keys=['edges/anatomy_anatomy.parquet', 'edges/anatomy_gene.parquet', 'edges/biological_process_biological_process.parquet', 'edges/biological_process_gene.parquet', 'edges/cellular_component_cellular_component.parquet', 'edges/cellular_component_gene.parquet', 'edges/disease_disease.parquet', 'edges/disease_phenotype.parquet', 'edges/drug_drug.parquet', 'edges/exposure_biological_process.parquet', 'edges/exposure_cellular_component.parquet', 'edges/exposure_disease.parquet']
{
  "edges/anatomy_anatomy.parquet": {
    "flat_rows": 17082,
    "strat_rows": 17082,
    "keys_match": true
  },
  "edges/anatomy_gene.parquet": {
    "flat_rows": 8787955,
    "strat_rows": 8787955,
    "keys_match": true
  }
}
===== decisions['source_tables'] : list =====
len=2
[
  "nodes.parquet",
  "edges.parquet"
]
graph_variant: full | dataset_version: 2.0
```

### C5 — `properties` type in the flat tables (turn 13; command D3)

```
nodes.parquet String
edges.parquet String
```

### C6 — The same failure again (turn 15)

```
are you sure the new source policy py file provided in the previous message is fixed?  it is giving the same error:
census cross-check OK: nodes_total = 190,531 (.reference_release.nodes)
census cross-check OK: edges_total = 21,813,816 (.reference_release.edges)
WARN: unrecognised shape in /home/ec2-user/retracerx/data/manifest/okg_dispute_audit.json; treating all files as UNKNOWN.
a1_decisions.source_tables: 2 entries — A2 restricted to these.
FATAL: could not find a file list in /home/ec2-user/retracerx/data/manifest/okg_manifest.json (top-level keys: ['step', 'doi', 'server', 'dataset_version', 'version_state', 'release_time', 'resolved_at_utc', 'client', 'pinning_note', 'files'])
```

### C7 — Step 1 succeeds on the real snapshot (turn 17)

```
python scripts/a2_source_policy_2.py
census cross-check OK: nodes_total = 190,531 (.reference_release.nodes)
census cross-check OK: edges_total = 21,813,816 (.reference_release.edges)
okg_manifest: 41 files, 27 with a published-MD5 dispute, dataset_version='2.0'
dispute audit: 14 verified / 27 disputed-but-benign / 0 unadjudicated
a1_decisions.source_tables: 2 entries — A2 restricted to these.
restricted to 2/41 manifest files via a1_decisions.source_tables (dropped: ['edges/anatomy_anatomy.parquet', 'edges/anatomy_gene.parquet', 'edges/biological_process_biological_process.parquet', 'edges/biological_process_gene.parquet', 'edges/cellular_component_cellular_component.parquet', 'edges/cellular_component_gene.parquet', 'edges/disease_disease.parquet', 'edges/disease_gene.parquet', 'edges/disease_phenotype.parquet', 'edges/drug_biological_process.parquet', 'edges/drug_disease.parquet', 'edges/drug_drug.parquet', 'edges/drug_gene.parquet', 'edges/drug_phenotype.parquet', 'edges/exposure_biological_process.parquet', 'edges/exposure_cellular_component.parquet', 'edges/exposure_disease.parquet', 'edges/exposure_exposure.parquet', 'edges/exposure_gene.parquet', 'edges/exposure_molecular_function.parquet', 'edges/gene_gene.parquet', 'edges/molecular_function_gene.parquet', 'edges/molecular_function_molecular_function.parquet', 'edges/pathway_gene.parquet', 'edges/pathway_pathway.parquet', 'edges/phenotype_gene.parquet', 'edges/phenotype_phenotype.parquet', 'largest_connected_component_edges.parquet', 'largest_connected_component_nodes.parquet', 'nodes/anatomy.parquet', 'nodes/biological_process.parquet', 'nodes/cellular_component.parquet', 'nodes/disease.parquet', 'nodes/drug.parquet', 'nodes/exposure.parquet', 'nodes/gene.parquet', 'nodes/molecular_function.parquet', 'nodes/pathway.parquet', 'nodes/phenotype.parquet'])
wrote /home/ec2-user/retracerx/data/manifest/a2_source_policy.json
wrote /home/ec2-user/retracerx/data/manifest/a2_decisions.json
routed 10 node labels / 27 edge labels
labels sourced from non-verified files: 0
```

### C8 — Field inventory for the three key labels (turn 19; command D5)

```
DRG: inchi_key -> String   (43 fields: ['accession_numbers', 'alogs', 'aromatic_carbons', 'black_box_warning', 'calculated_log_p', 'canonical_smiles'])
DIS: umls_cui -> String   (23 fields: ['ancestors', 'broad_synonyms', 'children', 'code', 'concept_ids', 'concept_names'])
GEN: symbol -> String   (28 fields: ['alternative_genes', 'associated_proteins', 'biotype', 'cancer_hallmarks', 'canonical_exons', 'canonical_transcript'])
DRG-DIS sources -> Struct({'direct': List(String), 'indirect': List(String)})
```

### C9 — Nodes written; first edge label fails to decode (turn 21)

```
promoted node fields: {'name': 'String', 'description': 'String', 'inchi_key': 'String', 'umls_cui': 'String', 'symbol': 'String'}
  ANA  <- nodes.parquet                            [json, verified]
okg_manifest: 41 files, 27 with a published-MD5 dispute, dataset_version='2.0'
  BPO  <- nodes.parquet                            [json, verified]
  CCO  <- nodes.parquet                            [json, verified]
  DIS  <- nodes.parquet                            [json, verified]
  DRG  <- nodes.parquet                            [json, verified]
  EXP  <- nodes.parquet                            [json, verified]
  GEN  <- nodes.parquet                            [json, verified]
  MFN  <- nodes.parquet                            [json, verified]
  PHE  <- nodes.parquet                            [json, verified]
  PWY  <- nodes.parquet                            [json, verified]
wrote /home/ec2-user/retracerx/data/canon/canon_nodes.parquet — 190,531 rows

  DIS-GEN      <- edges.parquet                            [json, verified]
okg_manifest: 41 files, 27 with a published-MD5 dispute, dataset_version='2.0'
Traceback (most recent call last):
  File "/home/ec2-user/retracerx/scripts/a2_canon_edges.py", line 170, in <module>
    main()
  File "/home/ec2-user/retracerx/scripts/a2_canon_edges.py", line 153, in main
    build_label(label, entry).sink_parquet(out, compression="zstd")
  File "/home/ec2-user/retracerx/.venv-data/lib/python3.12/site-packages/polars/lazyframe/frame.py", line 3125, in sink_parquet
    ldf.collect(engine=engine)
  File "/home/ec2-user/retracerx/.venv-data/lib/python3.12/site-packages/polars/_utils/deprecation.py", line 97, in wrapper
    return function(*args, **kwargs)
           ^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/ec2-user/retracerx/.venv-data/lib/python3.12/site-packages/polars/lazyframe/opt_flags.py", line 344, in wrapper
    return function(*args, **kwargs)
           ^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/ec2-user/retracerx/.venv-data/lib/python3.12/site-packages/polars/lazyframe/frame.py", line 2630, in collect
    return wrap_df(ldf.collect(engine, callback))
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
polars.exceptions.ComputeError: error deserializing JSON: error deserializing value "String("CGI")" as null.
Try increasing `infer_schema_length` or specifying a schema.
This error occurred in the following expression:
        col("properties").str.json_decode()
while evaluating this larger expression:
        col("properties").str.json_decode().struct.field_by_name(sources)()
real    0m1.032s
user    0m1.694s
sys     0m1.222s
```

### C10 — Nodes re-run and the largest edge label, after the decode fix (turn 25)

```
promoted node fields: {'name': 'String', 'description': 'String', 'inchi_key': 'String', 'umls_cui': 'String', 'symbol': 'String'}
  ANA  <- nodes.parquet                            [json, verified]
okg_manifest: 41 files, 27 with a published-MD5 dispute, dataset_version='2.0'
  BPO  <- nodes.parquet                            [json, verified]
  CCO  <- nodes.parquet                            [json, verified]
  DIS  <- nodes.parquet                            [json, verified]
  DRG  <- nodes.parquet                            [json, verified]
  EXP  <- nodes.parquet                            [json, verified]
  GEN  <- nodes.parquet                            [json, verified]
  MFN  <- nodes.parquet                            [json, verified]
  PHE  <- nodes.parquet                            [json, verified]
  PWY  <- nodes.parquet                            [json, verified]
wrote /home/ec2-user/retracerx/data/canon/canon_nodes.parquet — 190,531 rows
  DIS-GEN      <- edges.parquet                            [json, verified]
okg_manifest: 41 files, 27 with a published-MD5 dispute, dataset_version='2.0'
      -> DIS-GEN.parquet 9,734,774 rows
wrote 1 label files, 9,734,774 rows
next: python scripts/a2_verify_canon.py
real    0m9.637s
user    0m29.743s
sys     0m7.978s
```

### C11 — All 27 edge labels written; first run of the gate fails on G5 (turn 27)

```
ANA-ANA      <- edges.parquet                            [json, verified]
okg_manifest: 41 files, 27 with a published-MD5 dispute, dataset_version='2.0'
      -> ANA-ANA.parquet 17,082 rows
  ANA-GEN      <- edges.parquet                            [json, verified]
      -> ANA-GEN.parquet 8,787,955 rows
  BPO-BPO      <- edges.parquet                            [json, verified]
      -> BPO-BPO.parquet 44,494 rows
  BPO-GEN      <- edges.parquet                            [json, verified]
      -> BPO-GEN.parquet 158,410 rows
  CCO-CCO      <- edges.parquet                            [json, verified]
      -> CCO-CCO.parquet 4,639 rows
  CCO-GEN      <- edges.parquet                            [json, verified]
      -> CCO-GEN.parquet 105,309 rows
  DIS-DIS      <- edges.parquet                            [json, verified]
      -> DIS-DIS.parquet 44,215 rows
  DIS-GEN      <- edges.parquet                            [json, verified]
      -> DIS-GEN.parquet 9,734,774 rows
  DIS-PHE      <- edges.parquet                            [json, verified]
      -> DIS-PHE.parquet 157,144 rows
  DRG-BPO      <- edges.parquet                            [json, verified]
      -> DRG-BPO.parquet 62 rows
  DRG-DIS      <- edges.parquet                            [json, verified]
      -> DRG-DIS.parquet 70,380 rows
  DRG-DRG      <- edges.parquet                            [json, verified]
      -> DRG-DRG.parquet 1,345,376 rows
  DRG-GEN      <- edges.parquet                            [json, verified]
      -> DRG-GEN.parquet 20,694 rows
  DRG-PHE      <- edges.parquet                            [json, verified]
      -> DRG-PHE.parquet 13,758 rows
  EXP-BPO      <- edges.parquet                            [json, verified]
      -> EXP-BPO.parquet 2,260 rows
  EXP-CCO      <- edges.parquet                            [json, verified]
      -> EXP-CCO.parquet 13 rows
  EXP-DIS      <- edges.parquet                            [json, verified]
      -> EXP-DIS.parquet 2,391 rows
  EXP-EXP      <- edges.parquet                            [json, verified]
      -> EXP-EXP.parquet 2,443 rows
  EXP-GEN      <- edges.parquet                            [json, verified]
      -> EXP-GEN.parquet 2,989 rows
  EXP-MFN      <- edges.parquet                            [json, verified]
      -> EXP-MFN.parquet 47 rows
  GEN-GEN      <- edges.parquet                            [json, verified]
      -> GEN-GEN.parquet 327,924 rows
  MFN-GEN      <- edges.parquet                            [json, verified]
      -> MFN-GEN.parquet 90,933 rows
  MFN-MFN      <- edges.parquet                            [json, verified]
      -> MFN-MFN.parquet 12,587 rows
  PHE-GEN      <- edges.parquet                            [json, verified]
      -> PHE-GEN.parquet 793,279 rows
  PHE-PHE      <- edges.parquet                            [json, verified]
      -> PHE-PHE.parquet 24,862 rows
  PWY-GEN      <- edges.parquet                            [json, verified]
      -> PWY-GEN.parquet 46,977 rows
  PWY-PWY      <- edges.parquet                            [json, verified]
      -> PWY-PWY.parquet 2,819 rows
wrote 27 label files, 21,813,816 rows
next: python scripts/a2_verify_canon.py
real    0m17.376s
user    0m53.160s
sys     0m11.713s

census cross-check OK: nodes_total = 190,531 (.reference_release.nodes)
census cross-check OK: edges_total = 21,813,816 (.reference_release.edges)
[PASS] G1 node count: 190,531 (census 190,531)
[PASS] G2 node id unique: 190,531 distinct ids of 190,531 rows
[PASS] G1b node labels: 10 labels (census 10)
[PASS] G3 edge count: 21,813,816 (census 21,813,816)
[PASS] G4 labels/relations: 27 labels / 36 distinct relations (census 27/36; PyPI's 26 is wrong)
[FAIL] G5 undirected per label: 13 undirected labels (census 12); constant within every label
[PASS] G6 dangling endpoints: 0 edge endpoints with no node row (graph_variant=full)
[PASS] G7 leakage surface: 7 pairs, 79,949 edges (census 79,949); DRG-DIS/INDICATION alone would leave 22,348 behind
[PASS] G8 census spot checks: all match
[M1] undirected storage: stored once -> ['ANA-GEN', 'BPO-GEN', 'CCO-GEN', 'DIS-GEN', 'DIS-PHE', 'DRG-BPO', 'DRG-DIS', 'DRG-PHE', 'EXP-BPO', 'EXP-CCO', 'EXP-MFN', 'MFN-GEN', 'PWY-GEN']
                        both orientations -> none
     => A7 must anti-join on endpoint_key (a (from,to) anti-join misses any pair stored the other way round);
     => A8 must decide explicitly whether to emit both orientations (PyKEEN treats triples as directed).
[M2] provenance coverage (properties.sources.*, lists — not provided_by):
shape: (10, 4)
┌─────────┬─────────┬────────────┬──────────────┐
│ label   ┆ edges   ┆ direct_cov ┆ indirect_cov │
│ ---     ┆ ---     ┆ ---        ┆ ---          │
│ str     ┆ u32     ┆ f64        ┆ f64          │
╞═════════╪═════════╪════════════╪══════════════╡
│ DIS-GEN ┆ 9734774 ┆ 1.0        ┆ 0.002607     │
│ ANA-GEN ┆ 8787955 ┆ 1.0        ┆ 0.0          │
│ DRG-DRG ┆ 1345376 ┆ 1.0        ┆ 0.0          │
│ PHE-GEN ┆ 793279  ┆ 1.0        ┆ 0.00166      │
│ GEN-GEN ┆ 327924  ┆ 1.0        ┆ 1.0          │
│ BPO-GEN ┆ 158410  ┆ 1.0        ┆ 1.0          │
│ DIS-PHE ┆ 157144  ┆ 1.0        ┆ 1.0          │
│ CCO-GEN ┆ 105309  ┆ 1.0        ┆ 1.0          │
│ MFN-GEN ┆ 90933   ┆ 1.0        ┆ 1.0          │
│ DRG-DIS ┆ 70380   ┆ 1.0        ┆ 0.785962     │
└─────────┴─────────┴────────────┴──────────────┘
[M3] promoted key coverage (the 'A6 is a join, not a project' premise):
     {'field': 'inchi_key', 'owner': 'DRG', 'present': True, 'nodes': 16766, 'with_key': 10446, 'coverage': 0.623}
     {'field': 'umls_cui', 'owner': 'DIS', 'present': True, 'nodes': 36345, 'with_key': 1073, 'coverage': 0.0295}
     {'field': 'symbol', 'owner': 'GEN', 'present': True, 'nodes': 61306, 'with_key': 61108, 'coverage': 0.9968}
     -> a1_keycoverage.py is the A6 gate; run it against canon_nodes.parquet.
[M4] self-loops: 5,761 | duplicate (from,to,label,relation) tuples: 0 (0 extra rows). Not removed here — A2 canonicalizes, it does not edit the graph.
wrote /home/ec2-user/retracerx/data/manifest/a2_integrity.json
wrote /home/ec2-user/retracerx/data/manifest/a2_canon_manifest.json
FAILED GATES: ['G5 undirected per label'] — do not proceed to A3.
```

### C12 — `a2_diag_undirected.py` (turn 31)

```
flat file : /home/ec2-user/retracerx/data/okg_cache/doi_10_7910_DVN_IYNGEV/2.0/edges.parquet
flat edges.parquet : 13 undirected labels
stratified edges/* : 13 undirected labels
  undirected in flat only      : none
  undirected in stratified only: none
flat and stratified agree on `undirected` for every label they share.
census records mentioning `undirected`:
  .directionality[0].undirected = false
  .directionality[1].undirected = true
  .directionality[2].undirected = false
  .directionality[3].undirected = true
  .directionality[4].undirected = false
  .directionality[5].undirected = true
  .directionality[6].undirected = false
  .directionality[7].undirected = true
  .directionality[8].undirected = true
  .directionality[9].undirected = true
  .directionality[10].undirected = true
  .directionality[11].undirected = false
  .directionality[12].undirected = false
  .directionality[13].undirected = true
  .directionality[14].undirected = true
  .directionality[15].undirected = true
  .directionality[16].undirected = false
  .directionality[17].undirected = false
  .directionality[18].undirected = false
  .directionality[19].undirected = true
  .directionality[20].undirected = false
  .directionality[21].undirected = true
  .directionality[22].undirected = false
  .directionality[23].undirected = false
  .directionality[24].undirected = false
  .directionality[25].undirected = true
  .directionality[26].undirected = false
the 13 undirected labels A2 measured:
  ['ANA-GEN', 'BPO-GEN', 'CCO-GEN', 'DIS-GEN', 'DIS-PHE', 'DRG-BPO', 'DRG-DIS', 'DRG-PHE', 'EXP-BPO', 'EXP-CCO', 'EXP-MFN', 'MFN-GEN', 'PWY-GEN']
verdict:
  compare A2's 13 against the census record printed above before editing
  anything. If the census counted 12 from the same bytes, one of the two
  counts has a bug — find it, do not paper over it.
```

### C13 — One disease node's properties, and where identifiers might live (turn 37; command D7)

The first part is cut at 1,500 characters by the command itself.

```
{
  "sources": {
    "direct": [
      "OPEN_TARGETS",
      "DRUG_CENTRAL",
      "MONDO"
    ],
    "indirect": []
  },
  "name": "synucleinopathy",
  "description": "A neurodegenerative disease that is characterized by the abnormal accumulation of aggregates of alpha-synuclein protein in neurons, nerve fibres or glial cells. [url:http://en.wikipedia.org/wiki/Synucleinopathies ]",
  "code": "http://purl.obolibrary.org/obo/DOID_0050890",
  "xrefs": null,
  "parents": [
    "MONDO_0019052",
    "MONDO_0021179",
    "MONDO_0024237"
  ],
  "exact_synonyms": null,
  "related_synonyms": [
    "alpha synucleinopathies",
    "synucleinopathies"
  ],
  "narrow_synonyms": [],
  "broad_synonyms": [],
  "obsolete_terms": [],
  "obsolete_xrefs": [],
  "children": [
    "EFO_0006792",
    "EFO_1001050"
  ],
  "ancestors": [
    "MONDO_0024237",
    "EFO_0005772",
    "EFO_0000618",
    "MONDO_0019052",
    "EFO_0000589",
    "EFO_0009386",
    "MONDO_0021179",
    "EFO_0000508",
    "OTAR_0000020",
    "MONDO_0100545",
    "OTAR_0000018"
  ],
  "descendants": [
    "MONDO_0000211",
    "MONDO_0016418",
    "MONDO_0014889",
    "EFO_0006792",
    "MONDO_0003122",
    "MONDO_0012205",
    "EFO_1001050",
    "MONDO_0014835",
    "MONDO_0010080"
  ],
  "therapeutic_areas": [
    "EFO_0000618",
    "OTAR_0000018",
    "OTAR_0000020"
  ],
  "is_leaf": false,
  "concept_ids": null,
  "concept_names": null,
  "umls_cui": null,
  "snomed_full_names": null,
  "cui_semantic_type": null,
  "snomed_c
concept_ids    non-empty on DIS: 0.030
code           non-empty on DIS: 0.994
concept_names  non-empty on DIS: 0.030
xrefs          non-empty on DIS: 0.239
```

### C14 — `a2_diag_dis_keys.py` (turn 41)

The prefix table is shortened by the display (the `…` row).

```
DIS nodes: 36,345 | umls_cui present: 1,073/36,345 = 3.0%
id_prefix distribution on DIS (the merge shows up here):
shape: (11, 2)
┌───────────┬───────┐
│ id_prefix ┆ nodes │
│ ---       ┆ ---   │
│ str       ┆ u32   │
╞═══════════╪═══════╡
│ EFO       ┆ 11960 │
│ MONDO     ┆ 11724 │
│ OBA       ┆ 10997 │
│ ORPHANET  ┆ 1637  │
│ OTAR      ┆ 9     │
│ …         ┆ …     │
│ OBI       ┆ 4     │
│ NCIT      ┆ 3     │
│ MP        ┆ 2     │
│ PATO      ┆ 2     │
│ OGMS      ┆ 1     │
└───────────┴───────┘
DIS nodes touched by any DRG-DIS edge: 2,466
  umls_cui present: 1,073/2,466 = 43.5%   <- the A6 number for this population
DIS nodes touched by gold-set relations only: 2,466
  umls_cui present: 1,073/2,466 = 43.5%   <- the A6 number for this population
xrefs — is there a second route to a CUI?
  vocabularies seen in xrefs (sample of up to 400 drug-touched DIS nodes):
    MEDGEN         394
    UMLS           394
    NCIT           384
    SCTID          355
    DOID           319
    ICD9           277
    NANDO          272
    MESH           261
    GARD           222
    Orphanet       213
    icd11.foundation 167
    MedDRA         124
    NORD           107
    ICD10CM        83
    OMIM           80
  examples: ['MEDGEN:267607', 'NCIT:C35772', 'SCTID:85670002', 'ICD9:269.1', 'ICD9:269.2', 'MESH:D001361', 'UMLS:C1510471', 'MEDGEN:65121', 'UMLS:C0221023', 'SCTID:191347008', 'MedDRA:10053176', 'ICD9:288.02']
  -> UMLS-ish vocabularies in xrefs: ['UMLS']
drug-touched DIS with non-empty xrefs: 827/2,466 = 33.5%
  of those, WITHOUT a umls_cui: 422  <- what an xrefs route would add on top
read this as: if the gold-set coverage above is high, A6 stays a join and
M3's 2.95% was the wrong denominator. If it is also ~3%, A6 needs an external
mapping (MONDO/EFO -> UMLS via OxO or MRCONSO) and that is a design change,
not a column change. Either way A2 stands: it measured, it did not guess.
```

### C15 — Node rebuild fails: `xrefs` is not one shape (turn 45)

```
promoted node fields: {'name': 'String', 'description': 'String', 'inchi_key': 'String', 'umls_cui': 'String', 'symbol': 'String'}
  ANA  <- nodes.parquet                            [json, verified]
okg_manifest: 41 files, 27 with a published-MD5 dispute, dataset_version='2.0'
  BPO  <- nodes.parquet                            [json, verified]
  CCO  <- nodes.parquet                            [json, verified]
  DIS  <- nodes.parquet                            [json, verified]
  DRG  <- nodes.parquet                            [json, verified]
  EXP  <- nodes.parquet                            [json, verified]
  GEN  <- nodes.parquet                            [json, verified]
  MFN  <- nodes.parquet                            [json, verified]
  PHE  <- nodes.parquet                            [json, verified]
  PWY  <- nodes.parquet                            [json, verified]
Traceback (most recent call last):
  File "/home/ec2-user/retracerx/scripts/a2_canon_nodes.py", line 199, in <module>
    main()
  File "/home/ec2-user/retracerx/scripts/a2_canon_nodes.py", line 189, in main
    pl.concat(frames, how="vertical_relaxed").sink_parquet(CANON_NODES, compression="zstd")
  File "/home/ec2-user/retracerx/.venv-data/lib/python3.12/site-packages/polars/lazyframe/frame.py", line 3125, in sink_parquet
    ldf.collect(engine=engine)
  File "/home/ec2-user/retracerx/.venv-data/lib/python3.12/site-packages/polars/_utils/deprecation.py", line 97, in wrapper
    return function(*args, **kwargs)
           ^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/ec2-user/retracerx/.venv-data/lib/python3.12/site-packages/polars/lazyframe/opt_flags.py", line 344, in wrapper
    return function(*args, **kwargs)
           ^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/ec2-user/retracerx/.venv-data/lib/python3.12/site-packages/polars/lazyframe/frame.py", line 2630, in collect
    return wrap_df(ldf.collect(engine, callback))
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
polars.exceptions.ComputeError: error deserializing JSON: error deserializing value "Object({"id": String("51632"), "source": String("HGNC")})" as string.
Try increasing `infer_schema_length` or specifying a schema.
This error occurred in the following expression:
        col("properties").str.json_decode()
while evaluating this larger expression:
        col("properties").str.json_decode().struct.field_by_name(name)()
```

### C16 — Node rebuild passes; all nine gates pass; disease `xrefs` not yet promoted (turn 47)

M1–M4 are elided: they are identical to C11.

```
promoted node fields: {'name': 'String', 'description': 'String', 'inchi_key': 'String', 'umls_cui': 'String', 'symbol': 'String'}
  ANA  <- nodes.parquet                            [json, verified]
okg_manifest: 41 files, 27 with a published-MD5 dispute, dataset_version='2.0'
       ANA xrefs: List(String), parsed as VOCAB:LOCAL
  BPO  <- nodes.parquet                            [json, verified]
       BPO xrefs: List(String), parsed as VOCAB:LOCAL
  CCO  <- nodes.parquet                            [json, verified]
       CCO xrefs: List(String), parsed as VOCAB:LOCAL
  DIS  <- nodes.parquet                            [json, verified]
WARN: DIS: xrefs present but not promoted — sample saw only empty/null xrefs, so the element shape is unproven — raise --infer-rows if this label matters. The blob is still intact in properties_json.
  DRG  <- nodes.parquet                            [json, verified]
  EXP  <- nodes.parquet                            [json, verified]
  GEN  <- nodes.parquet                            [json, verified]
       GEN xrefs: List(Struct) with .source/.id
  MFN  <- nodes.parquet                            [json, verified]
       MFN xrefs: List(String), parsed as VOCAB:LOCAL
  PHE  <- nodes.parquet                            [json, verified]
       PHE xrefs: List(String), parsed as VOCAB:LOCAL
  PWY  <- nodes.parquet                            [json, verified]
wrote /home/ec2-user/retracerx/data/canon/canon_nodes.parquet — 190,531 rows

census cross-check OK: nodes_total = 190,531 (.reference_release.nodes)
census cross-check OK: edges_total = 21,813,816 (.reference_release.edges)
[PASS] G1 node count: 190,531 (census 190,531)
[PASS] G2 node id unique: 190,531 distinct ids of 190,531 rows
[PASS] G1b node labels: 10 labels (census 10)
[PASS] G3 edge count: 21,813,816 (census 21,813,816)
[PASS] G4 labels/relations: 27 labels / 36 distinct relations (census 27/36; PyPI's 26 is wrong)
[PASS] G5 undirected per label: 13 undirected labels (census .directionality: 13); constant within every label
[PASS] G6 dangling endpoints: 0 edge endpoints with no node row (graph_variant=full)
[PASS] G7 leakage surface: 7 pairs, 79,949 edges (census 79,949); DRG-DIS/INDICATION alone would leave 22,348 behind
[PASS] G8 census spot checks: all match
[... M1, M2, M3, M4 as in C11 ...]
[M5] disease join keys (M3's denominator is every DIS node; A6 only needs the drug-touched ones):
     every DIS node: 36,345 nodes
       umls_cui         1,073 (2.9%)
       via xrefs        0 (0.0%)
       either           1,073 (2.9%)  <- A6's real ceiling
       xrefs adds       0 nodes the native key misses
     DIS nodes touching a DRG-DIS edge: 2,466 nodes
       umls_cui         1,073 (43.5%)
       via xrefs        0 (0.0%)
       either           1,073 (43.5%)  <- A6's real ceiling
       xrefs adds       0 nodes the native key misses
     other bridges visible in xrefs (top vocabularies across DIS):
       []
wrote /home/ec2-user/retracerx/data/manifest/a2_integrity.json
wrote /home/ec2-user/retracerx/data/manifest/a2_canon_manifest.json
A2 gates all pass. canon_nodes.parquet + canon_edges/ are the pinned graph.
```

### C17 — Inventory re-measured over whole node labels; disease `xrefs` now promoted (turn 49)

The gate output that followed in the same paste (the reply quotes its M5 figures) is not in the
stored message. The long `dropped:` list is elided; it is identical to C7.

```
census cross-check OK: nodes_total = 190,531 (.reference_release.nodes)
census cross-check OK: edges_total = 21,813,816 (.reference_release.edges)
okg_manifest: 41 files, 27 with a published-MD5 dispute, dataset_version='2.0'
dispute audit: 14 verified / 27 disputed-but-benign / 0 unadjudicated
a1_decisions.source_tables: 2 entries — A2 restricted to these.
restricted to 2/41 manifest files via a1_decisions.source_tables (dropped: [... 39 names as in C7 ...])
wrote /home/ec2-user/retracerx/data/manifest/a2_source_policy.json
wrote /home/ec2-user/retracerx/data/manifest/a2_decisions.json
routed 10 node labels / 27 edge labels
labels sourced from non-verified files: 0

promoted node fields: {'name': 'String', 'description': 'String', 'inchi_key': 'String', 'umls_cui': 'String', 'symbol': 'String'}ymbol': 'String'}
  ANA  <- nodes.parquet                            [json, verified]
okg_manifest: 41 files, 27 with a published-MD5 dispute, dataset_version='2.0'
       ANA xrefs: List(String), parsed as VOCAB:LOCAL
  BPO  <- nodes.parquet                            [json, verified]
       BPO xrefs: List(String), parsed as VOCAB:LOCAL
  CCO  <- nodes.parquet                            [json, verified]
       CCO xrefs: List(String), parsed as VOCAB:LOCAL
  DIS  <- nodes.parquet                            [json, verified]
       DIS xrefs: List(String), parsed as VOCAB:LOCAL
  DRG  <- nodes.parquet                            [json, verified]
  EXP  <- nodes.parquet                            [json, verified]
  GEN  <- nodes.parquet                            [json, verified]
       GEN xrefs: List(Struct) with .source/.id
  MFN  <- nodes.parquet                            [json, verified]
       MFN xrefs: List(String), parsed as VOCAB:LOCAL
  PHE  <- nodes.parquet                            [json, verified]
       PHE xrefs: List(String), parsed as VOCAB:LOCAL
  PWY  <- nodes.parquet                            [json, verified]
wrote /home/ec2-user/retracerx/data/canon/canon_nodes.parquet — 190,531 rows
```

### C18 — Node rebuild after the URL change (turn 53)

The paste begins part-way through the run.

```
okg_manifest: 41 files, 27 with a published-MD5 dispute, dataset_version='2.0'
       ANA xrefs: List(String), parsed as VOCAB:LOCAL
  BPO  <- nodes.parquet                            [json, verified]
       BPO xrefs: List(String), parsed as VOCAB:LOCAL
  CCO  <- nodes.parquet                            [json, verified]
       CCO xrefs: List(String), parsed as VOCAB:LOCAL
  DIS  <- nodes.parquet                            [json, verified]
       DIS xrefs: List(String), parsed as VOCAB:LOCAL
  DRG  <- nodes.parquet                            [json, verified]
  EXP  <- nodes.parquet                            [json, verified]
  GEN  <- nodes.parquet                            [json, verified]
       GEN xrefs: List(Struct) with .source/.id
  MFN  <- nodes.parquet                            [json, verified]
       MFN xrefs: List(String), parsed as VOCAB:LOCAL
  PHE  <- nodes.parquet                            [json, verified]
       PHE xrefs: List(String), parsed as VOCAB:LOCAL
  PWY  <- nodes.parquet                            [json, verified]
wrote /home/ec2-user/retracerx/data/canon/canon_nodes.parquet — 190,531 rows
```

### C19 — Probe command pasted on one line with its backslashes (turn 65)

```
python scripts/a5_key_probe.py \ --broad-drug data/sources/repurposing_drugs_20200324.txt \ --broad-sample data/sources/repo-sample-annotation-20240610.txt \ --repodb data/sources/repodb_full.csv
usage: a5_key_probe.py [-h] [--broad-drug BROAD_DRUG]
                       [--broad-sample BROAD_SAMPLE] [--repodb REPODB]
                       [--sample-rows SAMPLE_ROWS]
a5_key_probe.py: error: unrecognized arguments:  --broad-drug data/sources/repurposing_drugs_20200324.txt  --broad-sample data/sources/repo-sample-annotation-20240610.txt  --repodb data/sources/repodb_full.csv
```

### C20 — Broad pin refuses on tab padding (turn 71; command D12 as first given)

```
Something wrong in the code re reading dates:
FATAL: the two Broad files are different vintages: {'drug': '8/18/2025\t\t\t\t', 'sample': '8/18/2025\t\t\t\t\t\t\t\t\t\t'}. They join on pert_iname; a mismatched pair drops drugs silently.
```

### C21 — `broad_manifest.json` as written (turn 73)

```
Works now.  Output below
{
  "source": "Broad Drug Repurposing Hub",
  "url": "https://repo-hub.broadinstitute.org/repurposing",
  "fetched_utc": "2026-07-17T10:32:27+00:00",
  "pinning_note": "Broad refreshes content behind stable URLs: the filename date is when the URL was created, NOT the content version. !File_date + sha256 are the pin. (The DOI pins nothing (A1); the filename pins nothing (A4).)",
  "files": {
    "drug": {
      "local_path": "data/sources/repo-drug-annotation-20200324.txt",
      "filename": "repo-drug-annotation-20200324.txt",
      "sha256": "5f8284538e73c19a316d1cf45ea10300de6e15c555d75ced7c1b7387457fc523",
      "bytes": 661900,
      "rows": 7540,
      "columns": [
        "pert_iname",
        "clinical_phase",
        "moa",
        "target",
        "disease_area",
        "indication"
      ],
      "file_date": "8/18/2025",
      "restrictions": "The Drug Repurposing Hub data is provided for non-commercial use only."
    },
    "sample": {
      "local_path": "data/sources/repo-sample-annotation-20240610.txt",
      "filename": "repo-sample-annotation-20240610.txt",
      "sha256": "06eb19ad48f0e3301dbead3e184c14fd37b31c220151d5cd87fa487483db73fd",
      "bytes": 4072927,
      "rows": 22612,
      "columns": [
        "broad_id",
        "pert_iname",
        "qc_incompatible",
        "purity",
        "vendor",
        "catalog_no",
        "vendor_name",
        "expected_mass",
        "smiles",
        "InChIKey",
        "pubchem_cid",
        "deprecated_broad_id"
      ],
      "file_date": "8/18/2025",
      "restrictions": "The Drug Repurposing Hub data is provided for non-commercial use only."
    }
  },
  "file_date": "8/18/2025"
}
```

### C22 — `a6_dis_headroom.py` (turn 93)

```
repoDB unique CUIs        : 1,462
  reachable today         : 719/1,462 = 49.2%
  UNMATCHED               : 743/1,462 = 50.8%   <- the target
[1] CEILING — unmatched CUIs whose ind_name matches an OKG DIS name/synonym:
    106/743 = 14.3% of the unmatched   (91,656 normalised names/synonyms indexed, 88,868 from synonyms)
    -> a crosswalk could plausibly recover AT MOST ~106 more CUIs,
       taking coverage from 719/1,462 = 49.2% to at best 825/1,462 = 56.4%
    -> 637 unmatched CUIs have NO name-alike in OKG at all: those
       diseases are absent from the graph and NO crosswalk reaches them.
       recoverable  C0041912  Upper Respiratory Infections
       recoverable  C0016204  Flatulence
       recoverable  C0401160  Chemotherapy-induced nausea and vomiting
       recoverable  C0031946  Pinta
       recoverable  C0005138  Berylliosis
       recoverable  C0740394  Hyperuricemia
       recoverable  C0023434  Chronic Lymphocytic Leukemia
       recoverable  C1333064  Classical Hodgkin's Lymphoma
       recoverable  C0268124  Adenosine deaminase deficiency
       recoverable  C0022729  Klebsiella Infections
       recoverable  C0600040  Chronic interstitial cystitis
       recoverable  C0025202  melanoma
       absent       C0006266  Bronchospasm
       absent       C0178416  Hypoplastic anemia
       absent       C1282496  Metastasis from malignant tumor of prostate
       absent       C2887088  Sepsis due to Staphylococcus aureus
[2] PAYOFF — drug-touched DIS nodes with NO CUI by any current route: 987
    id namespace of those keyless nodes (a MONDO crosswalk only reaches MONDO):
      EFO                  897
      ORPHANET             51
      MONDO                35
      DOID                 2
      MP                   2
    vocabularies they DO carry (this is which crosswalk to buy):
      SCTID                9 nodes
      MESH                 8 nodes
      GARD                 8 nodes
      Orphanet             8 nodes
      NCIT                 6 nodes
      ICD9                 6 nodes
      DOID                 5 nodes
      MedDRA               4 nodes
      NANDO                4 nodes
      icd11.foundation     3 nodes
      MONDO                2 nodes
      NORD                 2 nodes
    CAP: any crosswalk is bounded by repoDB's 743 unmatched CUIs,
         NOT by these 987 nodes. Enriching a node repoDB never
         mentions adds nothing. And note the xrefs route already gave 406 nodes
         a CUI and produced ZERO extra repoDB matches — ontology-lineage CUIs
         and repoDB's DrugCentral/AACT-lineage CUIs barely intersect.
[3] AMBIGUITY — a cascade must state a rule for both of these:
    CUIs mapping to >1 OKG DIS node : 21   (join duplicates gold pairs; corrupts holdout counts)
    OKG DIS nodes with >1 CUI       : 0
      C0041234 -> ['EFO_0008559', 'MONDO_0001444']
      C0031036 -> ['EFO_0009012', 'MONDO_0019170']
      C0003850 -> ['EFO_0009086', 'MONDO_0002277']
wrote /home/ec2-user/retracerx/data/manifest/a6_dis_headroom.json
```


### C23 — Distinct (label, relation) pairs (turn 101; output of D13)

```text
distinct (label,relation) pairs: 57
per label: [('DRG-GEN', 23), ('DRG-PHE', 5), ('DRG-DIS', 3), ('ANA-GEN', 2), ('DRG-DRG', 2)]
```
