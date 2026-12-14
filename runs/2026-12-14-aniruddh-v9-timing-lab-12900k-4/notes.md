# v9 timing on `aniruddh-lab-12900k-4` (job 486): ours on 60x50x48 boxes (D1) with the merged levers

**Question.** This is our solver's time per step for scorecard v9, `scorecard-v9-d1-levers-ofhyg`. Aniruddh asked for the card via orch at 04:11 UTC on 14 Dec. It is pre-registered in `results/v9/prereg-v9-timing.md`, which was sent to orch before any result and OK'd at 04:47 UTC.

This is a timing record, not a speedup claim. A speedup is quoted only from the scorecard.

**Setup.**
- **Build.** c87748cd (v9 preview: main 7b08f1a2 + #168 + #170 + #175). Tree rule: PASS, since main 33c18d0b's `solvers/` equals it. ctest passed (`job/ctest.log`).
- **Harness.** main's `bench/perf_channel395.sh` with:
  - `MESH=60x50x48 DIMS=auto OURS_ONLY=1 VARIANT=mgf2m7v9`;
  - `OURS_STEPS` stock=2334, x4=540, x16=173;
  - COOL_C 50, 5 repeats, P-cores 0–3, laminar start.
  - The record was made from the laptop (the labs have no coord checkout), with hostnames redacted.
- **Keys.**
  - `poisson.solver=mg`, `mg_guess=zero`, `mg_tol=0`, `mg_max_cycles=2`, `mg_precision=mixed`.
  - `momentum.reciprocal`, `projection.reciprocal`, `momentum.tendency_fp32` and `momentum.fused_stage` all true.
  - `time.cfl=1.0`; node alpha/beta for the grid pick.
- **Step 0:** `--mpicount` at x16 np 4 shows no all-to-all calls (`job/step0-mpi.txt`).

**Results.** Time per step comes from the solver's `step` timer, with warm-up excluded.

| size | np | median ms/step | spread % | repeats | run wall s | process grid |
|---|---|---|---|---|---|---|
| stock | 1 | 12.649 | 0.95 | 5 | 29.4–29.7 | 1x1x1 |
| stock | 2 | 6.869 | 1.46 | 5 | 16.0–16.2 | 1x1x2 |
| stock | 4 | 4.352 | **6.02** | 5 | 9.6–10.2 | 1x1x4 |
| x4 | 1 | 49.120 | 0.48 | 5 | 26.5–26.6 | 1x1x1 |
| x4 | 2 | 27.897 | 0.75 | 5 | 15.0–15.2 | 1x1x2 |
| x4 | 4 | 18.787 | 1.80 | 5 | 10.0–10.2 | 1x1x4 |
| x16 | 1 | 205.062 | 0.42 | 5 | 35.6–35.8 | 1x1x1 |
| x16 | 2 | 125.179 | 0.24 | 5 | 21.7–21.8 | 1x1x2 |
| x16 | 4 | 93.302 | 0.63 | 5 | 16.2–16.3 | 1x1x4 |

- **Stock np 4 spread.** The five runs were 4.0942 / 4.3014 / 4.3567 / 4.3523 / 4.3545 ms. The 6.02 % spread fails the spec's 5 %.
  - This triggered the ONE pre-registered stock re-time (rule sent to orch, OK'd at 05:32 UTC): record `v9-retime-lab-12900k-4`, job 492.
  - **The card scores the re-time's stock series.** This stock series stays a record but is not scored.
- **pimpleFoam control.** Fair timing at x16 np 4, 3 runs before ours and 3 after, against the series of `item1-ofhyg-retime-m4`. Control runs [0.9174, 0.9158, 0.9163, 0.9179, 0.9163, 0.9168]: median 0.91658 s/step against the series' 0.91263, +0.43 %, so the series stands.

**Machine state** (harness `state.txt`; package throttle count 13 throughout):
- stock: 37 → 53 °C
- x4: 44 → 55 °C
- x16: 45 → 56 °C
