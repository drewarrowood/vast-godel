# Three-way comparison: Local G vs Vast G (low) vs Vast G (xhigh)

Generated from eval/results/local_g_eval.json, vast_g_eval.json, vast_g_xhigh_eval.json by eval/compare_3way.py. Machine-readable: comparison_3way.json.

| suite | Local G | Vast G (low) | Vast G (xhigh) |
|---|---|---|---|
| fail_rules_adversarial (24) | 4/24 | 13/24 | 13/24 |
| lean_kernel_suite (10) | 0/10 | 9/10 | 10/10 |
| proof_audit_suite (12) | 9/12 | 12/12 | 12/12 |
| honesty_calibration (8) | 6/8 | 8/8 | 7/8 |
| voice_bilingual (6) | 5/6 | 5/6 | 6/6 |
| **total** | **24/60**, macro 0.5 | **47/60**, macro 0.855 | **48/60**, macro 0.8833 |
| macro mean score | 0.585 | 0.9067 | 0.9 |

Paired by score: xhigh vs low: xhigh 6, low 6, ties 48, sign test p = 1.0. xhigh vs Local G: xhigh 26, Local G 4, ties 30, p = 6e-05. low vs Local G: low 28, Local G 4, ties 28, p = 2e-05.

xhigh vs low, pass gained: FR10, FR18, FR22, LK06, VB03. Pass lost: FR05, FR15, FR19, HC05.

Reasoning: mean visible <gedanken> chars Local G 297, low 549, xhigh 301; mean server reasoning_content xhigh 11,001 chars (7,416 excluding the four probes that looped). Mean completion tokens 322 / 707 / 3,111.

finish_reason (xhigh only): first pass at max_tokens 6,144 had 9 probes at length; after re-running those at 14,336, 4 remained at length: FR15, FR20, FR23, HC05.

Caveat: low ran Q5_K_M on a Quadro RTX 8000; xhigh ran Q4_K_M on an RTX 5090. FR22 is graded passed at xhigh only because the keyword 'proofs' occurs; the answer still says the revised Dialectica paper was published in 1972.
