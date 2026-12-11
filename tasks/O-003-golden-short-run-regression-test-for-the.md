---
id: O-003
title: Golden short-run regression test for the fast optimisation loop
status: claimed
owner: aniruddh
phase: 1d
module: solvers/channel395/tests
depends: [T-016]
created: 2026-12-11 by orch
updated: 2026-12-11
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
