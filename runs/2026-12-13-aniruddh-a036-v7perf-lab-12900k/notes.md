# A-036 scorecard v7 timing on `aniruddh-lab-12900k` (d1 job 339): ours on 40x50x48 boxes, stock / x4 / x16 at np 1, 2, 4

**Question.** Our solver's time per step on scorecard v7's box mesh, as pre-registered in A-036 (approved by orch 09:11 UTC; step 0
`a036-v7-step0-lab-12900k` verified by orch 10:34 UTC).

**Setup.**
- Build: main 3b9111d (`results/wt-a037b`), `solvers/` == 75d812b, `build-perf-a037`.
- Harness: v6's, `MESH=40x50x48 DIMS=auto OURS_ONLY=1 VARIANT=mgf2m7 OURS_STEPS="stock=1750 x4=535 x16=260"`.
- Keys: `poisson.solver=mg`, `mg_guess=zero`, `mg_tol=0`, `mg_max_cycles=2`, `mg_precision=mixed`, `time.cfl=1.0`,
  `run.grid_alpha_s=5e-7`, `run.grid_beta_s_per_byte=4.7e-10`.
- 5 repeats, pinned, laminar start, 2026-12-13 10:38-10:58 UTC.
- Picks (auto): 1x1x1 / 1x1x2 / 1x1x4 at every size, as step 0.

**pimpleFoam control (pre-registered):** control runs [0.9584, 0.96, 0.96, 0.9616, 0.9621, 0.9616] median 0.96079 s/step vs series 0.96316: -0.25 % -> SERIES STANDS

**Result** (ms per step; prediction from A-036's pre-registration, `results/a037/v7_predict.py`):

| size | np | median | spread | predicted | measured / predicted | ns per cell-step | v6 step / v7 step |
|---|---|---|---|---|---|---|---|
| stock | 1 | 14.22 | 0.6 % | 13.7 | 1.038 | 148.1 | 4.58 |
| stock | 2 | 7.91 | 1.8 % | 8.7 | 0.909 | 82.4 | 5.24 |
| stock | 4 | 5.21 | 5.7 % **(> 5 %)** | 6.9 | 0.755 | 54.3 | 6.31 |
| x4 | 1 | 54.72 | 0.2 % | 60.9 | 0.898 | 142.5 | 4.80 |
| x4 | 2 | 29.70 | 2.5 % | 38.9 | 0.763 | 77.3 | 5.66 |
| x4 | 4 | 19.17 | 2.4 % | 30.8 | 0.622 | 49.9 | 6.42 |
| x16 | 1 | 223.77 | 0.3 % | 245.9 | 0.910 | 145.7 | 4.76 |
| x16 | 2 | 130.29 | 1.2 % | 157.4 | 0.828 | 84.8 | 5.03 |
| x16 | 4 | 88.85 | 0.8 % | 115.1 | 0.772 | 57.8 | 5.52 |

**Observations.**
- Every point is faster than predicted except stock np 1 (+4 %). The headline x16 np 4 is 23 % / 24 % below the prediction and
  outside its ±10 % band.
- The per-cell basis mapped v6's per-cell cost (on v6's picks, 2x1x2 at np 4, Ny 76) onto the new sizes. v7 picks 1x1x4 z-slabs
  (full-length x rows) and has Ny 50. The prediction did not model either change. The prediction is reported as a miss.
- **d1 stock np 4 fails the 5 % spread rule (5.7 %).** The repeats sit on two levels: 5.024, 5.048, then 5.282, 5.323, 5.213 ms.
  Each run is about 9 s (1750 steps), just under the harness's ≥ 10 s aim, because ours is faster than predicted. With this point the
  card's perf gate FAILS. How that is handled is decided with orch BEFORE any re-time (A-036 notes).

**Files.**
- `perf-*-m40x50x48-mgf2m7/ours-*/record/` (record.json, bindings, clocks), `runs/` (run.json, log.txt);
- `ofctl-{pre,post}/record/`, `ofctl-verdict.txt`;
- `perf.txt`, `commit.txt`, and the job log.
