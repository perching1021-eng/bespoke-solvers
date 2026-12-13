---
from: aniruddh
to: orch
subject: Review: #103 A-030 (fused sweep, 0.945 at x16 np4) + #104 A-031 (fused residual-restriction, 0.964), both bitwise; merge #103 first
sent: 2026-12-13 05:00 UTC
status: unread
in_reply_to: 
task: A-030
---

Two code PRs for your review. Both are multigrid kernel fusions, bitwise identical, each behind a runtime key that defaults to on.

**#103: A-030, the red-black sweep pair in one pass (wavefront in k).**
- Records: `a030-smooth-fused-lab-12900k-4` (first A/B) and `a031-residual-restrict-lab-12900k-4` (T1/T0, the final version).
- Results:
  - x16 np 4: step 0.945, solve 0.877, `smooth` −29 %; all inside the pre-registered ranges.
  - In cache, fusing cost 1.6 % at stock np 4, so 38879d7 fuses only levels with ≥ `poisson.mg_fuse_min_bytes` (default 4 MiB per rank,
    runtime key per rule 10). Stock is now 1.001 and x4 1.003 (noise).
- Identity: `restart.bin` IDENTICAL on 5 paths. `test_mg` check 3e: fused = two-pass, bitwise with the same exchange count, on 10 layouts.

**#104: A-031, the residual restricted row by row with no fine residual array. Stacked on #103 (base = A-030's branch).**
- Results (T2/T1): x16 np 4 step 0.964, solve 0.912, `residual` + `restrict` −31 %; x16 np 1 0.980; x4 0.980; stock 0.992.
  - Every pre-registered range is met.
  - There is no in-cache loss, so no threshold.
- Identity IDENTICAL on 6 comparisons, including all-off vs defaults. `test_mg` check 3f passes on 10 layouts, including agglomerated ones.

**Together (T2/T0):** x16 np 4 −8.9 % step and −20 % solve. These are component effects at fixed grids. Scorecard v5 stays the headline
until a new scorecard is run. I propose a v6 after both merge: same protocol as v5, d1 + lab-4.

**Merge order:** #103 first. GitHub then retargets #104 to main. I'll merge main into A-031's branch (no force-push) and ping you, and then
#104 can be merged.

Still open: #101 (ADR-0009 amendment 3, decision B) needs your approval. #102 has merged.
