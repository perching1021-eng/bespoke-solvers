# Grid-anisotropy-aware LES length scale instead of the cube root of the cell volume

- **Category:** 1, 3
- **Kind:** technique
- **Evidence level:** claimed (papers, tested on LES of channel flow at $Re_\tau = 395$ against the Moser–Kim–Mansour DNS)
- **Novelty:** recent ($\Delta_\text{lsq}$, Trias et al. 2017, in few codes; the "rational" length scale $\delta_\text{rls}$, Trias et al. Dec 2025).
  Novel for us with WALE on a staggered second-order grid: the papers use the S3QR/S3PQ models.
- **Status:** idea
- **Predicted gain for channel395:** cells needed for the accuracy bar. If it lets the stock $n_z = 30$ pass the $w'^+$ gate (today we
  need $n_z = 60$, task brief O-012 and O-007), half the cells and roughly half the work at every scale. Discounted for the chance that
  it does not fix $w'$: $G \approx 0.3$. One-line change in `Channel::updateNut`, so cheap to try.

## Idea
WALE (like most eddy-viscosity models) needs a filter width $\Delta$. We use Deardorff's $\Delta_\text{vol} = (\Delta x\,\Delta y_j\,\Delta z)^{1/3}$
(`case/channel.cpp`, `updateNut`). On our grid the cells are strongly anisotropic: $\Delta x = 0.1$, $\Delta z = 0.067$, and $\Delta y_j$ from
$0.0096$ at the wall to $0.10$ at the centre, an aspect ratio of up to about 10. $\Delta_\text{vol}$ then mixes a fine direction into the
width and makes the model's dissipation depend on the cell shape rather than on which directions the resolved gradients actually point.

Trias et al. (2017) replace it by a flow-dependent length that weights each direction by the local velocity gradient:

$$
\Delta_\text{lsq} = \sqrt{\frac{G_\Delta G_\Delta^T : G G^T}{G G^T : G G^T}}, \qquad G = \nabla u, \quad G_\Delta = G\,\mathrm{diag}(\Delta x, \Delta y, \Delta z).
$$

It reduces to $\Delta$ on isotropic grids. On channel LES at $Re_\tau = 395$ with spanwise refinements, the mean velocity barely changed
with $N_z$ under $\Delta_\text{lsq}$, while $\Delta_\text{vol}$ results moved noticeably. The 2025 follow-up proposes a "rational" length,
essentially the distance between adjacent cell centres evaluated at faces, or a cell-centred form
$\tilde\delta = \sqrt{\mathrm{tr}(\hat G \hat G^T)/\mathrm{tr}(G G^T)}$, again with channel $Re_\tau = 395$ tests (via OpenFOAM and NOISEtte
for the isotropic cases) showing mean profiles and resolved $k$ nearly independent of $N_z$. $G$ is already computed in `updateNut`.

## When it applies (preconditions)
- An eddy-viscosity LES on an anisotropic grid, where part of the accuracy error is the SGS model being too active or too passive in
  some region. Holds: stretched $y$, $\Delta x \ne \Delta z$.
- It only helps if part of our $w'$ error comes from the model's dissipation level rather than from the second-order discretisation of
  the $x$–$z$ derivatives. A-008 (refine $z$) and a "no model" or "model ×0.5" run tell which; see
  [fourth-order-staggered-xz](fourth-order-staggered-xz.md), which attacks the discretisation side.

## Expected gain and why
If the stock $n_z = 30$ passes the gate, cells halve vs the $n_z = 60$ mesh, which halves memory traffic, transpose bytes, and (by the
CFL in $z$) can allow a larger $\Delta t$. $G = 0.3$ = 0.5 × a rough 60 % chance that the model, not the discretisation, sets the $w'$
error. The papers show robustness of the mean and resolved $k$ to $N_z$; they **do not report $w'$**, so this is a guess.

## Costs and risks
- Very low effort: a few lines in `updateNut`, a config switch `sgs.delta = vol | lsq | rls`, one A/B. The cost per cell rises by a
  few flops (contractions of the $3\times3$ $G$ already in registers).
- WALE's constant $C_w$ was calibrated with $\Delta_\text{vol}$ on near-isotropic grids; switching $\Delta$ may need re-checking $C_w$.
  Calibrating a constant to the DNS would be overfitting the gate: keep the published constants.
- Accuracy risk both ways (might make $u'$ or $\langle u'v' \rangle$ worse while fixing $w'$); the gate decides.

## Where seen
| Code | File:function @ commit | Notes |
|---|---|---|
| Trias et al. 2017 | paper | $\Delta_\text{lsq}$; channel $Re_\tau = 395$, base $32^3$ stretched, $N_z$ up to 512, S3QR/S3PQ model; also square cylinder and decaying isotropic turbulence |
| Trias, Ruano, Duben, Gorobets 2025 | paper | rational length $\delta_\text{rls}$; channel $Re_\tau = 395$ on $48\times48\times N_z$ and $24\times24\times N_z$; mean and $k$ nearly $N_z$-independent |
| channel395 | `src/case/channel.cpp:Channel::updateNut` | uses $\Delta_\text{vol}$ (`std::cbrt(dx * dy(j) * dz)`) |

## How to measure it in our code
1. Switch `sgs.delta`; run the ADR-0007 halves protocol on the stock mesh ($40\times50\times30$) with each option.
2. Compare $\varepsilon$ for all five gate quantities, especially $w'^+$, against the $n_z = 60$ result. Adopt only if the stock mesh passes.
3. Cost per step from the `momentum` timer (should change by a few %).

## Used in our solvers
Not used.

## References
- F. X. Trias, A. Gorobets, M. H. Silvis, R. W. C. P. Verstappen, A. Oliva, "A new subgrid characteristic length for turbulence simulations
  on anisotropic grids", *Phys. Fluids* 29, 115109 (2017); arXiv:1711.03014. https://arxiv.org/abs/1711.03014
- F. X. Trias, J. Ruano, A. Duben, A. Gorobets, "A rational length scale for large-eddy simulation of turbulence on anisotropic grids"
  (2025); arXiv:2512.22717. https://arxiv.org/abs/2512.22717
- F. Nicoud, F. Ducros, "Subgrid-scale stress modelling based on the square of the velocity gradient tensor", *Flow Turbul. Combust.* 62
  (1999) 183–200 (WALE, the model we use).
