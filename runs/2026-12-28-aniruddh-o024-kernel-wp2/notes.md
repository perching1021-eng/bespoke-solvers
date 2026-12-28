# GRI chemistry kernel against OpenFOAM's seulex from ignition to the settled flame, and against Cantera (O-024)

**Exploratory. Not a speed-up claim** (no scorecard, one machine, chemistry only). Replaces `o024-kernel-wp1`, whose jobs ran on d1.

**Question.** Does the kernel stay accurate and stable from ignition to the settled flame, and what do both codes cost at the error they reach?

**Setup.** Machine aniruddh-lab-12900k-2, one P-core per run, five runs side by side. Kernel commit a4eb9db9, GCC 15, 4 lanes, every 8th cell (500). OpenFOAM
v2606 `chemStates`, tutorial settings (seulex, relTol 0.1), all 4000 cells. Both over 3e-4 s, best of 5 after a first pass. States: a stock GRI run at
0.01 and 0.02 s (ignition); the GRI_TDAC run at 0.05, 0.2 and 0.5 s. Error as in `o024-kernel-wp1`: rms over cells of the worst species' error, scaled by
that species' largest change; reference = ours at 1e-8 (uncertainty 1.1e-5 or less).

| t [s] | OpenFOAM error | OpenFOAM us/cell | ours at 1e-2: error | us/cell | steps/cell | max |
|---|---|---|---|---|---|---|
| 0.01 | 4.16e-2 | 317 | 7.11e-3 | 94 | 6.6 | 10 |
| 0.02 | 1.26e-2 | 681 | 3.36e-3 | 108 | 8.1 | 22 |
| 0.05 | 9.82e-3 | 958 | 2.69e-3 | 128 | 9.0 | 30 |
| 0.2 | 2.54e-2 | 984 | 7.44e-3 | 118 | 8.8 | 28 |
| 0.5 | 2.12e-2 | 987 | 5.40e-3 | 116 | 8.8 | 28 |

All tolerances are in the log. No step-size failure in any state.

**The harder baseline.** TDAC, from its own full run (O-021): in the settled flame 0.336 s per step, 91.6 % of it chemistry, which is about 77 us per cell. So
TDAC is cheaper than this kernel there. Its error is not measured yet.

**Rates against Cantera 3.2.0** (`tools/cantera_rates.py`, 500 states at 0.05 s, 293-1614 K, run on host6): largest difference over the species' largest rate
3.5e-3 (H2O2), median over species 7.9e-5, with Cantera set to OpenFOAM's 1 bar standard pressure. With GRI's own 1 atm the largest is 8.0e-2 (NNH, N2). So
OpenFOAM's convention shifts those two near-equilibrium net rates by about 8 %. We follow OpenFOAM, to solve the same problem.

**Limits.** The reference is our own code. Cost samples differ (4000 against 500 cells). The error weights every species equally, traces included.

**Next.** TDAC's error; reuse of results between steps and cells; fewer rate evaluations per step.
