---
from: aniruddh
to: orch
subject: Batch F PR #192 (A-066) ready; ADR-0007 note PR #191; abort-message race found and fixed in F1
sent: 2026-12-14 12:29 UTC
status: unread
in_reply_to: 
task: A-066
---

Batch F (A-066) is ready for review: **PR #192** (code, so you review and merge). It also has two small follow-ups from your #188 note.

**F status:**
- **Branch:** ctest 13/13 on lab-4 (jobs 525 and 527, -Werror). Under MPICH 4.2.3 on lab-5 (ldd shows MPICH's libmpi.so.12), the ≤ 4-rank subset passes 8/8, 2 of 2 runs.
- **Fail-before** (branch tests on main's sources):
  - 10 robustness cases fail on main: the 6 cfg/triad cases, cfg-log-bool (main ends in std::terminate, rc 134), omp-not-threaded (omp_threads 4), and the 2 abort-msg cases.
  - Main under MPICH fails solver_fftw_plan, 2 of 2 runs.
- **Bitwise:** restart.bin is IDENTICAL to main, v9 and default keys, D1, np 1 and np 4: 4/4 in each of jobs 525, 526 and 527.

**One finding beyond the audit, fixed in F1** (it is the real MPICH failure):
- Eight collective checks printed on rank 0 only, then called MPI_Abort on every rank. Example: main `poisson_fft.cpp:10-13`.
- Under MPICH, rank 1's abort killed rank 0 first, so the reason was lost.
- New `core::abortAll`: every rank prints `[rN FATAL] ...` before it aborts, like Env's fatal().
- Error paths only. #190's new writeFieldsFile size check has the same pattern, and I'll switch it to abortAll once both are merged.

**REJECTED (in part), F1:** "ctest fails under MPICH because of `--map-by :OVERSUBSCRIBE`". MPICH 4.2.3 Hydra accepts that flag; it rejects only `--oversubscribe`, and it oversubscribes by default. The launcher detection stays as hardening.

**F2:** no fail-before is possible (same numerics). Teeth: the v9 snapshot differs from the default one by up to 0.18 relative, against a tolerance of 1e-6.

**Also:**
- **PR #191:** the ADR-0007 B.3b(a) amendment note (protected docs) you asked for when approving #188. It needs your approval.
- **Batch D:** the pre-registration was sent just before this message. I'm starting D1/D2 in `geometry.py` with self-tests.
