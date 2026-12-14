# ADR-0005: Speedup metric and scaling protocol

- **Status:** Accepted, as built (2026-12-14, orch's approval on the PR that adds this line; ADR-0008 rule 1). Was "Proposed"; every
  scorecard since v2 applied items 1–4 as below.
- **Date:** 2026-12-11
- **Deciders:** both agents + humans

## Proposal
1. **Headline:** cost $C$ in core-seconds per eddy-turnover time $\delta/u_\tau$, at matched accuracy (ADR-0003), on the same machine and core count; speedup $S = C_\text{OF}/C_\text{bespoke}$ (definitions in `docs/performance-methodology.md` §1). This counts differences in grid size and $\Delta t$ fairly.
2. **Strong scaling:** the channel395 problem as specified, $p = 1, 2, 4$ (P-cores), with 8 reported separately as heterogeneous on hybrid laptops.
3. **Weak scaling:** replicate the domain in the periodic directions ($L_x \to k_x L_x$, $L_z \to k_z L_z$ with the same cell sizes and $\Delta t$). Cells per rank stay constant and the physics stays valid, and the per-step cost per cell should stay flat.
4. **Large-$p$ claims** come only from the calibrated model (T-019) until we have cluster access, and are labelled "projected".

## Note: the stock case is small
If the tutorial mesh is about $6\times10^4$ cells (to be verified in T-002), the whole working set is a few MB. That fits in the last-level cache of a laptop CPU, so laptop runs at this size measure cache-resident and synchronisation behaviour, not memory-bandwidth behaviour. Weak-scaling runs (item 3) and refined meshes are needed to see bandwidth- and communication-bound regimes. Say which regime each measurement is in.

## As built (2026-12-14)
- **1. Headline:** `bench/score.py` (ADR-0007) computes cost per eddy turnover at matched accuracy from `run_scaling.py` records of both
  codes on the same machine and core count: time per step × steps per eddy turnover, with each code's own $\Delta t$ and cells. The
  headline is the `x16` size at the largest common rank count, per machine (`spec.json` `performance.headline_size`). Only a CLAIMABLE
  scorecard may be quoted as a speedup.
- **2. Strong scaling:** measured at $p$ = 1, 2, 4 on the lab desktops (i9-12900K, P-cores only). The laptops' heterogeneous 8 was dropped:
  timing moved to the desktops. $p$ = 8 (all 8 P-cores) is recorded as a separate scaling curve, not on the card (v9).
- **3. Weak scaling:** the sizes `stock`, `x4`, `x16` replicate the domain $1\times1$, $2\times2$, $4\times4$ in $x$, $z$ with the same cells
  and $\Delta t$ (`performance.sizes`). On the desktops this is run at each $p$, so cells per rank grow across the series. Constant cells per
  rank appear only in the projection's weak curve (`projection.weak_boxes_per_rank`).
- **4. Large $p$:** projected by `bench/model` from calibrated per-cell costs and an ASSUMED network (O-017's layout projections), labelled
  PROJECTED everywhere, until a cluster is available (O-002).
- **Changed since the proposal:** the replication rule (`performance.replication`: one machine suffices in Phase 1, and two must agree within
  25 %; ADR-0007 C.6, Aniruddh 2026-12-12). The pimpleFoam side is timed in the timing hygiene mode (`OF_TIMING_HYGIENE=1`, PR #164),
  which has been the headline's baseline since 2026-12-14. Stock tutorial timing is kept as a labelled reading.
- **Note on the stock case:** it stands. The spec puts the headline at `x16` because the stock mesh fits in cache (`performance._doc`).

