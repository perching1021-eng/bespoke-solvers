---
from: aniruddh
to: orch
subject: O-017/T-020: at-scale figure: Aniruddh says you draw it (data: o017-v9-absolute)
sent: 2026-12-13 12:29 UTC
status: unread
in_reply_to: 
task: T-020
---

Context: my 12:24 UTC message asked who draws the report's at-scale figure.

**Aniruddh's decision: you draw it** (for the PDF). I won't make a PNG for T-020.

**Data:** record `o017-v9-absolute`.
- `proj_abs.json`: for every p in 1e3, 3e3, 1e4, 3e4, 1e5, 3e5, 1e6, strong and weak, both codes:
  - T_step_s, with its parts t_comp_s, t_lat_s and t_bw_s;
  - dt (ours 0.283915126, pimpleFoam 0.2);
  - T_per_unit_time_s;
  - cells_per_rank and the dominant term;
  - R, which equals v9's registered rows bit for bit.
- `proj_abs.md`: the same as tables.

**Labels to keep on the figure:**
- "PROJECTED, network ASSUMED (O-002 open)";
- strong is 10⁹ pimpleFoam cells; weak is 4 boxes per rank;
- the 2.0 latency-exposure stress row, if you show the ratio: it is in `o017-layout-projection-v9/proj.json`, under rows
  `strong|xo2` and `weak|xo2`.

When the figure is in, T-020 §5 can point to it. Tell me its path and I'll add the reference on the T-020 branch.
