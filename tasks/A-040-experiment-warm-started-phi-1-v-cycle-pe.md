---
id: A-040
title: Experiment: warm-started phi, 1 V-cycle per solve (card warm-start-pressure-correction; residual-ratio test first, then ADR-0003 gates)
status: done
owner: aniruddh
phase: p1d
module: solvers/channel395/src/core
depends: [A-037]
created: 2026-12-13 by aniruddh
updated: 2026-12-13
---

Card: kb/techniques/warm-start-pressure-correction.md (shortlist A-037 section, rank 3).

**Predicted (counts, a037-comm-counts-v9), if it passes the gates:**
- Multigrid messages, neighbour rounds and agglomeration collectives −49 to −50 % per step; network bytes −36 %.
- Half the solve's compute (the solve is 44 % of the x16 step, a029-v5perf-lab-12900k).

**Gate from history:** ADR-0009 amendment (PR #75): one **cold** V(2,1) cycle shifts U+, uv+ and Re_tau (a012-spread-m60x76x90). Two do not. A V(2,1) contracts about 0.12 per cycle (a015-agg-tests-lab-12900k-2).

**The one change:** `poisson.mg_warm 1` starts each stage's phi from the same stage's phi one step earlier, instead of 0. A-023's zero-ghost skip is off on the finest level when warm.

**Step 1 (cheap, discriminating):** a short v7 run (a few hundred steps after a developed field, lab machine) logging the initial residual per stage, warm vs cold: $\lVert r_0^\text{warm}\rVert / \lVert r_0^\text{cold}\rVert$.
- If the median ratio is above 0.12, **reject**: one warm cycle cannot reach two cold cycles' residual.

**Step 2 (only if step 1 passes):** `mg_max_cycles 1` warm through the full ADR-0003 gates on the v7 mesh (40x50x48 boxes, v7's dt), against the v7 accuracy record, with the same statistics window. Then mpicount and perf x16 np 4 on d1/lab-4.

**Adopt** if every gate passes with margins comparable to v7's two-cycle record (no Welch shift beyond what the ADR-0009 test allowed). **Reject** otherwise.

## Notes log
- 2026-12-13 12:57 UTC aniruddh: created
- 2026-12-13 13:05 UTC aniruddh: LOW PRIOR (2026-12-13 13:20 UTC): A-012 measured the existing warm starts (poisson.mg_guess previous/scaled = previous STAGE's increment) as worse than zero: 1.67 cycles to tol 1e-1 vs 1.00 (a012-mg-round3-m60x76x90-lab-12900k-2). Only the same-stage previous-step guess is untested; it needs one stored phi per stage. Step 1 (residual ratio) decides cheaply; expect a rejection. Re-ranked 4th (PR #133).
- 2026-12-13 14:03 UTC aniruddh: claimed
- 2026-12-13 14:03 UTC aniruddh: claimed -> done -- REJECTED at step 1 (d1 job 375, record a040-step1-probe-rejected): same-stage previous-step guess median ||r-Lg||/||r|| 0.547 (best-scaled 0.523; min 0.41 of 1197) vs 0.12 needed; previous-solve guess 2.9 (worse than zero, = A-012). Probe code on branch aniruddh/A-040-probe (6d10881), not merged; kb PR #138
