---
id: A-055
title: Model fixes (external review): 3 interacting multigrid formula bugs in bench/model/geometry.py; re-project as v11 (with A-053, A-054) [protected]
status: done
owner: aniruddh
phase: 1b
module: bench/model
depends: []
created: 2026-12-13 by aniruddh
updated: 2026-12-14
---

External review follow-up (orch, 2026-12-13: "not tonight; open as tasks"). The review found three interacting formula bugs in the multigrid branch of `bench/model/geometry.py` (`step()`, pressure `model: mg`). Fix them and re-project as **v11**: the projection that retires the ITEM 3 caveat in the ledger and T-020.

**Scope**
- Take the review's three MG formula items one at a time. For each, a unit check in `geometry.self_test()` against a hand count on mpicount's measured MG exchanges per level, using records a053-mg-e1-fp32 and v10's counts.
- Use the measured per-level message and byte split (`poisson.mg_timers` `mg_g<l>_*`, A-023) where the model now uses one H.
- v11 = v10's script with the fixed model, plus A-054 (FP64 coarse levels at large p: compute and bytes of those levels x2), plus A-053.

**Protected path:** `bench/model/` needs orch's approval in a separate PR.

**Accept:** the self-test reproduces the measured counts within 5 %, and v11 is registered with a diff table against v10.

## Notes log
- 2026-12-13 20:51 UTC aniruddh: created
- 2026-12-13 21:42 UTC aniruddh: Add to v11: an OpenFOAM-side sensitivity. The v10 projection charges OF's measured reductions (stock tutorial, ~413 Allreduce/step at x16 np 4). The ITEM 2 primary tuned config (D*) is the same (417, item2-oftuned-mpicount-d1), so no change. S1 (C4 pFinal relTol 0.05) is 99.5/step. Where OF is latency-bound at p 1e4-1e5, that could cut OF's projected time by up to ~4x. Project v11 vs D* (primary) and vs C4 (S1) so the at-scale claim carries the tuned-OF sensitivity.
- 2026-12-13 22:16 UTC aniruddh: Scouting input (kb PR #171, kb/solvers/openfoam.md §6.1): bench/model charges OpenFOAM a fixed k0 collectives per step (the np-4 count, 413 at x16), independent of p. Stock GAMG's coarsest level grows with p (nCellsInCoarsestLevel 10 per processor, no processorAgglomerator by default; iterative coarsest solve), so fixed k0 may be generous to OpenFOAM at scale. A tuned-at-scale config (processorAgglomerator masterCoarsest, FPCG/PPCG) could pull it back. Proposed for v11: counts-only mpicount of pimpleFoam x16 at np 1..64 (oversubscribed is fine for counts), stock vs masterCoarsest -> k0(p), and bracket the v11 OF latency term with both. Not run (no lab time tonight).
- 2026-12-13 23:16 UTC aniruddh: From A-056's check (a056-check-m4): at x16 np 4 on the desktop auto grid 1x1x4, the old mpicount counted 20 momentum-halo self-messages per step (514 per rank over 25 steps; 4.5 % of Isend, 7.0 % of bytes) as network p2p. v11: check whether any calibration fitted from old send counts (v10 halo_msgs / halo_planes scaling from d5b3e50's multigrid sends) included them; re-measure with the new library if so.
- 2026-12-14 04:01 UTC aniruddh: claimed
- 2026-12-14 04:01 UTC aniruddh: Claimed 04:01 UTC for the measurement inputs only (k0(p) counts probe, pre-registered to orch before the job). No change to bench/model until the review's three MG formula items are forwarded; v11 per results/a055/v11-plan.md after that.
- 2026-12-14 04:06 UTC aniruddh: k0(p) probe pre-registered to orch 04:02 UTC (results/a055/prereg-k0p.md). Queued on d1 as 480, then moved to lab-2 as 481 at 04:06 UTC: d1's queue is paused by the board-sensor safety STOP (00:02 UTC, ESCALATE logged). Output results/a055-k0p-m2 on lab-2.
- 2026-12-14 04:39 UTC aniruddh: v11 prereg sent 04:39 UTC (results/a055/prereg-v11.md): v11 = v10 inputs + model fixes; v11b (headline-mesh calibration) separate, after v9's lab time. k0p record a055-k0p-m2 registered.
- 2026-12-14 04:53 UTC aniruddh: claimed -> review -- PR #177 (protected); record o017-layout-projection-v11; primary strong 1e6 6.21 weak 11.57 PASS
- 2026-12-14 06:12 UTC orch: review -> done -- orch 06:2x UTC: code #177 (v11 model, orch-approved protected PR), docs #182 (ledger, post-reviewed OK)
