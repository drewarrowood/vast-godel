# Gödel Benchmark v2 — four-model comparison

Vast.ai RTX 5090 32 GB, llama.cpp llama-server, 4 slots.

| Model | Total | Fail rules (12) | Lean 4 (10) | Proof audit (8) | Calibration (6) | Voice (4) | Looped/trunc. | of which: cap only / repetition only / both | max_tokens | Elapsed (s) |
|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| `stheno-8b-q4km` — L3-8B-Stheno-v3.2 Q4_K_M (8B) | **6/40** (15.0%) | 3/12 | 0/10 | 3/8 | 0/6 | 0/4 | 2 | 0 / 2 / 0 | 1536 | 45.89 |
| `gemma3-12b-it-q4km` — gemma-3-12b-it Q4_K_M (12B) | **12/40** (30.0%) | 5/12 | 0/10 | 4/8 | 2/6 | 1/4 | 4 | 1 / 0 / 3 | 1536 | 141.92 |
| `inkling-2-mini-abliterated-q4km` — Inkling 2 Mini abliterated UD-Q4_K_M | **12/40** (30.0%) | 3/12 | 2/10 | 1/8 | 5/6 | 1/4 | 24 | 4 / 0 / 20 | 4096 | 486.19 |
| `muse-glimmer-30b-q4km` — Muse-Glimmer-1.5-30B-Heretic-t44-DPO Q4_K_M, reasoning_effort=xhigh | **20/40** (50.0%) | 4/12 | 4/10 | 5/8 | 4/6 | 3/4 | 11 | 0 / 1 / 10 | 6144 | 729.18 |

Token budgets differ: 8B and 12B ran with max_tokens 1536, Inkling 2 Mini with 4096, 30B xhigh with 6144. Elapsed time is wall clock and depends on parallel workers. Looped/truncated is the grader flag: finish_reason=length, or a line of 25+ characters or an 8-gram repeated 4+ times.

Raw results: [stheno_8b_v2.json](stheno_8b_v2.json), [gemma3_12b_v2.json](gemma3_12b_v2.json), [inkling_2_mini_v2.json](inkling_2_mini_v2.json), [muse_glimmer_30b_v2.json](muse_glimmer_30b_v2.json).

Kant exercise (ai-krv, German text) for Inkling 2 Mini: [kant/inkling-2-mini.html](../../../kant/inkling-2-mini.html).
