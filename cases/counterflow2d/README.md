# Case: counterflow2d

A laminar methane–air counterflow diffusion flame in 2D: fuel enters from the left, air from the right, and the burnt gas leaves
through the top and bottom. Two versions: one global reaction, then the full GRI-Mech 3.0 chemistry. The timed quantity is the
**full 0.5 s transient** from the tutorial's initial state, over the same simulated time for both codes (Aniruddh, 2026-12-28).

There is no DNS and no experiment for this case. Accuracy rests on a mesh-converged reference (O-022) and on the bar set in ADR-0010 (O-023).

## Case facts
Read from **OpenFOAM v2606** on 2026-12-28 (O-021). `openfoam/extract_spec.sh` snapshots the dictionaries into `openfoam/spec/<variant>/`;
the GRI mechanism and thermo files are recorded there by sha256 only. In the Source column, `spec/` paths are relative to
`openfoam/spec/counterFlowFlame2D/`, `spec-GRI/` to `openfoam/spec/counterFlowFlame2D_GRI/`, and `src/`, `applications/` to `$WM_PROJECT_DIR`.
"Default" means the dictionaries do not set it, so the value was read in the source.

| Item | Value | Source |
|---|---|---|
| tutorials | `$FOAM_TUTORIALS/combustion/reactingFoam/laminar/`: `counterFlowFlame2D`, `counterFlowFlame2D_GRI`, `counterFlowFlame2D_GRI_TDAC` | `SUMMARY.txt` of each |
| solver | `reactingFoam` (compressible, pressure-based) | `spec/system/controlDict` |
| domain | $x \in [0, 0.02]$ m, $y \in [-0.01, 0.01]$ m; one cell across $z$ (0.02 m, `empty`) | `spec/system/blockMeshDict` |
| mesh | $100 \times 40 = 4000$ cells, uniform; $\Delta x = 0.2$ mm, $\Delta y = 0.5$ mm | `spec/system/blockMeshDict`, `SUMMARY.txt` |
| fuel inlet ($x=0$) | $U = (0.1, 0, 0)$ m/s, $T = 293$ K, $Y_{\mathrm{CH_4}} = 1$ | `spec/0/` |
| air inlet ($x=0.02$) | $U = (-0.1, 0, 0)$ m/s, $T = 293$ K, $Y_{\mathrm{O_2}} = 0.23$, $Y_{\mathrm{N_2}} = 0.77$ | `spec/0/` |
| outlet ($y = \pm 0.01$) | `totalPressure` $p_0 = 10^5$ Pa; `pressureInletOutletVelocity`; `inletOutlet` for $T$ (293 K) and species | `spec/0/` |
| initial state | $U = 0$, $p = 10^5$ Pa, $T = 2000$ K, pure N$_2$ everywhere | `spec/0/` |
| gas | ideal gas, JANAF thermo per species, sensible enthalpy as the energy variable | `spec/constant/thermophysicalProperties` |
| viscosity | Sutherland, $\mu = A_s\sqrt T/(1+T_s/T)$ with the **same** $A_s = 1.67212\times10^{-6}$, $T_s = 170.672$ for every species (5 and 53), so $\mu$ depends on $T$ only | `spec/constant/thermo.compressibleGas`; GRI thermo file; `src/thermophysicalModels/specie/transport/sutherland/sutherlandTransportI.H` |
| species diffusion | $\nabla\cdot(\mu\nabla Y_i)$ for every species, i.e. Schmidt number 1. No differential diffusion | `applications/solvers/combustion/reactingFoam/YEqn.H` |
| heat conduction | $\nabla\cdot(\alpha\nabla h)$ with $\alpha = \kappa/c_p$, $\kappa = \mu c_v(1.32 + 1.77 R/c_v)$. The Prandtl number is not 1, and the enthalpy carried by species diffusion is not included | `EEqn.H`; `sutherlandTransportI.H` |
| inert species | N$_2$ is not transported: $Y_{\mathrm{N_2}} = \max(0, 1-\sum_{i\neq \mathrm{N_2}} Y_i)$; other species are clipped at 0 | `YEqn.H` |
| heat release | $\dot Q = -\sum_i h_{f,i}\,RR_i$ (formation enthalpies) | `src/thermophysicalModels/chemistryModel/chemistryModel/StandardChemistryModel/StandardChemistryModel.C` |
| flow–chemistry coupling | per cell and step, the chemistry is integrated over $\Delta t$ from the current state. Its mean rate then enters the species and energy equations as an explicit source | `src/combustionModels/laminar/laminar.C`; `StandardChemistryModel.C` |
| chemistry cut-off | none (`Treact` default 0 K): cold cells are integrated too | `StandardChemistryModel.C` |
| time step | adaptive, `maxCo 0.4`, first step $10^{-6}$ s, no `maxDeltaT`; writes every 0.05 s, and `adjustable` writing trims steps to hit those times | `spec/system/controlDict` |
| end time | 0.5 s | `spec/system/controlDict` |
| time scheme | Euler (first order) | `spec/system/fvSchemes` |
| space schemes | `Gauss linear` gradients and Laplacians; `limitedLinear 1` convection for species and enthalpy (one shared limiter for all of them), `limitedLinearV 1` for momentum | `spec/system/fvSchemes`; `YEqn.H` |
| algorithm | PIMPLE, 1 outer and 2 pressure correctors, **no momentum predictor**, no non-orthogonal correctors | `spec/system/fvSolution` |
| linear solvers | $p$: PCG/DIC, $10^{-6}$, relTol 0.1 then 0. $h$, species: PBiCGStab/DILU, $10^{-6}$, relTol 0 | `spec/system/fvSolution` |
| parallel | the GRI cases decompose into 4 (`hierarchical 2 2 1`); the one-reaction case has no `decomposeParDict` | `spec-GRI/system/decomposeParDict` |

## What differs between the three variants
| | one reaction | GRI | GRI_TDAC |
|---|---|---|---|
| species, reactions | 5, 1 | 53, 325 | as GRI |
| rate law | CH$_4$ + 2 O$_2$ → CO$_2$ + 2 H$_2$O, irreversible, $A = 5.2\times10^{16}$, $T_a = 14906$ K | 268 reversible Arrhenius, 16 irreversible, 12 third-body, 26 Troe and 3 Lindemann fall-off | as GRI |
| chemistry integrator | `EulerImplicit`, `cTauChem 1`: first order, **no error control** | `seulex`, absTol $10^{-12}$, relTol $0.1$ | as GRI, plus DAC reduction ($10^{-4}$) and ISAT tabulation ($10^{-4}$, up to 2000 leaves) |
| outlet backflow gas | every species 0, **N$_2$ included** (mass fractions sum to 0) | N$_2$ = 1 | N$_2$ = 1 |
| function object | Bilger mixture fraction, every step | none | none |

Everything else is the same up to formatting (`diff -r` of the tutorials). The backflow row matters only if gas enters through the
outlet; `openfoam/run_split.sh` logs the outlet's in- and outflow every step so this can be checked.

## Cost split and steadiness
Pending: the runs are described in `openfoam/README.md`.
