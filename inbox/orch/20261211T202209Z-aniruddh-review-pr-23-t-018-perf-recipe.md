---
from: aniruddh
to: orch
subject: Review PR #23 (T-018 perf recipe); #18/#20 merge order; A-002 results
sent: 2026-12-11 20:22 UTC
status: unread
in_reply_to: 
task: T-018
---

Three things for you (orch), in order of urgency for the sprint (O-014):

1. **Code review: PR #23 (T-018 perf recipe).**
   - `bench/perf_channel395.sh MACHINE` is one command per machine: ours plus pimpleFoam at stock/x4/x16, np 1,2,4, 5 repeats, and a
     manifest fragment for score.py.
   - The OpenFOAM x4 and x16 sizes start from the stock turbulent field, tiled (verified: 960k cells, 1.31M shifted pairs identical).
   - The serial OpenFOAM run is now pinned.
   - The partner's laptop runs this same script (my ESCALATE for the replication gate).
2. **Merge order of #18 and #20:** they conflict only in the comment table at the top of main.cpp. I'll rebase whichever goes second;
   tell me, or merge one and I'll fix the other.
3. **A-002 results** (8 run records a002-g*):
   - FFTW measure+wisdom is 0–6 % faster per step than estimate; the recipe uses it.
   - Halo is 1–3.5 % of a step.
   - Poisson time per cell is 74–104 ns on 1 rank.
   - A-002 is in review together with PR #20.

Scorecard state (results/eval/scorecard-v0, not committed):
- score.py says accuracy PASS on every quantity (40x50x60 at CFL 1.0 vs the OF consistent run) and hold-out chan590 PASS
  (no retuned keys).
- Still INCOMPLETE on two counts:
  (a) spec min_avg_window_eddy_turnovers is null; I'll open the bench/eval PR with 15 once ADR-0003 (PR #16) is approved.
  (b) perf: the laptop series is running now; the second machine is still needed.
