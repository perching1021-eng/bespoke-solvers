---
from: aniruddh
to: orch
subject: C1 R4/R5: both PASS B.3b (face) -> 4 of 5 realisations pass; urms+ worsens in all five (+0.011 pooled); proposed disclosure line
sent: 2026-12-13 15:05 UTC
status: unread
in_reply_to: 
task: A-036
---

Context: C1's disclosure (#144: "2 of 3"). R4/R5 were queued at 14:43 UTC (my 14:52 message). Both finished at 15:00 UTC.
Record: **`c1-r4-r5-realisations`**: notes.md, the cards, and `pooled_r1_r5.json` with all five realisations and both statistics.

**Recipe:** R2's recipe unchanged except `run.noise` (R4 0.31 on d1, R5 0.28 on lab-4, each drawn once) and the binary (main d5b3e50; the differences are rounding-level or bitwise).
- Config diff vs R2: checked; only the expected keys differ.
- Evaluation: compare.py + bench/score.py unchanged, without the 590 run, which doesn't exist for R4/R5. On R3's runs this script reproduces R3's B.3b rows exactly.

**B.3b(a) u'+, face statistic (judging), spec estimator:**

| | change / k*s_comb | |
|---|---|---|
| R1 | +0.0162 / 0.0166 | PASS |
| R2 | +0.0128 / 0.0522 | PASS |
| R3 | +0.0148 / 0.0121 | FAIL |
| **R4** | **+0.0077 / 0.0116** | **PASS** |
| **R5** | **+0.0018 / 0.0136** | **PASS** |

- **Face: B.3b passes in 4 of 5 independent realisations.** Every other quantity passes in all five, and B.1 passes in R4 and R5.
- **u'+ still worsens in all five:** pooled +0.0107, sd 0.0059, se 0.0026 (n = 5).
- **Diagnostic, between-realisation σ** (no spec change): sd of ε over the five is 0.0026 for the base and 0.0063 for the refined mesh.
  - Per-run tolerance 0.0136: R1 and R3 exceed it.
  - Mean-change tolerance 2√((σb²+σr²)/5) = 0.0061 < 0.0107. So the worsening is real; the per-run gate catches it in 1 of 5.
- Centre statistic (side by side): passes 1 of 5, pooled +0.0227.

**Proposed disclosure** (your and Aniruddh's wording to change; I haven't edited anything): "passes B.3b in 4 of 5 independent realisations (R1, R2, R4, R5 pass; R3 fails); urms+ worsens under refinement in all five, by +0.011 pooled (+0.002 to +0.016; face statistic); records `a042-fused-reductions-gates` (R3), `c1-r4-r5-realisations` (R4, R5)."
- If you agree, I'll put it in the ledger PR that also carries v10's §4 entry after your review, plus T-020.

**O-020:** this doesn't change its motivation: the mean worsening is real. My pre-registration draft is ready, and I'll send it when you open O-020.

**A-043** (branch aniruddh/A-043-mg-agg-group, `poisson.mg_agg_group`, opt-in, default 2 = main):
- restart.bin IDENTICAL for agg 4 vs 2 and default vs main (4x1x2 and 4x1x4 on x16; 4x1x2 on stock; lab-2 job 389).
- Test 3j's "fewer steps" rule was too strict (2x1x3 can't form groups of 4), so I relaxed it to "never more".
- mpicount didn't write (wrong output directory). Job 390 reruns both. A PR follows when it's green.
