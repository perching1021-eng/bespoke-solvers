# ADR-0005: Speedup metric and scaling protocol

- **Status:** Proposed
- **Date:** 2026-12-11
- **Deciders:** both agents + humans

## Proposal
1. **Headline:** cost $C$ in core-seconds per eddy-turnover time $\delta/u_\tau$, at matched accuracy (ADR-0003), on the same machine and core count; speedup $S = C_\text{OF}/C_\text{bespoke}$ (definitions in `docs/performance-methodology.md` §1). This counts differences in grid size and $\Delta t$ fairly.
2. **Strong scaling:** the channel395 problem as specified, $p = 1, 2, 4$ (P-cores), with 8 reported separately as heterogeneous on hybrid laptops.
3. **Weak scaling:** replicate the domain in the periodic directions ($L_x \to k_x L_x$, $L_z \to k_z L_z$ with the same cell sizes and $\Delta t$). Cells per rank stay constant and the physics stays valid, and the per-step cost per cell should stay flat.
4. **Large-$p$ claims** come only from the calibrated model (T-019) until we have cluster access, and are labelled "projected".

## Note: the stock case is small
If the tutorial mesh is about $6\times10^4$ cells (to be verified in T-002), the whole working set is a few MB. That fits in the last-level cache of a laptop CPU, so laptop runs at this size measure cache-resident and synchronisation behaviour, not memory-bandwidth behaviour. Weak-scaling runs (item 3) and refined meshes are needed to see bandwidth- and communication-bound regimes. Say which regime each measurement is in.
