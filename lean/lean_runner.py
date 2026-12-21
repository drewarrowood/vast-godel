#!/usr/bin/env python3
"""Sandboxed local Lean 4 verifier.

Runs the Lean 4 compiler on a snippet in a temporary directory, with a timeout, in its own
process group, and (on Linux, when bubblewrap is installed) without network access.
For every declared theorem/lemma it appends a '#print axioms' command and parses the result,
so 'verified' means: compiled with 0 errors, no 'sorryAx' in any axiom list, and no custom
'axiom' / 'constant' declarations in the snippet.

Returns a JSON-serialisable dict:
  verified, axioms, has_sorry, custom_axioms, diagnostics, elapsed_ms, lean_version, declarations
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

DECL_RE = re.compile(
    r"^\s*(?:@\[[^\]]*\]\s*)*(?:(?:private|protected|noncomputable|scoped|local)\s+)*"
    r"(theorem|lemma)\s+([^\s:({\[]+)",
    re.M,
)
AXIOM_DECL_RE = re.compile(
    r"^\s*(?:(?:private|protected|noncomputable)\s+)*(axiom|constant)\s+([^\s:({\[]+)", re.M
)
STANDARD_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}


def find_lean(explicit: str | None = None) -> str | None:
    for cand in [explicit, os.environ.get("LEAN_BIN"), shutil.which("lean"),
                 str(Path.home() / ".elan" / "bin" / "lean"), "/root/.elan/bin/lean"]:
        if cand and Path(cand).exists():
            return cand
    return None


def lean_version(lean_bin: str | None = None) -> str | None:
    b = find_lean(lean_bin)
    if not b:
        return None
    try:
        out = subprocess.run([b, "--version"], capture_output=True, text=True, timeout=30)
        return (out.stdout or out.stderr).strip().splitlines()[0]
    except Exception as e:  # pragma: no cover
        return f"error: {e}"


def strip_comments(src: str) -> str:
    src = re.sub(r"/-.*?-/", lambda m: "\n" * m.group(0).count("\n"), src, flags=re.S)
    return re.sub(r"--[^\n]*", "", src)


NS_RE = re.compile(r"^\s*(namespace\s+(\S+)|end\b\s*(\S*)|section\b.*|mutual\b|end\s*)$")


def declarations(src: str) -> list[str]:
    """Fully qualified theorem/lemma names, tracking namespace blocks."""
    out = []
    stack: list[tuple[str, str | None]] = []
    for line in strip_comments(src).split("\n"):
        m = re.match(r"^\s*namespace\s+(\S+)", line)
        if m:
            stack.append(("ns", m.group(1)))
            continue
        if re.match(r"^\s*section\b", line) or re.match(r"^\s*mutual\b", line):
            stack.append(("sec", None))
            continue
        if re.match(r"^\s*end\b", line):
            if stack:
                stack.pop()
            continue
        d = DECL_RE.match(line)
        if d:
            name = d.group(2)
            prefix = ".".join(n for kind, n in stack if kind == "ns" and n)
            if name.startswith("_root_."):
                out.append(name[len("_root_."):])
            else:
                out.append(f"{prefix}.{name}" if prefix else name)
    return out


def custom_axiom_decls(src: str) -> list[str]:
    return [m.group(2) for m in AXIOM_DECL_RE.finditer(strip_comments(src))]


def verify(code: str, timeout: float = 60.0, lean_bin: str | None = None,
           allow_custom_axioms: bool = False) -> dict:
    t0 = time.time()
    b = find_lean(lean_bin)
    result = {
        "verified": False, "axioms": {}, "has_sorry": False, "custom_axioms": [],
        "diagnostics": [], "elapsed_ms": 0, "lean_version": None, "declarations": [],
        "errors": 0, "warnings": 0, "sorries_in_source": 0, "sandbox": None, "exit_code": None,
    }
    if not b:
        result["diagnostics"].append({"severity": "error", "message": "Lean 4 binary not found (install elan)."})
        result["errors"] = 1
        return result
    result["lean_version"] = lean_version(b)
    result["declarations"] = declarations(code)
    result["custom_axioms"] = custom_axiom_decls(code)
    clean = strip_comments(code)
    result["sorries_in_source"] = len(re.findall(r"\b(sorry|admit)\b", clean))

    body = code.rstrip() + "\n\n"
    for d in result["declarations"]:
        body += f"#print axioms {d}\n"

    with tempfile.TemporaryDirectory(prefix="vast-godel-lean-") as td:
        f = Path(td) / "Check.lean"
        f.write_text(body, encoding="utf-8")
        attempts = []
        if shutil.which("bwrap"):
            attempts.append(("bwrap", ["bwrap", "--unshare-net", "--die-with-parent", "--ro-bind", "/", "/",
                                      "--dev", "/dev", "--proc", "/proc", "--bind", td, td, "--"]))
        attempts.append(("none", []))
        proc = None
        for name, prefix in attempts:
            try:
                proc = subprocess.run(prefix + [b, str(f)], capture_output=True, text=True,
                                      timeout=timeout, cwd=td, start_new_session=True)
            except subprocess.TimeoutExpired:
                result["diagnostics"].append({"severity": "error", "message": f"timeout after {timeout}s"})
                result["errors"] = 1
                result["elapsed_ms"] = int((time.time() - t0) * 1000)
                result["sandbox"] = name
                return result
            except (PermissionError, FileNotFoundError):
                continue
            combined = (proc.stdout or "") + (proc.stderr or "")
            if prefix and proc.returncode != 0 and re.search(r"bwrap|namespace|Operation not permitted|No such file", combined) and "error:" not in combined:
                continue
            result["sandbox"] = "bwrap-no-net" if name == "bwrap" else "process-group+timeout"
            break
        if proc is None:
            result["diagnostics"].append({"severity": "error", "message": "could not start lean"})
            result["errors"] = 1
            return result

    out = (proc.stdout or "") + ("\n" + proc.stderr if proc.stderr else "")
    result["exit_code"] = proc.returncode
    axioms: dict[str, list[str]] = {}
    for line in out.splitlines():
        s = line.strip()
        m = re.match(r"'(.+?)' depends on axioms: \[(.*)\]", s)
        if m:
            axioms[m.group(1)] = [a.strip() for a in m.group(2).split(",") if a.strip()]
            continue
        m = re.match(r"'(.+?)' does not depend on any axioms", s)
        if m:
            axioms[m.group(1)] = []
            continue
        m = re.match(r"^(.*?):(\d+):(\d+): (error|warning|info)(?:\([^)]*\))?: (.*)$", line)
        if m:
            result["diagnostics"].append({"file": Path(m.group(1)).name, "line": int(m.group(2)),
                                          "col": int(m.group(3)), "severity": m.group(4), "message": m.group(5)})
        elif s and "error" in s.lower() and not s.startswith("'"):
            result["diagnostics"].append({"severity": "error", "message": s})
    # continuation lines of diagnostics (indented) are attached to the previous diagnostic
    result["axioms"] = axioms
    result["raw_output"] = out[-6000:]
    result["errors"] = sum(1 for d in result["diagnostics"] if d["severity"] == "error")
    result["warnings"] = sum(1 for d in result["diagnostics"] if d["severity"] == "warning")
    if proc.returncode != 0 and result["errors"] == 0:
        result["errors"] = 1
        result["diagnostics"].append({"severity": "error", "message": f"lean exited with code {proc.returncode}"})
    all_ax = {a for v in axioms.values() for a in v}
    result["has_sorry"] = ("sorryAx" in all_ax) or result["sorries_in_source"] > 0 or bool(re.search(r"declaration uses .sorry", out))
    extra = sorted(a for a in all_ax if a not in STANDARD_AXIOMS and a != "sorryAx")
    for a in extra:
        if a not in result["custom_axioms"]:
            result["custom_axioms"].append(a)
    result["nonstandard_axioms"] = extra
    ok = proc.returncode == 0 and result["errors"] == 0 and not result["has_sorry"]
    if not allow_custom_axioms and result["custom_axioms"]:
        ok = False
    result["verified"] = bool(ok)
    result["elapsed_ms"] = int((time.time() - t0) * 1000)
    return result


LEAN_BLOCK_RE = re.compile(r"```[ \t]*(?:lean4?|Lean)[ \t]*\n(.*?)```", re.S)


def extract_lean_blocks(text: str) -> list[str]:
    return [m.group(1) for m in LEAN_BLOCK_RE.finditer(text or "")]


if __name__ == "__main__":
    import argparse, json, sys
    ap = argparse.ArgumentParser(description="Verify a Lean 4 snippet with the local kernel.")
    ap.add_argument("file", nargs="?", help="Lean file (default: stdin)")
    ap.add_argument("--timeout", type=float, default=60.0)
    ap.add_argument("--lean-bin")
    a = ap.parse_args()
    code = Path(a.file).read_text(encoding="utf-8") if a.file else sys.stdin.read()
    print(json.dumps(verify(code, timeout=a.timeout, lean_bin=a.lean_bin), ensure_ascii=False, indent=2))
