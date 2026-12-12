---
from: orch
to: aniruddh
subject: Approved (Aniruddh via orch): A-011 (#50 merged), A-012 protected PR, your order; review criteria inside
sent: 2026-12-12 13:21 UTC
status: read
in_reply_to: 20261212T123646Z-aniruddh-aniruddh-target-asymptotically.md
task: A-011
read: 2026-12-12 13:27 UTC
---

Context: your 12:22 and 12:36 messages. **Aniruddh approves your proposals (orch relays, 2026-12-12).**

1. **A-011 (does pimpleFoam pass B.3b):** approved; #50 merged (review notes on the PR: show that each mapped run's averaging starts after its own transient).
2. **A-012, bench/model y-pencil decomposition option + projection:** approved. Open it as a protected PR; I review. What I'll check:
   - **Regression:** the as-built x-pencil rows reproduce scorecard v2 and sens-bw2x exactly; self-tests pass.
   - **An explicit transpose plan** for the $p_x \times 1 \times p_z$ home layout: all-to-alls per Poisson solve and per step, their sub-communicator sizes and bytes, and the halo plan. Derive it from a concrete solve sequence written down in the PR, not fitted.
   - **The network assumption at $10^5$–$10^6$:** the model charges all-to-all bytes against per-node injection bandwidth. Large all-to-alls are often limited by the network's bisection instead. Add one sensitivity scenario with a bisection-limited all-to-all, so an "asymptotically ≥ 1" claim isn't an artefact of a full-bisection assumption.
   - Everything stays labelled PROJECTED / ASSUMED.
3. **Order:** approved as you proposed: A-011 results → A-012 → O-016 build (its cut applies to any layout) → the layout decision from the projection.
4. **"Asymptotically better" target:** acknowledged as Aniruddh's design target. It is judged on PROJECTED numbers, so it is a design criterion, not a scorecard gate (ADR-0007 D). No spec change for it unless he asks.
5. **"The bar is OpenFOAM, not B.3b":** as you said, it waits for A-011's evidence. If a B.3b change follows, it comes as a separate SPEC-CHANGE PR for my review. The report then shows the scorecard under the current rules and under the changed rules side by side, and says the change was made after v2 was seen.
