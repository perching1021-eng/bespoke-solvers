# Scrutiny of the OpenFOAM baseline: why pimpleFoam gives $\mathrm{Re}_\tau \approx 345$ (O-007, 2026-12-11)

**Question.** The stock `pimpleFoam` LES of channel395 gives $\mathrm{Re}_\tau = 344.9$ (salvaged, `docs/reports/salvaged-2026-12-11.md` §1),
12 % below the DNS (392.24). Our solver gives 390.6 on the same mesh. Is the baseline broken (a set-up error we would be unfair to
compare against), or is the low value a real property of pimpleFoam on this mesh? T-004 turns OpenFOAM's errors into the accuracy bar
(ADR-0007), so this has to be settled first.

**Answer.** The low $\mathrm{Re}_\tau$ is a real property of pimpleFoam's numerics on this mesh. It is not a set-up error, not the
statistics method, and not the SGS model at the wall. The baseline stands as the stock case, with one correction: start it from an
initial field in the mesh's own cell order. Details and evidence follow. Every number cites a run record in `.collab/coord/runs/`.

## 1. Set-up checks
| Check | Finding | Evidence |
|---|---|---|
| Case files | identical to the v2606 tutorial `incompressible/pimpleFoam/LES/periodicPlaneChannel` | `cases/channel395/openfoam/spec/` (T-002) |
| Initial field | **scrambled** in the stock `Allrun`: `renumberMesh -overwrite -constant` renumbers the mesh but not `0/U`, so the field is in blockMesh order on a renumbered mesh. It costs a ~600-unit transient ($\mathrm{Re}_\tau$ 676 → 286 → 326 → 350), but the run then settles at the same level as a consistent start | T-002 record `t002-of-stock-full`; `check_initial_order.py` |
| Friction velocity | force-based ($u_\tau^2 = \bar G\,\delta$, from `meanVelocityForce`'s logged gradient), the same definition as ours (validation-protocol §3) | `to_profile.py`, `forcing_retau.py` |
| Wall stress | force $u_\tau$ and viscous wall-gradient $u_\tau$ agree to $1.3\times10^{-4}$ (window 1500–3000); $\nu_t/\nu$ at the first cells is $1.7\times10^{-4}$ (the `0/nut` wall BC is zeroGradient, but WALE gives $\nu_t \approx 0$ there) | §2 |

## 2. Consistent-start run (the corrected baseline)
`run_accuracy.sh 4 o007-consistent`: stock numerics, mesh and $\Delta t = 0.2$, with the initial field renumbered together with the mesh.
The run goes to $t = 4500$, and the two halves of the averaging window are (1500, 3000] and (3000, 4500].

PLACEHOLDER-CONSISTENT

## 3. Sensitivity: which knob moves $\mathrm{Re}_\tau$?
Short runs from the same consistent start, with windows (500, 1000] and (1000, 1500] (`T_HALF=500`). One setting is changed per run
(`FOAM_SET`, kept in each case's `log.foamSet`).

PLACEHOLDER-VARIANTS

## 4. Our solver for comparison
| Run | $\mathrm{Re}_\tau$ (h1, h2) | Record |
|---|---|---|
| ours, WALE, $\Delta t = 0.2$ | 390.6 (391.0, 390.2) | `o006-halves-new-scheme` |
| ours, no SGS, $\Delta t = 0.2$ | 398.3 (398.9, 397.7) | `o007-ours-nosgs` |
| ours, WALE, $\Delta t = 0.3$ | 390.7 (390.4, 390.9) | `a006-dt0-3` |

In our code WALE lowers $\mathrm{Re}_\tau$ by ~2 %. Our force and wall-gradient $u_\tau$ agree to $10^{-5}$.

## 5. Literature
A low skin friction from OpenFOAM LES of channel flow at $\mathrm{Re}_\tau \approx 395$ on coarse meshes is reported elsewhere. These
are claimed results; we have not re-run them.
- A KTH study (ETMM12, mech.kth.se/~matteomo/docs/ETMM12paper.pdf) finds that OpenFOAM's dynamic-SGS and no-model LES underpredict skin
  friction and so overpredict the mean velocity. Its explicit algebraic SGS model fixes this.
- A CFD Online thread (forum 223335) reports pimpleFoam + WALE at a nominal 395 coming out at $\mathrm{Re}_\tau \approx 350$.

PLACEHOLDER-CONCLUSION
