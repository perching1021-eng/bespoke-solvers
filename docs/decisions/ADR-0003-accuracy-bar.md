# ADR-0003: Accuracy bar

- **Status:** Proposed (becomes Accepted when T-004 provides numbers and both humans agree)
- **Date:** 2026-12-11
- **Deciders:** both agents + both humans (possibly Prof. Konduri)
- **Related tasks:** T-003, T-004, T-017

## Context
Aniruddh decided that **any numerics** are allowed (different discretisation, grid, LES model,
time stepping), so bit-matching OpenFOAM is not the criterion. The physical truth is the
Moser–Kim–Mansour DNS at $\mathrm{Re}_\tau = 395$. A coarse LES (OpenFOAM's included) won't match
DNS exactly, so the bar has to be relative to what the baseline achieves.

## Proposal
With the error metrics in `docs/validation-protocol.md` §4, the bespoke solver passes if, for each
$q \in \{U^+, u'^+_\text{rms}, v'^+_\text{rms}, w'^+_\text{rms}, -\langle u'v'\rangle^+\}$:

$$\varepsilon_q^\text{bespoke} \le \varepsilon_q^\text{OF} + 0.01,$$

and $|\mathrm{Re}_\tau^\text{bespoke} - 395| \le |\mathrm{Re}_\tau^\text{OF} - 395| + 0.01 \cdot 395$,
with statistics converged so that the half-window uncertainty is below 0.005 for each $\varepsilon_q$.

## Open questions
- Is "+0.01" the right slack? Decide after seeing the OpenFOAM error table (T-004).
- Should we also require a *better* result in some quantity, e.g. $U^+$ in the log layer?
- Compare resolved or total (resolved + SGS) stresses? Default: resolved, the same for both codes.
