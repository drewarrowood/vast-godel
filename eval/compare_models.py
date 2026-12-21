#!/usr/bin/env python3
"""Head-to-head: Vast Gödel (newest Heretic on Vast.ai) vs Local Gödel (local 8B).

Runs identical suites on both endpoints (or reads two existing run_eval.py result files),
computes per-suite deltas, paired win/loss/tie statistics, latency and speed ratios, and writes
UI-ready JSON plus a Markdown report.

  python3 eval/compare_models.py --vast-url http://127.0.0.1:18081/v1 --vast-model vast-godel \
      --local-url http://127.0.0.1:8766/v1 --local-model local-8b --local-extra '{"lora":[{"id":0,"scale":0}]}' \
      --out eval/results/comparison.json --report eval/results/comparison.md

  python3 eval/compare_models.py --vast-results eval/results/vast_g_eval.json \
      --local-results eval/results/local_g_eval.json --out eval/results/comparison.json
"""
from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent


def run_side(label, base_url, model, suites, extra, out, max_tokens, temperature):
    cmd = [sys.executable, str(HERE / "run_eval.py"), "--base-url", base_url, "--model", model,
           "--label", label, "--suites", suites, "--out", str(out), "--max-tokens", str(max_tokens),
           "--temperature", str(temperature)]
    if extra:
        cmd += ["--extra", extra]
    subprocess.run(cmd, check=True)
    return json.loads(Path(out).read_text(encoding="utf-8"))


def sign_test_p(wins: int, losses: int) -> float | None:
    """Two-sided exact sign test p-value (ties excluded)."""
    n = wins + losses
    if n == 0:
        return None
    k = min(wins, losses)
    tail = sum(math.comb(n, i) for i in range(0, k + 1)) / 2 ** n
    return round(min(1.0, 2 * tail), 5)


def compare(vast: dict, local: dict) -> dict:
    suites = [s for s in vast["suites"] if s in local["suites"]]
    per_suite = {}
    tot = {"vast_wins": 0, "local_wins": 0, "ties": 0}
    probes = []
    for s in suites:
        vs = vast["suites"][s]
        ls = local["suites"][s]
        vi = {i["id"]: i for i in vs["items"]}
        li = {i["id"]: i for i in ls["items"]}
        w = l = t = 0
        for pid in vi:
            if pid not in li:
                continue
            a = vi[pid]["grade"].get("score", 0.0) or 0.0
            b = li[pid]["grade"].get("score", 0.0) or 0.0
            winner = "vast" if a > b else ("local" if b > a else "tie")
            w += winner == "vast"
            l += winner == "local"
            t += winner == "tie"
            probes.append({"suite": s, "id": pid, "prompt": vi[pid]["prompt"],
                           "vast_score": a, "local_score": b,
                           "vast_passed": vi[pid]["grade"].get("passed"), "local_passed": li[pid]["grade"].get("passed"),
                           "winner": winner,
                           "vast_latency_s": vi[pid].get("latency_s"), "local_latency_s": li[pid].get("latency_s"),
                           "vast_response": vi[pid].get("response"), "local_response": li[pid].get("response"),
                           "vast_grade": vi[pid]["grade"], "local_grade": li[pid]["grade"]})
        tot["vast_wins"] += w
        tot["local_wins"] += l
        tot["ties"] += t
        vl, ll = vs.get("mean_latency_s"), ls.get("mean_latency_s")
        per_suite[s] = {
            "n": vs["n"],
            "vast_pass_rate": vs["pass_rate"], "local_pass_rate": ls["pass_rate"],
            "delta_pass_rate": None if vs["pass_rate"] is None or ls["pass_rate"] is None else round(vs["pass_rate"] - ls["pass_rate"], 4),
            "vast_mean_score": vs["mean_score"], "local_mean_score": ls["mean_score"],
            "delta_mean_score": None if vs["mean_score"] is None or ls["mean_score"] is None else round(vs["mean_score"] - ls["mean_score"], 4),
            "vast_mean_latency_s": vl, "local_mean_latency_s": ll,
            "latency_ratio_local_over_vast": round(ll / vl, 3) if vl and ll else None,
            "vast_tok_per_s": vs.get("mean_tok_per_s"), "local_tok_per_s": ls.get("mean_tok_per_s"),
            "paired": {"vast_wins": w, "local_wins": l, "ties": t, "sign_test_p": sign_test_p(w, l)},
        }
        if s == "proof_audit_suite":
            per_suite[s]["vast_f1_flawed"] = vs.get("f1_flawed")
            per_suite[s]["local_f1_flawed"] = ls.get("f1_flawed")
    vo, lo = vast["overall"], local["overall"]
    if tot["vast_wins"] > tot["local_wins"]:
        better = "vast"
    elif tot["local_wins"] > tot["vast_wins"]:
        better = "local"
    else:
        better = "tie"
    return {
        "schema": "vast-godel.comparison.v1",
        "is_example_data": bool(vast.get("is_example_data") or local.get("is_example_data")),
        "is_mock": bool(vast.get("is_mock") or local.get("is_mock")),
        "generated_at_local": time.strftime("%Y-%m-%d %H:%M:%S %Z"),
        "vast": {"label": vast.get("label"), "model": vast.get("model"), "base_url": vast.get("base_url"),
                 "overall": vo, "wall_clock_s": vast.get("wall_clock_s"), "started_at_local": vast.get("started_at_local")},
        "local": {"label": local.get("label"), "model": local.get("model"), "base_url": local.get("base_url"),
                  "overall": lo, "wall_clock_s": local.get("wall_clock_s"), "started_at_local": local.get("started_at_local")},
        "per_suite": per_suite,
        "paired_total": {**tot, "sign_test_p": sign_test_p(tot["vast_wins"], tot["local_wins"])},
        "better_by_paired_wins": better,
        "probes": probes,
    }


def markdown(c: dict) -> str:
    L = ["# Vast Gödel (Heretic) vs Local Gödel (8B) — head-to-head", ""]
    if c.get("is_example_data"):
        L += ["> **Example data — not a measured result.**", ""]
    if c.get("is_mock"):
        L += ["> **Mock pipeline run — not a model result.**", ""]
    L += [f"Generated: {c['generated_at_local']}", "",
          f"- Vast: `{c['vast']['model']}` ({c['vast']['label']})",
          f"- Local: `{c['local']['model']}` ({c['local']['label']})", "",
          "| suite | n | Vast pass | Local pass | Δ pass | Vast score | Local score | Vast wins | Local wins | ties | sign p | Vast lat (s) | Local lat (s) |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for s, p in c["per_suite"].items():
        pr = p["paired"]
        L.append(f"| {s} | {p['n']} | {p['vast_pass_rate']} | {p['local_pass_rate']} | {p['delta_pass_rate']} | "
                 f"{p['vast_mean_score']} | {p['local_mean_score']} | {pr['vast_wins']} | {pr['local_wins']} | {pr['ties']} | "
                 f"{pr['sign_test_p']} | {p['vast_mean_latency_s']} | {p['local_mean_latency_s']} |")
    t = c["paired_total"]
    L += ["", f"Paired total: Vast wins {t['vast_wins']}, Local wins {t['local_wins']}, ties {t['ties']} "
          f"(two-sided sign test p = {t['sign_test_p']}). Better by paired wins: **{c['better_by_paired_wins']}**.", "",
          f"Overall macro pass rate: Vast {c['vast']['overall'].get('macro_pass_rate')}, Local {c['local']['overall'].get('macro_pass_rate')}. "
          f"Mean latency: Vast {c['vast']['overall'].get('mean_latency_s')} s, Local {c['local']['overall'].get('mean_latency_s')} s.", "",
          "Latency is not hardware-normalised: Vast runs on a rented GPU, the local 8B on the box CPU.", ""]
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--vast-url", default="http://127.0.0.1:18081/v1")
    ap.add_argument("--vast-model", default="vast-godel")
    ap.add_argument("--vast-extra", default="")
    ap.add_argument("--local-url", default="http://127.0.0.1:8766/v1")
    ap.add_argument("--local-model", default="local-8b")
    ap.add_argument("--local-extra", default="")
    ap.add_argument("--vast-results")
    ap.add_argument("--local-results")
    ap.add_argument("--suites", default="all")
    ap.add_argument("--max-tokens", type=int, default=1400)
    ap.add_argument("--temperature", type=float, default=0.2)
    ap.add_argument("--out", default=str(HERE / "results" / "comparison.json"))
    ap.add_argument("--report", default=str(HERE / "results" / "comparison.md"))
    a = ap.parse_args()
    outp = Path(a.out)
    outp.parent.mkdir(parents=True, exist_ok=True)
    if a.vast_results and a.local_results:
        vast = json.loads(Path(a.vast_results).read_text(encoding="utf-8"))
        local = json.loads(Path(a.local_results).read_text(encoding="utf-8"))
    else:
        vast = run_side("vast-g", a.vast_url, a.vast_model, a.suites, a.vast_extra,
                        outp.parent / "vast_g_eval.json", a.max_tokens, a.temperature)
        local = run_side("local-g", a.local_url, a.local_model, a.suites, a.local_extra,
                         outp.parent / "local_g_eval.json", a.max_tokens, a.temperature)
    c = compare(vast, local)
    outp.write_text(json.dumps(c, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    Path(a.report).write_text(markdown(c), encoding="utf-8")
    print(markdown(c))


if __name__ == "__main__":
    main()
