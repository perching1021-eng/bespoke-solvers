# A-081: a first time step that scales with the cell size

- **Codes:** old = 08a2fbcc (frozen), first step 1e-6 s on every mesh. New = 34f2cfba (branch `apratim/A-081-first-step`), first step = f times the largest stable step of explicit diffusion, f = 1/8. It falls with dx^2.
- **Series with other first steps:** 08a2fbcc plus switches for the first step (`raw/experimental-switches.diff`, read from new to experimental).
- **Machine:** a laptop, 8 ranks. Accuracy and step counts only; the wall times in the raw files are not benchmarks.
- **Measure:** rms of the difference over the range of the field. "Mass error" is the solver's own relative mass error; "largest" is over the whole run.

## 1. Mass error of the start, one reaction
| mesh | after step 1, old | after step 1, new | largest, old | largest, new |
|---|---|---|---|---|
| 100x40 | 2.2e-4 | 7.3e-4 | 3.55e-3 | 3.00e-3 |
| 200x80 | 4.2e-4 | 3.9e-4 | 1.70e-3 | 1.75e-3 |
| 400x160 | 7.8e-4 | 1.9e-4 | 7.9e-4 | 9.3e-4 |
| 800x320 | 1.32e-3 | 9.4e-5 | 1.32e-3 | 4.8e-4 |
| 1600x640 (to 2e-5 s) | 1.91e-3 | 4.7e-5 | 1.93e-3 | 2.4e-4 |

400x160 comes from the series with the long list of snapshot times (section 3); with the short list the largest error is 9.7e-4 (old) and 1.0e-3 (new), both at 13 to 16 ms.

With the new rule both halve from mesh to mesh. A second error of opposite sign, which peaks a few steps later, sets the largest value; it is not caused by the first step.
f = 1/4 has a smaller largest error on 800x320 and 1600x640 (3.1e-4, 1.6e-4), because the two errors cancel better. 1/8 was taken because it leaves 200x80 nearly as it was (f = 0.135 there).

## 2. Whole runs, old to new
| case | steps | T at 0.1 s | T at 0.2 s | largest field at 0.2 s |
|---|---|---|---|---|
| one reaction 100x40 | 1773 -> 1767 | 1.9e-3 | 2.4e-4 | 2.5e-4 (H2O) |
| one reaction 200x80 | 3540 -> 3541 | 2.9e-4 | 3.7e-5 | 4.0e-5 (H2O) |
| GRI 100x40 | 1692 -> 1685 | 2.1e-3 | 2.7e-4 | 7.8e-4 (OH) |
| GRI 200x80 | 3367 -> 3369 | 3.1e-4 | 4.0e-5 | 1.4e-4 (OH) |
| one reaction 400x160, to 0.1 s | 1254 -> 1405 (+12 %) | **8.7e-3** | not run | |
| one reaction 800x320, to 0.02 s | 870 -> 1295 (+49 %) | not run | | |

On 400x160, 136 of the 151 extra steps come before 20 ms. (`raw/compare.out`)

## 3. Is the change on 400x160 noise? No
Two runs of the same code that differ only in the list of snapshot times (steps are cut to land on them), T at 0.1 s: (`raw/snap.out`)

| mesh | old rule | new rule |
|---|---|---|
| 100x40 | 2.0e-5 | 1.2e-5 |
| 200x80 | 4.0e-6 | 4.6e-6 |
| 400x160 | 1.2e-3 | 3.9e-5 |

On 400x160 the old rule took 1254 or 1162 steps depending on that list, and T at 0.02 s differed by 4.6e-2. One pair of lists per case, so these are examples, not a spread.

## 4. How far each start is from that of a small first step
T at 0.1 s against f = 1/32: (`raw/settle.out`)

| mesh | old rule (its f) | new rule |
|---|---|---|
| 100x40 | 5.5e-5 (0.034) | 2.0e-3 |
| 200x80 | 3.3e-3 (0.135) | 3.0e-3 |
| 400x160 | 1.2e-2 (0.54) | 3.5e-3 |

The old start's error grows with the mesh, the new one's hardly does. 100x40 is worse with the new rule, since its first step is now 3.7 times longer. f = 1/32 was not itself shown to be converged at 0.1 s.

## 5. What speaks against the new rule
- **Mesh convergence at 0.1 s looks worse.** Change of T from mesh to mesh (100 to 200, 200 to 400, 400 to 800; averaged onto 100x40): old 2.9e-3, 4.4e-4, 1.8e-3; new 5.1e-3, 7.5e-3, 7.6e-3; f = 1/32: 6.1e-3, 8.1e-3, not run. (`raw/conv.out`)
  A small first step gives the same picture as the new rule, so the start itself is not converged in the mesh at 0.1 s. Why the old rule's results lie closer together was not found out; errors that cancel are possible.
- **Compared with OpenFOAM on 31 Dec: the new start is farther away on 400x160** (one reaction; see section 5 of `2026-12-30-apratim-o034-flow-or-step`). Not recommended for merging.

## 6. Against the task's conditions
| condition | result |
|---|---|
| first-step error no longer grows with the mesh | met |
| largest mass error falls from 200x80 to 800x320 | met: 1.75e-3, 9.3e-4, 4.8e-4 |
| change below 1e-4 from 0.2 s on | met for one reaction on 200x80 only; GRI 200x80 has 1.4e-4 in OH; **missed** on 100x40 |
| at most 1 % more steps | met on 100x40 and 200x80; **missed** on 400x160 (+12 % to 0.1 s) |
| orch: results at 0.1 s move by much less than 1e-3 | **missed** except on 200x80 (3e-4) |
