# v8 D1+recip candidate timing on `aniruddh-lab-12900k-4` (job 425): ours on 60x50x48 boxes with `momentum.reciprocal` on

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
| stock | 1 | 13.319 | 0.80 | 5 | 15.5–15.6 | 1x1x1 |
| stock | 2 | 7.316 | 4.51 | 5 | 8.5–8.9 | 1x1x2 |
| stock | 4 | 4.369 | 7.27 | 5 | 5.0–5.4 | 1x1x4 |
| x4 | 1 | 53.628 | 0.93 | 5 | 19.2–19.3 | 1x1x1 |
| x4 | 2 | 30.801 | 3.79 | 5 | 11.0–11.4 | 1x1x2 |
| x4 | 4 | 22.430 | 1.79 | 5 | 8.0–8.1 | 1x1x4 |
| x16 | 1 | 222.862 | 0.53 | 5 | 38.6–38.8 | 1x1x1 |
| x16 | 2 | 143.969 | 0.42 | 5 | 25.0–25.1 | 1x1x2 |
| x16 | 4 | 113.204 | 0.48 | 5 | 19.6–19.7 | 1x1x4 |

**pimpleFoam control** (x16 np 4, 3 runs before and 3 after ours' series, against v6's series value): control runs [0.9568, 0.9563, 0.9584, 0.9579, 0.9568, 0.9611] median 0.95737 s/step vs series 0.95684: +0.06 % -> SERIES STANDS

**Machine state** (harness `state.txt`):
- ours-stock-start 2026-12-13T17:32:37Z: package 40 °C, throttle count 7
- ours-stock-end 2026-12-13T17:35:06Z: package 53 °C, throttle count 7
- ours-x4-start 2026-12-13T17:35:17Z: package 44 °C, throttle count 7
- ours-x4-end 2026-12-13T17:38:31Z: package 55 °C, throttle count 7
- ours-x16-start 2026-12-13T17:38:45Z: package 45 °C, throttle count 7
- ours-x16-end 2026-12-13T17:45:44Z: package 57 °C, throttle count 7

**Note.** Stock np 4 (7.3 %, bimodal: repeats 1–3 at 4.28–4.37 ms, 4–5 at 4.59–4.60 ms; no throttling) exceeds the spec's 5 % spread rule; runs 5.0 s. Re-timed once under a rule fixed before it ran: `v8d1-retime-lab-12900k-4`.
