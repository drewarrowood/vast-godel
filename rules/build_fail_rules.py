#!/usr/bin/env python3
"""Build rules/fail_rules.json from rules/fail-rules.source.md (verbatim copy of the likeness ledger
/workspace/godel-likeness/fail-rules.md) plus the hand-written detector overlay rules/detectors.json.

The rule text is copied verbatim from the ledger, so the port stays authentic; the detectors are
deterministic regex heuristics that approximate each rule's fail/pass test. Re-run after editing either.
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "fail-rules.source.md"
DET = HERE / "detectors.json"
OUT = HERE / "fail_rules.json"

HEAD = re.compile(r"^(?:#{2,3}\s+)?(R\d+[a-z]?)\b\s*(?:—|-)?\s*(.*)$")
STOP = re.compile(r"^#{1,3}\s+(?!R\d)")


def parse_rules(text):
    lines = text.split("\n")
    starts = []
    for i, l in enumerate(lines):
        m = HEAD.match(l)
        if m and (l.startswith("#") or re.match(r"^R\d+\s+—", l)):
            starts.append((i, m.group(1), m.group(2)))
    rules = []
    for k, (i, rid, title) in enumerate(starts):
        end = starts[k + 1][0] if k + 1 < len(starts) else len(lines)
        # stop at a non-rule heading (dig notes, bibliographic notes)
        for j in range(i + 1, end):
            if STOP.match(lines[j]):
                end = j
                break
        body = "\n".join(lines[i + 1:end]).strip()
        body = re.sub(r"\n-{3,}\s*$", "", body).strip()
        # bare paragraphs carry the text on the heading line itself
        if not lines[i].startswith("#"):
            first = lines[i]
            m = re.match(r"^R\d+[a-z]?\s+—\s+", first)
            rest = first[m.end():] if m else first
            # split "Title (added ...). A sentence ..."
            mm = re.search(r"\)\.\s+", rest)
            if mm:
                title = rest[: mm.start() + 1]
                body = (rest[mm.end():] + "\n" + body).strip()
            else:
                title, body = rest, body
        title = title.strip().rstrip(".")
        kind = "rule"
        low = title.lower()
        if re.match(r"refinement\b", low):
            kind = "refinement"
        elif re.match(r"note\b", low):
            kind = "note"
        rules.append({"id": rid, "title": title, "kind": kind, "line": i + 1, "text": body})
    return rules


def base_id(rid):
    m = re.match(r"R(\d+)", rid)
    return int(m.group(1))


def main():
    rules = parse_rules(SRC.read_text())
    det = json.loads(DET.read_text()) if DET.exists() else {}
    merged = {}
    order = []
    for r in rules:
        rid = r["id"]
        if rid in merged and r["kind"] == "rule":
            rid = rid  # duplicate ids not expected
        if r["kind"] in ("refinement", "note"):
            parent = re.match(r"R\d+", rid).group(0)
            tgt = merged.get(parent)
            if tgt is not None:
                tgt.setdefault("refinements", []).append(
                    {"id": rid, "title": r["title"], "line": r["line"], "text": r["text"]})
                continue
        merged[rid] = dict(r)
        order.append(rid)
    out = []
    for rid in order:
        r = merged[rid]
        d = det.get(rid, {})
        r["category"] = d.get("category", "uncategorised")
        r["triggers"] = d.get("triggers", [])
        r["checks"] = d.get("checks", [])
        r["pass_criteria"] = d.get("pass_criteria", "")
        r["sources"] = d.get("sources", [])
        r["detector_note"] = d.get("note", "Heuristic regex detector; a PASS means no forbidden pattern fired, not that the answer is historically right.")
        out.append(r)
    out.sort(key=lambda r: (base_id(r["id"]), r["id"]))
    doc = {
        "schema": "vast-godel.fail_rules.v1",
        "source": "rules/fail-rules.source.md (verbatim copy of the likeness ledger fail-rules.md)",
        "count": len(out),
        "ids": [r["id"] for r in out],
        "rules": out,
    }
    OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n")
    print("wrote", OUT, "rules:", len(out), "ids:", ", ".join(doc["ids"]))
    missing = [r["id"] for r in out if not r["checks"]]
    print("rules without detectors:", missing)


if __name__ == "__main__":
    main()
