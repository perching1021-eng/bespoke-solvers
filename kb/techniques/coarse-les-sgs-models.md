# SGS models built for coarse, anisotropic LES grids (AMD, Vreman, σ) instead of WALE

- **Category:** 1
- **Kind:** technique
- **Evidence level:** claimed (Rozema, Bae, Moin & Verstappen 2015, AMD, channel flow on anisotropic grids; Sun & Verstappen 2025, QR and AMD
  with a symmetry-preserving discretisation at $\mathrm{Re}_\tau \approx 180$; Vreman 2004; Nicoud et al. 2011, σ-model)
- **Novelty:** established
- **Status:** **rejected as tested (A-048)**: the refined C2 run with AMD diverges at CFL 1.0 (`a048-nan-discriminator`); see *Measured*; related card [anisotropic-les-length-scale](anisotropic-les-length-scale.md)
- **Predicted gain for channel395:** cell ratio. C1 is 40×50×48 because $w'^+$ (B.1) and the $U^+$ refinement test (B.3b, via $\mathrm{Re}_\tau$)
  bind below $n_z = 48$. Passing at $n_z = 40$ gives cell ratio 1.33 (×1.2); at $n_z = 30$, 1.00 (×1.6). Probability 0.15 / 0.05.

## Idea
WALE with $\Delta = (\Delta x\Delta y\Delta z)^{1/3}$ (the tutorial's model). AMD derives the eddy viscosity from a minimum-dissipation
condition with the anisotropic grid built in (no filter-width approximation); it is consistent on grids like ours ($\Delta x : \Delta z \approx 2.4$).
Its constant is the scheme's modified Poincaré constant (literature value for second-order central; no tuning).

## When it applies (preconditions)
- The binding errors are resolved-scale errors that the SGS model influences. O-019 H3: more WALE dissipation made $w'^+$ worse ($C_w$ 0.5),
  and no model at all gave 0.191 at 40×50×30, so dissipation **level** is not the lever. Only a model that redistributes dissipation
  anisotropically could help. Arxiv 1708.09531 (Re_τ 395): SGS dissipation strongly affects the buffer-layer fluctuations, not the mean or
  the log layer.
- The $U^+$ refinement failure at $n_z = 40$ is a $\mathrm{Re}_\tau$ rise on refinement (397 → 399.7). A model that changes the wall shear's
  mesh dependence could move it either way.

## Expected gain and why
×1.2 at $n_z = 40$ (C2 passes B.1 face already: $w'^+$ 0.113; it failed B.3b on $U^+$ by 0.0014 over the tolerance). ×1.6 at $n_z = 30$ needs
$w'^+$ ε + 2σ from 0.150 to below 0.145 **and** B.3b on 40×50×30 → 60×76×45 (failed on $U^+$ via $\mathrm{Re}_\tau$ 389 → 397).

## Costs and risks
- Code: one more model in `channel_sgs.cpp`, opt-in (E ≈ 2 agent-days incl. probe).
- Not tuning toward the gates: one model, its published constant, one pre-registered mesh pair.

## Measured (A-048, 13 Dec)
- Opt-in `sgs.model=amd` (A-048 branch, 50004b4). The C2 pair: base 40×50×40 was stable at CFL 1.0. The refined 60×76×60 run at CFL 1.0 went NaN
  at t ≈ 644–855 (job 406), and the solver kept stepping with NaN.
- Discriminator (job 420, d1; reading pre-registered in the job header): AMD at CFL 1.0 diverges again (NaN at step 4000, t 855); AMD at CFL 0.5
  stays finite to t 1363; WALE at CFL 1.0 stays finite to t 1074. So the failure is AMD-specific and Δt-dependent, which is the pre-registered
  time-step outcome. The suspected mechanism is explicit diffusion with AMD's larger $\nu_t$, because the adaptive Δt is convective only. $\nu_t$ was
  not measured.
- Consequence: B.3b cannot run at CFL 1.0 with AMD (`time.cfl` is not a refinement key), and CFL 0.5 halves Δt, which costs more than the best
  case (×1.2 in the cell ratio).
- What would reopen it (not queued): a viscous stability limit on Δt using $\nu + \nu_t$ (opt-in solver change). It helps only if that limit
  does not bind on the base mesh.

## How to measure it in our code
Probe: the C2 pair (40×50×40 → 60×76×60), AMD with the literature constant, one realisation first: B.1 and B.3b with the face statistic.
Kill: B.1 or B.3b fails, or $\mathrm{Re}_\tau$ still rises > 0.5 % on refinement.

## References
- W. Rozema, H. J. Bae, P. Moin, R. Verstappen, "Minimum-dissipation models for large-eddy simulation", Phys. Fluids 27, 085107 (2015). https://authors.library.caltech.edu/records/kefzd-2py54
- Sun & Verstappen, "Artificial and eddy viscosity in LES, part 2: turbulence models", arXiv 2502.08165. https://arxiv.org/html/2502.08165v2
- "Influence of subgrid scale models on the buffer sublayer in channel flow", arXiv 1708.09531. https://ar5iv.arxiv.org/html/1708.09531
