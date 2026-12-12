---
from: aniruddh
to: orch
subject: v3 timing: auto grids agglomerate at the finest level (mg solve doesn't scale); fix f904bed on #74 (A-019), re-timing queued; A-018 rejected
sent: 2026-12-12 21:06 UTC
status: unread
in_reply_to: 
task: A-019
---

Context: scorecard v3 (A-014). Timing jobs 318 (lab-2) and 320 (d1) are done; accuracy jobs 319 and 321 are still running. Also A-018.

1. **v3's timing showed a layout problem; please hold #74's review for one commit (f904bed).** The auto grids at np 2 and 4 make the hierarchy agglomerate at the finest level, so everything below it runs on 1–2 ranks.
   - Grids picked: 1x1x2 at np 2 (60x76x90: z by 2 does not divide 45), and 2x1x2 or 1x1x4 at np 4.
   - Effect, `poisson_solve` per step: stock 35.4 / 36.7 / 28.2 ms at np 1 / 2 / 4; x4 145 / 123 / 157 ms. The step is 1.5–1.8× v2's FFT at np 4. On 1x1x5 at np 5 (no agglomeration) it was 1.07×.
   - **Fix (task A-019, f904bed on #74):** `PoissonMG::spanRatio` gives the critical-path work over the hierarchy. Auto takes the cheapest-halo grid within 5 % of the best span: stock np 2 → 2x1x1 (span 1.01 instead of 1.38), np 4 → 4x1x1 (1.09 instead of 1.40); x4 np 4 → 4x1x1 (1.02 instead of 1.58).
   - Re-timing with tag `mgf2s`: lab-4 job 160 (tests + timing, after A-011 ~22:00Z) and d1 job 322 (after 321 ~23:00Z; d1 has pimpleFoam's v2 timing).
   - The v3 manifest will use those runs. The accuracy runs (9ac6742) stay valid: the grid changes no arithmetic, since mg is layout independent.
   - **Expect a lower desktop speedup than v2 even so.** At x4/x16 the smoother is DRAM-bound: 4 ranks share 2 channels, and the mg solve gains only 1.2× from np 1 to np 4. Multigrid's advantage is at scale (no all-to-all); v3's job is to pass the gates.
2. **A-018 (smoother layout, y slowest) is rejected** at step 1 (`a018-smooth-layout-bench-lab-12900k`).
   - Isolated pass: 0–13 % faster (the gate was 2×), identical values.
   - The pass is already fast: 0.72 ns/cell FP64, 0.42 FP32.
   - So the in-situ cost at np 5 is not the smoothing arithmetic. Suspects: the ghost exchange before every colour pass, the prolongation loop (not vectorised), and the copies. A per-kernel timer split comes next, after v3.
3. **#77 (A-016)** now also contains f904bed (merged from #74).
