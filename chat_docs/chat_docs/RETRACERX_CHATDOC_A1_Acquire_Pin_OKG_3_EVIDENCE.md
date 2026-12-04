# ReTraceRx — Conversation record: A1 (acquire and pin OptimusKG) — Part 3 of 3: evidence

Word-for-word material for the A1 conversation record
(`RETRACERX_CHATDOC_A1_Acquire_Pin_OKG_1_RECORD.md` and
`RETRACERX_CHATDOC_A1_Acquire_Pin_OKG_2_DECISIONS_RERUN.md`). Nothing here is new analysis, and
everything is reproduced as the chat left it.

| appendix | contents |
|---|---|
| **A** | `a1_decisions.json` — the hand-written decisions file, final version and draft |
| **C** | Terminal output the user pasted during the run (re-run checkpoints) |
| **D** | One-off commands written in the chat |
| **E** | Texts that exist only as chat messages |

(There is no Appendix B.) The six scripts and the environment file the chat wrote are **not**
reprinted: the repository is their source. They are listed, with their edit history, in §5.1 of
Part 1. The three documents are mapped in §5.2 of Part 1.

---

## Appendix A — `data/manifest/a1_decisions.json` (the hand-written decisions file)

Static: typed in by the user from the chat and committed; no script writes it. Reprinted exactly as
the chat left it. The reply around it (turn 35) reasons that the 982 drugs have no edges, which a
later step contradicted (Part 2, §12.3 R1); the file's own text does not say so.

### A1 — Final version (turn 35)

```json
{
  "step": "A1",
  "doi": "doi:10.7910/DVN/IYNGEV",
  "dataset_version": "2.0",
  "graph_variant": "full",
  "source_tables": ["nodes.parquet", "edges.parquet"],
  "rationale": "LCC drops 1167 nodes (0.61%) and 1086 edges (0.005%). Composition is not benign: 982 DRG (5.86% of all drugs), 164 PHE (all 164 meddra-prefixed), 15 DIS, 6 EXP. No ontology-backed types are dropped. Using LCC would silently remove ~6% of the candidate drug space before A4. Full costs 0.1MB and forces those nodes to be excluded explicitly, with counts, at A6/A7 rather than vanishing upstream.",
  "lcc_delta": {
    "nodes_dropped": 1167, "edges_dropped": 1086,
    "pct_nodes": 0.612, "pct_edges": 0.005,
    "by_label": {"DRG": 982, "PHE": 164, "DIS": 15, "EXP": 6}
  },
  "decided_on": "2026-07-15",
  "note": "Frozen. Do not revisit; a moving graph variant makes all downstream numbers incomparable."
}
```

The chat gave it inside a shell here-document (`cat > data/manifest/a1_decisions.json <<'EOF' … EOF`,
run from `~/retracerx`). Whether the file on disk matches this text exactly is not shown in the
transcript.

### A2 — Draft (turn 31), superseded by A1

Written before the per-label breakdown existed, with the instruction "Fill `graph_variant` from what
`lcc_delta` actually says."

```json
{
  "step": "A1",
  "graph_variant": "full",
  "rationale": "LCC drops <0.1% of the graph but can silently remove gold drugs/diseases from the evaluable set. Full costs nothing. Decided once; do not revisit.",
  "source_tables": ["nodes.parquet", "edges.parquet"],
  "dataset_version": "2.0",
  "doi": "doi:10.7910/DVN/IYNGEV",
  "decided_on": "2026-07-15"
}
```

---

## Appendix C — Terminal output as the user pasted it

Copied from the transcript. One elision, marked, in C6. Two outputs the user supplied are not in the
stored chat and so are absent here: the output of `a1_audit_disputes.py` (turn 24) and the full
census printout (turn 26).

### C1 — `python scripts/a1_pin_okg.py --list` (turn 6)

```
DOI    : doi:10.7910/DVN/IYNGEV
Server : https://dataverse.harvard.edu
Cache  : /home/ec2-user/retracerx/data/okg_cache
Version: 2.0  (state=RELEASED, released=2026-05-06T21:18:30Z)
41 files in release 2.0:
    169.3MB  edges.parquet
     72.0KB  edges/anatomy_anatomy.parquet
     40.6MB  edges/anatomy_gene.parquet
    233.1KB  edges/biological_process_biological_process.parquet
      1.9MB  edges/biological_process_gene.parquet
     20.1KB  edges/cellular_component_cellular_component.parquet
      1.6MB  edges/cellular_component_gene.parquet
    159.1KB  edges/disease_disease.parquet
     69.4MB  edges/disease_gene.parquet
      1.3MB  edges/disease_phenotype.parquet
      5.3KB  edges/drug_biological_process.parquet
      1.2MB  edges/drug_disease.parquet
     13.8MB  edges/drug_drug.parquet
    184.7KB  edges/drug_gene.parquet
    163.1KB  edges/drug_phenotype.parquet
    205.9KB  edges/exposure_biological_process.parquet
     20.2KB  edges/exposure_cellular_component.parquet
    206.0KB  edges/exposure_disease.parquet
    563.5KB  edges/exposure_exposure.parquet
    163.4KB  edges/exposure_gene.parquet
     24.9KB  edges/exposure_molecular_function.parquet
      1.7MB  edges/gene_gene.parquet
      1.3MB  edges/molecular_function_gene.parquet
     45.0KB  edges/molecular_function_molecular_function.parquet
    131.1KB  edges/pathway_gene.parquet
     18.6KB  edges/pathway_pathway.parquet
      4.6MB  edges/phenotype_gene.parquet
    114.6KB  edges/phenotype_phenotype.parquet
    169.2MB  largest_connected_component_edges.parquet
    156.3MB  largest_connected_component_nodes.parquet
    156.3MB  nodes.parquet
      1.0MB  nodes/anatomy.parquet
      1.5MB  nodes/biological_process.parquet
    336.9KB  nodes/cellular_component.parquet
      4.3MB  nodes/disease.parquet
     36.2MB  nodes/drug.parquet
     21.2KB  nodes/exposure.parquet
     41.3MB  nodes/gene.parquet
    720.0KB  nodes/molecular_function.parquet
     49.4KB  nodes/pathway.parquet
      1.0MB  nodes/phenotype.parquet
  ---------
    877.3MB  TOTAL
```

### C2 — First pin run, default file set, first version of the script (turn 8)

The error line is printed first because of output buffering (Part 2, §8.4); the failure is at
`nodes/gene.parquet`.

```
python scripts/a1_pin_okg.py 2>&1 | tee logs/a1_pin.log
   !! MD5 mismatch — corrupt/truncated download
DOI    : doi:10.7910/DVN/IYNGEV
Server : https://dataverse.harvard.edu
Cache  : /home/ec2-user/retracerx/data/okg_cache
Version: 2.0  (state=RELEASED, released=2026-05-06T21:18:30Z)
Download set: 9 files, 478.3MB (129.2GB free on this volume)
-> largest_connected_component_nodes.parquet  (156.3MB)
   md5 ok (8bd09df2721d…)
   sha256 5eb164fba6e8…
-> largest_connected_component_edges.parquet  (169.2MB)
   md5 ok (4fcbdd69e4cc…)
   sha256 62e0a4cec032…
-> nodes/drug.parquet  (36.2MB)
   md5 ok (a04006837f84…)
   sha256 6b735706a094…
-> nodes/disease.parquet  (4.3MB)
   md5 ok (aca02e0ded15…)
   sha256 46b41e6553e7…
-> nodes/gene.parquet  (41.3MB)
```

### C3 — Diagnostic on `nodes/gene.parquet` (turn 10; command in D2)

```
{
  "description": "",
  "label": "gene.parquet",
  "restricted": false,
  "directoryLabel": "nodes",
  "version": 1,
  "datasetVersionId": 730083,
  "categories": [
    "DATA"
  ],
  "dataFile": {
    "id": 13835027,
    "persistentId": "",
    "filename": "gene.parquet",
    "contentType": "application/octet-stream",
    "friendlyType": "Unknown",
    "filesize": 43273429,
    "description": "",
    "categories": [
      "DATA"
    ],
    "storageIdentifier": "s3://dvn-cloud-iqss:19dfb50dcca-5055afc66e1a",
    "rootDataFileId": 13668877,
    "previousDataFileId": 13668877,
    "md5": "e19d8d3832f0983be0319802a51d91a5",
    "checksum": {
      "type": "MD5",
      "value": "e19d8d3832f0983be0319802a51d91a5"
    },
    "tabularData": false,
    "creationDate": "2026-05-05",
    "publicationDate": "2026-05-06",
    "directoryLabel": "nodes",
    "lastUpdateTime": "2026-05-06T21:18:30Z",
    "fileAccessRequest": true
  }
}
pass1 bdd6b20ced62280c90d47c35a7256ee1  43273429
pass2 bdd6b20ced62280c90d47c35a7256ee1  43273429
cols: ['id', 'label', 'properties']
rows: 61306
```

### C4 — Predecessor hash and replacement table (turn 12; command in D3)

The `status` column and the closing count are as the command printed them. The chat corrected them
at turn 13: a root of `-1` means *no* predecessor, so `edges/drug_biological_process.parquet` is the
one original file and 40 of 41 were replaced.

```
predecessor 13668877 md5 : bdd6b20ced62280c90d47c35a7256ee1
metadata md5 for 13835027: e19d8d3832f0983be0319802a51d91a5
what you actually have   : bdd6b20ced62280c90d47c35a7256ee1
file                                                        id      root  status
edges.parquet                                         13835018  13668888  REPLACED
largest_connected_component_edges.parquet             13835038  13668880  REPLACED
largest_connected_component_nodes.parquet             13835036  13668904  REPLACED
nodes.parquet                                         13835035  13668891  REPLACED
edges/anatomy_anatomy.parquet                         13835050  13668894  REPLACED
edges/anatomy_gene.parquet                            13835039  13668909  REPLACED
edges/biological_process_biological_process.parquet   13835032  13668876  REPLACED
edges/biological_process_gene.parquet                 13835028  13668886  REPLACED
edges/cellular_component_cellular_component.parquet   13835031  13668883  REPLACED
edges/cellular_component_gene.parquet                 13835054  13668903  REPLACED
edges/disease_disease.parquet                         13835026  13668906  REPLACED
edges/disease_gene.parquet                            13835023  13668874  REPLACED
edges/disease_phenotype.parquet                       13835034  13668889  REPLACED
edges/drug_biological_process.parquet                 13835012        -1  REPLACED
edges/drug_disease.parquet                            13835022  13668887  REPLACED
edges/drug_drug.parquet                               13835047  13668899  REPLACED
edges/drug_gene.parquet                               13835033  13668890  REPLACED
edges/drug_phenotype.parquet                          13835024  13668881  REPLACED
edges/exposure_biological_process.parquet             13835030  13668879  REPLACED
edges/exposure_cellular_component.parquet             13835040  13668885  REPLACED
edges/exposure_disease.parquet                        13835019  13668875  REPLACED
edges/exposure_exposure.parquet                       13835016  13668898  REPLACED
edges/exposure_gene.parquet                           13835055  13668910  REPLACED
edges/exposure_molecular_function.parquet             13835020  13668882  REPLACED
edges/gene_gene.parquet                               13835052  13668896  REPLACED
edges/molecular_function_gene.parquet                 13835046  13668905  REPLACED
edges/molecular_function_molecular_function.parquet   13835043  13668878  REPLACED
edges/pathway_gene.parquet                            13835042  13668902  REPLACED
edges/pathway_pathway.parquet                         13835044  13668884  REPLACED
edges/phenotype_gene.parquet                          13835017  13668907  REPLACED
edges/phenotype_phenotype.parquet                     13835053  13668912  REPLACED
nodes/anatomy.parquet                                 13835037  13668913  REPLACED
nodes/biological_process.parquet                      13835025  13668897  REPLACED
nodes/cellular_component.parquet                      13835051  13668908  REPLACED
nodes/disease.parquet                                 13835021  13668895  REPLACED
nodes/drug.parquet                                    13835029  13668901  REPLACED
nodes/exposure.parquet                                13835048  13668893  REPLACED
nodes/gene.parquet                                    13835027  13668877  REPLACED
nodes/molecular_function.parquet                      13835049  13668892  REPLACED
nodes/pathway.parquet                                 13835041  13668900  REPLACED
nodes/phenotype.parquet                               13835045  13668911  REPLACED
41 of 41 files replaced since 1.0
```

The `id` column is each file's release-2.0 datafile ID; `root` is its release-1.0 predecessor.

### C5 — Three tests (turn 14; command in D4)

```
disease 2.0 (13835021): aca02e0ded15b965ae57fde94bf6369c
disease 1.0 (13668895): 84a32e2ca23e06fadbced25481f1837f
GEN in LCC nodes (md5-verified): 61,306
GEN in nodes/gene.parquet      : 61,306   (== published 1.0 figure)
versions/1.0 -> HTTP 200
  1.0 nodes/gene.parquet: id=13668877 md5=bdd6b20ced62280c90d47c35a7256ee1 storage=s3://dvn-cloud-iqss:19d89876b3c-ea965dc87b28
  1.0 edges/drug_disease.parquet: id=13668887 md5=69e0f7c8edbdabb54c6bb1964f5d612e storage=s3://dvn-cloud-iqss:19d8986bf9f-71385e976016
```

### C6 — `a1_diag_gene.py` (turn 16)

```
[... the seven lines of C5, pasted again ...]
(.venv-data) [ec2-user@ip-172-31-58-177 retracerx]$ cd ~/retracerx && source scripts/okg_env.sh
python scripts/a1_diag_gene.py 2>&1 | tee logs/a1_diag_gene.log
1.0 largest_connected_component_nodes.parquet: id=13668904
2.0 largest_connected_component_nodes.parquet: id=13835036
[1.0]
   downloading id=13668904 (163.9 MB)…
   md5 OK: 68f02e6152a966b8ab7c1c74d48b2c41
[2.0]
   md5 OK: 8bd09df2721d121334f484c43598a19c
GEN rows: 1.0=61,306  2.0=61,306
GEN id sets identical      : True
GEN properties identical   : True
====================================================================
VERDICT: GEN nodes are byte-for-byte unchanged from 1.0 to 2.0.
  nodes/gene.parquet matching its predecessor is CORRECT.
  The 2.0 metadata MD5 (e19d8d38…) is the error.
  -> python scripts/a1_pin_okg.py --all --allow-checksum-dispute
====================================================================
```

### C7 — The flag is not recognised (turn 18)

```
cd ~/retracerx && source scripts/okg_env.sh
python scripts/a1_pin_okg.py --all --allow-checksum-dispute 2>&1 | tee logs/a1_pin.log
usage: a1_pin_okg.py [-h] [--list] [--all] [--files FILES [FILES ...]]
                     [--verify]
a1_pin_okg.py: error: unrecognized arguments: --allow-checksum-dispute
```

### C8 — Full pin run, patched script, tail of the output (turn 22)

The paste begins part-way through the run.

```
sha256 e8eea4823a2f…
-> edges/gene_gene.parquet  (1.7MB)
   sha256 a1b12cfba849…
-> nodes/gene.parquet  (41.3MB)
   sha256 4d394d15b6fd…
-> largest_connected_component_edges.parquet  (169.2MB)
   md5 ok (4fcbdd69e4cc…)
   sha256 62e0a4cec032…
-> largest_connected_component_nodes.parquet  (156.3MB)
   md5 ok (8bd09df2721d…)
   sha256 5eb164fba6e8…
-> edges/molecular_function_gene.parquet  (1.3MB)
   sha256 c7f352ce2d3c…
-> edges/molecular_function_molecular_function.parquet  (45.0KB)
   sha256 e0be83960153…
-> nodes/molecular_function.parquet  (720.0KB)
   sha256 d78c660c3f7d…
-> nodes.parquet  (156.3MB)
   md5 ok (5e0609a5cfdd…)
   sha256 0601aaf9a659…
-> edges/pathway_gene.parquet  (131.1KB)
   sha256 80e8d10cd87f…
-> nodes/pathway.parquet  (49.4KB)
   sha256 c27f5947c749…
-> edges/pathway_pathway.parquet  (18.6KB)
   sha256 2a27a1f948b1…
-> edges/phenotype_gene.parquet  (4.6MB)
   md5 ok (c2211777806f…)
   sha256 e74e01754c8b…
-> nodes/phenotype.parquet  (1.0MB)
   md5 ok (43af0769a411…)
   sha256 a0dc2ed859e0…
-> edges/phenotype_phenotype.parquet  (114.6KB)
   sha256 6797e6b7333a…
Wrote data/manifest/okg_manifest.json
Pinned: doi:10.7910/DVN/IYNGEV @ version 2.0 (41 files, 14 checksum-verified)
!! 27 file(s) carry a recorded checksum dispute:
     edges/anatomy_anatomy.parquet
     edges/anatomy_gene.parquet
     nodes/anatomy.parquet
     edges/biological_process_biological_process.parquet
     edges/biological_process_gene.parquet
     nodes/biological_process.parquet
     edges/cellular_component_cellular_component.parquet
     edges/cellular_component_gene.parquet
     nodes/cellular_component.parquet
     edges/disease_disease.parquet
     edges/disease_phenotype.parquet
     edges/drug_drug.parquet
     edges/exposure_biological_process.parquet
     edges/exposure_cellular_component.parquet
     edges/exposure_disease.parquet
     edges/exposure_gene.parquet
     edges/exposure_molecular_function.parquet
     nodes/exposure.parquet
     edges/gene_gene.parquet
     nodes/gene.parquet
     edges/molecular_function_gene.parquet
     edges/molecular_function_molecular_function.parquet
     nodes/molecular_function.parquet
     edges/pathway_gene.parquet
     nodes/pathway.parquet
     edges/pathway_pathway.parquet
     edges/phenotype_phenotype.parquet
!! Your sha256 values still pin these bytes exactly. Say so in the
!! Phase A writeup rather than leaving it implicit.
```

### C9 — ID prefixes by label (turn 28; command in D8)

```
shape: (24, 3)
┌───────┬──────────┬───────┐
│ label ┆ prefix   ┆ len   │
│ ---   ┆ ---      ┆ ---   │
│ str   ┆ str      ┆ u32   │
╞═══════╪══════════╪═══════╡
│ ANA   ┆ UBERON   ┆ 13120 │
│ BPO   ┆ GO       ┆ 25754 │
│ CCO   ┆ GO       ┆ 4052  │
│ DIS   ┆ EFO      ┆ 11960 │
│ DIS   ┆ MONDO    ┆ 11724 │
│ DIS   ┆ OBA      ┆ 10997 │
│ DIS   ┆ Orphanet ┆ 1637  │
│ DIS   ┆ OTAR     ┆ 9     │
│ DIS   ┆ DOID     ┆ 6     │
│ DIS   ┆ OBI      ┆ 4     │
│ DIS   ┆ NCIT     ┆ 3     │
│ DIS   ┆ MP       ┆ 2     │
│ DIS   ┆ PATO     ┆ 2     │
│ DIS   ┆ OGMS     ┆ 1     │
│ DRG   ┆ CHEMBL   ┆ 15477 │
│ DRG   ┆ DRUGBANK ┆ 1227  │
│ DRG   ┆ RXNORM   ┆ 62    │
│ EXP   ┆ MESH     ┆ 881   │
│ GEN   ┆ ENSG     ┆ 61108 │
│ GEN   ┆ NCBIGene ┆ 198   │
│ MFN   ┆ GO       ┆ 10161 │
│ PHE   ┆ HP       ┆ 19177 │
│ PHE   ┆ meddra   ┆ 164   │
│ PWY   ┆ REACT    ┆ 2805  │
└───────┴──────────┴───────┘
```

### C10 — Census summary (turn 32; command in Part 2, §10.2 step 5)

```
{
  "variants": {
    "full": {
      "n_nodes": 190531,
      "n_edges": 21813816
    },
    "lcc": {
      "n_nodes": 189364,
      "n_edges": 21812730
    }
  },
  "lcc_delta": {
    "nodes_dropped": 1167,
    "edges_dropped": 1086,
    "pct_nodes": 0.6124987534836851,
    "pct_edges": 0.004978496197089038
  },
  "drift_vs_reference": {
    "nodes": 0,
    "edges": 0
  },
  "census_variant": "full",
  "n_edge_labels": 27,
  "n_relations": 36,
  "leakage_total_edges": 79949
}
```

### C11 — Nodes the LCC drops, by label (turn 34; command in D10)

```
shape: (4, 2)
┌───────┬─────┐
│ label ┆ len │
│ ---   ┆ --- │
│ str   ┆ u32 │
╞═══════╪═════╡
│ DRG   ┆ 982 │
│ PHE   ┆ 164 │
│ DIS   ┆ 15  │
│ EXP   ┆ 6   │
└───────┴─────┘
```

---

## Appendix D — One-off commands written in the chat

These are not repository scripts: each was typed or pasted into the shell once. Reproduced as
written. All were given to be run from the repo root with the environment active.

### D1 — Installed version vs the package's own version string (turns 3, 5)

```bash
python -c "from importlib.metadata import version; import optimuskg; \
print('dist:', version('optimuskg'), '| dunder:', optimuskg.__version__)"
# dist: 1.0.0 | dunder: 0.1.0
```

```bash
python -c "from importlib.metadata import version; print(version('optimuskg'))"
# 1.0.0   <- this is real, read from the .dist-info
```

The commented results are the chat's expectation; no output of these was pasted.

### D2 — Three-way diagnostic on `nodes/gene.parquet` (turn 9; output C3)

```bash
cd ~/retracerx && source scripts/okg_env.sh
python - <<'EOF'
import hashlib, json, requests
from pathlib import Path
import optimuskg, polars as pl

REL = "nodes/gene.parquet"
optimuskg.set_cache_dir(Path.cwd() / "data" / "okg_cache")

def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 22), b""): h.update(c)
    return h.hexdigest()

# 1. What does Dataverse actually claim about this file?
r = requests.get("https://dataverse.harvard.edu/api/datasets/:persistentId/",
                 params={"persistentId": "doi:10.7910/DVN/IYNGEV"}, timeout=60)
entry = next(f for f in r.json()["data"]["latestVersion"]["files"]
             if f"{(f.get('directoryLabel') or '').strip('/')}/{f['dataFile']['filename']}" == REL)
print(json.dumps(entry, indent=2))

# 2. Is the download deterministic?
p1 = optimuskg.get_file(REL);             h1 = md5(p1)
p2 = optimuskg.get_file(REL, force=True); h2 = md5(p2)
print(f"\npass1 {h1}  {p1.stat().st_size}")
print(f"pass2 {h2}  {p2.stat().st_size}")

# 3. Is the parquet actually readable?
lf = pl.scan_parquet(p2)
print("cols:", lf.collect_schema().names())
print("rows:", lf.select(pl.len()).collect(engine="streaming").item())
EOF
```

How the chat said to read it: `h1 != h2` → corruption in transit, retry. `h1 == h2` but neither
matches `checksum.value` → the download is repeatable and Dataverse's recorded checksum is the odd
one out. Parquet reads cleanly with about 61K gene rows → the file is intact whatever the hash says.

### D3 — Predecessor hash and replacement audit (turn 11; output C4)

Contains the bug the chat corrected at turn 13: a root of `-1` is counted as replaced.

```bash
cd ~/retracerx && source scripts/okg_env.sh
python - <<'EOF'
import hashlib, requests

SRV = "https://dataverse.harvard.edu"
DOI = "doi:10.7910/DVN/IYNGEV"

def md5_url(url):
    h = hashlib.md5()
    with requests.get(url, stream=True, timeout=300) as r:
        r.raise_for_status()
        for c in r.iter_content(1 << 22): h.update(c)
    return h.hexdigest()

print("predecessor 13668877 md5 :", md5_url(f"{SRV}/api/access/datafile/13668877"))
print("metadata md5 for 13835027:", "e19d8d3832f0983be0319802a51d91a5")
print("what you actually have   :", "bdd6b20ced62280c90d47c35a7256ee1")

# Which of the 41 files are replacements? Tells you where else this will bite.
r = requests.get(f"{SRV}/api/datasets/:persistentId/",
                 params={"persistentId": DOI}, timeout=60)
print(f"\n{'file':<52}{'id':>10}{'root':>10}  status")
n = 0
for f in sorted(r.json()["data"]["latestVersion"]["files"],
                key=lambda f: f"{f.get('directoryLabel') or ''}/{f['dataFile']['filename']}"):
    d = f["dataFile"]
    rel = f"{(f.get('directoryLabel') or '').strip('/')}/{d['filename']}".lstrip("/")
    root = d.get("rootDataFileId")
    replaced = root is not None and root != d["id"]
    n += replaced
    print(f"{rel:<52}{d['id']:>10}{str(root):>10}  {'REPLACED' if replaced else 'original'}")
print(f"\n{n} of {len(r.json()['data']['latestVersion']['files'])} files replaced since 1.0")
EOF
```

### D4 — Three tests (turn 13; output C5)

```bash
cd ~/retracerx && source scripts/okg_env.sh
python - <<'EOF'
import hashlib, requests
from pathlib import Path
import optimuskg, polars as pl

SRV, DOI = "https://dataverse.harvard.edu", "doi:10.7910/DVN/IYNGEV"
optimuskg.set_cache_dir(Path.cwd() / "data" / "okg_cache")

def md5_url(fid):
    h = hashlib.md5()
    with requests.get(f"{SRV}/api/access/datafile/{fid}", stream=True, timeout=300) as r:
        r.raise_for_status()
        for c in r.iter_content(1 << 22): h.update(c)
    return h.hexdigest()

# TEST 1 -- does a *verified* file's 2.0 content differ from its 1.0 predecessor?
# If yes, replacement works normally and gene.parquet is uniquely broken.
print("disease 2.0 (13835021):", md5_url(13835021))
print("disease 1.0 (13668895):", md5_url(13668895))

# TEST 2 -- ground truth for the GEN count, from an md5-verified table.
# LCC is a subset of full, so LCC_GEN > 61306 proves gene.parquet is stale.
lcc = pl.scan_parquet(optimuskg.get_file("largest_connected_component_nodes.parquet"))
gen = lcc.filter(pl.col("label") == "GEN").select(pl.len()).collect(engine="streaming").item()
print(f"\nGEN in LCC nodes (md5-verified): {gen:,}")
print(f"GEN in nodes/gene.parquet      : 61,306   (== published 1.0 figure)")

# TEST 3 -- does the version endpoint work? This is the temporal-split enabler.
r = requests.get(f"{SRV}/api/datasets/:persistentId/versions/1.0",
                 params={"persistentId": DOI}, timeout=60)
print(f"\nversions/1.0 -> HTTP {r.status_code}")
if r.ok:
    f10 = {f"{(f.get('directoryLabel') or '').strip('/')}/{f['dataFile']['filename']}".lstrip("/"): f["dataFile"]
           for f in r.json()["data"]["files"]}
    for k in ("nodes/gene.parquet", "edges/drug_disease.parquet"):
        d = f10.get(k)
        if d: print(f"  1.0 {k}: id={d['id']} md5={d['md5']} storage={d['storageIdentifier']}")
EOF
```

The second "GEN in nodes/gene.parquet" line prints a fixed string, not a measurement.

### D5 — Which version of a script is on the box, and copying the right one (turns 19, 21, 23, 29)

Turn 19, on the box (expected counts corrected at turn 21: non-zero means patched, `0` means old):

```bash
cd ~/retracerx
grep -c allow_checksum_dispute scripts/a1_pin_okg.py   # 0 = old, 3 = patched
grep -c REFERENCE_V1 scripts/a1_census_okg.py          # 0 = old, 4+ = patched
```

Turn 19, the alternative route — commit on the laptop, pull on the box:

```bash
# laptop
git add scripts/a1_pin_okg.py scripts/a1_census_okg.py && git commit -m "A1: checksum dispute handling" && git push
# box
git pull
```

Turn 21, from the laptop, then on the box:

```bash
# laptop
scp a1_pin_okg_v2.py    retracerx:~/retracerx/scripts/a1_pin_okg.py
scp a1_census_okg_v2.py retracerx:~/retracerx/scripts/a1_census_okg.py
```

```bash
cd ~/retracerx && source scripts/okg_env.sh
python scripts/a1_pin_okg.py --help | grep allow-checksum   # must print something
python scripts/a1_pin_okg.py --all --allow-checksum-dispute 2>&1 | tee logs/a1_pin.log
```

Reference MD5s given by the chat:

```
cb719ad8fc6aa9fc12d9cfb21e1d3c01  a1_pin_okg.py
74b9a9fe2339dd9bd585f2ef05ebd517  a1_census_okg.py
```

Turns 23 and 29, the two later scripts:

```bash
scp a1_audit_disputes.py retracerx:~/retracerx/scripts/   # md5 7f017978c36a809519fad503ed868d33
scp a1_keycoverage.py retracerx:~/retracerx/scripts/   # md5 6ecf41acde7b4858ceee802e2ec0a4ff
```

### D6 — Viewing the census (turn 27)

```bash
less logs/a1_census.log
```

```bash
jq . data/manifest/okg_census.json | less                    # whole thing
jq -r '.edges_by_label_relation[] | [.label,.relation,.len] | @tsv' \
   data/manifest/okg_census.json | column -t                 # the big table
jq '{version:.dataset_version, variant:.census_variant, n_nodes, n_edges,
     n_relations, leakage_total_edges, lcc_delta, drift_vs_reference}' \
   data/manifest/okg_census.json                             # the summary
```

Without `jq`: `python -m json.tool data/manifest/okg_census.json | less`, or
`scp retracerx:~/retracerx/data/manifest/okg_census.json .` and read it on the laptop.

### D7 — Temporal-split check: are there indications in 2.0 that 1.0 lacks? (turn 27)

No output of this command appears in the chat. The chat's reading: "`new in 2.0: 0` kills it."

```bash
python - <<'EOF'
import polars as pl, requests, hashlib, tempfile
from pathlib import Path
def grab(fid):
    t = Path(tempfile.mkdtemp())/"e.parquet"
    with requests.get(f"https://dataverse.harvard.edu/api/access/datafile/{fid}",
                      stream=True, timeout=300) as r:
        r.raise_for_status(); t.write_bytes(r.content)
    return t
a = pl.read_parquet(grab(13668887)).filter(pl.col("relation")=="INDICATION")  # 1.0
b = pl.read_parquet(grab(13835022)).filter(pl.col("relation")=="INDICATION")  # 2.0
ka = set(zip(a["from"], a["to"])); kb = set(zip(b["from"], b["to"]))
print(f"1.0 {len(ka):,} | 2.0 {len(kb):,} | new in 2.0: {len(kb-ka):,} | gone: {len(ka-kb):,}")
EOF
```

### D8 — ID prefix histogram (turn 27; output C9)

```bash
cd ~/retracerx && source scripts/okg_env.sh
python - <<'EOF'
import json, polars as pl
from pathlib import Path
man = json.loads(Path("data/manifest/okg_manifest.json").read_text())
lf = pl.scan_parquet(Path(man["files"]["nodes.parquet"]["local_path"]))
out = (lf.select("label", pl.col("id").str.extract(r"^([A-Za-z]+)").alias("prefix"))
         .group_by("label", "prefix").len()
         .sort(["label", "len"], descending=[False, True])
         .collect(engine="streaming"))
with pl.Config(tbl_rows=60):
    print(out)
EOF
```

### D9 — Starting the instance and reconnecting, from the laptop (turn 1, "A1.0")

```bash
# laptop: get the new DNS (it changed on stop/start), patch the SSH config
aws ec2 start-instances --instance-ids i-xxxxxxxx
aws ec2 describe-instances --instance-ids i-xxxxxxxx \
  --query 'Reservations[].Instances[].PublicDnsName' --output text
# edit ~/.ssh/config -> Host retracerx -> HostName <new dns>
ssh retracerx
```

### D10 — Which nodes does the LCC drop? (turn 33; output C11)

```bash
cd ~/retracerx && source scripts/okg_env.sh
python - <<'EOF'
import json, polars as pl
from pathlib import Path
man = json.loads(Path("data/manifest/okg_manifest.json").read_text())
p = lambda r: Path(man["files"][r]["local_path"])
full = pl.scan_parquet(p("nodes.parquet")).select("id", "label")
lcc  = pl.scan_parquet(p("largest_connected_component_nodes.parquet")).select("id")
dropped = full.join(lcc, on="id", how="anti")
print(dropped.group_by("label").len().sort("len", descending=True)
             .collect(engine="streaming"))
EOF
```

---

## Appendix E — Texts that exist only as chat messages, verbatim

Reproduced in full, as written, including points later superseded (Part 2, §7 and §12.3).

### E1 — The user's opening message (turn 0)

The ten bullets are the A0 hand-off (A0 record, App. E2) without its bold type and without its two
closing paragraphs.

> Below is already done and working (A0):
>
> * SSH access: connecting via `ssh retracerx` using a named `Host` block in the local `~/.ssh/config` — key `retracerx-key.pem` at `chmod 400`, `IdentitiesOnly yes`, `ServerAliveInterval 60`. User is `ec2-user` (Amazon Linux GPU AMI — not `ubuntu`).
> * Port tunneling: `LocalForward` on 7474 (Neo4j browser) and 7687 (bolt) — Neo4j reachable at `http://localhost:7474` from the laptop while the SSH session is open. Ports 7474/7687 are deliberately closed in the security group; only 22 is open.
> * Instance: g6e.xlarge, Amazon Linux GPU AMI. Public IPv4 DNS changes on every stop/start (no Elastic IP allocated) — update `HostName` in the SSH config on reconnect.
> * Docker: pre-installed (v25.0.14), daemon enabled, `ec2-user` in the `docker` group — runs without `sudo`.
> * Repo: public personal repo cloned over HTTPS, no credentials needed for read. Pushing will require a PAT (Contents: Write) — GCM on the laptop doesn't carry over to the box. All work happens from the repo root.
> * `.gitignore` covers `.venv-data/`, `neo4j/data/`, `neo4j/import/`, `data/okg_cache/`. The `neo4j/` mounts are container-owned, so `git add .` fails without these — they must stay ignored.
> * Python env: `.venv-data` on Python 3.12.13 (system Python is 3.9 and is too old — `optimuskg` needs ≥3.12; `uv venv --python 3.12` handles it). `uv` lives at `~/.local/bin`; the installer's `env` file doesn't exist, so PATH is set via `export PATH="$HOME/.local/bin:$PATH"`.
> * Packages installed (78 total): `optimuskg==1.0.0`, `polars==1.42.1`, `pyarrow==25.0.0`, `rdkit==2026.3.3`, `duckdb==1.5.4`, `neo4j==6.2.0`, `pykeen==1.11.1`, `torch==2.13.0` + CUDA 13 wheels, `requests==2.34.2`.
> * Neo4j: container `retracerx-neo4j`, image `neo4j:5-community` (running 5.26.28), auth `neo4j`/`retracerx`, heap and page-cache both 4G, volumes mounted at `<repo>/neo4j/data` and `<repo>/neo4j/import`. Started clean and verified over the tunnel.
> * Current state: container stopped (`docker stop retracerx-neo4j`), instance stopped. Restart with `docker start retracerx-neo4j` — the data volume persists.
>
> Provide step by step instructions including any code/scripts required for A1

### E2 — "All tasks accomplished for A1" (turn 41)

> # A1 — Acquire & pin OptimusKG · completed work
>
> ## Environment
> - Restarted instance, updated `HostName` in `~/.ssh/config` for the new public DNS
> - Created `scripts/okg_env.sh` (`OPTIMUSKG_DOI` / `_SERVER` / `_CACHE_DIR`) — committed, repo-relative
> - Created `scripts/`, `data/manifest/`, `logs/`; added `logs/` to `.gitignore`
> - Locked the Python env → `requirements-data.lock`
>
> ## Scripts written
> - `scripts/a1_pin_okg.py` — resolves the release, downloads, verifies, writes the manifest, detects drift
> - `scripts/a1_census_okg.py` — lazy-scan census of the pinned snapshot
> - `scripts/a1_diag_gene.py` — 1.0-vs-2.0 GEN diff (built to adjudicate the first checksum failure)
> - `scripts/a1_audit_disputes.py` — two-test adjudication of all 27 checksum disputes
> - `scripts/a1_keycoverage.py` — A6 join-key gate (written, not yet run — belongs to A6)
>
> ## Pinning
> - Discovered the client cannot pin a release: `set_doi()` selects a *dataset*; `fetch_metadata()` always resolves `latestVersion`
> - Resolved the live release as **2.0** (`RELEASED`, published 2026-05-06) — not the 1.0 the client shipped against or the docs describe
> - Verified `optimuskg.__version__` is `"0.1.0"` in the published 1.0.0 wheel, and is the client version, not the graph release
> - Downloaded all **41 files / 877 MB** (`--all`) with disk-headroom and release-state guards
> - Wrote `data/manifest/okg_manifest.json`: DOI, `dataset_version`, `releaseTime`, per-file Dataverse ID, size, remote MD5, **own sha256**
> - Drift detection: a re-run exits non-zero if Dataverse serves a different version
>
> ## Checksum investigation
> - Caught an MD5 mismatch on `nodes/gene.parquet` — size correct, hash wrong (ruling out truncation)
> - Established the download is deterministic across two independent fetches
> - Ruled out "stale checksum carried from predecessor" — the metadata hash matched neither release
> - Ruled out "stale file served" by diffing GEN `properties` across MD5-verified 1.0/2.0 LCC tables — byte-identical
> - Full audit: **27 of 41 files** publish an MD5 that doesn't match their bytes
> - Established the mechanism — a clean partition, zero overlap:
>   - 27 disputed = **0/27** changed since 1.0
>   - 14 verified = **14/14** changed since 1.0
> - Adjudicated benign by two independent tests: provenance (27/27 hash to their 1.0 predecessor) and content (27/27 match the checksum-verified flat tables)
> - Recorded every dispute in the manifest rather than suppressing it → `okg_dispute_audit.json`
> - Confirmed **every file on the Phase A critical path is checksum-verified outright** (flat tables, drug, disease, drug_disease, drug_gene, disease_gene, drug_phenotype, drug_biological_process)
> - Drafted `docs/UPSTREAM_ISSUE.md` for `mims-harvard/optimuskg` *(not yet filed)*
>
> ## Census
> - `data/manifest/okg_census.json`: schema, per-label counts, label×relation census, directionality, leakage surface, ID samples
> - Full graph: **190,531 nodes / 21,813,816 edges** — `drift_vs_reference` = 0/0 vs published 1.0
> - Established **2.0 is a property-only refresh of 1.0**, four independent ways
> - Corrected the relation count: **27 edge labels, 36 distinct relations** (not the doc's 26)
> - Mapped the A7 leakage surface: **7 label/relation pairs, 79,949 edges** — not one predicate
> - Measured the ID prefix distribution: `DRG` 92% CHEMBL / 7% DrugBank; `DIS` 32% MONDO, EFO-backboned
> - Identified **OBA = 10,997 `DIS` nodes (30%)** are biological attributes, not diseases
>
> ## A1.5 — variant decision (frozen)
> - Measured the LCC cost: 1,167 nodes (0.61%) / 1,086 edges (0.005%)
> - Broke it down by label: **`DRG` 982 (5.86% of all drugs)**, `PHE` 164, `DIS` 15, `EXP` 6
> - Decided **`full`**, contradicting the how-to's `lcc=True` — not to save the 982 edgeless drugs, but so their exclusion is counted at A6/A7 instead of vanishing silently
> - Wrote `data/manifest/a1_decisions.json` with `graph_variant`, `source_tables`, rationale, frozen
>
> ## Documentation
> - `docs/KNOWN_ISSUES.md` — 8 sections, every number traced to a manifest file
> - `docs/HOWTO_ERRATA.md` — section-by-section corrections to the how-to, tagged [V]/[I]/[U] by evidence level
>
> ## Reconnaissance (recorded, belongs downstream)
> - `/api/datasets/:persistentId/versions/1.0` returns 200 — version-targeted fetch works, client just doesn't expose it
> - A7 temporal split likely dead: `DRG-DIS INDICATION` count identical across 1.0/2.0
> - Possible A5 circularity: OptimusKG `DRG-DIS` edges carry DrugCentral IDs; repoDB is DrugCentral-built
>
> ---
>
> **Open before A1 closes:** the commit (`git add scripts/ docs/ data/manifest/ requirements-data.lock`). Everything else on this list is done.
>
> **Not A1:** running `a1_keycoverage.py` (A6 gate), the temporal-split anti-join (A7), filing the upstream issue.

### E3 — Closing note (turn 43)

> Logged — A1 closed.
>
> For the record, A1's outputs are now the contract for everything downstream: `a1_decisions.json` (`source_tables`, `graph_variant: full`), `okg_manifest.json` (2.0 + sha256), `okg_census.json` (the only trustworthy schema reference).
>
> Whenever you pick up A2, the starting point is canonicalization against `['id', 'label', 'properties']` with provenance out of `properties.sources.direct`.
