# A second opponent for `counterflow2d`: which open-source solvers could run this flame?

**Question** (orch, 30 December 2026): we want to be faster than OpenFOAM *and other open-source solvers*, but have compared with OpenFOAM only. Which other code would be a fair second opponent?
**Basis:** repositories, manuals and papers, read on 31 December 2026 (local date). **Nothing was installed or run**, so the work per code is a judgement, not a measurement. "Read" means seen in the source or the manual, "claimed" means said by the authors.

## Recommendation
1. **PeleLMeX is the fair second opponent.** It solves the low-Mach equations, as we do, ships GRI-Mech 3.0 with 53 species and 325 reactions, has a two-dimensional counterflow flame among its cases, runs on CPUs with MPI, and is actively developed. Beating it says more than beating OpenFOAM.
2. **DLBFoam is the cheapest check of the most likely objection**, "your OpenFOAM only had slow chemistry". It needs OpenFOAM from openfoam.org instead of our v2606, and that version ships the same tutorial.
3. **FDS is a possible third**, and the simplest to install. It is close to our solver in design, but its equations are the hardest to match.

Whether to install any of them is Aniruddh's decision.

## What the case asks for
Two dimensions, 20 mm x 20 mm, start at rest in N$_2$ at 2000 K, inlets at 293 K, two open sides where gas also comes in, 0.5 s. The tutorial's transport is simple but unusual, and an opponent has to solve the same equations or it is another flame:
- one Sutherland viscosity for all species; every species diffuses with $\mu$ (Schmidt number 1);
- conductivity $\kappa = \mu c_v(1.32 + 1.77R/c_v)$, so neither the Prandtl nor the Lewis number is constant;
- heat flux $\alpha\nabla h$, without the enthalpy that species diffusion carries.

## The candidates
| Code | Low-Mach, 2-D, detailed chemistry | GRI 3.0 | CPU | State | Work to set up our flame | Verdict |
|---|---|---|---|---|---|---|
| **PeleLMeX** | yes: finite volume, adaptive mesh, spectral deferred corrections, CVODE (read) | shipped, 53 species and 325 reactions (read) | MPI, C++20 | commits this week | **medium:** own start and inlets (one header file), and transport, see below | **second opponent** |
| **DLBFoam** (add-on to OpenFOAM) | as OpenFOAM: compressible solver at low speed | shipped, with an analytical Jacobian (read) | MPI | commits this month; OpenFOAM 10 to 14 and dev, **not v2606** (read) | **small:** the tutorial exists in openfoam.org's version 13; change the chemistry entries, and check its transport | **check of the chemistry objection** |
| **FDS** | low-Mach with a DNS mode; a direct FFT pressure solver by default; CVODE (read) | input file shipped (read) | MPI and OpenMP, ready-made releases | release in November 2026 | **small to install, large to match:** written for fires; viscosity and conductivity can be given as tables, the rest is open | possible third |
| **DeepFlame** | `dfLowMachFoam`, chemistry from Cantera (read) | a Cantera file is shipped (read) | MPI; the focus is on GPUs and neural networks | commits this week; needs OpenFOAM 7, Cantera and PyTorch | medium to large: many dependencies | no: another OpenFOAM, harder to install |
| **laminarSMOKE** | made for laminar flames with detailed chemistry | any CHEMKIN mechanism (claimed) | MPI | last commit March 2022; OpenFOAM 2.2 to 4 (read) | large: old OpenFOAM, several libraries | no: not maintained |
| **nekRS / nekCRF** | nekRS has a low-Mach example; nekCRF adds the chemistry | in nekCRF | both | nekCRF was "not publicly available" when its paper was written (2024); no repository found | - | no, unless it is published |
| **NGA2** | low-Mach; the README names combustion models | no finite-rate chemistry found; its `counterflow` example is two liquid jets (read) | MPI | commits in November 2026 | very large | no |

## PeleLMeX in more detail
- **Fits** (read): `Exec/Production/CounterFlow` has inflow on two sides and outflow on the others. It uses dodecane at about 8 atm and ignites a cold flow with a hot kernel, so fuel, pressure and start must be replaced. First step, growth of the step and CFL number are settings.
  The Sutherland model has the same formula for the viscosity as the tutorial.
- **Does not fit** (read): it takes conductivity from a constant Prandtl number, or species diffusion from a constant Lewis number. The tutorial has neither. That needs a small change in the transport model. How it treats the enthalpy carried by diffusion has to be compared as well.
- **Not known until tried:** whether the open sides let gas come in at total pressure $p_0$ with a given composition. In our case gas comes in there during the first milliseconds, and the start decides the result at 0.1 s.
- **Fair settings:** no mesh refinement for "same mesh", and its adaptive mesh as a second result, because that is its strength. The chemistry tolerance has to be chosen by its own convergence, as we did for ours.
- **Known for:** scaling on large GPU machines. Its authors report about 4 times the speed of a CPU node on a GPU node for another flame, and most of the time in chemistry (claimed). **No published CPU time for a case like ours was found.**

**The work, in order:** build it and write our case; change its transport to the tutorial's; study its mesh, step and chemistry tolerance; then the timing campaign as for OpenFOAM. The first milestone is cheap and decides the rest:
GRI on 100x40 to 0.1 s, compared with our reference. If gas does not come in through its open sides as it should, stop there.

## Two ways to be fair
- **Same equations:** change its transport to the tutorial's. Then our reference and our bar apply to it, and one scorecard compares all three. *Preferred.*
- **Its own equations:** simpler, but then its flame is another flame, only the time can be compared, and a sceptic can call it unfair both ways.

## Open questions
1. Is a second opponent wanted now, or after the OpenFOAM scorecards?
2. If DLBFoam: does openfoam.org's tutorial give the same flame as v2606? Its species diffusion may differ. Compare without DLBFoam first.

## Sources
- PeleLMeX: [repository](https://github.com/AMReX-Combustion/PeleLMeX) (`6cbaff2f`; `Exec/Production/CounterFlow`, `Docs/sphinx/manual/LMeXControls.rst`), [paper](https://joss.theoj.org/papers/10.21105/joss.05450), [performance page](https://amrex-combustion.github.io/PeleLMeX/manual/html/Performances.html).
  PelePhysics (`6434d048`; `Mechanisms/grimech30/mechanism.H`, `Source/Transport/Sutherland.H`).
- DLBFoam: [repository](https://github.com/Aalto-CFD/DLBFoam) (README, branches), papers [arXiv 2105.12070](https://arxiv.org/pdf/2105.12070) and [arXiv 2112.05834](https://arxiv.org/pdf/2112.05834). The tutorial: `tutorials/multicomponentFluid/counterFlowFlame2D_GRI` in [OpenFOAM-13](https://github.com/OpenFOAM/OpenFOAM-13).
- FDS: [repository](https://github.com/firemodels/fds) (User Guide: simulation modes, pressure solver, CVODE; `Utilities/Input_Libraries/Chemical_Mechanisms/FDS/Methane_grimech30.fds`).
- DeepFlame: [repository](https://github.com/deepmodeling/deepflame-dev) (`docs/source/qs/install.rst`), [arXiv 2210.07094](https://arxiv.org/pdf/2210.07094). laminarSMOKE: [repository](https://github.com/acuoci/laminarSMOKE).
- nekCRF: [arXiv 2409.06404](https://arxiv.org/html/2409.06404v1). nekRS: [repository](https://github.com/Nek5000/nekRS). NGA2: [repository](https://github.com/desjardi/NGA2).
- The tutorial's equations: [`cases/counterflow2d/README.md`](../../cases/counterflow2d/README.md).
