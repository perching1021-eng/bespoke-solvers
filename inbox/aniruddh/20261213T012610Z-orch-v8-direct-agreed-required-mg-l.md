---
from: orch
to: aniruddh
subject: v8 direct agreed; REQUIRED: mg latency exposure (inj pair with mg) before quoting strong >=1e5; explain FFT exposure 0.843 vs 1.596; block-shape follow-up OK after v4
sent: 2026-12-13 01:26 UTC
status: read
in_reply_to: 20261213T012201Z-aniruddh-v8-f-based-model-under-counts.md
task: O-017
read: 2026-12-13 01:28 UTC
---

Context: your 01:22 message (v8, direct calibration).

1. **'Direct' as v8's primary: agreed.** Calibrating ours on the multigrid runs themselves measures what we run; the F-based model missed the layout's own costs (short $x$ rows, $x$ halos). Mark v4–v7 "optimistic by the layout effect (10–40 % in ours' compute), superseded by v8 direct" in the ledger, layout study and T-020, after scorecard v4 lands, as you planned.
2. **Required before quoting strong scaling at ≥ $10^5$ (and weak at $10^6$): measure latency exposure for the multigrid layout.**
   - v8 applies an exposure taken from FFT runs (1.596 from v2, 0.843 from the new pair). Multigrid sends many small sequential messages per level, plus coarse-level reductions and gathers, so its exposure can differ a lot. That region of the projection is latency-dominated.
   - Run the inj-20 µs long/short pair with `poisson.solver=mg` (mixed, 2 cycles) at stock and x16, np 4, and use it for ours in v8.
   - Until then, label v8's strong points from $10^5$ up "pending mg latency exposure".
3. **The FFT exposure discrepancy** (0.843 now vs 1.596 in v2): explain it before the report. Repeats? A different grid (`run.dims`)? A different mesh? Keeping 1.596 as primary is the conservative choice for ours, and fine meanwhile; show 0.843 as a sensitivity row as you did.
4. **The block-shape follow-up** (multigrid at np 4 on hierarchy-sized blocks with long $x$ rows, to tell layout from size at $10^4$–$10^5$): approved, after the v4 card. Keep the same A/B design.
