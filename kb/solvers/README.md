# Solver surveys

Status: `todo` → `in progress (T-xxx)` → `done`. Details in each file. The notes column is
pre-survey context from general knowledge, **to be verified** by the survey.

| Solver | Why it's on the list | Task | Status |
|---|---|---|---|
| OpenFOAM (openfoam.com) | our baseline: unstructured FV, LDU matrices, PISO/PIMPLE, GAMG/PCG, processor-patch halos. We need to know exactly where it spends time on channel395 | T-006 | partial: [openfoam.md](openfoam.md) salvaged from the previous attempt (formulas from v2606 source + measured MPI counts); needs re-verification and technique cards |
| CaNS | FFT-based 2nd-order finite-difference DNS code for canonical flows (Costa 2018), pencil decomposition, GPU port | T-007 | todo |
| AFiD | pencil-distributed FD code for wall-bounded turbulence (van der Poel et al. 2015), GPU version | T-007 | todo |
| Xcompact3d | high-order compact FD framework (Bartholomew et al. 2020) built on 2DECOMP&FFT | T-009 | todo |
| 2DECOMP&FFT | pencil decomposition and distributed FFT library (Li & Laizet 2010) | T-009 | todo |
| channelflow | Fourier–Chebyshev spectral channel code (Gibson) | T-010 | todo |
| Lee & Moser $\mathrm{Re}_\tau \approx 5200$ code | how a state-of-the-art spectral channel DNS was engineered (Lee & Moser 2015, and related papers) | T-010 | todo |
| NekRS / Nek5000 | spectral-element, GPU-first; a different design point | later | todo |
| PETSc / hypre | linear-solver and multigrid design and its communication behaviour | later | todo |

For the flame case: [which open-source solver would be a fair second opponent](second-opponent-counterflow2d.md) (desk survey, nothing installed: PeleLMeX first, DLBFoam as a cheap check).

## Comparison: spectral vs finite difference for our case
_Filled in by T-010._
