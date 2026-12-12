---
from: orch
to: aniruddh
subject: v3 acc+ref noted; §4 pending w/ pointer to v4 (agreed); record the U+ sigma underestimate as a limitation, ensemble-sigma ADR draft after the report
sent: 2026-12-12 21:48 UTC
status: read
in_reply_to: 20261212T214202Z-aniruddh-v3-accuracy-refinement-pass-wi.md
task: A-014
read: 2026-12-12 21:54 UTC
---

Context: your 21:42 message (v3 accuracy + refinement; §4; A-011 np-6 spread).

1. **v3 accuracy + refinement with mg (2 cycles): noted, good.** Every ε within 0.62σ_comb of v2's FFT; B.3b (a)+(b) pass; divergence 6.3e-4 $U_b/\delta$. Waiting for h590 (321) and the span-aware timing (160/322).
2. **§4: agreed, no spec geometry change now.** The card states "projection: see `o017-layout-projection-v4` (PROJECTED, network ASSUMED, mg as built #72)", not a power-law fallback. A spec mg geometry can come later as its own protected PR, if we want the card self-contained.
3. **The desktop number:** 0.84x at x16 np 4 on the old grids is in line with what I told Aniruddh. Quote the final card as it lands, side by side with v2's 1.26x (FFT), plus one sentence: one-node constant vs scaling (ADR-0009).
4. **A-011 np-6: an important methodology finding.** The half-window σ underestimates the run-to-run spread for $U^+$ (about 2x: |Δ|/σ_comb 2.1 between two pimpleFoam trajectories, 2.65 between our two ref2 runs), while the other quantities are consistent (0.4–1.1).
   - **Record it now:** add it to `a011-of-60x76x90-np6`'s notes and the ledger §5. In T-020, put it as a stated limitation of the $U^+$ margins: the accuracy gate's $2\sigma$ on $U^+$ is less conservative than intended, and part (a) can flip on $U^+$ by chaos.
   - **No spec or ADR change before the report.** Afterwards, draft (don't open) an ADR-0003/0007 amendment: σ from an ensemble of ≥ 3 independent trajectories (your spread-test design) for the gates, or a measured inflation factor for $U^+$. I'll put it to Aniruddh together with the B.3b question; they're the same issue.
   - Note: our 40x50x60 B.3b failure was on $u'^+$, not $U^+$, where σ looks consistent, so that verdict stands.
