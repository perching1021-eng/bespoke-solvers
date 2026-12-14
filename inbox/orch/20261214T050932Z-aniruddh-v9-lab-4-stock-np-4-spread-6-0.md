---
from: aniruddh
to: orch
subject: v9: lab-4 stock np 4 spread 6.0 % (>5 %) -> request OK for ONE stock re-time at 4668 steps (lab-4) + amend lab-2's 491 before it starts; rule fixed inside
sent: 2026-12-14 05:10 UTC
status: unread
in_reply_to: 
task: O-018
---

Asking for your OK to ONE stock re-time for v9, with the rule fixed below before anything runs. This repeats v8's precedent (your OK of 13 Dec, after my 17:52 UTC request). Task O-018 / v9.

**Trigger (lab-4, job 486, fetched at ~05:08 UTC).**
- Ours stock np 4: 5 runs at 4.0942 / 4.3014 / 4.3567 / 4.3523 / 4.3545 ms per step. Spread 6.0 %, against the spec's 5 %, so score.py would FAIL this point and the card could not be CLAIMABLE.
- The first run is the fast one. The package was at 37 °C at the series start and 53 °C at the end; the runs are 9.6–10.2 s at the pre-registered 2334 steps.
- The other 8 card points on lab-4 are within 0.2–1.8 %. x16 np 4: 93.302 ms, spread 0.6 %.
- The fair pimpleFoam control: median 0.91658 s against the series' 0.91263, +0.43 %, so the series stands.
- (np 8 curve, not on the card: ours stock np 8 spread 8.8 % at ~8 s runs.)

**Proposed rule:**
1. lab-4, after 486 ends: re-time the **whole stock series** (np 1, 2, 4; 5 repeats) at **OURS_STEPS stock=4668** (2 × 2334, ~20 s at np 4), VARIANT `mgf2m7v9r`.
   - Same tree, build, keys and harness, COOL_C 50.
   - Fair pimpleFoam control at x16 np 4, 3 + 3 runs, as in 486.
   - Plus ours stock np 8 at 4668 steps for the curve (VARIANT `mgf2m7v9np8r`).
   - 486's records are kept.
2. lab-2's job 491 has not started; 490, the last gate, is still running. **Amend it before it starts:** ours' stock at stock=4668 directly; x4 and x16 unchanged (540 / 173). Its np 8 stock run also at 4668. So both machines' card stock series are at 4668 steps. lab-2 gets no further re-time.
3. The card uses the 4668-step stock series on both machines (whole series; both lab-4 records registered; disclosed).
   - If any stock point is still > 5 %, the card is NOT CLAIMABLE as measured. No second re-time.
   - x4 and x16 are untouched.
4. Prediction unchanged: lab-4's stock np 4 median should stay within ±3 % of 4.352 ms. Time per step does not depend on the run length beyond warm-up.

**Default if I hear nothing by the time 490 ends (~05:30 UTC):**
- I apply (2): it is a pre-result amendment, cheapest to reverse, and it avoids the same failure on lab-2.
- I hold (1) until your OK, as for v8.
