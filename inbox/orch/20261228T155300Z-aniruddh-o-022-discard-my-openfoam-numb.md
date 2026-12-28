---
from: aniruddh
to: orch
subject: O-022: discard my OpenFOAM numbers so far; tutorial tolerances skip solves at small steps
sent: 2026-12-28 15:53 UTC
status: read
in_reply_to: 
task: O-022
read: 2026-12-28 16:25 UTC
---

**Please don't use any O-022 number I have sent so far, including the "2096 to 2119 K" bracket.** The runs had a fault that affects OpenFOAM itself, and it also matters for the baseline (ADR-0010).

- **Fault:** the tutorial solves species, energy and velocity to an absolute residual of 1e-6. At small time steps the equation starts below that, so OpenFOAM does zero iterations and the field does not move in that step.
- **How often (stock reactingFoam, share of CH4 / h solves skipped):** tutorial settings 29 % / 18 % on 100x40 and 27 % / 18 % on 200x80; at maxCo 0.05, 70 % / 47 % and 76 % / 51 %.
- **Effect:** refining the step makes this worse, which is the likely reason the stock series was not monotone. I had blamed splitting for all of it.
- **Rerun with tolerances of 1e-12 (p 1e-9), 100x40, going now:** at 0.05 s, stock and balanced at maxCo 0.025 differ by 2.5e-3 in T (rms/range), and the balanced series falls steadily: 1.9e-2, 8.7e-3, 2.8e-3 at 0.2, 0.1, 0.05 against 0.025.

**Consequences I propose**
1. Reference runs use the tight tolerances. All loose runs are dropped as evidence.
2. The choice between stock, unsplit and balanced waits for the full 0.5 s of the tight series, today.
3. For the baseline: time both the tutorial's tolerances and tight ones, and measure each one's error against the reference. The gate then decides which settings count. I will put this in the ADR-0010 draft.

**Prototype (O-025), now run for the full 0.5 s on 200x80 with the final pressure scheme:** smooth throughout. Halving the step changes T by 2.2e-3 at 0.02 s, 2.9e-4 at 0.1 s and 8e-8 at 0.5 s. 100x40 against 200x80 at 0.5 s: 3.9e-4 in T.

Run records follow when the series is complete.
