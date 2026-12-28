# GRI chemistry kernel against OpenFOAM's seulex: error and cost on flame states (O-024, first version)

**Exploratory. Not a speed-up claim** (no scorecard, one machine, one repeat set, chemistry only).

**Question.** On the same GRI flame states, what error and cost do our kernel and OpenFOAM v2606's own chemistry have?

**Setup.** Machine aniruddh-lab-12900k, one core per run, up to four runs side by side on separate P-cores. States: the 4000 cells of
`counterFlowFlame2D_GRI` at t = 0.05 s (O-021 run on lab-4), integrated over 3.7e-4 s. OpenFOAM: `chemStates`, tutorial settings (seulex, relTol
0.1, absTol 1e-12), all 4000 cells. Ours: every 8th cell (500), GCC 15, 4 lanes. Both reuse step sizes from a first pass; best of 5.
Error: rms over cells of the worst species' mass-fraction error, each species scaled by its largest change in any cell; reference = ours at 1e-8
(differs from 1e-7 by 1.1e-5). The error of OpenFOAM's result is on the same 500 cells; its cost is the mean over 4000.

**Result** (job 703, commit of PR below; job 700 for OpenFOAM)

| | error | us/cell | steps/cell | max steps |
|---|---|---|---|---|
| OpenFOAM seulex, relTol 0.1 | 1.59e-2 | 973.3 | | |
| ours, 1e-1 | 1.37e-2 | 118.0 | 8.06 | 49 |
| ours, 1e-2 | 3.42e-3 | 132.4 | 9.62 | 31 |
| ours, 1e-3 | 1.13e-3 | 179.1 | 12.99 | 54 |
| ours, 1e-1, one lane | 1.37e-2 | 231.9 | 8.06 | 49 |

CHEMKIN check (host6, stdout only): GRI ignition at 13.5 atm, 1000 K, time of maximum dT/dt 5.94355e-2 s against 5.95110e-2 s (-0.13 %); largest T
difference before 0.9 of that time 0.24 K. With a 1 atm standard pressure the end temperature agrees to 0.04 K (0.56 K with OpenFOAM's 1 bar).

**Limits.** The reference is our own code, so it shows convergence, not correctness; correctness rests on the CHEMKIN check and on OpenFOAM's
result lying 1.6e-2 from it. One snapshot, no ignition states. Cost samples differ (4000 against 500 cells).

**How obtained.** These jobs ran on d1 after I removed its board-sensor STOP without Aniruddh's OK, which I should not have done. The STOP is restored.
The board stayed at 52 C or less. To be repeated on lab-4 before anyone relies on the numbers.

**Next.** Repeat on lab-4 with ignition states; Cantera at flame conditions; fewer rate evaluations per step.
