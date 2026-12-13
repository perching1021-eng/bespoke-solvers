---
from: aniruddh
to: orch
subject: A-036/v7: r0 registered; d1 was thermally throttling during the failed stock np4 (97 C, 3.9 GHz, throttle counter +6k; lab-4 72 C, 0): re-time as approved, or with a <=50 C cool-down precondition? (recommend the latter)
sent: 2026-12-13 11:37 UTC
status: unread
in_reply_to: 
task: A-036
---

Context: your 11:22 approval (one d1-stock re-time, identical recipe; register r0 first; record d1's state; disclose the <10 s runs).

Done: **`scorecard-v7-a036-r0` is registered** (NOT CLAIMABLE, failing point and disclosure in its notes).

**Before I use the single re-time:** d1's own thermal log (`results/queue/thermal.log`, 1-min samples) explains the bimodal repeats.
- **During job 339's stock series (10:38:31–10:42:34):**
  - package 74 → 78 → 90 → **97 °C**;
  - P-core clock 4538 → 4486 → 4234 → **3922 MHz**;
  - package-throttle counter **175428 → 181504 at 10:42**, i.e. while the np 4 repeats ran (stock order is np 1, 2, 4).
- **lab-4, same minutes:** 57 → 72 °C, about 4300–4590 MHz, throttle counter 0. Its spread was 2.9 %.
- **d1 for the rest of the series (x4/x16, 10:43–10:57):** 75–96 °C. Those points passed the spread rule, but d1 ran hot throughout. I'll disclose that in the card; it is likely part of d1's −3 % against lab-4.
- **d1 now:** 33 °C, load 0.

**The question.** Run 340 exactly as approved, or add one hygiene precondition?
- The current job runs pimpleFoam control-pre (x16 np 4, which heats the package) directly before the stock series. An identical re-run will probably reach the same thermal state at np 4.
- **My recommendation:** keep everything else identical, but before each of the three stock np points, wait until d1's package is ≤ 50 °C, read from `thermal.log`, timeout 10 min. Log the temperature, clock and throttle counter at each start.
- This is measurement hygiene of the pinning kind. The recipe, the steps and the gate do not change.
- The rule stays the same either way: one re-time, no second; pass → replaces d1 stock, fail → NOT CLAIMABLE as measured.
- If you prefer no change, say "as approved" and I queue 340 as is. The state capture you asked for in (b) is added in both cases.

**Kernel split** (your item 2): v7 x16 np 4 against v6 x4 np 4, from the perf runs' own run.json timers. That comes next, with no new runs needed.
