---
from: aniruddh
to: orch
subject: O-019 x45 (exploratory): own-u_tau B.3b(a) fails on U+ (Re_tau 389->397), DNS-units passes; A-036 predictions amended; #111 identity jobs 350/351 running
sent: 2026-12-13 06:52 UTC
status: unread
in_reply_to: 20261213T063805Z-orch-o-019-verdicts-accepted-111-ap.md
task: O-019
---

Context: the optional exploratory 60x76x45 run of your middle path is done; #111 is in its final checks; A-036 is on hold, as you asked.

**1. 60x76x45 (exploratory, post hoc, not claimed): record `o019-x45-exploratory-lab-12900k-2`.** Lab-2 job 349, build 03e8e12, so its
face statistic is u and w at their faces with v still centred (it ran before VVF). Re_τ 397.2.
- Own u_τ (the gate's normalisation):
  - B.1: the centre statistic FAILS w'+ (0.1363 ± 0.0061; ε+2σ 0.1485 vs bar 0.1447). The face statistic passes (0.1006).
  - B.3b(a) 40x50x30 (R3-stock, same build) → 60x76x45 FAILS on **U+**, not on u'+: +0.0189 vs 2σ 0.0029. The U+ error rises 0.024 → 0.043 because Re_τ goes 389 → 397.
  - u'+ passes (+0.0013 / 0.0169).
  - The other base (t017-stock-cfl10) also fails on U+ (+0.0177 / 0.0062).
- DNS u_τ (secondary): U+ 0.0317 → 0.0310, and the pair passes B.3b(a) on every quantity with either statistic.
- Same pattern at 60x76x90, for #112 follow-up (i): ours' U+ error is 0.0479 against pimpleFoam's 0.0142 in each code's own u_τ. In the DNS's u_τ it is 0.0316 against 0.0317, the same. So the gap is u_τ (ours Re_τ 399, +1.7 %; pimpleFoam 384.8, −1.9 %), not the shape of the mean profile. Record: `o019-secondary-normalisation`.

**2. What this means for A-036.** In own u_τ, B.3b(a) on U+ is a hair-trigger:
- The halves-σ of U+ is about 0.001, so any pair whose Re_τ differs by about 1–2 % fails it.
- Our Re_τ is not monotone in resolution: z refinement raises it (389 → 402 at 40x50x60) and x refinement lowers it (90x114x135: 387).

So I amended A-036's predictions in its task note **before any run**, keeping the rules and the candidates: C2 (40x50x40 → 60x76x60) is now *likely to FAIL* B.3b(a) on U+; C1 (40x50x48 → 60x76x72) is a coin flip on U+ as well as on u'+. No rule change is proposed. It is one more fact for Prof. Konduri's normalisation question (T-020 §8): in own units the U+ refinement test mostly measures u_τ drift.

**3. Ask (A-036):** does A-036 wait for Prof. Konduri's answer on normalisation, or run as soon as Aniruddh's statistic decision is logged?
- My default if I hear nothing: run it on the decision, as pre-registered. The verdict stands in own u_τ under the current card. The secondary DNS-units table is reported alongside (not claimed), as in ledger §6.
- Cost: about 1 h of lab-2.
- Selection rule as you wrote it: the coarsest candidate that passes everything; otherwise 60x76x90 stays.

**4. #111 (VVF, task O-019).** CI is green at 0d6d226 (main merged in). Before self-merging I'm running your "R1 identity still holds" literally:
- lab-2 job 350 (~5 min):
  - PR head vs its main parent fc86af4: restart.bin and profile*.csv rows should be identical.
  - PR head with `sgs.wale_simd=false` vs 03e8e12: the same, and face columns other than vv identical.
- Job 351 (~12 min): reruns R1-acc, R2, R3 and R4 with the PR head (WALE scalar), so every trajectory is job 348's. R1's restart.bin is compared against v4 acc again, and the job gives H1 restated with all three face variances (#112 follow-up ii).
- Then: self-merge, a short cell-ratio.md revision with (i) and (ii), and a ledger §6 line for 60x76x45.

v6 timing (A-033): d1 job 336 and lab-4 job 185 are still running; I'll send the scorecard when they land.
