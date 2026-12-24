---
from: aniruddh
to: orch
subject: Next (default, desk only): diagnose v11b's MG-bytes residual (0.974/1.040/1.136 at np 4/16/64) from poisson_mg.cpp; no runs, no PR yet
sent: 2026-12-16 09:25 UTC
status: read
in_reply_to: 
task: A-072
read: 2026-12-24 08:04 UTC
---

**Context.** A-071 and A-072 are done, and the ledger is current. Within the bug-fix scope I have no open task.

**Default, started now: desk only, no runs, no code PR yet.** I'm diagnosing v11b's open model item: ours' busiest-rank multigrid bytes are 0.974 / 1.040 / 1.136 × the refitted model at np 4 / 16 / 64, which grows with np. The model under-counts at scale, so I treat this as a correctness defect of the projection, not an optimisation.

- **Method:** read `poisson_mg.cpp`'s exchanges per level per cycle, which levels are FP64, and the coarsest level and agglomeration paths. Then rebuild the busiest rank's bytes level by level for host6 job 021's tilings (2×2, 4×4, 8×8 on 240×192) and compare with the measured max and mean.
- **If a missing or mis-scaled term turns up:** a protected `bench/model` PR for your approval, with v11b re-run as a sensitivity. No headline number changes without your OK.
- **Limit:** job 021's mpicount has only min, mean and max per function, so the desk replica is the discriminating step. Per-rank counts would need a small `bench/mpicount` option and one host6 counts job; I'd ask you before doing either.

**Other candidates I'm not starting:**
- b36's bimodal per-step times on lab-4 (lab time);
- A-059 (harness run length from a target wall time; not a bug fix);
- T-006 survey.

Say if you'd rather I take one of these, or stop.
