"""Minimal OpenAI-compatible chat client (stdlib only) with latency and token accounting.

Works with llama.cpp llama-server, vLLM, Ollama (/v1) and any OpenAI-compatible endpoint.
Streaming is used to measure time to first token (TTFT).
"""
from __future__ import annotations

import json
import time
import urllib.error
import urllib.request


def _post(url: str, body: dict, timeout: float, api_key: str | None = None, stream: bool = False):
    data = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(url, data=data, method="POST")
    req.add_header("Content-Type", "application/json")
    if api_key:
        req.add_header("Authorization", f"Bearer {api_key}")
    return urllib.request.urlopen(req, timeout=timeout)


def list_models(base_url: str, timeout: float = 10.0) -> list[str]:
    try:
        with urllib.request.urlopen(base_url.rstrip("/") + "/models", timeout=timeout) as r:
            d = json.loads(r.read().decode("utf-8"))
        return [m.get("id") for m in d.get("data", [])]
    except Exception:
        return []


def chat(base_url: str, model: str, messages: list[dict], max_tokens: int = 1024,
         temperature: float = 0.2, timeout: float = 600.0, extra: dict | None = None,
         api_key: str | None = None) -> dict:
    """Return dict with content, reasoning, usage, latency_s, ttft_s, tok_per_s, error."""
    url = base_url.rstrip("/") + "/chat/completions"
    body = {"model": model, "messages": messages, "max_tokens": max_tokens,
            "temperature": temperature, "stream": True, "stream_options": {"include_usage": True}}
    if extra:
        body.update(extra)
    t0 = time.time()
    ttft = None
    content, reasoning = [], []
    usage = {}
    timings = {}
    finish_reason = None
    try:
        with _post(url, body, timeout, api_key) as r:
            for raw in r:
                line = raw.decode("utf-8", "replace").strip()
                if not line.startswith("data:"):
                    continue
                payload = line[5:].strip()
                if payload == "[DONE]":
                    break
                try:
                    ev = json.loads(payload)
                except json.JSONDecodeError:
                    continue
                if ev.get("usage"):
                    usage = ev["usage"]
                if ev.get("timings"):
                    timings = ev["timings"]
                for ch in ev.get("choices", []) or []:
                    if ch.get("finish_reason"):
                        finish_reason = ch.get("finish_reason")
                    delta = ch.get("delta") or {}
                    piece = delta.get("content") or ""
                    rpiece = delta.get("reasoning_content") or ""
                    if (piece or rpiece) and ttft is None:
                        ttft = time.time() - t0
                    if piece:
                        content.append(piece)
                    if rpiece:
                        reasoning.append(rpiece)
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "replace")[:500]
        # some servers reject stream_options; retry without streaming
        if e.code in (400, 404, 422, 501):
            return chat_nostream(base_url, model, messages, max_tokens, temperature, timeout, extra, api_key)
        return {"content": "", "reasoning": "", "error": f"HTTP {e.code}: {detail}",
                "latency_s": round(time.time() - t0, 3), "ttft_s": None, "usage": {}}
    except Exception as e:
        return {"content": "", "reasoning": "", "error": f"{type(e).__name__}: {e}",
                "latency_s": round(time.time() - t0, 3), "ttft_s": None, "usage": {}}
    latency = time.time() - t0
    text = "".join(content)
    rtext = "".join(reasoning)
    completion_tokens = usage.get("completion_tokens")
    if completion_tokens is None and timings.get("predicted_n") is not None:
        completion_tokens = timings.get("predicted_n")
    tok_s = None
    if timings.get("predicted_per_second"):
        tok_s = round(float(timings["predicted_per_second"]), 2)
    elif completion_tokens and latency > 0:
        tok_s = round(completion_tokens / latency, 2)
    return {
        "content": text, "reasoning": rtext, "error": None,
        "latency_s": round(latency, 3),
        "ttft_s": round(ttft, 3) if ttft is not None else None,
        "prompt_tokens": usage.get("prompt_tokens") or timings.get("prompt_n"),
        "completion_tokens": completion_tokens,
        "tok_per_s": tok_s,
        "finish_reason": finish_reason,
        "usage": usage,
    }


def chat_nostream(base_url, model, messages, max_tokens=1024, temperature=0.2, timeout=600.0,
                 extra=None, api_key=None) -> dict:
    url = base_url.rstrip("/") + "/chat/completions"
    body = {"model": model, "messages": messages, "max_tokens": max_tokens, "temperature": temperature}
    if extra:
        body.update(extra)
    t0 = time.time()
    try:
        with _post(url, body, timeout, api_key) as r:
            d = json.loads(r.read().decode("utf-8"))
    except Exception as e:
        return {"content": "", "reasoning": "", "error": f"{type(e).__name__}: {e}",
                "latency_s": round(time.time() - t0, 3), "ttft_s": None, "usage": {}}
    latency = time.time() - t0
    choice0 = (d.get("choices") or [{}])[0]
    msg = choice0.get("message", {})
    finish_reason = choice0.get("finish_reason")
    usage = d.get("usage") or {}
    ct = usage.get("completion_tokens")
    return {"content": msg.get("content") or "", "reasoning": msg.get("reasoning_content") or "",
            "error": None, "latency_s": round(latency, 3), "ttft_s": None,
            "prompt_tokens": usage.get("prompt_tokens"), "completion_tokens": ct,
            "tok_per_s": round(ct / latency, 2) if ct and latency > 0 else None, "finish_reason": finish_reason, "usage": usage}
