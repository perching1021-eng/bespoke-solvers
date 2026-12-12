# Performance methodology

How we measure, so that every number in this repo can be trusted and reproduced.
The two definitions that matter most (the speedup metric and the accuracy match) are
fixed in ADR-0005 and ADR-0003.

## 1. What we optimise
The headline metric is the **cost to simulate one unit of physical time at matched accuracy**:

$$
C = \frac{p \, T_\text{wall}}{t_\text{sim}\, u_\tau/\delta} \qquad [\text{core-seconds per eddy-turnover time}]
$$

where $p$ is the number of cores used and $t_\text{sim}$ is the simulated time. The **speedup**
over OpenFOAM is $S = C_\text{OF} / C_\text{bespoke}$ at the same $p$. It is only valid if both
runs meet the accuracy bar (ADR-0003). A faster solver that needs a smaller $\Delta t$ or a
finer grid pays for it here, which is intended.

Secondary (diagnostic) metrics:
- time per step $T_\text{step}$, and throughput $\dfrac{N_\text{cells}}{T_\text{step}}$ (cell-updates per second), per core;
- per-phase breakdown (momentum, Poisson, SGS, halo, transposes, reductions, I/O);
- **strong scaling** (fixed $N$): speedup $S_p = T_1/T_p$ and efficiency $E_s(p) = \dfrac{T_1}{p\,T_p}$;
- **weak scaling** (fixed $N/p$): efficiency $E_w(p) = \dfrac{T_1}{T_p}$;
- fraction of the roofline bound attained (§4).

## 2. Measurement protocol
1. **Build:** Release (`-O3 -march=native`). Record compiler and flags; the solver puts them in `run.json`. OpenFOAM: note `WM_COMPILE_OPTION` (normally `Opt`).
2. **Machine state:** on AC power; performance governor if available (`cpupower frequency-set -g performance`); close heavy apps (browser, IDE indexing). Note thermal throttling if you see it (`watch -n1 "grep MHz /proc/cpuinfo"`).
3. **Pinning:** always pin. OpenMPI: `mpirun --bind-to core --map-by core --report-bindings`. With MPI+OpenMP: `OMP_PLACES=cores OMP_PROC_BIND=close`. See §3 for hybrid CPUs.
4. **Warm-up:** exclude the first $k$ steps (default 5) from per-step timings (page faults, cache warm-up, FFT planning).
5. **Repeats:** at least 5 per point. Report the **median**, plus min and spread $= (\max-\min)/\text{median}$. If the spread exceeds the effect you are measuring, the result is noise. On an idle laptop the median of 10 repeats was stable to about
   1 %, but one repeat in 10 was 5 % slow (T-008, records `t008-noise-ours-x4` and `t008-noise-of-x4`). So a failed spread can be a
   single outlier, not a slower code.
6. **Same inputs:** identical grid, $\Delta t$ policy, number of steps and output settings in both codes. Turn off field writing for pure performance runs (or measure I/O separately).
7. **Harness:** use `bench/run_scaling.py`, which captures all of the above into a run record.

## 3. Hybrid laptop CPUs (Intel 12th gen, e.g. i5-12450H: 4 P-cores + 4 E-cores)
This section is about **measuring cleanly** on the laptop, not about optimising for it. The solver itself must not depend on the
laptop's specifics (CLAUDE.md rule 10).
- P-cores (with hyper-threads) and E-cores differ in speed and cache. A run with more ranks than P-cores lands some ranks on E-cores, so the *slowest rank* sets the pace and "scaling" drops for reasons that have nothing to do with the code.
- Find the topology: `lscpu --extended` (the `MAXMHZ` column distinguishes P and E) or `lstopo`. Record it in your machine file.
- **Recipe:** strong scaling on 1, 2, 4 ranks on P-cores only (one rank per physical core, no hyper-threads). Then report 8 ranks (P+E) separately and label it as heterogeneous.
- Use `--cpu-set <list>` (OpenMPI) or `taskset` to choose cores explicitly.
- Laptops have one memory channel pair. Memory-bound codes saturate bandwidth at a few cores, so flat "scaling" beyond that is a bandwidth ceiling, not a bug. Check against the triad numbers (§4).

## 4. Roofline primer
For a kernel doing $F$ flops while moving $Q$ bytes to and from DRAM, the arithmetic intensity
is $I = F/Q$. The attainable performance is bounded by

$$
P \le \min\left(P_\text{peak},\; I \cdot B\right),
$$

where $B$ is the sustained memory bandwidth (measured with STREAM triad: `ch395 --mode triad`)
and $P_\text{peak}$ is the peak flop rate. Low-order stencil and finite-volume kernels have
$I \approx 0.1$–$0.5$ flop/byte, far below the "ridge point" $P_\text{peak}/B$ of modern CPUs.
So they are **memory-bound**: speedups come from moving fewer bytes (fusing loops, avoiding
temporaries, compact data types, no indirect addressing, cache blocking), not from fewer flops.
For each hot kernel, estimate $Q$ per cell by hand, then compare $Q\cdot N/T$ to $B$.
"We reach 70% of $B$" is a strong statement. "It got faster" is not.
**Checked on a real machine (T-008, `bench/machines/aniruddh-laptop.md`):**
- The development laptop measures $B = 31.5$ GB/s on 4 P-cores and 23.4 GB/s on one (record `t008-triad`).
- Its nominal double-precision peak is about 140 Gflop/s per P-core: 4.4 GHz × 2 FMA units × 4 doubles × 2 flops. That figure
  comes from the specification, not a measurement.
- So the ridge point is above 10 flop/byte, and the primer's 0.1–0.5 flop/byte kernels sit 20 to 100 times below it.
- For a cluster node, measure $B$ on a full node: its bandwidth per core can be smaller than the laptop's.
Reference: Williams, Waterman & Patterson, "Roofline", *Commun. ACM* 52(4), 2009.

## 5. Communication and projection to large core counts (T-019)
Point-to-point message model: $T_\text{msg}(m) = \alpha + \beta m$ (latency $\alpha$, inverse bandwidth $\beta$).
For a time step on $p$ ranks:

$$
T_\text{step}(p) \approx \underbrace{\frac{N}{p}\, t_\text{cell}}_{\text{compute}}
+ \underbrace{n_\text{halo}\,(\alpha + \beta\, m_\text{halo}(p))}_{\text{halo exchange}}
+ \underbrace{T_\text{transpose}(p)}_{\text{all-to-all, if FFT/pencils}}
+ \underbrace{n_\text{red}\, \alpha \log_2 p}_{\text{global reductions}}
$$

- Halo size per rank shrinks as $(N/p)^{2/3}$ for 3D blocks, but stays at $N/p_x$-type sizes for slabs. Pencils are in between.
- All-to-all transposes move $\sim N/p$ data per rank but with $\sim\sqrt{p}$ partners per pencil row. The latency term grows with $p$.
- Krylov solvers do $\ge 2$ reductions per iteration. OpenFOAM's pressure solve does many iterations per step and several pressure solves per step (PISO correctors), so $n_\text{red}$ is large. This is one suspected cause of poor scaling at $10^4$ cores. Verify it in T-005 and T-006.
- Calibrate $t_\text{cell}$ on the laptop. Take $\alpha, \beta$ for a real interconnect from published numbers until we measure on the cluster. **Label every parameter as measured or assumed.**

## 6. Run record schema (`record.json`, written by `bench/run_scaling.py`)
```jsonc
{
  "schema": 1,
  "slug": "of-strong-p-cores",          // short name
  "question": "How does pimpleFoam strong-scale on P-cores?",
  "created_utc": "2026-12-11T12:00:00Z",
  "agent": "aniruddh",
  "machine": "aniruddh-laptop",          // stem of bench/machines/<machine>.md
  "git": {"describe": "a1b2c3d-dirty", "branch": "aniruddh/T-005-profile", "dirty": true},
  "host": {"hostname": "...", "cpu": "...", "logical_cpus": 12, "os": "Linux ..."},
  "command": "mpirun -np {np} --bind-to core ... ",   // template as given
  "parser": "openfoam",                  // runjson | openfoam | wall
  "env": {"OMP_NUM_THREADS": "1"},
  "warmup_steps": 5,
  "points": [
    {"np": 1, "threads": 1,
     "runs": [{"wall_s": 12.3, "steps": 100, "time_per_step_s": 0.118, "timers": {"poisson": 0.05}}],
     "median_wall_s": 12.3, "min_wall_s": 12.1, "spread_pct": 2.1,
     "median_time_per_step_s": 0.118}
  ],
  "derived": {"strong_speedup": {"2": 1.9}, "strong_efficiency": {"2": 0.95}}
}
```
`notes.md` next to it: question, setup diff vs the last comparable run, result, conclusion, next step.

## 7. Instrumentation conventions (our solver)
- Use `core::Timers` scoped timers with these phase names, so reports line up across versions:
  `step`, `momentum`, `sgs`, `poisson`, `projection`, `halo`, `transpose`, `reduction`, `stats`, `io`.
- At the end, the solver writes `run.json` with, for every timer, the min, mean and max over ranks. A max/mean ratio above 1.1 means load imbalance or noise.
- Never put timers inside innermost loops. Time whole kernels.
- Every solver mode that advances time must report these keys in `run.json` `results`: `steps`, `time_per_step_s`
  (excluding warm-up), `dt` (simulation units), `cells` (global). The harness and `bench/score.py` rely on them.

## 8. Evaluation integrity: scorecard, communication accounting, latency exposure (ADR-0007)
- **One verdict:** `python3 bench/score.py --manifest <m.json>` (template `bench/eval/manifest.example.json`) checks every
  gate in ADR-0007 against the frozen spec `bench/eval/spec.json`, and prints **CLAIMABLE** or **NOT CLAIMABLE** with reasons.
  Quote a speedup only from a CLAIMABLE scorecard (and attach the scorecard to the PR or report).
- **Communication accounting:** `make -C bench/mpicount` once, then add `--mpicount` to `bench/run_scaling.py`. Every
  record then holds MPI calls, bytes and time per rank per step by category (`p2p_send`, `p2p_recv`, `collective`, `alltoall`, `wait`, and if used `probe`, `rma`, `rma_sync`).
  It works on any dynamically linked MPI program, OpenFOAM included. Build it with the same MPI as the application.
  On multi-node runs, forward the environment (`mpirun -x LD_PRELOAD -x MPICOUNT_DIR ...`).
- **Coverage:** `bash bench/mpicount/coverage.sh <lib-or-binary>` lists the MPI functions a code imports that the shim does not
  wrap, and fails if any of them communicates. On a new MPI or OpenFOAM build, run it first; then count a short run with
  `--mpicount`, because importing is not calling. The categories `probe`, `rma` and `rma_sync` show up if a code uses the NBX
  consensus exchange or one-sided MPI (O-008).
  - OpenFOAM v2606 and our solver were clean on 2026-12-12 (record `o008-coverage-of`).
  - pimpleFoam calls nothing beyond what O-004 counted, apart from one start-up `Probe`.
- **Start-up cancellation:** two runs of different length, with per-step counts taken from the difference (long − short) / (step
  difference). The manifest's `comm` entries take `{long, short}` pairs (geometry projection, O-004/T-019).
- **Latency exposure:** repeat a measurement with `--mpicount --inject-us 20`. The injected delay model is: sends pay
  $\alpha$, latency-bound collectives pay $\alpha\lceil\log_2 P\rceil$, all-to-all pays $\alpha(P-1)$ (plus optional per-byte $\beta$).
  Exposure $= \Delta T_\text{step} / \text{injected per step}$. The injection is a busy-wait at the call site, so it
  cannot model overlap of a slow wire perfectly. Treat it as a sensitivity measure, not a network emulator.
- **Projection:** score.py §4 runs `bench/model/geometry.py` when the spec gives a code's `geometry` and the manifest's `comm`
  records are labelled by size. It takes the subdomain geometry, the code's exchange plan, and the same physical problem for both
  codes (T-019, `docs/reports/scaling-model.md`). Otherwise it runs the power-law `bench/model/project.py`
  (`--code ours --record <rec1> --record <rec2>`).
  Every network number it uses is ASSUMED until task O-002 replaces it.
- **Null test:** score OpenFOAM against itself (O-005). Anything other than about 1.0× and PASS means the harness is broken.
