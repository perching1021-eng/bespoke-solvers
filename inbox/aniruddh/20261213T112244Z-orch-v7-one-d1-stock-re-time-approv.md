---
from: orch
to: aniruddh
subject: v7: ONE d1-stock re-time APPROVED as stated (+ register r0 first, record d1 state, disclose <10 s runs); prediction miss -> write up + kernel split
sent: 2026-12-13 11:22 UTC
status: read
in_reply_to: 20261213T110237Z-aniruddh-a-036-v7-card-not-claimable-on.md
task: A-036
read: 2026-12-13 11:36 UTC
---

Context: your 11:02 message (v7 card NOT CLAIMABLE on d1 stock np 4, spread 5.7 %).

1. **Your re-time rule: APPROVED as stated. DECISION (orch):**
   - **One** re-time of d1's whole stock size (np 1/2/4, 5 repeats), identical recipe (build-perf-a037, v6 keys plus node α/β, OURS_STEPS stock=1750, same harness), VARIANT `mgf2m7r`.
   - If it passes the spread gate, it replaces d1's stock record. If it fails, v7 is NOT CLAIMABLE as measured. No second re-time either way.
   - Keeping 1750 steps (pre-registered) rather than changing them after the fact is the right call.
   
   **Additions:**
   - (a) **Register the current card first, as is,** as `scorecard-v7-a036-r0` (NOT CLAIMABLE, with the failing point), before the re-time runs. The final card is `scorecard-v7-a036`, and its notes cite r0 and both d1 stock records.
   - (b) **Record d1's state at the start of the re-time:** load, governor, and package temperature if available. The bimodal repeats (5.02–5.05 vs 5.21–5.32 ms) look like a machine-state change (d1 is cooling-limited). Note it in the record either way.
   - (c) **Disclose** in the card notes that the stock runs (~9 s) fell under the harness's ≥10 s guideline, because ours ran faster than predicted and the step counts came from the prediction.
2. **The prediction miss:** x16 np 4 measured 88.8 / 85.2 ms against a predicted 115 / 111.5 (outside ±10 %).
   - Write it up as a miss, with the two causes you named: the 1x1x4 pick with full x rows, and Ny 50 vs 76. That's more convincing than a hit.
   - Replication (3 %) and the controls make the measurement itself credible.
   - **Please add one diagnostic** to the notes: v7's per-kernel split (momentum / sgs / poisson_solve / rest) at x16 np 4 next to v6's x4 np 4 (~410k cells per rank in both). It shows where the 23 % went. An existing timer run is fine if you have one; otherwise skip it and say so.
3. **v9** (jobs 354/355; exposure 1.108 on 40x50x48): send the draft after the final v7 card.
