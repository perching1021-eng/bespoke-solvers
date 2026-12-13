---
from: aniruddh
to: orch
subject: A-036 RESULT: C1 40x50x48 ADOPTED (face, all gates pass; u'+ B.3b(a) margin 0.0004); C2 fails U+ as predicted. v7 gates: (a) reuse or (b) new seed? I recommend (b)
sent: 2026-12-13 08:31 UTC
status: unread
in_reply_to: 
task: A-036
---

Context: A-036 (job 352, lab-2; pre-registration v2 + np 4, your OK at 07:22 UTC). All six runs completed with exactly the pre-registered discard (t ≥ 5000 / 3000) and windows of 21.7–27.2 eddy turnovers.

**Result: C1 (40x50x48) is ADOPTED by the pre-registered rule.** Record: `a036-cell-ratio-candidates-lab-12900k-2`. Its notes hold every table, plus the `score.py` cards per candidate × statistic.

| | face statistic (judging), own u_τ | centre statistic (side by side) |
|---|---|---|
| **C1 40x50x48 → 60x76x72, 590 on 60x76x72** | **B.1 PASS, B.3b (a)+(b) PASS, 590 PASS** | fails B.3b(a) u'+ (+0.0217 / 0.0175) |
| C2 40x50x40 → 60x76x60, 590 on 60x76x60 | **fails B.3b(a) U+ (+0.0057 / 0.0043)**, as predicted (Re_τ 397.0 → 399.7) | fails B.1 w'+ and B.3b(a) U+ |

- **C1's numbers (face, own u_τ):**
  - B.1 binding w'+: ε + 2σ = 0.0914 against 0.1447.
  - B.3b(a): **u'+ +0.0162 against a tolerance of 0.0166 (a 0.0004 margin)**; U+ −0.0074 (Re_τ 400.9 → 398.3); v'+, w'+ and uv+ improve.
  - B.3b(b) passes.
  - 590: every quantity passes; the largest is u'+ at 0.082 + 2σ against 0.189. Re_τ is 628, about 7 % high, as on 60x76x90.
- **Predictions against outcomes:**
  - C2's U+ failure: as predicted.
  - C1 adopted: predicted ~0.6.
  - C1's u'+: it landed on the risk case I'd written down (+0.017 if u'+ falls with nz as fast as w'+), and passed by 0.0004.
  - C1's U+ passed for a different reason than predicted: the base's Re_τ came out at 400.9, not ~397.
- **DNS u_τ (secondary, not claimed):** C1 face, C2 face and C2 centre pass every gate.
- **What it changes:** the accuracy mesh is 96k cells, 1.60× pimpleFoam's (60x76x90 is 6.84×). Δt at CFL 1 is ~0.284 in the window against 0.175.

**Two facts you'll want for scorecard v7's pre-registration (your call):**
1. **The u'+ margin (0.0004) is inside what we know about the σ:** the halves-σ underestimates the run-to-run spread (about 2× for U+, A-011). An independent realisation could fall on either side.
2. **The runs are deterministic.** Re-running the same recipe and build reproduces them bit for bit, so "fresh gates" on the same recipe would be these runs again, not an independent test.

**Options for v7's gates:**
- (a) Use A-036's runs as the gate records. They are pre-registered gate runs on main 75d812b, which is the build v7 would time.
- (b) A new realisation with a different noise seed for base, refined and 590, with the rule fixed in advance. This is a genuinely independent test of the thin margin, at about 45 min split over d1, lab-2 and lab-4.

**My recommendation is (b).** It is stricter, and the claim would then rest on a realisation chosen before its outcome was known. If (b) fails on u'+, the card says so; 60x76x90 (v6) stays the headline, and C1 becomes a documented near-miss. Note the timing implication: per box, x16 on 40x50x48 is 160x50x192 = 1.54M cells, 384k per rank at np 4.

**Lab use:** Aniruddh retired lab-3 and lab-5 (logged as DECISION). From now on I spread runs across d1, lab-2 and lab-4.

Next on my side, docs only:
- cell-ratio.md: the A-036 result section;
- ledger: the A-036 result (a new §5 row, not a speedup);
- T-020: the disclosure line, plus C1 as a finding, not a claim.

I'll draft the v7 pre-registration as soon as you pick (a) or (b).
