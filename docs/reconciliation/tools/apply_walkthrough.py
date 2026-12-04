#!/usr/bin/env python3
"""Add the register's corrections and additions to the walkthrough, removing nothing.

Usage:  python3 -I docs/reconciliation/tools/apply_walkthrough.py [--check]

Reads   docs/walkthrough/archive-v2/*.md             the walkthrough as it stood before any addition
        docs/reconciliation/batches/*.jsonl          the register rows
        docs/reconciliation/walkthrough/W*.jsonl     what each walkthrough session reported
                                                     (format: WALKTHROUGH_BRIEF.md)
        docs/reconciliation/walkthrough/groups.json  which rows each session had to place
        docs/reconciliation/walkthrough/review.json  the main session's decisions on those reports:
            "drop":    {"W3#12": "why this correction is not taken"}      (file # line number)
            "reword":  {"W3#12": "the correction text to print instead"}
            "requote": {"W3#12": {"line": 114, "quote": "…"}}
            "what":    {"W3#12": "wrong"}
            "place":   {"R-A7-05": [{"module": "M04", "section": "4"}]}   (replaces the sessions'
                                                                          answer for the row; [] = nowhere)
            "add":     [{"module", "line", "quote", "what", "rows", "correction"}]
        docs/reconciliation/walkthrough/extra_<module>.md   (optional) text for the end of the
                                                     module's added section; extra_README.md goes
                                                     at the end of the README and before the
                                                     contents of the single-file edition
Writes  docs/walkthrough/M*.md, README.md, ReTraceRx_Walkthrough.md

Every output file is the archive-v2 file with blocks inserted between two marker lines. The
tool refuses to write a file whose present text, with the marked blocks taken out, differs from
the archive-v2 file (someone has edited it by hand), and it proves the same of what it writes.
Running it twice gives the same files. With --check nothing is written.
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
WALK = ROOT.parent / "walkthrough"
PRISTINE = WALK / "archive-v2"
REPORTS = ROOT / "walkthrough"
COMBINED = "ReTraceRx_Walkthrough.md"
DATE = "4 December 2026"
START, END = "<!-- register-addition:start -->", "<!-- register-addition:end -->"
STRIP = re.compile(re.escape(START) + r"\n.*?" + re.escape(END) + r"\n\n", re.S)
SECTION = "Corrections and additions from the reconciled register"
OPEN = {"confirmed", "contradicted", "cannot_check"}
MARK = {"status": "⚠", "chat": "💬", "new": "🔴"}
WHAT = {
    "wrong": "This is not right.",
    "partly_true": "This is true only in part.",
    "out_of_date": "This has since been settled.",
}
WINDOW = 3                                   # lines either side of a reported line

problems = []


def norm(s):
    """Collapse white space, and write a link to another module the way the single file does."""
    s = re.sub(r"\]\(M(\d\d)-[^)#]*\.md(#[^)]*)?\)", lambda m: f"](#m{m.group(1)})", s)
    return " ".join(s.split())


def load_jsonl(path):
    out = []
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if line.strip():
            try:
                out.append((n, json.loads(line)))
            except json.JSONDecodeError as e:
                problems.append(f"{path.name} line {n}: not JSON ({e})")
    return out


def chunk(text):
    return f"{START}\n\n{text.strip()}\n\n{END}\n\n"


def row_link(rid):
    return f"[{rid}](../reconciliation/register/{rid.split('-')[1]}.md#{rid.lower()})"


def block_end(lines, i):
    """Index of the line after the block (run of non-blank lines) that holds line i, past one blank line."""
    while i < len(lines) and lines[i].strip():
        i += 1
    return min(i + 1, len(lines))


def find_quote(lines, quote, lo, hi, near=None):
    """Index of the line in lines[lo:hi] whose text holds the quote; prefer one near `near`."""
    q = norm(quote)
    hits = [i for i in range(lo, hi) if q in norm(lines[i])]
    if not hits:                             # a quote can run over a line break
        hits = [i for i in range(lo, hi - 1) if q in norm(lines[i] + " " + lines[i + 1])]
    if not hits:
        return None
    if near is not None:
        close = [i for i in hits if abs(i - near) <= WINDOW]
        return close[0] if close else None
    return hits[0]


def headings(lines, lo, hi, level):
    """[(index, number or None, title)] of the section headings of one module."""
    out = []
    for i in range(lo, hi):
        if lines[i].startswith(level + " "):
            title = lines[i][len(level) + 1:].strip()
            m = re.match(r"(\d+)\. (.*)", title)
            out.append((i, m.group(1) if m else None, m.group(2) if m else title))
    return out


def gather(rows):
    """Corrections and placements per module, after the main session's review."""
    review = {}
    if (REPORTS / "review.json").exists():
        review = json.loads((REPORTS / "review.json").read_text(encoding="utf-8"))
    groups = json.loads((REPORTS / "groups.json").read_text(encoding="utf-8"))
    corrections, answers, doubts, seen_keys = {}, {}, [], set()
    for path in sorted(REPORTS.glob("W*.jsonl")):
        for n, e in load_jsonl(path):
            key = f"{path.stem}#{n}"
            seen_keys.add(key)
            kind = e.get("type")
            if kind == "correction":
                if key in review.get("drop", {}):
                    continue
                e = dict(e, key=key)
                e.update(review.get("requote", {}).get(key, {}))
                e["correction"] = review.get("reword", {}).get(key, e.get("correction", ""))
                e["what"] = review.get("what", {}).get(key, e.get("what"))
                corrections.setdefault(e.get("module"), []).append(e)
            elif kind == "row":
                answers.setdefault(e.get("row"), []).append(dict(e, key=key))
            elif kind == "row_doubt":
                doubts.append(f"{key}: {e.get('row')}: {e.get('note', '')}")
            else:
                problems.append(f"{key}: unknown type {kind!r}")
    for e in review.get("add", []):
        corrections.setdefault(e["module"], []).append(dict(e, key="main"))
    for name in ("drop", "reword", "requote", "what"):
        for key in review.get(name, {}):
            if key not in seen_keys:
                problems.append(f"review.json {name}: no report line {key}")

    for module, items in corrections.items():
        for e in items:
            if e.get("what") not in WHAT:
                problems.append(f"{e['key']}: 'what' is {e.get('what')!r}")
            if not e.get("correction", "").strip():
                problems.append(f"{e['key']}: empty correction")
            for rid in e.get("rows", []):
                if rid not in rows:
                    problems.append(f"{e['key']}: unknown row {rid}")

    additions, unplaced, said = {}, [], 0
    must = sorted({rid for g in groups.values() for rid in g["must_place"]})
    for rid in must:
        if rid not in rows:
            problems.append(f"groups.json: unknown row {rid} (run walkthrough_digest.py again)")
            continue
        if rid in review.get("place", {}):
            places = review["place"][rid]
        else:
            got = answers.get(rid, [])
            asked = [name for name, g in groups.items() if rid in g["must_place"]]
            answered = {a["key"].split("#")[0] for a in got}
            for name in asked:
                if name not in answered and (REPORTS / f"{name}.jsonl").exists():
                    problems.append(f"{name}: no 'row' line for {rid}")
            places = [a for a in got if a.get("disposition") == "add"]
            if not places:
                if any(a.get("disposition") == "already_said" for a in got):
                    said += 1
                elif got:
                    unplaced.append(rid)
        for p in places:
            additions.setdefault(p["module"], {}).setdefault(str(p.get("section", "traps")), [])
            if rid not in additions[p["module"]][str(p.get("section", "traps"))]:
                additions[p["module"]][str(p.get("section", "traps"))].append(rid)
    for rid in review.get("place", {}):
        if rid not in rows:
            problems.append(f"review.json place: unknown row {rid}")
    return corrections, additions, unplaced, said, doubts


def build(lines, lo, hi, module, corrections, additions, rows, level, extra, top_at):
    """Insertions for one module's text lines[lo:hi]: {index to insert before: [chunks]}."""
    ins = {}
    heads = headings(lines, lo, hi, level)
    by_number = {num: title for _, num, title in heads if num}

    def where(i):
        last = "the opening"
        for at, num, title in heads:
            if at <= i:
                last = f"section {num}" if num else f"\"{title}\""
        return last

    table = []
    for e in corrections:
        near = e["line"] - 1 + lo if level == "##" and isinstance(e.get("line"), int) else None
        i = find_quote(lines, e["quote"], lo, hi, near)
        if i is None:
            problems.append(f"{e['key']}: {module}: quote not found"
                            + (f" near line {e.get('line')}" if near is not None else " in the single file")
                            + f": {e['quote'][:60]!r}")
            continue
        refs = ", ".join(row_link(r) for r in e.get("rows", []))
        note = (f"> **Correction added {DATE}.** The text above says: \"{e['quote'].strip()}\". "
                f"{WHAT.get(e['what'], '')} {e['correction'].strip()}"
                + (f" Register row{'s' if len(e.get('rows', [])) > 1 else ''}: {refs}." if refs else ""))
        ins.setdefault(block_end(lines, i), []).append(chunk(note))
        cell = lambda s: s.strip().replace("|", "\\|").replace("\n", " ")
        table.append(f"| {where(i)[0].upper() + where(i)[1:]} | \"{cell(e['quote'])}\" | {cell(e['correction'])} | {refs or 'none'} |")

    n_add = sum(len(v) for v in additions.values())
    body = [f"{level} {SECTION} (added {DATE})", ""]
    body += [
        "This section was added after the module was written. Nothing above it has been removed or "
        "reworded. Where a statement above needed a correction, a note beginning \"Correction "
        "added\" stands directly below the paragraph, list or table that holds it. The source is the "
        "reconciled register in [docs/reconciliation/](../reconciliation/REGISTER.md): a list of "
        f"{len(rows)} checked points, made by comparing the records of the chats in which the project "
        "was built with the code, the stored files and this walkthrough. Each point has an identifier "
        "such as R-A7-01, which links to the full entry and its evidence.", ""]
    if table:
        body += [f"{level}# Statements in this module that are corrected", "",
                 "| Where | The module says | What is right | Register row |", "|---|---|---|---|"] + table + [""]
    if n_add:
        body += [f"{level}# Points this module did not have", "",
                 "Each line is the title of a register entry that is still open, which means the "
                 "problem is still in the repository or could not be ruled out without running the "
                 "project. Three marks say where the point was first written down: ⚠ in the "
                 "project's own STATUS documents; 💬 in the chat records; 🔴 nowhere, it was found "
                 "while the register was being built. \"Stops or misleads a re-run\" means that "
                 "someone rebuilding the project from a fresh copy would be halted, or would get a "
                 "different result without being told.", ""]
        order = [num for _, num, _ in heads if num and num in additions] + [k for k in additions if k not in by_number]
        for num in order:
            title = by_number.get(num)
            body.append(f"**Belongs with section {num}, \"{title}\"**" if title else "**Belongs with no single section**")
            body.append("")
            ids = sorted(additions[num], key=lambda r: (
                not (rows[r]["blocks_rerun"] == "yes" or rows[r]["changes_results_if_fixed"] == "yes"),
                [int(x) if x.isdigit() else x for x in re.split(r"(\d+)", r)]))
            for rid in ids:
                r = rows[rid]
                flags = ""
                if r["blocks_rerun"] == "yes":
                    flags += " *Stops or misleads a re-run.*"
                if r["changes_results_if_fixed"] == "yes":
                    flags += " *Fixing it would change a reported figure.*"
                body.append(f"- {MARK[r['mark']]} {r['title'].rstrip('.')}.{flags} ({row_link(rid)})")
            body.append("")
    if not table and not n_add and not extra:
        body += ["The comparison found no statement in this module that needed a correction, and no "
                 "open register entry that belongs here and is missing.", ""]
    if extra:
        body += [re.sub(r"(?m)^### ", "#### ", extra.strip()) if level == "###" else extra.strip(), ""]

    foot = [i for i in range(lo, hi) if lines[i].startswith("*Re-checked on")]
    end_at = foot[-1] - 1 if foot and lines[foot[-1] - 1].strip() == "---" else None
    if end_at is None:
        problems.append(f"{module}: closing line '*Re-checked on' not found; section not added")
    else:
        ins.setdefault(end_at, []).append(chunk("\n".join(body)))

    n = len(table)
    first = (f"{n} statement{'s' if n != 1 else ''} below carr{'ies' if n == 1 else 'y'} a correction note "
             "directly underneath" if n else "No statement below needed a correction")
    second = (f"{n_add} further point{'s' if n_add != 1 else ''} {'is' if n_add == 1 else 'are'} listed" if n_add
              else "the outcome is recorded")
    ins.setdefault(top_at, []).insert(0, chunk(
        f"> **Added {DATE}.** This module has been compared with the reconciled register in "
        f"[docs/reconciliation/](../reconciliation/REGISTER.md). {first}, and {second} in the last "
        f"section, \"{SECTION}\". The text written on 14 November 2026 is unchanged."))
    return ins, n, n_add


def assemble(lines, ins):
    out = []
    for i, line in enumerate(lines):
        out += ins.get(i, [])
        out.append(line + "\n")
    out += ins.get(len(lines), [])
    return "".join(out)


def write(name, new, check):
    old_text = (PRISTINE / name).read_text(encoding="utf-8")
    same = lambda a: STRIP.sub("", a).rstrip("\n") == old_text.rstrip("\n")
    if not same(new):
        problems.append(f"{name}: the new text without its marked blocks is not the archive-v2 text; not written")
        return
    target = WALK / name
    now = target.read_text(encoding="utf-8")
    if not same(now):
        problems.append(f"{name}: edited by hand since archive-v2 (outside the marked blocks); not written")
        return
    if not check and now != new:
        target.write_text(new, encoding="utf-8")
    print(f"  {name}: {new.count(START)} blocks added, {len(new.splitlines()) - len(old_text.splitlines())} lines"
          + ("" if now != new else " (no change)"))


def main():
    check = "--check" in sys.argv
    rows = {}
    for path in sorted((ROOT / "batches").glob("*.jsonl")):
        for _, r in load_jsonl(path):
            rows[r["id"]] = r
    corrections, additions, unplaced, said, doubts = gather(rows)

    modules = sorted(p.name for p in PRISTINE.glob("M[0-9][0-9]-*.md"))
    combined = (PRISTINE / COMBINED).read_text(encoding="utf-8").splitlines()
    anchors = [i for i, l in enumerate(combined) if re.fullmatch(r'<a id="[a-z0-9]+"></a>', l.strip())]
    combined_ins, totals = {}, []
    for name in modules:
        module = name[:3]
        extra_path = REPORTS / f"extra_{module}.md"
        extra = extra_path.read_text(encoding="utf-8") if extra_path.exists() else ""
        corr, add = corrections.get(module, []), additions.get(module, {})

        lines = (PRISTINE / name).read_text(encoding="utf-8").splitlines()
        top = next((i for i, l in enumerate(lines) if l.startswith("> **ReTraceRx walkthrough")), None)
        if top is None or lines[top + 1].strip():
            problems.append(f"{name}: opening navigation line not found")
            continue
        ins, n, n_add = build(lines, 0, len(lines), module, corr, add, rows, "##", extra, top + 2)
        write(name, assemble(lines, ins), check)
        totals.append((module, n, n_add))

        a = next((i for i in anchors if combined[i].strip() == f'<a id="m{module[1:]}"></a>'), None)
        if a is None:
            problems.append(f"{COMBINED}: no part for {module}")
            continue
        b = min([i for i in anchors if i > a], default=len(combined))
        head = next(i for i in range(a, b) if combined[i].startswith("## "))
        part, _, _ = build(combined, a, b, module, corr, add, rows, "###", extra, head + 2)
        for k, v in part.items():
            combined_ins.setdefault(k, []).extend(v)

    n_corr, n_add = sum(t[1] for t in totals), sum(t[2] for t in totals)
    note_path = REPORTS / "extra_README.md"
    if note_path.exists():
        n_points = len({rid for sections in additions.values() for ids in sections.values() for rid in ids})
        note = (note_path.read_text(encoding="utf-8").replace("{corrections}", str(n_corr))
                .replace("{additions}", str(n_add)).replace("{points}", str(n_points)).replace("{said}", str(said)))
        contents = next(i for i, l in enumerate(combined) if l.strip() == "## Contents")
        combined_ins.setdefault(contents, []).append(chunk(re.sub(r"(?m)^## (.*)$", r"**\1.**", note)))
        readme = (PRISTINE / "README.md").read_text(encoding="utf-8")
        write("README.md", readme + "\n" + chunk(note), check)
    write(COMBINED, assemble(combined, combined_ins), check)

    print(f"{n_corr} corrections placed, {n_add} points added"
          + (" (check only, nothing written)" if check else ""))
    for module, n, m in totals:
        print(f"  {module}: {n} corrections, {m} points")
    print(f"open rows the walkthrough did not have: {said} already said in a module in other words; "
          f"{len(unplaced)} placed in no module {unplaced}")
    for d in doubts:
        print("ROW DOUBT:", d)
    for p in problems:
        print("PROBLEM:", p)
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
