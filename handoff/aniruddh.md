_Updated: 2026-12-12 (aniruddh)_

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

## Next (in order)
1. **A-009 accuracy part** (busy machine is fine): pimpleFoam Δt 0.3 / 0.4 from the consistent start (`run_accuracy.sh` with
   `FOAM_SET`, `T_HALF=500`). Criterion (orch, symmetric with A-006): the largest Δt within its own 2σ of `o007-of-consistent`. The
   bar stays from stock Δt 0.2. Needed before T-018.
2. **A-002** + orch's rule-10 follow-up: `poisson.fftw_plan = estimate|measure|patient` (+ `poisson.fftw_wisdom`); default estimate for
   ctest. Time estimate vs measure on a QUIET machine.
3. A-003 / A-005 need a quiet machine (`/proc/loadavg` < 1).

## Things to know
- Our solver: Re_τ ≈ 390 on the stock mesh, but w′ fails the bar there. 40×50×60 passes everything (`a008-z2`) and is the likely
  scorecard mesh. On it, use time.cfl=1.0, not Δt 0.3.
- pimpleFoam baseline Re_τ 345.06 (`o007-of-consistent`) is real: its base discretisation, not our set-up (O-007 report).
- Helpers (gitignored): `results/mkrec.py` (validation run records; env now from run.json), `results/a006/judge.py` (2σ vs a
  reference).
- ESCALATE open: a human must add `python3 cases/channel395/openfoam/to_profile.py --self-test` to ci.yml (token lacks workflow scope).
- Bash pitfall: never edit a script while bash runs it (run_accuracy.sh is now wrapped in main()).
