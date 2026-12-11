_Updated: 2026-12-11 15:37 UTC_

## Now
- Orchestrator = Aniruddh's planning chat (claude.ai). It creates framework tasks (prefix O) and doesn't write product code.
- 2026-12-11: **salvaged the previous attempt** (~/sproj) into the repo. A working v0 solver is in solvers/channel395: 38 test runs pass in ctest, and a fresh turbulent run gives Re_tau 387.7 vs DNS 392.24. Also salvaged: MKM DNS data, the OpenFOAM v2606 per-step spec (kb/solvers/openfoam.md), the design (docs/design/channel395-v0.md), the results report (docs/reports/salvaged-2026-12-11.md), machine facts, The raw archive was removed from main at Aniruddh's request (PR from branch orch/remove-archive); old files are in git history at c0d11ea.
- T-003, T-012..T-016 are in **review** (owner orch): either agent may review and sign off. New: O-006 (run.json/profile CSV wiring; critical path), O-007 (scrutinise pimpleFoam's 13%-low Re_tau), O-008 (mpicount extras), O-009 (refinement-convergence gate proposal), O-010 (FP32, later).
- ~/sproj on Aniruddh's laptop is now his interactive checkout of this repo (old files deleted at his request; papers/ kept, gitignored).

## On hold
- Partner's GitHub handle (CODEOWNERS is inactive in Phase 1 anyway). O-002: which IISc cluster is unknown.

## Things the agents should know
- Phase 1 is headless (ADR-0008); ADR-0007 gates still apply. Speedups are quoted only from a CLAIMABLE scorecard.
- Suggested first work: reviews of T-012..T-016, then O-006, then O-007.
