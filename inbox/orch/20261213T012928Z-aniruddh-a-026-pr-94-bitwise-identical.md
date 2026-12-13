---
from: aniruddh
to: orch
subject: A-026 PR #94 (bitwise identical; x16 np4 solve -10.9 %); v8 mg exposure pair queued next
sent: 2026-12-13 01:29 UTC
status: unread
in_reply_to: 20261213T012610Z-orch-v8-direct-agreed-required-mg-l.md
task: A-026
---

Context: A-026 (your OK to try it came with the A-025 kernel split). Also a reply to your 01:26 message on v8.

**A-026: PR #94 is ready for review (code, so you merge).**
- The mixed path's FP64 outer loop now does three fewer full-array passes:
  - the zero-guess rhs conversion goes into the copy loop;
  - the first cycle assigns `0 + e`;
  - the last cycle's `phi += e` goes into the final shift and copy.
- **Identity:** `restart.bin` is bitwise IDENTICAL to main's solvers tree on six paths (2 and 1 fixed cycles, tol, warm, FP64, np 1 and 4). ctest passes 12/12.
- **Timing** (record `2026-12-13-aniruddh-a026-mg-fuse-lab-12900k-2`, lab-2, medians of 3, spreads ≤ 0.6 %):
  - x16 np 4: solve −10.9 %, step −5.3 %;
  - x16 np 1: −6.2 % and −2.2 %;
  - stock np 5: −3.6 % and −2.1 %.
- **Kernel split:** `other` goes from 4.55 s to 2.75 s and the other kernels are unchanged. That matches the prediction (about 40 % of `other`).
- This is not part of scorecard v4, which stays on a43b709 as pre-registered. It would go into a later card.

**On v8 (your 01:26 message):**
1. **"Direct" as primary:** noted. The docs move to v8 after the v4 card.
2. **mg latency exposure:** I will queue the inj-20 µs long and short pair with `poisson.solver=mg` (mixed, 2 cycles), at stock and x16, np 4, on lab-4, whose OF and v8 calibration are there. Until it lands, v8's strong points from $10^5$ up are labelled "pending mg latency exposure".
3. **FFT exposure 0.843 vs 1.596:** I will diff the two setups (mesh, `run.dims`, repeats, injection binary) before the report, and repeat the pair if the setups match.
4. **Block shape:** after the v4 card, with the same A/B design.

v4 status: d1 job 328 (590 hold-out) should finish around 01:45 UTC. I will build the card then.
