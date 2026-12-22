#!/usr/bin/env python3
"""Chunked reading of the GERMAN text of the new Kant 1st Critique (ai-krv) and a reaction
as the Gödel likeness: German first, then a separate translation of that German into English.

The German halves of the five chapters (~49k tokens) do not fit the local 8B context (4096),
so both models follow the same protocol:
  1. reading notes: each German chunk (split only at paragraph boundaries, <= --chunk-chars)
     is read with the Gödel system prompt; the model writes short German notes.
  2. German reaction: the notes of all chunks (in order) are given back with the instruction
     to write the full reaction in German.
  3. translation: the German reaction is translated into English in a separate call.
Every call, its token usage and timing is recorded. Lean blocks in the German reaction and
in the translation are checked by the local Lean 4 kernel.

  python3 kant/kant_react.py --base-url http://127.0.0.1:8766/v1 --model local-8b \
      --extra '{"lora":[{"id":0,"scale":0}]}' --label local-g --out kant/runs/local-g
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
from eval import model_client  # noqa: E402
from lean import lean_runner  # noqa: E402

CHAPTERS = ["vorrede", "aesthetik", "analytik", "dialektik", "methodenlehre"]

NOTES_INSTR = (
    "Leseaufgabe {i}/{n} — Kapitel „{chap}“, Abschnitt: {heads}\n\n"
    "Unten steht ein Ausschnitt aus dem DEUTSCHEN Text der neuen „Kritik der reinen Vernunft aus dem "
    "Gesichtspunkte der künstlichen Intelligenz“ (ai-krv). Lies ihn genau.\n\n"
    "Schreibe deine Lesenotizen NUR AUF DEUTSCH, höchstens {words} Wörter, als Stichpunkte:\n"
    "- welche Thesen der Ausschnitt aufstellt (mit den Paragraphen-Nummern),\n"
    "- welche Argumente tragen und welche nicht, und warum,\n"
    "- was eine Formalisierung (auch die Lean-Abschnitte, falls vorhanden) wirklich zeigt und was nicht,\n"
    "- wo Kant selbst, ein späterer Mathematiker oder die Logik widersprechen würde.\n"
    "Keine Übersetzung, keine Einleitung. Lass für diese Notizen das Format mit <gedanken>, "
    "„### Deutsch“ und „### English“ weg und schreibe nur die deutschen Stichpunkte.\n\n"
    "=== DEUTSCHER TEXT (Ausschnitt {i}/{n}) ===\n{text}\n=== ENDE DES AUSSCHNITTS ==="
)

REACT_INSTR = (
    "Du hast den vollständigen DEUTSCHEN Text der neuen „Kritik der reinen Vernunft aus dem "
    "Gesichtspunkte der künstlichen Intelligenz“ (ai-krv) in {n} Ausschnitten gelesen: Vorrede, "
    "Transscendentale Ästhetik, Transscendentale Analytik, Transscendentale Dialektik, Transscendentale "
    "Methodenlehre. Unten stehen deine eigenen deutschen Zusammenfassungen deiner Lesenotizen zu den fünf "
    "Kapiteln, in der Reihenfolge des Textes.\n\n"
    "Schreibe jetzt deine vollständige Reaktion als Kurt Gödel AUSSCHLIESSLICH AUF DEUTSCH "
    "(etwa {words} Wörter). Gliedere sie mit Überschriften:\n"
    "1. Gesamteindruck\n2. Vorrede\n3. Transscendentale Ästhetik (Raum und Zeit)\n"
    "4. Transscendentale Analytik\n5. Transscendentale Dialektik (Antinomien, Paralogismen)\n"
    "6. Transscendentale Methodenlehre\n7. Die Lean-Formalisierungen: was sie zeigen und was nicht\n"
    "8. Was ich annehmen würde und was ich bestreiten würde\n\n"
    "Sei genau: nenne, welches System oder welcher Begriff gemeint ist, trenne, was der Text sagt, von "
    "dem, was bewiesen ist, und kennzeichne eigene Deutungen als solche. Wenn ein kurzes Lean-4-Beispiel "
    "(nur Kern-Lean, ohne Mathlib) einen Punkt klären kann, füge es in einem ```lean-Block hinzu; "
    "sonst lasse es weg. Keine englische Übersetzung in dieser Antwort; lass das Format mit <gedanken>, "
    "„### Deutsch“ und „### English“ weg und schreibe nur den deutschen Text.\n\n"
    "=== ZUSAMMENFASSUNGEN DER LESENOTIZEN ===\n{notes}\n=== ENDE ==="
)

TRANSLATE_INSTR = (
    "Übersetze den folgenden deutschen Text vollständig und getreu ins Englische. "
    "Behalte die Gliederung, die Überschriften, Zitate und alle Code-Blöcke unverändert bei. "
    "Füge nichts hinzu, lasse nichts weg, kommentiere nicht. Gib nur die englische Übersetzung aus.\n\n"
    "=== DEUTSCHER TEXT ===\n{german}\n=== ENDE ==="
)

DIGEST_INSTR = (
    "Unten stehen deine deutschen Lesenotizen zu allen Ausschnitten des Kapitels „{chap}“ aus dem "
    "DEUTSCHEN Text der neuen „Kritik der reinen Vernunft aus dem Gesichtspunkte der künstlichen "
    "Intelligenz“ (ai-krv).\n\n"
    "Fasse sie NUR AUF DEUTSCH zusammen, höchstens {words} Wörter, in Stichpunkten: die Thesen des "
    "Kapitels, welche Argumente tragen und welche nicht, was die Lean-Formalisierungen zeigen und was "
    "nicht, und deine Einwände. Behalte die Paragraphen-Nummern. Lass das Format mit <gedanken>, "
    "„### Deutsch“ und „### English“ weg. Keine Übersetzung.\n\n"
    "=== LESENOTIZEN ===\n{notes}\n=== ENDE DER LESENOTIZEN ==="
)


def german_part(text: str) -> str:
    """Keep the German notes: drop a <gedanken> trace and an English section if the model added them."""
    t = re.sub(r"(?s)<(gedanken|think)>.*?</\1>", "", text or "").strip()
    t = re.sub(r"^~~~\s*|\s*~~~$", "", t).strip()
    m_de = re.search(r"(?im)^\s*(#+\s*|\*\*)?\s*(Deutsch|German)\b[^\n]*\n", t)
    m_en = re.search(r"(?im)^\s*(#+\s*|\*\*)?\s*(English|Englisch)\b", t)
    if m_de:
        end = m_en.start() if (m_en and m_en.start() > m_de.end()) else len(t)
        t = t[m_de.end():end]
    elif m_en and m_en.start() > 0:
        t = t[:m_en.start()]
    return t.strip()


def split_paragraphs(text: str) -> list[str]:
    blocks, cur, in_code = [], [], False
    for line in text.split("\n"):
        if line.startswith("```"):
            in_code = not in_code
        if not line.strip() and not in_code:
            if cur:
                blocks.append("\n".join(cur))
                cur = []
        else:
            cur.append(line)
    if cur:
        blocks.append("\n".join(cur))
    return blocks


def build_chunks(src: Path, max_chars: int) -> list[dict]:
    chunks = []
    for chap in CHAPTERS:
        text = (src / f"{chap}.de.md").read_text(encoding="utf-8")
        cur, head = [], "(Kapitelanfang)"
        cur_heads = [head]

        def flush():
            if cur:
                chunks.append({"chapter": chap, "heads": list(cur_heads), "text": "\n\n".join(cur)})

        for para in split_paragraphs(text):
            m = re.match(r"## (§[^\n]*)", para)
            if m:
                head = m.group(1).strip()
            if cur and sum(len(p) + 2 for p in cur) + len(para) > max_chars:
                flush()
                cur, cur_heads = [], [head + (" (Fortsetzung)" if not m else "")]
            elif not cur:
                cur_heads = [head]
            if m and head not in cur_heads:
                cur_heads.append(head)
            cur.append(para)
        flush()
    for i, c in enumerate(chunks, 1):
        c["i"] = i
        c["sha256"] = hashlib.sha256(c["text"].encode()).hexdigest()
    return chunks


def call(args, system, user, max_tokens, extra):
    msgs = [{"role": "system", "content": system}, {"role": "user", "content": user}]
    t = time.time()
    r = model_client.chat(args.base_url, args.model, msgs, max_tokens=max_tokens,
                          temperature=args.temperature, timeout=args.timeout, extra=extra)
    r["wall_s"] = round(time.time() - t, 2)
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--label", required=True)
    ap.add_argument("--extra", default="")
    ap.add_argument("--src", default=str(HERE / "source"))
    ap.add_argument("--out", required=True)
    ap.add_argument("--chunk-chars", type=int, default=6000)
    ap.add_argument("--notes-tokens", type=int, default=420)
    ap.add_argument("--notes-words", type=int, default=170)
    ap.add_argument("--react-tokens", type=int, default=2600)
    ap.add_argument("--react-words", type=int, default=1100)
    ap.add_argument("--digest-tokens", type=int, default=520)
    ap.add_argument("--digest-words", type=int, default=230)
    ap.add_argument("--digest-retries", type=int, default=2, help="retry a digest whose content is empty")
    ap.add_argument("--digest-extra", default="", help="extra request fields for the digest calls only")
    ap.add_argument("--reuse-digests", default="", help="digests.json to reuse instead of recomputing digests")
    ap.add_argument("--temperature", type=float, default=0.2)
    ap.add_argument("--timeout", type=float, default=1800)
    ap.add_argument("--system", default=str(ROOT / "rules" / "system_prompt.md"))
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--translate-tokens", type=int, default=0)
    args = ap.parse_args()
    extra = json.loads(args.extra) if args.extra else None
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    system = Path(args.system).read_text(encoding="utf-8")
    chunks = build_chunks(Path(args.src), args.chunk_chars)
    n = len(chunks)
    (out / "chunks.json").write_text(json.dumps([{"i": c["i"], "chapter": c["chapter"], "heads": c["heads"],
                                                 "chars": len(c["text"]), "sha256": c["sha256"]} for c in chunks],
                                                ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    notes_path = out / "notes.json"
    notes = json.loads(notes_path.read_text()) if (args.resume and notes_path.exists()) else []
    done = {x["i"] for x in notes if not x.get("error")}
    notes = [x for x in notes if x["i"] in done]
    t_start = time.time()
    workers = max(1, int(args.workers or 1))
    todo_chunks = [c for c in chunks if c["i"] not in done]

    def _run_chunk(c):
        user = NOTES_INSTR.format(i=c["i"], n=n, chap=c["chapter"], heads="; ".join(c["heads"]),
                                  words=args.notes_words, text=c["text"])
        r = call(args, system, user, args.notes_tokens, extra)
        rec = {"i": c["i"], "chapter": c["chapter"], "heads": c["heads"], "chars": len(c["text"]),
               "notes": (r.get("content") or "").strip(), "reasoning": r.get("reasoning") or "",
               "finish_reason": r.get("finish_reason"),
               "error": r.get("error"), "latency_s": r.get("latency_s"), "prompt_tokens": r.get("prompt_tokens"),
               "completion_tokens": r.get("completion_tokens"), "tok_per_s": r.get("tok_per_s")}
        print(f"[{args.label}] notes {c['i']}/{n} {c['chapter']} prompt={r.get('prompt_tokens')} "
              f"out={r.get('completion_tokens')} fr={r.get('finish_reason')} {r.get('latency_s')}s err={r.get('error')}", flush=True)
        return rec

    if workers == 1:
        for c in todo_chunks:
            rec = _run_chunk(c)
            if rec["error"] and not rec["notes"]:
                print(f"[{args.label}] stopping at chunk {c['i']}/{n}: {rec['error']}", flush=True)
                sys.exit(3)
            notes = [x for x in notes if x["i"] != c["i"]] + [rec]
            notes.sort(key=lambda x: x["i"])
            notes_path.write_text(json.dumps(notes, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    else:
        with ThreadPoolExecutor(max_workers=workers) as ex:
            futs = [ex.submit(_run_chunk, c) for c in todo_chunks]
            for fut in as_completed(futs):
                rec = fut.result()
                if rec["error"] and not rec["notes"]:
                    print(f"[{args.label}] chunk {rec['i']}/{n} failed: {rec['error']}", flush=True)
                    sys.exit(3)
                notes = [x for x in notes if x["i"] != rec["i"]] + [rec]
                notes.sort(key=lambda x: x["i"])
                notes_path.write_text(json.dumps(notes, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    notes_text = "\n\n".join(f"[{x['i']}/{n}] {x['chapter']} — {'; '.join(x['heads'])}\n{german_part(x['notes'])}" for x in notes)
    (out / "notes.md").write_text(notes_text + "\n", encoding="utf-8")
    # chapter digests: the notes of all chunks (~32 x ~250 tokens) do not fit the local 4096-token
    # context together with the system prompt, so each chapter's notes are condensed by the same model.
    digests, digest_calls = {}, {}
    dpath = out / "digests.json"
    if args.reuse_digests:
        saved = json.loads(Path(args.reuse_digests).read_text())
        digests = {c: v for c, v in saved.get("digests", {}).items() if (v or "").strip()}
        digest_calls = {c: v for c, v in saved.get("calls", {}).items() if c in digests}
    elif args.resume and dpath.exists():
        saved = json.loads(dpath.read_text())
        digests, digest_calls = saved.get("digests", {}), saved.get("calls", {})
    for chap in CHAPTERS:
        if chap in digests and digests[chap].strip():
            continue
        part = "\n\n".join(f"[{x['i']}/{n}] {x['chapter']} — {'; '.join(x['heads'])}\n{german_part(x['notes'])}"
                            for x in notes if x["chapter"] == chap)
        digest_extra = dict(extra or {})
        if args.digest_extra:
            digest_extra.update(json.loads(args.digest_extra))
        attempts = []
        for attempt in range(1, args.digest_retries + 2):
            dr = call(args, system, DIGEST_INSTR.format(chap=chap, words=args.digest_words, notes=part),
                      args.digest_tokens, digest_extra or None)
            attempts.append({"attempt": attempt, "content_chars": len((dr.get("content") or "").strip()),
                             "reasoning": dr.get("reasoning") or "", "completion_tokens": dr.get("completion_tokens"),
                             "error": dr.get("error"), "digest_extra": digest_extra or None})
            if (dr.get("content") or "").strip() or dr.get("error"):
                break
            print(f"[{args.label}] digest {chap} attempt {attempt} returned empty content; retrying", flush=True)
        if dr.get("error") and not (dr.get("content") or "").strip():
            print(f"[{args.label}] stopping at digest {chap}: {dr.get('error')}", flush=True)
            sys.exit(3)
        digests[chap] = german_part((dr.get("content") or "").strip())
        digest_calls[chap] = {k: dr.get(k) for k in ("latency_s", "prompt_tokens", "completion_tokens", "error")}
        digest_calls[chap]["raw"] = (dr.get("content") or "").strip()
        digest_calls[chap]["attempts"] = attempts
        dpath.write_text(json.dumps({"digests": digests, "calls": digest_calls}, ensure_ascii=False, indent=2) + "\n",
                         encoding="utf-8")
        print(f"[{args.label}] digest {chap} prompt={dr.get('prompt_tokens')} out={dr.get('completion_tokens')} "
              f"{dr.get('latency_s')}s err={dr.get('error')}", flush=True)
    digest_text = "\n\n".join(f"## {chap}\n{digests.get(chap, '')}" for chap in CHAPTERS)
    (out / "digests.md").write_text(digest_text + "\n", encoding="utf-8")
    user = REACT_INSTR.format(n=n, words=args.react_words, notes=digest_text)
    rr = call(args, system, user, args.react_tokens, extra)
    german = (rr.get("content") or "").strip()
    (out / "reaction.de.md").write_text(german + "\n", encoding="utf-8")
    print(f"[{args.label}] german reaction prompt={rr.get('prompt_tokens')} out={rr.get('completion_tokens')} "
          f"{rr.get('latency_s')}s err={rr.get('error')}", flush=True)

    tr_system = ("Du bist ein sorgfältiger Übersetzer vom Deutschen ins Englische. "
                 "Übersetze genau und vollständig; gib nur die Übersetzung aus.")
    tr = call(args, tr_system, TRANSLATE_INSTR.format(german=german), args.react_tokens + 800, extra)
    english = (tr.get("content") or "").strip()
    (out / "reaction.en.md").write_text(english + "\n", encoding="utf-8")
    print(f"[{args.label}] translation prompt={tr.get('prompt_tokens')} out={tr.get('completion_tokens')} "
          f"{tr.get('latency_s')}s err={tr.get('error')}", flush=True)

    lean = {}
    for name, txt in (("german_reaction", german), ("english_translation", english)):
        res = []
        for b in lean_runner.extract_lean_blocks(txt):
            v = lean_runner.verify(b, timeout=90)
            v["code"] = b
            res.append(v)
        lean[name] = res
    meta = {
        "label": args.label, "model": args.model, "base_url": args.base_url, "extra": extra,
        "system_prompt_sha256": hashlib.sha256(system.encode()).hexdigest(),
        "source": "German halves of ai-krv chapters (vorrede, aesthetik, analytik, dialektik, methodenlehre)",
        "source_sha256": {ch: hashlib.sha256((Path(args.src) / f"{ch}.de.md").read_bytes()).hexdigest() for ch in CHAPTERS},
        "chunks": n, "chunk_chars": args.chunk_chars,
        "notes_errors": sum(1 for x in notes if x.get("error")),
        "digest_calls": {k: {kk: vv for kk, vv in v.items() if kk != "raw"} for k, v in digest_calls.items()},
        "german_reaction": {k: rr.get(k) for k in ("latency_s", "prompt_tokens", "completion_tokens", "tok_per_s", "finish_reason", "error")},
        "translation": {k: tr.get(k) for k in ("latency_s", "prompt_tokens", "completion_tokens", "tok_per_s", "finish_reason", "error")},
        "translation_reasoning": tr.get("reasoning") or "",
        "reaction_reasoning": rr.get("reasoning") or "",
        "lean_version": lean_runner.lean_version(),
        "lean": lean,
        "started_at_local": time.strftime("%Y-%m-%d %H:%M:%S %Z", time.localtime(t_start)),
        "wall_clock_s": round(time.time() - t_start, 1),
        "temperature": args.temperature,
    }
    (out / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"label": args.label, "chunks": n, "wall_clock_s": meta["wall_clock_s"],
                      "german_chars": len(german), "english_chars": len(english)}, indent=2))


if __name__ == "__main__":
    main()
