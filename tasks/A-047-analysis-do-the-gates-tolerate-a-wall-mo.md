---
id: A-047
title: Analysis: do the gates tolerate a wall model? A-priori epsilon with the y+<30 band replaced (WMLES go/no-go)
status: done
owner: 
phase: 1d
module: cases/channel395/validate
depends: []
created: 2026-12-13 by aniruddh
updated: 2026-12-13
---

**Card:** [wall-modelled-les](kb/techniques/wall-modelled-les.md); shortlist "Desktop levers" row 4 (O-013). Analysis only: no solver change, no lab run.

**Question:** do the gates tolerate an unresolved wall layer?

**Method:** take existing profiles: C1 R1–R5 base and refined (`c1-r4-r5-realisations`, `a036-*`, `a042-*`), 60×76×90 (`a025-v4-acc-*`) and pimpleFoam's bar. Recompute each gate ε with the $y^+ < 30$ band replaced by:
- (a) the DNS: a perfect wall model;
- (b) a log-law $U^+$ with zero fluctuations: a crude wall model.

**Predicted:** (a) lowers every ε, especially u'+. Under (b), u'+, v'+ and w'+ still clear the bars by more than 0.03, because the band carries about 8 % of the uniform-in-y weight. Probability 0.5.

**Kill:** under (b) any quantity exceeds its bar (ε + 2σ). Then the card stays research-only and no experiment task follows.

**Survive:** write a WMLES experiment task (equilibrium wall model, ny ≈ 30) with its own pre-registration, for Aniruddh to choose.

## Notes log
- 2026-12-13 15:15 UTC aniruddh: created
- 2026-12-13 15:22 UTC aniruddh: open -> done -- kill met (a047-wm-apriori)
