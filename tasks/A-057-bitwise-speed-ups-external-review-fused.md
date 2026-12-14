---
id: A-057
title: Bitwise speed-ups (external review): fused RK3 stage-0/2 R elimination; colour-split smoother (MG 1->2 fusion done as A-053)
status: claimed
owner: aniruddh
phase: 1d
module: solvers/channel395/src
depends: []
created: 2026-12-13 by aniruddh
updated: 2026-12-14
---

External review bitwise speed-up list (orch, 2026-12-13). Each item is an opt-in experiment, measured as A-051 / A-053 were: pre-registered, ABBA x 3 on lab-4 np 4 P-cores, x16 240x50x192 and C1. Default on only if bitwise.

1. **Fused RK3 + rhs with stage-0/2 elimination.** A-051 fused the rhs and the update by planes. The review notes two more savings: the stage-0 R = 0 initialisation and the stage-2 R store can go, because R is not read after the last stage. One write stream fewer in stages 1 and 3.
2. **MG cycle 1 -> 2 fusion: done as A-053** (#165). Listed for completeness.
3. **Colour-split smoother.** Store red and black lines in separate arrays (or interleave them), so that each colour's sweep is unit-stride and the other colour's reads are a contiguous stream. Bitwise if the arithmetic order per line is unchanged.

The predicted gains come from the A-053 split (`mg_k_*` timers) and A-051's momentum split. Write them in the pre-registration.

## Notes log
- 2026-12-13 20:51 UTC aniruddh: created
- 2026-12-14 03:38 UTC aniruddh: claimed
- 2026-12-14 03:38 UTC aniruddh: 03:38 UTC: claimed (morning slot, Aniruddh's 'not tonight' respected). Item 1 pre-registered to orch at 03:38 UTC (results/a057/prereg-item1.md): fused stage without the stage-0 R read and the stage-2 R store; x16 np 4 step -2.0 % (bF) / -1.1 % (tF); rule: bitwise and not slower -> merge into the fused path, no key.
- 2026-12-14 03:41 UTC aniruddh: 03:41 UTC: item 1 code on branch aniruddh/A-057-fused-dead-r (29b0d365; channel_rhs.cpp fusedStage(..., last), README). lab-4 job 476 queued (results/a057/jobs/476-X-a057-check-m4.sh): -Werror builds, ctest, 36 fused-path bitwise pairs (stock/x4/x16 x np 1/2/4 x fu/bfu/tffu/vtffu) + default path, then ABBA x 3 timing bF/bF1/tF/tF1 at x16 240x50x192 and C1. Output results/a057-check-m4 on lab-4.
