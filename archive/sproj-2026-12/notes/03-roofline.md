---
tags: [performance, roofline, notes]
---
# 03 · Roofline for OpenFOAM's core kernel

> [!tip] New to roofline? Read [[00-background-primer]] Part C first; this note assumes it.

$$P=\min\big(P_{\text{peak}},\ I\cdot B\big),\qquad I=\frac{\text{flops}}{\text{bytes moved from DRAM}},\qquad I^*=\frac{P_{\text{peak}}}{B}\ \text{(ridge point)}$$

## LDU sparse matrix–vector product
Storage: diagonal $d\in\mathbb R^n$, coefficients $u,\ell\in\mathbb R^F$, owner/neighbour indices $O(f),N(f)$:
$$y_i=d_ix_i\ \ \forall i;\qquad \forall f:\ y_{N(f)}\mathrel{+}=\ell_f x_{O(f)},\quad y_{O(f)}\mathrel{+}=u_f x_{N(f)}.$$
Hex mesh ($F\approx3n$), symmetric pressure matrix, doubles, 32-bit labels, ideal caching of $x$ and $y$:
- per cell: about 32 B for 1 flop;
- per face: 16 B for 4 flops.
$$I\approx\frac{1+3\cdot4}{32+3\cdot16}=\frac{13}{80}\approx0.16\ \text{flop/B}$$

## Filling in your laptop's numbers (do this, don't trust estimates)
- $B$: from `bench/bw_triad` with all cores. Note the single-core number too.
- $P_{\text{peak}}$: cores $\times$ clock $\times$ flops/cycle. AVX2 with 2 FMA units gives 16 double-precision flops/cycle/core. Take the clock from `lscpu`, and remember the all-core clock is lower than the advertised turbo. Your laptop is hybrid: $P_{\text{peak}}\approx4\,f_P\cdot16+4\,f_E\cdot8$ (E-cores: about 8 flops/cycle, assumption A8).
- Attainable SpMV rate: about $0.16\,B$. Compare it with a measured rate: run `likwid-perfctr -g MEM_DP` on the solver, if likwid is available.

**Consequence:** on one node, OpenFOAM is limited by memory **bandwidth**. Once the cores you are using saturate $B$, adding cores adds nothing. That is the **on-laptop** scaling limit, and it is a *different* wall from the communication wall at 10k cores ([[05-scaling-wall-10k-cores]]). Keep the two apart in every plot you show.

## Levers that move the roofline point
- **Fewer bytes:** mixed precision (single-precision linear solves), 32-bit labels, fused loops instead of `tmp` temporaries.
- **Better locality:** `renumberMesh`, which reduces bandwidth so $x_{N(f)}$ reads hit cache.
- **Different format:** SELL-C-σ / CSR instead of face-based LDU, for vectorisation.

Related: [[06-optimisation-levers]].
