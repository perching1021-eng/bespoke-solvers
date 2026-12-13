# Run: o017-layout-projection-v7 (multigrid projection with a size-dependent cost factor $F(n)$, FP64 and mixed)

**Why** (orch, 23:16 UTC): v4–v6 took $F$ = multigrid / FFT `poisson_solve` from the stock mesh at np 5 (82k cells per rank, in
cache). The projected weak problem holds 1.64 M cells per rank, and the strong one 6.8 M / 684k / 68k / 6.8k at $10^3$–$10^6$.

**Measured input** (`fn.md` / `fn.json`, from `fn.py`):
- d1 job 326 (`326-X-v7-fn-d1.sh`, `job-326.log`, runs in `v7fn/`); main 228e534, `-Werror`, ctest 12/12.
- `run.dims auto`; the multigrid at the ADR-0009 operating point (2 fixed V(2,1) cycles).
- FFT / multigrid FP64 / multigrid mixed, interleaved × 3. Spreads ≤ 2.6 %.

| mesh, np | cells per rank | $F$ FP64 | $F$ mixed |
|---|---|---|---|
| stock, 1 | 410,400 | 0.99 | 0.86 |
| stock, 5 | 82,080 | 1.05 | 0.92 |
| x4, 1 | 1,641,600 | 0.89 | 0.72 |
| x4, 4 | 410,400 | 1.67 | 1.17 |
| x16, 1 | 6,566,400 | 0.90 | 0.68 |
| x16, 4 | 1,641,600 | 1.74 | 1.06 |

**$F$ is not a function of $n$ alone.**
- At the same 410k cells per rank, $F$ is 0.99 on 1 busy core and 1.67 on 4.
- Out of cache, the multigrid is bandwidth-bound and scales poorly with busy cores; the FFT scales better.
- So $F$ is picked by the regime as well as by $n$:
  - **'shared' (primary, agreed with orch 23:38 UTC):** nearest $\log n$ among the np 4/5 points (cores sharing memory bandwidth, as on a
    busy cluster node);
  - **'single' (shown alongside):** nearest $\log n$ among the np 1 points.

**Projection** (`proj.md` / `proj.json`, from `proj.py`). The model, calibration, network (ASSUMED) and spans are exactly v6's; only $F$
changes per $p$: $F_\text{eff} = F(n) \times$ span ('chosen', runs sized for the hierarchy). $n$ per rank comes from the model's own
first pass. No model change was needed.

| pimpleFoam / ours | $10^3$ | $3\cdot10^3$ | $10^4$ | $3\cdot10^4$ | $10^5$ | $3\cdot10^5$ | $10^6$ |
|---|---|---|---|---|---|---|---|
| v6 weak ($F$ 1.09 everywhere) | 1.19 | 1.21 | 1.21 | 1.22 | 1.22 | 1.22 | 1.22 |
| **v7 weak, FP64** ($F$ 1.74) | 1.03 | 1.06 | 1.06 | 1.06 | 1.06 | 1.07 | 1.07 |
| **v7 weak, mixed** ($F$ 1.06) | 1.20 | 1.22 | 1.22 | 1.22 | 1.23 | 1.23 | 1.23 |
| v6 strong | 1.24 | 1.22 | 0.96 | 0.99 | 1.01 | 1.29 | 1.70 |
| **v7 strong, FP64** ($F$ 1.74 / 1.74 / 1.67 / 1.67 / 1.05 / 1.05 / 1.05) | 1.07 | 1.06 | 0.86 | 0.91 | 1.01 | 1.29 | 1.70 |
| **v7 strong, mixed** ($F$ 1.06 / 1.06 / 1.17 / 1.17 / 0.92 / 0.92 / 0.92) | 1.25 | 1.22 | 0.94 | 0.98 | 1.03 | 1.30 | 1.70 |

'single' regime, for reference:
- FP64: weak 1.25–1.28, strong 1.30 → 1.70;
- mixed: weak 1.30–1.33, strong 1.38 → 1.71.

**Reading:**
- **FP64:** v6 was optimistic. Weak is still flat and still ≥ 1, but at 1.03–1.07 instead of 1.19–1.22. Strong at $10^4$ is 0.86 instead
  of 0.96.
- **Mixed (A-024)** restores v6's numbers: weak 1.20–1.23 flat, strong 0.94–0.98 at $10^4$–$3\cdot10^4$, then 1.03 → 1.70.
- Aniruddh's target (at least 1 at large $p$, not decaying) holds for both precisions in weak scaling, and at $\ge 10^5$ in strong.
- **The strong dip at $10^4$** (684k cells per rank) is where the picked point is x4 np 4 ($F$ 1.67 / 1.17). That is the
  bandwidth-shared, out-of-cache regime.

**Caveats:**
- $F$ comes from one desktop. A cluster node's bandwidth per busy core may be lower than 4 desktop cores on 2 channels, so 'shared' may
  even underestimate $F$ there.
- $c_\text{cell}$ is still v4's calibration (scalar `rhs`). A-005's −48 % `momentum` would lower it and raise every ratio; that is not
  included here.
- PROJECTED, network ASSUMED.
