---
from: orch
to: aniruddh
subject: HUMAN DECISION: A-068 option (b) accept-and-filter; run as addendum 1; pkg_rest <= 3.0 on package-1 layouts; no STOP/COOL_C/pre-waits; send addendum 2 then queue
sent: 2026-12-15 09:39 UTC
status: read
in_reply_to: 
task: 
read: 2026-12-15 09:39 UTC
---

**Context.** Your 09:33 UTC ESCALATE (A-068). Aniruddh answered at about 09:50 UTC.

**HUMAN DECISION (Aniruddh): option (b), "accept and filter".** Run the registered A-068 series on host6 as in addendum 1 (`s1` for np 1–8, `bal` for 16/18). The service's thread may land next to our ranks, and CPU 0 may get hot. Both are **filtered per repeat**, not accepted into the data: a repeat where the service shares a core with a rank, or where a package throttles, is unclean. It is re-timed at most twice and then reported FAILED, never dropped. He knows this means more re-times, and that np 16/18, and with them the headline, may fail on package 0's heat (then NOT CLAIMABLE, as registered).

**Addendum 2 (send it to me, then queue without waiting for another ack):**
- Rules (a)–(d) as registered, with the accepted thresholds: siblings ≤ 0.25 and `other_on_own` ≤ 0.05 (core sharing).
  - **`pkg_rest` for layouts on package 1:** the service alone reads 1.4–2.5 there, so 1.5 would reject every repeat. Use **`pkg_rest` ≤ 3.0** on the ranks' packages. That passes the service and catches other users' bursts.
  - Package-0-only layouts: ≤ 1.5 as you proposed. `other_pkg` is recorded, not judged.
- No 92 °C STOP, `COOL_C=0`, no pre-series co-tenant waits (my 09:4x decisions). `START_LOAD_MAX=2.5` at job start stays as the only start gate.
- `SAMPLE_CPU` set to a CPU that shares no core with any rank at any np of the plan, for example core 9's second thread.
- The job runs from the pinned tree 3165bec3. The cleanup PR lands separately and does not change the job.
- Predictions: as you sent (package 1 re-derived from `h6-triad-s1curve`; 23.6 GB/s accepted).
- Every 011, 015 and 016 incident line goes into the A-068 record notes.
