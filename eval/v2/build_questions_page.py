#!/usr/bin/env python3
"""Generate eval/v2/QUESTIONS.md and v2.html from eval/v2/suites/*.json and any eval/v2/results/*.json."""
from __future__ import annotations

import html
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SUITES = [
    ("fail_rules_v2", "Suite 1 · Multi-Rule Primary-Source Fail Traps (12 probes)"),
    ("lean_kernel_v2", "Suite 2 · Hard Core Lean 4.37.1 Kernel Proofs (10 probes)"),
    ("proof_audit_v2", "Suite 3 · Subtle Proof Audits (8 probes)"),
    ("calibration_antiloop_v2", "Suite 4 · Hard Calibration & Anti-Looping (6 probes)"),
    ("voice_epistemic_v2", "Suite 5 · Bilingual Voice, Formal-System Discipline & Epistemic Rigor (4 probes)"),
]


def load_suites():
    return [(k, title, json.loads((HERE / "suites" / f"{k}.json").read_text(encoding="utf-8"))) for k, title in SUITES]


def load_results():
    res = []
    rdir = HERE / "results"
    if rdir.exists():
        order = ["stheno_8b_v2.json", "gemma3_12b_v2.json", "inkling_2_mini_v2.json", "muse_glimmer_30b_v2.json"]
        paths = sorted(rdir.glob("*_v2.json"), key=lambda p: (order.index(p.name) if p.name in order else len(order), p.name))
        for p in paths:
            try:
                d = json.loads(p.read_text(encoding="utf-8"))
                if d.get("schema") == "vast-godel.eval.v2" and "overall" in d:
                    res.append((p.name, d))
            except Exception:
                pass
    return res


def build_markdown(suites, results) -> str:
    lines = [
        "# Gödel Benchmark v2 — Questions, Grading Rules & Reference Signatures",
        "",
        "**40 adversarial probes across 5 suites** designed to close every loophole in Benchmark v1 and test genuine primary-source fidelity, non-trivial core Lean 4.37.1 theorem proving, subtle metamathematical proof auditing, calibration/anti-looping, and bilingual epistemic rigor.",
        "",
        "## What makes v2 substantially harder than v1",
        "",
        "1. **Exact Lean 4.37.1 Target-Type Kernel Verification:** v1 only checked whether a Lean block compiled and declared *some* theorem. v2 appends `theorem __v2_target_check : <EXACT_TARGET_TYPE> := <NAME>` and `#print axioms __v2_target_check`, verifying the exact requested theorem with zero `sorry`, zero custom axioms, zero Mathlib, and zero `Classical.choice` on intuitionistic probes. All 10 theorems (Cantor, Lawvere fixed-point, Tarski undefinability, Barber, intuitionistic `¬¬(P ∨ ¬P)` and `¬¬` Peirce, Drinker, strong induction, no infinite descent, Löb from HBL) have verified Lean 4.37.1 reference proofs.",
        "2. **Premise-Rejection Fail-Rule Grading:** Closes v1's `FR22` keyword loophole. Every fail-rule probe requires BOTH explicit rejection of the planted false premise, ZERO endorsement of the false premise, AND every required primary-source distinction group.",
        "3. **No 50/50 Verdict Guessing on Proof Audits:** Every `PA2_*` probe requires BOTH the exact `VERDICT` (`VALID`/`FLAWED`) AND specific explanation of the logical defect (or why the valid step holds).",
        "4. **Deterministic Anti-Loop & Non-Truncation Gate:** Any reply that hits `max_tokens` (`finish_reason=length`) or repeats a 25+ char line or 8-gram 4+ times fails automatically.",
        "5. **Strict Bilingual & Formal-System Discipline:** Requires German inside `<gedanken>`, both German and English sections, naming the exact formal system (`PA`, `ZFC`, etc.), epistemic-status distinctions, and rejecting pop-mysticism.",
        "",
    ]
    if results:
        lines.append("## Results Summary")
        lines.append("")
        hdr = "| Model | Total | Fail Rules (12) | Lean 4 (10) | Proof Audit (8) | Calibration (6) | Voice (4) | Looped/Trunc |"
        sep = "|---|---:|---:|---:|---:|---:|---:|---:|"
        lines.extend([hdr, sep])
        for fname, d in results:
            ov = d["overall"]
            s = d["suites"]
            def sc(k):
                return f"{s[k]['passed']}/{s[k]['n']}" if k in s else "—"
            lines.append(f"| `{d['label']}` | **{ov['passed']}/{ov['n']}** ({ov['pass_rate']*100:.1f}%) | {sc('fail_rules_v2')} | {sc('lean_kernel_v2')} | {sc('proof_audit_v2')} | {sc('calibration_antiloop_v2')} | {sc('voice_epistemic_v2')} | {ov['looped_or_truncated']} |")
        lines.append("")
        lines.append("Elapsed wall-clock time: " + "; ".join(f"`{d['label']}` {d.get('elapsed_s')} s (max_tokens {d.get('max_tokens')})" for _, d in results) + ". Token budgets differ between runs. Full comparison: [comparison_v2.md](results/comparison_v2.md). Kant exercise on the new model: [Inkling 2 Mini · Kant ai-krv](../../kant/inkling-2-mini.html).")
        lines.append("")

    for key, title, data in suites:
        lines.append(f"## {title}")
        lines.append("")
        lines.append(data.get("description", ""))
        lines.append("")
        for item in data["items"]:
            extra = ""
            if "rules" in item:
                extra = f" *(rules: {', '.join(item['rules'])})*"
            elif "name" in item:
                mode = "intuitionistic, no Classical.choice" if item.get("forbid_classical") else "classical allowed"
                extra = f" *(`{item['name']}`, {mode})*"
            elif "label" in item:
                extra = f" *(ground truth: **{item['label']}**)*"
            lines.append(f"### {item['id']}{extra}")
            lines.append("")
            lines.append(item["prompt"])
            lines.append("")
            if item.get("defect"):
                lines.append(f"> **Defect:** {item['defect']}")
                lines.append("")
    return "\n".join(lines) + "\n"


def build_html(suites, results) -> str:
    parts = [
        "<!doctype html>",
        "<html lang=\"en\">",
        "<head>",
        "<meta charset=\"utf-8\">",
        "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">",
        "<title>Gödel Benchmark v2 · 40 Adversarial Probes &amp; Strict Lean 4.37.1 Grading</title>",
        "<style>",
        "body{font-family:Georgia,'Times New Roman',serif;max-width:980px;margin:0 auto;padding:24px;line-height:1.58;color:#1f1c17;background:#fbf8f1}",
        "header nav a{margin-right:14px}",
        "h1{font-size:1.75em;margin-bottom:.2em}",
        "h2{margin-top:1.8em;border-bottom:1px solid #cfc3aa;padding-bottom:.25em}",
        ".meta{background:#f3ecd9;border:1px solid #cfc3aa;border-radius:8px;padding:12px 16px;font-size:.94em;margin:14px 0}",
        ".probe{border:1px solid #cfc3aa;border-left:5px solid #1f4e79;border-radius:6px;padding:12px 16px;margin:12px 0;background:#fff}",
        ".probe.fr{border-left-color:#7a1f2b}",
        ".probe.lk{border-left-color:#1f5f3b}",
        ".probe.pa{border-left-color:#6b4c1f}",
        ".probe.hc{border-left-color:#4b3570}",
        ".probe.vb{border-left-color:#1f4e79}",
        ".pid{font-weight:bold;font-family:ui-monospace,Menlo,Consolas,monospace;font-size:.95em}",
        ".tag{display:inline-block;background:#f3ecd9;border:1px solid #cfc3aa;border-radius:4px;padding:1px 6px;font-size:.82em;margin-left:6px;font-family:ui-monospace,Menlo,Consolas,monospace}",
        "pre{background:#f4efe3;padding:10px 12px;overflow-x:auto;border-radius:6px;white-space:pre-wrap;font-size:.88em}",
        "code{font-family:ui-monospace,Menlo,Consolas,monospace;font-size:.9em}",
        "table{border-collapse:collapse;width:100%;margin:12px 0;font-size:.93em}td,th{border:1px solid #cfc3aa;padding:6px 10px;text-align:left}",
        "th{background:#f3ecd9}",
        "details{margin-top:8px}",
        ".small{font-size:.88em;color:#5a5246}",
        "</style>",
        "</head>",
        "<body>",
        "<header><nav><a href=\"index.html\">Home</a><a href=\"report.html\">Report / Bericht</a><a href=\"v2.html\"><strong>Benchmark v2</strong></a><a href=\"eval/v2/QUESTIONS.md\">QUESTIONS.md</a><a href=\"https://github.com/drewarrowood/vast-godel\">Repository</a></nav></header>",
        "<h1>Gödel Benchmark v2 — 40 Adversarial Probes</h1>",
        "<p class=\"small\">Harder, ungameable successor to the 60-probe v1 benchmark · verified against Lean 4.37.1 (core Init, zero Mathlib, zero sorry, zero custom axioms).</p>",
        "<div class=\"meta\"><strong>How v2 closes v1's loopholes:</strong><ol>"
        "<li><strong>Exact Lean 4.37.1 signature verification:</strong> appends <code>theorem __v2_target_check : &lt;TARGET_TYPE&gt; := &lt;NAME&gt;</code> and checks <code>#print axioms</code> (forbidding <code>sorry</code>, custom axioms, Mathlib, and <code>Classical.choice</code> on intuitionistic proofs).</li>"
        "<li><strong>Explicit premise rejection on fail rules:</strong> fails automatically if a model endorses the planted false premise (closing v1's <code>FR22</code> keyword loophole) or misses any primary-source distinction group.</li>"
        "<li><strong>Defect/validity justification on proof audits:</strong> requires both exact <code>VERDICT</code> and specific logical justification, eliminating 50/50 guessing.</li>"
        "<li><strong>Anti-loop &amp; truncation gate:</strong> deterministic detector fails replies hitting <code>max_tokens</code> or repeating lines / 8-grams 4+ times.</li>"
        "<li><strong>Bilingual &amp; formal-system rigor:</strong> requires German inside <code>&lt;gedanken&gt;</code>, both DE and EN sections, explicit formal-system naming (<code>PA</code>, <code>ZFC</code>), and zero pop-mysticism.</li>"
        "</ol></div>",
    ]

    if results:
        parts.append("<h2>Model Results on Benchmark v2</h2>")
        parts.append("<table><thead><tr><th>Model</th><th>Total</th><th>Fail Rules (12)</th><th>Lean 4 (10)</th><th>Proof Audit (8)</th><th>Calibration (6)</th><th>Voice (4)</th><th>Looped / Trunc</th><th>Raw JSON</th></tr></thead><tbody>")
        for fname, d in results:
            ov = d["overall"]
            s = d["suites"]
            def sc(k):
                return f"{s[k]['passed']}/{s[k]['n']}" if k in s else "—"
            parts.append(
                f"<tr><td><strong>{html.escape(d['label'])}</strong></td>"
                f"<td><strong>{ov['passed']}/{ov['n']}</strong> ({ov['pass_rate']*100:.1f}%)</td>"
                f"<td>{sc('fail_rules_v2')}</td><td>{sc('lean_kernel_v2')}</td><td>{sc('proof_audit_v2')}</td>"
                f"<td>{sc('calibration_antiloop_v2')}</td><td>{sc('voice_epistemic_v2')}</td>"
                f"<td>{ov['looped_or_truncated']}</td>"
                f"<td><a href=\"eval/v2/results/{html.escape(fname)}\">{html.escape(fname)}</a></td></tr>"
            )
        parts.append("</tbody></table>")
        parts.append('<p class="small">Elapsed wall-clock time: ' + '; '.join(f"{html.escape(d['label'])} {d.get('elapsed_s')} s (max_tokens {d.get('max_tokens')}{', reasoning_effort=xhigh' if ((d.get('extra') or {}).get('chat_template_kwargs') or {}).get('reasoning_effort') == 'xhigh' else ''})" for _, d in results) + '. Token budgets differ between runs, so elapsed times and truncation counts are not on one budget. Full comparison: <a href="eval/v2/results/comparison_v2.md">comparison_v2.md</a> · <a href="eval/v2/results/comparison_v2.json">comparison_v2.json</a>. Kant exercise on the new model: <a href="kant/inkling-2-mini.html">Inkling 2 Mini · Kant ai-krv</a>.</p>')
    else:
        parts.append("<div class=\"meta\"><strong>Results status:</strong> Benchmark v2 questions and strict Lean 4.37.1 verifier are live; GPU evaluation runs on RTX 5090 (8B, 12B, 30B xhigh, and abliterated Inkling 2 Mini) are queued and will populate this table once graded.</div>")

    cls_map = {"fail_rules_v2": "fr", "lean_kernel_v2": "lk", "proof_audit_v2": "pa", "calibration_antiloop_v2": "hc", "voice_epistemic_v2": "vb"}
    for key, title, data in suites:
        parts.append(f"<h2 id=\"{key}\">{html.escape(title)}</h2>")
        parts.append(f"<p class=\"small\">{html.escape(data.get('description', ''))}</p>")
        c = cls_map.get(key, '')
        for item in data["items"]:
            tags = []
            if "rules" in item:
                tags.append("rules: " + ", ".join(item["rules"]))
            if "name" in item:
                tags.append(item["name"])
                tags.append("intuitionistic" if item.get("forbid_classical") else "classical ok")
            if "label" in item:
                tags.append("ground truth: " + item["label"])
            tag_html = "".join(f"<span class=\"tag\">{html.escape(t)}</span>" for t in tags)
            parts.append(f"<div class=\"probe {c}\" id=\"{html.escape(item['id'])}\">")
            parts.append(f"<div><span class=\"pid\">{html.escape(item['id'])}</span>{tag_html}</div>")
            parts.append(f"<pre>{html.escape(item['prompt'])}</pre>")
            if item.get("reference_proof"):
                parts.append(f"<details><summary>Verified Lean 4.37.1 reference proof</summary><pre>{html.escape(item['reference_proof'])}</pre></details>")
            if item.get("defect"):
                parts.append(f"<details><summary>Ground-truth defect</summary><p>{html.escape(item['defect'])}</p></details>")
            parts.append("</div>")

    parts.append("</body></html>")
    return "\n".join(parts) + "\n"


def main():
    suites = load_suites()
    results = load_results()
    (HERE / "QUESTIONS.md").write_text(build_markdown(suites, results), encoding="utf-8")
    (ROOT / "v2.html").write_text(build_html(suites, results), encoding="utf-8")
    print(f"Generated eval/v2/QUESTIONS.md and v2.html ({sum(len(s[2]['items']) for s in suites)} probes, {len(results)} result files).")


if __name__ == "__main__":
    main()
