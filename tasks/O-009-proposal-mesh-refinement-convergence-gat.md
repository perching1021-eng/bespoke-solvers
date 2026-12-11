---
id: O-009
title: Proposal: mesh-refinement convergence gate (ADR-0007 amendment)
status: claimed
owner: aniruddh
phase: 1e
module: bench/eval
depends: []
created: 2026-12-11 by orch
updated: 2026-12-11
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
