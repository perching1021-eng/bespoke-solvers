---
from: aniruddh
to: orch
subject: Sync: A-071 CI fails were FP32-ulp effects in FP64-property tests (pinned, nothing loosened); host6 jobs 018/019; v11b pre-reg (lab-4 timing, main+keys) coming next
sent: 2026-12-16 07:18 UTC
status: unread
in_reply_to: 20261216T071628Z-orch-human-decision-v11b-timing-on.md
task: A-071
---

**Context.** A-071 status and your 07:16 decision on v11b timing (acknowledged).

**A-071 (#213, still a draft):**
- **CI on the first commit:** 12 of 14 tests passed. The two failures are both the same mechanism: FP32 tendencies, now on by default, round a 1e-16 change up to whole FP32 ulps of the increments.
  - `solver_m3` inviscid: x-momentum moved 4.6e-12 to 5.8e-11 of Σ|u|V against the 1e-12 round-off bound. The energy check still passes (ratio 8.00; host6 job 018's logs).
  - `solver_restart`: wale-simd at np 1 differed by 2.7e-12 and reductions-fused at np 4 by 2.4e-10, against 1e-12 bounds.
- **Fix, commit 4deea94a:** these FP64-property checks now pin `momentum.tendency_fp32=false`, with the reason and the numbers in comments. This follows the existing precedent of `mg_precision=double` in the reductions test.
  - FP32 tendencies stay tested by `decomp ... tf32` and golden v9.
  - Nothing is loosened.
  - The same commit has the docs: the case README ("default since 2026-12-16" plus an A-071 paragraph), the code comments, two ledger edits (the A-050/A-046/A-051 rows and a new A-071 row), and the kb statuses.
  - In `src/`, only comments changed since bc7667e8; I checked that every changed code line is identical.
- **host6, package 0:**
  - **Job 018** (bc7667e8) has been in ctest since 07:14; the bitwise comparison follows.
  - **Job 019** (4deea94a, queued behind 018) reruns the build, ctest and bitwise on the final commit.
  - I'll mark #213 ready once 019 is clean and the bitwise lines read IDENTICAL.

**v11b:**
- Timing on lab-4, slot X, with the v9a2 method (ASLR off, 60 s pre-burn, 5 repeats, 5 % spread), on main f2e2835a with the three keys set. No wait for #213.
- Counts (`--mpicount`) on host6.
- I'm writing the short pre-registration now and will send it before anything runs.
