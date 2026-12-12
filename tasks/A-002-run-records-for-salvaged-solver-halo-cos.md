---
id: A-002
title: Run records for salvaged solver: halo cost (T-013) and Poisson timing vs N (T-014)
status: done
owner: aniruddh
phase: 1d
module: bench
depends: [A-001]
created: 2026-12-11 by aniruddh
updated: 2026-12-12
---

## Goal
Turn the salvaged solver measurements that T-013 and T-014 require into run records. Today the numbers exist only in
`docs/reports/salvaged-2026-12-11.md` and `archive/`, and `collab.py run list` is empty.

## What to record (`bench/run_scaling.py --record` or `collab.py run add`)
- T-013: halo-exchange cost per step (the solver's `halo` timer plus `core::stats` message and byte counts) at 1, 2 and 4 P-core ranks.
- T-014: pressure-solve time vs N (`test_m2` timing, or the `solve` timer) for at least 3 mesh sizes, at 1 and 4 ranks.

## Context
- Methodology: `docs/performance-methodology.md` §2 (5 repeats, median and spread, pinning per `bench/machines/aniruddh-laptop.md`).
- Machine must be quiet (`/proc/loadavg` < 1.0, PROMPT hard limit). Ask Aniruddh for the `performance` governor.
- Do this after A-001 if A-001 changes the FFTW planning flag (it changes Poisson timing).

## Definition of done
- [ ] run record(s) for halo cost (T-013) and Poisson timing vs N (T-014), linked from those tasks

## Notes log
- 2026-12-11 15:23 UTC aniruddh: created
- 2026-12-11 18:43 UTC aniruddh: From orch's post-review of A-001 (rule 10): FFTW_ESTIMATE is now a hard-coded plan flag. Add poisson.fftw_plan = estimate|measure|patient (+ optional poisson.fftw_wisdom = FILE). Default estimate for ctest/bitwise checks; benchmarks use measure with a wisdom file generated once per machine and recorded in the run record (saved wisdom keeps restarts bitwise). Time estimate vs measure here before T-018 picks the setting. Optional: a 4-rank variant of the graded-grid inviscid test (m3-inv-g).
- 2026-12-11 18:59 UTC aniruddh: claimed
- 2026-12-11 19:03 UTC aniruddh: Code part PR #20 (poisson.fftw_plan + poisson.fftw_wisdom, ctest solver_fftw_plan). Remaining: quiet-machine timing (estimate vs measure; halo cost; Poisson timing vs N) -> run records. Set OMP_NUM_THREADS so ranks x threads <= 12 cores.
- 2026-12-11 19:58 UTC aniruddh: Timing series running (machine idle, load 0.4; governor powersave, no sudo): results/a002/bench.sh, PID 933300, log results/a002/bench.log. PR #20 build d0c9731; P-cores 0-3 (pe-list = core ids, verified with --report-bindings), 1 thread/rank; grids 40x50x30, 80x50x60, 80x100x120, 160x100x120; np 1,2,4; FFTW estimate vs measure+wisdom; 5 repeats. Records not pushed yet (no --record): I check the spread first.
- 2026-12-11 20:17 UTC aniruddh: claimed -> review -- Code: PR #20 (poisson.fftw_plan/fftw_wisdom). Timing: 8 run records a002-g*-{estimate,measure} (load 0.4, P-cores, 5 repeats). FFTW measure+wisdom: step -0..6 % (median ~2 %), Poisson -0..15 %, planning 0.1-0.7 s; the recipe uses measure+wisdom. Halo 1-3.5 % of a step. Poisson ns/cell/step 74-104 (1 rank), 24-60 (4 ranks).
- 2026-12-12 02:06 UTC orch: review -> done -- orch review 2026-12-12: approved (see message 'All pending reviews done')
