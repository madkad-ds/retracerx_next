# ReTraceRx — Conversation record: A3 (load OptimusKG into Neo4j) — Part 3 of 3: evidence

Word-for-word material for the A3 conversation record (`RETRACERX_CHATDOC_A3_Neo4j_Load_1_RECORD.md` and
`RETRACERX_CHATDOC_A3_Neo4j_Load_2_DECISIONS_RERUN.md`). Nothing here is new analysis, and everything is reproduced as the chat left it.

| appendix | contents |
|---|---|
| **A** | `a3_decisions.json` — the hand-written decisions file, in full |
| **C** | Terminal output the user pasted during the run (re-run checkpoints) |
| **D** | One-off diagnostic commands written in the chat |

(There is no Appendix B.) The six scripts the chat wrote are **not** reprinted: the repository is
their source. They are listed, with their edit history, in §5.1 of Part 1.

---

## Appendix A — `data/manifest/a3_decisions.json` (the hand-written decisions file)

Written at turn 15 and never edited afterwards. It is static: placed on the box by hand and
committed; no script writes it, and every A3 script reads it. Reprinted exactly as the chat left
it, including passages the same chat later contradicted — those are listed, as the documenter's
observations, in §8.5 of Part 2.

````json
{
  "step": "A3",
  "frozen": true,
  "frozen_date": "2026-07-23",
  "note": "Written by hand, in the A1.5 pattern. Every decision carries its warrant and the measurement the warrant rests on. Downstream scripts READ this file; they do not re-derive it.",

  "graph_variant": {
    "value": "READ_FROM:data/manifest/a1_decisions.json#graph_variant",
    "warrant": "A1.5 froze full vs lcc. A3 must not assume; every count depends on it."
  },

  "relationship_type_scheme": {
    "value": "composite",
    "format": "LABEL__RELATION",
    "construction": "label.replace('-','_') + '__' + relation",
    "example": "DRG-DIS + INDICATION -> DRG_DIS__INDICATION",
    "distinct_types": 57,
    "warrant": [
      "57 distinct (label, relation) pairs measured from a2_integrity.json.edges_by_label_relation. Not 27 labels, not 36 relations.",
      "A Neo4j relationship has exactly ONE type. label and relation cannot both be types; the node-side 'GEN;Node' multi-label trick has no relationship equivalent.",
      "relation alone collapses INDICATION across DRG-DIS / DRG-PHE / DRG-BPO (57,601 + 1,027 + 62), losing the label distinction that DEFINES the leakage surface (G7).",
      "label alone collapses INDICATION with CONTRAINDICATION inside DRG-DIS.",
      "The (label, relation) PAIR is the unit of meaning: the A7 surface is 7 pairs / 79,949 edges.",
      "57 is far inside Neo4j's usable type range; type-count ergonomics degrade in the thousands.",
      "Double underscore is unambiguously reversible because no label contains '_' and no relation contains '__' (both asserted at emit).",
      "No backticks required: every generated name matches ^[A-Za-z_][A-Za-z0-9_]*$ (asserted at emit)."
    ]
  },

  "leakage_filter_method": {
    "value": "re-import",
    "rejected": "delete-in-place",
    "filter_language": "polars",
    "filter_key": "endpoint_key + relation",
    "warrant": [
      "Keeps the anti-join in the language where A2 MEASURED its safety. endpoint_key is orientation-insensitive on the 13 undirected labels, each stored exactly once (G5/M1); a (from,to) join under-removes silently.",
      "The Neo4j store becomes a pure function of sha256-pinned inputs (canon_edges/ + removed_edge_ids.csv), so a3_manifest.json fully describes it. Delete-in-place makes the store 'import, then N mutations' — reproducible only if the mutation script is itself versioned.",
      "Delete-in-place does not avoid the rebuild, it defers it: the deleted edges are gone from the store, so returning to the full graph requires re-emit + re-import anyway.",
      "Cypher therefore never has to EXPRESS the leakage surface. Composite TYPE is retained for query ergonomics and verification, not for deletion correctness.",
      "Neo4j does not reclaim store space on delete without a store copy; a deleted graph stays full-size on disk, so file size cannot serve as a variant tell either."
    ]
  },

  "node_label_scheme": {
    "value": "shared_Node",
    "emitted_as": "<LABEL>;Node",
    "warrant": "One uniqueness constraint on (:Node) replaces ten per-label constraints. The importer supports ';'-delimited labels natively."
  },

  "uniqueness_constraint_key": {
    "value": "id",
    "warrant": "A2 froze id as VERBATIM and G2 measured it globally unique across all 190,531 nodes. The how-to's id_curie does not exist as a column; a constraint on a non-existent property is a SILENT NO-OP.",
    "rejected": "id_curie"
  },

  "relationship_properties_emitted": {
    "value": ["label", "relation", "undirected", "endpoint_key"],
    "warrant": [
      "label + relation: the composite type splits the graph into 57 types; these properties keep cross-group queries (WHERE r.relation='INDICATION') possible without enumerating types.",
      "undirected: REQUIRED. Neo4j always stores relationships directed, and the 13 undirected labels are stored one-way only. Without this property a Cypher author cannot distinguish 'genuinely directed' from 'stored once, semantically symmetric' and will write -[r]-> where -[r]- is required.",
      "endpoint_key: serves A7 verification and per-edge lookup against removed_edge_ids.csv."
    ]
  },

  "properties_not_loaded": {
    "value": ["properties_json", "src_file", "src_checksum", "sources_direct", "sources_indirect", "description"],
    "warrant": [
      "Neo4j is a traversal runtime, not a second copy of the data. The canonical Parquet remains authoritative.",
      "properties_json is the only field that could carry embedded newlines and force the slow --multiline-fields=true path across all 21.8M edges.",
      "description is NULL for all 190,531 nodes (errata E4); the demo surface uses name.",
      "Provenance (sources_direct / sources_indirect) stays in Parquet: it is a list, uneven across labels (0% on ANA-GEN and DRG-DRG), and citation-building reads the canonical tables, not the graph."
    ]
  },

  "node_properties_emitted": {
    "value": ["id", "label", "id_prefix", "name", "inchi_key", "umls_cui", "symbol"],
    "warrant": "id_prefix is carried so demo and eval queries can exclude the 10,997 OBA nodes (biological attributes, not diseases) without a round-trip to Parquet."
  },

  "declared_transformations": {
    "node_name_whitespace_normalized": {
      "value": true,
      "what": "CR/LF/TAB inside node.name are replaced with a single space in nodes.csv ONLY.",
      "warrant": "Avoids forcing --multiline-fields=true, which would slow the 21.8M-edge import for a node-only problem. Canonical names in canon_nodes.parquet are untouched. The count of affected rows is measured and recorded in a3_manifest.json; if it is 0 this transformation is a no-op."
    }
  },

  "variant_marker": {
    "value": "(:_Meta {singleton:true})",
    "warrant": "Neo4j Community Edition hosts ONE database and nothing inside it says which variant is loaded. Without a marker you can evaluate against the full graph and never know. a3_verify.py refuses to pass if the marker disagrees with the counts it measures.",
    "fields": ["graph_variant", "dataset_version", "edges_csv_sha256", "removed_edge_count", "imported_at"]
  },

  "query_convention": {
    "default_pattern": "-[r]-",
    "warrant": "13 of 27 labels are undirected and stored one-way only. Directed patterns silently miss half the graph. Use -[r]-> ONLY where r.undirected = false is checked. Applies to demo subgraph, verification snippets, and every template handed to retrieval."
  },

  "a7_contract": {
    "removed_edge_ids_csv_must_carry": ["endpoint_key", "relation", "from", "to", "label"],
    "warrant": "a3_emit_csvs.py FATALs without endpoint_key. The (from,to) fallback under-removes on undirected labels with no visible symptom, which is precisely the failure endpoint_key exists to prevent."
  }
}
````

---

## Appendix C — Terminal output as the user pasted it

Checkpoints for a re-run: this is what the original run printed. Copied from the transcript.
Two kinds of lines are elided and marked: the ten system-journal lines in C1, and the importer's
per-5% progress bars in C9. Nothing else is shortened.

### C1 — Docker service status (turn 22)

````
sudo systemctl status docker --no-pager || sudo systemctl start docker
● docker.service - Docker Application Container Engine
     Loaded: loaded (/usr/lib/systemd/system/docker.service; enabled; preset: disabled)
     Active: active (running) since Thu 2026-07-23 07:29:09 UTC; 4h 31min ago
TriggeredBy: ● docker.socket
       Docs: https://docs.docker.com
    Process: 3626 ExecStartPre=/bin/mkdir -p /run/docker (code=exited, status=0/SUCCESS)
    Process: 3637 ExecStartPre=/usr/libexec/docker/docker-setup-runtimes.sh (code=exited, status=0/SUCCESS)
   Main PID: 3638 (dockerd)
      Tasks: 10
     Memory: 110.3M
        CPU: 2.422s
     CGroup: /system.slice/docker.service
             └─3638 /usr/bin/dockerd -H fd:// --containerd=/run/containerd/cont…
[10 journal lines elided — timestamps Jul 23 07:29:06–07:29:09, host in us-west-2]
Hint: Some lines were ellipsized, use -l to show in full.
````

### C2 — Container state before starting (turn 24)

````
CONTAINER ID   IMAGE               COMMAND                  CREATED      STATUS                  PORTS     NAMES
redacted neo4j:5-community   "tini -g -- /startup…"   9 days ago   Exited (0) 9 days ago             retracerx-neo4j
````

### C3 — First emit attempt: census key not found (turn 26)

````
[A3][FATAL] could not locate total node count in okg_census.json
           tried paths: ['nodes_total', 'counts.nodes', 'totals.nodes', 'nodes.total', 'graph.nodes', 'n_nodes']
           top-level keys present: ['census_variant', 'dataset_version', 'directionality', 'doi', 'drift_vs_reference', 'edge_columns', 'edges_by_label_relation', 'id_examples', 'lcc_delta', 'leakage_surface', 'leakage_total_edges', 'n_edge_labels', 'n_relations', 'node_columns', 'nodes_by_label', 'reference_release', 'variants']
           Fix the candidate list in a3_common/pick() against the real file. Do not hardcode the value.
````

### C3b — The census pair table (turn 27)

Not a paste: these are the values the assistant used in its check script at turn 27, which summed
to the census totals. 57 rows = the 57 composite relationship types.

| label | relation | composite type | edges | leakage surface |
|---|---|---|---:|:---:|
| DIS-GEN | ASSOCIATED_WITH | `DIS_GEN__ASSOCIATED_WITH` | 9,734,774 |  |
| ANA-GEN | EXPRESSION_PRESENT | `ANA_GEN__EXPRESSION_PRESENT` | 6,616,463 |  |
| ANA-GEN | EXPRESSION_ABSENT | `ANA_GEN__EXPRESSION_ABSENT` | 2,171,492 |  |
| DRG-DRG | SYNERGISTIC_INTERACTION | `DRG_DRG__SYNERGISTIC_INTERACTION` | 1,341,086 |  |
| PHE-GEN | ASSOCIATED_WITH | `PHE_GEN__ASSOCIATED_WITH` | 793,279 |  |
| GEN-GEN | INTERACTS_WITH | `GEN_GEN__INTERACTS_WITH` | 327,924 |  |
| BPO-GEN | INTERACTS_WITH | `BPO_GEN__INTERACTS_WITH` | 158,410 |  |
| DIS-PHE | PHENOTYPE_PRESENT | `DIS_PHE__PHENOTYPE_PRESENT` | 157,144 |  |
| CCO-GEN | INTERACTS_WITH | `CCO_GEN__INTERACTS_WITH` | 105,309 |  |
| MFN-GEN | INTERACTS_WITH | `MFN_GEN__INTERACTS_WITH` | 90,933 |  |
| DRG-DIS | INDICATION | `DRG_DIS__INDICATION` | 57,601 | yes |
| PWY-GEN | INTERACTS_WITH | `PWY_GEN__INTERACTS_WITH` | 46,977 |  |
| BPO-BPO | IS_A | `BPO_BPO__IS_A` | 44,494 |  |
| DIS-DIS | PARENT | `DIS_DIS__PARENT` | 44,215 |  |
| PHE-PHE | PARENT | `PHE_PHE__PARENT` | 24,862 |  |
| ANA-ANA | PARENT | `ANA_ANA__PARENT` | 17,082 |  |
| MFN-MFN | IS_A | `MFN_MFN__IS_A` | 12,587 |  |
| DRG-DIS | CONTRAINDICATION | `DRG_DIS__CONTRAINDICATION` | 11,718 | yes |
| DRG-GEN | TARGET | `DRG_GEN__TARGET` | 9,465 |  |
| DRG-PHE | CONTRAINDICATION | `DRG_PHE__CONTRAINDICATION` | 8,279 | yes |
| DRG-GEN | ENZYME | `DRG_GEN__ENZYME` | 4,857 |  |
| CCO-CCO | IS_A | `CCO_CCO__IS_A` | 4,639 |  |
| DRG-DRG | PARENT | `DRG_DRG__PARENT` | 4,290 |  |
| DRG-PHE | ASSOCIATED_WITH | `DRG_PHE__ASSOCIATED_WITH` | 3,677 |  |
| EXP-GEN | INTERACTS_WITH | `EXP_GEN__INTERACTS_WITH` | 2,989 |  |
| PWY-PWY | PARENT | `PWY_PWY__PARENT` | 2,819 |  |
| DRG-GEN | TRANSPORTER | `DRG_GEN__TRANSPORTER` | 2,764 |  |
| EXP-EXP | PARENT | `EXP_EXP__PARENT` | 2,443 |  |
| EXP-DIS | LINKED_TO | `EXP_DIS__LINKED_TO` | 2,391 |  |
| EXP-BPO | INTERACTS_WITH | `EXP_BPO__INTERACTS_WITH` | 2,260 |  |
| DRG-DIS | OFF_LABEL_USE | `DRG_DIS__OFF_LABEL_USE` | 1,061 | yes |
| DRG-PHE | INDICATION | `DRG_PHE__INDICATION` | 1,027 | yes |
| DRG-GEN | INHIBITOR | `DRG_GEN__INHIBITOR` | 845 |  |
| DRG-GEN | CARRIER | `DRG_GEN__CARRIER` | 711 |  |
| DRG-PHE | ADVERSE_DRUG_REACTION | `DRG_PHE__ADVERSE_DRUG_REACTION` | 574 |  |
| DRG-GEN | POSITIVE_ALLOSTERIC_MODULATOR | `DRG_GEN__POSITIVE_ALLOSTERIC_MODULATOR` | 564 |  |
| DRG-GEN | AGONIST | `DRG_GEN__AGONIST` | 499 |  |
| DRG-GEN | ANTAGONIST | `DRG_GEN__ANTAGONIST` | 475 |  |
| DRG-GEN | BLOCKER | `DRG_GEN__BLOCKER` | 241 |  |
| DRG-PHE | OFF_LABEL_USE | `DRG_PHE__OFF_LABEL_USE` | 201 | yes |
| DRG-GEN | POSITIVE_MODULATOR | `DRG_GEN__POSITIVE_MODULATOR` | 108 |  |
| DRG-BPO | INDICATION | `DRG_BPO__INDICATION` | 62 | yes |
| EXP-MFN | INTERACTS_WITH | `EXP_MFN__INTERACTS_WITH` | 47 |  |
| DRG-GEN | PARTIAL_AGONIST | `DRG_GEN__PARTIAL_AGONIST` | 35 |  |
| DRG-GEN | MODULATOR | `DRG_GEN__MODULATOR` | 35 |  |
| DRG-GEN | STABILISER | `DRG_GEN__STABILISER` | 21 |  |
| DRG-GEN | NEGATIVE_ALLOSTERIC_MODULATOR | `DRG_GEN__NEGATIVE_ALLOSTERIC_MODULATOR` | 17 |  |
| DRG-GEN | ALLOSTERIC_ANTAGONIST | `DRG_GEN__ALLOSTERIC_ANTAGONIST` | 16 |  |
| EXP-CCO | INTERACTS_WITH | `EXP_CCO__INTERACTS_WITH` | 13 |  |
| DRG-GEN | OPENER | `DRG_GEN__OPENER` | 10 |  |
| DRG-GEN | ACTIVATOR | `DRG_GEN__ACTIVATOR` | 7 |  |
| DRG-GEN | RELEASING_AGENT | `DRG_GEN__RELEASING_AGENT` | 6 |  |
| DRG-GEN | INVERSE_AGONIST | `DRG_GEN__INVERSE_AGONIST` | 6 |  |
| DRG-GEN | BINDING_AGENT | `DRG_GEN__BINDING_AGENT` | 4 |  |
| DRG-GEN | NEGATIVE_MODULATOR | `DRG_GEN__NEGATIVE_MODULATOR` | 3 |  |
| DRG-GEN | SUBSTRATE | `DRG_GEN__SUBSTRATE` | 3 |  |
| DRG-GEN | DEGRADER | `DRG_GEN__DEGRADER` | 2 |  |
| **total** | | **57 types** | **21,813,816** | **7 pairs / 79,949** |

### C4 — Second emit attempt: import dir not writable (turn 28)

````
[A3] census self-consistent: 57 pairs / 27 labels / 36 relations / 21,813,816 edges / 190,531 nodes / leakage 79,949
[A3] graph_variant=full (from a1_decisions.json) | dataset_version=2.0 | emitting 'full'
[A3] composite TYPE table built: 57 distinct types from 27 labels x 36 relations (not their product)
[A3] nodes.csv: ~62 B/row x 190,531 rows = ~0.01 GB estimated; free 136.82 GB; required 0.04 GB (x3.0)
Traceback (most recent call last):
  File "/home/ec2-user/retracerx/scripts/a3_emit_csvs.py", line 534, in <module>
    main()
  File "/home/ec2-user/retracerx/scripts/a3_emit_csvs.py", line 485, in main
    node_stats = emit_nodes(Path(args.nodes), nodes_csv, exp["n_nodes"], out_dir,
                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/ec2-user/retracerx/scripts/a3_emit_csvs.py", line 270, in emit_nodes
    lf.sink_csv(out)
  File "/home/ec2-user/retracerx/.venv-data/lib/python3.12/site-packages/polars/lazyframe/frame.py", line 4113, in sink_csv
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
PermissionError: Permission denied (os error 13): neo4j/import/nodes.csv
````

### C5 — Third emit attempt: checksum helper signature (turn 30)

````
[A3] census self-consistent: 57 pairs / 27 labels / 36 relations / 21,813,816 edges / 190,531 nodes / leakage 79,949
[A3] graph_variant=full (from a1_decisions.json) | dataset_version=2.0 | emitting 'full'
[A3] composite TYPE table built: 57 distinct types from 27 labels x 36 relations (not their product)
[A3] nodes.csv: ~62 B/row x 190,531 rows = ~0.01 GB estimated; free 136.82 GB; required 0.04 GB (x3.0)
[A3] nodes.csv: 190,531 nodes, columns ['id:ID', ':LABEL', 'label', 'name', 'id_prefix', 'inchi_key', 'umls_cui', 'symbol'] -> neo4j/import/nodes.csv
[A3] edges_full.csv: ~99 B/row x 21,813,816 rows = ~2.16 GB estimated; free 136.80 GB; required 6.48 GB (x3.0)
[A3] edges_full.csv: 21,813,816 edges, 57 distinct composite types -> neo4j/import/edges_full.csv
Traceback (most recent call last):
  File "/home/ec2-user/retracerx/scripts/a3_emit_csvs.py", line 560, in <module>
    main()
  File "/home/ec2-user/retracerx/scripts/a3_emit_csvs.py", line 523, in main
    nodes_sha = sha256_file(nodes_csv)
                ^^^^^^^^^^^^^^^^^^^^^^
  File "/home/ec2-user/retracerx/scripts/a3_common.py", line 53, in sha256_file
    return _a2_sha256(str(path))
           ^^^^^^^^^^^^^^^^^^^^^
  File "/home/ec2-user/retracerx/scripts/a2_common.py", line 122, in sha256_file
    with path.open("rb") as fh:
         ^^^^^^^^^
AttributeError: 'str' object has no attribute 'open'
````

### C6 — Successful emit, full variant (turn 32)

````
[A3] census self-consistent: 57 pairs / 27 labels / 36 relations / 21,813,816 edges / 190,531 nodes / leakage 79,949
[A3] graph_variant=full (from a1_decisions.json) | dataset_version=2.0 | emitting 'full'
[A3] composite TYPE table built: 57 distinct types from 27 labels x 36 relations (not their product)
[A3] nodes.csv: ~62 B/row x 190,531 rows = ~0.01 GB estimated; free 134.22 GB; required 0.04 GB (x3.0)
[A3] nodes.csv: 190,531 nodes, columns ['id:ID', ':LABEL', 'label', 'name', 'id_prefix', 'inchi_key', 'umls_cui', 'symbol'] -> neo4j/import/nodes.csv
[A3] edges_full.csv: ~99 B/row x 21,813,816 rows = ~2.16 GB estimated; free 134.22 GB; required 6.48 GB (x3.0)
[A3] edges_full.csv: 21,813,816 edges, 57 distinct composite types -> neo4j/import/edges_full.csv
[A3] variant marker cypher: neo4j/import/a3_meta_full.cypher
[A3] manifest written: data/manifest/a3_manifest.json
[A3] done. Next: bash scripts/a3_import.sh --variant full
````

### C7 — CSV headers (turn 34)

````
head -1 neo4j/import/nodes.csv
id:ID,:LABEL,label,name,id_prefix,inchi_key,umls_cui,symbol

head -2 neo4j/import/edges_full.csv
:START_ID,:END_ID,:TYPE,label,relation,undirected:boolean,endpoint_key
UBERON_0000001,UBERON_0000463,ANA_ANA__PARENT,ANA-ANA,PARENT,false,UBERON_0000001␟UBERON_0000463
````

### C8 — Bytes of an `endpoint_key` (turn 36)

````
sed -n 2p neo4j/import/edges_full.csv | cut -d, -f7 | od -c | head -2
0000000   U   B   E   R   O   N   _   0   0   0   0   0   0   1 342 220
0000020 237   U   B   E   R   O   N   _   0   0   0   0   4   6   3  \n
````

### C9 — First import: importer tail, then the index syntax error (turn 38)

The user's note: "cant find the full output on terminal, a snippet toward the end:"

````
Relationship import COMPLETED in 41s 334ms
(3/4) Relationship linking 2026-07-23 13:46:00.263+0000
  Estimated required memory usage: 512.0MiB
[20 progress lines elided, 5% … 100%]
Relationship linking COMPLETED in 6s 485ms
(4/4) Post processing 2026-07-23 13:46:06.748+0000
  Estimated required memory usage: 510.0MiB
[20 progress lines elided, 5% … 100%]
Post processing COMPLETED in 2s 654ms
IMPORT DONE in 52s 429ms. 
Imported:
  190531 nodes
  21813816 relationships
  88009465 properties
Peak memory usage: 549.0MiB
[A3] starting DB...
[A3] waiting for bolt (Neo4j's binary protocol, port 7687)...
[A3] applying constraints/indexes...
Invalid input ']': expected ':' (line 1, column 54 (offset: 53))
"CREATE INDEX rel_relation     IF NOT EXISTS FOR ()-[r]-() ON (r.relation)"
                                                      ^
````

### C10 — Re-run of the import script: files "missing" (turn 40)

````
bash scripts/a3_import.sh --variant full
[A3] logging to /home/ec2-user/retracerx/logs/a3_import_full_20260723T135403Z.log
[A3][FATAL] missing /home/ec2-user/retracerx/neo4j/import/nodes.csv — run a3_emit_csvs.py first.
````

### C10b — Neo4j Browser message (turn 44)

Each command and its description, pasted on separate lines, are joined onto one line here.

````
Unknown command ":MATCH (d:DRG) WHERE NOT (d)-[]-() RETURN count(d);".
Available commands are:
:clear        remove all frames from the stream
:param        manage parameters
:history      open history sidebar
:use          switch database
:connect      connect to an instance
:disconnect   disconnect from an instance
:style        set the styling for the graph visualization
:sysinfo      display system information
:access-mode  set the access mode for queries to be executed in
:auto         execute a query in an auto-committing transaction (write access mode with implicit transactions)
:help         display information about built-in commands
:play         display a custom guide
````

### C11 — Isolation queries on the imported full graph (turn 46)

````
MATCH (d:DRG) WHERE NOT (d)-[]-() RETURN count(d);
0
MATCH (d:DRG) WHERE NOT EXISTS { MATCH (d)--(o) WHERE o <> d } RETURN count(d);
0
MATCH (n) WHERE NOT (n)-[]-() RETURN labels(n)[0] AS label, count(*) ORDER BY count(*) DESC;
"_Meta"    1
````

### C12 — LCC script, first attempt: file not discovered (turn 52)

````
[A3][FATAL] no LCC node table found in the pinned file inventory
           parquet files present: ['edges.parquet', 'edges/anatomy_anatomy.parquet', 'edges/anatomy_gene.parquet', 'edges/biological_process_biological_process.parquet', 'edges/biological_process_gene.parquet', 'edges/cellular_component_cellular_component.parquet', 'edges/cellular_component_gene.parquet', 'edges/disease_disease.parquet', 'edges/disease_gene.parquet', 'edges/disease_phenotype.parquet', 'edges/drug_biological_process.parquet', 'edges/drug_disease.parquet', 'edges/drug_drug.parquet', 'edges/drug_gene.parquet', 'edges/drug_phenotype.parquet', 'edges/exposure_biological_process.parquet', 'edges/exposure_cellular_component.parquet', 'edges/exposure_disease.parquet', 'edges/exposure_exposure.parquet', 'edges/exposure_gene.parquet', 'edges/exposure_molecular_function.parquet', 'edges/gene_gene.parquet', 'edges/molecular_function_gene.parquet', 'edges/molecular_function_molecular_function.parquet', 'edges/pathway_gene.parquet', 'edges/pathway_pathway.parquet', 'edges/phenotype_gene.parquet', 'edges/phenotype_phenotype.parquet', 'largest_connected_component_edges.parquet', 'largest_connected_component_nodes.parquet', 'nodes.parquet', 'nodes/anatomy.parquet', 'nodes/biological_process.parquet', 'nodes/cellular_component.parquet', 'nodes/disease.parquet', 'nodes/drug.parquet', 'nodes/exposure.parquet', 'nodes/gene.parquet', 'nodes/molecular_function.parquet', 'nodes/pathway.parquet', 'nodes/phenotype.parquet']
           Pass --lcc-nodes <path> if it is named differently, or --compute-lcc to derive components locally (recorded as a different method).
````

### C13 — LCC script, successful run with `--lcc-nodes` (turn 54)

````
[A3] LCC node table (explicit): data/okg_cache/doi_10_7910_DVN_IYNGEV/2.0/largest_connected_component_nodes.parquet
[A3] excluded nodes: 1,167 (method=upstream_lcc_table)
[A3] excluded nodes carry 1,086 edges, all internal — this is why a degree filter selects nothing
[A3] per-label: {'DRG': 982, 'PHE': 164, 'DIS': 15, 'EXP': 6}
[A3] components: 430; size histogram (size: count) {'2': 364, '3': 55, '4': 3, '5': 6, '6': 1, '226': 1}
[A3] degree range: 1–63
[A3] no previous pin — this run establishes it
[A3] manifest written: data/manifest/a3_lcc_excluded.json
[A3] done. A4 whitelist and A7 exclusion #3 anti-join a3_lcc_excluded.parquet on `id`.
````

### C14 — Composition of the 226-node component (turn 56; snippet D3)

````
shape: (2, 2)
┌───────┬─────┐
│ label ┆ len │
│ ---   ┆ --- │
│ str   ┆ u32 │
╞═══════╪═════╡
│ PHE   ┆ 164 │
│ DRG   ┆ 62  │
└───────┴─────┘
shape: (15, 6)
┌─────────────────┬───────┬────────┬─────────────────┬────────────────┬─────────────────────┐
│ id              ┆ label ┆ degree ┆ component_id    ┆ component_size ┆ name                │
│ ---             ┆ ---   ┆ ---    ┆ ---             ┆ ---            ┆ ---                 │
│ str             ┆ str   ┆ u32    ┆ str             ┆ u32            ┆ str                 │
╞═════════════════╪═══════╪════════╪═════════════════╪════════════════╪═════════════════════╡
│ RXNORM:342369   ┆ DRG   ┆ 63     ┆ meddra:10043458 ┆ 226            ┆ lenalidomide        │
│ RXNORM:5487     ┆ DRG   ┆ 36     ┆ meddra:10043458 ┆ 226            ┆ hydrochlorothiazide │
│ meddra:10037844 ┆ PHE   ┆ 30     ┆ meddra:10043458 ┆ 226            ┆ Rash                │
│ RXNORM:358258   ┆ DRG   ┆ 29     ┆ meddra:10043458 ┆ 226            ┆ bortezomib          │
│ meddra:10019211 ┆ PHE   ┆ 29     ┆ meddra:10043458 ┆ 226            ┆ Headache            │
│ …               ┆ …     ┆ …      ┆ …               ┆ …              ┆ …                   │
│ RXNORM:623400   ┆ DRG   ┆ 20     ┆ meddra:10043458 ┆ 226            ┆ lacosamide          │
│ RXNORM:6375     ┆ DRG   ┆ 20     ┆ meddra:10043458 ┆ 226            ┆ levodopa            │
│ RXNORM:73494    ┆ DRG   ┆ 20     ┆ meddra:10043458 ┆ 226            ┆ telmisartan         │
│ RXNORM:4337     ┆ DRG   ┆ 19     ┆ meddra:10043458 ┆ 226            ┆ fentanyl            │
│ RXNORM:596724   ┆ DRG   ┆ 19     ┆ meddra:10043458 ┆ 226            ┆ anagrelide          │
└─────────────────┴───────┴────────┴─────────────────┴────────────────┴─────────────────────┘
````

`component_id` is an arbitrary representative picked by the union-find, not a meaningful root
(assistant, turn 57).

### C15 — Island checks (turn 58; snippet D4)

````
island prefixes: [('MEDDRA', 164), ('RXNORM', 62)]
RXNORM DRG in whole graph: 62
meddra PHE in whole graph: 164
island drugs with an InChIKey: 0
of those, duplicating an LCC drug: 0
shape: (0, 4)
┌──────┬─────┬────────┬──────────┐
│ name ┆ id  ┆ id_lcc ┆ name_lcc │
│ ---  ┆ --- ┆ ---    ┆ ---      │
│ str  ┆ str ┆ str    ┆ str      │
╞══════╪═════╪════════╪══════════╡
└──────┴─────┴────────┴──────────┘
island edges by label/relation:
shape: (1, 3)
┌─────────┬───────────────────────┬─────┐
│ label   ┆ relation              ┆ len │
│ ---     ┆ ---                   ┆ --- │
│ str     ┆ str                   ┆ u32 │
╞═════════╪═══════════════════════╪═════╡
│ DRG-PHE ┆ ADVERSE_DRUG_REACTION ┆ 574 │
└─────────┴───────────────────────┴─────┘
````

### C16 — Island drugs matched to LCC drugs by name (turn 60; snippet D5)

````
island drugs also present in the LCC by name: 64 / 62
shape: (10, 3)
┌───────────────┬───────────────┬───────────────┐
│ name          ┆ id            ┆ id_main       │
│ ---           ┆ ---           ┆ ---           │
│ str           ┆ str           ┆ str           │
╞═══════════════╪═══════════════╪═══════════════╡
│ levodopa      ┆ RXNORM:6375   ┆ CHEMBL1009    │
│ telmisartan   ┆ RXNORM:73494  ┆ CHEMBL1017    │
│ bupivacaine   ┆ RXNORM:1815   ┆ CHEMBL1098    │
│ ambrisentan   ┆ RXNORM:358274 ┆ CHEMBL1111    │
│ aripiprazole  ┆ RXNORM:89013  ┆ CHEMBL1112    │
│ norethindrone ┆ RXNORM:7514   ┆ CHEMBL1162    │
│ febuxostat    ┆ RXNORM:73689  ┆ CHEMBL1164729 │
│ desloratadine ┆ RXNORM:275635 ┆ CHEMBL1172    │
│ carbidopa     ┆ RXNORM:2019   ┆ CHEMBL1200748 │
│ cinacalcet    ┆ RXNORM:407990 ┆ CHEMBL1201284 │
└───────────────┴───────────────┴───────────────┘
````

### C17 — Coverage of the name match (turn 62; snippet D6)

````
island drugs: 62 | matched (distinct): 62 | unmatched: 0
island drugs matching >1 LCC node:
shape: (2, 3)
┌──────────────┬──────────────────┬─────┐
│ id           ┆ name             ┆ len │
│ ---          ┆ ---              ┆ --- │
│ str          ┆ str              ┆ u32 │
╞══════════════╪══════════════════╪═════╡
│ RXNORM:22299 ┆ daptomycin       ┆ 2   │
│ RXNORM:5514  ┆ hydroxocobalamin ┆ 2   │
└──────────────┴──────────────────┴─────┘
LCC DRG names that are themselves duplicated: 831
````

### C18 — Duplicate-name groups by InChIKey agreement (turn 64; snippet D7)

````
groups: 830 | nodes involved: 1665 | of 15784 LCC drugs
shape: (4, 2)
┌─────────────────────────────────┬─────┐
│ b                               ┆ len │
│ ---                             ┆ --- │
│ str                             ┆ u32 │
╞═════════════════════════════════╪═════╡
│ no key at all                   ┆ 539 │
│ DIFFERENT keys -> salt/stereo … ┆ 127 │
│ one key + null(s)               ┆ 95  │
│ SAME key -> true duplicate      ┆ 69  │
└─────────────────────────────────┴─────┘
````

### C19 — Null names by label; DrugBank duplication (turn 66; snippets D8a, D8b)

````
shape: (4, 2)
┌───────┬──────┐
│ label ┆ len  │
│ ---   ┆ ---  │
│ str   ┆ u32  │
╞═══════╪══════╡
│ DRG   ┆ 2699 │
│ GEN   ┆ 1549 │
│ DIS   ┆ 4    │
│ PWY   ┆ 2    │
└───────┴──────┘
<stdin>:10: DeprecationWarning: In Polars 2.0, the default behavior for `empty_as_null` will change to `False`. To keep the current behavior, explicitly set `empty_as_null=True`.
DrugBank IDs mapping to >1 LCC DRG node: 0
shape: (0, 3)
┌─────┬──────┬──────┐
│ id  ┆ name ┆ dbid │
│ --- ┆ ---  ┆ ---  │
│ str ┆ str  ┆ str  │
╞═════╪══════╪══════╡
└─────┴──────┴──────┘
````

### C20 — The null-name drugs (turn 68; snippet D9)

````
null-name DRG: 2699
shape: (1, 2)
┌───────────┬──────┐
│ id_prefix ┆ len  │
│ ---       ┆ ---  │
│ str       ┆ u32  │
╞═══════════╪══════╡
│ null      ┆ 2699 │
└───────────┴──────┘
with inchi_key: 0
shape: (5, 2)
┌───────────────┬───────────┐
│ id            ┆ inchi_key │
│ ---           ┆ ---       │
│ str           ┆ str       │
╞═══════════════╪═══════════╡
│ CHEMBL104270  ┆ null      │
│ CHEMBL105608  ┆ null      │
│ CHEMBL107217  ┆ null      │
│ CHEMBL1076241 ┆ null      │
│ CHEMBL1077120 ┆ null      │
└───────────────┴───────────┘
````

### C21 — `id_prefix` null counts (turn 70; snippet D10)

````
shape: (2, 3)
┌───────┬─────────────┬───────┐
│ label ┆ prefix_null ┆ len   │
│ ---   ┆ ---         ┆ ---   │
│ str   ┆ bool        ┆ u32   │
╞═══════╪═════════════╪═══════╡
│ GEN   ┆ true        ┆ 61108 │
│ DRG   ┆ true        ┆ 15477 │
└───────┴─────────────┴───────┘
DRG total: 16766
DRG with null prefix: 15477
````

### C22 — After stopping Neo4j (turn 74)

````
docker stop -t 120 retracerx-neo4j
channel 5: open failed: connect failed: Connection refused
channel 5: open failed: connect failed: Connection refused
channel 5: open failed: connect failed: Connection refused
channel 5: open failed: connect failed: Connection refused
channel 5: open failed: connect failed: Connection refused
channel 6: open failed: connect failed: Connection refused
channel 5: open failed: connect failed: Connection refused
channel 6: open failed: connect failed: Connection refused
````

---

## Appendix D — One-off diagnostic commands written in the chat

These produced the findings in sections 6.5–6.8 of the record (Part 1). They are not part of the
pipeline and nothing downstream reads their output. Copied from the transcript; all ran on the box
and their outputs are in Appendix C.

### D1 — Header and separator checks (turns 33, 35) → C7, C8

````bash
head -1 neo4j/import/nodes.csv
head -2 neo4j/import/edges_full.csv
sed -n 2p neo4j/import/edges_full.csv | cut -d, -f7 | od -c | head -2
````

### D2 — Is any node isolated? (turns 43, 45) → C11

````bash
docker exec retracerx-neo4j cypher-shell -u neo4j -p retracerx \
  "MATCH (d:DRG) WHERE NOT (d)-[]-() RETURN count(d) AS isolated_drg;"

docker exec retracerx-neo4j cypher-shell -u neo4j -p retracerx \
  "MATCH (d:DRG) WHERE NOT EXISTS { MATCH (d)--(o) WHERE o <> d } RETURN count(d) AS isolated_ignoring_selfloops;"

docker exec retracerx-neo4j cypher-shell -u neo4j -p retracerx \
  "MATCH (n) WHERE NOT (n)-[]-() RETURN labels(n)[0] AS label, count(*) AS n ORDER BY n DESC;"
````

### D3 — What is the 226-node component? (turn 55) → C14

````bash
python3 - <<'PY'
import polars as pl
ex = pl.read_parquet("data/manifest/a3_lcc_excluded.parquet")
big = ex.filter(pl.col("component_size") == 226)
print(big.group_by("label").len().sort("len", descending=True))
nm = pl.read_parquet("data/canon/canon_nodes.parquet").select(["id","name"])
print(big.join(nm, on="id", how="left").sort("degree", descending=True).head(15))
PY
````

### D4 — Island namespace, InChIKey duplication, relations (turn 57) → C15

````bash
python3 - <<'PY'
import polars as pl
ex  = pl.read_parquet("data/manifest/a3_lcc_excluded.parquet")
nd  = pl.read_parquet("data/canon/canon_nodes.parquet")
isl = ex.filter(pl.col("component_size")==226).join(nd, on="id", how="left")

# 1. Is the island exactly the RxNorm/MedDRA population?
print("island prefixes:", isl.group_by("id_prefix").len().sort("len", descending=True).rows())
print("RXNORM DRG in whole graph:",
      nd.filter((pl.col("label")=="DRG") & pl.col("id").str.starts_with("RXNORM")).height)
print("meddra PHE in whole graph:",
      nd.filter((pl.col("label")=="PHE") & pl.col("id").str.starts_with("meddra")).height)

# 2. Do the island drugs duplicate LCC drugs by InChIKey?  <- the E14 / A6 rule
lcc_keys = (nd.filter((pl.col("label")=="DRG") & pl.col("inchi_key").is_not_null())
              .join(ex.select("id"), on="id", how="anti").select(["id","inchi_key","name"]))
dup = (isl.filter(pl.col("inchi_key").is_not_null())
          .join(lcc_keys, on="inchi_key", how="inner", suffix="_lcc"))
print(f"\nisland drugs with an InChIKey: {isl.filter(pl.col('inchi_key').is_not_null()).height}")
print(f"of those, duplicating an LCC drug: {dup.height}")
print(dup.select(["name","id","id_lcc","name_lcc"]).head(10))

# 3. What relations hold the island together?
e = pl.scan_parquet("data/canon/canon_edges/*.parquet")
ids = isl["id"].to_list()
print("\nisland edges by label/relation:")
print(e.filter(pl.col("from").is_in(ids) | pl.col("to").is_in(ids))
       .group_by(["label","relation"]).len().sort("len", descending=True).collect())
PY
````

### D5 — Do the island drugs exist in the LCC by name? (turn 59) → C16

````bash
python3 - <<'PY'
import polars as pl
ex = pl.read_parquet("data/manifest/a3_lcc_excluded.parquet")
nd = pl.read_parquet("data/canon/canon_nodes.parquet")
isl = ex.filter(pl.col("component_size")==226).join(nd, on="id", how="left") \
        .filter(pl.col("label")=="DRG").select(["id","name"])
main = nd.filter((pl.col("label")=="DRG")).join(ex.select("id"), on="id", how="anti") \
         .select(["id","name"]).with_columns(pl.col("name").str.to_lowercase().alias("k"))
hit = isl.with_columns(pl.col("name").str.to_lowercase().alias("k")) \
         .join(main, on="k", how="inner", suffix="_main")
print(f"island drugs also present in the LCC by name: {hit.height} / 62")
print(hit.select(["name","id","id_main"]).head(10))
PY
````

### D6 — Is that match complete, and 1:1? (turn 61) → C17

````bash
python3 - <<'PY'
import polars as pl
ex = pl.read_parquet("data/manifest/a3_lcc_excluded.parquet")
nd = pl.read_parquet("data/canon/canon_nodes.parquet")
isl = (ex.filter(pl.col("component_size")==226).join(nd, on="id", how="left")
         .filter(pl.col("label")=="DRG")
         .with_columns(pl.col("name").str.to_lowercase().alias("k")))
main = (nd.filter(pl.col("label")=="DRG").join(ex.select("id"), on="id", how="anti")
          .with_columns(pl.col("name").str.to_lowercase().alias("k")))
hit = isl.join(main, on="k", how="inner", suffix="_main")
print("island drugs:", isl.height,
      "| matched (distinct):", hit["id"].n_unique(),
      "| unmatched:", isl.height - hit["id"].n_unique())
print("\nisland drugs matching >1 LCC node:")
print(hit.group_by("id","name").len().filter(pl.col("len")>1))
print("\nLCC DRG names that are themselves duplicated:",
      main.group_by("k").len().filter(pl.col("len")>1).height)
PY
````

### D7 — Bucket duplicate-name groups by InChIKey agreement (turn 63) → C18

````bash
python3 - <<'PY'
import polars as pl
ex = pl.read_parquet("data/manifest/a3_lcc_excluded.parquet")
nd = pl.read_parquet("data/canon/canon_nodes.parquet")
main = (nd.filter(pl.col("label")=="DRG").join(ex.select("id"), on="id", how="anti")
          .with_columns(pl.col("name").str.to_lowercase().alias("k")))
g = main.filter(pl.col("k").is_in(
        main.group_by("k").len().filter(pl.col("len")>1)["k"].to_list()))
print("groups:", g["k"].n_unique(), "| nodes involved:", g.height,
      "| of", main.height, "LCC drugs")
agg = g.group_by("k").agg(
        n=pl.len(),
        keys=pl.col("inchi_key").drop_nulls().n_unique(),
        nulls=pl.col("inchi_key").is_null().sum())
def bucket(r):
    n,k,z = r["n"], r["keys"], r["nulls"]
    if k==0: return "no key at all"
    if k==1 and z==0: return "SAME key -> true duplicate"
    if k==1: return "one key + null(s)"
    return "DIFFERENT keys -> salt/stereo variants"
print(agg.with_columns(pl.struct(["n","keys","nulls"]).map_elements(bucket, return_dtype=pl.String).alias("b"))
        .group_by("b").len().sort("len", descending=True))
PY
````

### D8a — Null names by label (turn 65) → C19, first table

````bash
python3 -c "
import polars as pl
nd = pl.read_parquet('data/canon/canon_nodes.parquet')
print(nd.filter(pl.col('name').is_null()).group_by('label').len().sort('len', descending=True))
"
````

### D8b — DrugBank IDs shared by more than one LCC drug node (turn 65) → C19, second part

````bash
python3 - <<'PY'
import polars as pl, json
ex = pl.read_parquet("data/manifest/a3_lcc_excluded.parquet")
nd = pl.read_parquet("data/canon/canon_nodes.parquet")
m  = nd.filter(pl.col("label")=="DRG").join(ex.select("id"), on="id", how="anti")
# source_ids is an unlabeled list; DrugBank is identified by shape (E15)
db = (m.with_columns(
        pl.col("properties_json").str.json_path_match("$.source_ids").alias("s"))
       .filter(pl.col("s").is_not_null())
       .with_columns(pl.col("s").str.extract_all(r"DB\d{5}").alias("dbid"))
       .explode("dbid").drop_nulls("dbid").select(["id","name","dbid"]))
g = db.group_by("dbid").len().filter(pl.col("len")>1)
print(f"DrugBank IDs mapping to >1 LCC DRG node: {g.height}")
print(db.filter(pl.col("dbid").is_in(g["dbid"].to_list())).sort("dbid").head(12))
PY
````

### D9 — What do the null-name drugs carry? (turn 67) → C20

````bash
python3 -c "
import polars as pl
nd = pl.read_parquet('data/canon/canon_nodes.parquet')
d = nd.filter((pl.col('label')=='DRG') & pl.col('name').is_null())
print('null-name DRG:', d.height)
print(d.group_by('id_prefix').len().sort('len', descending=True))
print('with inchi_key:', d.filter(pl.col('inchi_key').is_not_null()).height)
print(d.select(['id','inchi_key']).head(5))
"
````

### D10 — How widely is `id_prefix` null? (turn 69) → C21

````bash
python3 -c "
import polars as pl
nd = pl.read_parquet('data/canon/canon_nodes.parquet')
print(nd.group_by(['label', pl.col('id_prefix').is_null().alias('prefix_null')]).len()
        .filter(pl.col('prefix_null')).sort('len', descending=True))
print('DRG total:', nd.filter(pl.col('label')=='DRG').height)
print('DRG with null prefix:', nd.filter((pl.col('label')=='DRG') & pl.col('id_prefix').is_null()).height)
"
````

### D11 — Resume after the constraints step fails, without re-importing (turn 39)

Safe because every statement in `a3_constraints.cypher` is `IF NOT EXISTS`. The alternative is to
re-run `bash scripts/a3_import.sh --variant full`, which is idempotent and costs about a minute.

````bash
cd ~/retracerx
cp scripts/a3_constraints.cypher neo4j/import/a3_constraints.cypher

docker exec retracerx-neo4j cypher-shell -u neo4j -p retracerx \
  -f /var/lib/neo4j/import/a3_constraints.cypher

docker exec retracerx-neo4j cypher-shell -u neo4j -p retracerx "CALL db.awaitIndexes(300);"

docker exec retracerx-neo4j cypher-shell -u neo4j -p retracerx \
  -f /var/lib/neo4j/import/a3_meta_full.cypher

python scripts/a3_verify.py --variant full
````

### D12 — Container housekeeping (turns 19, 25, 41)

````bash
# Is anything loaded yet?
docker exec retracerx-neo4j cypher-shell -u neo4j -p retracerx "MATCH (n) RETURN count(n) AS nodes;"

# Add a restart policy to the existing container (no recreate needed)
docker update --restart unless-stopped retracerx-neo4j
docker inspect -f '{{.HostConfig.RestartPolicy.Name}}' retracerx-neo4j   # -> unless-stopped

# Are the emitted files present but owned by the container's user?
ls -ld neo4j/import neo4j/data
sudo ls -la neo4j/import/
````
