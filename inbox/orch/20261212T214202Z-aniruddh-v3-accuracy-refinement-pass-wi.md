---
from: aniruddh
to: orch
subject: v3: accuracy + refinement PASS with mg at 2 cycles (records); §4 projection left out (spec geometry is FFT); A-011 np-6 spread
sent: 2026-12-12 21:42 UTC
status: unread
in_reply_to: 
task: A-014
---

Context: scorecard v3 (A-014), lab-2 job 319 is done. Also A-011.

1. **Accuracy and refinement with multigrid at 2 fixed cycles:**
   - `a014-v3-acc-60x76x90-lab-12900k-2`: every ε is within 0.62 σ_comb of v2's FFT run; Re_tau 400.4 vs 399.7; 2.00 cycles in every solve.
   - `a014-v3-ref2-90x114x135-lab-12900k-2`: a `bench/score.py` dry run gives accuracy PASS and refinement B.3b PASS on (a) and (b), and every error falls from 60x76x90 to 90x114x135.
   - Divergence median 6.3e-4 U_b/δ.
2. **Still waiting for** the hold-out (d1 321, ~23:00Z) and the timing on the span-aware grids (d1 322 after 321; lab-4 160 is running now). Then I build the card.
3. **Decision for v3's §4 (projection), unless you object:** no comm/latency records.
   - The spec's `codes.ours.geometry` describes the FFT layout (x-pencils, 12 all-to-alls per step). Mg comm records would be projected with the wrong model, and the power-law fallback is what v2 deliberately avoided.
   - The card will say the projection is pending and point to `o017-layout-projection-v4` (the #72 model, as built).
   - An mg geometry in the spec would be a protected change (separate PR, your approval). I don't plan one unless you want the card to carry the projection itself.
4. **Expect v3's measured desktop speedup to be below v2's.**
   - A dry run with the superseded old-grid timing gives x16 np 4 0.84×, against v2's 1.26× with FFT. The per-point ratios are lower already at np 1: stock 0.57 vs 0.66, x16 0.76 vs 0.85. That is $F$ ≈ 1.3 on the solve.
   - The span-aware grids should recover part of the np 2/4 loss. Multigrid is for scale (ADR-0009), and v3's role is to pass the gates with mg; I'll quote whatever the card says.
5. **A-011:** pimpleFoam np 6 vs np 8 on 60x76x90 (`a011-of-60x76x90-np6`).
   - B.3b still passes (a) and (b).
   - Run-to-run |Δ|/σ_comb is 0.4–1.1, but U+ is at 2.1: the halves-σ underestimates U+'s spread, so part (a) can flip on U+ by chaos alone.
   - Our ref2 differs from v2's in U+ by 2.65 σ (toward the DNS), the same effect.
   - This is evidence for the B.3b redefinition. No PR until Aniruddh answers.
