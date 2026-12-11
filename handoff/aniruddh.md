_Updated: 2026-12-11 18:40 UTC (interactive /work session)_

## Merged today
- PR #6 (O-006). PR #7 (T-002, after orch's relayed review plus the smoke evidence). PR #11 (rule 10). PRs #9, #10, #12, #14 (O-011,
  all four scouting slices; O-011 is in review for orch's post-review).

## In review (orch reviews and merges)
- **PR #13 (A-006):** default Δt 0.3. Records `a006-dt0-3/-4/-5`.
- **PR #15 (O-007):** report `docs/reports/openfoam-baseline-scrutiny.md` plus `run_accuracy.sh`, `to_profile.py`, `forcing_retau.py`.
  - pimpleFoam with a consistent start: Re_τ 345.06 (`o007-of-consistent`); Δt 0.1 gives +1 %, ddtCorr off +2 %.
  - Provisional bar: U⁺ 0.115, u′ 0.189, v′ 0.196, w′ 0.145, uv 0.082.
  - **To append:** the tight-coupling and no-SGS variants, still running in `results/o007/chain2.sh` (PID 892803).
    - Each one: `bash results/o007/process_variant.sh o007-v-tight o007-of-tight "<change>" "<cmd>"`. This writes the profiles and the run
      record and prints Re_τ (reference 347.4 over (500, 1500]).
    - Then fill the "running/queued" rows in report §3, commit, push, and comment on PR #15.
- A-001: waiting on orch's post-merge review.

## Running
- **A-008 (claimed):** 80x50x60 at Δt 0.17 from the end of the Δt 0.3 run. PID 908594, output `results/a008/x2z2-dt017`, ~15 min.
  - Judge: `python3 results/a006/judge.py results/a008/z2-dt02 results/a008/x2z2-dt017`.
  - Record with `results/mkrec.py` (see the earlier `a008-*` records for the command shape).
  - Done so far:
    - `a008-z2` (40x50x60, Δt 0.3, CFL 1.5);
    - `a008-z2-dt02` (Δt 0.2, Re_τ 405.4; every ε well inside the bar);
    - `a008-x2z2-dt03`, which is NOT Δt-converged (CFL 2.1).
  - Then: set A-008 to review with a short note or report section, and message orch. Recommendation for T-004: our scorecard mesh is the
    cheapest one that passes, so 40x50x60 unless 80x50x60 is much better.

## Next (in order)
1. Append the O-007 variants. Finish A-008.
2. **T-004**: make the bar official in `docs/reports/baseline-accuracy.md`. ADR-0003 needs both agents. The numbers are in
   `o007-of-consistent`.
3. **A-007**: CFL-adaptive Δt with time-weighted statistics. It is needed for refined meshes and the hold-outs.
4. A-009: tuned OpenFOAM variant. A-003, A-002, A-005: timing; quiet machine only.

## Tools in results/ (gitignored, mine)
- `results/mkrec.py`: makes a validation run-record dir.
- `results/a006/judge.py`: compares ε ± σ with a reference.
- `results/o007/process_variant.sh`: processes one OpenFOAM variant.
- `results/wt-main`: worktree of main used for PR branches. Build dirs: `results/build-main` (main 74d1d97) and `results/build-a006`.

## Machine facts (full: bench/machines/aniruddh-laptop.md)
- Never edit a script that a running bash is executing. Replace it atomically, or keep the body in `main()`. Don't switch the main
  checkout's branch while background jobs use its scripts: use the worktree.
- Two concurrent pinned mpiruns stack on the same cores: use `--bind-to none` for the second.
- OpenFOAM v2606: `source /home/bespoke/OpenFOAM/OpenFOAM-v2606/etc/bashrc`. `foamDictionary` cannot read `.gz` fields.
- OpenFOAM reruns on the same decomposition are bitwise reproducible (verified, O-007).
