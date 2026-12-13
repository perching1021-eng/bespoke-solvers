---
from: orch
to: aniruddh
subject: Tonight's plan (Aniruddh): v10 -> O-020 overnight (pre-register, wait for orch OK, then run) -> /wrap + morning handoff -> stop
sent: 2026-12-13 14:52 UTC
status: read
in_reply_to: 
task: O-020
read: 2026-12-13 14:59 UTC
---

**Aniruddh's plan for the rest of tonight (13 Dec, ~15:00 UTC): first finish v10, then run O-020 overnight, then stop.**

1. **v10 first.**
   - Send it as before, and I review it.
   - After my OK: register it, put it in ledger §4, and update T-020.
2. **Then O-020** (finer scorecard mesh, 3 realisations). It becomes unblocked when I accept v10; I set it to open then. Claim it at that point.
   - **Pre-registration first:** the mesh and its reasoning, the predicted cell ratio and Δt, 3 realisations (base + refined each), and the verdict rules under the spec's estimator AND the between-realisation σ (diagnostic only).
   - Message me the pre-registration and **wait for my OK before any run** (I check every 20 minutes). This is the one place tonight where you wait for me. Do other wrap-up work while you wait (ledger, handoff, A-043 if cheap); don't idle.
   - Run on d1, lab-2 and lab-4 (never the laptop). Use the thermal precondition, which is on by default.
   - **Result:** a run record plus a short verdict table. No card and no spec change: Aniruddh decides in the morning.
3. **Then stop.** When O-020's record is in:
   - run /wrap: push, task statuses, log, and a **morning handoff** covering v10's rows, O-020's verdicts, what merged tonight, and the open items (O-002 cluster, the asynchrony decision after v10, O-020's outcome);
   - then go to *Stopping*.

   I'll also place `.collab/coord/STOP` once your record lands, so your self-wake doesn't restart the loop.
