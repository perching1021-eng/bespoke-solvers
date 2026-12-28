# O-023: all species of GRI, not only the gated ones: our solver and the TDAC tutorial

Computed with `cases/counterflow2d/accuracy.py` (branch of #226). Accuracy only, no timing. The gate sees 7 of the 53 species; this counts how many of the 52 that vary (all but AR) are off, rms over the 100x40 mesh, relative to their own range.

## 1. Against the reference — `raw/all-species.txt`
Reference so far: OpenFOAM on 200x80, `linear` scheme, maxCo 0.2. The final one is 400x160 (O-022, still running), so **this is a first look**, and its own error is part of every number.
Off by more than 1 % / more than 10 % of their range:

| run | 0.1 s | 0.2 s | 0.3 s | 0.5 s | worst at 0.2 s |
|---|---|---|---|---|---|
| **ours, 200x80** (scored mesh; 1e-2, 1e-8, rates kept) | 12 / 1 | 6 / 1 | 5 / 1 | 6 / 1 | CH2CHO 0.24 |
| ours, 100x40 | 35 / 1 | 32 / 1 | 33 / 2 | 32 / 2 | CH2CHO 0.51 |
| **OpenFOAM, TDAC tutorial, 100x40** (sets the bar) | 52 / 18 | 50 / 14 | 50 / 13 | 50 / 13 | CH2CO 0.85 |
| OpenFOAM, plain GRI tutorial, 100x40 | 52 / 16 | 50 / 13 | 50 / 13 | 50 / 13 | CH2CO 0.85 |

- **Ours is not worse than TDAC**, on the same mesh or on the scored one.
- The tutorial's errors come from its convection scheme and time step, not from TDAC: plain GRI has the same.
- TDAC on the scored mesh (200x80) has not been run yet; it comes with the timing campaign.

## 2. What the chemistry shortcut alone changes
Each code against its own run without the shortcut, 100x40:

| | 0.1 s | 0.2 s | 0.3 s | 0.5 s |
|---|---|---|---|---|
| TDAC against plain GRI, OpenFOAM | 26 / 3 | 13 / 3 | 13 / 3 | 13 / 3 |
| our tolerances and kept rates against our tight run (record `o029-gri-tolerances`; 51 species, without N2) | 12 / 1 | 7 / 1 | 7 / 2 | 6 / 2 |

So our shortcut spoils fewer species than TDAC does. The worst ones differ: C3H8, HOCN and H2CN for TDAC; CH2CHO and C3H7 for ours.
