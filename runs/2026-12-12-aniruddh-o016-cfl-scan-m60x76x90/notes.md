# Run: o016-cfl-scan-m60x76x90 (O-016: the largest CFL at which `last` matches `all`)

**Question:** `time.pressure_stages=last` (guess `previous`) shifts ε$U^+$ by −0.021 at CFL 1 and by −0.003 at CFL 0.5. That is a
time-splitting error (`o016-cfl05-m60x76x90`). What is the largest `time.cfl` at which `last` is within $2\sigma_\text{comb}$ of `all`
(`o009-ours-60x76x90-v1`, CFL 1, time-converged) on every quantity? And is `last` cheaper than `all` there, per unit of simulated time?

**Setup:**
- Same restart (`o009` s1, md5 in `in.md5`), mesh and averaging plan as `o016-ab-m60x76x90` and `o016-cfl05-m60x76x90`.
  `last`/`previous` at `time.cfl` 0.75 (25231 steps, `stats.start` 1577, every 16) and 0.6 (31538, 1972, every 20): 1478 samples
  each over about the same simulated window (24.9 and 24.5 turnovers).
- Build b243259 (#56), on `aniruddh-lab-12900k` (d1), queue job 250-X: the two runs together, 4 ranks each on logical CPUs 0–3 and 4–7, i.e. two ranks per physical P-core (hyper-thread pairs, `lscpu`). That affects speed only, not these accuracy results.
  Accuracy only. Clocks and temperatures in `clocks/`.

**Result** (ε ± σ from the halves; `eval.md`). Shift = `last` − `all`:

| `time.cfl` | ε$U^+$ shift | $2\sigma_\text{comb}$ | $\mathrm{Re}_\tau$ shift | A/B within $2\sigma$ on all 5 | ADR-0003 | record |
|---|---|---|---|---|---|---|
| 1.0 | −0.0207 | 0.0047 | −8.6 | no | pass | `o016-ab-m60x76x90` |
| 0.75 | −0.0104 | 0.0047 | −4.2 | **no** ($U^+$ only) | pass | this |
| 0.6 | −0.0026 | 0.0045 | −1.0 | **yes** | pass | this |
| 0.5 | −0.0027 (vs `all` at 0.5) | 0.0040 | −1.1 | yes | pass | `o016-cfl05-m60x76x90` |

- The shift goes roughly as $c^{2.5\text{–}3}$ between CFL 1 and 0.6, then flattens into the noise. **Largest accurate CFL: about 0.6.**
- Every run passes ADR-0003.

**Cost per simulated time at matched accuracy (`last` at CFL 0.6 against `all` at CFL 1):**
- **Desktop (measured):** the lab-2 timers (`o016-timers-*-lab-12900k-2`) give last/all per step 0.67–0.78. Per simulated time that is
  (0.67–0.78)/0.6 = **1.12–1.30: `last` is 12–30 % slower.**
- **Target scale (PROJECTED, network ASSUMED; `results/o016/projection.md`, O-016+ row, whose compute assumption the timers
  confirm):** multiply the per-step ratio by 0.6.

  | | strong $10^3$ / $10^4$ / $10^5$ | weak |
  |---|---|---|
  | `all`, CFL 1 | 0.77 / 0.44 / 0.31 | 0.70 / 0.59 / 0.45 |
  | `last`, CFL 0.6 | 0.73 / 0.46 / 0.34 | 0.71 / 0.60 / 0.47 |

  Values are × pimpleFoam (spec network). With twice the node bandwidth: `all` 0.97 / 0.59 / 0.40 and 0.90 / 0.79 / 0.63; `last`
  0.85 / 0.57 / 0.44 and 0.83 / 0.75 / 0.62. **At scale, within ±12 % of `all` either way, and still decaying.**

**Conclusion:**
- At matched accuracy, O-016 gives no gain:
  - it saves 2/3 of the solves per step but needs 1/0.6 = 1.67× the steps;
  - it loses 12–30 % on a desktop and is a wash at $10^3$–$10^5$ ranks.
- Recommendation: **keep `all` as the default.** Keep `last` as a runtime option. It becomes a pure gain whenever something else already
  holds the time step at CFL ≲ 0.6 (a stiffer SGS model, a finer mesh limited by viscous stability).
- O-016's communication cut (12 → 4 all-to-alls per step, measured) is real, but per step. The asymptotic route (A-012 multigrid, O-017)
  does not depend on it.
- Confidence:
  - high that 0.75 fails: 4.4σ on $U^+$;
  - moderate that 0.6 is the boundary: its $U^+$ shift equals CFL 0.5's, so the error below 0.6 is in the noise;
  - the at-scale ±12 % is a projection with an assumed network.
