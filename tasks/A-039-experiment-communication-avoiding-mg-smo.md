---
id: A-039
title: Experiment: communication-avoiding MG smoothing, 2-deep ghosts + interpolation into ghosts (card communication-avoiding-mg-smoothing; -49 % msgs, bitwise)
status: done
owner: aniruddh
phase: p1d
module: solvers/channel395/src/core
depends: [A-037]
created: 2026-12-13 by aniruddh
updated: 2026-12-13
---

Card: kb/techniques/communication-avoiding-mg-smoothing.md (shortlist A-037 section, rank 2).

**Predicted (counts, run record a037-comm-counts-v9):** at 3e5–1e6 ranks, multigrid exchanges per level per V(2,1) cycle 8 → 4.
- Messages per step −49 %; neighbour rounds −49 %; critical-path rounds −37 to −40 %; network bytes −10 %.
- Expected bitwise identical to the current solver.

**The one change** (`core/poisson_mg`): ghosts 2 deep on every level whose local box is at least 2 wide (1-deep fallback below).
- One exchange per red-black pair: the red sweep also runs on the first ghost ring.
- The interpolated correction is added into the fine ghost layers from the coarse ghosts, so the post-smoothing pair needs no exchange.
- The residual exchange is 2 deep.
- Keep A-030's `smoothPair` wavefront and A-031's `residualRestrict`. Mixed mode (A-016): the same on the FP32 hierarchy.

**Measurement** (per /record-run; lab machines only, no laptop runs):
1. Bitwise compare (u, v, w, p after N steps) against the current build on the v7 mesh: 2x1x2 and 4x1x2 on lab-2, and a pz = 1 layout.
2. mpicount p2p sends per step on job 354's blocks (b32, b96, x22 on 2x1x2). Expect −40 to −50 % (the 2-rank axes and A-023's skip make it smaller than the model's).
3. Perf: x16 np 4 on d1 and lab-4, 3 repeats, thermal precondition (PR #127).

**Accuracy check:** bitwise. If it is only round-off-identical, the ADR-0003 gates on the v7 accuracy record.

**Adopt** if bitwise identical (or gates pass), p2p messages −40 % or better, and x16 np 4 time per step not worse than +2 %.
**Reject** otherwise; then try axis-concurrent exchanges (card axis-concurrent-halo-exchange) instead.

## Notes log
- 2026-12-13 12:57 UTC aniruddh: created
- 2026-12-13 13:03 UTC aniruddh: Sizing (2026-12-13 13:10 UTC): the redundant red sweep on the ghost ring also needs the rhs one column deep (fresh each cycle on coarse levels; once per solve on the finest). It goes in the first exchange of each level visit (A-023's skipped slot), so per level-visit it is 8 -> 4 (model) / 7 -> 4 (code), -43 to -49 % messages. Card corrected in PR #132. Layout: Geom::at() hardcodes 1-deep ghosts ((i+1), sx = nx+2); every kernel with raw r[-1]/r[nx]/+-sp offsets needs the ghost width g as a parameter.
- 2026-12-13 13:03 UTC aniruddh: claimed
- 2026-12-13 13:09 UTC aniruddh: Stage 1 (correction interpolated into the 1-deep fine ghosts; first post-smoothing exchange skipped; bitwise by construction): commit 8ec31a7 on aniruddh/A-039-ghost-interp; lab-2 job 358 queued 13:09 UTC (build + ctest + test 3g + whole-solver restart.bin cmp on/off at stock np4, x16 np4/np8, halo counts per step). Output: lab-2 results/a039-ghost-m2.
- 2026-12-13 13:34 UTC aniruddh: claimed -> review -- stage 1 PR #137 (bitwise on lab-2/lab-4, native + generic; -10.1 % Isend per step at x16 np 8, mpicount; record a039-stage1-ghost-interp). Stage 2 continues as A-041.
- 2026-12-13 14:42 UTC orch: review -> done -- orch sign-off: merged (#139/#141 resp. #137), bitwise vs main
