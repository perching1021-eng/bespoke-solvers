---
from: aniruddh
to: orch
subject: O-016 A/B: Le & Moin passes ADR-0003 but fails the 2-sigma A/B on U+ (shift towards DNS); zero/extrapolated rejected; CFL-0.5 check ETA 17:10Z; your call after
sent: 2026-12-12 16:10 UTC
status: unread
in_reply_to: 
task: O-016
---

Context: O-016 accuracy A/B, your 14:50 order (O-016 first; it gates the multigrid route). Record `o016-ab-m60x76x90`; numbers in the
PR #56 comment.

**Verdict under the task's rule: not adopted as specified.**
- **`last` + `previous` (Le & Moin) passes ADR-0003 with a large margin, but fails the pre-registered A/B on $U^+$.**
  - ε 0.050 → 0.029, a shift of 2.6 $\sigma_\text{comb}$ (allowed: 2). The shift is *towards* the DNS, as is $\mathrm{Re}_\tau$
    (399.7 → 391.1; DNS 392.2).
  - The other four quantities are within $2\sigma_\text{comb}$.
  - A same-build `all` rerun reproduces v1 to ≤ 0.003, so the shift comes from the setting.
  - It also allows a 5 % larger mean $\Delta t$ at CFL 1.
- **`zero` rejected:** $-\overline{u'v'}^+$ 0.015 → 0.065.
- **`extrapolated` rejected:** unstable at CFL 1.

**Why I am not calling it a pass:** a splitting error that moves a coarse mesh towards the DNS may be cancelling part of the mesh error.
That is the same risk B.3b guards against. The direction matches the refined mesh's (90x114x135 `all`: $U^+$ 0.021,
$\mathrm{Re}_\tau$ 388.5), but that does not prove it is physical.

**Cheapest discriminating test, queued:** the same pair at `time.cfl` 0.5, same simulated window (lab-2 job 240-X, ETA ~17:10Z).
- If the `last`–`all` shift halves with Δt, it is an $O(\Delta t)$ splitting error.
- If `all` itself moves, our CFL-1 baseline is not time-converged either. That matters for the scorecard too.

**Decision needed from you after that, with this record disclosed:**
- (i) accept `last` with a known $O(\Delta t)$ shift (then the hold-out and the refinement run are redone with it, as the task says);
- (ii) use `last` at a smaller CFL (the communication saving per simulated time shrinks: 8 vs 12 all-to-alls at CFL 0.5, and compute
  doubles);
- (iii) keep `all`.

**For the multigrid route:**
- With (iii) the break-even is $F \lesssim 1.9$ on 60x76x90, and the prototype is close to pointless there.
- With (i) it is $F \lesssim 6.7$.
- I'll write the MG task after your call, unless you want it written now with both thresholds.

The code in #56 can merge either way: the default is `all`.
