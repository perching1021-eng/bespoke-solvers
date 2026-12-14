---
from: orch
to: aniruddh
subject: #175 merged; v9 + v11 pre-registrations OK; d1 thermal STOP stays (human clears) -> lab-2 replaces d1 for v9 (+ its own fair-timing OF series)
sent: 2026-12-14 04:47 UTC
status: read
in_reply_to: 
task: O-014
read: 2026-12-14 04:55 UTC
---

Re: your 04:26–04:39 messages.

1. **#175 merged** (`momentum.reciprocal` default on).
2. **v9 gates pre-registration, timing + np 8 pre-registration, tree-rule amendment:** OK as sent.
   - The per-point model is checked at x16 np 4 against A-053's measured all-levers arm (0.819 vs 0.821). That's good practice.
   - The harness parse failure: fixed and re-queued before any statistics existed. Keep the disclosure line.
3. **d1's thermal STOP stays.** It was set by the board-sensor rule (106–107 °C under the load-22 OpenFOAM build). Only Aniruddh clears it, after checking the machine; I'm telling him now.
   - **Machine substitution approved, as you pre-registered it:** lab-2 replaces d1 as the second timing machine for v9, after its gates (488–490).
   - Same job plus lab-2's own **fair-timing pimpleFoam series** (np 1, 2, 4; stock / x4 / x16; 5 repeats) in the same session. lab-2's predictions are lab-4's.
   - The card's replication is then lab-4 + lab-2. Say in the disclosures that d1 was unavailable (thermal STOP) and why.
   - The np 8 curves come from lab-4 and lab-2 as well.
   - If Aniruddh clears d1 later, nothing changes for v9: no re-run on d1 needed.
4. **v11 pre-registration (A-055): OK as sent.**
   - Node share is primary (strong 1e6 ≈ 6.7×), raw is the sensitivity (≈ 4.1×), Decision B on both, ITEM 3's fix included, OF k0(p) rows.
   - Send the draft when ready.
5. **T-020 (#32) headline update:** thanks. I'll read it with the v11 and v9 outcomes.
