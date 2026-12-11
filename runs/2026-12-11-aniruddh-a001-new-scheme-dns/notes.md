## Question
Does the A-001 convection fix (symmetry-preserving interpolation on the graded y axis) change the agreement with the MKM DNS?

## Setup (identical for both records except the binary)
- Mesh 40 x 50 x 30 (`build/case/grid.dat`), dt 0.2, WALE on, 2 ranks (1 x 2 x 1), initial field = OpenFOAM tutorial `periodicPlaneChannel/0.orig/U.gz`
  via `tools/foam_to_raw.py`; 20000 steps, statistics over steps 5001-20000 (t = 1000-4000, 1500 samples); `tools/profiles.py` vs `cases/channel395/reference/data`.
- old = main `ae495b4` (distance-weighted convection) · new = `aniruddh/A-001-solver-fixups` (symmetry-preserving convection, p-ghost exchange, FFTW_ESTIMATE).
- Accuracy only: the ms/step in `log.txt` is **not** a measurement (busy machine, load ~1.5; the two runs overlapped; the new run was on E-cores by mistake).

## Result
| | old scheme | new scheme | DNS |
|---|---|---|---|
| Re_tau (from the driving force) | 388.6 | 391.4 | 392.2 |
| 6-block std error of Re_tau (blocks of 2500 steps, from the logged force) | 0.8 | 0.9 | |
| rms / max abs du+ | 0.29 / 0.52 | 0.42 / 0.67 | |
| U_bulk+ | 17.18 | 17.05 | 17.54 |

## Conclusion
The differences (+2.8 in Re_tau, +0.13 in rms du+) are within the run-to-run spread already seen for the **same** old scheme
(salvaged runs: Re_tau 390.9 vs 387.7, rms du+ 0.39 vs 0.26; `solvers/channel395/README.md` Status). The two metrics also move together: Ubar is fixed, so a
higher u_tau lowers U+ everywhere. So one run per scheme does **not** resolve an accuracy difference either way. The fix is justified by the energy-conservation
test, not by these runs. The block error underestimates the true uncertainty (neighbouring blocks are correlated).

## Next
Resolve with replicas (different rank counts or initial perturbations) and half-window statistics (ADR-0007, O-006).
