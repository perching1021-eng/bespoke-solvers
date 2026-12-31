# A second version of the solver: would one reaction pass with it? (O-037)

**No.** With the first step of #271 the mass rule is met (largest error 9.96e-4 on 400x160, 4.79e-4 on 800x320), but the refinement rule is missed by CH4 at 0.2 s: its error grows by 3.4e-4 at least and 6.2e-4 at most, and 1.6e-4 is allowed: 2 to 4 times
as much as it may. orch, 31 December: no version 2 for the sake of one reaction; it stays "not claimable" and the rule stays as it is.

**`v2` without that first step (92412a28, branch `apratim/O-037-v2`) gives the frozen solver's results** with about half the pressure iterations and less than half the all-reduces. It is a version for scaling and waits like #267 and #276.

Trials on a laptop, never scored, nothing timed. Settings and snapshots of the scored runs, 8 ranks unless said otherwise. No run was compared with the OpenFOAM reference directly; section 2 says how its errors are bounded.
Changes are in the units of `accuracy.py` (relative to the reference's range, the flame's position in mm).

**Read with the number:** the reference starts with 1e-6 s like the frozen solver, and moves with its own `deltaT` too. Farther from the reference does not mean farther from the truth.

## 1. The first step alone (08a2fbcc + #271), one reaction
| | frozen, 400x160 | 800x320 | first step of #271, 400x160 | 800x320 |
|---|---|---|---|---|
| first step [s] | 1e-6 | 1e-6 | 2.3e-7 | 5.8e-8 |
| steps | 7176 | 14508 | 7329 (+2.1 %) | 15007 (+3.4 %) |
| largest mass error | 9.69e-4 | 1.32e-3 | 9.96e-4 | 4.79e-4 |
| largest element error | 9.2e-4 | 1.16e-3 | 9.5e-4 | 4.9e-4 |

The frozen runs repeat the scored mass errors (9.67e-4 and 1.32e-3).

## 2. Refinement, one reaction
**Method.** On one mesh, the error of a run lies between |d - E| and d + E, with d its distance to the frozen run and E the official error of the frozen solver there (record `2026-12-29-aniruddh-scored-accuracy-08a2fbcc`). From both meshes follows the least
by which the error can grow; the most is n, the distance between the run's own two meshes, if that is smaller than what E allows. **Check:** the same bound with the frozen 400x160 run as the only known one contains the official errors of the frozen 800x320 run in 30 of 30 cases (`raw/method-check.txt`).

| 0.2 s | change on 400x160 | on 800x320 | growth, least | most | allowed (u) | |
|---|---|---|---|---|---|---|
| T | 1.1e-3 | 2.2e-3 | 5.9e-4 | 1.1e-3 | 8.0e-4 | open |
| **CH4** | 6.2e-4 | 1.2e-3 | **3.4e-4** | 6.2e-4 | **1.6e-4** | **misses** |
| O2 | 1.0e-3 | 2.0e-3 | 6.2e-4 | 9.5e-4 | 1.0e-3 | holds |
| CO2, H2O | 1.2e-3 | 2.4e-3 | 6.6e-4 | 1.1e-3 | 1.2e-3 | holds |
| Ux | 6.8e-4 | 1.3e-3 | 1.1e-4 | 6.2e-4 | 6.3e-4 | holds |
| Uy | 1.3e-4 | 2.6e-4 | -1.5e-4 | 1.3e-4 | 3.2e-4 | holds |
| heat | 1.9e-4 | 3.5e-4 | -5.7e-4 | 1.3e-4 | 8.7e-4 | holds |
| peak T | 3.9e-5 | 2.5e-5 | 4.2e-5 | 1.2e-4 | 4.6e-4 | holds |
| flame [mm] | 5.4e-3 | 1.0e-2 | 3.3e-3 | 4.6e-3 | 3.4e-3 | open |

- **0.3 s:** all hold, CH4 only just (at most 8.0e-5, allowed 8.6e-5). **0.5 s:** all hold; the changes are 5.2e-6 at most (flame 2.5e-5 mm).
- **Main rule on 400x160:** holds in the worst case, official error + change + u is at most 31 % of the bar (`raw/main-rule-first.txt`).
- **Why it grows:** the new first step is 4 times smaller than the old one on 400x160 and 17 times on 800x320, and the flame remembers its start until about 0.3 s.

## 3. Another start, tried once and dropped
First step kept at 1e-6 s but taken twice, the second time with a velocity that supplies what the first pass missed (branch `apratim/O-037-start`, 40f85769). To 0.02 s: 1.03e-3 on 400x160, **1.80e-3 on 800x320**, so the mass rule is missed. After the
first step alone: 2.2e-4 and -1.6e-3 (frozen 7.8e-4 and 1.3e-3). A first draft corrected the mass fluxes instead of the velocity and cured nothing; it was changed because of the mass error, before any comparison of the flame.
No further rule was tried: each would be another try at passing the same test.

## 4. Everything together, with the first step of #271 (020947cd)
Against the first step alone, from 0.2 s on: 7.2e-6 at most in every gated quantity on 400x160 and 800x320 (flame [mm] included), the same mass errors, 7329 and 15005 steps, iterations 5.4 -> 2.3 and 5.9 -> 2.3. The verdicts of section 2 are the same, one by one (`raw/tight-v2.txt`).
So of the five changes only the first step moves the flame. 100x40 and 200x80 with both chemistries: `raw/changes.txt`.

## 5. `v2` without that first step (92412a28) against 08a2fbcc
#267, #276, the absolute stop and two all-reduces. Largest change over 0.2, 0.3 and 0.5 s:

| | T | CH4 | O2 | CO2 | H2O | CO | OH | Ux | Uy | heat | peak T | flame [mm] | iterations |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| one, 100x40, 8 ranks | 2.2e-8 | 1.3e-8 | 3.2e-8 | 3.5e-8 | 3.5e-8 | | | 7.0e-7 | 1.9e-7 | 3.4e-7 | 6.3e-9 | 2.6e-7 | 4.7 -> 2.4 |
| one, 100x40, 1 rank | 1.6e-8 | 1.3e-8 | 1.5e-8 | 2.0e-8 | 2.0e-8 | | | 1.5e-6 | 5.8e-7 | 7.2e-7 | 3.4e-8 | 6.0e-9 | 4.7 -> 2.4 |
| one, 200x80, 8 ranks | 9.2e-9 | 5.8e-9 | 9.6e-9 | 1.1e-8 | 1.1e-8 | | | 1.3e-6 | 2.9e-7 | 3.0e-7 | 4.5e-9 | 7.1e-8 | 5.4 -> 2.2 |
| one, 200x80, 1 rank | 1.6e-8 | 8.0e-9 | 1.6e-8 | 1.8e-8 | 1.8e-8 | | | 1.2e-6 | 3.8e-7 | 3.6e-7 | 6.6e-9 | 5.4e-8 | 5.4 -> 2.3 |
| GRI, 100x40, 8 ranks | 4.7e-6 | 7.5e-7 | 5.3e-6 | 1.2e-5 | 3.2e-6 | 2.5e-5 | 1.0e-4 | 1.3e-5 | 7.8e-6 | 4.6e-5 | 5.6e-6 | 7.0e-5 | 8.2 -> 3.7 |
| GRI, 100x40, 1 rank | 4.8e-6 | 1.1e-6 | 5.7e-6 | 1.3e-5 | 4.4e-6 | 3.0e-5 | 1.1e-4 | 2.5e-5 | 1.6e-5 | 3.1e-5 | 3.6e-6 | 6.6e-5 | 8.2 -> 3.7 |
| GRI, 200x80, 8 ranks | 3.2e-6 | 8.1e-7 | 3.4e-6 | 7.7e-6 | 2.7e-6 | 2.1e-5 | 6.8e-5 | 9.4e-6 | 5.3e-6 | 1.8e-5 | 4.7e-6 | 4.5e-5 | 8.0 -> 3.4 |
| GRI, 200x80, 1 rank | 2.7e-6 | 7.2e-7 | 3.0e-6 | 6.3e-6 | 2.6e-6 | 1.8e-5 | 6.1e-5 | 9.7e-6 | 8.0e-6 | 2.6e-5 | 1.9e-6 | 3.0e-5 | 8.0 -> 3.4 |
| *for scale: GRI, 200x80, **frozen** on 1 against 8 ranks* | 3.1e-6 | 7.2e-7 | 3.2e-6 | 7.8e-6 | 2.5e-6 | 1.9e-5 | 6.9e-5 | 1.2e-5 | 6.9e-6 | 3.4e-5 | 3.0e-6 | 2.5e-5 | |

- **GRI:** the changes are as large as those of the frozen solver between 1 and 8 ranks.
- **Steps, largest mass error and largest element error are the same** to the digits printed in all eight pairs: mass 3.55e-3 on 100x40 and 1.70e-3 on 200x80, elements 3.60e-3 or 3.61e-3 and 1.74e-3.
- **Only the absolute stop changes results.** With it off, `v2` and 08a2fbcc agree in all 17 digits, every file and step line: one reaction to 0.5 s on 1, 4, 6 and 8 ranks, GRI to 0.1 s on 1 and 8 ranks (100x40). The same held for section 4 against
  the first step alone (GRI on 4 and 8 ranks).

**Calls per step** of the busiest rank, counted (`bench/mpicount`, 100x40, 4 x 2 ranks, 2 ms to 0.5 s, chemistry not shared, element totals off):

| | one reaction, before | after | GRI, before | after |
|---|---|---|---|---|
| iterations | 5.1 | 2.2 | 8.3 | 3.7 |
| all-reduces | 19.4 | 8.4 | 28.8 | 11.4 |
| halo messages sent | 76.4 | 55.6 | 85.7 | 60.0 |
| waits for halos | 76.4 | 26.7 | 85.7 | 28.1 |
| halo bytes sent | 31464 | 22932 | 175531 | 125384 |
| all-to-all calls | 20.5 (all ranks) | 13.3 (in a row or column) | 33.1 (all ranks) | 22.1 (in a row or column) |
| all-to-all bytes | 67251 | 35432 | 108412 | 59040 |

## Files
`raw/`: `tight-first.txt`, `tight-v2.txt` (section 2, all times), `method-check.txt`, `changes.txt` (sections 1 and 4), `versus.txt`, `noise.txt` (section 5), `runs.txt` (the last line of every run, and the 17-digit comparisons); the scripts (`$REPO` stands for the clone; they need
`cases/counterflow2d`'s `accuracy.py` beside them).
