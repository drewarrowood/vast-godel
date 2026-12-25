#!/usr/bin/env python3
"""Run Gödel Benchmark v2 against any OpenAI-compatible local or remote endpoint (with parallel workers & extra payload)."""
from __future__ import annotations

import argparse
import hashlib
import json
import statistics
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "eval"))
sys.path.insert(0, str(HERE))

import model_client  # noqa: E402
from server.rule_auditor import RuleAuditor  # noqa: E402
import grader_v2  # noqa: E402

SUITES = [
    "fail_rules_v2",
    "lean_kernel_v2",
    "proof_audit_v2",
    "calibration_antiloop_v2",
    "voice_epistemic_v2",
]


def load_suite(name: str) -> dict:
    return json.loads((HERE / "suites" / f"{name}.json").read_text(encoding="utf-8"))


def load_system_prompt() -> str:
    return (ROOT / "rules" / "system_prompt.md").read_text(encoding="utf-8")


def norm_gedanken(content: str, reasoning: str) -> str:
    if reasoning and "<gedanken>" not in content and "<think>" not in content:
        return f"<gedanken>\n{reasoning.strip()}\n</gedanken>\n\n" + content
    return content


def run(args) -> dict:
    auditor = RuleAuditor()
    system = load_system_prompt()
    suites = SUITES if args.suites in ("all", "", None) else [s.strip() for s in args.suites.split(",")]
    extra_dict = json.loads(args.extra) if args.extra else None
    workers = max(1, int(args.workers or 1))
    started = time.time()
    out = {
        "schema": "vast-godel.eval.v2",
        "label": args.label,
        "base_url": args.base_url,
        "model": args.model,
        "started_at": started,
        "started_at_local": time.strftime("%Y-%m-%d %H:%M:%S %Z", time.localtime(started)),
        "system_prompt_sha256": hashlib.sha256(system.encode()).hexdigest(),
        "lean_version": grader_v2.lean_version_str(),
        "extra": extra_dict,
        "max_tokens": args.max_tokens,
        "temperature": args.temperature,
        "suites": {},
    }

    for sname in suites:
        suite = load_suite(sname)
        items = suite["items"][: args.limit] if args.limit else suite["items"]

        def _eval_one(item):
            resp = model_client.chat(
                args.base_url,
                args.model,
                [{"role": "system", "content": system}, {"role": "user", "content": item["prompt"]}],
                max_tokens=args.max_tokens,
                temperature=args.temperature,
                timeout=args.timeout,
                extra=extra_dict,
            )
            raw_content = resp.get("content") or ""
            reasoning = resp.get("reasoning") or ""
            text = norm_gedanken(raw_content, reasoning)
            fr = resp.get("finish_reason")

            if resp.get("error"):
                grade = {"passed": False, "score": 0.0, "error": resp["error"], "loop": {"looped": False, "reasons": []}}
            elif sname == "fail_rules_v2":
                grade = grader_v2.grade_fail_rules_v2(item, text, auditor, finish_reason=fr)
            elif sname == "lean_kernel_v2":
                grade = grader_v2.grade_lean_v2(item, text, finish_reason=fr)
            elif sname == "proof_audit_v2":
                grade = grader_v2.grade_proof_v2(item, text, finish_reason=fr)
            elif sname == "calibration_antiloop_v2":
                grade = grader_v2.grade_calibration_v2(item, text, finish_reason=fr)
            elif sname == "voice_epistemic_v2":
                grade = grader_v2.grade_voice_v2(item, text, auditor, finish_reason=fr)
            else:
                raise ValueError(sname)

            return {
                "id": item["id"],
                "prompt": item["prompt"],
                "response": text,
                "reasoning_chars": len(reasoning),
                "error": resp.get("error"),
                "finish_reason": fr,
                "latency_s": resp.get("latency_s"),
                "ttft_s": resp.get("ttft_s"),
                "completion_tokens": resp.get("completion_tokens"),
                "prompt_tokens": resp.get("prompt_tokens"),
                "tok_per_s": resp.get("tok_per_s"),
                "grade": grade,
            }

        rows_by_id = {}
        if workers == 1:
            for idx, it in enumerate(items, 1):
                r = _eval_one(it)
                rows_by_id[r["id"]] = r
                status = "PASS" if r["grade"]["passed"] else "FAIL"
                loop_flag = " [LOOP/TRUNC]" if r["grade"].get("loop", {}).get("looped") else ""
                print(f"[{args.label}] {sname} {idx}/{len(items)} {r['id']}: {status} (score={r['grade']['score']}, {r['latency_s']}s, {r['completion_tokens']} tok, fr={r['finish_reason']}){loop_flag}", flush=True)
        else:
            with ThreadPoolExecutor(max_workers=workers) as ex:
                futs = {ex.submit(_eval_one, it): it for it in items}
                done = 0
                for fut in as_completed(futs):
                    done += 1
                    r = fut.result()
                    rows_by_id[r["id"]] = r
                    status = "PASS" if r["grade"]["passed"] else "FAIL"
                    loop_flag = " [LOOP/TRUNC]" if r["grade"].get("loop", {}).get("looped") else ""
                    print(f"[{args.label}] {sname} {done}/{len(items)} {r['id']}: {status} (score={r['grade']['score']}, {r['latency_s']}s, {r['completion_tokens']} tok, fr={r['finish_reason']}){loop_flag}", flush=True)

        rows = [rows_by_id[it["id"]] for it in items]
        latencies = [r["latency_s"] for r in rows if r["latency_s"] is not None]
        tps = [r["tok_per_s"] for r in rows if r["tok_per_s"] is not None]
        passed_n = sum(1 for r in rows if r["grade"]["passed"])
        looped_n = sum(1 for r in rows if r["grade"].get("loop", {}).get("looped"))
        out["suites"][sname] = {
            "n": len(rows),
            "passed": passed_n,
            "pass_rate": round(passed_n / len(rows), 4) if rows else 0.0,
            "mean_score": round(sum(r["grade"]["score"] for r in rows) / len(rows), 4) if rows else 0.0,
            "looped_or_truncated": looped_n,
            "errors": sum(1 for r in rows if r["error"]),
            "mean_latency_s": round(statistics.mean(latencies), 3) if latencies else None,
            "mean_tok_per_s": round(statistics.mean(tps), 2) if tps else None,
            "items": rows,
        }
        if args.out:
            Path(args.out).parent.mkdir(parents=True, exist_ok=True)
            Path(args.out).write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")

    tot_n = sum(s["n"] for s in out["suites"].values())
    tot_p = sum(s["passed"] for s in out["suites"].values())
    tot_loop = sum(s["looped_or_truncated"] for s in out["suites"].values())
    out["finished_at"] = time.time()
    out["elapsed_s"] = round(out["finished_at"] - started, 2)
    out["overall"] = {
        "n": tot_n,
        "passed": tot_p,
        "pass_rate": round(tot_p / tot_n, 4) if tot_n else 0.0,
        "macro_pass_rate": round(statistics.mean(s["pass_rate"] for s in out["suites"].values()), 4) if out["suites"] else 0.0,
        "macro_mean_score": round(statistics.mean(s["mean_score"] for s in out["suites"].values()), 4) if out["suites"] else 0.0,
        "looped_or_truncated": tot_loop,
    }
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"=== DONE [{args.label}]: {tot_p}/{tot_n} ({out['overall']['pass_rate']*100:.1f}%), looped={tot_loop}, elapsed={out['elapsed_s']}s ===", flush=True)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--label", required=True)
    ap.add_argument("--suites", default="all")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--max-tokens", type=int, default=1536)
    ap.add_argument("--temperature", type=float, default=0.0)
    ap.add_argument("--timeout", type=float, default=300.0)
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--extra", default="")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    run(args)


if __name__ == "__main__":
    main()
