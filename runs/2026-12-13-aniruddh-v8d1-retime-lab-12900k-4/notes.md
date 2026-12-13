# v8 D1+recip candidate: the ONE stock re-time on `aniruddh-lab-12900k-4` (job 432): ours on 60x50x48 boxes with `momentum.reciprocal` on

**Question.** Our solver's time per step for the v8 candidate scorecard (O-020 D1 + A-049; Aniruddh's REPLACE via orch 17:19 UTC 13 Dec),
as pre-registered in `prereg-v8d1.md` (sent to orch 17:26 UTC, OK'd 17:37 UTC). This is a timing record, not a speedup claim: a speedup is quoted
only from the scorecard `scorecard-v8-candidate-D1-recip`.

**Setup.**
- Build: d8b53e4 (`aniruddh/v8-d1-preview` = main 505b3bc + A-049 3ce2381), `build-perf-v8d1`, `-Werror`, ctest 12/12. Main after #151's squash
  merge (2f7d2f5; main 7a16b0f at the card) has `solvers/ bench/ cases/` equal to d8b53e4's.
- Harness: main's `bench/perf_channel395.sh`, `MESH=60x50x48 DIMS=auto OURS_ONLY=1 VARIANT=mgf2m7rcpr`, `OURS_STEPS` stock=2334 (the ONE re-time: 2 × 1167; rule sent to orch 17:52 UTC, OK'd 17:58 UTC, before it ran), COOL_C 50,
  5 repeats, P-cores 0–3, laminar start. RECORD from the laptop (the labs have no coord checkout); hostnames redacted.
- Keys: `poisson.solver=mg`, `mg_guess=zero`, `mg_tol=0`, `mg_max_cycles=2`, `mg_precision=mixed`, **`momentum.reciprocal=true`**, `time.cfl=1.0` (default), `run.grid_alpha_s=5e-7`, `run.grid_beta_s_per_byte=4.7e-10`.


**Results** (time per step from the solver's `step` timer, warm-up excluded):

| size | np | median ms/step | spread % | repeats | run wall s | process grid |
|---|---|---|---|---|---|---|
| stock | 1 | 13.316 | 0.59 | 5 | 31.0–31.1 | 1x1x1 |
| stock | 2 | 7.262 | 0.66 | 5 | 16.9–17.0 | 1x1x2 |
| stock | 4 | 4.350 | 2.52 | 5 | 10.1–10.4 | 1x1x4 |

**pimpleFoam control** (x16 np 4, 3 runs before and 3 after ours' series, against v6's series value): control runs [0.9568, 0.9558, 0.9568, 0.9579, 0.9563, 0.9574] median 0.95684 s/step vs series 0.95684: +0.00 % -> SERIES STANDS

**Machine state** (harness `state.txt`):
- ours-stock-start 2026-12-13T18:03:22Z: package 39 °C, throttle count 7
- ours-stock-end 2026-12-13T18:08:15Z: package 59 °C, throttle count 7

**Rule (fixed before it ran):** every re-timed stock point on both machines ≤ 5 % with 5 repeats → the re-timed stock series replace both machines' whole stock series in the card; otherwise the card is NOT CLAIMABLE as measured, with no further re-time. **Outcome: passed on both machines.** Jobs 429/430 (queued 17:59 UTC) stopped at the tree check before any run (a short-sha length bug in the check); this ran as 431/432 at 18:00 UTC.
