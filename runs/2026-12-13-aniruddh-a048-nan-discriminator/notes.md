# A-048 follow-up: why the refined C2 run with AMD went NaN. The **time step**: CFL 1.0 diverges again, CFL 0.5 does not, WALE at CFL 1.0 does not

**Question (written into job 420's header before it ran, 17:1x UTC):** job 406's refined C2 run with the AMD SGS model (60×76×60, CFL 1.0,
run.noise 0.30) went NaN between t 644 and 855, and the solver kept stepping with NaN. If the cause is the time step (explicit diffusion
with AMD's larger $\nu_t$, while the adaptive Δt is convective only), CFL 1.0 diverges again on another machine and CFL 0.5 does not. If
CFL 0.5 also diverges, suspect the implementation.

**Setup:** d1, queue job 420 (`420-X-a048-nan-d1.sh`, `job-420.log`), 18:20–18:27 UTC, untimed. Build `build-a048c-c` (50004b4, A-048
branch, `-Werror`, job 405). C2 refined mesh 60×76×60, run.noise 0.30, v7 keys (multigrid, mixed), np 4, from laminar.

| run | CFL | steps | last finite step (t) | first NaN |
|---|---|---|---|---|
| AMD | 1.0 | 6000 | 3900 (t 850.6) | **step 4000 (t 855.1)** |
| AMD | 0.5 | 12000 | 12000 (t 1363.0) | none |
| WALE (control) | 1.0 | 6000 | 6000 (t 1074.4) | none |

**Reading.**
- The outcome is the one pre-registered for a time-step cause. The divergence reproduces on a second machine at the same time (t ≈ 855,
  as in job 406's 644–855 window), halving Δt removes it to at least t 1363, and WALE at the same CFL is stable. So it is AMD-specific and
  Δt-dependent.
- The diffusion mechanism itself (AMD's $\nu_t$ against the viscous stability limit) is **not measured** here: $\nu_t$ was not output.
- **Consequence for A-048 as tested:** B.3b cannot be run with AMD on C2 under the spec at CFL 1.0 (the refined run diverges), and
  `time.cfl` is not a refinement key. Running at CFL 0.5 halves Δt, which costs more than A-048's best case (×1.2 cell ratio, P 0.15). A-048
  is **rejected as tested**.
- What would reopen it (not queued): a viscous stability limit on the adaptive Δt using $\nu + \nu_t$ (a solver change, opt-in). It pays only
  if that limit does not bind on the base mesh (40×50×40), and that is unknown.

**Not a claim**: an untimed stability probe on one machine.
