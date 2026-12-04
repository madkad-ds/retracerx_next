# ReTraceRx — Conversation record: Phase B (Graph-RAG retrieval) — Part 9 of 12: evidence — one-off commands

Word-for-word material for the Phase B conversation record (Parts 1 to 5). Nothing here is new
analysis, and everything is reproduced as the chat left it.

## Appendix D — One-off commands

Commands the replies gave for the user to run on the box, in turn order. They are not scripts of
the repository. Each block is a code block of the reply named, unchanged. "Output" names the paste
that shows the command was run; where no paste is named, the chat does not show whether it was run.

The working order for a fresh machine is in Part 5, §10.2 — not here. D5–D13 are the commands of
the database detour (Part 4, §8.2), of which only the last set led to a running server with APOC.

Two commands of replies that are not reproduced stand in the pastes as the user ran them: the
listing of the composite types (turn 61, in App. C19) and the print of one path object (turn 97,
in App. C33).

### D1 — Session lines (turns 1 and 37)

As given at turn 1, before the database was needed:

```bash
export PATH="$HOME/.local/bin:$PATH"
source .venv-data/bin/activate            # Python 3.12.13, torch 2.13.0+CUDA13 already inside
source scripts/okg_env.sh
export PYTHONPATH="$PWD/scripts"
```

As given at turn 37, with the new `scripts/neo4j_env.sh`:

```bash
export PATH="$HOME/.local/bin:$PATH"
source .venv-data/bin/activate
source scripts/okg_env.sh
export PYTHONPATH="$PWD/scripts"
source scripts/neo4j_env.sh      # starts container, waits for Bolt, exports NEO4J_*, sanity-pings
```

### D2 — B0 and B1: place, run, validate (turn 1)

Output: App. C2 (the B1 line), App. C4 (all).

```bash
mv b0_env_phaseB.sh scripts/ && chmod +x scripts/b0_env_phaseB.sh
mv b1_build_link_dict.py scripts/
bash   scripts/b0_env_phaseB.sh
python scripts/b1_build_link_dict.py
```

```bash
python - <<'PY'
import polars as pl, json
d = pl.read_parquet("data/retrieval/link_dict_disease.parquet")
print(d.height, "surface rows;", d.select("graph_id").n_unique(), "distinct nodes")
print(d.filter(pl.col("surface_norm")=="type 2 diabetes"))   # sanity spot-check
print(json.load(open("data/retrieval/b1_link_dict_stats.json")))
PY
```

### D3 — B2: run order (turn 29)

Output of the second line: App. C5; of the third: App. C6. No output of the first is in the chat.

```bash
python scripts/b2_build_index.py
python scripts/b2_link.py --selftest --debug
python scripts/b2_link.py "chronic kidney disease"
```

### D4 — B3: run order, and the config file as first described (turn 35)

Discover the types. Output: App. C17, then C18.

```bash
python scripts/b3_discover_types.py
```

The file `data/retrieval/b3_metapath.json` as the reply first described it — with relation names.
It was never made in this form; the file written at turn 63 lists composite types (App. A6).

```json
{"mech_relations": ["<real drug-gene relation>", "<real gene-disease relation>", "..."],
 "min_level": 2, "max_level": 3, "limit": 500, "timeout_s": 30}
```

Compute the hubs. Output: App. C20.

```bash
python scripts/b3_compute_hubs.py
```

Retrieve. Output, of the form with `--show 5` that the reply of turn 65 gave (App. E12): App. C21,
later C24.

```bash
python scripts/b3_retrieve.py MONDO_0005148          # type 2 diabetes
# or chain from the linker:
python scripts/b3_retrieve.py "$(python scripts/b2_link.py 'type 2 diabetes' | python -c 'import sys,json;print(json.load(sys.stdin)["graph_id"])')"
```

### D5 — APOC by copying the jar into the container (turn 39)

Output: App. C8 — the server did not come back.

```bash
# 1. confirm version
docker exec retracerx-neo4j neo4j --version          # -> 5.26.28

# 2. download APOC CORE matching major.minor (5.26.x; patch need not match).
#    Grab the latest 5.26.* tag from https://github.com/neo4j/apoc/releases
APOC_VER=5.26.2                                       # <-- set to the newest 5.26.x
curl -fL -o /tmp/apoc-core.jar \
  "https://github.com/neo4j/apoc/releases/download/${APOC_VER}/apoc-${APOC_VER}-core.jar"

# 3. drop it into the container's plugins dir
docker cp /tmp/apoc-core.jar retracerx-neo4j:/var/lib/neo4j/plugins/apoc-core.jar

# 4. graceful restart (your -t 120 convention)
docker restart -t 120 retracerx-neo4j
```

```bash
source scripts/neo4j_env.sh
```

### D6 — Look at the logs; take the jar out; list the releases; relax a check (turn 41)

Look first. Output: App. C9.

```bash
docker ps -a -f name=retracerx-neo4j          # is it Up, Restarting, or Exited?
docker logs --tail 60 retracerx-neo4j         # the real reason is here
```

Remove the jar and restart, to see whether the jar is the cause.

```bash
docker exec retracerx-neo4j rm -f /var/lib/neo4j/plugins/apoc-core.jar
docker restart -t 120 retracerx-neo4j
sleep 20 && docker logs --tail 20 retracerx-neo4j
```

List the APOC releases of the 5.26 line, to take the newest.

```bash
curl -s https://api.github.com/repos/neo4j/apoc/releases \
  | grep -o '"tag_name": "5\.26\.[0-9]*"' | head
```

For the case that a jar of the matching version still stops the start.

```bash
docker exec retracerx-neo4j bash -c \
  'echo "dbms.security.procedures.allowlist=apoc.*" >> /var/lib/neo4j/conf/neo4j.conf'
# and if logs mention a version check:
docker exec retracerx-neo4j bash -c \
  'echo "apoc.version.check.enabled=false" >> /var/lib/neo4j/conf/neo4j.conf'   # only if that property appears in the error
docker restart -t 120 retracerx-neo4j
```

### D7 — Move the GDS jar aside (turn 43)

The reply is App. E8. The container was stopped; what came back is the error line of App. C10.

```bash
docker exec retracerx-neo4j ls -la /var/lib/neo4j/plugins
docker exec retracerx-neo4j bash -lc 'find / -name "commons-lang3*.jar" 2>/dev/null'
```

```bash
docker exec retracerx-neo4j bash -lc '
  mkdir -p /var/lib/neo4j/plugins_disabled
  mv /var/lib/neo4j/plugins/*graph-data-science*.jar /var/lib/neo4j/plugins_disabled/ 2>/dev/null
  mv /var/lib/neo4j/plugins/*gds*.jar               /var/lib/neo4j/plugins_disabled/ 2>/dev/null
  ls /var/lib/neo4j/plugins'
docker restart -t 120 retracerx-neo4j
sleep 20 && docker logs --tail 25 retracerx-neo4j
```

```bash
source scripts/neo4j_env.sh          # should print APOC: 5.26.x  |  types: 50
```

### D8 — Three options with the container stopped (turn 45)

Option A — is the plugins folder mounted from the host? If so, delete the jar there and start.

```bash
docker inspect retracerx-neo4j --format '{{range .Mounts}}{{.Destination}} -> {{.Source}}{{"\n"}}{{end}}'
```

```bash
rm -f <host_plugins_path>/apoc-core.jar
docker start retracerx-neo4j
```

Option B — a throw-away container that shares the volumes and moves the jars. The reply then
notes that this does not reach a folder that lies in the container's own layer.

```bash
docker run --rm \
  --volumes-from retracerx-neo4j \
  --entrypoint bash neo4j:5-community \
  -c 'mkdir -p /var/lib/neo4j/plugins_disabled &&
      mv /var/lib/neo4j/plugins/apoc-core.jar /var/lib/neo4j/plugins_disabled/ 2>/dev/null;
      mv /var/lib/neo4j/plugins/*graph-data-science*.jar /var/lib/neo4j/plugins_disabled/ 2>/dev/null;
      mv /var/lib/neo4j/plugins/*gds*.jar /var/lib/neo4j/plugins_disabled/ 2>/dev/null;
      ls -la /var/lib/neo4j/plugins'
```

```bash
docker start retracerx-neo4j
sleep 20 && docker logs --tail 25 retracerx-neo4j     # expect Bolt enabled, no ApocConfig error
```

Option C, the one recommended. Output of its first command: App. C11.

```bash
# 1. is plugins a volume? (decides everything)
docker inspect retracerx-neo4j --format '{{json .Mounts}}' | python -m json.tool

# 2a. if plugins IS mounted to a host dir -> just delete there and start:
#     rm -f <host_plugins>/apoc-core.jar && docker start retracerx-neo4j

# 2b. if NOT mounted -> commit the stopped container's layer to a scratch image,
#     start THAT with an entrypoint override to remove the jar, then it's gone from the layer:
docker commit retracerx-neo4j retracerx-neo4j:scratch
docker run --rm --entrypoint bash retracerx-neo4j:scratch \
  -c 'rm -f /var/lib/neo4j/plugins/apoc-core.jar; ls /var/lib/neo4j/plugins'
```

### D9 — Re-create the container with the plugins folder bound from the host (turn 47)

A scratch image with the jar removed; the reply notes that this change is not kept.

```bash
# 1. snapshot the stopped container's layer (incl. the bad jar) into a scratch image
docker commit retracerx-neo4j retracerx-neo4j:scratch

# 2. from that image, remove the jar and confirm it's gone
docker run --rm --entrypoint bash retracerx-neo4j:scratch \
  -c 'rm -f /var/lib/neo4j/plugins/apoc-core.jar; ls -la /var/lib/neo4j/plugins'
```

The recommended route: commit the stopped container as an image, rename the container, re-create
it from that image with a third bind.

```bash
# a. commit current state as the new base
docker commit retracerx-neo4j retracerx-neo4j:prefix

# b. stop is already done (Exited). Rename the broken one out of the way
docker rename retracerx-neo4j retracerx-neo4j-broken

# c. host-side plugins dir you control from now on
mkdir -p /home/ec2-user/retracerx/neo4j/plugins

# d. recreate with the SAME mounts (from your inspect) + a plugins bind, same auth/heap
docker run -d --name retracerx-neo4j \
  -p 7474:7474 -p 7687:7687 \
  -v /home/ec2-user/retracerx/neo4j/data:/data \
  -v /home/ec2-user/retracerx/neo4j/import:/var/lib/neo4j/import \
  -v /home/ec2-user/retracerx/neo4j/plugins:/var/lib/neo4j/plugins \
  -e NEO4J_AUTH=neo4j/retracerx \
  -e NEO4J_server_memory_heap_max__size=4G \
  -e NEO4J_server_memory_pagecache_size=4G \
  retracerx-neo4j:prefix
```

```bash
sleep 20 && docker logs --tail 25 retracerx-neo4j    # expect "Bolt enabled on 0.0.0.0:7687"
```

Then the jar into the host folder. State afterwards: App. C12 — the container is up without APOC;
the download is refused.

```bash
APOC_VER=5.26.2
curl -fL -o /home/ec2-user/retracerx/neo4j/plugins/apoc-core.jar \
  "https://github.com/neo4j/apoc/releases/download/${APOC_VER}/apoc-${APOC_VER}-core.jar"
docker restart -t 120 retracerx-neo4j
source scripts/neo4j_env.sh          # APOC: 5.26.x | types: 50 (and no ApocConfig error)
```

### D10 — Ownership of the plugins folder; download again; restart (turn 49)

State afterwards: App. C13 — the server is down again.

```bash
# who owns it now
ls -ld /home/ec2-user/retracerx/neo4j/plugins

# reclaim it for your user (same pattern you use for neo4j/import — NEVER do this to neo4j/data)
sudo chown -R "$(id -u):$(id -g)" /home/ec2-user/retracerx/neo4j/plugins

# now the download can write
APOC_VER=5.26.2
curl -fL -o /home/ec2-user/retracerx/neo4j/plugins/apoc-core.jar \
  "https://github.com/neo4j/apoc/releases/download/${APOC_VER}/apoc-${APOC_VER}-core.jar"
ls -la /home/ec2-user/retracerx/neo4j/plugins        # confirm ~2.9M apoc-core.jar present
```

```bash
docker restart -t 120 retracerx-neo4j
source scripts/neo4j_env.sh
```

```bash
docker logs --tail 30 retracerx-neo4j | grep -iE "apoc|bolt enabled|lang3|getIfNull"
```

### D11 — Two look-ups (turn 51)

Output of the first line: App. C14.

```bash
docker ps -a -f name=retracerx-neo4j          # Exited (1) again?
docker logs --tail 40 retracerx-neo4j | grep -iE "apoc|gds|graph data science|lang3|getIfNull|bolt enabled"
```

```bash
docker inspect retracerx-neo4j --format '{{json .Config.Env}}' | python -m json.tool | grep -i plugin
docker run --rm --entrypoint bash retracerx-neo4j:prefix \
  -lc 'find / -iname "*graph-data-science*.jar" -o -iname "*neo4j-gds*.jar" 2>/dev/null'
```

### D12 — Re-create from the stock image (turn 53)

What the user sent next: the log lines of App. C15 (on their origin see Part 4, §8.5 #9).

```bash
# clear the failed prefix-based container out of the name
docker rm retracerx-neo4j

# recreate from STOCK image (not :prefix) with your data + the plugins bind holding APOC
docker run -d --name retracerx-neo4j \
  -p 7474:7474 -p 7687:7687 \
  -v /home/ec2-user/retracerx/neo4j/data:/data \
  -v /home/ec2-user/retracerx/neo4j/import:/var/lib/neo4j/import \
  -v /home/ec2-user/retracerx/neo4j/plugins:/var/lib/neo4j/plugins \
  -e NEO4J_AUTH=neo4j/retracerx \
  -e NEO4J_server_memory_heap_max__size=4G \
  -e NEO4J_server_memory_pagecache_size=4G \
  neo4j:5-community

sleep 20 && docker logs --tail 25 retracerx-neo4j | grep -iE "bolt enabled|apoc|error|lang3"
```

```bash
source scripts/neo4j_env.sh          # APOC: 5.26.2 | types: 50 | variant: filtered
```

```bash
ls -la /home/ec2-user/retracerx/neo4j/plugins        # ~2.9M apoc-core.jar
```

Clean-up, for later. Nothing in the chat shows it was done.

```bash
docker rm retracerx-neo4j-broken
docker rmi retracerx-neo4j:prefix retracerx-neo4j:scratch 2>/dev/null
```

### D13 — A newer APOC jar, and the container once more (turn 55)

The reply is App. E9. State afterwards: App. C16 — Bolt is up; App. C18 shows APOC 5.26.28.

```bash
docker stop -t 120 retracerx-neo4j 2>/dev/null; docker rm retracerx-neo4j 2>/dev/null
```

```bash
# reclaim the bind (entrypoint chowned it to uid 7474)
sudo chown -R "$(id -u):$(id -g)" /home/ec2-user/retracerx/neo4j/plugins
rm -f /home/ec2-user/retracerx/neo4j/plugins/apoc-core.jar

# list available 5.26.x APOC releases, newest first
curl -s https://api.github.com/repos/neo4j/apoc/releases \
  | grep -o '"tag_name": "5\.26\.[0-9]*"' | sort -t. -k3 -n | tail -5
```

```bash
APOC_VER=<newest_5.26.x>
curl -fL -o /home/ec2-user/retracerx/neo4j/plugins/apoc-core.jar \
  "https://github.com/neo4j/apoc/releases/download/${APOC_VER}/apoc-${APOC_VER}-core.jar"
ls -la /home/ec2-user/retracerx/neo4j/plugins
```

```bash
docker run -d --name retracerx-neo4j \
  -p 7474:7474 -p 7687:7687 \
  -v /home/ec2-user/retracerx/neo4j/data:/data \
  -v /home/ec2-user/retracerx/neo4j/import:/var/lib/neo4j/import \
  -v /home/ec2-user/retracerx/neo4j/plugins:/var/lib/neo4j/plugins \
  -e NEO4J_AUTH=neo4j/retracerx \
  -e NEO4J_server_memory_heap_max__size=4G \
  -e NEO4J_server_memory_pagecache_size=4G \
  neo4j:5-community
sleep 20 && docker logs --tail 30 retracerx-neo4j | grep -iE "bolt enabled|apoc|getIfNull|error"
```

For the case that the newest jar still fails. Nothing in the chat shows it was used.

```bash
curl -fL -o /home/ec2-user/retracerx/neo4j/plugins/commons-lang3-3.14.0.jar \
  "https://repo1.maven.org/maven2/org/apache/commons/commons-lang3/3.14.0/commons-lang3-3.14.0.jar"
docker restart -t 120 retracerx-neo4j
```

### D14 — Why nine types: two checks; the config created on the box (turns 67 to 71)

The two checks of turn 67. Output of the first: App. C22 — the file is missing.

```bash
python - <<'PY'
import json
rt = set(json.load(open("data/retrieval/b3_rel_types.json"))["relationship_types"])
cfg = json.load(open("data/retrieval/b3_metapath.json"))["composite_types"]
kept = [t for t in cfg if t in rt]
dropped = [t for t in cfg if t not in rt]
print("kept:", len(kept)); [print("  ",t) for t in kept]
print("DROPPED (not in graph):", len(dropped)); [print("  ",t) for t in dropped]
PY
```

```bash
ls -l data/retrieval/b3_metapath.json          # exists at the path the script reads?
grep -n "composite_types" scripts/b3_retrieve.py   # did the updated retriever land?
```

The heredoc that creates `data/retrieval/b3_metapath.json` on the box, with a check and the
retrieval — as given at turn 71; the same heredoc stands in turn 69. Output of the last line:
App. C24.

```bash
cat > data/retrieval/b3_metapath.json << 'EOF'
{
  "composite_types": [
    "DRG_GEN__TARGET","DRG_GEN__INHIBITOR","DRG_GEN__AGONIST","DRG_GEN__ANTAGONIST",
    "DRG_GEN__ACTIVATOR","DRG_GEN__MODULATOR","DRG_GEN__POSITIVE_MODULATOR",
    "DRG_GEN__NEGATIVE_MODULATOR","DRG_GEN__ALLOSTERIC_ANTAGONIST",
    "DRG_GEN__POSITIVE_ALLOSTERIC_MODULATOR","DRG_GEN__NEGATIVE_ALLOSTERIC_MODULATOR",
    "DRG_GEN__PARTIAL_AGONIST","DRG_GEN__INVERSE_AGONIST","DRG_GEN__BINDING_AGENT",
    "DRG_GEN__BLOCKER","DRG_GEN__OPENER","DRG_GEN__RELEASING_AGENT",
    "DRG_GEN__STABILISER","DRG_GEN__CARRIER","DRG_GEN__DEGRADER",
    "DRG_GEN__ENZYME","DRG_GEN__SUBSTRATE","DRG_GEN__TRANSPORTER",
    "GEN_GEN__INTERACTS_WITH","PWY_GEN__INTERACTS_WITH","BPO_GEN__INTERACTS_WITH",
    "CCO_GEN__INTERACTS_WITH","MFN_GEN__INTERACTS_WITH",
    "DIS_GEN__ASSOCIATED_WITH","PHE_GEN__ASSOCIATED_WITH","DIS_PHE__PHENOTYPE_PRESENT"
  ],
  "min_level": 2, "max_level": 3, "limit": 500, "timeout_s": 30
}
EOF

python - <<'PY'
import json
rt = set(json.load(open("data/retrieval/b3_rel_types.json"))["relationship_types"])
cfg = json.load(open("data/retrieval/b3_metapath.json"))["composite_types"]
print("kept:", sum(t in rt for t in cfg), "of", len(cfg))
PY

python scripts/b3_retrieve.py MONDO_0005148 --show 5
```

### D15 — B4: are the KGE files there; run; a look at the vocabulary (turns 77 and 79)

Output: App. C25.

```bash
ls artifacts/kge_rotate_disease_cold/trained_model.pkl \
   artifacts/kge_data/disease_cold/train_factory \
   artifacts/kge_data/disease_cold/d1_meta.json
```

Output: App. C26.

```bash
python scripts/b4_rank.py MONDO_0005148 --split disease_cold
```

A check of the entity vocabulary, given at turn 79 to run before the ranking. No output of it is
in the chat.

```bash
python - <<'PY'
import json, gzip
from pathlib import Path
fac = Path("artifacts/kge_data/disease_cold/train_factory")
# entities present?
ents = set()
with gzip.open(fac/"entity_to_id.tsv.gz", "rt") as f:
    next(f, None)
    for line in f:
        ents.add(line.split("\t")[-1].strip() if "\t" in line else line.strip())
# the file is (id, label) or (label, id) — check both columns
with gzip.open(fac/"entity_to_id.tsv.gz", "rt") as f:
    rows = [l.rstrip("\n").split("\t") for l in f]
labels = {c for r in rows[1:] for c in r}
for probe in ["MONDO_0005148", "CHEMBL2103830", "CHEMBL109"]:
    print(probe, "in vocab:", probe in labels)
meta = json.load(open("artifacts/kge_data/disease_cold/d1_meta.json"))
print("ind_relation:", meta.get("ind_relation"))
PY
```

### D16 — Edge counts into `b3_rel_types.json`: four commands, of which the last ran (turns 81 to 87)

Turn 81 — from the store, through APOC. The reply is App. E15. No output in the chat.

```bash
python - <<'PY'
import json, os
from neo4j import GraphDatabase
p = "data/retrieval/b3_rel_types.json"
rt = json.load(open(p))
drv = GraphDatabase.driver(os.environ["NEO4J_URI"],
        auth=(os.environ["NEO4J_USER"], os.environ["NEO4J_PASSWORD"]))
with drv.session(database=os.environ["NEO4J_DB"]) as s:
    stats = s.run("CALL apoc.meta.stats() YIELD relTypesCount RETURN relTypesCount").single()["relTypesCount"]
drv.close()
# apoc keys look like "()-[:TYPE]->()"; normalize to bare TYPE
import re
counts = {}
for k, v in stats.items():
    m = re.search(r"\[:`?([^\]`]+)`?\]", k)
    if m: counts[m.group(1)] = v
rt["census_counts"] = counts
json.dump(rt, open(p, "w"), indent=2, default=str)
print("backfilled", len(counts), "type counts; sample:",
      dict(list(sorted(counts.items(), key=lambda x:-x[1]))[:3]))
PY
```

Turn 83 — from the type table, with the column names guessed. No output in the chat.

```bash
ls -l data/manifest/a3_type_table.parquet     # should be there (57 rows)

python - <<'PY'
import json, polars as pl
tt = pl.read_parquet("data/manifest/a3_type_table.parquet")
print("columns:", tt.columns)
ccol = next(c for c in tt.columns if "type" in c.lower() and "composite" in c.lower()) \
       if any("composite" in c.lower() for c in tt.columns) \
       else next(c for c in tt.columns if "type" in c.lower())
ncol = next(c for c in tt.columns if "count" in c.lower() or "census" in c.lower())
counts = {r[ccol]: r[ncol] for r in tt.select([ccol, ncol]).iter_rows(named=True)}
p = "data/retrieval/b3_rel_types.json"
rt = json.load(open(p)); rt["census_counts"] = counts
json.dump(rt, open(p, "w"), indent=2, default=str)
top = sorted(counts.items(), key=lambda x: -x[1])[:3]
print(f"backfilled {len(counts)} counts using [{ccol}]/[{ncol}]; densest:", top)
PY
```

Turn 85 — a look at `okg_census.json`. No output in the chat; the user sent the columns of the
type table instead (App. C28).

```bash
python - <<'PY'
import json
c = json.load(open("data/manifest/okg_census.json"))
print("top-level keys:", list(c.keys()))
# find the label x relation census block
for k, v in c.items():
    if isinstance(v, (list, dict)) and ("relation" in k.lower() or "label" in k.lower() or "edge" in k.lower()):
        print(f"\n{k}: type={type(v).__name__}")
        sample = (v[:2] if isinstance(v, list) else dict(list(v.items())[:2]))
        print(json.dumps(sample, indent=2, default=str)[:600])
PY
```

Turn 87 — from the type table, with its real column names. **This one ran.** Output: App. C29.

```bash
python - <<'PY'
import json, polars as pl
tt = pl.read_parquet("data/manifest/a3_type_table.parquet")
counts = {r["type"]: r["census_count"] for r in tt.select(["type","census_count"]).iter_rows(named=True)}
p = "data/retrieval/b3_rel_types.json"
rt = json.load(open(p)); rt["census_counts"] = counts
json.dump(rt, open(p, "w"), indent=2, default=str)
# show the metapath types' counts so we can see the specificity spread we'll get
mp = json.load(open("data/retrieval/b3_metapath.json"))["composite_types"]
present = [(t, counts[t]) for t in mp if t in counts]
for t, c in sorted(present, key=lambda x:-x[1]):
    print(f"  {c:>10,}  {t}")
print(f"backfilled {len(counts)} types; {len(present)}/{len(mp)} metapath types have counts")
PY
```

### D17 — B5: run, a look at the edge files, validation against the schema (turns 95 to 101)

Output of the two runs: App. C32.

```bash
python scripts/b5_serialize.py "type 2 diabetes" --split disease_cold --out /tmp/t2d_contract.json
```

```bash
python scripts/b5_serialize.py MONDO_0005148 --id --split disease_cold --out /tmp/t2d_contract.json
```

A look at the edge files and their columns. No output in the chat.

```bash
ls data/canon/canon_edges/ | head        # confirm DRG-GEN.parquet, DIS-GEN.parquet exist (hyphens)
python -c "import polars as pl; print(pl.read_parquet('data/canon/canon_edges/DRG-GEN.parquet').columns)"
```

Turn 99 — validation against a schema file that did not exist yet. Output: App. C34.

```bash
python - <<'PY'
import json
from jsonschema import validate   # pip if absent: uv pip install jsonschema
schema = json.load(open("docs/retrieval_contract_v1.schema.json"))  # extract from retrieval_contract_v1.md
validate(json.load(open("/tmp/t2d_contract.json")), schema)
print("contract validates against v1.0 schema")
PY
```

Turn 101 — install the package, cut the schema out of the contract document, validate. Output:
App. C35.

````bash
uv pip install jsonschema

python - <<'PY'
import json, re
from pathlib import Path

md = Path("docs/retrieval_contract_v1.md").read_text()
# grab the first ```json fenced block that is the JSON Schema (has "$schema")
blocks = re.findall(r"```json\s*(\{.*?\})\s*```", md, re.DOTALL)
schema = next(json.loads(b) for b in blocks if '"$schema"' in b)
Path("docs/retrieval_contract_v1.schema.json").write_text(json.dumps(schema, indent=2))
print("extracted schema ->", "docs/retrieval_contract_v1.schema.json")

from jsonschema import validate
validate(json.load(open("/tmp/t2d_contract.json")), schema)
print("contract validates against v1.0 schema")
PY
````

### D18 — B6 and B7: run; a check of the cache (turns 103 and 105)

Output: App. C36.

```bash
python scripts/b6_tools.py "type 2 diabetes"
```

Output: App. C37, C39, C43.

```bash
python scripts/b7_eval.py --split disease_cold
```

Output: App. C38.

```bash
python - <<'PY'
import b6_tools
a = b6_tools.retrieve_candidates("MONDO_0005148", k=5)
b = b6_tools.retrieve_candidates("MONDO_0005148", k=5)
print("same object (cache hit):", a is b)
print("deterministic top:", a["candidates"][0]["drug_graph_id"] == b["candidates"][0]["drug_graph_id"])
PY
```

### D19 — The time-outs: failed diseases, time-out, depth (turns 107 to 119)

Turn 107 — list the diseases that failed. Output: the end of App. C39.

```bash
# after the run, the metrics JSON lists the failed ids:
python -c "import json; print(json.load(open('data/retrieval/b7_disease_cold_metrics.json'))['diseases_retrieval_failed_ids'])"
```

Turn 107 — raise the time-out to 90 seconds and run again. No output in the chat.

```bash
python -c "import json,pathlib; p=pathlib.Path('data/retrieval/b3_metapath.json'); d=json.load(open(p)); d['timeout_s']=90; json.dump(d,open(p,'w'),indent=2); print('timeout_s -> 90')"
python scripts/b7_eval.py --split disease_cold
```

Turn 111 — two hops, 90 seconds, and one failed disease. The reply is App. E21. Output: App. C40.

```bash
# temporarily cap at 2 hops and see if the failures vanish
python -c "import json,pathlib; p=pathlib.Path('data/retrieval/b3_metapath.json'); d=json.load(open(p)); d['max_level']=2; d['timeout_s']=90; json.dump(d,open(p,'w'),indent=2); print('max_level->2, timeout->90')"
python scripts/b3_retrieve.py EFO_0007204 --show 3
```

Turn 113 — after the heredoc that wrote "option 2" (its content: App. A9). The reply is App. E22.
Output: App. C41.

```bash
# time a formerly-failing disease at 3 hops with pathway-only bridging:
time python scripts/b3_retrieve.py MONDO_0001024 --show 2
```

Turn 115 — back to two hops. The reply is App. E23. Output: App. C42, then C43.

```bash
python -c "import json,pathlib; p=pathlib.Path('data/retrieval/b3_metapath.json'); d=json.load(open(p)); d['max_level']=2; json.dump(d,open(p,'w'),indent=2); print('max_level -> 2')"

# confirm the worst offender now completes fast:
time python scripts/b3_retrieve.py MONDO_0001024 --show 2
```

```bash
python scripts/b7_eval.py --split disease_cold
```

Turn 115 — a count of diseases with more than 500 gene associations. No output in the chat; the
query of turn 121 took its place (D20).

```bash
# after B7 runs clean, or standalone — count high-association diseases in the holdout
python - <<'PY'
import os
from neo4j import GraphDatabase
drv = GraphDatabase.driver(os.environ["NEO4J_URI"], auth=(os.environ["NEO4J_USER"], os.environ["NEO4J_PASSWORD"]))
with drv.session(database=os.environ["NEO4J_DB"]) as s:
    q = """MATCH (d:DIS) WITH d, COUNT{ (d)-[:`DIS_GEN__ASSOCIATED_WITH`]-() } AS deg
           WHERE deg > 500 RETURN count(d) AS n_dense, max(deg) AS max_deg"""
    print(s.run(q).single().data())
drv.close()
PY
```

Turn 119 — see the depth; set it. No output in the chat.

```bash
python -c "import json; d=json.load(open('data/retrieval/b3_metapath.json')); print('max_level =', d['max_level'], '| timeout_s =', d['timeout_s'], '| types =', len(d['composite_types']))"
```

```bash
python -c "import json,pathlib; p=pathlib.Path('data/retrieval/b3_metapath.json'); d=json.load(open(p)); d['max_level']=2; json.dump(d,open(p,'w'),indent=2); print('max_level -> 2')"
```

### D20 — After the clean run: two diagnostics, the other splits, the stratum cut (turns 121 to 127)

Turn 121 — the columns of two files, and the density count. The reply is App. E24. Output:
App. C44.

```bash
python - <<'PY'
import polars as pl
pq = pl.read_csv("data/retrieval/b7_disease_cold_perquery.csv")
# join to circularity: which (drug,disease) were NOT already indication edges
circ = pl.read_parquet("data/gold/repodb_resolved.parquet")  # has okg_drug_id/okg_dis_id + edge flag
print("perquery cols:", pq.columns)
print("circ cols:", circ.columns)
PY
```

```bash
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
```

Turn 125. Output: App. C46, C47.

```bash
python scripts/b7_eval.py --split random
python scripts/b7_eval.py --split drug_cold
```

Turn 127 — `b7_stratumA.py` for the other two splits. The reply is App. E26. Output: App. C47.

```bash
sed 's/b7_disease_cold_perquery/b7_random_perquery/' scripts/b7_stratumA.py > /tmp/sa_random.py && python /tmp/sa_random.py
sed 's/b7_disease_cold_perquery/b7_drug_cold_perquery/' scripts/b7_stratumA.py > /tmp/sa_drug.py && python /tmp/sa_drug.py
```

The commands for shutting the machine down (turn 135) are in the reply, App. E28.
