# M5 · The database, physically — four stored copies of one graph, and which one to trust

> **ReTraceRx walkthrough, module 5 of 12.** Prev: [M4 · Leakage, circularity, holdouts](M04-leakage-circularity-holdouts.md) · Next: [M6 · The KGE baseline](M06-kge-baseline.md)

<!-- register-addition:start -->

> **Added 4 December 2026.** This module has been compared with the reconciled register in [docs/reconciliation/](../reconciliation/REGISTER.md). No statement below needed a correction, and 18 further points are listed in the last section, "Corrections and additions from the reconciled register". The text written on 14 November 2026 is unchanged.

<!-- register-addition:end -->

## The short version

"The database" in this project is four stored copies of the same graph, each shaped for one job. The downloaded files are the starting point, a cleaned set of tables is the copy every other copy is built from, the Neo4j graph database is the copy the retriever walks, and a plain three-column text file is the copy the baseline model trains on. When two copies disagree, the cleaned tables win, because they are the only copy that keeps where each fact came from.

Two naming decisions cause most of the confusion a newcomer will meet. First, every connection in the graph is named by a pair of things glued together (which two kinds of entity it joins, plus what the connection means). Second, that glued name is spelled with an underscore in Neo4j and with a hyphen in the training file. Mixing the two spellings does not raise an error. It quietly matches nothing.

None of the four copies is stored in this repository. What the repository holds is the scripts that build them and the small record files that describe exactly what was built.

## Words used in this module

- **Graph**: data stored as things and the connections between them, rather than as rows in a table.
- **Node**: one thing in the graph (one drug, one gene, one disease).
- **Edge** (Neo4j calls it a **relationship**): one connection between two nodes.
- **Node label**: the kind of thing a node is. This graph has ten, each a three-letter code such as `DRG` (drug), `DIS` (disease), `GEN` (gene).
- **Edge label**: which two kinds of node an edge joins, written as two codes with a hyphen, such as `DRG-GEN`.
- **Relation**: what the edge means, such as `TARGET` or `INDICATION` (an approved use of a drug for a disease).
- **Composite type**: the edge label and the relation glued into one name, such as `DRG_GEN__TARGET`.
- **Graph database**: software built to store a graph and answer "follow the connections" questions quickly. The one used here is **Neo4j**; its query language is called **Cypher**.
- **Parquet**: a compact file format for large tables.
- **Triple**: one edge written as three values: start node, connection name, end node.
- **Manifest**: a small record file listing what a step read and wrote, with counts and checksums.
- **Checksum (sha256)**: a fingerprint of a file. Two files with the same fingerprint are identical byte for byte.
- **Gate**: a check that stops the pipeline with an error if a count or condition is wrong.
- **Container**: a packaged, isolated copy of a program (here Neo4j) run by the tool Docker.
- **Bind mount**: a folder on the host machine that a container uses as if it were its own.

## 1. Why is there a graph database at all?

The central question the system asks is a path question: "starting from this disease, which drugs can I reach by following a gene?" Answering that from ordinary tables means joining a table of 21.7 million edges to itself for every step of the path. A graph database stores each node together with direct pointers to its neighbours, so following a connection is a lookup rather than a search through a table. That is the whole reason Neo4j is in the project.

Three parts of the system use it:

- **The retriever** ([M7](M07-retrieval-and-contract.md)) walks from a disease to candidate drugs.
- **The citation checker** ([M8](M08-agent-and-citations.md)) re-checks that an edge the agent cited really exists.
- **The reachability measurement** ([M4](M04-leakage-circularity-holdouts.md)) finds which drugs can no longer reach any disease.

Everything else, including building the exam, filtering the answer key and training the baseline model, is done on plain files without the database.

## 2. One graph, four stored forms

The same graph exists in four forms. Each later form is built from the earlier ones by a script, so each can be thrown away and rebuilt.

| # | Where it lives | What it is | What it is for | What only this copy has |
|---|---|---|---|---|
| 1 | `data/okg_cache/` | The 41 files downloaded from the OptimusKG 2.0 release, untouched | The fixed starting point | The original bytes, each with a recorded checksum |
| 2 | `data/canon/` (Parquet tables) | One cleaned node table and 27 edge tables, one per edge label | The copy everything else is built from | Where each edge came from (its sources), every original property, and the matching key used to remove edges safely |
| 3 | `neo4j/data/` (the Neo4j store) | The graph loaded into the database | Walking paths | Lookup structures for fast search, the composite type on every edge, and a marker saying which version is loaded |
| 4 | `data/kge_triples.tsv` | A three-column text file, one triple per line | Training the baseline model ([M6](M06-kge-baseline.md)) | Nothing extra, on purpose |

**Which copy is the source of truth.** Copy 2. Copies 3 and 4 are stripped-down extracts of it. In particular, copy 2 is the only place that records provenance (which upstream data source asserted each edge). When the system later shows evidence with its sources, it looks them up in copy 2, not in Neo4j.

**None of these four is in the repository.** All four paths are excluded from version control in [.gitignore](../../.gitignore), and none exists in a fresh clone. What is committed is the description of them: the checksums of the 41 downloaded files in [okg_manifest.json](../../data/manifest/okg_manifest.json), the measured counts in [a2_integrity.json](../../data/manifest/a2_integrity.json), and the expected size of the Neo4j store in [a3_manifest.json](../../data/manifest/a3_manifest.json). "Reproducible from pinned inputs" means exactly this: re-download the same 41 files, check their fingerprints against the manifest, and re-run the scripts.

**Two versions of copy 3 have existed.** Neo4j's free edition holds one database at a time, so only one version is loaded at once:

| Version | Nodes | Edges | Composite types | Used for |
|---|---|---|---|---|
| full | 190,531 | 21,813,816 | 57 | Early exploration, before the answer key was removed |
| filtered | 190,531 | 21,733,867 | 50 | Everything from retrieval onward |

The difference is the 79,949 answer-key edges removed in [M4](M04-leakage-circularity-holdouts.md). These counts are from [a3_manifest.json](../../data/manifest/a3_manifest.json). The same manifest records one side effect: 4,333 of the 16,766 drugs lose their last edge when the answer key is removed, leaving 12,433 drugs with at least one edge.

## 3. A connection's name is a pair glued together

Every edge in the source data carries two separate descriptions:

- the **edge label**, which says what kinds of node it joins (`DRG-DIS` is drug to disease), and
- the **relation**, which says what the connection means (`INDICATION`).

Neither one alone identifies a kind of connection. The project's own record gives two examples:

- The relation `INDICATION` appears under three different edge labels: drug to disease (57,601 edges), drug to phenotype, meaning an observable trait or symptom (1,027), and drug to biological process (62). Using the relation alone would treat these as one thing.
- The edge label `DRG-DIS` contains `INDICATION` and also `CONTRAINDICATION` (a condition where the drug must not be used). Using the label alone would merge "treats" with "must not be given for".

So the unit of meaning is the pair. Measured on the data there are 27 edge labels, 36 relations and 57 pairs that actually occur. The answer key in M4 is defined as 7 of these pairs.

Neo4j allows an edge exactly one type name. The project therefore glues the pair into a single name, the **composite type**: the edge label with its hyphen turned into an underscore, then two underscores, then the relation. `DRG-GEN` plus `TARGET` becomes `DRG_GEN__TARGET`.

For this to be safe, the glued name must be reversible (you can always split it back into the original pair) and must be a name Cypher accepts without special quoting. The script that builds the table of 57 names proves both before writing anything, and stops with an error otherwise:

- no edge label contains an underscore,
- no relation contains a double underscore,
- every glued name uses only letters, digits and underscores,
- splitting each name gives back exactly the pair it was built from,
- no two pairs produce the same name.

After the 7 answer-key pairs are removed, 50 composite types remain, covering 25 edge labels and 33 distinct relations. The "50" is used as a quick identity check all through the project: a database that reports 57 types is the unfiltered one.

## 4. The same pair is spelled two ways

The hyphen in an edge label such as `DRG-DIS` is the problem. In Cypher, an edge type is written inside a pattern like `-[:TYPE]->`, where hyphens are part of the arrow. A type name containing a hyphen would have to be wrapped in backticks every time it is used, so the Neo4j copy replaces the hyphen with an underscore.

The training file (copy 4) is built by a different script that simply joins the original edge label and relation with two underscores, leaving the hyphen in place. The result is two spellings of one pair:

| Where | Spelling of "drug to disease, indication" |
|---|---|
| Source data and copy 2 | two separate columns: `DRG-DIS` and `INDICATION` |
| Neo4j (copy 3) | `DRG_DIS__INDICATION` |
| Training file (copy 4) and the baseline model | `DRG-DIS__INDICATION` |

**What goes wrong if you mix them.** Nothing visible. Asking Neo4j for edges of type `DRG-DIS__INDICATION`, or asking the baseline model to score the relation `DRG_DIS__INDICATION`, is a request for a name that does not exist in that system. Depending on the call you get an empty result or a lookup failure far from the cause. An empty result is the dangerous case, because "no edges of this type" is also the correct answer in the filtered graph. A check written with the wrong spelling therefore always passes. One of the project's own checks has exactly this flaw (see the last section).

**The rule the project adopted.** Never type either spelling into code. Derive it for the system you are talking to:

- For the baseline model, read the string from the file `d1_meta.json` that the training-data step writes ([M6](M06-kge-baseline.md)).
- For Neo4j, convert that string by replacing the hyphen with an underscore, using `to_neo4j_type()` in [c0_config.py](../../scripts/c0_config.py#L83-L94).

Only the edge-label half differs. The relation half (`INDICATION`) is identical in both.

## 5. What the Neo4j copy leaves out, and the habits that follow

The Neo4j copy is deliberately thin. It is built for walking, not for looking things up in detail.

**What each node carries**: its identifier, its label, a name, and four fields used for matching against outside data (an identifier prefix, a chemical structure key for drugs, a medical vocabulary code for diseases, a gene symbol).

**What each edge carries**: the edge label, the relation, a true/false flag saying whether the edge has a direction, and the matching key described below.

**What is left behind in copy 2**: the sources of each edge, the full original properties, and descriptions. Three consequences are worth knowing:

- To show where an edge came from, the system joins back to copy 2. Sources are complete for "direct" sources on every edge label, but the "indirect" source list is empty for two very large groups, anatomy-to-gene edges (8.8 million) and drug-to-drug edges (1.3 million), and nearly empty (0.26%) for the largest group, disease-to-gene edges (9.7 million). Anyone tempted to weight evidence by indirect sources should read these figures in [a2_integrity.json](../../data/manifest/a2_integrity.json) first.
- The `description` field is empty on all 190,531 nodes in the source data, according to the Phase A STATUS record. The text shown to users is the `name` field.
- Keeping long free-text fields out of the import is also what lets the import run in under a minute.

**One uniqueness rule instead of ten.** A database constraint is a rule the database enforces on every write. Here the rule is "no two nodes share an identifier". Because a constraint attaches to one node label, and there are ten labels, every node is given a second, shared label called `Node`, and the rule is declared once on that. A constraint declared on a label or field that does not exist is accepted by Neo4j and enforces nothing, so the check script does not just look for the rule. It tries to insert a duplicate inside a transaction that is always cancelled, and passes only if the database refuses.

**No lookup structures on edge properties.** Neo4j 5 requires such a structure to name one edge type, and within one composite type the relation is always the same value, so it would be pointless. To ask for "all indication edges regardless of what they join", list the composite types, as in `[r:DRG_DIS__INDICATION|DRG_PHE__INDICATION]`. Neo4j keeps a built-in lookup by type that makes this fast.

**Symmetric edges are stored once, so never write an arrowhead by default.** Neo4j stores every edge with a direction. Of the 27 edge labels, 13 describe connections that have no real direction ("gene is associated with disease" is the same statement from either end). Each such edge is stored once, in whichever direction the source file happened to list it. A query that insists on a direction, written `-[r]->`, finds such an edge from one end and silently misses it from the other. The house rule is to write `-[r]-` with no arrowhead. The check script demonstrates this on a real edge: the reversed directed pattern must match nothing and the undirected pattern must match. Two of the 13 undirected labels (drug to disease, drug to biological process) consist entirely of answer-key edges, so 11 of them still have edges in the filtered graph.

**Filtering means rebuilding, not deleting.** To produce the filtered version, the project does not delete 79,949 edges from a running database. It filters the tables of copy 2, writes a fresh set of import files, and builds the database again from nothing. The reasons recorded:

- The filter runs where its safety was measured. An undirected edge might be listed drug-first in one file and disease-first in another, so matching on the two endpoint columns as written would miss some. Copy 2 gives every edge an **endpoint key**: the two node identifiers joined by an unusual separator character (Unicode U+241F), sorted first when the edge is undirected, so both orderings give the same key. The removal matches on this key together with the relation.
- The database becomes a pure result of fingerprinted inputs. The manifest fully describes it.
- Deleting does not shrink Neo4j's files, so file size could not be used to tell the versions apart.

**A marker node says which version is loaded.** Since nothing else inside the database says "this is the filtered one", the build writes a single special node labelled `_Meta` carrying the version name, the expected node, edge and type counts, and the checksum of the edge file that was imported. The check script refuses to pass unless the marker agrees with what it counts. The marker does not carry the shared `Node` label, so it never appears in a path.

**Size and speed.** According to the Phase A STATUS record, the filtered import produced 190,531 nodes, 21,733,867 edges and 87,689,669 stored property values, used at most 549 MiB of memory, and finished in about 44 seconds. The import logs are not in the repository, so the memory and time figures cannot be re-read here; the node, edge and type counts match the committed manifest.

## 6. Running the Neo4j container: what trips people up

The facts in this section come from the Phase A and Phase B STATUS records and from [neo4j_env.sh](../../scripts/neo4j_env.sh). No database can be started in the environment where this walkthrough was checked, so they are reported, not re-tested.

**What is running.** A container named `retracerx-neo4j`, made from the stock image `neo4j:5-community` (server version 5.26.28), login `neo4j` / `retracerx`. Three host folders are bind-mounted into it: `neo4j/data` (the database files), `neo4j/import` (the files to load) and `neo4j/plugins` (add-ons).

**Two add-ons matter.** A plugin is an add-on library loaded by the database. **APOC** supplies the path-expansion procedure the retriever calls. **GDS** (Graph Data Science) supplies the "which nodes are connected at all" algorithm used for the reachability measurement in M4. The working combination is APOC 5.26.28 as a file in the host `neo4j/plugins` folder. This is the result of two recorded failures: APOC 5.26.2 crashed against a library bundled with GDS, and the original container kept its plugins inside the container itself, so recreating the container lost them.

**The rules, each learned from a failure:**

- **Reclaim `neo4j/import` and `neo4j/plugins` before writing to them.** Each time the container starts, it changes the owner of these folders to its own internal user (numeric id 7474). The host user can then no longer write there. Fix with `sudo chown -R "$(id -u):$(id -g)" neo4j/import` (and the same for `neo4j/plugins`). The import-file script tests for this in its first second so that it does not fail after a long run.
- **Never change the owner of `neo4j/data`.** The database must own its own files or it will not start.
- **The password is set only once.** The `NEO4J_AUTH` setting takes effect only when the data folder is empty. Recreating the container on top of existing data does not reset the password.
- **Start it yourself after a reboot.** The container has no automatic restart: `docker start retracerx-neo4j`.
- **Stop it patiently.** Use `docker stop -t 120 retracerx-neo4j`. The default wait of 10 seconds can interrupt the database while it is writing its state to disk.
- **Connect with `bolt://localhost:7687`**, not an address starting `neo4j://`. Bolt is Neo4j's own network protocol.
- **Expect 190,532 nodes from the GDS tool, not 190,531.** The extra one is the `_Meta` marker.

**The session helper.** `source scripts/neo4j_env.sh` starts the container if needed, waits up to about two minutes for it to answer, sets the connection settings as environment variables, and prints the APOC version, the number of edge types (it expects 50) and the marker's contents. It prints a line starting `!!!` if APOC is missing or the type count is not 50. It only warns. It never stops your session, so read its output.

## How the code does it

Building the Neo4j copy is three steps: write the import files, load them, check the result.

**Step 1: write the import files** ([a3_emit_csvs.py](../../scripts/a3_emit_csvs.py)).

- It reads every expected count from the manifests and cross-checks them against each other before touching data. No count is typed into the script ([lines 60-162](../../scripts/a3_emit_csvs.py#L60-L162)).
- `build_type_table()` builds the 57 composite names and runs the five safety checks from section 3 ([lines 168-202](../../scripts/a3_emit_csvs.py#L168-L202)). The naming function itself, `composite_type()`, and its reverse, `parse_composite()`, are in [a3_common.py](../../scripts/a3_common.py#L175-L184).
- `emit_nodes()` writes one row per node and adds the shared `Node` label ([line 263](../../scripts/a3_emit_csvs.py#L263)).
- `load_removed()` reads the list of answer-key edges and refuses to continue if the endpoint key column is missing or if the drug-to-disease label is not removed in full ([lines 279-323](../../scripts/a3_emit_csvs.py#L279-L323)).
- `emit_edges()` removes those edges by matching on endpoint key plus relation, and first confirms that every removal key matches a real edge ([lines 345-365](../../scripts/a3_emit_csvs.py#L345-L365)). The endpoint key itself is built in [a2_canon_edges.py](../../scripts/a2_canon_edges.py#L131-L137).
- `write_meta_cypher()` writes the marker node's contents ([lines 430-448](../../scripts/a3_emit_csvs.py#L430-L448)).

**Step 2: load** ([a3_import.sh](../../scripts/a3_import.sh)). The script stops the database, runs Neo4j's offline bulk loader in a throwaway container against the same folders ([lines 75-84](../../scripts/a3_import.sh#L75-L84)), restarts the database, applies the uniqueness rule and the node lookup structures from [a3_constraints.cypher](../../scripts/a3_constraints.cypher), writes the marker, and runs the check. The word `full` in the loader command means "build from scratch"; it is unrelated to the full-versus-filtered version, which must always be passed explicitly with `--variant`.

**Step 3: check** ([a3_verify.py](../../scripts/a3_verify.py)). Eight checks run on the full version and ten on the filtered one:

| Check | What it proves | Lines |
|---|---|---|
| G-A3-1, 2, 3 | Node, edge and type counts equal the manifest | [78-89](../../scripts/a3_verify.py#L78-L89) |
| G-A3-4 | No type name needs backticks | [91-93](../../scripts/a3_verify.py#L91-L93) |
| G-A3-5a, 5b | The uniqueness rule exists and rejects a real duplicate | [95-114](../../scripts/a3_verify.py#L95-L114) |
| G-A3-6, 7 (filtered only) | All 7 answer-key types are empty and no drug-to-disease type exists | [116-132](../../scripts/a3_verify.py#L116-L132) |
| G-A3-8 | An undirected edge is found only by the pattern with no arrowhead | [134-150](../../scripts/a3_verify.py#L134-L150) |
| G-A3-9 | The marker agrees with the measured counts and the edge-file checksum | [152-164](../../scripts/a3_verify.py#L152-L164) |

The Phase A STATUS notes that on the filtered version Neo4j prints seven warnings saying a relationship type does not exist while G-A3-6 runs. Those warnings are the expected outcome, because the query asks for types that were removed.

**Copy 4, the training file** ([a8_emit_kge.py](../../scripts/a8_emit_kge.py)). It repeats the same removal on copy 2 and must reproduce 21,733,867 edges exactly (Gate A, [lines 53-58](../../scripts/a8_emit_kge.py#L53-L58)). It builds the hyphen-spelled name by joining label and relation ([line 62](../../scripts/a8_emit_kge.py#L62)) and must find exactly 50 distinct names (Gate B, [lines 66-71](../../scripts/a8_emit_kge.py#L66-L71)). It then drops 5,761 self-loops (edges from a node to itself, which would give a model free correct answers) and writes 21,728,106 lines with no header. Undirected edges are written once; [M6](M06-kge-baseline.md) explains how the model learns both directions. All four counts are recorded in [a8_decisions.json](../../data/manifest/a8_decisions.json).

**The columns of copy 2**, for reference (from the Phase A STATUS record and the script headers; the tables themselves are not in the repository):

- Nodes: `id` (never altered), `label`, three derived identifier fields, `name`, `description` (always empty), the promoted matching fields (`inchi_key`, `umls_cui`, `symbol`), two lists of cross-references, the complete original properties as text, and which source file the row came from.
- Edges: `from`, `to`, `label`, `relation`, `undirected`, `endpoint_key`, `sources_direct`, `sources_indirect` (both lists), the complete original properties, and the source file.

## Files to read, in order

1. [a3_decisions.json](../../data/manifest/a3_decisions.json): the design choices of this module, each with its written reason. The best single file to read.
2. [a3_common.py](../../scripts/a3_common.py#L169-L184): the composite naming function and its reverse.
3. [a3_emit_csvs.py](../../scripts/a3_emit_csvs.py#L168-L202): the safety checks on the names, then `load_removed()` and `emit_edges()`.
4. [a3_import.sh](../../scripts/a3_import.sh): the load sequence end to end.
5. [a3_verify.py](../../scripts/a3_verify.py): the ten checks, especially the duplicate-insert test and the undirected test.
6. [a3_manifest.json](../../data/manifest/a3_manifest.json): what each version of the store is expected to contain.
7. [a8_emit_kge.py](../../scripts/a8_emit_kge.py): how the training file is produced, and where the hyphen spelling comes from.
8. [neo4j_env.sh](../../scripts/neo4j_env.sh): the session helper. Compare its warnings with the hard checks in `a3_verify.py`.

## Discrepancies and traps

Two marks are used. ⚠ means the project's own STATUS documents already record the issue. 🔴 means this walkthrough found it and it is recorded nowhere else.

- 🔴 **A script types in the spelling that the project's rule says must never be typed in.** The header of [c0_config.py](../../scripts/c0_config.py#L18-L20) states that neither spelling may be hardcoded. [b4_rank.py line 118](../../scripts/b4_rank.py#L118-L123) sets the relation to the literal `"DRG-DIS__INDICATION"` and only replaces it if `d1_meta.json` exists and has the key. The literal is the correct spelling for the model, so results are unaffected today, but a missing or renamed `d1_meta.json` is hidden instead of reported. Two more literals exist: [e0_config.py line 49](../../scripts/e0_config.py#L49) (underscore spelling, used to probe Neo4j) and [c0_preflight.py line 134](../../scripts/c0_preflight.py#L134) (hyphen spelling, used as the expected value in a check). Both are correct for the system they address. This is M12 register item C5. Checked by searching all scripts for both spellings.
- 🔴 **One check uses the wrong spelling and can never fail.** [a8_verify.py line 19](../../scripts/a8_verify.py#L19) counts lines in the training file whose relation starts with `DRG_DIS__` (underscore). The training file uses the hyphen spelling, so the count is zero whether or not answer-key edges are present. The real protection is Gate A and Gate B in `a8_emit_kge.py` and a separate assertion in the next phase. This is M12 register item C4, covered in [M4](M04-leakage-circularity-holdouts.md); it is repeated here because it is the clearest example of section 4.
- 🔴 **The conversion between spellings is written in four separate places.** The comment in [a3_common.py](../../scripts/a3_common.py#L169-L170) says the naming lives in one place so that users of it cannot drift apart. That holds inside this stage. Later stages each carry their own one-line conversion: [c0_config.py line 94](../../scripts/c0_config.py#L94), [b5_serialize.py line 50](../../scripts/b5_serialize.py#L50), [a7_verify.py line 42](../../scripts/a7_verify.py#L42), and the inline join in [a8_emit_kge.py line 62](../../scripts/a8_emit_kge.py#L62). They agree today. A change to the naming scheme would have to be made in all of them. Listed in the [M12 register](M12-register-and-extensions.md).
- 🔴 **The README says the session helper "asserts" the filtered version; it only prints warnings.** [README.md line 90](../../README.md#L90) says `neo4j_env.sh` asserts APOC and the filtered variant and that "a leakage edge type must return 0". The script counts edge types and compares with 50; it does not query any answer-key type, and on a mismatch it prints a `!!!` line and carries on ([lines 40-64](../../scripts/neo4j_env.sh#L40-L64)). Because the file is meant to be run with `source`, even its "database did not start" exit code does not stop the shell. The check that actually queries the seven answer-key types is G-A3-6 in `a3_verify.py`. Someone relying on the README could run retrieval against the unfiltered graph and see only a warning line. Listed in the [M12 register](M12-register-and-extensions.md).
- 🔴 **The helper's advice for a missing APOC is not the recorded working setup.** If APOC is missing, [neo4j_env.sh lines 58-60](../../scripts/neo4j_env.sh#L58-L60) tells you to recreate the container with the setting `NEO4J_PLUGINS='["apoc"]'`, which asks the image to fetch APOC itself. The Phase B STATUS records the working arrangement as a specific APOC 5.26.28 file placed in the host `neo4j/plugins` folder, adopted after a different APOC version crashed. Follow the STATUS record, not the hint. Listed in the [M12 register](M12-register-and-extensions.md).
- 🔴 **A record file does not hold what the STATUS says it holds.** The Phase A STATUS says the list of 13 undirected edge labels and their counts after filtering are recorded in `a8_decisions.json` for the model-training phase to refer to. [a8_decisions.json](../../data/manifest/a8_decisions.json) contains the three choices, four counts and one note; no label list. The list of 13 is in [a2_integrity.json](../../data/manifest/a2_integrity.json) under `undirected_labels`, and it describes the unfiltered graph. Listed in the [M12 register](M12-register-and-extensions.md).
- ⚠ **Early container instructions are out of date.** The Phase B STATUS records that the container was recreated from the stock image with plugins in a host folder. Any instruction that assumes the original container, or plugins stored inside it, no longer applies. The advice to raise Neo4j's memory settings to 8 GB before importing was also withdrawn: the offline loader has its own memory budget.
- ⚠ **190,532 versus 190,531 nodes is not an error.** The extra node is the `_Meta` marker (Phase A erratum E30).
- ⚠ **[a3_import.sh line 70](../../scripts/a3_import.sh#L70) stops the database with the default 10-second wait**, not the 120 seconds the STATUS recommends. This is harmless at that point, because the next command overwrites the whole store, but do not copy the line for an ordinary shutdown.

## Where this is recorded

| Statement | ID | Document |
|---|---|---|
| The filtered version is produced by re-importing, not deleting | D12 | [Phase A STATUS](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| Edge type is the composite of label and relation; 57 types | D13 | [Phase A STATUS](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| Shared `Node` label with one uniqueness rule | D14 | [Phase A STATUS](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| Neo4j carries no sources, full properties or descriptions | D15 | [Phase A STATUS](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| Query with no arrowhead by default | D16 | [Phase A STATUS](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| No lookup structures on edge properties | D17, E20 | [Phase A STATUS](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| Endpoint key on every edge, sorted when undirected | D6 | [Phase A STATUS](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| 13 undirected edge labels, not 12 | E1 | [Phase A STATUS](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| `description` is empty on every node | E4 | [Phase A STATUS](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| The whole drug-to-disease label is answer key | E3 | [Phase A STATUS](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| 4,333 drugs lose their last edge after filtering | E27 | [Phase A STATUS](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| Training file uses the composite name, one direction, no self-loops | D-A8-1, D-A8-2, D-A8-3 | [Phase A STATUS](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| 21,733,867 is the edge count before self-loops are dropped; 21,728,106 is the file | section C-1 | [Phase A STATUS](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| 190,532 nodes in the GDS tool is the marker node | E30 | [Phase A STATUS](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| Container facts, folder ownership, password, stop timeout | section 2 | [Phase A STATUS](../status/RETRACERX_PHASE_A_STATUS_COMPLETED.md) |
| Hyphen spelling for the model, underscore for Neo4j; derive, never type in | D-D2, section C-D2 | [Phase D STATUS](../status/RETRACERX_PHASE_D_STATUS_COMPLETED.md) |
| Same rule restated for the agent's configuration | D-C2 | [Phase C STATUS](../status/RETRACERX_PHASE_C_STATUS_COMPLETED.md) |
| Same rule met again in ranking | E-B10 | [Phase B STATUS](../status/RETRACERX_PHASE_B_STATUS_COMPLETED.md) |
| APOC version crash and its fix | E-B5 | [Phase B STATUS](../status/RETRACERX_PHASE_B_STATUS_COMPLETED.md) |
| Plugins were inside the container and were lost; now a host folder | E-B6, D-B23 | [Phase B STATUS](../status/RETRACERX_PHASE_B_STATUS_COMPLETED.md) |
| Early container instructions superseded | section C-5 | [Phase B STATUS](../status/RETRACERX_PHASE_B_STATUS_COMPLETED.md) |

<!-- register-addition:start -->

## Corrections and additions from the reconciled register (added 4 December 2026)

This section was added after the module was written. Nothing above it has been removed or reworded. Where a statement above needed a correction, a note beginning "Correction added" stands directly below the paragraph, list or table that holds it. The source is the reconciled register in [docs/reconciliation/](../reconciliation/REGISTER.md): a list of 397 checked points, made by comparing the records of the chats in which the project was built with the code, the stored files and this walkthrough. Each point has an identifier such as R-A7-01, which links to the full entry and its evidence.

### Points this module did not have

Each line is the title of a register entry that is still open, which means the problem is still in the repository or could not be ruled out without running the project. Three marks say where the point was first written down: ⚠ in the project's own STATUS documents; 💬 in the chat records; 🔴 nowhere, it was found while the register was being built. "Stops or misleads a re-run" means that someone rebuilding the project from a fresh copy would be halted, or would get a different result without being told.

**Belongs with section 2, "One graph, four stored forms"**

- 💬 The ignore file has duplicate lines from repeated appends; they are harmless, and it also hides the run logs. ([R-A0-06](../reconciliation/register/A0.md#r-a0-06))

**Belongs with section 5, "What the Neo4j copy leaves out, and the habits that follow"**

- 💬 The index script still builds an index on a node field that is empty for four nodes in ten. ([R-A3-12](../reconciliation/register/A3.md#r-a3-12))
- 💬 The import time is given as 49 seconds in the status document and 52 seconds in the only visible output. ([R-A3-18](../reconciliation/register/A3.md#r-a3-18))
- ⚠ The filtered emit needs a hand command first and the node file left by the full import. ([R-A7-15](../reconciliation/register/A7.md#r-a7-15))

**Belongs with section 6, "Running the Neo4j container: what trips people up"**

- 💬 The status document's cause for the failed add-on install does not fit the evidence, which points to a version mismatch. *Stops or misleads a re-run.* ([R-B-07](../reconciliation/register/B.md#r-b-07))
- 💬 The import uses a database image name that can point to a newer version on another day. ([R-A3-05](../reconciliation/register/A3.md#r-a3-05))
- 💬 The final container set-up drops the add-on that the Phase A reachability script needs. ([R-B-08](../reconciliation/register/B.md#r-b-08))

**Belongs with no single section**

- 💬 Phase B status document says A0 bound a logs folder to the container; A0 bound only two folders. ([R-A0-03](../reconciliation/register/A0.md#r-a0-03))
- 💬 The import script's 'verification FAILED' message can never be printed. ([R-A3-09](../reconciliation/register/A3.md#r-a3-09))
- 💬 Two A3 scripts still call the 982 off-main-body drugs 'edgeless', which the same chat disproved. ([R-A3-13](../reconciliation/register/A3.md#r-a3-13))
- 💬 The A3 decisions file keeps three reasons the chat later overturned, and lists five marker fields where eight are written. ([R-A3-14](../reconciliation/register/A3.md#r-a3-14))
- 🔴 The stored export manifest no longer holds the node file's statistics, because the later partial re-run overwrote them. ([R-A3-15](../reconciliation/register/A3.md#r-a3-15))
- 💬 The runbook, the handover and the known-issues document written in the chats are not in the repository. ([R-A3-17](../reconciliation/register/A3.md#r-a3-17))
- 💬 The measurements behind four A3 corrections were made with one-off commands that no script repeats. ([R-A3-20](../reconciliation/register/A3.md#r-a3-20))
- 💬 The last version of the import script never ran in the A3 chat; its later run left no output. ([R-A3-21](../reconciliation/register/A3.md#r-a3-21))
- 💬 The record file of the training file holds no fingerprints of the 27 edge tables it was built from. ([R-A8-05](../reconciliation/register/A8.md#r-a8-05))
- 💬 Edges from a node to itself were dropped without looking at their kinds, and identifiers were never checked for tab characters. ([R-A8-22](../reconciliation/register/A8.md#r-a8-22))
- 💬 The A8 decisions and corrections use their own numbering, and the correction numbers repeat in the other status documents. ([R-A8x-04](../reconciliation/register/A8x.md#r-a8x-04))

<!-- register-addition:end -->

---
*Re-checked on 2026-11-14 against commit `57edc92`, the files under `data/` and `artifacts/`, and the four STATUS documents in `docs/status/`.*

*Next: [M6 · The KGE baseline (D1/D2)](M06-kge-baseline.md) — the non-LLM model the agent is measured against, what it is allowed to learn from, and why it cannot score what it never saw.*
