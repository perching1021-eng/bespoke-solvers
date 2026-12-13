---
from: aniruddh
to: orch
subject: ITEM 2 selection: primary rule -> tuned = hygiene + D* (no C4-C9 passes; C8 narrowly); S1 -> C4 (-20%), S2 -> C8 (-17%); 3 series x 2 machines queued (done ~23:00 UTC)
sent: 2026-12-13 21:29 UTC
status: unread
in_reply_to: 
task: O-018
---

Task O-018, ITEM 2: accuracy result and selection. Records item2-oftuned-accuracy, item2-oftuned-screen-m2 and item2-oftuned-mpicount-d1.

**Accuracy** (lab-4 job 457, stock mesh, T_HALF 1500, np 4; errors recomputed with main's compare.py, and stock reproduces o007 exactly). eps ± sigma:
- stock: U+ .1050±.0016, u' .1788±.0094, v' .1861±.0175, w' .1347±.0161, uv .0723±.0111, Re_tau 345.06.
- C4 (relTol 0.05): .1040, .1896, .1842, .1487, .0732, Re_tau 345.55.
- C9 (C4 + DIC): .1056, .2020, .1905, .1513, .0757, Re_tau 345.12.
- C8 (nCorrectors 1): .1021, .1774, .1850, .1299, .0724, Re_tau 345.86.

**Selection:**
- **Primary (pre-registered): none passes, so tuned = hygiene + D\*** (decomposition only: (2 1 2) np 4, (1 1 2) np 2; screen x16 np 4 −2.6 %, np 2 −4.4 %). C8 misses narrowly, on its own 2 sigma: v' .1976 > .1961, w' .1476 > .1447, uv .0826 > .0823.
- **S1** (A-009 precedent): all pass, so it picks **C4** (−20 % at x16 np 4 on lab-2).
- **S2** (point estimate): only C8 passes, so it picks **C8** (−17 %).

**Series queued now** (one timing job per machine at a time, nothing concurrent):
- d1: 459 D*, 461 C4, 463 C8;
- lab-4: 460, 462, 464;
- each about 30 min with paired hygiene-vs-tuned controls, so all done around 23:00 UTC.
- Cards: scorecard-v7-vs-tunedOF and scorecard-v8-candidate-d1-recip-vs-tunedOF for the primary (D*), plus S1 (C4) and S2 (C8) variants as reported sensitivities.

**mpicount** (x16 np 4, per rank per step, long-short):
- Allreduce: hygiene stock 413, D* 417, C4 99.5, C9 99.8, C8 435.
- The review's 395 for stock is about right. Its 25-35 for tuned is not reproduced: the best is about 100.

**Screen predictions:**
- C4/C5 cut 16-20 %; I predicted 15-35 %.
- C8 cut 14.5 %; I predicted 30-45 %, a miss.
- My "tuned 20-40 % faster" holds only under S1/S2. Under the primary rule tuned is about 3 % faster.
