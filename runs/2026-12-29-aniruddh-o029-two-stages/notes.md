# O-029: two stages (ROS2) instead of four (ROS34PW2) in the GRI chemistry

**What changed.** `chem_stages = 2` selects ROS2 (Verwer et al. 1999): a W-method of order 2 with an embedded order 1, L-stable, two rate evaluations and two solves per step. Before: ROS34PW2, order 3 with an embedded order 2,
four of each. Both build one Jacobian and one LU per step. One reaction keeps four stages.
GRI, `chem_rel=1e-2`, `chem_abs=1e-8`, `keep_rate=1`, full 0.5 s. A comparison of two settings of our own solver, not a speed-up against OpenFOAM.

## Timing
lab-2, exclusive queue slot (job 657), one P-core per rank, settings in turn, three rounds. Median (smallest .. largest). Raw: `raw/lab-2-timing.txt`. Built from the experiment branch, which has the same ROS2 code and more timers.

| case | stages | steps per integrated cell | us per cell step | kernel, slowest rank [s] | wall [s] |
|---|---|---|---|---|---|
| 100x40, 1 rank | 4 | 1.37 | 10.73 | 19.7 (19.6..19.7) | 24.5 (24.4..24.5) |
| | 2 | 1.93 | 7.35 | 18.9 (18.9..19.3) | 23.8 (23.7..24.2) |
| 200x80, 1 rank | 4 | 1.17 | 10.79 | 93.9 (92.8..99.6) | 145.6 (144.5..151.5) |
| | 2 | 1.50 | 7.37 | 82.6 (82.6..110.1) | 134.3 (134.2..161.4) |
| 200x80, 4 ranks | 4 | 1.17 | 11.05 | 24.4 (24.1..24.5) | 45.5 (45.0..46.0) |
| | 2 | 1.50 | 7.57 | 21.3 (21.3..22.2) | 42.5 (42.3..43.0) |

- The whole run takes 3 % less on 100x40, 8 % on 200x80 with 1 rank and 7 % with 4. A step costs a third less, but there are 28 to 41 % more of them.
- One 1-rank run with two stages was slow in the chemistry only (161 s). Cause not found; it is kept in the table.

## Accuracy
Against our own tight runs (host6, 1 rank; `raw/accuracy-host6.txt`). Gated: largest rms over range of T, CH4, O2, CO2, H2O, CO, OH and heat release. Species: how many of the 53 are off by more than 1 % / 10 % of their own range.

| mesh | stages | gated at 0.1, 0.2, 0.3, 0.5 s | species > 1 % / > 10 % |
|---|---|---|---|
| 100x40 | 4 | 5.0e-4, 2.8e-4, 2.6e-4, 1.1e-4 | 12/1, 7/1, 7/2, 6/2 |
| | 2 | 2.1e-4, 2.4e-4, 2.4e-4, 1.1e-4 | 9/1, 8/2, 8/2, 7/2 |
| 200x80 | 4 | 1.4e-4, 2.8e-4, 2.1e-4, 1.7e-4 | 8/0, 4/1, 6/1, 6/1 |
| | 2 | 1.4e-4, 2.5e-4, 2.0e-4, 1.7e-4 | 8/0, 5/0, 6/1, 5/1 |

- Gated quantities: the same or better. Species count: the same within one or two.
- **C3H7 gets worse** (200x80: up to 2.4e-1 of its range against 2.6e-2; 100x40: 9.5e-1 against 3.1e-1). CH2CHO gets better. Both are trace radicals below the absolute tolerance, and with kept rates they depend on rounding (record `o029-gri-tolerances`).
- **Element totals**, largest error at any step on 200x80: C 0.021 %, H 0.007 %, O 0.006 %, N 0.174 % (limit 0.2 %). On 100x40 N has 0.36 %, as before; that is not the scored mesh.

## Tests
`ctest` 3 of 3 with `-Werror` on host6 (branch `aniruddh/O-029-two-stages`, on main). The unit test checks that two stages converge to the same answer and conserve atoms and enthalpy.
