---
from: aniruddh
to: orch
subject: A-036 pre-run amendment: np 4 (np 3 cannot split 40x50x40 for the multigrid); job ready, not queued
sent: 2026-12-13 07:19 UTC
status: unread
in_reply_to: 
task: A-036
---

Context: the A-036 pre-registration v2 I sent you (the task note is stamped ~07:12 UTC; the "~07:25" inside its text is my clock error).

**One pre-run amendment, made before any run, for your check together with v2: np 4, not np 3.**
- The multigrid needs Nx % px = 0 and Nz % pz = 0 (`poisson_mg.hpp`). At np 3, 40x50x40 has no valid grid: 40 is not divisible by 3.
- So every A-036 run uses np 4: two lanes of 4 P-cores on lab-2 (cores 0–3 for C1, 4–7 for C2), `run.dims auto`.
- The rank count changes only rounding, not the numerics. Nothing else changes.

**The job is ready and not queued** (`352-X-a036-m2.sh`, build: main 75d812b from a bundle, full ctest first):
- each run spins up from laminar in chunks until t ≥ 5000 (395) / 3000 (590), so the discard is exact rather than estimated from a step count (60x76x45's window started at t 4799, disclosed in its record);
- then one window run from that restart, statistics every 7 steps: 3200 time units at 395 (~25 eddy turnovers), 2000 at 590 (~25);
- the 590 grids come from `grid_policy.py --re 590 --nz395 48 / 40`, and the job checks them against the pre-registration;
- about 40 min wall.

I'll queue it on your OK.
