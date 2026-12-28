# O-022: reference solution, one reaction

OpenFOAM v2606, balanced build (`cases/counterflow2d/openfoam/balanced/one-reaction`), linear solvers tight (1e-12; p 1e-9), **tolerances read back from every run** (`raw/series.md`). Our solver: `counterflow2d` as in `o026-solver-v0`
(`r1`, `L2`) and `o027-gri-100x40` (`ow*`). host6, lab-2, lab-4, all shared or busy: **accuracy only, no timing**. Differences are rms over 100x40 cells / range of the field. "Largest" is over the seven gated fields.

## Settled flame and 0.2 s: usable
| | 0.2 s | 0.5 s |
|---|---|---|
| step: maxCo 0.1 to 0.05, 200x80, T (largest) | 1.5e-3 (1.9e-3) | 8.5e-5 (2.4e-4) |
| mesh: 100x40 to 200x80, T | 1.5e-3 | 1.6e-3 |
| ours against OpenFOAM, 100x40, T | 2.3e-3 | 2.5e-3 |
| ours against OpenFOAM, 200x80, T (largest) | 7.8e-4 (1.1e-3) | 7.4e-4 (9.8e-4) |

- Settled peak T: 2114.0 K (100x40), 2112.8 K (200x80). Heat release 2379.9 and 2373.2 W/m. Ours on 200x80: 2112.2 K, 2370.0 W/m.
- **The gap between the two codes falls about 3 times per mesh doubling** and does not level off. (The message of 16:31 UTC gave 6.0e-4 at 0.2 s, against the run at maxCo 0.025, which was stopped at 0.31 s.)
- On 100x40, stock and unsplit runs continued from their settled states at maxCo 0.005 and 0.002 end at 2112.8 to 2114.8 K. All three couplings lead to the same settled flame.
- Stock OpenFOAM at maxCo 0.1: 2079 K. Its error is the splitting of chemistry and transport.

## 0.1 s: usable
At the finest step (maxCo 0.0125, momentum predictor): largest change 2.0e-3 from 100x40 to 200x80, 1.0e-3 from 200x80 to 400x160. Ours against OpenFOAM: 2.8e-3, 3.7e-3 and 3.0e-3 on the three meshes, so this gap has **not** been shown
to fall. It is a third of the 0.01 cap.

## 0.02 and 0.05 s: no reference
| largest change | 0.02 s | 0.05 s |
|---|---|---|
| OpenFOAM, finest step, 100x40 to 200x80 | 2.5e-2 | 8.6e-3 |
| OpenFOAM, finest step, 200x80 to 400x160 | 1.4e-2 | 6.4e-3 |
| OpenFOAM, 400x160, maxCo 0.05 to 0.0125 | 2.1e-2 | 6.4e-3 |
| ours against OpenFOAM, 400x160 | 4.5e-2 | 9.9e-3 |

The cap allows an uncertainty of 2.5e-3. **Cause:** gas enters through the outlets in the first 8 ms. The tutorial holds a face with inflow at 293 K and gives a face with outflow zero gradient. A hot cell that turns to inflow cools
across half a cell, contracts, and pulls in more gas; that can turn its neighbours.
- OpenFOAM on 800x320 (maxCo 0.05): mid-outlet T 907 K at 4 ms, 693 K at 5 ms; the inflow part of the outlet goes 28 %, 94 %, 25 %, 91 % at 4, 5, 6 and 7 ms.
- Ours does it on 400x160 at every step size tried (down to 1/8).
- Refining across the outlet only (up to 100x320), the two codes settle and come close: 870 K (OpenFOAM) and 847 K (ours) at 8 ms. Refining along it only, OpenFOAM's mid-outlet T at 4 ms is 543, 746 and 1133 K on 100, 400 and 800 columns.
- Not shown: that no mesh or step would converge. OpenFOAM at a smaller step on 800x320 was not run.

## Void runs
Every run made before 15:50 UTC with the tutorial's tolerance 1e-6, and the first predictor series, where a script error left that tolerance in place. None is used here.

## Still open
0.2 to 0.5 s on 400x160 (running), and the GRI reference.
