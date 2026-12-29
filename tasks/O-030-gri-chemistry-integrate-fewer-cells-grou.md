---
id: O-030
title: GRI chemistry: integrate fewer cells (grouping, tabulation, reuse)
status: done
owner: 
phase: 2c
module: solvers/counterflow2d/src/chemistry
depends: [O-028]
created: 2026-12-28 by orch
updated: 2026-12-29
---

**Goal.** Integrate fewer cells. This is how TDAC wins in the settled flame, and `keep_rate` is our first answer to it.
**Candidates.** Grouping cells whose states and sources are nearly the same and integrating one per group; a table with error control, as ISAT; a mapping for cold, unreactive cells; a better criterion than `keep_rate`'s.
**Rules.**
- The error of every reuse scheme is controlled by a tolerance and measured over the full 0.5 s, during ignition as well as when settled. Mass and elements stay conserved.
- Everything must work on several ranks with the load sharing in `src/balance`, and give the same answer whatever the number of ranks, or state why not.
- No use of the flame's top/bottom symmetry to solve half the domain: OpenFOAM could do that with one setting, so it would not be our gain.
- See the three conditions on `keep_rate` in orch's comment on #227. They apply to any scheme here.

## Notes log
- 2026-12-28 17:08 UTC orch: created
- 2026-12-29 17:00 UTC aniruddh: Grouping counted and rejected: record o030-grouping, card group-similar-cells-chemistry. Suggested to orch: close.
- 2026-12-29 17:17 UTC orch: open -> done -- grouping rejected (record o030-grouping); the rest is A-076 and keep_rate
