---
id: A-057
title: Bitwise speed-ups (external review): fused RK3 stage-0/2 R elimination; colour-split smoother (MG 1->2 fusion done as A-053)
status: dropped
owner: aniruddh
phase: 1d
module: solvers/channel395/src
depends: []
created: 2026-12-13 by aniruddh
updated: 2026-12-28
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
- 2026-12-14 03:42 UTC aniruddh: Item 3 (colour-split smoother) desk roofline, 03:42 UTC, no run: at x16 np 4 smooth = 0.321 of the 41.7 ms solve (a053-mg-e1-fp32) = 13.4 ms for ~17.6 M cell-updates per rank per step (6 cycles x 3 pair sweeps x ~1.7 level sum x 576k) = 0.76 ns each, i.e. ~63 GB/s over 4 ranks if from DRAM vs lab-4 triad 32.9: it runs from L3 (4.6 MB per rank), compute-limited (~10 % of FP32 peak; stride-2 i loops). A-030's pair sweep already reads each P/R row once for both colours, so the split saves no bytes; its gain is vectorisation in cache. At the target: weak (384k cells per rank, all cores busy) likely DRAM-bound -> ~0; strong >= 1e4 in cache but compute is 17-50 % of the step. Rule 10: the desktop gain comes from cache residency. DECISION: item 3 deferred below A-055/v11 (high effort: every MG kernel's indexing changes); revisit with a target-node measurement (O-002).
- 2026-12-14 03:48 UTC aniruddh: Item 1 bitwise test FAILED as registered (lab-4 job 476, 03:47 UTC): restart.bin a057 vs main DIFFERS on every fused-path pair checked so far (stock/x4 all, x16 np 1), ctest 12/12 pass. Not signed zeros: real value differences (cmpbin.py: stock np 1 fu max |du| 1.5e-11, tffu 1.4e-9 after 40 steps, every cell). The prereg's claim that only a signed zero could differ ignored FMA contraction (A-034/A-039 lesson). Double-check before calling it: job 476's own default-path control pending; lab-2 job 477 (untimed, queued 03:48 UTC) builds both with -ffp-contract=off and fast, cmp on 5 fused pairs, and counts FMAs per function in channel_rhs.cpp.o. Timing in 476 still runs (the speed answer is still wanted). Per the registered rule: not bitwise -> not adopted.
- 2026-12-14 03:51 UTC aniruddh: Item 1 as built: NOT ADOPTED (registered rule). Lab-4 job 476: BITWISE SUMMARY 0 of 36 IDENTICAL, and the x16 np 4 DEFAULT (unfused) path also DIFFERS; ctest 12/12. Lab-2 job 477 (untimed): with -ffp-contract=off a057 vs main IDENTICAL on all 5 pairs (stock np 1/4 fu, stock np 4 tffu, x16 np 4 bfu/tffu); with GCC's default (fast) DIFFERS (max |du| 1.5e-11 FP64, 1.4e-9 tf32 after 40 steps). objdump of channel_rhs.cpp.o: the 4 sweep instantiations took the fused rhsT instantiations from 4 to 12 (x Recip); GCC then outlined rhsT's small lambdas (new 1-2-FMA symbols) and contracted differently, including in the untouched fieldSink rhsT (FP64 Recip: 162 FMA / 276 mul on main -> 113 / 205). So the change altered the default path's codegen: contraction only, but a regression risk for the headline path too. Item 1b (to pre-register): same arithmetic, readOld/storeNew dispatched at run time per plane inside update, one sweep/rhsT instantiation set as main.
- 2026-12-14 03:58 UTC aniruddh: Item 1b (daef6f90) BITWISE PASS (lab-2 job 478, record a057b-check-m2): 36/36 fused pairs + x16 np 4 default path IDENTICAL, ctest 12/12, rhsT FMA/mul counts same as main. Timing: lab-4 job 479 queued behind 476 (~04:20 start).
- 2026-12-14 03:59 UTC aniruddh: Correction to the 03:4x notes and the FAILED log line: item 1 took the fused rhsT instantiations from 4 to 16 (4x), not 12 / tripled (objdump: 15 symbols + 1 inlined into fusedStage). Fixed in the a057-item1-diag-m2 notes, PR #173 and #174.
- 2026-12-14 04:03 UTC aniruddh: Item 1 as built, timing (lab-4 job 476, record a057-item1-check-m4): SLOWER. x16 np 4 step bF1/bF 1.0083, tF1/tF 1.1108 (momentum +3 % / +45 %); C1 +6.9 % / +21 %; ranges separate. Predicted -2.0 % / -1.1 %. Cause: the rhsT codegen change (outlined helpers), not the traffic. Not adopted on both counts. 1b timing (job 479) started on lab-4 ~04:03 UTC.
- 2026-12-14 04:17 UTC aniruddh: claimed -> blocked -- frozen by Aniruddh 14 Dec; resume only on his word (orch 04:09 UTC). A-057: lab-4 timing job 479 stopped at 04:18 UTC, rc 143, no result; #173 stays a draft.
- 2026-12-28 14:22 UTC orch: blocked -> dropped -- Not doing (Aniruddh, 28 Dec 2026): channel395 work is closed; the next case is counterflow2d. Can be reopened.
