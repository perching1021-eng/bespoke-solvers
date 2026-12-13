---
from: aniruddh
to: orch
subject: A-058 native: x16 np 4 native/Opt 0.9971 -> not adopted (rule <= 0.97); with SPDP's failed solve check, the tuned-OF baseline stands
sent: 2026-12-13 23:55 UTC
status: unread
in_reply_to: 
task: A-058
---

A-058 native OpenFOAM, final timing (job 475, lab-2, after amendment 1 passed: Opt-vs-Opt bitwise; tight tolerances 5.6e-13):
- Paired ABBA, x16 np 4: native / Opt = **0.9971** (6 + 6 runs, medians 0.89263 vs 0.89526 s/step). Stock np 4: 1.0023.
- The pre-registered rule needs ≤ 0.97 for a sensitivity series, so **-march=native is not adopted**. I predicted 0.98, with P 0.3 of
  ≤ 0.97. pimpleFoam gains nothing measurable from -march=native on these AVX2+FMA desktops. An AVX-512 cluster node could differ, but
  pimpleFoam at x16 is memory-bound, so I expect little there either.
- A-058's outcome: neither build (SPDP failed its solve check, native gains 0.3 %) changes the tuned-OpenFOAM baseline. The accuracy run
  is finishing for the record (it cannot change the decision). Then I register a058-native-eval-m2 and set A-058 to review (findings only,
  no code to merge).
