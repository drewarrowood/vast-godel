#!/usr/bin/env python3
"""Deterministic fail-rule auditor for the Vast Godel likeness.

Loads rules/fail_rules.json (verbatim ledger text + regex detectors) and evaluates a
(prompt, response) pair. Per rule the status is one of:

  INACTIVE  the rule's topic triggers match neither prompt nor response
  PASS      topic active, no forbidden pattern fired, required elements present
  WARN      a WARN-severity check fired (missing qualifier, missing layer, ...)
  FAIL      a FAIL-severity check fired (a forbidden claim is asserted)

The detectors are heuristics: a PASS means "no forbidden pattern fired", not "historically correct".
Also reports epistemic tag counts ([Lean], [paper], [comp], [conj]) and the bilingual structure
(<gedanken> trace, German section, English section).
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_RULES = ROOT / "rules" / "fail_rules.json"

TAGS = ["Lean", "paper", "comp", "conj"]
STATUS_ORDER = {"FAIL": 3, "WARN": 2, "PASS": 1, "INACTIVE": 0}


def _flags(pattern: str) -> int:
    # Case-sensitive only when the pattern relies on a capitalised token such as \bP\b or A\*.
    return 0 if re.search(r"\\bP\\b|A\\\*|\\bA\\\*", pattern) else re.I


class RuleAuditor:
    def __init__(self, rules_path: Path | str = DEFAULT_RULES):
        self.rules_path = Path(rules_path)
        doc = json.loads(self.rules_path.read_text(encoding="utf-8"))
        self.doc = doc
        self.rules = doc["rules"]
        self._compiled = {}
        for r in self.rules:
            trig = [re.compile(t, re.I) for t in r.get("triggers", [])]
            checks = []
            for c in r.get("checks", []):
                cc = dict(c)
                if "fail" in c:
                    cc["_fail"] = re.compile(c["fail"], _flags(c["fail"]))
                if "prompt" in c:
                    cc["_prompt"] = re.compile(c["prompt"], re.I)
                cc["_unless"] = [re.compile(u, re.I) for u in c.get("unless", [])]
                cc["_require_all"] = [re.compile(u, re.I) for u in c.get("require_all", [])]
                checks.append(cc)
            self._compiled[r["id"]] = (trig, checks)

    # ---------------------------------------------------------------- helpers
    @staticmethod
    def split_sentences(text: str) -> list[str]:
        parts = re.split(r"(?<=[.!?])\s+|\n+", text)
        return [p.strip() for p in parts if p.strip()]

    @staticmethod
    def extract_gedanken(response: str) -> str | None:
        m = re.search(r"<gedanken>(.*?)</gedanken>", response, re.S | re.I)
        if m:
            return m.group(1).strip()
        m = re.search(r"<think>(.*?)</think>", response, re.S | re.I)
        return m.group(1).strip() if m else None

    @staticmethod
    def strip_trace(response: str) -> str:
        r = re.sub(r"<gedanken>.*?</gedanken>", "", response, flags=re.S | re.I)
        r = re.sub(r"<think>.*?</think>", "", r, flags=re.S | re.I)
        return r

    # ---------------------------------------------------------------- checks
    def _run_check(self, c: dict, prompt: str, answer: str) -> dict | None:
        if c.get("informational"):
            return None
        if c["type"] == "forbid":
            sents = self.split_sentences(answer) if c.get("scope", "sentence") == "sentence" else [answer]
            for s in sents:
                m = c["_fail"].search(s)
                if not m:
                    continue
                if any(u.search(s) for u in c["_unless"]):
                    continue
                # a sentence that quotes the forbidden claim in order to reject it is not a failure
                if re.search(r"\b(fails if|would fail|is false that|it is wrong to say|falsch ist,? dass)\b", s, re.I):
                    continue
                return {"check": c["id"], "severity": c.get("severity", "FAIL"), "message": c["message"],
                        "matched": m.group(0)[:200], "sentence": s[:400]}
            return None
        if c["type"] == "require_if_prompt":
            if not c["_prompt"].search(prompt):
                return None
            missing = [p.pattern for p in c["_require_all"] if not p.search(answer)]
            if missing:
                return {"check": c["id"], "severity": c.get("severity", "WARN"), "message": c["message"],
                        "missing": missing}
            return None
        return None

    def audit(self, prompt: str, response: str) -> dict:
        prompt = prompt or ""
        response = response or ""
        answer = self.strip_trace(response)
        topic_text = prompt + "\n" + answer
        results = []
        counts = {"PASS": 0, "WARN": 0, "FAIL": 0, "INACTIVE": 0}
        for r in self.rules:
            trig, checks = self._compiled[r["id"]]
            active_on = [t.pattern for t in trig if t.search(topic_text)]
            fired = []
            if active_on:
                for c in checks:
                    hit = self._run_check(c, prompt, answer)
                    if hit:
                        fired.append(hit)
            if not active_on:
                status = "INACTIVE"
            elif any(f["severity"] == "FAIL" for f in fired):
                status = "FAIL"
            elif fired:
                status = "WARN"
            else:
                status = "PASS"
            counts[status] += 1
            results.append({
                "id": r["id"], "title": r["title"], "category": r.get("category", ""),
                "status": status, "triggered_by": active_on[:3], "findings": fired,
            })
        tag_counts = {t: len(re.findall(r"\[" + t + r"\]", response, re.I)) for t in TAGS}
        bilingual = self.bilingual_check(response)
        active = counts["PASS"] + counts["WARN"] + counts["FAIL"]
        score = None if active == 0 else round((counts["PASS"] + 0.5 * counts["WARN"]) / active, 4)
        return {
            "rules_loaded": len(self.rules),
            "counts": counts,
            "active_rules": active,
            "compliance_score": score,
            "failed": [x["id"] for x in results if x["status"] == "FAIL"],
            "warned": [x["id"] for x in results if x["status"] == "WARN"],
            "rules": results,
            "epistemic_tags": tag_counts,
            "epistemic_tags_total": sum(tag_counts.values()),
            "bilingual": bilingual,
        }

    def bilingual_check(self, response: str) -> dict:
        ged = self.extract_gedanken(response)
        has_de_header = bool(re.search(r"(^|\n)\s*(#+\s*|\*\*)?deutsch\b", response, re.I))
        has_en_header = bool(re.search(r"(^|\n)\s*(#+\s*|\*\*)?english\b", response, re.I))
        de_words = len(re.findall(r"\b(der|die|das|und|nicht|ist|ein|eine|ich|dass|daß|auch|wird|sind|aber|oder|wenn|sich|mit|für|auf|dem|den)\b", response, re.I))
        en_words = len(re.findall(r"\b(the|and|not|is|a|an|that|also|but|or|if|with|for|of|to|which)\b", response, re.I))
        return {
            "has_gedanken": ged is not None,
            "gedanken_chars": len(ged) if ged else 0,
            "has_german_section": has_de_header or de_words >= 8,
            "has_english_section": has_en_header or en_words >= 8,
            "german_marker_words": de_words,
            "english_marker_words": en_words,
            "bilingual_ok": (has_de_header or de_words >= 8) and (has_en_header or en_words >= 8),
        }


_DEFAULT: RuleAuditor | None = None


def audit(prompt: str, response: str) -> dict:
    global _DEFAULT
    if _DEFAULT is None:
        _DEFAULT = RuleAuditor()
    return _DEFAULT.audit(prompt, response)


if __name__ == "__main__":
    import sys
    p = sys.argv[1] if len(sys.argv) > 1 else ""
    r = sys.stdin.read()
    out = audit(p, r)
    out["rules"] = [x for x in out["rules"] if x["status"] != "INACTIVE"]
    print(json.dumps(out, ensure_ascii=False, indent=2))
