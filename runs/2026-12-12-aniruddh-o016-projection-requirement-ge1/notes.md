# Run: o016-projection-requirement-ge1 (what it takes to project >= 1x at every target scale)

**Question:** Aniruddh (2026-12-12): the solver must at least *project* to be faster than pimpleFoam at the target scale; a projected
speedup below 1 anywhere in $10^3$–$10^5$ ranks, strong or weak, is unacceptable. Which changes reach that, according to the model?

**Setup:** `scenarios.py` on top of `project_options.py` (record `o016-projection-a2a-options`), the same unmodified `bench/model` (main
647a824) and scorecard-v2 calibration. Hypothetical levers, each labelled:
- `box`/`dt`: ours on a coarser box mesh, as if a numerics change let it pass every gate. Per-cell compute and per-cell all-to-all bytes are
  kept from the 60×76×90 calibration. dt is the measured CFL dt of 40×50×60 (0.271) and 60×76×90 (0.174), interpolated as $n_x^{-1.09}$.
- `xlat`: ours' latency exposure 1.0 instead of the measured 1.60.
- `halo`: ours' halo field-planes scaled.

**Result:** PROJECTED, spec network (ASSUMED). Minimum speedup over the six points; `scenarios.md` and `breakeven.md` have every point.
- **On 60×76×90 nothing reaches 1:**
  - all three all-to-all cuts give at least 0.61×;
  - with exposure 1.0, 0.66×;
  - with the halo bytes also halved, 0.98×.
- **On 40×50×60** (if it passed the gates), O-016+ and O-015 give at least 1.75×, and all three at least 1.79×.
- **Break-even box mesh** with O-016+ and O-015: about 48×60×72, i.e. 207k cells per box, 3.5× pimpleFoam's 60k. Its minimum is 1.10×.
  At 50×63×75 (236k) it is 0.98× (1.01× with A-004 too); at 60×76×90, 0.60×.

**Conclusion:**
- The all-to-all cuts are necessary but not sufficient. The decisive lever is cells per box at converged accuracy: a mesh with at most
  about half of 60×76×90's cells must pass accuracy, the hold-out and refinement gate B.3b.
- 40×50×60 already passes accuracy and the hold-out. It fails only B.3b on $u'^+$ (outer-layer $u'$ under-predicted, and worse under
  refinement).
- So a numerics change that fixes the $u'^+$ convergence is on the critical path. Candidates: the anisotropic LES length scale (shortlist
  #3), higher-order convection in $x, z$, or the wall-normal resolution policy.
- All of this is PROJECTED with an ASSUMED network and hypothetical meshes; nothing here is measured.

**Next:** propose to orch a numerics track in parallel with O-016: make a mesh of at most ~200k cells per box pass B.3b.
