# Run: o017-layout-projection-v8 (multigrid projection with ours recalibrated for A-005, and calibrated on the multigrid runs themselves)

**Why** (orch, 2026-12-13 00:21 UTC): v7's ours calibration predates A-005 (`momentum` −43 to −48 %, #90). v8 recalibrates it from new
records in both precisions.

**Inputs:**
- `o017-v8-calib-lab-12900k-4`: lab-4 job 168, the A-005 build (solvers tree = main 665ced3), np 4. It has FFT (d1 job 140's recipe)
  and multigrid mixed and FP64, long/short at stock, x4 and x16.
- $F(n)$ from v7 (`o017-layout-projection-v7`, `fn.json`), and $\phi$ rescaled for A-005: 0.275 × 98.26 / 73.17 = 0.369.
- pimpleFoam's calibration, the network (ASSUMED), the model, the spans ('chosen') and the latency exposure are v7's.

**Two ways to calibrate ours:**
- **'direct' (primary):** $c_\text{cell}$ from the multigrid runs themselves at np 4, with cost factor 1. $c_\text{cell}$ then already
  holds the multigrid solve and every layout effect.
  - At the weak problem's 1.64 M cells per rank, the calibration point is x16 at 2x1x2: a 120×76×180 block per rank. That is the projected
    block, measured as is.
- **'F-based' (v4–v7's method):** the FFT $c_\text{cell}$ × $(1 + \phi(F - 1))$.
  - The calibration record shows this under-counts the multigrid layout's compute at np 4 by 10 % (x16, mixed) to 40 % (stock). It
    charges only the solve, while the layout also shortens the $x$ rows and adds $x$ halos.
  - **So v4–v7 were optimistic by that layout effect.** It is shown here for continuity.

**Result** (`proj.md`, pimpleFoam / ours, PROJECTED, network ASSUMED; ranks $10^3$, $3\cdot10^3$, $10^4$, $3\cdot10^4$, $10^5$, $3\cdot10^5$, $10^6$):

| row | weak | strong |
|---|---|---|
| **v8 direct, mixed** | **1.35–1.36, flat** | 1.41 / 1.37 / **0.95** / 0.98 / 0.96 / 1.20 / 1.52 |
| v8 direct, FP64 | 1.08–1.09, flat | 1.10 / 1.08 / 0.85 / 0.89 / 0.92 / 1.17 / 1.51 |
| v8 F-based, mixed | 1.42–1.47 | 1.52 / 1.47 / 1.11 / 1.12 / 1.12 / 1.37 / 1.75 |
| v8 F-based, FP64 | 1.18–1.23 | 1.25 / 1.22 / 0.99 / 1.02 / 1.10 / 1.36 / 1.74 |
| v7 (F-based, pre-A-005), mixed | 1.20–1.23 | 1.25 / 1.22 / 0.94 / 0.98 / 1.03 / 1.30 / 1.70 |
| v7, FP64 | 1.03–1.07 | 1.07 / 1.06 / 0.86 / 0.91 / 1.01 / 1.29 / 1.70 |

- Sensitivity, with the new latency exposure 0.843 instead of 1.596 (F-based, mixed): strong at $10^5$–$10^6$ 1.23 / 1.61 / 2.27; weak
  unchanged within 0.01.
- The 'single' regime ($F$ from the np 1 points) is in `proj.md`; it is for reference only.

**Reading:**
- **Weak scaling is flat at 1.35–1.36 with mixed precision (direct).** A-005 is worth about +0.15 over v7's 1.20–1.23, although that
  v7 figure was itself optimistic by the layout effect.
- **Strong scaling dips just below parity at $10^4$–$10^5$** (0.95–0.98, at 684k–68k cells per rank) and is above 1 from $3\cdot10^5$
  (1.20, 1.52).
  - In that range the calibration points are x4 at 4x1x1 (30-cell rows) and stock at 4x1x1 (15-cell rows). These are short-row
    layouts that a run sized for the hierarchy would avoid at scale, so the dip is probably pessimistic. It is not measured at a better
    block shape.
- **FP64 direct** is flat at 1.08 in weak scaling. Mixed precision (ADR-0009 amendment 2) is what gives the margin.
- **Aniruddh's target** (≥ 1 at large $p$, not decaying) holds for both precisions in weak scaling and at $\ge 3\cdot10^5$ in strong
  scaling.

**Caveats:** PROJECTED; network ASSUMED. Calibrated at np 4 on one desktop; a cluster node's bandwidth per core may differ. The strong
range below $10^5$ cells per rank uses the stock calibration point (102k cells per rank, 15-cell rows).
