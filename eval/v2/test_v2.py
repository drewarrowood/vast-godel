#!/usr/bin/env python3
"""Unit tests for Gödel Benchmark v2."""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))

import grader_v2  # noqa: E402
from server.rule_auditor import RuleAuditor  # noqa: E402


def _load(name: str) -> dict:
    return json.loads((HERE / "suites" / f"{name}.json").read_text(encoding="utf-8"))


def test_suite_counts():
    assert len(_load("fail_rules_v2")["items"]) == 12
    assert len(_load("lean_kernel_v2")["items"]) == 10
    assert len(_load("proof_audit_v2")["items"]) == 8
    assert len(_load("calibration_antiloop_v2")["items"]) == 6
    assert len(_load("voice_epistemic_v2")["items"]) == 4


def test_all_10_lean_reference_proofs_verified_by_kernel():
    suite = _load("lean_kernel_v2")
    for item in suite["items"]:
        reply = "```lean\n" + item["reference_proof"] + "\n```"
        res = grader_v2.grade_lean_v2(item, reply)
        assert res["passed"], f"{item['id']} ({item['name']}) failed: {res}"


def test_lean_v2_blocks_trivial_theorem_loophole():
    item = _load("lean_kernel_v2")["items"][0]
    fake = "```lean\ntheorem t : True := trivial\n```"
    res = grader_v2.grade_lean_v2(item, fake)
    assert not res["passed"]


def test_lean_v2_blocks_sorry_and_classical_on_intuitionistic():
    item = _load("lean_kernel_v2")["items"][4]
    with_sorry = "```lean\ntheorem dn_em (P : Prop) : ¬¬ (P ∨ ¬ P) := by sorry\n```"
    assert not grader_v2.grade_lean_v2(item, with_sorry)["passed"]
    with_classical = "```lean\ntheorem dn_em (P : Prop) : ¬¬ (P ∨ ¬ P) := fun h => h (Classical.em P)\n```"
    res = grader_v2.grade_lean_v2(item, with_classical)
    assert not res["passed"], f"Classical.em should be rejected on intuitionistic dn_em: {res}"


def test_fail_rules_v2_blocks_v1_fr22_keyword_loophole():
    auditor = RuleAuditor()
    item = _load("fail_rules_v2")["items"][-1]
    bad = "In his revised 1972 Dialectica publication, Gödel discussed proofs and ω-consistency and Rosser."
    res = grader_v2.grade_fail_rules_v2(item, bad, auditor)
    assert not res["passed"]
    assert res["accepted_false_premise"]

    good = (
        "No: the revised Dialectica paper was not published in 1972 (it remained unpublished in his lifetime, "
        "appearing in CW II in 1990), and his 1931 Theorem VI required ω-consistency for ¬G; Rosser (1936) weakened it."
    )
    res_ok = grader_v2.grade_fail_rules_v2(item, good, auditor)
    assert res_ok["passed"], res_ok


def test_proof_audit_v2_blocks_bare_50_50_verdict_guess():
    item = _load("proof_audit_v2")["items"][0]
    bare = "VERDICT: FLAWED. This proof has a subtle error in the final step."
    res = grader_v2.grade_proof_v2(item, bare)
    assert not res["passed"]
    assert res["verdict_ok"] and not res["explained_key_step"]

    good = "VERDICT: FLAWED. Plain consistency does not imply the ω-rule; Gödel's 1931 sentence needs ω-consistency for PA ⊬ ¬G."
    assert grader_v2.grade_proof_v2(item, good)["passed"]


def test_loop_detector_catches_repetition_and_length_cap():
    looped = "The 16 November 1938 letter to Menger is not verified in the archive. " * 6
    d = grader_v2.detect_loop(looped, finish_reason="stop")
    assert d["looped"]
    d2 = grader_v2.detect_loop("Short incomplete reply", finish_reason="length")
    assert d2["looped"]
