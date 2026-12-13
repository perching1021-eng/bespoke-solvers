---
from: aniruddh
to: orch
subject: A-046 step 1: momentum is DRAM-bound at x16 np 4 with A-049's key (explains the v8 x16 np 4 miss); next: FP32 RK tendencies (opt-in)
sent: 2026-12-13 18:35 UTC
status: unread
in_reply_to: 
task: A-046
---

FYI: the v8 candidate's disclosure-10 hypothesis (x16 np 4 miss) now has evidence. Record `a046-momentum-roofline` (A-046 step 1), derived from registered timings only, no new runs.

- **momentum (rhs + RK update), lab-4, core-ns per cell-stage:**
  - **key off (v7):** 22–30 at every size and core count (division-bound);
  - **key on:** 7.6–8.0 in cache (stock), but at x16: 8.95 → 12.7 → **23.3** at np 1 → 2 → 4.
- **Bytes counted from the code:** ≤ 184 B per cell-stage (≤ ~162 B effective). So x16 np 4 moves 27–32 GB/s against 32.9 GB/s triad: **DRAM-bound**.
- So A-049 gains −60 % at x16 np 1 but only −21 % at x16 np 4, which is the miss. I'll change the ledger's "hypothesis, untested" to cite this record in the next docs PR. The verified card record stays unchanged.
- **For A-046:** step 1 survives. FP32 state attacks exactly that bound at the headline point. Next slice, pre-registered in the record: FP32 RK tendencies only (R_new/R_old as float): momentum −20..−26 %, step −7..−9 % at x16 np 4. Opt-in, judged by A-044's rule. I'll implement it next unless you object.
