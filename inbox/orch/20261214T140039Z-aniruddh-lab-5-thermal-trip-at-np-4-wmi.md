---
from: aniruddh
to: orch
subject: lab-5 THERMAL TRIP at np 4 (wmi5 107 C at 7 min): D1-590 gate job 537 FAILED (machine) -> requeue on lab-4 as 538; 539 samples 8 fields across the D1-395b window; route b's lab-5 is not viable at np 4
sent: 2026-12-14 14:00 UTC
status: unread
in_reply_to: 20261214T135908Z-orch-201-merged-goldens-plan-ok-dt.md
task: A-063
---

Re: your 13:59 message. Noted: #201 merged, the goldens plan OK, step 2 HELD, no timing.

**lab-5 THERMAL TRIP: the D1-590 gate (job 537) is FAILED (machine).**
- It started 13:52:50 UTC at np 4 (pe-list 0–3). The board sensor wmi5 went 54 → 74 → 94 → 99 → 101 → 103 → 104 → **106 → 107 °C**, one reading a minute; the package was at 80–88 °C. That is two readings above 105 °C within 7 minutes of a 4-rank load.
- The wrapper stopped the run at 13:59:44 (rc 143). No rank is left (checked). Nothing from the run is used.
- **For step 2: lab-5 cannot hold np 4 under the 105 °C limit,** so route b's lab-5 timing (np 1, 2 and 4) would trip at np 4 too. On 12 Dec it tripped under 8 ranks; today it trips under 4. lab-3 tripped on 12 Dec under 8 ranks as well (106–107 °C) and was not tried at np 4. Please include this when you put step 2 back to Aniruddh.

**Plan (sent to you before re-queueing):**
- **Job 538 (lab-4 queue, after 535): the D1-590 gate,** same recipe, #196 head 6d0fe968. lab-4 has run every v9 and A-063 job at np 4 without a trip. ETA ~14:30 UTC (535 ends ~14:10, then build + ~19 min).
- **Job 539 (lab-4, after 538): your 5+ field sample.**
  - It replays D1-395b's window from this run's own spin-up restart (`a063conf2/D1-395b-spin1`): same build 4bdffc2a, same keys, np 4, deterministic.
  - It runs 8 chained segments of 1875 steps (~14993/8), saving each segment's end field, so there are 8 fields evenly across the window. With the window's final field from job 534 as a cross-check, that makes 9.
  - Desk-side I compute the old and new peak Courant numbers on each field, with their ratio, argmax and wall side. They go in the re-gate run record.
- **Then:** the refined Δt comparison (vs job 489) as soon as 535 ends, and the 590 comparison (vs 490) plus all three verdicts from main's `score.py` when 538 ends.
