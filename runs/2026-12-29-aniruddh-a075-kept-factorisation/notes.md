# A-075: keep a cell's factorised matrix over a few flow steps: accuracy

GRI, two stages, tolerances of `config/gri.ini`. Branch `aniruddh/A-075-kept-factorisation`. host6, shared: **accuracy only**. The clean timing is in its own record (`speedups-timing`).
A cell uses its factorised matrix up to 5 more times (`keep_lu = 5`) while its time step changes by less than 2 %. The scheme is a W-method: it keeps its order with any matrix, so the matrix costs accuracy only through the error constant,
and the error estimate still rejects bad steps. A step that fails with a kept matrix is repeated with a fresh one.

| rms over range against the tight run | 100x40, 0.1 / 0.2 / 0.3 / 0.5 s | 200x80, 0.1 / 0.2 / 0.3 / 0.5 s |
|---|---|---|
| largest gated, two stages alone | 2.1e-4 / 2.4e-4 / 2.4e-4 / 1.1e-4 | 1.4e-4 / 2.5e-4 / 2.0e-4 / 1.7e-4 |
| **largest gated, kept matrices** | 2.1e-4 / 2.5e-4 / 2.2e-4 / 1.1e-4 | 2.1e-4 / 2.6e-4 / 2.0e-4 / 1.7e-4 |
| species over 1 % / 10 %, two stages alone | 9/1, 8/2, 8/2, 7/2 | 8/0, 5/0, 6/1, 5/1 |
| **species over 1 % / 10 %, kept matrices** | 10/1, 8/2, 7/2, 7/2 | 8/0, 5/1, 6/1, 5/1 |

- Element totals over all steps, 200x80: C 0.021, H 0.007, N 0.174, O 0.006 %, as with two stages alone. A kept matrix conserves the elements only to its own 32-bit rounding: about 1e-11 per step in the unit test.
- Steps with a kept matrix: 32 % on 100x40, 45 % on 200x80. Tried and failed: 0.3 and 0.6 %.
- C3H7 is a trace and the worst species in both: 2.0 of its range on 100x40 at 0.3 s (0.95 without), 0.25 on 200x80 (0.24 without). On 100x40 it varies that much between any two of our settings.
- Slow ignition with transport (cold methane against hot air, 1200 to 1400 K, record `a076-cold-cells`): the ignition moves by at most 1.6e-4 against every cell integrated in every step.
- Results depend on the number of ranks at the level of the tolerance, as with `keep_rate`: a cell integrated by another rank gets a fresh matrix.
