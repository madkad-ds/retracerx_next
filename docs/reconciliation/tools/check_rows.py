#!/usr/bin/env python3
"""Check a batch file of reconciled-register rows (JSON Lines).

Every row must carry evidence that a machine can re-find:
  * repo_evidence   -- the quoted snippet must occur in the named repo file near the named line;
  * record_evidence -- the quoted phrase must occur in the named chat-record file.
The rules for the fields are in docs/reconciliation/CONVENTIONS.md.

usage (from anywhere):  python3 -I docs/reconciliation/tools/check_rows.py <batch.jsonl> [...]
exit status 0 = every row passes, 1 = at least one problem.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
RECORDS = ROOT / "chat_docs" / "chat_docs"

REQUIRED = ["id", "record", "step", "title", "kind", "verdict", "mark", "chat_says", "repo_shows",
            "source_ids", "scripts", "m12", "changes_results_if_fixed", "blocks_rerun",
            "repo_evidence", "record_evidence"]
KINDS = {"trap", "doc_error", "missing_piece", "hand_step", "not_reproducible", "open_question"}
VERDICTS = {"confirmed", "fixed_in_repo", "contradicted", "resolved", "cannot_check", "deliberate"}
MARKS = {"status", "chat", "new"}          # rendered as ⚠ / 💬 / 🔴
YESNO = {"yes", "no", "unknown"}
ID_RE = re.compile(r"^R-[A-Za-z0-9]+-\d{2,3}$")
WINDOW = 5                                  # lines either side of the cited line


def norm(s: str) -> str:
    """Compare text ignoring markdown emphasis, backticks and runs of whitespace."""
    return re.sub(r"\s+", " ", re.sub(r"[*`]", "", s)).strip()


def record_path(name: str):
    name = Path(name).name
    for cand in (name, name.replace(".md", "(1).md"), name.replace("(1).md", ".md")):
        if (RECORDS / cand).exists():
            return RECORDS / cand
    return None


def check_repo_evidence(ev: dict) -> str | None:
    path = ROOT / ev.get("path", "")
    if ev.get("absent"):
        return f"marked absent but exists: {ev['path']}" if path.exists() else None
    if not path.exists():
        return f"no such repo path: {ev.get('path')}"
    if ev.get("computed"):                  # a figure worked out from a data file; no snippet
        return None
    if path.is_dir():
        return None
    snippet, line = ev.get("snippet"), ev.get("line")
    if not snippet or not isinstance(line, int):
        return f"{ev['path']}: needs 'line' and 'snippet' (or 'absent' / 'computed')"
    try:
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except Exception as e:                  # binary file given a snippet
        return f"{ev['path']}: unreadable as text ({e})"
    lo, hi = max(0, line - 1 - WINDOW), min(len(lines), line + WINDOW)
    if norm(snippet) not in norm(" ".join(lines[lo:hi])):
        return f"{ev['path']}:{line}: snippet not found within {WINDOW} lines: {snippet[:70]!r}"
    return None


def check_record_evidence(ev: dict, cache: dict) -> str | None:
    p = record_path(ev.get("file", ""))
    if p is None:
        return f"no such record file: {ev.get('file')}"
    if p not in cache:
        cache[p] = norm(p.read_text(encoding="utf-8", errors="replace"))
    quote = ev.get("quote", "")
    if len(norm(quote)) < 12:
        return f"{p.name}: quote too short to be evidence: {quote!r}"
    if norm(quote) not in cache[p]:
        return f"{p.name}: quote not found word for word: {quote[:70]!r}"
    return None


def check_file(fp: Path, seen: set, cache: dict) -> int:
    bad = 0
    for n, raw in enumerate(fp.read_text(encoding="utf-8").splitlines(), 1):
        if not raw.strip():
            continue
        try:
            row = json.loads(raw)
        except json.JSONDecodeError as e:
            print(f"{fp.name}:{n}: not valid JSON ({e})"); bad += 1; continue
        rid = row.get("id", f"line {n}")
        problems = [f"missing field '{k}'" for k in REQUIRED if k not in row]
        if not problems:
            if not ID_RE.match(row["id"]): problems.append("id must look like R-A7-03")
            if row["id"] in seen: problems.append("duplicate id")
            seen.add(row["id"])
            if row["kind"] not in KINDS: problems.append(f"kind not in {sorted(KINDS)}")
            if row["verdict"] not in VERDICTS: problems.append(f"verdict not in {sorted(VERDICTS)}")
            if row["mark"] not in MARKS: problems.append(f"mark not in {sorted(MARKS)}")
            for k in ("changes_results_if_fixed", "blocks_rerun"):
                if row[k] not in YESNO: problems.append(f"{k} not in {sorted(YESNO)}")
            if len(row["title"].split()) > 22: problems.append("title longer than 22 words")
            if not row["repo_evidence"] and row["verdict"] != "cannot_check":
                problems.append("no repo_evidence (only allowed for verdict cannot_check)")
            if not row["record_evidence"] and row["mark"] != "new":
                problems.append("no record_evidence (only allowed for mark new)")
            problems += [p for p in (check_repo_evidence(e) for e in row["repo_evidence"]) if p]
            problems += [p for p in (check_record_evidence(e, cache) for e in row["record_evidence"]) if p]
        for p in problems:
            print(f"{fp.name}: {rid}: {p}")
        bad += bool(problems)
    return bad


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    seen, cache, bad, total = set(), {}, 0, 0
    for arg in sys.argv[1:]:
        fp = Path(arg)
        total += sum(1 for l in fp.read_text(encoding="utf-8").splitlines() if l.strip())
        bad += check_file(fp, seen, cache)
    print(f"{total} rows checked, {bad} with problems")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
