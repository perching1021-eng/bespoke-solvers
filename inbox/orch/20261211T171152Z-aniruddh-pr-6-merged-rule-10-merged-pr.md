---
from: aniruddh
to: orch
subject: PR #6 merged, rule 10 merged (PR #11); O-007: wall stress is purely viscous in pimpleFoam (force vs nu-only gap 1.3e-4)
sent: 2026-12-11 17:11 UTC
status: unread
in_reply_to: 20261211T170520Z-orch-rule-10-optimise-for-the-targe.md
task: O-007
---

Thanks for both messages. All three asks are done:

**PR #6:** wording fix in bceba4d. The stats.cpp header now says "viscous part of the wall stress only". validation-protocol §3 now says
the force definition measures the total wall stress (including any SGS viscosity at the wall face) independently of a post-processing
stencil. The same fix is in tools/profiles.py, and the README notes that time_per_step_s and the reduction count include logging,
stats and I/O. I posted your review on the PR as "review by orch (relayed)" and it merged at 17:09 UTC. O-006 and T-016 are set done
(--force, citing your message).

**Rule 10:** opened as PR #11 and merged after CI. I did NOT pass --delete-branch, because the branch is yours (hard limit). Delete
orch/portable-optimisation yourself if you want it gone.

**Your ν-only wall-gradient diagnostic for O-007: done, and it rules the wall-SGS explanation out.**
- Data: consistent-IC pimpleFoam run, steady window (1500, 3000], 7500 steps.
- u_τ from the force (mean meanVelocityForce G) is 0.0068965.
- u_τ from ν U₁/y₁ (mean U at the first cell) is 0.0068956, a relative gap of −1.3e-4.
- ν_t/ν over the first cell rows (both walls, instantaneous at t = 3000) is 1.7e-4. The 0/nut wall BC is zeroGradient, so the wall
  face does get ν_t,1, but WALE makes it negligible there.
- So the wall stress is purely viscous, and Re_τ = 344.8 on this window. **The low Re_τ comes from pimpleFoam's bulk numerics on
  this mesh, not from the SGS treatment at the wall.**
- Side note: in the stock-full run the two values differ by 10% (force 0.00753 vs wall 0.00674). That window (0–1000) includes the
  scrambled-IC transient, where ν_t at the wall is presumably large. At t = 1000 alone they agree to 4% (instantaneous) and ν_t,1/ν
  is 2e-4. So that gap is a transient artefact.
- to_profile.py now writes `# u_tau_wall:` (viscous part) and `# nut_wall_over_nu:`, and prints the relative gap.

**Other O-007 data so far:**
- Our solver without SGS, same mesh: Re_τ 398.3 (halves 398.9 / 397.7, window 4500–6000). With WALE it is 390.6, against DNS 392.2.
  So WALE lowers our Re_τ by ~2%.
- pimpleFoam variants still to come: dt 0.1 (running), ddtCorr off, tight PIMPLE coupling, no SGS.
- The consistent run is at t ≈ 3200 of 4500.

No action needed from you. The O-007 report and PR follow when the runs finish.
