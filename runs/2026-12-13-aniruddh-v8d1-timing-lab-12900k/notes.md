# v8 D1+recip candidate timing on `aniruddh-lab-12900k` (job 424): ours on 60x50x48 boxes with `momentum.reciprocal` on

**Question.** Our solver's time per step for the v8 candidate scorecard (O-020 D1 + A-049; Aniruddh's REPLACE via orch 17:19 UTC 13 Dec),
as pre-registered in `prereg-v8d1.md` (sent to orch 17:26 UTC, OK'd 17:37 UTC). This is a timing record, not a speedup claim: a speedup is quoted
only from the scorecard `scorecard-v8-candidate-D1-recip`.

**Setup.**
- Build: d8b53e4 (`aniruddh/v8-d1-preview` = main 505b3bc + A-049 3ce2381), `build-perf-v8d1`, `-Werror`, ctest 12/12. Main after #151's squash
  merge (2f7d2f5; main 7a16b0f at the card) has `solvers/ bench/ cases/` equal to d8b53e4's.
- Harness: main's `bench/perf_channel395.sh`, `MESH=60x50x48 DIMS=auto OURS_ONLY=1 VARIANT=mgf2m7rcp`, `OURS_STEPS` stock=1167 x4=357 x16=173 (pre-registered: v7's cell-steps per run), COOL_C 50,
  5 repeats, P-cores 0–3, laminar start. RECORD from the laptop (the labs have no coord checkout); hostnames redacted.
- Keys: `poisson.solver=mg`, `mg_guess=zero`, `mg_tol=0`, `mg_max_cycles=2`, `mg_precision=mixed`, **`momentum.reciprocal=true`**, `time.cfl=1.0` (default), `run.grid_alpha_s=5e-7`, `run.grid_beta_s_per_byte=4.7e-10`.
- Step 0 (before timing): step0 mpi per rank per step (30 steps): Allreduce 7.6, Barrier 0.0, Bcast 0.2, Gather 9.1, Irecv 453.5, Isend 453.5, Scatter 9.1, Waitall 224.7; all-to-all calls 0
STEP0 ALLTOALL NONE

**Results** (time per step from the solver's `step` timer, warm-up excluded):

| size | np | median ms/step | spread % | repeats | run wall s | process grid |
|---|---|---|---|---|---|---|
| stock | 1 | 13.317 | 0.51 | 5 | 15.5–15.6 | 1x1x1 |
| stock | 2 | 7.593 | 6.98 | 5 | 8.8–9.4 | 1x1x2 |
| stock | 4 | 5.015 | 6.49 | 5 | 5.6–6.0 | 1x1x4 |
| x4 | 1 | 54.010 | 1.19 | 5 | 19.3–19.5 | 1x1x1 |
| x4 | 2 | 32.123 | 4.78 | 5 | 11.2–11.8 | 1x1x2 |
| x4 | 4 | 23.440 | 1.58 | 5 | 8.3–8.5 | 1x1x4 |
| x16 | 1 | 222.882 | 0.49 | 5 | 38.7–38.9 | 1x1x1 |
| x16 | 2 | 145.836 | 2.29 | 5 | 25.2–25.8 | 1x1x2 |
| x16 | 4 | 114.991 | 0.69 | 5 | 20.0–20.1 | 1x1x4 |

**pimpleFoam control** (x16 np 4, 3 runs before and 3 after ours' series, against v6's series value): control runs [0.9605, 0.9626, 0.9632, 0.9621, 0.9621, 0.9632] median 0.96237 s/step vs series 0.96316: -0.08 % -> SERIES STANDS

**Machine state** (harness `state.txt`):
- ours-stock-start 2026-12-13T17:32:42Z: package 44 °C, throttle count 246380
- ours-stock-end 2026-12-13T17:35:15Z: package 75 °C, throttle count 254548
- ours-x4-start 2026-12-13T17:35:26Z: package 50 °C, throttle count 254633
- ours-x4-end 2026-12-13T17:38:45Z: package 74 °C, throttle count 254944
- ours-x16-start 2026-12-13T17:38:59Z: package 48 °C, throttle count 255089
- ours-x16-end 2026-12-13T17:46:02Z: package 73 °C, throttle count 259446

**Note.** Stock np 2 (7.0 %) and np 4 (6.5 %) exceed the spec's 5 % spread rule: short runs (5.6–9.4 s) and package throttling during the stock series. Re-timed once under a rule fixed before it ran: `v8d1-retime-lab-12900k`.
