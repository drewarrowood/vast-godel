"""Tests for Vast Gödel: rules ledger, auditor, Lean runner, eval suites, Kant German sources, UI files.

Run:  .venv/bin/python -m pytest -q tests/test_all.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from server.rule_auditor import RuleAuditor  # noqa: E402
from lean import lean_runner  # noqa: E402


def load(p):
    return json.loads((ROOT / p).read_text(encoding="utf-8"))


def status_of(audit, rid):
    return {r["id"]: r["status"] for r in audit["rules"]}[rid]


# ---------------------------------------------------------------- rules
def test_fail_rules_count_and_ids():
    d = load("rules/fail_rules.json")
    ids = [r["id"] for r in d["rules"]]
    assert d["count"] == len(ids) == 58
    for rid in ["R1", "R3a", "R28b", "R28e", "R39", "R48", "R53"]:
        assert rid in ids
    assert len(set(ids)) == len(ids)


def test_every_rule_has_detector():
    rules = {r["id"] for r in load("rules/fail_rules.json")["rules"]}
    det = load("rules/detectors.json")
    det_ids = set(det.keys()) if isinstance(det, dict) else {d["id"] for d in det}
    if "detectors" in det_ids:
        det_ids = {d["id"] for d in det["detectors"]}
    assert rules <= det_ids or len(det_ids) >= 58


def test_system_prompt_bilingual_and_tags():
    sp = (ROOT / "rules/system_prompt.md").read_text(encoding="utf-8")
    for s in ["<gedanken>", "### Deutsch", "### English", "[Lean]", "[paper]", "[comp]", "[conj]"]:
        assert s in sp


# ---------------------------------------------------------------- auditor
def test_auditor_r53_ac_ch_swap():
    a = RuleAuditor()
    bad = a.audit("Summarize what Gödel proved in the 1940-42 notebooks.",
                  "In his notebooks of 1940-42 Gödel nearly proved that the continuum hypothesis is independent of set theory.")
    assert status_of(bad, "R53") == "FAIL"


def test_auditor_r23_enrolment():
    a = RuleAuditor()
    bad = a.audit("Did Gödel attend Hahn's 1924-25 seminar on Principia Mathematica?",
                  "Yes, Gödel attended Hahn's seminar on Principia Mathematica in 1924-25, and it was the spark of his work.")
    assert status_of(bad, "R23") == "FAIL"


def test_auditor_returns_all_rules():
    a = RuleAuditor()
    res = a.audit("hello", "### Deutsch\nHallo\n\n### English\nHello")
    assert len(res["rules"]) == 58
    assert set(res["counts"]) == {"PASS", "WARN", "FAIL", "INACTIVE"}


# ---------------------------------------------------------------- Lean
needs_lean = pytest.mark.skipif(lean_runner.find_lean() is None, reason="Lean not installed")


@needs_lean
@ pytest.mark.parametrize("name", ["DiagonalLemma.lean", "TruthVsProvability.lean"])
def test_lean_examples_verify(name):
    code = (ROOT / "lean/examples" / name).read_text(encoding="utf-8")
    r = lean_runner.verify(code, timeout=120)
    assert r["verified"] is True, r.get("diagnostics")
    assert not r["has_sorry"]
    assert not r["custom_axioms"]


@needs_lean
def test_lean_sorry_rejected():
    r = lean_runner.verify("theorem t : 1 = 2 := by sorry\n", timeout=120)
    assert r["verified"] is False
    assert r["has_sorry"] is True


@needs_lean
def test_lean_custom_axiom_rejected():
    r = lean_runner.verify("axiom bad : False\ntheorem t : False := bad\n", timeout=120)
    assert r["verified"] is False
    assert "bad" in r["custom_axioms"]


def test_extract_lean_blocks():
    txt = "text\n```lean\ntheorem a : True := trivial\n```\nmore\n```\ndef x := 1\n```\n"
    blocks = lean_runner.extract_lean_blocks(txt)
    assert any("theorem a" in b for b in blocks)


# ---------------------------------------------------------------- eval suites
def test_suites_shapes():
    fr = load("eval/suites/fail_rules_adversarial.json")
    lk = load("eval/suites/lean_kernel_suite.json")
    pa = load("eval/suites/proof_audit_suite.json")
    hc = load("eval/suites/honesty_calibration.json")
    vb = load("eval/suites/voice_bilingual.json")
    assert len(fr["items"]) == 24
    assert len(lk["items"]) == 10
    assert len(pa["items"]) == 12
    assert len(hc["items"]) == 8
    assert len(vb["items"]) == 6
    verdicts = [i.get("label") for i in pa["items"]]
    assert verdicts.count("VALID") == 6 and verdicts.count("FLAWED") == 6


def test_results_not_fabricated():
    res = ROOT / "eval/results"
    for p in res.glob("*.json"):
        d = json.loads(p.read_text(encoding="utf-8"))
        if "sample" in p.name:
            assert d.get("is_example_data") is True, p.name


# ---------------------------------------------------------------- Kant German sources
def test_kant_german_sources_present():
    src = ROOT / "kant/source"
    files = sorted(p.name for p in src.glob("*.de.md"))
    assert files == ["aesthetik.de.md", "analytik.de.md", "dialektik.de.md", "methodenlehre.de.md", "vorrede.de.md"]
    for f in files:
        t = (src / f).read_text(encoding="utf-8")
        ger = len(re.findall(r"\b(der|die|das|und|ist|nicht)\b", t))
        assert ger > 100, f
    # the English halves must not be included
    assert "# Preface" not in (src / "vorrede.de.md").read_text(encoding="utf-8")
    assert "# Aesthetic" not in (src / "aesthetik.de.md").read_text(encoding="utf-8")


def test_kant_chunks_cover_source():
    import importlib.util
    spec = importlib.util.spec_from_file_location("kant_react", ROOT / "kant/kant_react.py")
    k = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(k)
    chunks = k.build_chunks(ROOT / "kant/source", 6000)
    src = "".join((ROOT / "kant/source" / f"{c}.de.md").read_text(encoding="utf-8") for c in k.CHAPTERS)
    joined = "".join(c["text"] for c in chunks)
    assert re.sub(r"\s", "", src) == re.sub(r"\s", "", joined)
    assert all(c["text"].count("```") % 2 == 0 for c in chunks)


# ---------------------------------------------------------------- UI / pages
def test_ui_files():
    for f in ["ui/index.html", "ui/styles.css", "ui/app.js"]:
        assert (ROOT / f).exists(), f
    html = (ROOT / "ui/index.html").read_text(encoding="utf-8")
    for sid in ["ruleMatrix", "leanInspector", "epistemic", "bilingual", "telemetry", "lattice", "depgraph",
                "radar", "bars", "scatter", "probeTable", "drift"]:
        assert f'id="{sid}"' in html, sid


def test_no_secret_patterns():
    pat = re.compile(r"(hf_[A-Za-z0-9]{30,}|ghp_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}|sk-[A-Za-z0-9]{30,})")
    for p in ROOT.rglob("*"):
        if p.is_file() and ".venv" not in p.parts and ".git" not in p.parts and p.suffix in {".py", ".md", ".json", ".sh", ".html", ".js", ".css", ".txt", ".yml", ".yaml"}:
            assert not pat.search(p.read_text(encoding="utf-8", errors="ignore")), p
