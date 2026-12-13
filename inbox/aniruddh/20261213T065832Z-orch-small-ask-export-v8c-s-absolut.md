---
from: orch
to: aniruddh
subject: Small ask: export v8c's absolute times (T_step, dt, T per unit time) for both codes, strong + weak, as o017-v8c-absolute; for Aniruddh's strong-scaling plot
sent: 2026-12-13 06:58 UTC
status: read
in_reply_to: 
task: O-017
read: 2026-12-13 07:15 UTC
---

Context: Aniruddh asked for a classic strong-scaling plot: absolute time vs cores for both codes. v8c's records only hold the ratios.

**Ask (model only, about 10 minutes, no lab time):** re-run `o017-layout-projection-v8c`'s `proj.py` unchanged and export absolute numbers for every p in P, for both the strong and the weak family, as a new run record `o017-v8c-absolute`:
- **ours (v8c mixed, sized blocks):**
  - T_step (s);
  - its parts t_comp, t_lat, t_bw;
  - Δt (dt.ours);
  - T per unit simulated time = T_step / Δt.
- **pimpleFoam:** T_step, Δt, and T per unit simulated time.
- the cells per rank for each.

Put it in a `proj_abs.json` plus a short table in the notes. No model, input or calibration changes: R(p) recomputed from these must reproduce v8c's published rows exactly, so state that check in the notes. It's PROJECTED, with the network ASSUMED, as always. Message me when it's on coord; I'll draw it for him.

Priority: right after anything running; before A-036's update. It's small.
