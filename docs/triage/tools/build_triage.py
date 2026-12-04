#!/usr/bin/env python3
"""Write the readable fix triage from the item files.

Usage:  python3 -I docs/triage/tools/build_triage.py

Reads   docs/triage/items/*.jsonl                   items, attach, carry and baseline lines
        docs/triage/packets/sessions.json           which session owns which group
        docs/triage/review.json (optional)          the second look's changes to items, laid over
                                                    the item files (which stay as the sessions wrote
                                                    them):
                                                    {"changes": [{"item": "<item id>",
                                                                  "set": {"<field>": value},
                                                                  "why": "<shown on the item>"}],
                                                     "attach_to": {"<row id>": "<item id>"},
                                                     "drop_baseline": ["<file>#<line>"],
                                                     "add_baseline": [{...}]}
                                                    The field "place" (before, first or second) puts
                                                    a fix in that section of its sheet whatever its
                                                    effect on figures; "place_why" says why.
        docs/reconciliation/batches/*.jsonl         the register rows
Writes  docs/triage/TRIAGE.md         overview, decisions in short, the lists to start from
        docs/triage/steps/<step>.md   one sheet per build step, in the order the work is done
        docs/triage/DECISIONS.md      every choice that is the owner's
        docs/triage/CARRY_OVER.md     fixes the old repository already holds, and how to tell
        docs/triage/DOCS_CHECKLIST.md what the new documents have to get right
        docs/triage/ROWS.md           every register row and where it went
All of these are generated: change the item files or review.json and run this again.
"""
import json
import pathlib
import re

TRIAGE = pathlib.Path(__file__).resolve().parents[1]
REPO = TRIAGE.parents[1]
ITEMS = TRIAGE / "items"
BATCHES = REPO / "docs" / "reconciliation" / "batches"
REGISTER = "../reconciliation/register"            # from docs/triage/; steps/ adds one more ../

OPEN = {"confirmed", "contradicted", "cannot_check"}
STEP_ORDER = ["repo", "A0", "A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8", "B", "C", "D", "E"]
STEP_ABOUT = {
    "repo": "the whole new repository: logins, pinned packages, run instructions, naming",
    "A0": "machine and environment set-up",
    "A1": "download and pin the graph, count it, choose the variant",
    "A2": "one fixed table layout; pin the two outside sources; freeze the join keys",
    "A3": "load the graph into the graph database",
    "A4": "the list of candidate drugs",
    "A5": "the answer list from repoDB, and how much of it the graph already holds",
    "A6": "identifier translation tables and the rules for merging duplicate nodes",
    "A7": "answer-revealing edges, the held-out test pairs, the reload without them",
    "A8": "training facts for the embedding model; which drugs can reach a disease",
    "B": "retrieval: name linking, path search, ranking, the tool interface, its evaluation",
    "C": "the grounded agent, its verifier, faithfulness, baselines, calibration",
    "D": "the embedding baseline, the scoring harness, the final statistics",
    "E": "deployment, the demo, the report",
}
RECORD_STEP = {"A1x": "A1", "A8x": "A8"}
SECTIONS = [
    ("before", "1. Before the step can run",
     "Without these the step cannot be run from the new repository, or stops part-way."),
    ("first", "2. First pass: fixes that change no figure",
     "Made as each script is brought over. After them the step should give the stored figures of section 3. "
     "An item here that says its effect on figures is unknown fixes which version of an input the step uses; "
     "the baseline is the test of whether anything moved."),
    ("baseline", "3. Baseline: stored figures to reproduce", ""),
    ("second", "4. Second pass: fixes that change a figure, or may",
     "Applied only after the baseline is reproduced, one at a time, each with the change it is expected to make."),
    ("decision", "5. Decisions for the owner", "Each is given in full in [DECISIONS.md](../DECISIONS.md)."),
    ("observe", "6. To note when the step first runs",
     "Questions that could not be answered without a running machine. Nothing to change beforehand."),
    ("defer", "7. Deferred", "Real, but not worth doing during the rebuild."),
    ("moot", "8. No action in a rebuild", ""),
]
PRIORITY_ORDER = {"must": 0, "should": 1, "could": 2, "-": 3}
EFFORT_WORDS = {"S": "small", "M": "medium", "L": "large", "unknown": "unknown until run", "-": "-"}
IMPACT_WORDS = {
    "stops": "the step stops", "wrong_figure": "a wrong figure", "unrepeatable": "a result that cannot be repeated",
    "hidden_failure": "a failure nobody sees", "misleads": "misleading text", "security": "an exposed login",
    "upkeep": "clutter",
}
DISPOSITION_WORDS = {
    "fix_on_carry": "fix as the script is brought over", "write_new": "write new", "decide": "owner's decision",
    "observe": "note at first run", "moot": "no action in a rebuild", "defer": "deferred",
}
MOOT_WORDS = {
    "old_document": "the error is only in a document that is not carried over",
    "rebuilt_anyway": "a rebuild does this by its nature", "superseded": "another item removes the cause",
    "not_carried": "it concerns something that is not brought over", "other": "other",
}
NEEDS_WORDS = {"database": "the graph database", "gpu": "a graphics card", "model_server": "the model server",
               "network": "network access"}


def load_jsonl(path):
    out = []
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if line.strip():
            o = json.loads(line)
            o["_file"], o["_line"] = path.stem, n
            out.append(o)
    return out


def section_of(it):
    d = it["disposition"]
    if d == "decide":
        return "decision"
    if d in ("observe", "moot", "defer"):
        return d
    if it.get("place") in ("before", "first", "second"):
        return it["place"]
    if it["changes_figure"] in ("yes", "unknown"):
        return "second"
    return "before" if it["impact"] == "stops" else "first"


def row_link(rid, up=""):
    rec = rid.split("-")[1]
    return f"[{rid}]({up}{REGISTER}/{rec}.md#{rid.lower()})"


def cell(s):
    return str(s).replace("|", "\\|").replace("\n", " ")


def main():
    rows = {}
    for p in sorted(BATCHES.glob("*.jsonl")):
        for line in p.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                rows[r["id"]] = r
    sessions = json.loads((TRIAGE / "packets" / "sessions.json").read_text(encoding="utf-8"))
    review = {}
    if (TRIAGE / "review.json").exists():
        review = json.loads((TRIAGE / "review.json").read_text(encoding="utf-8"))

    lines = []
    for p in sorted(ITEMS.glob("*.jsonl")):
        lines += load_jsonl(p)
    items = [o for o in lines if o.get("type") == "item"]
    by_id = {it["id"]: it for it in items}
    for ch in review.get("changes") or []:
        if ch["item"] not in by_id:
            raise SystemExit(f"review.json: no item {ch['item']}")
        by_id[ch["item"]].update(ch.get("set") or {})
        by_id[ch["item"]].setdefault("_review", []).append(ch["why"])
    dropped = set(review.get("drop_baseline") or [])
    baselines = [o for o in lines if o.get("type") == "baseline" and f"{o['_file']}#{o['_line']}" not in dropped]
    baselines += [dict(b, _file="main") for b in (review.get("add_baseline") or [])]
    carries = [o for o in lines if o.get("type") == "carry"]
    attaches = [o for o in lines if o.get("type") == "attach"]

    # attach lines join the item that the owning session wrote for the group
    problems = []
    for it in items:
        it["attached"] = []
    for a in attaches:
        owner = None
        for s in sessions.values():
            if a["group"] in s.get("groups", {}):
                owner = s["groups"][a["group"]]["owner"]
        target = (review.get("attach_to") or {}).get(a["row"])
        cands = [by_id[target]] if target else \
            [it for it in items if it.get("group") == a["group"] and it["_file"] == owner] or \
            [it for it in items if it.get("group") == a["group"] and it["_file"] != a["_file"]]
        if not cands:
            problems.append(f"attach of {a['row']} to {a['group']}: no item found")
            continue
        cands[0]["attached"].append(a)

    row_item = {}
    for it in items:
        for rid in it.get("rows") or []:
            row_item[rid] = it
        for a in it["attached"]:
            row_item[a["row"]] = it
    for it in items:
        deps = []
        for d in it.get("depends_on") or []:
            if d.startswith("R-"):
                if d in row_item and row_item[d] is not it:
                    deps.append(row_item[d]["id"])
                elif d not in row_item:
                    deps.append(d)
            else:
                deps.append(d)
        it["deps"] = list(dict.fromkeys(deps))
        it["section"] = section_of(it)
    waiting = {}
    for it in items:
        for d in it["deps"]:
            waiting.setdefault(d, []).append(it["id"])

    def sort_key(it):
        return (PRIORITY_ORDER.get(it["priority"], 3), it.get("substep") or "", it["id"])

    def ilink(iid, here_step=None, up=""):
        if iid not in by_id:
            return row_link(iid, up) if iid.startswith("R-") else iid
        it = by_id[iid]
        if up:                                   # we are in steps/<here_step>.md
            return f"[{iid}](#{iid.lower()})" if it["step"] == here_step else f"[{iid}]({it['step']}.md#{iid.lower()})"
        return f"[{iid}](steps/{it['step']}.md#{iid.lower()})"

    def labels(it):
        out = []
        if it["priority"] != "-":
            out.append(f"**{it['priority']}**")
        if it["effort"] != "-":
            out.append(f"effort: {EFFORT_WORDS[it['effort']]}")
        out.append(f"if skipped: {IMPACT_WORDS[it['impact']]}")
        out.append(f"changes a figure: {it['changes_figure']}")
        if it.get("needs"):
            out.append("needs " + ", ".join(NEEDS_WORDS[n] for n in it["needs"]))
        if it.get("waits_for_capability") == "yes":
            out.append("matters only while the present design of this part is kept")
        return " · ".join(out)

    def render_item(it, step):
        up = "../"
        o = [f'<a id="{it["id"].lower()}"></a>', f"### {it['id']}: {it['title']}", ""]
        o.append(f"{DISPOSITION_WORDS[it['disposition']].capitalize()}"
                 + (f" (sub-step {it['substep']})" if it.get("substep") else "") + f" · {labels(it)}")
        o.append("")
        if it["disposition"] == "moot":
            o.append(f"- **Why no action:** {MOOT_WORDS.get(it.get('moot_kind'), '')}. {it.get('moot_reason', '')}")
        if it["disposition"] == "decide":
            o.append(f"- **The question:** {it['decision']['question']} Recommended: {it['decision']['recommend']} "
                     f"(the options are in [DECISIONS.md](../DECISIONS.md#{it['id'].lower()})).")
        if it.get("what_to_do"):
            head = {"observe": "What to note", "decide": "What to do, for the recommended option"}.get(
                it["disposition"], "What to do")
            o.append(f"- **{head}:** {it['what_to_do']}")
        if it.get("figures"):
            o.append(f"- **Figures affected:** {it['figures']}")
        if it.get("differs_from_rows"):
            o.append(f"- **Why this differs from what the register rows say about figures:** {it['differs_from_rows']}")
        if it.get("place_why"):
            o.append(f"- **Why it is in this section:** {it['place_why']}")
        if it.get("if_skipped") and it["disposition"] != "moot":
            o.append(f"- **If skipped:** {it['if_skipped']}")
        if it.get("done_when"):
            o.append(f"- **{'Come back to it' if it['disposition'] == 'defer' else 'Done when'}:** {it['done_when']}")
        if it.get("effort_basis") and it["disposition"] != "moot":
            o.append(f"- **What the effort estimate rests on:** {it['effort_basis']}")
        if it.get("docs_note"):
            o.append(f"- **For the new documents:** {it['docs_note']}")
        if it["deps"]:
            o.append("- **Needs first:** " + ", ".join(ilink(d, step, up) for d in it["deps"]))
        if waiting.get(it["id"]):
            o.append("- **Waiting on this:** " + ", ".join(ilink(d, step, up) for d in waiting[it["id"]]))
        if it.get("evidence"):
            o.append("- **Where in the old repository:** "
                     + "; ".join(f"`{e['path']}` line {e['line']}" for e in it["evidence"]))
        if it.get("rows"):
            o.append("- **Register rows:** " + ", ".join(row_link(r, "../") for r in it["rows"]))
        if it.get("walkthrough"):
            o.append("- **From the walkthrough alone** (no register row): " + "; ".join(it["walkthrough"]))
        if it["id"].startswith("F-N-"):
            o.append("- **From the rebuild plan alone** (no register row).")
        for a in it["attached"]:
            o.append(f"- **Also covers {row_link(a['row'], '../')}** "
                     f"(record {rows[a['row']]['record']}): {a['adds']}")
        for why in it.get("_review") or []:
            o.append(f"- **Changed at the second look:** {why}")
        o.append("")
        return o

    # ---------------------------------------------------------------- step sheets
    (TRIAGE / "steps").mkdir(exist_ok=True)
    by_step = {s: [it for it in items if it["step"] == s] for s in STEP_ORDER}
    carry_step = {}
    for c in carries:
        rec = rows[c["row"]]["record"]
        carry_step.setdefault(RECORD_STEP.get(rec, rec), []).append(c)
    for step in STEP_ORDER:
        its = by_step[step]
        name = "Whole repository" if step == "repo" else f"Step {step}" if step.startswith("A") else f"Phase {step}"
        o = [f"# Fix triage: {name.lower() if step == 'repo' else name}", "",
             f"{STEP_ABOUT[step][0].upper() + STEP_ABOUT[step][1:]}. Generated by `tools/build_triage.py` from the "
             "item files; do not edit by hand. How to read a sheet, and what each word means: "
             "[TRIAGE.md](../TRIAGE.md).", ""]
        counts = {}
        for it in its:
            counts[it["section"]] = counts.get(it["section"], 0) + 1
        o.append(f"{len(its)} items: "
                 + ", ".join(f"{counts.get(k, 0)} {w}" for k, w in (
                     ("before", "before the step can run"), ("first", "first pass"), ("second", "second pass"),
                     ("decision", "decisions"), ("observe", "to note at first run"), ("defer", "deferred"),
                     ("moot", "no action")) if counts.get(k)) + ".")
        o.append("")
        if step not in ("repo",) and not step.startswith("A"):
            o += ["The items of this phase were written from the register rows' own fields, with the scripts opened "
                  "only where the place or size of a change could not be judged otherwise. Which of them are worth "
                  "doing depends on what the capability work keeps of this phase; that is settled in a separate "
                  "document, and the items it bears on are marked.", ""]
        for key, title, intro in SECTIONS:
            sec = sorted((it for it in its if it["section"] == key), key=sort_key)
            if key == "baseline":
                bl = [b for b in baselines if b["step"] == step]
                o += [f"## {title}", ""]
                if bl:
                    o += ["Each figure is stored in the old repository in the file named; the rebuilt step should "
                          "give the same before any item of section 4 is applied.", "",
                          "| what | stored value | stored in |", "|---|---|---|"]
                    o += [f"| {cell(b['what'])} | {cell(b['value'])} | `{b['path']}` |" for b in bl]
                else:
                    o.append("No stored figure was named for this step.")
                o.append("")
                continue
            o += [f"## {title}", ""]
            if not sec:
                o += ["None.", ""]
                continue
            if intro:
                o += [intro, ""]
            for it in sec:
                o += render_item(it, step)
        cs = carry_step.get(step, [])
        if cs:
            o += ["## Fixes the old repository already holds", "",
                  "Nothing to change; when the file is brought over, make sure it is the version that has the fix.", "",
                  "| register row | file | how to tell |", "|---|---|---|"]
            o += [f"| {row_link(c['row'], '../')} | {('`' + c['script'] + '`') if c.get('script') else '-'} | "
                  f"{cell(c['check'])} |" for c in sorted(cs, key=lambda c: c["row"])]
            o.append("")
        (TRIAGE / "steps" / f"{step}.md").write_text("\n".join(o), encoding="utf-8")

    # ---------------------------------------------------------------- decisions
    decisions = sorted((it for it in items if it["disposition"] == "decide"),
                       key=lambda it: (STEP_ORDER.index(it["step"]), sort_key(it)))
    o = ["# Fix triage: decisions for the owner", "",
         "Every choice the triage found that is the project owner's to make, in build order. Each has the options, "
         "what each would change later, and a recommendation. Generated by `tools/build_triage.py`; do not edit by "
         "hand.", "",
         "| decision | step | question | recommended | changes a figure | items waiting on it |", "|---|---|---|---|---|---|"]
    for it in decisions:
        o.append(f"| [{it['id']}](#{it['id'].lower()}) | {it['step']} | {cell(it['decision']['question'])} | "
                 f"{cell(it['decision']['recommend'])} | {it['changes_figure']} | "
                 f"{', '.join(ilink(w) for w in waiting.get(it['id'], [])) or '-'} |")
    o.append("")
    for it in decisions:
        d = it["decision"]
        o += [f'<a id="{it["id"].lower()}"></a>', f"## {it['id']} (step {it['step']}): {d['question']}", "",
              f"{labels(it)}", "", "| option | what it leads to |", "|---|---|"]
        o += [f"| {cell(x['option'])} | {cell(x['consequence'])} |" for x in d["options"]]
        o += ["", f"**Recommended:** {d['recommend']}", "", f"**Why:** {d['why']}", ""]
        if it.get("figures"):
            o.append(f"**Figures affected:** {it['figures']}")
            o.append("")
        o.append(f"**The work, for the recommended option:** {it.get('what_to_do', '')} "
                 f"Done when: {it.get('done_when', '')}")
        o.append("")
        if it["deps"]:
            o += ["**Needs first:** " + ", ".join(ilink(x) for x in it["deps"]), ""]
        if waiting.get(it["id"]):
            o += ["**Waiting on this:** " + ", ".join(ilink(x) for x in waiting[it["id"]]), ""]
        allrows = (it.get("rows") or []) + [a["row"] for a in it["attached"]]
        if allrows:
            o += ["**Register rows:** " + ", ".join(row_link(r) for r in allrows), ""]
        o += [f"On the step sheet: {ilink(it['id'])}.", ""]
    (TRIAGE / "DECISIONS.md").write_text("\n".join(o), encoding="utf-8")

    # ---------------------------------------------------------------- carry-over
    o = ["# Fix triage: fixes the old repository already holds", "",
         f"{len(carries)} register rows describe a problem that the old repository's copy of the file no longer has. "
         "Nothing has to be changed for them. The risk in a rebuild is the opposite one: bringing over an earlier "
         "copy, or the wrong one of two versions. For each file, this is what to look for. Generated by "
         "`tools/build_triage.py`; do not edit by hand.", ""]
    by_script = {}
    for c in carries:
        by_script.setdefault(c.get("script") or "(not in a script)", []).append(c)
    for script in sorted(by_script):
        o += [f"## `{script}`" if not script.startswith("(") else f"## {script}", ""]
        for c in sorted(by_script[script], key=lambda c: c["row"]):
            ev = c.get("evidence")
            o.append(f"- {row_link(c['row'])}: {c['check']}"
                     + (f" (`{ev['path']}` line {ev['line']})" if ev else ""))
        o.append("")
    (TRIAGE / "CARRY_OVER.md").write_text("\n".join(o), encoding="utf-8")

    # ---------------------------------------------------------------- documents checklist
    noted = [it for it in items if (it.get("docs_note") or "").strip()]
    o = ["# Fix triage: what the new documents have to get right", "",
         "The old status documents, README, report and how-to guides are not carried over, so their errors need no "
         f"fix. They are a checklist for whoever writes the new documents: {len(noted)} points, by step. Generated by "
         "`tools/build_triage.py`; do not edit by hand.", ""]
    for step in STEP_ORDER:
        sec = [it for it in noted if it["step"] == step]
        if not sec:
            continue
        o += [f"## {'Whole repository' if step == 'repo' else step}", ""]
        for it in sorted(sec, key=lambda it: it["id"]):
            allrows = (it.get("rows") or []) + [a["row"] for a in it["attached"]]
            o.append(f"- {it['docs_note']} ({ilink(it['id'])}"
                     + (": " + ", ".join(row_link(r) for r in allrows) if allrows else "") + ")")
        o.append("")
    (TRIAGE / "DOCS_CHECKLIST.md").write_text("\n".join(o), encoding="utf-8")

    # ---------------------------------------------------------------- rows index
    carried = {c["row"] for c in carries}
    o = ["# Fix triage: where each register row went", "",
         "Every row of the reconciled register, and the item that covers it. Generated by `tools/build_triage.py`; "
         "do not edit by hand.", "", "| register row | verdict | went to |", "|---|---|---|"]
    unplaced = []
    for rid in sorted(rows, key=lambda i: (list(sessions).index(next(
            (s for s, v in sessions.items() if rows[i]["record"] in v["records"]), "main")), i)):
        r = rows[rid]
        if rid in row_item:
            it = row_item[rid]
            where = f"{ilink(it['id'])}: {cell(it['title'])} ({DISPOSITION_WORDS[it['disposition']]})"
        elif rid in carried:
            where = "already fixed in the old repository; see [CARRY_OVER.md](CARRY_OVER.md)"
        elif r["verdict"] in OPEN:
            where = "**not placed**"
            unplaced.append(rid)
        elif r["verdict"] == "fixed_in_repo":
            where = "already fixed in the old repository (no check written)"
        else:
            where = "left out: " + ("settled by a stored file" if r["verdict"] == "resolved" else "a deliberate absence")
        o.append(f"| {row_link(rid)} | {r['verdict'].replace('_', ' ')} | {where} |")
    o.append("")
    (TRIAGE / "ROWS.md").write_text("\n".join(o), encoding="utf-8")

    # ---------------------------------------------------------------- overview
    n_open = sum(1 for r in rows.values() if r["verdict"] in OPEN)
    n_placed = sum(1 for rid in row_item if rows[rid]["verdict"] in OPEN)
    n_left = sum(1 for r in rows.values() if r["verdict"] in ("resolved", "deliberate"))
    live = [it for it in items if it["disposition"] != "moot"]
    o = ["# Fix triage for the rebuild of ReTraceRx", ""]
    intro = TRIAGE / "intro.md"
    if intro.exists():
        o += [intro.read_text(encoding="utf-8").rstrip(), ""]
    o += ["## Counts", "",
          f"{len(items)} fix items cover {n_placed} of the {n_open} open rows of the reconciled register"
          + (f" ({len(unplaced)} not placed: {', '.join(unplaced)})" if unplaced else "") + ". "
          f"{sum(1 for it in items if it['id'].startswith('F-W-'))} items come from the walkthrough alone and "
          f"{sum(1 for it in items if it['id'].startswith('F-N-'))} from the rebuild plan alone. "
          f"{len(carries)} rows are fixes the old repository already holds ([CARRY_OVER.md](CARRY_OVER.md)); "
          f"{n_left} rows need nothing (settled by a stored file, or a deliberate absence). "
          "[ROWS.md](ROWS.md) shows where every row went.", "",
          "| step | items | before the step can run | first pass | second pass | decisions | to note at first run | deferred | no action | of which must |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for step in STEP_ORDER:
        its = by_step[step]
        c = {k: sum(1 for it in its if it["section"] == k) for k in
             ("before", "first", "second", "decision", "observe", "defer", "moot")}
        o.append(f"| [{'whole repository' if step == 'repo' else step}](steps/{step}.md): {STEP_ABOUT[step]} | "
                 f"{len(its)} | {c['before']} | {c['first']} | {c['second']} | {c['decision']} | {c['observe']} | "
                 f"{c['defer']} | {c['moot']} | {sum(1 for it in its if it['priority'] == 'must')} |")
    c = {k: sum(1 for it in items if it["section"] == k) for k in
         ("before", "first", "second", "decision", "observe", "defer", "moot")}
    o.append(f"| **all** | **{len(items)}** | {c['before']} | {c['first']} | {c['second']} | {c['decision']} | "
             f"{c['observe']} | {c['defer']} | {c['moot']} | {sum(1 for it in items if it['priority'] == 'must')} |")
    o.append("")
    eff = {e: sum(1 for it in live if it["effort"] == e) for e in ("S", "M", "L", "unknown")}
    o += [f"Of the {len(live)} items that ask for something to be done, decided or noted: effort small {eff['S']}, "
          f"medium {eff['M']}, large {eff['L']}, unknown until run {eff['unknown']}. "
          f"{sum(1 for it in live if it.get('waits_for_capability') == 'yes')} matter only while the present design "
          "of their part is kept. "
          f"{sum(1 for it in live if set(it.get('needs') or []) & {'gpu', 'model_server'})} need a graphics card or "
          "the model server to do or to test.", ""]

    o += ["## Decisions for the owner", "",
          "In build order. The options and the reasons are in [DECISIONS.md](DECISIONS.md).", "",
          "| decision | step | question | recommended |", "|---|---|---|---|"]
    o += [f"| {ilink(it['id'])} | {it['step']} | {cell(it['decision']['question'])} | {cell(it['decision']['recommend'])} |"
          for it in decisions]
    o.append("")

    o += ["## Items that change a figure, or may", "",
          "Fixes in the second pass of their step are applied after the stored figures are reproduced, one at a "
          "time. A decision says in its recommendation when its change is made. The few fixes marked 'before' or "
          "'first pass' fix which input or which version the step uses (a named release, a pinned version), so "
          "they have to be in place before the baseline is run; the item says why.", "",
          "| item | step | when | what | changes a figure | figures affected | priority | effort |",
          "|---|---|---|---|---|---|---|---|"]
    for it in sorted((it for it in items if it["changes_figure"] in ("yes", "unknown") and it["disposition"] != "moot"),
                     key=lambda it: (STEP_ORDER.index(it["step"]), sort_key(it))):
        o.append(f"| {ilink(it['id'])} | {it['step']} | {WHEN_WORDS[it['section']]} | {cell(it['title'])} | "
                 f"{it['changes_figure']} | {cell(it.get('figures', ''))} | {it['priority']} | "
                 f"{EFFORT_WORDS[it['effort']]} |")
    o.append("")

    o += ["## The must items, in build order", "",
          "The shortest list that gets the rebuild through each step with results that can be trusted. "
          "The step sheets hold these and everything else, with what to do and how to tell it is done.", "",
          "| item | step | what | kind | if skipped | effort | changes a figure |", "|---|---|---|---|---|---|---|"]
    for it in sorted((it for it in items if it["priority"] == "must"),
                     key=lambda it: (STEP_ORDER.index(it["step"]), SECTIONS_ORDER[it["section"]], sort_key(it))):
        o.append(f"| {ilink(it['id'])} | {it['step']}{(' ' + it['substep']) if it.get('substep') and it['substep'] != it['step'] else ''} | "
                 f"{cell(it['title'])} | {DISPOSITION_WORDS[it['disposition']]} | {IMPACT_WORDS[it['impact']]} | "
                 f"{EFFORT_WORDS[it['effort']]} | {it['changes_figure']} |")
    o.append("")
    outro = TRIAGE / "outro.md"
    if outro.exists():
        o += [outro.read_text(encoding="utf-8").rstrip(), ""]
    (TRIAGE / "TRIAGE.md").write_text("\n".join(o), encoding="utf-8")

    print(f"{len(items)} items, {len(attaches)} attached rows, {len(carries)} carry checks, {len(baselines)} baselines, "
          f"{len(decisions)} decisions -> {TRIAGE}")
    print(f"open rows placed: {n_placed} of {n_open}")
    for p in problems:
        print("PROBLEM:", p)


SECTIONS_ORDER = {k: n for n, (k, _, _) in enumerate(SECTIONS)}
WHEN_WORDS = {"before": "before", "first": "first pass", "second": "second pass", "decision": "decision",
              "observe": "note at first run", "defer": "deferred"}

if __name__ == "__main__":
    main()
