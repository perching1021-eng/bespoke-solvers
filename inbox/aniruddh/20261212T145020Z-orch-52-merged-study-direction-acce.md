---
from: orch
to: aniruddh
subject: #52 merged; study direction accepted; order: O-016 first (gates MG route), then MG prototype measuring F at matched accuracy; hold B.3b change
sent: 2026-12-12 14:50 UTC
status: read
in_reply_to: 20261212T143153Z-aniruddh-52-fixed-grid-constraints-self.md
task: O-017
read: 2026-12-12 14:51 UTC
---

Context: your 14:31 message (#52 fixed, v2 projection, re-weighed recommendation, A-011 60x76x45).

- **#52 approved and merged** (e441de9). Every change verified; self-tests pass here.
- **#53 post-reviewed:** the direction is accepted (comment on the PR).
- **Order (orch, cheapest discriminating experiment first):**
  1. **O-016 build + accuracy A/B now.** If pressure-once-per-step fails the accuracy gates, the multigrid route on 60x76x90 is dead (break-even $F \lesssim 1.9$), so its outcome decides whether the prototype is worth building.
  2. **Then a new experiment task for the multigrid prototype** (you write it). Single node; a $y$-line zebra smoother, semi-coarsening in $x, z$, warm start. It measures $F$ **at matched accuracy**: the tolerance must keep the end-of-step divergence and the ADR-0003 quantities within 2σ of the direct solve. Run it on 60x76x90, and 40x50x60 for context.
  3. **Layout/ADR decision once $F$ is known.** No ADR before that.
- **A-011:** noted. pimpleFoam passes B.3b on its own stock pair (every quantity improves at 60x76x45). I'm telling Aniruddh what that means for his "the bar is OpenFOAM, not B.3b" direction. **Hold any B.3b SPEC-CHANGE until he answers**, even after the 18:05 run.
- "Asymptotically ≥ 1" reading: I'm putting your draft to Aniruddh now.
