# Run: item2-oftuned-screen-m2 (external review ITEM 2 (b): the tuned-OpenFOAM screen, lab-2)

**Question.** Which pimpleFoam settings (ADR-0004 rule 2: decomposition, pressure tolerances, GAMG options, correctors) cut its cost per
step at x16 and stock, np 4 and 2? This screen chooses D* and the accuracy candidates.
- Pre-registration: `prereg-item2.md`, sent to orch before the job. Amendments sent before any result: the screen moved from lab-4 to
  lab-2 (lab-4 was busy with ITEM 1's series); the accuracy runs moved to lab-4.

**Setup.** lab-2 lab job 454, 2026-12-13 20:20-21:12 UTC (`jobs/`). Harness branch aniruddh/O-018-of-tuned-harness 9e781b2 (PR #167:
hygiene mode, FOAM_SET, DECOMP_N), openfoam.com v2606. Per config: x16 (25 steps) and stock (420 steps), 3 repeats, warmup 5,
`--bind-to core --map-by core`, cool-down to <= 50 C and an idle check before each config.

**Result** (`summary.txt`; time per step, the repeats' median, spread in brackets; "p GAMG iterations/step" sums the
`Solving for p` lines):
```
C0-x16-np4       0.91474 s/step (0.2 %), vs C0 1.0000, p GAMG iterations/step 6.3, hygiene 1; decomposition simple ( 1 2 2 )
C1-x16-np4       0.90632 s/step (0.2 %), vs C0 0.9908, p GAMG iterations/step 6.3, hygiene 1; decomposition simple ( 1 1 4 )
C2-x16-np4       0.90474 s/step (0.6 %), vs C0 0.9891, p GAMG iterations/step 6.2, hygiene 1; decomposition simple ( 4 1 1 )
C3-x16-np4       0.89105 s/step (0.2 %), vs C0 0.9741, p GAMG iterations/step 6.2, hygiene 1; decomposition simple ( 2 1 2 )
C4-x16-np4       0.72789 s/step (0.2 %), vs C0 0.7957, p GAMG iterations/step 2.1, hygiene 1; decomposition simple ( 2 1 2 ); set  solvers/pFinal/relTol = 0.05
C5-x16-np4       0.76842 s/step (0.0 %), vs C0 0.8400, p GAMG iterations/step 3.0, hygiene 1; decomposition simple ( 2 1 2 ); set  solvers/pFinal/relTol = 0.01
C6-x16-np4       0.89158 s/step (0.0 %), vs C0 0.9747, p GAMG iterations/step 6.2, hygiene 1; decomposition simple ( 2 1 2 ); set  solvers/p/directSolveCoarsest = true; set  solvers/p/nCellsInCoarsestLevel = 50; set  solvers/pFinal/directSolveCoarsest = true; set  solvers/pFinal/nCellsInCoarsestLevel = 50
C7-x16-np4       0.86263 s/step (0.9 %), vs C0 0.9430, p GAMG iterations/step 6.2, hygiene 1; decomposition simple ( 2 1 2 ); set  solvers/p/smoother = DIC; set  solvers/pFinal/smoother = DIC
C8-x16-np4       0.76105 s/step (0.0 %), vs C0 0.8320, p GAMG iterations/step 6.1, hygiene 1; decomposition simple ( 2 1 2 ); set  PIMPLE/nCorrectors = 1
C9-x16-np4       0.73474 s/step (0.1 %), vs C0 0.8032, p GAMG iterations/step 2.1, hygiene 1; decomposition simple ( 2 1 2 ); set  solvers/p/smoother = DIC; set  solvers/pFinal/relTol = 0.05; set  solvers/pFinal/smoother = DIC
C0-stock-np4     0.02638 s/step (0.8 %), vs C0 1.0000, p GAMG iterations/step 6.2, hygiene 1; decomposition simple ( 1 2 2 )
C1-stock-np4     0.02923 s/step (1.5 %), vs C0 1.1081, p GAMG iterations/step 6.7, hygiene 1; decomposition simple ( 1 1 4 )
C2-stock-np4     0.02696 s/step (1.1 %), vs C0 1.0220, p GAMG iterations/step 6.4, hygiene 1; decomposition simple ( 4 1 1 )
C3-stock-np4     0.02674 s/step (1.2 %), vs C0 1.0137, p GAMG iterations/step 6.3, hygiene 1; decomposition simple ( 2 1 2 )
C4-stock-np4     0.02174 s/step (0.2 %), vs C0 0.8242, p GAMG iterations/step 2.0, hygiene 1; decomposition simple ( 2 1 2 ); set  solvers/pFinal/relTol = 0.05
C5-stock-np4     0.02283 s/step (4.6 %), vs C0 0.8654, p GAMG iterations/step 3.0, hygiene 1; decomposition simple ( 2 1 2 ); set  solvers/pFinal/relTol = 0.01
C6-stock-np4     0.02877 s/step (1.6 %), vs C0 1.0907, p GAMG iterations/step 6.3, hygiene 1; decomposition simple ( 2 1 2 ); set  solvers/p/directSolveCoarsest = true; set  solvers/p/nCellsInCoarsestLevel = 50; set  solvers/pFinal/directSolveCoarsest = true; set  solvers/pFinal/nCellsInCoarsestLevel = 50
C7-stock-np4     0.02536 s/step (0.5 %), vs C0 0.9615, p GAMG iterations/step 6.3, hygiene 1; decomposition simple ( 2 1 2 ); set  solvers/p/smoother = DIC; set  solvers/pFinal/smoother = DIC
C8-stock-np4     0.02292 s/step (1.4 %), vs C0 0.8690, p GAMG iterations/step 5.9, hygiene 1; decomposition simple ( 2 1 2 ); set  PIMPLE/nCorrectors = 1
C9-stock-np4     0.02159 s/step (2.2 %), vs C0 0.8187, p GAMG iterations/step 2.0, hygiene 1; decomposition simple ( 2 1 2 ); set  solvers/p/smoother = DIC; set  solvers/pFinal/relTol = 0.05; set  solvers/pFinal/smoother = DIC
C0-x16-np2       1.15895 s/step (0.3 %), vs C0 1.0000, p GAMG iterations/step 6.5, hygiene 1; decomposition simple ( 1 2 1 )
C10-x16-np2      1.10842 s/step (0.3 %), vs C0 0.9564, p GAMG iterations/step 6.3, hygiene 1; decomposition simple ( 1 1 2 )
C11-x16-np2      1.11053 s/step (0.2 %), vs C0 0.9582, p GAMG iterations/step 6.2, hygiene 1; decomposition simple ( 2 1 1 )
C0-stock-np2     0.03961 s/step (1.6 %), vs C0 1.0000, p GAMG iterations/step 6.2, hygiene 1; decomposition simple ( 1 2 1 )
C10-stock-np2    0.04070 s/step (1.5 %), vs C0 1.0274, p GAMG iterations/step 6.2, hygiene 1; decomposition simple ( 1 1 2 )
C11-stock-np2    0.04087 s/step (2.8 %), vs C0 1.0317, p GAMG iterations/step 6.3, hygiene 1; decomposition simple ( 2 1 1 )
```
- **D\* (np 4) = C3 (2 1 2)**: x16 −2.6 % against (1 2 2). Stock np 4 is +1.4 % (the ranking uses x16 np 4). **np 2: (1 1 2)**, x16 −4.4 %.
- **Fastest 3 numerics configs among C4–C9** at x16 np 4 go to the accuracy runs:
  - C4 (pFinal relTol 0.05): 0.728 s, −20.4 %;
  - C9 (C4 + GAMG smoother DIC; formed because C7 beat D* by 3.2 %): 0.735 s;
  - C8 (nCorrectors 1): 0.761 s.
- C5 (relTol 0.01) is 0.768 s. C6 (directSolveCoarsest) is equal to D*. C7 (DIC) is −3.2 %.
- C4 and C9 cut pFinal's GAMG iterations from about 6.2 to 2.1 per step. C8 removes a corrector, but the remaining solve's
  iterations barely drop (6.1).

**Against the predictions.**
- C4 and C5 cut 16–20 % (predicted 15–35 %), and C4 is faster than C5, as predicted.
- C8 cut 14.5 % (predicted 30–45 %), a miss on the slow side.
- Decomposition gave 0–4 %, within the predicted 0–10 %.
- GAMG options C6 and C7 came in at 0 and −3 %, within the predicted ±5 %.

These are screen numbers on one machine (lab-2), not the series. The series runs on d1 and lab-4 after the accuracy selection.
`out/`: the per-config records (without the raw runs), commit.txt and summary.txt. `454-X-oftuned-screen-m2.log`: the job log.
