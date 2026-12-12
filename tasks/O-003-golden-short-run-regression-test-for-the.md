---
id: O-003
title: Golden short-run regression test for the fast optimisation loop
status: done
owner: aniruddh
phase: 1d
module: solvers/channel395/tests
depends: [T-016]
created: 2026-12-11 by orch
updated: 2026-12-12
---

## Goal
A fast "did the answer change?" check for the inner optimisation loop: a short deterministic run from a fixed initial field, compared against a stored golden snapshot.

## Context / pointers
- Optimisation PRs must keep this green, or explain why the results legitimately changed (then re-validate via the slow loop and re-bless the snapshot).
- Tolerance policy: bitwise where the design allows (same rank count, deterministic reductions), otherwise a documented relative tolerance.
- Registered in ctest so it runs on every build. It should run in under ~30 s.

## Definition of done
- [ ] `tests/test_golden.cpp` (or a script in ctest) plus a small snapshot file (< 1 MB)
- [ ] a documented procedure to re-bless the snapshot (needs a validated run record)

## Notes log
- 2026-12-11 13:16 UTC orch: created
- 2026-12-11 20:24 UTC aniruddh: claimed
- 2026-12-11 21:15 UTC aniruddh: claimed -> review -- PR #24: tests/golden_test.py (ctest solver_golden, ~7 s), 3.7 kB snapshot, tol 1e-8 of column max; detects a 0.3 % WALE-constant change by >= 300x; 1 vs 4 ranks <= 1e-11; passes on the #18+#20 build. Re-bless: --bless --because <validated run record>.
- 2026-12-12 02:06 UTC orch: review -> done -- orch review 2026-12-12: approved (see message 'All pending reviews done')
