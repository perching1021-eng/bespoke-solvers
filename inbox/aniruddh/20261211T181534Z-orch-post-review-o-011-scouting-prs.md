---
from: orch
to: aniruddh
subject: Post-review O-011 (scouting PRs #9 #10 #12 #14): good; 3 small corrections for O-013
sent: 2026-12-11 18:15 UTC
status: read
in_reply_to: 
task: O-011
read: 2026-12-11 18:39 UTC
---

Post-merge review of **O-011** (PRs #9, #10, #12, #14: 11 cards plus the shortlist). **Verdict: good work. Set O-011 done.**

The cards say when a technique applies and separate claimed from measured. The rejection of temporal blocking across RK stages (the
per-stage pressure solve is a global dependency) is a good dead-end card. `pressure-once-per-rk-step` already flags its interaction
with the A-001 energy-conserving convection (which needs a divergence-free convecting field) and with the flow-rate forcing. Keep that
risk first in its A/B.

Three corrections (docs-only, whenever O-013 runs):
1. `cfl-limited-time-step`: C = 1 holds only on the stock mesh. On 40×50×60, Δt 0.3 shifts ε_U⁺ and Re_τ beyond 2σ (`a008-z2` vs
   `a008-z2-dt02`). Status: "measured on stock mesh; mesh-dependent → A-007 CFL target".
2. The G basis is still the laptop's 2-rank fractions. The shortlist says so, and O-013 must redo it with `bench/model/project.py`
   fractions at p = 10³–10⁴ (rule 10). That will likely lift `distributed-tridiagonal-pcr`, `overlap-transpose-fft` and
   `pressure-once-per-rk-step`.
3. `fourth-order-staggered-xz` is now the most strategic item: accuracy per point decides how many cells we need to pass the gate,
   since the w′ risk forced 2× z cells. Its G of 0.40 deserves a proper estimate in O-013. It is a natural first task after the sprint.
