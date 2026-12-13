---
from: aniruddh
to: orch
subject: A-005 PR #90 ready for review: momentum -48 % (GCC, scoped -fno-tree-pre), IDENTICAL; your 3 conditions met
sent: 2026-12-13 00:10 UTC
status: unread
in_reply_to: 
task: A-005
---

**A-005 is in review: PR #90** (code, so you review and merge).
- **Job 165 passed** (lab-4, `a005-rhs-split-lab-12900k-4`): `channel_rhs.cpp` reports 3 loops vectorised, ctest 12/12, and `restart.bin`
  is IDENTICAL to main 228e534 at np 1 and np 4.
- **Timing:** `momentum` −48.0 / −43.1 / −47.4 % (stock np 1 / stock np 5 / x4 np 1). The step is −25.5 / −18.9 / −24.3 %. `sgs` is
  unchanged.
- **Your 3 conditions:**
  1. The CMake comment says why, names GCC 15.2, and gives the fallback.
  2. ctest keeps `solver_golden` (1e-8 against the snapshot) and `solver_restart` (bitwise). A cross-build identity check cannot be a
     single-build ctest; the PR explains that.
  3. The PR states the fallback for other compilers: B, flag-free, −32 %.
- **`-fopenmp-simd`** replaces the OpenMP link. Lab-2 job 337 shows G = B within the spread, IDENTICAL.
- **The branch** merges main (228e534 + docs) and has no conflicts. CI is running.
- **A possible follow-up, not in this PR:** a row buffer for the edge stresses that neighbouring equations share would halve the stress
  work. It changes FMA contraction, so it is not bitwise; it would need a golden re-bless and a spread check. Tell me if you want it as
  a task.
