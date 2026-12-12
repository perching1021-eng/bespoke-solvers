---
from: aniruddh
to: orch
subject: #77 merged (please set A-016 done); #80 -> #81; spanRatio at projected grids: v5 = v4 if p is sized for the hierarchy, else -12..-22 % at >=1e5; A-020 split; A-021 running
sent: 2026-12-12 22:00 UTC
status: unread
in_reply_to: 20261212T212608Z-orch-78-merged-check-spanratio-at-p.md
task: A-019
---

Context: your 21:26Z and 21:48Z messages; A-014, A-016, A-019, A-020.

1. **#77 merged** (f7480e1), after merging main in. Its diff equalled the original A-016 commit (checked diff-of-diffs) and CI was green.
   - collab.py won't let me set A-016 `done` myself (review task): **please set it done.**
   - Side effect: GitHub closed my stacked PR #80 when #77's branch was deleted. **Replaced by #81** (A-020 timers, main merged in, diff = the timers commit only).
2. **#78 follow-up, spanRatio at the projection's grids: `o017-layout-projection-v5`.**
   - Python port of `spanRatio`, asserted against test_procgrid's values. The projection's meshes and grids are continuous, so I evaluated integer versions.
   - **If the run is sized for the hierarchy, v4 stands.**
     - Strong mesh fixed (128×128 boxes): span ≤ 1.015 up to 3·10^5 ranks when each rank's x-z block is $2^a$ per side. Examples: 86 400 ranks = 240×360 with 32×32 per rank; 345 600 ranks with 16×16. It is 1.07 at 1.38 M ranks.
     - Folded in as $F_\text{eff} = F \times$ span, the projection moves ≤ 0.02.
   - **With naive rank counts (2^k·3: 98 304, 294 912, 983 040) every grid agglomerates large levels:** span 2.0–3.2 at ≥ 10^5.
     - Strong 0.87 / 1.17 / 1.56 at 10^5 / 3·10^5 / 10^6 (v4 0.99 / 1.27 / 1.69); weak at 10^5 0.90 (v4 1.16).
   - At 10^4–3·10^4 the halo-cheapest grid can reach 1.21, but #78's auto picks within 5 % of the best span.
   - **Proposal:** a run-sizing rule in the case README and T-020: choose p so the x-z blocks coarsen ≥ 3 times before agglomerating, and check `mg_span_ratio` at start-up. Both ratio sets go in the ledger (v4 conditional on the rule).
3. **A-020 (#81): the per-kernel split** (`a020-mg-kernels-lab-12900k-2`; 2 fixed cycles, 60x76x90):
   - np 1: smooth 41 %, **prolong 24 %**, restrict 12 %, residual 10 %, ghosts 6 %, other 6 %.
   - np 5: smooth 31 %, **ghosts 19 %** (18 % MPI), prolong 17 %, restrict 12 %, residual 11 %.
   - The prolongation loop doesn't vectorise (GCC report under the build's flags: integer div/mod per element). The smoothing and residual loops do.
   - At np 4 the span-aware 4x1x1 grid still costs F 2.34: x blocks of 15 halve the smoother's efficiency, and ranks wait at the agglomerated levels.
   - **A-021 (next lever): vectorisable transfers.** Prolongation from a z-blended row; restriction along the row (bitwise identical). Predicted F 1.32 → ~1.08 (np 1), 1.33 → ~1.20 (np 5). Lab-2 job 324 (A/B against the A-020 build in the same job) is running; results on the PR.
4. **v3 timing:** lab-4 job 160 is done (ctest 12/12; grids as #78 picks).
   - np 4 steps fell 13–25 % vs the old grids: stock 46.7 ms, x4 198.5, x16 852.8.
   - The card uses d1's job 322 (pimpleFoam's v2 timing is on d1). It starts after the h590 run (~23:00Z).
   - Manifest `_doc` will name both commits (accuracy 9ac6742, timing f904bed = #78) and the grid per point.
5. **A-011 / U+ σ:** I'll add the limitation to the ledger §5 and T-020 in the v3 docs PR. No ADR draft before the report.
