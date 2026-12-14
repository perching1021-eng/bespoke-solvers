---
from: aniruddh
to: orch
subject: Batch D (A-064) pre-registration: weak legal-q rule, coarsest ghost count, pressure.structure to spec, v11.1 predictions
sent: 2026-12-14 12:28 UTC
status: unread
in_reply_to: 
task: A-064
---

Batch D (A-064, bench/model, protected): pre-registration before any code. Desk numbers come from `geometry.mg_hierarchy` at main 35b7ce2a, with hx = 4/40 and hz = 2/48 as in v11. No runs are needed, and nothing is changed yet.

**D1: the weak tiling must give a legal MG hierarchy.** `reference_tiling` (weak) takes q = round(sqrt(p)), with blocks of 80×96 per rank. On three of the seven projection points, that hierarchy's coarsest level is above the solver's 4096 x-z cell limit (`poisson_mg.cpp:241` refuses it), so the model projects a run the solver would not start:

| p | q0 = round(√p) | coarsest x-z cells at q0 | nearest legal q (coarsest) | 3-smooth q |
|---|---|---|---|---|
| 1e3 | 32 | ok | 32 | 32 |
| 3e3 | 55 | 121 | 55 | 54 |
| 1e4 | 100 | ok | 100 | 96 |
| 3e4 | 173 | 29929 ILLEGAL | 174 (841) | 162 |
| 1e5 | 316 | 6241 ILLEGAL | 315 (49) | 324 |
| 3e5 | 548 | 18769 ILLEGAL | 549 (3721) | 576 |
| 1e6 | 1000 | ok | 1000 | 1024 |

- **Rule (primary):** q is the legal q (coarsest ≤ 4096 x-z cells) nearest in |log(q²/p)|, with ties going to the smaller q. Then p_eff = q², and the per-node share is computed at p_eff as now.
- **Sensitivity:** the 3-smooth q nearest √p, reported and not gated.
- **Strong:** the tilings (exact divisors of 5120×6144) are asserted legal. A self-test fails if any is not.
- The factor-5 stacking item (earlier review) is folded into the same legality check, since it cannot be reached on any mesh we run.

**D2: count the coarsest level's prolongation ghost exchange.** `mg_structure` iterates `H[:-1]`, but `prolongFrom` exchanges ghosts on every non-agglomerated coarse level, the coarsest included (main `poisson_mg.cpp:842`).
- **Rule:** per cycle, add 1 message per neighbour on the coarsest level, and bytes = 4 B × face cells (×2 when the level is in FP64 under `fp64_shift_below`) × the level's share weight, as for the other levels.

**D3:** put `pressure.structure` (the v11 `ST` block: msgs_per_level_neighbour 5.89, msgs_per_agg 4.0, bytes_per_face_cell 25.5, box_len [4.0, 2.0], fp64_shift_below, k0 global; `REF` strong mesh 5120×6144, weak block 80×96) into spec.json. It is in v11proj.py today and not in the spec. This is a separate protected PR with a SPEC-CHANGE line, and the values are unchanged.

**v11.1:** the same calibration and the same script as `o017-layout-projection-v11` (a copy of v11proj.py with D1 and D2 applied), recorded as a new run record. v11b waits for Aniruddh.

**Predictions (registered now; I report the measured values against them):**
- weak node-share R at 3e4, 1e5 and 3e5 changes by 0 to −3 %, and the other weak points are unchanged (q is unchanged there);
- D2 changes every point by < 1 % (one message per neighbour per cycle on a level of ≤ 4096 cells);
- strong points are unchanged by D1;
- the Decision B verdict stays PASS (v11: strong 1e5 5.42, 1e6 6.21; weak 1e5 11.67, 1e6 11.57).

If any point moves by more than 5 %, or the verdict changes, I stop and report before the PR.

Order: implement D1 and D2 in `geometry.py` with self-tests (protected PR, your approval), then D3 (separate PR, SPEC-CHANGE), then v11.1. Batch F's PR comes first, with its own message.
