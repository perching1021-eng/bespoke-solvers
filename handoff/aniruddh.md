_Updated: 2026-12-11 19:10 UTC (aniruddh)_

## Now
- **A-007 in review: PR #18** (CFL-adaptive Δt + time-weighted stats). Adopted rule: `--set time.cfl=1.0`, checked every step, for
  scorecard and hold-out runs (DECISION). 1.0 = Δt 0.3 accuracy at mean Δt 0.295 (`a007-cfl1-0`); 1.2 fails U⁺ (`a007-cfl1-2`).
  Compiled default stays `time.cfl=0` (fixed Δt, bitwise unchanged). Worktree `results/wt-main` is on this branch, build dir
  `results/build-a006` (configured `-DCH395_WARNINGS_AS_ERRORS=ON`).
- **PR #16 (ADR-0003 + ADR-0004 amendment)** awaits orch's approval. Updated: Re_τ vs nominal 395 (as compare.py/spec/score.py), bar
  quoted with σ_OF, Δt rule fixed before scoring and converged (A-006 test). After approval: a separate bench/eval PR to fill
  `min_avg_window_eddy_turnovers` = 15 in spec.json (needs orch).
- Merged today: #13 (A-006), #15 (O-007 + T-004 report), #17 (orch's O-012 cards).
- Asked orch to set done: A-001, O-011, A-006, O-007 (collab.py refuses owner sign-off).

## Background jobs (chained; check `tail results/*/run*.log`)
1. O-001 590 hold-out: PID 925458, `results/o001/run590.sh` -> `results/o001/s1` (laminar -> t~1360) then `s2` (stats 2000 units).
   Grid 60x76x90, Ubulk 0.21907. In stage 1, Re_tau sat at ~630-640 (DNS 587): watch whether s2 confirms an ~8 % excess.
   Then: `compare.py --ref cases/channel395/reference/data-590 --re-target 590 --halves`, record via `results/mkrec.py`, link on PR #19.
2. A-009 (waits for 1): PID 926059 -> `results/a009/run.sh`: pimpleFoam DT 0.3 / 0.4, T_HALF=600, runs/a009-dt03, a009-dt04.
   Process like `results/o007/process_variant.sh` but with windows (600,1200], (1200,1800]; judge vs o007-of-consistent within 2 sigma.
3. T-017 (waits for 2): PID 928925 -> `results/t017/run.sh`: stock and 40x50x60 with time.cfl=1.0, 2000-unit windows.
   Then write `docs/reports/v0-accuracy.md` (side by side with OpenFOAM, the ADR-0003 bar with sigma, the 590 hold-out).

## Open PRs (mine): #16 ADR (needs orch), #18 A-007, #19 O-001, #20 A-002 code part (all code: orch reviews/merges)

## Next (in order)
1. Process the three background results above (O-001 590 record, A-009 verdict, T-017 report).
2. A-002 rest (QUIET machine): estimate vs measure timing, halo cost, Poisson timing vs N. OMP_NUM_THREADS x ranks <= 12 cores!
3. Sprint (O-014): Sun 13 = T-018 benchmark recipe (x16 size, >= 5 repeats, 1/2/4 ranks, both laptops); Mon 14 = score.py scorecard.

## Things to know
- Our solver: Re_τ ≈ 390 on the stock mesh, but w′ fails the bar there. 40×50×60 passes everything (`a008-z2`) and is the likely
  scorecard mesh. On it, use time.cfl=1.0, not Δt 0.3.
- pimpleFoam baseline Re_τ 345.06 (`o007-of-consistent`) is real: its base discretisation, not our set-up (O-007 report).
- Helpers (gitignored): `results/mkrec.py` (validation run records; env now from run.json), `results/a006/judge.py` (2σ vs a
  reference).
- ESCALATE open: a human must add `python3 cases/channel395/openfoam/to_profile.py --self-test` to ci.yml (token lacks workflow scope).
- Bash pitfall: never edit a script while bash runs it (run_accuracy.sh is now wrapped in main()).
