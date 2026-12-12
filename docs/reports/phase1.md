# Phase 1 report: a bespoke LES solver for turbulent channel flow at $\mathrm{Re}_\tau = 395$ (T-020, DRAFT 2026-12-12)

> **Draft for review by both humans** (T-020's definition of done). Items marked **[pending]** close before Wed 16 December:
> - the evidence on the scorecard mesh. 60×76×90 passes the refinement check against a 1.5× finer mesh (§4), and it is the
>   scorecard mesh since 12 December (orch decision). Its 590 hold-out (running), timing series and communication records are
>   still to come;
> - the build cross-check. Since 12 December the scorecard machine is a lab desktop (i9-12900K), and one machine suffices in
>   Phase 1, with the result labelled NOT REPLICATED (ADR-0007 C.6 amendment, Aniruddh's decision). The desktop also re-times our
>   T-018 configuration at x16, which the laptop measured on 11 December, to catch a build or machine artefact;
> - the final scorecard.
>
> All ADR and gate PRs are approved and merged (#16, #26, #28, #30, #35).
>
> Every number links to a run record (`collab.py run show <name>`) or a report. **No speedup is stated**: the scorecard
> (`bench/score.py`) says NOT CLAIMABLE, and ADR-0007 allows a speedup only from a CLAIMABLE scorecard.

## 1. Summary
1. **Accuracy.** We built a channel-specific LES solver (C++17, MPI, ~1900 lines). On its scorecard mesh (40×50×60 per box) it meets
   the accuracy bar for all five DNS profile quantities and $\mathrm{Re}_\tau$, with a statistical margin, over a 24-turnover window
   (`t017-z2-w24`). It also meets the bar on a held-out $\mathrm{Re}_\tau = 590$ case with nothing retuned.
   - **But it fails the refinement-consistency gate on $u'^+$.** On a mesh 1.5× finer in every direction, the streamwise
     fluctuation error *grows* beyond $2\sigma$, while every other quantity improves.
   - The error sits mostly in the outer layer, where $u'$ is under-predicted, and refinement makes that worse. So the 40×50×60
     pass on $u'^+$ is not robust under refinement, which is exactly what that gate exists to catch (§4).
   - **The next mesh, 60×76×90, passes the same gate** against 90×114×135 (`o014-ours-90x114x135`): every quantity improves or
     holds, and the $u'^+$ error stops growing. So 40×50×60 is not mesh-converged and 60×76×90 is, to the gate's tolerance. It is
     the scorecard mesh (decided 12 December), at roughly 5× our cost per turnover. **[pending]** its 590 hold-out and timing series.
2. **The baseline.** The OpenFOAM baseline was scrutinised before being used:
   - pimpleFoam's 12 % low $\mathrm{Re}_\tau$ is a real property of its numerics on this mesh, not a set-up error;
   - its largest accurate time step is the stock 0.2.
3. **Laptop performance.** Both codes are measured at three problem sizes on 1–4 cores. Per-code costs are in §4. The speedup is
   **not yet claimable** for three reasons:
   - the second laptop has not run the benchmark yet. This item is now dropped: since 12 December one machine suffices in Phase 1,
     with the label NOT REPLICATED and a build cross-check (ADR-0007 C.6 amendment);
   - one of our 9 timing points has a spread of 5.1 %, just over the 5 % noise gate. A 10-repeat re-measurement on an idle machine
     gives 2.0 % (`t008-noise-ours-x4`), so the point needs a quiet re-run, not a code change;
   - the refinement gate fails on $u'^+$ (item 1).
4. **Communication.** It is measured, not guessed:
   - pimpleFoam does ~410 global reductions and ~2000–2400 messages per step;
   - ours does 4 reductions, 12 all-to-alls and 50 messages.
5. **Scale (PROJECTED, ASSUMED network).**
   - pimpleFoam stays compute-bound at $10^3$–$10^5$ cores.
   - Ours, as built, becomes network-bandwidth-bound: it needs 280–580 MB/s per core, and a typical InfiniBand node gives ~260.
   - This sets the Phase-2 agenda: cut bytes per cell (grid autotuning, FP32 transposes, node-aware placement, fewer pressure solves).
6. **The ask.** Phase 2 needs cluster access (O-002). The measurements we need are listed in §6.

## 2. The problem and the baseline
**The case.** LES of turbulent channel flow at $\mathrm{Re}_\tau = 395$, the openfoam.com v2606 tutorial `periodicPlaneChannel`
(pimpleFoam, WALE, 40×50×30 cells, $\Delta t = 0.2$).
- Correctness is judged against the Moser–Kim–Mansour DNS (ADR-0003).
- Cost is core-seconds per eddy turnover $\delta/u_\tau$ of simulated flow (ADR-0005), so a coarser mesh or a longer step counts
  only if accuracy holds.

**The baseline, scrutinised** (reports [baseline-accuracy.md](baseline-accuracy.md),
[openfoam-baseline-scrutiny.md](openfoam-baseline-scrutiny.md)):
- **$\mathrm{Re}_\tau$ is low but real.** pimpleFoam gives $\mathrm{Re}_\tau = 345.1$ against the DNS's 392.2. Set-up, statistics and
  the wall treatment were all ruled out.
  - The stock `Allrun` scrambles the initial field (`renumberMesh`), which costs a ~600-unit transient. We start from a consistent
    field instead (`o007-of-consistent`).
- **Its time step is already the largest accurate one.** $\Delta t$ 0.1, 0.2, 0.3 and 0.4 change its error monotonically, so the stock
  0.2 is its fair-best (A-009, `a009-of-dt03`, `a009-of-dt04`).
- **Its error table defines the accuracy bar.** For each quantity: $\varepsilon_q + 2\sigma_q \le \varepsilon_q^\mathrm{OF} + 0.01$,
  with $\sigma$ from the two halves of the averaging window (ADR-0007).

## 3. What we built (ADR-0006; design `docs/design/channel395-v0.md`)
- **Discretisation:** a staggered second-order finite-volume grid, graded in $y$, and an energy-conserving convection form.
- **Time integration:** RK3 with a pressure projection at every stage. The step is CFL-adaptive at a maximum CFL of 1.0 (A-006,
  A-007).
- **Pressure solve:** FFT in $x$ and $z$, tridiagonal in $y$, on x-pencils ($1 \times p_y \times p_z$), with 4 all-to-all transposes
  per solve.
- **SGS model:** WALE, as in the baseline. The flow rate is held constant, as in `meanVelocityForce`.
- **Tests:** a ctest suite of unit and MPI tests, bitwise restart (A-001), and a golden short-run regression test (O-003, PR #24).

## 4. Results on the laptops (measured)
**Accuracy** ([v0-accuracy.md](v0-accuracy.md), T-017). Error against the DNS is $\varepsilon \pm \sigma$; the bar is
$\varepsilon + 2\sigma \le$ bar.

| run | $U^+$ | $u'^+$ | $v'^+$ | $w'^+$ | $-\overline{u'v'}^+$ | $\mathrm{Re}_\tau$ | verdict |
|---|---|---|---|---|---|---|---|
| bar | 0.115 | 0.189 | 0.196 | 0.145 | 0.082 | ±13.6 % | |
| pimpleFoam 40×50×30 (`o007-of-consistent`) | 0.105±0.002 | 0.179±0.009 | 0.186±0.017 | 0.135±0.016 | 0.072±0.011 | 345.1 | defines the bar |
| ours 40×50×30 (`t017-stock-cfl10`) | 0.025±0.003 | 0.082±0.006 | 0.152±0.006 | 0.202±0.007 | 0.026±0.005 | 389.9 | fails $w'$ only |
| **ours 40×50×60**, 24 turnovers (`t017-z2-w24`) | 0.058±0.001 | 0.065±0.004 | 0.068±0.006 | 0.071±0.005 | 0.020±0.008 | 402.7 | **pass** |
| **ours, 590 hold-out** (`o001-ours-590`) | 0.071±0.0005 | 0.096±0.006 | 0.042±0.002 | 0.068±0.007 | 0.030±0.004 | 631.1 / 587.2 | **pass** |

- **The averaging window.** The spec minimum is 15 eddy turnovers (ADR-0003, PR #35). Because 15 was set after we had seen our 16.1, the
  scorecard run was extended to 24.1 turnovers (window fixed before the run). The errors agree with the 16-turnover run
  (`t017-z2-cfl10`) to within its $\sigma$, and the $\sigma$ values shrank.
- **$\mathrm{Re}_\tau$ in context.**
  - The tutorial's flow rate is 3.0 % below the 395 DNS's, so a perfect simulation of *this* case would reach about 382, an estimate
    interpolated between the DNS points.
  - Against that, ours is about +5 % (40×50×60) and pimpleFoam about −10 % ([v0-accuracy.md](v0-accuracy.md)).
  - At the 590 hold-out, run at the DNS's own flow rate, ours is **+7.5 %** (631.1 vs 587.2), against +1.7 % at 395. It passes the
    13.6 % bar, but the error grew about 4×.
  - At fixed wall-unit resolution the friction overshoot grows with $\mathrm{Re}_\tau$. That is a resolution-policy or SGS signal,
    and a Phase-2 item.
- **Refinement consistency** (ADR-0007 gate B.3b, PR #26 merged): a mesh 1.5× finer in every direction (60×76×90) must not be
  significantly worse on any quantity.
  - Against the 16-turnover base it passed (`o009-ours-60x76x90`).
  - **Like-for-like it fails on $u'^+$** (`o009-ours-60x76x90-v1`: same build, same 24-turnover window, plan fixed before the run).

    | q | 40×50×60 | 60×76×90 | change | $2\sigma_\text{comb}$ |
    |---|---|---|---|---|
    | $U^+$ | 0.058 | 0.050 | −0.008 | 0.004 |
    | $u'^+$ | 0.065 | 0.091 | **+0.026** | 0.021 |
    | $v'^+$ | 0.068 | 0.043 | −0.026 | 0.013 |
    | $w'^+$ | 0.071 | 0.058 | −0.013 | 0.019 |
    | $-\overline{u'v'}^+$ | 0.020 | 0.015 | −0.005 | 0.020 |

  - **Where the error lives:** 70–80 % of the $u'^+$ error norm comes from the outer layer, $y^+ > 100$. There both meshes under-predict
    $u'$ (by 0.10 and 0.13 on average), and refinement lowers $u'$ at every height above $y^+ \approx 5$ instead of moving it towards the
    DNS. The near-wall peak (2.77 at $y^+$ 10.5, then 2.63 at 12.9; DNS 2.74 at 14.2) carries little weight in the norm.
  - So this is a non-monotone convergence of the outer-layer $u'$, not mainly a peak effect. Candidate causes, none tested:
    - the WALE length scale on anisotropic cells (`anisotropic-les-length-scale` on the shortlist);
    - the outer-layer resolution in $y$;
    - the second-order convection scheme.
  - The refined run itself passes the bar on every quantity.
  - Under the 16-turnover base the difference had been hidden by noise.
  - **One level finer, it converges** (`o014-ours-90x114x135`, plan fixed before the run): 60×76×90 against 90×114×135 passes on every
    quantity, and the refined run passes the bar.

    | q | 60×76×90 | 90×114×135 | change | $2\sigma_\text{comb}$ |
    |---|---|---|---|---|
    | $U^+$ | 0.050 | 0.021 | −0.029 | 0.005 |
    | $u'^+$ | 0.091 | 0.085 | −0.005 | 0.022 |
    | $v'^+$ | 0.043 | 0.030 | −0.013 | 0.010 |
    | $w'^+$ | 0.058 | 0.044 | −0.014 | 0.019 |
    | $-\overline{u'v'}^+$ | 0.015 | 0.011 | −0.004 | 0.016 |

    - The outer-layer under-prediction of $u'$ stays at about −0.12 to −0.13 instead of growing, and the near-wall peak moves to the
      DNS location (2.60 at $y^+$ 14.3; DNS 2.74 at 14.2). $\mathrm{Re}_\tau$ is 388.5 (DNS 392.24).
    - Reading of the three meshes: at 40×50×60 a near-wall over-prediction ($+0.15$ for $y^+ < 5$) partly offsets the outer-layer
      under-prediction, which makes its $u'^+$ error look smaller than it is. 40×50×60 is therefore not converged, and 60×76×90 is,
      to the gate's tolerance.
    - The remaining $u'^+$ error (about 9 %, mostly outer layer) is within the bar. It is a model or numerics property, not a
      resolution one: the candidate causes above are Phase-2 items.
    - Provenance: the spin-up ran on the laptop and the statistics on the lab desktop. The solver source is identical (no commits under
      `solvers/` between the two builds), and the record says so.
- **Hold-out with the same build** (`o001-ours-590-v1`): bitwise identical to `o001-ours-590`.

**Speed** ([v0-performance.md](v0-performance.md), T-018). Both codes run at three sizes (the stock box replicated 1×, 4×, 16×), on
1–4 pinned P-cores, 5 repeats each, each on the mesh its accuracy evidence uses. Cost is core-seconds per eddy turnover:

| size | ours np 1 / 2 / 4 | pimpleFoam np 1 / 2 / 4 |
|---|---|---|
| stock | 14.8 / 16.2 / 19.5 | 61.1 / 79.1 / 119.2 |
| ×4 | 61.7 / 74.2 / 99.6 | 277.2 / 399.2 / 636.8 |
| ×16 | 255.5 / 312.7 / 451.5 | 1221.9 / 1866.1 / 3157.9 |

**Records:** `perf-{ours,of}-{stock,x4,x16}-aniruddh-laptop`. **[pending]** the scorecard machine's (lab desktop) records on the
60×76×90 mesh, and the build cross-check: the desktop re-times the x16 point of this table. In Phase 1 one machine suffices, labelled
NOT REPLICATED (ADR-0007 C.6 amendment, 12 December). The laptop (i5-12450H) and the desktop (i9-12900K) are the same Intel
generation (Alder Lake), so neither says anything about a cluster: that is what the projection (§5) is for.

**Laptop scaling is not a cluster result.** Both codes are memory-bandwidth-bound on a laptop, so efficiency at 4 ranks reflects the
laptop's memory bandwidth, not communication.
- One core already draws 74 % of the 4-core STREAM-triad bandwidth: 23.4 of 31.5 GB/s, record `t008-triad`.
- So purely bandwidth-bound work can reach at most about 0.34 efficiency from 1 to 4 ranks.
- Run-to-run noise on an idle laptop, 10 repeats at x4 on 1 rank:
  - our median is stable to 0.6 % (stdev) and pimpleFoam's to 1.8 %;
  - a single slow repeat can still push the spread over the 5 % gate;
  - records `t008-noise-ours-x4` and `t008-noise-of-x4`.

**The lab desktop is limited by its cooling.** Ubuntu's `thermald` moves the package power limit every few seconds (56–80 W seen) to hold about 95 °C under load (`bench/machines/aniruddh-lab-12900k.md`). So per-core clocks fall as more cores are busy and as the package heats, which depresses strong-scaling efficiency there for both codes. The ratio of the two codes at equal np is fair only as far as both heat the package alike. Every desktop timing record ran with the whole machine idle and carries `clocks.txt`, the clock and temperature log of its window.

**Communication per step and rank** (4 ranks; `o004-mpi-profile`; start-up cancelled):

| | global reductions | point-to-point messages | all-to-alls | latency exposure (20 µs injected) |
|---|---|---|---|---|
| pimpleFoam | 387 / 406 / 414 (grows with size) | 1822–2379 | 0 | 1.00 (none hidden) |
| ours | 4 | 50 | 12 | 1.04 (none hidden) |

## 5. Projection to $10^3$–$10^5$ cores (PROJECTED, network ASSUMED)
[scaling-model.md](scaling-model.md), T-019, `t019-projection`.

**How it works.** The model takes each code's measured compute per cell and its measured communication. Communication comes from the
real subdomain geometry: our halo traffic reproduces the measured bytes exactly, OpenFOAM's within 1.6 %. Both codes solve the same
physical problem. The network is assumed: 2 µs per message, 12.5 GB/s and 48 cores per node.

![Projected step-time split](figures/scaling-model-split.png)

| | weak efficiency at $10^5$ (range over the network) | strong efficiency at $10^5$ | bound |
|---|---|---|---|
| pimpleFoam | 0.99 (0.94–0.99) | 0.74 (0.20–0.87) | compute; reductions at strong scale |
| ours, as built | 0.57 (0.49–0.66) | 0.21 (0.14–0.30) | network bandwidth |

- **What bounds ours.** It computes a cell-step in 0.46 µs (pimpleFoam: 5.1 µs) but moves 130–270 bytes per cell per step. About
  90 B of that is pressure transposes; the rest is halos of pencils that get thin at scale (the wall-normal 50 cells cap $p_y$).
- **What it means.** Our advantage measured on the laptop will shrink at scale unless the bytes are cut. That is §7's agenda.
- **Efficiency is not time-to-solution.** A code 11× cheaper per cell, on the same network, *must* show a lower parallel efficiency:
  the same communication is a larger share of a shorter step. The question for the cluster is whether ours is still faster at scale,
  not which code scales better.
  - The projection answers it with time per eddy turnover for each code (score.py §4, PROJECTED).
  - **[pending]** the ratio is quoted here only if the final scorecard is CLAIMABLE (ADR-0007; CLAUDE.md rule 5), and labelled
    PROJECTED.
- **Caveats.** Overlap, GAMG coarse levels and network contention are not modelled. The bias table is in the report, §6.

### 5.1 Scaling ideas implemented this week
Both target the bound above (bytes and messages at scale), not laptop time (CLAUDE.md rule 10). The default for each is decided by
its projection plus a correctness check; laptop or desktop timing is only a sanity check.

- **Process grid chosen by the communication model** (A-003, PR #40).
  - *Built:* `run.dims=auto`, the new default. At start-up the solver ranks every valid $1 \times p_y \times p_z$ grid by the
    per-rank communication model of §5 and takes the cheapest. Network constants are runtime config. Grids the pressure solver
    cannot run are refused with a message, and a `transpose` timer was added.
  - *Why:* `MPI_Dims_create` picks the most square grid and ignores the mesh. With 76 cells across the channel (60×76×90 per box),
    from $10^4$ ranks on its grid has $p_y > N_y$, so the solver **could not run at all**.
  - *PROJECTED effect* (`tools/procgrid_projection.py`, the model's mirror, which matches the solver's log exactly; strong problem of
    §5, 7740×76×11610 cells): where MPI's grid is valid ($10^3$ and 4096 ranks), `auto`'s grid needs about 3× less communication
    time per step. It prefers few ranks across $y$; with $p_y = 1$ the second transpose stays on the rank.
  - *Measured:* **[pending]** the desktop sanity sweep (every grid at 4 and 8 ranks) and the transpose share of a step.
- **FP32 payloads in the pressure transposes** (O-015): **[pending]**. It starts after the scorecard evidence, as agreed. It halves
  the transpose bytes, which are about 90 B of our 130–270 B per cell per step.

## 6. What we need from the cluster (the ask; O-002)
Phase 2 needs an allocation on a multi-node CPU cluster: a few node-hours to calibrate, then runs on 1–64 nodes.
1. One full node: the compute cost per cell for both codes with every core busy, plus STREAM.
2. The network:
   - OSU latency, bandwidth, `Allreduce` and `Alltoall(v)` against core count and message size;
   - node injection bandwidth;
   - ranks per node and topology.
3. Validation runs of both codes with `--mpicount` on 1–16 nodes, weak and strong. These check the projection point by point and
   replace every ASSUMED number.

## 7. What we learned and what comes next
**Evaluation integrity** (ADR-0007), the gates that keep a speedup honest:
- a statistical margin on accuracy;
- a held-out Reynolds number;
- a check that nothing was retuned;
- refinement consistency;
- noise and repeat rules;
- two-machine replication (in Phase 1: one machine, labelled NOT REPLICATED, plus a build cross-check; ADR-0007 C.6 amendment);
- cost per unit simulated time.

A null test (pimpleFoam scored against itself, `o005-null-test`) shows that the harness is sound. It also shows that the accuracy
margin is stricter than parity: a code exactly as accurate as the baseline fails it.
- Decided (O-005, option a): the strict gate is kept. Passing needs errors smaller by about $2\sigma - 0.01$ per quantity, and ADR-0003
  now says so.
- The humans can overrule this.

**Technique catalogue.** `kb/` holds an OpenFOAM survey (its per-step algorithm, source map and MPI profile) and 20 technique cards. They are ranked for this problem at the target scale in
[`kb/shortlist.md`](../../kb/shortlist.md) (re-ranked with the T-019 fractions). The top of the list for Phase 2:
1. **CFL-limited time step** (done, measured): 1.5× fewer steps per eddy turnover at the same accuracy (A-006).
2. **Process-grid autotuning:** required at scale (MPI's default grid is invalid beyond $p_y = N_y$); 0–46 % by the model.
3. **Anisotropic LES length scale:** might let the stock mesh pass $w'$ and halve our cells.
4. **FP32 pressure transposes:** half the all-to-all bytes.
5. **Node-aware placement:** keep the $y$ communicator inside a node.
6. **Pressure once per RK step:** 8 of 12 all-to-alls per step.

**Proposal for Phase 2:**
1. Get cluster access and calibrate the model (§6).
2. Implement the top communication levers on the cluster, each through the scorecard.
3. Then decide between CPU-only and a GPU-resident pencil solver, on measured cluster numbers.

## Appendix: evidence index
- Reports: [baseline-accuracy.md](baseline-accuracy.md), [openfoam-baseline-scrutiny.md](openfoam-baseline-scrutiny.md),
  [v0-accuracy.md](v0-accuracy.md), [v0-performance.md](v0-performance.md), [scaling-model.md](scaling-model.md).
- ADRs: 0003 (accuracy bar), 0004 (baseline), 0005 (cost metric), 0006 (v0 numerics), 0007 (evaluation integrity), 0008 (headless
  Phase 1).
- Scorecard v1: `python3 bench/score.py --manifest results/eval/scorecard-v1/manifest.json`. It gives accuracy PASS, holdout PASS,
  refinement FAIL ($u'^+$), perf FAIL (one point's spread) and replication 1 of 2 machines: **NOT CLAIMABLE**. **[pending]** the
  final verdict and its attachment.
