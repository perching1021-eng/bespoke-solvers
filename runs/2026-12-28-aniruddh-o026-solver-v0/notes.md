# O-026: one-reaction solver v0 against the prototype and OpenFOAM

Commit 20aa0579. host6 (shared, other jobs running: **wall times mean nothing**). Settings of `config/one-reaction.ini` unless noted. Differences: rms over cells / range (maximum in `raw/compare.txt`).

| T difference at | 0.02 s | 0.05 s | 0.1 s | 0.2 s | 0.5 s |
|---|---|---|---|---|---|
| 4 ranks - 1 rank, 100x40 | 3.0e-12 | 1.5e-12 | 2.6e-12 | 1.4e-11 | 5.7e-11 |
| prototype at Courant 0.4 (`o025-lm2d-round2`), 100x40 | 1.2e-3 | 2.5e-4 | 5.8e-5 | 1.6e-5 | 6.5e-7 |
| step control four times tighter (`change=0.005`), 100x40 | 6.3e-4 | 1.1e-4 | 3.2e-5 | 3.2e-6 | 7.9e-9 |
| 200x80 - 100x40 | 1.2e-2 | 6.5e-3 | 2.9e-3 | 6.2e-4 | 3.9e-4 |
| OpenFOAM balanced, maxCo 0.05, tight tolerances, 100x40 | 2.2e-2 | 7.6e-3 | 1.7e-3 | 2.3e-3 | 2.3e-3 |
| OpenFOAM stock, maxCo 0.05, tight tolerances, 100x40 | 2.3e-2 | 9.3e-3 | 3.8e-3 | 3.7e-3 | 3.9e-3 |

Settled flame (0.5 s): peak T 2112.29 K (100x40) and 2112.19 K (200x80); heat release 2369.57 and 2369.97 W/m. OpenFOAM balanced on 100x40: 2113.89 K, 2378.9 W/m.

Reading:
- The parallel version gives the serial answer, and reproduces the prototype.
- Against OpenFOAM the two schemes differ in space too (central against limited linear), so agreement has to be judged under refinement. That is O-022's series, still running. At 0.02 to 0.05 s
  OpenFOAM's own step error is of the size of the difference (T changes by 6.8e-3 at 0.02 s from maxCo 0.05 to 0.025).
- Largest mass error: 0.44 % (100x40) and 0.17 % (200x80) among the printed steps.
