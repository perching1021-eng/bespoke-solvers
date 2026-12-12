# Scrutiny of the OpenFOAM baseline: why pimpleFoam gives $\mathrm{Re}_\tau \approx 345$ (O-007, 2026-12-11)

**Question.** The stock `pimpleFoam` LES of channel395 gives $\mathrm{Re}_\tau = 344.9$ (salvaged, `docs/reports/salvaged-2026-12-11.md` §1),
12 % below the DNS (392.24). Our solver gives 390.6 on the same mesh. Is the baseline broken (a set-up error we would be unfair to
compare against), or is the low value a real property of pimpleFoam on this mesh? T-004 turns OpenFOAM's errors into the accuracy bar
(ADR-0007), so this has to be settled first.

**Answer.** The low $\mathrm{Re}_\tau$ is a real property of pimpleFoam's numerics on this mesh. It is not a set-up error, not the
statistics method, and not the SGS model at the wall. The baseline stands as the stock case, with one correction: start it from an
initial field in the mesh's own cell order. Details and evidence follow. Every number cites a run record in `.collab/coord/runs/`.

## 1. Set-up checks
| Check | Finding | Evidence |
|---|---|---|
| Case files | identical to the v2606 tutorial `incompressible/pimpleFoam/LES/periodicPlaneChannel` | `cases/channel395/openfoam/spec/` (T-002) |
| Initial field | **scrambled** in the stock `Allrun`: `renumberMesh -overwrite -constant` renumbers the mesh but not `0/U`, so the field is in blockMesh order on a renumbered mesh. It costs a ~600-unit transient ($\mathrm{Re}_\tau$ 676 → 286 → 326 → 350), but the run then settles at the same level as a consistent start | T-002 record `t002-of-stock-full`; `check_initial_order.py` |
| Friction velocity | force-based ($u_\tau^2 = \bar G\,\delta$, from `meanVelocityForce`'s logged gradient), the same definition as ours (validation-protocol §3) | `to_profile.py`, `forcing_retau.py` |
| Wall stress | force $u_\tau$ and viscous wall-gradient $u_\tau$ agree to $1.3\times10^{-4}$ (window 1500–3000); $\nu_t/\nu$ at the first cells is $1.7\times10^{-4}$ (the `0/nut` wall BC is zeroGradient, but WALE gives $\nu_t \approx 0$ there) | §2 |

## 2. Consistent-start run (the corrected baseline)
`run_accuracy.sh 4 o007-consistent`: stock numerics, mesh and $\Delta t = 0.2$, with the initial field renumbered together with the mesh.
The run goes to $t = 4500$, and the two halves of the averaging window are (1500, 3000] and (3000, 4500].

| | $\mathrm{Re}_\tau$ (h1, h2) | $\varepsilon_{U^+}$ | $\varepsilon_{u'^+}$ | $\varepsilon_{v'^+}$ | $\varepsilon_{w'^+}$ | $\varepsilon_{uv^+}$ | Record |
|---|---|---|---|---|---|---|---|
| pimpleFoam, consistent start | **345.06** (344.82, 345.30) | 0.1050±0.0016 | 0.1788±0.0094 | 0.1861±0.0175 | 0.1347±0.0161 | 0.0723±0.0111 | `o007-of-consistent` |
| ours, same mesh, $\Delta t$ 0.2 | 390.64 (391.04, 390.24) | 0.0273±0.0011 | 0.0766±0.0082 | 0.1522±0.0029 | 0.2010±0.0098 | 0.0208±0.0060 | `o006-halves-new-scheme` |

($\pm\sigma_q$ from the two halves, ADR-0007. The pimpleFoam window is 20.7 eddy turnovers.)

- **The level does not depend on the start.**
  - Consistent start: $\mathrm{Re}_\tau$ is 340–353 in every 250-unit window from $t = 0$. Over (1500, 4500] the sd of the 300-unit
    window means is 3.2.
  - Scrambled stock start: 524, 286, 326, 355, 347 in 200-unit windows (`t002-of-stock-full`). After the ~600-unit transient it
    reaches the same level.
- The salvaged 344.9 is reproduced.
- **Wall stress:** the force $u_\tau$ (0.0069012) and the viscous wall-gradient $u_\tau$ (0.0069003) differ by $1.3\times10^{-4}$.
  $\nu_t/\nu$ at the first cells is $2\times10^{-4}$. So the wall shear is viscous, and the 12 % deficit is not an SGS-at-the-wall
  effect (orch's hypothesis, PR #6 review).
- **Provenance:** a script edit made bash re-run this case. The rerun's averaged fields at all three write times are bitwise identical
  to the first run's, so the regenerated log belongs to it (run-record notes).

## 3. Sensitivity: which knob moves $\mathrm{Re}_\tau$?
Short runs from the same consistent start, with windows (500, 1000] and (1000, 1500] (`T_HALF=500`). One setting is changed per run
(`FOAM_SET`, kept in each case's `log.foamSet`).

| Variant (one change) | $\mathrm{Re}_\tau$ over (500, 1500] (halves) | change | Record |
|---|---|---|---|
| reference: stock, $\Delta t$ 0.2 | 347.4 (345.0, 349.7) | | `o007-of-consistent` (same log) |
| $\Delta t$ = 0.1 | 350.8 (351.9, 349.7) | +1.0 % | `o007-of-dt01` |
| `ddtCorr false` | 354.7 (354.6, 354.7) | +2.1 % | `o007-of-noddtcorr` |
| tight coupling: `nCorrectors 3`, `p` relTol 0 / tol 1e-7, `pFinal` 1e-7, `UFinal` 1e-8 | 347.7 (345.2, 350.2) | +0.1 % | `o007-of-tight` |
| no SGS (`simulationType laminar`) | 353.5 (353.0, 354.1) | +1.8 % | `o007-of-nosgs` |

The sd of 250-unit window means is ~3.5, so $\pm 1$ % is about the noise of one variant.
- Halving $\Delta t$ does nothing measurable.
- Switching off `ddtCorr` (the correction that ties the face flux to the old-time velocity) raises $\mathrm{Re}_\tau$ by ~2 %, beyond the
  noise. That is consistent with it adding damping, but it closes only a sixth of the gap.
- Converging the pressure–velocity coupling (3 correctors, exact pressure solves) changes nothing, so splitting and solver-tolerance
  errors are ruled out.
- Removing the SGS model raises $\mathrm{Re}_\tau$ by 1.8 %. That is the same shift as in our code (390.6 → 398.3, +2.0 %,
  `o007-ours-nosgs`), so WALE acts alike in both codes and is not where they differ.
- No single solver setting closes the 12 %. The largest effects (`ddtCorr`, SGS) are ~2 % each.

## 4. Our solver for comparison
| Run | $\mathrm{Re}_\tau$ (h1, h2) | Record |
|---|---|---|
| ours, WALE, $\Delta t = 0.2$ | 390.6 (391.0, 390.2) | `o006-halves-new-scheme` |
| ours, no SGS, $\Delta t = 0.2$ | 398.3 (398.9, 397.7) | `o007-ours-nosgs` |
| ours, WALE, $\Delta t = 0.3$ | 390.7 (390.4, 390.9) | `a006-dt0-3` |

In our code WALE lowers $\mathrm{Re}_\tau$ by ~2 %. Our force and wall-gradient $u_\tau$ agree to $10^{-5}$.

## 5. Literature
A low skin friction from OpenFOAM LES of channel flow at $\mathrm{Re}_\tau \approx 395$ on coarse meshes is reported elsewhere. These
are claimed results; we have not re-run them.
- A KTH study (ETMM12, mech.kth.se/~matteomo/docs/ETMM12paper.pdf) finds that OpenFOAM's dynamic-SGS and no-model LES underpredict skin
  friction and so overpredict the mean velocity. Its explicit algebraic SGS model fixes this.
- Anecdotal (a forum post, not a study): a CFD Online thread (forum 223335) reports pimpleFoam + WALE at a nominal 395 coming out at
  $\mathrm{Re}_\tau \approx 350$. It agrees with our measurement but is not evidence on its own.

## 6. Conclusion
- pimpleFoam's $\mathrm{Re}_\tau \approx 345$ on this mesh is real and reproducible. The same mesh, $\Delta t$, SGS model and forcing
  give 390.6 in our solver (DNS 392.2).
- What differs is the discretisation:
  - pimpleFoam: collocated finite volume, `Gauss linear` with face-flux interpolation plus `ddtCorr`, implicit `backward` time stepping
    with PISO, WALE on `cubeRootVol`;
  - ours: staggered, energy-conserving second order, explicit RK3 with exact projection.
- The literature reports the same symptom for coarse-mesh OpenFOAM LES of this flow (§5).
- The tutorial is not mis-set: every case fact is verified (T-002) and the statistics are computed the same way for both codes.

## 7. Consequences
1. **Baseline (DECISION).** The OpenFOAM baseline for T-004 and the scorecard is the stock case started from a consistent initial
   field (`run_accuracy.sh`, `run_baseline.sh`), not the scrambled stock `Allrun`. Its numerics stay stock; a "tuned OpenFOAM" variant
   (larger $\Delta t$, `ddtCorr` off, corrector counts) is a separate task: A-009, §8. It keeps the stock $\Delta t$.
2. **Provisional accuracy bar** (T-004 makes it official): $\bar\varepsilon_q = \varepsilon_q(\text{OF}) + 0.01$ = 0.115 ($U^+$),
   0.189 ($u'$), 0.196 ($v'$), 0.145 ($w'$), 0.082 ($uv$); $\mathrm{Re}_\tau$ error 13.6 %.
3. **Gate risk for us, and its fix.**
   - On the stock mesh our $w'^+$ fails: $0.201 + 2(0.0098) = 0.221 > 0.145$. pimpleFoam's $w'^+$ looks good partly because its 12 %
     low $u_\tau$ inflates all its plus values. In dimensional units the two codes' $w'$ are close.
   - Refining $z$ twofold fixes it. With 40 x 50 x 60 at $\Delta t$ 0.2 (`a008-z2-dt02`) we get: $\varepsilon_{U^+}$ 0.065,
     $u'$ 0.063, $v'$ 0.060, $w'$ 0.068, $uv$ 0.021, $\mathrm{Re}_\tau$ 405.4 (+3.4 %). Every quantity passes with $2\sigma$ at 2x the
     cells.
   - 80 x 50 x 60 at a converged $\Delta t$ of 0.17 (`a008-x2z2-dt017`) gives: $\varepsilon_{U^+}$ 0.021, $u'$ 0.018, $v'$ 0.078,
     $w'$ 0.072, $uv$ 0.021, $\mathrm{Re}_\tau$ 388.0 (−1.1 %). It also passes, but costs ~3x more per eddy turnover than 40 x 50 x 60.
   - ADR-0005 counts grid size fairly, so **the scorecard should run our solver on the cheapest mesh that passes: 40 x 50 x 60** (proposal
     for T-004).
4. **Time step (corrected 2026-12-12).** A fixed $\Delta t$ does not transfer across meshes:
   - 0.3 is accurate on the stock mesh (A-006) and on 40 x 50 x 60: max CFL 0.93–1.51, within $2\sigma$ of $\Delta t = 0.15$
     (`t017-z2-dt015`). An earlier version of this item said 0.3 fails on 40 x 50 x 60. In that comparison, $\Delta t = 0.2$ was the outlier.
   - on 80 x 50 x 60 it is not accurate (max CFL 2.1, `a008-x2z2-dt03` vs `a008-x2z2-dt017`).

   So the scorecard runs use the CFL-controlled step (A-007, `time.cfl = 1.0`).
5. **pimpleFoam's time step stays stock (A-009, §8).**

## 8. Largest accurate pimpleFoam time step (A-009, 2026-12-12)
**Question.** A fair cost comparison (ADR-0005) gives OpenFOAM the same step-size treatment our solver got in A-006. What is the
largest pimpleFoam $\Delta t$ whose statistics stay within $2\sigma$ of the stock $\Delta t = 0.2$?

**Test.** The A-006 rule: for every quantity $q$, $|\varepsilon_q(\Delta t) - \varepsilon_q(0.2)| \le 2\sqrt{\sigma_q(\Delta t)^2 + \sigma_q(0.2)^2}$,
where $\sigma$ is the two-halves estimate (`results/a006/judge.py` logic). The runs use the stock case and numerics, with only `deltaT`
changed. The start is the consistent one (`run_accuracy.sh`), there are 4 ranks, and averaging runs over (600, 1800] in two halves.

| $\Delta t$ | run record | max Co | $\varepsilon_{U^+}$ | $\varepsilon_{u'^+}$ | $\varepsilon_{v'^+}$ | $\varepsilon_{w'^+}$ | $\varepsilon_{uv^+}$ | $\mathrm{Re}_\tau$ (force) | vs 0.2 |
|---|---|---|---|---|---|---|---|---|---|
| 0.1 | `o007-of-dt01` | — | 0.087±0.002 | 0.171±0.039 | 0.170±0.026 | 0.146±0.012 | 0.071±0.068 | 350.8 ± 1.5 | outside ($U^+$) |
| **0.2 (stock)** | `o007-of-consistent` | — | 0.105±0.002 | 0.179±0.009 | 0.186±0.018 | 0.135±0.016 | 0.072±0.011 | 345.4 ± 0.9 | reference |
| 0.3 | `a009-of-dt03` | 1.26 | 0.113±0.004 | 0.188±0.023 | 0.208±0.023 | 0.161±0.025 | 0.076±0.022 | 342.5 ± 1.6 | outside ($U^+$) |
| 0.4 | `a009-of-dt04` | 1.29 | 0.133±0.002 | 0.273±0.033 | 0.224±0.025 | 0.155±0.030 | 0.088±0.042 | 337.0 ± 2.4 | outside ($U^+$, $u'^+$) |

How the $\mathrm{Re}_\tau$ column is computed:
- It is the mean of the logged driving force in 300-unit windows (`forcing_retau.py`), taken over the averaging window. That window is
  (600, 4500] for 0.2, (500, 1500] for 0.1 and (600, 1800] for 0.3 and 0.4.
- The ± is sd/$\sqrt{n}$ of the window means. For 0.3, four windows give an implausibly small sd, so the per-window sd of the long
  0.2 run (3.1) is used instead.

**Findings.**
- $\mathrm{Re}_\tau$ falls monotonically with $\Delta t$: 350.8, 345.4, 342.5, 337.0, about −1 % per 0.1. Over the same range,
  $\varepsilon_{U^+}$ rises from 0.087 to 0.133.
- The trend is monotonic, so it is a real time-step effect, unlike our solver's non-monotonic A-006 series, which is sampling noise.
- $\Delta t = 0.3$ is only marginally outside on $U^+$ (0.0082 vs the 0.0077 allowed), but it lies on the trend. $\Delta t = 0.4$ is
  clearly outside.
- Even the stock 0.2 is not converged in time: 0.1 is more accurate. pimpleFoam's implicit `backward` + PISO step carries a
  splitting error that grows with $\Delta t$. Our explicit RK3 with exact projection does not have that error.

**DECISION (A-009).**
- The largest admissible pimpleFoam step is the **stock $\Delta t = 0.2$**.
- The scorecard's OpenFOAM cost side runs the stock settings, with no step-size handicap. A larger step would also lose accuracy,
  so it is not a fairer comparison.
- The accuracy bar stays the stock run's (ADR-0003). It is consistent with the cost side.

**Not tried:**
- `nOuterCorrectors 2` (PIMPLE) at $\Delta t = 0.4$. It roughly doubles the cost per step, which cancels the halved step count, so it
  cannot be cheaper per eddy turnover than the stock run.
- No separate timing of `ddtCorr` off or tight coupling. They change accuracy (§3: +2.1 % and +0.1 % $\mathrm{Re}_\tau$), not the
  work per step, or in the case of tight coupling they add work. Neither allows a larger step, so neither makes OpenFOAM cheaper.

These runs shared the machine with other jobs, so their `ExecutionTime` is not a cost measurement.
