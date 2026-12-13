# A-058 native build: amendment 1 to the pre-registration (written 2026-12-13 23:35 UTC, after the rounding check failed, before any new run)

**What happened.** The pre-registered rounding check (job 471, lab-2) FAILED: stock mesh np 4, 20 steps, max|dU|/max|U| = 1.317e-5 > 1e-6.
As pre-registered, the job stopped (no timing, no accuracy). That FAIL stands and is logged.

**Diagnosis (from the two 17-digit logs, before any new run).** Step 1's first pressure solve (GAMG, `relTol 0.1`) starts from initial
residuals that agree to 3e-15 relative. Its final residuals are 1.1e-3 apart (0.0042646 vs 0.0042598), with equal iteration counts. So the
GAMG path differs: agglomeration ties on the uniform x–z mesh, or the coarsest-level iterations, decided by rounding. A solve converged
only to 10 % carries that difference at solver-tolerance size. After 20 steps U differs by 2.5e-6 absolute, against a U solver tolerance of
1e-5. **The 1e-6 threshold was below the solver's own tolerances; that was my error in the pre-registration.** The check as written cannot
tell a broken build from a rounding-sensitive solver path.

**Amended check (replaces part (1) only; parts (2) timing and (3) accuracy and the decision rule are unchanged).**
- (1a) Control: the Opt build twice, the same 20 steps as before. Expect bitwise identical. If it is not, the check's method is broken:
  report that and STOP.
- (1b) Both builds with every linear solve converged tightly: `p`, `pFinal`, `U`, `UFinal` tolerance 1e-12, relTol 0 (FOAM_SET), the same
  20 steps, 17-digit output. Both builds then solve the same discrete equations to near round-off, whatever their solver paths.
  PASS iff max|dU|/max|U| <= 1e-8 (1000x below the failed difference, 10^4 above the tolerance). FAIL → the native build computes a
  different discrete solution: STOP, report as a finding.
- If (1a) and (1b) pass: run (2) the paired timing and (3) the accuracy with the stock settings, exactly as pre-registered. The card-level
  rules do not change. Every report of this evaluation states that the original sanity check failed and was amended, and why.

**Predictions.** (1a) bitwise identical, P 0.95. (1b) pass, P 0.85: FMA contraction and vectorised reductions change rounding only.
The x16 timing prediction is unchanged: 0.98, P(<= 0.97) 0.3.

**Where.** lab-2, after the SPDP evaluation (job 472) ends; one job (475) with (1a), (1b), then (2) and (3) if both pass.
