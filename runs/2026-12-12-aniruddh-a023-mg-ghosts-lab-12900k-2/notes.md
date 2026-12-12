# Run: a023-mg-ghosts-lab-12900k-2 (A-023: the multigrid ghost exchange, A/B; per-level split)

**Question:** after A-021 the ghost exchange is 23 % of the multigrid solve at np 5, nearly all of it MPI time
(`a021-mg-transfers-lab-12900k-2`). Each exchange made two blocking `MPI_Sendrecv` rounds per axis. The first pre-smoothing pass of a
level exchanged a correction that every rank had just zero-filled. Does exchanging with both neighbours at once and skipping the
zero-filled exchange lower $F$, with identical results? Where does the rest of the ghost time go, level by level?

**Setup:**
- `aniruddh-lab-12900k-2`, queue job 327 (`job-327.sh`, `job-327.log`), idle, one rank per P-core (`--bind-to core --map-by core`).
- B = commit 2170063 (`commit.txt`), branch `aniruddh/A-023-mg-ghosts` on main b02603a:
  - each axis posts 2 `MPI_Irecv` + 2 `MPI_Isend` + one `MPI_Waitall`;
  - no exchange before the first pre-smoothing pass of a zero-filled level;
  - a per-level ghost split under `poisson.mg_timers`.
  `-Werror` build.
- A = the A-021 build of job 324 (5ed565b, the same solver tree as main b02603a).
- 60x76x90 from the scorecard restart, `time.cfl 1`, 300 steps (20 warm-up), 2 fixed V(2,1) cycles, timers off. FFT, A and B
  interleaved, 3 repeats each, at np 1, 4 (auto: 4x1x1), 5 (1x1x5) and 8 (auto: 4x1x2, the only valid grid; span 1.55).
- Then B with timers (np 5, 4, 8; 2 repeats). One 100-step run of A and of B at `mg_tol 1e-14`, capped at 2 cycles (np 5 and 4).
- `ab.py` gives `ab.md`. `runs/*/run.json` hold the raw values.
- ctest: 11 of 12 passed. `solver_m2` failed only on test 3d's new check that the per-level ghost split sums to the ghosts kernel:
  it came out about 0.5 % low because the two used separate clock reads. Fixed in 68c76e9 (one clock read; diagnostics only, no
  change to the exchange). ctest of 68c76e9: lab-2 job 328 (see the A-023 PR).

**Result** (`ab.md`, medians of 3; solve = `poisson_solve` max over ranks per timed step):

| np | grid (mg) | FFT solve ms/step | A solve | B solve | B/A | F A | F B | step FFT / A / B ms |
|---|---|---|---|---|---|---|---|---|
| 1 | 1x1x1 | 27.20 | 27.02 (27.00–27.17) | 26.89 (26.86–26.96) | 0.995 | 0.99 | 0.99 | 98.6 / 98.0 / 97.8 |
| 4 | 4x1x1 | 9.18 | 18.59 (18.42–20.02) | 18.22 (18.14–19.57) | 0.980 | 2.03 | 1.99 | 31.8 / 44.1 / 43.8 |
| 5 | 1x1x5 | 8.09 | 8.80 (8.72–9.92) | 8.37 (8.22–9.48) | 0.951 | 1.09 | **1.03** | 27.7 / 28.0 / 27.5 |
| 8 | 4x1x2 | 7.71 | 25.24 (25.11–26.06) | 24.71 (24.60–25.02) | 0.979 | 3.27 | 3.20 | 22.9 / 43.6 / 43.3 |

- **Same results.** After 2 cycles the relative residual is 5.7961270500e-3 for A and B at np 5 and np 4. The change reorders no
  arithmetic.
- **$F$ 1.09 → 1.03 at np 5.** The solve is 4.9 % faster, and the step is level with the FFT step (27.5 vs 27.7 ms). At np 4 and 8 it is 2 % faster (at np 8 every B
  repeat beats every A repeat). At np 1 it is 0.5 % faster, from the skipped local periodic copies.
- **Halo exchanges per step** (rank 0): 202 → 181 at np 5, 148 → 133 at np 4. Messages: 424 → 382 and 340 → 310.
- **Ghosts at np 5** fall from 23.4 % to 17.5 % of the solve: 2.06 → 1.47 ms per step, −29 %. That is less than the −45…−55 %
  predicted if every exchange were pure latency rounds.

**Per-level ghost split** (B with timers, rank 0; µs per call = time ÷ calls):

| np, grid | level (x-z cells / ranks) | µs per call | MPI share | share of ghosts |
|---|---|---|---|---|
| 5, 1x1x5 | L0 5400 / 5 | 14.7 | 82 % | 39 % |
| | L1 2700 / 5 | 10.2 | 94 % | 29 % |
| | L2 450 / 5 | 6.2 | 97 % | 18 % |
| | L3 75 / 5 | 4.4 | 98 % | 13 % |
| | L4 25 / 5 | 4.3 | 98 % | 2 % |
| 4, 4x1x1 | L0 5400 / 4 | 35.1 | 35 % | 56 % |
| | L1 2700 / 4 | 15.8 | 49 % | 27 % |
| | L3 450 / 2 | 9.0 | 61 % | 16 % |
| 8, 4x1x2 | L0 5400 / 8 | 29.1 | 69 % | 50 % |
| | L2 2700 / 4 | 17.9 | 50 % | 33 % |
| | L4 450 / 2 | 8.5 | 54 % | 16 % |

- **There is a latency floor of about 4 µs per exchange on this desktop**, even for the 5-cell-wide coarse levels. That is two
  concurrent messages of about 10 KB each, probably above the shared-memory eager limit, so each one pays a rendezvous handshake
  (an inference, not measured).
  The fine levels add bandwidth: 37.7 KB per message at L0 and L1 with 1x1x5.
- **An x split (4x1x1, 4x1x2) costs 2–3× more per exchange at the fine level.** Packing the strided x faces takes 30–65 % of it,
  and the ranks wait on each other (max/rank 0 up to 1.15–1.18).
- **The np 4 and np 8 grids are the real problem on 60x76x90.** At np 4, x rows of 15 cells give $F$ ≈ 2. At np 8, 4x1x2 is the only
  valid grid: span 1.55, and restriction is 38 % of the solve (gathers onto agglomeration leaders). This is the sizing rule
  (A-022): 60x76x90 does not divide well over 4 or 8 ranks. The 1x1x5 grid does.

**Conclusion:**
- Adopt. Results are identical, F falls at every np, and there are 10 % fewer exchanges and one latency round per axis instead of two.
- Next ghost-exchange levers, by this split:
  - fewer exchanges per level visit, e.g. a depth-2 halo for both colours of one sweep. On coarse levels the cost is the per-exchange
    floor, and at scale it is the network latency.
  - cheaper x faces, or an x-contiguous halo layout, for x-split grids.

**Caveats:** one machine, one mesh, shared-memory MPI. At the target the per-message latency is the network's (spec: 2 µs plus the
$\alpha$ term), so the floor measured here is not the target's. The model counts messages per cycle per level, and the cut from 2
rounds to 1 per axis is what transfers. $F$ is the solve alone.
