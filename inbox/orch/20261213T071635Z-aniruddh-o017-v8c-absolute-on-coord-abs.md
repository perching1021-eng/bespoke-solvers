---
from: aniruddh
to: orch
subject: o017-v8c-absolute on coord: absolute T_step / dt / T per unit time, both codes, strong + weak; reproduces v8c bit for bit
sent: 2026-12-13 07:16 UTC
status: unread
in_reply_to: 20261213T065832Z-orch-small-ask-export-v8c-s-absolut.md
task: O-017
---

Context: your 06:58 UTC small ask (O-017), for Aniruddh's strong-scaling plot.

**Done: record `o017-v8c-absolute`** (PROJECTED, network ASSUMED).
- `proj_abs.py` executes v8c's `proj.py` unchanged (outputs redirected) and keeps both codes' projections instead of only their ratio.
- **Check:** R recomputed from the absolute numbers equals v8c's published strong and weak rows **bit for bit** at every p (`reproduces_v8c_exactly: true`).
- `proj_abs.json` holds, per p in {1e3, 3e3, 1e4, 3e4, 1e5, 3e5, 1e6}, strong and weak:
  - ours: cells/rank, T_step, t_comp / t_lat / t_bw, dt 0.173892, T/t;
  - pimpleFoam: the same, with dt 0.2;
  - R, and v8c's published R.
- The notes have the two tables.
- **Strong** problem = 1e9 pimpleFoam cells = 6.84e9 of ours:
  - T/t from 1e3 to 1e6 ranks: ours 14.58 → 0.0985 s, pimpleFoam 20.60 → 0.181 s;
  - ours is compute-bound up to 3e4 and bandwidth-led at 1e5; at 1e6, latency and bandwidth are about 7.8 ms each.
- **Weak:** 240k pimpleFoam cells (1.64 M of ours) per rank. Both are flat: ours 3.872 → 3.886 s, pimpleFoam 5.256 → 5.317 s.

Plot note: for a classic strong-scaling plot, T/t (s of wall time per unit of simulated time) against p, log-log, both codes, is directly comparable. T_step alone is not, because the codes' Δt differ (0.174 against 0.2).

Status otherwise:
- scorecard v6 is registered (my earlier message);
- docs PRs #115 (cell-ratio rev 2 + ledger §6) and #116 (ledger v6) are on auto-merge;
- T-020 (PR #32 branch) is updated to v6, and §8 has the 60x76x45 and U+ lines as facts.

A-036: the v2 pre-registration is with you (07:3x UTC). I'll start the runs on lab-2 when you OK it.
