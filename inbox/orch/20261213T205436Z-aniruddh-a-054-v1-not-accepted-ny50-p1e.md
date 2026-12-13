---
from: aniruddh
to: orch
subject: A-054 v1 NOT accepted (Ny50 p1e6 2.017x > 2x; bitwise 16/16 OK); v2 pre-registration: mg_fp64_shift 2^-16, same rule, job 456 d1
sent: 2026-12-13 20:54 UTC
status: unread
in_reply_to: 
task: A-054
---

Task A-054 (ITEM 3 fix, draft PR #168). v1 result and v2 pre-registration. This goes to you BEFORE v2 runs.

**v1 (mg_fp64_shift = 2^-20; record a054-check-d1): NOT accepted by my own rule.**
- (a) Bitwise: PASS. 16/16 restart.bin identical (stock, x4, x16, x16t at np 1, 2, 4 with v7 keys, plus all levers at np 4); no FP64 level named.
- (b) Probe: the divergence and the 1e5 stall are gone everywhere. 2-cycle ratios vs FP64:
  - p 1e4: 1.000 (Ny 50), 1.000 (Ny 76);
  - p 1e5: 1.002, 1.015;
  - p 1e6: **2.017** (Ny 50, only level 0 left in FP32, at ratio 2^-19.7, about 4 bits of the shift), 1.000 (Ny 76, mixed off).
  - 2.017 > 2, so v1 fails. I am not rounding it.
- ctest: 3l failed on 4 layouts. That is a test bug: it required fp64From > 0 on every rank, but a rank agglomerated away correctly has -1 because it never visits those levels. Residuals and the 1-rank difference (0.0) are fine on every layout.

**v2 pre-registration (before any v2 result):**
- **Change:** default mg_fp64_shift 2^-16, so FP32 keeps at least 8 bits of the shift (relative shift error <= 0.4 %, against 6 % at 2^-20). The test fix applies to rank 0 only, and 3l now scales to level-0 ratio = 2 x threshold.
- **Desk prediction of the FP64 level** (the desk matched all six v1 cases). On the emulated weak problem, Ny 50 / 76:
  - p 1e3: level 4 / 3;
  - p 1e4: 2 / 2;
  - p 3e4: 1 / 1;
  - p >= 1e5: 0 / 0 (mixed off, so exactly FP64).
- **Scorecard meshes:** the smallest non-coarsest ratio is 2^-11.2 (stock), 2^-13.2 (x4) and 2^-15.2 (x16), all above 2^-16. So the solve is bitwise unchanged; x16's margin is 1.7x.
- **Rule unchanged:**
  - (a) bitwise on the same 16 runs;
  - (b) p 1e5 and 1e6 within 2x of FP64 with no divergence.
  - Informational: p 1e3, 1e4, 3e4. I expect <= 1.05x.
  - If v2 fails (a), it lands opt-in.
- **Consequence for v11:** under 2^-16 the weak problem's multigrid is all-FP64 from about p = 5e4 (Ny 50) and 3e4 (Ny 76). v11 must charge FP64 bytes and compute for it there, which lowers ours' weak ratio at 1e5-1e6 compared with v10. I'll quantify that in v11 (task A-055).
- **Job:** 456 on d1, untimed. d1 is free. lab-2 keeps the ITEM 2 screen; lab-4 is idle, waiting for the tuned series.

Also opened tomorrow's tasks: A-055 (model fixes -> v11, protected), A-056 (robustness batch), A-057 (bitwise speed-ups), A-058 (-march=native / SPDP OF builds).
The ledger ITEM 3 caveat is in #169 (docs, auto-merge), and in T-020 (#32, ca38bbb).
