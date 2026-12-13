# A-036 scorecard v7 timing on `aniruddh-lab-12900k-4` (lab-4 job 188): ours on 40x50x48 boxes, stock / x4 / x16 at np 1, 2, 4

**Question.** Our solver's time per step on scorecard v7's box mesh, as pre-registered in A-036 (approved by orch 09:11 UTC; step 0
`a036-v7-step0-lab-12900k` verified by orch 10:34 UTC).

**Setup.**
- Build: main 3b9111d (`results/wt-a037b`), `solvers/` == 75d812b, `build-perf-a037`.
- Harness: v6's, `MESH=40x50x48 DIMS=auto OURS_ONLY=1 VARIANT=mgf2m7 OURS_STEPS="stock=1750 x4=535 x16=260"`.
- Keys: `poisson.solver=mg`, `mg_guess=zero`, `mg_tol=0`, `mg_max_cycles=2`, `mg_precision=mixed`, `time.cfl=1.0`,
  `run.grid_alpha_s=5e-7`, `run.grid_beta_s_per_byte=4.7e-10`.
- 5 repeats, pinned, laminar start, 2026-12-13 10:38-10:58 UTC.
- Picks (auto): 1x1x1 / 1x1x2 / 1x1x4 at every size, as step 0.

**pimpleFoam control (pre-registered):** control runs [0.9589, 0.9584, 0.9579, 0.9595, 0.9579, 0.9663] median 0.95868 s/step vs series 0.95684: +0.19 % -> SERIES STANDS

**Result** (ms per step; prediction from A-036's pre-registration, `results/a037/v7_predict.py`):

| size | np | median | spread | predicted | measured / predicted | ns per cell-step | v6 step / v7 step |
|---|---|---|---|---|---|---|---|
| stock | 1 | 14.22 | 0.6 % | 13.7 | 1.038 | 148.1 | 4.58 |
| stock | 2 | 7.84 | 0.6 % | 8.7 | 0.901 | 81.7 | 5.27 |
| stock | 4 | 4.64 | 2.9 % | 6.6 | 0.703 | 48.3 | 6.73 |
| x4 | 1 | 54.75 | 0.4 % | 60.9 | 0.899 | 142.6 | 4.80 |
| x4 | 2 | 29.41 | 0.3 % | 38.6 | 0.762 | 76.6 | 5.71 |
| x4 | 4 | 17.74 | 1.8 % | 29.2 | 0.608 | 46.2 | 6.72 |
| x16 | 1 | 223.88 | 0.4 % | 246.1 | 0.910 | 145.8 | 4.75 |
| x16 | 2 | 129.38 | 0.2 % | 157.1 | 0.824 | 84.2 | 5.06 |
| x16 | 4 | 85.25 | 0.6 % | 111.5 | 0.765 | 55.5 | 5.58 |

**Observations.**
- Every point is faster than predicted except stock np 1 (+4 %). The headline x16 np 4 is 23 % / 24 % below the prediction and
  outside its ±10 % band.
- The per-cell basis mapped v6's per-cell cost (on v6's picks, 2x1x2 at np 4, Ny 76) onto the new sizes. v7 picks 1x1x4 z-slabs
  (full-length x rows) and has Ny 50. The prediction did not model either change. The prediction is reported as a miss.
- All 9 points pass the spread rule (largest: stock np 4, 2.9 %).

**Files.**
- `perf-*-m40x50x48-mgf2m7/ours-*/record/` (record.json, bindings, clocks), `runs/` (run.json, log.txt);
- `ofctl-{pre,post}/record/`, `ofctl-verdict.txt`;
- `perf.txt`, `commit.txt`, and the job log.
