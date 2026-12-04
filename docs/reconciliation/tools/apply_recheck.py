#!/usr/bin/env python3
"""Write the results of the second look into the rows of the register.

Usage:  python3 -I docs/reconciliation/tools/apply_recheck.py [--dry-run]

Reads   docs/reconciliation/recheck/*.jsonl      one object per line:
                                                 {"id", "outcome", "note", "corrected"}
        docs/reconciliation/recheck/see_also_groups.json
                                                 {"groups": [{"about": "...", "ids": [...]}]}
        docs/reconciliation/recheck/declined.json (optional)
                                                 {"<row id>": "why the correction was not taken"}
        docs/reconciliation/recheck/addenda.json (optional)
                                                 {"<row id>": "sentence added after the note"}
Writes  docs/reconciliation/batches/<record>.jsonl in place.

For every row that was looked at again it sets the optional field "recheck" (who looked, the
outcome, the note) and, unless the row id is in declined.json, copies the fields of "corrected"
into the row. For every group of rows about the same item it sets "see_also" on each row to the
other rows of the group. Running it twice gives the same files. Run check_rows.py afterwards:
a correction that changes an evidence field can break a row.
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
BATCHES = ROOT / "batches"
RECHECK = ROOT / "recheck"

# Fields a correction may change. The repository evidence and the identity fields are left to a
# person; a corrected quotation from the records is taken, and check_rows.py then tests it.
CORRECTABLE = {
    "title", "kind", "verdict", "mark", "chat_says", "repo_shows", "m12",
    "changes_results_if_fixed", "blocks_rerun", "scripts", "source_ids", "record_evidence",
}
OUTCOME_WORDS = {
    "holds": "holds",
    "holds_with_correction": "holds, with a correction",
    "does_not_hold": "does not hold as first written",
    "could_not_test": "could not be tested here",
}
WHO = {
    "main": "the main session, with its own code",
    "V3_split": "a separate session (V3), before this row was split out of R-C-39",
    "walkthrough": "the main session, after a session comparing the walkthrough with the register doubted the row",
}


def load_jsonl(path):
    out = []
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError as e:
            sys.exit(f"{path.name} line {n}: not JSON ({e})")
    return out


def main():
    dry = "--dry-run" in sys.argv
    files = {p: load_jsonl(p) for p in sorted(BATCHES.glob("*.jsonl"))}
    rows = {r["id"]: r for rs in files.values() for r in rs}

    declined = {}
    if (RECHECK / "declined.json").exists():
        declined = json.loads((RECHECK / "declined.json").read_text(encoding="utf-8"))

    problems, counts, changed_fields = [], {}, 0
    # "main" is read last so that the main session's own recount is the one kept for a row
    # looked at twice.
    outputs = sorted(RECHECK.glob("*.jsonl"), key=lambda p: (p.stem == "main", p.stem))
    for path in outputs:
        who = WHO.get(path.stem, f"a separate session ({path.stem})")
        for e in load_jsonl(path):
            rid, outcome = e.get("id"), e.get("outcome")
            if rid not in rows:
                problems.append(f"{path.name}: unknown row id {rid}")
                continue
            if outcome not in OUTCOME_WORDS:
                problems.append(f"{path.name}: {rid}: unknown outcome {outcome!r}")
                continue
            counts[outcome] = counts.get(outcome, 0) + 1
            row = rows[rid]
            text = f"Looked at again by {who}: {OUTCOME_WORDS[outcome]}. {e.get('note', '').strip()}"
            corrected = e.get("corrected") or {}
            if corrected and rid in declined:
                text += f" The proposed change was not taken: {declined[rid]}"
            elif corrected:
                for k, v in corrected.items():
                    if k not in CORRECTABLE:
                        problems.append(f"{path.name}: {rid}: correction to '{k}' not applied (not a correctable field)")
                        continue
                    if row.get(k) != v:
                        row[k] = v
                        changed_fields += 1
            row["recheck"] = text

    if (RECHECK / "addenda.json").exists():
        for rid, extra in json.loads((RECHECK / "addenda.json").read_text(encoding="utf-8")).items():
            if rid not in rows or "recheck" not in rows[rid]:
                problems.append(f"addenda.json: {rid} has no re-check note to add to")
            else:
                rows[rid]["recheck"] += " " + extra

    groups_path = RECHECK / "see_also_groups.json"
    linked = 0
    if groups_path.exists():
        also = {}
        for g in json.loads(groups_path.read_text(encoding="utf-8"))["groups"]:
            for rid in g["ids"]:
                if rid not in rows:
                    problems.append(f"see_also_groups.json: unknown row id {rid}")
            ids = [i for i in g["ids"] if i in rows]
            for rid in ids:
                also.setdefault(rid, [])
                also[rid] += [i for i in ids if i != rid and i not in also[rid]]
        for rid, others in also.items():
            rows[rid]["see_also"] = others
            linked += 1

    if not dry:
        for path, rs in files.items():
            path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rs), encoding="utf-8")

    print(f"{sum(counts.values())} re-check results read: " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items())))
    print(f"{changed_fields} fields changed by corrections; {linked} rows cross-referenced"
          + (" (dry run, nothing written)" if dry else ""))
    for p in problems:
        print("PROBLEM:", p)
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
