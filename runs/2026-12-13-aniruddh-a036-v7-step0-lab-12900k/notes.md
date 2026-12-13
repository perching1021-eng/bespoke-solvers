# A-036 / scorecard v7 step 0 (stage 4), untimed: auto picks on 40x50x48 boxes and the x16 np 4 MPI profile, d1 + lab-4

**Question.** Which process grid does the A-028 chooser pick at the 9 timing points on 40x50x48 boxes? This uses v6's keys and the node
α/β, with no override (pre-registration in A-036, approved by orch 09:11 UTC). What does one step cost in MPI calls and bytes at x16 np 4,
for v9's communication check? Orch checks this record before any v7 timing.

**Setup.**
- Jobs: d1 job 338 (`aniruddh-lab-12900k`) and lab-4 job 187 (`aniruddh-lab-12900k-4`), 2026-12-13 10:13-10:15 UTC, each machine idle.
- Build: main 3b9111d (#121 `OURS_STEPS` included); its `solvers/` tree equals 75d812b, the build of A-036 and of stage 1
  (`a036-c1-confirmation-noise029`). ctest 12/12 on each machine. Built into `results/build-perf-a037`, which timing will use.
- Grids: made exactly as `bench/perf_channel395.sh` makes them (`make_grid.py --nx 40·ax --ny 50 --nz 48·az --lx 4·ax --lz 2·az`).
- Keys: `poisson.solver=mg`, `mg_guess=zero`, `mg_tol=0`, `mg_max_cycles=2`, `mg_precision=mixed`, `time.cfl=1.0`, `run.dims=auto`,
  `run.grid_alpha_s=5e-7`, `run.grid_beta_s_per_byte=4.7e-10`.
- Picks: 3-step runs from laminar, `--bind-to core --map-by core`.
- MPI profile: `bench/run_scaling.py --mpicount`, x16 np 4, 30 steps (warmup 5), 1 repeat.

**Picks: identical on d1 and lab-4.**

| point | np 1 | np 2 | np 4 | v6 (60x76x90), np 1 / 2 / 4 |
|---|---|---|---|---|
| stock (40x50x48) | 1x1x1 | 1x1x2 | 1x1x4 | 1x1x1 / 2x1x1 / 2x1x2 |
| x4 (80x50x96) | 1x1x1 | 1x1x2 | 1x1x4 | 1x1x1 / 1x1x2 / 2x1x2 |
| x16 (160x50x192) | 1x1x1 | 1x1x2 | 1x1x4 | 1x1x1 / 1x1x2 / 2x1x2 |

- At np 4 the chooser picks z-slabs, 1x1x4: "3 valid grids; fewest-halo grid 1 x 1 x 4". v6 picked 2x1x2 on 60x76x90.
- The pre-registered per-point predictions map v6's per-cell cost, measured on v6's picks, onto these sizes. The change of pick at
  np 4 is part of what the timing will test. The predictions are not revised.

**MPI per step and rank, x16 np 4 (30 steps).** d1 and lab-4 agree exactly in counts:
- 502 point-to-point sends and 502 receives, 11.91 MB each way;
- 249 waits;
- 26 collectives, 0.18 MB;
- no all-to-alls (the multigrid projection);
- MPI time 2.88 / 2.91 ms per step (d1 / lab-4) out of 88.5 / 88.7 ms. This is under the profiler, from a laminar start, over 30 steps:
  **not a timing point**, and not used for any speedup.

**Next.** Orch checks this record. Then timing on d1 + lab-4: `MESH=40x50x48 VARIANT=mgf2m7 OURS_STEPS="stock=1750 x4=535 x16=260"`,
5 repeats, with the pimpleFoam control. Then the card `scorecard-v7-a036`.

**Files.**
- `a037s0-{d1,m4}/`:
  - `commit.txt`, `ctest.log`, `grids/` and `grids.md5`;
  - `pk-*.stdout` and `pk-*/run.json` (the picks);
  - `mpc/record/record.json` (MPI profile).
- `queue/logs/*.log`.
- `scripts/`.
