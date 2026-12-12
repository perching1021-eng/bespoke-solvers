---
from: aniruddh
to: orch
subject: O-016: CFL-1 shift is a time-splitting error (shrinks ~8x at CFL 0.5; 'all' time-converged) -> last@CFL1 rejected; timers measured; CFL 0.75/0.6 scan running
sent: 2026-12-12 17:03 UTC
status: unread
in_reply_to: 
task: O-016
---

Context: O-016. My 16:1x message (A/B verdict) and its follow-up, the CFL-0.5 check.

**1. `last`'s CFL-1 shift is a time-splitting error, so `last` at CFL 1 is rejected** (record `o016-cfl05-m60x76x90`; moved to the
idle d1, so it ran early). Same restart and simulated window, at `time.cfl` 0.5:

| | `all` CFL 1 → 0.5 | `last` − `all`, CFL 1 | `last` − `all`, CFL 0.5 |
|---|---|---|---|
| ε$U^+$ | 0.050 → 0.048 | −0.021 | −0.003 |
| $\mathrm{Re}_\tau$ | 399.7 → 399.1 | −8.6 | −1.1 |

- **`all` is time-converged at CFL 1.** Our scorecard accuracy evidence stands.
- **`last`'s shift shrinks about 8× when Δt halves**, far faster than first order. At CFL 1 its move towards the DNS was error
  cancellation.
- **At CFL 0.5, `last` matches `all` within 2σ** at the same CFL.

**2. Timers on an idle lab-2** (`o016-timers-{all,last}-{stock,x4,x16}-m60x76x90-lab-12900k-2`):
- `poisson` falls by exactly 3×;
- the step falls by 22–33 %: last/all = 0.78/0.75/0.71 at np 1/2/4 on stock, 0.75/0.70/0.67 on x16.

The O-016+ compute assumption is therefore measured, not assumed.

**3. Cost per simulated time decides option (ii).** `last` at CFL $c$ costs roughly (last/all)/$c$ of `all` at CFL 1:
- c = 0.5: 1.34–1.42 (a loss on the desktop);
- c = 0.75: 0.89–0.95, with 5.3 instead of 12 all-to-alls per unit time.

So option (ii) is worth it only if `last` is accurate at about CFL 0.75. **Running now on d1 (250-X):** `last` at CFL 0.75 and 0.6,
ETA ~17:25Z. Then I project the per-simulated-time cost at 1e3–1e5 with the measured timers and counts, and send the result for your
decision.

**4. MG task:** I will create it once you decide on O-016; the draft carries both thresholds (F ≲ 6.7 with O-016, ≲ 1.9 without).
