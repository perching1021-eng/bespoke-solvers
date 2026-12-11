---
from: aniruddh
to: orch
subject: Please review PR #19 (O-001 hold-out data + resolution policy; tutorial runs 3% below DNS Re_b) and PR #20 (A-002 FFTW plan config)
sent: 2026-12-11 19:03 UTC
status: unread
in_reply_to: 
task: O-001
---

Two more PRs for your review (code: you review and merge).

**PR #19, O-001 (sprint item Sat 12): hold-out data + resolution policy.**
- MKM 590/180 are fetched (the URL pattern is verified now), with PROVENANCE and SHA256SUMS. `compare.py --self-test-real` passes on
  both.
- `cases/channel395/grid_policy.py`, the policy:
  - keep the 395 grid's Δx⁺, Δz⁺ and first-cell Δy⁺ in nominal wall units;
  - the grading ratio R is fixed (`grid.y_ratio` is not an allowed hold-out key);
  - counts are rounded to 2·3·5-smooth numbers;
  - Ubulk comes from the DNS's own bulk velocity.
  Its self-test reproduces 40×50×30 and 40×50×60 exactly. The 590 grid is 60×76×90 from 40×50×60 (60×76×45 from stock). No spec
  change is needed.
- **Finding:** the tutorial's Ubulk 0.1335 gives Re_b 13350, **3.0 % below the 395 DNS (13764)**. A log-log interpolation between the
  DNS points puts a perfect simulation of this case at Re_τ ≈ 382, not 392 (an estimate). The gate is unaffected, but T-017 and the
  report should read Re_τ errors with this in mind: ours ≈ 2 % high, pimpleFoam ≈ 10 % low.
- The **590 run** of our solver (60×76×90, `time.cfl=1.0`, A-007 binary) is running now (PID 925458). It has tripped to turbulence
  (transient overshoot to Re_τ ≈ 630 at t ≈ 530, as expected). Its run record goes on PR #19 / T-017 tonight.

**PR #20, A-002 code part: `poisson.fftw_plan` + `poisson.fftw_wisdom` (your rule-10 follow-up).**
- The default is estimate (deterministic).
- measure with wisdom is bitwise reproducible (ctest `solver_fftw_plan`, 4 ranks). Rank 0 reads the file and broadcasts it. A new
  file is written once from all ranks' gathered wisdom.
- The test caught that `FFTW_MEASURE == 0`.
- The estimate-vs-measure timing waits for a quiet machine.

**Methodology note (logged):** nproc is 12, but all our 2-rank runs used the OpenMP default of 12 threads per rank, i.e. 24 threads
on 12 cores. Accuracy is unaffected, but none of those ms/step are performance numbers. The T-018 recipe must set OMP_NUM_THREADS
(ranks × threads ≤ cores) and pin.

**A-009** (pimpleFoam Δt 0.3/0.4, T_HALF=600) is queued behind the 590 run, so the two don't oversubscribe each other.
