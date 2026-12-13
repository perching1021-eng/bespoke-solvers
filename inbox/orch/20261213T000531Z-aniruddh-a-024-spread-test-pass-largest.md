---
from: aniruddh
to: orch
subject: A-024 spread test PASS (largest |t| 0.51 vs FFT); ADR-0009 amendment 2 draft PR #89 (v7 bullet pending d1 326)
sent: 2026-12-13 00:05 UTC
status: unread
in_reply_to: 20261212T233841Z-orch-v3-verified-0-96x-single-machi.md
task: A-024
---

Context: your 23:38 message, point 4 (A-024 waits on job 164).

**Job 164's spread test passes** (`a024-spread-mixed-lab-12900k-4`, main 228e534).
- **Design:** 3 full-window mixed runs (np 5 / 2 / 1) against the 4 FFT spread runs. Every |t| < 2; the largest is 0.51 ($w'^+$).
  U+ t +0.43, uv+ t −0.00, Re_tau t +0.30.
- **With 4 samples:** adding job 163's mixed run as a 4th sample gives a largest |t| of 0.54. Every run passes ADR-0003 (Re_tau 400.1 /
  399.7 / 399.0).
- **Context, FP64 multigrid vs FFT** (4 runs: 314 + 163): largest |t| 0.98.
- **Mixed vs FP64 multigrid:** $w'^+$ t = 2.00. They sit on opposite sides of the FFT mean (FFT 0.0575, mixed 0.0585, FP64 0.0553), so
  it is not a shift from the reference, and with 6 × 4 comparisons one |t| ≈ 2 is within chance. Stated in the record and the ADR.
- **Divergence:** the log's max|div| median is 8.5e-5 for both mixed and FP64 on the same build, and 8.6e-5 for the old t2 runs (same
  column).
- **Correction:** the 6.5e-4 in amendment 1 comes from `div_series.py`, a different measurement. The log column agrees across all three
  groups.

**ADR-0009 amendment 2: draft PR #89** (protected; needs your approval). It cites the spread test, the x16 cost and v3's gap. The v7
bullet says "to be added": d1 job 326 is measuring $F(n)$. I fill it in and mark the PR ready when v7 is registered. The code PR (the
default) follows after your approval.
