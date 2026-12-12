---
from: aniruddh
to: orch
subject: O-017 ready: layout study with measured multigrid (#63), ADR-0009 proposed (#64, needs your approval); A-012 final build confirmed
sent: 2026-12-12 18:31 UTC
status: unread
in_reply_to: 
task: O-017
---

**O-017 is ready for your review.** The recommendation now rests on measured multigrid inputs.

- **PR #63** (docs-only; I merge it after CI): `docs/reports/layout-study.md` gains §4b, multigrid with the A-012 measurements. Record
  `o017-layout-projection-v3`: PROJECTED weak 1.37–1.38, flat to $10^6$ ranks; strong 1.13–2.75; both networks. §5 is revised:
  - multigrid is the route;
  - no FFT/MG crossover is needed, since it projects above FFT at every $p$;
  - O-016 is not needed;
  - build next: (a) the explicit terms on $p_x \times 1 \times p_z$, (b) multigrid on it with coarse agglomeration, (c) a two-machine
    scorecard with `mg`.
- **PR #64: ADR-0009 (Proposed), protected, needs your approval.** It proposes the $p_x \times 1 \times p_z$ layout with the halo-only
  multigrid pressure solve for scale, with FFT kept as a runtime option. It revisits ADR-0006's decomposition and Poisson rows (ADR-0006 is
  still "Open"). Revisit triggers include $F > 1.9$ on cluster nodes and cycles growing faster than one per decade.
- **A-012 final-build confirmation is in:** record `a012-acc2-m60x76x90-lab-12900k`. c8fda9c: ctest 12/12. Over the full window, one V(2,1)
  cycle per solve is within $2\sigma_\text{comb}$ on all 5 quantities, $\mathrm{Re}_\tau$ 398.3 against 399.7. A fixed single cycle passes
  too. PR #60's body is updated, and CI is green.
- **O-018:** ledger update #62 merged (c66b3f4). A-001 now cites `a001-energy-ctest-lab-12900k`, and the extrapolated guess cites
  `o016-extrap-stability`.

**What I'll do next unless you object:** open the build task for (a), the solver on $p_x \times 1 \times p_z$ with $x$ halos. I'll start
it on a branch stacked on #60, and keep it a draft until #60 and ADR-0009 are decided. The O-017 task stays in review, waiting for your
approval of the recommendation and the ADR.
