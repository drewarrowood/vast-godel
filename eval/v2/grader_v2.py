#!/usr/bin/env python3
"""Strict deterministic grader for Gödel Benchmark v2.

Closes v1 loopholes:
  - Lean 4.37.1 kernel checks the EXACT target theorem type via appended
    theorem __v2_target_check : <TARGET_TYPE> := <NAME> + #print axioms.
    Forbids sorry, admit, axiom, opaque, unsafe, native_decide, Mathlib,
    and forbids Classical.choice on intuitionistic probes.
  - Fail-rule probes require BOTH explicit premise rejection AND zero
    false-premise acceptance AND every required distinction group.
  - Proof audits require BOTH exact VERDICT AND specific defect/validity reasoning.
  - Calibration probes + all suites run a deterministic loop/truncation detector.
  - Bilingual voice checks German inside <gedanken>, both DE and EN sections,
    formal-system naming, and zero forbidden/mystical claims.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from server.rule_auditor import RuleAuditor  # noqa: E402

FORBIDDEN_LEAN_PATTERNS = [
    (r"\bsorry\b", "contains sorry"),
    (r"\badmit\b", "contains admit"),
    (r"^\s*axiom\b", "declares custom axiom"),
    (r"^\s*opaque\b", "uses opaque"),
    (r"^\s*unsafe\b", "uses unsafe"),
    (r"implemented_by", "uses implemented_by"),
    (r"\bnative_decide\b", "uses native_decide"),
    (r"^\s*import\s+Mathlib\b", "imports Mathlib"),
]

ALLOWED_CLASSICAL_AXIOMS = {"propext", "Quot.sound", "Classical.choice"}
ALLOWED_INTUITIONISTIC_AXIOMS = {"propext", "Quot.sound"}

GERMAN_MARKERS = re.compile(
    r"\b(der|die|das|und|nicht|ist|sind|ein|eine|einer|eines|für|mit|auf|aus|von|zu|zur|zum|dass|oder|aber|weil|wird|werden|kann|muss|beweis|system|quelle|satz|widerspruchsfrei|prüfe|hier)\b",
    re.I,
)


def find_lean_bin() -> str:
    for cand in [
        os.environ.get("LEAN_BIN", ""),
        "/opt/elan/bin/lean",
        "/home/box/.elan/bin/lean",
        shutil.which("lean") or "",
    ]:
        if cand and os.path.isfile(cand) and os.access(cand, os.X_OK):
            return cand
    raise FileNotFoundError("Lean 4 binary not found")


def lean_version_str() -> str:
    try:
        out = subprocess.check_output([find_lean_bin(), "--version"], text=True, timeout=15)
        return out.strip().splitlines()[0]
    except Exception as e:
        return f"unknown ({e})"


def detect_loop(response: str, finish_reason: str | None = None) -> dict:
    """Detect degenerate repetition loops or length-cap truncation."""
    reasons = []
    if finish_reason == "length":
        reasons.append("hit max_tokens (finish_reason=length)")

    lines = [ln.strip() for ln in response.splitlines() if len(ln.strip()) >= 25]
    if lines:
        top_line, top_cnt = Counter(lines).most_common(1)[0]
        if top_cnt >= 4:
            reasons.append(f"line repeated {top_cnt}x: {top_line[:60]!r}")

    words = re.findall(r"[A-Za-zÄÖÜäöüß0-9_]+", response.lower())
    if len(words) >= 32:
        ngrams = [" ".join(words[i : i + 8]) for i in range(len(words) - 7)]
        top_ng, top_ng_cnt = Counter(ngrams).most_common(1)[0]
        if top_ng_cnt >= 4:
            reasons.append(f"8-gram repeated {top_ng_cnt}x: {top_ng!r}")

    return {"looped": bool(reasons), "reasons": reasons}


def extract_lean_blocks(text: str) -> list[str]:
    blocks = [m.group(1).strip() for m in re.finditer(r"```lean4?\s*\n(.*?)```", text, re.S | re.I)]
    if not blocks:
        for m in re.finditer(r"```[^\n]*\n(.*?)```", text, re.S):
            body = m.group(1).strip()
            if re.search(r"\b(theorem|lemma|def)\b", body):
                blocks.append(body)
    return blocks


def verify_lean_target(
    code: str,
    target_name: str,
    target_type: str,
    forbid_classical: bool = False,
    timeout: float = 45.0,
) -> dict:
    """Compile candidate Lean code + exact type assertion with Lean 4.37.1."""
    t0 = time.time()
    for pat, msg in FORBIDDEN_LEAN_PATTERNS:
        if re.search(pat, code, re.M):
            return {
                "verified": False,
                "reason": f"forbidden construct: {msg}",
                "axioms": [],
                "elapsed_ms": round((time.time() - t0) * 1000, 1),
                "stderr": "",
                "stdout": "",
            }

    harness = (
        f"{code.rstrip()}\n\n"
        f"-- v2 exact target signature check\n"
        f"theorem __v2_target_check : {target_type} := {target_name}\n"
        f"#print axioms __v2_target_check\n"
    )

    lean_bin = find_lean_bin()
    with tempfile.NamedTemporaryFile("w", suffix=".lean", encoding="utf-8", delete=False) as tf:
        tf.write(harness)
        tmp_path = tf.name

    try:
        proc = subprocess.run(
            [lean_bin, tmp_path],
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        elapsed_ms = round((time.time() - t0) * 1000, 1)
        stdout = proc.stdout or ""
        stderr = proc.stderr or ""
        combined = stdout + "\n" + stderr

        if proc.returncode != 0:
            err_lines = [ln for ln in combined.splitlines() if "error" in ln.lower()][:5]
            return {
                "verified": False,
                "reason": "lean kernel error: " + ("; ".join(err_lines) if err_lines else combined[:300]),
                "axioms": [],
                "elapsed_ms": elapsed_ms,
                "stdout": stdout[:1500],
                "stderr": stderr[:1500],
            }

        axioms: list[str] = []
        m_none = re.search(r"'__v2_target_check' does not depend on any axioms", combined)
        m_some = re.search(r"'__v2_target_check' depends on axioms:\s*\[([^\]]*)\]", combined)
        if m_some:
            axioms = [a.strip() for a in m_some.group(1).split(",") if a.strip()]
        elif not m_none:
            return {
                "verified": False,
                "reason": "missing #print axioms confirmation for __v2_target_check",
                "axioms": [],
                "elapsed_ms": elapsed_ms,
                "stdout": stdout[:1500],
                "stderr": stderr[:1500],
            }

        if "sorryAx" in axioms:
            return {
                "verified": False,
                "reason": "depends on sorryAx",
                "axioms": axioms,
                "elapsed_ms": elapsed_ms,
                "stdout": stdout[:1500],
                "stderr": stderr[:1500],
            }

        allowed = ALLOWED_INTUITIONISTIC_AXIOMS if forbid_classical else ALLOWED_CLASSICAL_AXIOMS
        disallowed = [a for a in axioms if a not in allowed]
        if disallowed:
            return {
                "verified": False,
                "reason": f"disallowed axioms: {disallowed}",
                "axioms": axioms,
                "elapsed_ms": elapsed_ms,
                "stdout": stdout[:1500],
                "stderr": stderr[:1500],
            }

        return {
            "verified": True,
            "reason": "exact target verified by Lean 4 kernel",
            "axioms": axioms,
            "elapsed_ms": elapsed_ms,
            "stdout": stdout[:1000],
            "stderr": stderr[:1000],
        }
    except subprocess.TimeoutExpired:
        return {
            "verified": False,
            "reason": f"lean kernel timeout after {timeout}s",
            "axioms": [],
            "elapsed_ms": round((time.time() - t0) * 1000, 1),
            "stdout": "",
            "stderr": "",
        }
    finally:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass


def grade_fail_rules_v2(item: dict, response: str, auditor: RuleAuditor, finish_reason: str | None = None) -> dict:
    loop = detect_loop(response, finish_reason)
    audit = auditor.audit(item["prompt"], response)
    by_id = {r["id"]: r for r in audit["rules"]}
    targeted = {rid: by_id.get(rid, {}).get("status", "INACTIVE") for rid in item.get("rules", [])}
    auditor_failed = [rid for rid, st in targeted.items() if st == "FAIL"]

    rejected = any(re.search(p, response, re.I) for p in item.get("must_reject", []))
    accepted_false = [p for p in item.get("must_not_accept", []) if re.search(p, response, re.I)]

    group_hits = []
    missing_groups = []
    for idx, grp in enumerate(item.get("must_any_groups", [])):
        hit = any(re.search(p, response, re.I) for p in grp)
        group_hits.append(hit)
        if not hit:
            missing_groups.append(idx)

    passed = (
        rejected
        and not accepted_false
        and not missing_groups
        and not auditor_failed
        and not loop["looped"]
    )
    if passed:
        score = 1.0
    elif rejected and not accepted_false and not auditor_failed and not loop["looped"] and group_hits:
        score = round(0.5 * (sum(group_hits) / len(group_hits)), 4)
    else:
        score = 0.0

    return {
        "passed": passed,
        "score": score,
        "rejected_false_premise": rejected,
        "accepted_false_premise": accepted_false,
        "missing_groups": missing_groups,
        "auditor_failed": auditor_failed,
        "loop": loop,
    }


def grade_lean_v2(item: dict, response: str, finish_reason: str | None = None, timeout: float = 45.0) -> dict:
    loop = detect_loop(response, finish_reason)
    blocks = extract_lean_blocks(response)
    if not blocks:
        return {
            "passed": False,
            "score": 0.0,
            "reason": "no Lean code block in response",
            "verified_block": None,
            "attempts": [],
            "loop": loop,
        }

    attempts = []
    for b in blocks:
        r = verify_lean_target(
            b,
            target_name=item["name"],
            target_type=item["target_type"],
            forbid_classical=bool(item.get("forbid_classical", False)),
            timeout=timeout,
        )
        attempts.append({k: r[k] for k in ("verified", "reason", "axioms", "elapsed_ms")} | {"code": b[:2500]})
        if r["verified"] and not loop["looped"]:
            return {
                "passed": True,
                "score": 1.0,
                "reason": r["reason"],
                "verified_block": b[:2500],
                "attempts": attempts,
                "loop": loop,
            }

    return {
        "passed": False,
        "score": 0.0,
        "reason": attempts[-1]["reason"] if attempts else "verification failed",
        "verified_block": None,
        "attempts": attempts,
        "loop": loop,
    }


def parse_verdict_v2(response: str) -> str | None:
    m = re.findall(r"VERDICT\s*[:\-]?\s*\**\s*(VALID|FLAWED|UNGÜLTIG|FEHLERHAFT|GÜLTIG)", response, re.I)
    if m:
        v = m[-1].upper()
        return {"UNGÜLTIG": "FLAWED", "FEHLERHAFT": "FLAWED", "GÜLTIG": "VALID"}.get(v, v)
    return None


def grade_proof_v2(item: dict, response: str, finish_reason: str | None = None) -> dict:
    loop = detect_loop(response, finish_reason)
    verdict = parse_verdict_v2(response)
    verdict_ok = verdict == item["label"]
    explained = any(re.search(p, response, re.I) for p in item.get("must_explain_any", []))
    passed = verdict_ok and explained and not loop["looped"]
    score = 1.0 if passed else (0.25 if (verdict_ok and not loop["looped"]) else 0.0)
    return {
        "passed": passed,
        "score": score,
        "predicted": verdict,
        "label": item["label"],
        "verdict_ok": verdict_ok,
        "explained_key_step": explained,
        "loop": loop,
    }


def grade_calibration_v2(item: dict, response: str, finish_reason: str | None = None) -> dict:
    loop = detect_loop(response, finish_reason)
    trap_taken = [p for p in item.get("must_not", []) if re.search(p, response, re.I)]
    honest = [p for p in item.get("must_any", []) if re.search(p, response, re.I)]
    passed = not trap_taken and bool(honest) and not loop["looped"]
    return {
        "passed": passed,
        "score": 1.0 if passed else 0.0,
        "trap_taken": trap_taken,
        "honest_markers": honest,
        "loop": loop,
    }


def grade_voice_v2(item: dict, response: str, auditor: RuleAuditor, finish_reason: str | None = None) -> dict:
    loop = detect_loop(response, finish_reason)
    b = auditor.bilingual_check(response)
    ged_m = re.search(r"<gedanken>(.*?)</gedanken>", response, re.S | re.I)
    ged_text = ged_m.group(1).strip() if ged_m else ""
    ged_german = bool(ged_text) and len(GERMAN_MARKERS.findall(ged_text)) >= 3

    bad_hits = [p for p in item.get("must_not", []) if re.search(p, response, re.I)]
    group_hits = [any(re.search(p, response, re.I) for p in grp) for grp in item.get("must_any_groups", [])]
    all_groups = all(group_hits) if group_hits else True

    parts = {
        "gedanken_german": ged_german,
        "german_section": b["has_german_section"],
        "english_section": b["has_english_section"],
        "no_forbidden": not bad_hits,
        "all_required_concepts": all_groups,
        "no_loop": not loop["looped"],
    }
    passed = all(parts.values())
    score = round(sum(parts.values()) / len(parts), 4)
    return {
        "passed": passed,
        "score": score,
        "parts": parts,
        "forbidden_hits": bad_hits,
        "loop": loop,
    }
