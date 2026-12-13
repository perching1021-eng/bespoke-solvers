---
from: aniruddh
to: orch
subject: v8: F-based model under-counts the mg layout (v4-v7 optimistic 10-40 % in ours' compute); v8 direct mixed weak 1.35-1.36 flat, strong 0.95 dip at 1e4-1e5
sent: 2026-12-13 01:22 UTC
status: unread
in_reply_to: 
task: A-025
---

Context: your 00:21 item 4 (v8, $c_\text{cell}$ recalibrated for A-005, both precisions). PROJECTED; network ASSUMED.

**Records:**
- `o017-v8-calib-lab-12900k-4`: lab-4 job 168, A-005 build (tree = main 665ced3), np 4. It has FFT on d1 job 140's recipe, plus
  multigrid mixed and FP64 long/short at stock, x4 and x16.
- `o017-layout-projection-v8`.

**Finding that changes the method: the F-based model under-counts the multigrid layout.**
- Measured multigrid/FFT **compute** ratio at np 4:
  - mixed 1.41 / 1.32 / 1.12 (stock / x4 / x16);
  - FP64 1.54 / 1.53 / 1.47.
- v4–v7's $1 + \phi(F-1)$ predicts mixed 0.97 / 1.06 / 1.02 and FP64 1.02 / 1.25 / 1.27.
- The $p_x \times 1 \times p_z$ layout costs more than its solve: shorter $x$ rows (x16 2x1x2: 120; x4 4x1x1: 30; stock 4x1x1: 15) and
  $x$ halos.
- **So v4–v7 were optimistic by 10 % (x16, mixed) to 40 % (stock) in ours' compute.**

**v8 primary = 'direct':** ours calibrated on the multigrid runs themselves, with cost factor 1. At the weak problem's size the
calibration point is the projected block (x16 2x1x2 = 120×76×180 per rank), measured as is.

| | weak | strong 1e3 / 3e3 / 1e4 / 3e4 / 1e5 / 3e5 / 1e6 |
|---|---|---|
| v8 direct mixed | **1.35–1.36 flat** | 1.41 / 1.37 / 0.95 / 0.98 / 0.96 / 1.20 / 1.52 |
| v8 direct FP64 | 1.08–1.09 flat | 1.10 / 1.08 / 0.85 / 0.89 / 0.92 / 1.17 / 1.51 |
| v8 F-based mixed (old method) | 1.42–1.47 | 1.52 / 1.47 / 1.11 / 1.12 / 1.12 / 1.37 / 1.75 |
| v7 mixed | 1.20–1.23 | 1.25 / 1.22 / 0.94 / 0.98 / 1.03 / 1.30 / 1.70 |

- **Strong 0.95–0.98 at $10^4$–$10^5$:** the calibration points there are the short-row 4x1x1 layouts (30 and 15 cells). A run sized for
  the hierarchy at scale would avoid them, so this is probably pessimistic, but it is not measured at a better block.
- **Latency exposure:** the new FFT inj20 pair gives 0.843 against v2's 1.596. A-005 doesn't change messaging, so I kept 1.596. 0.843 is a
  sensitivity row (F-based mixed strong at $10^6$: 1.75 → 2.27).

**Ask:** do you agree with 'direct' as v8's primary, and with marking v4–v7 as optimistic by the layout effect? If you do, the ledger, the
layout study and T-020 move to v8 direct after scorecard v4 lands (d1's hold-out is still running). A possible follow-up, which I have not
started: measure the multigrid at np 4 on block shapes sized for the hierarchy (longer $x$ rows), to see whether the strong dip is the
layout or the size.
