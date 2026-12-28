# O-021: where OpenFOAM spends its time on counterflow2d, and whether 0.5 s is steady

v2606, serial, tutorial settings, full 0.5 s, one i9-12900K P-core with the machine otherwise idle (queue's exclusive slot). One reaction and GRI on lab-4 (`aniruddh-lab-12900k-4`), TDAC on lab-2
(`aniruddh-lab-12900k-2`), same CPU model. App: `reactingFoamProf` (OpenFOAM's own profiling triggers). Raw tables per 0.05 s window: `raw/split-all.txt`.

| variant | steps | time [s] | s/step first, last 0.05 s | chemistry | species | enthalpy | pressure |
|---|---|---|---|---|---|---|---|
| one reaction (3 runs: 20.88, 21.05, 20.74) | 1675 | 20.9 | 0.013, 0.011 | 55 % | 8 % | 10 % | 19 % |
| GRI (1 run) | 1620 | 6062 | 2.39, 3.86 | 99.2 % | 0.4 % | 0.3 % | 0.1 % |
| GRI_TDAC (1 run) | 1619 | 1765 | 1.59, 0.34 | 97.2 % | 1.5 % | 0.9 % | 0.3 % |

- **Steady at 0.5 s:** the last 0.05 s changes fields by at most 2.5e-4 (GRI) and 3e-5 (one reaction), rms over range. TDAC keeps moving at 2e-4 to 2e-3.
- **TDAC against GRI** at the ten snapshots: `raw/tdac-minus-gri.txt`. At most 1.4e-3 in T, U and major species from 0.1 s on.
- **Skipped solves:** with the tutorial's absolute tolerance of 1e-6, 18 to 31 % of species and enthalpy solves in the one-reaction case do zero iterations. GRI: 25 % for CH4, at most 2 % for the other
  fields checked. TDAC: none.
- **N2 backflow value** (tutorial 0, GRI variants 1): no effect, T, U, CH4 and CO2 identical in every digit written (`raw/backflow-repeats.txt`). `YEqn.H` overwrites it.

These are timings of the tutorial's settings, not the baseline for a speedup: ADR-0010 (O-023) will set that.
