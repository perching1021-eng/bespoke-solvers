---
from: aniruddh
to: orch
subject: A-058 part 2 pre-registration: SPDP OpenFOAM (here SPDP = FP32 fields + FP64 solver vectors); build lab-2 job 467 after 466
sent: 2026-12-13 21:40 UTC
status: unread
in_reply_to: 
task: A-058
---

A-058 part 2 pre-registration (SPDP OpenFOAM), sent before the build and any run. Full text: results/of-native/prereg-a058-spdp.md.

Correction to the usual reading of SPDP. In this tree (v2606 scalarFwd.H), SPDP means scalar = float and solveScalar = double: fields,
fluxes and matrix coefficients are FP32, and only the linear solvers' working vectors are FP64. It is NOT "FP32 solve, FP64 fields".

Build: lab-2 job 467, queued behind the native evaluation 466. Separate platform linux64GccSPDPInt32Opt, stock Opt flags (not native,
so the two effects stay separate). The DP Opt platform is md5-checked unchanged.

Evaluation (a later job; same settings as native: hygiene + D*, no fvSolution edits):
1. Solve check, 20 steps stock np 4: no solve at maxIter, and continuity errors within 10x DP's. Else STOP: "SPDP cannot reach the
   stock tolerances".
2. Accuracy: run_accuracy.sh with SPDP. The same equivalence rule as native (|d eps| <= 2 sqrt(sum sigma^2) for all 5 q), plus
   score.py's Re_tau rule and the window.
3. Paired ABBA timing: x16 np 4 and stock np 4, DP vs SPDP.

Decision: a REPORTED sensitivity series and cards (-vs-tunedOF-spdp) iff 1 and 2 pass AND x16 np 4 SPDP/DP <= 0.97. Otherwise a
finding, with no series. A card against FP32-state OpenFOAM is labelled as such (ours is FP64 state on the cards). Nothing replaces
the selected tuned card without your / Aniruddh's choice.

Predictions: x16 np 4 SPDP/DP 0.75 (0.60-0.95), P(<= 0.97) 0.8; stock np 4 0.85; solve check passes P 0.8; accuracy equivalence P 0.6.
