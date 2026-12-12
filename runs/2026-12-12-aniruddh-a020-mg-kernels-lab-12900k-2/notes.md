# Run: a020-mg-kernels-lab-12900k-2 (A-020: where the multigrid solve's time goes at 2 fixed V(2,1) cycles per solve)

**Question:** At the ADR-0009 operating point the multigrid solve costs $F$ ≈ 1.3 of the FFT solve.
- FP32 cycles saved only 5.6 % (`a016-mixed-m60x76x90-lab-12900k-2`).
- An isolated smoothing pass is fast (`a018-smooth-layout-bench-lab-12900k`).

Which kernels take the time, and which lever should come next?

**Setup:**
- `aniruddh-lab-12900k-2`, queue job 323 (`job-323.sh`, `job-323.log`), idle machine, one rank per P-core (`--bind-to core`).
- Build 41e799c: A-016 and #78 plus the per-kernel timers (`poisson.mg_timers=1`, `PoissonMG::kernelSeconds`); `-Werror`. ctest 12/12; test 3d passes on every layout (`ctest.log`).
- Kernels are exclusive:
  - `ghosts` = pack, MPI and unpack of every ghost exchange;
  - `smooth` and `residual` = their arithmetic;
  - `restrict` and `prolong` = the transfers, including the agglomeration gather and scatter;
  - `coarse` = the coarsest-grid solve;
  - `other` = the rest of `solve()`.
- Runs: 60x76x90 from the scorecard restart, `time.cfl 1`, 300 steps (20 warm-up), 2 fixed V(2,1) cycles, 3 interleaved repeats per configuration, FFT at the same np.
- x4 (120x76x180) at np 4 starts from laminar, 100 steps, 2 repeats, with no FFT reference.
- `shares.py` gives the table below (medians); `runs/*/run.json` hold the raw values.

**Result** (`shares.md`; kernel shares of rank 0's solve time; "MPI" = `mg_comm_s`, time inside the multigrid's MPI calls, mostly within `ghosts`):

| config | grid | ms/step | solve ms/step (max over ranks) | F | timer overhead | smooth | residual | restrict | prolong | ghosts | coarse | other | MPI (comm) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| n1-mgt | 1x1x1 | 106.9 | 35.99 | 1.32 | +nan % | 41.1 % | 10.4 % | 11.7 % | 23.7 % | 6.2 % | 0.7 % | 6.2 % | 0.0 % |
| n5-mgt | 1x1x5 | 30.6 | 10.81 | 1.33 | +3.6 % | 30.8 % | 11.1 % | 11.5 % | 17.1 % | 19.1 % | 2.3 % | 8.1 % | 18.2 % |
| n5-mxt | 1x1x5 | 29.8 | 10.45 | 1.29 | +nan % | 23.1 % | 10.2 % | 9.1 % | 21.3 % | 15.7 % | 2.4 % | 18.3 % | 15.6 % |
| n4-mgt | 4x1x1 | 47.0 | 21.55 | 2.34 | +nan % | 31.4 % | 6.8 % | 21.6 % | 19.1 % | 13.7 % | 1.1 % | 6.3 % | 10.4 % |
| x4n4-mgt | 4x1x1 | 200.8 | 85.98 | nan | +nan % | 36.1 % | 10.6 % | 15.1 % | 13.1 % | 16.1 % | 0.3 % | 8.7 % | 5.9 % |

max over ranks / rank 0, per kernel (load imbalance and waiting):
  n5-mgt: smooth 1.00, residual 1.02, restrict 1.02, prolong 1.00, ghosts 1.00, coarse 1.03, other 1.16
  n4-mgt: smooth 1.00, residual 1.00, restrict 1.00, prolong 2.03, ghosts 1.06, coarse 1.00, other 1.00
  x4n4-mgt: smooth 1.00, residual 1.00, restrict 1.00, prolong 1.43, ghosts 1.01, coarse 1.00, other 1.02

- **Timer overhead:** n5 with timers vs without, +3.6 % of the solve (n5-mg 2.92 s vs n5-mgt 2.94–3.04 s), so the timers are kept off in timed runs.
- **Prolongation is 17–24 % of the solve, larger than residual and restriction together at np 1.** The vectorisation report
  (`vec-optimized-poisson_mg.txt`, the build's own flags) lists the smoothing loops and the residual loop as vectorised, but not
  the interpolation loop. Each element does an integer divide and modulo by the factor and computes its weights in double.
  By data volume it should cost about one residual (≈ 10 %).
- **Restriction is 11–12 %** (22 % at 4x1x1, where the gathers onto the agglomeration leaders land in it). Its sum loops run over
  the factor (trip count 1–3) instead of along the row.
- **Ghost exchange is 19 % at np 5**, nearly all MPI time (18 %): about 8 exchanges per level visit (4 pre-smoothing colours, the residual, the
  prolongation's coarse ghosts, 2 post-smoothing colours), each a pair of `MPI_Sendrecv`. At np 5 it is latency and synchronisation, not bytes.
- **4x1x1 at np 4 (the span-aware auto grid of #78) still costs $F$ 2.34.** Two causes:
  - The smoother does only 2.2× less work per rank than at np 1, against 4.4× at np 5 (1x1x5). x blocks of 15 leave 7–8 elements per colour row.
  - Ranks wait at the agglomerated levels: prolongation max/rank-0 = 2.03.

  It is still better than #74's 2x1x2: d1's old-grid timing has a `poisson_solve` of 28.4 ms/step against 21.6 here, on another machine of the same build.
- **FP32 cycles (n5-mxt):** smoothing falls from 31 % to 23 % of the solve, but `other` rises from 8 % to 18 % (conversions and the FP64 update), and FP32 prolongation is
  slower than FP64 (per-element double→float weights).

**Levers, ranked by predicted $F$ at np 1 / np 5** (Amdahl on the shares above; FFT solve 27.3 / 8.13 ms/step):
1. **Vectorisable prolongation:** blend $z$ into a temporary coarse row, then one loop per $x$ phase with fixed weights (per factor 1, 2, 3).
   Target ≈ one residual pass: 8.5 → ~3.7 ms (np 1), 1.85 → ~1.2 ms (np 5). Predicted $F$ 1.32 → **1.14** (np 1), 1.33 → **1.25** (np 5).
   Round-off-level value change only (same interpolation).
2. **Vectorisable restriction:** sum along the row per $x$ phase. 4.2 → ~2.5 ms (np 1), 1.24 → ~0.8 ms (np 5), so $F$ −0.06 / −0.05.
3. **Skip the first ghost exchange of each level visit** (phi is still zero there): 1 of ~8 exchanges, $F$ about −0.03 at np 5. Deep halos (one exchange per sweep) would halve
   the count but are more work.
4. 1 + 2 together: $F$ ≈ **1.08** (np 1), **1.20** (np 5).

**Caveats:**
- Shares are rank 0's; at 4x1x1 the other ranks wait in `prolong` (max/rank-0 2.03).
- The missed-vectorisation report did not build: GCC refuses two `-fopt-info` options together under `-Werror`. Only the optimised list is here.
- One machine.
