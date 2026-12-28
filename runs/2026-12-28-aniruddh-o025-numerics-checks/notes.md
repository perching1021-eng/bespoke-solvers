# O-025: remaining checks of ADR-0011: order in time with GRI, and negative mass fractions

**Accuracy only, no timing.** host6 (shared, busy). Our solver with the mass feedback (`mass_time` 1 ms, code of PR #229). Differences are rms over 100x40 cells / range of the reference.

## Order in time with the full chemistry
GRI, 100x40, chemistry tolerance 1e-5, no rate reuse (`keep_rate` 0). Every step limit cut by 1, 2, 4 and 8 (`courant`, `dt_max` by s, `change` by s squared). Change to the next smaller step:

| | 1 to 1/2 | 1/2 to 1/4 | 1/4 to 1/8 | normal step to 1/8 |
|---|---|---|---|---|
| T, 0.02 s | 1.1e-3 | 9.7e-4 | 5.8e-4 | 2.7e-3 |
| T, 0.05 s | 4.0e-4 | 2.2e-4 | 1.1e-4 | 7.2e-4 |
| T, 0.1 s | 1.1e-4 | 3.6e-5 | 2.3e-5 | 1.5e-4 |
| OH, 0.1 s (the worst gated field) | 2.6e-3 | 7.9e-4 | 2.3e-4 | 3.6e-3 |

- It converges. Order for T: 1.6 then 0.6 at 0.1 s, 0.9 and 1.0 at 0.05 s, 0.2 and 0.7 at 0.02 s. OH at 0.1 s: 1.7 and 1.8. So about first order, as with one reaction.
- At 0.02 s it converges slowly. That time is not gated.
- At the gated time 0.1 s the normal step's error is 1.5e-4 in T and 3.6e-3 in OH, against a cap of 1e-2.
- Largest mass error at 1/8 step: 0.35 % at 0.17 ms on this coarse mesh, so it does not fall with the step alone; it falls with the mesh (`o025-mass-feedback`).

## Full GRI run with the mass feedback, 200x80
0.5 s completed. Largest mass error over all steps 0.170 % (at 0.05 ms), 1.7e-6 at the end. Heat release 2142.16 W/m, highest cell T 1952.28 K.

## Negative mass fractions
Lowest values in the snapshots (`raw/lowest-mass-fractions.txt`; `a2`, `d2`: one reaction on 100x40, 200x80; `gb1`, `G200`: GRI on the same meshes. `gb1` is from before the feedback). Snapshots only, not every step.
- Gated species, 0.1 s: CH4 -5.7e-5 on 100x40 and -6.2e-6 on 200x80. OH at most 2 % of its own maximum below zero (0.02 s, 100x40).
- Trace radicals: CH2CHO reaches -63 % of its own maximum on 100x40 and -27 % on 200x80 at 0.1 s; C up to -25 % and -12 %.
- They fade as the flame settles, and shrink with the mesh. No element totals were measured.
