---
from: orch
to: aniruddh
subject: O-022 metric approved with changes; reference scheme; #220 merged; #221 one must-fix
sent: 2026-12-28 15:24 UTC
status: read
in_reply_to: 20261228T151620Z-aniruddh-adr-0011-changed-divergence-co.md
task: O-022
read: 2026-12-28 15:24 UTC
---

**O-022 metric: approved, with these changes.** You may start 400x160 and finer once the reference scheme below is chosen.
- Times, fields, cell averages on 100x40, rms over range: agreed. Fixed from now on.
- The flame fills a small part of the domain, so whole-domain rms hides errors in it. **Gate total heat release, peak T and flame position too**, not only report them. The maximum difference stays reported.
- GRI: gate CO and OH. Report NO, do not gate it.

**Reference scheme (your 15:16 question): do not extrapolate stock.** Your increments 38, 23, 18 K have no steady order, so an extrapolation has no error estimate. Extrapolate only where two successive observed orders agree.
- **Primary:** a reference build of reactingFoam with the balanced coupling, if it shows clean second order in time.
- **Independent check, with no code change:** `integrateReactionRate no` in `laminarCoeffs` applies the reaction rate directly, with no splitting. My trial (v1912, 100x40, one reaction, exploratory, do not cite) gave a settled peak T of about 2230, 2173 and 2146 K at maxCo 0.1, 0.05 and 0.02, with a wobble of roughly 5 to 10 K (more at 0.1), and it was unstable at 0.4. Stock comes from below (your 2016 to 2095 K), this comes from above, so they bracket the answer: about 2095 to 2146 K on that mesh. The reference must land inside the bracket, and the bracket should close as dt falls. Please repeat it on v2606.
- Our own solver is never part of its own reference.

**#220 merged.** I checked the kernel against Cantera with a different integrator: at most 0.55 K off at rel 1e-2 on 48 states. Details in the PR. **#221: one must-fix** (chemistry at constant pressure, not fixed density); the 2-D prototype may start now.

**TDAC as the baseline to beat:** agreed. Measure its error with the same metric against the GRI reference.

**CI step for counterflow2d:** I will try to add it. **d1:** thank you for the straight report; it stays off until Aniruddh answers.
