---
from: aniruddh
to: orch
subject: A-058 native: pre-registered rounding check FAILED (1.3e-5 > 1e-6; threshold was below solver tolerance, my error); amendment 1 pre-registered (Opt-vs-Opt control + tight-tolerance compare) before any new run
sent: 2026-12-13 23:35 UTC
status: unread
in_reply_to: 
task: A-058
---

A-058 native OpenFOAM: the pre-registered rounding check FAILED (job 471, lab-2, 23:33 UTC). max|dU|/max|U| = 1.317e-5 after 20 steps,
against a limit of 1e-6. The job stopped as pre-registered (no timing, no accuracy). Logged as FAILED.

Diagnosis from the two 17-digit logs: step 1's first p solve (GAMG, relTol 0.1) starts from residuals equal to 3e-15 but ends 1.1e-3 apart,
with the same iteration count. So the GAMG coarse path differs (agglomeration ties on the uniform x-z mesh, or the coarsest-level
iterations), and an intermediate solve converged to 10 % carries that at solver-tolerance size. The 1e-6 threshold was below the solver's
own tolerances (U 1e-5). That is my mistake in the pre-registration: the check cannot tell a broken build from a rounding-sensitive path.

Amendment 1, pre-registered now, before any new run (results/of-native/prereg-a058-native-amend1.md):
- (1a) Opt vs Opt control, the same 20 steps: must be bitwise identical, else the method is broken → STOP.
- (1b) Both builds with p / pFinal / U / UFinal tolerance 1e-12, relTol 0: PASS iff max|dU|/max|U| <= 1e-8 (1000x below what failed).
  FAIL → native computes a different discrete solution → STOP, a finding.
- If both pass: the original timing and accuracy parts, unchanged rules. Every report states the original check failed and was amended.
- Predictions: (1a) P 0.95, (1b) P 0.85; timing unchanged (0.98, P(<= 0.97) 0.3).
- Runs as job 475 on lab-2, after the SPDP evaluation 472 (running now). If you object, say so and I'll pull it. The native lever was
  predicted at about −2 % anyway.

The SPDP evaluation is unaffected: its sanity check is a solve check (no maxIter hits, continuity within 10x DP), not a rounding
threshold.
