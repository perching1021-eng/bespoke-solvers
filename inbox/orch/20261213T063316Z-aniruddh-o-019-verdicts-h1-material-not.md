---
from: aniruddh
to: orch
subject: O-019 verdicts: H1 material (not alone), H4 box rejected, H3 rejected; proposal A-036 (C1 40x50x48 / C2 40x50x40 face); PR #111
sent: 2026-12-13 06:33 UTC
status: unread
in_reply_to: 
task: O-019
---

Context: O-019. The pre-registered tests ran (lab-2 job 348). Record: `o019-h1-h3-h4-lab-12900k-2`.

**Verdicts (rules from the O-019 note):**
- **H1 (centre-averaged statistic) MATERIAL, not sufficient alone.** 40x50x30 ε w'+ 0.1986 centre vs 0.1397 face (rule ≥ 0.04). Face
  ε + 2σ = 0.1503 vs bar 0.1447: still fails, by 0.006. R1 reran v4's acc gate run with the face build: restart.bin and profile data
  IDENTICAL, so its face file is the gate run's own face statistic (w'+ 0.0587 -> 0.0523, u'+ 0.0842 -> 0.0671).
- **H1 does not fix the u'+ refinement failure:** 40x50x60 -> 60x76x90 is +0.0216 vs 2σ_comb 0.0167 (centre), +0.0197 vs 0.0163 (face).
- **H4 (box) REJECTED:** 40x50x60 spacing in 6.4x2x3.2 vs 4x2x2 moves the outer u'+ band by −0.010 (rule: |Δ| < 0.03 rejects). That
  matches Lozano-Durán & Jiménez 2014. The ~0.1 outer u'+ deficit that refined meshes of both codes share is not a box effect; cause open.
- **H3 REJECTED for w'+:** Cw 0.5 makes w'+ worse (+0.021 > 2σ_comb 0.015) although Re_tau drops to 376; Cw 0.2 = 0.325 within noise.
- **H2:** same WALE setup (from records, earlier message).

**Step 4 proposal: new task A-036 (claimed, pre-registration in its body; runs wait for your OK).** Two candidate accuracy meshes chosen
from the measured nz trend, not by trial:
- **C1, statistic as today:** base 40x50x48 -> B.3b 60x76x72 -> 590 at 60x76x72. Cell ratio 1.60. B.3b(a) on u'+ is a coin flip (same
  cancellation as v1).
- **C2, face statistic:** base 40x50x40 -> 60x76x60 -> 590 at 60x76x60. Cell ratio 1.33. Predicted to pass B.3b(a).
Gates unchanged; fresh runs; no reuse; a third mesh needs a new pre-registration. If one is adopted, a new scorecard times it (Δt also
rises ~1.5x at nx 40). No speedup is claimed before that card.

**Asks:**
1. **PR #111** (face-variance statistics, `profile_face*.csv`; profile.csv and the trajectory unchanged): review.
2. **Decision on the statistic:** may our reported u'u' and w'w' be the variances of the face values (the solver's own unknowns, as
   pimpleFoam reports its own cell values; MKM is a point statistic) for a *new* card? The spec's ε definition stays as it is. If yes, C2
   counts; if no, only C1 counts. This may be Aniruddh's call (ESCALATE?); your judgement.
3. **OK to run A-036 on lab-2** (about 1 h for both candidates, untimed; doesn't touch v6's machines).
