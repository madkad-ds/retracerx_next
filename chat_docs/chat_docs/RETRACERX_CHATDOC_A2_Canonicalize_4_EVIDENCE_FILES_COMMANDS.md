# ReTraceRx — Conversation record: A2 (canonicalize the graph; pin Broad and repoDB; freeze the join keys) — Part 4 of 5: evidence — decision files, commands, chat-only texts

Word-for-word material for the A2 conversation record (Parts 1–3:
`RETRACERX_CHATDOC_A2_Canonicalize_1_RECORD.md`,
`RETRACERX_CHATDOC_A2_Canonicalize_2_DELIVERABLES_DECISIONS.md`,
`RETRACERX_CHATDOC_A2_Canonicalize_3_PROBLEMS_RERUN.md`). Nothing here is new analysis, and
everything is reproduced as the chat left it.

| appendix | contents | part |
|---|---|---|
| **A** | The decision texts of `a6_keys.json` and `a2_decisions.json` | this file |
| **C** | Terminal output the user pasted during the run (re-run checkpoints) | Part 5, `RETRACERX_CHATDOC_A2_Canonicalize_5_EVIDENCE_OUTPUT.md` |
| **D** | One-off commands written in the chat | this file |
| **E** | Texts that exist only as chat messages | this file |

(There is no Appendix B.) The twelve scripts and the fixture the chat wrote are **not** reprinted:
the repository is their source. They are listed, with their edit history, in §5.1 (Part 2). The
handover and `KNOWN_ISSUES.md` are mapped in §5.2 (Part 2).

---

## Appendix A — Decision files (the wording held by the generating scripts)

### A1 — `data/manifest/a6_keys.json`: the decision text, as `a6_freeze_keys.py` writes it (turn 96)

The file is generated. `a6_freeze_keys.py` holds the wording below and, when it runs, stamps the
numbers in from `a5_key_probe.json` and `a6_dis_headroom.json`. The wording is reproduced exactly;
the layout is a listing, not the JSON file itself, and line breaks inside quoted strings are this
record's.
Where a value is stamped at run time the field is shown as `<stamped>`, followed by the figure the
chat reported for the real data. The file as written on the box is not shown anywhere in the chat.

Where each stamped value comes from (script text):

| field in `a6_keys.json` | read from |
|---|---|
| `keys.broad_drug.coverage.launched_compounds` | `a5_key_probe.json` → `broad.launched_compounds` |
| `keys.broad_drug.coverage.launched_reaching_okg` | `a5_key_probe.json` → `broad.launched_in_okg` |
| `keys.repodb_drug.coverage.repodb_drugs` | `a5_key_probe.json` → `repodb.repodb_drugbank` |
| `keys.repodb_drug.coverage.reachable_via_node_id` | `a5_key_probe.json` → `repodb.repodb_hit_via_id` |
| `keys.repodb_drug.coverage.reachable_via_properties` | `a5_key_probe.json` → `repodb.repodb_hit_via_props` |
| `keys.repodb_disease.coverage.repodb_cuis` | `a6_dis_headroom.json` → `repodb_cuis` |
| `keys.repodb_disease.coverage.reachable_native_and_xrefs` | `a6_dis_headroom.json` → `reachable_today` |
| `no_crosswalk_ruling.measured_evidence.*` | `a6_dis_headroom.json` → `unmatched`, `ceiling_name_alike`, `absent_from_graph`, `best_case_coverage`, `nocui_id_prefixes` |
| `open_rules` (third and fourth) | `a6_dis_headroom.json` → `cuis_to_many_nodes`, `nodes_with_many_cuis` |
| `inputs.canon_nodes` | `a5_key_probe.json` → `canon_nodes` |

Later status (not from this chat): the disease reach stamped here, 719, was re-frozen at 717 at A6;
the four open rules were closed at A6 (Part 3, §12.3 R1, R6).

```text
step:        "A6"
frozen:      true
decided_on:  <stamped: time of the run>
inputs:      a5_key_probe.json, a6_dis_headroom.json, canon_nodes (path from the probe)

principle:
  "Keys are per-SOURCE, not universal. Broad and repoDB are different sources with different
   native identifiers, so each gets its own key and its own join. A drug-disease pair is two
   entities, so each side is a separate join. Every route must terminate at the identifier the
   OTHER side actually publishes — measured, never assumed."

keys.broad_drug
  key:      "InChIKey"
  join:     "Broad sample.InChIKey  ==  OKG DRG.inchi_key"
  warrant:  "Broad ships NO DrugBank id; InChIKey is the only structural bridge. Built from the
             two bulk files (there is no public API) via a4_broad_join.py ->
             broad_compounds.parquet."
  coverage: launched_compounds     <stamped>  (chat: 2,718)
            launched_reaching_okg  <stamped>  (chat: 1,734)
            note: "This is A4's candidate universe. NOT the 62.3% inchi_key presence figure and
                   NOT the row-inflated 72.1% — those were denominator errors. This is distinct
                   Launched compounds reaching an OKG node."

keys.repodb_drug
  key:      "DrugBank id, recovered from OKG properties.source_ids (DB##### shape)"
  join:     "repoDB.drugbank_id  ==  DB##### parsed from OKG DRG.source_ids"
  warrant:  "repoDB is natively keyed on DrugBank, so this route needs no UniChem hop AND
             reaches biologics that InChIKey structurally cannot. Node-id DrugBank alone reaches
             only 17.7%; the properties route reaches 80.0%. source_ids is an UNLABELED list
             e.g. ["DB00341","3561"] — DrugBank is identified by the DB##### shape; the
             bare-numeric element is unattributable (PubChem? struct_id? RxNorm?) and MUST NOT
             be treated as any specific vocabulary."
  coverage: repodb_drugs              <stamped>  (chat: 2,381)
            reachable_via_node_id     <stamped>  (chat: 422)
            reachable_via_properties  <stamped>  (chat: 1,905)

keys.repodb_disease
  key:      "UMLS CUI (OKG umls_cui, native)"
  join:     "repoDB.ind_id  ==  OKG DIS.umls_cui"
  warrant:  "repoDB's ONLY disease identifier is ind_id, a UMLS CUI. There is no
             MeSH/OMIM/MedDRA column, so those cannot be joined directly — a crosswalk would
             only expand OKG's CUI set, then the join still runs on CUI. The xrefs route
             (umls_cui_xrefs) was measured and adds ZERO repoDB matches, so it is NOT used for
             the join."
  coverage: repodb_cuis                 <stamped>  (chat: 1,462)
            reachable_native_and_xrefs  <stamped>  (chat: 719)
            note: "native and native+xrefs are identical on the repoDB population — xrefs
                   enriches OKG nodes repoDB never names."

no_crosswalk_ruling
  decision: "Do NOT build a MeSH/OMIM/MedDRA/MONDO -> UMLS crosswalk."
  measured_evidence:
    repodb_cuis_unmatched   <stamped>  (chat: 743)
    ceiling_name_alike      <stamped>  (chat: 106)
    ceiling_note: "name-alike ceiling is inflated by ~88k synonyms and is an upper bound of true
                   recoveries, not a count of them"
    absent_from_graph       <stamped>  (chat: 637)
    best_case_coverage_if_every_name_match_were_real  <stamped>  (chat: 825/1,462 = 56.4%)
    keyless_node_namespaces <stamped>  (chat: EFO 897, ORPHANET 51, MONDO 35, DOID 2, MP 2)
    xrefs_route_extra_repodb_matches: 0
  reasoning:
    1. "Most unmatched CUIs (~86%) are diseases ABSENT from OKG entirely — trial conditions from
        ClinicalTrials.gov/AACT (symptoms, organism-specific infections, clinical states) that
        no disease ontology models. No crosswalk reaches a node that does not exist."
    2. "The keyless drug-touched DIS nodes are ~91% EFO; only ~4% are MONDO+DOID. A MONDO/DOID
        crosswalk addresses the wrong ontology."
    3. "The xrefs route already gave 406 nodes a CUI from ontology-lineage cross-references and
        produced zero additional repoDB matches. A MONDO crosswalk draws from the same lineage —
        same well, same water."
    4. "Cost (licensed ~1GB MRCONSO + a new pinned source) vastly exceeds the real gain, and a
        crosswalk SHIFTS which diseases are evaluable, changing the evaluation set composition —
        a cost, not a pure win."
  if_revisited_later:
    "The ~106 name-alike-recoverable CUIs are diseases PRESENT in OKG under a DIFFERENT CUI
     (e.g. CLL, melanoma) — a UMLS synonymy problem, not an ontology-bridge problem. The right
     artifact would be UMLS MRREL/MRCONSO CUI<->CUI same-concept links, NOT MONDO->UMLS.
     Different tool entirely."
  honest_ceiling:
    "<reachable>/<repodb_cuis> repoDB CUIs reachable. State this as a measured coverage BOUNDARY
     in the writeup: roughly half of repoDB's indications describe conditions OptimusKG does not
     contain. This is a property of the two datasets, not a key failure."   (chat: 719/1,462)

open_rules
  shared_inchikey
    problem:         "~75 OKG DRG nodes share an inchi_key with another node (10,446 nodes /
                      10,371 distinct keys), so Broad<->OKG on inchi_key is NOT 1:1 and will
                      duplicate rows."
    why_it_matters:  "duplicates gold pairs; corrupts holdout counts (A7)."
    decision_needed: "node-collapse or key-disambiguation rule before the join."
    status:          "OPEN — A6 must state a rule; do not inherit from row order."
  broad_salt_forms
    problem:         "148 Broad compounds ship as >1 distinct InChIKey (salt/stereo forms).
                      broad_compounds.parquet leaves inchi_key NULL for these by design and
                      keeps all keys in `inchikeys`."
    why_it_matters:  "picking one silently chooses a salt form."
    decision_needed: "parent-structure / desalting rule, or match on any key."
    status:          "OPEN — surfaced (n_inchikeys), not resolved."
  cui_to_many_nodes
    problem:         "<stamped> repoDB CUIs map to >1 OKG DIS node (EFO and MONDO for the same
                      disease — the ontology merge showing through)."   (chat: 21)
    why_it_matters:  "join is not 1:1; duplicates gold pairs and inflates holdout counts (the
                      how-to's explicit warning)."
    decision_needed: "node-collapse rule: prefer MONDO? prefer the drug-touched node? collapse
                      to one canonical DIS?"
    status:          "OPEN — independent of any coverage decision."
  nodes_with_many_cuis
    problem:         "<stamped> OKG DIS nodes carry >1 UMLS CUI (native + xrefs disagree, or
                      multiple xref CUIs)."   (chat: 0)
    why_it_matters:  "a node matching two repoDB CUIs double-counts."
    decision_needed: "which CUI is canonical per node (native over xref?)."
    status:          "OPEN."

not_a6
  - "Building the crosswalk (ruled out above, with evidence)."
  - "Removing leakage — A7 anti-joins DRG-DIS on endpoint_key."
  - "Deduping / reorienting the graph — A2 canonicalized; it does not edit."
  - "Choosing the numeric element of source_ids as any vocabulary — unattributable."
```

### A2 — `data/manifest/a2_decisions.json`: the decision text, as `a2_source_policy.py` writes it (turn 1)

Also generated: `a2_source_policy.py` rewrites it on every run, with `generated_at`,
`dataset_version` ("2.0"), `graph_variant` (read from `a1_decisions.json`), `frozen: true`, the five
decisions below, and the SHA-256 of `a2_source_policy.json`. The wording is the script's as first
written at turn 1 (laid out as a listing, as in A1); no later turn shows it being edited. `source_policy.value` is the
`--stratified-policy` setting of the run (`verified_only` on the real run). The `undirected` entry
says `edge_key`; the column the scripts write is `endpoint_key` (Part 3, §8.5 #10).

```text
decisions.primary_key
  value:     "nodes.id verbatim; edges keyed (from, to, label, relation)"
  rationale: "The how-to's A2 snippet aliases id -> id_curie, but A3's Neo4j constraint and A7's
              removed_edge_ids.csv both key on `id` / (from,to,label,relation). Renaming here
              makes the A3 constraint a silent no-op. The key is never rewritten; normalization
              is emitted as derived columns (id_prefix, id_local) alongside it."

decisions.properties
  value:     "retain verbatim as properties_json + typed promotions"
  rationale: "Struct schemas differ per label, so a single canonical table cannot hold native
              structs. Promote the fields A3/A4/A6 need to typed columns; keep the rest as JSON
              so nothing is lost."

decisions.provenance
  value:     "sources_direct / sources_indirect as List(str) on every edge"
  rationale: "There is no provided_by column. Provenance is properties.sources.{direct,indirect}
              and both are LISTS — 'which datasets contributed or referenced this edge', plural.
              Pitfall #5: expensive to recover later."

decisions.undirected
  value:     "stored orientation preserved; no reorientation, no dedupe; edge_key added"
  rationale: "DRG-DIS is undirected:true. A7 anti-joins on (from,to) and A8 emits directed
              triples; both break if an undirected edge is stored in the opposite orientation to
              the gold pair. edge_key = unordered endpoint key makes A7's removal
              orientation-safe without mutating the graph here. Whether A8 emits both
              orientations stays an A8 decision, informed by a2_integrity.json."

decisions.source_policy
  value:     <the --stratified-policy of the run>
  rationale: "verified_only: 'adjudicated benign' is a judgement, 'checksum-verified' is a fact.
              Where both exist, the fact wins; the cost is JSON-decoding instead of a typed
              read."
```

---

## Appendix D — One-off commands written in the chat

Not part of the pipeline's scripts. D10 and D12 are the exception to "one-off": they write the two
source manifests and are needed again on a re-run (Part 3, §10.2 steps 5 and 6). Copied from the
transcript.

### D1 — First shape dump of A1's JSON files (turn 6; output C3)

The chat called this one "badly written" at turn 10: it descends only into the first two keys of each object.

```bash
python - <<'PY'
import json, pathlib
root = pathlib.Path("/home/ec2-user/retracerx/data/manifest")

def shape(o, d=0, k="<root>"):
    pad = "  " * d
    if isinstance(o, dict):
        print(f"{pad}{k}: dict[{len(o)}] keys={list(o)[:8]}")
        if d < 2:
            for kk in list(o)[:2]:
                shape(o[kk], d+1, kk)
    elif isinstance(o, list):
        print(f"{pad}{k}: list[{len(o)}]")
        if o and d < 3:
            shape(o[0], d+1, f"{k}[0]")
    else:
        v = str(o)
        print(f"{pad}{k}: {type(o).__name__} = {v[:60]}")

for n in ("okg_manifest", "okg_dispute_audit", "a1_decisions"):
    print(f"\n===== {n}.json =====")
    shape(json.loads((root / f"{n}.json").read_text()))
PY
```

### D2 — Targeted dump of the four values needed (turn 10; output C4)

```bash
python - <<'PY'
import json, pathlib
root = pathlib.Path("/home/ec2-user/retracerx/data/manifest")
M = json.loads((root/"okg_manifest.json").read_text())
A = json.loads((root/"okg_dispute_audit.json").read_text())
D = json.loads((root/"a1_decisions.json").read_text())

def peek(name, o, n=2):
    print(f"\n===== {name} : {type(o).__name__} =====")
    if isinstance(o, list):
        print(f"len={len(o)}")
        print(json.dumps(o[:n], indent=2)[:1500])
    elif isinstance(o, dict):
        print(f"keys={list(o)[:12]}")
        print(json.dumps({k: o[k] for k in list(o)[:n]}, indent=2)[:1500])
    else:
        print(repr(o)[:500])

peek("manifest['files']", M["files"])
peek("audit['test1']", A["test1"])
peek("audit['test2']", A["test2"])
peek("decisions['source_tables']", D["source_tables"], n=5)
print("\ngraph_variant:", D.get("graph_variant"), "| dataset_version:", D.get("dataset_version"))
PY
```

### D3 — Is `properties` a string or a typed structure in the flat tables? (turn 12)

```bash
python -c "
import polars as pl
for f in ('nodes.parquet','edges.parquet'):
    p='data/okg_cache/doi_10_7910_DVN_IYNGEV/2.0/'+f
    print(f, pl.scan_parquet(p).collect_schema()['properties'])"
```

### D4 — Is the right `a2_common.py` on the box? (turn 16)

```bash
grep -c "unrecognised shape" scripts/a2_common.py     # must print 0
md5sum scripts/a2_common.py                           # 70c139726f95f2c2928d6bd36a0ba8c4
```

```bash
find ~/retracerx -name '__pycache__' -exec rm -rf {} +
python -c "import a2_common, sys; print(a2_common.__file__)"   # which copy is actually imported
```

The MD5 is for `a2_common.py` as it stood at turn 16; the file was edited again later.

### D5 — Check the field inventory before the long pass (turn 18; output C8)

```bash
python - <<'PY'
import json, pathlib
p = json.loads(pathlib.Path("data/manifest/a2_source_policy.json").read_text())
want = {"DRG": "inchi_key", "DIS": "umls_cui", "GEN": "symbol"}
for lb, key in want.items():
    f = p["nodes"][lb]["property_fields"]
    print(f"{lb}: {key} -> {f.get(key, '*** MISSING ***')}   ({len(f)} fields: {sorted(f)[:6]})")
print("\nDRG-DIS sources ->", p["edges"]["DRG-DIS"]["property_fields"].get("sources", "*** MISSING ***"))
PY
```

### D6 — Which side is right about the undirected labels: flat file, stratified files, or the census? (turn 28)

The user reported that this "doesn't run well as is" (turn 29); it was replaced by the script
`a2_diag_undirected.py`.

```bash
python - <<'PY'
import polars as pl, json, pathlib
man = json.loads(pathlib.Path("data/manifest/okg_manifest.json").read_text())["files"]

def prof(p):
    return (pl.scan_parquet(p).group_by("label")
            .agg(pl.col("undirected").all().alias("all_t"),
                 pl.col("undirected").any().alias("any_t"), pl.len().alias("n"))
            .collect())

flat = prof(man["edges.parquet"]["local_path"])
flat_true = set(flat.filter("all_t")["label"])
print(f"flat edges.parquet: {len(flat_true)} undirected labels")

rows = []
for name, meta in man.items():
    if name.startswith("edges/"):
        for r in prof(meta["local_path"]).iter_rows(named=True):
            rows.append({**r, "file": name})
st = pl.DataFrame(rows)
strat_true = set(st.filter("all_t")["label"])
print(f"stratified files : {len(strat_true)} undirected labels")
print("in flat only      :", sorted(flat_true - strat_true))
print("in stratified only:", sorted(strat_true - flat_true))
print("mixed within label:", sorted(st.filter(pl.col("any_t") & ~pl.col("all_t"))["label"]))

cen = json.loads(pathlib.Path("data/manifest/okg_census.json").read_text())
print("\ncensus undirected record:", json.dumps(
    {k: v for k, v in cen.items() if "undirected" in json.dumps(v)[:2000].lower()},
    indent=2)[:800])
PY
```

### D7 — Where do disease nodes keep their UMLS identifiers? (turn 28)

```bash
python - <<'PY'
import polars as pl, json
lf = pl.scan_parquet("data/canon/canon_nodes.parquet").filter(pl.col("label") == "DIS")
print(json.dumps(json.loads(lf.select("properties_json").head(1).collect().item()), indent=2)[:1500])
for f in ("concept_ids", "code", "concept_names", "xrefs"):
    cov = lf.select(
        (pl.col("properties_json").str.contains(f'"{f}"\\s*:\\s*(\\[[^]]|")').mean())
    ).collect().item()
    print(f"{f:14s} non-empty on DIS: {cov:.3f}" if cov is not None else f)
PY
```

### D8 — Is the missing drug key a ceiling or a gap? (turn 58)

No output of this command appears in the chat.

```python
import polars as pl
d = pl.scan_parquet("data/canon/canon_nodes.parquet").filter(pl.col("label") == "DRG")
print(d.select(
    pl.len().alias("drg"),
    pl.col("inchi_key").is_null().sum().alias("no_key"),
    (pl.col("inchi_key").is_null() &
     pl.col("properties_json").str.contains(r'"canonical_smiles"\s*:\s*"')).sum()
      .alias("no_key_but_has_smiles"),   # <- what RDKit could actually recover
).collect())
```

### D9 — List every drug property field from the recorded inventory (turn 60)

No output of this command appears in the chat.

```python
import json, pathlib
p = json.loads(pathlib.Path("data/manifest/a2_source_policy.json").read_text())
f = p["nodes"]["DRG"]["property_fields"]
print(f"DRG has {len(f)} fields:\n", sorted(f))
print("\nid-ish fields:", {k: v for k, v in f.items()
      if any(t in k.lower() for t in ("drugbank","db_id","accession","source","struct","cd_id","xref","chembl","rxnorm","unii","cas"))})
```

### D10 — Moving, hashing and pinning the repoDB download (turn 64)

From the laptop, then on the box:

```bash
shasum -a 256 ~/Downloads/full.csv                     # note this
scp ~/Downloads/full.csv ec2-user@<host>:~/retracerx/data/sources/repodb_full.csv
```

```bash
cd ~/retracerx/data/sources
sha256sum repodb_full.csv
```

The pin itself — writes `data/manifest/repodb_manifest.json`:

```bash
cd ~/retracerx && python - <<'PY'
import hashlib, json, pathlib, datetime
import polars as pl

p = pathlib.Path("data/sources/repodb_full.csv")
h = hashlib.sha256()
with p.open("rb") as fh:
    for b in iter(lambda: fh.read(1 << 20), b""):
        h.update(b)

df = pl.read_csv(p, infer_schema_length=10_000)
man = {
    "source": "repoDB",
    "url": "https://unmtid-shinyapps.net/shiny/repodb/",
    "download": "manual — Shiny 'Download the full repoDB Dataset' button, no direct URL",
    "license": "CC BY 4.0",
    # No version field exists in the file. These three lines are the pin.
    "fetched_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
    "sha256": h.hexdigest(),
    "bytes": p.stat().st_size,
    "rows": df.height,
    "columns": df.columns,
    # Rows are per-TRIAL (NCT column). A row count is not a pair count.
    "unique_drug_indication_pairs": df.select("drugbank_id", "ind_id").unique().height,
    "unique_drugbank_ids": df["drugbank_id"].n_unique(),
    "unique_ind_ids_umls_cui": df["ind_id"].n_unique(),
    "status_counts": {r["status"]: r["count"] for r in
                      df["status"].value_counts().sort("count", descending=True).to_dicts()},
    # From the repoDB release notes — record what it was built from, not just what it is.
    "upstream_versions_per_release_notes": {
        "drugcentral": "2022-08-22", "aact": "2022-09", "umls": "2022AA",
    },
    "note": "Paper figures (6,677/4,123/1,571, UMLS 2016AB) are the 2017 build and will NOT match.",
}
out = pathlib.Path("data/manifest/repodb_manifest.json")
out.write_text(json.dumps(man, indent=2) + "\n")
print(json.dumps(man, indent=2))
PY
```

### D11 — Reading the real version out of the Broad files (turn 68)

```bash
cd ~/retracerx/data/sources
grep -i -m1 'file_date' repo-sample-annotation-20240610.txt
grep -i -m1 'file_date' repurposing_drugs_20200324.txt
head -8 repo-sample-annotation-20240610.txt          # !Source / !File_date / !Table_name / !Restrictions
```

The user's reply (turn 69): "for sample:File_date	8/18/2025	 for drug information:File_date	8/18/2025".

### D12 — Pinning the two Broad files (turn 70, with the turn-72 fix applied)

Writes `data/manifest/broad_manifest.json`. As first given, `field()` did not strip the tab padding
of the header lines and the vintage check failed (C20); the corrected line, from turn 72, is the one
ending `.strip() if m else None`. The file paths are the chat's; the user's drug file was named
`repo-drug-annotation-20200324.txt` (C21).

```bash
cd ~/retracerx && python - <<'PY'
import hashlib, json, pathlib, datetime, re
import polars as pl

FILES = {
    "drug":   "data/sources/repurposing_drugs_20200324.txt",
    "sample": "data/sources/repo-sample-annotation-20240610.txt",
}
man = {"source": "Broad Drug Repurposing Hub",
       "url": "https://repo-hub.broadinstitute.org/repurposing",
       "fetched_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
       "pinning_note": "Broad refreshes content behind stable URLs: the filename date is when "
                       "the URL was created, NOT the content version. !File_date + sha256 are "
                       "the pin. (The DOI pins nothing (A1); the filename pins nothing (A4).)",
       "files": {}}

for kind, rel in FILES.items():
    p = pathlib.Path(rel)
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    hdr = [l.rstrip("\n") for l in p.read_text(errors="replace").splitlines() if l.startswith("!")]
    def field(name):
        m = [l for l in hdr if l.lower().startswith(f"!{name.lower()}")]
        return re.sub(rf"^!{name}\s*", "", m[0], flags=re.I).strip() if m else None
    df = pl.read_csv(p, separator="\t", comment_prefix="!", infer_schema_length=10_000,
                     truncate_ragged_lines=True)
    man["files"][kind] = {
        "local_path": rel, "filename": p.name, "sha256": h.hexdigest(),
        "bytes": p.stat().st_size, "rows": df.height, "columns": df.columns,
        "file_date": field("File_date"),          # <- the real version
        "restrictions": field("Restrictions"),    # verbatim; contradicts the page's CC-BY 4.0
    }

dates = {k: v["file_date"] for k, v in man["files"].items()}
if len(set(dates.values())) != 1:
    raise SystemExit(f"FATAL: the two Broad files are different vintages: {dates}. "
                     "They join on pert_iname; a mismatched pair drops drugs silently.")
man["file_date"] = next(iter(dates.values()))
pathlib.Path("data/manifest/broad_manifest.json").write_text(json.dumps(man, indent=2) + "\n")
print(json.dumps(man, indent=2))
PY
```


### D13 — Count the distinct (label, relation) pairs (turn 100; run by the user, output in C23)

```bash
python -c "
import json,collections
d=json.load(open('data/manifest/a2_integrity.json'))['edges_by_label_relation']
print('distinct (label,relation) pairs:', len(d))
print('per label:', collections.Counter(r['label'] for r in d).most_common(5))"
```

---

## Appendix E — Texts that exist only as chat messages, verbatim

### E1 — "Relationship TYPE for Neo4j — full record" (turn 104, verbatim)

This is the consolidated answer to the user's turn-103 request. It was not written to a file in
the chat. Its tags are the project's own: [V] verified, [I] inferred.

````markdown
# Relationship TYPE for Neo4j — full record

## Checks run and confirmed

- **[V] Two independent columns, different cardinalities.** 27 edge `label` values (endpoint-type pairs: `DRG-DIS`, `DIS-GEN`) and 36 distinct `relation` values (`INDICATION`, `TARGET`, `ASSOCIATED_WITH`). Confirmed against `census`; PyPI's "26 relations" is wrong (errata E2).
- **[V] 57 distinct (label, relation) pairs** — measured from `a2_integrity.json.edges_by_label_relation`. Not 27, not 36. This is the composite-TYPE count.
- **[V] The distribution is extremely skewed.** `DRG-GEN` 23 · `DRG-PHE` 5 · `DRG-DIS` 3 · `ANA-GEN` 2 · `DRG-DRG` 2 — the remaining ~22 labels are effectively 1:1 with their relation, so the composite adds nothing for most of the graph and everything for a handful.
- **[V] `DRG-GEN`'s 23 relations are the mechanism vocabulary** — `TARGET` 9,465, `ENZYME` 4,857, `TRANSPORTER` 2,764, `INHIBITOR` 845, `AGONIST` 499… across only 20,694 edges. These are exactly the distinctions retrieval paths traverse and faithfulness checks cite.
- **[V] Neither column alone identifies the leakage surface (G7).** It is **7 (label, relation) pairs / 79,949 edges**. `INDICATION` spans `DRG-DIS`, `DRG-PHE`, `DRG-BPO`; `DRG-DIS` spans `INDICATION`, `CONTRAINDICATION`, `OFF_LABEL_USE`. The pair is the unit of meaning.
- **[V] 13 labels are `undirected: true`, and every undirected pair is stored exactly once (G5/M1).** Direction is a property of the *label*, not the relation.
- **[V] A2 emits `label`, `relation`, `undirected` and `endpoint_key` on every edge**, plus `properties_json` verbatim — so no TYPE choice is foreclosed and a re-emit is always possible.

## Structural constraints (Neo4j)

- **A relationship has exactly ONE type.** Nodes take multiple labels; relationships do not. The how-to's `GEN;Node` trick has no relationship equivalent — so `label` and `relation` cannot both be types.
- **The how-to's CSV header picks `relation` and drops `label` entirely** (`:START_ID,:END_ID,relation:TYPE,properties`). `label` would be unrecoverable from the graph.
- **That breaks A7.** `removed_edge_ids.csv` is `(from, to, label, relation)`; without `label`, `MATCH ()-[:INDICATION]->()` silently spans three different label groups.
- **Hyphens require backticks.** `` MATCH ()-[:`DRG-DIS`]->() ``. Worse for a composite like `DRG-DIS/INDICATION`.
- **Neo4j always stores relationships directed.** The 13 undirected labels are stored one-way-only, so path queries must use `-[r]-` or silently miss half the graph — an A3 correctness issue independent of the TYPE choice.

## What the measurements imply

- **`relation` alone is insufficient** — loses the label distinction that defines leakage (G7).
- **`label` alone is insufficient** — collapses `INDICATION` and `CONTRAINDICATION` into one type.
- **Either single-column choice therefore requires the other as an indexed relationship property.**
- **57 is comfortably within Neo4j's usable range.** Type-count ergonomics degrade in the thousands, not the dozens — so the count no longer argues against composite.
- **Composite is the only form keeping both columns addressable in the type system** rather than demoting one to a filtered property.
- **[I] Index-hit vs scan-then-filter.** `MATCH ()-[:DRG_DIS__INDICATION]->()` uses the relationship-type index; `MATCH ()-[r:INDICATION]->() WHERE r.label='DRG-DIS'` scans then filters. On `DIS-GEN`'s 9.7M edges that difference is material.
- **A7's surface becomes 7 named types** — countable, deletable, and impossible to under-remove by forgetting a label.

## Recommended (not yet frozen)

- **Composite TYPE**, on the 57-pair count and the leakage argument.
- **Naming: `DRG_DIS__INDICATION`** — double underscore between the columns, single inside the label. No backticks, unambiguously reversible.
- **[I] Emit components as properties anyway** — `label`, `relation`, `undirected`, `endpoint_key` — so cross-group queries (`WHERE r.relation='INDICATION'`) don't require enumerating types.
- **[V] `undirected` must ship as a property.** Without it a Cypher author can't distinguish "genuinely directed" from "stored once, semantically symmetric," and will write `-[r]->` where `-[r]-` is required.

## Open — and this one comes first

- **Delete-vs-re-import decides whether composite is a preference or a requirement.** Re-importing the filtered set (the how-to's approach) means Cypher never has to express the leakage surface — the edges simply aren't there — leaving TYPE as pure query ergonomics. Deleting in place requires the 7 pairs to be nameable in Cypher, which makes composite close to mandatory.
- **Whether to also emit a shared `Node` label** (`GEN;Node`) so one uniqueness constraint replaces ten. Node-side, but the same CSV-emit step.
- **Freeze the choice in `a3_decisions.json`** with the 57 count as the warrant, in the A1.5 pattern.
````
