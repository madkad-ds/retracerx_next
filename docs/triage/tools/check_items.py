#!/usr/bin/env python3
"""Test the item files of the fix triage.

Usage:  python3 -I docs/triage/tools/check_items.py docs/triage/items/T01.jsonl   one session's file
        python3 -I docs/triage/tools/check_items.py --all                         every file, and the
                                                                                 tests that cross files

The fields, the allowed values and the rules are in docs/triage/CONVENTIONS.md. Exit status 1 if
anything is reported as a PROBLEM; lines marked NOTE do not fail the run.
"""
import json
import pathlib
import re
import sys

TRIAGE = pathlib.Path(__file__).resolve().parents[1]
REPO = TRIAGE.parents[1]
ITEMS = TRIAGE / "items"
BATCHES = REPO / "docs" / "reconciliation" / "batches"

OPEN = {"confirmed", "contradicted", "cannot_check"}
STEPS = {"A0", "A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8", "B", "C", "D", "E", "repo"}
PHASE_A = {"A0", "A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8"}
DISPOSITIONS = {"fix_on_carry", "write_new", "decide", "observe", "moot", "defer"}
YESNO = {"yes", "no", "unknown"}
PRIORITIES = {"must", "should", "could"}
EFFORTS = {"S", "M", "L", "unknown"}
IMPACTS = {"stops", "wrong_figure", "unrepeatable", "hidden_failure", "misleads", "security", "upkeep"}
NEEDS = {"database", "gpu", "model_server", "network"}
MOOT_KINDS = {"old_document", "rebuilt_anyway", "superseded", "not_carried", "other"}
ITEM_FIELDS = ["id", "step", "substep", "title", "rows", "group", "disposition", "changes_figure", "figures",
               "priority", "effort", "effort_basis", "impact", "if_skipped", "what_to_do", "done_when",
               "depends_on", "needs", "waits_for_capability", "evidence", "docs_note"]
WORD_LIMITS = {"title": 18, "figures": 45, "effort_basis": 30, "if_skipped": 35, "what_to_do": 90,
               "done_when": 45, "docs_note": 45, "moot_reason": 45, "differs_from_rows": 45}
ID_RE = re.compile(r"^F-[A-Za-z0-9]+-\d{2,3}$")
WINDOW = 5


def norm(s):
    return re.sub(r"\s+", " ", re.sub(r"[*`]", "", s)).strip()


def words(s):
    return len(s.split())


def load_rows():
    rows = {}
    for p in sorted(BATCHES.glob("*.jsonl")):
        for line in p.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                rows[r["id"]] = r
    return rows


def check_snippet(ev):
    path = REPO / ev.get("path", "")
    if not ev.get("path") or not path.is_file():
        return f"no such file: {ev.get('path')}"
    snippet, line = ev.get("snippet"), ev.get("line")
    if not snippet or not isinstance(line, int):
        return f"{ev['path']}: needs 'line' (a number) and 'snippet'"
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    lo, hi = max(0, line - 1 - WINDOW), min(len(lines), line + WINDOW)
    if norm(snippet) not in norm(" ".join(lines[lo:hi])):
        return f"{ev['path']}:{line}: snippet not found within {WINDOW} lines: {snippet[:60]!r}"
    return None


def rows_say(ids, rows):
    vals = {rows[i]["changes_results_if_fixed"] for i in ids if i in rows}
    return "yes" if "yes" in vals else "unknown" if "unknown" in vals else "no"


def load_review():
    """The second look's changes (docs/triage/review.json), by item id; see build_triage.py."""
    p = TRIAGE / "review.json"
    changes = {}
    if p.exists():
        for ch in json.loads(p.read_text(encoding="utf-8")).get("changes") or []:
            changes.setdefault(ch["item"], {}).update(ch.get("set") or {})
    return changes


def check_file(path, rows, session, review=None):
    """Return (problems, notes, lines) for one file."""
    problems, notes, lines = [], [], []
    review = review or {}
    name = path.name
    for n, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not raw.strip():
            continue
        try:
            o = json.loads(raw)
        except json.JSONDecodeError as e:
            problems.append(f"{name}:{n}: not valid JSON ({e})")
            continue
        o["_file"], o["_line"] = path.stem, n
        if o.get("type") == "item" and o.get("id") in review:
            o.update(review[o["id"]])
        lines.append(o)
        t, where = o.get("type"), f"{name}:{n}"
        if t == "item":
            where = f"{name}:{n} {o.get('id', '?')}"
            for f in ITEM_FIELDS:
                if f not in o:
                    problems.append(f"{where}: field '{f}' is missing")
            if not ID_RE.match(str(o.get("id", ""))):
                problems.append(f"{where}: id must look like F-A1-03")
            d = o.get("disposition")
            for f, allowed in (("step", STEPS), ("disposition", DISPOSITIONS), ("changes_figure", YESNO),
                               ("impact", IMPACTS), ("waits_for_capability", {"yes", "no"})):
                if o.get(f) not in allowed:
                    problems.append(f"{where}: {f} is {o.get(f)!r}; allowed: {sorted(allowed)}")
            if o.get("priority") not in PRIORITIES and not (d == "moot" and o.get("priority") == "-"):
                problems.append(f"{where}: priority is {o.get('priority')!r}")
            if o.get("effort") not in EFFORTS and not (d == "moot" and o.get("effort") == "-"):
                problems.append(f"{where}: effort is {o.get('effort')!r}")
            if o.get("priority") == "could" and d not in ("moot", "defer") and \
                    o.get("impact") in ("wrong_figure", "unrepeatable", "hidden_failure"):
                problems.append(f"{where}: impact {o['impact']} with priority could; the rubric gives it at least should")
            if "place" in o and (o["place"] not in ("before", "first", "second")
                                 or d not in ("fix_on_carry", "write_new") or not (o.get("place_why") or "").strip()):
                problems.append(f"{where}: place must be before, first or second, on a fix_on_carry or write_new "
                                "item, with place_why")
            for x in o.get("needs") or []:
                if x not in NEEDS:
                    problems.append(f"{where}: needs has {x!r}; allowed: {sorted(NEEDS)}")
            ids = o.get("rows") or []
            for i in ids:
                if i not in rows:
                    problems.append(f"{where}: unknown register row {i}")
                elif rows[i]["verdict"] not in OPEN:
                    notes.append(f"{where}: row {i} is closed ({rows[i]['verdict']}); it needs no item")
            if not ids and not (o.get("walkthrough") or str(o.get("id", "")).startswith("F-N-")):
                problems.append(f"{where}: no rows (only F-W items with 'walkthrough' and F-N items may have none)")
            if ids and all(i in rows for i in ids):
                say = rows_say(ids, rows)
                if o.get("changes_figure") != say and not (o.get("differs_from_rows") or "").strip():
                    problems.append(f"{where}: changes_figure is {o.get('changes_figure')!r} but the rows say {say!r}; "
                                    "give differs_from_rows")
            if o.get("changes_figure") in ("yes", "unknown") and d not in ("moot",) and not (o.get("figures") or "").strip():
                problems.append(f"{where}: changes_figure is {o.get('changes_figure')} but 'figures' is empty")
            if d == "decide":
                dec = o.get("decision") or {}
                if not (dec.get("question") and dec.get("recommend") and dec.get("why")
                        and len(dec.get("options") or []) >= 2
                        and all(x.get("option") and x.get("consequence") for x in dec["options"])):
                    problems.append(f"{where}: a decide item needs decision.question, at least two options each with "
                                    "option and consequence, recommend and why")
            if d == "moot":
                if o.get("moot_kind") not in MOOT_KINDS or not (o.get("moot_reason") or "").strip():
                    problems.append(f"{where}: a moot item needs moot_kind {sorted(MOOT_KINDS)} and moot_reason")
                if o.get("moot_kind") == "old_document" and not (o.get("docs_note") or "").strip():
                    problems.append(f"{where}: moot as old_document needs docs_note")
            else:
                for f in ("title", "if_skipped", "effort_basis"):
                    if not (o.get(f) or "").strip():
                        problems.append(f"{where}: '{f}' is empty")
                if d != "defer" and not (o.get("what_to_do") or "").strip():
                    problems.append(f"{where}: 'what_to_do' is empty")
                if not (o.get("done_when") or "").strip():
                    problems.append(f"{where}: 'done_when' is empty")
            if d == "fix_on_carry" and o.get("step") in PHASE_A and not o.get("evidence"):
                problems.append(f"{where}: a fix_on_carry item of Phase A needs evidence")
            for ev in o.get("evidence") or []:
                bad = check_snippet(ev)
                if bad:
                    problems.append(f"{where}: evidence: {bad}")
            for f, limit in WORD_LIMITS.items():
                if isinstance(o.get(f), str) and words(o[f]) > limit * 1.25:
                    notes.append(f"{where}: '{f}' has {words(o[f])} words (limit {limit})")
        elif t == "attach":
            if o.get("row") not in rows:
                problems.append(f"{where}: attach: unknown register row {o.get('row')}")
            if not re.match(r"^G\d\d$", str(o.get("group", ""))) or not (o.get("adds") or "").strip():
                problems.append(f"{where}: attach needs group (G01 …) and adds")
            elif session and o["group"] not in session.get("groups", {}):
                problems.append(f"{where}: attach: group {o['group']} is not one of this session's groups")
            elif session and session["groups"][o["group"]]["owner"] == path.stem:
                problems.append(f"{where}: attach: this session owns {o['group']}; put the row in the item's rows")
        elif t == "carry":
            r = rows.get(o.get("row"))
            if r is None:
                problems.append(f"{where}: carry: unknown register row {o.get('row')}")
            elif r["verdict"] != "fixed_in_repo":
                problems.append(f"{where}: carry: row {o['row']} is not fixed_in_repo")
            if not (o.get("check") or "").strip() or "script" not in o:
                problems.append(f"{where}: carry needs script (may be \"\") and check")
            if o.get("evidence"):
                bad = check_snippet(o["evidence"])
                if bad:
                    problems.append(f"{where}: carry evidence: {bad}")
        elif t == "baseline":
            for f in ("step", "what", "value", "path", "find"):
                if not str(o.get(f, "")).strip():
                    problems.append(f"{where}: baseline: '{f}' is missing")
            if o.get("step") not in STEPS:
                problems.append(f"{where}: baseline: step is {o.get('step')!r}")
            p = REPO / str(o.get("path", ""))
            if not p.is_file():
                problems.append(f"{where}: baseline: no such file {o.get('path')}")
            elif str(o.get("find", "")) not in p.read_text(encoding="utf-8", errors="replace"):
                problems.append(f"{where}: baseline: text {o.get('find')!r} not found in {o.get('path')}")
        elif t == "row_doubt":
            if o.get("row") not in rows or not (o.get("note") or "").strip():
                problems.append(f"{where}: row_doubt needs an existing row and a note")
            notes.append(f"{where}: ROW DOUBT {o.get('row')}: {(o.get('note') or '')[:160]}")
        else:
            problems.append(f"{where}: type is {t!r}; allowed: item, attach, carry, baseline, row_doubt")

    # within the file: ids unique, each row once, dependencies, coverage of the session's rows
    items = [o for o in lines if o.get("type") == "item"]
    seen_ids, placed = set(), {}
    for o in items:
        if o.get("id") in seen_ids:
            problems.append(f"{name}: item id {o['id']} is used twice")
        seen_ids.add(o.get("id"))
        for i in o.get("rows") or []:
            placed.setdefault(i, []).append(o.get("id"))
    for o in lines:
        if o.get("type") == "attach":
            placed.setdefault(o.get("row"), []).append(f"attach to {o.get('group')}")
    for i, where in placed.items():
        if len(where) > 1:
            problems.append(f"{name}: row {i} is placed {len(where)} times: {where}")
    for o in items:
        for dep in o.get("depends_on") or []:
            if dep.startswith("F-") and dep not in seen_ids:
                problems.append(f"{name}: {o.get('id')}: depends_on {dep} is not an item of this file "
                                "(use a register row id for another session's work)")
            elif dep.startswith("R-") and dep not in rows:
                problems.append(f"{name}: {o.get('id')}: depends_on {dep} is not a register row")
            elif not dep.startswith(("F-", "R-")):
                problems.append(f"{name}: {o.get('id')}: depends_on {dep!r} is neither an item id nor a row id")
    if session and session.get("records"):
        missing = [i for i in session["open"] if i not in placed]
        if missing:
            problems.append(f"{name}: {len(missing)} open rows not yet placed: {' '.join(missing)}")
        carried = {o.get("row") for o in lines if o.get("type") == "carry"}
        missing = [i for i in session["fixed"] if i not in carried]
        if missing:
            problems.append(f"{name}: {len(missing)} fixed rows with no carry line: {' '.join(missing)}")
        foreign = [i for i in placed if i in rows and rows[i]["record"] not in session["records"]]
        if foreign:
            problems.append(f"{name}: rows of another session's records: {' '.join(foreign)}")
        steps_with_items = {o.get("step") for o in items if o.get("disposition") in ("fix_on_carry", "write_new")}
        steps_with_baseline = {o.get("step") for o in lines if o.get("type") == "baseline"}
        for s in sorted(steps_with_items - steps_with_baseline - {"repo"}):
            notes.append(f"{name}: step {s} has fixes but no baseline line")
    return problems, notes, lines


def main():
    rows = load_rows()
    sessions = json.loads((TRIAGE / "packets" / "sessions.json").read_text(encoding="utf-8"))
    review = load_review()
    do_all = "--all" in sys.argv
    paths = sorted(ITEMS.glob("*.jsonl")) if do_all else [pathlib.Path(a) for a in sys.argv[1:] if not a.startswith("--")]
    if not paths:
        sys.exit(__doc__)
    problems, notes, everything = [], [], []
    for p in paths:
        pr, no, lines = check_file(p, rows, sessions.get(p.stem), review)
        problems += pr
        notes += no
        everything += lines
        kinds = {}
        for o in lines:
            kinds[o.get("type")] = kinds.get(o.get("type"), 0) + 1
        print(f"{p.name}: " + ", ".join(f"{v} {k}" for k, v in sorted(kinds.items(), key=lambda x: str(x[0]))))

    if do_all:
        items = [o for o in everything if o.get("type") == "item"]
        ids = {}
        for o in items:
            ids.setdefault(o.get("id"), []).append(o["_file"])
        for i, files in ids.items():
            if len(files) > 1:
                problems.append(f"item id {i} is used in {files}")
        placed = {}
        for o in items:
            for i in o.get("rows") or []:
                placed.setdefault(i, []).append(o.get("id"))
        for o in everything:
            if o.get("type") == "attach":
                placed.setdefault(o.get("row"), []).append("attach")
                owners = [x for x in items if x.get("group") == o.get("group")
                          and x["_file"] != o["_file"]]
                if not owners:
                    problems.append(f"{o['_file']}: attach of {o.get('row')} to {o.get('group')}: no other session "
                                    "has an item with that group")
        open_rows = [i for i, r in rows.items() if r["verdict"] in OPEN]
        missing = [i for i in open_rows if i not in placed]
        twice = [i for i, w in placed.items() if len(w) > 1]
        if missing:
            problems.append(f"{len(missing)} open rows placed nowhere: {' '.join(missing)}")
        if twice:
            problems.append(f"rows placed more than once: {' '.join(twice)}")
        for o in items:
            for dep in o.get("depends_on") or []:
                if dep.startswith("R-") and dep in rows and dep not in placed and rows[dep]["verdict"] in OPEN:
                    problems.append(f"{o.get('id')}: depends_on {dep}, which no item covers")
        print(f"all files: {len(items)} items; {len([i for i in open_rows if i in placed])} of {len(open_rows)} "
              "open rows placed")

    for x in notes:
        print("NOTE:", x)
    for x in problems:
        print("PROBLEM:", x)
    print(f"{len(problems)} problems, {len(notes)} notes")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
