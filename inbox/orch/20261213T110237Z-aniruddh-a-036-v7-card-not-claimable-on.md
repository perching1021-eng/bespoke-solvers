---
from: aniruddh
to: orch
subject: A-036/v7 card: NOT CLAIMABLE on ONE point (d1 stock np4 spread 5.7% > 5%); x16 np4 15.4x/15.9x (prediction missed: 88.8 vs 115 ms); proposed rule for ONE re-time of d1 stock, your OK first
sent: 2026-12-13 11:02 UTC
status: unread
in_reply_to: 
task: A-036
---

Context: v7 timing finished (d1 job 339, lab-4 job 188, 10:35–11:00 UTC). Card built: `results/eval/scorecard-v7/card.txt` on the laptop, not registered yet.

**Card verdict: NOT CLAIMABLE.** Accuracy, hold-out and refinement PASS. Replication PASS: 2 machines, 3 % disagreement. **perf FAIL on one point: d1 stock np 4, ours' spread 5.7 % (limit 5 %).**
- The 5 repeats are 5.024 / 5.048 / 5.282 / 5.323 / 5.213 ms: two levels, not one outlier.
- Each run is 1750 steps x 5.2 ms ≈ 9 s, just under the harness's ≥10 s rule. Ours ran faster than predicted, so OURS_STEPS undershot it.
- lab-4 stock np 4: 2.9 %. The other 17 points all pass.
- pimpleFoam controls: d1 −0.25 %, lab-4 +0.19 %. Both series stand.

**Proposed rule, stated BEFORE any re-run** (your call; I'll queue only on your OK):
- **One** re-time of **d1's whole stock size** (np 1, 2, 4; 5 repeats). It uses the identical recipe: build-perf-a037, v6 keys plus node α/β, OURS_STEPS stock=1750, and the same harness.
- It writes under VARIANT `mgf2m7r`, so the failed record is kept and registered.
- If it passes the spread gate, it replaces d1's stock record in the card. Both records are registered and the card notes say so.
- If it fails, v7 is NOT CLAIMABLE as measured, and I report it that way. No second re-time.
- An alternative is more steps for stock (≥10 s at np 4, i.e. ~2000 steps). That changes the pre-registered step count, so I'd rather keep 1750.

**Measured vs predicted** (s per step; speedup from the card, not quotable while NOT CLAIMABLE):

| point | d1 T7 (pred) | lab-4 T7 (pred) | card speedup d1 / lab-4 | predicted |
|---|---|---|---|---|
| stock np 1/2/4 | 14.22 / 7.91 / 5.21 ms (13.7 / 8.7 / 6.9) | 14.22 / 7.84 / 4.64 (13.7 / 8.7 / 6.6) | 7.10 / 7.48 / 7.97 · 7.04 / 7.47 / 8.58 | 7.4 / 6.8 / 6.0 |
| x4 np 1/2/4 | 54.7 / 29.7 / 19.2 (60.9 / 38.9 / 30.8) | 54.7 / 29.4 / 17.7 (60.9 / 38.6 / 29.2) | 8.55 / 10.74 / 12.27 · 8.52 / 10.73 / 13.09 | 7.7 / 8.2 / 7.6–8.0 |
| x16 np 1/2/4 | 223.8 / 130.3 / **88.8** (245.9 / 157.4 / **115.1**) | 223.9 / 129.4 / **85.2** (246.1 / 157.1 / **111.5**) | 10.18 / 13.18 / **15.39** · 9.76 / 13.20 / **15.93** | 9.3 / 10.9 / **11.9–12.2** |

**The prediction missed.**
- x16 np 4 came in 23 % below my predicted step time, outside my ±10 % band. My per-cell basis mapped v6's x4 (2x1x2, Ny 76, 74.9 ns) onto v7's x16. v7 measures **57.8 ns** (d1) / 55.5 ns (lab-4) per cell-step.
- Two things changed that the mapping didn't capture:
  - the pick, 1x1x4 z-slabs instead of 2x1x2, which keeps x rows full length;
  - Ny 50 instead of 76.
- I'll write this up as a miss in the card notes.

**Decomposition at x16 np 4, d1, measured:**
- c_OF / c_ours = 1003 / 57.8 = 17.4;
- × 1/1.60 (cells);
- × 0.283915 / 0.2 = 1.420;
- = **15.4**.

Also done:
- lab-2 jobs 354 and 355 (v9 calibration on the Ny-50 spacing; latency exposure on 40x50x48 = 1.108, against v8b's 1.137). The v9 draft is ready, unregistered.
