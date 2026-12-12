# Run: o016-projection-asymptote (large-p trend of the PROJECTED speedup)

**Question:** Aniruddh (2026-12-12): ours must be at least *asymptotically* better than pimpleFoam, i.e. a projected ratio ≥ 1 at
the large-rank end that is not still falling with $p$. Does any option, or a coarser mesh, give that?

**Setup:** `asymptote.py`: the unmodified `bench/model` (main 647a824) and the scorecard-v2 calibration, as in
`o016-projection-a2a-options`. The rank list is extended to 1e3, 3e3, 1e4, 3e4, 1e5, 3e5 and 1e6.
- Strong scaling: 1e9 pimpleFoam cells. Weak scaling: 4 boxes per rank.
- The 40×50×60 rows are HYPOTHETICAL: per-cell costs come from the 60×76×90 calibration, with the measured 40×50×60 dt of 0.271.
- "n/a" means no valid x-pencil grid exists, because $p > N_y \min(N_x, N_z)$; ours cannot run there.
- Spec network (ASSUMED).

**Result:** `asymptote.md`. Selected rows, speedup at 1e3 → 1e5 → 1e6:
- as built, 60×76×90: strong 0.77 → 0.31 → n/a; weak 0.70 → 0.45 → 0.28.
- O-016+ and O-015, 60×76×90: strong 1.34 → 0.60 → n/a; weak 1.32 → 0.85 → 0.53.
- O-016+ and O-015, 40×50×60: strong 6.69 → 1.75 (n/a beyond 2.6e5 ranks); weak 3.03 → 1.75 → 1.00.
- all three, 40×50×60: strong 6.98 → 1.79; weak 3.18 → 1.82 → 1.02.

**Conclusion:** In every scenario the ratio falls monotonically with $p$, so none is asymptotically better.
- pimpleFoam stays compute-bound in weak scaling, so its time per rank is flat.
- Ours grows for two reasons, both from the x-pencil layout ($1 \times p_y \times p_z$ with $p_y \le N_y$, and every pencil spanning
  the full $x$ length):
  - the pencils thin as $p$ grows, so halo bytes per cell rise;
  - all-to-all partners grow like $p / N_y$.
- In strong scaling the layout also caps the rank count at $N_y N_x$.
- The all-to-all cuts and a coarser mesh shift the curve up; they do not change its slope.
- Candidate fix (to be projected; it needs a `bench/model` decomposition option, a protected PR):
  - a $y$-pencil home layout, $p_x \times 1 \times p_z$ with the short wall-normal direction (50–76 cells) kept on the rank;
  - $x$-$z$ subdomains that stay thick, so halo bytes per cell stay constant in weak scaling;
  - transposes within sub-communicators of about $\sqrt{p}$ ranks;
  - a tridiagonal solve that is local, so the $y$-transposes and A-004 are not needed.
- PROJECTED, network ASSUMED; nothing here is measured.

**Next:** propose the $y$-pencil layout to orch, with a bench/model extension so it can be projected before any solver code.
