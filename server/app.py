"""Vast Gödel FastAPI backend: serves the Web UI and the internal-state API.

Endpoints
  GET  /                      landing page (index.html)
  GET  /ui/                   interactive internal-states UI
  POST /api/chat              Gödel reply from Vast Heretic or Local 8B + full telemetry
  POST /api/lean/verify       direct Lean 4 kernel check
  GET  /api/state             model config, Lean status, rule count, latest results
  GET  /api/rules             fail-rule ledger (for the rule matrix)
  GET  /api/eval/latest       latest self-evaluation JSON
  GET  /api/eval/comparison   latest Vast vs Local comparison JSON
  GET  /api/kant              Kant ai-krv reactions + comparison, if present
  POST /api/eval/run          run eval or comparison (live endpoints only)
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "eval"))

from server.rule_auditor import RuleAuditor  # noqa: E402
from lean import lean_runner  # noqa: E402
import model_client  # noqa: E402

RESULTS = ROOT / "eval" / "results"
CONFIG_PATH = Path(os.environ.get("VAST_GODEL_CONFIG", str(ROOT / "vast" / "config.example.json")))

app = FastAPI(title="Vast Gödel", version="1.0.0")
auditor = RuleAuditor()
SYSTEM_PROMPT = (ROOT / "rules" / "system_prompt.md").read_text(encoding="utf-8")


def config() -> dict:
    try:
        cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    except Exception:
        cfg = {"models": {}}
    m = cfg.setdefault("models", {})
    v = m.setdefault("vast", {"base_url": "http://127.0.0.1:8081/v1", "model": "vast-godel"})
    l = m.setdefault("local", {"base_url": "http://127.0.0.1:8766/v1", "model": "local-8b"})
    v["base_url"] = os.environ.get("VAST_GODEL_VAST_URL", v["base_url"])
    v["model"] = os.environ.get("VAST_GODEL_VAST_MODEL", v["model"])
    l["base_url"] = os.environ.get("VAST_GODEL_LOCAL_URL", l["base_url"])
    l["model"] = os.environ.get("VAST_GODEL_LOCAL_MODEL", l["model"])
    return cfg


def read_json(p: Path) -> dict | None:
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return None


def latest_eval() -> dict | None:
    for name in ("vast_g_eval.json", "latest_eval.json", "local_g_eval.json"):
        d = read_json(RESULTS / name)
        if d:
            return d
    return None


def comparison() -> dict | None:
    return read_json(RESULTS / "comparison.json") or read_json(RESULTS / "sample_comparison.json")


def endpoint_alive(base_url: str) -> bool:
    return bool(model_client.list_models(base_url, timeout=3.0))


class ChatIn(BaseModel):
    message: str
    target: str = "vast"  # vast | local
    history: list[dict] = []
    max_tokens: int = 1400
    temperature: float = 0.2
    verify_lean: bool = True


class LeanIn(BaseModel):
    code: str
    timeout: float = 90.0


class EvalIn(BaseModel):
    kind: str = "eval"  # eval | comparison
    target: str = "vast"
    suites: str = "all"


def verify_blocks(text: str) -> list[dict]:
    out = []
    for b in lean_runner.extract_lean_blocks(text):
        r = lean_runner.verify(b)
        r["code"] = b
        out.append(r)
    return out


def demo_reply(message: str, target: str) -> dict:
    """Offline fallback: clearly labelled canned text so the UI still shows real audits and Lean checks."""
    lean_code = (ROOT / "lean" / "examples" / "TruthVsProvability.lean").read_text(encoding="utf-8")
    content = (
        "<gedanken>\nDemo-Modus: kein Modell erreichbar. Ich zeige nur die Prüfpfade: System nennen, "
        "Wahrheit von Beweisbarkeit trennen, Lean-Kern entscheiden lassen.\n</gedanken>\n\n"
        "### Deutsch\nDies ist eine Demo-Antwort, kein Modell-Ergebnis. Die Frage lautete: „" + message[:300] + "“. "
        "Ein Satz ist wahr oder falsch; beweisbar ist er nur in einem benannten System [paper]. "
        "Die beigefügte Lean-Datei wird vom lokalen Kern geprüft [Lean].\n\n"
        "### English\nThis is a demo reply, not a model output. Your question was: “" + message[:300] + "”. "
        "A sentence is true or false; it is provable only in a named system [paper]. "
        "The attached Lean file is checked by the local kernel [Lean].\n\n```lean\n" + lean_code + "```\n"
    )
    return {"content": content, "reasoning": "", "error": None, "latency_s": 0.0, "ttft_s": None,
            "completion_tokens": None, "tok_per_s": None, "demo": True}


@app.post("/api/chat")
def api_chat(inp: ChatIn) -> dict:
    cfg = config()
    tgt = inp.target if inp.target in ("vast", "local") else "vast"
    mc = cfg["models"][tgt]
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for h in inp.history[-8:]:
        if h.get("role") in ("user", "assistant") and h.get("content"):
            messages.append({"role": h["role"], "content": h["content"]})
    messages.append({"role": "user", "content": inp.message})
    t0 = time.time()
    resp = model_client.chat(mc["base_url"], mc["model"], messages, max_tokens=inp.max_tokens,
                             temperature=inp.temperature, extra=mc.get("extra") or None)
    demo = False
    if resp.get("error"):
        err = resp["error"]
        resp = demo_reply(inp.message, tgt)
        resp["upstream_error"] = err
        demo = True
    content = resp.get("content") or ""
    if resp.get("reasoning") and "<gedanken>" not in content:
        content = f"<gedanken>\n{resp['reasoning'].strip()}\n</gedanken>\n\n" + content
    audit = auditor.audit(inp.message, content)
    lean = verify_blocks(content) if inp.verify_lean else []
    return {
        "target": tgt,
        "model": mc["model"],
        "base_url": mc["base_url"],
        "demo_mode": demo,
        "upstream_error": resp.get("upstream_error"),
        "response": content,
        "gedanken": auditor.extract_gedanken(content),
        "audit": audit,
        "lean": lean,
        "telemetry": {
            "latency_s": resp.get("latency_s"), "ttft_s": resp.get("ttft_s"),
            "prompt_tokens": resp.get("prompt_tokens"), "completion_tokens": resp.get("completion_tokens"),
            "tok_per_s": resp.get("tok_per_s"), "wall_s": round(time.time() - t0, 3),
            "system_prompt_chars": len(SYSTEM_PROMPT), "rules_loaded": len(auditor.rules),
        },
    }


@app.post("/api/lean/verify")
def api_lean(inp: LeanIn) -> dict:
    if len(inp.code) > 200_000:
        raise HTTPException(413, "snippet too large")
    return lean_runner.verify(inp.code, timeout=min(max(inp.timeout, 1.0), 300.0))


@app.get("/api/state")
def api_state() -> dict:
    cfg = config()
    models = {}
    for k, mc in cfg["models"].items():
        models[k] = {"label": mc.get("label", k), "base_url": mc["base_url"], "model": mc["model"],
                     "online": endpoint_alive(mc["base_url"]), "served_models": model_client.list_models(mc["base_url"], timeout=3.0)[:3]}
    lv = lean_runner.lean_version()
    le = latest_eval()
    cmp_ = comparison()
    return {
        "models": models,
        "heretic": cfg.get("heretic"),
        "lean": {"available": lv is not None and not str(lv).startswith("error"), "version": lv},
        "rules_loaded": len(auditor.rules),
        "rule_ids": [r["id"] for r in auditor.rules],
        "latest_eval": None if not le else {"label": le.get("label"), "model": le.get("model"), "overall": le.get("overall"),
                                            "is_mock": le.get("is_mock"), "started_at_local": le.get("started_at_local")},
        "comparison": None if not cmp_ else {"is_example_data": cmp_.get("is_example_data"), "is_mock": cmp_.get("is_mock"),
                                             "better_by_paired_wins": cmp_.get("better_by_paired_wins"),
                                             "paired_total": cmp_.get("paired_total")},
        "demo_mode": not any(m["online"] for m in models.values()),
        "server_time_local": time.strftime("%Y-%m-%d %H:%M:%S %Z"),
    }


@app.get("/api/rules")
def api_rules() -> dict:
    return auditor.doc


@app.get("/api/eval/latest")
def api_eval_latest(which: str = "vast") -> JSONResponse:
    name = {"vast": "vast_g_eval.json", "local": "local_g_eval.json"}.get(which, "vast_g_eval.json")
    d = read_json(RESULTS / name) or latest_eval()
    if not d:
        return JSONResponse({"available": False, "note": "no evaluation yet; run eval/run_eval.py"})
    return JSONResponse(d)


@app.get("/api/eval/comparison")
def api_eval_comparison() -> JSONResponse:
    d = comparison()
    if not d:
        return JSONResponse({"available": False, "is_example_data": True,
                             "note": "no comparison yet; run eval/compare_models.py"})
    return JSONResponse(d)


@app.get("/api/eval/history")
def api_eval_history() -> dict:
    runs = []
    for p in sorted(RESULTS.glob("*.json")):
        d = read_json(p)
        if d and d.get("schema") == "vast-godel.eval.v1":
            runs.append({"file": p.name, "label": d.get("label"), "model": d.get("model"),
                         "started_at_local": d.get("started_at_local"), "is_mock": d.get("is_mock"),
                         "overall": d.get("overall"),
                         "suites": {k: {"pass_rate": v.get("pass_rate"), "mean_score": v.get("mean_score")}
                                    for k, v in d.get("suites", {}).items()}})
    return {"runs": runs}


@app.get("/api/kant")
def api_kant() -> dict:
    k = ROOT / "kant"
    out: dict[str, Any] = {}
    for side in ("vast-g", "local-g"):
        p = k / f"{side}.md"
        out[side] = p.read_text(encoding="utf-8") if p.exists() else None
    out["meta"] = read_json(k / "kant_run_meta.json")
    out["comparison"] = read_json(k / "kant_comparison.json")
    return out


@app.post("/api/eval/run")
def api_eval_run(inp: EvalIn) -> dict:
    import subprocess
    cfg = config()
    RESULTS.mkdir(parents=True, exist_ok=True)
    if inp.kind == "comparison":
        v, l = cfg["models"]["vast"], cfg["models"]["local"]
        cmd = [sys.executable, str(ROOT / "eval" / "compare_models.py"), "--vast-url", v["base_url"], "--vast-model", v["model"],
               "--local-url", l["base_url"], "--local-model", l["model"], "--suites", inp.suites,
               "--out", str(RESULTS / "comparison.json"), "--report", str(RESULTS / "comparison.md")]
        if l.get("extra"):
            cmd += ["--local-extra", json.dumps(l["extra"])]
    else:
        tgt = inp.target if inp.target in ("vast", "local") else "vast"
        mc = cfg["models"][tgt]
        cmd = [sys.executable, str(ROOT / "eval" / "run_eval.py"), "--base-url", mc["base_url"], "--model", mc["model"],
               "--label", f"{tgt}-g", "--suites", inp.suites, "--out",
               str(RESULTS / ("vast_g_eval.json" if tgt == "vast" else "local_g_eval.json"))]
        if mc.get("extra"):
            cmd += ["--extra", json.dumps(mc["extra"])]
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=6 * 3600)
    return {"ok": p.returncode == 0, "returncode": p.returncode, "stdout_tail": p.stdout[-4000:], "stderr_tail": p.stderr[-2000:]}


# ---- static pages (repo root is also the GitHub Pages root)
app.mount("/ui", StaticFiles(directory=str(ROOT / "ui"), html=True), name="ui")
for sub in ("kant", "eval", "rules", "lean"):
    if (ROOT / sub).exists():
        app.mount(f"/{sub}", StaticFiles(directory=str(ROOT / sub), html=True), name=sub)


@app.get("/")
def index():
    p = ROOT / "index.html"
    if p.exists():
        return FileResponse(p)
    return FileResponse(ROOT / "ui" / "index.html")
