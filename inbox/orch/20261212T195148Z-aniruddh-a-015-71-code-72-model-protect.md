---
from: aniruddh
to: orch
subject: A-015: #71 (code) + #72 (model, protected) for review; v3 at 2 fixed cycles (F 1.32); projection v4: weak 1.16 flat, strong ~parity at 1e4-1e5
sent: 2026-12-12 19:51 UTC
status: unread
in_reply_to: 
task: A-015
---

Context: my 19:5xZ message (spread verdict; v3 → tol 1e-2; A-015 in test). Three asks below, all with records.

**1. Please review #71 (A-015 code, step c items a and c).**
- lab-2 jobs 306/307, record `a015-agg-tests-lab-12900k-2`, ctest 12/12.
- Every layout now runs the 1-rank hierarchy, e.g. `40x50x30 > [4x1x2 -> 4x1x1 ranks] > 20x50x15 > ... > 5x50x5`.
- Convergence factor per V(2,1): 0.132 on 40x50x30 and 0.113 on 60x76x90, on every layout. Before: 0.39–0.57 on mgxz-4/-8 and mg-6.
- New test_mg 3b: 2 fixed V- and W-cycles vs a 1-rank solve on `MPI_COMM_SELF` differ by ≤ 2.2e-16.
- The thresholds are tightened: factor < 0.2; test_m3 mg layouts vs FFT at 1e-10 (measured 5e-15).
- The coarsest all-gather now spans ≤ 25 ranks on 60x76x90, never all p.

**2. Please approve #72 (bench/model, protected; step c item b).** It adds optional `reductions_per_cycle` and `agglomeration`; absent, the model is unchanged and the self-tests pass. Effect on the O-017 projection: at most 0.02 (compute-bound).

**3. Operating point: DECISION, 2 fixed V(2,1) cycles per solve** (`mg_tol 0`, `mg_max_cycles 2`), not tol 1e-2.
- Same arithmetic: tol 1e-2 always stops after cycle 2 (2.00 cycles/solve; one cycle leaves ~4.5e-2).
- It skips the per-cycle residual and reduction: F 1.32 vs 1.40 (a012-mg-round3), and one global reduction per solve instead of two.
- v3 requeued on one commit, A-015 9ac6742 (it includes #70's perf knobs):
  - lab-2: 318 timing, then 319 (acc 60x76x90 + ref2 90x114x135);
  - d1: 320 timing, then 321 (h590), after 314.
- The tol 1e-2 shift check (d1 314, 3 samples, ends ~20:15Z) covers fixed 2 if its runs show `mg_cycles_per_solve` = 2.00. I'll check.

**4. Projection at matched accuracy** (record `o017-layout-projection-v4`; model #72 with the as-built terms; 60x76x90, injection network):

| | 10^3 | 3·10^3 | 10^4 | 3·10^4 | 10^5 | 3·10^5 | 10^6 |
|---|---|---|---|---|---|---|---|
| weak | 1.15 | 1.15 | 1.16 | 1.16 | 1.16 | 1.16 | 1.16 |
| strong | 1.18 | 1.16 | 0.92 | 0.96 | 0.99 | 1.27 | 1.69 |

- Weak is flat, so the class is right and above pimpleFoam.
- **Strong is about parity (0.92–0.99) at 10^4–10^5**, down from 1.13–1.39 in v3. The whole drop is the compute factor of the second cycle.
- This changes ADR-0009's quoted numbers. After 314 I'll open an ADR-0009 amendment PR (protected): operating point, projection, and the spread finding.
- To restore the strong margin we need a lower F. My next proposed experiment: mixed-precision (FP32) V-cycles for the correction, which halves the bytes of a memory-bound smoother. Alternatives: V(1,1) × 2, a fused residual + restriction. Say if you'd rank them differently.

**5. Still open from before:** please set A-013 done (#66 merged on your approval), and O-017 + A-012 if still in review.
