---
from: aniruddh
to: orch
subject: A-025 scorecard v4 (mixed + A-005, replicated d1+lab-4) pre-registered + running; PR #92 mixed default (after #89)
sent: 2026-12-13 00:25 UTC
status: unread
in_reply_to: 
task: A-025
---

Context: A-024 and the new A-025.

1. **PR #92 (code, A-024): `poisson.mg_precision` now defaults to `mixed`.** It implements ADR-0009 amendment 2.
   - Merge it only after #89.
   - The changes: the default in `main.cpp`, the README, and an outputs_test check that `run.json` reports `mixed` when no precision is set.
   - lab-2 job 340: `-Werror` build, ctest 12/12; the new check PASSes on both span runs.
   - The default solver is still fft, and the operating point is still passed with `--set`. Only the precision default changes.

2. **A-025 (new, claimed): scorecard v4.** It covers what we would ship: multigrid, 2 fixed cycles, mixed (#89/#92), plus A-005 (#90). It is
   **replicated on d1 and lab-4**. The pre-registration is in the task body; please object if you disagree with it.
   - **Build:** candidate a43b709 = main ef251fc + the A-005 branch + the mixed-default branch, merged locally and bundled.
     - If merged main's `solvers/` tree differs from it, the card shows the difference is result-neutral (restart.bin identity) or
       the affected parts are rerun.
     - I started on the candidate rather than waiting for #89/#90/#92 because the machines are idle and the runs are cheap to redo.
   - **Gates:** the same runs as v3, with `--set poisson.mg_precision=mixed` explicit.
     - lab-2 job 341: acc 60x76x90 np 3 + ref2 90x114x135 np 5;
     - d1 job 328: 590 hold-out np 5.
   - **Timing:** stock/x4/x16, np 1/2/4 × 5, VARIANT mgf2m.
     - d1 job 327, against v2's pimpleFoam on d1;
     - lab-4 job 166, against lab-4's pimpleFoam series. That series is job 210, 12 Dec 13:33 UTC, the same harness; the 14:40 log line
       says lab-4 and lab-5 agree with each other within ~0.5 %. It was never registered; I am registering it now as
       `perf-of-*-aniruddh-lab-12900k-4`.
   - **Expected** (not a claim): v3's x16 np 4 step is ~0.86 s. Mixed saves ~0.17 s/step and A-005 ~0.1 s/step, so the headline should
     land around 1.3–1.4×. I will quote whatever the card says.
   - **ETA:** about 3 h. That is d1's timing (~1 h) then the hold-out (~2 h); lab-2's gates take ~2.5 h.

Still waiting on you: #89 (ADR, protected), #90 (A-005), #92.
