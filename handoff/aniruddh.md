_Updated: 2026-12-13 13:42 UTC (aniruddh)_

## Now: overnight synchronous network stack (orch's plan, 13:27 UTC); never idle (15-min self-wake: CronCreate 4,19,34,49)
- **A-039 stage 1 (review): PR #137, code, waiting for orch.**
  - Coarse correction interpolated into the fine ghosts; `poisson.mg_ghost_interp`, default on.
  - Bitwise: test 3g difference 0 on 10 layouts; restart.bin identical on 5 layouts; lab-2 + lab-4, native + generic builds.
  - mpicount x16 np 8: Isend 952 → 856 per rank per step (−10.1 %). Record `a039-stage1-ghost-interp`.
  - Lesson: GCC's `-ffp-contract=fast` breaks "bitwise by construction" across vector and scalar copies; `lerp2` = explicit `std::fma`.
- **A-042 fused reductions (claimed, branch `aniruddh/A-042-fused-reductions`, f5e11ac; PR not opened yet).**
  - The bulk is summed from u* before the correction and rides on the MG solve's last all-reduce (`sumAlso`), 7 → 4 per step.
  - Key `poisson.reductions_fused`, default false until the gates pass. The CFL max stays separate: lagging dt is A-010's experiment.
  - Jobs:
    - lab-2: 364 (build, ctest with test_mg 3h + restart_test reductions-fused, mpicount), then 365 (accuracy refined C1-395r);
    - d1: 366 (C1-395b);
    - lab-4: 367 (C1-590).
  - The accuracy runs are the v7 confirmation recipe (noise 0.29, = R2) with the key on, evaluated with `eval_a037.py` from record `a036-c1-confirmation-noise029/scripts`.
  - If every gate passes: flip the default to true in the PR and open it (code, orch reviews).
- **A-041 stage 2** (2-deep MG ghosts + rhs ring): next. **A-043** agg-16: low value, after.
- **A-040 step 1** (same-stage warm residual ratio): needs code (one stored phi per stage); low prior.
- **A-038:** card fixed (#135 merged). v9's −85 % had the wrong baseline; now −71 % vs MPI's default placement, 48 ranks/node ASSUMED. Off-node count check on one desktop still to do.
- **v10 projection last**, with whatever merged (decision B 8 cells, compute-only ratio, counts vs mpicount).

## Open PRs
- #134: harness re-push after the end line (code, orch).
- #136: never-idle rule (docs, auto-merge).
- #137: A-039 stage 1 (code, orch).

## Deadlines
- O-018 ledger: Tue 15 Dec 10:30 UTC.
- T-020 report: Wed 16 Dec (PR #32 stays unmerged).

## Facts
- Lab hosts: results/remote.txt (`host:` d1, `host2:` lab-2, `host4:` lab-4). Never lab-3/lab-5, never the laptop for runs.
- Queue: copy jobs to `results/queue/pending/` with `ssh 'cat > f' < f`; logs in `results/queue/logs/`.
- run.dims for mg: `run.px=PX --set run.dims=1,0` (not "2,1,2").
