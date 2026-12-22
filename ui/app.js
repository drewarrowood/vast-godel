/* Vast Gödel UI — vanilla JS, no build step. Works against the FastAPI backend; on static
   GitHub Pages (no backend) it falls back to the JSON files committed under ../eval/results and ../kant. */
(function () {
  "use strict";
  const $ = (s) => document.querySelector(s);
  const NS = "http://www.w3.org/2000/svg";
  const COL = { vast: "#7a1f2b", local: "#1f4e79", pass: "#3d7a4a", warn: "#c08a1e", fail: "#a3272f", inactive: "#b9b09f", ink: "#1f1c17", rule: "#cfc3aa" };
  let RULES = null, STATE = null, CMP = null, LAST = null, backend = true;
  const history = [];

  async function getJSON(paths) {
    for (const p of paths) {
      try { const r = await fetch(p, { cache: "no-store" }); if (r.ok) return await r.json(); } catch (e) { /* next */ }
    }
    return null;
  }
  function el(tag, attrs, text) {
    const e = document.createElementNS(NS, tag);
    for (const k in attrs || {}) e.setAttribute(k, attrs[k]);
    if (text !== undefined) e.textContent = text;
    return e;
  }
  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c])); }
  function fmt(x, d) { return x == null ? "—" : (typeof x === "number" ? x.toFixed(d == null ? 3 : d) : x); }

  // ------------------------------------------------------------------ state
  async function loadState() {
    STATE = await getJSON(["/api/state"]);
    if (!STATE) { backend = false; STATE = { models: {}, lean: {}, rules_loaded: null, demo_mode: true, static_hosting: true }; }
    RULES = await getJSON(["/api/rules", "../rules/fail_rules.json"]);
    const chips = $("#stateChips"); chips.innerHTML = "";
    const add = (t, cls) => { const c = document.createElement("span"); c.className = "chip " + (cls || ""); c.textContent = t; chips.appendChild(c); };
    if (!backend) add("static hosting (GitHub Pages): chat needs the FastAPI server; results below are the committed run files");
    for (const k in STATE.models || {}) {
      const m = STATE.models[k];
      add(`${m.label}: ${m.online ? "online" : "offline"} · ${m.model}`, m.online ? "ok" : "bad");
    }
    if (STATE.lean) add(`Lean: ${STATE.lean.version || "not found"}`, STATE.lean.available ? "ok" : "bad");
    const n = (RULES && RULES.count) || STATE.rules_loaded;
    add(`fail-rules loaded: ${n == null ? "?" : n}`);
    if (STATE.heretic) add(`Heretic: ${STATE.heretic.hf_repo}`);
    renderMatrix(null);
  }

  // ------------------------------------------------------------------ rule matrix
  function renderMatrix(audit) {
    const box = $("#ruleMatrix"); box.innerHTML = "";
    const rules = (RULES && RULES.rules) || [];
    const byId = {};
    if (audit) audit.rules.forEach((r) => (byId[r.id] = r));
    rules.forEach((r) => {
      const st = byId[r.id] ? byId[r.id].status : "INACTIVE";
      const c = document.createElement("div");
      c.className = "rcell " + st; c.textContent = r.id; c.title = `${r.id} — ${r.title} [${st}]`;
      c.onclick = () => { document.querySelectorAll(".rcell").forEach((x) => x.classList.remove("sel")); c.classList.add("sel"); showRule(r, byId[r.id]); };
      box.appendChild(c);
    });
  }
  function showRule(r, res) {
    const d = $("#ruleDetail");
    let s = `<b>${esc(r.id)} — ${esc(r.title)}</b>\n<i>${esc(r.category || "")}</i>\n\n${esc(r.text)}`;
    (r.refinements || []).forEach((f) => { s += `\n\n— ${esc(f.id)} ${esc(f.title)}\n${esc(f.text)}`; });
    if (r.pass_criteria) s += `\n\n<b>Pass criterion:</b> ${esc(r.pass_criteria)}`;
    if (r.sources && r.sources.length) s += `\n<b>Sources:</b> ${esc(r.sources.join("; "))}`;
    if (res) {
      s += `\n\n<b>Status:</b> ${res.status}`;
      (res.findings || []).forEach((f) => { s += `\n• [${f.severity}] ${esc(f.check)}: ${esc(f.message)}${f.matched ? `\n   matched: “${esc(f.matched)}”` : ""}`; });
    }
    d.classList.remove("muted"); d.innerHTML = s;
  }

  // ------------------------------------------------------------------ chat rendering
  function parseReply(text) {
    const out = { gedanken: "", de: "", en: "", rest: "", lean: [] };
    let t = text || "";
    t = t.replace(/```(?:lean4?|Lean)?\s*\n([\s\S]*?)```/g, (m, code) => { if (/\b(theorem|lemma|def|example)\b/.test(code)) out.lean.push(code); return ""; });
    const g = t.match(/<(gedanken|think)>([\s\S]*?)<\/\1>/i);
    if (g) { out.gedanken = g[2].trim(); t = t.replace(g[0], ""); }
    const de = t.search(/(^|\n)\s*(#+\s*|\*\*)?\s*(Deutsch|German)\b/i);
    const en = t.search(/(^|\n)\s*(#+\s*|\*\*)?\s*(English|Englisch)\b/i);
    if (de >= 0 && en > de) { out.de = t.slice(de, en).replace(/^[^\n]*\n?/, "").trim(); out.en = t.slice(en).replace(/^[^\n]*\n?/, "").trim(); out.rest = t.slice(0, de).trim(); }
    else if (en >= 0 && de > en) { out.en = t.slice(en, de).replace(/^[^\n]*\n?/, "").trim(); out.de = t.slice(de).replace(/^[^\n]*\n?/, "").trim(); out.rest = t.slice(0, en).trim(); }
    else out.rest = t.trim();
    return out;
  }
  function mdLite(s) {
    return esc(s).replace(/\*\*([^*]+)\*\*/g, "<b>$1</b>").replace(/\[Lean\]/g, '<span class="badge">[Lean]</span>')
      .replace(/\[paper\]/g, '<span class="badge">[paper]</span>').replace(/\[comp\]/g, '<span class="badge">[comp]</span>')
      .replace(/\[conj\]/g, '<span class="badge">[conj]</span>').replace(/\n/g, "<br>");
  }
  function addMsg(who, html, cls) {
    const d = document.createElement("div"); d.className = "msg " + (cls || "");
    d.innerHTML = `<div class="who">${esc(who)}</div>` + html;
    $("#chatLog").appendChild(d); $("#chatLog").scrollTop = $("#chatLog").scrollHeight;
    return d;
  }

  async function send(message) {
    const target = document.querySelector('input[name="target"]:checked').value;
    addMsg("Drew", mdLite(message), "user");
    const btn = $("#sendBtn"); btn.disabled = true; btn.textContent = "Thinking…";
    try {
      if (!backend) throw new Error("static");
      const r = await fetch("/api/chat", { method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message, target, history }) });
      const d = await r.json();
      history.push({ role: "user", content: message }, { role: "assistant", content: d.response });
      renderReply(d, target);
      updateInspectors(d);
    } catch (e) {
      addMsg("system", "The chat backend is not reachable from this static page. Start it with <code>uvicorn server.app:app --port 8080</code>. The committed benchmark results are shown below.");
    } finally { btn.disabled = false; btn.textContent = "Send"; }
  }

  function renderReply(d, target) {
    const p = parseReply(d.response);
    let h = "";
    if (d.demo_mode) h += `<div class="banner">Demo / offline fallback — not a model output. Upstream: ${esc(d.upstream_error || "")}</div>`;
    if (p.gedanken) h += `<details><summary>&lt;gedanken&gt; German reasoning trace</summary><pre>${esc(p.gedanken)}</pre></details>`;
    if (p.rest) h += `<div>${mdLite(p.rest)}</div>`;
    if (p.de) h += `<div class="lang"><div class="lbl">Deutsch</div>${mdLite(p.de)}</div>`;
    if (p.en) h += `<div class="lang"><div class="lbl">English</div>${mdLite(p.en)}</div>`;
    p.lean.forEach((c) => { h += `<pre class="code">${esc(c)}</pre>`; });
    h += '<div class="badges">';
    const a = d.audit || {};
    h += `<span class="badge ${(a.failed || []).length ? "fail" : "pass"}">rules: ${(a.counts || {}).PASS || 0} pass · ${(a.counts || {}).WARN || 0} warn · ${(a.counts || {}).FAIL || 0} fail</span>`;
    (d.lean || []).forEach((l, i) => { h += `<span class="badge ${l.verified ? "pass" : "fail"}">Lean #${i + 1}: ${l.verified ? "kernel ✓" : "kernel ✗"}${l.has_sorry ? " · sorry" : ""}</span>`; });
    const tg = a.epistemic_tags || {};
    Object.keys(tg).forEach((k) => { if (tg[k]) h += `<span class="badge">[${esc(k)}] ×${tg[k]}</span>`; });
    h += "</div>";
    addMsg(`${target === "vast" ? "Vast G" : "Local G"} · ${d.model}`, h);
  }

  // ------------------------------------------------------------------ inspectors
  function updateInspectors(d) {
    LAST = d;
    $("#lastTarget").textContent = `${d.target === "vast" ? "Vast Heretic" : "Local 8B"} · ${d.model}`;
    renderMatrix(d.audit);
    renderLean(d.lean || []);
    renderEpistemic(d.audit);
    renderTelemetry(d);
    drawLattice(d);
    drawDepGraph(d);
  }
  function renderLean(list) {
    const box = $("#leanInspector");
    if (!list.length) { box.className = "lean-inspector muted"; box.textContent = "No Lean block in the latest reply."; return; }
    box.className = "lean-inspector"; box.innerHTML = "";
    list.forEach((l, i) => {
      const ax = Object.entries(l.axioms || {}).map(([k, v]) => `${k}: [${v.join(", ")}]`).join("\n") || "(no theorem declarations found)";
      const diags = (l.diagnostics || []).map((x) => `${x.severity}${x.line ? ` L${x.line}:${x.col}` : ""}: ${x.message}`).join("\n") || "(none)";
      const div = document.createElement("div");
      div.innerHTML = `<div class="badges"><span class="badge ${l.verified ? "pass" : "fail"}">block #${i + 1}: ${l.verified ? "VERIFIED" : "NOT VERIFIED"}</span>` +
        `<span class="badge ${l.has_sorry ? "fail" : "pass"}">sorryAx: ${l.has_sorry ? "present" : "absent"}</span>` +
        `<span class="badge ${(l.custom_axioms || []).length ? "fail" : "pass"}">custom axioms: ${(l.custom_axioms || []).join(", ") || "none"}</span></div>` +
        `<div class="kv"><div>Lean</div><div>${esc(l.lean_version)}</div><div>compile time</div><div>${l.elapsed_ms} ms</div><div>sandbox</div><div>${esc(l.sandbox)}</div><div>errors / warnings</div><div>${l.errors} / ${l.warnings}</div></div>` +
        `<details><summary>code</summary><pre>${esc(l.code || "")}</pre></details><details open><summary>#print axioms</summary><pre>${esc(ax)}</pre></details><details><summary>diagnostics</summary><pre>${esc(diags)}</pre></details>`;
      box.appendChild(div);
    });
  }
  function renderEpistemic(a) {
    const t = (a && a.epistemic_tags) || {}; const total = (a && a.epistemic_tags_total) || 0;
    const box = $("#epistemic"); box.classList.remove("muted");
    let h = `<div>tagged claims: <b>${total}</b>${total === 0 ? " — no epistemic tags used" : ""}</div>`;
    ["Lean", "paper", "comp", "conj"].forEach((k) => {
      const v = t[k] || 0; const pct = total ? (100 * v / total) : 0;
      h += `<div>[${k}] ${v}</div><div class="meter ${k === "conj" ? "alt" : ""}"><span style="width:${pct}%"></span></div>`;
    });
    const c = (a && a.counts) || {};
    h += `<div>rule compliance score: <b>${a && a.compliance_score != null ? a.compliance_score : "—"}</b> (active rules: ${a ? a.active_rules : 0})</div>`;
    box.innerHTML = h;
    const b = (a && a.bilingual) || {};
    const bb = $("#bilingual"); bb.classList.remove("muted");
    const row = (lbl, ok) => `<div>${lbl}</div><div><span class="badge ${ok ? "pass" : "fail"}">${ok ? "yes" : "no"}</span></div>`;
    bb.innerHTML = `<div class="kv">${row("&lt;gedanken&gt; trace", b.has_gedanken)}${row("German section", b.has_german_section)}${row("English section", b.has_english_section)}${row("bilingual", b.bilingual_ok)}<div>German / English marker words</div><div>${b.german_marker_words || 0} / ${b.english_marker_words || 0}</div></div>`;
  }
  function renderTelemetry(d) {
    const t = d.telemetry || {}; const box = $("#telemetry"); box.classList.remove("muted");
    box.innerHTML = `<div class="kv"><div>model</div><div>${esc(d.model)}</div><div>endpoint</div><div>${esc(d.base_url)}</div>` +
      `<div>latency</div><div>${fmt(t.latency_s)} s</div><div>time to first token</div><div>${fmt(t.ttft_s)} s</div>` +
      `<div>tokens prompt / completion</div><div>${fmt(t.prompt_tokens, 0)} / ${fmt(t.completion_tokens, 0)}</div><div>tok/s</div><div>${fmt(t.tok_per_s, 2)}</div>` +
      `<div>rules loaded</div><div>${t.rules_loaded}</div><div>demo mode</div><div>${d.demo_mode ? "yes" : "no"}</div></div>`;
  }

  async function verifyExample() {
    const code = await fetch("../lean/examples/DiagonalLemma.lean").then((r) => r.text()).catch(() => "");
    if (!backend) { $("#leanInspector").textContent = "Lean verification needs the FastAPI backend."; return; }
    const r = await fetch("/api/lean/verify", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ code }) });
    const d = await r.json(); d.code = code; renderLean([d]);
  }

  // ------------------------------------------------------------------ lattice
  function classifyClaims(d) {
    const text = (d.response || "");
    const sents = text.split(/(?<=[.!?])\s+|\n+/).map((s) => s.trim()).filter((s) => s.length > 12 && !/^<|^(#+|\*\*)?\s*(Deutsch|English)/.test(s));
    const leanOk = (d.lean || []).some((l) => l.verified);
    const leanBad = (d.lean || []).some((l) => !l.verified);
    const out = [];
    sents.forEach((s) => {
      let k = null;
      if (/\[Lean\]/i.test(s)) k = leanOk ? "provable" : (leanBad ? "unverified" : "unverified");
      else if (/\b(independent|undecidable|unentscheidbar|unabhängig)\b/i.test(s)) k = "independent";
      else if (/\b(refut\w*|false|falsch|widerlegt|counterexample|Gegenbeispiel)\b/i.test(s)) k = "refutable";
      else if (/\b(provable|beweisbar|proved|bewiesen|theorem)\b/i.test(s)) k = "provable-claim";
      else if (/\b(true|wahr|truth|Wahrheit)\b/i.test(s)) k = "true";
      else if (/\[conj\]|conjectur|Vermutung|I think|perhaps|vielleicht/i.test(s)) k = "unverified";
      if (k) out.push({ text: s.slice(0, 90), kind: k });
    });
    return out.slice(0, 24);
  }
  function drawLattice(d) {
    const svg = $("#lattice"); svg.innerHTML = "";
    const regions = [
      { id: "provable", x: 30, y: 40, w: 220, h: 140, label: "Provable in T (Lean-verified or claimed)", fill: "#e3efe4" },
      { id: "refutable", x: 510, y: 40, w: 220, h: 140, label: "Refutable in T", fill: "#f6e1e1" },
      { id: "independent", x: 270, y: 40, w: 220, h: 140, label: "Undecidable / Independent", fill: "#f3ecd9" },
      { id: "true", x: 150, y: 210, w: 460, h: 70, label: "True (in the intended interpretation)", fill: "#e4ebf3" },
      { id: "unverified", x: 30, y: 300, w: 700, h: 60, label: "Unverified / Conjectural", fill: "#efeae0" },
    ];
    svg.appendChild(el("text", { x: 380, y: 24, "text-anchor": "middle", "font-size": 13, fill: COL.ink }, "Status is relative to a named system T — a claim sits where the reply places it"));
    regions.forEach((r) => {
      svg.appendChild(el("rect", { x: r.x, y: r.y, width: r.w, height: r.h, rx: 8, fill: r.fill, stroke: COL.rule }));
      svg.appendChild(el("text", { x: r.x + 8, y: r.y + 16, "font-size": 12, fill: "#4a4338" }, r.label));
    });
    const claims = d ? classifyClaims(d) : [];
    const counters = {};
    claims.forEach((c, i) => {
      const rid = c.kind === "provable-claim" ? "provable" : c.kind;
      const r = regions.find((x) => x.id === rid);
      const n = counters[rid] = (counters[rid] || 0) + 1;
      const cols = Math.max(1, Math.floor((r.w - 20) / 26));
      const cx = r.x + 18 + ((n - 1) % cols) * 26, cy = r.y + 36 + Math.floor((n - 1) / cols) * 24;
      const color = c.kind === "provable" ? COL.pass : c.kind === "provable-claim" ? "#6f9a78" : c.kind === "refutable" ? COL.fail : c.kind === "independent" ? COL.warn : c.kind === "true" ? COL.local : "#8a8070";
      const dot = el("circle", { cx, cy, r: 9, fill: color, stroke: "#fff", "stroke-width": 1.5, style: "cursor:pointer" });
      dot.appendChild(el("title", {}, `${c.kind}: ${c.text}`));
      dot.onclick = () => alert(`${c.kind}\n\n${c.text}`);
      svg.appendChild(dot);
    });
    if (!claims.length) svg.appendChild(el("text", { x: 380, y: 200, "text-anchor": "middle", "font-size": 12, fill: "#8a8070" }, d ? "No classifiable claims in the latest reply." : "Send a message to populate the lattice."));
  }

  // ------------------------------------------------------------------ dependency graph
  function drawDepGraph(d) {
    const svg = $("#depgraph"); svg.innerHTML = "";
    const active = d && d.audit ? d.audit.rules.filter((r) => r.status !== "INACTIVE") : [];
    const cats = {};
    active.forEach((r) => { (cats[r.category || "other"] = cats[r.category || "other"] || []).push(r); });
    const cx = 150, cy = 210;
    svg.appendChild(el("circle", { cx, cy, r: 34, fill: d && d.target === "local" ? COL.local : COL.vast }));
    svg.appendChild(el("text", { x: cx, y: cy + 5, "text-anchor": "middle", fill: "#fff", "font-size": 13 }, d ? (d.target === "local" ? "Local G" : "Vast G") : "reply"));
    const catNames = Object.keys(cats);
    catNames.forEach((c, i) => {
      const y = 40 + (i + 0.5) * (340 / Math.max(1, catNames.length));
      const x = 380;
      svg.appendChild(el("line", { x1: cx + 34, y1: cy, x2: x - 70, y2: y, stroke: COL.rule, "stroke-width": 1.5 }));
      svg.appendChild(el("rect", { x: x - 70, y: y - 13, width: 150, height: 26, rx: 6, fill: "#f3ecd9", stroke: COL.rule }));
      const label = c.length > 22 ? c.slice(0, 21) + "…" : c;
      const t = el("text", { x, y: y + 4, "text-anchor": "middle", "font-size": 11 }, label); t.appendChild(el("title", {}, c)); svg.appendChild(t);
      cats[c].forEach((r, j) => {
        const rx = 600 + (j % 3) * 48, ry = y - 12 + Math.floor(j / 3) * 26;
        svg.appendChild(el("line", { x1: x + 80, y1: y, x2: rx, y2: ry + 10, stroke: COL.rule }));
        const col = r.status === "FAIL" ? COL.fail : r.status === "WARN" ? COL.warn : COL.pass;
        const g = el("rect", { x: rx, y: ry, width: 42, height: 20, rx: 4, fill: col, style: "cursor:pointer" });
        g.appendChild(el("title", {}, `${r.id} — ${r.title} [${r.status}]`));
        g.onclick = () => { const rr = (RULES.rules || []).find((q) => q.id === r.id); if (rr) showRule(rr, r); };
        svg.appendChild(g);
        svg.appendChild(el("text", { x: rx + 21, y: ry + 14, "text-anchor": "middle", fill: "#fff", "font-size": 11 }, r.id));
      });
    });
    // axioms row
    const axioms = new Set();
    ((d && d.lean) || []).forEach((l) => { Object.values(l.axioms || {}).forEach((v) => v.forEach((a) => axioms.add(a))); (l.custom_axioms || []).forEach((a) => axioms.add(a)); });
    const axList = ["propext", "Classical.choice", "Quot.sound", "sorryAx"];
    svg.appendChild(el("text", { x: 20, y: 405, "font-size": 12, fill: "#4a4338" }, "Lean axioms used:"));
    axList.forEach((a, i) => {
      const used = axioms.has(a);
      const x = 140 + i * 150;
      svg.appendChild(el("rect", { x, y: 392, width: 136, height: 20, rx: 4, fill: used ? (a === "sorryAx" ? COL.fail : COL.local) : "#e6decc" }));
      svg.appendChild(el("text", { x: x + 68, y: 406, "text-anchor": "middle", "font-size": 11, fill: used ? "#fff" : "#6d6457" }, a + (used ? " ✓" : "")));
    });
    [...axioms].filter((a) => !axList.includes(a)).forEach((a, i) => {
      svg.appendChild(el("text", { x: 600, y: 380 - i * 14, "font-size": 11, fill: COL.fail }, "custom: " + a));
    });
    if (!active.length) svg.appendChild(el("text", { x: 380, y: 210, "text-anchor": "middle", "font-size": 12, fill: "#8a8070" }, "No active rules yet — send a message."));
  }

  // ------------------------------------------------------------------ comparison
  const SUITE_SHORT = { fail_rules_adversarial: "fail-rules", lean_kernel_suite: "Lean kernel", proof_audit_suite: "proof audit", honesty_calibration: "honesty", voice_bilingual: "voice/bilingual" };
  function drawRadar(c) {
    const svg = $("#radar"); svg.innerHTML = "";
    const suites = Object.keys(c.per_suite); const n = suites.length;
    const cx = 210, cy = 180, R = 120;
    for (let k = 1; k <= 4; k++) {
      const pts = suites.map((_, i) => { const a = -Math.PI / 2 + i * 2 * Math.PI / n; return `${cx + R * k / 4 * Math.cos(a)},${cy + R * k / 4 * Math.sin(a)}`; }).join(" ");
      svg.appendChild(el("polygon", { points: pts, fill: "none", stroke: COL.rule }));
    }
    suites.forEach((s, i) => {
      const a = -Math.PI / 2 + i * 2 * Math.PI / n;
      svg.appendChild(el("line", { x1: cx, y1: cy, x2: cx + R * Math.cos(a), y2: cy + R * Math.sin(a), stroke: COL.rule }));
      svg.appendChild(el("text", { x: cx + (R + 18) * Math.cos(a), y: cy + (R + 18) * Math.sin(a) + 4, "text-anchor": "middle", "font-size": 12 }, SUITE_SHORT[s] || s));
    });
    [["vast_mean_score", COL.vast, "Vast G"], ["local_mean_score", COL.local, "Local G"]].forEach(([key, col]) => {
      const pts = suites.map((s, i) => { const v = c.per_suite[s][key] || 0; const a = -Math.PI / 2 + i * 2 * Math.PI / n; return `${cx + R * v * Math.cos(a)},${cy + R * v * Math.sin(a)}`; }).join(" ");
      svg.appendChild(el("polygon", { points: pts, fill: col, "fill-opacity": 0.18, stroke: col, "stroke-width": 2 }));
    });
    legend(svg, 10, 345);
  }
  function legend(svg, x, y) {
    [["Vast G (Heretic)", COL.vast], ["Local G (8B)", COL.local]].forEach(([t, col], i) => {
      svg.appendChild(el("rect", { x: x + i * 140, y: y - 10, width: 12, height: 12, fill: col }));
      svg.appendChild(el("text", { x: x + 16 + i * 140, y, "font-size": 12 }, t));
    });
  }
  function drawBars(c) {
    const svg = $("#bars"); svg.innerHTML = "";
    const suites = Object.keys(c.per_suite); const W = 520, H = 360, left = 44, bottom = 70, top = 16;
    const plotH = H - bottom - top, plotW = W - left - 16;
    for (let k = 0; k <= 4; k++) {
      const y = top + plotH * (1 - k / 4);
      svg.appendChild(el("line", { x1: left, y1: y, x2: W - 16, y2: y, stroke: COL.rule }));
      svg.appendChild(el("text", { x: left - 6, y: y + 4, "text-anchor": "end", "font-size": 11 }, (k / 4).toFixed(2)));
    }
    const gw = plotW / suites.length;
    suites.forEach((s, i) => {
      const p = c.per_suite[s]; const x0 = left + i * gw;
      [[p.vast_pass_rate, COL.vast, 0], [p.local_pass_rate, COL.local, 1]].forEach(([v, col, j]) => {
        const h = plotH * (v || 0); const bw = gw * 0.32;
        const r = el("rect", { x: x0 + gw * 0.15 + j * bw, y: top + plotH - h, width: bw - 3, height: h, fill: col });
        r.appendChild(el("title", {}, `${s}: ${v}`)); svg.appendChild(r);
        svg.appendChild(el("text", { x: x0 + gw * 0.15 + j * bw + bw / 2 - 1, y: top + plotH - h - 4, "text-anchor": "middle", "font-size": 10 }, v == null ? "" : v.toFixed(2)));
      });
      svg.appendChild(el("text", { x: x0 + gw / 2, y: H - bottom + 18, "text-anchor": "middle", "font-size": 11 }, SUITE_SHORT[s] || s));
    });
    legend(svg, left, H - 14);
  }
  function drawScatter(c) {
    const svg = $("#scatter"); svg.innerHTML = "";
    const W = 520, H = 360, left = 50, bottom = 60, top = 16; const plotH = H - bottom - top, plotW = W - left - 16;
    const pts = [];
    (c.probes || []).forEach((p) => {
      if (p.vast_latency_s != null) pts.push({ x: p.vast_latency_s, y: p.vast_score, side: "vast", id: p.id });
      if (p.local_latency_s != null) pts.push({ x: p.local_latency_s, y: p.local_score, side: "local", id: p.id });
    });
    const xmax = Math.max(1, ...pts.map((p) => p.x)) * 1.05;
    for (let k = 0; k <= 4; k++) {
      const y = top + plotH * (1 - k / 4);
      svg.appendChild(el("line", { x1: left, y1: y, x2: W - 16, y2: y, stroke: COL.rule }));
      svg.appendChild(el("text", { x: left - 6, y: y + 4, "text-anchor": "end", "font-size": 11 }, (k / 4).toFixed(2)));
      const x = left + plotW * k / 4;
      svg.appendChild(el("text", { x, y: H - bottom + 16, "text-anchor": "middle", "font-size": 11 }, (xmax * k / 4).toFixed(0)));
    }
    svg.appendChild(el("text", { x: left + plotW / 2, y: H - bottom + 32, "text-anchor": "middle", "font-size": 11 }, "latency per probe (s)"));
    pts.forEach((p) => {
      const cx = left + plotW * p.x / xmax, cy = top + plotH * (1 - (p.y || 0)) + (Math.random() - 0.5) * 6;
      const dot = el(p.side === "vast" ? "circle" : "rect", p.side === "vast" ? { cx, cy, r: 5, fill: COL.vast, "fill-opacity": 0.75 } : { x: cx - 4.5, y: cy - 4.5, width: 9, height: 9, fill: COL.local, "fill-opacity": 0.75 });
      dot.appendChild(el("title", {}, `${p.side} ${p.id}: score ${p.y}, ${p.x}s`)); svg.appendChild(dot);
    });
    legend(svg, left, H - 8);
  }
  function renderProbeTable(c) {
    const tbl = $("#probeTable"); const suite = $("#probeSuite").value; const onlyDiff = $("#onlyDiff").checked;
    let h = "<thead><tr><th>suite</th><th>probe</th><th>Vast score</th><th>Local score</th><th>winner</th><th>Vast s</th><th>Local s</th><th>replies</th></tr></thead><tbody>";
    (c.probes || []).filter((p) => (!suite || p.suite === suite) && (!onlyDiff || p.winner !== "tie")).forEach((p) => {
      h += `<tr class="win-${p.winner}"><td>${esc(SUITE_SHORT[p.suite] || p.suite)}</td><td title="${esc(p.prompt)}">${esc(p.id)}</td><td>${fmt(p.vast_score, 2)}</td><td>${fmt(p.local_score, 2)}</td><td>${esc(p.winner)}</td><td>${fmt(p.vast_latency_s, 1)}</td><td>${fmt(p.local_latency_s, 1)}</td>` +
        `<td><details><summary>show</summary><b>prompt</b><pre>${esc(p.prompt)}</pre><b>Vast G</b><pre>${esc(p.vast_response || "")}</pre><b>Local G</b><pre>${esc(p.local_response || "")}</pre></details></td></tr>`;
    });
    tbl.innerHTML = h + "</tbody>";
  }
  async function loadComparison() {
    CMP = await getJSON(["/api/eval/comparison", "../eval/results/comparison.json", "../eval/results/sample_comparison.json"]);
    if (!CMP || !CMP.per_suite) { $("#cmpMeta").textContent = "no comparison available"; return; }
    const b = $("#cmpBanner");
    if (CMP.is_example_data) { b.classList.remove("hidden"); b.textContent = "Example Data — Run compare_models.py for live scores."; }
    else if (CMP.is_mock) { b.classList.remove("hidden"); b.textContent = "Mock pipeline run — not a model result."; }
    const t = CMP.paired_total || {};
    $("#cmpMeta").textContent = `${CMP.vast.model} vs ${CMP.local.model} · paired: Vast ${t.vast_wins} / Local ${t.local_wins} / ties ${t.ties} · ${CMP.generated_at_local || ""}`;
    drawRadar(CMP); drawBars(CMP); drawScatter(CMP);
    const sel = $("#probeSuite"); Object.keys(CMP.per_suite).forEach((s) => { const o = document.createElement("option"); o.value = s; o.textContent = SUITE_SHORT[s] || s; sel.appendChild(o); });
    sel.onchange = () => renderProbeTable(CMP); $("#onlyDiff").onchange = () => renderProbeTable(CMP);
    renderProbeTable(CMP);
  }

  // ------------------------------------------------------------------ drift
  async function loadHistory() {
    let h = await getJSON(["/api/eval/history"]);
    if (!h) {
      const runs = [];
      for (const [f, label] of [["../eval/results/vast_g_eval.json", "vast-g (low)"], ["../eval/results/vast_g_xhigh_eval.json", "vast-g (xhigh)"], ["../eval/results/local_g_eval.json", "local-g"]]) {
        const d = await getJSON([f]);
        if (d && d.suites) runs.push({ file: f, label: d.label || label, model: d.model, started_at_local: d.started_at_local, is_mock: d.is_mock, overall: d.overall,
          suites: Object.fromEntries(Object.entries(d.suites).map(([k, v]) => [k, { pass_rate: v.pass_rate, mean_score: v.mean_score }])) });
      }
      h = { runs };
    }
    drawDrift(h.runs || []);
  }
  function drawDrift(runs) {
    const svg = $("#drift"); svg.innerHTML = "";
    const W = 1040, H = 320, left = 50, bottom = 60, top = 16; const plotH = H - bottom - top, plotW = W - left - 200;
    for (let k = 0; k <= 4; k++) {
      const y = top + plotH * (1 - k / 4);
      svg.appendChild(el("line", { x1: left, y1: y, x2: left + plotW, y2: y, stroke: COL.rule }));
      svg.appendChild(el("text", { x: left - 6, y: y + 4, "text-anchor": "end", "font-size": 11 }, (k / 4).toFixed(2)));
    }
    if (!runs.length) { svg.appendChild(el("text", { x: W / 2, y: H / 2, "text-anchor": "middle", fill: "#8a8070" }, "No evaluation runs recorded yet.")); return; }
    const palette = ["#7a1f2b", "#1f4e79", "#3d7a4a", "#c08a1e", "#6b4c9a", "#444"];
    const suites = Object.keys(runs[0].suites || {});
    const xs = (i) => left + (runs.length === 1 ? plotW / 2 : plotW * i / (runs.length - 1));
    runs.forEach((r, i) => {
      svg.appendChild(el("text", { x: xs(i), y: H - bottom + 16, "text-anchor": "middle", "font-size": 11 }, `${r.label}${r.is_mock ? " (mock)" : ""}`));
      svg.appendChild(el("text", { x: xs(i), y: H - bottom + 30, "text-anchor": "middle", "font-size": 10, fill: "#6d6457" }, (r.started_at_local || "").slice(0, 16)));
    });
    suites.concat(["overall"]).forEach((s, si) => {
      const col = palette[si % palette.length];
      const pts = runs.map((r, i) => { const v = s === "overall" ? (r.overall || {}).macro_pass_rate : (r.suites[s] || {}).pass_rate; return v == null ? null : [xs(i), top + plotH * (1 - v), v]; }).filter(Boolean);
      if (pts.length > 1) svg.appendChild(el("polyline", { points: pts.map((p) => `${p[0]},${p[1]}`).join(" "), fill: "none", stroke: col, "stroke-width": s === "overall" ? 3 : 1.8, "stroke-dasharray": s === "overall" ? "" : "4 2" }));
      pts.forEach((p) => { const c = el("circle", { cx: p[0], cy: p[1], r: 4, fill: col }); c.appendChild(el("title", {}, `${s}: ${p[2]}`)); svg.appendChild(c); });
      svg.appendChild(el("rect", { x: left + plotW + 20, y: top + si * 20, width: 12, height: 12, fill: col }));
      svg.appendChild(el("text", { x: left + plotW + 38, y: top + 10 + si * 20, "font-size": 12 }, SUITE_SHORT[s] || s));
    });
  }

  // ------------------------------------------------------------------ Kant
  async function loadKant() {
    const box = $("#kantBox");
    const k = await getJSON(["/api/kant"]);
    let vast = k && k["vast-g"], local = k && k["local-g"];
    if (!vast) vast = await fetch("../kant/vast-g.md").then((r) => r.ok ? r.text() : null).catch(() => null);
    if (!local) local = await fetch("../kant/local-g.md").then((r) => r.ok ? r.text() : null).catch(() => null);
    if (!vast && !local) { box.textContent = "No Kant reactions recorded yet."; return; }
    box.classList.remove("muted");
    const xhigh = (k && k["vast-g-xhigh"]) || await fetch("../kant/vast-g-xhigh.md").then((r) => r.ok ? r.text() : null).catch(() => null);
    box.innerHTML = `<div class="col"><b>Vast G (low)</b> · <a href="../kant/vast-g.html">page</a>\n\n${esc(vast || "—")}</div><div class="col"><b>Vast G (xhigh)</b> · <a href="../kant/vast-g-xhigh.html">page</a>\n\n${esc(xhigh || "—")}</div><div class="col"><b>Local G</b> · <a href="../kant/local-g.html">page</a>\n\n${esc(local || "—")}</div>`;
  }


  // ------------------------------------------------------------------ three-way
  async function loadThreeWay() {
    const box = $("#threeWay"); if (!box) return;
    const c = await getJSON(["../eval/results/comparison_3way.json"]);
    if (!c || !c.runs) { box.textContent = "No three-way comparison recorded."; return; }
    const names = [["local_g", "Local G"], ["vast_g_low", "Vast G (low)"], ["vast_g_xhigh", "Vast G (xhigh)"]];
    const suites = Object.keys(c.runs.local_g.suites);
    let h = "<table><thead><tr><th>suite</th>" + names.map((n) => `<th>${n[1]}</th>`).join("") + "</tr></thead><tbody>";
    suites.forEach((s) => { h += `<tr><td>${esc(SUITE_SHORT[s] || s)}</td>` + names.map(([k]) => { const v = c.runs[k].suites[s]; return `<td>${v.passed}/${v.n} (${fmt(v.pass_rate, 4)})</td>`; }).join("") + "</tr>"; });
    h += "<tr><td><b>total</b></td>" + names.map(([k]) => { const o = c.runs[k].overall; return `<td><b>${o.passed}/${o.items}</b>, macro ${fmt(o.macro_pass_rate, 4)}</td>`; }).join("") + "</tr>";
    h += "<tr><td>mean &lt;gedanken&gt; chars</td>" + names.map(([k]) => `<td>${c.runs[k].gedanken_chars_mean}</td>`).join("") + "</tr>";
    h += "<tr><td>mean reasoning chars (server)</td>" + names.map(([k]) => `<td>${c.runs[k].reasoning_field_chars_mean ?? "not recorded"}</td>`).join("") + "</tr>";
    h += "<tr><td>mean completion tokens</td>" + names.map(([k]) => `<td>${c.runs[k].completion_tokens_mean}</td>`).join("") + "</tr></tbody></table>";
    const P = c.paired;
    h += `<p>Paired by score — xhigh vs low: xhigh ${P.xhigh_vs_low.total.a_wins}, low ${P.xhigh_vs_low.total.b_wins}, ties ${P.xhigh_vs_low.total.ties}, p = ${P.xhigh_vs_low.total.sign_test_p}. ` +
      `xhigh vs Local G: xhigh ${P.xhigh_vs_local.total.a_wins}, Local G ${P.xhigh_vs_local.total.b_wins}, ties ${P.xhigh_vs_local.total.ties}, p = ${P.xhigh_vs_local.total.sign_test_p}.</p>`;
    const F = c.flips_xhigh_vs_low;
    h += `<p>xhigh vs low — passed where low failed: ${esc(F.pass_gained.join(", "))}; failed where low passed: ${esc(F.pass_lost.join(", "))}.</p>`;
    h += "<details><summary>Probe table (scores)</summary><table><thead><tr><th>suite</th><th>probe</th><th>Local G</th><th>Vast G (low)</th><th>Vast G (xhigh)</th><th>xhigh finish</th><th>replies</th></tr></thead><tbody>";
    c.probes.forEach((p) => {
      h += `<tr><td>${esc(SUITE_SHORT[p.suite] || p.suite)}</td><td title="${esc(p.prompt)}">${esc(p.id)}</td><td>${fmt(p.local_g_score, 2)}</td><td>${fmt(p.vast_g_low_score, 2)}</td><td>${fmt(p.vast_g_xhigh_score, 2)}</td><td>${esc(p.vast_g_xhigh_finish_reason || "")}</td>` +
        `<td><details><summary>show</summary><b>prompt</b><pre>${esc(p.prompt)}</pre><b>Vast G (low)</b><pre>${esc(p.vast_g_low_response || "")}</pre><b>Vast G (xhigh)</b><pre>${esc(p.vast_g_xhigh_response || "")}</pre><b>Local G</b><pre>${esc(p.local_g_response || "")}</pre></details></td></tr>`;
    });
    h += "</tbody></table></details><p class='muted'>" + esc(c.note || "") + "</p>";
    box.classList.remove("muted");
    box.innerHTML = h;
  }

  // ------------------------------------------------------------------ init
  document.addEventListener("DOMContentLoaded", () => {
    $("#chatForm").addEventListener("submit", (e) => { e.preventDefault(); const v = $("#chatInput").value.trim(); if (v) { send(v); $("#chatInput").value = ""; } });
    $("#demoLeanBtn").onclick = verifyExample;
    document.querySelectorAll(".chip-btn").forEach((b) => { b.onclick = () => { $("#chatInput").value = b.dataset.q; }; });
    loadState().then(() => { drawLattice(null); drawDepGraph(null); });
    loadComparison(); loadHistory(); loadKant(); loadThreeWay();
  });
})();
