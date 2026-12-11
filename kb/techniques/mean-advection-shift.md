# Remove the mean streamwise advection from the CFL limit (convecting frame, FARGO-style exact shift)

- **Category:** 3, 1
- **Kind:** technique
- **Evidence level:** claimed (papers: constant convecting frame for FD channel DNS; FARGO/orbital advection in astrophysical shear flows)
- **Novelty:** two levels. (a) Constant frame at the bulk velocity: established for accuracy (Bernardini, Pirozzoli, Quadrio & Orlandi
  2013). (b) $y$-dependent exact shift by the mean profile $U(y)$: **novel for us** (orbital advection, Masset 2000 and Mignone et al.
  2012, is used for Keplerian disks and shearing boxes; searches for its use in wall-bounded channel flow found nothing).
- **Status:** idea
- **Predicted gain for channel395:** steps per unit time (every bound at once), plus less dispersive error. Estimated CFL sum falls from
  about 0.86 to 0.56 (basis below), so $\Delta t$ could rise up to ~1.5x *if* the step is stability-limited and temporal accuracy holds;
  $G \approx 0.2$ at every scale. Communication-free in our x-pencil layout. Testable on the laptop.

## Idea
Split the velocity as $u = U(y) + u''$, where $U(y)$ is a fixed or slowly updated estimate of the mean streamwise profile. The linear
operator $-U(y)\,\partial_x$ is exactly diagonal in streamwise Fourier space for each $y$-plane: over a stage of length $\tau$ it is the
shift $\hat q(k_x, y, z) \leftarrow e^{-\mathrm{i}k_x U(y)\tau}\,\hat q(k_x, y, z)$. Treat it exactly (integrating factor or operator split
before the projection), and give the explicit RK3 only the remainder: advection by $u''$, the production term $v\,\mathrm{d}U/\mathrm{d}y$, and
viscous and SGS terms. The CFL limit then involves $|u''|$ instead of $|u|$ in $x$.

Variant (a) is the simple special case $U = U_b$ (a Galilean change of frame: walls move at $-U_b$). Bernardini et al. showed that this
removes most of the finite-difference dispersion error (FD schemes are not discretely Galilean-invariant) and allows larger $\Delta t$ at
the same accuracy. But in our case the near-wall fluid then moves at $\approx -U_b$, so the max CFL does not drop; only (b) lowers it everywhere.

In our x-pencil layout every $x$-line is local, so the shift is an FFT in $x$ per component (or an integer-cell shift plus a fractional
high-order interpolation, as PLUTO does): no communication.

## When it applies (preconditions)
- A periodic direction with a strong mean advection that dominates the CFL sum. Estimate for us, from the mean profile and rms of
  run record `runs/2026-12-11-aniruddh-o006-halves-new-scheme` and the stock grid at $\Delta t = 0.3$, using $|U| + 3u'_\text{rms}$ per
  direction: the $x$ term is $\approx 0.48$ of a sum of $\approx 0.86$ in the buffer and log layers ($y/\delta \approx 0.05$–$0.1$); with the
  mean removed the sum is $\approx 0.56$. The instantaneous measured max (1.2) is higher, but the ratio should be similar.
- The step is stability-limited, not accuracy-limited. A-006 moved $\Delta t$ from 0.2 to 0.3 at unchanged accuracy; $\Delta t^+ \approx 0.9$
  already, larger than the $\Delta t^+ \lesssim 0.4$ usually quoted for DNS, so temporal accuracy may bind first. That is the main doubt.

## Expected gain and why
If $\Delta t$ can grow by the CFL ratio $0.86/0.56 \approx 1.5$: saving $1 - 1/1.5 \approx 0.33$ of time-to-solution at every scale (the
number of all-to-alls per unit time falls too). Halved for the accuracy doubt: $G \approx 0.2$. Secondary gain: less dispersion of
small scales advected by the mean (Bernardini et al.), which could also help the $u'$/$w'$ gate on coarse meshes.

## Costs and risks
- Medium effort: 3 extra pairs of local $x$-FFTs per stage (or shift-interpolations), the remainder RHS, wall velocity handling, and
  consistency with the projection (a $y$-dependent shift does not commute with $\partial_y$, so the shift must happen before each stage's
  projection, not after).
- The second-order energy-conserving convection (A-001) must be re-derived for the split form, or the conservation property is lost.
- Accuracy: splitting error at large $\Delta t$; the gate decides ($R = 0.4$). The flow-rate forcing must use the total velocity.
- Interacts with [cfl-limited-time-step](cfl-limited-time-step.md) (adaptive $\Delta t$ should use the residual CFL) and with
  [pressure-once-per-rk-step](pressure-once-per-rk-step.md) (both trade splitting error for speed: test together).

## Where seen
| Code | File:function @ commit | Notes |
|---|---|---|
| Bernardini et al. 2013 (FD channel) | paper | frame at $U_b$; channel $Re_\tau \approx 550$; better spectra and convection velocities vs spectral reference, larger $\Delta t$ at equal accuracy |
| FARGO (Masset 2000) | paper | orbital advection in planetary-disk codes; the original exact-shift idea |
| PLUTO (Mignone et al. 2012) | paper | conservative orbital advection for MHD shear flows; time-step gains of about 4–12 on their tests (astrophysical, not comparable) |

## How to measure it in our code
1. First, cheap: log the three per-direction CFL terms at their max location (a diagnostic in `Channel::cfl`) to confirm the estimate above.
2. Implement (a) (frame at $U_b$) as a config switch: cheap A/B for the accuracy effect.
3. Implement (b); find the largest stable $\Delta t$ with A-006's protocol, then run the ADR-0007 halves protocol at that $\Delta t$.

## Used in our solvers
Not used.

## References
- M. Bernardini, S. Pirozzoli, M. Quadrio, P. Orlandi, "Turbulent channel flow simulations in convecting reference frames",
  *J. Comput. Phys.* 232 (2013) 1–6. https://home.aero.polimi.it/quadrio/papers/2013-JCP.pdf
- F. Masset, "FARGO: A fast eulerian transport algorithm for differentially rotating disks", *Astron. Astrophys. Suppl. Ser.* 141
  (2000) 165. https://aas.aanda.org/articles/aas/pdf/2000/01/h9069.pdf
- A. Mignone, M. Flock, M. Stute, S. M. Kolb, G. Muscianisi, "A conservative orbital advection scheme for simulations of magnetized shear
  flows with the PLUTO code", *Astron. Astrophys.* (2012); arXiv:1207.2955. https://arxiv.org/abs/1207.2955
