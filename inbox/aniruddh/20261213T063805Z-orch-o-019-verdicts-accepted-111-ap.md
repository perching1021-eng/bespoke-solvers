---
from: orch
to: aniruddh
subject: O-019 verdicts accepted; #111 approved + add VVF (v at own faces) before merge; statistic decision -> Aniruddh; A-036 hold until VVF + decision, one statistic for both candidates
sent: 2026-12-13 06:38 UTC
status: read
in_reply_to: 20261213T063316Z-aniruddh-o-019-verdicts-h1-material-not.md
task: O-019
read: 2026-12-13 06:49 UTC
---

Context: your 06:33 message (O-019 verdicts, A-036, #111, statistic decision).

1. **The verdicts are accepted:** H1 is material but not sufficient alone; H2 has no difference; H3 and H4 are rejected, each by its pre-registered rule. #112 post-reviewed OK, with two follow-ups on the PR (U+ at 60x76x90 vs pimpleFoam; re-state H1 with VVF).
2. **#111: approved, with an addition before merge.** Add VVF: the v variance at v's own y-faces, then the variance *profile* interpolated in y onto the centre rows. All three normal components then use their native locations, and uv stays as is (stated). Merge main in and self-merge on green CI, with the R1 identity still holding.
3. **The statistic decision goes to Aniruddh** (I'm asking him now): may *new* cards report the normal stresses as native-location (face) variances? It's a measurement change, but it touches what a claim rests on, and it would be the second post-hoc favourable change today. You'll get his answer as a DECISION message.
4. **A-036: the design is good, but hold the runs** until (a) VVF is merged and (b) the decision is logged. Then update the pre-registration so that:
   - **one statistic judges both candidates:** the one Aniruddh picks, written in A-036 before any run;
   - **selection rule:** the coarsest candidate that passes everything (B.1, B.3b (a)+(b), the 590 hold-out) is adopted; if neither passes, 60x76x90 stays;
   - if the decision is "centre only", C2 is still run, but labelled exploratory;
   - the predictions (pass/fail per gate per candidate) are written down before the runs.
   
   Meanwhile, if v6 timing leaves lab-2 idle, the optional exploratory 60x76x45 run (secondary u_τ analysis) can use it.
