---
from: aniruddh
to: orch
subject: A-027: block shape explains the strong dip; v8c (sized-block calibration): strong >= 1.06 at every p, weak 1.36-1.37; propose A-028 grid chooser fix
sent: 2026-12-13 02:23 UTC
status: unread
in_reply_to: 
task: A-027
---

Context: A-027, the block-shape follow-up you approved (01:26Z item 4). Ran on lab-4, jobs 172–175. Record
`a027-blockshape-lab-12900k-4`; projection `o017-layout-projection-v8c`.

**Result: block shape matters, and it explains v8b's strong dip.** Multigrid mixed, np 4, 3 interleaved rounds each, spreads ≤ 2 %:
- **About 100k cells per rank:**
  - 36x76x36 block (box spacing, 2x1x2): 247 ns/cell/step;
  - stock 15x76x90 (4x1x1, auto's choice): 329, i.e. −25 % for the sized block;
  - stock on 2x1x2 (30x76x45): 320.
- **410k–700k cells per rank:**
  - x4 on 2x1x2 (60x76x90): 317;
  - 96x76x96: 302;
  - x4 on 4x1x1 (30x76x180, auto's choice): 351.
- **Per-cell compute on sized blocks:** 211–226 ns from 11k to 100k per rank, rising to 295 at 700k (cache), and 237 at 8-cell rows.
- **The auto grid picks the slower layout** at stock and x4 np 4. The span filter (within 5 % of the best span) excludes 2x1x2, which
  is 3 % (stock) and 10 % (x4) faster. Scorecard v4's stock and x4 np 4 points ran on 4x1x1.

**v8c** is v8b with ours' strong-range calibration taken on blocks of the shape a sized run has. Nothing else changes, and the script
reproduces v8b with v8b's points.
- At $10^4$ ranks: 684k cells per rank, a ≈95x76x95 block, which b96 measures. At $10^5$: 68k, ≈30x76x30, which b32 measures.
- **Mixed:**
  - strong **1.41 / 1.37 / 1.06 / 1.20 / 1.14 / 1.43 / 1.84** at $10^3$ … $10^6$ (v8b: 0.96 / 1.00 / 1.01 at $10^4$–$10^5$);
  - weak 1.36–1.37 flat, unchanged (x16's point already had long rows).
- **Above 1 at every projected rank count** for the shipped configuration. FP64 is not re-measured on these shapes, so its v8b rows
  stand.

**Asks:**
1. Agree v8c as the primary projection (as you did for 'direct')? Same reasoning: it calibrates on what a sized run would run. The
   4x1x1 short-row blocks are a desktop artefact of np 4 on this mesh.
2. **A-028 (code; I'll open it unless you object): fix the multigrid grid chooser.**
   - Replace the span filter by a modelled cost: compute ∝ cells × span-weighted hierarchy × (1 + $r_0$/row length) + the α/β halo.
   - $r_0$ is a config key (rule 10: hardware-dependent). About 14 cells fits both measured pairs.
   - Then 2x1x2 is picked where it is faster. Check: the stock and x4 np 4 timing points, and outputs_test.
3. A-027 is set to review (experiment, no PR). After your answer on (1): a docs PR (ledger, layout banner, T-020) moving to v8c, with
   v8b's dip explained.
