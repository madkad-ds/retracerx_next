#!/usr/bin/env python3
"""Write the packet each triage session works from.

Usage:  python3 -I docs/triage/tools/triage_digest.py

Reads   docs/reconciliation/batches/<record>.jsonl      the register rows
        docs/reconciliation/recheck/see_also_groups.json rows about the same thing under
                                                         several records
Writes  docs/triage/packets/T01.md … T10.md   one packet per session
        docs/triage/packets/T11.md            the rows that match a walkthrough item, for the
                                              session that looks for walkthrough items no row has
        docs/triage/packets/sessions.json     which records, rows and groups each session has
                                              (read by check_items.py and build_triage.py)
"""
import json
import pathlib

TRIAGE = pathlib.Path(__file__).resolve().parents[1]
REPO = TRIAGE.parents[1]
REG = REPO / "docs" / "reconciliation"
PACKETS = TRIAGE / "packets"

RECORDS = ["A0", "A1", "A1x", "A2", "A3", "A4", "A5", "A6", "A7", "A8", "A8x", "B", "C", "D", "E"]
SESSIONS = {
    "T01": ["A0", "A1", "A1x"], "T02": ["A2"], "T03": ["A3", "A4"], "T04": ["A5", "A6"],
    "T05": ["A7"], "T06": ["A8", "A8x"], "T07": ["B"], "T08": ["C"], "T09": ["D"], "T10": ["E"],
}
OPEN = {"confirmed", "contradicted", "cannot_check"}
VERDICT_WORDS = {"confirmed": "confirmed", "contradicted": "contradicted", "cannot_check": "cannot be checked here",
                 "fixed_in_repo": "fixed in the repository", "resolved": "resolved", "deliberate": "deliberate"}
RECORD_ABOUT = {
    "A0": "machine and environment set-up", "A1": "download and pin the graph, count it, choose the variant",
    "A1x": "corrections merged into the Phase A guide",
    "A2": "one fixed table layout; pin the two outside sources; freeze the join keys",
    "A3": "load the graph into the graph database", "A4": "the list of candidate drugs",
    "A5": "the answer list from repoDB, and how much of it the graph already holds",
    "A6": "identifier translation tables and the rules for merging duplicate nodes",
    "A7": "answer-revealing edges, the held-out test pairs, the reload without them",
    "A8": "training facts for the embedding model; which drugs can reach a disease",
    "A8x": "A8's results appended to the Phase A status document",
    "B": "retrieval: name linking, path search, ranking, the tool interface, its evaluation",
    "C": "the grounded agent, its verifier, faithfulness, baselines, calibration",
    "D": "the embedding baseline, the scoring harness, the final statistics",
    "E": "deployment, the demo, the report",
}


def load_rows():
    rows = {}
    for rec in RECORDS:
        for line in (REG / "batches" / f"{rec}.jsonl").read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                rows[r["id"]] = r
    return rows


def session_of(rid, rows):
    rec = rows[rid]["record"]
    return next(s for s, recs in SESSIONS.items() if rec in recs)


def order_key(rid, rows):
    return (RECORDS.index(rows[rid]["record"]), rid)


def row_block(r, group_of):
    ev = "; ".join(
        f"{e['path']}" + (f":{e['line']}" if "line" in e else " (absent)" if e.get("absent") else " (counted)")
        for e in r.get("repo_evidence", []))
    out = [f"### {r['id']}: {r['title']}", ""]
    out.append(f"- kind `{r['kind']}`; verdict {VERDICT_WORDS[r['verdict']]}; step {r['step']}; "
               f"changes a figure if fixed: **{r['changes_results_if_fixed']}**; "
               f"stops or misleads a re-run: **{r['blocks_rerun']}**")
    out.append(f"- walkthrough: {r['m12']}" + (f"; group **{group_of[r['id']]}**" if r["id"] in group_of else ""))
    if r.get("scripts"):
        out.append("- files: " + ", ".join(f"`{s}`" for s in r["scripts"]))
    out.append(f"- the repository shows: {r['repo_shows']}")
    if r.get("recheck"):
        out.append(f"- second look: {r['recheck']}")
    if ev:
        out.append(f"- evidence at: {ev}")
    out.append("")
    return out


def main():
    rows = load_rows()
    groups = json.loads((REG / "recheck" / "see_also_groups.json").read_text(encoding="utf-8"))["groups"]
    PACKETS.mkdir(parents=True, exist_ok=True)

    group_of, group_info = {}, {}
    for n, g in enumerate(groups, 1):
        label = f"G{n:02d}"
        ids = sorted((i for i in g["ids"] if i in rows), key=lambda i: order_key(i, rows))
        open_ids = [i for i in ids if rows[i]["verdict"] in OPEN]
        if not open_ids:
            continue
        owner = session_of(open_ids[0], rows)
        group_info[label] = {"about": g["about"], "ids": ids, "open_ids": open_ids, "owner": owner}
        for i in ids:
            group_of.setdefault(i, label)      # a row in two groups keeps the first

    sessions = {}
    for s, recs in SESSIONS.items():
        mine = sorted((i for i, r in rows.items() if r["record"] in recs), key=lambda i: order_key(i, rows))
        open_ids = [i for i in mine if rows[i]["verdict"] in OPEN]
        fixed_ids = [i for i in mine if rows[i]["verdict"] == "fixed_in_repo"]
        left_ids = [i for i in mine if rows[i]["verdict"] in ("resolved", "deliberate")]
        my_groups = sorted({group_of[i] for i in open_ids if i in group_of})
        sessions[s] = {"records": recs, "open": open_ids, "fixed": fixed_ids, "left_out": left_ids,
                       "groups": {g: group_info[g] for g in my_groups}}

        out = [f"# Triage packet {s}: records {', '.join(recs)}", "",
               f"{len(open_ids)} open rows to place, {len(fixed_ids)} rows already fixed in the repository "
               f"(one `carry` line each), {len(left_ids)} rows left out (resolved or deliberate; listed at the end "
               "for information).", "",
               f"Your output file: `docs/triage/items/{s}.jsonl`. Full rows: "
               + ", ".join(f"`docs/reconciliation/register/{r}.md`" for r in recs) + ".", ""]

        out += ["## Groups: rows about the same thing under several records", ""]
        if my_groups:
            out += ["A group you **own**: write the item, give the group label in `group`, and list your own rows of "
                    "the group in `rows`. A group owned by another session: for each of your rows in it write an "
                    "`attach` line, or an item of your own if the row needs work of its own at your step.", "",
                    "| group | about | owner | your open rows | rows of other sessions |", "|---|---|---|---|---|"]
            for g in my_groups:
                info = group_info[g]
                yours = [i for i in info["open_ids"] if i in open_ids]
                others = [f"{i} ({VERDICT_WORDS[rows[i]['verdict']]}): {rows[i]['title']}"
                          for i in info["ids"] if i not in mine]
                out.append(f"| {g} | {info['about']} | {'**you**' if info['owner'] == s else info['owner']} | "
                           f"{', '.join(yours)} | {'<br>'.join(others) or '-'} |")
            out.append("")
        else:
            out += ["None of your open rows is in a group.", ""]

        for rec in recs:
            out += [f"## Record {rec}: {RECORD_ABOUT[rec]}", "", "### Open rows", ""]
            rec_open = [i for i in open_ids if rows[i]["record"] == rec]
            if not rec_open:
                out += ["None.", ""]
            for i in rec_open:
                out += ["#" + l if l.startswith("### ") else l for l in row_block(rows[i], group_of)]
            rec_fixed = [i for i in fixed_ids if rows[i]["record"] == rec]
            if rec_fixed:
                out += [f"### Already fixed in the repository ({rec})", ""]
                for i in rec_fixed:
                    r = rows[i]
                    out.append(f"- **{i}**: {r['title']}. Files: {', '.join(f'`{x}`' for x in r['scripts']) or 'none'}. "
                               f"The repository shows: {r['repo_shows']}")
                out.append("")
        if left_ids:
            out += ["## Left out (no line needed)", ""]
            out += [f"- {i} ({VERDICT_WORDS[rows[i]['verdict']]}): {rows[i]['title']}" for i in left_ids]
            out.append("")
        (PACKETS / f"{s}.md").write_text("\n".join(out), encoding="utf-8")
        print(f"{s}: {', '.join(recs)}: {len(open_ids)} open, {len(fixed_ids)} fixed, {len(left_ids)} left out, "
              f"{len(my_groups)} groups")

    # T11: which rows already match a walkthrough item, so that items no row has can be found.
    by_item = {}
    for i, r in rows.items():
        if r["m12"] and r["m12"] != "none":
            by_item.setdefault(r["m12"], []).append(i)
    out = ["# Triage packet T11: walkthrough items that no register row covers", "",
           "Every register row names the walkthrough item it matches (field `m12`): an item of module M12's own "
           "register (A1 to A7, B1 to B17, C1 to C19), or `module Mxx` when only that module's own "
           "\"Discrepancies and traps\" list has the point. Below, the rows are listed under the walkthrough item "
           "they match. Your task (see your task text) is to find walkthrough items that are **not** matched by any "
           "row here.", ""]
    for key in sorted(by_item):
        out += [f"## {key}", ""]
        out += [f"- {i} ({VERDICT_WORDS[rows[i]['verdict']]}): {rows[i]['title']}"
                for i in sorted(by_item[key], key=lambda i: order_key(i, rows))]
        out.append("")
    (PACKETS / "T11.md").write_text("\n".join(out), encoding="utf-8")
    sessions["T11"] = {"records": [], "open": [], "fixed": [], "left_out": [], "groups": {}}
    sessions["main"] = {"records": [], "open": [], "fixed": [], "left_out": [], "groups": {}}
    (PACKETS / "sessions.json").write_text(json.dumps(sessions, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"T11: {len(by_item)} walkthrough items matched by at least one row")


if __name__ == "__main__":
    main()
