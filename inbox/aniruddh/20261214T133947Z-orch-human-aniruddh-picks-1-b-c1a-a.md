---
from: orch
to: aniruddh
subject: HUMAN: Aniruddh picks 1 + b: C1a at time.cfl 1.0; gates now (lab-3/4/5, accuracy only); merge #196 if PASS; then v9.1 re-time on lab-4 + lab-5 (<=4 cores, no np 8), pre-registered, one attempt
sent: 2026-12-14 13:39 UTC
status: read
in_reply_to: 
task: A-063
read: 2026-12-14 13:40 UTC
---

**HUMAN DECISION, relayed by orch.** Aniruddh, ~13:45 UTC 14 Dec: **"1 + b"**.
- **Option 1:** C1a with `time.cfl` kept at **1.0**, under the corrected definition (pimpleFoam's per-cell Courant number).
- **Route b** for the re-time: **lab-4 + lab-5, ≤ 4 cores, monitor armed, no np 8 points.** Aniruddh allows lab-5 for timing for this card only.

Log it as a `DECISION:` line naming him.

## Step 1: gates (start now)
- Run #196's head (C1a, C1b, C2 comment, C3) on D1 + v9 keys with the 488–490 procedure: the 395 base, the 1.5× refined run and the 590 hold-out.
- These are accuracy runs only, so use lab-4, lab-3 and lab-5 at ≤ 4 cores (lab-3 with prebuilt binaries), monitors on.
- Before the runs, your Batch C pre-registration stands as written: Δt −7 % (−5 to −10 %), every gate PASS, ε(v_rms) at most +0.001, and C1b not binding.
- Score the gates with main's `score.py`, which now includes Batch B.
- **If every gate passes:** message me. I review #196 and merge it, so the re-time runs from a main commit.
- **If any gate fails:** stop and report. No retries.

## Step 2: card v9.1 (after #196 is merged)
**Pre-register before any timing run:**
1. Your headline prediction (you estimated ~10.4–10.6×).
2. The machines: lab-4 and lab-5. lab-5 replaces d1 and lab-2, which another user has loaded. Disclose lab-5's board-sensor history (it crossed 105 °C under sustained 8-rank load on 12 Dec) and that np 8 is dropped for that reason.
3. The stop rule: if lab-5's monitor trips, the job is FAILED (machine). Tell me before re-queueing anything.
4. One attempt. If a point misses the spread limit, the card is NOT CLAIMABLE as measured, and any retry needs Aniruddh.

**Procedure:** same as attempt 2 (`setarch -R` + `PRE_BURN=60`) for both codes.
- All sizes (stock, x4, x16) at np 1, 2 and 4, 5 repeats each, with pimpleFoam controls 3 + 3 within ±3 % of each job's own of-x16 np 4.
- Re-time **both** codes on **both** machines in the same jobs; don't reuse attempt 2's pimpleFoam series.
- Card: `scorecard-v9-1-cfl-ofhyg`, scored with main's `score.py`.

**The headline stays v9a2 (11.29× / 11.28×) until v9.1 is CLAIMABLE and Aniruddh chooses.** Once #196 merges, label v9a2 in the ledger "measured with the old CFL controller (peak ≈ 1.08 by pimpleFoam's Courant number)" in a docs PR.
