# M5 · The database, physically — four storage layers, one graph

> **ReTraceRx walkthrough, module 5 of 12.** Prev: [M4 · Leakage, circularity, holdouts](M04-leakage-circularity-holdouts.md) · Next: [M6 · The KGE baseline](M06-kge-baseline.md).

---

## Big picture

"The database" is not one thing. It's a **four-layer stack**, each layer holding the same graph in the form one consumer needs — and each deliberately *lacking* what the others hold. Knowing which layer owns what answers most "where do I look?" questions:

| layer | form | job | holds that others don't |
|---|---|---|---|
| 1 | `data/okg_cache/` (gitignored) | pinned upstream snapshot | the 41 raw files, checksummed |
| 2 | `data/canon/` Parquet (gitignored, rebuilt) | canonical clean layer | **provenance** (`sources_direct/indirect`), full `properties_json`, `endpoint_key` |
| 3 | Neo4j store (`neo4j/data/` bind, gitignored) | traversal runtime | indexes, composite relationship TYPEs, the `_Meta` marker |
| 4 | `data/kge_triples.tsv` (gitignored) | embedding training input | nothing extra — triples only, by design |

Layers 2–4 are pure functions of layer 1 plus the committed decisions/manifests — that's what "reproducible from pinned inputs" means concretely.

## Concept 1: composite relationship types — and the spelling schism

Neo4j can index a relationship *type* but the unit of meaning is the (label, relation) *pair* (M3). So each pair becomes a composite type: `DRG-GEN` + `TARGET` → **`DRG_GEN__TARGET`**. `a3_common.composite_type()` builds it and asserts the invariants that make it parseable back into its halves (no label contains `_`, no relation contains `__`). 57 types in the full variant, **50** in the filtered one.

Here's the schism: **Cypher syntax can't tolerate a hyphen in a type name**, so Neo4j uses the underscore form (`DRG_DIS__INDICATION`), while the KGE TSV — built straight from the canonical label — keeps the **hyphen** (`DRG-DIS__INDICATION`). Same pair, two spellings, and they must never be cross-used: the Neo4j spelling matches nothing in PyKEEN's vocabulary and vice versa, *silently*. The frozen rule (D-D2, D-C2) is **derive the string per-consumer** — from `d1_meta.json` for the KGE side, via `c0_config.to_neo4j_type()` for the graph side — never hardcode either literal. This schism is also why `a8_verify`'s G3 is vacuous (M4) and why D1 *derives* its relation name and asserts it's absent from the mechanism triples.

## Concept 2: the Neo4j store is a lean runtime, not a second copy

Deliberate omissions and conventions (decisions D12–D17):

- **No provenance, no `properties_json`, no descriptions in Neo4j.** Nodes carry `id, label, id_prefix, name, inchi_key, umls_cui, symbol`; relationships carry `label, relation, undirected, endpoint_key`. Sources are joined back from layer 2 when evidence is serialized (M7). This also keeps the import single-line-per-row fast.
- **One constraint instead of ten**: every node gets its own label *plus* a shared `:Node` label, and uniqueness is declared once on `(n:Node) REQUIRE n.id IS UNIQUE` — proven *enforcing* by a duplicate-insert probe inside a rolled-back transaction (gate G-A3-5b), not just declared.
- **Deliberately no relationship property indexes** (E20): Neo4j 5 requires a type on such an index, and within a composite type `r.relation` is constant — the index is degenerate. Multi-type queries use type disjunction `[r:A|B|C]`, which is index-backed.
- **Undirected edges are stored once**, in whichever orientation the source used. The query convention is therefore **always `-[r]-`**, never `-[r]->` — a directed pattern silently misses half the graph. Gate G-A3-8 verifies this behavior explicitly.
- **Filtering is re-import, not delete-in-place** (D12): the filtered variant is a fresh offline `neo4j-admin database import full` from filtered CSVs (the anti-join happens in Polars on `endpoint_key`), so the store is a pure function of sha256-pinned inputs. A **`(:_Meta {singleton:true})`** node records variant, expected counts, and checksums; `a3_verify.py` cross-checks it (and on the filtered variant, asserts all 7 leakage types return zero — the seven `01N51` "type does not exist" warnings *are* the pass condition, not errors).

Numbers for the filtered store: 190,531 nodes / **21,733,867** relationships / 50 types; import peaked at 549 MiB and took ~44 s (the "raise heap to 8G before import" advice was never needed — the importer runs offline with its own budget; 4G/4G heap/page-cache is sufficient for queries after).

## Concept 3: container operations — the footguns

The container is **stock `neo4j:5-community`** (server 5.26.28) with **APOC 5.26.28** in a **host plugins bind** (`neo4j/plugins/`). That configuration is the survivor of a recorded saga: APOC 5.26.**2** crashed against the image's baked-in GDS (`commons-lang3` clash, E-B5), and the original container kept plugins in the container layer, so recreating it *lost APOC* (E-B6). Operational rules, all learned the hard way:

- The entrypoint **chowns `neo4j/import/` and `neo4j/plugins/` to uid 7474 on every start** — reclaim ownership (`sudo chown -R "$(id -u):$(id -g)" …`) before writing to either. **Never chown `neo4j/data/`** — the database must own it.
- `NEO4J_AUTH` sets the password **only on an empty data volume**; recreating the container against existing data won't reset credentials (`neo4j`/`retracerx`).
- Stop with `docker stop -t 120` (the 10 s default can kill a checkpoint mid-flush). There's no restart policy: after a host reboot, `docker start retracerx-neo4j`.
- Connect as `bolt://localhost:7687`, **not** `neo4j://`. `scripts/neo4j_env.sh` wraps all of this: starts the container, waits for Bolt (via an inline Python heredoc — needs the `neo4j` driver in whatever `python` is active), exports `NEO4J_*`, and prints APOC version + type count (expect 50) + the `_Meta` properties. It warns ("!!!") but never fails — the hard checks live in the verify scripts.
- GDS projections report **190,532** nodes — the extra one is `_Meta` (recorded, E30). Not drift.

## Technical detail: layer schemas at a glance

**Layer 2 nodes**: `id` (verbatim), `label`, derived `id_prefix/local/norm`, `name`, promoted keys (`inchi_key`, `umls_cui`, `symbol`), `umls_cui_xrefs`, `properties_json`, `src_file/src_checksum`. **Layer 2 edges**: `from, to, label, relation, undirected, endpoint_key` (U+241F), `sources_direct` (always a list — there is no `provided_by`), `sources_indirect`, `properties_json`. Two provenance caveats recorded for anyone tempted to weight by source: `sources_indirect` is empty on the two largest mechanism families (`ANA-GEN` 8.8M, `DRG-DRG` 1.3M), and `description` is NULL on all 190,531 nodes — the display surface is `name`.

**Layer 4**: tab-separated `head  relation  tail`, no header, hyphen-spelled composite relations, single orientation (symmetry is handled at training time via PyKEEN inverse triples — M6), self-loops dropped: **21,728,106** rows.

## Files to read

1. `scripts/a3_common.py` — `composite_type()` / `parse_composite()` and the strict manifest reader `pick()`.
2. `scripts/a3_import.sh` — the offline import flow, variant handling, `_Meta` write.
3. `scripts/a3_verify.py` — G-A3-1…9; note the duplicate-insert probe and the undirected-pattern check.
4. `scripts/neo4j_env.sh` — the operational wrapper; compare its warnings to the verify script's hard gates.
5. `scripts/a8_emit_kge.py` — layer 4's producer, with Gates A/B.

## Discrepancy callouts

- 🔴 **`b4_rank.py` hardcodes the hyphen literal the config layer forbids.** `c0_config` (D-C2) rules that the indication-relation string is *derived per consumer, never hardcoded* — yet `b4_rank.py:118` falls back to the literal `"DRG-DIS__INDICATION"` when `d1_meta.json` is missing. It happens to be the correct spelling for the KGE side, so it works — but it's exactly the pattern the decision register outlaws, and it would mask a missing/renamed meta file instead of failing loudly.
- ⚠ **The A0-era container runbooks are superseded** (Phase B §C-5, recorded): the current container is a stock-image recreation with a host plugins bind; any instruction assuming the original container or baked plugins is out of date.
- ⚠ **E30 (recorded):** 190,532 vs 190,531 nodes is the `_Meta` marker, not drift — flagged so nobody "fixes" it.

---

*Next: [M6 · The KGE baseline (D1/D2)](M06-kge-baseline.md) — the floor the agent is measured against, split-aware training-data assembly, and the two kinds of "unscoreable".*
