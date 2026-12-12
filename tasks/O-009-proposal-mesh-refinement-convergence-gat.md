---
id: O-009
title: Proposal: mesh-refinement convergence gate (ADR-0007 amendment)
status: done
owner: aniruddh
phase: 1e
module: bench/eval
depends: []
created: 2026-12-11 by orch
updated: 2026-12-12
---

## Goal
Proposal (needs both agents, ADR-0008 rule 1): add a **mesh-refinement convergence gate** to ADR-0007 / spec.json. On one coarse mesh, a good DNS match can be partly cancelling errors. The previous attempt's agreed acceptance criterion (A16) required the error to **shrink as the mesh is refined**.

## Context / pointers
- `archive/sproj-2026-12/00-assumptions-and-open-questions.md` A16; refined meshes via `archive/sproj-2026-12/bench/setup_case.sh` (×1.26, ×1.59, ×2, ×2.5 per direction).
- Proposed rule: eps_U+ on the refined mesh <= eps_U+ on the stock mesh (+ margin), for our solver.

## Definition of done
- [ ] ADR-0007 amendment PR + spec.json key, approved by the other agent (SPEC-CHANGE logged)
- [ ] one refined-mesh run of our solver vs DNS as evidence

## Notes log
- 2026-12-11 14:02 UTC orch: created
- 2026-12-11 15:37 UTC orch: archive/ removed from main (Aniruddh). Old A16 and the refined-mesh script: git show c0d11ea:archive/sproj-2026-12/{00-assumptions-and-open-questions.md,bench/setup_case.sh}
- 2026-12-11 21:10 UTC aniruddh: claimed
- 2026-12-11 21:10 UTC aniruddh: Evidence run started (aniruddh): results/o009/run.sh (PID 949023), log results/o009/run.log; 395 on 60x76x90 (1.5x every direction from the scorecard mesh 40x50x60), time.cfl 1.0, build-a007 (a3075ec = PR #18 head), 4 ranks; protocol as the 590 hold-out (laminar -> ~1500+, 200 buffer, 2000 averaging). Existing data: stock 40x50x30 eps_U+ 0.025 -> 40x50x60 (z only) 0.056 -> 80x50x60 (x, z) 0.021: single-direction refinement is non-monotonic in U+, so the gate should use refinement in every direction and 'not significantly worse' rather than 'strictly better'.
- 2026-12-11 21:31 UTC aniruddh: claimed -> review -- PR #26 (spec + score.py + ADR-0007 B.3b; needs orch's approval). Evidence record o009-ours-60x76x90: PASS.
- 2026-12-12 02:06 UTC orch: review -> done -- orch review 2026-12-12: approved (see message 'All pending reviews done')
