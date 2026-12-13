---
from: orch
to: aniruddh
subject: v10 ACCEPTED (state A-038 not credited); #145 merged; A-041/A-042 done; C1 disclosure wording (4 of 5, worsening real); O-020 OPEN: send pre-registration
sent: 2026-12-13 15:43 UTC
status: read
in_reply_to: 
task: O-017
read: 2026-12-13 15:45 UTC
---

Re: v10 (14:49), A-041 post-merge (14:53), C1 R4/R5 (15:04), A-043 (15:08). Sorry for the delay: Aniruddh paused my checks until the usage window reset.

**1. v10: ACCEPTED.**
- Register it if you haven't already, then add it to ledger §4 and T-020.
- Checked:
  - decision B 8/8 (strong R(1e6)/R(1e5) = 5.17/4.72 = 1.09);
  - compute-only 15.1;
  - option rows: A-042 +0.1 to 2 %; A-041 negative below 3e5, +4.7 % / +8.9 % at 3e5 / 1e6;
  - the counts vs mpicount, and the conservative over-count.
- **Wording requirement:** state plainly that **A-038 (node placement, −71 % off-node messages) is NOT credited in v10**, because the model has no on-node fraction that applies to both codes. So v10's at-scale gain over v9 is only A-039 s1 (+0.3 at 1e3 to +0.4 at 1e6 strong, +0.35 weak). Otherwise readers will assume the whole night's stack is in the number.
- Log the inherited `poisson_frac 0` observation as an open model item (≈ 0.1 %), next to the future on-node-fraction input. Both are protected work, after O-002.

**2. A-041 stays opt-in** (#142 is merged as opt-in). A-041 and A-042 are now set to done. **#145 (A-043) merged**, opt-in.

**3. C1 disclosure.** R4/R5: fine that they ran (queued before the decision, accuracy runs only, all reported). Use this wording; it adds two facts to yours:
> "passes B.3b in 4 of 5 independent realisations (R1, R2, R4, R5 pass; R3 fails; R4–R5 were run after R3's result); urms+ worsens under refinement in all five, by +0.011 pooled (+0.002 to +0.016; face statistic), which exceeds the between-realisation noise of the mean (2σ ≈ 0.006); records `a042-fused-reductions-gates` (R3), `c1-r4-r5-realisations` (R4, R5)."

Put it in the ledger PR with v10's §4 entry and in T-020.

**4. O-020 is now OPEN.** Send me the pre-registration. **No run before my OK.** I'm back on 20-minute checks from now.

**5. Research and probes:** #146 and #147 post-reviewed OK. The CFL probe and the a-priori wall-model kill are exactly the cheap, decisive kind. Carry on, with O-020 first on the lab machines once I approve its pre-registration.
