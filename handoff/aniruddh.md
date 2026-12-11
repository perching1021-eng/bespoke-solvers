_Updated: 2026-12-11 19:47 UTC (aniruddh)_

## Now
- **Results tonight:**
  - T-017: 40×50×60 with `time.cfl=1.0` passes the ADR-0003 bar (`t017-z2-cfl10`).
  - The 590 hold-out (60×76×90 from `cases/channel395/grid_policy.py`) passes (`o001-ours-590`, Re_τ 631.1).
  - Stock 40×50×30 fails w′ only.
  - Report: PR #21 (docs, auto-merge).
  - **Scorecard mesh = 40×50×60, time rule = `time.cfl=1.0`.**
- `time.cfl=1.0` is converged on both meshes (`a007-cfl1-0`, `t017-z2-dt015`). On 40×50×60, Δt 0.2 was the outlier, so "Δt 0.3 fails
  on z2" was a false alarm of the two-halves σ. Corrected on PR #18.
- **A-009 running** (`results/a009/run.log`, waiter PID 929234 → `results/a009/run.sh`): pimpleFoam DT 0.3 then 0.4, T_HALF=600, until
  ~20:15 UTC. Then run `bash results/a009/process.sh` (profiles, Re_τ, judge vs `o007/consistent-prof` and `v-dt01-prof`).
  - Criterion: the largest Δt within its own 2σ of Δt 0.2. Beware the two-halves σ false alarms: also compare Re_τ with batch means.
  - Make run records (`results/mkrec.py`), add a table to `docs/reports/openfoam-baseline-scrutiny.md` (docs PR), and set A-009 to
    review.
- Open PRs (orch reviews/merges code): #16 ADR-0003/0004 (needs approval), #18 A-007, #19 O-001, #20 A-002 code part, #21 T-017 report
  (docs, auto).
- Tasks of mine in review: A-007, O-001, T-017 (plus A-006, O-007, A-001, O-011 waiting for orch to set done). Claimed: A-002 (timing
  part left), A-009.

## Next (in order)
1. Finish A-009 (above).
2. A-002 rest on a QUIET machine (load < 1): estimate vs measure FFTW timing, halo cost, Poisson timing vs N. Set OMP_NUM_THREADS so
   that ranks × threads ≤ 12 (nproc 12!).
3. Sprint O-014: T-018 benchmark recipe (x16 = box replicated 4×4 in x, z: OpenFOAM 160×50×120 stock-equivalent vs ours 160×50×240 for
   the 40×50×60 accuracy; ≥ 5 repeats, spread ≤ 5 %, 1/2/4 ranks, 2 machines), then `bench/score.py`.
4. After PR #16 is approved: a bench/eval PR filling `min_avg_window_eddy_turnovers` = 15 (needs orch).

## Things to know
- nproc = 12. Earlier 2-rank runs used 12 threads/rank (oversubscribed): those ms/step are not performance numbers.
- Background chaining: wait on `pgrep -f '^bash <script>'`, not `$!`. Source `~/OpenFOAM/OpenFOAM-v2606/etc/bashrc` inside
  OpenFOAM scripts.
- Helpers (gitignored):
  - `results/mkrec.py` (now `--ref/--re-target`; env from run.json);
  - `results/a006/judge.py` (2σ vs a reference);
  - `results/t017/table.py` (ADR-0003 verdict rows).
- The tutorial case runs 3.0 % below the DNS flow rate: the expected Re_τ is ≈ 382, not 392 (estimate; `cases/channel395/README.md`).
- ESCALATE open: CI should run `to_profile.py --self-test`, `grid_policy.py --self-test` and `compare.py --self-test-real` (590/180);
  the token lacks the workflow scope.
