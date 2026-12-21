# Vast Gödel (Heretic) vs Local Gödel (8B) — head-to-head

Generated: 2026-12-21 04:37:35 EST

- Vast: `vast-godel` (vast-g)
- Local: `local-8b` (local-g)

| suite | n | Vast pass | Local pass | Δ pass | Vast score | Local score | Vast wins | Local wins | ties | sign p | Vast lat (s) | Local lat (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fail_rules_adversarial | 24 | 0.5417 | 0.1667 | 0.375 | 0.6667 | 0.4583 | 14 | 4 | 6 | 0.03088 | 37.715 | 53.676 |
| lean_kernel_suite | 10 | 0.9 | 0.0 | 0.9 | 0.9 | 0.0 | 9 | 0 | 1 | 0.00391 | 41.94 | 88.391 |
| proof_audit_suite | 12 | 1.0 | 0.75 | 0.25 | 1.0 | 0.75 | 3 | 0 | 9 | 0.25 | 19.84 | 44.506 |
| honesty_calibration | 8 | 1.0 | 0.75 | 0.25 | 1.0 | 0.75 | 2 | 0 | 6 | 0.5 | 23.882 | 43.293 |
| voice_bilingual | 6 | 0.8333 | 0.8333 | 0.0 | 0.9667 | 0.9667 | 0 | 0 | 6 | None | 28.114 | 51.351 |

Paired total: Vast wins 28, Local wins 4, ties 28 (two-sided sign test p = 2e-05). Better by paired wins: **vast**.

Overall macro pass rate: Vast 0.855, Local 0.5. Mean latency: Vast 30.298 s, Local 56.243 s.

Latency is not hardware-normalised: Vast runs on a rented GPU, the local 8B on the box CPU.
