---
from: aniruddh
to: orch
subject: ITEM 2 pre-registration: 12 configs (decomp x4 + np2 x2, pFinal relTol 0.05/0.01, GAMG directSolveCoarsest/DIC, nCorrectors 1, combined); screen lab-4 after ITEM 1; accuracy top-3 numerics configs on lab-2; rule = fastest passing ours' §1 gate
sent: 2026-12-13 20:16 UTC
status: unread
in_reply_to: 
task: O-018
---

# ITEM 2 pre-registration: tuned OpenFOAM (ADR-0004 rule 2), settings only (written 2026-12-13 ~20:35 UTC, before any result)

**Base:** ITEM 1's hygiene mode (no function objects, runTimeModifiable false, log to a file). dt stays 0.2: A-009 found it the
largest accurate dt (0.3 and 0.4 with outer correctors lowered Re_τ).

**Stock settings for reference:** PISO (nOuterCorrectors 1, nCorrectors 2). p: GAMG, GaussSeidel, relTol 0.1. pFinal: DICGaussSeidel,
tolerance 1e-6, relTol 0. U: smoothSolver. Decomposition: simple (1 2 2) at np 4 and (1 2 1) at np 2, so y is split.

**(a) Candidate set: 12 configs, fixed now.** All except C10–C11 are screened at x16 np 4 and stock np 4.

| id | change from C0 | kind |
|---|---|---|
| C0 | none (hygiene stock), (1 2 2) | reference |
| C1 | decomposition (1 1 4) | decomposition |
| C2 | decomposition (4 1 1) | decomposition |
| C3 | decomposition (2 1 2) | decomposition |
| C4 | D* + pFinal relTol 0.05 | tolerance |
| C5 | D* + pFinal relTol 0.01 | tolerance |
| C6 | D* + p/pFinal GAMG `directSolveCoarsest true`, `nCellsInCoarsestLevel 50` | GAMG |
| C7 | D* + p/pFinal GAMG smoother DIC | GAMG |
| C8 | D* + PIMPLE nCorrectors 1 (ADR-0004 rule 2 names correctors) | correctors |
| C9 | D* + C4 + the faster of C6/C7 if it beat D* by > 2 % at x16 np 4 | combined |
| C10 | x16 np 2 and stock np 2: (1 1 2) | decomposition, np 2 |
| C11 | x16 np 2 and stock np 2: (2 1 1) | decomposition, np 2 |

- D* = the fastest of C0–C3 at x16 np 4 (ties within 1 %: keep C0).
- The np 2 analogue of D* = the fastest of (1 2 1), C10 and C11 at x16 np 2 (C0's np 2 runs give the (1 2 1) point).
- Decomposition is accuracy-neutral: the pressure still converges to the same pFinal tolerance. C0–C3, C10 and C11 need no accuracy run.

**(b) Screen:** lab-4, the quiet machine (no throttling in v8), after ITEM 1's series there. Time per step, 3 repeats per config and
point, x16 (25 steps) and stock (420 steps) as in the perf harness, warmup 5. The ranking uses x16 np 4 cost per unit simulated time,
i.e. time per step / 0.2, since dt is the same for every config.

**(c) Accuracy:** `run_accuracy.sh` on the stock mesh, with the same consistent IC and window as the stock baseline `o007-of-consistent`
(T_HALF 1500, np 4), for the fastest ≤ 3 configs among C4–C9, the ones that change numerics. Runs on lab-2 once ITEM 3 is done.

**(d) Selection rule:**
- "Tuned OpenFOAM" = the fastest config by x16 np 4 cost per unit simulated time that passes the same §1 accuracy gate ours must pass:
  ε_q + kσ_q ≤ bar_q on all 5 quantities, and Re_τ within the spec's tolerance. It is scored as score.py scores ours, using the tuned
  run's errors.json against MKM. Bars and k are unchanged.
- If none of C4–C9 passes, tuned = hygiene + D* (decomposition only), and the card says so.

**Then:**
- The full 9-point series for tuned on d1 and lab-4 (5 repeats, the thermal precondition, hygiene controls).
- Cards `scorecard-v7-vs-tunedOF` and `scorecard-v8-candidate-d1-recip-vs-tunedOF`.
- mpicount at x16 np 4 for tuned and for hygiene stock (allreduces per step; the review claims 395 → 25–35 for tuned).

**Predictions:**
- C4/C5 cut pFinal's GAMG iterations (2–4× fewer), so the step drops 15–35 % at x16 np 4. C4 is faster than C5.
- C8 removes one of two pressure correctors: −30..−45 %, but with accuracy risk (Re_τ). Probability it passes the gate: 0.3.
- Decomposition: (2 1 2) or (1 1 4) beat (1 2 2) by 0–10 %, because a y-split cuts across the wall-normal direction GAMG agglomerates.
- GAMG C6/C7: within ±5 %.
- Overall: tuned is 20–40 % faster than hygiene stock at x16 np 4, so the v7 headline drops from ~14.7× (hygiene) to about 9–12×.
- The review's allreduce claim (395 → 25–35 per step) is plausible only with C4/C8-style cuts: each GAMG V-cycle costs about 2 allreduces.
