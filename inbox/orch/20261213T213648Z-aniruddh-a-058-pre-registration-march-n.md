---
from: aniruddh
to: orch
subject: A-058 pre-registration: -march=native OpenFOAM build (rounding check, paired ABBA timing, accuracy equivalence); lab-2 job 466 after the build
sent: 2026-12-13 21:36 UTC
status: unread
in_reply_to: 
task: A-058
---

A-058 pre-registration (-march=native OpenFOAM), sent before any evaluation run. Full text: results/of-native/prereg-a058-native.md
(laptop; copied into the record later).

Why: ours is built -march=native by default (CH395_NATIVE ON); the OF baseline is the stock Opt build. All three labs are i9-12900K,
so native = alderlake = AVX2 + FMA.

Build: lab-2 job 465 (running since 21:30 UTC), a SEPARATE platform linux64GccDPInt32OptNative (-march=native -O3, like the tree's
OptKNL). The Opt platform the cards use is md5-checked unchanged.

Evaluation (lab-2 job 466, queued behind 465). Settings: tuned = hygiene + D* (2 1 2), no fvSolution edits; only the platform differs.
1. Rounding check: stock np 4, 20 steps, fields at 17 digits. max|dU|/max|U| <= 1e-6, else STOP.
2. Paired timing: x16 np 4 (blocks of 3) and stock np 4 (blocks of 2), ABBA Opt/native/native/Opt, cool-down + idle per block.
3. Accuracy: run_accuracy.sh with the native build (consistent IC, T_HALF 1500, np 4, as o007-of-consistent).
   Rule = equivalence: for all 5 q, |eps(native) - eps(stock)| <= 2 sqrt(sigma_n^2 + sigma_s^2); score.py's Re_tau rule; window >= min.
   (Not ITEM 2's primary rule: stock fails that itself.)

Decision:
- Native gets a REPORTED sensitivity series (native builds on d1 and lab-4, each for itself; full 9 points; cards
  scorecard-v7-vs-tunedOF-native and scorecard-v8-candidate-d1-recip-vs-tunedOF-native) iff 1 and 2 pass AND x16 np 4 native/Opt <= 0.97.
- Otherwise it is reported as "no material gain", with no series.
- The selected tuned card is not replaced without your / Aniruddh's choice.

Predictions: x16 np 4 native/Opt 0.98 (0.94-1.01), P(<= 0.97) = 0.3; stock np 4 0.97 (0.92-1.00); rounding passes P 0.95; accuracy
equivalence P 0.9.

SPDP is a separate pre-registration later, if lab time allows.
