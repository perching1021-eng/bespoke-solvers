# Reduced-precision transpose payload (FP64 compute, FP32 or compressed all-to-all messages)

- **Category:** 5, 4
- **Kind:** technique
- **Evidence level:** claimed (papers; one of them on turbulent channel flow with a transpose-based solver)
- **Novelty:** recent (heFFTe mixed-precision/approximate FFTs 2021–2022; Karp et al. 2024–2025 on channel flow). Novel for us in a
  finite-difference channel code with an FFT/tridiagonal pressure solve.
- **Status:** idea
- **Predicted gain for channel395:** all-to-all bytes. In the bandwidth-bound (weak-scaling) regime about half of the transpose time,
  $G \approx 0.15$–$0.25$ at $p = 10^3$–$10^4$ (estimate, basis below). About zero in the latency-bound regime (stock mesh strong-scaled).
  Testable now on the laptop for accuracy; the speed gain shows on the network.

## Idea
Keep every computation and every stored field in FP64. Only the data that crosses the network in the pressure-solve transposes is
rounded to FP32 when packed and widened back to FP64 when unpacked. The all-to-all volume halves. Cayrols et al. (heFFTe) do exactly
this ("truncation" as the cheapest lossy compressor with a fixed ratio) and also try FP16 (ratio 4). Karp et al. report, for a
pseudo-spectral channel code (Simson), that running only the global transposes in FP32 gave statistics indistinguishable from FP64.

Our pack/unpack loops in `core/transpose` already touch every value, so the conversion costs no extra memory pass. Variants:
- (a) FP32 payload for the Poisson right-hand side and solution transposes (the 4 per solve);
- (b) FP16/bfloat16 or an error-bounded compressor (ZFP, SZ) for further ratio, only if (a) passes the gate with margin;
- (c) send the FP32 value plus an FP32 correction only for the low wavenumbers (adaptive), if (a) fails on the mean profile.

## When it applies (preconditions)
- The transposes are bandwidth-bound: large messages, i.e. many cells per rank (weak scaling, refined meshes). At the stock mesh
  strong-scaled to $10^3$ ranks the messages are tens of bytes and only latency matters; then this gains nothing.
- The quantity transposed tolerates a relative error of about $10^{-7}$ per transpose. For the pressure this is plausible: a projection
  error of $10^{-7}$ relative leaves the divergence at about $10^{-7}$ instead of round-off, and every stage re-projects, so it does not
  accumulate. To be confirmed by the gate.

## Expected gain and why
Weak-scaling estimate at 32k cells per rank (same assumptions as [node-aware-alltoall](node-aware-alltoall.md): `spec.json` network,
ASSUMED; $c_\text{cell}$ from run record `runs/2026-12-11-aniruddh-o006-halves-new-scheme`): compute $\approx 9$ ms, transposes $\approx 12$ ms
bandwidth $+ 0.8$ ms latency per step, so the transposes are $\approx 0.55$–$0.6$ of a step and halving their bytes saves $\approx 0.27$.
Cayrols et al. measured up to about 2.5x on heFFTe at scale (Summit, GPUs, $1024^3$, up to 1536 GPUs) for FP64→FP32 messages, and
an error of a few $10^{-7}$ vs a few $10^{-6}$ for full FP32. Their GPUs have far more compute per byte of network than CPU nodes, so
the CPU gain is lower. $G = 0.15$ in the shortlist averages the two regimes.

## Costs and risks
- Low effort: a type template on the pack/unpack buffers and an `MPI_FLOAT` datatype; a config switch `poisson.transpose_precision`.
- Accuracy: changes the numerics at round-off level $10^{-7}$; must pass the ADR-0003 gate (mean, rms, $\langle u'v' \rangle$). Karp et al.
  found pressure-related terms the most precision-sensitive in Simson, so also watch the divergence norm and $Re_\tau$.
- If we later adopt [alltoallw-subarray-transpose](alltoallw-subarray-transpose.md) (no packing), the conversion needs its own pass.
- Composes with [fp32-state-fp64-accumulation](fp32-state-fp64-accumulation.md) (which makes it automatic) and with
  [node-aware-alltoall](node-aware-alltoall.md). Do not add their $G$s.

## Where seen
| Code | File:function @ commit | Notes |
|---|---|---|
| heFFTe (Cayrols et al.) | paper | FP64 FFT, FP32 or FP16 messages; Summit V100, $1024^3$, 2–256 nodes; up to ~2.5x (FP32 msgs), >4x up to 384 GPUs (FP16 msgs) |
| Simson (Karp et al. 2024) | paper | channel flow $Re_\tau = 550$; FP32 global transposes only: results indistinguishable from FP64 |
| Online-compression all-to-all (NSF PAR 10355069) | paper | GPU all-to-all with on-the-fly compression; not read, GPU-only |

## How to measure it in our code
1. Laptop: run the A/B halves protocol (ADR-0007) with `poisson.transpose_precision = fp32` vs `fp64`; compare ε, $Re_\tau$, the
   divergence norm per step, and the `transpose` timer (A-003).
2. Cluster: weak scaling at 32k–256k cells per rank, `--mpicount` bytes halve, timer change; project with `bench/model`.

## Used in our solvers
Not used. Transposes pack FP64 into FP64 buffers.

## References
- S. Cayrols, J. Li, G. Bosilca, S. Tomov, A. Ayala, J. Dongarra, "Mixed precision and approximate 3D FFTs: Speed for accuracy trade-off
  with GPU-aware MPI and run-time data compression", ICL (University of Tennessee) technical report, c. 2022 (year not stated on the copy read).
  https://netlib3.cs.utk.edu/files/publications/2022/icl-utk-1555-2022.pdf
- "Lossy all-to-all exchange for accelerating parallel 3-D FFTs on hybrid architectures with GPUs" (ICL, 2022). https://icl.utk.edu/node/1688
- M. Karp et al., "Sensitivity of numerical simulations of turbulence to lower floating-point precision", CTR Proceedings of the Summer
  Program 2024. https://web.stanford.edu/group/ctr/ctrsp24/v05_KARP.pdf
- M. Karp et al., "Effects of lower floating-point precision on scale-resolving numerical simulations of turbulence" (2025), the
  extended version (four codes, three incompressible cases). arXiv:2506.05150. https://arxiv.org/abs/2506.05150. Which terms each code
  ran in FP32 (in particular "transposes only") was not checked against the full text by orch's review; verify before quoting it.
- "Accelerating MPI All-to-All Communication with Online Compression on Modern GPU Clusters" (NSF PAR record). https://par.nsf.gov/biblio/10355069
