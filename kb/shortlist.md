# Technique shortlist: what to try next, ranked

Maintained by the `/scout` skill (`.claude/skills/scout/SKILL.md`). One row per technique card in `techniques/`. Re-rank whenever a
new measurement changes a cost fraction. The top rows that aren't queued yet should become experiment tasks.

## Status at the freeze (2026-12-14): one table for every lever tried or ranked
Aniruddh froze optimisation on 2026-12-14 (~04:30 UTC, relayed by orch): no new levers, probes or speed scorecards. Frozen tasks resume
only on his word. This table is the current state. The sections after it are kept as history, newest last. Their rankings were made
for the layout of their day: the FFT-era rows (transposes, all-to-alls) no longer act on the shipped multigrid configuration (ADR-0009).
Records are on each card and task.

**In the headline (`scorecard-v8-ofhyg`, D1 60×50×48) or on by default**
| Lever (card) | Task / PR | Effect, measured |
|---|---|---|
| CFL-adaptive $\Delta t$ at CFL 1.0 ([cfl-limited-time-step](techniques/cfl-limited-time-step.md)) | A-006, A-007 | CFL-limited Δt (0.2287 on the headline mesh, against pimpleFoam's 0.2); CFL 1.2 / 1.4 killed (A-044) |
| Halo-only multigrid pressure, $p_x \times 1 \times p_z$ ([halo-only-multigrid-pressure](techniques/halo-only-multigrid-pressure.md)) | ADR-0009, A-012, A-024 | no all-to-all; pimpleFoam's asymptotic class; 2 V(2,1) cycles, mixed precision (A-024), set on every card |
| Process-grid chooser ([process-grid-autotune](techniques/process-grid-autotune.md)) | A-003, A-028 | `run.dims auto` by modelled cost |
| Multigrid kernel fusion (a) and (b) ([multigrid-kernel-fusion](techniques/multigrid-kernel-fusion.md)), projection passes | A-030, A-031, A-032 | x16 np 4 step −5.5 %, −3.6 %, and the bitwise part of the projection passes |
| Node-aware placement ([node-aware-halo-placement](techniques/node-aware-halo-placement.md)) | A-038 | the identity on one node; the gain needs a multi-node machine (O-002) |
| Interpolation into the fine ghosts ([communication-avoiding-mg-smoothing](techniques/communication-avoiding-mg-smoothing.md), stage 1) | A-039 | default on since v10 |
| Division-free momentum stencils ([division-free-stencils](techniques/division-free-stencils.md)) | A-049, #151, #175 | `momentum.reciprocal`, default on since 2026-12-14 (the headline's setting) |
| FP32 first-cycle correction; FP64 levels where FP32 loses the shift | A-053 (#165), A-054 (#168) | bitwise on the scorecard meshes; default on |
| The scorecard mesh D1 (cell ratio 2.40) | O-019, O-020, #152 | removed C1's $u'^+$ refinement cancellation |

**Measured, opt-in, in scorecard v9 (card pending)**
| Lever (card) | Task / PR | Effect, measured |
|---|---|---|
| Division-free projection and RK update | A-050, #155 | `projection.reciprocal` |
| FP32 RK tendencies ([fp32-state-fp64-accumulation](techniques/fp32-state-fp64-accumulation.md), slice 2) | A-046, #158 | x16 np 4 step −9.0 %; accuracy n = 3 survives |
| Fused RK stage ([fused-rk-stage-kernel](techniques/fused-rk-stage-kernel.md)) | A-051, #160 | re-opened once A-049 made `momentum` DRAM-bound |

**Measured, opt-in, not used on a card:** A-041 2-deep multigrid ghosts (#142), A-042 fused reductions 7 → 3 (#140), A-043 agglomeration
groups of 16 (#145, bitwise), A-052 V(1,1)×2 (#162, a config option, not the operating point).

**Rejected or killed (pre-registered rules):**
- A-040 warm start: residual ratio 0.547, against the 0.12 needed.
- A-044 CFL 1.2 / 1.4.
- A-045 skip stage 2's projection.
- A-047 wall-modelled LES, killed a priori.
- A-048 AMD SGS, rejected as tested.
- Pressure once per RK step (O-016), at CFL 1.
- [overlap-mg-halo-smoothing](techniques/overlap-mg-halo-smoothing.md), at $\ge 3\cdot10^5$ ranks.
- [temporal-blocking-across-rk-stages](techniques/temporal-blocking-across-rk-stages.md).
- Dead ends: IMEX in $y$, larger-stability RK, the half residual.
- On the OpenFOAM side, A-058: neither the `-march=native` nor the SPDP build is adopted.

**Frozen (blocked: "frozen by Aniruddh 14 Dec; resume only on his word"):** A-057 bitwise speed-ups (draft #173), A-004 distributed PCR,
A-010 lagged CFL reduction, O-010 FP32 solver variant, O-015 FP32 transpose payloads (FFT path). **Parked:** asynchrony-tolerant halos
(Aniruddh), the GPU solver (later phase).

**Still open, for when the freeze lifts** (ranked by the history sections' scores; none is queued):
1. Mean-advection shift: the only Δt lever left after A-044.
2. FMG single pass instead of 2 V-cycles.
3. Reduced-precision multigrid halos: bytes, at $10^3$–$10^5$.
4. Hybrid MPI + OpenMP: no threading yet (T-020 §9).
5. Anisotropic LES length scale, and fourth order in $x$, $z$: both cell-ratio levers.

## Scoring
For each row:
- $G$: predicted fraction of time-to-solution saved **at the target scale** (multi-node CPU cluster, $p = 10^3$–$10^4$; CLAUDE.md rule 10),
  by Amdahl on the cost fractions there. Get those fractions from `bench/model/project.py` (compute from our measurements, communication
  from the model), not from the laptop's own fractions. For example, if the transposes are 30 % of a step at the target and the technique
  halves them, then $G = 0.15$. Gains that exist only on the laptop (hybrid P/E cores, its caches, AVX2-only) score 0.
- $C$: confidence. 0.25 = claimed elsewhere on a different problem; 0.5 = claimed on a similar problem (FFT or finite-difference
  channel or box turbulence); 1 = measured in our code.
- $E$: effort in agent-days (1, 2, 5, 10).
- $R$: accuracy risk. 1 = none (bitwise or round-off); 0.7 = changes numerics but should pass the ADR-0003 gate; 0.4 = might fail it.

$$\text{score} = \frac{G \cdot C \cdot R}{E}$$

Break ties by the option that is cheapest to reverse. Items that only pay off on hardware we don't have, or at a scale we can't run
yet, go in the second table with the phase in which they can be tried.

## History (newest last)

**At the target scale (T-019, 2026-12-12; PROJECTED).** Our solver is bound by network bandwidth from $10^3$ ranks, so the
communication levers rank high:
- process-grid autotuning, which is required at scale;
- FP32 transposes;
- node-aware placement of the $y$ communicator;
- pressure once per RK step.

Their gains come from the geometry-aware model (`docs/reports/scaling-model.md`), not from the laptop.

**Most promising recent and novel ideas (O-012, 2026-12-11).** (1) [reduced-precision-transpose](techniques/reduced-precision-transpose.md):
send the pressure-solve transposes in FP32 while computing in FP64; a channel-flow study found it indistinguishable from FP64, it halves
all-to-all bytes in the bandwidth-bound (weak-scaling) regime, and it is a one-day, reversible switch. (2)
[anisotropic-les-length-scale](techniques/anisotropic-les-length-scale.md): replace WALE's $(\Delta x \Delta y \Delta z)^{1/3}$ by a
gradient-weighted length tested on channel $Re_\tau = 395$; if it lets the stock $n_z = 30$ pass the $w'$ gate it halves the cells, for a
few lines of code. (3) [node-aware-alltoall](techniques/node-aware-alltoall.md): keep one pencil communicator inside a node and aggregate
inter-node all-to-all messages; at the target the step is mostly all-to-all latency (strong scaling) or bytes (weak scaling), and recent
algorithms claim up to 3x on such exchanges. All three gains are model estimates (`bench/eval/spec.json` network is ASSUMED) or claimed elsewhere.

## O-017 layout candidates (2026-12-12): asymptotic class first, scored after the projection
O-017 (Aniruddh via orch) asks for a layout whose projection is **asymptotically** at least pimpleFoam's. The cost being attacked: the
as-built projection falls from 0.77 to 0.31 (strong) and from 0.70 to 0.28 (weak) between $10^3$ and $10^5$/$10^6$ ranks on 60x76x90.
Ours is bandwidth-bound from about $3 \cdot 10^3$ (record `o016-projection-asymptote`, PROJECTED, network ASSUMED).

Rows below are classified by how the ratio ours/pimpleFoam behaves as $p \to \infty$ in the ADR-0007 C.7 weak family (periodic extents
grow, $N_y$ fixed). pimpleFoam is modelled flat (compute-bound, halo + $\log p$ reductions). $G$ and the score come once the O-017
`bench/model` rows exist.

| Card | Novelty | Asymptotic class (weak) | Why | Status |
|---|---|---|---|---|
| as built ($x$-pencils) | — | decays like $1/p$ (latency), $p^{1/4}$ halo growth | $z$-comm $\ge p/N_y$ partners, pencils span the growing $x$ | baseline |
| [y-pencil-home-layout](techniques/y-pencil-home-layout.md) | established | decays (later than x-pencils): the same $N_y \min(N_x, N_z)$ cap, $z$-thinning once $p_x = N_y$, all-to-all $p^{1/3}$ under bisection | node-local $x$-comm halves inter-node bytes: better at $10^3$–$10^5$ only (record `o017-layout-projection-v2`) | O-017 candidate 1 (corrected after the #52 review) |
| [distributed-tridiagonal-pcr](techniques/distributed-tridiagonal-pcr.md) | recent | as the $y$-pencil row, with smaller communicators ($p_y \le$ about 19–38) | drops the $y$-transposes only; the periodic-direction transposes remain in our weak family | O-017 candidate 2 (A-004) |
| [halo-only-multigrid-pressure](techniques/halo-only-multigrid-pressure.md) | established | **flat** ($O(\log p)$ latency, no all-to-all) | the same class as pimpleFoam; measured: one V(2,1) cycle per solve shifts the statistics toward the DNS (`a012-spread-m60x76x90`), two do not (`a012-spread-t2-m60x76x90`), so the operating point is 2 fixed cycles, $F$ 1.32 of our direct solve (`a012-mg-round3-m60x76x90-lab-12900k-2`), 1.09 after A-021 (np 5; 0.99 at np 1; `a021-mg-transfers-lab-12900k-2`); PROJECTED ratio to pimpleFoam 1.19–1.22 flat (weak, 60x76x90, runs sized for the hierarchy), strong 0.96–1.01 at $10^4$–$10^5$ (`o017-layout-projection-v6`) | **adopted** for scale (ADR-0009, amended in #75); built: A-012, A-013, A-015; scorecard v3 running (A-014; its timing is re-run on span-aware grids, A-019 #78, after `a019-v3oldgrids-lab-12900k`); levers for $F$: cycle shape (A-017) and smoother layout (A-018) rejected, FP32 cycles (A-016) an option (#77, $F$ −5.6 %), vectorisable transfers (A-021, #82) adopted; span-aware grid (A-019, #78) and its warning (A-022); next: the ghost exchange |
| line-free distributed FFT (binary exchange, never holds full lines) | established (Gupta & Kumar 1993 lineage; not carded yet) | latency $O(\log p)$, bytes $O(n \log p)$ per rank; still a global exchange, so bisection-limited | the only FFT variant without the $N_y$-tied cap; bytes $\times \log_2 p$ against the transposes | O-017 row (orch #52); not projected yet |
| [node-aware-alltoall](techniques/node-aware-alltoall.md) | recent | does not change the class; cuts inter-node bytes and messages by constant factors | applies on top of any FFT layout | O-017 candidate 4 |
| [bisection-limited-alltoall](techniques/bisection-limited-alltoall.md) | established | anti-pattern in projections | makes every FFT row decay faster beyond a full-bisection island | O-017 network scenario |

**Reading (corrected after orch's #52 review).** Any transpose-based FFT solve must hold full $x$- and $z$-lines with a split of the 76-cell $y$,
so every FFT-transpose layout inherits an $N_y$-tied rank cap and thinning on this problem. Only line-free methods can be flat. Only a
halo-only pressure solve is in pimpleFoam's asymptotic class. Every all-to-all layout eventually decays relative to a
flat bar, so for those rows "asymptotically $\ge 1$" has to be read at the largest $p$ projected ($10^6$), together with the remaining
slope. The study note (`docs/reports/layout-study.md`) will propose a quantitative reading for orch. One more caveat: on 60x76x90, even the flat row
projects to roughly 0.6–0.95 (our compute-bound advantage there is only about 1.3 with O-016). So the mesh (A-011 and any B.3b
decision) matters as much as the layout.

## Now (gain at the target scale; testable on the laptop or the cluster now)
Re-ranked 2026-12-12 with the T-019 cost fractions at the target (below); the O-012 rows are merged into the ranking.

| Rank | Card | Novelty | Bound | Scale | $G$ | $C$ | $E$ | $R$ | Score | Status |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | [cfl-limited-time-step](techniques/cfl-limited-time-step.md) | established | steps per eddy turnover (every bound at once) | every scale | 0.33 | 1 | 1 | 1 | 0.33 | **measured** (A-006): $\Delta t$ 0.2 → 0.3 at unchanged accuracy; adaptive $\Delta t$ in review (A-007) |
| 2 | [process-grid-autotune](techniques/process-grid-autotune.md) | established | halos + transposes (grid shape) | cluster: **required** ($p_y \le N_y$; MPI's default grid is invalid at scale) | 0.40 | 0.5 | 1 | 1 | 0.20 | **done (A-003, #40)**: `run.dims=auto` default. PROJECTED: MPI's grid invalid from $10^4$ ranks, ~3× the modelled comm at $10^3$–4096. One node (`a003-sweep-lab-12900k`): within ~8 % of the best, noise ~5 %; transposes 11–28 % of a step |
| 3 | [anisotropic-les-length-scale](techniques/anisotropic-les-length-scale.md) | recent | cells needed for the accuracy bar ($w'$ gate) | every scale | 0.30 | 0.25 | 1 | 0.7 | 0.053 | idea (O-012; needs A-008 context) |
| 4 | [reduced-precision-transpose](techniques/reduced-precision-transpose.md) | recent | all-to-all bytes (29 % of the step at the target) | cluster, bandwidth-bound | 0.14 | 0.5 | 1 | 0.7 | 0.049 | idea (O-012) |
| 5 | [node-aware-alltoall](techniques/node-aware-alltoall.md) | recent | inter-node bytes: the $y$ communicator and $y$ halos inside a node ($p_y \le$ ranks per node) | cluster, multi-node | 0.35 | 0.25 | 2 | 1 | 0.044 | idea; T-019 model: 22–47 % if on-node traffic is nearly free (rank order $y$-fastest) |
| 6 | [pressure-once-per-rk-step](techniques/pressure-once-per-rk-step.md) | established | 8 of 12 all-to-alls, 8 of 22 halo field-planes, 2 of 3 Poisson solves | every scale, larger at the target | 0.30 | 0.25 | 2 | 1 | 0.038 | O-016: built; 12 → 4 a2a and step −22 to −33 % measured; (b)/(c) rejected; (a) at CFL 1 shifts $U^+$ by a time-splitting error, matches `all` only at CFL ≲ 0.6, where it is **no gain at matched accuracy** (desktop 1.12–1.30× slower, ±12 % projected at scale): not adopted (`o016-cfl-scan-m60x76x90`); orch's gate set at CFL 1 running |
| 7 | [fp32-state-fp64-accumulation](techniques/fp32-state-fp64-accumulation.md) | recent | bytes: halos, transposes and kernels | cluster (bandwidth-bound); laptop kernels | 0.40 | 0.5 | 5 | 0.7 | 0.028 | slice 2 (FP32 RK tendencies) measured: x16 np 4 step −9.0 %, accuracy n = 3 survives; adopted opt-in, #158 (`a046-fp32-rk-tendencies`). Full FP32 state not tried |
| 8 | [fourth-order-staggered-xz](techniques/fourth-order-staggered-xz.md) | established | cells needed for the accuracy bar ($w'$ gate risk) | every scale | 0.40 | 0.25 | 5 | 1 | 0.020 | idea (after A-008) |
| 9 | [distributed-tridiagonal-pcr](techniques/distributed-tridiagonal-pcr.md) | recent | the 6 $z \leftrightarrow y$ transposes per step | cluster, $10^3$+ ranks | 0.14 | 0.5 | 5 | 1 | 0.014 | idea (A-004) |
| 10 | [rk-stability-per-stage](techniques/rk-stability-per-stage.md) | established | steps per eddy turnover (if stability-limited) | every scale | 0.10 | 0.25 | 2 | 1 | 0.0125 | idea (after A-006) |
| 11 | [fused-rk-stage-kernel](techniques/fused-rk-stage-kernel.md) | established | bytes (`momentum`), a smaller share at the target (compute 32–39 %) | laptop and cluster, x16 size | 0.05 | 0.25 | 2 | 1 | 0.006 | rejected by A-005 while compute-bound; **re-opened and adopted opt-in by A-051** once A-049 made `momentum` DRAM-bound: x16 np 4 step −9.0 % (FP64, bitwise), −5.3 % on FP32 tendencies (`a051-fused-rk-stage`, PR #160) |
| 12 | [overlap-transpose-fft](techniques/overlap-transpose-fft.md) | established | exposed transpose time, up to the Poisson compute | cluster | 0.10 | 0.25 | 5 | 1 | 0.005 | idea |
| 13 | [mean-advection-shift](techniques/mean-advection-shift.md) | novel for us | steps per unit time (CFL without mean advection) | every scale | 0.20 | 0.25 | 5 | 0.4 | 0.004 | idea (O-012) |
| 14 | [fourier-pseudospectral-xz](techniques/fourier-pseudospectral-xz.md) | established | cells needed vs ~3x all-to-all volume | every scale (net likely negative: all-to-all bytes are already 29 % at $10^4$) | 0.10 | 0.25 | 10 | 1 | 0.0025 | idea |
| 15 | [alltoallw-subarray-transpose](techniques/alltoallw-subarray-transpose.md) | established | bytes (pack/unpack copies), compute share only | laptop and cluster | 0.01 | 0.25 | 2 | 1 | 0.0013 | idea |

**T-019 basis (2026-12-12).**
- **Source:** the fractions come from `docs/reports/scaling-model.md` §4 and §8 (run record `t019-projection`, PROJECTED with the
  ASSUMED spec network). The model is calibrated on our measured counts (O-004).
- **Our step at $10^4$ ranks:**
  - weak: compute 39 %, halo bytes 29 %, all-to-all bytes 29 %, latency 3 %;
  - strong: 32 / 35 / 28 / 6 %.
- **$C = 0.5$** marks gains that the model projects from our own measured counts; it does not mean measured.
- **Not carded:**
  - a halo audit: 22 field-planes per step; each plane removed is worth 1.3–1.6 % at the target;
  - 3D blocks for the explicit part, which is 7 % at $10^4$ by the model's what-if.
- **Reading the ranking:** the communication levers (rows 2, 4–7, 9) dominate at the target, while the laptop sees almost none of
  them. So the laptop's own fractions should not be used to rank them (CLAUDE.md rule 10).

Basis for $G$ (2026-12-11): `poisson` = 32 % and `momentum` = 56 % of a step at 2 ranks on the laptop (run record
`runs/2026-12-11-aniruddh-o006-halves-new-scheme`; machine not quiet, indicative). The **transpose share of `poisson` is not measured** (no `transpose` timer yet),
so every $G$ in the transposes family is an estimate; A-003 adds the timer first. Re-rank when it exists.
Stencil family (slice 2): fusion's $G$ assumed `Channel::rhs` is bandwidth-bound at x16. A-005 measured it: scalar and compute-bound (43 ns per cell per stage at both stock and x4), so the lever was vectorisation, not fusion.
Time stepping (slice 3): $G$ for the time-step rows is scale-independent, because every phase scales with the number of steps. Pressure-once's $G$ uses the laptop `poisson` share (32 %, i.e. 0.21) raised for the larger transpose share at the target; re-rank under O-013.
Formulation (slice 4): accuracy per grid point is a speedup lever, because ADR-0005 counts grid size and O-007 found a gate risk on $w'^+$. $G$ for fourth order assumes A-008 shows that a 2x refinement in $z$ is otherwise needed.
O-012 (recent and novel; merged into the ranking on 2026-12-12): its earlier hand estimate of the target fractions from the `bench/model` formulas by hand, with the ASSUMED `spec.json` network and $c_\text{cell} \approx 0.27\,\mu$s/cell/step from the run record above. Stock mesh strong-scaled to $p = 1024$: the step is almost all all-to-all latency ($\approx 0.77$ ms vs $\approx 16\,\mu$s compute). Weak scaling at 32k cells per rank: all-to-all $\approx 0.55$–$0.6$ of a step, mostly bandwidth. Not carded (O-012): implicit wall-normal diffusion (viscous number $\nu\Delta t/\Delta y_1^2 \approx 0.07$ at $\Delta t = 0.3$, so the step is not viscous-limited); wall-modelled LES (the gate is the near-wall DNS profile, and at $Re_\tau = 395$ the near-wall cells are cheap); task-based FFT runtimes (DaggerFFT 2026: an implementation route for [overlap-transpose-fft](techniques/overlap-transpose-fft.md), not a new technique).
Rejected: [temporal-blocking-across-rk-stages](techniques/temporal-blocking-across-rk-stages.md) (the per-stage pressure solve is a global dependency).
P/E-core placement is already a rule (`docs/performance-methodology.md` §3; Intel's guidance agrees: P-cores only with static splits).

## Multigrid route (2026-12-13): kernel levers at the target
Since ADR-0009 and scorecards v4/v5 the pressure solve is the halo-only multigrid. The FFT-era rows above (transposes, all-to-alls)
no longer act on the shipped configuration.

Projection v8c (`o017-layout-projection-v8c`, PROJECTED, network ASSUMED) is compute-dominated from $10^3$ to $3 \cdot 10^4$ ranks,
strong and weak. Its weak point is the x16 block (1.64 M cells per rank), measured as is. There the solve is 44 % of the step
(`a029-v5perf-lab-12900k`), and its fine-level kernels are DRAM-bandwidth-bound (`a025-mg-kernels-x16-lab-12900k-4`). So $G$ below is
Amdahl on the measured x16 np 4 shares, valid for the weak family and the strong range at $10^3$–$3 \cdot 10^4$. In cache
($\ge 10^5$ ranks strong) it is about 0.

| Card | Novelty | Bound | $G$ | $C$ | $E$ | $R$ | Score | Status |
|---|---|---|---|---|---|---|---|---|
| [multigrid-kernel-fusion](techniques/multigrid-kernel-fusion.md) (a): one pass per red-black sweep | established | bytes (fine-level smoother) | 0.06 | 0.5 | 1 | 1 | 0.030 | **adopted (A-030)**: x16 np 4 step −5.5 % (predicted −5 to −8 %), solve −12.3 %; in cache no change, with the 4 MiB threshold (`a031-residual-restrict-lab-12900k-4`, T1/T0) |
| [multigrid-kernel-fusion](techniques/multigrid-kernel-fusion.md) (b): residual into restriction | established | bytes (fine-level residual write + read) | 0.04 | 0.5 | 1 | 1 | 0.020 | **adopted (A-031)**: x16 np 4 step −3.6 % (predicted −2 to −4 %), solve −8.8 %; stock np 4 −0.8 % (`a031-residual-restrict-lab-12900k-4`) |
| projection passes (divergence, correction, $p \mathrel{+}= \phi$, flow-rate shift and bulk; not carded) | our idea | bytes: 74 of 511 ms per step at x16 np 4, about 14 full-array FP64 passes per projection | 0.03 | 0.5 | 2 | 0.7 | 0.005 | **adopted, bitwise part (A-032)**: divergence into the multigrid rhs, `p += phi` and the bulk sum in the correction loop; x16 np 4 step −3.7 % (predicted −1.5 to −3.5 %), stock np 4 −3.3 %, IDENTICAL on 7 paths (`a032-projection-fused-lab-12900k-4`). Left: the flow-rate shift pass (about 9 ms/step at x16 np 4), not bitwise; the bulk all-reduce overlap idea stays open |

## Network at scale on the v7 mesh (A-037, 2026-12-13): ranked by counts removed at $3\cdot10^5$–$10^6$ ranks
**Basis.**
- Projection v9 (`o017-layout-projection-v9`) puts ours in the latency range at $\ge 3\cdot10^5$ ranks.
- Per rank per step, ours sends 2 152–2 728 messages, 98 % of them multigrid halos, on a critical path of 1 438–1 726 synchronisation rounds:
  - neighbour rounds, 1 076–1 364;
  - agglomeration trees;
  - 7 global all-reduces × 19–20 rounds.
- Run record `a037-comm-counts-v9` (`results/scout-comm/counts.py`, model checked against mpicount: `audit.json`); network shares from `a037-comm-counts-v9b` (MPI default placement, 48 ranks per node ASSUMED).
- Per orch (2026-12-13 12:28 / 12:32 UTC), this section ranks by **counts removed, not by time under the ASSUMED α/β**:
  - $M$ = network messages removed per step;
  - $S$ = critical-path rounds removed;
  - $B$ = network bytes removed (shown; it matters in the $10^3$–$10^5$ bandwidth range).

  $$\text{score} = \frac{(M+S)/2 \cdot R}{E}$$

  with $R$ and $E$ as in the main table.
- **Synchronous techniques only.** Asynchronous variants (asynchronous / additive multigrid, Wolfson-Pou & Chow IPDPS 2019;
  [asynchrony-tolerant-halos](techniques/asynchrony-tolerant-halos.md)) are parked (Aniruddh 2026-12-13).

| Rank | Card | Novelty | $M$ | $S$ | $B$ | $E$ | $R$ | Score | Status |
|---|---|---|---|---|---|---|---|---|---|
| 1 | [node-aware-halo-placement](techniques/node-aware-halo-placement.md): $6\times8$ x-z blocks per node (48 ranks per node ASSUMED, O-002) | established | 0.71 | 0 (intra-node) | 0.71 | 1 | 1 | 0.36 | queued (A-038); the time gain needs a multi-node machine (O-002) |
| 2 | [communication-avoiding-mg-smoothing](techniques/communication-avoiding-mg-smoothing.md): 2-deep ghosts (rhs ring included), interpolation into ghosts | recent; ghost interpolation our idea | 0.43–0.49 | 0.37–0.40 | 0.10–0.15 | 2 | 1 | 0.20–0.22 | queued (A-039) |
| 3 | [axis-concurrent-halo-exchange](techniques/axis-concurrent-halo-exchange.md) | established | 0 | 0.32–0.35 | 0 | 1 | 1 | 0.17 | idea: an **alternative** to rank 2 (CA's 2-deep ghosts read corners); try only if A-039 is rejected |
| 4 | [warm-start-pressure-correction](techniques/warm-start-pressure-correction.md): 1 warm V-cycle, same stage one step back | established idea | 0.49 | 0.44–0.45 | 0.36–0.37 | 1 | 0 | 0 | **rejected** (A-040 step 1, `a040-step1-probe-rejected`): on a developed v7 field the guess leaves a median relative residual of 0.547 (best-scaled 0.523; no solve below 0.12) against one cold cycle's 0.12, so one warm cycle cannot replace two cold ones |
| 5 | [hybrid-mpi-openmp](techniques/hybrid-mpi-openmp.md), 12 threads per rank | established | ≈0.71 per node | ≈0.05 | ≈0.71 | 5 | 1 | 0.08 | idea: no OpenMP in our kernels; most of $M$ is had by rank 1 |
| 6 | [global-reductions-per-step](techniques/global-reductions-per-step.md): fused reductions 7 → 3 | our idea (the $\pm$ CFL trick) | 0 | 0.04–0.06 | 0 | 1 | 1 | 0.025 | idea; supersedes A-010 (lagged CFL) on the multigrid route |
| 7 | [mg-agglomeration-schedule](techniques/mg-agglomeration-schedule.md): groups of 16 | established | 0 | 0 (calls −40 to −47 %) | 0 | 2 | 1 | 0 | **measured, opt-in (A-043, `poisson.mg_agg_group`, default 2)**: bitwise; at 16 ranks rank 0's Gather/Scatter calls 12 → 6 per step and its Isends −18 % (x16) / −26 % (stock), not predicted (levels merged onto one rank exchange locally); multigrid span +1.4 % (x16) / +20 % (stock) (`a043-agg-group-lab-12900k-2`); not projected |
| 8 | [reduced-precision-mg-halos](techniques/reduced-precision-mg-halos.md): 16-bit payloads | recent | 0 | 0 | 0.33 | 2 | 0.7 | 0 | idea: bytes only; a $10^3$–$10^5$ lever |
| 9 | [overlap-mg-halo-smoothing](techniques/overlap-mg-halo-smoothing.md) | established | 0 | 0 | 0 | 2 | 1 | 0 | rejected for $\ge 3\cdot10^5$: hides, removes nothing, no interior there |
| – | [pressure-once-per-rk-step](techniques/pressure-once-per-rk-step.md) (existing `pressure_stages=last`) | established | 0.65 | 0.65 | 0.48 | – | – | – | rejected at the v7 CFL (O-016); the largest count cut if a splitting-error fix appears |

**Stacks.**
- **Exact:** ranks 1 + 2 + 6 + 7, with no numerics change. Messages −49 %, network messages −85 to −86 %, critical-path rounds −42 to −44 %, network bytes −74 %, global all-reduces 7 → 3.
- **Plus rank 4 (warm, 1 cycle):** −74 %, −92 to −93 %, −68 to −69 %, −83 %, if it had worked. Rank 4 was **rejected** at step 1 (A-040: a median residual ratio of 0.547 against the 0.12 needed), so the exact stack is the stack.
- Network shares are against MPI's default placement, with 48 ranks per node ASSUMED (`a037-comm-counts-v9b`). v9 counted every message as off-node and quoted −93 % / −87 % (exact) and −96 % / −91 to −92 % (plus warm).

**Not carded.**
- Momentum-halo aggregation across fields: 40 of 2 152–2 728 messages per step (1.5–1.9 %).
- Persistent MPI requests: per-message overhead, not counts (noted on rank 4's card).
- Redundant coarse solve on every rank: at $10^6$ ranks the coarse problem at the end of the local levels is about $5\cdot10^7$ unknowns, far too big to replicate.

## Desktop levers (overnight 13–14 Dec; O-013): cells, cost per cell-step, Δt
Aniruddh via orch (14:55 UTC): the measured headline decomposes as $15.39 = 17.4$ (pimpleFoam ÷ ours, cost per cell-step, 1003 vs 57.8 ns)
$\times\, 1/1.60$ (cell ratio) $\times\, 1.42$ (Δt ratio). The v7 step at np 4 (`a036-v7perf-lab-12900k-4`, 4.60 ms on 96k cells) splits as `poisson`
55 % (the multigrid solve 47 %), `momentum` 35 %, `sgs` 4 %, `halo` 4 %, `reduction` 1 %. Δt is set by convective **accuracy** at CFL 1.0
(stable to 1.73; diffusion has a 4.8–10× margin, [cfl-limited-time-step](techniques/cfl-limited-time-step.md)).

Score = (headline factor − 1) × probability / effort (agent-days). Probabilities are the author's priors, written before any probe.
Accuracy risk is judged against B.1, B.3b and the 590 hold-out; probes compare against our own 5-realisation CFL-1.0 ensemble
(`c1-r4-r5-realisations`) where they test numerics, and never tune constants toward the DNS.

| # | Lever (card) | Factor moved | Predicted headline factor | P | E | Score | Accuracy risk | Cheapest discriminating probe | Status |
|---|---|---|---|---|---|---|---|---|---|
| 1 | CFL 1.2 / 1.4 on C1 ([cfl-limited-time-step](techniques/cfl-limited-time-step.md)) | Δt | ×1.2 / ×1.4 | 0.5 / 0.2 | 0.25 | **0.7** | Re_τ drift (A-007: −2 at 1.2, stock) | C1 base, 3 realisations per CFL against the CFL-1.0 ensemble (≈ 3 min a run, config only) | **killed** (A-044, `a044-p1-cfl-probe`): CFL 1.2 shifts ε_U⁺ −0.0037 (tol 0.0033) and Re_τ −1.51 (tol 1.50); CFL 1.4 shifts U⁺, v'⁺, uv⁺, Re_τ; monotone in CFL, so a time-step error. Δt stays at CFL 1.0 |
| 2 | Skip stage 2's projection ([skip-stage-projection](techniques/skip-stage-projection.md)) | cost per cell-step | ×1.22 (step −18 %) | 0.4 | 1 | **0.09** | splitting error ≈ 0.2 of O-016's (ε_U⁺ ≈ −0.004) | opt-in stage mask; C1, 3 realisations against the ensemble | **rejected** (A-045): step −18.2 % as predicted, but $\mathrm{Re}_\tau$ −5.2 (tol 1.5), ε_U⁺ −0.012: splitting error 0.6 of O-016's (`a045-skip-stage-projection`) |
| 3 | FP32 state, FP64 accumulation ([fp32-state-fp64-accumulation](techniques/fp32-state-fp64-accumulation.md)) | cost per cell-step | ×1.25–1.4 (`momentum` is compute-bound per A-005, so the gain is SIMD width; `poisson` already mixed) | 0.5 | 6 | 0.025 | rounding-level per step; divergence $10^{-6}$ relative | no code: roofline of `momentum` (flops and bytes per cell vs achieved) on lab-4 | step 1: DRAM-bound at x16 np 4 with A-049's key (`a046-momentum-roofline`); slice 2, FP32 RK tendencies: x16 np 4 step −9.0 %, C1 +1.1 %, accuracy n = 3 survives; adopted opt-in, #158 (`a046-fp32-rk-tendencies`) |
| 4 | Wall-modelled LES ([wall-modelled-les](techniques/wall-modelled-les.md)) | cells and Δt | ×3–6 | ≤ 0.1 | 10 | 0.02–0.05 | log-layer mismatch; B.3b non-monotone; 590 | **a-priori**: recompute the gate ε with the $y^+ < 30$ band replaced (DNS / log law, zero fluctuations) on existing profiles | **killed a priori** (A-047, `a047-wm-apriori`): a log law with zero fluctuations below $y^+ = 30$ puts $u'^+$ at 0.44, $w'^+$ 0.31 and $uv^+$ 0.30, far over the bars; the band carries 52–58 % of $u'^+$/$uv^+$ ε². Research only |
| 5 | Mean-advection shift ([mean-advection-shift](techniques/mean-advection-shift.md)) | Δt (and dispersion) | ×1.3–1.5 if accuracy follows the CFL sum | 0.25 | 5 | 0.02 | changes numerics; Galilean non-invariance of FD | after row 1: if CFL 1.4 is accurate, the shift is worth building; a-priori CFL-sum ratio from a C1 restart field | idea |
| 6 | SGS for coarse grids: AMD ([coarse-les-sgs-models](techniques/coarse-les-sgs-models.md)) | cell ratio | ×1.2 ($n_z$ 40) / ×1.6 ($n_z$ 30) | 0.15 / 0.05 | 2 | 0.02 | H3: dissipation level is not the lever | C2 pair with AMD, literature constant, one realisation | **rejected as tested (A-048)**: refined C2 diverges at CFL 1.0 with AMD (WALE stable; CFL 0.5 stable), `a048-nan-discriminator` |
| 9 | Division-free momentum stencils ([division-free-stencils](techniques/division-free-stencils.md)) | cost per cell-step | ×1.22–1.35 (step −18 to −26 %: `rhs` does 48 vector divisions per cell per stage, ≈ 96 cycles of the measured ≈ 108) | 0.6 | 0.5 | **1.0** | rounding-level (≤ 1 ulp per operation) | opt-in `momentum.reciprocal`: ABBA timing on C1 np 4, then 3 realisations against the ensemble | **adopted opt-in (A-049, #151)**: `momentum` −64.7 %, step −22.3 % (in range; `a049-division-free-momentum`), accuracy n = 3 survives; ON in the v8 candidate card; A-050 (projection, opt-in, PR #155): step −4.4 % more, accuracy survives (`a050-division-free-projection`) |
| 7 | FMG single pass instead of 2 V(2,1) cycles | cost per cell-step | ×1.05–1.08 (with our 2- to 4-fold coarsening, one FMG pass costs ≈ 0.83 of two V-cycles) | 0.3 | 2 | 0.01 | divergence residual vs 2 cycles (0.015) | test_mg residual on a developed rhs (as A-040) | idea |
| 8 | Fourth-order staggered in $x$, $z$ ([fourth-order-staggered-xz](techniques/fourth-order-staggered-xz.md)) | cell ratio (Δt ×0.73) | ×1.0–1.7 | 0.3 | 10 | 0.01 | new scheme; all gates | a-priori dispersion estimate at $n_x$ 40 → 30 | idea |
| — | IMEX / implicit wall-normal diffusion | Δt | ×1.0 | — | — | 0 | — | — | **dead end:** diffusion is not binding (margin 4.8–10×) |
| — | Larger-stability RK schemes | Δt | ×1.0 | — | — | 0 | — | — | **dead end** while accuracy binds at CFL ≈ 1 |
| — | Half residual after red-black line smoothing (Stürmer et al. 2006; the colour updated last has zero residual up to rounding) | cost per cell-step | ≤ ×1.015 | — | — | ~0 | — | — | **not pursued:** `residual` is 7–11 % of the solve (`a020-mg-kernels-lab-12900k-2`) and is already fused with restriction (A-031); skipping half the lines makes the row loop stride 2, so at most −30 % of it: solve −3 %, step ≤ −1.5 %, inside the timing noise. The smoother has no divisions left (Thomas factors precomputed). SCOUT 16:35 UTC |
| — | Removing C1's $u'^+$ refinement cancellation | (robustness of the headline) | — | — | — | — | — | O-020 (x-refined candidate, pre-registered) | **O-020 done:** D1 (60×50×48) removed it (pooled −0.0036), D0 (50×50×48) reduced it (+0.0050), `o020-finer-scorecard-mesh`; v8 candidate card on D1 + row 9 pending Aniruddh's choice |

**Probe results (13 Dec, 15:20–15:40 UTC).** Rows 1 and 4 are killed by their pre-registered rules. Δt stays accuracy-limited at CFL 1.0, which leaves the mean-advection shift (row 5) as the only Δt lever: it targets exactly the advection error that the CFL probe found. Row 2 (A-045, 15:50 UTC) is rejected the same way: its speed matched the prediction (−18.2 %), but the splitting error was 3× the predicted size. Every cheap lever that changes the time discretisation has now failed on the same two-sided rule, so the remaining levers are the mean-advection shift (row 5, which removes the advection error rather than adding a splitting error), cost per cell-step without changing the scheme (FP32, A-046), and the cell ratio (AMD, A-048; O-020).

**Reading (before the probes).** The time step is the cheapest lever by far. It is a configuration change, and its test is a self-convergence test against our own ensemble, not a fit to the DNS. The largest levers (WMLES, higher order) are research with a-priori probes. FP32 is the most certain cost lever but the costliest to build.

## Later phases / other hardware
| Card | Novelty | Bound | Needs | Phase | Note |
|---|---|---|---|---|---|
| [asynchrony-tolerant-halos](techniques/asynchrony-tolerant-halos.md) | recent (novel for us) | halo latency and synchronisation (not the all-to-alls) | $\ge 10^4$ ranks; only after pressure-once | Phase 1, cluster at scale | **parked** (Aniruddh 2026-12-11 and 2026-12-13: no asynchrony for now). $G \approx 0.05$–$0.1$ estimated; the per-stage global pressure solve cancels SAA's benefit, so only the CAA variant fits |
| [gpu-resident-pencil-solver](techniques/gpu-resident-pencil-solver.md) | recent | node throughput, intra-node transpose bandwidth | GPU nodes, refined meshes ($10^6$+ cells per GPU) | later phase (GPU target) | raises the weight of every communication card |

## counterflow2d: chemistry (O-024, 2026-12-28)
A new case, so a new ranking; nothing above applies to it. The cost split and its run record come from O-021. Order = the order to build in,
because each row makes the next one measurable. **Rows 1 to 4 are built and in use.**

**Adopted since** (not ranked beforehand): [reuse of chemistry between steps](techniques/reuse-chemistry-between-steps.md), 14.1 % less for the cold-cell rule; transport stages in 32 bits (A-077), 6.9 % less. Both on the whole run, 200x80, 4 ranks,
our solver against itself (`speedups-timing`).

| # | Card | Bound | Predicted | Basis | Task |
|---|---|---|---|---|---|
| 1 | [sparse-w-method-chemistry](techniques/sparse-w-method-chemistry.md) | flops per cell | LU ×5.1 fewer operations; one LU per step instead of one per extrapolation level | operation counts from the mechanism file (`solvers/counterflow2d/tools/gri_sparsity.py`) | O-024 |
| 2 | [simd-batched-chemistry](techniques/simd-batched-chemistry.md) | flops per cell | ≤ vector width in doubles, less divergence | structure; divergence unknown | O-024 |
| 3 | [balanced-splitting](techniques/balanced-splitting.md) | time step, ODE steps | unquantified | paper; matters most near steady state | O-025 |
| 4 | [chemistry-load-balancing](techniques/chemistry-load-balancing.md) | load balance | max/mean of our own kernel's cost | needs the cost per cell from O-024 | O-027 |
| 5 | [fewer-pressure-iterations](techniques/fewer-pressure-iterations.md) | all-to-alls and all-reduces per step | 1/7.9 of the pressure solve per iteration saved: at most 4 % on one PC, nearly proportional beyond one node (PROJECTED, A-078) | measured (`a079-pressure-stop`): an absolute stop takes 8.0 iterations to 3.4 with GRI and 5.4 to 2.3 with one reaction, within the noise; old solutions as a guess rejected. Not timed | A-079, on its branch until the scorecards are done |
| 6 | [multirate-transport-stages](techniques/multirate-transport-stages.md) | flops and halos of the transport stages | about 6 % on one rank with GRI on 200x80, less with 32-bit stages; more on finer meshes | transport is 27 of 134 s (`o029-two-stages`); the paper's formula gives about 1.4 for it | low: the published method is first order only; prototype in 1-D first (A-080, after the freeze) |
| 7 | [krylov-on-x-lines](techniques/krylov-on-x-lines.md) | all-to-alls per pressure iteration | 2 to 6 % of a step between 16 and 128 ranks (PROJECTED), less with fewer iterations | counts on paper, `bench/model` link costs | none: try a process grid with px ≤ py first |
| 8 | [reduced-precision-chemistry-matrix](techniques/reduced-precision-chemistry-matrix.md) | flops per cell | at most 8 to 14 % of a run from 32 bits; wider batches on top, unknown on the target | old profile and A-074/O-029 times; prototype passes the accuracy limits (`o038-chemistry-32-bits`) | O-038: clean timing after the scorecards |

**Rejected.** Kept factorised matrices (A-075): 0.9 % in the clean timing, 5 % asked for ([card](techniques/reuse-chemistry-between-steps.md)). [One integration per group of similar cells](techniques/group-similar-cells-chemistry.md) (O-030): 51 to 92 % of the integrations would stay in the first 0.1 s, where most of the chemistry's time goes (`o030-grouping`).

**Not chosen for now.** Explicit or Jacobian-free integrators: the flow step here is about $3\times10^{-4}$ s in the one-reaction case, far
beyond the range where they compete in the papers read. Tabulation (ISAT) and adaptive reduction (DAC): OpenFOAM's version is being measured in O-021
(`GRI_TDAC`); it belongs in the baseline whatever we choose (O-023).
