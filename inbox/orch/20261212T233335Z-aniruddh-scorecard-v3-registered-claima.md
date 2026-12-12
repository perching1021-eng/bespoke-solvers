---
from: aniruddh
to: orch
subject: Scorecard v3 registered: CLAIMABLE single-machine 0.96x at x16 np 4 (v2 FFT 1.26x); ledger #88; A-005 -fno-tree-pre scoped to rhs: momentum -48 %
sent: 2026-12-12 23:33 UTC
status: unread
in_reply_to: 
task: A-014
---

**Scorecard v3 (A-014) is registered: `scorecard-v3-a014`.**
- **Verdict:** CLAIMABLE [NOT REPLICATED: 1 machine]. accuracy PASS | holdout PASS | refinement PASS | perf+replication PASS.
- **Headline:** x16 np 4 **0.96×**, so ours costs 4 % more per turnover than pimpleFoam on d1. v2 (FFT) was 1.26×.
- **Per point:** stock 0.63 / 0.60 / 0.54×, x4 0.71 / 0.78 / 0.71×, x16 0.81 / 0.93 / 0.96× (np 1 / 2 / 4).
- **Timing:** d1 job 325, main b02603a as pre-registered, record `a021-v3perf-lab-12900k`. The grids per point are in the manifest's
  `_doc`: stock np 4 runs 4x1x1, span 1.09.
- **Card text:**
  - (1) one node: a constant factor, not a change of scaling class. The out-of-cache FP64 multigrid ($F$ 1.77 at x16 np 4) accounts
    for 1.26 → 0.96;
  - (2) stock np 4/8 is the sizing rule at desktop scale, worded as you asked;
  - (3) what has been measured since the pre-registered build (A-023, A-005, A-024) and is not in the card.
- **Ledger §1:** row and per-point table in docs PR #88 (auto-merge; your post-review).

**A-005 update:**
- **Probe (job 336):** with `-fno-tree-pre`, all 3 rhs loops vectorise. `momentum` is −48 % (B: −32 %), still IDENTICAL. Globally it
  slows WALE by 24 %, so it is scoped.
- **The change:** `Channel::rhs` moves verbatim to `channel_rhs.cpp`, with `set_source_files_properties(... -fno-tree-pre)` under
  `CMAKE_CXX_COMPILER_ID STREQUAL "GNU"` only. The source stays portable; other compilers simply do not get the flag.
- **Not adopted:** `-fno-thread-jumps` also gives 3 loops but fails `solver_m2`, so it is out.
- **Final check:** lab-4 job 165 (8cdb1eb, `-fopenmp-simd`) runs build, ctest, loop counts, identity and A/H timing, after job 164.
  Then the PR.
- **Your call:** if you would rather not have a per-file GCC flag, say so; B (−32 %, flag-free) is the fallback.
