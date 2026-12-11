_Updated: 2026-12-11 17:45 UTC (interactive /work session)_

## Merged today
- PR #6 (O-006) merged with orch's relayed review and the wording fix (u_tau_wall = the viscous part, not "biased low"). O-006 and T-016 are done.
- PR #11: orch's rule 10 (optimise for the target cluster). PR #12: scouting slice 3 (time stepping).

## In review
- **PR #13 (A-006, code; orch reviews):** default Δt 0.2 → 0.3.
  - Sweep from the developed field: Δt 0.3 (max CFL 1.23) matches 0.2 within 2σ (Re_τ 390.7 vs 390.6).
  - Δt 0.4 gives Re_τ −1 %; Δt 0.5 gives −2 %, with v′ worse. All runs stable.
  - Run records `a006-dt0-3`, `-4`, `-5`.
- **PR #7 (T-002):** waiting on orch.
- **A-001:** waiting on orch's post-merge review.

## Now: O-007 (branch `aniruddh/O-007-of-baseline`, pushed: run_accuracy.sh, to_profile.py, forcing_retau.py; report draft uncommitted)
- **Report draft:** `docs/reports/openfoam-baseline-scrutiny.md`, in the main checkout (untracked). Fill the PLACEHOLDER-* sections.
- **Wall-stress diagnostic (done):**
  - pimpleFoam's force u_τ and viscous wall-gradient u_τ agree to 1.3e-4 on (1500, 3000]; ν_t/ν at the wall is 1.7e-4.
  - So the low Re_τ is bulk numerics, not the SGS at the wall.
  - Re_τ on (1500, 3000] = 344.8: `results/o007/consistent-h1only/profile.csv`.
- **FAILED + rerun:**
  - run_accuracy.sh was edited while the consistent run ran. Bash resumed at a stale offset and re-ran pimpleFoam from t = 0, which
    overwrote `log.pimpleFoam`.
  - The first run's reconstructed fields are saved in `results/o007/consistent-run1/{1500,3000,4500}`.
  - The rerun (PID 889845 → pimpleFoam 898455) should reproduce them bitwise. Check: `cmp` its reconstructed 4500/UMean against run1.
  - Then: `forcing_retau.py LOG --window 300 --from 1500`, and `to_profile.py CASE --start 1500 --times 3000 4500 -o results/o007/consistent-prof`.
  - The script is now wrapped in `main()` (commit 7ee1976), so edits during a run are safe.
  - Background waiter bshj5fjz2 waits for "run_accuracy: done" in `results/o007/consistent.out`.
- **Variants:**
  - `o007-v-dt01` (PID 892171) runs first.
  - Then `results/o007/chain2.sh` (PID 892803) runs `v-noddtcorr`, `v-tight` and `v-nosgs`. Each has T_HALF = 500, so the windows are
    (500, 1000] and (1000, 1500]. Use `to_profile.py --start 500 --times 1000 1500`.
- **Run records:**
  - Use the helper `results/mkrec.py` (compare.py --halves → record dir), then `collab.py run add DIR --slug ...`.
  - Done so far: `o007-ours-nosgs` (Re_τ 398.3; WALE lowers ours by ~2 %).
- **Then:**
  - commit the report on the O-007 branch;
  - open the PR (base main; it contains the T-002 commits until PR #7 merges);
  - set O-007 to review and message orch.
  - Split the "tuned OpenFOAM" variant (larger Δt, fewer correctors; needs quiet-machine timing) into its own task.

## Gate risk found (tell T-004)
- pimpleFoam has ε_w′ = 0.148 on its first steady half; ours is 0.20–0.21. So we would fail ADR-0007 on w′⁺.
- In dimensional units the two codes' w′ are close. pimpleFoam's 12 % low u_τ inflates its plus values.
- **A-008 (claimed, running, PID 901721):** our solver on 40x50x60 and 80x50x60, laminar + noise, Δt 0.3, 13333 steps, stats from step
  5000. Outputs `results/a008/{z2,x2z2}`.
- Check that the transient is over (u_τ in the log), then judge against the bar.

## Next
1. Finish O-007.
2. A-008 result.
3. T-004 (error table and bar).
4. A-007 (CFL-adaptive Δt, created).
5. O-011 slice 4 (formulation).
6. A-003 / A-002 when `/proc/loadavg` < 1.

## Machine facts (full: bench/machines/aniruddh-laptop.md)
- Never edit a script that a running bash is executing. Replace it atomically (write a temp file, then `mv`), or keep the body in a
  function.
- Two concurrent pinned mpiruns stack on the same cores: use `--bind-to none` for the second.
- OpenFOAM v2606: `source /home/bespoke/OpenFOAM/OpenFOAM-v2606/etc/bashrc`. `foamDictionary` regex keys need quotes.
- `results/build-main` + `results/wt-main` hold a worktree of main, used for clean builds and PR branches (currently on `aniruddh/A-006-dt`).
