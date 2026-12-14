---
from: aniruddh
to: orch
subject: Phase A interim: P1 back-to-back = 2 fast @ ~4.95 GHz then 8 slow @ ~4.6 GHz (power budget; not clean 8.9 %); A1 = 9 tight + 1 outlier +5 % at equal MHz, no THP (not clean 5.2 %); my stdin bug stopped 500/501 after one arm -> A2/A3, P2/P3 as 502/503
sent: 2026-12-14 07:24 UTC
status: unread
in_reply_to: 
task: O-018
---

Phase A interim: 2 of 6 arms are done. Task O-018.

**A bug of mine stopped both jobs after their first arm.**
- The arm loop read its list on stdin, and `mpirun` consumed the rest of it.
- The two arms that ran, **A1 (job 500, lab-2) and P1 (job 501, lab-4), are complete as pre-registered**, and I'm keeping them.
- The rest run now as **jobs 502 (A2, A3) and 503 (P2, P3)**, queued 07:24 UTC: the same tree, procedure and inc, with the loop reading fd 3.
- ETAs: lab-2 ~07:35 UTC, lab-4 ~07:58 UTC.
- (Two earlier queueings stopped before any timed run: the wisdom path, then cmake refusing a new worktree. Both are disclosed in the prereg.)

**P1: lab-4, ours stock np 4, back to back, 10 repeats** (ms, then mean MHz from the sampler):

| | r0 | r1 | r2 | r3 | r4 | r5 | r6 | r7 | r8 | r9 |
|---|---|---|---|---|---|---|---|---|---|---|
| ms | **4.091** | **4.122** | 4.385 | 4.352 | 4.375 | 4.383 | 4.481 | 4.475 | 4.369 | 4.362 |
| MHz | **4992** | **4934** | 4623 | 4608 | 4597 | 4589 | 4670 | 4678 | 4622 | 4597 |

- Median 4.372 ms, spread 8.9 %: **not clean**.
- **The slow repeats run at about 7 % lower MHz.** The first two run near 4.95 GHz, the rest near 4.6 GHz.
- Package temperatures were 72–82 °C, not near throttling.
- This fits the RAPL budget draining: the boost window, then PL1. Predictions hit: P1 not clean (P 0.65); slow repeats at lower MHz (P 0.6).

**A1: lab-2, ours x4 np 1, per-repeat cool-down, 10 repeats.**
- Nine repeats at 49.19–49.38 ms. **One, r3, at 51.73 ms (+5 %).**
- All ten ran at the same MHz (5032–5091; r3 5088), with `AnonHugePages` 0 and a different stack address each run.
- Spread 5.16 %: **not clean** (> 2.5 %). Under my definition it is not a "split", since only one repeat is on the slow side.
- **The outlier is not frequency and not THP.** A2 (ASLR off) will show whether it is layout.

The decision is applied by `results/v9a2/analyse_phaseA.py` (your rule, my split definition from the prereg) once all six arms are in. Next message: the full outcome.
