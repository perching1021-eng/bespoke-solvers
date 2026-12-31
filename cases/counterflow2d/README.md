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
| `inletValue` of N$_2$ at the outlet | 0 | 1 | 1 |
| function object | Bilger mixture fraction, every step | none | none |

Everything else is the same up to formatting (`diff -r` of the tutorials). **The N$_2$ row has no effect:** `YEqn.H` sets N$_2$ to one minus the other species on the boundary too, so gas that comes
back in is pure N$_2$ in all three. Checked by running the one-reaction case with `inletValue` 1: $T$, $U$, CH$_4$ and CO$_2$ are identical, digit for digit, at 0.05, 0.1, 0.2 and 0.5 s.

## Cost split and steadiness
OpenFOAM v2606 as shipped, serial, one i9-12900K P-core per machine, the full 0.5 s. `reactingFoamProf` gave the same fields as the stock solver in the
one-reaction case (T, U, p and all species at 0.5 s, compared as written). Run record: `o021-cost-split`.

| variant | steps | time [s] | s/step, first 0.05 s | s/step, last 0.05 s | chemistry | species | enthalpy | momentum | pressure | other |
|---|---|---|---|---|---|---|---|---|---|---|
| one reaction | 1675 | 20.9 (20.7 to 21.1 over 3 runs) | 0.013 | 0.011 | 55 % | 8 % | 10 % | 4 % | 19 % | 4 % |
| GRI | 1620 | 6062 | 2.39 | 3.86 | 99.2 % | 0.4 % | 0.3 % | 0.0 % | 0.1 % | 0.0 % |
| GRI_TDAC | 1619 | 1765 | 1.59 | 0.34 | 97.2 % | 1.5 % | 0.9 % | 0.0 % | 0.3 % | 0.1 % |

One run each for GRI and TDAC, on two machines of the same model.

- **The cost is not constant**, so it must be summed over the whole transient. A step of the settled flame costs 1.6 times one at the start with GRI and 0.2 times with TDAC.
- **TDAC's cost falls as the flame settles**, because its table then answers most cells. It differs from direct integration by at most 1.4e-3 in $T$, $U$ and the major species, 3.0e-3 in CO and
  4.8e-3 in OH from 0.1 s on (rms over range), and by 7.4e-4 in $T$ at 0.5 s. NO, still tiny early on, differs by 9.9e-2 at 0.05 s and 2.7e-3 at 0.5 s. This is the difference between two runs with the
  same time steps and tolerances, not an error against the reference.
- **The tutorial's linear-solver tolerance makes OpenFOAM skip work.** Species, enthalpy and velocity are solved to an absolute residual of $10^{-6}$. Late in the run many steps start below that, get
  zero iterations and leave the field unchanged: 18 to 31 % of the solves in the one-reaction case, depending on the field; with GRI 25 % for CH$_4$ and at most 2 % for the other fields checked; none
  with TDAC. Smaller steps are skipped more often, so refining the step without tightening the tolerance does not converge (O-022).
- With GRI, everything except chemistry takes about 50 s of the run. A chemistry kernel that costs nothing would leave that.

**Is it steady at 0.5 s?** Change between the last two snapshots (0.45 and 0.5 s), rms over the cells divided by the field's range:

| variant | T | U | CH$_4$ | O$_2$ | CO$_2$ | H$_2$O | CO | OH | NO |
|---|---|---|---|---|---|---|---|---|---|
| one reaction | 2.5e-5 | 3.0e-5 | 1.5e-5 | 2.2e-5 | 2.8e-5 | 2.8e-5 | | | |
| GRI | 5.4e-5 | 1.4e-5 | 3.3e-5 | 4.1e-5 | 6.8e-5 | 7.3e-5 | 9.3e-5 | 2.5e-4 | 1.1e-4 |
| GRI_TDAC | 2.1e-4 | 9.0e-5 | 1.5e-4 | 2.0e-4 | 2.8e-4 | 2.6e-4 | 2.8e-4 | 4.6e-4 | 1.8e-3 |

Steady for our purposes. TDAC stops settling at about 2e-4, most likely the noise of its table.

**Outlet backflow.** In the one-reaction case gas enters through the outlet until 8.2 ms, most strongly in the first 0.1 ms. None enters after that.

## The reference solution (O-022)
There is no exact solution, so the reference is OpenFOAM itself, refined, with four things changed from the tutorial. None of them changes the equations. The **baseline** for timing keeps the tutorial's settings.

| Change | Why | How |
|---|---|---|
| chemistry balanced with transport | the tutorial's splitting leaves the settled flame about 100 K too cold with one reaction, at any practical step | `build_balanced_app.sh` |
| tight linear solvers | at $10^{-6}$ many small steps are skipped (see above), so refining the step does not converge | `TIGHT=1` |
| momentum predictor | smaller step error in the transient | `system/fvSolution:PIMPLE/momentumPredictor=yes` |
| GRI only: one central scheme per field for species and enthalpy | see below | `system/fvSchemes:divSchemes/div(phi,Yi_h)=Gauss multivariateIndependent { ".*" linear; }` |

**The tutorial's shared limiter.** `div(phi,Yi_h) Gauss limitedLinear 1` uses one limiter for all transported fields: the smallest value over the 53 species and $h$ (`src/finiteVolume/interpolation/surfaceInterpolation/multivariateSchemes/multivariateScheme/multivariateScheme.C`).
Some trace species nearly always asks for limiting, so with GRI every field is convected with close to first-order upwind. On 100x40 this raises the settled heat release from 2139.7 to 2188.3 W/m (+2.3 %) and shifts $T$ by 8.6e-3 (rms over range).
**It is a first-order error, not another solution:** on 200x80 the shift is 3.8e-3 in $T$ and +0.9 % in heat (order 1.2 and 1.3), while the central scheme itself moves by only 7.3e-4 and 0.14 % between the two meshes.
A limiter of its own for each field gives nearly the central result: on 100x40 at most 1.7e-3 apart (CO; $T$ 4.2e-4), in every gated field less than the change from 100x40 to 200x80. So nothing is added to the uncertainty for the scheme.
Not checked: 400x160, and the ignition phase (record `o022-gri-shared-limiter`).
With one reaction there are only four species and the effect was not separated. The plain `multivariateIndependent limitedLinear 1` without a list fails while reading the dictionary; the form above works.

**State, one reaction** (400x160, record `o022-reference-one-reaction-400x160`). From 0.2 s on the uncertainty is at most 1.2e-3 in every gated field. Earlier there is no settled reference: at 0.1 s
the result still depends on OpenFOAM's first time step (3.6e-3 in CO$_2$, record `o022-first-time-step`), and at 0.02 and 0.05 s neither code converges, because gas flows back in through the outlets (record `o022-reference-one-reaction`). So accuracy is judged from 0.2 s on.

**State, GRI** (400x160, records `gri-0p2s`, `gri-0p3s`, `gri-0p5s`): from 0.2 s on the uncertainty is within its limits for every gated quantity; the largest share is OH at 0.2 s. ADR-0010 says how the reference is used.

## Our scored runs
`scored_runs.py` runs our solver for the scorecard of ADR-0010. The first run after the freeze is the one that counts, so the script refuses to start from an edited checkout, stops a binary built from another commit, and will not repeat
a run that finished. A run that broke off is listed as void and needs `--again REASON`. `runs.json` holds every run in order, with its settings, commit, largest mass error and largest error of each element's total.
`--manifest` turns it into the part of the scorer's manifest that comes from our runs; it refuses trials.
`--trial` tests the script on meshes that are not scored; the hold-out cannot be tried. Tested that way with the solver of e93d7aa3, together with each refusal. `--self-test` checks the rest.
