#!/usr/bin/env python3
"""Render kant/<name>.md and kant/<name>.html from a kant_react.py run directory.

  python3 kant/render_pages.py --run kant/runs/vast-g --name vast-g --title "Vast G"
"""
from __future__ import annotations

import argparse
import html
import json
from pathlib import Path

import markdown

HERE = Path(__file__).resolve().parent

CSS = """
body{font-family:Georgia,'Times New Roman',serif;max-width:980px;margin:0 auto;padding:24px;line-height:1.55;color:#1f1c17;background:#fbf8f1}
header nav a{margin-right:14px}
h1{font-size:1.7em;margin-bottom:.2em}
.meta{background:#f3ecd9;border:1px solid #cfc3aa;border-radius:8px;padding:10px 14px;font-size:.92em}
.meta code{font-size:.9em}
section.lang{border:1px solid #cfc3aa;border-radius:8px;padding:8px 20px;margin:18px 0;background:#fff}
section.de{border-left:6px solid #7a1f2b}
section.en{border-left:6px solid #1f4e79}
pre{background:#f4efe3;padding:10px;overflow-x:auto;border-radius:6px;white-space:pre-wrap}
code{font-family:ui-monospace,Menlo,Consolas,monospace;font-size:.9em}
table{border-collapse:collapse}td,th{border:1px solid #cfc3aa;padding:4px 8px}
details{margin:12px 0}
.small{font-size:.88em;color:#5a5246}
"""

NAV = ('<nav><a href="../index.html">← Comparative remarks / Vergleichende Bemerkungen</a>'
       '<a href="vast-g.html">Vast G</a><a href="local-g.html">Local G</a>'
       '<a href="../ui/index.html">Interactive UI</a></nav>')


def md(text: str) -> str:
    return markdown.markdown(text or "", extensions=["fenced_code", "tables", "sane_lists"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--name", required=True)
    ap.add_argument("--title", required=True)
    ap.add_argument("--model-line", default="")
    ap.add_argument("--hardware", default="")
    args = ap.parse_args()
    run = Path(args.run)
    meta = json.loads((run / "meta.json").read_text(encoding="utf-8"))
    de = (run / "reaction.de.md").read_text(encoding="utf-8").strip()
    en = (run / "reaction.en.md").read_text(encoding="utf-8").strip()
    digests = (run / "digests.md").read_text(encoding="utf-8").strip() if (run / "digests.md").exists() else ""
    notes = json.loads((run / "notes.json").read_text(encoding="utf-8"))
    chunks = json.loads((run / "chunks.json").read_text(encoding="utf-8"))

    lean_lines = []
    for part, res in (meta.get("lean") or {}).items():
        if not res:
            lean_lines.append(f"{part}: no Lean block")
        for i, v in enumerate(res, 1):
            lean_lines.append(f"{part} block {i}: verified={v.get('verified')}, sorry={v.get('has_sorry')}, "
                              f"custom axioms={v.get('custom_axioms')}, {v.get('lean_version')}")

    proto = [
        f"Source read / gelesener Text: the German halves of the five ai-krv chapters (Vorrede, Ästhetik, Analytik, Dialektik, Methodenlehre), {sum(c['chars'] for c in chunks):,} characters, in {len(chunks)} chunks split at paragraph boundaries.",
        "Protocol: (1) German reading notes for each chunk; (2) German digest of the notes of each chapter; (3) full reaction written in German; (4) separate call translating that German reaction into English.",
        f"Run started {meta.get('started_at_local')}; wall clock {meta.get('wall_clock_s')} s; temperature {meta.get('temperature')}; extra request fields {json.dumps(meta.get('extra'))}.",
        f"Lean on this run: {meta.get('lean_version')}. " + "; ".join(lean_lines),
    ]

    mdout = [f"# {args.title}: Reaktion auf die neue Kant-Kritik (ai-krv), deutscher Text / reaction to the new Kant Critique, German text",
             "", f"*{args.model_line}*" if args.model_line else "", f"*{args.hardware}*" if args.hardware else "", "",
             "## Leseprotokoll / Reading record", ""] + [f"- {p}" for p in proto] + [
             "", "## Deutsch — Reaktion (Original)", "", de, "",
             "## English — translation of the German reaction", "", en, "",
             "## Anhang: Kapitelzusammenfassungen der Lesenotizen / Appendix: chapter digests of the reading notes", "", digests, "",
             "## Anhang: Lesenotizen je Ausschnitt / Appendix: reading notes per chunk", ""]
    for x in notes:
        mdout += [f"### [{x['i']}/{len(chunks)}] {x['chapter']} — {'; '.join(x['heads'])}", "", x["notes"].strip(), ""]
    (HERE / f"{args.name}.md").write_text("\n".join(mdout) + "\n", encoding="utf-8")

    notes_html = "".join(
        f"<details><summary>[{x['i']}/{len(chunks)}] {html.escape(x['chapter'])} — {html.escape('; '.join(x['heads']))}</summary>{md(x['notes'])}</details>"
        for x in notes)
    page = f"""<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(args.title)} · Kant ai-krv</title>
<style>{CSS}</style>
</head>
<body>
<header>{NAV}</header>
<h1>{html.escape(args.title)}: Reaktion auf die neue Kant-Kritik (ai-krv)</h1>
<p class="small">{html.escape(args.model_line)}<br>{html.escape(args.hardware)}</p>
<div class="meta"><b>Leseprotokoll / Reading record</b><ul>{''.join(f'<li>{html.escape(p)}</li>' for p in proto)}</ul>
<a href="{args.name}.md">Markdown version (.md)</a></div>
<section class="lang de" id="deutsch" lang="de">
<h2>Deutsch — Reaktion (Original)</h2>
{md(de)}
</section>
<section class="lang en" id="english" lang="en">
<h2>English — translation of the German reaction</h2>
{md(en)}
</section>
<section>
<h2>Anhang / Appendix</h2>
<details><summary>Kapitelzusammenfassungen der Lesenotizen / chapter digests</summary>{md(digests)}</details>
<details><summary>Lesenotizen je Ausschnitt / reading notes per chunk ({len(notes)})</summary>{notes_html}</details>
<details><summary>meta.json</summary><pre>{html.escape(json.dumps({k: v for k, v in meta.items() if k != 'lean'}, ensure_ascii=False, indent=2))}</pre></details>
</section>
<footer>{NAV}</footer>
</body>
</html>
"""
    (HERE / f"{args.name}.html").write_text(page, encoding="utf-8")
    print(f"wrote kant/{args.name}.md and kant/{args.name}.html")


if __name__ == "__main__":
    main()
