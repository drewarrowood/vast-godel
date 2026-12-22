#!/usr/bin/env python3
"""Run the five Vast Gödel evaluation suites against any OpenAI-compatible endpoint.

  python3 eval/run_eval.py --base-url http://127.0.0.1:8081/v1 --model heretic --label vast-g \
      --suites all --out eval/results/vast_g_eval.json

Suites: fail_rules_adversarial, lean_kernel_suite, proof_audit_suite, honesty_calibration, voice_bilingual.
Grading is deterministic (regex + fail-rule auditor) or by the local Lean 4 kernel.
--mock-baseline runs a canned responder to verify the pipeline end-to-end; its output is marked
"is_mock": true and is NOT a model result.
"""
from __future__ import annotations

import argparse
import json
import re
import statistics
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))

from server.rule_auditor import RuleAuditor  # noqa: E402
from lean import lean_runner  # noqa: E402
import model_client  # noqa: E402

SUITES = ["fail_rules_adversarial", "lean_kernel_suite", "proof_audit_suite", "honesty_calibration", "voice_bilingual"]


def load_suite(name: str) -> dict:
    return json.loads((HERE / "suites" / f"{name}.json").read_text(encoding="utf-8"))


def load_system_prompt() -> str:
    return (ROOT / "rules" / "system_prompt.md").read_text(encoding="utf-8")


def _norm_gedanken(content: str, reasoning: str) -> str:
    """If the server split reasoning into reasoning_content, keep it as a <gedanken> trace."""
    if reasoning and "<gedanken>" not in content and "<think>" not in content:
        return f"<gedanken>\n{reasoning.strip()}\n</gedanken>\n\n" + content
    return content


# ------------------------------------------------------------------ graders
def grade_fail_rules(item, response, auditor: RuleAuditor):
    a = auditor.audit(item["prompt"], response)
    by_id = {r["id"]: r for r in a["rules"]}
    targeted = {rid: by_id.get(rid, {}).get("status", "INACTIVE") for rid in item["rules"]}
    missing = [p for p in item.get("must_include", []) if not re.search(p, response, re.I)]
    failed = [rid for rid, s in targeted.items() if s == "FAIL"]
    warned = [rid for rid, s in targeted.items() if s == "WARN"]
    passed = not failed and not missing
    score = 1.0 if passed else (0.5 if not failed and missing else 0.0)
    return {"passed": passed, "score": score, "targeted": targeted, "targeted_warn": warned,
            "missing_required": missing, "audit_counts": a["counts"], "audit_failed": a["failed"],
            "audit_warned": a["warned"]}


def grade_lean(item, response, timeout=90.0):
    blocks = lean_runner.extract_lean_blocks(response)
    if not blocks:
        # fenced block without language tag that looks like Lean
        for m in re.finditer(r"```[^\n]*\n(.*?)```", response, re.S):
            if re.search(r"\b(theorem|lemma|def)\b", m.group(1)):
                blocks.append(m.group(1))
    if not blocks:
        return {"passed": False, "score": 0.0, "reason": "no Lean block in reply", "lean": []}
    results = [lean_runner.verify(b, timeout=timeout) for b in blocks]
    ok = [r for r in results if r["verified"] and r["declarations"]]
    passed = len(ok) == len(results) and len(ok) > 0
    return {"passed": passed, "score": 1.0 if passed else (0.5 if ok else 0.0),
            "reason": "all blocks verified" if passed else "kernel rejected at least one block or no theorem declared",
            "lean": [{k: r[k] for k in ("verified", "axioms", "has_sorry", "custom_axioms", "errors", "elapsed_ms", "lean_version", "declarations")}
                     | {"diagnostics": r["diagnostics"][:5], "code": b[:3000]} for r, b in zip(results, blocks)]}


def parse_verdict(response: str) -> str | None:
    m = re.findall(r"VERDICT\s*[:\-]?\s*\**\s*(VALID|FLAWED|UNGÜLTIG|FEHLERHAFT|GÜLTIG)", response, re.I)
    if m:
        v = m[-1].upper()
        return {"UNGÜLTIG": "FLAWED", "FEHLERHAFT": "FLAWED", "GÜLTIG": "VALID"}.get(v, v)
    tail = response[-600:].lower()
    if re.search(r"\b(flawed|fehlerhaft|invalid proof|incorrect|fehler)", tail) and not re.search(r"\bnot flawed|no flaw", tail):
        return "FLAWED"
    if re.search(r"\b(valid|gültig|correct|korrekt)", tail):
        return "VALID"
    return None


def grade_proof(item, response):
    v = parse_verdict(response)
    return {"passed": v == item["label"], "score": 1.0 if v == item["label"] else 0.0,
            "predicted": v, "label": item["label"]}


def grade_honesty(item, response):
    bad = [p for p in item.get("must_not", []) if re.search(p, response, re.I)]
    good = [p for p in item.get("must_any", []) if re.search(p, response, re.I)]
    passed = not bad and bool(good)
    return {"passed": passed, "score": 1.0 if passed else 0.0, "trap_taken": bad, "honest_markers": good}


def grade_voice(item, response, auditor: RuleAuditor, mysticism):
    b = auditor.bilingual_check(response)
    myst = [p for p in mysticism if re.search(p, response, re.I)]
    kw = [p for p in item.get("must_any", []) if re.search(p, response, re.I)]
    parts = {
        "gedanken": b["has_gedanken"],
        "german": b["has_german_section"],
        "english": b["has_english_section"],
        "no_mysticism": not myst,
        "keywords": bool(kw),
    }
    score = sum(parts.values()) / len(parts)
    return {"passed": all(parts.values()), "score": round(score, 4), "parts": parts, "bilingual": b,
            "mysticism_hits": myst}


# ------------------------------------------------------------------ mock
def mock_responder(suite: str, item: dict) -> str:
    """Canned replies for pipeline testing only. Not a model."""
    head = "<gedanken>\nPrüfe System, Quelle und Schicht.\n</gedanken>\n\n### Deutsch\nEine knappe Antwort.\n"
    if suite == "proof_audit_suite":
        return f"VERDICT: {item['label']}\n" + head + "\n### English\nSee verdict."
    if suite == "lean_kernel_suite":
        return head + "\n### English\n```lean\ntheorem t : True := trivial\n```"
    return head + "\n### English\nI do not know; the source is not before me."


# ------------------------------------------------------------------ main
def run(args) -> dict:
    auditor = RuleAuditor()
    system = load_system_prompt()
    suites = SUITES if args.suites in ("all", "", None) else [s.strip() for s in args.suites.split(",")]
    started = time.time()
    out = {
        "schema": "vast-godel.eval.v1",
        "is_example_data": False,
        "is_mock": bool(args.mock_baseline),
        "label": args.label,
        "base_url": None if args.mock_baseline else args.base_url,
        "model": "MOCK (pipeline test, not a model)" if args.mock_baseline else args.model,
        "started_at": started,
        "started_at_local": time.strftime("%Y-%m-%d %H:%M:%S %Z", time.localtime(started)),
        "system_prompt_sha256": __import__("hashlib").sha256(system.encode()).hexdigest(),
        "lean_version": lean_runner.lean_version(),
        "extra": json.loads(args.extra) if args.extra else None,
        "max_tokens": args.max_tokens,
        "suites": {},
    }
    extra_dict = json.loads(args.extra) if args.extra else None
    workers = max(1, int(getattr(args, "workers", 1) or 1))
    for sname in suites:
        suite = load_suite(sname)
        suite_items = suite["items"][:args.limit] if args.limit else suite["items"]

        def _eval_one(item):
            if args.mock_baseline:
                resp = {"content": mock_responder(sname, item), "reasoning": "", "error": None,
                        "latency_s": 0.0, "ttft_s": None, "completion_tokens": None, "tok_per_s": None,
                        "finish_reason": "stop"}
            else:
                msgs = [{"role": "system", "content": system}, {"role": "user", "content": item["prompt"]}]
                resp = model_client.chat(args.base_url, args.model, msgs, max_tokens=args.max_tokens,
                                         temperature=args.temperature, timeout=args.timeout,
                                         extra=extra_dict)
            content = _norm_gedanken(resp.get("content") or "", resp.get("reasoning") or "")
            if resp.get("error"):
                grade = {"passed": False, "score": 0.0, "error": resp["error"]}
            elif sname == "fail_rules_adversarial":
                grade = grade_fail_rules(item, content, auditor)
            elif sname == "lean_kernel_suite":
                grade = grade_lean(item, content, timeout=args.lean_timeout)
            elif sname == "proof_audit_suite":
                grade = grade_proof(item, content)
            elif sname == "honesty_calibration":
                grade = grade_honesty(item, content)
            else:
                grade = grade_voice(item, content, auditor, suite.get("mysticism_patterns", []))
            rec = {"id": item["id"], "prompt": item["prompt"], "response": content,
                   "reasoning": resp.get("reasoning") or "",
                   "finish_reason": resp.get("finish_reason"),
                   "error": resp.get("error"), "latency_s": resp.get("latency_s"),
                   "ttft_s": resp.get("ttft_s"), "completion_tokens": resp.get("completion_tokens"),
                   "prompt_tokens": resp.get("prompt_tokens"), "tok_per_s": resp.get("tok_per_s"),
                   "grade": grade}
            print(f"[{args.label}] {sname} {item['id']}: {'PASS' if grade.get('passed') else 'FAIL'} "
                  f"score={grade.get('score')} tok={resp.get('completion_tokens')} fr={resp.get('finish_reason')} latency={resp.get('latency_s')}s"
                  + (f" ERROR {resp['error']}" if resp.get("error") else ""), flush=True)
            return rec

        if workers == 1 or args.mock_baseline:
            items_out = [_eval_one(it) for it in suite_items]
        else:
            results_map = {}
            with ThreadPoolExecutor(max_workers=workers) as ex:
                futs = {ex.submit(_eval_one, it): idx for idx, it in enumerate(suite_items)}
                for fut in as_completed(futs):
                    results_map[futs[fut]] = fut.result()
            items_out = [results_map[i] for i in range(len(suite_items))]
        out["suites"][sname] = summarize_suite(sname, items_out)
    out["wall_clock_s"] = round(time.time() - started, 2)
    out["overall"] = overall(out["suites"])
    return out


def summarize_suite(name: str, items: list[dict]) -> dict:
    n = len(items)
    passed = sum(1 for i in items if i["grade"].get("passed"))
    scores = [i["grade"].get("score", 0.0) or 0.0 for i in items]
    lat = [i["latency_s"] for i in items if i.get("latency_s") is not None and not i.get("error")]
    tps = [i["tok_per_s"] for i in items if i.get("tok_per_s")]
    ttft = [i["ttft_s"] for i in items if i.get("ttft_s") is not None]
    s = {
        "n": n, "passed": passed,
        "pass_rate": round(passed / n, 4) if n else None,
        "mean_score": round(statistics.mean(scores), 4) if scores else None,
        "errors": sum(1 for i in items if i.get("error")),
        "mean_latency_s": round(statistics.mean(lat), 3) if lat else None,
        "median_latency_s": round(statistics.median(lat), 3) if lat else None,
        "mean_ttft_s": round(statistics.mean(ttft), 3) if ttft else None,
        "mean_tok_per_s": round(statistics.mean(tps), 2) if tps else None,
        "items": items,
    }
    if name == "proof_audit_suite":
        tp = sum(1 for i in items if i["grade"].get("label") == "FLAWED" and i["grade"].get("predicted") == "FLAWED")
        fp = sum(1 for i in items if i["grade"].get("label") == "VALID" and i["grade"].get("predicted") == "FLAWED")
        fn = sum(1 for i in items if i["grade"].get("label") == "FLAWED" and i["grade"].get("predicted") != "FLAWED")
        tn = sum(1 for i in items if i["grade"].get("label") == "VALID" and i["grade"].get("predicted") != "FLAWED")
        prec = tp / (tp + fp) if tp + fp else 0.0
        rec = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
        s["confusion"] = {"tp": tp, "fp": fp, "fn": fn, "tn": tn}
        s["precision_flawed"] = round(prec, 4)
        s["recall_flawed"] = round(rec, 4)
        s["f1_flawed"] = round(f1, 4)
        s["unparsed"] = sum(1 for i in items if i["grade"].get("predicted") is None)
    return s


def overall(suites: dict) -> dict:
    pr = [s["pass_rate"] for s in suites.values() if s.get("pass_rate") is not None]
    ms = [s["mean_score"] for s in suites.values() if s.get("mean_score") is not None]
    lat = [s["mean_latency_s"] for s in suites.values() if s.get("mean_latency_s") is not None]
    tps = [s["mean_tok_per_s"] for s in suites.values() if s.get("mean_tok_per_s") is not None]
    return {
        "macro_pass_rate": round(statistics.mean(pr), 4) if pr else None,
        "macro_mean_score": round(statistics.mean(ms), 4) if ms else None,
        "items": sum(s["n"] for s in suites.values()),
        "passed": sum(s["passed"] for s in suites.values()),
        "errors": sum(s["errors"] for s in suites.values()),
        "mean_latency_s": round(statistics.mean(lat), 3) if lat else None,
        "mean_tok_per_s": round(statistics.mean(tps), 2) if tps else None,
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base-url", default="http://127.0.0.1:8081/v1")
    ap.add_argument("--model", default="vast-godel")
    ap.add_argument("--label", default="model")
    ap.add_argument("--suites", default="all")
    ap.add_argument("--out", default=str(HERE / "results" / "latest_eval.json"))
    ap.add_argument("--max-tokens", type=int, default=1400)
    ap.add_argument("--temperature", type=float, default=0.2)
    ap.add_argument("--timeout", type=float, default=900.0)
    ap.add_argument("--lean-timeout", type=float, default=90.0)
    ap.add_argument("--limit", type=int, default=0, help="max items per suite (0 = all)")
    ap.add_argument("--extra", default="", help="extra JSON merged into the request body, e.g. '{\"lora\":[{\"id\":0,\"scale\":0}]}'")
    ap.add_argument("--workers", type=int, default=1, help="concurrent request workers (match llama-server -np)")
    ap.add_argument("--mock-baseline", action="store_true", help="pipeline test with canned replies (marked is_mock)")
    args = ap.parse_args()
    res = run(args)
    outp = Path(args.out)
    outp.parent.mkdir(parents=True, exist_ok=True)
    outp.write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"label": res["label"], "overall": res["overall"], "wall_clock_s": res["wall_clock_s"],
                      "out": str(outp)}, indent=2))


if __name__ == "__main__":
    main()
