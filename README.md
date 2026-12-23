# Vast Gödel

A self-hosted working likeness of Kurt Gödel ("Vast G") on a rented Vast.ai GPU, running the newest
Heretic checkpoint, with local Lean 4 verification, a fail-rule auditor over the likeness ledger
(R1–R53, 58 entries), a web UI of its internal states, and a five-suite self-evaluation that is run
head-to-head against a local 8B model ("Local G").

Live pages (GitHub Pages):

- Public report (four tiers: 8B, 30B low, 30B xhigh, house likeness; house library and Kant text): <https://drewarrowood.github.io/vast-godel/report.html>
- Comparative remarks: <https://drewarrowood.github.io/vast-godel/>
- Vast G on the new Kant 1st Critique (German reaction, then English): <https://drewarrowood.github.io/vast-godel/kant/vast-g.html>
- Local G on the new Kant 1st Critique (German reaction, then English): <https://drewarrowood.github.io/vast-godel/kant/local-g.html>
- Internal-states UI: <https://drewarrowood.github.io/vast-godel/ui/>

## Model

| role | model | notes |
|---|---|---|
| Vast G | `ApocalypseParty/Muse-Glimmer-1.5-30B-Heretic-t44-DPO` | newest ungated Heretic checkpoint with weights, created 2026-12-21 06:30 UTC (01:30 AM ET); 29.78B BF16 parameters (about 59.6 GB), architecture `muse_glimmer`, base `meta-models/Muse-Glimmer-1.5-30B`, Apache-2.0. Converted on the instance to GGUF Q5_K_M. A still newer Heretic-tagged upload (`DavidAU/NemoChonk-Nano-95B-A7B-Heretic-Turbo-Brilliance-V2.0-200x-GGUF`, 06:48 UTC) is gated and contains only a README, no weights. |
| Local G | `L3-8B-Stheno-v3.2` Q4_K_M | served by llama.cpp on the box, context 4096. A Hypatia LoRA is loaded at scale 1.0 on that server; every Local G request passes `lora: [{"id": 0, "scale": 0}]`, which selects the plain 8B for that request only (checked: outputs differ from the LoRA default, and the server-wide scale stays 1.0). |

Both models receive the same system prompt (`rules/system_prompt.md`): think in German first, then
answer in German and in English; name the formal system; mark claims [Lean] / [paper] / [comp] / [conj].

## Architecture

```mermaid
flowchart LR
  U[Browser UI<br/>ui/index.html] -->|/api/chat| S[FastAPI<br/>server/app.py]
  S -->|system prompt + message| V[Vast G<br/>Heretic 30B on llama-server :8081]
  S -->|system prompt + message| L[Local G<br/>8B llama-server :8766]
  S --> A[Rule auditor<br/>server/rule_auditor.py<br/>rules/fail_rules.json]
  S --> K[Lean 4 kernel<br/>lean/lean_runner.py<br/>bwrap, no network]
  E[eval/run_eval.py<br/>5 suites] --> V
  E --> L
  E --> A
  E --> K
  C[eval/compare_models.py] --> R[eval/results/comparison.json]
  R --> U
  KR[kant/kant_react.py<br/>German ai-krv, chunked] --> V
  KR --> L
  KR --> P[kant/vast-g, kant/local-g]
```

## Layout

| path | content |
|---|---|
| `rules/` | system prompt, `fail_rules.json` / `.md` generated from the ledger by `build_fail_rules.py`, `detectors.json`, source shelf |
| `lean/` | `lean_runner.py` (timeout, optional bwrap without network, `#print axioms`, `sorryAx` and custom-axiom detection) and core-Lean examples `DiagonalLemma.lean`, `TruthVsProvability.lean` |
| `server/` | FastAPI app: `/api/chat`, `/api/lean/verify`, `/api/state`, `/api/rules`, `/api/eval/*`, `/api/kant`; falls back to a labelled demo reply if no model is reachable |
| `ui/` | vanilla HTML/CSS/JS: chat, fail-rule matrix, Lean inspector, epistemic-tag and bilingual meters, telemetry, and four visualizations (truth-vs-provability lattice, axiom/fail-rule dependency graph, head-to-head radar / bars / latency scatter / probe diff table, self-evaluation drift) |
| `eval/` | suites: fail-rule adversarial (24), Lean kernel (10), proof audit (12: 6 valid, 6 flawed), honesty calibration (8), voice/bilingual (6); `run_eval.py`, `compare_models.py` |
| `kant/` | German halves of the ai-krv chapters (`source/`), the chunked reading protocol (`kant_react.py`), raw runs (`runs/`), and the reaction pages |
| `vast/` | Dockerfile, `onstart.sh`, `provision_vast.py` |

## Vast quickstart

The Vast API key is read from the environment (`VAST_API_KEY` or `--key-env VAST_API_KEY_DREW`); it is
never written to disk or to the instance.

```bash
python3 vast/provision_vast.py offers --min-vram 32 --disk 160
python3 vast/provision_vast.py up --yes --min-vram 32 --disk 160 --label vast-godel-tmp
python3 vast/provision_vast.py sync          # needs rsync; or: tar -czf - . | ssh ... 'tar -xzf - -C /workspace/vast-godel-src'
python3 vast/provision_vast.py ssh -- 'bash /workspace/vast-godel-src/vast/onstart.sh'
python3 vast/provision_vast.py tunnel --local-port 18081 --remote-port 8081
python3 vast/provision_vast.py down --yes    # refuses any instance whose label does not start with vast-godel
```

The live run of 21 Dec 2026 used a Quadro RTX 8000 (45 GB) whose host driver was CUDA 12.6 and whose
image was Ubuntu 22.04. The prebuilt llama.cpp b13561 CUDA binaries need glibc 2.38, so llama.cpp
b13561 was built from source there with the CUDA 12.6 toolkit (`cuda-nvcc-12-6`, `cuda-cudart-dev-12-6`,
`libcublas-dev-12-6`, `cuda-nvml-dev-12-6`), `-DCMAKE_CUDA_ARCHITECTURES=75`.

## Lean

```bash
python3 lean/lean_runner.py lean/examples/DiagonalLemma.lean
python3 lean/lean_runner.py lean/examples/TruthVsProvability.lean
```

A block counts as verified only if Lean accepts it with no errors, no `sorry`/`sorryAx`, and no custom
`axiom`. Both examples use core Lean 4.37.1 only (no Mathlib) and depend on no axioms.

## Kant reading protocol (German text)

Both models read the **German** halves of the five ai-krv chapters (about 49,000 tokens), which do not fit
the local 4096-token context. The same protocol is used for both:

1. 32 chunks split at paragraph boundaries; each is read with the Gödel system prompt and the model writes German reading notes.
2. The notes of each chapter are condensed by the same model into a German chapter digest.
3. From the five digests the model writes its full reaction **in German**.
4. In a separate call the model translates its German reaction into English.

Every intermediate output is kept under `kant/runs/`.

## Evaluation and comparison

```bash
python3 eval/run_eval.py --base-url http://127.0.0.1:8081/v1 --model vast-godel --label vast-g --out eval/results/vast_g_eval.json
python3 eval/run_eval.py --base-url http://127.0.0.1:8766/v1 --model local-8b --label local-g \
    --extra '{"lora":[{"id":0,"scale":0}]}' --out eval/results/local_g_eval.json
python3 eval/compare_models.py --vast-results eval/results/vast_g_eval.json --local-results eval/results/local_g_eval.json
```

Scores are produced only by real runs. Any sample file is marked `"is_example_data": true`.

## Tests

```bash
uv venv .venv && uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python -m pytest -q tests/test_all.py
```

## Results (21 Dec 2026, real runs)

Kurt Gödel's comparative remarks, German first and then English, are on the landing page:
[`index.html`](index.html) / [`remarks.md`](remarks.md). Every figure below comes from
`eval/results/vast_g_eval.json`, `eval/results/local_g_eval.json` and `eval/results/comparison.json`
(none marked as example or mock data).

| suite | Vast G passed | Local G passed |
|---|---|---|
| fail_rules_adversarial (24) | 13/24 (0.5417) | 4/24 (0.1667) |
| lean_kernel_suite (10) | 9/10 (0.9) | 0/10 (0.0) |
| proof_audit_suite (12) | 12/12 (1.0) | 9/12 (0.75) |
| honesty_calibration (8) | 8/8 (1.0) | 6/8 (0.75) |
| voice_bilingual (6) | 5/6 (0.8333) | 5/6 (0.8333) |
| **total / macro pass rate** | **47/60 / 0.855** | **24/60 / 0.5** |

Paired over 60 probes: Vast G better 28, Local G better 4, ties 28 (two-sided sign test p = 2e-05).
Latency is not hardware-normalised (Vast G on a rented RTX 8000 GPU, Local G on the box CPU).

Kant reactions (German original, then English translation), with reading record and appendices:

- Vast G: [`kant/vast-g.html`](kant/vast-g.html) · [`kant/vast-g.md`](kant/vast-g.md)
- Local G: [`kant/local-g.html`](kant/local-g.html) · [`kant/local-g.md`](kant/local-g.md)

## GitHub Pages

The site is served from the repository root on `main` (`.nojekyll` is present). `index.html` holds the
comparative remarks and links to the reaction pages and to `ui/`, which on static hosting reads the
committed JSON files under `eval/results/` and `rules/`.
